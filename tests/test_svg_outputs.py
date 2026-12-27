"""Validation tests for generated Alive Obsidian & Crimson profile SVGs and telemetry."""
from __future__ import annotations

import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
SCRIPTS = ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import fetch_contributions  # noqa: E402

GENERATED_SVGS = [
    ASSETS / "contribution-city.svg",
    ASSETS / "contribution-fishtank.svg",
    ASSETS / "hero-panel.svg",
    ASSETS / "stack-panel.svg",
]

MAX_SVG_BYTES = 150 * 1024


@pytest.mark.parametrize("svg_path", GENERATED_SVGS, ids=lambda p: p.name)
def test_svg_parses_cleanly_and_is_camo_safe(svg_path: Path) -> None:
    assert svg_path.exists(), f"Missing generated SVG: {svg_path}"
    raw = svg_path.read_text(encoding="utf-8")
    byte_len = len(raw.encode("utf-8"))
    assert byte_len > 1000, f"SVG unexpectedly small ({byte_len} bytes): {svg_path.name}"
    assert byte_len <= MAX_SVG_BYTES, f"SVG exceeds 150 KB CI budget ({byte_len} bytes): {svg_path.name}"

    root = ET.fromstring(raw)
    assert root.tag.endswith("svg"), f"Root tag is not <svg>: {root.tag}"

    view_box = root.attrib.get("viewBox", "")
    assert re.fullmatch(r"0 0 900 \d+", view_box), f"Unexpected viewBox '{view_box}' in {svg_path.name}"

    assert not re.search(r"<script\b", raw, re.IGNORECASE), f"Forbidden <script> tag in {svg_path.name}"
    assert "@import" not in raw, f"External CSS @import found in {svg_path.name}"
    assert "fonts.googleapis.com" not in raw, f"External Google Fonts URL found in {svg_path.name}"


def test_city_svg_includes_live_telemetry_footer() -> None:
    raw = (ASSETS / "contribution-city.svg").read_text(encoding="utf-8")
    for marker in (
        "MOST USED LANGUAGES",
        "ACTIVITY (365D)",
        "VELOCITY",
        "REPOSITORIES",
        "IMPACT",
        "Commits",
        "PRs",
        "Issues",
        "Releases",
        "Stars",
        "Forks",
    ):
        assert marker in raw, f"Missing '{marker}' in contribution-city.svg"


def test_hero_panel_copy_fixes() -> None:
    raw = (ASSETS / "hero-panel.svg").read_text(encoding="utf-8")
    assert "AIR 2026 (Springer LNNS) Co-Author · SACSCJ 2026 Presenter</text>" in raw
    assert "365d Contributions" in raw
    assert "365d Commits" not in raw


def test_fishtank_has_smil_motion_and_rotate_auto() -> None:
    raw = (ASSETS / "contribution-fishtank.svg").read_text(encoding="utf-8")
    root = ET.fromstring(raw)
    animate_motions = [el for el in root.iter() if el.tag.endswith("animateMotion")]
    assert len(animate_motions) >= 1, "Missing SMIL <animateMotion> for fish"
    assert animate_motions[0].attrib.get("rotate") == "auto"


def test_stack_panel_contains_all_four_groups_and_tail_items() -> None:
    raw = (ASSETS / "stack-panel.svg").read_text(encoding="utf-8")
    for expected in (
        "AI / ML",
        "BACKEND / SYSTEMS",
        "FRONTEND",
        "DEVOPS / TOOLS",
        "SHAP / Grad-CAM",
        "OpenTelemetry",
        "Streamlit / Plotly",
        "Lighthouse / WCAG",
    ):
        assert expected in raw, f"Missing '{expected}' in stack-panel.svg"


def test_contributions_json_schema() -> None:
    data_path = ASSETS / "contributions.json"
    assert data_path.exists()
    data = json.loads(data_path.read_text(encoding="utf-8"))
    for key in (
        "username",
        "source",
        "updated_at_ist",
        "total_contributions",
        "total_commit_contributions",
        "total_pr_contributions",
        "total_issue_contributions",
        "contributed_repos",
        "avg_per_day",
        "current_streak",
        "longest_streak",
        "public_repos",
        "total_stars",
        "total_forks",
        "total_releases",
        "top_languages",
        "weeks",
        "days",
    ):
        assert key in data, f"Missing key '{key}' in contributions.json"
    assert len(data["weeks"]) >= 50
    assert len(data["days"]) >= 350
    assert 1 <= len(data["top_languages"]) <= 6


def test_ci_mode_exits_nonzero_when_token_missing(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GITHUB_ACTIONS", "true")
    monkeypatch.setattr(fetch_contributions, "resolve_token", lambda: None)
    with pytest.raises(SystemExit) as exc_info:
        fetch_contributions.main()
    assert exc_info.value.code == 1


def test_daily_activity_json_schema_and_public_only() -> None:
    daily_path = ASSETS / "daily-activity.json"
    assert daily_path.exists(), "Missing assets/daily-activity.json"
    data = json.loads(daily_path.read_text(encoding="utf-8"))
    assert data.get("privacy") == "public_only"
    for key in ("username", "source", "updated_at_ist", "total_public_contributions", "active_days", "calendar", "days"):
        assert key in data, f"Missing key '{key}' in daily-activity.json"
    assert len(data["calendar"]) >= 350
    for day in data["days"]:
        assert re.fullmatch(r"\d{4}-\d{2}-\d{2}", day["date"])
        assert day["total"] > 0
        assert isinstance(day["repos"], list) and len(day["repos"]) >= 1
        computed = 0
        for repo in day["repos"]:
            assert repo["url"].startswith("https://github.com/")
            assert isinstance(repo["name"], str) and repo["name"]
            assert repo["commits"] >= 0 and repo["prs"] >= 0 and repo["issues"] >= 0
            computed += repo["commits"] + repo["prs"] + repo["issues"]
        assert computed == day["total"]


def test_readme_links_city_svg_to_interactive_skyline() -> None:
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert 'href="https://naniprabhas1302.github.io/skyline/"' in readme
    assert "assets/contribution-city.svg" in readme


def test_location_json_schema() -> None:
    loc_path = ROOT / "location.json"
    assert loc_path.exists(), "Missing location.json"
    data = json.loads(loc_path.read_text(encoding="utf-8"))
    for key in ("city", "country", "lat", "lon", "timezone", "updated_at"):
        assert key in data, f"Missing key '{key}' in location.json"
    assert isinstance(data["lat"], (int, float))
    assert isinstance(data["lon"], (int, float))
    assert round(data["lat"], 2) == data["lat"]
    assert round(data["lon"], 2) == data["lon"]


@pytest.mark.parametrize(
    "svg_name",
    ["where-i-am.svg", "where-i-am-light.svg"],
)
def test_where_i_am_svg_telemetry_and_xml_safety(svg_name: str) -> None:
    svg_path = ASSETS / svg_name
    assert svg_path.exists(), f"Missing generated SVG: {svg_path}"
    raw = svg_path.read_text(encoding="utf-8")
    byte_len = len(raw.encode("utf-8"))
    assert byte_len <= MAX_SVG_BYTES, f"{svg_name} exceeds 150 KB CI budget ({byte_len} bytes)"

    root = ET.fromstring(raw)
    assert root.tag.endswith("svg")
    assert root.attrib.get("viewBox") == "0 0 960 540"
    assert not re.search(r"<script\b", raw, re.IGNORECASE)
    assert "<!--" not in raw, f"Unexpected XML comment in {svg_name}"

    loc = json.loads((ROOT / "location.json").read_text(encoding="utf-8"))
    city_upper = loc["city"].upper()
    lat_str = f"{abs(round(loc['lat'], 2)):.2f}° {'N' if loc['lat'] >= 0 else 'S'}"
    lon_str = f"{abs(round(loc['lon'], 2)):.2f}° {'E' if loc['lon'] >= 0 else 'W'}"
    for marker in (
        "LIVE GPS TRACKING",
        f"STATUS: ONLINE • {city_upper}",
        "LIVE LOCATION:",
        f"{loc['city']}, {loc['country']}",
        f"{lat_str}, {lon_str}",
        "Active Ping",
        f"LIVE LOCATION • {city_upper}",
        "GPS SIGNAL:",
        "STRONG",
    ):
        assert marker in raw, f"Missing '{marker}' in {svg_name}"

    animates = [el for el in root.iter() if el.tag.endswith("animate")]
    assert any(el.attrib.get("attributeName") == "r" for el in animates), f"Missing radar pulse <animate> in {svg_name}"


