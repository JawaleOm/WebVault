"""Link extractor – wrapper around link_discoverer for consistency."""

from typing import Dict, List

from app.crawlers.link_discoverer import LinkDiscoverer


class LinkExtractor:
    """Extract links from HTML pages."""

    @staticmethod
    def extract(html: str, base_url: str) -> List[Dict]:
        """Extract all links with metadata."""
        return LinkDiscoverer.extract_all_links(html, base_url)
