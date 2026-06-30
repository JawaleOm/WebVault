"""Playwright-based headless browser crawler."""

import time
from typing import Optional, Tuple

from loguru import logger

try:
    from playwright.sync_api import Browser
    from playwright.sync_api import Page as PlaywrightPage
    from playwright.sync_api import sync_playwright

    HAS_PLAYWRIGHT = True
except ImportError:
    HAS_PLAYWRIGHT = False

import httpx


class PlaywrightCrawler:
    """Headless browser crawler using Playwright with httpx fallback."""

    def __init__(self, user_agent: str = "WebVaultBot/1.0"):
        self.user_agent = user_agent
        self._browser: Optional[object] = None
        self._playwright: Optional[object] = None

    def start(self):
        """Start the Playwright browser."""
        if not HAS_PLAYWRIGHT:
            logger.warning("Playwright not available, using httpx fallback")
            return

        try:
            self._playwright = sync_playwright().start()
            self._browser = self._playwright.chromium.launch(
                headless=True,
                args=[
                    "--no-sandbox",
                    "--disable-setuid-sandbox",
                    "--disable-dev-shm-usage",
                    "--disable-gpu",
                ],
            )
            logger.info("Playwright browser started")
        except Exception as e:
            logger.warning(f"Failed to start Playwright: {e}. Using httpx fallback.")
            self._browser = None

    def stop(self):
        """Stop the browser."""
        try:
            if self._browser:
                self._browser.close()
            if self._playwright:
                self._playwright.stop()
        except Exception:
            pass
        self._browser = None
        self._playwright = None

    def fetch_page(self, url: str, timeout: int = 30000) -> Tuple[str, int, int, int]:
        """
        Fetch a page and return (html, status_code, load_time_ms, page_size_bytes).
        Falls back to httpx if Playwright is unavailable.
        """
        if self._browser and HAS_PLAYWRIGHT:
            return self._fetch_with_playwright(url, timeout)
        return self._fetch_with_httpx(url)

    def _fetch_with_playwright(
        self, url: str, timeout: int
    ) -> Tuple[str, int, int, int]:
        """Fetch using Playwright headless browser."""
        page = None
        try:
            context = self._browser.new_context(
                user_agent=self.user_agent,
                viewport={"width": 1280, "height": 720},
                java_script_enabled=True,
            )
            page = context.new_page()

            start_time = time.time()
            response = page.goto(url, wait_until="domcontentloaded", timeout=timeout)
            load_time_ms = int((time.time() - start_time) * 1000)

            # Wait a bit for dynamic content
            page.wait_for_timeout(1000)

            html = page.content()
            status_code = response.status if response else 0
            page_size = len(html.encode("utf-8"))

            return html, status_code, load_time_ms, page_size
        except Exception as e:
            logger.error(f"Playwright fetch failed for {url}: {e}")
            raise
        finally:
            if page:
                try:
                    page.close()
                except Exception:
                    pass

    def _fetch_with_httpx(self, url: str) -> Tuple[str, int, int, int]:
        """Fallback fetch using httpx."""
        try:
            start_time = time.time()
            with httpx.Client(
                timeout=30.0,
                follow_redirects=True,
                headers={"User-Agent": self.user_agent},
            ) as client:
                response = client.get(url)
                load_time_ms = int((time.time() - start_time) * 1000)
                html = response.text
                return (
                    html,
                    response.status_code,
                    load_time_ms,
                    len(html.encode("utf-8")),
                )
        except Exception as e:
            logger.error(f"httpx fetch failed for {url}: {e}")
            raise
