"""AI Summarizer – generates page summaries using Ollama."""

from typing import Optional

from loguru import logger

from app.ai.ollama_client import ollama_client


class Summarizer:
    """Summarize page content using local LLM."""

    SYSTEM_PROMPT = (
        "You are a concise content summarizer. Generate a clear, factual summary "
        "of the given web page content. Focus on the main topic, key points, and "
        "purpose of the page. Keep the summary under 200 words."
    )

    @staticmethod
    def summarize_sync(text: str, title: str = "") -> Optional[str]:
        """Synchronous summarization for Celery workers."""
        if not text or len(text.strip()) < 50:
            return None

        if not ollama_client.is_available_sync():
            return Summarizer._fallback_summary(text, title)

        prompt = f"Page Title: {title}\n\nContent:\n{text[:3000]}\n\nProvide a concise summary:"

        result = ollama_client.generate_sync(
            prompt=prompt,
            system=Summarizer.SYSTEM_PROMPT,
            max_tokens=300,
        )

        return result or Summarizer._fallback_summary(text, title)

    @staticmethod
    def _fallback_summary(text: str, title: str = "") -> str:
        """Fallback: first 200 words as summary when LLM is unavailable."""
        words = text.split()[:200]
        summary = " ".join(words)
        if title:
            summary = f"{title}. {summary}"
        return summary[:1000]
