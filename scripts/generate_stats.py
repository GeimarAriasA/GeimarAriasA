#!/usr/bin/env python3
"""Generates a self-hosted Cyberpunk Neon GitHub Telemetry SVG (assets/cyber-stats.svg)."""

import json
import os
import urllib.request
from datetime import datetime, timezone

USERNAME = os.environ.get("GITHUB_USERNAME", "GeimarAriasA")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
OUT_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "cyber-stats.svg")

NEON_COLORS = ["#00f5ff", "#ff00a8", "#9d4edd", "#00ffa3", "#ffd166"]


def gh_get(url: str):
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "GeimarAriasA-CyberProfile-Generator",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_metrics():
    user = gh_get(f"https://api.github.com/users/{USERNAME}")
    repos = gh_get(f"https://api.github.com/users/{USERNAME}/repos?per_page=100&type=owner")

    total_stars = sum(r.get("stargazers_count", 0) for r in repos)
    total_forks = sum(r.get("forks_count", 0) for r in repos)
    public_repos = user.get("public_repos", len(repos))
    followers = user.get("followers", 0)

    lang_bytes: dict[str, int] = {}
    for repo in repos:
        if repo.get("fork"):
            continue
        lang_url = repo.get("languages_url")
        if not lang_url:
            continue
        try:
            langs = gh_get(lang_url)
            for lang, size in langs.items():
                lang_bytes[lang] = lang_bytes.get(lang, 0) + size
        except Exception:
            primary = repo.get("language")
            if primary:
                lang_bytes[primary] = lang_bytes.get(primary, 0) + 1

    total_bytes = sum(lang_bytes.values()) or 1
    top_langs = sorted(lang_bytes.items(), key=lambda kv: kv[1], reverse=True)[:5]
    lang_percentages = [
        (name, round((size / total_bytes) * 100, 1))
        for name, size in top_langs
    ]

    return {
        "public_repos": public_repos,
        "total_stars": total_stars,
        "total_forks": total_forks,
        "followers": followers,
        "languages": lang_percentages,
        "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
    }


def render_svg(data: dict) -> str:
    bar_rows = []
    start_y = 74
    bar_max_w = 270
    for idx, (lang, pct) in enumerate(data["languages"]):
        y = start_y + idx * 27
        color = NEON_COLORS[idx % len(NEON_COLORS)]
        fill_w = max(8, round((pct / 100.0) * bar_max_w, 1))
        safe_lang = lang.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        bar_rows.append(
            f'    <text x="458" y="{y}" class="mono" font-size="12" fill="#e6edf3">{safe_lang}</text>\n'
            f'    <rect x="572" y="{y - 10}" width="{bar_max_w}" height="10" rx="5" fill="#131a36"/>\n'
            f'    <rect class="bar-glow" x="572" y="{y - 10}" width="{fill_w}" height="10" rx="5" fill="{color}"/>\n'
            f'    <text x="870" y="{y}" text-anchor="end" class="mono" font-size="11.5" fill="{color}">{pct:.1f}%</text>'
        )

    bars_svg = "\n".join(bar_rows)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 220" width="100%" height="220" role="img" aria-label="GitHub Telemetry and Top Languages">
  <defs>
    <linearGradient id="statsBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#070b18"/>
      <stop offset="100%" stop-color="#110922"/>
    </linearGradient>
    <linearGradient id="statsBorder" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#00f5ff"/>
      <stop offset="50%" stop-color="#9d4edd"/>
      <stop offset="100%" stop-color="#ff00a8"/>
    </linearGradient>
  </defs>

  <style>
    .mono {{
      font-family: 'JetBrains Mono', 'Fira Code', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    }}
    .title {{
      font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
      font-weight: 700;
    }}
    .pulse {{
      animation: pulseDot 2.2s ease-in-out infinite;
    }}
    .bar-glow {{
      animation: barPulse 3.5s ease-in-out infinite alternate;
    }}
    @keyframes pulseDot {{
      0%, 100% {{ opacity: 0.4; }}
      50% {{ opacity: 1; }}
    }}
    @keyframes barPulse {{
      from {{ opacity: 0.82; }}
      to {{ opacity: 1; }}
    }}
  </style>

  <!-- Outer Frame -->
  <rect x="6" y="6" width="888" height="208" rx="12" fill="url(#statsBg)" stroke="url(#statsBorder)" stroke-width="1.3" stroke-opacity="0.75"/>

  <!-- Header -->
  <text x="28" y="34" class="mono" font-size="12" fill="#00f5ff">// GITHUB TELEMETRY</text>
  <text x="458" y="34" class="mono" font-size="12" fill="#ff6ec7">// TOP LANGUAGES MATRIX</text>
  <circle class="pulse" cx="764" cy="30" r="3.5" fill="#00ffa3"/>
  <text x="774" y="34" class="mono" font-size="10.5" fill="#8b949e">SYNC: {data["updated_at"]}</text>
  <line x1="28" y1="44" x2="872" y2="44" stroke="url(#statsBorder)" stroke-opacity="0.3"/>

  <!-- Left Telemetry Cards (2x2 Grid) -->
  <g>
    <rect x="28" y="58" width="184" height="64" rx="8" fill="#0d1329" stroke="#00f5ff" stroke-opacity="0.35"/>
    <text x="44" y="80" class="mono" font-size="10.5" fill="#8b949e">PUBLIC REPOS</text>
    <text x="44" y="108" class="title" font-size="24" fill="#00f5ff">{data["public_repos"]}</text>

    <rect x="226" y="58" width="184" height="64" rx="8" fill="#0d1329" stroke="#ff00a8" stroke-opacity="0.35"/>
    <text x="242" y="80" class="mono" font-size="10.5" fill="#8b949e">TOTAL STARS</text>
    <text x="242" y="108" class="title" font-size="24" fill="#ff6ec7">{data["total_stars"]}</text>

    <rect x="28" y="134" width="184" height="64" rx="8" fill="#0d1329" stroke="#9d4edd" stroke-opacity="0.35"/>
    <text x="44" y="156" class="mono" font-size="10.5" fill="#8b949e">TOTAL FORKS</text>
    <text x="44" y="184" class="title" font-size="24" fill="#d8b4fe">{data["total_forks"]}</text>

    <rect x="226" y="134" width="184" height="64" rx="8" fill="#0d1329" stroke="#00ffa3" stroke-opacity="0.35"/>
    <text x="242" y="156" class="mono" font-size="10.5" fill="#8b949e">FOLLOWERS</text>
    <text x="242" y="184" class="title" font-size="24" fill="#00ffa3">{data["followers"]}</text>
  </g>

  <!-- Vertical Divider -->
  <line x1="434" y1="58" x2="434" y2="198" stroke="#00f5ff" stroke-opacity="0.2" stroke-dasharray="4 4"/>

  <!-- Right Language Bars -->
  <g>
{bars_svg}
  </g>
</svg>
'''


def main():
    data = fetch_metrics()
    svg = render_svg(data)
    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        f.write(svg)
    print(f"Updated {OUT_PATH} for {USERNAME}: {data}")


if __name__ == "__main__":
    main()
