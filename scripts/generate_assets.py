#!/usr/bin/env python3
"""Generate crisp, self-hosted, animated pixel-art SVG assets for etherift/etherift."""

from __future__ import annotations

import html
import os
import re
from pathlib import Path
from typing import Dict, List, Tuple

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
SCRATCH_CONTRIB = Path(
    r"C:\Users\Advan\.gemini\antigravity\brain\b79e42d8-b6e0-4f05-860d-879b6f7a09d7\scratch\contributions.html"
)

# Unified Pixel-Art Server Room / Modern Cyber-Systems Palette
BG = "#0B0F17"
CARD = "#0F1624"
WELL = "#131C2E"
PANEL = "#162033"
BORDER = "#1E293B"
BORDER_HI = "#2A3B56"

CYAN = "#00F5FF"
CYAN_MID = "#0891B2"
CYAN_DIM = "#0E3A4A"
EMERALD = "#34D399"
EMERALD_DIM = "#0D3B2E"
AMBER = "#F59E0B"
AMBER_DIM = "#422A06"

TEXT = "#F1F5F9"
BODY = "#CBD5E1"
MUTED = "#94A3B8"
SUBTLE = "#64748B"

MONO = "ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, 'Liberation Mono', monospace"


def esc(value: str) -> str:
    return html.escape(value, quote=True)


def render_sprite(
    grid: List[str],
    palette: Dict[str, str],
    x: int,
    y: int,
    px: int = 4,
) -> str:
    """Render a crisp integer-aligned pixel art sprite from ASCII grid."""
    rects = []
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            color = palette.get(ch)
            if color:
                rects.append(
                    f'<rect x="{x + c * px}" y="{y + r * px}" width="{px}" height="{px}" fill="{color}"/>'
                )
    return f'<g shape-rendering="crispEdges">{"".join(rects)}</g>'


def pixel_brackets(w: int, h: int, color: str = CYAN, size: int = 10, pad: int = 6) -> str:
    """Crisp pixel corner brackets inside a card."""
    t = 2
    pts = [
        # Top-left
        f'<rect x="{pad}" y="{pad}" width="{size}" height="{t}" fill="{color}"/>',
        f'<rect x="{pad}" y="{pad}" width="{t}" height="{size}" fill="{color}"/>',
        # Top-right
        f'<rect x="{w - pad - size}" y="{pad}" width="{size}" height="{t}" fill="{color}"/>',
        f'<rect x="{w - pad - t}" y="{pad}" width="{t}" height="{size}" fill="{color}"/>',
        # Bottom-left
        f'<rect x="{pad}" y="{h - pad - t}" width="{size}" height="{t}" fill="{color}"/>',
        f'<rect x="{pad}" y="{h - pad - size}" width="{t}" height="{size}" fill="{color}"/>',
        # Bottom-right
        f'<rect x="{w - pad - size}" y="{h - pad - t}" width="{size}" height="{t}" fill="{color}"/>',
        f'<rect x="{w - pad - t}" y="{h - pad - size}" width="{t}" height="{size}" fill="{color}"/>',
    ]
    return f'<g shape-rendering="crispEdges" opacity="0.72">{"".join(pts)}</g>'


def svg_wrap(w: int, h: int, title: str, body: str, extra_style: str = "", defs: str = "") -> str:
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title)}">
  <title>{esc(title)}</title>
  <defs>
    <pattern id="pixgrid" width="16" height="16" patternUnits="userSpaceOnUse">
      <path d="M 16 0 L 0 0 0 16" fill="none" stroke="#1A2538" stroke-width="0.6" opacity="0.45"/>
    </pattern>
    <linearGradient id="accentBar" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{CYAN}"/>
      <stop offset="55%" stop-color="{EMERALD}"/>
      <stop offset="100%" stop-color="{AMBER}"/>
    </linearGradient>
    {defs}
  </defs>
  <style>
    text {{ font-family: {MONO}; }}
    @keyframes blink {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0.12; }} }}
    @keyframes pulse {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.38; }} }}
    @keyframes ledA {{ 0%, 60% {{ opacity: 1; }} 61%, 80% {{ opacity: 0.2; }} 81%, 100% {{ opacity: 1; }} }}
    @keyframes ledB {{ 0%, 30% {{ opacity: 0.25; }} 31%, 75% {{ opacity: 1; }} 76%, 100% {{ opacity: 0.25; }} }}
    @keyframes ledC {{ 0%, 45% {{ opacity: 0.9; }} 46%, 62% {{ opacity: 0.15; }} 63%, 100% {{ opacity: 0.9; }} }}
    @keyframes scan {{ 0% {{ transform: translateX(-140px); }} 100% {{ transform: translateX(980px); }} }}
    .cursor {{ animation: blink 1.05s steps(1, end) infinite; }}
    .pulse {{ animation: pulse 2.2s ease-in-out infinite; }}
    .led-a {{ animation: ledA 2.1s infinite; }}
    .led-b {{ animation: ledB 1.7s infinite; }}
    .led-c {{ animation: ledC 2.9s infinite; }}
    {extra_style}
  </style>
  {body}
</svg>
'''


def build_header_terminal() -> str:
    w, h = 880, 152
    defs = f'''
    <linearGradient id="hdrBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0D1422"/>
      <stop offset="60%" stop-color="{CARD}"/>
      <stop offset="100%" stop-color="#0C1722"/>
    </linearGradient>
    <clipPath id="hdrClip"><rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="12"/></clipPath>
    <linearGradient id="shimmer" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{CYAN}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{CYAN}" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="{CYAN}" stop-opacity="0"/>
    </linearGradient>
    '''
    avatar_badge = render_sprite(
        [
            "..CCCCCCCC..",
            ".CGGGGGGGGC.",
            "CG..CCCC..GC",
            "CG.C....C.GC",
            "CG.C.EE.C.GC",
            "CG.C....C.GC",
            "CG..CCCC..GC",
            "CGGGGGGGGC..",
            "..C.A..A.C..",
            ".CC.CCCC.CC.",
            "CC..C..C..CC",
            "............",
        ],
        {"C": CYAN, "G": "#1A2F44", "E": EMERALD, "A": AMBER},
        x=32,
        y=59,
        px=5,
    )
    body = f'''
  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="12" fill="url(#hdrBg)" stroke="{BORDER_HI}" stroke-width="1.5"/>
  <g clip-path="url(#hdrClip)">
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#pixgrid)" opacity="0.65"/>
    <rect x="0" y="0" width="{w}" height="32" fill="#0A101B"/>
    <line x1="0" y1="32" x2="{w}" y2="32" stroke="{BORDER}" stroke-width="1"/>
    <rect x="0" y="0" width="{w}" height="2" fill="url(#accentBar)"/>
    <rect x="0" y="2" width="140" height="2" fill="url(#shimmer)" style="animation: scan 6.5s linear infinite;"/>

    <!-- Window LEDs -->
    <g shape-rendering="crispEdges">
      <rect x="18" y="12" width="8" height="8" fill="{AMBER}" class="led-c"/>
      <rect x="32" y="12" width="8" height="8" fill="{EMERALD}" class="led-a"/>
      <rect x="46" y="12" width="8" height="8" fill="{CYAN}" class="led-b"/>
    </g>
    <text x="68" y="20" font-size="11" fill="{MUTED}" letter-spacing="0.4">etherift@server: ~/profile — zsh</text>
    <text x="{w - 20}" y="20" font-size="10.5" fill="{EMERALD}" text-anchor="end">● ONLINE</text>

    <!-- Sprite emblem -->
    <rect x="24" y="48" width="76" height="76" rx="8" fill="#0A101B" stroke="{BORDER}" stroke-width="1.2"/>
    {avatar_badge}

    <!-- Prompt & Name -->
    <text x="122" y="64" font-size="12" fill="{EMERALD}">etherift@server</text>
    <text x="234" y="64" font-size="12" fill="{SUBTLE}">:~$</text>
    <text x="262" y="64" font-size="12" fill="{CYAN}">whoami --verbose</text>
    <rect x="383" y="53" width="7" height="13" fill="{CYAN}" class="cursor"/>

    <text x="122" y="96" font-size="27" font-weight="700" fill="{TEXT}" letter-spacing="0.4">Andrean Stephanus</text>
    <text x="419" y="95" font-size="14" font-weight="600" fill="{CYAN}">@etherift</text>

    <text x="122" y="120" font-size="12.5" fill="{BODY}">Backend · AI/RAG · CUDA Systems Engineer</text>
    <text x="438" y="120" font-size="11.5" fill="{SUBTLE}">// Go · Python · C++ · CUDA</text>

    <!-- Right-side compact host panel -->
    <rect x="668" y="48" width="188" height="76" rx="8" fill="#0A101B" stroke="{BORDER}" stroke-width="1"/>
    <text x="684" y="68" font-size="9.5" fill="{SUBTLE}" letter-spacing="1.1">HOST PROFILE</text>
    <text x="684" y="88" font-size="11" fill="{TEXT}">ROLE   <tspan fill="{CYAN}">Systems &amp; AI</tspan></text>
    <text x="684" y="104" font-size="11" fill="{TEXT}">BASE   <tspan fill="{EMERALD}">Pontianak, ID</tspan></text>
    <text x="684" y="118" font-size="11" fill="{TEXT}">EDU    <tspan fill="{AMBER}">IF @ UNTAN</tspan></text>
  </g>
    '''
    return svg_wrap(w, h, "etherift terminal header", body, defs=defs)


def build_status_bar() -> str:
    w, h = 880, 48
    items = [
        (22, "LOCATION", "Pontianak · UTC+7", CYAN),
        (242, "AFFILIATION", "Informatics @ UNTAN", EMERALD),
        (462, "FOCUS", "Distributed · RAG · GPU", AMBER),
        (686, "AVAILABILITY", "Open to Collaborate", EMERALD),
    ]
    parts = [
        f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="9" fill="{CARD}" stroke="{BORDER}" stroke-width="1.2"/>',
        f'<rect x="1" y="1" width="4" height="{h - 2}" rx="2" fill="{CYAN}"/>',
    ]
    for idx, (x, label, val, col) in enumerate(items):
        if idx > 0:
            parts.append(f'<line x1="{x - 16}" y1="10" x2="{x - 16}" y2="38" stroke="{BORDER}" stroke-width="1"/>')
        parts.append(f'<text x="{x}" y="19" font-size="9" fill="{SUBTLE}" letter-spacing="1.1">{esc(label)}</text>')
        if label == "AVAILABILITY":
            parts.append(f'<rect x="{x}" y="27" width="7" height="7" fill="{col}" class="pulse" shape-rendering="crispEdges"/>')
            parts.append(f'<text x="{x + 13}" y="35" font-size="11.5" font-weight="600" fill="{TEXT}">{esc(val)}</text>')
        else:
            parts.append(f'<text x="{x}" y="35" font-size="11.5" font-weight="600" fill="{TEXT}">{esc(val)}</text>')
    return svg_wrap(w, h, "etherift operational status bar", "\n  ".join(parts))


def draw_chips(chips: List[Tuple[str, str]], start_x: int, y: int) -> str:
    """Draw neat monospace pixel-bordered chips with dynamic widths."""
    out = []
    cx = start_x
    for label, color in chips:
        cw = max(36, int(len(label) * 6.3 + 16))
        if cx + cw > 412:
            break
        out.append(
            f'<rect x="{cx}" y="{y}" width="{cw}" height="21" rx="4" fill="#0A101B" stroke="{color}" stroke-opacity="0.45" stroke-width="1"/>'
            f'<text x="{cx + cw / 2:.1f}" y="{y + 14}" font-size="9.5" fill="{color}" text-anchor="middle" font-weight="600">{esc(label)}</text>'
        )
        cx += cw + 6
    return "\n  ".join(out)


def build_project_card(
    title: str,
    subtitle: str,
    status: str,
    status_color: str,
    accent: str,
    metric_left: Tuple[str, str],
    metric_right: Tuple[str, str],
    desc_lines: List[str],
    chips: List[Tuple[str, str]],
    sprite_grid: List[str],
    sprite_palette: Dict[str, str],
    index_tag: str,
    footer_url_label: str,
) -> str:
    w, h = 430, 232
    defs = f'''
    <linearGradient id="topGlow" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0.9"/>
      <stop offset="100%" stop-color="{accent}" stop-opacity="0.1"/>
    </linearGradient>
    <clipPath id="cardClip"><rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="11"/></clipPath>
    '''
    sprite_svg = render_sprite(sprite_grid, sprite_palette, x=24, y=30, px=3)
    body = f'''
  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="11" fill="{CARD}" stroke="{BORDER_HI}" stroke-width="1.3"/>
  <g clip-path="url(#cardClip)">
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#pixgrid)" opacity="0.32"/>
    <rect x="0" y="0" width="{w}" height="3" fill="url(#topGlow)"/>
    {pixel_brackets(w, h, accent, size=8, pad=6)}

    <!-- Sprite Box -->
    <rect x="18" y="22" width="48" height="48" rx="8" fill="#0A101B" stroke="{accent}" stroke-opacity="0.4" stroke-width="1"/>
    {sprite_svg}

    <!-- Header Text -->
    <text x="78" y="34" font-size="9.5" fill="{SUBTLE}" letter-spacing="1.2">{esc(index_tag)} · {esc(subtitle)}</text>
    <text x="78" y="57" font-size="19" font-weight="700" fill="{TEXT}">{esc(title)}</text>

    <!-- Status Badge -->
    <rect x="{w - 118}" y="22" width="100" height="21" rx="10" fill="#0A101B" stroke="{status_color}" stroke-opacity="0.5" stroke-width="1"/>
    <text x="{w - 68}" y="35.8" font-size="8.6" font-weight="700" fill="{status_color}" text-anchor="middle" letter-spacing="0.4"><tspan class="pulse">■</tspan> {esc(status)}</text>

    <!-- Description -->
    <text x="18" y="95" font-size="11.2" fill="{BODY}">{esc(desc_lines[0])}</text>
    <text x="18" y="112" font-size="11.2" fill="{BODY}">{esc(desc_lines[1])}</text>

    <!-- Metrics strip -->
    <rect x="18" y="126" width="191" height="42" rx="6" fill="#0A101B" stroke="{BORDER}" stroke-width="1"/>
    <text x="28" y="142" font-size="8.5" fill="{SUBTLE}" letter-spacing="0.9">{esc(metric_left[0])}</text>
    <text x="28" y="159" font-size="11.5" font-weight="700" fill="{accent}">{esc(metric_left[1])}</text>

    <rect x="219" y="126" width="193" height="42" rx="6" fill="#0A101B" stroke="{BORDER}" stroke-width="1"/>
    <text x="229" y="142" font-size="8.5" fill="{SUBTLE}" letter-spacing="0.9">{esc(metric_right[0])}</text>
    <text x="229" y="159" font-size="11.5" font-weight="700" fill="{TEXT}">{esc(metric_right[1])}</text>

    <!-- Tech chips -->
    {draw_chips(chips, 18, 179)}

    <!-- Bottom link hint -->
    <text x="{w - 18}" y="218" font-size="9.5" fill="{SUBTLE}" text-anchor="end">{esc(footer_url_label)} ↗</text>
    <text x="18" y="218" font-size="9.5" fill="{accent}" opacity="0.85">■ {esc(title.upper().replace(" ", "_"))}</text>
  </g>
    '''
    return svg_wrap(w, h, f"{title} — {subtitle}", body, defs=defs)


def build_flagship_cards() -> Dict[str, str]:
    cards = {}
    cards["card-luko.svg"] = build_project_card(
        title="Luko AI",
        subtitle="AI & RAG PIPELINE",
        status="IN PROGRESS",
        status_color=AMBER,
        accent=CYAN,
        metric_left=("ARCHITECTURE", "LLM + Vector RAG"),
        metric_right=("DOMAIN", "UNTAN Informatics"),
        desc_lines=[
            "Document-grounded AI chatbot answering student",
            "questions via semantic retrieval & async queues.",
        ],
        chips=[("Go", CYAN), ("Python", EMERALD), ("RAG", CYAN), ("Vector DB", AMBER), ("RabbitMQ", EMERALD)],
        sprite_grid=[
            ".....CC.....",
            "...CCEECC...",
            "..CEEEEEEC..",
            ".CC.C..C.CC.",
            ".C.AA..AA.C.",
            ".C........C.",
            ".C..CCCC..C.",
            "..CCGGGGCC..",
            "...C.CC.C...",
            "..CC.AA.CC..",
            ".C...CC...C.",
            "............",
        ],
        sprite_palette={"C": CYAN, "E": EMERALD, "A": AMBER, "G": "#1A3548"},
        index_tag="01",
        footer_url_label="etherift.website",
    )

    cards["card-chronicles.svg"] = build_project_card(
        title="Chronicles-OJ",
        subtitle="ONLINE JUDGE ENGINE",
        status="ACTIVE",
        status_color=EMERALD,
        accent=EMERALD,
        metric_left=("TEAM / ROLE", "9 Devs · Lead API"),
        metric_right=("EXECUTION", "Sandboxed Workers"),
        desc_lines=[
            "Official UNTAN automated code-grading backend",
            "powered by worker pools, AMQP & Docker isolation.",
        ],
        chips=[("Go", CYAN), ("PostgreSQL", EMERALD), ("RabbitMQ", AMBER), ("Docker", CYAN)],
        sprite_grid=[
            ".EEEEEEEEEE.",
            "EGGGGGGGGGGE",
            "EG.C...EE.GE",
            "EG..C.E...GE",
            "EG.C.E.A..GE",
            "EG....A...GE",
            "EG..AAA...GE",
            "EGGGGGGGGGGE",
            ".EEEEEEEEEE.",
            "....E..E....",
            "..EEEEEEEE..",
            "............",
        ],
        sprite_palette={"E": EMERALD, "C": CYAN, "A": AMBER, "G": "#0E2920"},
        index_tag="02",
        footer_url_label="etherift.website",
    )

    cards["card-regtee.svg"] = build_project_card(
        title="REGtee Cloud",
        subtitle="IAAS / PAAS PLATFORM",
        status="ACTIVE",
        status_color=EMERALD,
        accent=AMBER,
        metric_left=("TEAM / ROLE", "3 Devs · Backend"),
        metric_right=("HYPERVISOR", "Proxmox VE API"),
        desc_lines=[
            "Automated VM provisioning cloud platform with",
            "Valkey caching, OAuth2/JWT & payment webhooks.",
        ],
        chips=[("Go", CYAN), ("Proxmox VE", AMBER), ("Valkey", CYAN), ("OAuth2/JWT", EMERALD)],
        sprite_grid=[
            "...AAAAAA...",
            "..AAAAAAAA..",
            ".CCCCCCCCCC.",
            "CGGGGGGGGGGC",
            "CG.E.E..A.GC",
            ".CCCCCCCCCC.",
            "CGGGGGGGGGGC",
            "CG.C.E..A.GC",
            ".CCCCCCCCCC.",
            "CGGGGGGGGGGC",
            "CG.E.C..E.GC",
            ".CCCCCCCCCC.",
        ],
        sprite_palette={"A": AMBER, "C": CYAN, "E": EMERALD, "G": "#1A2538"},
        index_tag="03",
        footer_url_label="etherift.website",
    )

    cards["card-volta.svg"] = build_project_card(
        title="Volta-Trai-Miner",
        subtitle="CUDA / GPU SYSTEMS",
        status="RELEASE v1.0",
        status_color=CYAN,
        accent=CYAN,
        metric_left=("V100 @ 180W", "5.1 MH/s (+22%)"),
        metric_right=("GPU EPOCH BUILD", "3.5 s (~14x CPU)"),
        desc_lines=[
            "Multi-arch SASS-only CUDA engine (sm_70..sm_90)",
            "with zero-drain async streams & auto-HPB tuning.",
        ],
        chips=[("CUDA 12", CYAN), ("SASS sm_70–90", EMERALD), ("OpenSSL 3", AMBER), ("Linux", BODY)],
        sprite_grid=[
            "..C.C.C.C...",
            ".CCCCCCCCCC.",
            "CGGGGGGGGGGC",
            "CG.AAAAAA.GC",
            "CG.AEEEEA.GC",
            "CG.AECCEA.GC",
            "CG.AECCEA.GC",
            "CG.AEEEEA.GC",
            "CG.AAAAAA.GC",
            "CGGGGGGGGGGC",
            ".CCCCCCCCCC.",
            "..C.C.C.C...",
        ],
        sprite_palette={"C": CYAN, "E": EMERALD, "A": AMBER, "G": "#0E2233"},
        index_tag="04",
        footer_url_label="github.com/etherift/Volta-Trai-Miner",
    )
    return cards


def build_architecture_lab() -> str:
    w, h = 880, 214
    nodes = [
        (26, 74, 132, 84, "CLIENT", "HTTP/2 · TLS", "REST / Stratum", CYAN, "01"),
        (194, 74, 138, 84, "GO GATEWAY", "Auth · Rate Limit", "JWT / OAuth2", EMERALD, "02"),
        (368, 74, 138, 84, "RABBITMQ", "AMQP Exchange", "Async Dispatch", AMBER, "03"),
        (542, 74, 146, 84, "WORKER POOL", "RAG · Judge · PVE", "CUDA sm_70..90", CYAN, "04"),
        (724, 74, 130, 84, "DATA LAYER", "PostgreSQL ACID", "Valkey < 2ms", EMERALD, "05"),
    ]
    links = [
        (158, 116, 194, 116, CYAN, "-0.2s"),
        (332, 116, 368, 116, EMERALD, "-0.8s"),
        (506, 116, 542, 116, AMBER, "-1.4s"),
        (688, 116, 724, 116, CYAN, "-2.0s"),
    ]

    node_svg = []
    for x, y, nw, nh, title, l1, l2, col, idx in nodes:
        node_svg.append(f'''
    <rect x="{x}" y="{y}" width="{nw}" height="{nh}" rx="8" fill="#0A101B" stroke="{col}" stroke-opacity="0.55" stroke-width="1.2"/>
    <rect x="{x}" y="{y}" width="{nw}" height="3" rx="1.5" fill="{col}"/>
    <text x="{x + 12}" y="{y + 20}" font-size="8.5" fill="{col}" letter-spacing="1.0">{idx}</text>
    <rect x="{x + nw - 16}" y="{y + 12}" width="6" height="6" fill="{col}" class="led-a" shape-rendering="crispEdges"/>
    <text x="{x + nw / 2:.1f}" y="{y + 42}" font-size="11.5" font-weight="700" fill="{TEXT}" text-anchor="middle">{esc(title)}</text>
    <text x="{x + nw / 2:.1f}" y="{y + 59}" font-size="9.5" fill="{MUTED}" text-anchor="middle">{esc(l1)}</text>
    <text x="{x + nw / 2:.1f}" y="{y + 73}" font-size="9" fill="{SUBTLE}" text-anchor="middle">{esc(l2)}</text>
        ''')

    edge_svg = []
    packets = []
    for i, (x1, y1, x2, y2, col, begin) in enumerate(links):
        edge_svg.append(
            f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{BORDER_HI}" stroke-width="2" stroke-dasharray="4 3"/>'
            f'<polygon points="{x2 - 5},{y2 - 4} {x2 + 1},{y2} {x2 - 5},{y2 + 4}" fill="{col}" opacity="0.85"/>'
        )
        packets.append(
            f'<rect x="-4" y="-3" width="8" height="6" fill="{col}" opacity="0" shape-rendering="crispEdges">'
            f'<animateMotion dur="2.4s" begin="{begin}" repeatCount="indefinite" path="M {x1},{y1} L {x2 - 2},{y2}"/>'
            f'<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;0.15;0.85;1" dur="2.4s" begin="{begin}" repeatCount="indefinite"/>'
            f'</rect>'
        )

    # Return loop trace below nodes
    ret_path = f"M 789,158 L 789,180 L 263,180 L 263,158"
    return_svg = f'''
    <path d="{ret_path}" fill="none" stroke="{BORDER}" stroke-width="1.4" stroke-dasharray="5 4"/>
    <text x="526" y="196" font-size="9.2" fill="{SUBTLE}" text-anchor="middle" letter-spacing="0.6">LOW-LATENCY READBACK · CACHE HIT · OBSERVABLE TELEMETRY</text>
    <rect x="-3" y="-3" width="6" height="6" fill="{EMERALD}" opacity="0" shape-rendering="crispEdges">
      <animateMotion dur="5.2s" begin="-1.6s" repeatCount="indefinite" path="{ret_path}"/>
      <animate attributeName="opacity" values="0;1;1;0" keyTimes="0;0.08;0.92;1" dur="5.2s" begin="-1.6s" repeatCount="indefinite"/>
    </rect>
    '''

    body = f'''
  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="12" fill="{CARD}" stroke="{BORDER_HI}" stroke-width="1.3"/>
  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="12" fill="url(#pixgrid)" opacity="0.35"/>
  {pixel_brackets(w, h, CYAN, size=8, pad=6)}

  <text x="26" y="31" font-size="10.5" font-weight="700" fill="{CYAN}" letter-spacing="1.4">// ARCHITECTURE_LAB</text>
  <text x="172" y="31" font-size="10.5" fill="{SUBTLE}">— live packet flow across backend, AI/RAG &amp; GPU systems</text>
  <text x="{w - 26}" y="31" font-size="9.5" fill="{EMERALD}" text-anchor="end">● PIPELINE NOMINAL</text>
  <line x1="26" y1="46" x2="{w - 26}" y2="46" stroke="{BORDER}" stroke-width="1"/>

  {"".join(edge_svg)}
  {"".join(node_svg)}
  {"".join(packets)}
  {return_svg}
    '''
    return svg_wrap(w, h, "Distributed architecture pipeline animation", body)


def build_tech_stack() -> str:
    w, h = 880, 266
    cols = [
        (
            "LANGUAGES & SYSTEMS",
            CYAN,
            ["Go (Golang)", "Python", "C++", "Java / Spring", "SQL", "Shell / POSIX"],
        ),
        (
            "DATA & CACHING",
            EMERALD,
            ["PostgreSQL", "Valkey", "Redis", "Vector DB", "Schema & Index", "Conn. Pooling"],
        ),
        (
            "MESSAGING & INFRA",
            AMBER,
            ["RabbitMQ", "Apache Kafka", "MQTT", "Docker Sandbox", "Proxmox VE", "Linux / Ubuntu"],
        ),
        (
            "AI / RAG & GPU",
            CYAN,
            ["RAG Pipelines", "LLM Integration", "CUDA 12.x", "SASS sm_70–90", "OpenSSL 3 / TLS", "OAuth2 & JWT"],
        ),
    ]

    col_w = 196
    gap = 14
    start_x = 26
    parts = [
        f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="12" fill="{CARD}" stroke="{BORDER_HI}" stroke-width="1.3"/>',
        f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="12" fill="url(#pixgrid)" opacity="0.3"/>',
        pixel_brackets(w, h, EMERALD, size=8, pad=6),
        f'<text x="26" y="31" font-size="10.5" font-weight="700" fill="{EMERALD}" letter-spacing="1.4">// TECH_ARSENAL</text>',
        f'<text x="150" y="31" font-size="10.5" fill="{SUBTLE}">— production stack used across systems, cloud &amp; compute</text>',
        f'<line x1="26" y1="46" x2="{w - 26}" y2="46" stroke="{BORDER}" stroke-width="1"/>',
    ]

    for i, (heading, col, items) in enumerate(cols):
        cx = start_x + i * (col_w + gap)
        parts.append(
            f'<rect x="{cx}" y="62" width="{col_w}" height="184" rx="8" fill="#0A101B" stroke="{BORDER}" stroke-width="1"/>'
            f'<rect x="{cx}" y="62" width="{col_w}" height="3" rx="1.5" fill="{col}" opacity="0.85"/>'
            f'<text x="{cx + 12}" y="83" font-size="9.5" font-weight="700" fill="{col}" letter-spacing="0.8">{esc(heading)}</text>'
            f'<line x1="{cx + 12}" y1="92" x2="{cx + col_w - 12}" y2="92" stroke="{BORDER}" stroke-width="0.9"/>'
        )
        for j, item in enumerate(items):
            iy = 112 + j * 22
            parts.append(
                f'<rect x="{cx + 14}" y="{iy - 7}" width="5" height="5" fill="{col}" opacity="0.85" shape-rendering="crispEdges"/>'
                f'<text x="{cx + 26}" y="{iy}" font-size="11" fill="{BODY}">{esc(item)}</text>'
            )

    return svg_wrap(w, h, "Technical stack and engineering arsenal", "\n  ".join(parts))


def build_oss_homelab_cards() -> Dict[str, str]:
    w, h = 430, 146
    meshery_sprite = render_sprite(
        [
            "....CCCC....",
            "..CCEEEECC..",
            ".CE.CCCC.EC.",
            "CE.C.AA.C.EC",
            "C..CAAAA..CC",
            "C.EE.AA.EE.C",
            "C.EE.AA.EE.C",
            "C..CAAAA..CC",
            "CE.C.AA.C.EC",
            ".CE.CCCC.EC.",
            "..CCEEEECC..",
            "....CCCC....",
        ],
        {"C": CYAN, "E": EMERALD, "A": AMBER},
        x=24,
        y=45,
        px=4,
    )
    meshery_svg = f'''
  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="11" fill="{CARD}" stroke="{BORDER_HI}" stroke-width="1.3"/>
  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="11" fill="url(#pixgrid)" opacity="0.28"/>
  {pixel_brackets(w, h, EMERALD, size=7, pad=6)}
  <rect x="18" y="38" width="60" height="60" rx="8" fill="#0A101B" stroke="{EMERALD}" stroke-opacity="0.45" stroke-width="1"/>
  {meshery_sprite}
  <text x="92" y="32" font-size="9" fill="{EMERALD}" letter-spacing="1.2">// OPEN-SOURCE CONTRIBUTION</text>
  <text x="92" y="57" font-size="17" font-weight="700" fill="{TEXT}">Meshery (Layer5)</text>
  <text x="92" y="77" font-size="11" fill="{BODY}">Contributed to <tspan fill="{CYAN}">meshery/meshery</tspan> (Go)</text>
  <text x="92" y="95" font-size="10.5" fill="{MUTED}">PR #22910 · merged Nov 2026</text>
  <rect x="92" y="108" width="84" height="20" rx="10" fill="{EMERALD_DIM}" stroke="{EMERALD}" stroke-opacity="0.55" stroke-width="1"/>
  <text x="134" y="121.5" font-size="9" font-weight="700" fill="{EMERALD}" text-anchor="middle">● MERGED</text>
  <text x="{w - 18}" y="122" font-size="9.5" fill="{SUBTLE}" text-anchor="end">View PR #22910 ↗</text>
    '''

    tower_sprite = render_sprite(
        [
            "..CCCCCCCC..",
            ".CGGGGGGGGC.",
            ".CG.E.A..GC.",
            ".CCCCCCCCCC.",
            ".CGGGGGGGGC.",
            ".CG.C.E..GC.",
            ".CCCCCCCCCC.",
            ".CGGGGGGGGC.",
            ".CG.A.E..GC.",
            ".CCCCCCCCCC.",
            ".CG..CC..GC.",
            ".CGGGGGGGGC.",
            "..CC....CC..",
        ],
        {"C": "#334B68", "G": "#0E1A2B", "E": EMERALD, "A": AMBER},
        x=24,
        y=40,
        px=4,
    )
    homelab_svg = f'''
  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="11" fill="{CARD}" stroke="{BORDER_HI}" stroke-width="1.3"/>
  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="11" fill="url(#pixgrid)" opacity="0.28"/>
  {pixel_brackets(w, h, AMBER, size=7, pad=6)}
  <rect x="18" y="34" width="60" height="68" rx="8" fill="#0A101B" stroke="{AMBER}" stroke-opacity="0.45" stroke-width="1"/>
  {tower_sprite}
  <!-- Animated blinking rack LEDs -->
  <g shape-rendering="crispEdges">
    <rect x="40" y="48" width="4" height="4" fill="{EMERALD}" class="led-a"/>
    <rect x="48" y="48" width="4" height="4" fill="{AMBER}" class="led-c"/>
    <rect x="40" y="60" width="4" height="4" fill="{CYAN}" class="led-b"/>
    <rect x="48" y="60" width="4" height="4" fill="{EMERALD}" class="led-a"/>
    <rect x="40" y="72" width="4" height="4" fill="{AMBER}" class="led-b"/>
    <rect x="48" y="72" width="4" height="4" fill="{EMERALD}" class="led-c"/>
  </g>
  <text x="92" y="32" font-size="9" fill="{AMBER}" letter-spacing="1.2">// ENGINEERING DEEP DIVE</text>
  <text x="92" y="57" font-size="17" font-weight="700" fill="{TEXT}">Dedicated Server Build</text>
  <text x="92" y="77" font-size="11" fill="{BODY}">Physical high-compute homelab server</text>
  <text x="92" y="95" font-size="10.5" fill="{MUTED}">3-month build · ~1 kWh full-load draw</text>
  <rect x="92" y="108" width="110" height="20" rx="10" fill="{AMBER_DIM}" stroke="{AMBER}" stroke-opacity="0.55" stroke-width="1"/>
  <text x="147" y="121.5" font-size="9" font-weight="700" fill="{AMBER}" text-anchor="middle">AUG 2026 NOTE</text>
  <text x="{w - 18}" y="122" font-size="9.5" fill="{SUBTLE}" text-anchor="end">etherift.website ↗</text>
    '''

    return {
        "card-meshery.svg": svg_wrap(w, h, "Meshery open-source contribution", meshery_svg),
        "card-homelab.svg": svg_wrap(w, h, "Dedicated server homelab build writeup", homelab_svg),
    }


def build_footer() -> str:
    w, h = 880, 96
    # Balanced pixel skyline + server LED horizon spanning edge-to-edge
    skyline = []
    heights = [
        14, 24, 18, 30, 12, 22, 34, 16, 26, 14, 28, 20, 36, 16, 24, 12,
        22, 18, 32, 14, 26, 20, 16, 28, 12, 20, 14, 24, 18, 28, 14,
    ]
    x = 22
    for i, bh in enumerate(heights):
        bw = 26 if i % 3 else 28
        if x + bw > w - 20:
            break
        skyline.append(
            f'<rect x="{x}" y="{44 - bh}" width="{bw - 4}" height="{bh}" fill="#121C2E" stroke="#1E2D46" stroke-width="0.6"/>'
        )
        if bh >= 20:
            led_col = [CYAN, EMERALD, AMBER][i % 3]
            cls = ["led-a", "led-b", "led-c"][i % 3]
            skyline.append(f'<rect x="{x + 5}" y="{44 - bh + 5}" width="4" height="4" fill="{led_col}" class="{cls}"/>')
        if bh >= 28:
            skyline.append(f'<rect x="{x + 13}" y="{44 - bh + 5}" width="4" height="4" fill="{EMERALD}" class="led-b"/>')
        x += bw

    defs = f'<clipPath id="ftrClip"><rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="12"/></clipPath>'
    body = f'''
  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="12" fill="{CARD}" stroke="{BORDER}" stroke-width="1.2"/>
  <g clip-path="url(#ftrClip)">
    <g shape-rendering="crispEdges">
      {"".join(skyline)}
      <line x1="20" y1="45" x2="{w - 20}" y2="45" stroke="{CYAN}" stroke-opacity="0.45" stroke-width="1.5"/>
    </g>
    <rect x="20" y="44" width="120" height="2" fill="{CYAN}" opacity="0.55" style="animation: scan 8s linear infinite;"/>
    <text x="{w / 2}" y="69" font-size="12" fill="{BODY}" text-anchor="middle">
      <tspan fill="{EMERALD}">&gt;</tspan> Building systems that scale, one commit at a time.<tspan fill="{CYAN}" class="cursor">_</tspan>
    </text>
    <text x="{w / 2}" y="86" font-size="9.5" fill="{SUBTLE}" text-anchor="middle" letter-spacing="0.8">
      ANDREAN STEPHANUS · @ETHERIFT · PONTIANAK, INDONESIA · 2026
    </text>
  </g>
    '''
    return svg_wrap(w, h, "etherift pixel server horizon footer", body, defs=defs)


def build_initial_snake() -> str:
    """Build a crisp initial dark pixel-art contribution snake from real GitHub grid data."""
    w, h = 880, 182
    levels: Dict[str, int] = {}
    if SCRATCH_CONTRIB.exists():
        raw = SCRATCH_CONTRIB.read_text(encoding="utf-8", errors="ignore")
        for dt, lv in re.findall(r'data-date="([^"]+)"[^>]*data-level="(\d)"', raw):
            levels[dt] = int(lv)

    # Sort chronologically into 7x53 matrix (columns = weeks, rows = days Sun..Sat)
    sorted_dates = sorted(levels.keys())
    total = 53 * 7
    grid = [levels[d] for d in sorted_dates[-total:]]
    if len(grid) < total:
        grid = [0] * (total - len(grid)) + grid

    level_colors = {
        0: "#141D2D",
        1: "#0E4D5C",
        2: "#008B99",
        3: "#00D8E6",
        4: "#34D399",
    }

    cell = 12
    gap = 3
    step = cell + gap
    ox = 44
    oy = 54

    cells_svg = []
    # Keep track of active cells — also add subtle pixel cell borders on active cells
    for col in range(53):
        for row in range(7):
            lv = grid[col * 7 + row] if col * 7 + row < len(grid) else 0
            cx = ox + col * step
            cy = oy + row * step
            cells_svg.append(
                f'<rect x="{cx}" y="{cy}" width="{cell}" height="{cell}" rx="2.5" fill="{level_colors.get(lv, level_colors[0])}"/>'
            )

    # Smooth serpentine snake path sweeping across the 7 rows (row-aligned grid center)
    pts = []
    for row in range(7):
        y = oy + row * step + cell / 2
        if row % 2 == 0:
            pts.append((ox + cell / 2, y))
            pts.append((ox + 52 * step + cell / 2, y))
        else:
            pts.append((ox + 52 * step + cell / 2, y))
            pts.append((ox + cell / 2, y))
    d_path = "M " + " L ".join(f"{px:.1f},{py:.1f}" for px, py in pts)

    # Multi-segment glowing pixel snake gliding along path
    snake_segs = []
    seg_specs = [
        (0.0, AMBER, 11),
        (0.18, CYAN, 10),
        (0.36, "#00D0DC", 9),
        (0.54, EMERALD, 8),
        (0.72, "#1E9F77", 7),
    ]
    for delay, col, sz in seg_specs:
        half = sz / 2
        snake_segs.append(
            f'<rect x="{-half:.1f}" y="{-half:.1f}" width="{sz}" height="{sz}" rx="2" fill="{col}">'
            f'<animateMotion dur="22s" begin="-{delay + 4.0:.2f}s" repeatCount="indefinite" path="{d_path}"/>'
            f'</rect>'
        )

    # Legend
    lx = w - 156
    legend = [f'<text x="{lx - 30}" y="{h - 14}" font-size="9" fill="{SUBTLE}">Less</text>']
    for i in range(5):
        legend.append(
            f'<rect x="{lx + i * 14}" y="{h - 23}" width="10" height="10" rx="2" fill="{level_colors[i]}"/>'
        )
    legend.append(f'<text x="{lx + 76}" y="{h - 14}" font-size="9" fill="{SUBTLE}">More</text>')

    body = f'''
  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="12" fill="{CARD}" stroke="{BORDER_HI}" stroke-width="1.3"/>
  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="12" fill="url(#pixgrid)" opacity="0.22"/>
  {pixel_brackets(w, h, CYAN, size=7, pad=6)}
  <text x="26" y="31" font-size="10.5" font-weight="700" fill="{CYAN}" letter-spacing="1.4">// CONTRIBUTION_GRID</text>
  <text x="210" y="31" font-size="10.5" fill="{SUBTLE}">— public activity (refreshed daily via GitHub Actions)</text>
  <line x1="26" y1="42" x2="{w - 26}" y2="42" stroke="{BORDER}" stroke-width="1"/>
  <g shape-rendering="crispEdges">
    {"".join(cells_svg)}
  </g>
  {"".join(snake_segs)}
  <text x="44" y="{h - 14}" font-size="9" fill="{SUBTLE}">github.com/etherift · public calendar (private/NDA repos excluded)</text>
  {"".join(legend)}
    '''
    return svg_wrap(w, h, "GitHub contribution grid snake animation", body)


def main() -> None:
    ASSETS.mkdir(parents=True, exist_ok=True)
    outputs: Dict[str, str] = {
        "header-terminal.svg": build_header_terminal(),
        "status-bar.svg": build_status_bar(),
        "architecture-lab.svg": build_architecture_lab(),
        "tech-stack.svg": build_tech_stack(),
        "footer.svg": build_footer(),
        "github-contribution-grid-snake-dark.svg": build_initial_snake(),
    }
    outputs.update(build_flagship_cards())
    outputs.update(build_oss_homelab_cards())

    for name, content in outputs.items():
        path = ASSETS / name
        path.write_text(content, encoding="utf-8")
        print(f"Generated {path.name} ({len(content):,} bytes)")


if __name__ == "__main__":
    main()
