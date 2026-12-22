#!/usr/bin/env python3
"""Generate bespoke, data-driven SVGs for ShivanshhhG's GitHub profile README."""

import base64
import html
import json
import os
import urllib.request
from datetime import datetime, timedelta, timezone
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

SANS = "'Space Grotesk', sans-serif"
MONO = "'JetBrains Mono', monospace"


def embedded_fonts_css() -> str:
    sg_path = ASSETS / "fonts" / "SpaceGrotesk-700.woff2"
    jb_path = ASSETS / "fonts" / "JetBrainsMono-700.woff2"
    if not (sg_path.exists() and jb_path.exists()):
        return ""
    sg_b64 = base64.b64encode(sg_path.read_bytes()).decode("ascii")
    jb_b64 = base64.b64encode(jb_path.read_bytes()).decode("ascii")
    return (
        f"@font-face {{ font-family: 'Space Grotesk'; font-weight: 300 800; font-style: normal; "
        f"src: url('data:font/woff2;base64,{sg_b64}') format('woff2'); }}\n"
        f"@font-face {{ font-family: 'JetBrains Mono'; font-weight: 400 800; font-style: normal; "
        f"src: url('data:font/woff2;base64,{jb_b64}') format('woff2'); }}"
    )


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
        search_fields.append(
            f'o_{idx}: search(query: "type:pr author:{USERNAME} repo:{repo} is:open", type: ISSUE, first: 1) {{ issueCount }}'
        )

    year = datetime.now(timezone.utc).year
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
                color
              }}
            }}
          }}
        }}
        yearCommits: contributionsCollection(from: "{year}-01-01T00:00:00Z", to: "{year}-12-31T23:59:59Z") {{
          totalCommitContributions
        }}
        pullRequests(first: 1) {{ totalCount }}
        mergedPRs: pullRequests(states: MERGED, first: 1) {{ totalCount }}
        openPRs: pullRequests(states: OPEN, first: 1) {{ totalCount }}
        recentPRs: pullRequests(last: 12, orderBy: {{field: CREATED_AT, direction: ASC}}) {{
          nodes {{
            number
            title
            state
            createdAt
            mergedAt
            repository {{ nameWithOwner }}
          }}
        }}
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
    # Allow today to have 0 contributions without breaking an active streak ending yesterday.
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


def write_hero() -> None:
    font_css = embedded_fonts_css()
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 260" width="920" height="260" role="img" aria-label="Shivansh Goel — Cloud-Native and Data Infra">
  <defs>
    <pattern id="dots" width="24" height="24" patternUnits="userSpaceOnUse">
      <circle cx="1" cy="1" r="1" fill="#334155" fill-opacity="0.45"/>
    </pattern>
    <radialGradient id="hubGlow" cx="76%" cy="50%" r="36%">
      <stop offset="0%" stop-color="{CYAN}" stop-opacity="0.18"/>
      <stop offset="55%" stop-color="{INDIGO}" stop-opacity="0.06"/>
      <stop offset="100%" stop-color="{BG}" stop-opacity="0"/>
    </radialGradient>
    <style>
      {font_css}
      .sans {{ font-family: {SANS}; }}
      .mono {{ font-family: {MONO}; }}
      .blink {{ animation: blink 2s ease-in-out infinite; }}
      @keyframes blink {{ 0%,100% {{ opacity: 1; }} 50% {{ opacity: 0.3; }} }}
      .dash {{ stroke-dasharray: 4 6; animation: flow 2.4s linear infinite; }}
      .dash2 {{ stroke-dasharray: 4 6; animation: flow 3.1s linear infinite reverse; }}
      @keyframes flow {{ to {{ stroke-dashoffset: -20; }} }}
      .ring {{ animation: pulseRing 3.6s ease-out infinite; transform-origin: 706px 130px; }}
      @keyframes pulseRing {{ 0% {{ r: 28; opacity: 0.55; }} 100% {{ r: 86; opacity: 0; }} }}
    </style>
  </defs>

  <rect x="0" y="0" width="920" height="260" rx="16" fill="{BG}"/>
  <rect x="0" y="0" width="920" height="260" rx="16" fill="url(#dots)"/>
  <rect x="0" y="0" width="920" height="260" rx="16" fill="url(#hubGlow)"/>
  <rect x="0.75" y="0.75" width="918.5" height="258.5" rx="15.25" fill="none" stroke="{BORDER}" stroke-width="1.5"/>

  <!-- Left Editorial Identity -->
  <g transform="translate(46, 42)">
    <rect x="0" y="0" width="212" height="24" rx="12" fill="{SURFACE}" stroke="{BORDER}"/>
    <circle cx="13" cy="12" r="3.6" fill="{EMERALD}" class="blink"/>
    <text x="24" y="16" class="mono" font-size="10.5" fill="#cbd5e1" letter-spacing="0.4">OPEN TO INTERNSHIPS · 2027</text>

    <text x="0" y="84" class="sans" font-size="48" font-weight="800" fill="{TEXT}" letter-spacing="-1.2">Shivansh Goel</text>
    <text x="0" y="114" class="sans" font-size="16.5" fill="{MUTED}">Cloud-native scheduling, lakehouse catalogs</text>
    <text x="0" y="137" class="sans" font-size="16.5" fill="{MUTED}">&amp; systems tooling in <tspan fill="{CYAN}" font-weight="600">Go</tspan>, <tspan fill="{AMBER}" font-weight="600">Python</tspan>, <tspan fill="{INDIGO}" font-weight="600">Java</tspan> &amp; <tspan fill="{EMERALD}" font-weight="600">C++</tspan>.</text>

    <text x="0" y="178" class="mono" font-size="11.5" fill="{DIM}">bengaluru, in  ·  b.tech cs @ nst (2025–2029)  ·  @ShivanshhhG</text>
  </g>

  <!-- Right Live OSS Cluster Topology -->
  <g>
    <!-- Animated edges -->
    <line x1="706" y1="130" x2="626" y2="54" stroke="#326ce5" stroke-width="1.4" stroke-opacity="0.7" class="dash"/>
    <line x1="706" y1="130" x2="796" y2="46" stroke="{INDIGO}" stroke-width="1.4" stroke-opacity="0.7" class="dash2"/>
    <line x1="706" y1="130" x2="848" y2="128" stroke="{CYAN}" stroke-width="1.4" stroke-opacity="0.7" class="dash"/>
    <line x1="706" y1="130" x2="798" y2="210" stroke="{ROSE}" stroke-width="1.4" stroke-opacity="0.7" class="dash2"/>
    <line x1="706" y1="130" x2="622" y2="206" stroke="#84cc16" stroke-width="1.4" stroke-opacity="0.65" class="dash"/>
    <line x1="706" y1="130" x2="574" y2="128" stroke="#60a5fa" stroke-width="1.4" stroke-opacity="0.65" class="dash2"/>

    <!-- Outer subtle orbit ring -->
    <circle cx="706" cy="130" r="92" fill="none" stroke="{BORDER}" stroke-dasharray="2 5"/>
    <circle cx="706" cy="130" r="28" fill="none" stroke="{CYAN}" stroke-width="1" class="ring"/>

    <!-- Central Hub -->
    <circle cx="706" cy="130" r="30" fill="{SURFACE}" stroke="{CYAN}" stroke-width="1.8"/>
    <text x="706" y="126" text-anchor="middle" class="mono" font-size="10.5" font-weight="700" fill="{TEXT}">OSS</text>
    <text x="706" y="140" text-anchor="middle" class="mono" font-size="9.5" fill="{CYAN}">main</text>

    <!-- Nodes -->
    <g transform="translate(572, 34)">
      <rect x="0" y="0" width="90" height="28" rx="7" fill="{SURFACE}" stroke="#326ce5" stroke-width="1.2"/>
      <circle cx="13" cy="14" r="3.5" fill="#326ce5"/>
      <text x="24" y="18" class="mono" font-size="11.5" fill="{TEXT}">Kueue</text>
    </g>
    <g transform="translate(754, 28)">
      <rect x="0" y="0" width="96" height="28" rx="7" fill="{SURFACE}" stroke="{INDIGO}" stroke-width="1.2"/>
      <circle cx="13" cy="14" r="3.5" fill="{INDIGO}"/>
      <text x="24" y="18" class="mono" font-size="11.5" fill="{TEXT}">Polaris</text>
    </g>
    <g transform="translate(804, 114)">
      <rect x="0" y="0" width="94" height="28" rx="7" fill="{SURFACE}" stroke="{CYAN}" stroke-width="1.2"/>
      <circle cx="13" cy="14" r="3.5" fill="{CYAN}"/>
      <text x="24" y="18" class="mono" font-size="11.5" fill="{TEXT}">Iceberg</text>
    </g>
    <g transform="translate(756, 198)">
      <rect x="0" y="0" width="88" height="28" rx="7" fill="{SURFACE}" stroke="{ROSE}" stroke-width="1.2"/>
      <circle cx="13" cy="14" r="3.5" fill="{ROSE}"/>
      <text x="24" y="18" class="mono" font-size="11.5" fill="{TEXT}">Arrow</text>
    </g>
    <g transform="translate(566, 194)">
      <rect x="0" y="0" width="102" height="28" rx="7" fill="{SURFACE}" stroke="#84cc16" stroke-width="1.2"/>
      <circle cx="13" cy="14" r="3.5" fill="#84cc16"/>
      <text x="24" y="18" class="mono" font-size="11.5" fill="{TEXT}">openSUSE</text>
    </g>
    <g transform="translate(506, 114)">
      <rect x="0" y="0" width="94" height="28" rx="7" fill="{SURFACE}" stroke="#60a5fa" stroke-width="1.2"/>
      <circle cx="13" cy="14" r="3.5" fill="#60a5fa"/>
      <text x="24" y="18" class="mono" font-size="11.5" fill="{TEXT}">kubectl</text>
    </g>
  </g>
</svg>
"""
    (ASSETS / "hero.svg").write_text(svg, encoding="utf-8")


def write_project_card(
    filename: str,
    accent: str,
    badge: str,
    repo: str,
    title: str,
    line1: str,
    line2: str,
    footer_left: str,
    footer_right: str,
) -> None:
    repo = html.escape(repo)
    badge = html.escape(badge)
    title = html.escape(title)
    line1 = html.escape(line1)
    line2 = html.escape(line2)
    footer_left = html.escape(footer_left)
    footer_right = html.escape(footer_right)
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 440 156" width="440" height="156" role="img" aria-label="{repo}: {title}">
  <rect x="0.75" y="0.75" width="438.5" height="154.5" rx="14" fill="{SURFACE}" stroke="{BORDER}" stroke-width="1.5"/>
  <rect x="0.75" y="0.75" width="4" height="154.5" rx="2" fill="{accent}"/>

  <g transform="translate(22, 22)">
    <text x="0" y="11" font-family="{MONO}" font-size="11" fill="{DIM}">{repo}</text>
    <rect x="292" y="-3" width="106" height="20" rx="10" fill="{BG}" stroke="{accent}" stroke-opacity="0.55"/>
    <text x="345" y="11" text-anchor="middle" font-family="{MONO}" font-size="9.5" font-weight="700" fill="{accent}">{badge}</text>

    <text x="0" y="42" font-family="{SANS}" font-size="18" font-weight="700" fill="{TEXT}">{title}</text>
    <text x="0" y="68" font-family="{SANS}" font-size="12.5" fill="{MUTED}">{line1}</text>
    <text x="0" y="88" font-family="{SANS}" font-size="12.5" fill="{MUTED}">{line2}</text>

    <line x1="0" y1="104" x2="396" y2="104" stroke="{BORDER}" stroke-width="1"/>
    <text x="0" y="122" font-family="{MONO}" font-size="10.5" fill="#cbd5e1">{footer_left}</text>
    <text x="396" y="122" text-anchor="end" font-family="{MONO}" font-size="10.5" fill="{accent}">{footer_right}</text>
  </g>
</svg>
"""
    (ASSETS / filename).write_text(svg, encoding="utf-8")


def write_telemetry(data: dict) -> None:
    user = data["user"]
    cal = user["contributionsCollection"]["contributionCalendar"]
    weeks = cal["weeks"][-52:]
    all_days = [d for w in weeks for d in w["contributionDays"]]
    total_year = cal["totalContributions"]
    cur_streak, long_streak = compute_streaks(all_days)
    total_prs = user["pullRequests"]["totalCount"]
    merged_prs = user["mergedPRs"]["totalCount"]
    open_prs = user["openPRs"]["totalCount"]
    now_str = datetime.now(timezone.utc).strftime("%b %d, %Y")

    # Build 52x7 heatmap cells
    cells = []
    start_x = 34
    start_y = 112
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

    # Month labels across top of heatmap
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
                m_label = datetime.strptime(dt_str, "%Y-%m-%d").strftime("%b")
                x = start_x + wi * (size + gap)
                month_labels.append(
                    f'<text x="{x:.1f}" y="{start_y - 8}" font-family="{MONO}" font-size="9.5" fill="{DIM}">{m_label}</text>'
                )

    font_css = embedded_fonts_css()
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 264" width="920" height="264" role="img" aria-label="GitHub contribution telemetry and 52-week heatmap">
  <defs><style>{font_css}</style></defs>
  <rect x="0.75" y="0.75" width="918.5" height="262.5" rx="16" fill="{BG}" stroke="{BORDER}" stroke-width="1.5"/>

  <!-- Header -->
  <text x="34" y="34" font-family="{MONO}" font-size="11" fill="{CYAN}" letter-spacing="1">TELEMETRY // LAST 12 MONTHS</text>
  <text x="886" y="34" text-anchor="end" font-family="{MONO}" font-size="10.5" fill="{DIM}">refreshed {now_str}</text>

  <!-- 5 KPI strip -->
  <g transform="translate(34, 52)">
    <text x="0" y="24" font-family="{SANS}" font-size="28" font-weight="800" fill="{TEXT}">{total_year}</text>
    <text x="0" y="40" font-family="{MONO}" font-size="10" fill="{DIM}">contributions</text>

    <text x="172" y="24" font-family="{SANS}" font-size="28" font-weight="800" fill="{EMERALD}">{merged_prs}</text>
    <text x="172" y="40" font-family="{MONO}" font-size="10" fill="{DIM}">merged PRs</text>

    <text x="344" y="24" font-family="{SANS}" font-size="28" font-weight="800" fill="{INDIGO}">{open_prs}</text>
    <text x="344" y="40" font-family="{MONO}" font-size="10" fill="{DIM}">open PRs</text>

    <text x="516" y="24" font-family="{SANS}" font-size="28" font-weight="800" fill="{CYAN}">{total_prs}</text>
    <text x="516" y="40" font-family="{MONO}" font-size="10" fill="{DIM}">public PRs</text>

    <text x="688" y="24" font-family="{SANS}" font-size="28" font-weight="800" fill="{AMBER}">{cur_streak}d <tspan font-size="14" font-weight="600" fill="{DIM}">/ {long_streak}d max</tspan></text>
    <text x="688" y="40" font-family="{MONO}" font-size="10" fill="{DIM}">current / longest streak</text>
  </g>

  <!-- Heatmap -->
  {''.join(month_labels)}
  {''.join(cells)}

  <!-- Legend -->
  <g transform="translate(766, 236)">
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


def write_ecosystem_bars(data: dict) -> None:
    rows = []
    for idx, (repo, label, color) in enumerate(TARGET_REPOS):
        m = data[f"m_{idx}"]["issueCount"]
        o = data[f"o_{idx}"]["issueCount"]
        if m + o > 0:
            rows.append((label, repo, color, m, o))
    rows.sort(key=lambda r: (r[3] + r[4], r[3]), reverse=True)

    max_total = max((r[3] + r[4] for r in rows), default=1)
    bar_x = 188
    bar_max_w = 576
    row_h = 30
    start_y = 66
    height = start_y + len(rows) * row_h + 44

    bars_svg = []
    for i, (label, repo, color, m, o) in enumerate(rows):
        y = start_y + i * row_h
        mw = (m / max_total) * bar_max_w if m else 0
        ow = (o / max_total) * bar_max_w if o else 0
        bars_svg.append(
            f'<text x="34" y="{y + 13}" font-family="{MONO}" font-size="11.5" font-weight="600" fill="{TEXT}">{label}</text>'
            f'<rect x="{bar_x}" y="{y + 3}" width="{bar_max_w}" height="12" rx="6" fill="#161b26"/>'
        )
        if mw > 0:
            bars_svg.append(
                f'<rect x="{bar_x}" y="{y + 3}" width="{max(mw, 6):.1f}" height="12" rx="6" fill="{EMERALD}"/>'
            )
        if ow > 0:
            ox = bar_x + (max(mw, 6) + 2 if mw > 0 else 0)
            bars_svg.append(
                f'<rect x="{ox:.1f}" y="{y + 3}" width="{max(ow, 6):.1f}" height="12" rx="6" fill="{color}" fill-opacity="0.85"/>'
            )
        bars_svg.append(
            f'<text x="782" y="{y + 13}" font-family="{MONO}" font-size="10.5" fill="{EMERALD}">{m} merged</text>'
            f'<text x="886" y="{y + 13}" text-anchor="end" font-family="{MONO}" font-size="10.5" fill="{MUTED}">{o} open</text>'
        )

    total_m = sum(r[3] for r in rows)
    total_o = sum(r[4] for r in rows)
    font_css = embedded_fonts_css()
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 {height}" width="920" height="{height}" role="img" aria-label="Target open source ecosystem PR breakdown">
  <defs><style>{font_css}</style></defs>
  <rect x="0.75" y="0.75" width="918.5" height="{height - 1.5}" rx="16" fill="{BG}" stroke="{BORDER}" stroke-width="1.5"/>

  <text x="34" y="34" font-family="{MONO}" font-size="11" fill="{INDIGO}" letter-spacing="1">ECOSYSTEM // PR FOOTPRINT BY REPO</text>
  <text x="886" y="34" text-anchor="end" font-family="{MONO}" font-size="10.5" fill="{DIM}">{total_m} merged · {total_o} open across {len(rows)} repos</text>

  {''.join(bars_svg)}

  <g transform="translate(34, {height - 26})">
    <rect x="0" y="0" width="10" height="10" rx="2" fill="{EMERALD}"/>
    <text x="16" y="9" font-family="{MONO}" font-size="10" fill="{DIM}">merged PRs</text>
    <rect x="104" y="0" width="10" height="10" rx="2" fill="{CYAN}"/>
    <text x="120" y="9" font-family="{MONO}" font-size="10" fill="{DIM}">open PRs (colored by repo)</text>
  </g>
</svg>
"""
    (ASSETS / "ecosystem.svg").write_text(svg, encoding="utf-8")


def write_pipeline() -> None:
    """Full-width animated git-graph / release-pipeline SVG replacing generic 2x2 cards."""
    entries = [
        {
            "y": 92,
            "lane_x": 84,
            "color": "#326ce5",
            "tag": "BACKPORT v0.21",
            "tag_color": "#60a5fa",
            "ref": "kubernetes-sigs/kueue#20670",
            "title": "Stop MultiKueue from deleting running remote workloads during v0.21 upgrade",
            "meta": "cherry-picked to release-0.21 via #21442  ·  +111 / -0",
            "status": "MERGED",
            "status_color": EMERALD,
            "merged": True,
        },
        {
            "y": 168,
            "lane_x": 84,
            "color": "#326ce5",
            "tag": "REFACTOR",
            "tag_color": "#60a5fa",
            "ref": "kubernetes-sigs/kueue#20546",
            "title": "Consolidate PodUsageReconciler unit tests with table-driven cmp.Diff coverage",
            "meta": "17 cases × 2 feature-gate states  ·  WG Batch / TAS",
            "status": "MERGED",
            "status_color": EMERALD,
            "merged": True,
        },
        {
            "y": 244,
            "lane_x": 116,
            "color": INDIGO,
            "tag": "PAGINATION",
            "tag_color": INDIGO,
            "ref": "apache/polaris#6276",
            "title": "Fix federated catalog pagination edge cases in CatalogHandlerUtils",
            "meta": "negative token & overflow handling  ·  Apache Polaris",
            "status": "MERGED",
            "status_color": EMERALD,
            "merged": True,
        },
        {
            "y": 320,
            "lane_x": 116,
            "color": INDIGO,
            "tag": "SPARK PLUGIN",
            "tag_color": INDIGO,
            "ref": "apache/polaris#6285",
            "title": "Implement Closeable on PolarisSparkCatalog and BasePolarisSparkCatalog",
            "meta": "clean resource shutdown on Spark catalog close",
            "status": "MERGED",
            "status_color": EMERALD,
            "merged": True,
        },
        {
            "y": 396,
            "lane_x": 148,
            "color": CYAN,
            "tag": "LAKEHOUSE & C++",
            "tag_color": CYAN,
            "ref": "apache/arrow#54574 · #54582 · #54684 · iceberg#17914",
            "title": "Columnar C++ Parquet/compute fixes & per-principal S3V4 signer cache isolation",
            "meta": "JDBC collation, REST commitTransaction & Spark 4.x readers",
            "status": "APPROVED",
            "status_color": AMBER,
            "merged": False,
        },
        {
            "y": 472,
            "lane_x": 180,
            "color": EMERALD,
            "tag": "CLI & TOOLING",
            "tag_color": EMERALD,
            "ref": "kubernetes/kubernetes#144574 · apache/airflow · openSUSE/osc",
            "title": "Return error instead of panicking on unsortable kubectl --sort-by fields",
            "meta": "merged Apache Airflow work  ·  active openSUSE/osc CLI fixes",
            "status": "LGTM",
            "status_color": CYAN,
            "merged": False,
        },
    ]

    nodes_svg = []
    # Main vertical trunk
    nodes_svg.append(
        f'<line x1="48" y1="62" x2="48" y2="504" stroke="{BORDER}" stroke-width="2.5"/>'
        f'<line x1="48" y1="62" x2="48" y2="504" stroke="{EMERALD}" stroke-width="1.5" stroke-opacity="0.5" class="trunk-flow"/>'
    )

    # Branch curves per entry
    for i, e in enumerate(entries):
        y = e["y"]
        lx = e["lane_x"]
        c = e["color"]
        sc = e["status_color"]
        # Branch fork from main spine and merge back (or stay dashed if open)
        if e["merged"]:
            path = (
                f'M 48,{y - 26} C 48,{y - 6} {lx},{y - 20} {lx},{y} '
                f'C {lx},{y + 20} 48,{y + 6} 48,{y + 26}'
            )
            nodes_svg.append(f'<path d="{path}" fill="none" stroke="{c}" stroke-width="2" stroke-opacity="0.85"/>')
            nodes_svg.append(f'<circle cx="48" cy="{y + 26}" r="4.5" fill="{EMERALD}" stroke="{BG}" stroke-width="1.5"/>')
        else:
            path = f'M 48,{y - 26} C 48,{y - 6} {lx},{y - 20} {lx},{y}'
            nodes_svg.append(f'<path d="{path}" fill="none" stroke="{c}" stroke-width="2" stroke-dasharray="4 4" stroke-opacity="0.85"/>')

        # Commit node on branch lane
        nodes_svg.append(f'<circle cx="{lx}" cy="{y}" r="6" fill="{BG}" stroke="{c}" stroke-width="2.2"/>')
        nodes_svg.append(f'<circle cx="{lx}" cy="{y}" r="2.2" fill="{c}"/>')

        # Connector tick to text column
        nodes_svg.append(f'<line x1="{lx + 8}" y1="{y}" x2="206" y2="{y}" stroke="{BORDER}" stroke-width="1" stroke-dasharray="2 3"/>')

        # Subtle row divider
        if i < len(entries) - 1:
            nodes_svg.append(f'<line x1="214" y1="{y + 38}" x2="886" y2="{y + 38}" stroke="{BORDER}" stroke-width="0.8" stroke-opacity="0.65"/>')

        # Entry text
        nodes_svg.append(
            f'<g transform="translate(216, {y - 20})">'
            f'<text x="0" y="10" font-family="{MONO}" font-size="10.5" fill="{DIM}">{html.escape(e["ref"])}</text>'
            f'<rect x="572" y="-3" width="98" height="18" rx="9" fill="{SURFACE}" stroke="{sc}" stroke-opacity="0.55"/>'
            f'<text x="621" y="9.5" text-anchor="middle" font-family="{MONO}" font-size="9" font-weight="700" fill="{sc}">{html.escape(e["status"])}</text>'
            f'<text x="0" y="29" font-family="{SANS}" font-size="14" font-weight="700" fill="{TEXT}">{html.escape(e["title"])}</text>'
            f'<text x="0" y="46" font-family="{MONO}" font-size="10.5" fill="{MUTED}">{html.escape(e["meta"])}</text>'
            f'</g>'
        )

    font_css = embedded_fonts_css()
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 536" width="920" height="536" role="img" aria-label="Upstream contribution pipeline git graph">
  <defs>
    <style>
      {font_css}
      .trunk-flow {{ stroke-dasharray: 6 10; animation: trunk 2.6s linear infinite; }}
      @keyframes trunk {{ to {{ stroke-dashoffset: -32; }} }}
      .live-dot {{ animation: live 2s ease-in-out infinite; }}
      @keyframes live {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0.35; }} }}
    </style>
  </defs>

  <rect x="0.75" y="0.75" width="918.5" height="534.5" rx="16" fill="{BG}" stroke="{BORDER}" stroke-width="1.5"/>

  <!-- Header bar -->
  <text x="34" y="34" font-family="{MONO}" font-size="11" fill="{EMERALD}" letter-spacing="1">SHIP LOG // GIT GRAPH</text>
  <text x="886" y="34" text-anchor="end" font-family="{MONO}" font-size="10.5" fill="{DIM}">merged to upstream main  ·  open tracks dashed</text>
  <line x1="34" y1="48" x2="886" y2="48" stroke="{BORDER}" stroke-width="1"/>

  <!-- Top main HEAD marker -->
  <circle cx="48" cy="62" r="5" fill="{EMERALD}" class="live-dot"/>
  <text x="62" y="66" font-family="{MONO}" font-size="10" fill="{EMERALD}">HEAD → main</text>

  {''.join(nodes_svg)}

  <!-- Footer lane legend -->
  <g transform="translate(216, 514)">
    <circle cx="4" cy="0" r="3.5" fill="#326ce5"/>
    <text x="14" y="3.5" font-family="{MONO}" font-size="9.5" fill="{DIM}">kueue</text>
    <circle cx="72" cy="0" r="3.5" fill="{INDIGO}"/>
    <text x="82" y="3.5" font-family="{MONO}" font-size="9.5" fill="{DIM}">polaris</text>
    <circle cx="148" cy="0" r="3.5" fill="{CYAN}"/>
    <text x="158" y="3.5" font-family="{MONO}" font-size="9.5" fill="{DIM}">iceberg / arrow</text>
    <circle cx="272" cy="0" r="3.5" fill="{EMERALD}"/>
    <text x="282" y="3.5" font-family="{MONO}" font-size="9.5" fill="{DIM}">kubectl / airflow / osc</text>
  </g>
</svg>
"""
    (ASSETS / "pipeline.svg").write_text(svg, encoding="utf-8")


def write_pulse(data: dict) -> None:
    """12-month contribution velocity smooth area chart with peak pin."""
    font_css = embedded_fonts_css()
    weeks = data["user"]["contributionsCollection"]["contributionCalendar"]["weeks"][-52:]
    monthly: dict[str, int] = {}
    for w in weeks:
        for d in w["contributionDays"]:
            ym = d["date"][:7]
            monthly[ym] = monthly.get(ym, 0) + d["contributionCount"]
    items = sorted(monthly.items())[-12:]
    max_v = max((v for _, v in items), default=1) or 1

    # Chart bounds
    x0, y0, cw, ch = 36, 68, 408, 128
    step = cw / max(len(items) - 1, 1)
    pts = [(x0 + i * step, y0 + ch - (v / max_v) * (ch - 14)) for i, (_, v) in enumerate(items)]

    # Smooth quadratic/cubic path
    path_d = f"M {pts[0][0]:.1f},{pts[0][1]:.1f}"
    for i in range(1, len(pts)):
        mx = (pts[i - 1][0] + pts[i][0]) / 2
        path_d += f" C {mx:.1f},{pts[i - 1][1]:.1f} {mx:.1f},{pts[i][1]:.1f} {pts[i][0]:.1f},{pts[i][1]:.1f}"
    area_d = f"{path_d} L {pts[-1][0]:.1f},{y0 + ch} L {pts[0][0]:.1f},{y0 + ch} Z"

    peak_i = max(range(len(items)), key=lambda i: items[i][1])
    px, py = pts[peak_i]
    peak_m = datetime.strptime(items[peak_i][0], "%Y-%m").strftime("%b")
    peak_v = items[peak_i][1]

    # Gridlines + month labels + data dots
    extras = []
    for frac in (0.25, 0.5, 0.75, 1.0):
        gy = y0 + ch - frac * (ch - 14)
        extras.append(f'<line x1="{x0}" y1="{gy:.1f}" x2="{x0 + cw}" y2="{gy:.1f}" stroke="{BORDER}" stroke-width="0.8" stroke-dasharray="2 4"/>')
    for i, ((ym, v), (cx, cy)) in enumerate(zip(items, pts)):
        lbl = datetime.strptime(ym, "%Y-%m").strftime("%b")[0]
        if i % 2 == 0 or i == len(items) - 1:
            lbl = datetime.strptime(ym, "%Y-%m").strftime("%b")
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
  <text x="24" y="30" font-family="{MONO}" font-size="10.5" fill="{CYAN}" letter-spacing="0.9">VELOCITY // MONTHLY PULSE</text>
  <text x="448" y="30" text-anchor="end" font-family="{MONO}" font-size="10" fill="{DIM}">avg {avg}/mo</text>
  <text x="24" y="52" font-family="{SANS}" font-size="15" font-weight="700" fill="{TEXT}">Peak: {peak_m} ({peak_v} contributions)</text>

  {''.join(extras)}
  <path d="{area_d}" fill="url(#pulseFill)"/>
  <path d="{path_d}" fill="none" stroke="{CYAN}" stroke-width="2.4" stroke-linecap="round"/>

  <circle cx="{px:.1f}" cy="{py:.1f}" r="5.5" fill="{AMBER}" stroke="{BG}" stroke-width="2"/>
  <text x="{px:.1f}" y="{max(py - 10, 62):.1f}" text-anchor="middle" font-family="{MONO}" font-size="9.5" font-weight="700" fill="{AMBER}">{peak_v}</text>
</svg>
"""
    (ASSETS / "pulse.svg").write_text(svg, encoding="utf-8")


def write_languages(data: dict) -> None:
    """Radial donut chart of top languages across owned non-fork repos."""
    import math

    font_css = embedded_fonts_css()
    totals: dict[str, int] = {}
    colors: dict[str, str] = {}
    for repo in data["user"]["repositories"]["nodes"]:
        for edge in repo["languages"]["edges"]:
            name = edge["node"]["name"]
            if name in ("HTML", "CSS", "SCSS"):
                pass
            totals[name] = totals.get(name, 0) + edge["size"]
            colors[name] = edge["node"].get("color") or CYAN

    top = sorted(totals.items(), key=lambda x: x[1], reverse=True)[:6]
    grand = sum(v for _, v in top) or 1

    # SVG donut arcs via stroke-dasharray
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
        ly = 74 + i * 24
        legend.append(
            f'<circle cx="206" cy="{ly}" r="4.5" fill="{col}"/>'
            f'<text x="218" y="{ly + 4}" font-family="{SANS}" font-size="12.5" font-weight="600" fill="{TEXT}">{html.escape(name)}</text>'
            f'<text x="412" y="{ly + 4}" text-anchor="end" font-family="{MONO}" font-size="11" fill="{MUTED}">{pct * 100:.1f}%</text>'
        )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 440 240" width="440" height="240" role="img" aria-label="Top programming languages donut chart">
  <defs><style>{font_css}</style></defs>
  <rect x="0.75" y="0.75" width="438.5" height="238.5" rx="16" fill="{BG}" stroke="{BORDER}" stroke-width="1.5"/>
  <text x="24" y="30" font-family="{MONO}" font-size="10.5" fill="{INDIGO}" letter-spacing="0.9">STACK // OWNED REPOS</text>
  <text x="416" y="30" text-anchor="end" font-family="{MONO}" font-size="10" fill="{DIM}">top {len(top)} langs</text>

  <circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#161b26" stroke-width="18"/>
  {''.join(arcs)}
  <text x="{cx}" y="{cy - 2}" text-anchor="middle" font-family="{SANS}" font-size="22" font-weight="800" fill="{TEXT}">{len(top)}</text>
  <text x="{cx}" y="{cy + 14}" text-anchor="middle" font-family="{MONO}" font-size="9" fill="{DIM}">languages</text>

  {''.join(legend)}
</svg>
"""
    (ASSETS / "languages.svg").write_text(svg, encoding="utf-8")


def write_feed(data: dict) -> None:
    """Live recent public PR stream pulled directly from GitHub GraphQL."""
    font_css = embedded_fonts_css()
    nodes = list(reversed(data["user"]["recentPRs"]["nodes"]))
    target_prefixes = ("kubernetes", "apache/", "openSUSE/")
    filtered = [n for n in nodes if n["repository"]["nameWithOwner"].startswith(target_prefixes)]
    items = (filtered if len(filtered) >= 5 else nodes)[:5]

    rows_svg = []
    for i, pr in enumerate(items):
        y = 66 + i * 38
        repo = pr["repository"]["nameWithOwner"]
        num = pr["number"]
        title = pr["title"]
        if len(title) > 64:
            title = title[:61].rstrip() + "..."
        state = pr["state"]
        dt = pr["createdAt"][:10]
        if state == "MERGED":
            sc, label = EMERALD, "MERGED"
        elif state == "OPEN":
            sc, label = INDIGO, "OPEN"
        else:
            sc, label = DIM, "CLOSED"
        if i > 0:
            rows_svg.append(f'<line x1="34" y1="{y - 12}" x2="886" y2="{y - 12}" stroke="{BORDER}" stroke-width="0.8"/>')
        rows_svg.append(
            f'<circle cx="42" cy="{y + 6}" r="4" fill="{sc}"/>'
            f'<text x="56" y="{y + 10}" font-family="{MONO}" font-size="11" fill="{CYAN}">{html.escape(repo)}#{num}</text>'
            f'<text x="308" y="{y + 10}" font-family="{SANS}" font-size="12.5" font-weight="500" fill="{TEXT}">{html.escape(title)}</text>'
            f'<text x="796" y="{y + 10}" text-anchor="end" font-family="{MONO}" font-size="10" fill="{DIM}">{dt}</text>'
            f'<rect x="812" y="{y - 3}" width="74" height="19" rx="9.5" fill="{SURFACE}" stroke="{sc}" stroke-opacity="0.55"/>'
            f'<text x="849" y="{y + 9.5}" text-anchor="middle" font-family="{MONO}" font-size="8.8" font-weight="700" fill="{sc}">{label}</text>'
        )

    height = 66 + len(items) * 38 + 18
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 {height}" width="920" height="{height}" role="img" aria-label="Live recent upstream pull request feed">
  <defs><style>{font_css}</style></defs>
  <rect x="0.75" y="0.75" width="918.5" height="{height - 1.5}" rx="16" fill="{BG}" stroke="{BORDER}" stroke-width="1.5"/>
  <text x="34" y="34" font-family="{MONO}" font-size="11" fill="{AMBER}" letter-spacing="1">LIVE STREAM // RECENT PULL REQUESTS</text>
  <text x="886" y="34" text-anchor="end" font-family="{MONO}" font-size="10" fill="{DIM}">synced nightly from GitHub GraphQL</text>
  <line x1="34" y1="48" x2="886" y2="48" stroke="{BORDER}" stroke-width="1"/>
  {''.join(rows_svg)}
</svg>
"""
    (ASSETS / "feed.svg").write_text(svg, encoding="utf-8")


def main() -> None:
    data = fetch_github_data()
    write_hero()
    write_pipeline()
    write_pulse(data)
    write_languages(data)
    write_feed(data)
    write_telemetry(data)
    write_ecosystem_bars(data)
    print("Generated all profile SVGs successfully.")


if __name__ == "__main__":
    main()
