"""Draw the README's hero: a pixel-art skyline of the last year on GitHub.

Each building is a week and each window is a day. Busier weeks are taller, and
busier days have brighter windows. Writes skyline-dark.svg and skyline-light.svg.

Usage: python3 scripts/skyline.py <contribution-svg: path or URL> <output-dir>
The input is the graphic that the "Generate Snake Animation" workflow publishes.
"""
import math
import random
import re
import sys
import urllib.request
from collections import defaultdict
from pathlib import Path

W, H = 320, 168
BASE = 122          # where the town meets the river
SHORE = 139         # where the river meets the rooftop
NAME = "Rajatjyoti Biswas"
LEAD = "building "
LINES = ["local AI agents", "retrieval pipelines", "API security tools"]

# 7 px wide rows of Departure Mono (SIL Open Font License), one byte per row.
GLYPHS = {
    ' ': "00000000000000000000",
    '>': "00100804020408100000",
    'A': "081422223e2222220000",
    'B': "3c22223c2222223c0000",
    'I': "3e0808080808083e0000",
    'P': "3c2222223c2020200000",
    'R': "3c2222223c2422220000",
    'a': "00001c021e22261a0000",
    'b': "20202c322222322c0000",
    'c': "00001c222020221c0000",
    'd': "02021a262222261a0000",
    'e': "00001c223e20221c0000",
    'g': "00001a262222261a021c",
    'i': "080038080808083e0000",
    'j': "04001c04040404042418",
    'l': "380808080808083e0000",
    'n': "00002c32222222220000",
    'o': "00001c222222221c0000",
    'p': "00002c322222322c2020",
    'r': "000036181010103c0000",
    's': "00001c221c02221c0000",
    't': "10103e101010120c0000",
    'u': "000022222222261a0000",
    'v': "00002222221414080000",
    'w': "00002a2a2a2a2a160000",
    'y': "00002222221414080830",
}

THEMES = {
    "dark": {
        "sky": ["#06131b", "#081a24", "#0b232e", "#0f2e39", "#153b45", "#1e4b52", "#2b5e60", "#3b7370"],
        "far": "#24495a", "farshade": "#1a3947", "snow": "#b9dcdb", "snowshade": "#6d9aa5",
        "hills": ["#16343d", "#10272f"], "trees": "#0a1b21",
        "walls": ["#1d3139", "#22383f", "#192b33"], "roof": "#2e4a50", "dark": "#0f1e25",
        "lights": ["#a8713a", "#dc9c48", "#f9c566", "#fff0b8"], "gold": "#ffcf6b",
        "water": "#0b222b", "ripple": "#1f4a52",
        "roofTop": "#0c171c", "floor": "#080f13", "edge": "#24404a",
        "name": "#eafff6", "nameShade": "#123039", "line": "#a5ecd0", "lead": "#8fb5b0",
    },
    "light": {
        "sky": ["#5f97ad", "#7bacb7", "#9bc0bd", "#bfd2be", "#e0dcb8", "#f4d6a2", "#f8bd8a", "#f39c78"],
        "far": "#9893ab", "farshade": "#7f7b98", "snow": "#fff3e4", "snowshade": "#d9b9b4",
        "hills": ["#6f6f8d", "#50587a"], "trees": "#2c3c55",
        "walls": ["#46506f", "#515a79", "#3d4765"], "roof": "#6a7090", "dark": "#2b3450",
        "lights": ["#e39a55", "#f8bb5e", "#ffdc82", "#fff6cf"], "gold": "#ffe08a",
        "water": "#58789a", "ripple": "#e6b79d",
        "roofTop": "#26324a", "floor": "#1b2539", "edge": "#5b6a8c",
        "name": "#10303c", "nameShade": "#c9dcd0", "line": "#0d4a50", "lead": "#24525c",
    },
}


def read_weeks(source: str) -> list[list[int]]:
    """Return the year as weeks of up to seven activity levels (0 to 4)."""
    if source.startswith("https://"):
        svg = urllib.request.urlopen(source, timeout=20).read().decode("utf-8")
    else:
        svg = Path(source).read_text(encoding="utf-8")
    level = {c: int(n) for c, n in re.findall(r"\.c\.(c[0-9a-z]+)\{fill:var\(--c(\d)\)", svg)}
    weeks = defaultdict(dict)
    for cls, x, y in re.findall(r'<rect class="c ?([^"]*)" x="(\d+)" y="(\d+)"', svg):
        weeks[int(x)][int(y)] = level.get(cls, 0)
    if len(weeks) < 50:
        raise SystemExit(f"Expected about 53 weeks of activity, found {len(weeks)}")
    return [[weeks[x][y] for y in sorted(weeks[x])] for x in sorted(weeks)][-53:]


def mix(a: str, b: str, t: float) -> str:
    pa, pb = (tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in (a, b))
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(pa, pb))


class Layer:
    """A sparse pixel grid that turns into one SVG path per colour."""

    def __init__(self):
        self.px = {}

    def put(self, x, y, c):
        if 0 <= x < W and 0 <= y < H:
            self.px[x, y] = c

    def box(self, x, y, w, h, c):
        for j in range(y, y + h):
            for i in range(x, x + w):
                self.put(i, j, c)

    def art(self, x, y, rows, colours):
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch in colours:
                    self.put(x + i, y + j, colours[ch])

    def text(self, x, y, s, c, scale=1):
        for n, ch in enumerate(s):
            for j, bits in enumerate(bytes.fromhex(GLYPHS[ch])):
                for i in range(7):
                    if bits >> (6 - i) & 1:
                        self.box(x + (n * 7 + i) * scale, y + j * scale, scale, scale, c)

    def svg(self) -> str:
        left, paths = dict(self.px), defaultdict(list)
        for (x, y) in sorted(self.px, key=lambda p: (p[1], p[0])):
            if (x, y) not in left:
                continue
            c, w, h = left[x, y], 1, 1
            while left.get((x + w, y)) == c:
                w += 1
            while all(left.get((x + i, y + h)) == c for i in range(w)):
                h += 1
            for j in range(h):
                for i in range(w):
                    del left[x + i, y + j]
            paths[c].append(f"M{x} {y}h{w}v{h}h-{w}z")
        return "".join(f'<path fill="{c}" d="{"".join(d)}"/>' for c, d in paths.items())


def ridge(rng, low, high, rough, step):
    """Midpoint-displaced mountain line: one height per column."""
    span = 512  # a power of two wider than the picture, so it always halves evenly
    pts = {0: rng.uniform(low, high), span: rng.uniform(low, high)}
    size, amp = span, (high - low) * rough
    while size > step:
        half = size // 2
        for x in range(half, span, size):
            pts[x] = (pts[x - half] + pts[x + half]) / 2 + rng.uniform(-amp, amp)
        size, amp = half, amp * 0.56
    keys = sorted(pts)
    line = []
    for a, b in zip(keys, keys[1:]):
        line += [pts[a] + (pts[b] - pts[a]) * (x - a) / (b - a) for x in range(a, b)]
    return [round(min(max(v, low), high + 8)) for v in line[:W]]


def sky(bg, t):
    bands, top = t["sky"], 0
    edges = [0, 22, 42, 58, 72, 84, 95, 105, BASE]
    for n, c in enumerate(bands):
        bg.box(0, edges[n], W, edges[n + 1] - edges[n], c)
        if n:  # two dithered rows soften each step
            for x in range(W):
                if x % 2 == 0:
                    bg.put(x, edges[n] - 1, c)
                if x % 4 == 1:
                    bg.put(x, edges[n] - 3, c)
                if x % 4 == 3:
                    bg.put(x, edges[n] + 1, bands[n - 1])


# Peaks as (x, y, slope). The tall trio is Trikuta, the three-peaked hill above Jammu.
PEAKS = [
    (6, 69, 0.66), (34, 78, 0.8), (60, 68, 0.72),
    (91, 62, 0.95), (112, 54, 1.05), (134, 60, 0.95),
    (164, 76, 0.7), (190, 67, 0.72), (220, 75, 0.7), (284, 65, 0.72), (312, 58, 0.8),
]


def mountains(bg, t):
    rng = random.Random(41)
    rough = ridge(rng, 0, 6, 0.9, 2)
    wobble = ridge(rng, 0, 8, 0.9, 2)
    spine = ridge(rng, 0, 10, 0.8, 2)
    for x in range(W):
        top, px, py = min((py + abs(x - px) * sl, px, py) for px, py, sl in PEAKS)
        top = round(top + (rough[x] - 3) * 0.5 * min(1, abs(x - px) / 4))
        for y in range(max(top, 53), BASE):
            # each face is split by a wandering ridge line: lit on the left, shaded on the right
            shaded = x > px + (spine[(y * 5 + px) % W] - 5) * 0.5 + (y - py) * 0.12
            snowline = 66 + (py - 54) * 0.55 + wobble[(x * 3) % W] - (4 if shaded else 0)
            if y < snowline:
                bg.put(x, y, t["snowshade"] if shaded else t["snow"])
            else:
                bg.put(x, y, t["farshade"] if shaded else t["far"])
    for c, low, high in ((t["hills"][0], 88, 98), (t["hills"][1], 97, 107)):
        for x, top in enumerate(ridge(rng, low, high, 0.6, 8)):
            for y in range(top + (x % 3 == 0), BASE):
                bg.put(x, y, c)


def town(bg, t, weeks):
    """Draw the buildings; return the lit windows as one layer per week."""
    lit, best = [], max(range(len(weeks)), key=lambda i: sum(weeks[i]))
    for n, days in enumerate(weeks):
        x, total = 1 + n * 6, sum(days)
        rng = random.Random(n * 7 + 3)
        h = 15 + round(total * 2.6) + rng.choice((0, 1, 2))
        top, wall = BASE - min(h, 46), t["walls"][n % 3]
        bg.box(x, top, 6, BASE - top, wall)
        bg.box(x + 5, top, 1, BASE - top, mix(wall, t["dark"], 0.55))
        bg.box(x, top, 6, 1, t["roof"])
        if n == best:  # the busiest week gets a temple spire
            for j, (off, w) in enumerate(((0, 6), (0, 6), (1, 4), (1, 4), (1, 4), (2, 2), (2, 2), (2, 2))):
                bg.box(x + off, top - 1 - j, w, 1, t["roof"] if j % 2 else wall)
            bg.box(x + 2, top - 11, 2, 2, t["gold"])
            bg.box(x + 2, top - 15, 1, 4, t["gold"])
            bg.art(x + 3, top - 15, ["ff", "f"], {"f": "#e2573f"})
        else:
            kind = rng.randrange(6)
            if kind == 0:
                bg.box(x + 1, top - 3, 3, 2, t["roof"]); bg.put(x + 1, top - 1, t["roof"]); bg.put(x + 3, top - 1, t["roof"])
            elif kind == 1:
                bg.box(x + 4, top - 5, 1, 5, t["roof"]); bg.box(x + 3, top - 4, 3, 1, t["roof"])
            elif kind == 2:
                bg.box(x + 1, top - 1, 4, 1, t["roof"]); bg.box(x + 2, top - 2, 2, 1, t["roof"])
        glow, pitch = Layer(), max(3, (BASE - top - 2) // 4)
        for d, lv in enumerate(days):
            wx, wy = x + 1 + (d % 2) * 2, top + 2 + (d // 2) * pitch
            bg.box(wx, wy, 1, 2, t["dark"])
            if lv:
                glow.box(wx, wy, 1, 2, t["lights"][lv - 1])
        lit.append(glow)
    rng = random.Random(9)
    for x in range(0, W, 3):  # deodars along the bank
        tall = rng.choice((0, 0, 0, 2, 3, 4))
        for j in range(tall):
            bg.box(x - j // 2, BASE - tall + j, 1 + j // 2 * 2, 1, t["trees"])
    bg.box(0, BASE - 1, W, 1, t["trees"])
    return lit


def river(bg, t, lit):
    """Mirror the town, and its lights, in the water."""
    for y in range(BASE, SHORE):
        depth = y - BASE
        for x in range(W):
            shift = (depth % 3 == 1) - (depth % 4 == 2)
            src = bg.px.get((min(max(x + shift, 0), W - 1), BASE - 2 - round(depth * 2.1)), t["water"])
            bg.put(x, y, mix(src, t["water"], 0.55 + depth * 0.02))
    for glow in lit:
        for (x, y), c in list(glow.px.items()):
            ry = BASE + round((BASE - 2 - y) / 2.1)
            if BASE <= ry < SHORE:
                glow.put(x + (ry % 3 == 1) - (ry % 4 == 2), ry, mix(c, t["water"], 0.35))
    rng = random.Random(5)
    for _ in range(46):
        bg.box(rng.randrange(W), rng.randrange(BASE + 2, SHORE), rng.randrange(3, 10), 1, t["ripple"])


CODER = [
    "......hhhhhh......",
    ".....hhhhhhhh.....",
    "....hhhhhhhhhb....",
    "....hhHHhhhhhb....",
    "....hHHhhhhhhb....",
    "....hHhhhhhhhb....",
    "....hhhhhhhhhb....",
    ".....hhhhhhhb.....",
    "....rrhhhhhrr.....",
    "..rrrrrrrrrrrrb...",
    ".rrRRrrrrrrrrrrb..",
    ".rRRrrrrrdrrrrrb..",
    "rrRrrrrrrdrrrrrrb.",
    "rrRrrrrrrdrrrrrrb.",
    "rrrrrrrrrdrrrrrrrb",
    "rrrdrrrrrdrrrrdrrb",
    "rrrdrrrrrdrrrrdrrr",
    "rrrdccccccccccdrrr",
    ".rrcCCCCCCCCCCcrr.",
    "...cCccccccccCc...",
    "...cCccccccccCc...",
    "...cCCCCCCCCCCc...",
    "...cccccccccccc...",
    "........cc........",
    "........cc........",
    "......cccccc......",
    ".....cc.cc.cc.....",
]
CAT = [
    ".k..k...",
    ".kkkk...",
    ".kkkk...",
    "..kkk...",
    "..kkkk..",
    ".kkkkkk.",
    ".kkkkkk.",
    ".kkkkkk.",
    ".kkkkkk.",
]


def rooftop(fg, t):
    fg.box(0, SHORE, W, 2, t["edge"])
    fg.box(0, SHORE + 2, W, 14, t["roofTop"])
    fg.box(0, SHORE + 16, W, H - SHORE - 16, t["floor"])
    for x in range(0, W, 16):  # brick courses
        fg.box(x, SHORE + 6, 15, 1, mix(t["roofTop"], t["edge"], 0.35))
        fg.box(x + 8, SHORE + 11, 15, 1, mix(t["roofTop"], t["edge"], 0.25))
    fg.art(44, SHORE - 9, CAT, {"k": "#05090b" if t is THEMES["dark"] else "#141b2b"})
    for x, tall in ((14, 11), (25, 7)):
        for j in range(tall):
            reach = 2 + (j * 7 % 3)
            fg.box(x + 3 - reach, 158 - tall + j, reach * 2 + 1, 1, "#2f6b52" if j % 2 else "#3f8a68")
        fg.box(x, 158, 7, 1, "#c4683f")
        fg.box(x + 1, 159, 5, 5, "#9c4c2c")
    # desk, monitor, mug
    wood, steel = "#5b3a2a", "#8d9a92"
    fg.box(198, 155, 84, 3, wood)
    fg.box(198, 155, 84, 1, "#8a5a3c")
    fg.box(202, 158, 3, 10, "#3d271d")
    fg.box(275, 158, 3, 10, "#3d271d")
    fg.box(226, 125, 42, 28, "#b9b9a4")
    fg.box(226, 125, 42, 1, "#dcdcc6")
    fg.box(267, 126, 1, 27, "#85867a")
    fg.box(226, 152, 42, 1, "#85867a")
    fg.box(238, 153, 18, 2, steel)
    fg.box(229, 128, 36, 21, "#0b2fb5")
    fg.box(230, 128, 34, 21, "#1746e0")
    fg.box(261, 150, 2, 1, "#7ef0a8")
    fg.art(272, 148, ["mmmm.", "mmmmm", "mmmm.m"[:5], "mmmmm", "mmmm.", "mmmm.", "mmmm."], {"m": "#d9ebe4"})


def coder(fg, t):
    fg.art(205, 138, CODER, {
        "h": "#a8322a", "H": "#d9574a", "r": "#b93a30", "R": "#e0675a", "d": "#7c231e",
        "b": "#6ea8ff", "c": "#1a2226", "C": "#36454b",
    })


def glow(cx, cy, rx, ry) -> str:
    """A stepped ellipse of light as one path."""
    rows = []
    for y in range(-ry, ry + 1, 2):
        w = round(rx * math.sqrt(max(0, 1 - (y / ry) ** 2)) / 2) * 2
        if w:
            rows.append(f"M{cx - w} {cy + y}h{2 * w}v2h-{2 * w}z")
    return f'<path fill="#6ea8ff" opacity=".09" d="{"".join(rows)}"/>'


def screen_lines() -> str:
    """Code scrolling up the monitor: two copies of one block, for a seamless loop."""
    rng, block = random.Random(12), []
    for n in range(10):
        indent = rng.choice((0, 0, 3, 3, 6))
        block.append((indent, rng.randrange(6, 15), rng.randrange(3, 9), rng.choice(("#eaf4ff", "#8fe3c0", "#ffcf6b"))))
    out = []
    for copy in range(2):
        for n, (i, a, b, c) in enumerate(block):
            y = 129 + (n + copy * 10) * 3
            out.append(f'<path fill="{c}" d="M{232 + i} {y}h{a}v1h-{a}z"/><path fill="#9dc1ff" d="M{234 + i + a} {y}h{b}v1h-{b}z"/>')
    return "".join(out)


def typed(t) -> tuple[str, str]:
    """The line under the name, typed one letter at a time. Returns (markup, css)."""
    x0, y0, slot, cycle = 18 + len(LEAD) * 7, 40, 5.0, 15.0
    body, stops = [], []
    for p, line in enumerate(LINES):
        body.append(f'<g class="p{" first" if p == 0 else ""}" style="animation-delay:{p * slot:.0f}s">')
        for n, ch in enumerate(line):
            if ch == " ":
                continue
            g = Layer()
            g.text(x0 + n * 7, y0, ch, t["line"])
            body.append(f'<g class="k" style="animation-delay:{p * slot + n * 0.07:.2f}s">{g.svg()}</g>')
        body.append("</g>")
        start, typed_at = p * slot / cycle * 100, (p * slot + len(line) * 0.07) / cycle * 100
        stops.append(f"{start:.2f}%{{transform:translateX(0);animation-timing-function:steps({len(line)})}}"
                     f"{typed_at:.2f}%{{transform:translateX({len(line) * 7}px);animation-timing-function:step-end}}")
    body.append(f'<g class="cur"><path class="blink" fill="{t["line"]}" d="M{x0 + 1} {y0}h5v9h-5z"/></g>')
    css = (
        ".p,.k{opacity:0}.p{animation:p 15s step-end infinite}.k{animation:k 15s step-end infinite}"
        "@keyframes p{0%{opacity:1}32%,100%{opacity:0}}@keyframes k{0%{opacity:1}60%,100%{opacity:0}}"
        ".cur{animation:cur 15s infinite}@keyframes cur{" + "".join(stops) + "100%{transform:translateX(0)}}"
        ".blink{animation:b 1s step-end infinite}@keyframes b{50%{opacity:0}}"
    )
    return "".join(body), css


def draw(mode: str, weeks) -> str:
    t, bg, fg, front = THEMES[mode], Layer(), Layer(), Layer()
    night = mode == "dark"
    sky(bg, t)
    extra = []
    if night:
        rng = random.Random(77)
        for n in range(170):
            x, y = rng.randrange(W), rng.randrange(2, 70)
            c = rng.choice(("#d7fff0", "#8fb9bd", "#5f8b93", "#ffe6b0"))
            if 12 < x < 260 and 11 < y < 53:
                continue
            if n % 5:
                bg.put(x, y, c)
            else:
                extra.append(f'<path class="tw" style="animation-delay:-{rng.uniform(0, 5):.1f}s" fill="{c}" d="M{x} {y}h1v1h-1z"/>')
        for j in range(-9, 10):  # crescent moon
            for i in range(-9, 10):
                if i * i + j * j <= 82 and (i + 5) ** 2 + (j + 3) ** 2 > 70:
                    bg.put(296 + i, 24 + j, "#fff3cf" if i * i + j * j < 66 else "#d9c99c")
        extra.append('<g class="shoot"><path fill="#fff" d="M0 0h2v1h-2zM-3 -1h3v1h-3z"/><path fill="#9fd8d0" d="M-7 -2h4v1h-4zM-12 -3h5v1h-5z"/></g>')
    else:
        for j in range(-11, 12):  # low sun, behind the peaks
            for i in range(-11, 12):
                if i * i + j * j <= 122:
                    bg.put(252 + i, 68 + j, "#fff4cf" if i * i + j * j < 84 else "#ffe2a0")
        for kx, ky, c, d in ((288, 20, "#d9483b", 0), (303, 36, "#1d5fd6", 1.3)):  # kites
            k = Layer()
            for j, w in enumerate((1, 3, 5, 7, 5, 3, 1)):
                k.box(kx - w // 2, ky + j, w, 1, c if j != 3 else "#fff4cf")
            for j in range(8):
                k.put(kx + (1 if j % 4 < 2 else 0), ky + 7 + j, mix(c, "#ffffff", 0.3))
            extra.append(f'<g class="kite" style="animation-delay:-{d}s">{k.svg()}</g>')
    mountains(bg, t)
    lit = town(bg, t, weeks)
    river(bg, t, lit)
    rooftop(fg, t)
    coder(front, t)

    title = Layer()
    title.text(19, 15, NAME, t["nameShade"], 2)
    title.text(18, 14, NAME, t["name"], 2)
    title.text(18, 40, LEAD, t["lead"])
    line, line_css = typed(t)
    windows = "".join(
        f'<g class="w" style="animation-delay:{n * 0.045:.2f}s">{g.svg()}</g>' for n, g in enumerate(lit) if g.px)
    cat = "#05090b" if night else "#141b2b"
    css = (
        ".w{animation:on .5s steps(3) both}@keyframes on{0%{opacity:0}}"
        ".tw{animation:tw 5s steps(4) infinite}@keyframes tw{50%{opacity:.15}}"
        ".code{animation:code 9s steps(30) infinite}@keyframes code{to{transform:translateY(-30px)}}"
        ".glow{animation:glow 4s steps(4) infinite}@keyframes glow{50%{opacity:.7}}"
        ".steam{animation:st 3s steps(6) infinite}@keyframes st{0%{opacity:0;transform:translateY(2px)}40%{opacity:.7}100%{opacity:0;transform:translateY(-5px)}}"
        ".tail{animation:tail 4s step-end infinite}@keyframes tail{50%{transform:translate(1px,-1px)}60%{transform:none}70%{transform:translate(1px,-1px)}80%{transform:none}}"
        ".shoot{opacity:0;animation:sh 14s linear infinite 4s}@keyframes sh{0%{opacity:0;transform:translate(150px,8px)}.5%{opacity:1}5%{opacity:1}6%,100%{opacity:0;transform:translate(262px,46px)}}"
        ".kite{animation:ki 5s steps(8) infinite alternate}@keyframes ki{to{transform:translate(4px,-3px)}}"
        + line_css +
        "@media (prefers-reduced-motion:reduce){*{animation:none!important}.first,.first .k{opacity:1}.cur{transform:translateX(105px)}}"
    )
    days = sum(1 for w in weeks for d in w if d)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W * 4}" height="{H * 4}" shape-rendering="crispEdges" role="img" aria-labelledby="t">'
        f'<title id="t">{NAME}. Pixel-art town under snow peaks with {days} lit windows, one for each active day in the last year on GitHub.</title>'
        f'<style>{css}</style><defs><clipPath id="s"><path d="M230 128h34v21h-34z"/></clipPath></defs>'
        f'{bg.svg()}{"".join(extra) if not night else ""}{windows}{"".join(extra) if night else ""}{title.svg()}{line}{fg.svg()}'
        f'<path class="tail" fill="{cat}" d="M51 {SHORE - 2}h3v1h-3zM54 {SHORE - 4}h1v2h-1zM55 {SHORE - 6}h1v2h-1z"/>'
        f'<g clip-path="url(#s)"><g class="code">{screen_lines()}</g></g>'
        f'<g class="glow">{glow(247, 139, 44, 30)}{glow(247, 139, 34, 22)}</g>'
        '<path class="steam" fill="#d9ebe4" d="M273 144h1v2h-1zM275 142h1v2h-1z"/>'
        f'{front.svg()}</svg>\n'
    )


if __name__ == "__main__":
    year, out = read_weeks(sys.argv[1]), Path(sys.argv[2])
    for theme in THEMES:
        (out / f"skyline-{theme}.svg").write_text(draw(theme, year), encoding="utf-8")
