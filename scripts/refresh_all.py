#!/usr/bin/env python3
"""Orchestrator for the NANIPRABHAS1302 Alive Obsidian & Crimson profile assets.

Runs:
  1. fetch_contributions.py -> assets/contributions.json
  2. build_city_svg.py      -> assets/contribution-city.svg
  3. build_fishtank_svg.py  -> assets/contribution-fishtank.svg
  4. build_panels.py        -> assets/hero-panel.svg, assets/stack-panel.svg
"""
from __future__ import annotations

import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import build_city_svg  # noqa: E402
import build_fishtank_svg  # noqa: E402
import build_panels  # noqa: E402
import fetch_contributions  # noqa: E402


def main() -> None:
    fetch_contributions.main()
    build_city_svg.main()
    build_fishtank_svg.main()
    build_panels.main()
    print("[refresh_all] All Obsidian & Crimson profile assets refreshed successfully.")


if __name__ == "__main__":
    main()
