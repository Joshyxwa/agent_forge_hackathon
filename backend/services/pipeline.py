from __future__ import annotations

import asyncio
import json
import logging
import os
import tempfile
import time
from typing import Callable, Awaitable
from urllib.parse import urlparse

from clients.insforge_client import insforge
from clients.tinyfish_client import scrape_url_to_markdown
from services.transcription import transcribe
from services.storyboard import generate_storyboard, generate_fallback_storyboard
from services.tts import generate_voiceover
from services.stitcher import stitch_video, download_file

log = logging.getLogger("pipeline")

ProgressCallback = Callable[[str, int, str], Awaitable[None]]

VIDEO_EXTENSIONS = {".mp4", ".mov", ".webm", ".avi", ".mkv", ".m4v"}


def _hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    """Convert a hex color string like '#7c3aed' to an (R, G, B) tuple."""
    hex_color = hex_color.lstrip("#")
    if len(hex_color) != 6:
        return (124, 58, 237)
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))


def _is_video_url(url: str) -> bool:
    """Check if a URL points to a video file or InsForge storage (uploaded video)."""
    if not url:
        return False
    parsed = urlparse(url)
    path = parsed.path.lower()
    if "insforge" in parsed.netloc:
        return True
    return any(path.endswith(ext) for ext in VIDEO_EXTENSIONS)


# ──────────────────────────────────────────────────────────────
# Phase 1: Content extraction + storyboard → pause at awaiting_assets
# ──────────────────────────────────────────────────────────────

async def run_pipeline_phase1(
    project_id: str,
    raw_url: str,
    creative_brief: dict | None = None,
    progress_callback: ProgressCallback | None = None,
) -> None:
    """Phase 1: Extract content, generate storyboard, then pause for user assets."""
    pipeline_start = time.time()

    async def notify(status: str, progress: int, message: str = ""):
        await insforge.update_project_status(project_id, status, progress)
        if progress_callback:
            await progress_callback(status, progress, message)

    is_video = _is_video_url(raw_url)
    log.info("=" * 60)
    log.info("PHASE 1 START | project=%s | input=%s | is_video=%s", project_id, raw_url[:80] if raw_url else "none", is_video)
    log.info("=" * 60)

    try:
        # ── Step 1: Extract content ──
        step_start = time.time()
        if is_video:
            await notify("transcribing", 10, "Transcribing your video with AI...")
            log.info("[Step 1] Transcribing video...")
            transcript = await transcribe(raw_url)
            transcript_text = transcript.get("text", "")
            log.info("[Step 1] Done in %.1fs | %d chars", time.time() - step_start, len(transcript_text))
            await notify("transcribing", 20, f"Transcription complete. Got {len(transcript_text)} characters.")
        elif raw_url:
            await notify("transcribing", 10, "Scraping website content...")
            log.info("[Step 1] Scraping website...")
            scraped_content = await scrape_url_to_markdown(raw_url)
            transcript = {"text": scraped_content, "segments": []}
            transcript_text = scraped_content
            log.info("[Step 1] Done in %.1fs | %d chars", time.time() - step_start, len(transcript_text))
            await notify("transcribing", 20, f"Website scraped. Got {len(transcript_text)} characters.")
        else:
            # No URL — use creative brief content only
            transcript = {"text": "", "segments": []}
            if creative_brief:
                parts = []
                if creative_brief.get("product_name"):
                    parts.append(creative_brief["product_name"])
                if creative_brief.get("product_description"):
                    parts.append(creative_brief["product_description"])
                transcript["text"] = ". ".join(parts)
            await notify("transcribing", 20, "Using creative brief for content.")

        # ── Step 2: Generate Storyboard ──
        step_start = time.time()
        await notify("storyboarding", 25, "Crafting your creative storyboard...")
        log.info("[Step 2] Generating storyboard...")

        try:
            storyboard = await generate_storyboard(
                transcript,
                is_video=is_video,
                creative_brief=creative_brief,
            )
            log.info("[Step 2] AI storyboard generated in %.1fs", time.time() - step_start)
        except Exception as e:
            log.warning("[Step 2] AI storyboard failed (%s), using fallback", e)
            storyboard = await generate_fallback_storyboard(transcript)
            log.info("[Step 2] Fallback storyboard generated in %.1fs", time.time() - step_start)

        await insforge.save_storyboard(project_id, storyboard)

        template_id = storyboard.get("template_id", "product_showcase")
        image_scenes = [s for s in storyboard["scenes"] if s["type"] == "image_scene"]
        narration_count = len(storyboard.get("narration_segments", []))

        log.info("[Step 2] Storyboard: '%s' | template=%s | %d scenes | %d image slots | %d narration segments",
                 storyboard.get("title", "?"), template_id, len(storyboard["scenes"]),
                 len(image_scenes), narration_count)

        for s in storyboard["scenes"]:
            caption = (s.get("caption_text") or "")[:30]
            asset_desc = (s.get("asset_description") or "")[:40]
            log.info("  Scene %d: %.1f-%.1fs | %s | caption=%s | asset_desc=%s",
                     s["scene_number"], s["start_time"], s["end_time"], s["type"],
                     caption, asset_desc)

        # ── Pause: awaiting user assets ──
        await notify("awaiting_assets", 35,
                     f"Storyboard ready! {len(image_scenes)} images needed. Upload your assets to continue.")

        elapsed = time.time() - pipeline_start
        log.info("PHASE 1 COMPLETE | project=%s | %.1fs | awaiting %d image assets",
                 project_id, elapsed, len(image_scenes))

    except Exception as e:
        elapsed = time.time() - pipeline_start
        log.error("PHASE 1 FAILED | project=%s | %.1fs | %s: %s",
                  project_id, elapsed, type(e).__name__, e, exc_info=True)
        await notify("failed", -1, f"Pipeline failed: {str(e)}")
        raise


# ──────────────────────────────────────────────────────────────
# Phase 2: Generate TTS + stitch → final video
# ──────────────────────────────────────────────────────────────

async def run_pipeline_phase2(
    project_id: str,
    scene_image_urls: dict[int, str],
    creative_brief: dict | None = None,
    logo_url: str | None = None,
    raw_url: str = "",
    progress_callback: ProgressCallback | None = None,
) -> None:
    """Phase 2: Generate narration TTS, stitch with user assets, upload final video."""
    pipeline_start = time.time()

    async def notify(status: str, progress: int, message: str = ""):
        await insforge.update_project_status(project_id, status, progress)
        if progress_callback:
            await progress_callback(status, progress, message)

    log.info("=" * 60)
    log.info("PHASE 2 START | project=%s | %d scene images", project_id, len(scene_image_urls))
    log.info("=" * 60)

    try:
        # Load saved storyboard
        storyboard_record = await insforge.get_storyboard(project_id)
        if not storyboard_record:
            raise ValueError("No storyboard found for this project")
        storyboard = storyboard_record.get("timeline_json", {})

        # ── Step 3: Generate TTS for narration segments ──
        step_start = time.time()
        narration_segments = storyboard.get("narration_segments", [])
        await notify("generating_assets", 40,
                     f"Generating {len(narration_segments)} voiceover segments...")

        narration_audio_map: dict[int, str] = {}
        tasks = []

        for segment in narration_segments:
            seg_id = segment["segment_id"]
            async def gen_tts(sid=seg_id, text=segment["text"], style=segment.get("style", "")):
                log.info("[Step 3] TTS segment %d starting...", sid)
                t = time.time()
                url = await generate_voiceover(text, style=style)
                narration_audio_map[sid] = url
                await insforge.save_asset(project_id, "tts", url, {"segment": sid})
                log.info("[Step 3] TTS segment %d done in %.1fs", sid, time.time() - t)
            tasks.append(gen_tts())

        if tasks:
            log.info("[Step 3] Launching %d TTS tasks...", len(tasks))
            await asyncio.gather(*tasks)

        log.info("[Step 3] All narration generated in %.1fs", time.time() - step_start)
        await notify("generating_assets", 70, "Voiceover generated successfully.")

        # ── Step 4: Stitch ──
        step_start = time.time()
        await notify("stitching", 75, "Assembling your final video...")
        log.info("[Step 4] Stitching video...")

        # Extract brand colors
        brand_colors = None
        if creative_brief:
            primary = creative_brief.get("brand_color_primary", "")
            if primary:
                brand_colors = {"accent": _hex_to_rgb(primary), "text": (255, 255, 255)}

        # Download raw video if applicable
        raw_video_path = None
        is_video = _is_video_url(raw_url)
        if is_video and raw_url:
            tmp_dir = tempfile.mkdtemp(prefix="pipeline_")
            raw_video_path = os.path.join(tmp_dir, "raw_video.mp4")
            await download_file(raw_url, raw_video_path)

        final_video_path = await stitch_video(
            storyboard=storyboard,
            narration_audio_map=narration_audio_map,
            scene_image_urls=scene_image_urls,
            raw_video_path=raw_video_path,
            logo_url=logo_url,
            brand_colors=brand_colors,
        )

        log.info("[Step 4] Stitch complete in %.1fs", time.time() - step_start)
        await notify("stitching", 90, "Video assembled. Uploading final cut...")

        # ── Step 5: Upload final video ──
        step_start = time.time()
        log.info("[Step 5] Uploading final video...")

        with open(final_video_path, "rb") as f:
            video_bytes = f.read()

        log.info("[Step 5] Final video size: %.1f MB", len(video_bytes) / (1024 * 1024))
        object_key = f"final_{project_id}.mp4"
        final_url = await insforge.upload_file(object_key, video_bytes, "video/mp4")
        await insforge.save_asset(project_id, "final", final_url)

        await insforge.update_project_status(
            project_id, "completed", 100, final_video_url=final_url
        )

        elapsed = time.time() - pipeline_start
        log.info("=" * 60)
        log.info("PHASE 2 COMPLETE | project=%s | %.1fs | %s", project_id, elapsed, final_url[:80])
        log.info("=" * 60)
        await notify("completed", 100, "Your video is ready!")

    except Exception as e:
        elapsed = time.time() - pipeline_start
        log.error("PHASE 2 FAILED | project=%s | %.1fs | %s: %s",
                  project_id, elapsed, type(e).__name__, e, exc_info=True)
        await notify("failed", -1, f"Pipeline failed: {str(e)}")
        raise
