"""Metadata extractor – extracts meta tags, OG, Twitter cards, JSON-LD."""

import json
from typing import Dict, List, Optional

from bs4 import BeautifulSoup


class MetadataExtractor:
    """Extract metadata from HTML pages."""

    @staticmethod
    def extract(html: str) -> Dict:
        """Extract all metadata from HTML head."""
        soup = BeautifulSoup(html, "lxml")

        result = {
            "meta_description": None,
            "meta_keywords": [],
            "meta_author": None,
            "meta_og_title": None,
            "meta_og_description": None,
            "meta_og_image": None,
            "meta_twitter_card": None,
            "canonical_url": None,
            "language": None,
            "structured_data": [],
        }

        # Standard meta tags
        for meta in soup.find_all("meta"):
            name = (meta.get("name") or meta.get("property") or "").lower()
            content = meta.get("content", "")

            if name == "description":
                result["meta_description"] = content[:1000]
            elif name == "keywords":
                result["meta_keywords"] = [
                    k.strip() for k in content.split(",") if k.strip()
                ][:50]
            elif name == "author":
                result["meta_author"] = content[:255]
            elif name == "og:title":
                result["meta_og_title"] = content[:500]
            elif name == "og:description":
                result["meta_og_description"] = content[:1000]
            elif name == "og:image":
                result["meta_og_image"] = content
            elif name in ("twitter:card", "twitter:title"):
                result["meta_twitter_card"] = content[:500]

        # Canonical URL
        canonical = soup.find("link", rel="canonical")
        if canonical:
            result["canonical_url"] = canonical.get("href")

        # Language
        html_tag = soup.find("html")
        if html_tag:
            result["language"] = html_tag.get("lang", "")[:10]

        # JSON-LD structured data
        for script in soup.find_all("script", type="application/ld+json"):
            try:
                data = json.loads(script.string)
                result["structured_data"].append(data)
            except (json.JSONDecodeError, TypeError):
                continue

        return result
