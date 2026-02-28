"""Video template definitions for different marketing objectives.

Each template defines structure, pacing, caption style, and B-roll guidance
that the storyboard AI uses to generate scene-by-scene plans.
"""

TEMPLATES = {
    "product_showcase": {
        "id": "product_showcase",
        "name": "Product Showcase",
        "description": "Hero shots with feature callouts. Best for SaaS, apps, and e-commerce product launches.",
        "recommended_assets": [
            "3-5 product screenshots showing key features and UI",
            "Product or brand logo (PNG with transparency)",
            "Short screen recording of the product in action",
        ],
        "scene_structure_hint": (
            "Structure: title_card hook (2-3s) -> voiceover_with_broll intro (3-4s) -> "
            "3-4 feature showcase pairs (each: bold caption title_card 2s + voiceover_with_broll demo 3-4s) -> "
            "results/stats voiceover_with_broll (3-4s) -> CTA title_card (2-3s). "
            "Alternate between title_card scenes with punchy feature names and voiceover_with_broll scenes showing the feature."
        ),
        "pacing": {
            "min_scene_duration": 2,
            "max_scene_duration": 5,
            "target_scene_count": "14-18",
        },
        "caption_style": "bottom_third",
        "broll_style": (
            "Product-focused visuals. Close-up UI interactions, smooth scrolling interfaces, "
            "finger tapping on screens, clean dashboard views, data flowing through modern apps. "
            "Always include camera movement (dolly, pan, or zoom). Warm professional lighting."
        ),
    },
    "problem_solution": {
        "id": "problem_solution",
        "name": "Problem to Solution",
        "description": "Pain-point narrative that builds tension then reveals your product as the solution.",
        "recommended_assets": [
            "2-4 product screenshots showing the solution",
            "Screenshot or image representing the old/painful way",
        ],
        "scene_structure_hint": (
            "Structure: hook question title_card (2-3s) -> 3-4 problem scenes voiceover_with_broll showing frustration/pain (2-3s each, FAST cuts) -> "
            "transition title_card 'There is a better way' (2s) -> "
            "3-4 solution scenes voiceover_with_broll showing the product fixing each pain point (3-4s each) -> "
            "results voiceover_with_broll (3s) -> CTA title_card (2-3s). "
            "Problem section should feel urgent and fast. Solution section should feel calm and confident."
        ),
        "pacing": {
            "min_scene_duration": 2,
            "max_scene_duration": 4,
            "target_scene_count": "14-18",
        },
        "caption_style": "full_center",
        "broll_style": (
            "Problem scenes: frustrated person at desk, error messages, loading spinners, chaotic data, "
            "tangled wires, cluttered workspace, red warning lights. Dark moody lighting. "
            "Solution scenes: clean organized interface, green checkmarks, smooth animations, "
            "satisfied user, bright natural lighting, minimalist workspace."
        ),
    },
    "feature_reel": {
        "id": "feature_reel",
        "name": "Feature Highlight Reel",
        "description": "Rapid-fire feature showcase with punchy cuts. Best for product updates and feature announcements.",
        "recommended_assets": [
            "6-8 product screenshots (one per feature)",
            "Product logo",
        ],
        "scene_structure_hint": (
            "Structure: brand title_card (2s) -> intro voiceover_with_broll (3s) -> "
            "6-8 rapid feature showcases (each: title_card with feature name 1.5-2s + voiceover_with_broll showing it 2-3s) -> "
            "summary voiceover_with_broll (3s) -> CTA title_card (2-3s). "
            "This template is ALL about speed. Keep every scene as short as possible. "
            "Each feature name should be 1-3 words max on the title_card."
        ),
        "pacing": {
            "min_scene_duration": 1.5,
            "max_scene_duration": 3,
            "target_scene_count": "18-24",
        },
        "caption_style": "full_center",
        "broll_style": (
            "Quick dynamic UI animations, screen transitions, fast typing, clicking through menus, "
            "data charts populating, notifications appearing, smooth page scrolls. "
            "High energy, bright colors, snappy camera movements."
        ),
    },
    "social_proof": {
        "id": "social_proof",
        "name": "Social Proof",
        "description": "Customer success stories and testimonials that build trust. Best for established products.",
        "recommended_assets": [
            "2-3 product screenshots showing results/dashboards",
            "Customer quotes or testimonials (text)",
            "Product logo",
        ],
        "scene_structure_hint": (
            "Structure: credibility hook title_card with big stat (2-3s) -> "
            "product intro voiceover_with_broll (3-4s) -> "
            "3-4 testimonial blocks (each: title_card with customer quote 3-4s + voiceover_with_broll expanding on result 3-4s) -> "
            "results montage voiceover_with_broll with metrics (3-4s) -> "
            "trust statement voiceover_with_broll (3s) -> CTA title_card (2-3s). "
            "Use stat_big caption style for impressive numbers. Use title_card for customer quotes with quotation marks."
        ),
        "pacing": {
            "min_scene_duration": 2,
            "max_scene_duration": 5,
            "target_scene_count": "12-16",
        },
        "caption_style": "bottom_third",
        "broll_style": (
            "Professional office environments, team collaboration, handshakes, celebrating success, "
            "dashboard with upward trending graphs, 5-star ratings, happy users looking at screens, "
            "modern workspace. Warm golden hour lighting, confident mood."
        ),
    },
    "before_after": {
        "id": "before_after",
        "name": "Before / After",
        "description": "Side-by-side transformation showcase. Best for tools that visibly change workflows.",
        "recommended_assets": [
            "3-6 screenshots showing before and after states",
            "Demo video showing the transformation",
        ],
        "scene_structure_hint": (
            "Structure: title_card 'Before vs After' (2s) -> "
            "3 'Before' pairs (each: title_card 'Before: [pain point]' 1.5-2s + voiceover_with_broll showing old way 3-4s) -> "
            "transition title_card with product name reveal (2s) -> "
            "3 'After' pairs (each: title_card 'After: [benefit]' 1.5-2s + voiceover_with_broll showing new way 3-4s) -> "
            "comparison recap voiceover_with_broll (3-4s) -> CTA title_card (2-3s). "
            "Before scenes should feel slow/painful. After scenes should feel fast/satisfying."
        ),
        "pacing": {
            "min_scene_duration": 1.5,
            "max_scene_duration": 4,
            "target_scene_count": "14-18",
        },
        "caption_style": "full_center",
        "broll_style": (
            "Before: cluttered spreadsheets, manual data entry, slow loading screens, "
            "messy file folders, outdated interfaces, frustrated typing. Dark flat lighting. "
            "After: clean modern dashboard, one-click automation, instant results, "
            "organized workspace, sleek interface, smooth animations. Bright vibrant lighting."
        ),
    },
}


def get_template(template_id: str) -> dict:
    """Get a template by ID, falling back to product_showcase."""
    return TEMPLATES.get(template_id, TEMPLATES["product_showcase"])


def get_all_templates() -> list[dict]:
    """Return all templates as a list."""
    return list(TEMPLATES.values())
