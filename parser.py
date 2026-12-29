#!/usr/bin/env python3
"""
parser.py — Fetches the free-for-dev README and converts it into structured JSON.

Usage:
    python parser.py                 # writes to data/tools.json
    python parser.py -o custom.json  # writes to a custom path
"""

import argparse
import json
import re
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

SOURCE_URL = "https://raw.githubusercontent.com/ripienaar/free-for-dev/master/README.md"
DEFAULT_OUTPUT = Path(__file__).resolve().parent / "data" / "tools.json"
USER_AGENT = "BuildForZero/1.0 (+https://github.com/Ayush739085/buildforzero)"

# Matches: * [Name](URL) - Description   (also accepts - and + bullets, and – / — dashes)
ITEM_PATTERN = re.compile(
    r"^\s*[*+-]\s+\[(?P<name>[^\]]+)\]\((?P<url>https?://(?:[^)\s]|(?:\([^)]*\)))+)\)\s*(?:[-–—:]\s*)?(?P<desc>.*)$"
)
H2_PATTERN = re.compile(r"^##\s+(?P<title>.+?)\s*$")
H3_PATTERN = re.compile(r"^###\s+(?P<title>.+?)\s*$")

# Smart tag rules: (tag label, list of lowercase keywords/regex fragments that trigger it)
TAG_RULES = [
    ("No Credit Card", [r"no credit card", r"without (a )?credit card", r"no card required"]),
    ("Free Tier", [r"free tier", r"free plan", r"free forever", r"always free"]),
    ("Open Source", [r"open[- ]source", r"\boss\b", r"self[- ]hosted"]),
    ("API", [r"\bapi\b", r"\bapis\b", r"rest api", r"graphql", r"webhook"]),
    ("AI/ML", [r"\bai\b", r"\bml\b", r"machine learning", r"\bllm\b", r"generative", r"\bgpt\b", r"neural"]),
    ("Database", [r"database", r"\bsql\b", r"\bnosql\b", r"redis", r"mongo", r"postgres", r"mysql"]),
    ("Hosting", [r"hosting", r"\bhost\b", r"deploy", r"static site", r"\bcdn\b", r"\bpaas\b", r"\bvps\b"]),
]

# Map category headings to a short, friendly slug used by the UI filter bar.
CATEGORY_SLUGS = {
    "cloud": "cloud-providers",
    "paas": "paas",
    "database": "databases",
    "api": "apis-ml",
    "machine learning": "apis-ml",
    "generative": "generative-ai",
    "ai": "generative-ai",
    "security": "security",
    "email": "email",
    "monitoring": "monitoring",
    "hosting": "hosting",
}


def fetch_readme(url: str, timeout: int = 30) -> str:
    """Download the README as UTF-8 text. Raises RuntimeError on any failure."""
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            raw = response.read()
            charset = response.headers.get_content_charset() or "utf-8"
            return raw.decode(charset, errors="replace")
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f"HTTP {exc.code} while fetching {url}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Network error while fetching {url}: {exc.reason}") from exc
    except (TimeoutError, OSError) as exc:
        raise RuntimeError(f"Connection problem while fetching {url}: {exc}") from exc


def slugify(text: str) -> str:
    """Convert text to a lowercase, hyphenated identifier."""
    text = re.sub(r"[^a-zA-Z0-9\s-]", "", text).strip().lower()
    return re.sub(r"[\s_-]+", "-", text).strip("-")


def category_slug(title: str) -> str:
    """Return a friendly filter slug for a category title, falling back to a generic slug."""
    lowered = title.lower()
    for keyword, slug in CATEGORY_SLUGS.items():
        if re.search(rf"\b{re.escape(keyword)}\b", lowered):
            return slug
    return slugify(title) or "other"


def detect_tags(name: str, description: str, category: str) -> list[str]:
    """Infer smart tags from the name, description and category."""
    haystack = f"{name} {description} {category}".lower()
    tags = []
    for label, patterns in TAG_RULES:
        if any(re.search(pattern, haystack) for pattern in patterns):
            tags.append(label)
    return tags


def clean_text(text: str) -> str:
    """Strip Markdown links, inline code and stray whitespace from descriptions."""
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    text = re.sub(r"`([^`]*)`", r"\1", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"\1", text)
    return re.sub(r"\s+", " ", text).strip()


def parse_readme(markdown: str) -> tuple[list[dict], list[str]]:
    """
    Walk the README line by line. ## headings set the top-level category,
    ### headings refine it when present. Returns (tools, category_titles).
    """
    tools: list[dict] = []
    seen_urls: set[str] = set()
    categories: list[str] = []
    current_h2 = "Uncategorized"
    current_category = "Uncategorized"
    in_code_block = False

    for line_number, raw_line in enumerate(markdown.splitlines(), start=1):
        line = raw_line.rstrip()

        # Skip fenced code blocks so their contents are never parsed as tools.
        if line.strip().startswith("```"):
            in_code_block = not in_code_block
            continue
        if in_code_block:
            continue

        h2 = H2_PATTERN.match(line)
        if h2:
            current_h2 = h2.group("title").strip()
            current_category = current_h2
            if current_category not in categories:
                categories.append(current_category)
            continue

        h3 = H3_PATTERN.match(line)
        if h3:
            sub = h3.group("title").strip()
            current_category = f"{current_h2} / {sub}"
            if current_category not in categories:
                categories.append(current_category)
            continue

        item = ITEM_PATTERN.match(line)
        if not item:
            continue

        try:
            name = clean_text(item.group("name"))
            url = item.group("url").strip()
            description = clean_text(item.group("desc"))

            if not name or not url.startswith(("http://", "https://")):
                continue
            if url in seen_urls:
                continue
            seen_urls.add(url)

            tools.append({
                "id": f"{slugify(name)}-{len(tools) + 1}",
                "name": name,
                "url": url,
                "category": current_category,
                "category_slug": category_slug(current_category.split(" / ")[0]),
                "description": description or "No description provided.",
                "tags": detect_tags(name, description, current_category),
            })
        except Exception as exc:  # Never let one malformed line kill the whole run.
            print(f"[warn] Skipped malformed line {line_number}: {exc}", file=sys.stderr)

    return tools, categories


def build_payload(tools: list[dict], categories: list[str]) -> dict:
    """Wrap parsed tools with metadata for the frontend."""
    return {
        "metadata": {
            "source": "ripienaar/free-for-dev",
            "source_url": SOURCE_URL,
            "last_updated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "total_tools": len(tools),
            "total_categories": len({tool["category"] for tool in tools}),
        },
        "categories": categories,
        "tools": tools,
    }


def write_json(payload: dict, output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as handle:
        json.dump(payload, handle, ensure_ascii=False, indent=2)
        handle.write("\n")


def main() -> int:
    arg_parser = argparse.ArgumentParser(description="Parse free-for-dev into JSON.")
    arg_parser.add_argument("-o", "--output", type=Path, default=DEFAULT_OUTPUT)
    args = arg_parser.parse_args()

    try:
        print(f"Fetching {SOURCE_URL} ...")
        markdown = fetch_readme(SOURCE_URL)
    except RuntimeError as exc:
        print(f"[error] {exc}", file=sys.stderr)
        return 1

    tools, categories = parse_readme(markdown)
    if not tools:
        print("[error] No tools were parsed. The README format may have changed.", file=sys.stderr)
        return 1

    payload = build_payload(tools, categories)
    write_json(payload, args.output)
    print(f"Wrote {len(tools)} tools across {len(categories)} categories to {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
