"""Tests for AI services."""

from unittest.mock import patch
from app.ai.summarizer import Summarizer
from app.ai.categorizer import Categorizer
from app.ai.tagger import Tagger


def test_summarizer_fallback():
    """Test summarizer fallback logic when LLM is unavailable."""
    text = "This is a long web page content. " * 30
    title = "Test Web Page Title"

    with patch("app.ai.summarizer.ollama_client.is_available_sync", return_value=False):
        summary = Summarizer.summarize_sync(text, title)
        assert summary is not None
        assert "Test Web Page Title" in summary
        assert len(summary) > 50


def test_summarizer_with_mock_llm():
    """Test summarizer with mocked LLM response."""
    text = "This is a long web page content. " * 30
    title = "Test Web Page Title"

    with patch("app.ai.summarizer.ollama_client.is_available_sync", return_value=True), \
         patch("app.ai.summarizer.ollama_client.generate_sync", return_value="This is a mock LLM generated summary."):
        summary = Summarizer.summarize_sync(text, title)
        assert summary == "This is a mock LLM generated summary."


def test_categorizer_fallback():
    """Test categorizer fallback logic based on keywords."""
    text = "Find our API documentation, guide, tutorials, and endpoint reference information."
    title = "API Reference Docs"

    with patch("app.ai.categorizer.ollama_client.is_available_sync", return_value=False):
        category = Categorizer.categorize_sync(text, title)
        assert category == "documentation"


def test_categorizer_with_mock_llm():
    """Test categorizer with mocked LLM response."""
    text = "We sell digital cameras and lenses at great prices."
    title = "Camera Shop"

    with patch("app.ai.categorizer.ollama_client.is_available_sync", return_value=True), \
         patch("app.ai.categorizer.ollama_client.generate_sync", return_value="product"):
        category = Categorizer.categorize_sync(text, title)
        assert category == "product"


def test_tagger_fallback():
    """Test tagger fallback logic based on title words."""
    text = "This page discusses building search dashboards using Next.js and FastAPI."
    title = "Search Dashboard with FastAPI"

    with patch("app.ai.tagger.ollama_client.is_available_sync", return_value=False):
        tags = Tagger.generate_tags_sync(text, title)
        assert "search" in tags
        assert "dashboard" in tags
        assert "fastapi" in tags


def test_tagger_with_mock_llm():
    """Test tagger with mocked LLM response."""
    text = "This page discusses building search dashboards using Next.js and FastAPI."
    title = "Search Dashboard with FastAPI"

    with patch("app.ai.tagger.ollama_client.is_available_sync", return_value=True), \
         patch("app.ai.tagger.ollama_client.generate_sync", return_value="search, dashboard, fastapi"):
        tags = Tagger.generate_tags_sync(text, title)
        assert tags == ["search", "dashboard", "fastapi"]
