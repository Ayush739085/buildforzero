#!/usr/bin/env python3
"""
health_check.py — Verifies BuildForZero data and assets integrity.
Usage: python health_check.py
"""
import json
import sys
from pathlib import Path

REQUIRED_TOOL_KEYS = ("id", "name", "url", "category", "category_slug", "description", "tags")
REQUIRED_ICONS = ("icon-192.png", "icon-512.png", "icon-512-maskable.png")

def main():
    errors = []
    base = Path(__file__).resolve().parent

    # Check tools.json
    tools_path = base / "data" / "tools.json"
    if not tools_path.exists():
        errors.append("Missing data/tools.json")
    else:
        try:
            with tools_path.open(encoding="utf-8") as f:
                data = json.load(f)
            if "tools" not in data or not isinstance(data["tools"], list):
                errors.append("Invalid tools.json structure")
            else:
                for idx, tool in enumerate(data["tools"]):
                    if not isinstance(tool, dict):
                        errors.append(f"Tool #{idx} is not an object")
                        continue
                    for key in REQUIRED_TOOL_KEYS:
                        if key not in tool:
                            errors.append(f"Tool #{idx} missing key: {key}")
                meta = data.get("metadata", {})
                if "metadata" not in data or "last_updated" not in meta:
                    errors.append("Missing metadata.last_updated")
                if "total_tools" in meta and meta["total_tools"] != len(data["tools"]):
                    errors.append(
                        f"metadata.total_tools ({meta['total_tools']}) != len(tools) ({len(data['tools'])})"
                    )
        except json.JSONDecodeError as e:
            errors.append(f"Invalid JSON: {e}")

    # Check index.html
    if not (base / "index.html").exists():
        errors.append("Missing index.html")

    # Check manifest.json
    if not (base / "manifest.json").exists():
        errors.append("Missing manifest.json")

    # Check service-worker.js
    if not (base / "service-worker.js").exists():
        errors.append("Missing service-worker.js")

    # Check assets/style.css
    if not (base / "assets" / "style.css").exists():
        errors.append("Missing assets/style.css")

    # Check icons
    icons_dir = base / "assets" / "icons"
    for icon in REQUIRED_ICONS:
        if not (icons_dir / icon).exists():
            errors.append(f"Missing icon: assets/icons/{icon}")

    # Check .github/workflows/update.yml
    if not (base / ".github" / "workflows" / "update.yml").exists():
        errors.append("Missing .github/workflows/update.yml")

    if errors:
        print("Health check failed:", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        sys.exit(1)
    else:
        # success message only after all checks pass
        if tools_path.exists():
            try:
                with tools_path.open(encoding="utf-8") as f:
                    data = json.load(f)
                if isinstance(data.get("tools"), list):
                    print(f"OK: {len(data['tools'])} tools loaded.")
            except Exception:
                pass
        print("Health check passed.")

if __name__ == "__main__":
    sys.exit(main())
