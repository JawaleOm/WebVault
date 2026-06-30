"""AI Tagger – generates descriptive tags for page content."""

from typing import List

from loguru import logger

from app.ai.ollama_client import ollama_client


class Tagger:
    """Generate tags for page content using LLM."""

    SYSTEM_PROMPT = (
        "You are a content tagger. Given a page title and content, generate 3-8 "
        "relevant tags. Each tag should be 1-3 words, lowercase. "
        "Return only a comma-separated list of tags, nothing else."
    )

    @staticmethod
    def generate_tags_sync(text: str, title: str = "") -> List[str]:
        """Synchronous tag generation for Celery workers."""
        if not text or len(text.strip()) < 30:
            return []

        if not ollama_client.is_available_sync():
            return Tagger._fallback_tags(text, title)

        prompt = f"Title: {title}\n\nContent:\n{text[:2000]}\n\nTags:"

        result = ollama_client.generate_sync(
            prompt=prompt,
            system=Tagger.SYSTEM_PROMPT,
            max_tokens=100,
        )

        if result:
            tags = [t.strip().lower().strip("\"'") for t in result.split(",")]
            tags = [t for t in tags if t and len(t) < 50]
            return tags[:8]

        return Tagger._fallback_tags(text, title)

    @staticmethod
    def _fallback_tags(text: str, title: str = "") -> List[str]:
        """Fallback: extract tags from title words."""
        stopwords = {
            "the",
            "a",
            "an",
            "and",
            "or",
            "but",
            "in",
            "on",
            "at",
            "to",
            "for",
            "of",
            "with",
            "by",
            "is",
        }
        words = (title or "").lower().split()
        tags = [w for w in words if w not in stopwords and len(w) > 2]
        return tags[:5]
