import json
import logging
import time
import httpx
from config import TINYFISH_API_KEY

log = logging.getLogger("tinyfish")

TINYFISH_URL = "https://agent.tinyfish.ai/v1/automation/run-sse"


async def scrape_url_to_markdown(url: str) -> str:
    """Scrape a website URL and return content using TinyFish AI."""
    log.info("[Scrape] Starting scrape for: %s", url)
    start = time.time()
    try:
        async with httpx.AsyncClient(timeout=120.0) as client:
            async with client.stream(
                "POST",
                TINYFISH_URL,
                headers={
                    "X-API-Key": TINYFISH_API_KEY,
                    "Content-Type": "application/json",
                },
                json={
                    "url": url,
                    "goal": (
                        "Extract all visible text content from this webpage. "
                        "Include headings, paragraphs, feature descriptions, "
                        "pricing, testimonials, and any other marketing copy. "
                        "Return the full text content."
                    ),
                },
            ) as resp:
                resp.raise_for_status()
                result_text = ""
                async for line in resp.aiter_lines():
                    if not line.startswith("data: "):
                        continue
                    try:
                        event = json.loads(line[6:])
                    except json.JSONDecodeError:
                        continue
                    event_type = event.get("type", "")
                    if event_type == "COMPLETE":
                        result_json = event.get("resultJson")
                        if isinstance(result_json, str):
                            result_text = result_json
                        elif isinstance(result_json, dict):
                            result_text = json.dumps(result_json)
                        elif isinstance(result_json, list):
                            result_text = json.dumps(result_json)
                        else:
                            result_text = str(result_json or "")
                    elif event_type == "PROGRESS":
                        log.debug("[Scrape] Progress: %s", event.get("message", ""))

        elapsed = time.time() - start
        log.info("[Scrape] Done in %.1fs, got %d chars", elapsed, len(result_text))
        return result_text
    except httpx.HTTPStatusError as e:
        elapsed = time.time() - start
        log.error("[Scrape] HTTP %d after %.1fs: %s", e.response.status_code, elapsed, e.response.text[:200])
        raise
    except Exception as e:
        elapsed = time.time() - start
        log.error("[Scrape] Failed after %.1fs: %s", elapsed, e)
        raise
