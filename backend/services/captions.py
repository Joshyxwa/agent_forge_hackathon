"""Caption rendering system using Pillow.

Renders bold text overlays as transparent PNG images, then returns
MoviePy ImageClips ready for compositing onto video scenes.
"""

from __future__ import annotations

import os
import tempfile
import textwrap

from PIL import Image, ImageDraw, ImageFont
from moviepy import ImageClip

# Resolve font paths relative to this file
_ASSETS_DIR = os.path.join(os.path.dirname(__file__), "..", "assets", "fonts")
_FONT_BOLD = os.path.join(_ASSETS_DIR, "Inter-Bold.ttf")
_FONT_REGULAR = os.path.join(_ASSETS_DIR, "Inter-Regular.ttf")

# Render at 2x for crisp anti-aliased text, then downscale
RENDER_SCALE = 2

# Brand accent color
ACCENT_COLOR = (124, 58, 237)  # #7c3aed
ACCENT_LIGHT = (167, 139, 250)  # #a78bfa


def _load_font(bold: bool = True, size: int = 60) -> ImageFont.FreeTypeFont:
    """Load Inter font at the given size, with fallback to default."""
    path = _FONT_BOLD if bold else _FONT_REGULAR
    try:
        return ImageFont.truetype(path, size)
    except (OSError, IOError):
        return ImageFont.load_default()


def _wrap_text(text: str, font: ImageFont.FreeTypeFont, max_width: int) -> list[str]:
    """Word-wrap text to fit within max_width pixels."""
    words = text.split()
    lines = []
    current_line = ""

    for word in words:
        test_line = f"{current_line} {word}".strip()
        bbox = font.getbbox(test_line)
        line_width = bbox[2] - bbox[0]
        if line_width <= max_width:
            current_line = test_line
        else:
            if current_line:
                lines.append(current_line)
            current_line = word

    if current_line:
        lines.append(current_line)

    return lines or [text]


def _draw_rounded_rect(draw: ImageDraw.Draw, xy: tuple, radius: int, fill: tuple):
    """Draw a rounded rectangle."""
    x0, y0, x1, y1 = xy
    draw.rounded_rectangle(xy, radius=radius, fill=fill)


def render_caption_image(
    text: str,
    style: str = "bottom_third",
    width: int = 720,
    height: int = 1280,
    colors: dict | None = None,
    logo_path: str | None = None,
) -> str:
    """Render caption text to a transparent PNG.

    Args:
        text: The caption text to render.
        style: One of bottom_third, full_center, title_card, side_callout, stat_big.
        width: Target video width (before render scaling).
        height: Target video height (before render scaling).
        colors: Optional color overrides.
        logo_path: Optional path to a logo image (used for title_card style).

    Returns:
        Path to the rendered PNG file.
    """
    rw = width * RENDER_SCALE
    rh = height * RENDER_SCALE

    if style == "title_card":
        # Full opaque background with gradient-like dark theme
        img = Image.new("RGBA", (rw, rh), (10, 10, 18, 255))
    else:
        # Transparent overlay
        img = Image.new("RGBA", (rw, rh), (0, 0, 0, 0))

    draw = ImageDraw.Draw(img)

    text_color = colors.get("text", (255, 255, 255)) if colors else (255, 255, 255)
    accent = colors.get("accent", ACCENT_COLOR) if colors else ACCENT_COLOR

    if style == "bottom_third":
        _render_bottom_third(draw, text, rw, rh, text_color)
    elif style == "title_card":
        _render_title_card(draw, img, text, rw, rh, text_color, accent, logo_path)
    elif style == "full_center":
        _render_full_center(draw, text, rw, rh, text_color)
    elif style == "side_callout":
        _render_side_callout(draw, text, rw, rh, text_color, accent)
    elif style == "stat_big":
        _render_stat_big(draw, text, rw, rh, text_color, accent)
    else:
        _render_bottom_third(draw, text, rw, rh, text_color)

    # Downscale from 2x to target resolution
    img = img.resize((width, height), Image.LANCZOS)

    path = tempfile.mktemp(suffix=".png", prefix="caption_")
    img.save(path, "PNG")
    return path


def _render_bottom_third(draw: ImageDraw.Draw, text: str, w: int, h: int, text_color: tuple):
    """White bold text in a semi-transparent dark pill at bottom of frame."""
    font_size = int(w * 0.07)  # ~7% of width
    font = _load_font(bold=True, size=font_size)

    max_text_width = int(w * 0.85)
    lines = _wrap_text(text.upper(), font, max_text_width)

    # Calculate text block height
    line_height = int(font_size * 1.3)
    block_height = line_height * len(lines)

    # Position at bottom 15% of frame
    block_y = int(h * 0.78) - block_height // 2

    # Draw pill background
    padding_x = int(w * 0.06)
    padding_y = int(font_size * 0.5)

    # Find max line width for pill sizing
    max_line_w = 0
    for line in lines:
        bbox = font.getbbox(line)
        max_line_w = max(max_line_w, bbox[2] - bbox[0])

    pill_x0 = (w - max_line_w) // 2 - padding_x
    pill_y0 = block_y - padding_y
    pill_x1 = (w + max_line_w) // 2 + padding_x
    pill_y1 = block_y + block_height + padding_y

    _draw_rounded_rect(draw, (pill_x0, pill_y0, pill_x1, pill_y1),
                       radius=int(font_size * 0.4), fill=(0, 0, 0, 170))

    # Draw text lines centered
    for i, line in enumerate(lines):
        bbox = font.getbbox(line)
        line_w = bbox[2] - bbox[0]
        x = (w - line_w) // 2
        y = block_y + i * line_height
        # Text shadow
        draw.text((x + 3, y + 3), line, font=font, fill=(0, 0, 0, 200))
        draw.text((x, y), line, font=font, fill=text_color)


def _render_title_card(draw: ImageDraw.Draw, img: Image.Image, text: str, w: int, h: int,
                       text_color: tuple, accent: tuple, logo_path: str | None = None):
    """Full-frame title card with centered text on dark background, optional logo."""
    # Render logo if provided
    logo_bottom_y = int(h * 0.42)
    if logo_path:
        try:
            logo_img = Image.open(logo_path).convert("RGBA")
            # Resize logo to ~20% of frame width, maintain aspect ratio
            max_logo_w = int(w * 0.20)
            max_logo_h = int(h * 0.08)
            logo_img.thumbnail((max_logo_w, max_logo_h), Image.LANCZOS)
            logo_x = (w - logo_img.width) // 2
            logo_y = int(h * 0.35)
            img.paste(logo_img, (logo_x, logo_y), logo_img)
            logo_bottom_y = logo_y + logo_img.height + int(h * 0.02)
        except Exception:
            pass  # Skip logo on error

    # Draw subtle accent line below logo (or at default position)
    line_w = int(w * 0.15)
    line_x = (w - line_w) // 2
    draw.rounded_rectangle(
        (line_x, logo_bottom_y, line_x + line_w, logo_bottom_y + 6),
        radius=3, fill=accent + (200,)
    )

    # Main title text
    font_size = int(w * 0.10)
    font = _load_font(bold=True, size=font_size)

    max_text_width = int(w * 0.80)
    lines = _wrap_text(text.upper(), font, max_text_width)

    line_height = int(font_size * 1.25)
    block_height = line_height * len(lines)
    block_y = logo_bottom_y + int(h * 0.03)

    for i, line in enumerate(lines):
        bbox = font.getbbox(line)
        line_w_px = bbox[2] - bbox[0]
        x = (w - line_w_px) // 2
        y = block_y + i * line_height
        draw.text((x, y), line, font=font, fill=text_color)

    # Subtle bottom accent glow
    glow_y = block_y + block_height + int(font_size * 0.6)
    glow_w = int(w * 0.10)
    glow_x = (w - glow_w) // 2
    draw.rounded_rectangle(
        (glow_x, glow_y, glow_x + glow_w, glow_y + 4),
        radius=2, fill=accent + (120,)
    )


def _render_full_center(draw: ImageDraw.Draw, text: str, w: int, h: int, text_color: tuple):
    """Large bold centered text with shadow for overlay on video."""
    font_size = int(w * 0.09)
    font = _load_font(bold=True, size=font_size)

    max_text_width = int(w * 0.85)
    lines = _wrap_text(text.upper(), font, max_text_width)

    line_height = int(font_size * 1.3)
    block_height = line_height * len(lines)
    block_y = (h - block_height) // 2

    for i, line in enumerate(lines):
        bbox = font.getbbox(line)
        line_w = bbox[2] - bbox[0]
        x = (w - line_w) // 2
        y = block_y + i * line_height
        # Strong shadow for readability over video
        for offset in [(4, 4), (3, 3), (2, 2)]:
            draw.text((x + offset[0], y + offset[1]), line, font=font, fill=(0, 0, 0, 180))
        draw.text((x, y), line, font=font, fill=text_color)


def _render_side_callout(draw: ImageDraw.Draw, text: str, w: int, h: int,
                         text_color: tuple, accent: tuple):
    """Feature label with vertical accent bar on the left side."""
    font_size = int(w * 0.065)
    font = _load_font(bold=True, size=font_size)

    # Accent bar
    bar_x = int(w * 0.08)
    bar_w = int(w * 0.015)
    bar_y = int(h * 0.72)
    bar_h = int(font_size * 2.5)
    draw.rounded_rectangle(
        (bar_x, bar_y, bar_x + bar_w, bar_y + bar_h),
        radius=int(bar_w // 2), fill=accent + (230,)
    )

    # Text next to bar
    text_x = bar_x + bar_w + int(w * 0.04)
    max_text_width = int(w * 0.75)
    lines = _wrap_text(text.upper(), font, max_text_width)

    line_height = int(font_size * 1.3)
    block_height = line_height * len(lines)
    text_y = bar_y + (bar_h - block_height) // 2

    # Background for readability
    padding = int(font_size * 0.3)
    max_line_w = 0
    for line in lines:
        bbox = font.getbbox(line)
        max_line_w = max(max_line_w, bbox[2] - bbox[0])

    _draw_rounded_rect(
        draw,
        (text_x - padding, text_y - padding,
         text_x + max_line_w + padding, text_y + block_height + padding),
        radius=int(font_size * 0.2), fill=(0, 0, 0, 140)
    )

    for i, line in enumerate(lines):
        y = text_y + i * line_height
        draw.text((text_x + 2, y + 2), line, font=font, fill=(0, 0, 0, 180))
        draw.text((text_x, y), line, font=font, fill=text_color)


def _render_stat_big(draw: ImageDraw.Draw, text: str, w: int, h: int,
                     text_color: tuple, accent: tuple):
    """Huge stat number centered with descriptive text below.

    Text format: "NUMBER | description" e.g. "10,000+ | teams trust us"
    If no pipe separator, renders the whole text as the big number.
    """
    if "|" in text:
        parts = text.split("|", 1)
        big_text = parts[0].strip()
        small_text = parts[1].strip()
    else:
        big_text = text
        small_text = ""

    # Big number
    big_font_size = int(w * 0.18)
    big_font = _load_font(bold=True, size=big_font_size)
    big_bbox = big_font.getbbox(big_text)
    big_w = big_bbox[2] - big_bbox[0]
    big_h_px = big_bbox[3] - big_bbox[1]
    big_x = (w - big_w) // 2
    big_y = int(h * 0.40)

    # Shadow
    draw.text((big_x + 4, big_y + 4), big_text, font=big_font, fill=(0, 0, 0, 180))
    draw.text((big_x, big_y), big_text, font=big_font, fill=accent + (255,))

    # Small description
    if small_text:
        small_font_size = int(w * 0.05)
        small_font = _load_font(bold=False, size=small_font_size)
        small_bbox = small_font.getbbox(small_text.upper())
        small_w = small_bbox[2] - small_bbox[0]
        small_x = (w - small_w) // 2
        small_y = big_y + big_h_px + int(w * 0.05)
        draw.text((small_x + 2, small_y + 2), small_text.upper(),
                  font=small_font, fill=(0, 0, 0, 160))
        draw.text((small_x, small_y), small_text.upper(),
                  font=small_font, fill=text_color)


def create_caption_clip(
    text: str,
    duration: float,
    style: str = "bottom_third",
    width: int = 720,
    height: int = 1280,
    colors: dict | None = None,
) -> ImageClip:
    """Create a transparent MoviePy ImageClip with rendered caption text.

    Returns an ImageClip ready for compositing via CompositeVideoClip.
    """
    png_path = render_caption_image(text, style, width=width, height=height, colors=colors)
    clip = ImageClip(png_path, duration=duration, transparent=True)
    return clip
