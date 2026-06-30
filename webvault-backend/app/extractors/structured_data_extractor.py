"""Structured data extractor – JSON-LD, microdata."""

from app.extractors.metadata_extractor import MetadataExtractor


class StructuredDataExtractor:
    """Extract structured data (JSON-LD, microdata) – delegates to MetadataExtractor."""

    @staticmethod
    def extract(html: str) -> list:
        """Extract JSON-LD structured data."""
        metadata = MetadataExtractor.extract(html)
        return metadata.get("structured_data", [])
