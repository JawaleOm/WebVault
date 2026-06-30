"""Tests for data extraction pipeline."""

from app.extractors.text_extractor import TextExtractor
from app.extractors.contact_extractor import ContactExtractor


def test_text_extractor():
    """Test extracting text content from HTML."""
    html_content = """
    <html>
        <head><title>WebVault Test Title</title></head>
        <body>
            <h1>Main Page Heading</h1>
            <h2>Sub Heading 1</h2>
            <h2>Sub Heading 2</h2>
            <h3>Minor Heading</h3>
            <p>This is a paragraph containing some words to test word count.</p>
            <p>Another paragraph here.</p>
            <script>console.log('Should be ignored');</script>
        </body>
    </html>
    """
    results = TextExtractor.extract(html_content)
    assert results["title"] == "WebVault Test Title"
    assert results["h1_tags"] == ["Main Page Heading"]
    assert results["h2_tags"] == ["Sub Heading 1", "Sub Heading 2"]
    assert results["h3_tags"] == ["Minor Heading"]
    assert results["paragraph_count"] == 2
    assert "This is a paragraph" in results["full_text"]
    assert "Should be ignored" not in results["full_text"]
    assert results["word_count"] > 10


def test_contact_extractor():
    """Test extracting emails, phone numbers, and social media links from HTML."""
    html_content = """
    <html>
        <body>
            <p>For support, email us at support@webvault.io or info@example.com.</p>
            <p>Call our hotlines: +1-555-0199 or click to call: <a href="tel:+15550200">+1-555-0200</a></p>
            <a href="https://twitter.com/webvault_app">Twitter</a>
            <a href="https://www.linkedin.com/company/webvault">LinkedIn</a>
            <a href="mailto:contact@webvault.io">Mail Us</a>
        </body>
    </html>
    """
    results = ContactExtractor.extract(html_content)

    # Email assertions
    emails = {item["value"] for item in results["emails"]}
    assert "support@webvault.io" in emails
    assert "info@example.com" in emails
    assert "contact@webvault.io" in emails

    # Phone assertions
    phones = {item["value"] for item in results["phones"]}
    assert "+1-555-0199" in phones or "+15550200" in phones

    # Social assertions
    socials = {item["value"] for item in results["socials"]}
    assert "https://twitter.com/webvault_app" in socials
    assert "https://www.linkedin.com/company/webvault" in socials
