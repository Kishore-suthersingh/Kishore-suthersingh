"""
Generates the black & white pixel-art SVGs used by the profile README
(styled after the Gen-5 handheld RPG menus: split black/white screens,
pixel font, dialogue boxes).

    python scripts/gen.py                # placeholder stats (no network)
    GH_TOKEN=xxx python scripts/gen.py   # live stats from the GitHub GraphQL API

Edit CONFIG below to change text and links.
"""
import datetime as dt
import json
import os
import pathlib
import urllib.request
from xml.sax.saxutils import escape

# ----------------------------------------------------------------- CONFIG
CONFIG = {
    "user": "Kishore-suthersingh",
    "name": "KISHORE N",
    "role": "COMPUTER VISION + ML ENGINEER",
    "dialogue": "CHENNAI, INDIA  -  B.TECH CCE, AMRITA '27",
    "buttons": ["PORTFOLIO", "LINKEDIN", "EMAIL", "RESUME"],
    "projects": [
        {
            "slug": "image-gen",
            "title": "IMAGE GENERATION",
            "desc": "STABLE DIFFUSION (CONTROLNET, INSTRUCTPIX2PIX, SDXL) WITH LORA FINE-TUNING AND A CLIP QUALITY GATE, SERVED AS A FASTAPI SERVICE WITH ASYNC BATCH JOBS.",
            "tags": ["SDXL", "LORA", "CLIP"],
        },
        {
            "slug": "synthetic-data",
            "title": "SYNTHETIC DATA",
            "desc": "FULL-STACK TOOL THAT GENERATES TABULAR, SIGNAL AND IMAGE DATA FROM PROMPTS, WITH AUTOMATIC SCHEMA INFERENCE AND STATISTICAL CHECKS.",
            "tags": ["CTGAN", "REACT", "FASTAPI"],
        },
        {
            "slug": "3dgs",
            "title": "3D GAUSSIAN SPLATTING",
            "desc": "DIGITAL-TWIN PIPELINE WITH A LIVE WEB VIEWER (27.75 DB PSNR ON MIP-NERF 360). SFM/VGGT ROUTING CLOSED 77% OF THE GAP TO THE ORACLE.",
            "tags": ["GSPLAT", "COLMAP", "VGGT"],
        },
        {
            "slug": "achievements",
            "title": "ACHIEVEMENTS",
            "desc": ["1ST - COGNISENCE CODING CONTEST", "5TH - CODERS OF THE BLACKPEARL", "SIH - PRE-FINAL QUALIFIER"],
            "tags": [],
        },
    ],
    "education": ["AMRITA SCHOOL OF ENGINEERING", "B.TECH - COMPUTER & COMMUNICATION ENGINEERING", "AUG 2023 - MAY 2027"],
    "experience": [
        "STUDENT RESEARCHER & PROJECT DEVELOPER",
        "AMRITA, CHENNAI  -  AUG 2023 TO NOW",
        "LED 3 PROJECTS IN ML, DATABASES AND DISTRIBUTED SYSTEMS.",
        "BUILT REAL-TIME DATA PIPELINES (PYTHON, MYSQL, LINUX VMS), IMPROVING PERFORMANCE MONITORING BY 40%.",
    ],
    "skills": {
        "ML & AI": ["PYTHON", "PYTORCH", "TENSORFLOW", "SCIKIT-LEARN", "OPENCV", "STABLE DIFFUSION", "CONTROLNET", "LORA", "CLIP", "YOLOV8"],
        "TOOLS & FRAMEWORKS": ["FASTAPI", "REACT", "GIT", "STREAMLIT", "ROBOFLOW"],
    },
    "certifications": [
        "MATH & STATS FOUNDATIONS FOR ML",
        "HANDS-ON DEEP LEARNING",
        "INTRODUCTION TO OOP",
        "NETWORKING BASICS",
    ],
    "publications": [
        "HYBRID DEEP LEARNING-BASED EEG BCI FOR ACCURATE MENTAL INTENTION RECOGNITION",
        "HYBRID DEEP LEARNING IN BINARY MENTAL INTENTION RECOGNITION AND EEG-BASED BRAIN-COMPUTER INTERFACES",
        "SYNFORGE-CARDIO: A UNIFIED MULTIMODAL SYNTHETIC DATASET GENERATION FRAMEWORK FOR PRIVACY-PRESERVING CARDIOVASCULAR AI",
    ],
}

# Monochrome palette
K, W = "#101010", "#f8f8f8"
G1, G2, G3, G4 = "#d8d8d8", "#a0a0a0", "#585858", "#2a2a2a"

ROOT = pathlib.Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

# ------------------------------------------------------------- PIXEL FONT
_F = {
    "A": ".###.|#...#|#...#|#####|#...#|#...#|#...#",
    "B": "####.|#...#|#...#|####.|#...#|#...#|####.",
    "C": ".###.|#...#|#....|#....|#....|#...#|.###.",
    "D": "####.|#...#|#...#|#...#|#...#|#...#|####.",
    "E": "#####|#....|#....|####.|#....|#....|#####",
    "F": "#####|#....|#....|####.|#....|#....|#....",
    "G": ".###.|#...#|#....|#.###|#...#|#...#|.####",
    "H": "#...#|#...#|#...#|#####|#...#|#...#|#...#",
    "I": ".###.|..#..|..#..|..#..|..#..|..#..|.###.",
    "J": "..###|...#.|...#.|...#.|...#.|#..#.|.##..",
    "K": "#...#|#..#.|#.#..|##...|#.#..|#..#.|#...#",
    "L": "#....|#....|#....|#....|#....|#....|#####",
    "M": "#...#|##.##|#.#.#|#.#.#|#...#|#...#|#...#",
    "N": "#...#|#...#|##..#|#.#.#|#..##|#...#|#...#",
    "O": ".###.|#...#|#...#|#...#|#...#|#...#|.###.",
    "P": "####.|#...#|#...#|####.|#....|#....|#....",
    "Q": ".###.|#...#|#...#|#...#|#.#.#|#..#.|.##.#",
    "R": "####.|#...#|#...#|####.|#.#..|#..#.|#...#",
    "S": ".####|#....|#....|.###.|....#|....#|####.",
    "T": "#####|..#..|..#..|..#..|..#..|..#..|..#..",
    "U": "#...#|#...#|#...#|#...#|#...#|#...#|.###.",
    "V": "#...#|#...#|#...#|#...#|#...#|.#.#.|..#..",
    "W": "#...#|#...#|#...#|#.#.#|#.#.#|#.#.#|.#.#.",
    "X": "#...#|#...#|.#.#.|..#..|.#.#.|#...#|#...#",
    "Y": "#...#|#...#|.#.#.|..#..|..#..|..#..|..#..",
    "Z": "#####|....#|...#.|..#..|.#...|#....|#####",
    "0": ".###.|#...#|#..##|#.#.#|##..#|#...#|.###.",
    "1": "..#..|.##..|..#..|..#..|..#..|..#..|.###.",
    "2": ".###.|#...#|....#|...#.|..#..|.#...|#####",
    "3": "#####|...#.|..#..|...#.|....#|#...#|.###.",
    "4": "...#.|..##.|.#.#.|#..#.|#####|...#.|...#.",
    "5": "#####|#....|####.|....#|....#|#...#|.###.",
    "6": "..##.|.#...|#....|####.|#...#|#...#|.###.",
    "7": "#####|....#|...#.|..#..|.#...|.#...|.#...",
    "8": ".###.|#...#|#...#|.###.|#...#|#...#|.###.",
    "9": ".###.|#...#|#...#|.####|....#|...#.|.##..",
    " ": ".....|.....|.....|.....|.....|.....|.....",
    "-": ".....|.....|.....|.###.|.....|.....|.....",
    "/": "....#|....#|...#.|..#..|.#...|#....|#....",
    ".": ".....|.....|.....|.....|.....|.##..|.##..",
    ",": ".....|.....|.....|.....|.##..|..#..|.#...",
    ":": ".....|.##..|.##..|.....|.##..|.##..|.....",
    "!": "..#..|..#..|..#..|..#..|..#..|.....|..#..",
    "'": "..#..|..#..|.#...|.....|.....|.....|.....",
    "+": ".....|..#..|..#..|#####|..#..|..#..|.....",
    "%": "##...|##..#|...#.|..#..|.#...|#..##|...##",
    "&": ".##..|#..#.|#.#..|.#...|#.#.#|#..#.|.##.#",
    "(": "...#.|..#..|.#...|.#...|.#...|..#..|...#.",
    ")": ".#...|..#..|...#.|...#.|...#.|..#..|.#...",
    "#": ".#.#.|.#.#.|#####|.#.#.|#####|.#.#.|.#.#.",
    "*": ".....|#.#.#|.###.|#####|.###.|#.#.#|.....",
}
FONT = {k: v.split("|") for k, v in _F.items()}


def text_width(s, scale):
    return max(0, len(s) * 6 * scale - scale)


def bitmap_path(rows, x0, y0, scale):
    d = []
    for r, row in enumerate(rows):
        c = 0
        while c < len(row):
            if row[c] == "#":
                start = c
                while c < len(row) and row[c] == "#":
                    c += 1
                w = (c - start) * scale
                d.append(f"M{x0 + start * scale} {y0 + r * scale}h{w}v{scale}h-{w}z")
            else:
                c += 1
    return "".join(d)


def text_d(s, x, y, scale, anchor="start"):
    s = s.upper()
    if anchor == "middle":
        x -= text_width(s, scale) // 2
    elif anchor == "end":
        x -= text_width(s, scale)
    return "".join(bitmap_path(FONT.get(ch, FONT["*"]), x + i * 6 * scale, y, scale) for i, ch in enumerate(s))


def text(s, x, y, scale, color, anchor="start", extra=""):
    return f'<path fill="{color}" d="{text_d(s, x, y, scale, anchor)}"{extra}/>'


def wrap(s, width):
    lines, cur = [], ""
    for word in s.split():
        if cur and len(cur) + 1 + len(word) > width:
            lines.append(cur)
            cur = word
        else:
            cur = f"{cur} {word}".strip()
    if cur:
        lines.append(cur)
    return lines


# ------------------------------------------------------------- UI PIECES
def box(x, y, w, h, dark=False, px=4):
    """Dialogue/menu box: thick outline, notched corners, thin inner line."""
    fill, edge, inner = (K, W, G3) if dark else (W, K, G2)
    return (
        f'<rect x="{x + px}" y="{y}" width="{w - 2 * px}" height="{h}" fill="{edge}"/>'
        f'<rect x="{x}" y="{y + px}" width="{w}" height="{h - 2 * px}" fill="{edge}"/>'
        f'<rect x="{x + px}" y="{y + px}" width="{w - 2 * px}" height="{h - 2 * px}" fill="{fill}"/>'
        f'<rect x="{x + 2 * px}" y="{y + 2 * px}" width="{w - 4 * px}" height="{h - 4 * px}" fill="none" stroke="{inner}" stroke-width="2"/>'
    )


def tab(label, x, y, dark=True):
    w = text_width(label, 2) + 28
    fill, fg = (K, W) if dark else (W, K)
    return f'<rect x="{x}" y="{y}" width="{w}" height="26" fill="{fill}" stroke="{K}" stroke-width="3"/>' + text(label, x + 14, y + 6, 2, fg)


def cursor(x, y, color=K, blink=True):
    """Small down-pointing triangle, like the 'next' marker in a text box."""
    tri = f'<path fill="{color}" d="M{x} {y}h16v4h-16zM{x + 4} {y + 4}h8v4h-8zM{x + 6} {y + 8}h4v4h-4z"/>'
    if not blink:
        return tri
    return f'<g>{tri}<animate attributeName="opacity" values="1;1;0;0" dur="1s" repeatCount="indefinite"/></g>'


def arrow_right(x, y, color=K):
    return f'<path fill="{color}" d="M{x} {y}h4v16h-4zM{x + 4} {y + 2}h4v12h-4zM{x + 8} {y + 4}h4v8h-4zM{x + 12} {y + 6}h4v4h-4z"/>'


def dither(x, y, w, h, color, step=8, opacity=0.25):
    d = []
    for yy in range(y, y + h, step):
        off = (step // 2) if ((yy - y) // step) % 2 else 0
        for xx in range(x + off, x + w, step):
            d.append(f"M{xx} {yy}h2v2h-2z")
    return f'<path fill="{color}" opacity="{opacity}" d="{"".join(d)}"/>'


def svg(w, h, body, title, defs=""):
    title = escape(title, {'"': "&quot;"})
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'shape-rendering="crispEdges" role="img" aria-label="{title}"><title>{title}</title>'
        f"<defs>{defs}</defs>{body}</svg>\n"
    )


def write(name, content):
    path = ASSETS / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    print("wrote", path.relative_to(ROOT))


# ------------------------------------------------------------------ STATS
def fetch_stats(user, token):
    today = dt.date.today()
    query = """
    query($login:String!,$from:DateTime!,$to:DateTime!,$yfrom:DateTime!){
      user(login:$login){
        repositories(ownerAffiliations:OWNER,isFork:false,first:100,privacy:PUBLIC){
          totalCount
          nodes{ stargazerCount languages(first:10,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}} }
        }
        year: contributionsCollection(from:$yfrom,to:$to){ contributionCalendar{ totalContributions } }
        cal: contributionsCollection(from:$from,to:$to){
          contributionCalendar{ weeks{ contributionDays{ contributionCount } } }
        }
      }
    }"""
    variables = {
        "login": user,
        "from": (today - dt.timedelta(days=364)).isoformat() + "T00:00:00Z",
        "to": today.isoformat() + "T23:59:59Z",
        "yfrom": f"{today.year}-01-01T00:00:00Z",
    }
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {token}", "User-Agent": "profile-readme-gen"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if "errors" in data:
        raise RuntimeError(data["errors"])
    u = data["data"]["user"]

    counts = [d["contributionCount"] for w in u["cal"]["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
    i = len(counts) - 1
    if i >= 0 and counts[i] == 0:  # today not started yet
        i -= 1
    current = 0
    while i >= 0 and counts[i] > 0:
        current += 1
        i -= 1
    longest = run = 0
    for c in counts:
        run = run + 1 if c else 0
        longest = max(longest, run)

    langs, stars = {}, 0
    for repo in u["repositories"]["nodes"]:
        stars += repo["stargazerCount"]
        for e in repo["languages"]["edges"]:
            langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
    total = sum(langs.values()) or 1
    return {
        "year": u["year"]["contributionCalendar"]["totalContributions"],
        "current": current,
        "longest": longest,
        "repos": u["repositories"]["totalCount"],
        "stars": stars,
        "langs": [(n, s / total) for n, s in sorted(langs.items(), key=lambda kv: -kv[1])[:5]],
    }


PLACEHOLDER = {
    "year": 0, "current": 0, "longest": 0, "repos": 0, "stars": 0,
    "langs": [("PYTHON", 0.62), ("JAVASCRIPT", 0.18), ("JUPYTER NOTEBOOK", 0.12), ("C++", 0.05), ("CSS", 0.03)],
}


# ---------------------------------------------------------------- DRAWING
import math
import random

# scene colours (soft handheld-RPG city palette)
SKY_TOP, SKY_BOT = "#78c0f0", "#d8f0ff"
FAR, MID, NEAR, NEAR_D = "#b4c4d8", "#8c9cb8", "#5c6680", "#454d63"
WIN_ON, WIN_OFF = "#f8e078", "#9aa8c0"
WALK, WALK_D, ROAD, ROAD_LINE = "#d0d0d8", "#b0b0bc", "#5a5a66", "#f0f0f0"
GRASS, GRASS_D, LEAF, LEAF_D, TRUNK = "#88d060", "#68b048", "#48a048", "#2f7a38", "#8a5a38"
PATH, PATH_D, BOARD, BOARD_D = "#e8d098", "#c8b070", "#f4e4b8", "#8a5a38"


def outlined(s, x, y, scale, fg=W, outline=K, anchor="start"):
    o = max(2, scale // 3)
    d = text_d(s, x, y, scale, anchor)
    shadows = "".join(
        f'<path fill="{outline}" transform="translate({dx} {dy})" d="{d}"/>'
        for dx, dy in ((-o, 0), (o, 0), (0, -o), (0, o), (o, o), (2 * o, 2 * o))
    )
    return shadows + f'<path fill="{fg}" d="{d}"/>'


def rects(cells, color):
    """Many small rects -> one path."""
    return f'<path fill="{color}" d="{"".join(f"M{x} {y}h{w}v{h}h-{w}z" for x, y, w, h in cells)}"/>'


def cloud(x, y, s=4):
    rows = ["...####.....", ".########...", "############", ".##########."]
    return f'<path fill="{W}" d="{bitmap_path(rows, x, y, s)}"/>'


def building(x, w, h, base, color, rng, antenna=False):
    top = base - h
    out = [f'<rect x="{x}" y="{top}" width="{w}" height="{h}" fill="{color}"/>',
           f'<rect x="{x}" y="{top}" width="{w}" height="4" fill="{NEAR_D}"/>']
    on, off = [], []
    for wy in range(top + 12, base - 12, 16):
        for wx in range(x + 8, x + w - 10, 12):
            (on if rng.random() < 0.28 else off).append((wx, wy, 6, 8))
    out.append(rects(off, WIN_OFF) + rects(on, WIN_ON))
    if antenna:
        ax = x + w // 2
        out.append(f'<rect x="{ax - 1}" y="{top - 26}" width="3" height="26" fill="{NEAR_D}"/>')
        out.append(f'<rect x="{ax - 3}" y="{top - 32}" width="7" height="7" fill="#e84848">'
                   '<animate attributeName="opacity" values="1;1;.15;.15" dur="1.6s" repeatCount="indefinite"/></rect>')
    return "".join(out)


def ferris_wheel(cx, cy, r, base):
    spokes = "".join(
        f'<path d="M{cx} {cy}L{cx + r * math.cos(a * 0.5236):.1f} {cy + r * math.sin(a * 0.5236):.1f}" stroke="{MID}" stroke-width="2"/>'
        for a in range(12)
    )
    cars = "".join(
        f'<rect x="{cx + r * math.cos(a * 0.5236) - 5:.1f}" y="{cy + r * math.sin(a * 0.5236) - 4:.1f}" width="10" height="9" fill="{["#f08080", "#f8d070", "#80c0f0"][a % 3]}"/>'
        for a in range(12)
    )
    wheel = (f'<g><circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{MID}" stroke-width="4"/>'
             f'<circle cx="{cx}" cy="{cy}" r="{r - 12}" fill="none" stroke="{MID}" stroke-width="2"/>{spokes}{cars}'
             f'<animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="60s" repeatCount="indefinite"/></g>')
    legs = f'<path d="M{cx - 44} {base}L{cx} {cy}L{cx + 44} {base}" fill="none" stroke="{NEAR}" stroke-width="6"/>'
    hub = f'<rect x="{cx - 7}" y="{cy - 7}" width="14" height="14" fill="{NEAR_D}"/>'
    return legs + wheel + hub


def bridge(x0, x1, t1, t2, top, deck):
    out = []
    mid = (t1 + t2) / 2
    cable = (f"M{x0} {deck - 6}Q{(x0 + t1) / 2} {deck - 20} {t1} {top + 6}"
             f"Q{mid} {deck - 30} {t2} {top + 6}Q{(t2 + x1) / 2} {deck - 20} {x1} {deck - 40}")
    out.append(f'<path d="{cable}" fill="none" stroke="#e05050" stroke-width="3"/>')
    for sx in range(t1 + 12, t2, 14):
        frac = (sx - mid) / ((t2 - t1) / 2)
        cy = (deck - 30) + (top + 6 - (deck - 30)) * frac * frac
        out.append(f'<rect x="{sx}" y="{cy:.0f}" width="1.5" height="{deck - cy:.0f}" fill="#e05050" opacity=".8"/>')
    for tx in (t1, t2):
        out.append(f'<rect x="{tx - 8}" y="{top}" width="16" height="{deck - top + 30}" fill="#c84040"/>')
        out.append(f'<rect x="{tx - 8}" y="{top + 30}" width="16" height="6" fill="#a03030"/>')
        out.append(f'<rect x="{tx - 8}" y="{top + 80}" width="16" height="6" fill="#a03030"/>')
    out.append(f'<rect x="{x0}" y="{deck}" width="{x1 - x0}" height="10" fill="{NEAR}"/>')
    out.append(f'<rect x="{x0}" y="{deck + 10}" width="{x1 - x0}" height="4" fill="{NEAR_D}"/>')
    return "".join(out)


def streetlight(x, base):
    return (f'<rect x="{x}" y="{base - 46}" width="4" height="46" fill="{NEAR_D}"/>'
            f'<rect x="{x - 6}" y="{base - 50}" width="16" height="6" fill="{NEAR_D}"/>'
            f'<rect x="{x - 4}" y="{base - 44}" width="12" height="4" fill="{WIN_ON}"/>')


def tree(x, base, s=4):
    canopy = ["..####..", ".######.", "########", "########", ".######.", "..####.."]
    shade = ["........", "........", "......##", ".....###", "...####.", "........"]
    h = len(canopy) * s
    return (f'<rect x="{x + 3 * s}" y="{base - 3 * s}" width="{2 * s}" height="{3 * s}" fill="{TRUNK}"/>'
            f'<path fill="{LEAF}" d="{bitmap_path(canopy, x, base - 3 * s - h, s)}"/>'
            f'<path fill="{LEAF_D}" d="{bitmap_path(shade, x, base - 3 * s - h, s)}"/>')


def draw_header():
    w, h = 1000, 500
    base = 340
    rng = random.Random(5)
    defs = (f'<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{SKY_TOP}"/>'
            f'<stop offset="1" stop-color="{SKY_BOT}"/></linearGradient>'
            '<clipPath id="type"><rect x="0" y="0" width="1000" height="500">'
            '<animate attributeName="width" values="0;1000;1000" keyTimes="0;.35;1" dur="7s" begin="-4s" repeatCount="indefinite"/>'
            "</rect></clipPath>")
    b = [f'<rect width="{w}" height="{h}" fill="{W}"/>', f'<rect width="{w}" height="{base}" fill="url(#sky)"/>']

    # drifting clouds
    for i, (cx, cy, s, dur) in enumerate(((80, 40, 5, 90), (520, 70, 4, 120), (820, 30, 3, 70), (300, 110, 3, 100))):
        b.append(f'<g opacity=".9">{cloud(cx, cy, s)}<animateTransform attributeName="transform" type="translate" '
                 f'values="0 0;{w + 100} 0" dur="{dur}s" begin="-{i * 25}s" repeatCount="indefinite"/></g>')
        b.append(f'<g opacity=".9">{cloud(cx - w - 100, cy, s)}<animateTransform attributeName="transform" type="translate" '
                 f'values="0 0;{w + 100} 0" dur="{dur}s" begin="-{i * 25}s" repeatCount="indefinite"/></g>')

    # far skyline
    x = 0
    far = []
    while x < w:
        bw = rng.randint(30, 70)
        bh = rng.randint(70, 150)
        far.append((x, base - bh, bw, bh))
        x += bw + rng.randint(0, 6)
    b.append(rects(far, FAR))

    b.append(ferris_wheel(120, 210, 88, base))
    b.append(bridge(730, w, 800, 945, 170, 290))

    # near skyscrapers (kept low in the middle so the name stays readable)
    for bx, bw_, bh, ant in ((220, 64, 165, True), (292, 50, 120, False), (350, 74, 145, False),
                             (560, 66, 135, False), (634, 52, 170, True), (694, 44, 110, False)):
        b.append(building(bx, bw_, bh, base, NEAR if bw_ % 4 else MID, rng, ant))

    # sidewalk, trees, lights, road
    b.append(f'<rect y="{base}" width="{w}" height="18" fill="{WALK}"/>')
    b.append(rects([(xx, base, 2, 18) for xx in range(0, w, 32)], WALK_D))
    for tx in (30, 470, 900):
        b.append(tree(tx, base + 4))
    for lx in range(110, w, 160):
        b.append(streetlight(lx, base + 2))
    b.append(f'<rect y="{base + 18}" width="{w}" height="{h - base - 18}" fill="{ROAD}"/>')
    b.append(rects([(xx, base + 52, 28, 5) for xx in range(10, w, 60)], ROAD_LINE))

    # title
    b.append(outlined(CONFIG["name"], w // 2, 40, 10, W, K, "middle"))
    rw = text_width(CONFIG["role"], 3) + 48
    b.append(f'<rect x="{(w - rw) // 2}" y="126" width="{rw}" height="44" fill="{FRAME_D}"/>')
    b.append(f'<rect x="{(w - rw) // 2 + 4}" y="130" width="{rw - 8}" height="36" fill="none" stroke="{FRAME}" stroke-width="2"/>')
    b.append(text(CONFIG["role"], w // 2, 138, 3, W, "middle"))

    # dialogue box
    b.append(f'<rect x="32" y="394" width="{w - 64}" height="86" fill="{FRAME_D}"/>')
    b.append(f'<rect x="40" y="402" width="{w - 80}" height="70" fill="{BOARD_BG}"/>')
    b.append(f'<rect x="46" y="408" width="{w - 92}" height="58" fill="none" stroke="#e6dcc0" stroke-width="2"/>')
    b.append(f'<g clip-path="url(#type)">{text(CONFIG["dialogue"], 72, 426, 3, K)}</g>')
    b.append(cursor(w - 84, 432))
    write("header.svg", svg(w, h, "".join(b), f"{CONFIG['name']} - {CONFIG['role']}", defs))


BOARD_BG, INK, SUB = "#fbf3dc", "#2a2433", "#7a6a58"
FRAME, FRAME_D = "#4a5270", "#343a52"
NAVY, NAVY_L, GLASS_TXT = "#24304d", "#33416a", "#e8eefc"
SIGN_G, SIGN_G_D = "#2f7d4f", "#1f5c39"
BRICK, BRICK_D, BRICK_L = "#c97a5c", "#a65f45", "#d9937a"
PLATE = ["#e05a5a", "#4f8fe0", "#4fb070", "#e8a838", "#9a6ad0"]
AWNING = {"image-gen": "#e05a5a", "synthetic-data": "#4f8fe0", "3dgs": "#4fb070", "achievements": "#e8a838"}


def sky_defs(gid="sky"):
    return (f'<linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{SKY_TOP}"/>'
            f'<stop offset="1" stop-color="{SKY_BOT}"/></linearGradient>')


def scene(w, h, seed=1, walk=34):
    """Sky, a soft skyline and a sidewalk: the backdrop behind every panel."""
    rng = random.Random(seed)
    b = [f'<rect width="{w}" height="{h}" fill="url(#sky)"/>']
    for cx, cy, s in ((rng.randint(20, 300), rng.randint(10, 40), 3), (rng.randint(600, 900), rng.randint(10, 50), 4)):
        b.append(f'<g opacity=".85">{cloud(cx, cy, s)}</g>')
    base = h - walk
    x, far = 0, []
    while x < w:
        bw = rng.randint(34, 80)
        bh = rng.randint(int(h * 0.35), int(h * 0.75))
        far.append((x, base - bh, bw, bh))
        x += bw + rng.randint(0, 8)
    b.append(rects(far, FAR))
    lit = [(fx + 6 + i * 10, fy + 10 + j * 14, 4, 6) for fx, fy, fw, fh in far
           for i in range(max(0, (fw - 10) // 10)) for j in range(max(0, (fh - 20) // 14)) if rng.random() < 0.07]
    b.append(rects(lit, "#dfe8f4"))
    b.append(f'<rect y="{base}" width="{w}" height="{walk}" fill="{WALK}"/>')
    b.append(rects([(xx, base, 2, walk) for xx in range(0, w, 40)], WALK_D))
    b.append(f'<rect y="{base}" width="{w}" height="4" fill="{WALK_D}"/>')
    return "".join(b), base


def plate(label, x, y, color):
    """Coloured name plate (the section label on a billboard or building)."""
    w = text_width(label, 2) + 32
    return (f'<rect x="{x}" y="{y}" width="{w}" height="34" fill="{FRAME_D}"/>'
            f'<rect x="{x + 3}" y="{y + 3}" width="{w - 6}" height="28" fill="{color}"/>'
            + text(label, x + 16, y + 10, 2, W))


def billboard(x, y, w, h, base, label, color):
    """Cream board on two posts, with a row of bulbs along the top."""
    out = []
    for px in (x + w // 4, x + 3 * w // 4):
        out.append(f'<rect x="{px - 6}" y="{y + h}" width="12" height="{base - y - h}" fill="{FRAME_D}"/>')
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{FRAME}"/>')
    out.append(f'<rect x="{x + 8}" y="{y + 8}" width="{w - 16}" height="{h - 16}" fill="{BOARD_BG}"/>')
    out.append(rects([(bx, y - 8, 6, 6) for bx in range(x + 16, x + w - 16, 28)], WIN_ON))
    out.append(rects([(bx + 2, y - 2, 2, 2) for bx in range(x + 16, x + w - 16, 28)], FRAME_D))
    out.append(plate(label, x + 24, y - 18, color))
    return "".join(out)


def office(x, y, w, h, base, label, color):
    """Building facade with a big lit glass window for darker content."""
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{base - y}" fill="{NEAR}"/>',
           f'<rect x="{x}" y="{y}" width="{w}" height="6" fill="{NEAR_D}"/>']
    # side columns of small windows
    side = []
    for wy in range(y + 24, base - 16, 18):
        side += [(x + 8, wy, 6, 8), (x + w - 14, wy, 6, 8)]
    out.append(rects(side, WIN_OFF))
    out.append(f'<rect x="{x + 24}" y="{y + 24}" width="{w - 48}" height="{h - 36}" fill="{NAVY}"/>')
    out.append(f'<rect x="{x + 24}" y="{y + 24}" width="{w - 48}" height="{h - 36}" fill="none" stroke="{NAVY_L}" stroke-width="4"/>')
    out.append(f'<path d="M{x + 40} {y + 40}l40 0l-40 40z" fill="#ffffff" opacity=".06"/>')
    out.append(plate(label, x + 24, y - 14, color))
    return "".join(out)


def draw_sign(label, slug):
    """Street corner with a green street-name sign: used as a section heading."""
    w, h = 1000, 140
    rng = random.Random(len(label) * 7)
    b = [f'<rect width="{w}" height="{h}" fill="url(#sky)"/>']
    base = 76
    x, back = 0, []
    while x < w:
        bw = rng.randint(40, 90)
        bh = rng.randint(30, 70)
        back.append((x, base - bh, bw, bh))
        x += bw + rng.randint(0, 6)
    b.append(rects(back, FAR))
    b.append(f'<rect y="{base}" width="{w}" height="16" fill="{WALK}"/>')
    b.append(rects([(xx, base, 2, 16) for xx in range(0, w, 40)], WALK_D))
    b.append(f'<rect y="{base + 16}" width="{w}" height="{h - base - 16}" fill="{ROAD}"/>')
    # crosswalk + lane line
    b.append(rects([(cx, base + 22, 14, h - base - 28) for cx in range(860, 960, 22)], ROAD_LINE))
    b.append(rects([(xx, base + 40, 26, 4) for xx in range(300, 840, 52)], ROAD_LINE))
    for lx in (420, 700):
        b.append(streetlight(lx, base + 2))
    for tx in (560, 780):
        b.append(tree(tx, base + 2, 3))
    # street sign
    tw = text_width(label, 3)
    sx, sy, sw = 60, 10, tw + 44
    b.append(f'<rect x="{sx + 22}" y="{sy + 40}" width="6" height="{base - sy - 38}" fill="{FRAME_D}"/>')
    b.append(f'<rect x="{sx}" y="{sy}" width="{sw}" height="44" fill="{W}"/>')
    b.append(f'<rect x="{sx + 3}" y="{sy + 3}" width="{sw - 6}" height="38" fill="{SIGN_G}"/>')
    b.append(text(label, sx + 22, sy + 12, 3, W))
    write(f"signs/{slug}.svg", svg(w, h, "".join(b), label, sky_defs()))


def draw_buttons():
    w, h = 230, 72
    for label in CONFIG["buttons"]:
        body = (f'<rect width="{w}" height="{h}" fill="{W}"/>'
                f'<rect x="4" y="4" width="{w - 8}" height="{h - 8}" fill="{SIGN_G}"/>'
                f'<rect x="10" y="10" width="{w - 20}" height="{h - 20}" fill="none" stroke="{W}" stroke-width="2"/>'
                + arrow_right(26, h // 2 - 8, W) + text(label, 54, (h - 21) // 2, 3, W))
        write(f"btn-{label.lower()}.svg", svg(w, h, body, label))


PAD = 48
LINE = 30


def draw_card(stats, live):
    w, h = 1000, 520
    year = dt.date.today().year
    bg, base = scene(w, h, seed=11)
    b = [bg]
    bx, by, bw_, bh = 24, 50, 456, 380
    b.append(billboard(bx, by, bw_, bh, base, "ACTIVITY", PLATE[1]))
    rows = [
        (f"CONTRIBUTIONS {year}", stats["year"]),
        ("CURRENT STREAK", f"{stats['current']} DAYS"),
        ("LONGEST STREAK", f"{stats['longest']} DAYS"),
        ("PUBLIC REPOS", stats["repos"]),
        ("STARS", stats["stars"]),
    ]
    for i, (k, v) in enumerate(rows):
        y = by + 46 + i * 62
        b.append(text(k, bx + 40, y, 2, SUB))
        b.append(text(str(v) if live else "---", bx + bw_ - 40, y - 4, 3, INK, "end"))
        if i < len(rows) - 1:
            b.append(f'<path d="M{bx + 40} {y + 36}H{bx + bw_ - 40}" stroke="#e6dcc0" stroke-width="2" stroke-dasharray="4 4"/>')

    ox, oy, ow = 520, 40, 456
    b.append(office(ox, oy, ow, 400, base, "TOP LANGUAGES", PLATE[4]))
    for i, (name, frac) in enumerate(stats["langs"]):
        y = oy + 60 + i * 62
        b.append(text(name[:18], ox + 52, y, 2, GLASS_TXT))
        b.append(text(f"{round(frac * 100)}%", ox + ow - 52, y, 2, WIN_OFF, "end"))
        barw = ow - 104
        b.append(f'<rect x="{ox + 52}" y="{y + 24}" width="{barw}" height="12" fill="{NAVY_L}"/>')
        b.append(f'<rect x="{ox + 52}" y="{y + 24}" width="{max(3, int(barw * frac))}" height="12" fill="{WIN_ON}"/>')

    stamp = f"UPDATED {dt.date.today():%d %b %Y}".upper() if live else "STATS LOAD WHEN THE WORKFLOW RUNS"
    b.append(text(stamp, bx + 40, by + bh - 40, 2, "#b0a088"))
    write("card.svg", svg(w, h, "".join(b), f"GitHub stats: {stats['year']} contributions in {year}, {stats['current']}-day streak, top languages", sky_defs()))


def draw_projects():
    """Each project is a shop front: brick wall, striped awning, details in the window."""
    w, h = 480, 450
    for p in CONFIG["projects"]:
        color = AWNING[p["slug"]]
        b = [f'<rect width="{w}" height="{h}" fill="url(#sky)"/>']
        # building
        b.append(f'<rect x="10" y="20" width="{w - 20}" height="{h - 20}" fill="{BRICK}"/>')
        bricks = [(bx + (12 if (by // 12) % 2 else 0), by, 22, 2) for by in range(26, h, 12) for bx in range(10, w - 30, 24)]
        b.append(rects(bricks, BRICK_D))
        b.append(f'<rect x="4" y="14" width="{w - 8}" height="12" fill="{NEAR_D}"/>')
        # shop sign with title
        b.append(f'<rect x="30" y="38" width="{w - 60}" height="52" fill="{FRAME_D}"/>')
        b.append(f'<rect x="34" y="42" width="{w - 68}" height="44" fill="{NAVY}"/>')
        b.append(text(p["title"], w // 2, 54, 3, W, "middle"))
        # awning
        ay = 100
        stripes = "".join(
            f'<rect x="{sx}" y="{ay}" width="24" height="30" fill="{color if (sx // 24) % 2 == 0 else W}"/>'
            for sx in range(24, w - 24, 24)
        )
        scallop = "".join(
            f'<rect x="{sx + 4}" y="{ay + 30}" width="16" height="6" fill="{color if (sx // 24) % 2 == 0 else W}"/>'
            for sx in range(24, w - 24, 24)
        )
        b.append(stripes + scallop)
        # shop window
        wx, wy, ww, wh = 34, ay + 48, w - 68, h - ay - 70
        b.append(f'<rect x="{wx - 6}" y="{wy - 6}" width="{ww + 12}" height="{wh + 12}" fill="{FRAME_D}"/>')
        b.append(f'<rect x="{wx}" y="{wy}" width="{ww}" height="{wh}" fill="{BOARD_BG}"/>')
        lines = p["desc"] if isinstance(p["desc"], list) else wrap(p["desc"], 30)
        y = wy + 22
        gap = LINE + (10 if isinstance(p["desc"], list) else 0)
        for ln in lines[:6]:
            b.append(text(ln, wx + 20, y, 2, INK))
            y += gap
        x = wx + 20
        for i, tag in enumerate(p["tags"]):
            tw = text_width(tag, 2) + 24
            b.append(f'<rect x="{x}" y="{wy + wh - 48}" width="{tw}" height="32" fill="{color}"/>')
            b.append(f'<rect x="{x + 3}" y="{wy + wh - 45}" width="{tw - 6}" height="26" fill="none" stroke="{W}" stroke-width="2"/>')
            b.append(text(tag, x + 12, wy + wh - 39, 2, W))
            x += tw + 10
        # sidewalk
        b.append(f'<rect y="{h - 14}" width="{w}" height="14" fill="{WALK}"/>')
        write(f"projects/{p['slug']}.svg", svg(w, h, "".join(b), p["title"], sky_defs()))


def bullet(x, y, color):
    return f'<rect x="{x}" y="{y + 4}" width="6" height="6" fill="{color}"/>'


def draw_background():
    w, h = 1000, 490
    bg, base = scene(w, h, seed=3)
    b = [bg]
    bx, by, bw_, bh = 24, 50, 400, 300
    b.append(billboard(bx, by, bw_, bh, base, "EDUCATION", PLATE[0]))
    y = by + 44
    for i, ln in enumerate(CONFIG["education"]):
        for part in wrap(ln, 24):
            b.append(text(part, bx + 36, y, 2, INK if i == 0 else SUB))
            y += LINE
        y += 16
    ox, oy, ow = 460, 40, 516
    b.append(office(ox, oy, ow, 380, base, "EXPERIENCE", PLATE[2]))
    ex = CONFIG["experience"]
    y = oy + 56
    for part in wrap(ex[0], 34):
        b.append(text(part, ox + 48, y, 2, W))
        y += LINE
    b.append(text(ex[1], ox + 48, y, 2, WIN_OFF))
    y += LINE + 24
    for item in ex[2:]:
        for j, part in enumerate(wrap(item, 34)):
            if j == 0:
                b.append(bullet(ox + 48, y, WIN_ON))
            b.append(text(part, ox + 66, y, 2, GLASS_TXT))
            y += LINE
        y += 14
    write("background.svg", svg(w, h, "".join(b), "Education and experience: " + "; ".join(CONFIG["education"] + ex), sky_defs()))


def chips(items, x0, y0, max_x, scale=2):
    out, x, y = [], x0, y0
    for i, it in enumerate(items):
        tw = text_width(it, scale) + 24
        if x + tw > max_x:
            x, y = x0, y + 46
        c = PLATE[i % len(PLATE)]
        out.append(f'<rect x="{x}" y="{y}" width="{tw}" height="32" fill="{c}"/>')
        out.append(text(it, x + 12, y + 9, scale, W))
        x += tw + 10
    return "".join(out), y + 46


def draw_skills():
    w = 1000
    bx, by, bw_ = 24, 50, 600
    y = by + 40
    for group, items in CONFIG["skills"].items():
        _, y = chips(items, bx + 36, y + 30, bx + bw_ - 30)
        y += 20
    cert_h = 56 + sum(len(wrap(c, 17)) * LINE + 16 for c in CONFIG["certifications"]) + 20
    bh = max(y - by + 10, cert_h - 10)
    h = by + bh + 90
    bg, base = scene(w, h, seed=7)
    b = [bg, billboard(bx, by, bw_, bh, base, "TECH STACK", PLATE[3])]
    y = by + 40
    for group, items in CONFIG["skills"].items():
        b.append(text(group, bx + 36, y, 2, SUB))
        c, y = chips(items, bx + 36, y + 30, bx + bw_ - 30)
        b.append(c)
        y += 20
    ox, oy, ow = 660, 40, 316
    b.append(office(ox, oy, ow, bh + 10, base, "CERTIFICATIONS", PLATE[0]))
    y = oy + 56
    for cert in CONFIG["certifications"]:
        for j, part in enumerate(wrap(cert, 17)):
            if j == 0:
                b.append(bullet(ox + 44, y, WIN_ON))
            b.append(text(part, ox + 62, y, 2, GLASS_TXT))
            y += LINE
        y += 16
    write("skills.svg", svg(w, h, "".join(b), "Skills: " + ", ".join(sum(CONFIG["skills"].values(), [])) + ". Certifications: " + ", ".join(CONFIG["certifications"]), sky_defs()))


def draw_publications():
    """Publications on a wide library-style billboard."""
    w = 1000
    pubs = [wrap(pub, 66) for pub in CONFIG["publications"]]
    bh = 50 + sum(len(lines) * LINE + 26 for lines in pubs) + 10
    by = 50
    h = by + bh + 90
    bg, base = scene(w, h, seed=9)
    b = [bg, billboard(24, by, w - 48, bh, base, "LIBRARY", PLATE[4])]
    y = by + 44
    for i, lines in enumerate(pubs):
        b.append(text(f"{i + 1}.", 64, y, 2, PLATE[4]))
        for j, part in enumerate(lines):
            b.append(text(part, 104, y, 2, INK if j == 0 else SUB))
            y += LINE
        y += 26
    write("publications.svg", svg(w, h, "".join(b), "Publications: " + "; ".join(CONFIG["publications"]), sky_defs()))


SECTIONS = [("ABOUT ME", "about"), ("PROJECTS", "projects"), ("SKILLS", "skills"),
            ("PUBLICATIONS", "publications"), ("GITHUB STATS", "stats")]


def main():
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    stats, live = PLACEHOLDER, False
    if token:
        try:
            stats, live = fetch_stats(CONFIG["user"], token), True
        except Exception as e:  # keep building with placeholders rather than failing
            print("stats fetch failed, using placeholders:", e)
    draw_header()
    draw_buttons()
    for label, slug in SECTIONS:
        draw_sign(label, slug)
    draw_background()
    draw_projects()
    draw_skills()
    draw_publications()
    draw_card(stats, live)


if __name__ == "__main__":
    main()
