#!/usr/bin/env python3
"""Ink the manga chapter on ShivanshhhG's profile from live GitHub data.

    GITHUB_TOKEN=$(gh auth token) python3 .github/scripts/generate_profile.py

Pass --cached FILE to redraw from a saved API response while editing the art.
"""

import json
import math
import os
import random
import sys
import urllib.request
from datetime import date
from html import escape
from pathlib import Path

from ink import (INK, LATIN, PAPER, SPOT, balloon, big, boil, caption, f, hindi, measure,
                 panel, rays, say, screentone, spikes, svg)

USER = os.environ.get("GITHUB_USER", "ShivanshhhG")
ASSETS = Path(__file__).resolve().parents[2] / "assets"

# The shelf holds merged work in established projects: any repo with this many
# stars joins automatically. Tutorial repos are left out.
SHELF_MIN_STARS = 40
SHELF_SKIP = {"firstcontributions/first-contributions"}
SHELF_NAMES = {"arrow": "ARROW", "skbase": "SKBASE", "spdx-spec": "SPDX"}

HAIR = "M53 129Q46 115 55 94L41 109Q41 96 59 76L43 82Q63 66 68 54L55 53Q81 50 88 35L83 23L96 32Q123 15 146 32L164 20L157 32Q186 34 191 57L202 53L196 65Q210 79 201 97L213 91Q211 105 196 113L202 121L185 117L193 132L178 126L182 142L153 164L109 186L94 172L88 171L86 166L78 164L79 154L66 154L71 137L67 123L60 144L57 126L53 136Z"
HOOD = "M35 345L54 263Q55 241 89 221L72 224L109 202L97 203Q106 171 179 138Q227 115 232 135L244 168Q267 179 254 203L236 217Q264 235 283 345Z"

QUERY = """query($login:String!,$prs:String!){
 user(login:$login){contributionsCollection{contributionCalendar{totalContributions
  weeks{contributionDays{date contributionCount}}}}}
 search(query:$prs,type:ISSUE,first:100%s){issueCount pageInfo{hasNextPage endCursor}
  nodes{... on PullRequest{repository{name nameWithOwner stargazerCount}}}}}"""


def fetch():
    prs, cursor = [], ""
    while True:
        body = {"query": QUERY % (f',after:"{cursor}"' if cursor else ""),
                "variables": {"login": USER, "prs": f"author:{USER} is:pr is:merged"}}
        req = urllib.request.Request("https://api.github.com/graphql", json.dumps(body).encode(), {
            "Authorization": f"bearer {os.environ['GITHUB_TOKEN']}", "User-Agent": "profile-generator"})
        with urllib.request.urlopen(req, timeout=30) as r:
            data = json.load(r)
        if "errors" in data:
            raise SystemExit(f"GitHub API error: {data['errors']}")
        found = data["data"]["search"]
        prs += [n["repository"] for n in found["nodes"] if n]
        if not found["pageInfo"]["hasNextPage"]:
            break
        cursor = found["pageInfo"]["endCursor"]
    return {"merged": found["issueCount"], "repos": prs,
            "calendar": data["data"]["user"]["contributionsCollection"]["contributionCalendar"]}


def figure(x, y, s):
    """The avatar: hooded, back turned, lit from the left."""
    return f"""<g transform="translate({x} {y}) scale({s})" stroke-linejoin="round" stroke-linecap="round">
    <path d="{HAIR}{HOOD}" fill="{PAPER}" stroke="{PAPER}" stroke-width="9"/>
    <path d="{HAIR}{HOOD}" fill="{INK}" stroke="{INK}" stroke-width="2"/>
    <g fill="{PAPER}"><path d="M57 116Q58 96 72 76L62 78Q78 66 84 52L74 54Q92 48 100 38L97 36Q122 24 144 38Q112 36 98 58L108 54Q84 74 80 92L88 86Q70 104 68 118L64 112Q61 122 60 130Z"/>
    <path d="M150 34L160 28L156 37Q178 40 184 58Q172 46 150 42Z"/>
    <path d="M66 153L79 154L78 163L86 166L88 171L94 172L108 185L92 176L84 173L82 168L74 166L75 157Z"/>
    <path d="M99 201Q110 172 180 141Q224 122 230 136Q206 132 170 154Q122 180 110 200Z"/>
    <path d="M40 337L58 264Q62 244 92 226Q70 248 67 268L52 337Z"/></g>
    <path d="M128 192Q170 168 214 158M140 206Q190 184 240 178M96 236Q130 214 170 206M84 268Q92 250 112 238" fill="none" stroke="#8d8a80" stroke-width="1.6"/>
    <path d="M236 217Q250 232 262 290" fill="none" stroke="#8d8a80" stroke-width="2"/>
    <path class="glow" d="M136 256l-22 16 22 16m38-32 22 16-22 16m-12-42-15 52" fill="none" stroke="{SPOT}" stroke-width="6"/></g>"""


def city(weeks, y, h):
    """One building per week; height follows that week's contributions."""
    weeks = weeks[-52:]
    totals = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in weeks]
    peak, step, rng, out = max(totals + [1]), 832 / len(weeks), random.Random(9), ""
    for i, t in enumerate(totals):
        x, top = 4 + i * step, y - 14 - h * math.sqrt(t / peak)
        lit = "".join(f"M{f(x + 4 + c * 5)} {f(top + 8 + r * 11)}v5" for r in range(int((y - top) / 11))
                      for c in range(2) if rng.random() < .55)
        out += (f'<g><title>Week of {w0(weeks[i])}: {t} contributions</title>'
                f'<path d="M{f(x)} {y + 9}V{f(top)}h{f(step)}V{y + 9}" fill="{PAPER}" stroke="{INK}" stroke-width="2.5"/>'
                f'<path d="{lit}" stroke="{INK}" stroke-width="2.6"/></g>')
    return out


def w0(week):
    return week["contributionDays"][0]["date"]


def cover(data):
    art = (boil(lambda k: rays(590, 210, 200, 900, 74, k, .03))
           + f'<path d="{spikes(590, 215, 262, 226, 23, 4, .84)}" fill="{PAPER}" stroke="{INK}" stroke-width="5"/>'
           + f'<path d="{spikes(590, 215, 262, 226, 23, 4, .84)}" fill="url(#tone)"/>'
           + figure(322, 6, 1.86)
           + hindi("shivansh", 44, 166, 90, edge_w=9, weight=.98)
           + big("SHIVANSH", 40, 300, 60, PAPER, INK, 9, fit=372)
           + big("GOEL", 34, 384, 60, SPOT, INK, 9)
           + caption("FULL-STACK + OPEN SOURCE|BENGALURU", 30, 488 - 24, 15)
           + city(data["calendar"]["weeks"], 650, 96)
           + f'<path d="M26 0H210V88L118 108L26 88Z" fill="{INK}"/>'
           + say("CHAPTER", 118, 14, 15, PAPER) + big(str(data["merged"]), 116, 40, 38, SPOT, anchor="middle"))
    return svg(840, 660, "Shivansh Goel, a manga cover", panel("c", [(3, 3), (837, 3), (837, 657), (3, 657)], art, SPOT),
               screentone("tone", 11, 1.7), ".glow{animation:glow 2.4s steps(3) infinite alternate}@keyframes glow{from{stroke:#7a5c08}}")


def sheet(x, y, w, turn=0, rows=5, cls="", shade=True):
    h = w * 1.3
    lines = "".join(f"M{f(w * .16)} {f(h * (.2 + i * .15))}h{f(w * (.68 if i % 2 else .5))}" for i in range(rows))
    drop = f'<path d="M7 9h{w}v{f(h)}h-{w}z" fill="{INK}"/>' if shade else ""
    return (f'<g transform="translate({x} {y}) rotate({turn})"><g class="{cls}">{drop}'
            f'<path d="M0 0H{f(w * .74)}L{w} {f(w * .26)}V{f(h)}H0Z" fill="{PAPER}" stroke="{INK}" stroke-width="4"/>'
            f'<path d="M{f(w * .74)} 0V{f(w * .26)}H{w}" fill="{SPOT}" stroke="{INK}" stroke-width="3"/>'
            f'<path d="{lines}" stroke="{INK}" stroke-width="{f(w * .055)}"/></g></g>')


def reader(x, y, s, mood):
    """The Parquet reader: a page-eating machine."""
    eyes = {"open": f'<circle cx="38" cy="42" r="15" fill="{PAPER}"/><circle cx="84" cy="42" r="15" fill="{PAPER}"/>'
                    f'<circle cx="33" cy="44" r="6"/><circle cx="79" cy="44" r="6"/>',
            "shut": f'<path d="M24 44q14 12 28 0M70 44q14 12 28 0" fill="none" stroke="{PAPER}" stroke-width="6"/>'}[mood]
    mouth = (f'<path d="M-6 74H104V104H-6Z" fill="{SPOT}" stroke="{INK}" stroke-width="5"/><path d="M8 89H92" stroke="{INK}" stroke-width="7"/>'
             if mood == "open" else f'<path d="M34 88h52" stroke="{SPOT}" stroke-width="7"/>')
    return (f'<g transform="translate({x} {y}) scale({s})" stroke-linecap="round"><path d="M62 -4V-28" stroke="{INK}" stroke-width="6"/>'
            f'<circle cx="62" cy="-34" r="9" fill="{SPOT}" stroke="{INK}" stroke-width="5"/>'
            f'<path d="M14 0H110Q124 0 124 14V120H0V14Q0 0 14 0Z" fill="{INK}" stroke="{PAPER}" stroke-width="4"/>{eyes}{mouth}'
            f'<path d="M12 120v16M112 120v16" stroke="{INK}" stroke-width="16"/></g>')


def eye(x, y, flip=1):
    return (f'<g transform="translate({x} {y}) scale({flip} 1)"><path d="M-62 6Q-30 -34 24 -30Q58 -26 70 4Q54 32 6 34Q-40 32 -62 6Z" fill="{PAPER}"/>'
            f'<clipPath id="i{x}"><path d="M-62 6Q-30 -34 24 -30Q58 -26 70 4Q54 32 6 34Q-40 32 -62 6Z"/></clipPath>'
            f'<g clip-path="url(#i{x})"><circle cx="2" cy="0" r="33" fill="{INK}"/><path d="M-24 8Q2 40 28 8Q2 20 -24 8Z" fill="{SPOT}"/>'
            f'<circle cx="2" cy="0" r="10" fill="{SPOT}"/><circle cx="2" cy="0" r="5"/><circle cx="-11" cy="-13" r="9" fill="{PAPER}"/></g>'
            f'<path d="M-76 14Q-36 -46 26 -41Q66 -37 84 0Q60 -24 22 -26Q-28 -28 -62 8Z" fill="{INK}"/>'
            f'<path d="M-30 32Q8 44 48 28" stroke="{INK}" stroke-width="4" fill="none"/>'
            f'<path d="M-84 -36L56 -78L74 -66L-70 -24Z" fill="{INK}"/></g>')


def story():
    rng = random.Random(3)
    lost = "".join(f'<path d="M{x} {y}h{w}" transform="rotate({rng.randrange(-38, 38)} {x} {y})"/>' for x, y, w in
                   [(500, 556, 58), (590, 520, 74), (690, 566, 50), (755, 512, 62), (640, 585, 44), (560, 480, 40), (742, 440, 48), (500, 430, 36)])
    one = (f'<path d="M0 238H840V300H0Z" fill="{INK}"/><path class="belt" d="M-40 252H880" stroke="{SPOT}" stroke-width="7" stroke-dasharray="26 14"/>'
           + "".join(sheet(x, 148, 62, 0, 4, "bob") for x in (30, 130, 230, 330)) + sheet(462, 148, 62, 0, 0, "bob") + reader(616, 90, 1.2, "open")
           + big("THE EMPTY PAGE", 28, 26, 48, INK, fit=520) + say("APACHE ARROW. A PARQUET FILE,|READ ONE PAGE AT A TIME.", 30, 92, 15, anchor="start"))
    two = (f'<path d="M0 300H480V600H0Z" fill="url(#tone)"/>' + sheet(52, 338, 142, -9, 0) + say("0 VALUES", 133, 428, 17)
           + balloon("NOTHING HERE?|END OF FILE.", 322, 366, 112, 50, (318, 462), 17) + reader(258, 470, .95, "shut"))
    three = (f'<path d="{rays(640, 400, 110, 600, 50, 8, .02)}" fill="#3a3a38"/>' + f'<g stroke="{PAPER}" stroke-width="13" class="fall">{lost}</g>'
             + f'<g class="slam">{hindi("thapp", 528, 338, 112, SPOT, INK, 9)}</g>' + caption("EVERY ROW AFTER IT: LOST.", 474, 536, 16))
    speed = "".join(f"M0 {y}L840 {y - 12 + rng.randrange(8)}V{y - 13}Z" for y in range(612, 900, 13))
    four = (f'<path d="{speed}" fill="{INK}"/><path d="M0 600H452L396 900H0Z" fill="{PAPER}"/>' + eye(116, 752) + eye(312, 752, -1)
            + f'<path d="M206 800l10 28 12-5" fill="none" stroke="{INK}" stroke-width="4"/>'
            f'<path d="M0 600H470L458 676L436 644L424 734L396 640L352 700L338 636L286 712L268 640L222 728L204 640L150 700L128 638L84 716L66 640L22 740L0 690Z" fill="{INK}"/>'
            f'<path d="M452 600L396 900" stroke="{INK}" stroke-width="6"/><path d="M455 624H812V826H412Z" fill="{PAPER}" stroke="{INK}" stroke-width="5"/>'
            + big("IF", 496, 648, 58, "#a9a69b") + f'<path class="cut" d="M470 716L596 640" stroke="{INK}" stroke-width="9" pathLength="1" stroke-dasharray="1"/>'
            + big("WHILE", 474, 732, 70, SPOT, INK, 7, fit=300) + say("EMPTY ISN'T|THE END.", 696, 656, 19))
    five = (f'<path d="M0 860H840V1180H0Z" fill="{SPOT}"/>' + boil(lambda k: rays(400, 1010, 230, 900, 70, 20 + k, .032, .5))
            + f'<path d="{spikes(400, 1006, 372, 142, 26, 6, .8)}" fill="{PAPER}" stroke="{INK}" stroke-width="6"/>'
            + f'<g class="slam">{hindi("dhadaam", 176, 932, 116, SPOT, INK, 11)}</g>'
            + f'<g transform="rotate(-5 640 1110)"><path d="M446 1074H822V1160H446Z" fill="{INK}" stroke="{PAPER}" stroke-width="5"/>'
            + big("MERGED", 634, 1090, 34, PAPER, anchor="middle") + say("#54582  21 DEC 2026", 634, 1134, 14, SPOT) + "</g>"
            + caption("THE READER KEEPS READING.", 22, 1124, 16))
    art = (panel("a", [(4, 4), (836, 4), (836, 256), (4, 290)], one) + panel("b", [(4, 306), (476, 287), (408, 590), (4, 590)], two)
           + panel("d", [(493, 286), (836, 272), (836, 590), (425, 590)], three, INK)
           + panel("e", [(4, 606), (836, 606), (836, 846), (4, 880)], four) + panel("g", [(4, 896), (836, 862), (836, 1176), (4, 1176)], five))
    return svg(840, 1180, "The Empty Page: how one if became a while in Apache Arrow", art, screentone("tone", 12, 2.2),
               ".belt{animation:belt 1s steps(5) infinite}@keyframes belt{to{stroke-dashoffset:-40}}"
               ".fall{animation:fall 1.8s steps(5) infinite}@keyframes fall{50%{transform:translateY(14px)}}"
               ".cut{animation:cut 5s infinite}@keyframes cut{0%,82%,100%{stroke-dashoffset:0}83%{stroke-dashoffset:1}87%{stroke-dashoffset:0}}")


def shelf_books(repos):
    books = {}
    for r in repos:
        if r["stargazerCount"] < SHELF_MIN_STARS or r["nameWithOwner"] in SHELF_SKIP:
            continue
        name = SHELF_NAMES.get(r["name"], r["name"].split("-")[0].upper())
        books[name] = books.get(name, 0) + 1
    return sorted(books.items(), key=lambda b: (-b[1], b[0]))[:16]


def shelf(data):
    books = shelf_books(data["repos"])
    total, room = sum(n for _, n in books), 748 - 4 * len(books)
    base = min(42, room * .62 / len(books))
    unit = min(26, (room - base * len(books)) / total)
    x, out, looks = (840 - base * len(books) - unit * total - 4 * (len(books) - 1)) / 2, "", [(INK, SPOT), (SPOT, INK), (PAPER, INK), ("#d9d5c8", INK)]
    for i, (name, n) in enumerate(books):
        w, h = base + unit * n, 226 + (i * 37) % 46
        bg, fg = looks[i % 4]
        top, size = 392 - h, min(28, w * .5)
        safe = "".join(c for c in name if c in LATIN)
        size = min(size, size * (h - 92) / measure(safe, size, 2.1))
        cx = x + w / 2
        out += (f'<g><title>{escape(name)}: {n} merged</title><path d="M{f(x)} {top}h{f(w)}V392h{f(-w)}z" fill="{bg}" stroke="{INK}" stroke-width="4"/>'
                f'<path d="M{f(x + 2)} {top + 14}h{f(w - 4)}M{f(x + 2)} {top + 20}h{f(w - 4)}" stroke="{fg}" stroke-width="2"/>'
                f'<g transform="translate({f(cx + size / 2)} {top + 34}) rotate(90)">{big(safe, 0, 0, size, fg, skew=0, weight=1.3)}</g>'
                f'<circle cx="{f(cx)}" cy="364" r="{f(min(17, w / 2 - 5))}" fill="{fg}"/>{say(str(n), cx, 357, 14, bg)}</g>')
        x += w + 4
    art = (f'<path d="M0 0H840V94H0Z" fill="{SPOT}"/><path d="M0 94H840" stroke="{INK}" stroke-width="5"/><path d="M0 94H840V400H0Z" fill="url(#tone)"/>'
           + big("PREVIOUS VOLUMES", 30, 30, 36, fit=470) + say(f"{total} MERGED ACROSS|{len(books)} OPEN SOURCE PROJECTS", 806, 26, 15, anchor="end")
           + out + f'<path d="M0 394H840V440H0Z" fill="{INK}"/>' + say("THICKER SPINE, MORE MERGED PULL REQUESTS", 420, 410, 14, PAPER))
    return svg(840, 440, "Shelf of merged open-source work", panel("s", [(3, 3), (837, 3), (837, 437), (3, 437)], art), screentone("tone", 13, 1.5))


def hand():
    fingers = "M122 178L66 118M140 158L112 62M168 150L170 42M194 158L224 66M210 186L270 142"
    dots = random.Random(5)
    sparks = "".join(f'<circle cx="{f(168 + math.cos(a) * r)}" cy="{f(112 + math.sin(a) * r * .62)}" r="{f(dots.uniform(2, 6))}"/>'
                     for a, r in ((dots.uniform(0, math.tau), dots.uniform(130, 200)) for _ in range(70)))
    return (f'<g class="orbit" fill="{INK}">{sparks}</g><g fill="none" stroke-linecap="round" stroke-linejoin="round">'
            f'<path d="{fingers}M140 262V210M200 262V210" stroke="{INK}" stroke-width="44"/><path d="M116 170Q168 130 218 176Q214 236 196 268H140Q122 230 116 170Z" fill="{INK}" stroke="{INK}" stroke-width="16"/>'
            f'<path d="{fingers}" stroke="{PAPER}" stroke-width="32"/><path d="M122 176Q168 142 212 180Q208 232 192 280H146Q128 230 122 176Z" fill="{PAPER}" stroke="{PAPER}" stroke-width="10"/>'
            f'<path d="M134 200Q160 184 172 214M204 194Q176 190 150 232" stroke="{INK}" stroke-width="4"/></g>'
            f'<g fill="{SPOT}" stroke="{INK}" stroke-width="3">' + "".join(f'<circle cx="{x}" cy="{y}" r="8"/>' for x, y in ((66, 118), (112, 62), (170, 42), (224, 66), (270, 142))) + "</g>"
            + caption("OPEN HAND,|OPEN GALAXY.", 254, 20, 12))


def bike():
    rng = random.Random(8)
    rain = "".join(f"M{x} {y}l-12 34" for x, y in ((rng.randrange(0, 430), rng.randrange(-20, 170)) for _ in range(46)))
    towers = "".join(f"M{x} 170V{rng.randrange(30, 120)}h34V170Z" for x in range(-8, 420, 40))
    return (f'<path d="{towers}" fill="#bdb9ac"/><path d="M0 168H412V260H0Z" fill="{INK}"/><path class="belt" d="M-40 208H460" stroke="{SPOT}" stroke-width="6" stroke-dasharray="26 14"/>'
            f'<path d="{rain}" stroke="{INK}" stroke-width="2.5"/>'
            f'<g transform="translate(0 -14)"><g stroke="{PAPER}" stroke-width="7" fill="{INK}"><circle cx="148" cy="172" r="29"/><circle cx="278" cy="172" r="29"/></g>'
            f'<g fill="none" stroke-linejoin="round" stroke-linecap="round"><path d="M148 172L178 134H238L278 172M238 134L256 106H240M178 134L212 168H236L246 134" stroke="{PAPER}" stroke-width="22"/>'
            f'<path d="M148 172L178 134H238L278 172M238 134L256 106H240M178 134L212 168H236L246 134" stroke="{INK}" stroke-width="13"/>'
            f'<path d="M176 126L206 82L246 106M182 128L214 138L204 166" stroke="{PAPER}" stroke-width="27"/><path d="M176 126L206 82L246 106M182 128L214 138L204 166" stroke="{INK}" stroke-width="18"/></g>'
            f'<circle cx="222" cy="60" r="22" fill="{SPOT}" stroke="{INK}" stroke-width="6"/><path d="M226 54h20v11h-18z" fill="{INK}"/>'
            f'<path d="M202 70Q168 62 140 80Q168 78 200 84Z" fill="{SPOT}" stroke="{INK}" stroke-width="4"/>'
            f'<path d="M118 120H40M110 146H16M106 172H52" stroke="{INK}" stroke-width="6"/></g>')


def tasks():
    row = lambda y, w: (f'<path d="M96 {y}h34v34h-34z" fill="{PAPER}" stroke="{INK}" stroke-width="5"/><path d="M150 {y + 17}h{w}" stroke="{INK}" stroke-width="11"/>')
    return (f'<path d="M0 0H412V260H0Z" fill="{SPOT}"/><path d="{rays(200, 100, 150, 500, 44, 5, .03)}" fill="{INK}"/><g transform="rotate(-5 200 110)"><path d="M78 16H346V206H78Z" fill="{INK}"/><path d="M68 6H336V196H68Z" fill="{PAPER}" stroke="{INK}" stroke-width="5"/>'
            + row(26, 150) + row(80, 110) + row(134, 136)
            + "".join(f'<path d="M100 {y + 14}L114 {y + 28}L148 {y - 16}" fill="none" stroke="{INK}" stroke-width="15"/><path d="M100 {y + 14}L114 {y + 28}L148 {y - 16}" fill="none" stroke="{SPOT}" stroke-width="7"/>' for y in (26, 80))
            + '<path class="cut" pathLength="1" stroke-dasharray="1" d="M100 148L114 162L148 118" fill="none" stroke="' + INK + '" stroke-width="15"/>'
            '<path class="cut" pathLength="1" stroke-dasharray="1" d="M100 148L114 162L148 118" fill="none" stroke="' + SPOT + '" stroke-width="7"/></g>')


QR = "0 3f95c6fe 2095f282 2ea348ba 2ebad4ba 2eb66eba 20a40882 3faaaafe 28a000 2f8434f8 37bdee2 efdf220 265d4c14 3bcd218 170a63e2 34fc1b38 1f58a7e4 b9c3558 2801ddea 25e1eae8 2f714b84 2af0d7ee 207a3e 3f8c0eb8 20a8ae26 2eb413ea 2ebdde18 2ea36ffc 2094ab54 3fb944e8 0".split()  # scans to github.com/ShivanshhhG


def qr():
    n, s = len(QR), 5.4  # the matrix carries one quiet module; the white card adds the rest
    cells = "".join(f"M{f(x * s)} {f(y * s)}h{s}v{s}h-{s}z" for y, r in enumerate(QR) for x in range(n) if int(r, 16) >> (n - 1 - x) & 1)
    return (f'<path d="M0 0H412V260H0Z" fill="url(#tone)"/><path d="M0 0H200V200H0Z" fill="#fff"/><path d="M200 0V200" stroke="{INK}" stroke-width="5"/>'
            f'<path transform="translate(17 15)" d="{cells}" fill="#000" shape-rendering="crispEdges"/>'
            + balloon("GO ON,|SCAN IT.", 308, 62, 84, 42, (214, 112), 16) + caption("IT LEADS|BACK HERE.", 244, 124, 13))


def project(name, note, art):
    band = f'<path d="M0 196H412V260H0Z" fill="{PAPER}"/><path d="M0 196H412" stroke="{INK}" stroke-width="5"/>'
    return svg(412, 260, name.title(), panel("p", [(3, 3), (409, 3), (409, 257), (3, 257)], art + band + big(name, 20, 208, 20, fit=230) + say(note, 20, 237, 11, anchor="start")
               + f'<path d="M352 216h26l-9-9m9 9l-9 9" fill="none" stroke="{INK}" stroke-width="5"/>'),
               screentone("tone", 12, 1.6), ".belt{animation:belt .4s steps(4) infinite}@keyframes belt{to{stroke-dashoffset:40}}"
               ".orbit{transform-origin:168px 112px;animation:orbit 3s steps(8) infinite alternate}@keyframes orbit{from{transform:scale(.72)}}"
               ".cut{animation:cut 4s infinite}@keyframes cut{0%,80%,100%{stroke-dashoffset:0}82%{stroke-dashoffset:1}87%{stroke-dashoffset:0}}")


def longest_streak(days):
    best = run = 0
    for d in days:
        run = run + 1 if d["contributionCount"] else 0
        best = max(best, run)
    return best


def year(data):
    """The contribution graph, printed as halftone."""
    weeks = data["calendar"]["weeks"][-53:]
    days = [d for w in weeks for d in w["contributionDays"]]
    peak = max(days, key=lambda d: d["contributionCount"])
    top = max(peak["contributionCount"], 1)
    step, dots, mark = 780 / len(weeks), "", (0, 0)
    for i, w in enumerate(weeks):
        for d in w["contributionDays"]:
            n = d["contributionCount"]
            x, y = 30 + step * (i + .5), 128 + ((date.fromisoformat(d["date"]).weekday() + 1) % 7) * 18
            r = 1.3 if not n else 3 + 7.4 * math.sqrt(n / top)
            if d is peak:
                mark = (x, y)
            dots += f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}"><title>{d["date"]}: {n}</title></circle>'
    when = date.fromisoformat(peak["date"])
    stat = lambda x, n, t: big(f"{n}", x, 284, 44, SPOT, INK, 6) + say(t, x + measure(str(n), 44, 2.2) + 26, 288, 14, anchor="start")
    art = (big("EVERY DOT IS A DAY", 30, 30, 36, fit=440)
           + balloon(f"BIGGEST DAY: {top}|{when.day} {when:%b} {when.year}", 690, 58, 126, 40, (round(mark[0]), round(mark[1]) - 13), 14)
           + f'<g fill="{INK}">{dots}</g>'
           + f'<circle cx="{f(mark[0])}" cy="{f(mark[1])}" r="11" fill="{SPOT}" stroke="{INK}" stroke-width="3"/>'
           + stat(34, data["calendar"]["totalContributions"], "CONTRIBUTIONS|IN THE PAST YEAR") + stat(470, longest_streak(days), "DAYS, THE|LONGEST STREAK"))
    return svg(840, 354, "A year of contributions as halftone dots", panel("y", [(3, 3), (837, 3), (837, 351), (3, 351)], art))


def ending():
    art = (f'<path d="{rays(200, 130, 100, 900, 60, 12, .02)}" fill="#333330"/><circle cx="170" cy="130" r="112" fill="{SPOT}"/>' + figure(36, 6, .92)
           + big("TO BE CONTINUED", 330, 52, 44, PAPER, fit=470) + caption("NEXT CHAPTER: YOUR TEAM?|OPEN TO SOFTWARE ENGINEERING INTERNSHIPS", 330, 134, 14, SPOT))
    return svg(840, 250, "To be continued", panel("z", [(3, 3), (837, 3), (837, 247), (3, 247)], art, INK))


def button(text, bg, fg):
    return svg(412, 84, text.title(), f'<path d="M3 3H409V81H3Z" fill="{bg}" stroke="{INK}" stroke-width="6"/>' + big(text, 202, 28, 28, fg, anchor="middle")
               + f'<path d="M352 42h30l-10-10m10 10l-10 10" fill="none" stroke="{fg}" stroke-width="5"/>')


def main():
    if "--cached" in sys.argv:
        data = json.loads(Path(sys.argv[sys.argv.index("--cached") + 1]).read_text())
    else:
        data = fetch()
    if "--save" in sys.argv:
        Path(sys.argv[sys.argv.index("--save") + 1]).write_text(json.dumps(data))
    strips = {"cover": cover(data), "story": story(), "shelf": shelf(data), "year": year(data), "ending": ending(),
              "motion-via": project("MOTION VIA", "3D PARTICLES YOU STEER BY HAND", hand()),
              "mini-boto": project("MINI BOTO", "BIKES, ACID RAIN, ONE FINAL BOSS", bike()),
              "taskflow": project("TASKFLOW", "A TO-DO LIST THAT GETS DONE", tasks()),
              "qr": project("QR GENERATOR", "TYPE IT, SIZE IT, DOWNLOAD IT", qr()),
              "linkedin": button("LINKEDIN", SPOT, INK), "email": button("EMAIL ME", PAPER, INK)}
    for name, art in strips.items():
        (ASSETS / f"{name}.svg").write_text(art, encoding="utf-8")
    print(f"Inked {len(strips)} strips: chapter {data['merged']}, {len(shelf_books(data['repos']))} volumes")


if __name__ == "__main__":
    main()
