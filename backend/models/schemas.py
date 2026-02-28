from pydantic import BaseModel
from typing import Optional, Literal


class ProcessRequest(BaseModel):
    url: str
    name: Optional[str] = "Untitled Project"


class ProjectStatus(BaseModel):
    id: str
    name: str
    status: Literal[
        "pending",
        "uploading",
        "transcribing",
        "storyboarding",
        "awaiting_assets",
        "generating_assets",
        "stitching",
        "completed",
        "failed",
    ]
    progress: int
    raw_video_url: Optional[str] = None
    final_video_url: Optional[str] = None
    template_id: Optional[str] = None


class Scene(BaseModel):
    scene_number: int
    start_time: float
    end_time: float
    type: Literal["title_card", "image_scene", "raw_footage"]
    caption_text: Optional[str] = None
    caption_style: Optional[str] = None
    asset_description: Optional[str] = None
    asset_index: Optional[int] = None
    trim_from: Optional[float] = None
    trim_to: Optional[float] = None
    source: Literal["original", "generated", "user_asset"]
    transition: Optional[str] = "cut"


class NarrationSegment(BaseModel):
    segment_id: int
    text: str
    start_time: float
    end_time: float
    style: str = "Professional and clear"


class Storyboard(BaseModel):
    title: str
    template_id: Optional[str] = None
    duration_target: int = 60
    asset_recommendations: list[str] = []
    scenes: list[Scene]
    narration_segments: list[NarrationSegment] = []


class CreativeBrief(BaseModel):
    product_name: str = ""
    product_description: str = ""
    cta_text: str = ""
    target_audience: str = ""
    brand_color_primary: str = ""
    brand_color_accent: str = ""
    key_stats: list[str] = []
    customer_quotes: list[str] = []
