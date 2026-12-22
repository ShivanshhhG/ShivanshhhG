#!/usr/bin/env python3
"""Generate bespoke, data-driven SVGs for ShivanshhhG's GitHub profile README."""

import base64
import html
import json
import math
import os
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

USERNAME = os.environ.get("GITHUB_USER", "ShivanshhhG")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
ASSETS = Path("assets")
ASSETS.mkdir(exist_ok=True)

TARGET_REPOS = [
    ("kubernetes-sigs/kueue", "Kueue", "#326ce5"),
    ("apache/polaris", "Polaris", "#818cf8"),
    ("apache/iceberg", "Iceberg", "#38bdf8"),
    ("apache/arrow", "Arrow", "#f43f5e"),
    ("apache/airflow", "Airflow", "#0ea5e9"),
    ("apache/yunikorn-core", "YuniKorn", "#f59e0b"),
    ("kubernetes/kubernetes", "kubectl", "#60a5fa"),
    ("kubernetes-sigs/kustomize", "Kustomize", "#3b82f6"),
    ("kubernetes-csi/external-snapshotter", "K8s CSI", "#2dd4bf"),
    ("openSUSE/osc", "openSUSE osc", "#84cc16"),
]

# --- Palette (Obsidian Observability Console) ---
BG = "#0a0e14"
SURFACE = "#111827"
BORDER = "#1f2937"
TEXT = "#f8fafc"
MUTED = "#94a3b8"
DIM = "#64748b"
CYAN = "#22d3ee"
EMERALD = "#10b981"
INDIGO = "#818cf8"
AMBER = "#f59e0b"
ROSE = "#f43f5e"

SERIF = "'Instrument Serif', Georgia, serif"
MONO = "'JetBrains Mono', monospace"


def embedded_fonts_css() -> str:
    sr_path = ASSETS / "fonts" / "InstrumentSerif-normal.woff2"
    si_path = ASSETS / "fonts" / "InstrumentSerif-italic.woff2"
    jb_path = ASSETS / "fonts" / "JetBrainsMono-700.woff2"
    rules = []
    if sr_path.exists():
        b64 = base64.b64encode(sr_path.read_bytes()).decode("ascii")
        rules.append(
            f"@font-face {{ font-family: 'Instrument Serif'; font-weight: 400; font-style: normal; "
            f"src: url('data:font/woff2;base64,{b64}') format('woff2'); }}"
        )
    if si_path.exists():
        b64 = base64.b64encode(si_path.read_bytes()).decode("ascii")
        rules.append(
            f"@font-face {{ font-family: 'Instrument Serif'; font-weight: 400; font-style: italic; "
            f"src: url('data:font/woff2;base64,{b64}') format('woff2'); }}"
        )
    if jb_path.exists():
        b64 = base64.b64encode(jb_path.read_bytes()).decode("ascii")
        rules.append(
            f"@font-face {{ font-family: 'JetBrains Mono'; font-weight: 400 800; font-style: normal; "
            f"src: url('data:font/woff2;base64,{b64}') format('woff2'); }}"
        )
    return "\n".join(rules)


def graphql(query: str) -> dict:
    if not TOKEN:
        raise RuntimeError("GITHUB_TOKEN environment variable is required")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query}).encode("utf-8"),
        headers={
            "Authorization": f"bearer {TOKEN}",
            "Content-Type": "application/json",
            "User-Agent": f"{USERNAME}-profile-generator",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    if "errors" in payload:
        raise RuntimeError(f"GraphQL errors: {payload['errors']}")
    return payload["data"]


def fetch_github_data() -> dict:
    search_fields = []
    for idx, (repo, _, _) in enumerate(TARGET_REPOS):
        search_fields.append(
            f'm_{idx}: search(query: "type:pr author:{USERNAME} repo:{repo} is:merged", type: ISSUE, first: 1) {{ issueCount }}'
        )

    query = f"""
    query {{
      user(login: "{USERNAME}") {{
        contributionsCollection {{
          totalCommitContributions
          contributionCalendar {{
            totalContributions
            weeks {{
              contributionDays {{
                date
                contributionCount
              }}
            }}
          }}
        }}
        mergedPRs: pullRequests(states: MERGED, first: 1) {{ totalCount }}
        repositories(first: 50, ownerAffiliations: OWNER, isFork: false, orderBy: {{field: PUSHED_AT, direction: DESC}}) {{
          nodes {{
            languages(first: 8, orderBy: {{field: SIZE, direction: DESC}}) {{
              edges {{
                size
                node {{ name color }}
              }}
            }}
          }}
        }}
      }}
      {chr(10).join(search_fields)}
    }}
    """
    return graphql(query)


def compute_streaks(days: list[dict]) -> tuple[int, int]:
    longest = 0
    running = 0
    for d in days:
        if d["contributionCount"] > 0:
            running += 1
            longest = max(longest, running)
        else:
            running = 0

    current = 0
    idx = len(days) - 1
    if idx >= 0 and days[idx]["contributionCount"] == 0:
        idx -= 1
    while idx >= 0 and days[idx]["contributionCount"] > 0:
        current += 1
        idx -= 1
    return current, longest


def heat_color(count: int) -> str:
    if count == 0:
        return "#161b26"
    if count <= 2:
        return "#0e4f5c"
    if count <= 5:
        return "#0e7490"
    if count <= 10:
        return "#06b6d4"
    return "#67e8f9"


def write_hero(data: dict) -> None:
    """Draw one tower per week, using a square-root scale for busy weeks."""
    import random
    rng = random.Random(42)
    weeks = data["user"]["contributionsCollection"]["contributionCalendar"]["weeks"][-52:]
    totals = [sum(day["contributionCount"] for day in w["contributionDays"]) for w in weeks]
    peak = max([1] + totals)
    towers = []
    for i, total in enumerate(totals):
        x = 569 + i * 6.65
        h = 6 + round(132 * math.sqrt(total / peak))
        windows = "".join(f'M{x+1} {211-j}h3' for j in range(0, h-5, 5) if rng.random() < .63)
        color = rng.choice(["#67e8f9", "#c4b5fd", "#ffdfac"])
        towers.append(f'<g><title>Week of {weeks[i]["contributionDays"][0]["date"]} · {total} contributions</title>'
                      f'<rect x="{x}" y="{216-h}" width="6" height="{h}" fill="#0b1429"/>'
                      f'<path d="{windows}" stroke="{color}" stroke-width="2" opacity=".8"/></g>')
    stars = "".join(f'<circle cx="{rng.randrange(425,913)}" cy="{rng.randrange(10,156)}" r="{rng.choice([.6,1,1.4])}"/>' for _ in range(74))
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="920" height="330" viewBox="0 0 920 330">
    <defs>
      <style>{embedded_fonts_css()}
      @media(prefers-reduced-motion:no-preference){{
        .print{{animation:print 1.6s steps(55) both}}
        @keyframes print{{from{{clip-path:inset(0 0 100% 0)}}to{{clip-path:inset(0)}}}}
        .cursor{{animation:shine 1.2s infinite alternate}}
      }}
      @media(prefers-reduced-motion:no-preference){{
        .stars{{animation:shine 4s ease-in-out infinite alternate}}
        @keyframes shine{{from{{opacity:.35}}to{{opacity:1}}}}
        .meteor{{animation:shoot 8s infinite}}
        @keyframes shoot{{0%{{transform:translate(60px,-30px);opacity:0}}10%{{opacity:1}}28%,100%{{transform:translate(-145px,72px);opacity:0}}}}
      }}</style>
      <linearGradient id="sky" x2="0" y2="1"><stop stop-color="#101632"/><stop offset=".68" stop-color="#725395"/><stop offset="1" stop-color="#ff997a"/></linearGradient>
      <linearGradient id="shade"><stop offset=".54" stop-color="#090f1c"/><stop offset=".78" stop-color="#090f1c" stop-opacity="0"/></linearGradient>
      <linearGradient id="sun" x2="0" y2="1"><stop stop-color="#ffefbb"/><stop offset="1" stop-color="#ff778c"/></linearGradient>
      <linearGradient id="ink" x1="0" y1="0" x2=".85" y2=".85">
        <stop stop-color="#fff"/><stop offset=".28" stop-color="#96f5ff"/><stop offset=".68" stop-color="#a59aff"/><stop offset="1" stop-color="#fba9be"/>
      </linearGradient>
      <pattern id="code" width="60" height="25" patternUnits="userSpaceOnUse">
        <g font-family="monospace" font-weight="bold" font-size="5.4" fill="white">
          <text y="5">+@#.*:%#@$*+=:7%#*</text><text y="10">:x=+#*%#+-:/@%#./+</text>
          <text y="15">=#*+*#@%.*@*:%.=+#</text><text y="20">#x.:=*%#/.+#*@#/+:*</text>
          <text y="25">#@%#x*+/.+=*%.#@++</text>
        </g>
      </pattern>
      <mask id="ascii"><rect width="300" height="330" fill="url(#code)"/></mask>
      <path id="hair" d="M53 129Q46 115 55 94L41 109Q41 96 59 76L43 82Q63 66 68 54L55 53Q81 50 88 35L83 23L96 32Q123 15 146 32L164 20L157 32Q186 34 191 57L202 53L196 65Q210 79 201 97L213 91Q211 105 196 113L202 121L185 117L193 132L178 126L182 142L153 164L109 186L94 172L88 171L86 166L78 164L79 154L66 154L71 137L67 123L60 144L57 126L53 136Z"/>
      <path id="hood" d="M35 330L54 263Q55 241 89 221L72 224L109 202L97 203Q106 171 179 138Q227 115 232 135L244 168Q267 179 254 203L236 217Q264 235 279 330Z"/>
      <clipPath id="frame"><rect width="920" height="330" rx="18"/></clipPath>
    </defs>
    <g clip-path="url(#frame)">
      <rect width="920" height="330" fill="#090f1c"/>
      <g transform="scale(1 1.32)">
      <rect width="920" height="216" fill="url(#sky)"/>
      <g class="stars" fill="white">{stars}</g>
      <path class="meteor" d="M610 57l52 -26 -48 27z" fill="#defaff"/>
      <ellipse cx="757" cy="126" rx="85" ry="64" fill="url(#sun)"/>
      <path d="M410 176L556 108l51 27 59 -26 79 48 97 -53 78 39V216H410Z" fill="#574578"/>
      <path d="M420 152L594 178l119 -45 76 39 131 -39V216H420Z" fill="#302d59"/>
      <rect width="920" height="216" fill="url(#shade)"/>
      {''.join(towers)}
      </g>
      <g class="print">
        <g fill="#101834"><use href="#hair"/><use href="#hood"/></g>
        <g mask="url(#ascii)" fill="url(#ink)">
          <use href="#hair"/><use href="#hood"/>
          <g fill="#080d1d" opacity=".78">
            <path d="M64 102Q87 39 154 48L132 64L173 54L154 74L191 62L177 91L195 86L171 101L175 123L123 166L145 117L120 146L122 99L98 136L96 98L75 129L81 88Z"/>
            <path d="M66 327L82 267L132 222L95 237L166 191L122 198L198 155L222 144L224 168L178 180L237 179L205 190L246 195L211 218L255 329Z"/>
          </g>
          <path fill="#0a1124" d="M74 132L97 122L86 137L103 132L83 143Z"/>
        </g>
        <path d="M65 153L79 154L78 164L86 166L88 171L94 172L109 186M97 203Q106 171 179 138Q227 115 232 135M53 265Q55 241 89 221" stroke="#baf4ff" stroke-width="1" fill="none"/>
        <path d="M134 258l-18 13 18 13m32-26 18 13-18 13m-10-37-13 47" fill="none" stroke="#c2faff" stroke-width="4" stroke-linejoin="round"/>
      </g>
      <g font-family="{MONO}" font-size="12" letter-spacing="1.2">
        <circle class="cursor" cx="288" cy="52" r="4" fill="#7affca"/>
        <text x="302" y="56" fill="#acf5e6">FULL-STACK · OPEN SOURCE</text>
        <g font-family="{SERIF}" font-size="100" letter-spacing="-2">
          <text x="279" y="152" fill="white">Shivansh</text>
          <text x="282" y="240" font-style="italic" fill="url(#ink)">Goel</text>
        </g>
        <text x="285" y="307" fill="#b3c8de">@ShivanshhhG · BENGALURU</text>
        <text x="901" y="307" text-anchor="end" fill="#b8cfec" font-size="11">52 WEEKS · ONE TOWER PER WEEK</text>
      </g>
    </g></svg>"""
    (ASSETS / "hero.svg").write_text(svg, encoding="utf-8")


def write_pulse(data: dict) -> None:
    font_css = embedded_fonts_css()
    weeks = data["user"]["contributionsCollection"]["contributionCalendar"]["weeks"][-52:]
    monthly: dict[str, int] = {}
    for w in weeks:
        for d in w["contributionDays"]:
            ym = d["date"][:7]
            monthly[ym] = monthly.get(ym, 0) + d["contributionCount"]
    items = sorted(monthly.items())[-12:]
    max_v = max((v for _, v in items), default=1) or 1

    x0, y0, cw, ch = 36, 72, 408, 124
    step = cw / max(len(items) - 1, 1)
    pts = [(x0 + i * step, y0 + ch - (v / max_v) * (ch - 14)) for i, (_, v) in enumerate(items)]

    path_d = f"M {pts[0][0]:.1f},{pts[0][1]:.1f}"
    for i in range(1, len(pts)):
        mx = (pts[i - 1][0] + pts[i][0]) / 2
        path_d += f" C {mx:.1f},{pts[i - 1][1]:.1f} {mx:.1f},{pts[i][1]:.1f} {pts[i][0]:.1f},{pts[i][1]:.1f}"
    area_d = f"{path_d} L {pts[-1][0]:.1f},{y0 + ch} L {pts[0][0]:.1f},{y0 + ch} Z"

    peak_i = max(range(len(items)), key=lambda i: items[i][1])
    px, py = pts[peak_i]
    peak_m = datetime.strptime(items[peak_i][0], "%Y-%m").strftime("%b")
    peak_v = items[peak_i][1]

    extras = []
    for frac in (0.25, 0.5, 0.75, 1.0):
        gy = y0 + ch - frac * (ch - 14)
        extras.append(f'<line x1="{x0}" y1="{gy:.1f}" x2="{x0 + cw}" y2="{gy:.1f}" stroke="{BORDER}" stroke-width="0.8" stroke-dasharray="2 4"/>')
    for i, ((ym, v), (cx, cy)) in enumerate(zip(items, pts)):
        lbl = datetime.strptime(ym, "%Y-%m").strftime("%b")
        if i % 2 == 0 or i == len(items) - 1:
            extras.append(f'<text x="{cx:.1f}" y="{y0 + ch + 18}" text-anchor="middle" font-family="{MONO}" font-size="8.8" fill="{DIM}">{lbl}</text>')
        extras.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="3" fill="{BG}" stroke="{CYAN}" stroke-width="1.6"><title>{ym}: {v}</title></circle>')

    avg = round(sum(v for _, v in items) / max(len(items), 1))
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 472 240" width="472" height="240" role="img" aria-label="12-month contribution velocity chart">
  <defs>
    <linearGradient id="pulseFill" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{CYAN}" stop-opacity="0.34"/>
      <stop offset="100%" stop-color="{CYAN}" stop-opacity="0.01"/>
    </linearGradient>
    <style>{font_css}</style>
  </defs>
  <rect x="0.75" y="0.75" width="470.5" height="238.5" rx="16" fill="{BG}" stroke="{BORDER}" stroke-width="1.5"/>
  <text x="24" y="28" font-family="{MONO}" font-size="10" fill="{CYAN}" letter-spacing="0.9">VELOCITY // MONTHLY PULSE</text>
  <text x="448" y="28" text-anchor="end" font-family="{MONO}" font-size="10" fill="{DIM}">avg {avg}/mo</text>
  <text x="24" y="55" font-family="{SERIF}" font-size="25" font-style="italic" fill="{TEXT}">Peak: {peak_m} ({peak_v} contributions)</text>

  {''.join(extras)}
  <path d="{area_d}" fill="url(#pulseFill)"/>
  <path d="{path_d}" fill="none" stroke="{CYAN}" stroke-width="2.4" stroke-linecap="round"/>

  <circle cx="{px:.1f}" cy="{py:.1f}" r="5.5" fill="{AMBER}" stroke="{BG}" stroke-width="2"/>
  <text x="{px:.1f}" y="{max(py - 10, 66):.1f}" text-anchor="middle" font-family="{MONO}" font-size="9.5" font-weight="700" fill="{AMBER}">{peak_v}</text>
</svg>
"""
    (ASSETS / "pulse.svg").write_text(svg, encoding="utf-8")


def write_languages(data: dict) -> None:
    font_css = embedded_fonts_css()
    totals: dict[str, int] = {}
    colors: dict[str, str] = {}
    for repo in data["user"]["repositories"]["nodes"]:
        for edge in repo["languages"]["edges"]:
            name = edge["node"]["name"]
            totals[name] = totals.get(name, 0) + edge["size"]
            colors[name] = edge["node"].get("color") or CYAN

    top = sorted(totals.items(), key=lambda x: x[1], reverse=True)[:6]
    grand = sum(v for _, v in top) or 1

    cx, cy, r = 104, 134, 62
    circ = 2 * math.pi * r
    offset = 0.0
    arcs = []
    legend = []
    for i, (name, sz) in enumerate(top):
        pct = sz / grand
        seg = max(pct * circ - 2.5, 1.5)
        col = colors[name]
        arcs.append(
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{col}" stroke-width="18" '
            f'stroke-dasharray="{seg:.2f} {circ:.2f}" stroke-dashoffset="{-offset:.2f}" '
            f'transform="rotate(-90 {cx} {cy})"/>'
        )
        offset += pct * circ
        ly = 74 + i * 25
        legend.append(
            f'<circle cx="206" cy="{ly}" r="4.5" fill="{col}"/>'
            f'<text x="218" y="{ly + 5}" font-family="{SERIF}" font-size="18.5" fill="{TEXT}">{html.escape(name)}</text>'
            f'<text x="412" y="{ly + 4}" text-anchor="end" font-family="{MONO}" font-size="10.5" fill="{MUTED}">{pct * 100:.1f}%</text>'
        )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 440 240" width="440" height="240" role="img" aria-label="Top programming languages donut chart">
  <defs><style>{font_css}</style></defs>
  <rect x="0.75" y="0.75" width="438.5" height="238.5" rx="16" fill="{BG}" stroke="{BORDER}" stroke-width="1.5"/>
  <text x="24" y="28" font-family="{MONO}" font-size="10" fill="{INDIGO}" letter-spacing="0.9">STACK // OWNED REPOS</text>
  <text x="416" y="28" text-anchor="end" font-family="{MONO}" font-size="10" fill="{DIM}">top {len(top)} langs</text>

  <circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#161b26" stroke-width="18"/>
  {''.join(arcs)}
  <text x="{cx}" y="{cy + 2}" text-anchor="middle" font-family="{SERIF}" font-size="38" fill="{TEXT}">{len(top)}</text>
  <text x="{cx}" y="{cy + 18}" text-anchor="middle" font-family="{MONO}" font-size="8.8" fill="{DIM}">languages</text>

  {''.join(legend)}
</svg>
"""
    (ASSETS / "languages.svg").write_text(svg, encoding="utf-8")


def write_telemetry(data: dict) -> None:
    font_css = embedded_fonts_css()
    user = data["user"]
    cal = user["contributionsCollection"]["contributionCalendar"]
    weeks = cal["weeks"][-52:]
    all_days = [d for w in weeks for d in w["contributionDays"]]
    total_year = cal["totalContributions"]
    cur_streak, long_streak = compute_streaks(all_days)
    merged_prs = user["mergedPRs"]["totalCount"]
    now_str = datetime.now(timezone.utc).strftime("%b %d, %Y")

    cells = []
    start_x = 34
    start_y = 118
    size = 12
    gap = 4.2
    for wi, week in enumerate(weeks):
        for di, day in enumerate(week["contributionDays"]):
            x = start_x + wi * (size + gap)
            y = start_y + di * (size + gap)
            cnt = day["contributionCount"]
            dt = day["date"]
            fill = heat_color(cnt)
            cells.append(
                f'<rect x="{x:.1f}" y="{y:.1f}" width="{size}" height="{size}" rx="2.5" fill="{fill}">'
                f"<title>{dt}: {cnt} contributions</title></rect>"
            )

    month_labels = []
    seen_months = set()
    for wi, week in enumerate(weeks):
        if not week["contributionDays"]:
            continue
        dt_str = week["contributionDays"][0]["date"]
        m_key = dt_str[:7]
        if m_key not in seen_months:
            seen_months.add(m_key)
            if wi < 50:
                if wi == 1 and month_labels:
                    month_labels.clear()  # Omit a one-week partial month.
                m_label = datetime.strptime(dt_str, "%Y-%m-%d").strftime("%b")
                x = start_x + wi * (size + gap)
                month_labels.append(
                    f'<text x="{x:.1f}" y="{start_y - 8}" font-family="{MONO}" font-size="9.5" fill="{DIM}">{m_label}</text>'
                )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 270" width="920" height="270" role="img" aria-label="GitHub contribution telemetry and 52-week heatmap">
  <defs><style>{font_css}</style></defs>
  <rect x="0.75" y="0.75" width="918.5" height="268.5" rx="16" fill="{BG}" stroke="{BORDER}" stroke-width="1.5"/>

  <text x="34" y="34" font-family="{MONO}" font-size="10.5" fill="{CYAN}" letter-spacing="1">TELEMETRY // LAST 12 MONTHS</text>
  <text x="886" y="34" text-anchor="end" font-family="{MONO}" font-size="10" fill="{DIM}">refreshed {now_str}</text>

  <g transform="translate(34, 48)">
    <text x="0" y="36" font-family="{SERIF}" font-size="46" fill="{TEXT}">{total_year}</text>
    <text x="0" y="52" font-family="{MONO}" font-size="9.5" fill="{DIM}">contributions</text>

    <text x="230" y="36" font-family="{SERIF}" font-size="46" fill="{EMERALD}">{merged_prs}</text>
    <text x="230" y="52" font-family="{MONO}" font-size="9.5" fill="{DIM}">total merged PRs</text>

    <text x="460" y="36" font-family="{SERIF}" font-size="46" fill="{AMBER}">{cur_streak} <tspan font-size="24" font-style="italic" fill="{DIM}">days</tspan></text>
    <text x="460" y="52" font-family="{MONO}" font-size="9.5" fill="{DIM}">current streak</text>

    <text x="690" y="36" font-family="{SERIF}" font-size="46" fill="{INDIGO}">{long_streak} <tspan font-size="24" font-style="italic" fill="{DIM}">days</tspan></text>
    <text x="690" y="52" font-family="{MONO}" font-size="9.5" fill="{DIM}">longest streak</text>
  </g>

  {''.join(month_labels)}
  {''.join(cells)}

  <g transform="translate(766, 242)">
    <text x="0" y="10" font-family="{MONO}" font-size="9.5" fill="{DIM}">less</text>
    <rect x="30" y="1" width="11" height="11" rx="2" fill="{heat_color(0)}"/>
    <rect x="44" y="1" width="11" height="11" rx="2" fill="{heat_color(1)}"/>
    <rect x="58" y="1" width="11" height="11" rx="2" fill="{heat_color(4)}"/>
    <rect x="72" y="1" width="11" height="11" rx="2" fill="{heat_color(8)}"/>
    <rect x="86" y="1" width="11" height="11" rx="2" fill="{heat_color(15)}"/>
    <text x="102" y="10" font-family="{MONO}" font-size="9.5" fill="{DIM}">more</text>
  </g>
</svg>
"""
    (ASSETS / "telemetry.svg").write_text(svg, encoding="utf-8")


def main() -> None:
    data = fetch_github_data()
    merged_total = data["user"]["mergedPRs"]["totalCount"]
    write_hero(data)
    write_pulse(data)
    write_languages(data)
    write_telemetry(data)
    print(f"Generated profile SVGs successfully (merged_total={merged_total}).")


if __name__ == "__main__":
    main()
