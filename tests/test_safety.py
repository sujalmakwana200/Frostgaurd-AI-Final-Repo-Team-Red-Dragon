"""
tests/test_safety.py - the safety net for FrostGuard.

Each test guards against something that actually broke this project:

  * unpinned requirements         -> scikit-learn>1.8.0 installed 1.9.x
  * model files vs library        -> "No module named '_loss'", silent retrain on every boot
  * dashboard fails to render     -> blank / stuck page
  * map payload regression        -> the map re-sent ~3.5 MB to the browser every refresh
  * network call during boot      -> routes missing from cache => slow, hanging start
  * committed secrets / .env
  * wildcard CORS on the API

Run from the repo root:  pytest -q
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import time
from importlib.metadata import version
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

# Budgets, set at roughly 2x the measured good values so normal changes pass
# but a regression to the old behaviour fails loudly.
MAP_JSON_MAX_BYTES = 600_000      # measured ~287 KB (was 3.5 MB before simplification)
MAP_PATH_POINTS_MAX = 10_000      # measured ~3,600     (was ~45,000)
BOOT_SECONDS_MAX = 60             # measured ~6 s on 1 CPU


# --------------------------------------------------------------------- requirements
def _requirement_lines():
    for raw in (ROOT / "requirements.txt").read_text(encoding="utf-8").splitlines():
        line = raw.split("#")[0].strip()
        if line and not line.startswith("-"):
            yield line


def test_runtime_requirements_are_exactly_pinned():
    loose = [line for line in _requirement_lines() if "==" not in line]
    assert not loose, f"Unpinned requirements - a new release can break production untested: {loose}"


def test_installed_versions_match_requirements():
    """CI must test the exact versions production will install."""
    mismatched = []
    for line in _requirement_lines():
        match = re.match(r"([A-Za-z0-9_.\-]+)(?:\[.*\])?==([^\s;]+)", line)
        if not match:
            continue  # unpinned lines are reported by test_runtime_requirements_are_exactly_pinned
        name, pin = match.groups()
        if version(name) != pin:
            mismatched.append(f"{name}: pinned {pin}, installed {version(name)}")
    assert not mismatched, mismatched


# --------------------------------------------------------------------- model files
ARTIFACTS = sorted(p.name for p in ROOT.glob("*.joblib"))  # adding/removing a model needs no test edit


def test_main_model_file_is_present():
    assert "frostguard_ml.joblib" in ARTIFACTS, "frostguard_ml.joblib is missing from the repo"


@pytest.mark.parametrize("name", ARTIFACTS)
def test_model_file_loads_with_installed_libraries(name):
    import joblib

    assert joblib.load(ROOT / name) is not None  # raises if the sklearn version does not match


def test_ml_engine_loads_artifact_without_retraining(capsys):
    from frost_ml import FrostGuardML

    FrostGuardML.load_artifact(str(ROOT / "frostguard_ml.joblib"))
    out = capsys.readouterr().out
    assert "could not use artifact" not in out, f"model file unusable, silent retrain happened: {out}"
    assert "loaded artifact" in out


# --------------------------------------------------------------------- dashboard
@pytest.fixture(scope="module")
def dashboard():
    """Boot the real dashboard once, with the network disabled and no API subprocess."""
    import requests
    from streamlit.testing.v1 import AppTest

    mp = pytest.MonkeyPatch()
    mp.setenv("FROSTGUARD_START_API", "0")
    osrm_calls: list[str] = []

    def no_network(url, *args, **kwargs):
        if "osrm" in str(url):
            osrm_calls.append(str(url))
        raise requests.exceptions.ConnectionError("network is disabled in tests")

    mp.setattr(requests, "get", no_network)
    t0 = time.time()
    at = AppTest.from_file(str(ROOT / "main_dashboard.py"), default_timeout=120).run()
    yield at, osrm_calls, time.time() - t0
    mp.undo()


def test_dashboard_renders_without_exceptions(dashboard):
    at, _, _ = dashboard
    assert not at.exception, [e.value[:300] for e in at.exception]


def test_dashboard_shows_the_fleet_metrics(dashboard):
    at, _, _ = dashboard
    assert len(at.metric) >= 8, f"expected the 8 KPI tiles, found {len(at.metric)}"


def test_dashboard_boots_fast_enough(dashboard):
    _, _, seconds = dashboard
    assert seconds < BOOT_SECONDS_MAX, f"first render took {seconds:.0f}s"


def test_boot_makes_no_routing_network_calls(dashboard):
    _, osrm_calls, _ = dashboard
    assert osrm_calls == [], f"routes missing from routes_cache.json, boot hit the network: {osrm_calls[:3]}"


def test_map_payload_stays_small(dashboard):
    """st.pydeck_chart re-sends every layer on each refresh; keep it small."""
    at, _, _ = dashboard
    charts = at.get("deck_gl_json_chart")
    assert charts, "map did not render"
    raw = charts[0].proto.json
    deck = json.loads(raw)
    points = sum(
        len(item.get("path", []))
        for layer in deck.get("layers", [])
        for item in (layer.get("data") or [])
        if isinstance(item, dict)
    )
    assert len(raw) < MAP_JSON_MAX_BYTES, f"map JSON is {len(raw):,} bytes (budget {MAP_JSON_MAX_BYTES:,})"
    assert points < MAP_PATH_POINTS_MAX, f"{points:,} route points (budget {MAP_PATH_POINTS_MAX:,})"


# --------------------------------------------------------------------- repo hygiene
def _tracked_files():
    try:
        out = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        pytest.skip("not a git checkout")
    return [ROOT / p for p in out.splitlines()]


SECRET_PATTERNS = [
    r"AIza[0-9A-Za-z_\-]{35}",                          # Google API key
    r"sk-[A-Za-z0-9]{20,}",                             # generic secret key
    r"ghp_[A-Za-z0-9]{30,}",                            # GitHub token
    r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----",
    r"eyJ[A-Za-z0-9_\-]{20,}\.[A-Za-z0-9_\-]{20,}\.",   # JWT (e.g. a Supabase key)
    r"(?:SUPABASE_KEY|GOOGLE_API_KEY|FROSTGUARD_API_KEY)\s*[:=]\s*['\"]?[A-Za-z0-9_\-]{16,}",
]


# Obvious placeholders (".env.example" style) must not count as leaked secrets.
PLACEHOLDER = re.compile(r"your|example|placeholder|changeme|xxxx|<[^>]*>|\.\.\.", re.IGNORECASE)


def test_no_secrets_in_tracked_files():
    hits = []
    for path in _tracked_files():
        if path.suffix in {".joblib", ".png", ".jpg", ".ico", ".pdf"} or not path.is_file():
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for pattern in SECRET_PATTERNS:
            for match in re.finditer(pattern, text):
                if PLACEHOLDER.search(match.group(0)):
                    continue
                hits.append(f"{path.relative_to(ROOT)} matches {pattern[:30]}...")
    assert not hits, hits


def test_env_files_are_not_tracked():
    tracked = {p.name for p in _tracked_files()}
    assert not {".env", "secrets.toml"} & tracked, "a secrets file is committed"


def test_api_cors_is_not_a_wildcard():
    from fastapi.middleware.cors import CORSMiddleware

    import api

    cors = [m for m in api.app.user_middleware if m.cls is CORSMiddleware]
    assert cors, "CORS middleware missing"
    assert "*" not in cors[0].kwargs.get("allow_origins", []), "API allows every origin"
