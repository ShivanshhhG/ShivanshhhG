#!/usr/bin/env python3
"""Draw the profile artwork, in a night and a dawn version, from live GitHub data.

    GITHUB_TOKEN=$(gh auth token) python3 .github/scripts/generate_profile.py
"""

import base64
import json
import math
import os
import random
import urllib.request
from datetime import date
from pathlib import Path

USER = os.environ.get("GITHUB_USER", "ShivanshhhG")
ASSETS = Path(__file__).resolve().parents[2] / "assets"
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
SERIF = "'Instrument Serif',Georgia,serif"
FONT = base64.b64encode((ASSETS / "fonts/InstrumentSerif-normal.woff2").read_bytes()).decode()

THEMES = {
    "dark": dict(sky=["#11152f", "#3a3363", "#a7688a", "#f3ae8f"], hills=["#7d5a86", "#594777", "#3a3360", "#232445", "#12152c"],
                 orb="#ffe9cf", mist="#f3ae8f", name="#ffffff", sub="#f1e6f0", stars=1,
                 card="#151a28", line="#2a3145", ink="#eef0f8", soft="#9aa3bd", a="#a78bda", b="#f0a48f"),
    "light": dict(sky=["#a9c4ea", "#d3d3f0", "#f7d5dc", "#ffe7cd"], hills=["#d3b9d6", "#b3a0cb", "#8f86b8", "#6a6a9e", "#474c7c"],
                  orb="#fffaf0", mist="#fff0e2", name="#2b2f55", sub="#3f4470", stars=0,
                  card="#ffffff", line="#dfe2ee", ink="#2b2f55", soft="#666c8c", a="#8d79cf", b="#ee9a86"),
}

QUERY = """query($login:String!,$prs:String!){user(login:$login){contributionsCollection{contributionCalendar{
 totalContributions weeks{contributionDays{date contributionCount}}}}} search(query:$prs,type:ISSUE){issueCount}}"""


def fetch():
    body = {"query": QUERY, "variables": {"login": USER, "prs": f"author:{USER} is:pr is:merged"}}
    req = urllib.request.Request("https://api.github.com/graphql", json.dumps(body).encode(), {
        "Authorization": f"bearer {os.environ['GITHUB_TOKEN']}", "User-Agent": "profile-generator"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if "errors" in data:
        raise SystemExit(f"GitHub API error: {data['errors']}")
    return data["data"]


def svg(w, h, title, body, css="", font=True):
    face = f"@font-face{{font-family:'Instrument Serif';src:url(data:font/woff2;base64,{FONT})format('woff2')}}" if font else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img"><title>{title}</title>'
            f"<style>{face}@media(prefers-reduced-motion:no-preference){{{css}}}</style>{body}</svg>\n")


def gradient(name, colors, across=False):
    stops = "".join(f'<stop offset="{i / (len(colors) - 1):.2f}" stop-color="{c}"/>' for i, c in enumerate(colors))
    return f'<linearGradient id="{name}" {"x2=\"1\" y2=\"1\"" if across else "x2=\"0\" y2=\"1\""}>{stops}</linearGradient>'


def ridge(w, h, base, height, seed, rough=1.0):
    """A mountain skyline: a few broad waves plus smaller crags."""
    rng = random.Random(seed)
    waves = [(rng.uniform(.6, 1) / k ** 1.25, k, rng.uniform(0, math.tau)) for k in (1.3, 2.4, 4.1, 7.7, 13, 23)]
    def y(x):
        t = x / w * math.tau
        return base - height * sum(a * (math.sin(k * t + p) if k < 7 else rough * abs(math.sin(k * t / 2 + p)) - .5) for a, k, p in waves)
    pts = " ".join(f"{x} {y(x):.1f}" for x in range(0, w + 7, 6))
    return f"M0 {h}L{pts}L{w} {h}Z", y


def pine(x, y, s):
    tiers = "".join(f"L{x + side * s * r:.1f} {y - s * up:.1f}" for side, r, up in
                    [(1, .1, 3.2), (1, .32, 2.3), (1, .17, 2.3), (1, .46, 1.3), (1, .24, 1.3), (1, .6, .2), (1, .08, .2), (1, .08, -.6),
                     (-1, .08, -.6), (-1, .08, .2), (-1, .6, .2), (-1, .24, 1.3), (-1, .46, 1.3), (-1, .17, 2.3), (-1, .32, 2.3), (-1, .1, 3.2)])
    return f"M{x} {y - s * 3.7:.1f}{tiers}Z"


def banner(t):
    w, h, rng, hills = 1200, 420, random.Random(11), ""
    for i, (base, height, rough) in enumerate([(262, 30, 1), (296, 27, .9), (330, 22, .7), (366, 17, .5), (398, 11, .3)]):
        d, y = ridge(w, h, base, height, 20 + i, rough)
        trees = ""
        if i > 2:
            for _ in range(46 if i == 3 else 60):
                x = rng.choice([rng.uniform(0, 400), rng.uniform(800, 1200), rng.uniform(0, 1200)])
                trees += pine(round(x, 1), y(x) + 3, rng.uniform(4, 8) if i == 3 else rng.uniform(8, 17))
        hills += f'<path d="{d}{trees}" fill="{t["hills"][i]}"/>'
        if i < 4:
            hills += f'<rect y="{base - 20}" width="{w}" height="90" fill="url(#mist)"/>'
    spots = [(rng.randrange(w), rng.randrange(8, 190)) for _ in range(120)]
    spots = [(x, y) for x, y in spots if not (360 < x < 840 and y > 28)]  # keep the name clear
    stars = "".join(f'<circle class="s{i % 3}" cx="{x}" cy="{y}" r="{rng.choice([.8, 1.1, 1.6])}"/>' for i, (x, y) in enumerate(spots)) if t["stars"] else ""
    birds = "".join(f'<path d="M{x} {y}q{6 * s} {-6 * s} {11 * s} 0q{5 * s} {-6 * s} {11 * s} 0"/>' for x, y, s in ((905, 120, 1), (945, 104, .8), (962, 128, .7)))
    body = (f'<defs>{gradient("sky", t["sky"])}<linearGradient id="mist" x2="0" y2="1"><stop stop-color="{t["mist"]}" stop-opacity="0"/><stop offset=".6" stop-color="{t["mist"]}" stop-opacity=".2"/><stop offset="1" stop-color="{t["mist"]}" stop-opacity="0"/></linearGradient>'
            f'<radialGradient id="halo"><stop stop-color="{t["orb"]}" stop-opacity=".6"/><stop offset="1" stop-color="{t["orb"]}" stop-opacity="0"/></radialGradient>'
            f'<clipPath id="r"><rect width="{w}" height="{h}" rx="20"/></clipPath></defs><g clip-path="url(#r)"><rect width="{w}" height="{h * .8}" fill="url(#sky)"/>'
            f'<g fill="#fff">{stars}</g><circle cx="600" cy="232" r="190" fill="url(#halo)"/><circle cx="600" cy="232" r="56" fill="{t["orb"]}"/>'
            f'<g class="birds" fill="none" stroke="{t["hills"][3]}" stroke-width="2" stroke-linecap="round">{birds}</g>{hills}'
            f'<g text-anchor="middle"><text x="600" y="118" font-family="{SERIF}" font-size="104" letter-spacing="-1.5" fill="{t["name"]}">Shivansh Goel</text>'
            f'<text x="600" y="160" font-family="{SANS}" font-size="23" fill="{t["sub"]}">Full-stack developer and open-source contributor</text></g></g>')
    return svg(w, h, "Shivansh Goel", body, ".s1{animation:t 4s infinite alternate}.s2{animation:t 6s 1s infinite alternate}@keyframes t{to{opacity:.25}}"
               ".birds{animation:fly 14s ease-in-out infinite alternate}@keyframes fly{to{transform:translate(-46px,-14px)}}")


ART = {
    "motion-via": ("Motion Via", "3D particles you move with your hands", ["#5b4b9a", "#a56fa8", "#f0a48f"],
                   "".join(f'<ellipse cx="300" cy="80" rx="112" ry="36" transform="rotate({a} 300 80)" fill="none" stroke="#fff" stroke-opacity=".55" stroke-width="1.5"/>' for a in range(0, 180, 30))
                   + '<circle cx="300" cy="80" r="11" fill="#fff"/>'),
    "mini-boto": ("Mini Boto", "A side-scrolling browser action game", ["#27406f", "#5a6fb0", "#e79bb0"],
                  '<circle cx="410" cy="62" r="28" fill="#ffe9cf"/><g fill="#1c2b52" opacity=".55">' + "".join(f'<rect x="{i * 42}" y="{160 - q}" width="36" height="{q}"/>' for i, q in enumerate((60, 92, 48, 110, 74, 54, 98, 66, 84, 50, 102, 70, 88, 58, 76)))
                  + '</g><path d="M0 150H600V170H0Z" fill="#1c2b52"/><g fill="#fff"><rect x="282" y="104" width="30" height="28" rx="6"/><rect x="285" y="135" width="9" height="15" rx="3"/><rect x="300" y="135" width="9" height="15" rx="3"/></g><path d="M291 116h5m7 0h5" stroke="#1c2b52" stroke-width="5"/>'),
    "taskflow": ("Taskflow", "A clean, simple to-do list", ["#2f6f7e", "#6fa9a4", "#f3d3a5"],
                 "".join(f'<g opacity="{o}"><rect x="180" y="{y}" width="240" height="32" rx="10" fill="#fff"/><circle cx="200" cy="{y + 16}" r="8" fill="{"#2f6f7e" if o > .8 else "none"}" stroke="#2f6f7e" stroke-width="2"/><path d="M220 {y + 16}h{q}" stroke="#2f6f7e" stroke-width="5" stroke-linecap="round" opacity=".55"/></g>' for y, q, o in ((22, 150, .95), (64, 110, .85), (106, 134, .6)))),
    "qr": ("QR Generator", "Turn any text or link into a QR code", ["#8a4f7d", "#d07f8c", "#f8c79c"],
           '<rect x="236" y="16" width="128" height="128" rx="18" fill="#fff" opacity=".95"/><g fill="none" stroke="#8a4f7d" stroke-width="7"><rect x="256" y="36" width="27" height="27" rx="6"/><rect x="317" y="36" width="27" height="27" rx="6"/><rect x="256" y="97" width="27" height="27" rx="6"/></g><g fill="#8a4f7d">'
           + "".join(f'<rect x="{x}" y="{y}" width="8" height="8" rx="2"/>' for x, y in ((296, 34), (296, 56), (254, 76), (276, 76), (296, 78), (318, 76), (338, 78), (296, 98), (318, 98), (338, 98), (306, 118), (328, 118))) + "</g>"),
}


def card(t, name, note, colors, art):
    body = (f'<defs>{gradient("g", colors, True)}<clipPath id="r"><rect x="1" y="1" width="598" height="258" rx="18"/></clipPath></defs>'
            f'<g clip-path="url(#r)"><rect width="600" height="260" fill="{t["card"]}"/><rect width="600" height="160" fill="url(#g)"/><svg width="600" height="160">{art}</svg></g>'
            f'<rect x="1" y="1" width="598" height="258" rx="18" fill="none" stroke="{t["line"]}" stroke-width="2"/>'
            f'<text x="28" y="207" font-family="{SERIF}" font-size="38" fill="{t["ink"]}">{name}</text>'
            f'<text x="28" y="238" font-family="{SANS}" font-size="21" fill="{t["soft"]}">{note}</text>')
    return svg(600, 260, name, body)


def activity(t, data):
    cal = data["user"]["contributionsCollection"]["contributionCalendar"]
    weeks = cal["weeks"][-52:]
    v = [math.sqrt(sum(d["contributionCount"] for d in w["contributionDays"])) for w in weeks]
    top, x0, step = max(v + [1]), 40, 1120 / (len(v) - 1)
    p = [(x0 + i * step, 270 - 130 * n / top) for i, n in enumerate(v)]
    curve = f"M{p[0][0]:.1f} {p[0][1]:.1f}" + "".join(
        f"C{(a[0] + b[0]) / 2:.1f} {a[1]:.1f} {(a[0] + b[0]) / 2:.1f} {b[1]:.1f} {b[0]:.1f} {b[1]:.1f}" for a, b in zip(p, p[1:]))
    months, seen = "", None
    for i, w in enumerate(weeks):
        d = date.fromisoformat(w["contributionDays"][0]["date"])
        if d.month != seen and i < len(weeks) - 1:
            if seen is not None:
                months += f'<text x="{p[i][0]:.0f}" y="302">{d:%b}</text>'
            seen = d.month
    stat = lambda x, n, label: (f'<text x="{x}" y="76" font-family="{SERIF}" font-size="58" fill="{t["ink"]}">{n}</text>'
                                f'<text x="{x}" y="106" font-family="{SANS}" font-size="20" fill="{t["soft"]}">{label}</text>')
    body = (f'<defs><linearGradient id="l"><stop stop-color="{t["a"]}"/><stop offset="1" stop-color="{t["b"]}"/></linearGradient><linearGradient id="f" x2="0" y2="1"><stop stop-color="{t["b"]}" stop-opacity=".38"/><stop offset="1" stop-color="{t["a"]}" stop-opacity="0"/></linearGradient></defs>'
            f'<rect x="1" y="1" width="1198" height="322" rx="20" fill="{t["card"]}" stroke="{t["line"]}" stroke-width="2"/>'
            + stat(40, cal["totalContributions"], "contributions in the past year") + stat(420, data["search"]["issueCount"], "pull requests merged")
            + f'<path d="{curve}V272H{x0}Z" fill="url(#f)"/><path d="{curve}" fill="none" stroke="url(#l)" stroke-width="4" stroke-linecap="round"/>'
            f'<g font-family="{SANS}" font-size="17" fill="{t["soft"]}" text-anchor="middle">{months}</g>')
    return svg(1200, 324, "Contributions per week over the past year", body)


def main():
    data = fetch()
    for theme, t in THEMES.items():
        files = {"banner": banner(t), "activity": activity(t, data), **{k: card(t, *v) for k, v in ART.items()}}
        for name, art in files.items():
            (ASSETS / f"{name}-{theme}.svg").write_text(art, encoding="utf-8")
    print(f"Drew {len(files) * 2} files")


if __name__ == "__main__":
    main()
