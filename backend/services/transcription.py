from clients import wavespeed_client


async def transcribe(video_url: str) -> dict:
    """Transcribe video and return structured output.

    Returns:
        {
            "text": "Full transcript...",
            "segments": [{"start": 0.0, "end": 2.5, "text": "..."}]
        }
    """
    raw_output = await wavespeed_client.transcribe_video(video_url)

    outputs = raw_output.get("outputs", [])
    if not outputs:
        return {"text": "", "segments": []}

    # Whisper output is typically the first element
    result = outputs[0] if isinstance(outputs[0], dict) else {"text": outputs[0]}

    # Parse segments if available
    segments = result.get("segments", [])
    text = result.get("text", "")

    # If output is just a string (no structured segments), wrap it
    if isinstance(outputs[0], str):
        text = outputs[0]
        segments = []

    return {
        "text": text,
        "segments": [
            {
                "start": seg.get("start", 0),
                "end": seg.get("end", 0),
                "text": seg.get("text", ""),
            }
            for seg in segments
        ],
    }
