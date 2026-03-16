"""
Chainhub Video Generation Service

Supports multiple video generation models via api.chainhub.tech:
  - Veo 3.1 Fast   (veo_3_1-fast, veo3.1-fast-components)
  - Sora-2          (sora-2-all, sora-2-characters)
  - Grok Video      (grok-3-video)

All models share the same API flow:
  1. Upload local images to catbox.moe → public URLs
  2. POST /v1/video/create  → task_id
  3. GET  /v1/video/query?id={task_id}  (poll every 5s)
  4. Download video_url → local .mp4

The payload structure differs per model but is built dynamically
from the workflow JSON config.
"""

import asyncio
import os
from pathlib import Path
from typing import Any, Dict, List, Optional

import httpx
from loguru import logger  # type: ignore

# ── Chainhub API ──────────────────────────────────────────────────────────────
_API_HOST        = "https://api.chainhub.tech"
_CREATE_ENDPOINT = "/v1/video/create"
_QUERY_ENDPOINT  = "/v1/video/query"

_POLL_INTERVAL = 5
_POLL_TIMEOUT  = 600    # 10 minutes

# Retry on transient errors
_MAX_RETRIES  = 5
_RETRY_DELAY  = 10      # doubles each retry

# catbox.moe anonymous image hosting (no key required)
_CATBOX_API_URL = "https://catbox.moe/user/api.php"

# API response statuses
_DONE_STATUSES   = {"succeed", "completed", "success"}
_FAILED_STATUSES = {"failed", "error"}


class ChainhubVideoService:
    """
    Generic async service for video generation via api.chainhub.tech.

    Builds the correct payload for each model based on the workflow config.
    Handles image upload, task creation with retry, polling, and download.

    Usage:
        svc = ChainhubVideoService(api_key="sk-...")
        path = await svc.generate(
            prompt="A girl dancing",
            local_image_paths=["photo.jpg"],
            output_path="output.mp4",
            workflow_config={"model": "sora-2-all", "orientation": "portrait", ...},
        )
    """

    def __init__(self, api_key: str):
        if not api_key or not api_key.strip():
            raise ValueError("Chainhub API key is required.")
        self.api_key = api_key.strip()

    # ── Public ────────────────────────────────────────────────────────────────

    async def generate(
        self,
        prompt: str,
        local_image_paths: List[str],
        output_path: str,
        workflow_config: Dict[str, Any],
    ) -> str:
        """
        Generate a video and save to output_path.

        Args:
            prompt             : Text description of the video.
            local_image_paths  : Local image files to use as reference.
            output_path        : Where to save the .mp4 result.
            workflow_config    : Dict from the workflow JSON (model, params, etc.)

        Returns:
            Absolute path to the downloaded video.
        """
        model = workflow_config.get("model", "unknown")
        logger.info(
            f"[Chainhub] Starting generation | model={model} | "
            f"images={len(local_image_paths)}"
        )

        # Step 1: Upload images to public CDN
        image_urls = []
        if local_image_paths:
            image_urls = await self._upload_images_to_catbox(local_image_paths)

        # Step 2: Build model-specific payload
        payload = self._build_payload(prompt, image_urls, workflow_config)

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Accept": "application/json",
            "Content-Type": "application/json",
        }

        logger.debug(f"[Chainhub] Prompt: {prompt[:120]}...")
        logger.debug(f"[Chainhub] Payload keys: {list(payload.keys())}")

        # Step 3: Submit & poll
        async with httpx.AsyncClient(timeout=httpx.Timeout(120.0)) as client:
            task_id   = await self._create_task(client, headers, payload)
            video_url = await self._poll_task(client, headers, task_id)

        # Step 4: Download
        if not video_url:
            # Fallback: try the content endpoint (Sora sometimes uses this)
            video_url = f"{_API_HOST}/v1/videos/{task_id}/content"

        local = await self._download_video(video_url, output_path, headers)
        return local

    # ── Payload builders ──────────────────────────────────────────────────────

    @staticmethod
    def _build_payload(
        prompt: str,
        image_urls: List[str],
        config: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Build the API payload from workflow config + user inputs."""
        model = config.get("model", "")

        if model.startswith("sora"):
            return ChainhubVideoService._build_sora_payload(prompt, image_urls, config)
        elif model.startswith("grok"):
            return ChainhubVideoService._build_grok_payload(prompt, image_urls, config)
        else:
            # Default: Veo-style payload
            return ChainhubVideoService._build_veo_payload(prompt, image_urls, config)

    @staticmethod
    def _build_veo_payload(prompt, image_urls, config):
        return {
            "prompt": prompt,
            "model": config.get("model", "veo_3_1-fast"),
            "images": image_urls,
            "enhance_prompt": config.get("enhance_prompt", True),
            "enable_upsample": config.get("enable_upsample", True),
            "aspect_ratio": config.get("aspect_ratio", "9:16"),
            "resolution": config.get("resolution", "720p"),
        }

    @staticmethod
    def _build_sora_payload(prompt, image_urls, config):
        payload = {
            "prompt": prompt,
            "model": config.get("model", "sora-2-all"),
            "images": image_urls,
            "orientation": config.get("orientation", "portrait"),
            "size": config.get("size", "large"),
            "duration": config.get("duration", 15),
            "watermark": config.get("watermark", False),
        }
        # Optional Sora-specific fields
        if config.get("model_type"):
            payload["model_type"] = config["model_type"]
        if config.get("character_url"):
            payload["character_url"] = config["character_url"]
            payload["character_timestamps"] = config.get("character_timestamps", "1,3")
        return payload

    @staticmethod
    def _build_grok_payload(prompt, image_urls, config):
        return {
            "prompt": prompt,
            "model": config.get("model", "grok-3-video"),
            "images": image_urls,
        }

    # ── Image upload ──────────────────────────────────────────────────────────

    async def _upload_images_to_catbox(self, local_paths: List[str]) -> List[str]:
        """Upload images to catbox.moe and return public URLs."""
        urls = []
        async with httpx.AsyncClient(timeout=httpx.Timeout(60.0)) as client:
            for path in local_paths:
                fname = Path(path).name
                logger.info(f"[Chainhub] Uploading '{fname}' to catbox.moe...")

                with open(path, "rb") as f:
                    file_data = f.read()

                suffix = Path(path).suffix.lower()
                mime = {
                    ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
                    ".png": "image/png",  ".webp": "image/webp",
                }.get(suffix, "image/jpeg")

                resp = await client.post(
                    _CATBOX_API_URL,
                    data={"reqtype": "fileupload", "userhash": ""},
                    files={"fileToUpload": (fname, file_data, mime)},
                )

                if resp.status_code != 200 or not resp.text.startswith("http"):
                    raise ValueError(
                        f"catbox.moe upload failed for '{fname}' "
                        f"(HTTP {resp.status_code}): {resp.text[:200]}"
                    )

                url = resp.text.strip()
                urls.append(url)
                logger.info(f"[Chainhub] ✅ Uploaded → {url}")

        return urls

    # ── Task creation with retry ──────────────────────────────────────────────

    async def _create_task(
        self, client: httpx.AsyncClient, headers: dict, payload: dict
    ) -> str:
        """Submit video generation task with automatic retry on transient errors."""
        url = f"{_API_HOST}{_CREATE_ENDPOINT}"
        retryable_codes = {500, 502, 503, 429}

        for attempt in range(1, _MAX_RETRIES + 1):
            logger.debug(f"[Chainhub] POST {url} (attempt {attempt}/{_MAX_RETRIES})")

            try:
                resp = await client.post(url, headers=headers, json=payload)
            except (httpx.ReadTimeout, httpx.ConnectTimeout, httpx.WriteTimeout) as exc:
                if attempt < _MAX_RETRIES:
                    delay = _RETRY_DELAY * (2 ** (attempt - 1))
                    logger.warning(
                        f"[Chainhub] Timeout on attempt {attempt} ({exc}). "
                        f"Retrying in {delay}s..."
                    )
                    await asyncio.sleep(delay)
                    continue
                raise ValueError(
                    f"Chainhub API timed out after {_MAX_RETRIES} attempts. "
                    f"Server may be overloaded. Please try again later."
                )

            if resp.status_code == 200:
                data = resp.json()
                task_id = data.get("id") or data.get("task_id")
                if not task_id:
                    raise ValueError(f"Chainhub API returned no task_id: {data}")
                logger.info(f"[Chainhub] ✅ Task created | task_id={task_id}")
                return task_id

            if resp.status_code in retryable_codes and attempt < _MAX_RETRIES:
                delay = _RETRY_DELAY * (2 ** (attempt - 1))
                logger.warning(
                    f"[Chainhub] HTTP {resp.status_code} on attempt {attempt}. "
                    f"Retrying in {delay}s..."
                )
                await asyncio.sleep(delay)
                continue

            # Non-retryable or final attempt
            raise ValueError(
                f"Chainhub API error (HTTP {resp.status_code}): {resp.text[:400]}"
            )

        raise ValueError("Chainhub API: max retries exceeded.")

    # ── Polling ───────────────────────────────────────────────────────────────

    async def _poll_task(
        self, client: httpx.AsyncClient, headers: dict, task_id: str
    ) -> Optional[str]:
        """Poll task status. Returns video URL or None if download via content endpoint."""
        poll_url = f"{_API_HOST}{_QUERY_ENDPOINT}?id={task_id}"
        elapsed = 0
        attempt = 0

        while elapsed < _POLL_TIMEOUT:
            await asyncio.sleep(_POLL_INTERVAL)
            elapsed += _POLL_INTERVAL
            attempt += 1

            try:
                resp = await client.get(poll_url, headers=headers)
                resp.raise_for_status()
                data = resp.json()
            except Exception as exc:
                logger.warning(f"[Chainhub] Poll #{attempt} error ({exc}), retrying...")
                continue

            status = data.get("status", "").lower()
            logger.debug(
                f"[Chainhub] Poll #{attempt:03d} | status={status} | elapsed={elapsed}s"
            )

            if status in _DONE_STATUSES:
                video_url = (
                    data.get("video_url")
                    or data.get("url")
                    or (data.get("result") or {}).get("url")
                )
                logger.info(f"[Chainhub] ✅ Done | url={video_url}")
                return video_url  # May be None → caller uses content endpoint

            elif status in _FAILED_STATUSES:
                err = data.get("error") or data.get("message") or str(data)
                raise ValueError(f"Chainhub generation failed: {err}")

        raise TimeoutError(
            f"Chainhub task {task_id} did not complete within {_POLL_TIMEOUT}s."
        )

    # ── Video download ────────────────────────────────────────────────────────

    async def _download_video(
        self, video_url: str, output_path: str, headers: Optional[dict] = None
    ) -> str:
        """Download video to local file. Uses auth headers if downloading via content endpoint."""
        logger.info(f"[Chainhub] Downloading video → {output_path}")
        os.makedirs(Path(output_path).parent, exist_ok=True)

        dl_headers = {}
        if headers and "/v1/videos/" in video_url:
            # Content endpoint requires auth
            dl_headers = {"Authorization": headers.get("Authorization", "")}

        async with httpx.AsyncClient(timeout=httpx.Timeout(300.0)) as client:
            resp = await client.get(video_url, headers=dl_headers)
            resp.raise_for_status()
            with open(output_path, "wb") as f:
                f.write(resp.content)

        size_mb = Path(output_path).stat().st_size / (1024 * 1024)
        logger.success(f"[Chainhub] Saved {output_path} ({size_mb:.2f} MB)")
        return output_path


# Backward compatibility alias
VeoVideoService = ChainhubVideoService
