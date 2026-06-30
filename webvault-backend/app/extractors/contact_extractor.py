"""Contact extractor – emails, phones, social links."""

import re
from typing import Dict, List

from bs4 import BeautifulSoup

from app.utils.validators import EMAIL_REGEX, PHONE_REGEX


class ContactExtractor:
    """Extract contact information from HTML."""

    SOCIAL_PATTERNS = {
        "twitter": re.compile(r"https?://(?:www\.)?(?:twitter|x)\.com/[\w]+", re.I),
        "linkedin": re.compile(
            r"https?://(?:www\.)?linkedin\.com/(?:in|company)/[\w-]+", re.I
        ),
        "facebook": re.compile(r"https?://(?:www\.)?facebook\.com/[\w.]+", re.I),
        "instagram": re.compile(r"https?://(?:www\.)?instagram\.com/[\w.]+", re.I),
        "github": re.compile(r"https?://(?:www\.)?github\.com/[\w-]+", re.I),
        "youtube": re.compile(
            r"https?://(?:www\.)?youtube\.com/(?:c/|channel/|@)[\w-]+", re.I
        ),
    }

    @staticmethod
    def extract(html: str) -> Dict[str, List[Dict]]:
        """Extract all contacts from HTML."""
        soup = BeautifulSoup(html, "lxml")

        # Remove scripts and styles
        for tag in soup(["script", "style"]):
            tag.decompose()

        text = soup.get_text(separator=" ")
        contacts = {"emails": [], "phones": [], "socials": []}

        # Extract emails
        emails = set(EMAIL_REGEX.findall(text))
        # Also check mailto: links
        for a in soup.find_all("a", href=True):
            href = a["href"]
            if href.startswith("mailto:"):
                email = href.replace("mailto:", "").split("?")[0].strip()
                if email:
                    emails.add(email)

        for email in emails:
            # Filter out common false positives
            if not email.endswith((".png", ".jpg", ".gif", ".css", ".js")):
                context = ""
                contacts["emails"].append(
                    {
                        "contact_type": "email",
                        "value": email.lower(),
                        "context": context[:255],
                    }
                )

        # Extract phones
        phones = set(PHONE_REGEX.findall(text))
        for a in soup.find_all("a", href=True):
            href = a["href"]
            if href.startswith("tel:"):
                phone = href.replace("tel:", "").strip()
                if phone:
                    phones.add(phone)

        for phone in phones:
            cleaned = re.sub(r"[^\d+]", "", phone)
            if len(cleaned) >= 7:
                contacts["phones"].append(
                    {
                        "contact_type": "phone",
                        "value": phone.strip(),
                        "context": "",
                    }
                )

        # Extract social links
        for a in soup.find_all("a", href=True):
            href = a["href"]
            for platform, pattern in ContactExtractor.SOCIAL_PATTERNS.items():
                if pattern.match(href):
                    contacts["socials"].append(
                        {
                            "contact_type": "social",
                            "value": href,
                            "context": platform,
                        }
                    )
                    break

        return contacts
