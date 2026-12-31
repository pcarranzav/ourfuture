"""Verify GitHub Flavored Markdown (GFM) rendering and links across all repo docs.

Runs both local static checks (relative links, images, math delimiter hygiene) and,
when `gh` CLI is available, live verification against GitHub's `/markdown` GFM renderer.

Usage:
    uv run python scripts/check_markdown.py
    uv run python scripts/check_markdown.py --offline
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
REPO_CONTEXT = "pcarranzav/ourfuture"
IGNORED_DIRS = {".git", ".venv", "__pycache__", ".pytest_cache", "node_modules"}
IGNORED_FILES = {"context.md"}


def find_markdown_files(root: Path) -> list[Path]:
    files: list[Path] = []
    for p in sorted(root.rglob("*.md")):
        if any(part in IGNORED_DIRS for part in p.parts):
            continue
        if p.name in IGNORED_FILES:
            continue
        files.append(p)
    return files


def check_links_and_images(md_path: Path, text: str) -> list[str]:
    issues: list[str] = []
    # Strip fenced code blocks before checking links
    cleaned = re.sub(r"```.*?```", "", text, flags=re.DOTALL)
    for match in re.finditer(r"(!?)\[([^\]]*)\]\(([^)]+)\)", cleaned):
        is_img, _label, raw_target = match.groups()
        target = raw_target.strip().split()[0]
        if target.startswith(("http://", "https://", "mailto:", "#")):
            continue
        target_path = target.split("#", 1)[0]
        if not target_path:
            continue
        resolved = (md_path.parent / target_path).resolve()
        if not resolved.exists():
            kind = "image" if is_img else "link"
            issues.append(f"Broken {kind} target `{raw_target}`")
    return issues


def check_static_markdown_hazards(text: str) -> list[str]:
    issues: list[str] = []
    in_code = False
    for idx, line in enumerate(text.splitlines(), 1):
        if line.strip().startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        # Ignore inline code spans (single or multi-backtick) when scanning prose hazards
        prose = re.sub(r"(`+)(?:(?!\1).)*?\1", "", line)

        # Hazard 1: ~ immediately adjacent to $ math (breaks GFM math delimiter)
        if re.search(r"~\$[^$]+\$", prose):
            issues.append(
                f"L{idx}: `~` directly before inline math `$...$` breaks GitHub MathJax (use `≈ ` or space)"
            )
        # Hazard 2: Multiple ASCII `~` on one line can trigger GFM single-tilde <del> strikethrough
        if prose.count("~") >= 2:
            issues.append(
                f"L{idx}: Multiple ASCII `~` on one line risk GFM strikethrough (`<del>`); prefer `≈` or `about`"
            )
        # Hazard 3: \& inside math (becomes &amp; in GFM HTML and breaks MathJax)
        if r"\&" in prose and "$" in prose:
            issues.append(
                f"L{idx}: `\\&` inside math gets HTML-escaped to `&amp;` by GFM; replace with `and` or `+`"
            )
        # Hazard 4: Display $$ inside indented list items
        if re.match(r"^\s+\$\$", line):
            issues.append(
                f"L{idx}: Indented `$$` inside a list can break GFM display math; use fenced ```math with blank lines"
            )
        # Hazard 5: Multiple underscores inside inline $...$ in table cells
        if line.strip().startswith("|"):
            for m in re.finditer(r"(?<!\$)\$(?!\$)([^$`]+)\$(?!\$)", line):
                if m.group(1).count("_") >= 2:
                    issues.append(
                        f"L{idx}: Multiple `_` inside table inline math `${m.group(1)}$`; use $`...`$ syntax"
                    )
    return issues


def check_github_gfm_render(md_path: Path, text: str) -> list[str]:
    issues: list[str] = []
    payload = json.dumps({"text": text, "mode": "gfm", "context": REPO_CONTEXT})
    proc = subprocess.run(
        ["gh", "api", "-X", "POST", "/markdown", "--input", "-"],
        input=payload.encode("utf-8"),
        capture_output=True,
        check=False,
    )
    if proc.returncode != 0:
        issues.append(f"gh api /markdown failed: {proc.stderr.decode('utf-8', 'replace').strip()}")
        return issues

    html = proc.stdout.decode("utf-8", "replace")

    # 1. Accidental strikethrough
    for m in re.finditer(r"<del>(.*?)</del>", html, flags=re.DOTALL):
        issues.append(f"GFM rendered accidental strikethrough: <del>{m.group(1)[:80]}</del>")

    # 1b. Unrendered <pre lang="math"> blocks (e.g. indented ```math inside lists)
    for m in re.finditer(r'<pre[^>]*lang="math"[^>]*>(.*?)</pre>', html, flags=re.DOTALL):
        issues.append(
            f"GFM rendered fenced math as raw <pre lang='math'> (move out of indented list): {m.group(1)[:70]}"
        )

    # 2. Check math-renderer blocks for known breakage
    for m in re.finditer(r"<math-renderer([^>]*)>(.*?)</math-renderer>", html, flags=re.DOTALL):
        attrs, inner = m.groups()
        if "js-inline-math" in attrs and "$$" in inner:
            issues.append(
                f"GFM misparsed display `$$...$$` as inline math: {inner[:80]}"
            )
        if "&amp;" in inner:
            issues.append(f"GFM HTML-escaped `&` inside MathJax block: {inner[:80]}")
        if re.search(r"(?<!\\)%", inner):
            issues.append(f"Unescaped `%` (LaTeX comment!) inside MathJax block: {inner[:80]}")
        if re.search(r"(?<!\\),\s*\\text\{", inner):
            issues.append(f"Possible stripped `\\,` turned into comma before `\\text` inside MathJax: {inner[:80]}")

    # 3. Check for raw LaTeX commands leaked outside <math-renderer> and <code>
    stripped = re.sub(r"<math-renderer.*?</math-renderer>", "", html, flags=re.DOTALL)
    stripped = re.sub(r"<code[^>]*>.*?</code>", "", stripped, flags=re.DOTALL)
    stripped = re.sub(r"<pre[^>]*>.*?</pre>", "", stripped, flags=re.DOTALL)
    for pat, label in [
        (r"\\times\b", r"\times"),
        (r"\\approx\b", r"\approx"),
        (r"\\Delta\b", r"\Delta"),
        (r"\\text\{", r"\text{...}"),
        (r"\\frac\{", r"\frac{...}"),
        (r"\$\$", "$$"),
        (r"\\\$", r"\$"),
    ]:
        for m in re.finditer(pat, stripped):
            snippet = stripped[max(0, m.start() - 25) : min(len(stripped), m.end() + 25)]
            issues.append(f"Raw LaTeX/escape `{label}` leaked outside math: ...{snippet.strip()}...")

    return issues


def main() -> int:
    parser = argparse.ArgumentParser(description="Check Markdown rendering across the repository.")
    parser.add_argument("--offline", action="store_true", help="Skip live `gh api /markdown` check.")
    args = parser.parse_args()

    use_gfm = (not args.offline) and (shutil.which("gh") is not None)
    md_files = find_markdown_files(REPO_ROOT)
    total_issues = 0

    for md_path in md_files:
        rel = md_path.relative_to(REPO_ROOT)
        text = md_path.read_text(encoding="utf-8")
        issues = []
        issues.extend(check_links_and_images(md_path, text))
        issues.extend(check_static_markdown_hazards(text))
        if use_gfm:
            issues.extend(check_github_gfm_render(md_path, text))

        if issues:
            print(f"[FAIL] {rel} ({len(issues)} issue(s)):")
            for item in issues:
                print(f"  - {item}")
            total_issues += len(issues)
        else:
            print(f"[OK]   {rel}")

    if total_issues > 0:
        print(f"\nFound {total_issues} markdown rendering issue(s).")
        return 1
    print(f"\nAll {len(md_files)} markdown file(s) passed cleanly.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
