from __future__ import annotations

import asyncio
from dataclasses import dataclass
from typing import Optional

from crawl4ai import AsyncWebCrawler, CrawlerRunConfig

from .constants import USER_AGENT


@dataclass
class FetchResult:
    url: str
    success: bool
    html: str | None
    error: Optional[str] = None


class Browser:
    def __init__(self) -> None:
        self._crawler: AsyncWebCrawler | None = None

    async def __aenter__(self) -> "Browser":
        self._crawler = AsyncWebCrawler()
        await self._crawler.__aenter__()
        return self

    async def __aexit__(self, exc_type, exc, tb) -> None:
        if self._crawler is not None:
            await self._crawler.__aexit__(exc_type, exc, tb)
            self._crawler = None

    async def fetch(self, url: str, *, wait_for: float = 0.0) -> FetchResult:
        assert self._crawler is not None, "Browser context not started"
        try:
            # Use default configuration for broad compatibility with Crawl4AI 0.7.x
            result = await self._crawler.arun(url=url, config=CrawlerRunConfig())

            if result.success:
                # Prefer full html, then cleaned_html, then markdown
                html = getattr(result, "html", None) or getattr(result, "cleaned_html", None)
                if not html and getattr(result, "markdown", None):
                    html = str(result.markdown)
                return FetchResult(url=url, success=True, html=html or "")
            return FetchResult(url=url, success=False, html=None, error=getattr(result, "error_message", "unknown error"))
        except Exception as e:  # noqa: BLE001
            return FetchResult(url=url, success=False, html=None, error=str(e))


async def gather_limit(coros: list[asyncio.Future], limit: int = 8) -> list:
    semaphore = asyncio.Semaphore(limit)

    async def _sem_task(coro):
        async with semaphore:
            return await coro

    return await asyncio.gather(*[_sem_task(c) for c in coros])


