"""Tests verifying the Living Research Atlas website build and data integrity."""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE_DIR = ROOT / "site"
COMMITTED_JSON = SITE_DIR / "data" / "research_data.json"
COMMITTED_JS = SITE_DIR / "data" / "research_data.js"


def test_build_site_and_committed_bundle_in_sync(tmp_path: Path) -> None:
    """scripts/build_site.py builds cleanly to tmp_path and matches committed site/data/."""
    proc = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "build_site.py"), "--out-dir", str(tmp_path)],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, f"build_site.py failed: {proc.stderr}"

    fresh_json = tmp_path / "research_data.json"
    fresh_js = tmp_path / "research_data.js"
    assert fresh_json.exists()
    assert fresh_js.exists()

    payload = json.loads(fresh_json.read_text(encoding="utf-8"))
    assert "meta" in payload
    assert "module1" in payload and payload["module1"]
    assert len(payload["module1"]["developing_integrated_scenarios"]) == 4
    assert "module2" in payload and payload["module2"]
    assert "wealth_profiles" in payload["module2"]
    assert "redistribution_regimes" in payload["module2"]
    assert "module3" in payload and payload["module3"]
    assert len(payload["module3"]["transitions"]) == 6
    assert len(payload["module3"]["demographics"]) == 4
    assert "module4" in payload and payload["module4"]
    assert len(payload["module4"]["geopolitics"]["regimes"]) == 3
    assert all(m["status"] == "live" for m in payload["meta"]["modules"])

    # Decisions/Assumptions log lives in the GitHub repo rather than on-site
    assert "decisions" not in payload
    assert "assumptions" not in payload

    # Glossary parsed cleanly
    assert len(payload["glossary"]["acronyms"]) >= 40
    assert len(payload["glossary"]["concepts"]) >= 10

    # JS bundle must wrap the exact JSON object cleanly
    js_text = fresh_js.read_text(encoding="utf-8")
    assert "window.OURFUTURE_DATA = {" in js_text
    assert js_text.rstrip().endswith(";")

    # Committed site/data/ must be synchronized with fresh build (ignoring timestamp)
    assert COMMITTED_JSON.exists() and COMMITTED_JS.exists()
    committed = json.loads(COMMITTED_JSON.read_text(encoding="utf-8"))
    fresh_cmp = json.loads(json.dumps(payload))
    committed_cmp = json.loads(json.dumps(committed))
    fresh_cmp["meta"].pop("built_at_utc", None)
    committed_cmp["meta"].pop("built_at_utc", None)
    assert committed_cmp == fresh_cmp, (
        "Committed site/data/research_data.json is out of sync — run `uv run python scripts/build_site.py`."
    )
    committed_js = COMMITTED_JS.read_text(encoding="utf-8")
    assert "window.OURFUTURE_DATA = {" in committed_js
    assert committed_js.rstrip().endswith(";")


def test_site_glossary_terms_resolve_and_no_local_paths() -> None:
    """Every inline .gloss tooltip term in index.html must exist in glossary.md."""
    payload = json.loads(COMMITTED_JSON.read_text(encoding="utf-8"))
    valid_terms: set[str] = set()
    for a in payload["glossary"]["acronyms"]:
        valid_terms.add(a["term"].lower())
    for c in payload["glossary"]["concepts"]:
        valid_terms.add(c["term"].lower())
        valid_terms.add(c["term"].split("(")[0].strip().lower())

    html = (SITE_DIR / "index.html").read_text(encoding="utf-8")
    assert 'id="registry"' not in html
    terms = re.findall(r'class="gloss"[^>]*data-term="([^"]+)"', html)
    assert len(terms) >= 10
    missing = [t for t in terms if t.lower() not in valid_terms]
    assert not missing, f"Unresolved glossary tooltip terms in site/index.html: {missing}"

    # Privacy hygiene check: no local filesystem paths in site artifacts
    for rel in ["index.html", "styles.css", "app.js", "data/research_data.json", "data/research_data.js"]:
        content = (SITE_DIR / rel).read_text(encoding="utf-8")
        assert "/home/" not in content, f"Local /home/ path found in site/{rel}"
        assert "/Users/" not in content, f"Local /Users/ path found in site/{rel}"
