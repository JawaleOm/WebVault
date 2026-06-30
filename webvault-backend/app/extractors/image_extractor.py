"""Image extractor – extracts image information from HTML."""

from typing import Dict, List
from urllib.parse import urljoin

from bs4 import BeautifulSoup


class ImageExtractor:
    """Extract image data from HTML pages."""

    @staticmethod
    def extract(html: str, base_url: str) -> List[Dict]:
        """Extract all images with metadata."""
        soup = BeautifulSoup(html, "lxml")
        images = []
        seen_urls = set()

        for img in soup.find_all("img"):
            src = img.get("src") or img.get("data-src") or img.get("data-lazy-src")
            if not src:
                continue

            # Normalize URL
            if not src.startswith(("http://", "https://")):
                src = urljoin(base_url, src)

            if src in seen_urls:
                continue
            seen_urls.add(src)

            # Skip data URIs and tiny tracking pixels
            if src.startswith("data:"):
                continue

            # Extract dimensions
            width = None
            height = None
            try:
                w = img.get("width")
                h = img.get("height")
                if w and str(w).isdigit():
                    width = int(w)
                if h and str(h).isdigit():
                    height = int(h)
            except (ValueError, TypeError):
                pass

            images.append(
                {
                    "src_url": src,
                    "alt_text": img.get("alt", "")[:1000],
                    "title": img.get("title", "")[:500],
                    "width": width,
                    "height": height,
                }
            )

        # Also check for background images in style attributes
        for tag in soup.find_all(style=True):
            style = tag.get("style", "")
            if "background-image" in style:
                import re

                urls = re.findall(r'url\(["\']?(.*?)["\']?\)', style)
                for u in urls:
                    if u.startswith("data:"):
                        continue
                    if not u.startswith(("http://", "https://")):
                        u = urljoin(base_url, u)
                    if u not in seen_urls:
                        seen_urls.add(u)
                        images.append(
                            {
                                "src_url": u,
                                "alt_text": "",
                                "title": "",
                                "width": None,
                                "height": None,
                            }
                        )

        return images
