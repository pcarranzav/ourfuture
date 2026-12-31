"""Compile all research outputs and glossary into the live site data bundle.

Reads:
  - results/module1/summary.json
  - results/module2/summary.json
  - results/module3/summary.json
  - results/module4/summary.json
  - docs/glossary.md

Writes:
  - site/data/research_data.json (pure JSON for fetch/API consumers)
  - site/data/research_data.js   (window.OURFUTURE_DATA bundle so site works offline via file:// too)

Note: The full Decisions & Assumptions Log lives in docs/decisions-and-assumptions.md
in the GitHub repository (linked from the website) rather than as an on-site section.

Run this script whenever any module model or glossary entry is updated:
    uv run python scripts/build_site.py
"""

from __future__ import annotations

import argparse
import json
import re
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]


def _split_md_row(line: str) -> list[str]:
    """Split a Markdown table row on unescaped '|' separators."""
    stripped = line.strip()
    if stripped.startswith("|"):
        stripped = stripped[1:]
    if stripped.endswith("|") and not stripped.endswith(r"\|"):
        stripped = stripped[:-1]
    return [c.replace(r"\|", "|").strip() for c in re.split(r"(?<!\\)\|", stripped)]


def parse_glossary(md_path: Path) -> dict[str, list[dict[str, str]]]:
    """Parse acronyms table and concept bullets from docs/glossary.md."""
    text = md_path.read_text(encoding="utf-8")
    acronyms: list[dict[str, str]] = []
    concepts: list[dict[str, str]] = []

    for line in text.splitlines():
        if line.startswith("| **"):
            cells = _split_md_row(line)
            if len(cells) == 3:
                term = cells[0].replace("**", "").strip()
                acronyms.append(
                    {
                        "term": term,
                        "expansion": cells[1],
                        "meaning": cells[2],
                    }
                )
        elif line.startswith("- **") and ":**" in line:
            m = re.match(r"^- \*\*(.+?):\*\*\s*(.+)$", line)
            if m:
                concepts.append({"term": m.group(1).strip(), "meaning": m.group(2).strip()})

    return {"acronyms": acronyms, "concepts": concepts}


def build_site_data(out_dir: Path | None = None) -> Path:
    m1_path = REPO_ROOT / "results" / "module1" / "summary.json"
    m2_path = REPO_ROOT / "results" / "module2" / "summary.json"
    m3_path = REPO_ROOT / "results" / "module3" / "summary.json"
    m4_path = REPO_ROOT / "results" / "module4" / "summary.json"
    gl_path = REPO_ROOT / "docs" / "glossary.md"

    m1 = json.loads(m1_path.read_text(encoding="utf-8"))
    m2 = json.loads(m2_path.read_text(encoding="utf-8"))
    m3 = json.loads(m3_path.read_text(encoding="utf-8"))
    m4 = json.loads(m4_path.read_text(encoding="utf-8"))
    gl = parse_glossary(gl_path)

    payload = {
        "meta": {
            "project": "ourfuture",
            "repo_url": "https://github.com/pcarranzav/ourfuture",
            "built_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
            "modules": [
                {
                    "id": "module1",
                    "number": 1,
                    "title": "Physical Cost Floors",
                    "subtitle": "The 'Speed of Light' Ceilings",
                    "status": "live",
                    "version": "v1.2",
                    "doc_url": "https://github.com/pcarranzav/ourfuture/blob/main/docs/module1-physical-floors.md",
                },
                {
                    "id": "module2",
                    "number": 2,
                    "title": "Macro & Capital Concentration",
                    "subtitle": "Wages, Rents & the Chess Economy",
                    "status": "live",
                    "version": "v1.2",
                    "doc_url": "https://github.com/pcarranzav/ourfuture/blob/main/docs/module2-macro-distribution.md",
                },
                {
                    "id": "module3",
                    "number": 3,
                    "title": "Transition & Demographics",
                    "subtitle": "Messy Middle, Debt & 2101 Cohorts",
                    "status": "live",
                    "version": "v1.0",
                    "doc_url": "https://github.com/pcarranzav/ourfuture/blob/main/docs/module3-transition-demographics.md",
                },
                {
                    "id": "module4",
                    "number": 4,
                    "title": "Game Theory & Geopolitics",
                    "subtitle": "Social Contracts & Global Diffusion",
                    "status": "live",
                    "version": "v1.0",
                    "doc_url": "https://github.com/pcarranzav/ourfuture/blob/main/docs/module4-game-theory-geopolitics.md",
                },
            ],
        },
        "module1": m1,
        "module2": m2,
        "module3": m3,
        "module4": m4,
        "glossary": gl,
    }

    target_dir = out_dir if out_dir is not None else (REPO_ROOT / "site" / "data")
    target_dir.mkdir(parents=True, exist_ok=True)

    json_path = target_dir / "research_data.json"
    js_path = target_dir / "research_data.js"

    serialized = json.dumps(payload, indent=2, allow_nan=False)
    json_path.write_text(serialized + "\n", encoding="utf-8")
    js_path.write_text(
        "// Auto-generated by scripts/build_site.py — do not hand-edit.\n"
        f"window.OURFUTURE_DATA = {serialized};\n",
        encoding="utf-8",
    )

    rel_json = json_path.relative_to(REPO_ROOT) if json_path.is_relative_to(REPO_ROOT) else json_path
    rel_js = js_path.relative_to(REPO_ROOT) if js_path.is_relative_to(REPO_ROOT) else js_path
    print("Site data bundle built successfully:")
    print(f"  JSON:      {rel_json} ({json_path.stat().st_size:,} bytes)")
    print(f"  JS bundle: {rel_js} ({js_path.stat().st_size:,} bytes)")
    print(f"  Glossary:  {len(gl['acronyms'])} acronyms, {len(gl['concepts'])} concepts")
    return json_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Build Living Research Atlas site data bundle.")
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=None,
        help="Optional output directory (defaults to site/data).",
    )
    args = parser.parse_args()
    build_site_data(out_dir=args.out_dir)


if __name__ == "__main__":
    main()
