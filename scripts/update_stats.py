#!/usr/bin/env python3
"""Fetch live GitHub metrics for @etherift and render assets/stats-card.svg.

Uses Python standard library only (zero external dependencies).
Supports GITHUB_TOKEN (GraphQL + REST) and graceful unauthenticated fallback.
"""

from __future__ import annotations

import datetime as dt
import html
import json
import os
import re
import urllib.error
import urllib.request
from pathlib import Path
from typing import Dict, List, Tuple

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "stats-card.svg"
USERNAME = os.environ.get("GITHUB_USERNAME", "etherift")
TOKEN = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or ""

BG = "#0B0F17"
CARD = "#0F1624"
BORDER = "#1E293B"
BORDER_HI = "#2A3B56"
CYAN = "#00F5FF"
EMERALD = "#34D399"
AMBER = "#F59E0B"
TEXT = "#F1F5F9"
BODY = "#CBD5E1"
MUTED = "#94A3B8"
SUBTLE = "#64748B"
MONO = "ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, 'Liberation Mono', monospace"

LANG_COLORS = {
    "Jupyter Notebook": "#F59E0B",
    "TypeScript": "#00F5FF",
    "CSS": "#38BDF8",
    "Python": "#34D399",
    "Go": "#00ADD8",
    "C++": "#60A5FA",
    "CUDA": "#76B900",
    "Shell": "#A3E635",
    "JavaScript": "#FACC15",
}
FALLBACK_PALETTE = [CYAN, EMERALD, AMBER, "#38BDF8", "#A78BFA", "#94A3B8"]


def esc(v: str) -> str:
    return html.escape(v, quote=True)


def http_get_json(url: str) -> object:
    headers = {
        "User-Agent": "etherift-profile-updater",
        "Accept": "application/vnd.github+json",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=15) as resp:
        return json.loads(resp.read().decode("utf-8"))


def http_get_text(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "etherift-profile-updater"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        return resp.read().decode("utf-8", errors="ignore")


def fetch_contributions_last_year(username: str) -> int:
    if TOKEN:
        query = """
        query($login: String!) {
          user(login: $login) {
            contributionsCollection {
              contributionCalendar { totalContributions }
            }
          }
        }
        """
        payload = json.dumps({"query": query, "variables": {"login": username}}).encode("utf-8")
        req = urllib.request.Request(
            "https://api.github.com/graphql",
            data=payload,
            headers={
                "User-Agent": "etherift-profile-updater",
                "Authorization": f"Bearer {TOKEN}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                return int(
                    data["data"]["user"]["contributionsCollection"]["contributionCalendar"][
                        "totalContributions"
                    ]
                )
        except Exception:
            pass

    page = http_get_text(f"https://github.com/users/{username}/contributions")
    m = re.search(r"(\d[\d,]*)\s+contributions?\s+in\s+the\s+last\s+year", page)
    return int(m.group(1).replace(",", "")) if m else 0


def collect_metrics(username: str) -> Dict[str, object]:
    user = http_get_json(f"https://api.github.com/users/{username}")
    repos = http_get_json(f"https://api.github.com/users/{username}/repos?per_page=100&type=owner")

    lang_bytes: Dict[str, int] = {}
    if isinstance(repos, list):
        for r in repos:
            if not isinstance(r, dict) or r.get("fork"):
                continue
            rname = r.get("name")
            if not rname:
                continue
            try:
                langs = http_get_json(f"https://api.github.com/repos/{username}/{rname}/languages")
                if isinstance(langs, dict):
                    for k, v in langs.items():
                        lang_bytes[k] = lang_bytes.get(k, 0) + int(v)
            except Exception:
                continue

    merged_prs = 0
    try:
        pr_res = http_get_json(
            f"https://api.github.com/search/issues?q=author:{username}+type:pr+is:merged&per_page=1"
        )
        if isinstance(pr_res, dict):
            merged_prs = int(pr_res.get("total_count", 0))
    except Exception:
        merged_prs = 0

    contribs = 0
    try:
        contribs = fetch_contributions_last_year(username)
    except Exception:
        contribs = 0

    created = str(user.get("created_at", "2023-10-05"))[:4] if isinstance(user, dict) else "2023"
    return {
        "public_repos": int(user.get("public_repos", 0)) if isinstance(user, dict) else 0,
        "followers": int(user.get("followers", 0)) if isinstance(user, dict) else 0,
        "following": int(user.get("following", 0)) if isinstance(user, dict) else 0,
        "contribs_1y": contribs,
        "merged_prs": merged_prs,
        "since_year": created,
        "languages": lang_bytes,
    }


def render_stats_svg(metrics: Dict[str, object]) -> str:
    w, h = 880, 224
    now_str = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d UTC")

    kpis = [
        ("CONTRIBUTIONS (1Y)", str(metrics["contribs_1y"]), CYAN, "public calendar"),
        ("PUBLIC REPOS", str(metrics["public_repos"]), EMERALD, f"since {metrics['since_year']}"),
        ("FOLLOWERS", str(metrics["followers"]), AMBER, f"{metrics['following']} following"),
        ("MERGED PRS", str(metrics["merged_prs"]), CYAN, "incl. meshery"),
    ]

    tile_svg = []
    tw = 196
    gap = 14
    sx = 26
    for i, (label, val, col, sub) in enumerate(kpis):
        tx = sx + i * (tw + gap)
        tile_svg.append(
            f'<rect x="{tx}" y="58" width="{tw}" height="68" rx="8" fill="#0A101B" stroke="{BORDER}" stroke-width="1"/>'
            f'<rect x="{tx}" y="58" width="3" height="68" rx="1.5" fill="{col}"/>'
            f'<text x="{tx + 16}" y="77" font-size="8.8" fill="{SUBTLE}" letter-spacing="0.9">{esc(label)}</text>'
            f'<text x="{tx + 16}" y="105" font-size="25" font-weight="700" fill="{TEXT}">{esc(val)}</text>'
            f'<text x="{tx + 16}" y="119" font-size="9.2" fill="{col}" opacity="0.88">{esc(sub)}</text>'
        )

    lang_bytes: Dict[str, int] = metrics["languages"]  # type: ignore[assignment]
    sorted_langs: List[Tuple[str, int]] = sorted(lang_bytes.items(), key=lambda kv: kv[1], reverse=True)
    total_bytes = sum(v for _, v in sorted_langs) or 1

    top_langs = sorted_langs[:5]
    other_bytes = sum(v for _, v in sorted_langs[5:])
    if other_bytes > 0:
        top_langs.append(("Other", other_bytes))

    bar_x = 26
    bar_w = w - 52
    bar_y = 152
    bar_h = 12
    segs = []
    legend = []
    cur_x = float(bar_x)
    lx = 26.0
    for idx, (lang, b) in enumerate(top_langs):
        pct = b * 100.0 / total_bytes
        seg_w = max(2.0, bar_w * (b / total_bytes))
        col = LANG_COLORS.get(lang, FALLBACK_PALETTE[idx % len(FALLBACK_PALETTE)])
        segs.append(f'<rect x="{cur_x:.1f}" y="{bar_y}" width="{seg_w:.1f}" height="{bar_h}" fill="{col}"/>')
        cur_x += seg_w
        pct_text = f"{pct:.1f}%"
        label_full = f"{lang} {pct_text}"
        legend.append(
            f'<rect x="{lx:.1f}" y="176" width="7" height="7" fill="{col}" shape-rendering="crispEdges"/>'
            f'<text x="{lx + 12:.1f}" y="183" font-size="9.8" fill="{BODY}">{esc(lang)} <tspan fill="{SUBTLE}">{esc(pct_text)}</tspan></text>'
        )
        lx += len(label_full) * 6.4 + 28

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Live GitHub metrics for {esc(USERNAME)}">
  <title>Live GitHub Metrics — @{esc(USERNAME)}</title>
  <defs>
    <clipPath id="langBarClip"><rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="4"/></clipPath>
    <pattern id="sg" width="16" height="16" patternUnits="userSpaceOnUse">
      <path d="M 16 0 L 0 0 0 16" fill="none" stroke="#1A2538" stroke-width="0.6" opacity="0.35"/>
    </pattern>
  </defs>
  <style>
    text {{ font-family: {MONO}; }}
    @keyframes pulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.35; }} }}
    .pulse {{ animation: pulse 2.2s ease-in-out infinite; }}
  </style>
  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="12" fill="{CARD}" stroke="{BORDER_HI}" stroke-width="1.3"/>
  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="12" fill="url(#sg)"/>

  <text x="26" y="31" font-size="10.5" font-weight="700" fill="{EMERALD}" letter-spacing="1.4">// LIVE_TELEMETRY</text>
  <text x="176" y="31" font-size="10.5" fill="{SUBTLE}">— @{esc(USERNAME)} public GitHub metrics</text>
  <text x="{w - 26}" y="30" font-size="9.5" fill="{MUTED}" text-anchor="end"><tspan fill="{EMERALD}" class="pulse">●</tspan>  UPDATED {esc(now_str)}</text>
  <line x1="26" y1="44" x2="{w - 26}" y2="44" stroke="{BORDER}" stroke-width="1"/>

  {"".join(tile_svg)}

  <text x="26" y="145" font-size="8.8" fill="{SUBTLE}" letter-spacing="0.9">PUBLIC NON-FORK REPOSITORY LANGUAGES</text>
  <rect x="{bar_x}" y="{bar_y}" width="{bar_w}" height="{bar_h}" rx="4" fill="#141D2D"/>
  <g clip-path="url(#langBarClip)">{"".join(segs)}</g>
  {"".join(legend)}

  <text x="26" y="207" font-size="9.2" fill="{SUBTLE}">Note: Core Go, C++ &amp; CUDA systems live largely in private/NDA repos &amp; binary releases.</text>
</svg>
'''


def main() -> None:
    metrics = collect_metrics(USERNAME)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    svg = render_stats_svg(metrics)
    OUT.write_text(svg, encoding="utf-8")
    print(f"Updated {OUT.name} with metrics: {json.dumps(metrics)}")


if __name__ == "__main__":
    main()
