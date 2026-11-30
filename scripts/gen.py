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
def draw_header():
    w, h = 1000, 320
    # black left, white right, split on a slant
    black = "0,0 560,0 440,230 0,230"
    white = f"560,0 {w},0 {w},230 440,230"
    defs = (
        f'<clipPath id="onblack"><polygon points="{black}"/></clipPath>'
        f'<clipPath id="onwhite"><polygon points="{white}"/></clipPath>'
        '<clipPath id="type"><rect x="0" y="0" width="1000" height="320">'
        '<animate attributeName="width" values="0;1000;1000" keyTimes="0;.35;1" dur="7s" begin="-4s" repeatCount="indefinite"/>'
        "</rect></clipPath>"
    )
    b = [f'<rect width="{w}" height="{h}" fill="{W}"/>', f'<polygon points="{black}" fill="{K}"/>']
    b.append(f'<g clip-path="url(#onblack)">{dither(0, 0, w, 230, W, opacity=0.12)}</g>')
    b.append(f'<g clip-path="url(#onwhite)">{dither(0, 0, w, 230, K, opacity=0.10)}</g>')
    b.append(f'<path d="M560 0L440 230" stroke="{G2}" stroke-width="4"/>')

    # name & role: white on the black side, black on the white side
    for clip, col, shade in (("onblack", W, G3), ("onwhite", K, G1)):
        b.append(f'<g clip-path="url(#{clip})">'
                 + text(CONFIG["name"], w // 2 + 6, 56, 12, shade, "middle")
                 + text(CONFIG["name"], w // 2, 50, 12, col, "middle")
                 + text(CONFIG["role"], w // 2, 160, 3, col, "middle")
                 + "</g>")

    # dialogue box with typewriter text
    b.append(box(24, 236, w - 48, 72))
    b.append(f'<g clip-path="url(#type)">{text(CONFIG["dialogue"], 56, 262, 3, K)}</g>')
    b.append(cursor(w - 72, 266))
    write("header.svg", svg(w, h, "".join(b), f"{CONFIG['name']} - {CONFIG['role']}", defs))


def draw_buttons():
    w, h = 230, 64
    for label in CONFIG["buttons"]:
        body = (box(0, 0, w, h)
                + arrow_right(24, h // 2 - 8)
                + text(label, 52, (h - 21) // 2, 3, K))
        write(f"btn-{label.lower()}.svg", svg(w, h, body, label))


def draw_card(stats, live):
    w, h = 1000, 340
    year = dt.date.today().year
    b = [f'<rect width="{w}" height="{h}" fill="{W}"/>']

    # stats box
    b.append(box(0, 14, 470, h - 14))
    b.append(tab("GITHUB STATS", 24, 0))
    rows = [
        (f"CONTRIBUTIONS {year}", stats["year"]),
        ("CURRENT STREAK", f"{stats['current']} DAYS"),
        ("LONGEST STREAK", f"{stats['longest']} DAYS"),
        ("PUBLIC REPOS", stats["repos"]),
        ("STARS", stats["stars"]),
    ]
    for i, (k, v) in enumerate(rows):
        y = 56 + i * 52
        b.append(text(k, 36, y, 2, G3))
        b.append(text(str(v) if live else "---", 434, y - 4, 3, K, "end"))
        b.append(f'<path d="M36 {y + 30}H434" stroke="{G1}" stroke-width="2" stroke-dasharray="4 4"/>')

    # languages box
    x0 = 500
    b.append(box(x0, 14, 500, h - 14, dark=True))
    b.append(tab("TOP LANGUAGES", x0 + 24, 0, dark=False))
    for i, (name, frac) in enumerate(stats["langs"]):
        y = 56 + i * 52
        b.append(text(name[:18], x0 + 36, y, 2, W))
        b.append(text(f"{round(frac * 100)}%", x0 + 464, y, 2, G2, "end"))
        b.append(f'<rect x="{x0 + 36}" y="{y + 20}" width="428" height="12" fill="{G4}" stroke="{G3}" stroke-width="2"/>')
        b.append(f'<rect x="{x0 + 38}" y="{y + 22}" width="{max(2, int(424 * frac))}" height="8" fill="{W}"/>')

    stamp = f"UPDATED {dt.date.today():%d %b %Y}".upper() if live else "STATS LOAD WHEN THE WORKFLOW RUNS"
    b.append(text(stamp, 36, h - 34, 2, G2))
    write("card.svg", svg(w, h, "".join(b), f"GitHub stats: {stats['year']} contributions in {year}, {stats['current']}-day streak, top languages"))


def draw_projects():
    w, h = 490, 270
    for p in CONFIG["projects"]:
        dark = p["slug"] == "achievements"
        fg, sub = (W, G2) if dark else (K, G3)
        b = [box(0, 0, w, h, dark=dark)]
        b.append(f'<rect x="20" y="20" width="{w - 40}" height="40" fill="{W if dark else K}"/>')
        b.append(text(p["title"], 34, 30, 3, K if dark else W))
        lines = p["desc"] if isinstance(p["desc"], list) else wrap(p["desc"], 34)
        y = 80
        for ln in lines[:5]:
            b.append(text(ln, 34, y, 2, sub))
            y += 24
        x = 34
        for tag in p["tags"]:
            tw = text_width(tag, 2) + 20
            b.append(f'<rect x="{x}" y="{h - 58}" width="{tw}" height="28" fill="{W}" stroke="{K}" stroke-width="3"/>')
            b.append(text(tag, x + 10, h - 51, 2, K))
            x += tw + 10
        if p["tags"]:
            b.append(cursor(w - 52, h - 50, fg))
        write(f"projects/{p['slug']}.svg", svg(w, h, "".join(b), p["title"]))


def bullet(x, y, color):
    return f'<rect x="{x}" y="{y + 4}" width="6" height="6" fill="{color}"/>'


def draw_background():
    """Education and experience side by side."""
    w, h = 1000, 270
    b = [f'<rect width="{w}" height="{h}" fill="{W}"/>']
    b.append(box(0, 14, 400, h - 14))
    b.append(tab("EDUCATION", 24, 0))
    ed = CONFIG["education"]
    y = 56
    for i, ln in enumerate(ed):
        for part in wrap(ln, 28):
            b.append(text(part, 36, y, 2, K if i == 0 else G3))
            y += 24
        y += 10
    x0 = 430
    b.append(box(x0, 14, w - x0, h - 14, dark=True))
    b.append(tab("EXPERIENCE", x0 + 24, 0, dark=False))
    ex = CONFIG["experience"]
    b.append(text(ex[0], x0 + 36, 56, 2, W))
    b.append(text(ex[1], x0 + 36, 82, 2, G2))
    y = 122
    for item in ex[2:]:
        for j, part in enumerate(wrap(item, 39)):
            if j == 0:
                b.append(bullet(x0 + 36, y, W))
            b.append(text(part, x0 + 54, y, 2, G1))
            y += 24
        y += 8
    write("background.svg", svg(w, h, "".join(b), "Education and experience: " + "; ".join(ed + ex)))


def chips(items, x0, y0, max_x, scale=2):
    out, x, y = [], x0, y0
    for it in items:
        tw = text_width(it, scale) + 20
        if x + tw > max_x:
            x, y = x0, y + 38
        out.append(f'<rect x="{x}" y="{y}" width="{tw}" height="28" fill="{W}" stroke="{K}" stroke-width="3"/>')
        out.append(text(it, x + 10, y + 7, scale, K))
        x += tw + 10
    return "".join(out), y + 38


def draw_skills():
    """Skill chips and certifications."""
    w, h = 1000, 290
    b = [f'<rect width="{w}" height="{h}" fill="{W}"/>']
    b.append(box(0, 14, 620, h - 14))
    b.append(tab("SKILLS", 24, 0))
    y = 52
    for group, items in CONFIG["skills"].items():
        b.append(text(group, 36, y, 2, G3))
        c, y = chips(items, 36, y + 22, 590)
        b.append(c)
        y += 10
    x0 = 650
    b.append(box(x0, 14, w - x0, h - 14, dark=True))
    b.append(tab("CERTIFICATIONS", x0 + 24, 0, dark=False))
    y = 56
    for cert in CONFIG["certifications"]:
        for j, part in enumerate(wrap(cert, 22)):
            if j == 0:
                b.append(bullet(x0 + 36, y, W))
            b.append(text(part, x0 + 54, y, 2, G1))
            y += 24
        y += 12
    write("skills.svg", svg(w, h, "".join(b), "Skills: " + ", ".join(sum(CONFIG["skills"].values(), [])) + ". Certifications: " + ", ".join(CONFIG["certifications"])))


def draw_publications():
    w = 1000
    pubs = [wrap(pub, 74) for pub in CONFIG["publications"]]
    h = 52 + sum(len(lines) * 24 + 16 for lines in pubs) + 14
    b = [f'<rect width="{w}" height="{h}" fill="{W}"/>', box(0, 14, w, h - 14)]
    b.append(tab("PUBLICATIONS", 24, 0))
    y = 54
    for i, lines in enumerate(pubs):
        b.append(text(f"{i + 1}.", 36, y, 2, K))
        for j, part in enumerate(lines):
            b.append(text(part, 72, y, 2, K if j == 0 else G3))
            y += 24
        y += 16
    write("publications.svg", svg(w, h, "".join(b), "Publications: " + "; ".join(CONFIG["publications"])))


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
    draw_card(stats, live)
    draw_projects()
    draw_background()
    draw_skills()
    draw_publications()


if __name__ == "__main__":
    main()
