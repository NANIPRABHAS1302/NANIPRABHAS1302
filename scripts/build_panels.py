#!/usr/bin/env python3
"""Build assets/hero-panel.svg and assets/stack-panel.svg.

Standardized to viewBox="0 0 900 H" using the Obsidian & Crimson visual system.
Pure SVG + CSS animations only (zero <script>, zero external font imports).
"""
from __future__ import annotations

import json
from html import escape
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "assets" / "contributions.json"
HERO_OUT = ROOT / "assets" / "hero-panel.svg"
STACK_OUT = ROOT / "assets" / "stack-panel.svg"

STACK_GROUPS: list[tuple[str, str, list[str]]] = [
    (
        "AI / ML",
        "#E11D48",
        ["PyTorch", "LightGBM", "Scikit-Learn", "MARL / PPO", "QLoRA / NLI", "LangGraph / MCP", "ChromaDB", "SHAP / Grad-CAM"],
    ),
    (
        "BACKEND / SYSTEMS",
        "#FB7185",
        ["Python 3.12", "FastAPI", "Node.js / Express", "SQLite / MongoDB", "Uber H3 / NetworkX", "Pandas / SciPy", "OpenTelemetry"],
    ),
    (
        "FRONTEND",
        "#F43F5E",
        ["Next.js 15", "React / Vite", "TypeScript", "Tailwind CSS", "Leaflet.js", "Streamlit / Plotly"],
    ),
    (
        "DEVOPS / TOOLS",
        "#BE123C",
        ["Docker", "GitHub Actions", "Pytest / Playwright", "Ruff / Mypy", "Vercel / Cloud Run", "Lighthouse / WCAG"],
    ),
]


def build_hero_svg(data: dict[str, Any]) -> str:
    total = int(data.get("total_contributions", 0))
    streak = int(data.get("current_streak", 0))
    repos = int(data.get("public_repos", 0))
    stars = int(data.get("total_stars", 0))
    updated = escape(str(data.get("updated_at_ist", "Live IST")))

    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="900" height="178" viewBox="0 0 900 178" role="img" aria-label="Pyadhindi Lakshmi Narasimha Reddy (Nani) — B.Tech CSE (AI and ML), AI/ML and Full-Stack Engineer, AIR 2026 Springer LNNS Researcher">
  <defs>
    <linearGradient id="hBg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#0B0D12"/>
      <stop offset="55%" stop-color="#0D1117"/>
      <stop offset="100%" stop-color="#161B22"/>
    </linearGradient>
    <radialGradient id="hGlow" cx="85%" cy="30%" r="48%">
      <stop offset="0%" stop-color="#E11D48" stop-opacity="0.22"/>
      <stop offset="60%" stop-color="#881337" stop-opacity="0.07"/>
      <stop offset="100%" stop-color="#0B0D12" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="hBar" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#E11D48"/>
      <stop offset="50%" stop-color="#FB7185"/>
      <stop offset="100%" stop-color="#4C0519"/>
    </linearGradient>
  </defs>
  <style>
    .t {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; }}
    .m {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; }}
    @keyframes pulseRing {{
      0% {{ r: 5; opacity: 0.9; }}
      100% {{ r: 16; opacity: 0; }}
    }}
    @keyframes scanLine {{
      0% {{ transform: translateX(-220px); opacity: 0; }}
      20% {{ opacity: 0.45; }}
      80% {{ opacity: 0.45; }}
      100% {{ transform: translateX(920px); opacity: 0; }}
    }}
    .ring {{ animation: pulseRing 2.6s cubic-bezier(0.2, 0.7, 0.2, 1) infinite; }}
    .scan {{ animation: scanLine 6.5s linear infinite; }}
    @media (prefers-reduced-motion: reduce) {{
      .ring, .scan {{ animation: none; }}
    }}
  </style>

  <!-- Elevated Obsidian Card -->
  <rect x="0.5" y="0.5" width="899" height="177" rx="14" fill="url(#hBg)" stroke="#21262D" stroke-width="1"/>
  <rect x="0.5" y="0.5" width="899" height="177" rx="14" fill="url(#hGlow)"/>
  <rect x="1" y="1" width="898" height="3.5" rx="1.75" fill="url(#hBar)"/>
  <!-- Subtle Animated Crimson Scan Sheen -->
  <rect class="scan" x="0" y="1" width="180" height="3.5" fill="#FB7185" fill-opacity="0.7"/>

  <!-- Left Identity Block -->
  <g transform="translate(28, 32)">
    <circle cx="8" cy="8" r="5" fill="#E11D48"/>
    <circle class="ring" cx="8" cy="8" r="5" fill="none" stroke="#FB7185" stroke-width="1.5"/>
    <text x="22" y="12" class="m" font-size="10.5" font-weight="700" fill="#FB7185" letter-spacing="1.4">SYSTEM ONLINE · BENGALURU, INDIA</text>

    <text x="0" y="46" class="t" font-size="23.5" font-weight="800" fill="#F0F6FC" letter-spacing="0.3">Pyadhindi Lakshmi Narasimha Reddy</text>
    <rect x="456" y="26" width="58" height="24" rx="12" fill="#4C0519" stroke="#E11D48" stroke-width="1"/>
    <text x="485" y="42" text-anchor="middle" class="m" font-size="11" font-weight="700" fill="#FB7185">NANI</text>

    <text x="0" y="72" class="m" font-size="12.5" font-weight="600" fill="#E11D48">B.Tech CSE (AI &amp; ML) · Self-Healing LLM Agents · MARL · Full-Stack Systems</text>
    <text x="0" y="94" class="t" font-size="12" fill="#8B949E">AIR 2026 (Springer LNNS) Co-Author · SACSCJ 2026 Presenter · Building verifiable AI &amp; production web platforms</text>
  </g>

  <!-- Right Live Telemetry Pill Stack -->
  <g transform="translate(650, 26)">
    <rect x="0" y="0" width="222" height="126" rx="10" fill="#0B0D12" fill-opacity="0.75" stroke="#21262D" stroke-width="1"/>
    <text x="14" y="21" class="m" font-size="9.5" font-weight="700" fill="#8B949E" letter-spacing="1">LIVE GITHUB TELEMETRY</text>
    <line x1="14" y1="29" x2="208" y2="29" stroke="#21262D" stroke-width="1"/>

    <text x="14" y="49" class="m" font-size="10.5" fill="#8B949E">365d Commits</text>
    <text x="208" y="49" text-anchor="end" class="m" font-size="11.5" font-weight="700" fill="#F0F6FC">{total:,}</text>

    <text x="14" y="70" class="m" font-size="10.5" fill="#8B949E">Active Streak</text>
    <text x="208" y="70" text-anchor="end" class="m" font-size="11.5" font-weight="700" fill="#FB7185">{streak} days</text>

    <text x="14" y="91" class="m" font-size="10.5" fill="#8B949E">Public Repos</text>
    <text x="208" y="91" text-anchor="end" class="m" font-size="11.5" font-weight="700" fill="#F0F6FC">{repos}</text>

    <text x="14" y="112" class="m" font-size="10.5" fill="#8B949E">GitHub Stars</text>
    <text x="208" y="112" text-anchor="end" class="m" font-size="11.5" font-weight="700" fill="#F0F6FC">{stars}</text>
  </g>

  <!-- Bottom Accent Footer -->
  <line x1="28" y1="148" x2="624" y2="148" stroke="#21262D" stroke-width="1"/>
  <text x="28" y="165" class="m" font-size="9.8" fill="#8B949E">ORCID 0009-0001-6721-2855 · naniprabhas1302.github.io · Synced {updated}</text>
</svg>
"""


def build_stack_svg() -> str:
    height = 248
    rows_svg: list[str] = []
    y_start = 60
    row_h = 44

    for idx, (label, accent, items) in enumerate(STACK_GROUPS):
        ry = y_start + idx * row_h
        # Row container
        rows_svg.append(
            f'<rect x="20" y="{ry}" width="860" height="36" rx="8" fill="#0B0D12" stroke="#21262D" stroke-width="1"/>'
            f'<rect x="20" y="{ry}" width="4" height="36" rx="2" fill="{accent}"/>'
            f'<text x="34" y="{ry + 22}" class="m" font-size="10" font-weight="700" fill="#F0F6FC" letter-spacing="0.6">{escape(label)}</text>'
        )

        # Render crisp monospace pills sized so 100% of items fit cleanly in [164..874]
        px = 164.0
        for item in items:
            pw = max(54.0, len(item) * 5.45 + 15.0)
            if px + pw > 875.0:
                break
            rows_svg.append(
                f'<rect x="{px:.1f}" y="{ry + 6}" width="{pw:.1f}" height="24" rx="6" fill="#161B22" stroke="#21262D" stroke-width="1"/>'
                f'<circle cx="{px + 7.5:.1f}" cy="{ry + 18}" r="2.1" fill="{accent}"/>'
                f'<text x="{px + 13.5:.1f}" y="{ry + 21.5}" class="m" font-size="9.2" fill="#F0F6FC">{escape(item)}</text>'
            )
            px += pw + 5.0

    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="900" height="{height}" viewBox="0 0 900 {height}" role="img" aria-label="Grouped engineering technology stack across AI/ML, Backend/Systems, Frontend, and DevOps/Tools">
  <defs>
    <linearGradient id="sBg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#0B0D12"/>
      <stop offset="60%" stop-color="#0D1117"/>
      <stop offset="100%" stop-color="#161B22"/>
    </linearGradient>
    <linearGradient id="sBar" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#E11D48"/>
      <stop offset="50%" stop-color="#FB7185"/>
      <stop offset="100%" stop-color="#881337"/>
    </linearGradient>
  </defs>
  <style>
    .t {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; }}
    .m {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; }}
  </style>

  <rect x="0.5" y="0.5" width="899" height="{height - 1}" rx="14" fill="url(#sBg)" stroke="#21262D" stroke-width="1"/>
  <rect x="1" y="1" width="898" height="3" rx="1.5" fill="url(#sBar)"/>

  <circle cx="28" cy="29" r="4" fill="#E11D48"/>
  <text x="40" y="33" class="m" font-size="12" font-weight="700" fill="#F0F6FC" letter-spacing="1.2">TECHNICAL STACK MATRIX</text>
  <text x="876" y="33" text-anchor="end" class="m" font-size="10" fill="#8B949E">AI/ML · BACKEND · FRONTEND · DEVOPS</text>

  {"".join(rows_svg)}
</svg>
"""


def main() -> tuple[Path, Path]:
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    hero_svg = build_hero_svg(data)
    stack_svg = build_stack_svg()

    HERO_OUT.write_text(hero_svg, encoding="utf-8")
    STACK_OUT.write_text(stack_svg, encoding="utf-8")
    print(f"[build_panels] wrote {HERO_OUT.relative_to(ROOT)} ({len(hero_svg.encode('utf-8')):,} bytes)")
    print(f"[build_panels] wrote {STACK_OUT.relative_to(ROOT)} ({len(stack_svg.encode('utf-8')):,} bytes)")
    return HERO_OUT, STACK_OUT


if __name__ == "__main__":
    main()
