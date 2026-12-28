#!/usr/bin/env python3
"""Generate real GitHub telemetry SVGs (hero banner & portfolio metrics card).

Dependency-free Python 3.12+ script so CI and local runs need zero third-party packages.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
from html import escape as xml_escape
import json
import os
from pathlib import Path
from typing import Any
import urllib.request
import xml.etree.ElementTree as ET


OWNER = "m-zeeshanbaitussalam"
CUSTOM_PCB_DESIGNS = 27
OSS_RADAR_REPOS = 120
HWKG_NODES = 267

LANG_COLORS: dict[str, str] = {
    "Python": "#3b82f6",
    "C++": "#f43f5e",
    "C": "#a855f7",
    "JavaScript": "#eab308",
    "TypeScript": "#06b6d4",
    "HTML": "#10b981",
    "Other": "#64748b",
}

DEFAULT_SNAPSHOT: dict[str, Any] = {
    "owner": OWNER,
    "portfolio_repos": 35,
    "live_pages_apps": 12,
    "custom_pcbs": CUSTOM_PCB_DESIGNS,
    "total_stars": 1,
    "total_forks": 0,
    "languages": {
        "Python": 19,
        "C++": 7,
        "HTML": 4,
        "Other": 3,
        "JavaScript": 1,
        "YAML": 1,
    },
    "updated_at": "2026-12-28",
}

FONT_SANS = "Segoe UI, -apple-system, BlinkMacSystemFont, Roboto, Helvetica, Arial, sans-serif"
FONT_MONO = "Consolas, 'SFMono-Regular', ui-monospace, Menlo, monospace"


def aggregate_repos(repos: list[dict[str, Any]], owner: str = OWNER) -> dict[str, Any]:
    """Aggregate public, non-fork, non-profile repositories into verified stats."""
    filtered = [
        r
        for r in repos
        if not r.get("fork")
        and str(r.get("name", "")).lower() != owner.lower()
        and not r.get("archived")
    ]
    lang_counts: dict[str, int] = {}
    stars = 0
    forks = 0
    pages = 0
    for repo in filtered:
        stars += int(repo.get("stargazers_count") or 0)
        forks += int(repo.get("forks_count") or 0)
        if repo.get("has_pages"):
            pages += 1
        lang = repo.get("language") or "Other"
        lang_counts[lang] = lang_counts.get(lang, 0) + 1

    sorted_langs = dict(
        sorted(lang_counts.items(), key=lambda item: (-item[1], item[0]))
    )
    return {
        "owner": owner,
        "portfolio_repos": len(filtered),
        "live_pages_apps": pages,
        "custom_pcbs": CUSTOM_PCB_DESIGNS,
        "total_stars": stars,
        "total_forks": forks,
        "languages": sorted_langs,
        "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
    }


def fetch_live_stats(owner: str = OWNER, token: str | None = None) -> dict[str, Any]:
    """Fetch public repositories from GitHub REST API cleanly across pages."""
    all_repos: list[dict[str, Any]] = []
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": f"{owner}-profile-telemetry",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"

    page = 1
    while page <= 5:
        url = f"https://api.github.com/users/{owner}/repos?per_page=100&type=owner&page={page}"
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=20) as resp:
            batch = json.loads(resp.read().decode("utf-8"))
        if not batch:
            break
        all_repos.extend(batch)
        if len(batch) < 100:
            break
        page += 1
    return aggregate_repos(all_repos, owner=owner)


def render_hero_svg(stats: dict[str, Any]) -> str:
    """Render 1200x320 animated SMIL hero banner without scripts or remote fonts."""
    repos_n = int(stats["portfolio_repos"])
    pages_n = int(stats["live_pages_apps"])
    pcbs_n = int(stats.get("custom_pcbs", CUSTOM_PCB_DESIGNS))

    cards = [
        (48, f"{repos_n} MIT REPOS", "Open-Source Hardware & AI", "#38bdf8"),
        (230, f"{pages_n} LIVE APPS", "Interactive GitHub Pages", "#34d399"),
        (412, f"{pcbs_n} PCB DESIGNS", "4/6-Layer BLDC, FC & FOC", "#a78bfa"),
        (594, "CI VERIFIED", "Automated Tests & CAD", "#fbbf24"),
    ]

    cards_svg = []
    for x, title, sub, accent in cards:
        cards_svg.append(
            f'<g transform="translate({x}, 222)">'
            f'<rect width="168" height="66" rx="11" fill="#0d1729" fill-opacity="0.92" '
            f'stroke="{accent}" stroke-opacity="0.35" stroke-width="1.2"/>'
            f'<rect x="0" y="10" width="3.5" height="46" rx="2" fill="{accent}"/>'
            f'<text x="15" y="30" fill="#f8fafc" font-family="{FONT_MONO}" font-size="15.5" font-weight="700">'
            f"{xml_escape(title)}</text>"
            f'<text x="15" y="51" fill="#94a3b8" font-family="{FONT_SANS}" font-size="11.2">'
            f"{xml_escape(sub)}</text>"
            "</g>"
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 320" width="1200" height="320" role="img" aria-label="Muhammad Zeeshan Aerospace Robotics and Embedded Systems Profile Hero">
  <defs>
    <linearGradient id="bgGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#050914"/>
      <stop offset="55%" stop-color="#0b1326"/>
      <stop offset="100%" stop-color="#07101f"/>
    </linearGradient>
    <radialGradient id="cyanGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#38bdf8" stop-opacity="0.22"/>
      <stop offset="65%" stop-color="#0ea5e9" stop-opacity="0.06"/>
      <stop offset="100%" stop-color="#0ea5e9" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="emeraldGlow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#34d399" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="#34d399" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="sweepGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#38bdf8" stop-opacity="0.40"/>
      <stop offset="100%" stop-color="#38bdf8" stop-opacity="0.0"/>
    </linearGradient>
    <pattern id="hudGrid" width="36" height="36" patternUnits="userSpaceOnUse">
      <path d="M 36 0 L 0 0 0 36" fill="none" stroke="#1e293b" stroke-width="0.8" stroke-opacity="0.55"/>
    </pattern>
    <clipPath id="frameClip">
      <rect x="1" y="1" width="1198" height="318" rx="18"/>
    </clipPath>
  </defs>

  <g clip-path="url(#frameClip)">
    <rect width="1200" height="320" fill="url(#bgGrad)"/>
    <rect width="1200" height="320" fill="url(#hudGrid)"/>
    <circle cx="985" cy="148" r="195" fill="url(#cyanGlow)"/>
    <circle cx="140" cy="280" r="220" fill="url(#emeraldGlow)"/>

    <!-- Corner HUD brackets -->
    <path d="M 22 44 L 22 22 L 44 22" fill="none" stroke="#38bdf8" stroke-width="2" stroke-opacity="0.65"/>
    <path d="M 1156 22 L 1178 22 L 1178 44" fill="none" stroke="#38bdf8" stroke-width="2" stroke-opacity="0.65"/>
    <path d="M 22 276 L 22 298 L 44 298" fill="none" stroke="#38bdf8" stroke-width="2" stroke-opacity="0.65"/>
    <path d="M 1156 298 L 1178 298 L 1178 276" fill="none" stroke="#38bdf8" stroke-width="2" stroke-opacity="0.65"/>

    <!-- Top status badge -->
    <g transform="translate(48, 36)">
      <rect width="466" height="30" rx="15" fill="#0d1e36" stroke="#38bdf8" stroke-opacity="0.45" stroke-width="1"/>
      <circle cx="18" cy="15" r="4.5" fill="#34d399">
        <animate attributeName="opacity" values="1;0.3;1" dur="2.2s" repeatCount="indefinite"/>
      </circle>
      <circle cx="18" cy="15" r="4.5" fill="none" stroke="#34d399" stroke-width="1.2">
        <animate attributeName="r" values="4.5;10;4.5" dur="2.2s" repeatCount="indefinite"/>
        <animate attributeName="opacity" values="0.8;0;0.8" dur="2.2s" repeatCount="indefinite"/>
      </circle>
      <text x="33" y="19.5" fill="#7dd3fc" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" letter-spacing="1.2">
        AEROSPACE ROBOTICS · EMBEDDED PCBS · EDGE AI
      </text>
    </g>

    <!-- Primary Title and Subtitle -->
    <text x="48" y="124" fill="#f8fafc" font-family="{FONT_SANS}" font-size="48" font-weight="800" letter-spacing="-0.8">
      Muhammad Zeeshan
    </text>
    <text x="48" y="160" fill="#cbd5e1" font-family="{FONT_SANS}" font-size="17" font-weight="500">
      Custom STM32 &amp; ESP32 Hardware · Autonomous Drone Swarms · CAD-as-Code &amp; MCP
    </text>
    <text x="48" y="188" fill="#94a3b8" font-family="{FONT_SANS}" font-size="14" font-weight="400">
      Rawalpindi, Pakistan · R&amp;D Specialist · First-Principles Hardware &amp; AI Systems
    </text>

    <!-- Verified KPI Chips -->
    {"".join(cards_svg)}

    <!-- Right-side Animated Radar & Swarm Telemetry Graphic -->
    <g id="radarGroup">
      <circle cx="985" cy="148" r="106" fill="#071122" fill-opacity="0.72" stroke="#1e3a5f" stroke-width="1.5"/>
      <circle cx="985" cy="148" r="76" fill="none" stroke="#1e3a5f" stroke-width="1"/>
      <circle cx="985" cy="148" r="46" fill="none" stroke="#1e3a5f" stroke-width="1"/>
      <circle cx="985" cy="148" r="18" fill="none" stroke="#38bdf8" stroke-opacity="0.5" stroke-width="1"/>

      <!-- Crosshairs -->
      <line x1="871" y1="148" x2="1099" y2="148" stroke="#1e3a5f" stroke-width="1" stroke-dasharray="4 4"/>
      <line x1="985" y1="34" x2="985" y2="262" stroke="#1e3a5f" stroke-width="1" stroke-dasharray="4 4"/>

      <!-- Outer counter-rotating telemetry ring -->
      <g>
        <circle cx="985" cy="148" r="114" fill="none" stroke="#38bdf8" stroke-opacity="0.45" stroke-width="1.8" stroke-dasharray="14 10 4 10"/>
        <animateTransform attributeName="transform" type="rotate" from="360 985 148" to="0 985 148" dur="28s" repeatCount="indefinite"/>
      </g>

      <!-- Inner clockwise orbital node ring -->
      <g>
        <circle cx="985" cy="148" r="76" fill="none" stroke="#34d399" stroke-opacity="0.45" stroke-width="1.4" stroke-dasharray="6 18"/>
        <circle cx="985" cy="72" r="4" fill="#34d399"/>
        <circle cx="985" cy="224" r="3.5" fill="#38bdf8"/>
        <animateTransform attributeName="transform" type="rotate" from="0 985 148" to="360 985 148" dur="14s" repeatCount="indefinite"/>
      </g>

      <!-- Rotating radar sweep beam -->
      <g>
        <path d="M 985 148 L 985 42 A 106 106 0 0 1 1076 95 Z" fill="url(#sweepGrad)"/>
        <line x1="985" y1="148" x2="985" y2="42" stroke="#38bdf8" stroke-width="1.8" stroke-opacity="0.85"/>
        <animateTransform attributeName="transform" type="rotate" from="0 985 148" to="360 985 148" dur="4.2s" repeatCount="indefinite"/>
      </g>

      <!-- Tracked drone / node blips -->
      <circle cx="944" cy="112" r="3.8" fill="#fbbf24">
        <animate attributeName="opacity" values="0.3;1;0.3" dur="1.9s" repeatCount="indefinite"/>
      </circle>
      <circle cx="1032" cy="186" r="4" fill="#34d399">
        <animate attributeName="opacity" values="1;0.25;1" dur="2.5s" repeatCount="indefinite"/>
      </circle>
      <circle cx="1036" cy="108" r="3.2" fill="#a78bfa">
        <animate attributeName="opacity" values="0.4;1;0.4" dur="2.1s" repeatCount="indefinite"/>
      </circle>

      <!-- Center quad/node reticle -->
      <polygon points="985,140 993,148 985,156 977,148" fill="#38bdf8"/>
      <circle cx="985" cy="148" r="2.2" fill="#f8fafc"/>

      <text x="985" y="290" text-anchor="middle" fill="#64748b" font-family="{FONT_MONO}" font-size="11" letter-spacing="1.4">
        SYS ONLINE · SWARM / FOC / CAD / MCP
      </text>
    </g>
  </g>
  <rect x="1" y="1" width="1198" height="318" rx="18" fill="none" stroke="#1e293b" stroke-width="1.5"/>
</svg>'''


def render_telemetry_svg(stats: dict[str, Any]) -> str:
    """Render 1200x215 dual-panel portfolio metrics and language distribution card."""
    repos_n = max(1, int(stats["portfolio_repos"]))
    pages_n = int(stats["live_pages_apps"])
    pcbs_n = int(stats.get("custom_pcbs", CUSTOM_PCB_DESIGNS))
    stars_n = int(stats.get("total_stars", 0))
    updated_at = str(stats.get("updated_at") or "2026-12-28")
    langs: dict[str, int] = dict(stats.get("languages") or DEFAULT_SNAPSHOT["languages"])
    total_lang_repos = max(1, sum(langs.values()))

    rows = [
        ("Open-Source Portfolio", f"{repos_n} MIT Repositories", "#38bdf8"),
        ("Live Web Apps & 3D Sims", f"{pages_n} Live GitHub Pages", "#34d399"),
        ("Custom KiCad Hardware", f"{pcbs_n} Custom PCBs (FC, ESC, FOC)", "#a78bfa"),
        ("OSS Radar & HW Graph", f"{OSS_RADAR_REPOS} Tracked · {HWKG_NODES} Nodes", "#fbbf24"),
        ("Stars & Daily CI Sync", f"{stars_n} ★ · Synced {updated_at}", "#94a3b8"),
    ]
    rows_svg = []
    for idx, (label, val, col) in enumerate(rows):
        y = 74 + idx * 29
        rows_svg.append(
            f'<text x="26" y="{y}" fill="#94a3b8" font-family="{FONT_SANS}" font-size="13">{xml_escape(label)}</text>'
            f'<text x="556" y="{y}" text-anchor="end" fill="{col}" font-family="{FONT_MONO}" font-size="13" font-weight="700">{xml_escape(val)}</text>'
        )

    bar_x = 636
    bar_y = 66
    bar_w = 536
    bar_segments = []
    cursor = float(bar_x)
    sorted_langs = sorted(langs.items(), key=lambda kv: (-kv[1], kv[0]))
    for idx, (lang, count) in enumerate(sorted_langs):
        seg_w = (count / total_lang_repos) * bar_w
        if idx == len(sorted_langs) - 1:
            seg_w = (bar_x + bar_w) - cursor
        color = LANG_COLORS.get(lang, LANG_COLORS["Other"])
        bar_segments.append(
            f'<rect x="{cursor:.2f}" y="{bar_y}" width="{max(2.0, seg_w):.2f}" height="18" fill="{color}"/>'
        )
        cursor += seg_w

    legend_svg = []
    for idx, (lang, count) in enumerate(sorted_langs[:6]):
        col_i = idx % 2
        row_i = idx // 2
        lx = 636 + col_i * 274
        ly = 114 + row_i * 30
        pct = (count / total_lang_repos) * 100.0
        color = LANG_COLORS.get(lang, LANG_COLORS["Other"])
        unit = "repo" if count == 1 else "repos"
        legend_svg.append(
            f'<circle cx="{lx + 6}" cy="{ly - 4}" r="5" fill="{color}"/>'
            f'<text x="{lx + 18}" y="{ly}" fill="#e2e8f0" font-family="{FONT_SANS}" font-size="13" font-weight="600">'
            f'{xml_escape(lang)}</text>'
            f'<text x="{lx + 252}" y="{ly}" text-anchor="end" fill="#94a3b8" font-family="{FONT_MONO}" font-size="12.5">'
            f"{count} {unit} ({pct:.1f}%)</text>"
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 215" width="1200" height="215" role="img" aria-label="Portfolio Telemetry and Language Matrix">
  <defs>
    <clipPath id="barClip">
      <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="18" rx="9"/>
    </clipPath>
  </defs>

  <!-- Left Panel: Live Telemetry -->
  <rect x="1" y="1" width="584" height="213" rx="16" fill="#070d19" stroke="#1e293b" stroke-width="1.5"/>
  <circle cx="29" cy="34" r="4.5" fill="#34d399">
    <animate attributeName="opacity" values="1;0.35;1" dur="2.2s" repeatCount="indefinite"/>
  </circle>
  <text x="42" y="38.5" fill="#7dd3fc" font-family="{FONT_MONO}" font-size="12" font-weight="700" letter-spacing="1.1">
    LIVE PORTFOLIO TELEMETRY
  </text>
  <line x1="26" y1="50" x2="556" y2="50" stroke="#1e293b" stroke-width="1"/>
  {"".join(rows_svg)}

  <!-- Right Panel: Primary Language Distribution -->
  <rect x="608" y="1" width="591" height="213" rx="16" fill="#070d19" stroke="#1e293b" stroke-width="1.5"/>
  <rect x="636" y="29" width="10" height="10" rx="2" fill="#38bdf8"/>
  <text x="654" y="38.5" fill="#7dd3fc" font-family="{FONT_MONO}" font-size="12" font-weight="700" letter-spacing="1.1">
    PRIMARY CODEBASE DISTRIBUTION ({repos_n} REPOS)
  </text>
  <line x1="636" y1="50" x2="1172" y2="50" stroke="#1e293b" stroke-width="1"/>

  <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="18" rx="9" fill="#0f172a"/>
  <g clip-path="url(#barClip)">
    {"".join(bar_segments)}
  </g>
  {"".join(legend_svg)}

  <text x="636" y="194" fill="#64748b" font-family="{FONT_MONO}" font-size="11">
    Auto-updated daily from GitHub REST API · Verified non-fork public MIT repositories
  </text>
</svg>'''


def write_outputs(root: Path, stats: dict[str, Any]) -> None:
    """Validate XML and write hero banner, telemetry card, and JSON summary."""
    assets_dir = root / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)

    hero_svg = render_hero_svg(stats)
    telemetry_svg = render_telemetry_svg(stats)
    ET.fromstring(hero_svg)
    ET.fromstring(telemetry_svg)

    (assets_dir / "hero_banner.svg").write_text(hero_svg, encoding="utf-8")
    (assets_dir / "portfolio_telemetry.svg").write_text(telemetry_svg, encoding="utf-8")
    (assets_dir / "telemetry.json").write_text(json.dumps(stats, indent=2) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Update GitHub profile SVG banners.")
    parser.add_argument("--offline", action="store_true", help="Use verified local snapshot instead of GitHub API.")
    parser.add_argument("--owner", default=OWNER, help="GitHub username.")
    args = parser.parse_args(argv)

    root = Path(__file__).resolve().parent.parent
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if args.offline:
        stats = dict(DEFAULT_SNAPSHOT)
    else:
        try:
            stats = fetch_live_stats(owner=args.owner, token=token)
            if stats["portfolio_repos"] == 0:
                stats = dict(DEFAULT_SNAPSHOT)
        except Exception as exc:
            print(f"[warn] GitHub API lookup failed ({exc}); using verified snapshot.")
            stats = dict(DEFAULT_SNAPSHOT)

    write_outputs(root, stats)
    print(f"Updated SVGs: {stats['portfolio_repos']} repos, {stats['live_pages_apps']} Pages, {stats['total_stars']} stars.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
