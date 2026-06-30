"""URL validator and normalizer."""

import re
from typing import Optional
from urllib.parse import urldefrag, urljoin, urlparse


class URLValidator:
    """Validates and normalizes URLs for crawling."""

    BLOCKED_EXTENSIONS = {
        ".zip",
        ".tar",
        ".gz",
        ".rar",
        ".7z",
        ".exe",
        ".dmg",
        ".iso",
        ".mp3",
        ".mp4",
        ".avi",
        ".mov",
        ".wmv",
        ".flv",
        ".mkv",
        ".doc",
        ".docx",
        ".ppt",
        ".pptx",
        ".xls",
        ".xlsx",
        ".css",
        ".js",
        ".woff",
        ".woff2",
        ".ttf",
        ".eot",
        ".svg",
        ".ico",
    }

    ALLOWED_SCHEMES = {"http", "https"}

    @staticmethod
    def is_valid(url: str) -> bool:
        """Check if URL is valid for crawling."""
        try:
            parsed = urlparse(url)
            if parsed.scheme not in URLValidator.ALLOWED_SCHEMES:
                return False
            if not parsed.netloc:
                return False
            if len(url) > 2048:
                return False
            return True
        except Exception:
            return False

    @staticmethod
    def normalize(url: str, base_url: Optional[str] = None) -> Optional[str]:
        """Normalize a URL for deduplication."""
        try:
            if base_url and not url.startswith(("http://", "https://")):
                url = urljoin(base_url, url)

            url, _ = urldefrag(url)
            parsed = urlparse(url)

            if parsed.scheme not in URLValidator.ALLOWED_SCHEMES:
                return None

            scheme = parsed.scheme.lower()
            netloc = parsed.netloc.lower()
            path = parsed.path.rstrip("/") or "/"

            # Remove default ports
            netloc = re.sub(r":80$", "", netloc)
            netloc = re.sub(r":443$", "", netloc)

            normalized = f"{scheme}://{netloc}{path}"
            if parsed.query:
                normalized += f"?{parsed.query}"

            return normalized
        except Exception:
            return None

    @staticmethod
    def should_skip(url: str) -> bool:
        """Check if URL should be skipped (blocked extension, etc.)."""
        parsed = urlparse(url)
        path = parsed.path.lower()

        for ext in URLValidator.BLOCKED_EXTENSIONS:
            if path.endswith(ext):
                return True

        # Skip anchors-only, javascript, mailto, tel
        if url.startswith(("javascript:", "mailto:", "tel:", "data:", "#")):
            return True

        return False

    @staticmethod
    def is_same_domain(url: str, base_url: str) -> bool:
        """Check if URL belongs to the same domain as base."""
        try:
            url_domain = urlparse(url).netloc.lower()
            base_domain = urlparse(base_url).netloc.lower()
            return url_domain == base_domain
        except Exception:
            return False

    @staticmethod
    def get_domain(url: str) -> str:
        """Extract domain from URL."""
        return urlparse(url).netloc.lower()

    @staticmethod
    def is_pdf_url(url: str) -> bool:
        """Check if URL points to a PDF file."""
        return urlparse(url).path.lower().endswith(".pdf")

    @staticmethod
    def is_image_url(url: str) -> bool:
        """Check if URL points to an image file."""
        image_exts = {".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp", ".tiff"}
        return any(urlparse(url).path.lower().endswith(ext) for ext in image_exts)
