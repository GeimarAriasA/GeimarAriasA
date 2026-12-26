#!/usr/bin/env python3
"""Generates a custom Cyberpunk Neon Colibri (Hummingbird) Contribution Grid SVG."""

import json
import os
import urllib.request
from datetime import datetime, timezone

USERNAME = os.environ.get("GITHUB_USERNAME", "GeimarAriasA")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
OUT_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "assets",
    "cyber-colibri-grid.svg",
)

LEVEL_COLORS = {
    "NONE": "#12182f",
    "FIRST_QUARTILE": "#3c096c",
    "SECOND_QUARTILE": "#7b2cbf",
    "THIRD_QUARTILE": "#00d4ff",
    "FOURTH_QUARTILE": "#ff00a8",
}


def fetch_contributions():
    query = """
    query($login: String!) {
      user(login: $login) {
        contributionsCollection {
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays {
                contributionCount
                contributionLevel
                date
              }
            }
          }
        }
      }
    }
    """
    payload = json.dumps({"query": query, "variables": {"login": USERNAME}}).encode("utf-8")
    headers = {
        "Content-Type": "application/json",
        "User-Agent": "GeimarAriasA-CyberColibri-Generator",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request("https://api.github.com/graphql", data=payload, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        res = json.loads(resp.read().decode("utf-8"))
    cal = res["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    return cal["totalContributions"], cal["weeks"]


def render_svg(total: int, weeks: list) -> str:
    # Show up to the last 52 weeks cleanly centered in 900x215
    weeks = weeks[-52:]
    cell = 12
    gap = 4
    step = cell + gap
    grid_w = len(weeks) * step - gap
    origin_x = (900 - grid_w) / 2
    origin_y = 62

    rects = []
    active_points = []
    for w_idx, week in enumerate(weeks):
        for d_idx, day in enumerate(week.get("contributionDays", [])):
            x = round(origin_x + w_idx * step, 1)
            y = round(origin_y + d_idx * step, 1)
            level = day.get("contributionLevel", "NONE")
            fill = LEVEL_COLORS.get(level, "#12182f")
            extra = ""
            if level in ("THIRD_QUARTILE", "FOURTH_QUARTILE"):
                extra = ' filter="url(#cellGlow)"'
                active_points.append((x + cell / 2, y + cell / 2))
            elif level in ("FIRST_QUARTILE", "SECOND_QUARTILE"):
                active_points.append((x + cell / 2, y + cell / 2))
            rects.append(
                f'    <rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="3" fill="{fill}"{extra}/>'
            )

    # Smooth flight path across the contribution grid for the cyberpunk colibri
    flight_path = (
        "M 55 135 "
        "C 145 58, 225 162, 330 105 "
        "C 430 50, 520 165, 625 98 "
        "C 715 44, 790 148, 848 92 "
        "C 790 156, 680 175, 560 128 "
        "C 440 82, 320 174, 200 124 "
        "C 130 96, 88 158, 55 135 Z"
    )

    # Sparkle pollen / neon nectar particles along active cells (up to 8)
    sparks = []
    if active_points:
        stride = max(1, len(active_points) // 8)
        for idx, (px, py) in enumerate(active_points[::stride][:8]):
            delay = round(idx * 0.45, 2)
            color = "#00f5ff" if idx % 2 == 0 else "#ff00a8"
            sparks.append(
                f'    <circle cx="{px:.1f}" cy="{py:.1f}" r="2.6" fill="{color}" filter="url(#neonGlow)">'
                f'<animate attributeName="opacity" values="0.2;1;0.2" dur="2.2s" begin="{delay}s" repeatCount="indefinite"/>'
                f'<animate attributeName="r" values="1.8;3.6;1.8" dur="2.2s" begin="{delay}s" repeatCount="indefinite"/>'
                f"</circle>"
            )

    updated = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 218" width="100%" height="218" role="img" aria-label="Cyberpunk Neon Colibri Contribution Grid">
  <defs>
    <linearGradient id="gridBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#060916"/>
      <stop offset="55%" stop-color="#0b1026"/>
      <stop offset="100%" stop-color="#140826"/>
    </linearGradient>
    <linearGradient id="frameNeon" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#00f5ff"/>
      <stop offset="50%" stop-color="#00ffa3"/>
      <stop offset="100%" stop-color="#ff00a8"/>
    </linearGradient>
    <linearGradient id="wingGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#00f5ff"/>
      <stop offset="55%" stop-color="#9d4edd"/>
      <stop offset="100%" stop-color="#ff00a8"/>
    </linearGradient>
    <linearGradient id="bodyGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#00ffa3"/>
      <stop offset="55%" stop-color="#00f5ff"/>
      <stop offset="100%" stop-color="#ff00a8"/>
    </linearGradient>
    <filter id="neonGlow" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="2.6" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
    <filter id="cellGlow" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="1.6" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
  </defs>

  <style>
    .mono {{
      font-family: 'JetBrains Mono', 'Fira Code', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    }}
    .trail {{
      stroke-dasharray: 95 620;
      animation: trailFlow 14s linear infinite;
    }}
    .wing-top {{
      transform-origin: -2px -2px;
      animation: flapTop 0.16s ease-in-out infinite alternate;
    }}
    .wing-back {{
      transform-origin: -4px 0px;
      animation: flapBack 0.16s ease-in-out infinite alternate;
    }}
    @keyframes trailFlow {{
      from {{ stroke-dashoffset: 715; }}
      to {{ stroke-dashoffset: 0; }}
    }}
    @keyframes flapTop {{
      from {{ transform: rotate(-28deg) scaleY(1); }}
      to {{ transform: rotate(22deg) scaleY(0.55); }}
    }}
    @keyframes flapBack {{
      from {{ transform: rotate(18deg) scaleY(0.65); }}
      to {{ transform: rotate(-24deg) scaleY(1); }}
    }}
  </style>

  <!-- Card Frame -->
  <rect x="6" y="6" width="888" height="206" rx="12" fill="url(#gridBg)" stroke="url(#frameNeon)" stroke-width="1.3" stroke-opacity="0.8"/>

  <!-- Top HUD Bar -->
  <text x="28" y="34" class="mono" font-size="12" fill="#00f5ff">// COLIBRI_NEON.EXE — CONTRIBUTION MATRIX</text>
  <text x="462" y="34" class="mono" font-size="11" fill="#00ffa3">ORIGIN: COLOMBIA</text>
  <text x="872" y="34" text-anchor="end" class="mono" font-size="11" fill="#ff6ec7">{total} CONTRIBUTIONS // SYNC {updated}</text>
  <line x1="28" y1="45" x2="872" y2="45" stroke="url(#frameNeon)" stroke-opacity="0.32"/>

  <!-- Contribution Matrix Cells -->
  <g>
{chr(10).join(rects)}
  </g>

  <!-- Subtle Flight Path & Neon Energy Trail -->
  <path id="colibriPath" d="{flight_path}" fill="none" stroke="#00f5ff" stroke-opacity="0.14" stroke-width="1.5" stroke-dasharray="4 6"/>
  <path class="trail" d="{flight_path}" fill="none" stroke="url(#frameNeon)" stroke-width="2.4" stroke-linecap="round" filter="url(#neonGlow)"/>

  <!-- Active Cell Neon Nectar Sparks -->
  <g>
{chr(10).join(sparks)}
  </g>

  <!-- Animated Cyberpunk Geometric Colibri (Hummingbird) -->
  <g filter="url(#neonGlow)">
    <animateMotion dur="14s" repeatCount="indefinite" rotate="auto">
      <mpath href="#colibriPath"/>
    </animateMotion>
    <!-- Back Wing -->
    <polygon class="wing-back" points="-4,-1 -24,-20 -10,-22 4,-4" fill="#ff00a8" fill-opacity="0.72" stroke="#ff6ec7" stroke-width="0.9"/>
    <!-- Tail Feathers -->
    <polygon points="-14,2 -30,10 -24,3 -32,-1 -15,-2" fill="#9d4edd" stroke="#00f5ff" stroke-width="0.8"/>
    <!-- Sleek Geometric Body -->
    <polygon points="-15,1 -3,-6 11,-4 15,0 6,6 -8,5" fill="url(#bodyGrad)" stroke="#ffffff" stroke-width="0.7"/>
    <!-- Head & Long Beak -->
    <polygon points="10,-5 17,-4 16,1 10,1" fill="#00f5ff"/>
    <polygon points="16,-3 33,-2 16,0" fill="#00ffa3"/>
    <!-- Glowing Cyber Eye -->
    <circle cx="13.5" cy="-2.2" r="1.3" fill="#ffffff"/>
    <!-- Front Wing -->
    <polygon class="wing-top" points="-2,-2 -20,-26 -4,-23 6,-4" fill="url(#wingGrad)" fill-opacity="0.92" stroke="#00f5ff" stroke-width="1"/>
  </g>

  <!-- Bottom Legend -->
  <text x="28" y="196" class="mono" font-size="10.5" fill="#8b949e">FAUNA_ID: COLIBRÍ CIBERNÉTICO</text>
  <g transform="translate(716, 186)">
    <text x="-38" y="9" class="mono" font-size="10" fill="#8b949e">LESS</text>
    <rect x="0" y="0" width="11" height="11" rx="2.5" fill="#12182f"/>
    <rect x="16" y="0" width="11" height="11" rx="2.5" fill="#3c096c"/>
    <rect x="32" y="0" width="11" height="11" rx="2.5" fill="#7b2cbf"/>
    <rect x="48" y="0" width="11" height="11" rx="2.5" fill="#00d4ff"/>
    <rect x="64" y="0" width="11" height="11" rx="2.5" fill="#ff00a8"/>
    <text x="82" y="9" class="mono" font-size="10" fill="#8b949e">MORE</text>
  </g>
</svg>
'''


def main():
    total, weeks = fetch_contributions()
    svg = render_svg(total, weeks)
    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"Updated {OUT_PATH} for {USERNAME}: {total} contributions across {len(weeks)} weeks")


if __name__ == "__main__":
    main()
