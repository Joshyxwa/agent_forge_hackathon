import json
import logging
import time
import httpx
from config import INSFORGE_BASE_URL, INSFORGE_API_KEY
from models.schemas import Storyboard
from services.templates import TEMPLATES

log = logging.getLogger("storyboard")


def build_system_prompt() -> str:
    """Build the system prompt for asset-first storyboard generation."""

    template_list = "\n".join(
        f"  - {tid}: {t['name']} — {t['description']}"
        for tid, t in TEMPLATES.items()
    )

    template_details = ""
    for tid, t in TEMPLATES.items():
        template_details += f"""
--- {t['name']} (id: {tid}) ---
Scene structure: {t['scene_structure_hint']}
Pacing: {t['pacing']['min_scene_duration']}-{t['pacing']['max_scene_duration']}s per scene, target {t['pacing']['target_scene_count']} scenes
Default caption style: {t['caption_style']}
"""

    return f"""You are an elite creative director for short-form vertical video ads. You create storyboards for TikTok, Instagram Reels, and YouTube Shorts.

YOUR FIRST TASK: Select the best template_id from:
{template_list}

IMPORTANT — ASSET-FIRST APPROACH:
There is NO AI video generation. Every visual comes from the USER's own assets.
Scene types are ONLY: "title_card" (rendered text on dark background) and "image_scene" (user uploads a screenshot/photo).
For each image_scene, you MUST provide an "asset_description" telling the user EXACTLY what image to upload.

ABSOLUTE RULES:
1. Total video duration MUST be between 55 and 65 seconds.
2. EVERY scene MUST have "caption_text" (2-8 words, bold on-screen text viewers READ on mute).
3. Scene duration: 1.5-5 seconds. Most scenes 2-3 seconds. Fast cuts = engaging.
4. Target: 14-22 scenes for a 60-second video.
5. Scene types are ONLY "title_card" or "image_scene". Nothing else.
6. Every "image_scene" MUST have an "asset_description" field — a specific instruction for what image the user should upload.
7. The video is 9:16 VERTICAL format (720x1280).

ASSET DESCRIPTION RULES:
- Be SPECIFIC about what the image should show
- Good: "Screenshot of your main dashboard with key metrics visible"
- Good: "Screenshot of the signup or onboarding flow"
- Good: "Photo showing your product packaging or physical product"
- Good: "Screenshot of a customer review or testimonial"
- Bad: "A product image" (too vague)
- Each image_scene should request a DIFFERENT image — don't repeat the same request

NARRATION SEGMENT RULES:
1. Generate 3-5 narration_segments. Each is a continuous voiceover block (1-3 sentences).
2. Narration is SEPARATE from scenes — it plays as an audio layer over multiple visual scenes.
3. Leave 30-40% of the video SILENT (caption-only, no voiceover).
4. Opening title cards and closing CTA should be SILENT.
5. Narration should flow over image_scene groups, not title_cards.
6. start_time and end_time must be within 0-65 seconds.
7. Segments must NOT overlap.
8. Voiceover text should be punchy marketing copy. Short sentences. Under 20 words per segment sentence.

CAPTION STYLES:
- "title_card": For opening hooks, transitions, CTAs. Full dark background with centered text.
- "bottom_third": White text pill at bottom. Default for image scenes.
- "full_center": Large centered text over video. For bold statements.
- "side_callout": Text with accent bar on left. For feature labels.
- "stat_big": Huge number with description. Format: "NUMBER | description".

TEMPLATE DETAILS:
{template_details}

Output ONLY valid JSON (no markdown, no code fences):
{{
  "title": "string",
  "template_id": "string",
  "duration_target": 60,
  "scenes": [
    {{
      "scene_number": 1,
      "start_time": 0.0,
      "end_time": 3.0,
      "type": "title_card | image_scene",
      "caption_text": "Bold On-Screen Text",
      "caption_style": "title_card | bottom_third | full_center | side_callout | stat_big",
      "asset_description": "string or null (what image the user should upload — required for image_scene)",
      "asset_index": null,
      "trim_from": null,
      "trim_to": null,
      "source": "generated | user_asset",
      "transition": "cut | crossfade"
    }}
  ],
  "narration_segments": [
    {{
      "segment_id": 1,
      "text": "Voiceover narration text. One to three sentences.",
      "start_time": 3.0,
      "end_time": 11.0,
      "style": "Professional and engaging"
    }}
  ]
}}"""


async def generate_storyboard(
    transcript: dict,
    is_video: bool = True,
    creative_brief: dict | None = None,
    num_screenshots: int = 0,
) -> dict:
    """Generate a storyboard from content using InsForge's AI chat endpoint."""
    if transcript.get("segments"):
        formatted = "\n".join(
            f"[{seg['start']:.1f}s - {seg['end']:.1f}s] {seg['text']}"
            for seg in transcript["segments"]
        )
    else:
        formatted = transcript.get("text", "")

    log.info("[Storyboard] Sending %d chars to InsForge AI...", len(formatted))
    start = time.time()

    content_type = "raw screen recording transcript" if is_video else "website content"
    user_message = f"Here is the {content_type}:\n\n{formatted}\n\n"

    # Inject creative brief context
    if creative_brief:
        brief_parts = []
        if creative_brief.get("product_name"):
            brief_parts.append(f"- Product name: {creative_brief['product_name']}")
        if creative_brief.get("product_description"):
            brief_parts.append(f"- Description: {creative_brief['product_description']}")
        if creative_brief.get("target_audience"):
            brief_parts.append(f"- Target audience: {creative_brief['target_audience']}")
        if creative_brief.get("cta_text"):
            brief_parts.append(f"- CTA: {creative_brief['cta_text']}")
        if creative_brief.get("key_stats"):
            stats = ", ".join(creative_brief["key_stats"])
            brief_parts.append(f"- Key stats/metrics: {stats}")
        if creative_brief.get("customer_quotes"):
            for i, q in enumerate(creative_brief["customer_quotes"], 1):
                brief_parts.append(f'- Customer quote {i}: "{q}"')

        if brief_parts:
            user_message += "CREATIVE BRIEF:\n" + "\n".join(brief_parts) + "\n\n"

        if creative_brief.get("product_name"):
            user_message += f'Use "{creative_brief["product_name"]}" on the opening title card.\n'
        if creative_brief.get("cta_text"):
            user_message += f'Use "{creative_brief["cta_text"]}" on the closing CTA title card.\n'
        if creative_brief.get("key_stats"):
            user_message += "Use the key stats for stat_big caption scenes.\n"
        if creative_brief.get("customer_quotes"):
            user_message += "Use the customer quotes for testimonial title_card scenes.\n"

    user_message += (
        "\nRemember: NO AI video generation. Every image_scene needs an asset_description "
        "telling the user what image to upload. Generate 3-5 narration_segments for voiceover.\n"
        "\nGenerate the storyboard JSON now."
    )

    system_prompt = build_system_prompt()

    try:
        async with httpx.AsyncClient(timeout=120.0) as client:
            resp = await client.post(
                f"{INSFORGE_BASE_URL.rstrip('/')}/api/ai/chat/completion",
                headers={
                    "Authorization": f"Bearer {INSFORGE_API_KEY}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": "claude-sonnet-4-20250514",
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_message},
                    ],
                },
            )
            if not resp.is_success:
                log.error("[Storyboard] InsForge AI HTTP %d: %s", resp.status_code, resp.text[:300])
            resp.raise_for_status()
            data = resp.json()

        elapsed = time.time() - start
        log.info("[Storyboard] AI response received in %.1fs", elapsed)

        # Extract response text (InsForge returns {"text": "..."})
        response_text = data.get("text", "")
        if not response_text and isinstance(data.get("choices"), list):
            response_text = data["choices"][0].get("message", {}).get("content", "")
        if not response_text and isinstance(data.get("data"), dict):
            response_text = data["data"].get("content", "")

        response_text = response_text.strip()

        # Strip markdown code fences if present
        if response_text.startswith("```"):
            lines = response_text.split("\n")
            lines = [l for l in lines if not l.strip().startswith("```")]
            response_text = "\n".join(lines).strip()

        log.info("[Storyboard] Extracted %d chars of JSON", len(response_text))

        # Parse and validate
        storyboard_data = json.loads(response_text)
        _post_process(storyboard_data)

        storyboard = Storyboard(**storyboard_data)
        log.info("[Storyboard] Validated: '%s' (template=%s) with %d scenes, %d narration segments",
                 storyboard.title, storyboard.template_id, len(storyboard.scenes),
                 len(storyboard.narration_segments))
        return storyboard.model_dump()

    except json.JSONDecodeError as e:
        log.error("[Storyboard] JSON parse error: %s. Response text: %s", e, response_text[:300])
        raise
    except Exception as e:
        elapsed = time.time() - start
        log.error("[Storyboard] Failed after %.1fs: %s", elapsed, e)
        raise


def _post_process(storyboard_data: dict) -> None:
    """Fix up the storyboard data after AI generation."""
    for scene in storyboard_data.get("scenes", []):
        # Ensure caption_text exists
        if not scene.get("caption_text"):
            scene["caption_text"] = ""

        # Default caption_style
        if not scene.get("caption_style"):
            scene["caption_style"] = "title_card" if scene.get("type") == "title_card" else "bottom_third"

        # Default transition
        if not scene.get("transition"):
            scene["transition"] = "cut"

        # Ensure valid source
        if scene.get("source") not in ("original", "generated", "user_asset"):
            scene["source"] = "user_asset" if scene.get("type") == "image_scene" else "generated"

        # Ensure valid type — convert old types
        if scene.get("type") in ("voiceover_with_broll", "voiceover_only"):
            scene["type"] = "title_card"

        # Ensure image_scene has asset_description
        if scene.get("type") == "image_scene" and not scene.get("asset_description"):
            scene["asset_description"] = "Screenshot of your product"

    # Ensure narration_segments exists
    if "narration_segments" not in storyboard_data:
        storyboard_data["narration_segments"] = []


async def generate_fallback_storyboard(transcript: dict) -> dict:
    """Heuristic storyboard if AI endpoint is unavailable."""
    log.info("[Storyboard] Using fallback heuristic storyboard")
    text = transcript.get("text", "")
    sentences = [s.strip() for s in text.split(".") if s.strip()]

    scenes = []
    current_time = 0.0

    # Scene 1: Hook title card
    hook_caption = " ".join((sentences[0] if sentences else "Discover something amazing").split()[:5])
    scenes.append({
        "scene_number": 1, "start_time": 0.0, "end_time": 3.0,
        "type": "title_card", "caption_text": hook_caption, "caption_style": "title_card",
        "asset_description": None, "asset_index": None,
        "trim_from": None, "trim_to": None, "source": "generated", "transition": "cut",
    })
    current_time = 3.0

    # Middle scenes: alternate title cards and image scenes
    mid_sentences = sentences[1:-1] if len(sentences) > 2 else sentences[1:]
    for i, sentence in enumerate(mid_sentences[:8]):
        caption = " ".join(sentence.split()[:5])
        if i % 2 == 0:
            scenes.append({
                "scene_number": len(scenes) + 1, "start_time": current_time,
                "end_time": current_time + 3.0,
                "type": "image_scene", "caption_text": caption, "caption_style": "bottom_third",
                "asset_description": f"Screenshot showing: {caption}",
                "asset_index": None, "trim_from": None, "trim_to": None,
                "source": "user_asset", "transition": "cut",
            })
            current_time += 3.0
        else:
            scenes.append({
                "scene_number": len(scenes) + 1, "start_time": current_time,
                "end_time": current_time + 2.0,
                "type": "title_card", "caption_text": caption, "caption_style": "title_card",
                "asset_description": None, "asset_index": None,
                "trim_from": None, "trim_to": None, "source": "generated", "transition": "cut",
            })
            current_time += 2.0

    # CTA title card
    remaining = max(60.0 - current_time, 3.0)
    scenes.append({
        "scene_number": len(scenes) + 1, "start_time": current_time,
        "end_time": current_time + remaining,
        "type": "title_card", "caption_text": "Try It Free Today", "caption_style": "title_card",
        "asset_description": None, "asset_index": None,
        "trim_from": None, "trim_to": None, "source": "generated", "transition": "crossfade",
    })

    # Narration segments (2 segments covering the middle)
    narration_segments = []
    if len(sentences) > 1:
        mid_text = ". ".join(sentences[1:3]) + "."
        narration_segments.append({
            "segment_id": 1, "text": mid_text,
            "start_time": 3.0, "end_time": 15.0,
            "style": "Professional and engaging",
        })
    if len(sentences) > 3:
        late_text = ". ".join(sentences[3:5]) + "."
        narration_segments.append({
            "segment_id": 2, "text": late_text,
            "start_time": 20.0, "end_time": 35.0,
            "style": "Confident and warm",
        })

    log.info("[Storyboard] Fallback generated %d scenes, %d narration segments",
             len(scenes), len(narration_segments))
    return {
        "title": "Product Demo",
        "template_id": "product_showcase",
        "duration_target": 60,
        "asset_recommendations": [],
        "scenes": scenes,
        "narration_segments": narration_segments,
    }
