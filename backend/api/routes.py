import asyncio
import json
import uuid
from typing import Optional
from fastapi import APIRouter, BackgroundTasks, HTTPException, UploadFile, File, Form
from models.schemas import ProcessRequest, ProjectStatus
from clients.insforge_client import insforge
from services.pipeline import run_pipeline_phase1, run_pipeline_phase2
from api.websocket import broadcast_progress

router = APIRouter(prefix="/api")


async def _progress_callback(
    project_id: str, status: str, progress: int, message: str
):
    await broadcast_progress(project_id, status, progress, message)


@router.post("/process")
async def start_processing(request: ProcessRequest, background_tasks: BackgroundTasks):
    """Start Phase 1: scrape content + generate storyboard, then pause for assets."""
    project = await insforge.create_project(
        name=request.name or "Untitled Project",
        url=request.url,
    )
    project_id = project["id"]
    await insforge.update_project_status(
        project_id, "pending", 0, raw_video_url=request.url
    )

    async def pipeline_task():
        callback = lambda status, progress, message: _progress_callback(
            project_id, status, progress, message
        )
        await run_pipeline_phase1(project_id, request.url, progress_callback=callback)

    background_tasks.add_task(pipeline_task)
    return {"project_id": project_id}


@router.post("/upload")
async def upload_video(file: UploadFile = File(...), name: str = Form("Untitled Project")):
    """Upload a video file, run Phase 1, then pause for assets."""
    file_bytes = await file.read()
    content_type = file.content_type or "video/mp4"
    filename = file.filename or "upload.mp4"

    uid = uuid.uuid4().hex[:8]
    object_key = f"raw_{uid}_{filename}"
    video_url = await insforge.upload_file(object_key, file_bytes, content_type)

    project = await insforge.create_project(name=name, url=video_url)
    project_id = project["id"]
    await insforge.update_project_status(
        project_id, "pending", 0, raw_video_url=video_url
    )

    async def pipeline_task():
        callback = lambda status, progress, message: _progress_callback(
            project_id, status, progress, message
        )
        await run_pipeline_phase1(project_id, video_url, progress_callback=callback)

    asyncio.get_event_loop().create_task(pipeline_task())
    return {"project_id": project_id, "video_url": video_url}


@router.post("/create-project")
async def create_project(
    logo: Optional[UploadFile] = File(default=None),
    video: Optional[UploadFile] = File(default=None),
    url: str = Form(default=""),
    product_name: str = Form(default=""),
    product_description: str = Form(default=""),
    cta_text: str = Form(default=""),
    target_audience: str = Form(default=""),
    brand_color_primary: str = Form(default=""),
    brand_color_accent: str = Form(default=""),
    key_stats: str = Form(default="[]"),
    customer_quotes: str = Form(default="[]"),
):
    """Create a project with creative brief, run Phase 1, pause for scene assets."""
    stats_list = json.loads(key_stats) if key_stats else []
    quotes_list = json.loads(customer_quotes) if customer_quotes else []

    uid = uuid.uuid4().hex[:8]

    # Upload logo if provided
    logo_url = None
    if logo:
        logo_bytes = await logo.read()
        logo_url = await insforge.upload_file(
            f"{uid}_logo_{logo.filename}", logo_bytes, logo.content_type or "image/png"
        )

    # Upload video if provided
    video_url = ""
    if video:
        video_bytes = await video.read()
        video_url = await insforge.upload_file(
            f"{uid}_raw_{video.filename}", video_bytes, video.content_type or "video/mp4"
        )
    elif url:
        video_url = url

    creative_brief = {
        "product_name": product_name,
        "product_description": product_description,
        "cta_text": cta_text,
        "target_audience": target_audience,
        "brand_color_primary": brand_color_primary,
        "brand_color_accent": brand_color_accent,
        "key_stats": stats_list,
        "customer_quotes": quotes_list,
        "logo_url": logo_url,
    }

    name = product_name or "Untitled Project"
    project = await insforge.create_project(name=name, url=video_url)
    project_id = project["id"]
    await insforge.update_project_status(
        project_id, "pending", 0, raw_video_url=video_url or None
    )

    # Run Phase 1 (scrape + storyboard → pause at awaiting_assets)
    async def pipeline_task():
        callback = lambda status, progress, message: _progress_callback(
            project_id, status, progress, message
        )
        await run_pipeline_phase1(
            project_id, video_url,
            creative_brief=creative_brief,
            progress_callback=callback,
        )

    asyncio.get_event_loop().create_task(pipeline_task())
    return {"project_id": project_id}


@router.post("/projects/{project_id}/upload-scene-assets")
async def upload_scene_assets(
    project_id: str,
    files: list[UploadFile] = File(...),
    scene_mapping: str = Form(...),
):
    """Upload images for specific scenes and resume pipeline Phase 2.

    scene_mapping is a JSON string mapping scene_number to file index:
    e.g. {"3": 0, "5": 1, "8": 2} means file[0] goes to scene 3, etc.
    """
    # Verify project exists and is awaiting assets
    project = await insforge.get_record("projects", project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    mapping = json.loads(scene_mapping)
    uid = uuid.uuid4().hex[:8]

    # Upload each file and build scene_number -> url map
    scene_image_urls: dict[int, str] = {}
    for scene_num_str, file_index in mapping.items():
        scene_num = int(scene_num_str)
        file_idx = int(file_index)
        if file_idx < len(files):
            f = files[file_idx]
            file_bytes = await f.read()
            obj_key = f"{uid}_scene_{scene_num}_{f.filename}"
            img_url = await insforge.upload_file(obj_key, file_bytes, f.content_type or "image/png")
            scene_image_urls[scene_num] = img_url

    # Retrieve creative brief metadata (stored on project or reconstruct)
    creative_brief = project.get("creative_brief")
    logo_url = creative_brief.get("logo_url") if creative_brief else None
    raw_url = project.get("raw_video_url", "")

    # Run Phase 2 in background
    async def pipeline_task():
        callback = lambda status, progress, message: _progress_callback(
            project_id, status, progress, message
        )
        await run_pipeline_phase2(
            project_id,
            scene_image_urls=scene_image_urls,
            creative_brief=creative_brief,
            logo_url=logo_url,
            raw_url=raw_url,
            progress_callback=callback,
        )

    asyncio.get_event_loop().create_task(pipeline_task())
    return {"status": "resuming", "scenes_uploaded": len(scene_image_urls)}


@router.get("/status/{project_id}")
async def get_status(project_id: str):
    """Get the current status and progress of a project."""
    project = await insforge.get_record("projects", project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")

    return ProjectStatus(
        id=project["id"],
        name=project.get("name", "Untitled"),
        status=project.get("status", "pending"),
        progress=project.get("progress", 0),
        raw_video_url=project.get("raw_video_url"),
        final_video_url=project.get("final_video_url"),
    )


@router.get("/storyboard/{project_id}")
async def get_storyboard(project_id: str):
    """Get the generated storyboard for a project."""
    storyboard = await insforge.get_storyboard(project_id)
    if not storyboard:
        raise HTTPException(status_code=404, detail="Storyboard not found")
    return storyboard.get("timeline_json", {})


@router.get("/templates")
async def list_templates():
    """Return available video templates with their asset requirements."""
    from services.templates import get_all_templates
    return get_all_templates()


@router.get("/health")
async def health_check():
    return {"status": "ok"}
