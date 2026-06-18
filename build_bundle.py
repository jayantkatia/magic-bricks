#!/usr/bin/env python3
"""
Build a single-file iPad-friendly HTML bundle.

The bundle embeds projects.json as window.EMBEDDED_PROJECTS, so the browser
does not need to fetch projects.csv from the local filesystem. Map tiles,
Leaflet, marker clustering, and MagicBricks links still load from the internet.
"""

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent
INDEX_PATH = ROOT / "index.html"
PROJECTS_PATH = ROOT / "projects.json"
BUNDLE_PATH = ROOT / "magicbricks-bangalore-bundle.html"


def main():
    html = INDEX_PATH.read_text(encoding="utf-8")
    projects = json.loads(PROJECTS_PATH.read_text(encoding="utf-8"))
    projects_json = json.dumps(projects, ensure_ascii=False).replace("</", "<\\/")
    embedded_script = (
        "\n    <script>\n"
        "        window.EMBEDDED_PROJECTS = "
        f"{projects_json};\n"
        "    </script>\n"
    )

    marker = "    <script>\n        let map;"
    if marker not in html:
        raise RuntimeError("Could not find main app script insertion point in index.html")

    bundle_html = html.replace(marker, embedded_script + marker, 1)
    BUNDLE_PATH.write_text(bundle_html, encoding="utf-8")
    print(f"Wrote {BUNDLE_PATH.name} with {len(projects)} embedded projects")


if __name__ == "__main__":
    main()
