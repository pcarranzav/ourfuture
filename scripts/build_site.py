"""Compile all research outputs, assumptions, and glossary into the live site data bundle.

Reads:
  - results/module1/summary.json
  - results/module2/summary.json
  - docs/decisions-and-assumptions.md
  - docs/glossary.md

Writes:
  - site/data/research_data.json (pure JSON for fetch/API consumers)
  - site/data/research_data.js   (window.OURFUTURE_DATA bundle so site works offline via file:// too)

Run this script whenever any module model, assumption, or glossary entry is updated:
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


def parse_decisions_and_assumptions(md_path: Path) -> dict[str, list[dict[str, str]]]:
    """Parse D-xxx and A-xxx tables from docs/decisions-and-assumptions.md."""
    text = md_path.read_text(encoding="utf-8")
    decisions: list[dict[str, str]] = []
    assumptions: list[dict[str, str]] = []
    current_section = "General"

    for line in text.splitlines():
        if line.startswith("## "):
            current_section = line[3:].strip()
            continue
        if not line.startswith("| `"):
            continue
        cells = _split_md_row(line)
        if len(cells) == 6 and cells[0].startswith("`D-"):
            decisions.append(
                {
                    "id": cells[0].strip("`"),
                    "date": cells[1],
                    "owner": cells[2],
                    "status": cells[3],
                    "text": cells[4],
                    "rationale": cells[5],
                    "section": "Scope & Process",
                }
            )
        elif len(cells) == 7 and cells[0].startswith("`A-"):
            mod_match = re.match(r"^(Module \d+)", current_section)
            module_tag = mod_match.group(1) if mod_match else current_section
            assumptions.append(
                {
                    "id": cells[0].strip("`"),
                    "date": cells[1],
                    "owner": cells[2],
                    "status": cells[3],
                    "sensitivity": cells[4],
                    "text": cells[5],
                    "rationale": cells[6],
                    "module": module_tag,
                }
            )

    return {"decisions": decisions, "assumptions": assumptions}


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
    da_path = REPO_ROOT / "docs" / "decisions-and-assumptions.md"
    gl_path = REPO_ROOT / "docs" / "glossary.md"

    m1 = json.loads(m1_path.read_text(encoding="utf-8"))
    m2 = json.loads(m2_path.read_text(encoding="utf-8"))
    da = parse_decisions_and_assumptions(da_path)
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
                    "version": "v1.0",
                    "doc_url": "https://github.com/pcarranzav/ourfuture/blob/main/docs/module2-macro-distribution.md",
                },
                {
                    "id": "module3",
                    "number": 3,
                    "title": "Transition Dynamics & Demographics",
                    "subtitle": "The Messy Middle (2026–2056+)",
                    "status": "planned",
                    "version": "Planned",
                    "doc_url": None,
                },
                {
                    "id": "module4",
                    "number": 4,
                    "title": "Game Theory & Geopolitics",
                    "subtitle": "Social Contracts & Global Diffusion",
                    "status": "planned",
                    "version": "Planned",
                    "doc_url": None,
                },
            ],
        },
        "module1": m1,
        "module2": m2,
        "decisions": da["decisions"],
        "assumptions": da["assumptions"],
        "glossary": gl,
    }

    target_dir = out_dir if out_dir is not None else (REPO_ROOT / "site" / "data")
    target_dir.mkdir(parents=True, exist_ok=True)

    json_path = target_dir / "research_data.json"
    js_path = target_dir / "research_data.js"

    serialized = json.dumps(payload, indent=2)
    json_path.write_text(serialized + "\n", encoding="utf-8")
    js_path.write_text(
        "// Auto-generated by scripts/build_site.py — do not hand-edit.\n"
        f"window.OURFUTURE_DATA = {serialized};\n",
        encoding="utf-8",
    )

    rel_json = json_path.relative_to(REPO_ROOT) if json_path.is_relative_to(REPO_ROOT) else json_path
    rel_js = js_path.relative_to(REPO_ROOT) if js_path.is_relative_to(REPO_ROOT) else js_path
    print("Site data bundle built successfully:")
    print(f"  JSON:        {rel_json} ({json_path.stat().st_size:,} bytes)")
    print(f"  JS bundle:   {rel_js} ({js_path.stat().st_size:,} bytes)")
    print(f"  Decisions:   {len(da['decisions'])}")
    print(f"  Assumptions: {len(da['assumptions'])}")
    print(f"  Glossary:    {len(gl['acronyms'])} acronyms, {len(gl['concepts'])} concepts")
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
