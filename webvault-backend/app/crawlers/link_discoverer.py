"""Link discoverer – extracts internal links from HTML."""

from typing import List, Set
from urllib.parse import urljoin, urlparse

from bs4 import BeautifulSoup

from app.crawlers.url_validator import URLValidator


class LinkDiscoverer:
    """Discovers and filters internal links from HTML content."""

    @staticmethod
    def discover_links(
        html: str,
        base_url: str,
        follow_external: bool = False,
    ) -> List[str]:
        """Extract all valid links from HTML content."""
        soup = BeautifulSoup(html, "lxml")
        discovered: Set[str] = set()

        for tag in soup.find_all("a", href=True):
            href = tag["href"].strip()

            if not href or href.startswith(
                ("#", "javascript:", "mailto:", "tel:", "data:")
            ):
                continue

            normalized = URLValidator.normalize(href, base_url)
            if normalized is None:
                continue

            if URLValidator.should_skip(normalized):
                continue

            if not follow_external and not URLValidator.is_same_domain(
                normalized, base_url
            ):
                continue

            discovered.add(normalized)

        return list(discovered)

    @staticmethod
    def extract_all_links(html: str, base_url: str) -> List[dict]:
        """Extract all links with metadata for the links table."""
        soup = BeautifulSoup(html, "lxml")
        links = []

        for tag in soup.find_all("a", href=True):
            href = tag["href"].strip()
            if not href:
                continue

            normalized = URLValidator.normalize(href, base_url) or href
            anchor_text = (
                tag.get_text(strip=True)[:500] if tag.get_text(strip=True) else None
            )
            is_internal = (
                URLValidator.is_same_domain(normalized, base_url)
                if normalized.startswith("http")
                else True
            )

            # Determine link type
            if href.startswith("mailto:"):
                link_type = "mailto"
            elif href.startswith("tel:"):
                link_type = "tel"
            elif URLValidator.is_pdf_url(normalized):
                link_type = "pdf"
            elif URLValidator.is_image_url(normalized):
                link_type = "image"
            elif is_internal:
                link_type = "internal"
            else:
                link_type = "external"

            links.append(
                {
                    "href": normalized,
                    "anchor_text": anchor_text,
                    "is_internal": is_internal,
                    "link_type": link_type,
                }
            )

        return links
