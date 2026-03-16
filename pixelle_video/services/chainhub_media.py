import httpx  # type: ignore
import json
import asyncio
from loguru import logger  # type: ignore
from typing import Dict, Any, Optional

from pixelle_video.config.schema import ChainhubConfig  # type: ignore

class ChainhubMediaService:
    """
    Service for generating images/videos using Chainhub Tech API.
    Handles authentication, task submission, and asynchronous status polling.
    """
    def __init__(self, api_key: str):
        self.api_key = api_key
        
    async def __call__(self, prompt: str, **kwargs) -> str:
        """
        Generate media via Chainhub.
        
        Args:
            prompt: Text prompt for generation
            **kwargs: Additional parameters (width, height, etc)
            
        Returns:
            URL of the generated media
        """
        if not self.api_key:
            logger.error("Chainhub API key not configured")
            raise ValueError("Chainhub API key is missing. Please configure it in settings.")
            
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Accept": "application/json"
        }
        
        url = "https://generate.chainhub.tech/images/edits"
        
        # Prepare form data
        files = {
            "prompt": (None, prompt),
            "width": (None, str(kwargs.get("width", 1024))),
            "height": (None, str(kwargs.get("height", 1024))),
        }
        
        if "quality" in kwargs:
            files["quality"] = (None, str(kwargs["quality"]))
        if "orientation" in kwargs:
            files["orientation"] = (None, kwargs["orientation"])
            
        logger.info(f"Generating media with Chainhub API: {prompt[:50]}...")
        
        async with httpx.AsyncClient(timeout=30.0) as client:
            try:
                # Submit task
                logger.debug(f"Submitting job to {url}")
                response = await client.post(url, headers=headers, files=files)
                response.raise_for_status()
                
                result = response.json()
                logger.debug(f"Chainhub initial response: {result}")
                
                status = result.get("status", "").upper()
                task_id = result.get("task_id")
                image_url = None
                
                # Check if immediately completed
                if status == "COMPLETED" or status == "SUCCESS":
                    result_data = result.get("result", {})
                    if isinstance(result_data, dict) and "data" in result_data and len(result_data["data"]) > 0:
                        image_url = result_data["data"][0].get("url")
                    elif "url" in result.get("result", {}):
                        image_url = result["result"]["url"]
                    elif "data" in result and len(result["data"]) > 0:
                        image_url = result["data"][0].get("url")
                
                # Direct URL fallback
                if not image_url:
                    if "url" in result:
                        image_url = result["url"]
                    elif "image" in result:
                        image_url = result["image"]
                    elif "image_url" in result:
                        image_url = result["image_url"]
                        
                # Polling mechanism if QUEUED/PROCESSING
                if not image_url and task_id:
                    logger.info(f"Task queued. Polling task_id: {task_id}")
                    
                    # Target endpoint for polling logic (user specifically requested this one)
                    poll_url = f"https://generate.chainhub.tech/images/edits/{task_id}"
                    
                    max_retries = 200  # 200 * 3s = 600s timeout
                    poll_interval = 3.0
                    
                    for poll_attempt in range(max_retries):
                        await asyncio.sleep(poll_interval)
                        
                        logger.debug(f"Polling attempt {poll_attempt+1}/{max_retries}. Requesting {poll_url} with headers...")
                        poll_response = await client.get(poll_url, headers=headers)
                        
                        # Fallback for polling endpoint if /images/edits returns 404/405
                        if poll_response.status_code in [404, 405] and "images/edits" in poll_url:
                            logger.debug(f"Endpoint {poll_url} returned {poll_response.status_code}, falling back to /tasks/...")
                            poll_url = f"https://generate.chainhub.tech/images/edits/{task_id}"
                            poll_response = await client.get(poll_url, headers=headers)
                            
                        poll_response.raise_for_status()
                        poll_result = poll_response.json()
                        
                        current_status = poll_result.get("status", "").upper()
                        
                        if current_status == "COMPLETED" or current_status == "SUCCESS":
                            # Standard schema: {"status": "COMPLETED", "result": {"data": [{"url": "..."}]}}
                            res_data = poll_result.get("result", {})
                            if isinstance(res_data, dict) and "data" in res_data and len(res_data["data"]) > 0:
                                image_url = res_data["data"][0].get("url")
                            elif "url" in poll_result.get("result", {}):
                                image_url = poll_result["result"]["url"]
                            elif "data" in poll_result and len(poll_result["data"]) > 0:
                                image_url = poll_result["data"][0].get("url")
                                
                            if image_url:
                                logger.info(f"Task {task_id} completed successfully!")
                                break
                                
                        elif current_status in ["FAILED", "ERROR"]:
                            error_msg = poll_result.get("error") or poll_result.get("message") or "Unknown error"
                            logger.error(f"Chainhub Task Failed: {error_msg}")
                            raise ValueError(f"Generation failed: {error_msg}")
                        else:
                            # QUEUED or PROCESSING
                            logger.debug(f"Task status: {current_status}. Waiting...")
                            
                    if not image_url:
                        logger.error(f"Polling timeout after {max_retries * poll_interval} seconds. Task ID: {task_id}")
                        raise TimeoutError(f"Task {task_id} timed out. Last API response: {poll_result}")
                        
                if not image_url:
                    logger.error(f"Could not extract image URL from response: {result}")
                    raise ValueError(f"Failed to retrieve image URL from Chainhub API. API returned: {result}")
                    
                logger.success(f"Successfully generated media: {image_url}")
                return image_url
                
            except httpx.HTTPError as e:
                logger.error(f"Chainhub API HTTP error: {e}")
                raise ValueError(f"Chainhub connection error: {str(e)}")
            except Exception as e:
                logger.error(f"Chainhub media generation failed: {e}")
                raise
