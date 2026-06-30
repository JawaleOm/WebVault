"""Ollama HTTP client for local LLM inference."""

from typing import Optional

import httpx
from loguru import logger

from app.config import settings


class OllamaClient:
    """Client for Ollama API (local LLM runtime)."""

    def __init__(self):
        self.base_url = settings.ollama_base_url
        self.model = settings.ollama_model
        self._available: Optional[bool] = None
        self._last_check_time = 0.0

    async def is_available(self) -> bool:
        """Check if Ollama is running and the model is available."""
        import time

        now = time.time()
        if self._available is None or not self._available:
            if self._last_check_time + 10.0 < now:
                self._last_check_time = now
                try:
                    async with httpx.AsyncClient(timeout=3.0) as client:
                        response = await client.get(f"{self.base_url}/api/tags")
                        self._available = response.status_code == 200
                except Exception:
                    self._available = False
        return self._available or False

    def is_available_sync(self) -> bool:
        """Synchronous availability check for Celery workers."""
        try:
            with httpx.Client(timeout=5.0) as client:
                response = client.get(f"{self.base_url}/api/tags")
                return response.status_code == 200
        except Exception:
            return False

    def generate_sync(
        self, prompt: str, system: str = "", max_tokens: int = 500
    ) -> Optional[str]:
        """Synchronous text generation for Celery workers."""
        try:
            with httpx.Client(timeout=120.0) as client:
                payload = {
                    "model": self.model,
                    "prompt": prompt,
                    "system": system,
                    "stream": False,
                    "options": {
                        "num_predict": max_tokens,
                        "temperature": 0.3,
                    },
                }
                response = client.post(f"{self.base_url}/api/generate", json=payload)
                if response.status_code == 200:
                    data = response.json()
                    return data.get("response", "").strip()
                else:
                    logger.error(
                        f"Ollama error: {response.status_code} - {response.text}"
                    )
                    return None
        except Exception as e:
            logger.error(f"Ollama generate failed: {e}")
            return None

    async def generate(
        self, prompt: str, system: str = "", max_tokens: int = 500
    ) -> Optional[str]:
        """Async text generation."""
        try:
            async with httpx.AsyncClient(timeout=120.0) as client:
                payload = {
                    "model": self.model,
                    "prompt": prompt,
                    "system": system,
                    "stream": False,
                    "options": {
                        "num_predict": max_tokens,
                        "temperature": 0.3,
                    },
                }
                response = await client.post(
                    f"{self.base_url}/api/generate", json=payload
                )
                if response.status_code == 200:
                    data = response.json()
                    return data.get("response", "").strip()
                return None
        except Exception as e:
            logger.error(f"Ollama async generate failed: {e}")
            return None


ollama_client = OllamaClient()
