"""Crawl tasks – master crawl orchestration for Celery."""

import json
import time
from datetime import datetime, timezone

from loguru import logger

from app.cache.redis_client import sync_redis_client
from app.crawlers.link_discoverer import LinkDiscoverer
from app.crawlers.playwright_crawler import PlaywrightCrawler
from app.crawlers.robots_checker import RobotsChecker
from app.crawlers.url_validator import URLValidator
from app.database import SyncSessionLocal
from app.models.crawl import Crawl
from app.models.page import Page
from celery_app import celery


@celery.task(name="app.tasks.crawl_tasks.start_crawl", bind=True)
def start_crawl(self, crawl_id: str, url: str, config: dict):
    """Master crawl task – BFS crawl of a website."""
    logger.info(f"Starting crawl {crawl_id} for {url}")

    db = SyncSessionLocal()
    crawler = PlaywrightCrawler(user_agent=config.get("user_agent", "WebVaultBot/1.0"))
    robots = RobotsChecker(user_agent=config.get("user_agent", "WebVaultBot/1.0"))

    try:
        # Update status to running
        crawl = db.query(Crawl).filter(Crawl.id == crawl_id).first()
        if not crawl:
            logger.error(f"Crawl {crawl_id} not found")
            return

        crawl.status = "running"
        crawl.started_at = datetime.now(timezone.utc)
        db.commit()

        # Start browser
        crawler.start()

        # Check robots.txt
        if config.get("respect_robots", True):
            import asyncio

            loop = asyncio.new_event_loop()
            robots_content = loop.run_until_complete(robots.fetch_robots_txt(url))
            loop.close()
            if robots_content:
                robots.parse_robots_txt(URLValidator.get_domain(url), robots_content)
                crawl.robots_txt_content = robots_content
                db.commit()

        # BFS crawl
        max_pages = config.get("max_pages", 500)
        max_depth = config.get("crawl_depth", 3)
        follow_external = config.get("follow_external_links", False)
        delay = config.get("crawl_delay", 1.0)

        queue = [(url, 0)]  # (url, depth)
        visited = set()
        visited.add(URLValidator.normalize(url) or url)

        pages_crawled = 0
        pages_failed = 0
        start_time = time.time()

        while queue and pages_crawled < max_pages:
            current_url, depth = queue.pop(0)

            if depth > max_depth:
                continue

            normalized = URLValidator.normalize(current_url) or current_url

            # Check robots.txt
            if config.get("respect_robots", True) and not robots.can_fetch(normalized):
                logger.info(f"Blocked by robots.txt: {normalized}")
                continue

            try:
                # Fetch page
                html, status_code, load_time_ms, page_size = crawler.fetch_page(
                    normalized
                )

                # Create page record
                page = Page(
                    crawl_id=crawl_id,
                    user_id=str(crawl.user_id),
                    url=normalized,
                    status_code=status_code,
                    load_time_ms=load_time_ms,
                    page_size_bytes=page_size,
                    depth=depth,
                    crawl_status="crawled",
                    crawled_at=datetime.now(timezone.utc),
                )
                db.add(page)
                db.commit()

                pages_crawled += 1

                # Trigger extraction task
                from app.tasks.extraction_tasks import extract_page_data

                extract_page_data.delay(str(page.id), str(crawl_id), normalized, html)

                # Discover new links
                if depth < max_depth:
                    new_links = LinkDiscoverer.discover_links(
                        html, url, follow_external
                    )
                    for link in new_links:
                        norm_link = URLValidator.normalize(link) or link
                        if norm_link not in visited:
                            visited.add(norm_link)
                            queue.append((norm_link, depth + 1))

                # Update progress
                elapsed = time.time() - start_time
                speed = (pages_crawled / elapsed * 60) if elapsed > 0 else 0

                crawl.pages_discovered = len(visited)
                crawl.pages_crawled = pages_crawled
                crawl.pages_failed = pages_failed
                crawl.queue_size = len(queue)
                crawl.crawl_speed_pages_per_min = round(speed, 1)
                db.commit()

                # Update Redis for real-time progress
                progress = {
                    "crawl_id": crawl_id,
                    "status": "running",
                    "pages_discovered": len(visited),
                    "pages_crawled": pages_crawled,
                    "pages_failed": pages_failed,
                    "queue_size": len(queue),
                    "crawl_speed": round(speed, 1),
                    "current_url": normalized,
                    "elapsed_seconds": int(elapsed),
                }
                sync_redis_client.set_json(
                    f"webvault:crawl:progress:{crawl_id}",
                    progress,
                    ttl=86400,
                )

                # Publish WebSocket update
                sync_redis_client.publish(
                    f"webvault:ws:channel:{crawl_id}",
                    json.dumps(progress, default=str),
                )

                # Delay between requests
                time.sleep(delay)

            except Exception as e:
                logger.error(f"Failed to crawl {normalized}: {e}")
                pages_failed += 1

                # Record failed page
                failed_page = Page(
                    crawl_id=crawl_id,
                    user_id=str(crawl.user_id),
                    url=normalized,
                    depth=depth,
                    crawl_status="failed",
                    error_message=str(e)[:1000],
                    crawled_at=datetime.now(timezone.utc),
                )
                db.add(failed_page)
                crawl.pages_failed = pages_failed
                db.commit()

        # Mark crawl as completed
        end_time = datetime.now(timezone.utc)
        crawl.status = "completed"
        crawl.completed_at = end_time
        crawl.duration_seconds = int((end_time - crawl.started_at).total_seconds())
        db.commit()

        # Trigger report generation
        from app.tasks.index_tasks import generate_report

        generate_report.delay(crawl_id)

        # Final progress update
        sync_redis_client.set_json(
            f"webvault:crawl:progress:{crawl_id}",
            {
                "crawl_id": crawl_id,
                "status": "completed",
                "pages_crawled": pages_crawled,
            },
            ttl=86400,
        )

        logger.info(
            f"Crawl {crawl_id} completed: {pages_crawled} pages, {pages_failed} failed"
        )

    except Exception as e:
        logger.error(f"Crawl {crawl_id} failed: {e}")
        try:
            crawl.status = "failed"
            crawl.error_log = [{"error": str(e)}]
            db.commit()
        except Exception:
            pass
    finally:
        crawler.stop()
        db.close()
