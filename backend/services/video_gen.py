from clients import wavespeed_client


async def generate_broll(prompt: str, duration: int = 5) -> str:
    """Generate a B-roll video clip from a text prompt.

    Returns URL to the generated video file.
    """
    return await wavespeed_client.generate_video(
        prompt=prompt,
        duration=min(duration, 10),
        aspect_ratio="9:16",
    )
