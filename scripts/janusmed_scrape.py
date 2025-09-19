#!/usr/bin/env python3
from __future__ import annotations

import argparse
import asyncio
import sys
from urllib.parse import urljoin, urlparse
from pathlib import Path
import json

# Ensure project root is on sys.path when running as a script
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from janusmed_scraper.constants import INDEX_MAP, INDEX_CHARS, JANSUMED_BASE
from janusmed_scraper.crawler import Browser
from janusmed_scraper.parsers import extract_dokument_links, extract_document_box
from janusmed_scraper.storage import StoragePaths, save_document, safe_slug


def absolutize(href: str) -> str:
    if href.startswith("http://") or href.startswith("https://"):
        return href
    return urljoin(JANSUMED_BASE, href)


async def scrape_index_letter(browser: Browser, index_key: str, letter: str, out: StoragePaths, *, delay: float = 0.0, write_html: bool = True) -> list[dict]:
    index_url = f"{INDEX_MAP[index_key]}{letter}"
    res = await browser.fetch(index_url)
    if not res.success or not res.html:
        return []
    links = extract_dokument_links(res.html)
    tasks = []
    for href in links:
        doc_url = absolutize(href)
        tasks.append(scrape_document(browser, index_key, letter, doc_url, out, delay=delay, write_html=write_html))
    results = await asyncio.gather(*tasks)
    return [r for r in results if isinstance(r, dict)]


async def scrape_document(browser: Browser, index_key: str, letter: str, url: str, out: StoragePaths, *, delay: float = 0.0, write_html: bool = True) -> dict | None:
    res = await browser.fetch(url, wait_for=delay)
    if not res.success or not res.html:
        return None
    data = extract_document_box(res.html)
    parsed = urlparse(url)
    slug_source = parsed.path.rstrip("/").split("/")[-1]
    slug = safe_slug(data.get("title") or slug_source)
    payload = {
        "index": index_key,
        "letter": letter,
        "url": url,
        "title": data.get("title"),
        "content": data.get("box_text"),
    }
    # Save per-document JSON; optionally skip HTML saving by omitting box_html
    if write_html and data.get("box_html"):
        payload_with_html = {**payload, "box_html": data.get("box_html")}
        save_document(out, index_key, letter, slug, payload_with_html)
    else:
        save_document(out, index_key, letter, slug, payload)
    return payload


async def main_async(args) -> None:
    out = StoragePaths(Path(args.output))
    async with Browser() as browser:
        tasks = []
        target_indexes = list(INDEX_MAP.keys()) if args.index == "all" else [args.index]
        target_letters = INDEX_CHARS if args.letter == "all" else [args.letter]
        for idx in target_indexes:
            for letter in target_letters:
                tasks.append(scrape_index_letter(browser, idx, letter, out, delay=args.delay, write_html=(not args.no_html)))
        per_letter_results = await asyncio.gather(*tasks)
        # Flatten and optionally write aggregate JSON
        all_docs: list[dict] = []
        for docs in per_letter_results:
            if isinstance(docs, list):
                all_docs.extend(docs)
        if args.aggregate:
            agg_path = Path(args.aggregate)
            agg_path.parent.mkdir(parents=True, exist_ok=True)
            with open(agg_path, "w", encoding="utf-8") as f:
                json.dump(all_docs, f, ensure_ascii=False, indent=2)


def build_argparser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Scrape Janusmed document boxes for selected indexes and letters")
    p.add_argument("--index", choices=["all", *INDEX_MAP.keys()], default="all")
    p.add_argument("--letter", default="all", help="a-z, å, ä, ö, 0-9 or 'all'")
    p.add_argument("--output", type=str, default="data", help="Output directory root")
    p.add_argument("--delay", type=float, default=0.0, help="Wait time after navigation (seconds)")
    p.add_argument("--aggregate", type=str, default="data/janusmed_documents.json", help="Write all results to a single JSON file (array)")
    p.add_argument("--no-html", action="store_true", help="Do not save per-document HTML boxes")
    return p


def cli() -> None:
    parser = build_argparser()
    args = parser.parse_args()
    asyncio.run(main_async(args))


if __name__ == "__main__":
    cli()


