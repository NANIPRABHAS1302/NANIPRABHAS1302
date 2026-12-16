#!/usr/bin/env python3
"""Build assets/contribution-fishtank.svg — Dark Obsidian & Crimson Aquarium.

Active commit days glow as permanent crimson/obsidian coral blocks.
Empty days start visible as dim food pellets (#1F2937).
A stylized crimson/silver fish swims smoothly along a path visiting every empty
cell via SMIL <animateMotion rotate="auto">, eating each pellet right on arrival
via synchronized SMIL <animate> opacity transitions, then resets cleanly.

Pure SVG + CSS/SMIL only (zero <script>, zero external fonts, GitHub Camo safe).
"""
from __future__ import annotations

import json
import math
from html import escape
from pathlib import Path
from typing import Any

# Top-level animation speed constant for easy tuning
LOOP_DURATION_SEC = 28

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "assets" / "contributions.json"
OUT_PATH = ROOT / "assets" / "contribution-fishtank.svg"

WIDTH = 900
HEIGHT = 276

CORAL_COLORS = {
    1: ("#4C0519", "#6B0B24"),
    2: ("#881337", "#A31A44"),
    3: ("#BE123C", "#E11D48"),
    4: ("#E11D48", "#FB7185"),
}


def compute_thresholds(days: list[dict[str, Any]]) -> tuple[int, int, int]:
    non_zero = sorted(int(d["contributionCount"]) for d in days if int(d["contributionCount"]) > 0)
    if not non_zero:
        return (1, 3, 6)
    n = len(non_zero)
    q1 = max(1, non_zero[int(n * 0.35)])
    q2 = max(q1 + 1, non_zero[int(n * 0.70)])
    q3 = max(q2 + 1, non_zero[int(n * 0.90)])
    return (q1, q2, q3)


def coral_tier(count: int, thresholds: tuple[int, int, int]) -> int:
    t1, t2, t3 = thresholds
    if count <= t1:
        return 1
    if count <= t2:
        return 2
    if count <= t3:
        return 3
    return 4


def build_smooth_path(points: list[tuple[float, float]]) -> tuple[str, list[float]]:
    """Build a smooth SVG path visiting points and return (d_attr, arrival_fractions)."""
    if len(points) < 2:
        # Fallback graceful figure-8 patrol loop when 0 empty cells exist
        return (
            "M 80 140 C 260 80 640 200 820 140 C 640 80 260 200 80 140",
            [],
        )

    # Close the loop cleanly via a gentle bottom return curve so the fish never snaps
    exit_x, exit_y = points[-1]
    start_x, start_y = points[0]
    loop_pts = list(points) + [(852.0, min(214.0, exit_y + 18.0)), (48.0, 214.0), (start_x, start_y)]

    # Compute cumulative Euclidean distances for accurate SMIL keyTime synchronization
    cum_dist = [0.0]
    for i in range(1, len(loop_pts)):
        x0, y0 = loop_pts[i - 1]
        x1, y1 = loop_pts[i]
        cum_dist.append(cum_dist[-1] + math.hypot(x1 - x0, y1 - y0))
    total_len = max(cum_dist[-1], 1.0)

    # Smooth Catmull-Rom to cubic Bezier segments passing directly through every waypoint
    d_parts = [f"M {loop_pts[0][0]:.1f} {loop_pts[0][1]:.1f}"]
    n = len(loop_pts)
    tension = 0.22  # Tight enough to pass smoothly through grid rows without overshoot
    for i in range(n - 1):
        p0 = loop_pts[max(0, i - 1)]
        p1 = loop_pts[i]
        p2 = loop_pts[i + 1]
        p3 = loop_pts[min(n - 1, i + 2)]

        c1x = p1[0] + (p2[0] - p0[0]) * tension
        c1y = p1[1] + (p2[1] - p0[1]) * tension
        c2x = p2[0] - (p3[0] - p1[0]) * tension
        c2y = p2[1] - (p3[1] - p1[1]) * tension
        d_parts.append(
            f"C {c1x:.1f} {c1y:.1f} {c2x:.1f} {c2y:.1f} {p2[0]:.1f} {p2[1]:.1f}"
        )

    arrival_fracs = [cum_dist[i] / total_len for i in range(len(points))]
    return " ".join(d_parts), arrival_fracs


def build_svg(data: dict[str, Any]) -> str:
    weeks: list[list[dict[str, Any]]] = data.get("weeks", [])
    days: list[dict[str, Any]] = data.get("days", [])
    thresholds = compute_thresholds(days)
    num_weeks = max(len(weeks), 1)

    # Grid geometry inside aquarium tank
    cell = 11.6
    pitch = 15.2
    grid_w = (num_weeks - 1) * pitch + cell
    start_x = (WIDTH - grid_w) / 2.0
    start_y = 82.0

    corals: list[str] = []
    empty_by_row: dict[int, list[tuple[int, float, float, float, float]]] = {r: [] for r in range(7)}
    active_count = 0

    for w_idx, week in enumerate(weeks):
        for day in week:
            r = int(day["weekday"])
            cnt = int(day["contributionCount"])
            x = start_x + w_idx * pitch
            y = start_y + r * pitch
            cx = x + cell / 2.0
            cy = y + cell / 2.0

            if cnt > 0:
                active_count += 1
                tier = coral_tier(cnt, thresholds)
                fill, rim = CORAL_COLORS[tier]
                sw = "0.8" if tier == 4 else "0.5"
                corals.append(
                    f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell:.1f}" height="{cell:.1f}" '
                    f'rx="2.6" fill="{fill}" stroke="{rim}" stroke-width="{sw}"/>'
                )
            else:
                empty_by_row[r].append((w_idx, x, y, cx, cy))

    # Serpentine row order: even rows swim left->right, odd rows swim right->left
    ordered_empty: list[tuple[float, float, float, float]] = []
    for r in range(7):
        row_items = sorted(empty_by_row[r], key=lambda item: item[0], reverse=(r % 2 == 1))
        for _, x, y, cx, cy in row_items:
            ordered_empty.append((x, y, cx, cy))

    waypoints = [(cx, cy) for (_, _, cx, cy) in ordered_empty]
    swim_d, arrival_fracs = build_smooth_path(waypoints)

    # Emit food pellets synchronized with fish arrival times (strictly monotonic keyTimes)
    pellets: list[str] = []
    dur_str = f"{LOOP_DURATION_SEC}s"
    for (x, y, _, _), frac in zip(ordered_empty, arrival_fracs):
        t_hit = min(0.955, max(0.012, frac))
        t_pre = max(0.004, t_hit - 0.008)
        t_reset = 0.985
        kt = f"0;{t_pre:.4f};{t_hit:.4f};{t_reset:.3f};1"
        pellets.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell:.1f}" height="{cell:.1f}" rx="2.6" '
            f'fill="#1F2937" stroke="#2D3748" stroke-width="0.6" opacity="0.9">'
            f'<animate attributeName="opacity" values="0.9;0.9;0;0;0.9" keyTimes="{kt}" '
            f'dur="{dur_str}" repeatCount="indefinite"/>'
            f"</rect>"
        )

    empty_count = len(ordered_empty)
    user = escape(str(data.get("username", "NANIPRABHAS1302")))
    updated = escape(str(data.get("updated_at_ist", "Live IST")))

    # Subtle ambient rising bubbles (pure SMIL)
    bubbles = "".join(
        f'<circle cx="{bx}" cy="230" r="{br}" fill="#FB7185" fill-opacity="0.22">'
        f'<animate attributeName="cy" values="232;68" dur="{bd}s" begin="-{bb}s" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values="0;0.45;0" dur="{bd}s" begin="-{bb}s" repeatCount="indefinite"/>'
        f"</circle>"
        for bx, br, bd, bb in [
            (92, 2.2, 7.5, 1.2),
            (238, 1.8, 9.0, 4.1),
            (412, 2.6, 8.2, 2.7),
            (618, 2.0, 10.0, 6.3),
            (796, 2.4, 7.8, 0.8),
        ]
    )

    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-label="Animated contribution aquarium for {user}: {active_count} glowing crimson commit coral blocks and a crimson-silver fish sweeping {empty_count} empty day pellets every {LOOP_DURATION_SEC} seconds">
  <defs>
    <linearGradient id="tankBg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#0B0D12"/>
      <stop offset="40%" stop-color="#0D1117"/>
      <stop offset="100%" stop-color="#111622"/>
    </linearGradient>
    <linearGradient id="waterTint" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#161B22" stop-opacity="0.55"/>
      <stop offset="50%" stop-color="#0D1117" stop-opacity="0.2"/>
      <stop offset="100%" stop-color="#4C0519" stop-opacity="0.25"/>
    </linearGradient>
    <linearGradient id="fishBody" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#E11D48"/>
      <stop offset="52%" stop-color="#F0F6FC"/>
      <stop offset="100%" stop-color="#94A3B8"/>
    </linearGradient>
    <linearGradient id="accentTop" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#881337"/>
      <stop offset="50%" stop-color="#E11D48"/>
      <stop offset="100%" stop-color="#FB7185"/>
    </linearGradient>
    <path id="swim-path" d="{swim_d}"/>
  </defs>
  <style>
    .t {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; }}
    .m {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; }}
    @keyframes waveShift {{
      0%, 100% {{ transform: translateX(0px); }}
      50% {{ transform: translateX(18px); }}
    }}
    @keyframes tailWag {{
      0%, 100% {{ transform: scaleY(1); }}
      50% {{ transform: scaleY(0.68); }}
    }}
    .wave {{ animation: waveShift 6.5s ease-in-out infinite; }}
    .tail {{ transform-origin: -8px 0px; animation: tailWag 0.36s ease-in-out infinite; }}
    @media (prefers-reduced-motion: reduce) {{
      .wave, .tail {{ animation: none; }}
    }}
  </style>

  <!-- Tank Outer Frame -->
  <rect x="0.5" y="0.5" width="{WIDTH - 1}" height="{HEIGHT - 1}" rx="14" fill="url(#tankBg)" stroke="#21262D" stroke-width="1"/>
  <rect x="1" y="1" width="{WIDTH - 2}" height="3" rx="1.5" fill="url(#accentTop)"/>

  <!-- Header HUD -->
  <circle cx="28" cy="29" r="4" fill="#FB7185"/>
  <text x="40" y="33" class="m" font-size="12" font-weight="700" fill="#F0F6FC" letter-spacing="1.2">CONTRIBUTION AQUARIUM</text>
  <text x="40" y="49" class="t" font-size="10.8" fill="#8B949E">Active commit days glow as crimson coral · Fish clears {empty_count} empty-day pellets every {LOOP_DURATION_SEC}s</text>

  <g transform="translate(650, 16)">
    <rect x="0" y="0" width="230" height="32" rx="8" fill="#0D1117" stroke="#21262D" stroke-width="1"/>
    <circle cx="14" cy="16" r="3.5" fill="#E11D48"/>
    <text x="24" y="20" class="m" font-size="10" fill="#F0F6FC">{active_count} active</text>
    <circle cx="102" cy="16" r="3.5" fill="#4B5563"/>
    <text x="112" y="20" class="m" font-size="10" fill="#8B949E">{empty_count} pellets · {LOOP_DURATION_SEC}s</text>
  </g>

  <!-- Inner Glass Aquarium Viewport -->
  <rect x="20" y="62" width="860" height="174" rx="10" fill="url(#waterTint)" stroke="#21262D" stroke-width="1"/>
  <!-- Subtle Caustic Surface Wave -->
  <path class="wave" d="M 24 72 Q 130 66 236 72 T 448 72 T 660 72 T 872 72" fill="none" stroke="#FB7185" stroke-opacity="0.18" stroke-width="1.2"/>
  <!-- Subtle Swim Guide Trace -->
  <use href="#swim-path" fill="none" stroke="#E11D48" stroke-opacity="0.07" stroke-width="1" stroke-dasharray="3 5"/>

  <!-- Rising Bubbles -->
  <g>{bubbles}</g>

  <!-- Empty Day Food Pellets (fade out when fish arrives) -->
  <g id="food-pellets">{"".join(pellets)}</g>

  <!-- Active Commit Coral Blocks (permanent glowing crimson) -->
  <g id="commit-corals">{"".join(corals)}</g>

  <!-- Stylized Crimson and Silver Fish Animated Along Swim Path -->
  <g id="crimson-fish">
    <animateMotion dur="{dur_str}" repeatCount="indefinite" rotate="auto" calcMode="linear">
      <mpath href="#swim-path"/>
    </animateMotion>
    <!-- Soft Glow Halo -->
    <ellipse cx="0" cy="0" rx="15" ry="8" fill="#E11D48" fill-opacity="0.16"/>
    <!-- Animated Tail Fin -->
    <polygon class="tail" points="-8,0 -16,-6.5 -13.5,0 -16,6.5" fill="#E11D48"/>
    <!-- Dorsal and Ventral Fins -->
    <path d="M -3,-4.5 Q 1,-9.5 5,-4 Z" fill="#FB7185" fill-opacity="0.9"/>
    <path d="M -2,4 Q 1,8 4,3.5 Z" fill="#BE123C" fill-opacity="0.85"/>
    <!-- Sleek Silver-Crimson Body -->
    <path d="M -9,0 C -6,-6.2 4,-6.2 11,0 C 4,6.2 -6,6.2 -9,0 Z" fill="url(#fishBody)" stroke="#F0F6FC" stroke-opacity="0.5" stroke-width="0.6"/>
    <!-- Crimson Gill Accent and Bright Eye -->
    <path d="M 3,-3.2 Q 1.5,0 3,3.2" fill="none" stroke="#E11D48" stroke-width="1.1"/>
    <circle cx="6.2" cy="-1.3" r="1.4" fill="#0B0D12"/>
    <circle cx="6.6" cy="-1.6" r="0.5" fill="#FFFFFF"/>
  </g>

  <!-- Aquarium Seabed and Footer -->
  <line x1="20" y1="246" x2="880" y2="246" stroke="#21262D" stroke-width="1"/>
  <rect x="24" y="254" width="10" height="10" rx="2.2" fill="#E11D48" stroke="#FB7185" stroke-width="0.6"/>
  <text x="40" y="263" class="m" font-size="10" fill="#8B949E">Commit coral (persistent)</text>
  <rect x="210" y="254" width="10" height="10" rx="2.2" fill="#1F2937" stroke="#2D3748" stroke-width="0.6"/>
  <text x="226" y="263" class="m" font-size="10" fill="#8B949E">Empty-day pellet (eaten on pass)</text>
  <text x="876" y="263" text-anchor="end" class="m" font-size="10" fill="#8B949E">@{user} · {updated}</text>
</svg>
"""


def main() -> Path:
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    svg = build_svg(data)
    OUT_PATH.write_text(svg, encoding="utf-8")
    print(f"[build_fishtank_svg] wrote {OUT_PATH.relative_to(ROOT)} ({len(svg.encode('utf-8')):,} bytes)")
    return OUT_PATH


if __name__ == "__main__":
    main()
