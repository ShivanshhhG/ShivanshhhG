"""Hand-drawn lettering and inking tools for the manga README.

Every letter is a pen stroke on a small grid (cap height 6 units), so the
artwork needs no font files and looks the same on every device.
"""

import math
import random
import re

INK, PAPER, SPOT = "#121212", "#fffdf6", "#ffc219"

# glyph: (advance width, strokes)
LATIN = {
    "A": (4, "M0 6L2 0L4 6M.8 4H3.2"),
    "B": (3.9, "M0 3H2.3Q3.6 3 3.6 1.5Q3.6 0 2.3 0H0V6H2.5Q3.9 6 3.9 4.5Q3.9 3 2.3 3"),
    "C": (3.8, "M3.8 1.1Q3.3 0 2.1 0Q0 0 0 3Q0 6 2.1 6Q3.3 6 3.8 4.9"),
    "D": (4, "M0 0V6H1.8Q4 6 4 3Q4 0 1.8 0Z"),
    "E": (3.2, "M3.2 0H0V6H3.2M0 3H2.7"),
    "F": (3.2, "M3.2 0H0V6M0 3H2.7"),
    "G": (4, "M3.9 1.1Q3.3 0 2.1 0Q0 0 0 3Q0 6 2.1 6Q4 6 4 3.3H2.3"),
    "H": (3.8, "M0 0V6M3.8 0V6M0 3H3.8"),
    "I": (0, "M0 0V6"),
    "J": (2.8, "M2.8 0V4.4Q2.8 6 1.4 6Q0 6 0 4.6"),
    "K": (3.8, "M0 0V6M3.6 0L0 3.5M1.2 2.4L3.8 6"),
    "L": (3, "M0 0V6H3"),
    "M": (4.8, "M0 6V0L2.4 3.8L4.8 0V6"),
    "N": (3.9, "M0 6V0L3.9 6V0"),
    "O": (4.2, "M2.1 0Q0 0 0 3Q0 6 2.1 6Q4.2 6 4.2 3Q4.2 0 2.1 0Z"),
    "P": (3.7, "M0 6V0H2.2Q3.7 0 3.7 1.7Q3.7 3.4 2.2 3.4H0"),
    "Q": (4.2, "M2.1 0Q0 0 0 3Q0 6 2.1 6Q4.2 6 4.2 3Q4.2 0 2.1 0ZM2.6 4.2L4.4 6.5"),
    "R": (3.8, "M0 6V0H2.2Q3.7 0 3.7 1.7Q3.7 3.4 2.2 3.4H0M1.9 3.4L3.8 6"),
    "S": (3.7, "M3.6 1Q3.2 0 1.9 0Q.1 0 .1 1.5Q.1 2.7 1.9 3Q3.7 3.3 3.7 4.5Q3.7 6 1.9 6Q.5 6 0 4.9"),
    "T": (3.8, "M0 0H3.8M1.9 0V6"),
    "U": (3.9, "M0 0V3.8Q0 6 1.95 6Q3.9 6 3.9 3.8V0"),
    "V": (4, "M0 0L2 6L4 0"),
    "W": (5.4, "M0 0L1.3 6L2.7 1.6L4.1 6L5.4 0"),
    "X": (3.8, "M0 0L3.8 6M3.8 0L0 6"),
    "Y": (3.8, "M0 0L1.9 3.2L3.8 0M1.9 3.2V6"),
    "Z": (3.7, "M0 0H3.7L0 6H3.7"),
    "0": (3.8, "M1.9 0Q0 0 0 3Q0 6 1.9 6Q3.8 6 3.8 3Q3.8 0 1.9 0Z"),
    "1": (1.4, "M0 1.3L1.4 0V6"),
    "2": (3.8, "M.1 1.5Q.3 0 2 0Q3.7 0 3.7 1.7Q3.7 2.9 0 6H3.8"),
    "3": (3.8, "M.2 .9Q.8 0 2 0Q3.6 0 3.6 1.5Q3.6 2.9 1.6 2.9Q3.8 2.9 3.8 4.5Q3.8 6 1.9 6Q.5 6 0 5"),
    "4": (3.9, "M3 6V0L0 4.2H3.9"),
    "5": (3.8, "M3.6 0H.5L.3 2.7Q1 2.2 2 2.2Q3.8 2.2 3.8 4.1Q3.8 6 1.9 6Q.5 6 0 5"),
    "6": (3.9, "M3.5 .7Q3 0 2.2 0Q0 0 0 3.6Q0 6 2 6Q3.9 6 3.9 4.2Q3.9 2.5 2.2 2.5Q.6 2.5 0 3.8"),
    "7": (3.7, "M0 0H3.7L1.3 6"),
    "8": (3.9, "M2 2.9Q.3 2.9 .3 1.45Q.3 0 2 0Q3.6 0 3.6 1.45Q3.6 2.9 2 2.9Q0 2.9 0 4.45Q0 6 2 6Q3.9 6 3.9 4.45Q3.9 2.9 2 2.9Z"),
    "9": (3.9, "M.4 5.3Q.9 6 1.7 6Q3.9 6 3.9 2.4Q3.9 0 1.9 0Q0 0 0 1.8Q0 3.5 1.7 3.5Q3.3 3.5 3.9 2.2"),
    ".": (0, "M0 5.8V6"), ",": (.3, "M.3 5.7L0 6.9"), "!": (0, "M0 0V3.9M0 5.8V6"),
    "?": (3.4, "M0 1.2Q.3 0 1.8 0Q3.4 0 3.4 1.5Q3.4 2.6 1.7 3.2V4M1.7 5.8V6"),
    "'": (0, "M0 0V1.4"), "-": (2, "M0 3.2H2"), "/": (2.4, "M0 6.6L2.4 -.6"),
    ":": (0, "M0 1.8V2M0 5V5.2"), "+": (3, "M0 3.2H3M1.5 1.7V4.7"),
    "#": (4, "M1.5 .4L.8 5.6M3.2 .4L2.5 5.6M.3 2H4M0 4H3.7"), "_": (3, "M0 6.4H3"),
}

# Devanagari hangs from the headline at y=0. Drawn as whole words.
HINDI = {
    # शिवांश
    "shivansh": (25.4, "M-.6 0H26M0 .2V6M0 0Q.2 -2.7 3.2 -2.7Q6.4 -2.7 6.8 0"
                 "M2 2.4Q2 1.4 3.3 1.4Q4.8 1.4 4.8 2.6Q4.8 3.7 2.9 4M1.8 3.8L4.9 6.1M6.8 .2V6"
                 "M12.1 .2V6M12.1 2.2Q8.8 1.8 8.8 3.7Q8.8 5.2 10.3 5.2Q11.6 5.2 12.1 3.8"
                 "M14.7 .2V6M14.6 -2.5V-2.4"
                 "M17.8 2.4Q17.8 1.4 19.1 1.4Q20.6 1.4 20.6 2.6Q20.6 3.7 18.7 4M17.6 3.8L20.7 6.1M22.6 .2V6"),
    # धड़ाम!
    "dhadaam": (21, "M3 0H18.4M4.4 .2V6M1.7 1.6Q1.7 .4 .8 .4Q-.3 .5 0 1.6Q.3 2.6 1.9 2.7Q-.2 2.9 -.2 4.1Q0 5.4 1.8 5.3Q3.4 5.2 4.4 3.9"
                "M8.4 .2V1.4Q6.4 1.3 6.4 2.4Q6.4 3.4 8.1 3.3Q9.9 3.3 9.9 4.6Q9.9 5.9 8.3 5.9Q6.9 5.9 6.3 4.8M8.1 7.9V8"
                "M12 .2V6M14.9 .2V3.7H17.6M14.9 3.7L14 4.3L15 5.2L15.2 3.7M17.6 .2V6M20.6 -.6V3.8M20.6 5.8V6"),
    # ठप!
    "thapp": (12.2, "M-.6 0H9.8M2 .2V1.5Q-.3 1.5 -.3 3.7Q-.3 6 2 6Q4.3 6 4.3 3.7Q4.3 1.5 2 1.5"
              "M5.9 .2V2.3Q5.9 4 7.5 4H9.1M9.1 .2V6M12 -.6V3.8M12 5.8V6"),
}
_TOKEN = re.compile(r"[MLHVQZ]|-?\d*\.?\d+")


def f(v):
    return f"{v:.1f}".rstrip("0").rstrip(".")


def place(d, x, y, s, skew=0.0, turn=0.0):
    """Move a glyph's strokes to absolute coordinates."""
    out, cmd, nums, cx, cy = [], "", [], 0.0, 0.0
    c, n = math.cos(turn), math.sin(turn)

    def at(u, v):
        u += (6 - v) * skew
        return f"{f(x + s * (u * c - v * n))} {f(y + s * (u * n + v * c))}"

    for t in _TOKEN.findall(d):
        if t.isalpha():
            cmd = t
            if t == "Z":
                out.append("Z")
            continue
        nums.append(float(t))
        if len(nums) < {"M": 2, "L": 2, "H": 1, "V": 1, "Q": 4}[cmd]:
            continue
        if cmd == "H":
            cx = nums[0]
        elif cmd == "V":
            cy = nums[0]
        else:
            cx, cy = nums[-2:]
        if cmd == "Q":
            out.append(f"Q{at(nums[0], nums[1])} {at(cx, cy)}")
        else:
            out.append(("M" if cmd == "M" else "L") + at(cx, cy))
        nums = []
    return "".join(out)


def measure(text, size, gap=1.75):
    s = size / 6
    return s * (sum(2.2 if c == " " else LATIN[c][0] + gap for c in text) - gap)


def layers(d, w, fill, edge, edge_w, cap, join):
    out = ""
    if edge:
        out = f'<path d="{d}" stroke="{edge}" stroke-width="{f(w + edge_w * 2)}"/>'
    out += f'<path d="{d}" stroke="{fill}" stroke-width="{f(w)}"/>'
    return f'<g fill="none" stroke-linecap="{cap}" stroke-linejoin="{join}" stroke-miterlimit="3">{out}</g>'


def big(text, x, y, size, fill=INK, edge=None, edge_w=6, weight=1.45, skew=.12, anchor="start", fit=None):
    """Display lettering: heavy, slanted, square-cut. y is the top of the caps."""
    gap = weight + .75
    if fit:
        size = min(size, size * fit / measure(text, size, gap))
    s, wide = size / 6, measure(text, size, gap)
    x -= {"start": 0, "middle": wide / 2, "end": wide}[anchor]
    d = ""
    for c in text:
        if c == " ":
            x += 2.2 * s
            continue
        d += place(LATIN[c][1], x, y, s, skew)
        x += (LATIN[c][0] + gap) * s
    return layers(d, weight * s, fill, edge, edge_w, "square", "miter")


def hindi(word, x, y, size, fill=PAPER, edge=INK, edge_w=8, weight=1.1, skew=.1):
    s = size / 6
    return layers(place(HINDI[word][1], x, y, s, skew), weight * s, fill, edge, edge_w, "square", "miter")


def say(text, x, y, size=17, fill=INK, anchor="middle", lead=1.62, weight=.82):
    """Hand lettering for balloons and captions. '|' breaks lines."""
    rng, d, s = random.Random(text), "", size / 6
    for i, line in enumerate(text.upper().split("|")):
        wide = measure(line, size)
        cx = x - {"start": 0, "middle": wide / 2, "end": wide}[anchor]
        for c in line:
            if c == " ":
                cx += 2.2 * s
                continue
            d += place(LATIN[c][1], cx, y + i * size * lead + rng.uniform(-.5, .5), s, .05, rng.uniform(-.035, .035))
            cx += (LATIN[c][0] + 1.75) * s
    return layers(d, weight * s, fill, None, 0, "round", "round")


def caption(text, x, y, size=17, fill=PAPER, ink=INK, pad=13):
    """Narration box sized to its text."""
    lines = text.upper().split("|")
    w = max(measure(t, size) for t in lines) + pad * 2
    h = size * (1 + 1.62 * (len(lines) - 1)) + pad * 2
    return (f'<path d="M{f(x)} {f(y)}h{f(w)}v{f(h)}h{f(-w)}z" fill="{fill}" stroke="{INK}" stroke-width="3.5"/>'
            + say(text, x + pad, y + pad, size, ink, "start"))


def balloon(text, cx, cy, rx, ry, tail, size=17):
    n = len(text.split("|"))
    top = cy - (size * (1 + 1.62 * (n - 1))) / 2
    a = math.atan2(tail[1] - cy, tail[0] - cx)
    p = [(cx + rx * .95 * math.cos(a + o), cy + ry * .95 * math.sin(a + o)) for o in (-.2, .2)]
    tip = f"M{f(p[0][0])} {f(p[0][1])}L{tail[0]} {tail[1]}L{f(p[1][0])} {f(p[1][1])}"
    return (f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{PAPER}" stroke="{INK}" stroke-width="4"/>'
            f'<path d="{tip}" fill="{PAPER}" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>'
            f'<ellipse cx="{cx}" cy="{cy}" rx="{rx - 2}" ry="{ry - 2}" fill="{PAPER}"/>' + say(text, cx, top, size))


def rays(cx, cy, inner, outer, n, seed, width=.028, squash=.75):
    """Focus lines: ink wedges that converge on a point."""
    rng, d = random.Random(seed), ""
    for i in range(n):
        a = (i + rng.uniform(-.35, .35)) / n * math.tau
        w, r = width * rng.uniform(.25, 1), inner * rng.uniform(.9, 1.5)
        d += (f"M{f(cx + r * math.cos(a))} {f(cy + r * squash * math.sin(a))}"
              f"L{f(cx + outer * math.cos(a - w))} {f(cy + outer * math.sin(a - w))}"
              f"L{f(cx + outer * math.cos(a + w))} {f(cy + outer * math.sin(a + w))}Z")
    return d


def boil(make, fill=INK):
    """Two drawings swapped on twos, the way hand-drawn animation shimmers."""
    return f'<path class="b1" d="{make(1)}" fill="{fill}"/><path class="b2" d="{make(2)}" fill="{fill}"/>'


def spikes(cx, cy, rx, ry, n, seed, depth=.72):
    rng, pts = random.Random(seed), []
    for i in range(n * 2):
        a, k = i / (n * 2) * math.tau, rng.uniform(.92, 1.12) if i % 2 == 0 else depth
        pts.append(f"{f(cx + rx * k * math.cos(a))} {f(cy + ry * k * math.sin(a))}")
    return "M" + "L".join(pts) + "Z"


def screentone(name, gap, r, color=INK):
    return (f'<pattern id="{name}" width="{gap}" height="{gap}" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
            f'<circle cx="{gap / 2}" cy="{gap / 2}" r="{r}" fill="{color}"/></pattern>')


def panel(name, points, art, fill=PAPER):
    """A clipped comic panel with an ink border; gutters stay transparent."""
    p = "M" + "L".join(f"{x} {y}" for x, y in points) + "Z"
    return (f'<clipPath id="{name}"><path d="{p}"/></clipPath><g clip-path="url(#{name})">'
            f'<path d="{p}" fill="{fill}"/>{art}</g>'
            f'<path d="{p}" fill="none" stroke="{INK}" stroke-width="6" stroke-linejoin="miter"/>')


CSS = """.b2{opacity:0}
@media(prefers-reduced-motion:no-preference){
.b1{animation:tick .5s steps(1) infinite}.b2{animation:tick .5s steps(1) -.25s infinite}
@keyframes tick{0%{opacity:1}50%,100%{opacity:0}}
.slam{animation:slam 5s infinite;transform-box:fill-box;transform-origin:center}
@keyframes slam{0%,86%,100%{transform:none}88%{transform:scale(1.13) rotate(-2deg)}91%{transform:scale(.97)}94%{transform:scale(1.03)}}
.bob{animation:bob 1.6s steps(4) infinite alternate}@keyframes bob{to{transform:translateY(-9px)}}
/*extra*/}"""


def svg(w, h, title, art, defs="", css=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">'
            f"<title>{title}</title><style>{CSS.replace("/*extra*/", css)}</style><defs>{defs}</defs>{art}</svg>\n")
