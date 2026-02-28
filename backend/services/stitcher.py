from __future__ import annotations

import logging
import os
import tempfile
import numpy as np
import httpx
from PIL import Image as PILImage
from moviepy import (
    VideoFileClip,
    VideoClip,
    AudioFileClip,
    ColorClip,
    ImageClip,
    CompositeVideoClip,
    CompositeAudioClip,
    concatenate_videoclips,
)

from services.captions import render_caption_image, create_caption_clip

log = logging.getLogger("stitcher")

# 9:16 vertical format for TikTok/Reels/Shorts
TARGET_WIDTH = 720
TARGET_HEIGHT = 1280
TARGET_FPS = 30


async def download_file(url: str, dest_path: str) -> None:
    """Download a file from a URL to a local path."""
    async with httpx.AsyncClient(timeout=120.0, follow_redirects=True) as client:
        resp = await client.get(url)
        resp.raise_for_status()
        with open(dest_path, "wb") as f:
            f.write(resp.content)


def normalize_clip(clip: VideoFileClip) -> VideoFileClip:
    """Resize and set fps for consistency across all clips."""
    clip = clip.resized((TARGET_WIDTH, TARGET_HEIGHT))
    return clip.with_fps(TARGET_FPS)


def _create_ken_burns_clip(image_path: str, duration: float) -> VideoClip:
    """Animate a static image with slow zoom-in (Ken Burns) effect."""
    img = PILImage.open(image_path).convert("RGB")

    scale = 1.3
    big_w = int(TARGET_WIDTH * scale)
    big_h = int(TARGET_HEIGHT * scale)
    img = img.resize((big_w, big_h), PILImage.LANCZOS)
    img_array = np.array(img)

    def make_frame(t):
        progress = t / max(duration, 0.01)
        current_scale = scale - (scale - 1.0) * progress
        crop_w = int(TARGET_WIDTH * current_scale)
        crop_h = int(TARGET_HEIGHT * current_scale)
        x = (big_w - crop_w) // 2
        y = (big_h - crop_h) // 2
        cropped = img_array[y:y + crop_h, x:x + crop_w]
        frame = PILImage.fromarray(cropped).resize(
            (TARGET_WIDTH, TARGET_HEIGHT), PILImage.LANCZOS
        )
        return np.array(frame)

    return VideoClip(make_frame, duration=duration).with_fps(TARGET_FPS)


async def stitch_video(
    storyboard: dict,
    narration_audio_map: dict[int, str],
    scene_image_urls: dict[int, str],
    raw_video_path: str | None = None,
    logo_url: str | None = None,
    brand_colors: dict | None = None,
) -> str:
    """Assemble the final video from scenes + narration audio overlay.

    Args:
        storyboard: The storyboard dict with scenes and narration_segments.
        narration_audio_map: segment_id -> audio URL for narration segments.
        scene_image_urls: scene_number -> image URL for image_scene types.
        raw_video_path: Local path to raw video for raw_footage scenes.
        logo_url: URL to brand logo for title cards.
        brand_colors: Dict with "accent" and/or "text" as RGB tuples.

    Returns:
        Local path to the final MP4 file.
    """
    tmp_dir = tempfile.mkdtemp(prefix="stitch_")
    clips = []

    try:
        raw_clip = None
        raw_duration = 0.0
        if raw_video_path:
            raw_clip = VideoFileClip(raw_video_path)
            raw_duration = raw_clip.duration

        # Download logo
        logo_path = None
        if logo_url:
            logo_path = os.path.join(tmp_dir, "logo.png")
            await download_file(logo_url, logo_path)

        # Download scene images upfront
        scene_image_paths: dict[int, str] = {}
        for scene_num, img_url in scene_image_urls.items():
            img_path = os.path.join(tmp_dir, f"scene_img_{scene_num}.png")
            await download_file(img_url, img_path)
            scene_image_paths[scene_num] = img_path

        # ── Build visual clips (no audio yet) ──
        for scene in storyboard["scenes"]:
            scene_num = scene["scene_number"]
            scene_type = scene["type"]
            start = scene["start_time"]
            end = scene["end_time"]
            scene_duration = end - start

            if scene_type == "title_card":
                clip = _build_title_card(scene, scene_duration, logo_path, brand_colors)
                clips.append(clip)

            elif scene_type == "image_scene":
                img_path = scene_image_paths.get(scene_num)
                if img_path:
                    clip = _create_ken_burns_clip(img_path, scene_duration)
                else:
                    clip = ColorClip(
                        size=(TARGET_WIDTH, TARGET_HEIGHT),
                        color=(15, 15, 25),
                        duration=scene_duration,
                    ).with_fps(TARGET_FPS)

                clip = _add_caption_overlay(clip, scene, scene_duration, brand_colors)
                clips.append(clip)

            elif scene_type == "raw_footage" and raw_clip:
                trim_from = scene.get("trim_from", 0) or 0
                trim_to = scene.get("trim_to", trim_from + scene_duration)
                trim_from = min(trim_from, raw_duration - 0.1)
                trim_to = min(trim_to, raw_duration)
                if trim_to <= trim_from:
                    trim_to = min(trim_from + scene_duration, raw_duration)

                clip = raw_clip.subclipped(trim_from, trim_to)
                clip = normalize_clip(clip)
                clip = _add_caption_overlay(clip, scene, clip.duration, brand_colors)
                clips.append(clip)

        if not clips:
            raise ValueError("No clips to stitch")

        # ── Concatenate visual sequence (silent) ──
        final_visual = concatenate_videoclips(clips, method="compose")

        # ── Overlay narration audio as timeline layer ──
        narration_clips = []
        for segment in storyboard.get("narration_segments", []):
            seg_id = segment["segment_id"]
            audio_url = narration_audio_map.get(seg_id)
            if audio_url:
                audio_path = os.path.join(tmp_dir, f"narration_{seg_id}.mp3")
                await download_file(audio_url, audio_path)
                audio_clip = AudioFileClip(audio_path)
                audio_clip = audio_clip.with_start(segment["start_time"])
                narration_clips.append(audio_clip)

        if narration_clips:
            narration_track = CompositeAudioClip(narration_clips)
            final = final_visual.with_audio(narration_track)
        else:
            final = final_visual

        # ── Write output ──
        output_path = os.path.join(tmp_dir, "final_output.mp4")
        final.write_videofile(
            output_path,
            codec="libx264",
            audio_codec="aac",
            fps=TARGET_FPS,
            logger=None,
        )

        if raw_clip:
            raw_clip.close()
        return output_path

    except Exception:
        if raw_clip:
            raw_clip.close()
        raise


def _build_title_card(
    scene: dict,
    duration: float,
    logo_path: str | None = None,
    brand_colors: dict | None = None,
):
    """Build a title card scene with rendered text on dark background."""
    caption_text = scene.get("caption_text", "")

    if caption_text:
        title_path = render_caption_image(
            text=caption_text,
            style="title_card",
            width=TARGET_WIDTH,
            height=TARGET_HEIGHT,
            colors=brand_colors,
            logo_path=logo_path,
        )
        clip = ImageClip(title_path, duration=duration)
    else:
        clip = ColorClip(
            size=(TARGET_WIDTH, TARGET_HEIGHT),
            color=(10, 10, 18),
            duration=duration,
        )

    return clip.with_fps(TARGET_FPS)


def _add_caption_overlay(
    base_clip,
    scene: dict,
    scene_duration: float,
    brand_colors: dict | None = None,
):
    """Composite a caption overlay onto a base clip if caption_text exists."""
    caption_text = scene.get("caption_text")
    if not caption_text:
        return base_clip

    if scene.get("type") == "title_card":
        return base_clip

    caption_style = scene.get("caption_style", "bottom_third")

    try:
        caption_clip = create_caption_clip(
            text=caption_text,
            duration=scene_duration,
            style=caption_style,
            width=TARGET_WIDTH,
            height=TARGET_HEIGHT,
            colors=brand_colors,
        )
        return CompositeVideoClip([base_clip, caption_clip])
    except Exception as e:
        log.warning("[Stitcher] Caption rendering failed for scene %d: %s",
                    scene.get("scene_number", 0), e)
        return base_clip
