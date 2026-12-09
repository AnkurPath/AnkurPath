#!/usr/bin/env python3
"""
Generates animated dark-mode SVG cards for Ankur Kumar Pathak's GitHub profile README.
Inspired by iberezh/iberezh, using zero external Python dependencies (stdlib only).

Usage:
  GITHUB_TOKEN=... GITHUB_LOGIN=AnkurPath python3 scripts/generate_svgs.py
  python3 scripts/generate_svgs.py          # Fetches public contributions page for AnkurPath
  python3 scripts/generate_svgs.py --demo   # Generates starter SVGs with demo contribution data
"""

import argparse
import datetime as dt
import json
import os
import random
import re
import urllib.request
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)

SANS = "'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace"

HEAD = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{a}">
<style>
.s{{font-family:{sans}}}
.m{{font-family:{mono}}}
.up{{animation:up .7s cubic-bezier(.2,.8,.2,1) both}}
@keyframes up{{from{{opacity:0;transform:translateY(12px)}}to{{opacity:1;transform:translateY(0)}}}}
{css}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
"""

DOTS = (
    '<defs><pattern id="g" width="22" height="22" patternUnits="userSpaceOnUse">'
    '<circle cx="2" cy="2" r="1.2" fill="#1e1e25"/></pattern></defs>'
)

# Custom geometric "AP" shield crest for Ankur Kumar Pathak
CREST = """
<path d="M46 18 H154 V122 C154 152 130 170 100 182 C70 170 46 152 46 122 Z" fill="none" stroke="#f1f1ec" stroke-width="9"/>
<clipPath id="crin"><path d="M60 32 H140 V120 C140 142 122 156 100 166 C78 156 60 142 60 120 Z"/></clipPath>
<g clip-path="url(#crin)">
  <rect x="64" y="36" width="32" height="8" fill="#fff500"/>
  <rect x="104" y="36" width="32" height="8" fill="#f1f1ec"/>
  <path d="M64 166 L80 54 H96 V166 H85 V128 H74 L69 166 Z M76 115 H85 V76 Z" fill="#f1f1ec"/>
  <path d="M104 54 H128 C136 54 140 60 140 72 V94 C140 106 136 112 128 112 H116 V166 H104 Z M116 66 V100 H126 C128 100 129 98 129 94 V72 C129 68 128 66 126 66 Z" fill="#f1f1ec"/>
</g>
"""


def card(w: int, h: int) -> str:
    return (
        f'<rect width="{w}" height="{h}" rx="22" fill="#0e0e11"/>'
        f'<rect width="{w}" height="{h}" rx="22" fill="url(#g)"/>'
        f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="21.5" fill="none" stroke="#26262d"/>'
    )


def write_svg(name: str, content: str) -> None:
    ET.fromstring(content)
    (ASSETS / f"{name}.svg").write_text(content, encoding="utf-8")


def esc(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def build_static_cards(portfolio_label: str) -> None:
    chips = [
        ("Python · FastAPI", True),
        ("Rust · gRPC", True),
        ("Kubernetes · Argo CD", False),
        ("RAG &amp; LLMs", False),
    ]
    x = 206
    chip_svgs = []
    for i, (label, hot) in enumerate(chips):
        plain_len = len(label.replace("&amp;", "&"))
        cw = plain_len * 8.6 + 32
        stroke = "#fff500" if hot else "#2c2c34"
        chip_svgs.append(
            f'<g class="up" style="animation-delay:{0.42 + i * 0.08:.2f}s">'
            f'<rect x="{x}" y="214" width="{cw:.0f}" height="36" rx="18" fill="#15151a" stroke="{stroke}"/>'
            f'<text x="{x + 16}" y="237" class="m" font-size="14" fill="#f1f1ec">{label}</text></g>'
        )
        x += cw + 12

    hero_css = (
        ".st{transform-box:fill-box;transform-origin:center;"
        "animation:st .6s cubic-bezier(.34,1.56,.64,1) .7s both}"
        "@keyframes st{from{opacity:0;transform:rotate(-14deg) scale(.6)}}"
    )
    badge_w = max(190, int(len(portfolio_label) * 9.8 + 42))
    badge_x = 1154 - badge_w
    badge_cx = badge_x + badge_w / 2
    hero = (
        HEAD.format(
            w=1200,
            h=300,
            sans=SANS,
            mono=MONO,
            a="Hi, I'm Ankur Kumar Pathak. Software Development Engineer building Python &amp; Rust microservices, Kubernetes GitOps, and RAG systems.",
            css=hero_css,
        )
        + DOTS
        + card(1200, 300)
        + f"""
<g class="up" transform="translate(38,52) scale(.72)">{CREST}</g>
<text x="206" y="118" class="s up" font-size="66" font-weight="800" letter-spacing="-2.2" fill="#f1f1ec" style="animation-delay:.1s">Hi, I'm</text>
<rect x="424" y="60" width="214" height="76" rx="12" fill="#fff500" class="up" style="animation-delay:.2s"/>
<text x="440" y="118" class="s up" font-size="66" font-weight="800" letter-spacing="-2.2" fill="#0e0e11" style="animation-delay:.2s">Ankur</text>
<text x="208" y="176" class="s up" font-size="22" fill="#b9b9c0" style="animation-delay:.3s">Software Development Engineer (5 yrs) · Python &amp; Rust APIs, GitOps &amp; RAG Systems.</text>
{''.join(chip_svgs)}
<g class="st">
  <g transform="rotate(-3 {badge_cx:.1f} 69)">
    <rect x="{badge_x}" y="44" width="{badge_w}" height="48" rx="10" fill="#fff500"/>
    <text x="{badge_cx:.1f}" y="74" class="m" font-size="16" font-weight="700" fill="#0e0e11" text-anchor="middle">{esc(portfolio_label)}</text>
  </g>
</g>
</svg>"""
    )
    write_svg("hero", hero)

    buttons = [
        ("btn-portfolio", "Portfolio", "Next.js", True),
        ("btn-linkedin", "LinkedIn", "", False),
        ("btn-leetcode", "LeetCode", "ankur_pathak", False),
        ("btn-x", "X", "@ankurpathak_12", False),
        ("btn-email", "Email", "", False),
    ]
    for name, label, sub, hot in buttons:
        bw = int(len(label) * 10.6 + (len(sub) * 8.4 + 16 if sub else 0) + 44)
        fg, bg, bd = ("#0e0e11", "#fff500", "#fff500") if hot else ("#f1f1ec", "#15151a", "#2c2c34")
        sub_fill = "#3d3b12" if hot else "#9d9da5"
        sub_svg = (
            f'<tspan font-weight="400" fill="{sub_fill}" font-size="13" dx="12">{esc(sub)}</tspan>'
            if sub
            else ""
        )
        write_svg(
            name,
            HEAD.format(w=bw, h=46, sans=SANS, mono=MONO, a=label, css="")
            + f'<rect x="1" y="1" width="{bw-2}" height="44" rx="12" fill="{bg}" stroke="{bd}"/>'
            + f'<text x="22" y="29" class="m" font-size="16" font-weight="700" fill="{fg}">{esc(label)}{sub_svg}</text></svg>',
        )

    lines = [
        ("$", "whoami", "p"),
        ("", "ankur kumar pathak  ·  software development engineer  ·  bengaluru", "b"),
        ("", "5 years building microservices, low-latency APIs, GitOps &amp; AI apps.", "o"),
        ("$", "cat stack.txt", "p"),
        ("→", "languages:   Python · Rust · SQL · TypeScript", "n"),
        ("→", "systems:     FastAPI · Tonic (gRPC) · ZeroMQ · PostgreSQL · Redis · MongoDB", "n"),
        ("→", "cloud/sec:   Kubernetes · Argo CD · Helm · Docker · AWS · Keycloak · OPA", "n"),
        ("→", "ai/llm:      OpenAI APIs · Retrieval-Augmented Generation (RAG) · Self-Consistency", "n"),
    ]
    y, out = 112, []
    for i, (prompt, text, kind) in enumerate(lines):
        if kind == "p" and i:
            y += 12
        delay = 0.35 + i * 0.32
        p_color = "#fff500" if prompt == "$" else "#7f7f88"
        t_color = {"p": "#f1f1ec", "b": "#f1f1ec", "o": "#b9b9c0", "n": "#d9d9d4"}[kind]
        fw = "700" if kind in ("p", "b") else "400"
        p_svg = (
            f'<text x="64" y="{y}" class="m" font-size="17" font-weight="700" fill="{p_color}">{prompt}</text>'
            if prompt
            else ""
        )
        out.append(
            f'<g class="ty" style="animation-delay:{delay:.2f}s">{p_svg}'
            f'<text x="{90 if prompt else 64}" y="{y}" class="m" font-size="17" font-weight="{fw}" fill="{t_color}">{text}</text></g>'
        )
        y += 34

    term_h = y + 54
    cursor_delay = 0.35 + len(lines) * 0.32
    out.append(
        f'<g class="ty" style="animation-delay:{cursor_delay:.2f}s">'
        f'<text x="64" y="{y + 12}" class="m" font-size="17" font-weight="700" fill="#fff500">$</text>'
        f'<rect x="90" y="{y - 3}" width="11" height="20" fill="#fff500" class="bl"/></g>'
    )
    term_css = (
        ".ty{animation:ty .5s steps(24) both}"
        "@keyframes ty{from{clip-path:inset(0 100% 0 0)}}"
        ".bl{animation:bl 1.1s steps(1) infinite}"
        "@keyframes bl{50%{opacity:0}}"
    )
    write_svg(
        "terminal",
        HEAD.format(
            w=1200,
            h=term_h + 20,
            sans=SANS,
            mono=MONO,
            a="Terminal summary of Ankur Kumar Pathak's stack and engineering experience.",
            css=term_css,
        )
        + DOTS
        + card(1200, term_h + 20)
        + f"""
<rect x="24" y="24" width="1152" height="{term_h - 28}" rx="14" fill="#121217" stroke="#26262d"/>
<circle cx="50" cy="52" r="6" fill="#ff6b6b"/><circle cx="70" cy="52" r="6" fill="#3a3a42"/><circle cx="90" cy="52" r="6" fill="#fff500"/>
<text x="600" y="57" class="m" font-size="14" fill="#7f7f88" text-anchor="middle">ankur@westack: ~</text>
<line x1="24" y1="76" x2="1176" y2="76" stroke="#26262d"/>
{''.join(out)}
</svg>""",
    )

    now_svg = (
        HEAD.format(
            w=1200,
            h=228,
            sans=SANS,
            mono=MONO,
            a="Now at Staffinity Technologies GmbH: leading WeStack Kubernetes GitOps platform and Data Visualization SaaS.",
            css="",
        )
        + DOTS
        + card(1200, 228)
        + """
<rect x="44" y="40" width="12" height="12" rx="6" fill="#fff500"/>
<text x="68" y="51" class="m up" font-size="14" font-weight="600" fill="#9d9da5">CURRENTLY AT STAFFINITY TECHNOLOGIES GMBH · BENGALURU</text>
<text x="44" y="106" class="s up" font-size="38" font-weight="800" letter-spacing="-1.2" fill="#f1f1ec" style="animation-delay:.1s">Leading <tspan fill="#fff500">WeStack</tspan> &amp; High-Throughput APIs</text>
<text x="44" y="144" class="s up" font-size="18" fill="#b9b9c0" style="animation-delay:.2s">Rust (gRPC / Tonic) + Keycloak JWT + OPA RBAC + Argo CD &amp; Helm multi-tenant GitOps · FastAPI SaaS for 5,000+ users.</text>
<g class="up" style="animation-delay:.3s">
  <rect x="44" y="168" width="212" height="32" rx="8" fill="#15151a" stroke="#fff500"/><text x="150" y="189" class="m" font-size="13" font-weight="700" fill="#fff500" text-anchor="middle">hours → mins provisioning</text>
  <rect x="268" y="168" width="176" height="32" rx="8" fill="#15151a" stroke="#2c2c34"/><text x="356" y="189" class="m" font-size="13" fill="#f1f1ec" text-anchor="middle">99.9% API uptime</text>
  <rect x="456" y="168" width="192" height="32" rx="8" fill="#15151a" stroke="#2c2c34"/><text x="552" y="189" class="m" font-size="13" fill="#f1f1ec" text-anchor="middle">-40% log latency (Bizdata)</text>
  <rect x="660" y="168" width="186" height="32" rx="8" fill="#15151a" stroke="#2c2c34"/><text x="753" y="189" class="m" font-size="13" fill="#f1f1ec" text-anchor="middle">5,000+ SaaS active users</text>
</g>
</svg>"""
    )
    write_svg("now-building", now_svg)

    # 5. Featured Architecture & Systems Card (matches portfolio theme)
    projects = [
        (
            "e91c6b2",
            "WeStack",
            "Staffinity",
            "Rust · Tonic (gRPC) · Keycloak JWT · OPA RBAC · Argo CD · Helm · Kubernetes",
            "hrs → mins",
            "multi-tenant provisioning",
            True,
        ),
        (
            "f3d8a04",
            "Data Visualization SaaS",
            "Staffinity",
            "Python · FastAPI · PostgreSQL · OAuth 2.0 · JWT · Pytest",
            "5,000+ users",
            "99.9% API uptime",
            False,
        ),
        (
            "8b2d7e1",
            "Async Log Pipeline",
            "Bizdata Inc",
            "Python · FastAPI · ZeroMQ · WebSockets · MySQL",
            "-40% latency",
            "+25% message throughput",
            False,
        ),
        (
            "4a9c310",
            "Notebook LLM",
            "AI / RAG",
            "Python · OpenAI API · Retrieval-Augmented Generation · Vector Search",
            "RAG Q&amp;A",
            "complex doc synthesis",
            False,
        ),
        (
            "7e5b12d",
            "Self-Consistency Answer Engine",
            "LLM Reasoning",
            "Python · OpenAI API · Self-Consistency Prompting · Eval",
            "Multi-path",
            "higher answer reliability",
            False,
        ),
    ]
    proj_rows = []
    py = 98
    for i, (h_hash, title, ctx, stack, metric, sub_metric, hot) in enumerate(projects):
        delay = 0.1 + i * 0.08
        border = "#fff500" if hot else "#26262d"
        hash_bg = "#fff500" if hot else "#22222b"
        hash_fg = "#0e0e11" if hot else "#9d9da5"
        proj_rows.append(
            f'<g class="up" style="animation-delay:{delay:.2f}s">'
            f'<rect x="44" y="{py}" width="1112" height="78" rx="14" fill="#15151a" stroke="{border}"/>'
            f'<rect x="64" y="{py + 15}" width="78" height="24" rx="6" fill="{hash_bg}"/>'
            f'<text x="103" y="{py + 31}" class="m" font-size="12" font-weight="700" fill="{hash_fg}" text-anchor="middle">{h_hash}</text>'
            f'<text x="156" y="{py + 33}" class="s" font-size="19" font-weight="700" fill="#f1f1ec">{title}<tspan class="m" font-size="13" font-weight="500" fill="#7f7f88" dx="12">· {ctx}</tspan></text>'
            f'<text x="64" y="{py + 60}" class="m" font-size="13" fill="#9d9da5">{stack}</text>'
            f'<text x="1134" y="{py + 33}" class="m" font-size="16" font-weight="700" fill="#fff500" text-anchor="end">{metric}</text>'
            f'<text x="1134" y="{py + 58}" class="m" font-size="12" fill="#9d9da5" text-anchor="end">{sub_metric}</text>'
            f'</g>'
        )
        py += 90

    proj_h = py + 24
    write_svg(
        "projects",
        HEAD.format(
            w=1200,
            h=proj_h,
            sans=SANS,
            mono=MONO,
            a="Featured Architecture and Systems: WeStack, Data Visualization SaaS, Async Log Pipeline, Notebook LLM, Self-Consistency Answer Engine.",
            css="",
        )
        + DOTS
        + card(1200, proj_h)
        + f"""
<text x="44" y="68" class="s up" font-size="32" font-weight="800" letter-spacing="-1" fill="#f1f1ec">Featured Architecture &amp; Systems</text>
<text x="1156" y="66" class="m up" font-size="14" font-weight="700" fill="#fff500" text-anchor="end">inspect all →</text>
{''.join(proj_rows)}
</svg>""",
    )

    repo_buttons = [
        ("btn-all-projects", "All Projects", "ankur-pathak.vercel.app", True),
        ("btn-notebook", "Notebook LLM", "GitHub", False),
        ("btn-consistency", "Self-Consistency Engine", "GitHub", False),
    ]
    for name, label, sub, hot in repo_buttons:
        bw = int(len(label) * 10.6 + (len(sub) * 8.4 + 16 if sub else 0) + 44)
        fg, bg, bd = ("#0e0e11", "#fff500", "#fff500") if hot else ("#f1f1ec", "#15151a", "#2c2c34")
        sub_fill = "#3d3b12" if hot else "#9d9da5"
        write_svg(
            name,
            HEAD.format(w=bw, h=46, sans=SANS, mono=MONO, a=label, css="")
            + f'<rect x="1" y="1" width="{bw-2}" height="44" rx="12" fill="{bg}" stroke="{bd}"/>'
            + f'<text x="22" y="29" class="m" font-size="16" font-weight="700" fill="{fg}">{esc(label)}<tspan font-weight="400" fill="{sub_fill}" font-size="13" dx="12">{esc(sub)}</tspan></text></svg>',
        )


def fetch_github_calendar_graphql(login: str, token: str):
    q = (
        '{ user(login:"%s"){ contributionsCollection{ contributionCalendar{ '
        "totalContributions weeks{ contributionDays{ date contributionCount } } } } } }"
        % login
    )
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        json.dumps({"query": q}).encode(),
        {"Authorization": f"bearer {token}", "User-Agent": "ankur-profile-readme"},
    )
    data = json.load(urllib.request.urlopen(req, timeout=15))
    cal = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    weeks = [
        [(dt.date.fromisoformat(d["date"]), d["contributionCount"]) for d in w["contributionDays"]]
        for w in cal["weeks"]
    ]
    return cal["totalContributions"], weeks


def fetch_github_calendar_public(login: str):
    req = urllib.request.Request(
        f"https://github.com/users/{login}/contributions",
        headers={"User-Agent": "Mozilla/5.0"},
    )
    html = urllib.request.urlopen(req, timeout=15).read().decode("utf-8", errors="ignore")

    tip_counts = {}
    for cid, text in re.findall(r'<tool-tip[^>]*for="([^"]+)"[^>]*>([^<]+)</tool-tip>', html):
        m = re.match(r"^(\d+)\s+contribution", text.strip())
        tip_counts[cid] = int(m.group(1)) if m else 0

    day_map = {}
    for td in re.findall(r'<td[^>]*data-date="[^"]+"[^>]*>', html):
        dm = re.search(r'data-date="(\d{4}-\d{2}-\d{2})"', td)
        im = re.search(r'id="([^"]+)"', td)
        if dm and im:
            d = dt.date.fromisoformat(dm.group(1))
            day_map[d] = tip_counts.get(im.group(1), 0)

    if not day_map:
        raise RuntimeError("Could not parse public contribution calendar")

    sorted_days = sorted(day_map.items())
    weeks_dict = defaultdict(list)
    for d, count in sorted_days:
        # Group into Sunday-start weeks
        sun = d - dt.timedelta(days=(d.weekday() + 1) % 7)
        weeks_dict[sun].append((d, count))

    weeks = [weeks_dict[k] for k in sorted(weeks_dict)]
    h2 = re.search(r'id="js-contribution-activity-description"[^>]*>\s*([\d,]+)\s+contribution', html, re.S)
    total = int(h2.group(1).replace(",", "")) if h2 else sum(day_map.values())
    return total, weeks


def demo_calendar():
    rng = random.Random(42)
    today = dt.date.today()
    start = today - dt.timedelta(days=370)
    start -= dt.timedelta(days=(start.weekday() + 1) % 7)
    weeks = []
    cur = start
    total = 0
    while cur <= today:
        w = []
        for _ in range(7):
            if cur > today:
                break
            base = rng.choice([0, 0, 1, 2, 3, 4, 6, 9, 12])
            if cur.month in (today.month, (today.month - 2) % 12 or 12):
                base += rng.choice([0, 2, 4])
            total += base
            w.append((cur, base))
            cur += dt.timedelta(days=1)
        weeks.append(w)
    return total, weeks


def build_activity_cards(total_contributions: int, weeks: list, is_demo: bool) -> None:
    days = [d for w in weeks for d in w]
    today = days[-1][0]
    fmt = lambda n: f"{n:,}"

    months = defaultdict(int)
    for d, n in days:
        months[(d.year, d.month)] += n
    full = {k: v for k, v in months.items() if k != (today.year, today.month)} or months
    best_month_key = max(full, key=full.get)

    yr = [(d, n) for d, n in days if d > today - dt.timedelta(days=365)]
    best_day, best_day_count = max(yr, key=lambda x: x[1])

    stamp = (
        f"demo preview · {today.day} {today.strftime('%b %Y')}"
        if is_demo
        else f"redrawn every night · {today.day} {today.strftime('%b %Y')}"
    )

    tiles = [
        (fmt(total_contributions), ["contributions in", "the last year"], True),
        (fmt(full[best_month_key]), ["most productive month,", dt.date(best_month_key[0], best_month_key[1], 1).strftime("%B %Y")], False),
        (fmt(best_day_count), ["record for a single day,", f"{best_day.day} {best_day.strftime('%b %Y')}"], False),
    ]
    tile_svgs = []
    for i, (big, small, hot) in enumerate(tiles):
        x = 48 + i * 376
        fg, sub, bg = ("#0e0e11", "#3d3b12", "#fff500") if hot else ("#f1f1ec", "#9d9da5", "#15151a")
        stroke = "#fff500" if hot else "#26262d"
        tile_svgs.append(
            f'<g class="up" style="animation-delay:{0.15 + i * 0.1:.2f}s">'
            f'<rect x="{x}" y="108" width="352" height="168" rx="16" fill="{bg}" stroke="{stroke}"/>'
            f'<text x="{x+22}" y="182" class="s" font-size="64" font-weight="800" letter-spacing="-2.4" fill="{fg}">{big}</text>'
            f'<text x="{x+22}" y="220" class="m" font-size="14" fill="{sub}">{small[0]}</text>'
            f'<text x="{x+22}" y="242" class="m" font-size="14" fill="{sub}">{small[1]}</text></g>'
        )

    write_svg(
        "stats",
        HEAD.format(
            w=1200,
            h=316,
            sans=SANS,
            mono=MONO,
            a=f"On GitHub: {tiles[0][0]} contributions in the last year.",
            css="",
        )
        + DOTS
        + card(1200, 316)
        + f"""
<text x="48" y="72" class="s up" font-size="34" font-weight="800" letter-spacing="-1" fill="#f1f1ec">On GitHub</text>
<text x="1152" y="70" class="m up" font-size="14" fill="#7f7f88" text-anchor="end">{stamp}</text>
{''.join(tile_svgs)}
</svg>""",
    )

    last = weeks[-26:]
    vals = sorted(n for w_ in last for _, n in w_ if n)
    cut = [vals[int(len(vals) * f)] for f in (0.25, 0.5, 0.75)] if vals else [1, 2, 3]

    def shade(n: int):
        if not n:
            return "#17171c", "#3a3a42"
        lv = sum(n > c for c in cut)
        return [("#3a380f", "#d8d39a"), ("#6e6a12", "#f1f1ec"), ("#b8b20c", "#0e0e11"), ("#fff500", "#0e0e11")][lv]

    cells, labels, seen = [], [], set()
    for ci, w_ in enumerate(last):
        x = 48 + ci * 42.4
        for d, n in w_:
            if d.month not in seen and (d.day <= 7 or ci == 0):
                seen.add(d.month)
                labels.append(f'<text x="{x:.1f}" y="112" class="m" font-size="14" fill="#9d9da5">{d.strftime("%b")}</text>')
            y = 128 + ((d.weekday() + 1) % 7) * 42.4
            bg, fg = shade(n)
            txt = (
                f'<text x="{x+19:.1f}" y="{y+24:.1f}" class="m" font-size="{12 if n < 100 else 11}" font-weight="600" fill="{fg}" text-anchor="middle">{n}</text>'
                if n
                else ""
            )
            cells.append(
                f'<g class="pop" style="animation-delay:{ci * 0.025:.3f}s">'
                f'<rect x="{x:.1f}" y="{y:.1f}" width="38" height="38" rx="7" fill="{bg}"/>{txt}</g>'
            )

    six_months = sum(n for w_ in last for _, n in w_)
    legend = "".join(
        f'<rect x="{1000 + k * 22}" y="453" width="16" height="16" rx="4" fill="{c}"/>'
        for k, c in enumerate(["#17171c", "#3a380f", "#6e6a12", "#b8b20c", "#fff500"])
    )
    pop_css = (
        ".pop{transform-box:fill-box;transform-origin:center;"
        "animation:pop .45s cubic-bezier(.34,1.56,.64,1) both}"
        "@keyframes pop{from{opacity:0;transform:scale(.4)}}"
    )
    write_svg(
        "heatmap",
        HEAD.format(
            w=1200,
            h=490,
            sans=SANS,
            mono=MONO,
            a=f"{fmt(six_months)} contributions in the last 6 months.",
            css=pop_css,
        )
        + DOTS
        + card(1200, 490)
        + f"""
<text x="48" y="72" class="s up" font-size="34" font-weight="800" letter-spacing="-1" fill="#fff500">{fmt(six_months)}<tspan fill="#f1f1ec" font-size="22" font-weight="600" letter-spacing="0" dx="10">contributions in the last 6 months</tspan></text>
{''.join(labels)}{''.join(cells)}
<text x="48" y="466" class="m" font-size="14" fill="#7f7f88">contributions per day</text>
<text x="990" y="466" class="m" font-size="14" fill="#7f7f88" text-anchor="end">less</text>{legend}<text x="1112" y="466" class="m" font-size="14" fill="#7f7f88">more</text>
</svg>""",
    )

    keys = sorted(months)[-12:]
    top = max(months[k] for k in keys) or 1
    bars = []
    for i, k in enumerate(keys):
        n = months[k]
        h = max(3, 190 * n / top)
        x = 48 + i * 92.5
        y = 300 - h
        hot = k == best_month_key
        so_far = (
            f'<text x="{x+45:.1f}" y="346" class="m" font-size="12" fill="#7f7f88" text-anchor="middle">so far</text>'
            if k == (today.year, today.month)
            else ""
        )
        bars.append(
            f'<rect x="{x+12:.1f}" y="{y:.1f}" width="66" height="{h:.1f}" rx="6" fill="{"#fff500" if hot else "#2e2e36"}" class="bar" style="animation-delay:{0.1 + i * 0.06:.2f}s"/>'
            f'<text x="{x+45:.1f}" y="{y-10:.1f}" class="m up" font-size="14" font-weight="600" fill="{"#fff500" if hot else "#d9d9d4"}" text-anchor="middle" style="animation-delay:{0.45 + i * 0.06:.2f}s">{fmt(n)}</text>'
            f'<text x="{x+45:.1f}" y="326" class="m" font-size="14" fill="#9d9da5" text-anchor="middle">{dt.date(k[0], k[1], 1).strftime("%b")}</text>'
            + so_far
        )
    first_val = next((months[k] for k in keys if months[k]), 0)
    bar_css = (
        ".bar{transform-box:fill-box;transform-origin:bottom;"
        "animation:gr .9s cubic-bezier(.2,.8,.2,1) both}"
        "@keyframes gr{from{transform:scaleY(0)}}"
    )
    write_svg(
        "months",
        HEAD.format(
            w=1200,
            h=370,
            sans=SANS,
            mono=MONO,
            a=f"Contributions per month over the last 12 months, peaking at {fmt(full[best_month_key])}.",
            css=bar_css,
        )
        + DOTS
        + card(1200, 370)
        + f"""
<text x="48" y="72" class="s up" font-size="34" font-weight="800" letter-spacing="-1" fill="#f1f1ec">From {first_val} to <tspan fill="#fff500">{fmt(full[best_month_key])}</tspan> a month</text>
<line x1="48" y1="300.5" x2="1152" y2="300.5" stroke="#26262d"/>
{''.join(bars)}
</svg>""",
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--demo", action="store_true", help="Use deterministic demo contribution metrics")
    parser.add_argument("--login", default=os.environ.get("GITHUB_LOGIN", "AnkurPath"))
    parser.add_argument("--portfolio-label", default=os.environ.get("PORTFOLIO_LABEL", "ankur-pathak.vercel.app"))
    args = parser.parse_args()

    build_static_cards(args.portfolio_label)

    login = args.login.strip() or "AnkurPath"
    token = os.environ.get("GITHUB_TOKEN", "").strip()

    if args.demo:
        total, weeks = demo_calendar()
        build_activity_cards(total, weeks, is_demo=True)
        print("Generated demo SVGs")
        return

    if token:
        total, weeks = fetch_github_calendar_graphql(login, token)
        build_activity_cards(total, weeks, is_demo=False)
        print(f"Generated live GraphQL SVGs for @{login}: {total} contributions")
    else:
        try:
            total, weeks = fetch_github_calendar_public(login)
            build_activity_cards(total, weeks, is_demo=False)
            print(f"Generated live public SVGs for @{login}: {total} contributions")
        except Exception as err:
            print(f"Public fetch failed ({err}); falling back to demo data")
            total, weeks = demo_calendar()
            build_activity_cards(total, weeks, is_demo=True)


if __name__ == "__main__":
    main()
