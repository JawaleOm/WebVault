"""Robots.txt checker."""

from typing import Optional
from urllib.parse import urlparse
from urllib.robotparser import RobotFileParser

import httpx
from loguru import logger


class RobotsChecker:
    """Check robots.txt for crawl permissions."""

    def __init__(self, user_agent: str = "WebVaultBot/1.0"):
        self.user_agent = user_agent
        self._parsers: dict[str, Optional[RobotFileParser]] = {}

    async def fetch_robots_txt(self, url: str) -> Optional[str]:
        """Fetch robots.txt content for a domain."""
        parsed = urlparse(url)
        robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"

        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(robots_url)
                if response.status_code == 200:
                    return response.text
                return None
        except Exception as e:
            logger.warning(f"Failed to fetch robots.txt from {robots_url}: {e}")
            return None

    def parse_robots_txt(self, domain: str, robots_content: str):
        """Parse robots.txt content for a domain."""
        parser = RobotFileParser()
        parser.parse(robots_content.splitlines())
        self._parsers[domain] = parser

    def can_fetch(self, url: str) -> bool:
        """Check if URL is allowed by robots.txt."""
        domain = urlparse(url).netloc.lower()
        parser = self._parsers.get(domain)

        if parser is None:
            return True  # No robots.txt = allow all

        return parser.can_fetch(self.user_agent, url)

    def get_crawl_delay(self, url: str) -> Optional[float]:
        """Get crawl delay from robots.txt."""
        domain = urlparse(url).netloc.lower()
        parser = self._parsers.get(domain)

        if parser is None:
            return None

        try:
            delay = parser.crawl_delay(self.user_agent)
            return float(delay) if delay else None
        except Exception:
            return None
