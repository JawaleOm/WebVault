"""PDF extractor – discovers and extracts text from PDF files."""

import io
from typing import Dict, List, Optional
from urllib.parse import urljoin

import httpx
from bs4 import BeautifulSoup
from loguru import logger

try:
    import pdfplumber

    HAS_PDFPLUMBER = True
except ImportError:
    HAS_PDFPLUMBER = False


class PdfExtractor:
    """Discover and extract PDF files."""

    @staticmethod
    def discover_pdfs(html: str, base_url: str) -> List[str]:
        """Find all PDF links in HTML."""
        soup = BeautifulSoup(html, "lxml")
        pdfs = set()

        for a in soup.find_all("a", href=True):
            href = a["href"]
            if href.lower().endswith(".pdf"):
                if not href.startswith(("http://", "https://")):
                    href = urljoin(base_url, href)
                pdfs.add(href)

        return list(pdfs)

    @staticmethod
    def extract_text_from_url(pdf_url: str) -> Dict:
        """Download and extract text from a PDF URL."""
        result = {
            "src_url": pdf_url,
            "file_name": pdf_url.split("/")[-1].split("?")[0],
            "extracted_text": "",
            "page_count": 0,
            "file_size_bytes": 0,
        }

        if not HAS_PDFPLUMBER:
            logger.warning("pdfplumber not installed, skipping PDF extraction")
            return result

        try:
            with httpx.Client(timeout=30.0, follow_redirects=True) as client:
                response = client.get(pdf_url)
                if response.status_code != 200:
                    return result

                result["file_size_bytes"] = len(response.content)
                pdf_bytes = io.BytesIO(response.content)

                with pdfplumber.open(pdf_bytes) as pdf:
                    result["page_count"] = len(pdf.pages)
                    text_parts = []
                    for page in pdf.pages[:100]:  # Limit to 100 pages
                        text = page.extract_text()
                        if text:
                            text_parts.append(text)

                    result["extracted_text"] = "\n\n".join(text_parts)[:200000]

        except Exception as e:
            logger.error(f"PDF extraction failed for {pdf_url}: {e}")

        return result
