from __future__ import annotations

import logging
import httpx
from config import INSFORGE_BASE_URL, INSFORGE_API_KEY, INSFORGE_BUCKET_NAME

log = logging.getLogger("insforge")


class InsForgeClient:
    def __init__(self):
        self.base_url = INSFORGE_BASE_URL.rstrip("/")
        self.headers = {
            "Authorization": f"Bearer {INSFORGE_API_KEY}",
            "Content-Type": "application/json",
        }
        self.bucket = INSFORGE_BUCKET_NAME

    def _client(self) -> httpx.AsyncClient:
        return httpx.AsyncClient(
            base_url=self.base_url,
            headers=self.headers,
            timeout=60.0,
        )

    # ── Database Operations ──

    async def create_record(self, table: str, data: dict) -> dict:
        log.info("[DB] INSERT into %s: %s", table, {k: str(v)[:60] for k, v in data.items()})
        async with self._client() as client:
            resp = await client.post(
                f"/api/database/records/{table}",
                json=[data],
                headers={**self.headers, "Prefer": "return=representation"},
            )
            if not resp.is_success:
                log.error("[DB] INSERT %s failed: HTTP %d: %s", table, resp.status_code, resp.text[:200])
            resp.raise_for_status()
            records = resp.json()
            record = records[0] if records else {}
            log.info("[DB] INSERT %s OK -> id=%s", table, record.get("id", "?"))
            return record

    async def get_record(self, table: str, record_id: str) -> dict | None:
        log.debug("[DB] GET %s id=%s", table, record_id)
        async with self._client() as client:
            resp = await client.get(
                f"/api/database/records/{table}",
                params={"id": f"eq.{record_id}", "limit": "1"},
            )
            if not resp.is_success:
                log.error("[DB] GET %s failed: HTTP %d: %s", table, resp.status_code, resp.text[:200])
            resp.raise_for_status()
            records = resp.json()
            return records[0] if records else None

    async def query_records(self, table: str, params: dict) -> list[dict]:
        log.debug("[DB] QUERY %s params=%s", table, params)
        async with self._client() as client:
            resp = await client.get(
                f"/api/database/records/{table}",
                params=params,
            )
            if not resp.is_success:
                log.error("[DB] QUERY %s failed: HTTP %d: %s", table, resp.status_code, resp.text[:200])
            resp.raise_for_status()
            return resp.json()

    async def update_record(self, table: str, record_id: str, data: dict) -> dict:
        log.info("[DB] UPDATE %s id=%s: %s", table, record_id, {k: str(v)[:60] for k, v in data.items()})
        async with self._client() as client:
            resp = await client.patch(
                f"/api/database/records/{table}",
                params={"id": f"eq.{record_id}"},
                json=data,
                headers={**self.headers, "Prefer": "return=representation"},
            )
            if not resp.is_success:
                log.error("[DB] UPDATE %s failed: HTTP %d: %s", table, resp.status_code, resp.text[:200])
            resp.raise_for_status()
            records = resp.json()
            return records[0] if records else {}

    # ── Storage Operations ──

    async def upload_file(
        self, object_key: str, file_bytes: bytes, content_type: str
    ) -> str:
        log.info("[Storage] Uploading %s (%d bytes, %s)", object_key, len(file_bytes), content_type)
        async with self._client() as client:
            # Step 1: Get upload strategy
            strategy_resp = await client.post(
                f"/api/storage/buckets/{self.bucket}/upload-strategy",
                json={
                    "filename": object_key,
                    "contentType": content_type,
                    "size": len(file_bytes),
                },
            )
            if not strategy_resp.is_success:
                log.error("[Storage] Upload strategy failed: HTTP %d: %s", strategy_resp.status_code, strategy_resp.text[:200])
            strategy_resp.raise_for_status()
            strategy = strategy_resp.json()
            log.info("[Storage] Strategy: method=%s", strategy.get("method", "direct"))

            if strategy.get("method") == "presigned":
                upload_url = strategy["uploadUrl"]
                fields = strategy.get("fields", {})
                form_data = {}
                for key, value in fields.items():
                    form_data[key] = value

                log.info("[Storage] Uploading to presigned URL: %s", upload_url[:80])
                async with httpx.AsyncClient(timeout=300.0) as s3_client:
                    resp = await s3_client.post(
                        upload_url,
                        data=form_data,
                        files={"file": (object_key, file_bytes, content_type)},
                    )
                    if not resp.is_success:
                        log.error("[Storage] S3 upload failed: HTTP %d: %s", resp.status_code, resp.text[:200])
                    resp.raise_for_status()

                if strategy.get("confirmRequired"):
                    log.info("[Storage] Confirming upload...")
                    confirm_resp = await client.post(
                        f"/api/storage/buckets/{self.bucket}/objects/{object_key}/confirm-upload",
                        json={"size": len(file_bytes)},
                    )
                    if not confirm_resp.is_success:
                        log.error("[Storage] Confirm failed: HTTP %d: %s", confirm_resp.status_code, confirm_resp.text[:200])
                    confirm_resp.raise_for_status()
            else:
                resp = await client.put(
                    f"/api/storage/buckets/{self.bucket}/objects/{object_key}",
                    content=file_bytes,
                    headers={
                        **self.headers,
                        "Content-Type": content_type,
                    },
                )
                if not resp.is_success:
                    log.error("[Storage] Direct upload failed: HTTP %d: %s", resp.status_code, resp.text[:200])
                resp.raise_for_status()

            url = f"{self.base_url}/api/storage/buckets/{self.bucket}/objects/{object_key}"
            log.info("[Storage] Upload complete -> %s", url[:80])
            return url

    async def get_download_url(self, object_key: str) -> str:
        async with self._client() as client:
            resp = await client.post(
                f"/api/storage/buckets/{self.bucket}/objects/{object_key}/download-strategy"
            )
            resp.raise_for_status()
            data = resp.json()
            return data.get("downloadUrl", f"{self.base_url}/api/storage/buckets/{self.bucket}/objects/{object_key}")

    # ── Project Helpers ──

    async def create_project(self, name: str, url: str) -> dict:
        return await self.create_record("projects", {
            "name": name,
            "url": url,
            "status": "pending",
            "progress": 0,
        })

    async def update_project_status(
        self, project_id: str, status: str, progress: int, **extra
    ) -> dict:
        data = {"status": status, "progress": progress, **extra}
        return await self.update_record("projects", project_id, data)

    async def save_storyboard(self, project_id: str, timeline_json: dict) -> dict:
        return await self.create_record("storyboards", {
            "project_id": project_id,
            "timeline_json": timeline_json,
        })

    async def save_asset(
        self, project_id: str, asset_type: str, url: str, metadata: dict | None = None
    ) -> dict:
        return await self.create_record("assets", {
            "project_id": project_id,
            "type": asset_type,
            "url": url,
            "metadata": metadata or {},
        })

    async def get_storyboard(self, project_id: str) -> dict | None:
        records = await self.query_records("storyboards", {
            "project_id": f"eq.{project_id}",
            "order": "created_at.desc",
            "limit": "1",
        })
        return records[0] if records else None


insforge = InsForgeClient()
