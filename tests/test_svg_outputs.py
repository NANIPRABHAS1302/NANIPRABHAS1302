"""Validation tests for generated Alive Obsidian & Crimson profile SVGs."""
from __future__ import annotations

import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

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

    # Must parse strictly as valid XML
    root = ET.fromstring(raw)
    assert root.tag.endswith("svg"), f"Root tag is not <svg>: {root.tag}"

    # Standard 900-wide viewBox
    view_box = root.attrib.get("viewBox", "")
    assert re.fullmatch(r"0 0 900 \d+", view_box), f"Unexpected viewBox '{view_box}' in {svg_path.name}"

    # Zero <script> tags and zero external font imports (GitHub Camo compatibility)
    assert not re.search(r"<script\b", raw, re.IGNORECASE), f"Forbidden <script> tag in {svg_path.name}"
    assert "@import" not in raw, f"External CSS @import found in {svg_path.name}"
    assert "fonts.googleapis.com" not in raw, f"External Google Fonts URL found in {svg_path.name}"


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
        "updated_at_ist",
        "total_contributions",
        "current_streak",
        "longest_streak",
        "public_repos",
        "total_stars",
        "weeks",
        "days",
    ):
        assert key in data, f"Missing key '{key}' in contributions.json"
    assert len(data["weeks"]) >= 50
    assert len(data["days"]) >= 350
