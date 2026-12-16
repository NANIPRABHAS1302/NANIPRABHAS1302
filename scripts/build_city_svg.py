#!/usr/bin/env python3
"""Build assets/contribution-city.svg — Isometric 3D Skyline + Live Telemetry Footer.

Combines:
  - 52-week 3D isometric contribution skyline (Obsidian & 5-tier Crimson palette)
  - Top HUD overlay (Total Contributions, Current Streak, Longest Streak)
  - Live Telemetry Footer: Top-6 Most Used Languages bar + 2-row legend + 4 dynamic
    Activity / Velocity / Repositories / Impact cards.

Pure SVG + CSS animations only (zero <script>, zero external fonts, <150 KB CI budget).
"""
from __future__ import annotations

import json
from html import escape
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "assets" / "contributions.json"
OUT_PATH = ROOT / "assets" / "contribution-city.svg"

WIDTH = 900
HEIGHT = 556

# 5-tier Obsidian and Crimson intensity palette: (top, left, right, peak_rim)
TIERS: list[tuple[str, str, str, str | None]] = [
    ("#161B22", "#0D1117", "#11161E", None),       # Tier 0: 0 commits
    ("#4C0519", "#2B030E", "#3A0413", None),       # Tier 1: low
    ("#881337", "#520B21", "#6C0F2B", None),       # Tier 2: medium
    ("#BE123C", "#780B26", "#9A0E31", None),       # Tier 3: high
    ("#E11D48", "#8F102D", "#B81439", "#FB7185"),  # Tier 4: peak
]

# Harmonized dark-mode language palette: crimson, rose, amber, cyan, violet, slate
LANG_PALETTE = [
    "#E11D48",
    "#FB7185",
    "#F59E0B",
    "#06B6D4",
    "#8B5CF6",
    "#64748B",
]


def classify_tier(count: int, thresholds: tuple[int, int, int]) -> int:
    if count <= 0:
        return 0
    t1, t2, t3 = thresholds
    if count <= t1:
        return 1
    if count <= t2:
        return 2
    if count <= t3:
        return 3
    return 4


def compute_thresholds(days: list[dict[str, Any]]) -> tuple[int, int, int]:
    non_zero = sorted(int(d["contributionCount"]) for d in days if int(d["contributionCount"]) > 0)
    if not non_zero:
        return (1, 3, 6)
    n = len(non_zero)
    q1 = max(1, non_zero[int(n * 0.35)])
    q2 = max(q1 + 1, non_zero[int(n * 0.70)])
    q3 = max(q2 + 1, non_zero[int(n * 0.90)])
    return (q1, q2, q3)


def prism_height(count: int, max_count: int) -> float:
    if count <= 0:
        return 4.0
    norm = (count / max(max_count, 1)) ** 0.52
    return round(10.0 + norm * 86.0, 1)


def build_language_footer(top_languages: list[dict[str, Any]]) -> str:
    """Render full-width segmented language bar and clean 2-row legend."""
    langs = top_languages[:6]
    if not langs:
        return ""

    bar_x = 24.0
    bar_y = 434.0
    bar_w = 852.0
    bar_h = 10.0

    pct_sum = sum(float(item.get("percent", 0.0)) for item in langs) or 100.0
    segments: list[str] = []
    cx = bar_x
    for idx, item in enumerate(langs):
        color = LANG_PALETTE[idx % len(LANG_PALETTE)]
        if idx == len(langs) - 1:
            seg_w = max(0.0, (bar_x + bar_w) - cx)
        else:
            seg_w = bar_w * (float(item.get("percent", 0.0)) / pct_sum)
        segments.append(
            f'<rect x="{cx:.1f}" y="{bar_y:.1f}" width="{seg_w:.1f}" height="{bar_h:.1f}" fill="{color}"/>'
        )
        cx += seg_w

    # 2-row legend (3 columns per row)
    legend_items: list[str] = []
    col_xs = [24.0, 314.0, 604.0]
    for idx, item in enumerate(langs):
        row = idx // 3
        col = idx % 3
        lx = col_xs[col]
        ly = 459.0 + row * 17.0
        color = LANG_PALETTE[idx % len(LANG_PALETTE)]
        name = escape(str(item.get("name", "Unknown")))
        pct = float(item.get("percent", 0.0))
        legend_items.append(
            f'<circle cx="{lx + 4.5:.1f}" cy="{ly - 3.5:.1f}" r="3.6" fill="{color}"/>'
            f'<text x="{lx + 14.0:.1f}" y="{ly:.1f}" class="m" font-size="10.2" font-weight="600" fill="#F0F6FC">{name}</text>'
            f'<text x="{lx + 258.0:.1f}" y="{ly:.1f}" text-anchor="end" class="m" font-size="10.2" fill="#8B949E">{pct:.1f}%</text>'
        )

    return (
        f'<text x="24" y="424" class="m" font-size="9.5" font-weight="700" fill="#8B949E" letter-spacing="1.0">MOST USED LANGUAGES · OWNED NON-FORK REPOSITORIES</text>'
        f'<rect x="{bar_x:.1f}" y="{bar_y:.1f}" width="{bar_w:.1f}" height="{bar_h:.1f}" rx="5" fill="#161B22"/>'
        f'<g clip-path="url(#langBarClip)">{"".join(segments)}</g>'
        f'<rect x="{bar_x:.1f}" y="{bar_y:.1f}" width="{bar_w:.1f}" height="{bar_h:.1f}" rx="5" fill="none" stroke="#21262D" stroke-width="0.8"/>'
        f'{"".join(legend_items)}'
    )


def build_telemetry_cards(data: dict[str, Any]) -> str:
    """Render 4 compact dark telemetry cards (Activity, Velocity, Repositories, Impact)."""
    commits = int(data.get("total_commit_contributions", data.get("total_contributions", 0)))
    prs = int(data.get("total_pr_contributions", 0))
    issues = int(data.get("total_issue_contributions", 0))
    peak_day = int((data.get("best_day") or {}).get("contributionCount", 0))
    avg_day = float(data.get("avg_per_day", round(int(data.get("total_contributions", 0)) / 365.0, 2)))
    public_repos = int(data.get("public_repos", 0))
    releases = int(data.get("total_releases", 0))
    stars = int(data.get("total_stars", 0))
    forks = int(data.get("total_forks", 0))

    cards = [
        ("ACTIVITY (365D)", f"{commits:,} Commits · {prs} PRs · {issues} Issues", "#E11D48"),
        ("VELOCITY", f"Peak {peak_day}/day · Avg {avg_day:.2f}/day", "#FB7185"),
        ("REPOSITORIES", f"{public_repos} Public · {releases} Releases", "#F59E0B"),
        ("IMPACT", f"{stars} Stars · {forks} Forks", "#06B6D4"),
    ]

    card_w = 205.5
    gap = 10.0
    y = 492.0
    out: list[str] = []
    for idx, (label, value, accent) in enumerate(cards):
        x = 24.0 + idx * (card_w + gap)
        out.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{card_w:.1f}" height="48" rx="8" fill="url(#hudCard)" stroke="#21262D" stroke-width="1"/>'
            f'<rect x="{x:.1f}" y="{y:.1f}" width="3.5" height="48" rx="1.75" fill="{accent}"/>'
            f'<text x="{x + 12.0:.1f}" y="{y + 18.0:.1f}" class="m" font-size="8.8" font-weight="700" fill="#8B949E" letter-spacing="0.8">{escape(label)}</text>'
            f'<text x="{x + 12.0:.1f}" y="{y + 36.5:.1f}" class="m" font-size="10.3" font-weight="700" fill="#F0F6FC">{escape(value)}</text>'
        )
    return "".join(out)


def build_svg(data: dict[str, Any]) -> str:
    weeks: list[list[dict[str, Any]]] = data.get("weeks", [])
    days: list[dict[str, Any]] = data.get("days", [])
    num_weeks = max(len(weeks), 1)
    max_count = max((int(d["contributionCount"]) for d in days), default=1)
    thresholds = compute_thresholds(days)

    step_wx = 12.2
    step_wy = 3.25
    step_dx = 11.4
    step_dy = 6.2
    half_w = 5.4
    half_h = 2.75

    origin_x = 166.0
    origin_y = 148.0

    prisms: list[str] = []
    for w_idx, week in enumerate(weeks):
        for day in sorted(week, key=lambda item: int(item["weekday"])):
            d_idx = int(day["weekday"])
            count = int(day["contributionCount"])
            tier = classify_tier(count, thresholds)
            h = prism_height(count, max_count)

            cx = origin_x + w_idx * step_wx - d_idx * step_dx
            cy = origin_y + w_idx * step_wy + d_idx * step_dy

            tx, ty = cx, cy - h - half_h
            rx, ry = cx + half_w, cy - h
            bx, by = cx, cy - h + half_h
            lx, ly = cx - half_w, cy - h

            brx, bry = rx, cy
            bbx, bby = bx, cy + half_h
            blx, bly = lx, cy

            c_top, c_left, c_right, c_rim = TIERS[tier]
            left_pts = f"{lx:.1f},{ly:.1f} {bx:.1f},{by:.1f} {bbx:.1f},{bby:.1f} {blx:.1f},{bly:.1f}"
            right_pts = f"{bx:.1f},{by:.1f} {rx:.1f},{ry:.1f} {brx:.1f},{bry:.1f} {bbx:.1f},{bby:.1f}"
            top_pts = f"{tx:.1f},{ty:.1f} {rx:.1f},{ry:.1f} {bx:.1f},{by:.1f} {lx:.1f},{ly:.1f}"

            cls = ' class="pk"' if tier == 4 else ""
            stroke = f' stroke="{c_rim}" stroke-width="0.6"' if c_rim else ""
            prisms.append(
                f'<g{cls}>'
                f'<polygon points="{left_pts}" fill="{c_left}"/>'
                f'<polygon points="{right_pts}" fill="{c_right}"/>'
                f'<polygon points="{top_pts}" fill="{c_top}"{stroke}/>'
                f"</g>"
            )

    total = int(data.get("total_contributions", 0))
    streak = int(data.get("current_streak", 0))
    longest = int(data.get("longest_streak", 0))
    best_cnt = int((data.get("best_day") or {}).get("contributionCount", 0))
    updated = escape(str(data.get("updated_at_ist", "Live IST")))
    user = escape(str(data.get("username", "NANIPRABHAS1302")))

    p_top_x, p_top_y = origin_x, origin_y - 10
    p_right_x = origin_x + (num_weeks - 1) * step_wx + 14
    p_right_y = origin_y + (num_weeks - 1) * step_wy + 2
    p_bot_x = origin_x + (num_weeks - 1) * step_wx - 6 * step_dx
    p_bot_y = origin_y + (num_weeks - 1) * step_wy + 6 * step_dy + 14
    p_left_x = origin_x - 6 * step_dx - 14
    p_left_y = origin_y + 6 * step_dy + 2
    platform_pts = (
        f"{p_top_x:.1f},{p_top_y:.1f} {p_right_x:.1f},{p_right_y:.1f} "
        f"{p_bot_x:.1f},{p_bot_y:.1f} {p_left_x:.1f},{p_left_y:.1f}"
    )

    legend_swatches = "".join(
        f'<rect x="{162 + i * 16}" y="378" width="11" height="11" rx="2.5" fill="{TIERS[i][0]}" '
        f'stroke="{TIERS[i][3] or "#21262D"}" stroke-width="0.7"/>'
        for i in range(5)
    )

    lang_footer = build_language_footer(data.get("top_languages") or [])
    telemetry_cards = build_telemetry_cards(data)

    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-label="Isometric 3D GitHub contribution skyline and live telemetry for {user}: {total} contributions, {streak}-day current streak, {longest}-day longest streak">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#0B0D12"/>
      <stop offset="55%" stop-color="#0D1117"/>
      <stop offset="100%" stop-color="#161B22"/>
    </linearGradient>
    <linearGradient id="hudCard" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#161B22"/>
      <stop offset="100%" stop-color="#0D1117"/>
    </linearGradient>
    <radialGradient id="crimsonGlow" cx="55%" cy="42%" r="46%">
      <stop offset="0%" stop-color="#E11D48" stop-opacity="0.16"/>
      <stop offset="55%" stop-color="#881337" stop-opacity="0.06"/>
      <stop offset="100%" stop-color="#0B0D12" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="accentBar" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#E11D48"/>
      <stop offset="50%" stop-color="#FB7185"/>
      <stop offset="100%" stop-color="#881337"/>
    </linearGradient>
    <clipPath id="langBarClip">
      <rect x="24" y="434" width="852" height="10" rx="5"/>
    </clipPath>
  </defs>
  <style>
    .t {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; }}
    .m {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; }}
    @keyframes pkGlow {{
      0%, 100% {{ opacity: 0.92; }}
      50% {{ opacity: 1; }}
    }}
    @keyframes liveDot {{
      0%, 100% {{ opacity: 1; }}
      50% {{ opacity: 0.35; }}
    }}
    .pk {{ animation: pkGlow 3.2s ease-in-out infinite; }}
    .dot {{ animation: liveDot 2.2s ease-in-out infinite; }}
    @media (prefers-reduced-motion: reduce) {{
      .pk, .dot {{ animation: none; }}
    }}
  </style>

  <!-- Obsidian Frame -->
  <rect x="0.5" y="0.5" width="{WIDTH - 1}" height="{HEIGHT - 1}" rx="14" fill="url(#bg)" stroke="#21262D" stroke-width="1"/>
  <rect x="1" y="1" width="{WIDTH - 2}" height="3" rx="1.5" fill="url(#accentBar)"/>
  <ellipse cx="470" cy="240" rx="370" ry="135" fill="url(#crimsonGlow)"/>

  <!-- Top HUD Header -->
  <circle cx="28" cy="31" r="4.5" fill="#E11D48" class="dot"/>
  <text x="41" y="35" class="m" font-size="12.5" font-weight="700" fill="#F0F6FC" letter-spacing="1.2">CONTRIBUTION SKYLINE</text>
  <text x="41" y="52" class="t" font-size="11" fill="#8B949E">@{user} · 52-Week 3D Isometric Commit Density · Peak Day: {best_cnt}</text>

  <!-- HUD KPI Cards -->
  <g transform="translate(500, 16)">
    <rect x="0" y="0" width="120" height="46" rx="8" fill="url(#hudCard)" stroke="#21262D" stroke-width="1"/>
    <text x="12" y="18" class="m" font-size="9" fill="#8B949E" letter-spacing="0.8">TOTAL (365D)</text>
    <text x="12" y="36" class="m" font-size="16" font-weight="700" fill="#F0F6FC">{total:,}</text>

    <rect x="130" y="0" width="120" height="46" rx="8" fill="url(#hudCard)" stroke="#E11D48" stroke-opacity="0.55" stroke-width="1"/>
    <text x="142" y="18" class="m" font-size="9" fill="#FB7185" letter-spacing="0.8">CURRENT STREAK</text>
    <text x="142" y="36" class="m" font-size="16" font-weight="700" fill="#F0F6FC">{streak} days</text>

    <rect x="260" y="0" width="120" height="46" rx="8" fill="url(#hudCard)" stroke="#21262D" stroke-width="1"/>
    <text x="272" y="18" class="m" font-size="9" fill="#8B949E" letter-spacing="0.8">LONGEST STREAK</text>
    <text x="272" y="36" class="m" font-size="16" font-weight="700" fill="#F0F6FC">{longest} days</text>
  </g>

  <!-- Isometric Base Slab and Skyline -->
  <polygon points="{platform_pts}" fill="#090B10" stroke="#21262D" stroke-width="1"/>
  <g id="skyline">
    {"".join(prisms)}
  </g>

  <!-- Intensity Legend Row -->
  <line x1="20" y1="366" x2="880" y2="366" stroke="#21262D" stroke-width="1"/>
  <text x="24" y="388" class="m" font-size="10" fill="#8B949E">INTENSITY SCALE · Less</text>
  {legend_swatches}
  <text x="248" y="388" class="m" font-size="10" fill="#FB7185">Peak</text>
  <text x="876" y="388" text-anchor="end" class="m" font-size="10" fill="#8B949E">Updated {updated}</text>

  <!-- Live Telemetry Footer Divider -->
  <line x1="20" y1="404" x2="880" y2="404" stroke="#21262D" stroke-width="1"/>

  <!-- Live Languages and Activity Telemetry -->
  <g id="live-telemetry-footer">
    {lang_footer}
    {telemetry_cards}
  </g>
</svg>
"""


def main() -> Path:
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    svg = build_svg(data)
    OUT_PATH.write_text(svg, encoding="utf-8")
    print(f"[build_city_svg] wrote {OUT_PATH.relative_to(ROOT)} ({len(svg.encode('utf-8')):,} bytes)")
    return OUT_PATH


if __name__ == "__main__":
    main()
