from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass
class StoragePaths:
    root: Path

    def index_letter_dir(self, index_key: str, letter: str) -> Path:
        return self.root / index_key / letter

    def document_files(self, index_key: str, letter: str, slug: str) -> tuple[Path, Path]:
        base = self.index_letter_dir(index_key, letter)
        json_path = base / f"{slug}.json"
        html_path = base / f"{slug}.html"
        return json_path, html_path


def safe_slug(text: str) -> str:
    slug = "".join(ch if ch.isalnum() or ch in {"-", "_"} else "-" for ch in text)
    while "--" in slug:
        slug = slug.replace("--", "-")
    return slug.strip("-").lower() or "document"


def ensure_dir(path: Path) -> None:
    os.makedirs(path, exist_ok=True)


def save_document(paths: StoragePaths, index_key: str, letter: str, slug: str, payload: dict[str, Any]) -> None:
    json_path, html_path = paths.document_files(index_key, letter, slug)
    ensure_dir(json_path.parent)
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    if "box_html" in payload and isinstance(payload["box_html"], str):
        with open(html_path, "w", encoding="utf-8") as f:
            f.write(payload["box_html"]) 


