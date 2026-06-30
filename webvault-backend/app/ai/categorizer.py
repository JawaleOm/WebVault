"""AI Categorizer – classifies page content into categories."""

from typing import Optional

from loguru import logger

from app.ai.ollama_client import ollama_client

CATEGORIES = [
    "blog",
    "product",
    "documentation",
    "contact",
    "about",
    "news",
    "portfolio",
    "services",
    "pricing",
    "legal",
    "faq",
    "support",
    "careers",
    "events",
    "education",
    "media",
    "landing",
    "error",
    "other",
]


class Categorizer:
    """Categorize page content using LLM."""

    SYSTEM_PROMPT = (
        "You are a web page categorizer. Given a page title and content excerpt, "
        "classify it into exactly ONE of these categories: "
        f"{', '.join(CATEGORIES)}. "
        "Respond with only the category name, nothing else."
    )

    @staticmethod
    def categorize_sync(text: str, title: str = "") -> str:
        """Synchronous categorization for Celery workers."""
        if not text or len(text.strip()) < 20:
            return "other"

        if not ollama_client.is_available_sync():
            return Categorizer._fallback_categorize(text, title)

        prompt = f"Title: {title}\n\nContent:\n{text[:2000]}\n\nCategory:"

        result = ollama_client.generate_sync(
            prompt=prompt,
            system=Categorizer.SYSTEM_PROMPT,
            max_tokens=10,
        )

        if result:
            category = result.strip().lower().replace('"', "").replace("'", "")
            if category in CATEGORIES:
                return category

        return Categorizer._fallback_categorize(text, title)

    @staticmethod
    def _fallback_categorize(text: str, title: str = "") -> str:
        """Fallback categorization based on keyword matching."""
        combined = f"{title} {text}".lower()

        keyword_map = {
            "blog": ["blog", "article", "post", "author", "published"],
            "product": ["product", "buy", "price", "cart", "shop", "store"],
            "documentation": [
                "documentation",
                "docs",
                "api",
                "guide",
                "reference",
                "tutorial",
            ],
            "contact": ["contact", "email", "phone", "address", "reach us"],
            "about": ["about", "our team", "our story", "mission", "who we are"],
            "news": ["news", "press", "announcement", "breaking"],
            "services": ["services", "solutions", "what we do", "offering"],
            "pricing": ["pricing", "plans", "subscription", "tier"],
            "legal": ["privacy", "terms", "cookie", "gdpr", "disclaimer"],
            "faq": ["faq", "frequently asked", "questions", "help"],
            "careers": ["careers", "jobs", "hiring", "join our team"],
        }

        scores = {}
        for category, keywords in keyword_map.items():
            score = sum(1 for kw in keywords if kw in combined)
            if score > 0:
                scores[category] = score

        if scores:
            return max(scores, key=scores.get)
        return "other"
