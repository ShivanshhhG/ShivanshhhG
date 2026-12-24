#!/usr/bin/env python3
"""Draw the profile artwork, in a night and a dawn version, from live GitHub data.

    GITHUB_TOKEN=$(gh auth token) python3 .github/scripts/generate_profile.py
"""

import base64
import json
import math
import os
import random
import struct
import urllib.request
import zlib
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
 totalContributions weeks{contributionDays{date contributionCount}}}}} search(query:$prs,type:ISSUE,first:100){issueCount
 nodes{... on PullRequest{repository{name nameWithOwner stargazerCount}}}}}"""


def fetch():
    body = {"query": QUERY, "variables": {"login": USER, "prs": f"author:{USER} is:pr is:merged is:public"}}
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


def grain_png(size=120, seed=5):
    """A small tile of film grain: light and dark specks, mostly transparent."""
    rng, rows = random.Random(seed), b""
    for _ in range(size):
        rows += b"\0" + b"".join(bytes((rng.choice((0, 255)), rng.choice((0, 0, 0, 12, 20, 28)))) for _ in range(size))
    chunk = lambda k, d: struct.pack(">I", len(d)) + k + d + struct.pack(">I", zlib.crc32(k + d))
    return base64.b64encode(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 4, 0, 0, 0))
                            + chunk(b"IDAT", zlib.compress(rows, 9)) + chunk(b"IEND", b"")).decode()


GRAIN = (f'<pattern id="grain" width="120" height="120" patternUnits="userSpaceOnUse">'
         f'<image width="120" height="120" href="data:image/png;base64,{grain_png()}"/></pattern>')


def ridge(w, h, base, height, seed, rough=1.0):
    """A mountain skyline: a few broad waves plus smaller crags."""
    rng = random.Random(seed)
    waves = [(rng.uniform(.6, 1) / k ** 1.25, k, rng.uniform(0, math.tau)) for k in (1.3, 2.4, 4.1, 7.7, 13, 23)]
    def y(x):
        t = x / w * math.tau
        return base - height * sum(a * (math.sin(k * t + p) if k < 7 else rough * abs(math.sin(k * t / 2 + p)) - .5) for a, k, p in waves)
    pts = " ".join(f"{x} {y(x):.1f}" for x in range(0, w + 7, 6))
    return f"M0 {h}L{pts}L{w} {h}Z", y


def contours(y, w, base, count, gap, seed):
    """Woodblock-style lines that echo the ridge and relax as they descend."""
    rng, d = random.Random(seed), ""
    for k in range(1, count + 1):
        x = rng.randrange(-60, 20)
        while x < w:
            run = rng.randrange(70, 260)
            pts = [f"{u} {base + (y(u) - base) * (1 - k / (count + 3)) + k * gap + 1.6 * math.sin(u / 37 + k):.1f}" for u in range(x, x + run, 12)]
            d += "M" + "L".join(pts)
            x += run + rng.randrange(14, 70)
    return d


def pine(x, y, s):
    tiers = "".join(f"L{x + side * s * r:.1f} {y - s * up:.1f}" for side, r, up in
                    [(1, .1, 3.2), (1, .32, 2.3), (1, .17, 2.3), (1, .46, 1.3), (1, .24, 1.3), (1, .6, .2), (1, .08, .2), (1, .08, -.6),
                     (-1, .08, -.6), (-1, .08, .2), (-1, .6, .2), (-1, .24, 1.3), (-1, .46, 1.3), (-1, .17, 2.3), (-1, .32, 2.3), (-1, .1, 3.2)])
    return f"M{x} {y - s * 3.7:.1f}{tiers}Z"


def shimmer(cx, top, bottom, spread, seed):
    """Broken reflections on water, widest near the viewer."""
    rng, groups = random.Random(seed), ["", "", ""]
    y = top
    while y < bottom:
        k = (y - top) / (bottom - top)
        for _ in range(3):
            half = rng.uniform(5, 20 + spread * k * .5)
            x = cx + rng.gauss(0, 14 + spread * k * .45)
            groups[rng.randrange(3)] += f"M{x - half:.0f} {y:.1f}h{half * 2:.0f}"
        y += 4 + 3 * k
    return groups


def banner(t):
    w, h, lake, rng = 1200, 520, 408, random.Random(11)
    dark = bool(t["stars"])
    glow = "#ffd08a"
    # Sky: brushed bands, stars and a faint milky way.
    bands = "".join("M" + "L".join(f"{x} {16 + i * 15 + 5 * math.sin(x / 150 + i * .8) + 3 * math.sin(x / 61 + i):.1f}" for x in range(0, w + 20, 20)) for i in range(19))
    spots = [(rng.randrange(w), rng.randrange(6, 230)) for _ in range(190)]
    for _ in range(300):
        u = rng.uniform(0, 1)
        spots.append((round(720 + 520 * u + rng.gauss(0, 24)), round(250 - 260 * u + rng.gauss(0, 24))))
    clear = lambda x, y: not (340 < x < 860 and 34 < y < 190)
    stars = ["", "", ""]
    for i, (x, y) in enumerate(spots):
        if clear(x, y) and 0 < y < 250:
            stars[i % 3] += f'<circle cx="{x}" cy="{y}" r="{rng.choice([.7, .9, 1.2, 1.7]) if i < 190 else rng.choice([.5, .7, .9])}"/>'
    sky = "".join(f'<g class="s{i}" fill="#fff">{g}</g>' for i, g in enumerate(stars)) if dark else ""
    if dark:
        sky += '<path class="meteor" d="M250 50l-74 34" stroke="#fff" stroke-width="2" stroke-linecap="round" opacity=".9"/>'
    cloud = lambda x, y, k: f'<path d="M{x} {y}h{190 * k}q{-14 * k} {-17 * k} {-40 * k} {-13 * k}q{-16 * k} {-25 * k} {-50 * k} {-13 * k}q{-30 * k} {-18 * k} {-52 * k} {9 * k}q{-32 * k} {-4 * k} {-48 * k} {17 * k}Z"/>'
    clouds = f'<g class="drift" fill="{t["mist"]}" opacity="{.3 if dark else .75}">{cloud(70, 222, 1)}{cloud(930, 238, 1.15)}{cloud(250, 256, .7)}</g>'
    # Hills, each carved with contour lines.
    hills = ""
    for i, (base, height, rough) in enumerate([(300, 40, 1), (334, 34, .9), (366, 25, .6), (396, 14, .4)]):
        d, y = ridge(w, h, base, height, 20 + i, rough)
        trees = "".join(pine(round(x, 1), y(x) + 3, rng.uniform(4, 8)) for x in (rng.uniform(0, w) for _ in range(95))) if i == 3 else ""
        hills += (f'<path d="{d}{trees}" fill="{t["hills"][i]}"/><path d="{contours(y, w, base, 6 if i < 3 else 2, 7, i)}" fill="none" stroke="{t["mist"]}" stroke-width="1.3" opacity="{.34 - i * .06:.2f}"/>'
                  f'<rect y="{base - 14}" width="{w}" height="80" fill="url(#mist)"/>')
    # Lake with the sky and sun mirrored in it.
    rip = ["", "", ""]
    for _ in range(170):
        y = lake + 6 + (h - lake) * rng.random() ** 1.3
        rip[rng.randrange(3)] += f"M{rng.randrange(-20, w)} {y:.1f}h{rng.uniform(12, 40 + (y - lake)):.0f}"
    sun = shimmer(600, lake + 5, h, 150, 7)
    water = (f'<rect y="{lake}" width="{w}" height="{h - lake}" fill="url(#lake)"/>'
             + "".join(f'<path class="w{i}" d="{rip[i]}" stroke="{t["mist"]}" stroke-width="1.4" opacity=".4"/><path class="w{i}" d="{sun[i]}" stroke="{t["orb"]}" stroke-width="2.6" stroke-linecap="round" opacity=".85"/>' for i in range(3)))
    front = t["hills"][4]
    boat = (f'<g class="boat" fill="{front}"><path d="M690 456q34 13 70 0q-6 15-17 16h-36q-12-1-17-16Z"/><path d="M716 456q-1-17 9-19q10 2 9 19Z"/><circle cx="725" cy="431" r="6"/><path d="M714 429h22l-11-8Z"/>'
            f'<path d="M733 444L774 420" stroke="{front}" stroke-width="2"/><path d="M774 420V462" stroke="{front}" stroke-width=".8"/></g>')
    # Near shore frames the scene: big pines and a cabin with its lamp on.
    bank = f"M0 {h}V446Q90 434 170 452Q270 470 350 {h}ZM{w} {h}V432Q1120 424 1040 450Q930 474 880 {h}Z"
    big = "".join(pine(x, y, k) for x, y, k in ((16, 462, 44), (62, 470, 34), (104, 474, 46), (150, 478, 27), (292, 512, 18), (320, 520, 13),
                                                (1184, 458, 50), (1134, 464, 36), (1090, 472, 45), (1040, 480, 27), (1002, 490, 20), (960, 504, 15)))
    cabin = (f'<g><path d="M190 482V446H262V482Z" fill="{front}"/><path d="M180 450L226 416L272 450Z" fill="{front}"/><path d="M246 432V412h9v26Z" fill="{front}"/>'
             f'<rect x="202" y="455" width="16" height="15" fill="{glow}"/><path d="M210 455v15M202 462h16" stroke="{front}" stroke-width="1.6"/><path d="M236 482V457h14v25Z" fill="{glow}" opacity=".75"/>'
             f'<path d="M180 450L226 416L272 450" fill="none" stroke="{t["mist"]}" stroke-width="2" opacity=".6"/><ellipse cx="226" cy="482" rx="60" ry="9" fill="{glow}" opacity=".18"/>'
             f'<path class="smoke" d="M250 408q-9-11 1-20t0-21q-8-9 3-20" fill="none" stroke="{t["orb"]}" stroke-width="4" stroke-linecap="round" opacity=".4"/></g>')
    reeds = "".join(f"M{x} {h}q{rng.randrange(-5, 6)} -{q // 2} {rng.randrange(-9, 10)} -{q}" for x, q in ((rng.choice([rng.randrange(330, 450), rng.randrange(780, 900)]), rng.randrange(12, 34)) for _ in range(60)))
    birds = "".join(f'<path d="M{x} {y}q{6 * k} {-6 * k} {11 * k} 0q{5 * k} {-6 * k} {11 * k} 0"/>' for x, y, k in ((905, 150, 1.2), (950, 130, 1), (972, 158, .8), (884, 172, .7)))
    body = (f'<defs>{gradient("sky", t["sky"])}{gradient("lake", [t["sky"][3], t["sky"][2], t["hills"][2]])}{GRAIN}'
            f'<linearGradient id="mist" x2="0" y2="1"><stop stop-color="{t["mist"]}" stop-opacity="0"/><stop offset=".6" stop-color="{t["mist"]}" stop-opacity=".26"/><stop offset="1" stop-color="{t["mist"]}" stop-opacity="0"/></linearGradient>'
            f'<radialGradient id="halo"><stop stop-color="{t["orb"]}" stop-opacity=".65"/><stop offset="1" stop-color="{t["orb"]}" stop-opacity="0"/></radialGradient>'
            f'<clipPath id="r"><rect width="{w}" height="{h}" rx="22"/></clipPath></defs><g clip-path="url(#r)"><rect width="{w}" height="{lake}" fill="url(#sky)"/>'
            f'<path d="{bands}" fill="none" stroke="#fff" stroke-width="1.2" opacity="{.07 if dark else .3}"/>{sky}<circle cx="600" cy="266" r="215" fill="url(#halo)"/>'
            f'<g fill="none" stroke="{t["orb"]}"><circle cx="600" cy="266" r="78" opacity=".4"/><circle cx="600" cy="266" r="96" opacity=".24"/><circle cx="600" cy="266" r="118" opacity=".13"/></g>'
            f'<circle cx="600" cy="266" r="62" fill="{t["orb"]}"/>{clouds}<g class="birds" fill="none" stroke="{t["orb"] if dark else t["hills"][4]}" stroke-width="2" stroke-linecap="round">{birds}</g>'
            f'{hills}{water}{boat}<path d="{bank}" fill="{front}"/><path d="{big}" fill="{front}"/>{cabin}<path d="{reeds}" fill="none" stroke="{front}" stroke-width="2"/>'
            f'<rect width="{w}" height="{h}" fill="url(#grain)"/>'
            f'<g text-anchor="middle"><text x="600" y="128" font-family="{SERIF}" font-size="118" letter-spacing="-1.5" fill="{t["name"]}">Shivansh Goel</text>'
            f'<text x="600" y="172" font-family="{SANS}" font-size="24" fill="{t["sub"]}">Full-stack developer and open-source contributor</text></g></g>')
    return svg(w, h, "Shivansh Goel", body, ".s1{animation:t 4s infinite alternate}.s2{animation:t 6s 1s infinite alternate}@keyframes t{to{opacity:.3}}"
               ".birds{animation:fly 14s ease-in-out infinite alternate}@keyframes fly{to{transform:translate(-46px,-14px)}}.drift{animation:dr 40s ease-in-out infinite alternate}@keyframes dr{to{transform:translateX(50px)}}"
               ".w1{animation:rp 3s ease-in-out infinite alternate}.w2{animation:rp 4.4s ease-in-out infinite alternate-reverse}@keyframes rp{to{transform:translateX(9px);opacity:.25}}"
               ".boat{animation:bt 5s ease-in-out infinite alternate}@keyframes bt{to{transform:translate(-7px,2px)}}.smoke{animation:sm 5s ease-in-out infinite alternate}@keyframes sm{to{transform:translate(4px,-5px);opacity:.15}}"
               ".meteor{animation:mt 9s infinite}@keyframes mt{0%{transform:translate(110px,-50px);opacity:0}4%{opacity:1}11%,100%{transform:translate(-90px,41px);opacity:0}}")


def galaxy():
    rng, out = random.Random(2), ""
    for i in range(420):
        arm, k = i % 3, rng.random() ** .7
        a = arm * math.tau / 3 + k * 4.6 + rng.gauss(0, .16)
        x, y = 300 + 235 * k * math.cos(a), 110 + 88 * k * math.sin(a) - 26 * k * math.cos(a)
        out += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{rng.uniform(.8, 3.2) * (1.15 - k * .5):.1f}" fill="{rng.choice(["#fff", "#ffe2c4", "#ffc6d9", "#d9ccff"])}" opacity="{1 - k * .45:.2f}"/>'
    return ('<g fill="none" stroke="#fff" opacity=".22">' + "".join(f'<ellipse cx="300" cy="110" rx="{q}" ry="{q * .4:.0f}" transform="rotate(-14 300 110)"/>' for q in (70, 120, 170, 220, 270)) + "</g>"
            f'<circle cx="300" cy="110" r="46" fill="#fff" opacity=".16"/><circle cx="300" cy="110" r="25" fill="#fff" opacity=".35"/><circle cx="300" cy="110" r="12" fill="#fff"/>{out}')


def streets():
    rng, out = random.Random(6), '<circle cx="452" cy="72" r="62" fill="#ffe9cf" opacity=".2"/><circle cx="452" cy="72" r="38" fill="#ffe9cf"/><g fill="#d9b7a0" opacity=".5"><circle cx="440" cy="62" r="7"/><circle cx="462" cy="82" r="9"/><circle cx="464" cy="58" r="4"/></g>'
    for low, high, color, lit in ((90, 150, "#6d78b4", 0), (60, 124, "#3c4f8d", .28), (28, 84, "#1d2b57", .42)):
        x = -10
        while x < 600:
            b, q = rng.randrange(34, 62), rng.randrange(low, high)
            out += f'<path d="M{x} 190V{190 - q}h{b}V190Z" fill="{color}"/>'
            if rng.random() < .4:
                out += f'<path d="M{x + b // 2} {190 - q}v-13" stroke="{color}" stroke-width="2"/>'
            win = "".join(f"M{u} {v}h5" for u in range(x + 7, x + b - 8, 11) for v in range(200 - q, 182, 12) if rng.random() < lit)
            out += f'<path d="{win}" stroke="#ffd79a" stroke-width="5"/>'
            x += b + 3
    rain = "".join(f"M{rng.randrange(0, 640)} {rng.randrange(-10, 200)}l-7 22" for _ in range(75))
    return (out + '<path d="M0 188H600V222H0Z" fill="#141d3d"/><path d="M0 206H600" stroke="#ffd79a" stroke-width="3" stroke-dasharray="30 20"/>'
            f'<path d="{rain}" stroke="#fff" stroke-width="1.2" opacity=".35"/><path d="M262 146Q226 136 200 154Q228 154 262 164Z" fill="#f59a8b"/>'
            '<g fill="#fff"><rect x="256" y="100" width="58" height="48" rx="13"/><rect x="265" y="151" width="40" height="27" rx="8"/><rect x="268" y="178" width="12" height="15" rx="4"/><rect x="291" y="176" width="12" height="15" rx="4"/></g>'
            '<path d="M285 100V88" stroke="#fff" stroke-width="4"/><circle cx="285" cy="85" r="5" fill="#f59a8b"/><rect x="266" y="112" width="42" height="21" rx="9" fill="#1d2b57"/><circle cx="279" cy="122" r="4.5" fill="#8fe3e0"/><circle cx="297" cy="122" r="4.5" fill="#8fe3e0"/>')


def lists():
    leaf = lambda x, y, a, k: f'<path transform="translate({x} {y}) rotate({a}) scale({k})" d="M0 0Q22-34 0-82Q-22-34 0 0ZM0 0V-70" stroke="#174b57" stroke-width="1.5"/>'
    plants = "".join(leaf(x, y, a, k) for x, y, a, k in ((40, 232, -30, 1.5), (56, 236, 4, 1.8), (76, 234, 34, 1.4), (96, 240, 62, 1.2), (560, 232, 28, 1.5), (544, 236, -6, 1.8), (524, 236, -38, 1.4), (506, 240, -64, 1.1)))
    row = lambda y, q, on: (f'<circle cx="222" cy="{y}" r="11" fill="{"#2f6f7e" if on else "#fff"}" stroke="#2f6f7e" stroke-width="2.5"/>' + (f'<path d="M216 {y}l5 5 8-10" fill="none" stroke="#fff" stroke-width="3"/>' if on else "")
                            + f'<path d="M246 {y}h{q}" stroke="{"#a9c6c6" if on else "#2f6f7e"}" stroke-width="8" stroke-linecap="round"/>')
    return (f'<circle cx="300" cy="112" r="150" fill="#fff" opacity=".1"/><circle cx="300" cy="112" r="112" fill="#fff" opacity=".12"/><g fill="#2f6f7e" opacity=".8">{plants}</g>'
            '<rect x="190" y="26" width="220" height="190" rx="14" fill="#174b57" opacity=".28" transform="rotate(7 300 120)"/><rect x="188" y="22" width="220" height="190" rx="14" fill="#f7e3c3" transform="rotate(5 300 120)"/>'
            f'<g transform="rotate(-3 300 120)"><rect x="190" y="20" width="220" height="196" rx="14" fill="#fffdf8"/><path d="M212 48h96" stroke="#e79a7c" stroke-width="11" stroke-linecap="round"/>{row(84, 128, 1)}{row(118, 92, 1)}{row(152, 138, 1)}{row(186, 104, 0)}</g>')


def codes():
    rng, bits, fly = random.Random(12), "", ""
    for i in range(13):
        for j in range(13):
            if (i < 5 and (j < 5 or j > 7)) or (j < 5 and i > 7):
                continue
            if rng.random() < .52:
                bits += f'<rect x="{222 + j * 12}" y="{33 + i * 12}" width="10.5" height="10.5" rx="2.5"/>'
    for _ in range(60):
        k = rng.random()
        fly += f'<rect x="{396 + 190 * k:.0f}" y="{110 + rng.gauss(0, 24 + 42 * k):.0f}" width="{11 - 6 * k:.1f}" height="{11 - 6 * k:.1f}" rx="2" transform="rotate({rng.randrange(-20, 20)} {396 + 190 * k:.0f} 110)" opacity="{1 - k * .75:.2f}"/>'
    eye = lambda x, y: f'<rect x="{x + 3}" y="{y + 3}" width="51" height="51" rx="11" fill="none" stroke="#7a3f70" stroke-width="7"/><rect x="{x + 17}" y="{y + 17}" width="23" height="23" rx="5"/>'
    trails = "".join(f"M{rng.randrange(-20, 90)} {y}h{rng.randrange(50, 120)}" for y in range(24, 210, 15))
    return (f'<path d="{trails}" stroke="#fff" stroke-width="3" stroke-linecap="round" opacity=".28"/><rect x="208" y="24" width="184" height="184" rx="22" fill="#5a2c55" opacity=".35"/><rect x="202" y="16" width="194" height="190" rx="22" fill="#fffaf5"/>'
            f'<g fill="#7a3f70">{bits}{eye(221, 32)}{eye(320, 32)}{eye(221, 131)}</g><g fill="#fffaf5">{fly}</g>')


ART = {
    "motion-via": ("Motion Via", "3D particles you move with your hands", ["#251f57", "#6d4a94", "#d9828f"], galaxy()),
    "mini-boto": ("Mini Boto", "A side-scrolling browser action game", ["#27406f", "#6d74b8", "#eba6b2"], streets()),
    "taskflow": ("Taskflow", "A clean, simple to-do list", ["#2f6f7e", "#6fa9a4", "#f3d3a5"], lists()),
    "qr": ("QR Generator", "Turn any text or link into a QR code", ["#7a3f70", "#d07f8c", "#f8c79c"], codes()),
}


def card(t, name, note, colors, art):
    waves = "".join("M" + "L".join(f"{x} {8 + i * 13 + 5 * math.sin(x / 70 + i * .7):.1f}" for x in range(0, 612, 12)) for i in range(17))
    body = (f'<defs>{gradient("g", colors, True)}{GRAIN}<clipPath id="r"><rect x="1" y="1" width="598" height="328" rx="20"/></clipPath></defs>'
            f'<g clip-path="url(#r)"><rect width="600" height="330" fill="{t["card"]}"/><svg width="600" height="222"><rect width="600" height="222" fill="url(#g)"/>'
            f'<path d="{waves}" fill="none" stroke="#fff" opacity=".13"/>{art}<rect width="600" height="222" fill="url(#grain)"/></svg></g>'
            f'<rect x="1" y="1" width="598" height="328" rx="20" fill="none" stroke="{t["line"]}" stroke-width="2"/>'
            f'<text x="28" y="273" font-family="{SERIF}" font-size="42" fill="{t["ink"]}">{name}</text>'
            f'<text x="28" y="305" font-family="{SANS}" font-size="22" fill="{t["soft"]}">{note}</text>'
            f'<path d="M548 282l18-18m-14 0h14v14" fill="none" stroke="{t["b"]}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>')
    return svg(600, 330, name, body)


def heading(t, text, seed):
    """A section title on a small horizon of hills and pines."""
    rng = random.Random(seed)
    side = lambda flip: (f'<g transform="translate({600 + flip * 170} 0) scale({flip} 1)"><path d="M0 72H400" stroke="url(#l)" stroke-width="2"/>'
                         f'<path d="M40 72Q90 40 132 58Q180 24 236 56Q280 42 330 72Z" fill="{t["a"]}" opacity=".3"/><path d="M80 72Q130 52 172 64Q216 44 270 72Z" fill="{t["a"]}" opacity=".45"/>'
                         f'<path d="{"".join(pine(x, 72, rng.uniform(5, 10)) for x in range(20, 300, 17))}" fill="{t["a"]}"/></g>')
    return svg(1200, 96, text, f'<defs><linearGradient id="l"><stop stop-color="{t["a"]}"/><stop offset="1" stop-color="{t["b"]}" stop-opacity="0"/></linearGradient></defs>'
               f'{side(-1)}{side(1)}<text x="600" y="70" text-anchor="middle" font-family="{SERIF}" font-size="60" fill="{t["ink"]}">{text}</text>')


def starmap(t, data):
    """Open-source projects as a constellation; brighter stars hold more merged work."""
    count = {}
    for n in data["search"]["nodes"]:
        repo = n["repository"]
        if repo["stargazerCount"] >= 40 and repo["name"] != "first-contributions":
            name = {"skbase": "skbase", "sympy": "SymPy", "tamboui": "TamboUI", "spdx-spec": "SPDX"}.get(repo["name"], repo["name"].split("-")[0].capitalize())
            count[name] = count.get(name, 0) + 1
    items = sorted(count.items(), key=lambda c: (-c[1], c[0]))[:12]
    rng, w, h, night = random.Random(4), 1200, 440, THEMES["dark"]
    order = items[1::2][::-1] + items[::2]  # largest in the middle
    gap = 1000 / max(len(order) - 1, 1)
    spot = [(round(100 + i * gap), (112 if i % 2 else 262) + rng.randrange(-26, 27)) for i in range(len(order))]
    dust = "".join(f'<circle cx="{rng.randrange(w)}" cy="{rng.randrange(h)}" r="{rng.choice([.7, 1, 1.4])}" opacity="{rng.uniform(.25, .8):.2f}"/>' for _ in range(260))
    rings = "".join(f'<circle cx="600" cy="560" r="{q}"/>' for q in range(150, 860, 44))
    nodes = ""
    for i, ((name, n), (x, y)) in enumerate(zip(order, spot)):
        q = 5 + 3.2 * math.sqrt(n)
        nodes += (f'<circle cx="{x}" cy="{y}" r="{q * 3.4:.0f}" fill="url(#halo)"/><path class="s{i % 3}" d="M{x} {y - q * 2.3:.1f}Q{x} {y} {x + q * 2.3:.1f} {y}Q{x} {y} {x} {y + q * 2.3:.1f}Q{x} {y} {x - q * 2.3:.1f} {y}Q{x} {y} {x} {y - q * 2.3:.1f}Z" fill="#fff"/><circle cx="{x}" cy="{y}" r="{q * .62:.1f}" fill="#ffe9cf"/>'
                  f'<g text-anchor="middle" stroke="#211f4b" stroke-width="{9 if y < 200 else 0}" stroke-linejoin="round" paint-order="stroke"><text x="{x}" y="{y + 58}" font-family="{SERIF}" font-size="38" fill="#fff">{name}</text><text x="{x}" y="{y + 82}" font-family="{SANS}" font-size="19" fill="#d9cbe2">{n} merged</text></g>')
    hill, y = ridge(w, h, 412, 14, 31, .6)
    trees = "".join(pine(round(x, 1), y(x) + 3, rng.uniform(5, 13)) for x in (rng.uniform(0, w) for _ in range(80)))
    body = (f'<defs>{gradient("sky", ["#0f1330", "#2c2a59", "#6c4b80"])}{GRAIN}<radialGradient id="halo"><stop stop-color="#ffe9cf" stop-opacity=".5"/><stop offset="1" stop-color="#ffe9cf" stop-opacity="0"/></radialGradient><clipPath id="r"><rect width="{w}" height="{h}" rx="22"/></clipPath></defs>'
            f'<g clip-path="url(#r)"><rect width="{w}" height="{h}" fill="url(#sky)"/><g fill="none" stroke="#fff" opacity=".08">{rings}</g><g fill="#fff">{dust}</g>'
            f'<path d="M{"L".join(f"{x} {y}" for x, y in spot)}" fill="none" stroke="#ffd9c2" stroke-width="1.8" stroke-dasharray="3 7" stroke-linecap="round" opacity=".75"/>{nodes}'
            f'<path d="{hill}{trees}" fill="{night["hills"][4]}"/><rect width="{w}" height="{h}" fill="url(#grain)"/></g>')
    return svg(w, h, "Merged work by open-source project: " + ", ".join(f"{a} {b}" for a, b in items), body, ".s1{animation:t 3s infinite alternate}.s2{animation:t 5s infinite alternate}@keyframes t{to{opacity:.55}}")


def footer(t):
    w, h, rng, out = 1200, 170, random.Random(3), ""
    for i, (base, height) in enumerate([(84, 26), (108, 20), (134, 12)]):
        d, y = ridge(w, h, base, height, 50 + i, .6)
        trees = "".join(pine(round(x, 1), y(x) + 3, rng.uniform(6, 15)) for x in (rng.uniform(0, w) for _ in range(110))) if i == 2 else ""
        out += f'<path d="{d}{trees}" fill="{t["hills"][i + 1 if i < 2 else 4]}"/><path d="{contours(y, w, base, 4 if i < 2 else 1, 7, 60 + i)}" fill="none" stroke="{t["mist"]}" stroke-width="1.2" opacity=".25"/>'
    return svg(w, h, "Hills at dusk", f'<defs>{gradient("sky", [t["sky"][2], t["sky"][3]])}{GRAIN}<clipPath id="r"><rect width="{w}" height="{h}" rx="22"/></clipPath></defs>'
               f'<g clip-path="url(#r)"><rect width="{w}" height="{h}" fill="url(#sky)"/><circle cx="930" cy="62" r="34" fill="{t["orb"]}"/><circle cx="930" cy="62" r="52" fill="{t["orb"]}" opacity=".25"/>{out}<rect width="{w}" height="{h}" fill="url(#grain)"/></g>', font=False)


def activity(t, data):
    cal = data["user"]["contributionsCollection"]["contributionCalendar"]
    weeks = cal["weeks"][-52:]
    v = [math.sqrt(sum(d["contributionCount"] for d in w["contributionDays"])) for w in weeks]
    top, x0, step = max(v + [1]), 40, 1120 / (len(v) - 1)
    p = [(x0 + i * step, 270 - 130 * n / top) for i, n in enumerate(v)]
    curve = f"M{p[0][0]:.1f} {p[0][1]:.1f}" + "".join(
        f"C{(a[0] + b[0]) / 2:.1f} {a[1]:.1f} {(a[0] + b[0]) / 2:.1f} {b[1]:.1f} {b[0]:.1f} {b[1]:.1f}" for a, b in zip(p, p[1:]))
    peak = min(p, key=lambda q: q[1])
    echo = "".join(f'<path d="{curve}" transform="translate(0 {k * 11})" opacity="{.5 - k * .035:.2f}"/>' for k in range(1, 12))
    months, seen = "", None
    for i, w in enumerate(weeks):
        d = date.fromisoformat(w["contributionDays"][0]["date"])
        if d.month != seen and i < len(weeks) - 1:
            if seen is not None:
                months += f'<text x="{p[i][0]:.0f}" y="302">{d:%b}</text>'
            seen = d.month
    stat = lambda x, n, label: (f'<text x="{x}" y="76" font-family="{SERIF}" font-size="58" fill="{t["ink"]}">{n}</text>'
                                f'<text x="{x}" y="106" font-family="{SANS}" font-size="20" fill="{t["soft"]}">{label}</text>')
    body = (f'<defs><linearGradient id="l"><stop stop-color="{t["a"]}"/><stop offset="1" stop-color="{t["b"]}"/></linearGradient><linearGradient id="f" x2="0" y2="1"><stop stop-color="{t["b"]}" stop-opacity=".38"/><stop offset="1" stop-color="{t["a"]}" stop-opacity=".1"/></linearGradient>{GRAIN}<clipPath id="u"><path d="{curve}V272H{x0}Z"/></clipPath></defs>'
            f'<rect x="1" y="1" width="1198" height="322" rx="20" fill="{t["card"]}" stroke="{t["line"]}" stroke-width="2"/><rect x="2" y="2" width="1196" height="320" rx="19" fill="url(#grain)" opacity=".6"/>'
            + stat(40, cal["totalContributions"], "contributions in the past year") + stat(420, data["search"]["issueCount"], "pull requests merged")
            + f'<path d="{curve}V272H{x0}Z" fill="url(#f)"/><g clip-path="url(#u)" fill="none" stroke="{t["b"]}" stroke-width="1.6">{echo}</g>'
            f'<circle cx="{peak[0]:.0f}" cy="{peak[1]:.0f}" r="20" fill="{t["b"]}" opacity=".22"/><path d="{curve}" fill="none" stroke="url(#l)" stroke-width="4" stroke-linecap="round"/>'
            f'<g font-family="{SANS}" font-size="17" fill="{t["soft"]}" text-anchor="middle">{months}</g><circle cx="{peak[0]:.0f}" cy="{peak[1]:.0f}" r="8" fill="{t["card"]}" stroke="{t["b"]}" stroke-width="4"/>'
            f'<text x="{peak[0] - 26:.0f}" y="{peak[1] + 2:.0f}" text-anchor="end" font-family="{SANS}" font-size="19" fill="{t["soft"]}">Busiest week</text>')
    return svg(1200, 324, "Contributions per week over the past year", body)


def main():
    data = fetch()
    for theme, t in THEMES.items():
        files = {"banner": banner(t), "activity": activity(t, data), "opensource": starmap(t, data), "footer": footer(t),
                 **{f"title-{k}": heading(t, v, i) for i, (k, v) in enumerate({"projects": "Projects", "opensource": "Open source", "activity": "Activity", "portfolio": "Portfolio"}.items())},
                 **{k: card(t, *v) for k, v in ART.items()}}
        for name, art in files.items():
            (ASSETS / f"{name}-{theme}.svg").write_text(art, encoding="utf-8")
    print(f"Drew {len(files) * 2} files")


if __name__ == "__main__":
    main()
