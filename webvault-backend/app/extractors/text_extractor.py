"""Text extractor – extracts text content from HTML."""

import re
from typing import Dict, List

from bs4 import BeautifulSoup


class TextExtractor:
    """Extract text content from HTML pages."""

    @staticmethod
    def extract(html: str) -> Dict:
        """Extract all text content from HTML."""
        soup = BeautifulSoup(html, "lxml")

        # Remove unwanted elements
        for tag in soup(["script", "style", "noscript", "iframe", "svg"]):
            tag.decompose()

        # Extract title
        title = ""
        title_tag = soup.find("title")
        if title_tag:
            title = title_tag.get_text(strip=True)

        # Extract headings
        h1_tags = [
            h.get_text(strip=True)
            for h in soup.find_all("h1")
            if h.get_text(strip=True)
        ]
        h2_tags = [
            h.get_text(strip=True)
            for h in soup.find_all("h2")
            if h.get_text(strip=True)
        ]
        h3_tags = [
            h.get_text(strip=True)
            for h in soup.find_all("h3")
            if h.get_text(strip=True)
        ]

        # Extract paragraphs
        paragraphs = [
            p.get_text(strip=True) for p in soup.find_all("p") if p.get_text(strip=True)
        ]
        paragraph_count = len(paragraphs)

        # Extract full text
        full_text = soup.get_text(separator="\n", strip=True)
        full_text = re.sub(r"\n{3,}", "\n\n", full_text)
        full_text = re.sub(r"[ \t]+", " ", full_text)

        # Word count
        words = full_text.split()
        word_count = len(words)

        return {
            "title": title,
            "h1_tags": h1_tags[:20],
            "h2_tags": h2_tags[:50],
            "h3_tags": h3_tags[:50],
            "full_text": full_text[:500000],  # Limit to 500KB
            "word_count": word_count,
            "paragraph_count": paragraph_count,
        }
