#!/usr/bin/env python3
"""Merge newly collected AI news items into data/news.js.

Usage:
    python scripts/update_news.py incoming.json
    python scripts/update_news.py incoming.json --updated-at "2026-12-01T09:00:00+08:00"

`incoming.json` may be either a JSON array of items or an object containing an
`items` array. The script keeps existing items, updates duplicates, sorts by
heat, and trims the feed to a reasonable size.
"""

from __future__ import annotations

import argparse
import json
import re
from datetime import datetime, timezone, timedelta
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "news.js"
MAX_ITEMS = 60
ASSIGNMENT_RE = re.compile(r"window\.AI_NEWS_DATA\s*=\s*(\{.*\});", re.S)


def load_data(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    match = ASSIGNMENT_RE.search(text)
    if not match:
        raise ValueError(f"Cannot parse AI_NEWS_DATA from {path}")
    return json.loads(match.group(1))


def save_data(path: Path, data: dict) -> None:
    payload = json.dumps(data, ensure_ascii=False, indent=2)
    path.write_text(f"window.AI_NEWS_DATA = {payload};\n", encoding="utf-8")


def normalize_item(item: dict) -> dict:
    if not isinstance(item, dict):
        raise ValueError("Each news item must be a JSON object.")

    title = str(item.get("title") or "").strip()
    url = str(item.get("url") or "").strip()
    if not title:
        raise ValueError("News item is missing a title.")
    if not url:
        raise ValueError(f"News item is missing a URL: {title}")

    item_id = str(item.get("id") or url)
    tags = item.get("tags") or []
    if isinstance(tags, str):
        tags = [tags]

    return {
        "id": item_id,
        "title": title,
        "summary": str(item.get("summary") or "").strip(),
        "url": url,
        "source": str(item.get("source") or "未知来源").strip(),
        "publishedAt": str(item.get("publishedAt") or "").strip(),
        "category": str(item.get("category") or "其他").strip(),
        "language": str(item.get("language") or "zh").strip(),
        "heat": max(0, min(100, int(item.get("heat") or 0))),
        "tags": [str(tag).strip() for tag in tags if str(tag).strip()][:5],
    }


def merge_items(existing: list[dict], incoming: list[dict]) -> list[dict]:
    merged: dict[str, dict] = {}

    for item in existing:
        try:
            normalized = normalize_item(item)
        except ValueError:
            continue
        key = normalized["id"] or normalized["url"]
        merged.setdefault(key, normalized)

    for item in incoming:
        normalized = normalize_item(item)
        key = normalized["id"] or normalized["url"]
        # Newer incoming data should win over an older copy of the same story.
        merged[key] = normalized

    return sorted(
        merged.values(),
        key=lambda value: (int(value.get("heat") or 0), str(value.get("publishedAt") or "")),
        reverse=True,
    )[:MAX_ITEMS]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Merge AI news items into data/news.js")
    parser.add_argument("incoming", help="Path to a JSON file containing new items.")
    parser.add_argument("--updated-at", help="Optional ISO 8601 timestamp for updatedAt.")
    parser.add_argument("--dry-run", action="store_true", help="Print the result without writing.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    incoming_path = Path(args.incoming).resolve()
    payload = json.loads(incoming_path.read_text(encoding="utf-8"))
    incoming = payload.get("items", payload) if isinstance(payload, dict) else payload
    if not isinstance(incoming, list):
        raise ValueError("Incoming data must be a list or an object with an items list.")

    data = load_data(DATA_FILE)
    data["items"] = merge_items(data.get("items", []), incoming)
    data["updatedAt"] = args.updated_at or datetime.now(
        timezone(timedelta(hours=8))
    ).isoformat(timespec="seconds")

    if args.dry_run:
        print(json.dumps(data, ensure_ascii=False, indent=2))
        return

    save_data(DATA_FILE, data)
    print(f"Updated {DATA_FILE} with {len(incoming)} incoming item(s); feed now has {len(data['items'])} item(s).")


if __name__ == "__main__":
    main()
