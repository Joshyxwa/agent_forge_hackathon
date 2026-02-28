import logging
import time
import httpx
from config import BRIGHTDATA_API_KEY, BRIGHTDATA_ZONE

log = logging.getLogger("brightdata")


async def scrape_url_to_markdown(url: str) -> str:
    """Scrape a website URL and return clean markdown content using Bright Data."""
    log.info("[Scrape] Starting scrape for: %s (zone=%s)", url, BRIGHTDATA_ZONE)
    start = time.time()
    try:
        async with httpx.AsyncClient(timeout=120.0) as client:
            resp = await client.post(
                "https://api.brightdata.com/request",
                headers={
                    "Authorization": f"Bearer {BRIGHTDATA_API_KEY}",
                    "Content-Type": "application/json",
                },
                json={
                    "url": url,
                    "zone": BRIGHTDATA_ZONE,
                    "format": "raw",
                    "data_format": "markdown",
                },
            )
            resp.raise_for_status()
            content = resp.text
            elapsed = time.time() - start
            log.info("[Scrape] Done in %.1fs, got %d chars", elapsed, len(content))
            return content
    except httpx.HTTPStatusError as e:
        elapsed = time.time() - start
        log.error("[Scrape] HTTP %d after %.1fs: %s", e.response.status_code, elapsed, e.response.text[:200])
        raise
    except Exception as e:
        elapsed = time.time() - start
        log.error("[Scrape] Failed after %.1fs: %s", elapsed, e)
        raise
