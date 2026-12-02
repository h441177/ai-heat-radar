#!/usr/bin/env python3
"""Apply Chinese title and summary translations to data/news.js by item id."""

from __future__ import annotations

import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "news.js"
TRANSLATIONS_FILE = ROOT / "scripts" / "zh_translations.json"
ASSIGNMENT_RE = re.compile(r"window\.AI_NEWS_DATA\s*=\s*(\{.*\});", re.S)
HAN_RE = re.compile(r"[\u4e00-\u9fff]")


def main() -> None:
    text = DATA_FILE.read_text(encoding="utf-8")
    match = ASSIGNMENT_RE.search(text)
    if not match:
        raise ValueError("Cannot parse AI_NEWS_DATA")

    data = json.loads(match.group(1))
    translations = json.loads(TRANSLATIONS_FILE.read_text(encoding="utf-8"))
    translated = 0

    for item in data.get("items", []):
        override = translations.get(item.get("id"))
        if override:
            item["title"] = override["title"]
            item["summary"] = override["summary"]
            item["language"] = "zh"
            item["translatedFrom"] = "en"
            translated += 1
        elif item.get("language") == "en" and HAN_RE.search(item.get("title", "")):
            item["language"] = "zh"

    payload = json.dumps(data, ensure_ascii=False, indent=2)
    DATA_FILE.write_text(f"window.AI_NEWS_DATA = {payload};\n", encoding="utf-8")
    print(f"translated={translated} total={len(data.get('items', []))}")


if __name__ == "__main__":
    main()
