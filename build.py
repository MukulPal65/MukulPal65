"""
Galaxy-purple animated GitHub profile builder.

  python tools/build.py          -> writes README.md + assets/*.svg
  python tools/fetch_github.py   -> (optional) refreshes tools/github_data.json from GitHub

Edit CONFIG below for your words. Numbers/graphs come from tools/github_data.json.
"""
import colorsys
import datetime as dt
import html
import json
import math
import random
import re
import textwrap
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
ASSETS = ROOT / "assets"
ASSETS.mkdir(exist_ok=True)
E = html.escape

# ============================================================== CONFIG
CONFIG = {
    "name": "Mukul Pal",
    "username": "MukulPal65",
    "hello": "HI, I'M",
    "role": "MERN STACK DEVELOPER · STUDENT · @MUKULPAL65",
    "school": "SHARDA UNIVERSITY",
    "brand": "MERN DEV",
    "photo": "me.png",
    "photo_crop": 1.0,   # 1.0 = whole photo in the hero portrait; 0.6 = only upper part (use for full-body photos)  # in tools/ - transparent PNG cutout looks best
    "about_intro": [
        "I build web apps with the MERN stack and turn ideas",
        "into working products, one commit at a time.",
        "Learning in public, shipping projects, getting better every day.",
    ],
    "about_items": [  # (icon, label, lines)
        ("sparkle", "MISSION", ["Build useful things", "and keep learning daily"]),
        ("chip", "FOCUS", ["MERN stack, REST APIs", "and microservices"]),
        ("robot", "MOTTO", ["Ship small, ship often,", "improve every commit"]),
    ],
    # Featured project cards. Live stars/forks/description override these once github_data.json is synced.
    "projects": [
        {"name": "Study-AI-Assistant",
         "desc": "My AI study assistant that helps with learning and studying.",
         "lang": "", "stars": 0, "forks": 0, "updated": "Dec 2026"},
        {"name": "Localize-It",
         "desc": "Localize It, a project I am building.",
         "lang": "", "stars": 0, "forks": 0, "updated": "Dec 2026"},
    ],
    "tools": {
        "FRONTEND": ["HTML", "CSS", "JavaScript", "TypeScript", "React"],
        "BACKEND": ["Node.js", "Express", "REST APIs", "Microservices"],
        "DATABASE": ["MongoDB"],
        "TOOLS": ["Git", "GitHub", "VS Code", "npm"],
    },
    "badges": [
        ("GitHub", "https://github.com/MukulPal65", "github"),
        ("Email", "mailto:mukulp812@gmail.com", "gmail"),
    ],
}
# ===============================================================

THEME_HUE = 155  # emerald. Try 200 = blue, 25 = orange/gold, 335 = pink. (0-360)


def retheme(txt):
    """Shift every purple/violet hex colour to THEME_HUE, keeping lightness and saturation."""
    def f(m):
        r, g, b = (int(m.group(1)[i:i + 2], 16) / 255 for i in (0, 2, 4))
        h, l, sat = colorsys.rgb_to_hls(r, g, b)
        deg = h * 360
        if sat > 0.15 and 235 <= deg <= 305:
            r, g, b = colorsys.hls_to_rgb(((deg + THEME_HUE - 265) % 360) / 360, l, sat)
            return "#%02x%02x%02x" % (round(r * 255), round(g * 255), round(b * 255))
        return m.group(0)
    return re.sub(r"#([0-9a-fA-F]{6})\b", f, txt)


SECTIONS = []


def emit(h, body, defs=""):
    SECTIONS.append((h, body, defs))


SERIF = "Georgia,'Times New Roman',serif"
MONO = "'SFMono-Regular',Consolas,'Liberation Mono',Menlo,monospace"
SANS = "-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"
TODAY = dt.date.today()

DEFAULT_DATA = {"followers": 0, "following": 2, "public_repos": 13, "contributions": 138,
                "stars": 0, "forks": 0, "updated": "", "days": [], "weeks": [],
                "languages": {}, "stars_by_repo": {}, "forks_cum": [], "repos": {}}


def load_data():
    d = dict(DEFAULT_DATA)
    f = HERE / "github_data.json"
    if f.exists():
        try:
            d.update(json.loads(f.read_text(encoding="utf-8")))
        except Exception:
            pass
    return d


DATA = load_data()
LIVE = bool(DATA["days"])

COMMON_DEFS = """
<linearGradient id="bgg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0c0720"/><stop offset=".6" stop-color="#1a0f3d"/><stop offset="1" stop-color="#2b1a62"/></linearGradient>
<radialGradient id="blob"><stop offset="0" stop-color="#8b5cf6" stop-opacity=".5"/><stop offset="1" stop-color="#8b5cf6" stop-opacity="0"/></radialGradient>
<linearGradient id="edge" x1="0" x2="1"><stop offset="0" stop-color="#a78bfa"/><stop offset=".45" stop-color="#a78bfa" stop-opacity="0"/></linearGradient>
<linearGradient id="lineL" x1="0" x2="1"><stop offset="0" stop-color="#c4b5fd" stop-opacity="0"/><stop offset="1" stop-color="#f5f3ff"/></linearGradient>
<linearGradient id="lineR" x1="0" x2="1"><stop offset="0" stop-color="#f5f3ff"/><stop offset="1" stop-color="#c4b5fd" stop-opacity="0"/></linearGradient>
<filter id="glow" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="2.5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<filter id="blur8" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation="7"/></filter>
<path id="spark" d="M0,-12 Q1.5,-1.5 12,0 Q1.5,1.5 0,12 Q-1.5,1.5 -12,0 Q-1.5,-1.5 0,-12Z"/>
"""


def svg(w, h, body, defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">\n<defs>{COMMON_DEFS}{defs}</defs>\n{body}\n</svg>')


def save(name, content):
    (ASSETS / name).write_text(content, encoding="utf-8")


def stars(n, w, h, rnd):
    out = []
    for _ in range(n):
        x, y = rnd.uniform(8, w - 8), rnd.uniform(8, h - 8)
        r = rnd.choice([0.6, 0.8, 1, 1.3, 1.6])
        out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="#fff" opacity=".2"><animate attributeName="opacity" '
                   f'values=".1;.95;.1" dur="{rnd.uniform(2, 6):.1f}s" begin="-{rnd.uniform(0, 6):.1f}s" repeatCount="indefinite"/></circle>')
    return "".join(out)


def sparkles(items):
    out = []
    for i, (x, y, s) in enumerate(items):
        out.append(f'<g transform="translate({x},{y})"><g><animateTransform attributeName="transform" type="scale" '
                   f'values="{s*.45:.2f};{s*1.15:.2f};{s*.45:.2f}" dur="{3+i%3}s" begin="-{i}s" repeatCount="indefinite"/>'
                   f'<use xlink:href="#spark" fill="#f5f3ff" filter="url(#glow)"/></g></g>')
    return "".join(out)


def bg(*a, **k):
    return ""  # one shared background is drawn in assemble()


def border(*a, **k):
    return ""


def panel(x, y, w, h, accent=True):
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="#110a29" fill-opacity=".88" stroke="#34246b" stroke-width="1.3"/>'
    if accent:
        s += f'<rect x="{x+1}" y="{y}" width="{min(w,320)}" height="2.5" rx="1.2" fill="url(#edge)"/>'
    return s


ICONS = {
    "sparkle": '<path d="M0,-17 Q2,-2 17,0 Q2,2 0,17 Q-2,2 -17,0 Q-2,-2 0,-17Z" fill="#f5f3ff"/>',
    "chip": '<rect x="-11" y="-11" width="22" height="22" rx="5"/><rect x="-5" y="-5" width="10" height="10" rx="2" fill="#c4b5fd"/>'
            '<path d="M-5,-11v-6M0,-11v-6M5,-11v-6M-5,11v6M0,11v6M5,11v6M-11,-5h-6M-11,0h-6M-11,5h-6M11,-5h6M11,0h6M11,5h6"/>',
    "robot": '<rect x="-13" y="-9" width="26" height="21" rx="7"/><circle cx="-5.5" cy="1" r="2.8" fill="#f5f3ff"/><circle cx="5.5" cy="1" r="2.8" fill="#f5f3ff"/>'
             '<path d="M0,-9v-7M-4,17h8"/>',
    "globe": '<circle r="15"/><ellipse rx="6.5" ry="15"/><path d="M-15,0h30M-12,-8h24M-12,8h24"/>',
    "neural": '<g fill="#f5f3ff" stroke="none"><circle cx="-14" cy="-9" r="2.6"/><circle cx="-14" cy="0" r="2.6"/><circle cx="-14" cy="9" r="2.6"/>'
              '<circle cx="0" cy="-12" r="2.6"/><circle cx="0" cy="-4" r="2.6"/><circle cx="0" cy="4" r="2.6"/><circle cx="0" cy="12" r="2.6"/>'
              '<circle cx="14" cy="-5" r="2.6"/><circle cx="14" cy="5" r="2.6"/></g>'
              '<path stroke-width="1" d="M-14,-9L0,-12M-14,-9L0,4M-14,0L0,-4M-14,0L0,12M-14,9L0,-4M-14,9L0,12M0,-12L14,-5M0,-4L14,5M0,4L14,-5M0,12L14,5"/>',
    "cap": '<path d="M-15,-4 L0,-11 L15,-4 L0,3Z" fill="#c4b5fd"/><path d="M-8,0v7c4,4 12,4 16,0v-7"/>',
    "terminal": '<rect x="-17" y="-13" width="34" height="26" rx="4"/><path d="M-17,-6h34M-10,2l4,3l-4,3M-1,8h8" stroke-width="2"/>',
}


def icon(kind, x, y, s=1.0):
    return (f'<g transform="translate({x},{y}) scale({s})" fill="none" stroke="#f5f3ff" stroke-width="2.2" '
            f'stroke-linecap="round" stroke-linejoin="round" filter="url(#glow)">{ICONS[kind]}</g>')


def divider_body(title, kind, w=1000):
    half = len(title) * 9 + 30
    l_end, r_start = w / 2 - half - 14, w / 2 + half + 14
    return (f'<rect x="150" y="59" width="{l_end-150:.0f}" height="1.6" fill="url(#lineL)"/><rect x="{r_start:.0f}" y="59" width="{w-150-r_start:.0f}" height="1.6" fill="url(#lineR)"/>'
            f'<circle cx="{l_end:.0f}" cy="60" r="3" fill="#fff" filter="url(#glow)"/><circle cx="{r_start:.0f}" cy="60" r="3" fill="#fff" filter="url(#glow)"/>'
            f'{icon(kind, 80, 60)}{icon(kind, w-80, 60)}'
            f'<text x="{w/2}" y="72" text-anchor="middle" font-family="{SERIF}" font-style="italic" font-size="36" fill="#f5f3ff" filter="url(#glow)">{E(title)}</text>'
            f'{sparkles([(w/2-150, 30, .6), (w/2+170, 92, .5), (w/2-210, 88, .35)])}')


def divider_svg(title, kind):
    return svg(1000, 120, divider_body(title, kind))


def photo_cutout():
    p = HERE / CONFIG["photo"]
    return p if p.exists() else None


# ------------------------------------------------------------------ HERO
def dot_portrait(path, H=462, step=3.3, seed=3):
    import numpy as np
    from PIL import Image
    im = Image.open(path).convert("RGBA")
    im = im.crop(im.getchannel("A").point(lambda a: 255 if a > 40 else 0).getbbox())
    im = im.crop((0, 0, im.width, int(im.height * CONFIG.get("photo_crop", 1.0))))  # head + torso only: bigger face
    W = H * im.width / im.height
    cols, rows = int(W / step), int(H / step)
    import cv2
    rgb = np.asarray(im.convert("RGB"))
    gray = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(6, 6)).apply(cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY))
    lum = cv2.resize(gray, (cols, rows), interpolation=cv2.INTER_AREA).astype(float) / 255
    opaque = cv2.resize(np.asarray(im.getchannel("A")), (cols, rows), interpolation=cv2.INTER_AREA) >= 120
    lo, hi = np.percentile(lum[opaque], [3, 98])
    tone = np.clip((lum - lo) / max(hi - lo, 1e-3), 0, 1) ** 0.95
    rnd = random.Random(seed)
    buckets, spark = [[] for _ in range(5)], []
    for j in range(rows):
        fade = max(0.0, (j / rows - 0.78) / 0.22)
        for i in range(cols):
            if not opaque[j, i] or rnd.random() < fade ** 1.1:
                continue
            pt = f"M{i*step+step/2:.1f},{j*step+step/2:.1f}h0"
            (spark if rnd.random() < 0.03 else buckets[min(4, int(tone[j, i] * 5))]).append(pt)
    widths, cols_, ops = [0.9, 1.4, 1.9, 2.3, 2.7], ["#7c5cd6", "#a78bfa", "#c4b5fd", "#e9d5ff", "#ffffff"], [.55, .7, .85, .95, 1]
    g = ['<g id="dots" stroke-linecap="round">']
    for k in range(5):
        g.append(f'<path d="{"".join(buckets[k])}" stroke="{cols_[k]}" stroke-width="{widths[k]}" opacity="{ops[k]}" fill="none"/>')
    g.append(f'<path d="{"".join(spark)}" stroke="#fff" stroke-width="3.4" fill="none"><animate attributeName="opacity" values=".15;1;.15" dur="3.2s" repeatCount="indefinite"/></path>')
    g.append("</g>")
    return "".join(g), W


def hero():
    c, W, H = CONFIG, 1000, 480
    name = c["name"]
    size = min(86, int(470 / (max(len(name), 1) * 0.5)))
    defs = '<linearGradient id="fadeb" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1a0f3d" stop-opacity="0"/><stop offset="1" stop-color="#1a0f3d"/></linearGradient>' \
           '<linearGradient id="nm" gradientUnits="userSpaceOnUse" x1="0" x2="520" y1="0" y2="0"><stop offset="0" stop-color="#fff"/><stop offset=".6" stop-color="#e9d5ff"/><stop offset="1" stop-color="#b79cff"/></linearGradient>' \
           '<linearGradient id="ul" x1="0" x2="1"><stop offset="0" stop-color="#e9d5ff"/><stop offset="1" stop-color="#e9d5ff" stop-opacity="0"/></linearGradient>' \
           '<path id="wave" d="M20,430 q30,-26 60,-6 t60,-6 t60,8 t60,-14 t60,6 t60,-10 t60,8"/>'
    portrait = ""
    pc = photo_cutout()
    if pc:
        dots, W_p = dot_portrait(pc)
        defs += dots
        x0, y0 = 1000 - W_p - 30, 14
        portrait = f'<g transform="translate({x0:.0f},{y0})"><use xlink:href="#dots" filter="url(#blur8)" opacity=".85"/><use xlink:href="#dots"/></g>'
    body = (bg(W, H, 90, 11) + portrait +
            f'<text x="56" y="116" font-family="{MONO}" font-size="15" letter-spacing="5" fill="#d8ccff" opacity="0">{E(c["hello"])}<animate attributeName="opacity" to="1" dur="1s" fill="freeze"/></text>'
            f'<text x="52" y="{150+size*.62:.0f}" font-family="{SERIF}" font-style="italic" font-size="{size}" fill="url(#nm)" filter="url(#glow)" opacity="0">{E(name)}'
            f'<animate attributeName="opacity" to="1" begin=".3s" dur="1.2s" fill="freeze"/><animateTransform attributeName="transform" type="translate" from="-18 0" to="0 0" begin=".3s" dur="1.2s" fill="freeze"/></text>'
            f'<rect x="56" y="{150+size*.62+22:.0f}" width="330" height="1.6" fill="url(#ul)"/>'
            f'<text x="56" y="{150+size*.62+58:.0f}" font-family="{MONO}" font-size="13.5" letter-spacing="1.6" fill="#e0d7ff" font-weight="bold">{E(c["role"])}</text>'
            f'{icon("cap", 70, 150+size*.62+92, .8)}<text x="94" y="{150+size*.62+97:.0f}" font-family="{MONO}" font-size="13.5" letter-spacing="1.6" fill="#fff" font-weight="bold">{E(c["school"])}</text>'
            f'<use xlink:href="#wave" fill="none" stroke="#d8ccff" stroke-width="4.5" stroke-linecap="round" stroke-dasharray="1 9"><animate attributeName="stroke-dashoffset" from="0" to="-100" dur="5s" repeatCount="indefinite"/></use>'
            f'<g><use xlink:href="#spark" fill="#fff" transform="scale(.8)" filter="url(#glow)"/><animateMotion dur="7s" repeatCount="indefinite"><mpath xlink:href="#wave"/></animateMotion></g>'
            + sparkles([(50, 55, 1), (530, 80, 1), (420, 300, .6), (955, 330, .5), (24, 410, .5)]) + border(W, H))
    emit(H, body, defs)


# ------------------------------------------------------------------ ABOUT
def about():
    c, W = CONFIG, 1000
    y0 = 130
    lines = "".join(f'<text x="60" y="{y0+58+i*34}" font-family="{SERIF}" font-style="italic" font-size="25" fill="#f0eaff">{E(t)}</text>' for i, t in enumerate(c["about_intro"]))
    items = ""
    for i, (ic, lab, ls) in enumerate(c["about_items"]):
        x = 60 + i * 312
        items += (f'<circle cx="{x+26}" cy="{y0+215}" r="27" fill="#1b1040" stroke="#4c34a0" stroke-width="1.3"/>{icon(ic, x+26, y0+215, .85)}'
                  f'<text x="{x+68}" y="{y0+205}" font-family="{MONO}" font-size="12" letter-spacing="3" fill="#a78bfa" font-weight="bold">{E(lab)}</text>'
                  + "".join(f'<text x="{x+68}" y="{y0+228+j*20}" font-family="{SANS}" font-size="14.5" fill="#e6defc">{E(t)}</text>' for j, t in enumerate(ls)))
    H = y0 + 305
    body = (bg(W, H, 60, 5, blobs=((.15, .5, 260, 160), (.9, .7, 300, 160))) + f'<g>{divider_body("About", "sparkle")}</g>'
            + panel(0 + 10, y0, W - 20, 275) + lines + f'<rect x="60" y="{y0+168}" width="880" height="1" fill="#34246b"/>' + items + border(W, H))
    emit(H, body)


# ------------------------------------------------------------------ PROJECTS + ID CARD
def merged_projects():
    out = []
    for p in CONFIG["projects"]:
        q = dict(p)
        norm = lambda t: "".join(ch for ch in t.lower() if ch.isalnum())
        live = DATA["repos"].get(p["name"]) or next((v for k, v in DATA["repos"].items() if norm(k) == norm(p["name"])), None)
        if live:
            for k in ("desc", "lang", "stars", "forks", "updated"):
                if live.get(k) not in (None, ""):
                    q[k] = live[k]
        out.append(q)
    return out


def projects():
    c, W = CONFIG, 1000
    pr = merged_projects()[:3]
    H = max(620, 215 + len(pr) * 190 + 20)
    pc = photo_cutout()
    uri = ""
    if pc:
        import base64, io
        from PIL import Image
        im = Image.open(pc).convert("RGBA")
        im.thumbnail((420, 420))
        buf = io.BytesIO()
        im.save(buf, "PNG", optimize=True)
        uri = "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()
    cx = 240
    rnd = random.Random(4)
    bars = ""
    for i in range(22):
        hmax, dur = rnd.randint(10, 30), rnd.uniform(1.1, 2.4)
        bars += (f'<rect x="{196+i*7:.0f}" y="{520-hmax//2}" width="4" height="{hmax//2}" rx="2" fill="#e9d5ff" opacity=".9">'
                 f'<animate attributeName="height" values="5;{hmax};5" dur="{dur:.1f}s" repeatCount="indefinite"/>'
                 f'<animate attributeName="y" values="520;{520-hmax};520" dur="{dur:.1f}s" repeatCount="indefinite"/></rect>')
    photo = (f'<image xlink:href="{uri}" x="144" y="195" width="192" height="192" preserveAspectRatio="xMidYMin slice" clip-path="url(#pf)"/>' if uri else "")
    card = (
        f'<g><animateTransform attributeName="transform" type="rotate" values="-2.5 {cx} 100;2.5 {cx} 100;-2.5 {cx} 100" keyTimes="0;.5;1" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1" dur="6s" repeatCount="indefinite"/>'
        f'<rect x="{cx-17}" y="88" width="34" height="26" rx="6" fill="#6d4fd1" stroke="#c4b5fd" stroke-width="1.3"/>'
        f'<rect x="90" y="108" width="300" height="440" rx="26" fill="url(#cardg)" stroke="#a78bfa" stroke-width="2" filter="url(#glow)"/>'
        f'<rect x="{cx-60}" y="128" width="120" height="9" rx="4.5" fill="#0b0618"/>'
        f'<text x="114" y="170" font-family="{MONO}" font-size="12" letter-spacing="3" fill="#fff" font-weight="bold">{E(c["brand"])}</text>'
        f'<text x="368" y="170" text-anchor="end" font-family="{MONO}" font-size="9.5" letter-spacing="2.5" fill="#b7a5f0">ACCESS PASS</text>'
        f'<rect x="140" y="188" width="200" height="205" rx="26" fill="url(#frame)" stroke="#c4b5fd" stroke-width="2.5"/>{photo}'
        f'<text x="{cx}" y="438" text-anchor="middle" font-family="{SERIF}" font-style="italic" font-size="34" fill="#fff" filter="url(#glow)">{E(c["name"])}</text>'
        f'<text x="{cx}" y="466" text-anchor="middle" font-family="{MONO}" font-size="11" letter-spacing="2.5" fill="#f0eaff" font-weight="bold">{E(c["role"].split("·")[0].strip())}</text>'
        f'<text x="{cx}" y="486" text-anchor="middle" font-family="{MONO}" font-size="10" letter-spacing="2.5" fill="#a78bfa">{E(c["school"])}</text>'
        f'{icon("chip", 130, 524, .8)}{bars}</g>'
        f'<path d="M150,0 L{cx-6},94" stroke="#7c5cd6" stroke-width="22" stroke-linecap="butt"/><path d="M330,0 L{cx+6},94" stroke="#7c5cd6" stroke-width="22"/>'
        f'<path d="M150,0 L{cx-6},94" stroke="#c4b5fd" stroke-width="2" stroke-dasharray="4 6" opacity=".8"/><path d="M330,0 L{cx+6},94" stroke="#c4b5fd" stroke-width="2" stroke-dasharray="4 6" opacity=".8"/>'
    )
    cards = ""
    for i, p in enumerate(pr):
        y = 195 + i * 190
        d = textwrap.wrap(p["desc"], 46)[:3]
        cards += (panel(450, y, 510, 170) + f'<rect x="478" y="{y+34}" width="68" height="68" rx="16" fill="#1b1040" stroke="#3b2a7a"/>{icon("terminal", 512, y+68, 1.15)}'
                  f'<text x="574" y="{y+52}" font-family="{MONO}" font-size="{min(20, 366/(len(p["name"])*0.6)):.1f}" font-weight="bold" fill="#fff">{E(p["name"])}</text>'
                  + "".join(f'<text x="574" y="{y+80+j*22}" font-family="{SANS}" font-size="15" fill="#c9bdf0">{E(t)}</text>' for j, t in enumerate(d)) +
                  (f'<circle cx="578" cy="{y+147}" r="5.5" fill="#facc15"/><text x="592" y="{y+152}" font-family="{SANS}" font-size="13.5" fill="#e0d7ff">{E(p["lang"])}</text>' if p["lang"] else "") +
                  f'<text x="680" y="{y+152}" font-family="{SANS}" font-size="13.5" fill="#e0d7ff">&#9733; {p["stars"]}</text>'
                  f'<text x="740" y="{y+152}" font-family="{SANS}" font-size="13.5" fill="#e0d7ff">&#9095; {p["forks"]}</text>'
                  f'<text x="940" y="{y+152}" text-anchor="end" font-family="{MONO}" font-size="10.5" letter-spacing="2" fill="#9f92cf">UPDATED {E(str(p["updated"]).upper())}</text>')
    defs = ('<linearGradient id="cardg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#1c1046"/><stop offset="1" stop-color="#2f1b78"/></linearGradient>'
            '<linearGradient id="frame" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3a2291"/><stop offset="1" stop-color="#150b36"/></linearGradient>'
            '<clipPath id="pf"><rect x="140" y="188" width="200" height="205" rx="26"/></clipPath>')
    body = (bg(W, H, 70, 9) + card +
            f'<text x="450" y="90" font-family="{MONO}" font-size="12.5" letter-spacing="3.5" fill="#d8ccff" font-weight="bold">MY PROJECTS · GITHUB.COM/{E(c["username"].upper())}</text>'
            f'<text x="450" y="148" font-family="{SERIF}" font-style="italic" font-size="50" fill="#f5f3ff" filter="url(#glow)">From idea to production.</text>'
            + cards + sparkles([(960, 40, .6), (430, H - 40, .5)]) + border(W, H))
    emit(H, body, defs)


# ------------------------------------------------------------------ STATS
def nice_ticks(m):
    if m <= 3:
        return 3, [0, 1, 2, 3]
    step = math.ceil(m / 3)
    return step * 3, [0, step, step * 2, step * 3]


def line_chart(x, y, w, h, vals, dates, label, title, accent="#a78bfa", fill=True, peak_word="on", unit=""):
    px0, px1, py0, py1 = x + 48, x + w - 26, y + 108, y + h - 46
    top, ticks = nice_ticks(max(vals) if vals else 0)
    n = len(vals)
    pts = [(px0 + (px1 - px0) * i / max(n - 1, 1), py1 - (py1 - py0) * v / top) for i, v in enumerate(vals)]
    d = "M" + " L".join(f"{a:.1f},{b:.1f}" for a, b in pts)
    s = panel(x, y, w, h) + (f'<text x="{x+22}" y="{y+34}" font-family="{MONO}" font-size="11" letter-spacing="3" fill="#a78bfa" font-weight="bold">{label}</text>'
                              f'<text x="{x+22}" y="{y+64}" font-family="{SERIF}" font-style="italic" font-size="23" fill="#fff">{title}</text>')
    for t in ticks:
        yy = py1 - (py1 - py0) * t / top
        s += (f'<line x1="{px0}" x2="{px1}" y1="{yy:.1f}" y2="{yy:.1f}" stroke="#2c1f5c" stroke-width="1"/>'
              f'<text x="{px0-12}" y="{yy+4:.1f}" text-anchor="end" font-family="{SANS}" font-size="11.5" fill="#a99ad8">{t}</text>')
    if dates:
        for i in (0, n // 2, n - 1):
            ax = pts[i][0]
            s += f'<text x="{ax:.1f}" y="{py1+24}" text-anchor="{"start" if i==0 else "end" if i==n-1 else "middle"}" font-family="{SANS}" font-size="11.5" fill="#a99ad8">{dates[i].strftime("%b")} {dates[i].day}</text>'
    if fill and n > 1:
        s += (f'<path d="{d} L{px1},{py1} L{px0},{py1}Z" fill="{accent}" opacity=".16"/>')
    L = sum(math.hypot(pts[k+1][0] - pts[k][0], pts[k+1][1] - pts[k][1]) for k in range(len(pts) - 1)) + 2
    s += (f'<path d="{d}" fill="none" stroke="{accent}" stroke-width="2.6" stroke-linejoin="round" stroke-linecap="round" stroke-dasharray="{L:.0f} {L:.0f}" stroke-dashoffset="0">'
          f'<animate attributeName="stroke-dashoffset" from="{L:.0f}" to="0" dur="2.2s" fill="freeze"/></path>')
    if vals and max(vals) > 0:
        i = max(range(n), key=lambda k: vals[k])
        px, py = pts[i]
        s += (f'<circle cx="{px:.1f}" cy="{py:.1f}" r="5" fill="#0c0720" stroke="#e9d5ff" stroke-width="2"><animate attributeName="r" values="4;7;4" dur="2.4s" repeatCount="indefinite"/></circle>'
              f'<text x="{min(max(px, px0+60), px1-60):.1f}" y="{py-13:.1f}" text-anchor="middle" font-family="{SANS}" font-size="12.5" font-weight="bold" fill="#fff">{vals[i]}{unit} {peak_word} {dates[i].strftime("%b")} {dates[i].day}</text>')
    else:
        s += f'<text x="{(px0+px1)/2}" y="{(py0+py1)/2-8}" text-anchor="middle" font-family="{SANS}" font-size="12.5" fill="#8f82c4">no activity yet</text>'
    return s


PAL = ["#a78bfa", "#22b8cf", "#d4952a", "#f472b6"]


def donut(x, y, w, h, data, label, title, center_label, unit_fmt):
    s = panel(x, y, w, h) + (f'<text x="{x+22}" y="{y+34}" font-family="{MONO}" font-size="11" letter-spacing="3" fill="#a78bfa" font-weight="bold">{label}</text>'
                              f'<text x="{x+22}" y="{y+64}" font-family="{SERIF}" font-style="italic" font-size="23" fill="#fff">{title}</text>')
    cx, cy, r = x + 112, y + 148, 62
    C = 2 * math.pi * r
    items = sorted(data.items(), key=lambda kv: -kv[1])
    tot = sum(v for _, v in items)
    if tot <= 0:
        s += (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#3b2a7a" stroke-width="16" stroke-dasharray="4 7"/>'
              f'<text x="{cx}" y="{cy+6}" text-anchor="middle" font-family="{SERIF}" font-style="italic" font-size="26" fill="#cbbdf5">—</text>'
              f'<text x="{x+222}" y="{cy+4}" font-family="{SANS}" font-size="13.5" fill="#8f82c4">Fills in after the first sync</text>')
        return s
    top = items[:3] + ([("Other", sum(v for _, v in items[3:]))] if len(items) > 3 else [])
    off = 0
    for i, (k, v) in enumerate(top):
        ln = C * v / tot
        s += (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{PAL[i]}" stroke-width="16" stroke-dasharray="{ln:.2f} {C-ln:.2f}" '
              f'stroke-dashoffset="{-off:.2f}" transform="rotate(-90 {cx} {cy})"/>')
        off += ln
        s += (f'<rect x="{x+222}" y="{cy-44+i*34}" width="14" height="14" rx="3.5" fill="{PAL[i]}"/>'
              f'<text x="{x+246}" y="{cy-32+i*34}" font-family="{SANS}" font-size="14" fill="#f0eaff">{E(k[:20])}</text>'
              f'<text x="{x+w-24}" y="{cy-32+i*34}" text-anchor="end" font-family="{SANS}" font-size="12.5" fill="#bfb2ec">{unit_fmt(v)} · {round(100*v/tot)}%</text>')
    s += (f'<text x="{cx}" y="{cy+6}" text-anchor="middle" font-family="{SERIF}" font-style="italic" font-size="28" fill="#fff">{len(items) if center_label=="LANGUAGES" else tot}</text>'
          f'<text x="{cx}" y="{cy+24}" text-anchor="middle" font-family="{MONO}" font-size="9" letter-spacing="2" fill="#a99ad8">{center_label}</text>')
    return s


def kb(v):
    return f"{v/1024:.1f} KB"


def stats():
    W, H, y0 = 1000, 880, 130
    d = DATA
    days = d["days"][-30:]
    vals = [x["count"] for x in days] if days else [0] * 30
    dates = [dt.date.fromisoformat(x["date"]) for x in days] if days else [TODAY - dt.timedelta(days=29 - i) for i in range(30)]
    fk = (d["forks_cum"] or [0] * 30)[-30:]
    tiles = [("STARS", d["stars"], "across my repos"), ("FORKS", d["forks"], "people building on it"), ("FOLLOWERS", d["followers"], "on GitHub"),
             ("CONTRIBUTIONS", d["contributions"], "last 12 months"), ("PUBLIC REPOS", d["public_repos"], "on GitHub")]
    tw = (W - 64 - 4 * 14) / 5
    t = ""
    for i, (lab, v, sub) in enumerate(tiles):
        x = 32 + i * (tw + 14)
        t += (panel(x, y0 + 22, tw, 106) + f'<text x="{x+18}" y="{y0+52}" font-family="{MONO}" font-size="10.5" letter-spacing="2.6" fill="#b7a5f0" font-weight="bold">{lab}</text>'
              f'<text x="{x+18}" y="{y0+100}" font-family="{SERIF}" font-style="italic" font-size="46" fill="#fff" filter="url(#glow)">{v}</text>'
              f'<text x="{x+18}" y="{y0+119}" font-family="{SANS}" font-size="11.5" fill="#a99ad8">{sub}</text>')
    cw = (W - 64 - 16) / 2
    body = (bg(W, H, 70, 21) + f'<g>{divider_body("GitHub Stats & Graphs", "chip")}</g>' + t
            + line_chart(32, y0 + 148, cw, 252, vals, dates, "ACTIVITY · LAST 30 DAYS", "Contributions per day", peak_word="on")
            + line_chart(32 + cw + 16, y0 + 148, cw, 252, fk, dates, "COMMUNITY · LAST 30 DAYS", "Forks of my repos, cumulative", peak_word="forks", unit="")
            + donut(32, y0 + 416, cw, 240, d["languages"], "CODE · BY BYTES", "Languages I build in", "LANGUAGES", kb)
            + donut(32 + cw + 16, y0 + 416, cw, 240, d["stars_by_repo"], "STARS · BY REPO", "Where the stars landed", "STARS", lambda v: str(v))
            + f'<text x="{W-32}" y="{H-24}" text-anchor="end" font-family="{MONO}" font-size="10" letter-spacing="2.5" fill="#7d70b3">'
              f'{"LIVE FROM GITHUB · UPDATED " + E(str(d["updated"]).upper()) if LIVE else "WAITING FOR FIRST SYNC · RUN THE UPDATE WORKFLOW"}</text>' + border(W, H))
    emit(H, body)


# ------------------------------------------------------------------ NEURAL COMMITS
def commits():
    W, H = 1000, 440
    weeks = [w for w in DATA["weeks"]][-53:] or []
    while len(weeks) < 53:
        weeks.insert(0, [0] * 7)
    flat = [c for w in weeks for c in w]
    mx = max(flat) if flat else 0
    active = sum(1 for c in flat if c > 0)
    tokens = DATA["contributions"]
    colors = ["#1b1240", "#4a2fa0", "#7c5cd6", "#b79cff", "#f3e8ff"]
    cell, gx, gy = 14, 45, 205
    pitch = (910 - cell) / 52
    rnd = random.Random(2)
    cells = ""
    for i, wk in enumerate(weeks):
        for j, c in enumerate(wk[:7]):
            lv = 0 if c == 0 or mx == 0 else min(4, 1 + int(3.99 * c / mx))
            anim = (f'<animate attributeName="opacity" values="1;.55;1" dur="{rnd.uniform(2,5):.1f}s" begin="-{rnd.uniform(0,4):.1f}s" repeatCount="indefinite"/>' if lv >= 3 else "")
            cells += f'<rect x="{gx+i*pitch:.1f}" y="{gy+j*pitch:.1f}" width="{cell}" height="{cell}" rx="3" fill="{colors[lv]}">{anim}</rect>'
    gh = pitch * 6 + cell
    defs = ('<linearGradient id="beam" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff" stop-opacity=".6"/></linearGradient>')
    body = (bg(W, H, 40, 31) + f'<g>{divider_body("Neural Commits", "neural")}</g>' + panel(10, 130, W - 20, 290)
            + f'<rect x="35" y="152" width="50" height="50" rx="13" fill="#1b1040" stroke="#3b2a7a"/>' + icon("neural", 60, 177, .85)
            + f'<text x="100" y="168" font-family="{MONO}" font-size="12" letter-spacing="2.8" fill="#a78bfa" font-weight="bold">MODEL.TRAIN(COMMITS=@{E(CONFIG["username"].upper())})</text>'
            + f'<text x="100" y="192" font-family="{SANS}" font-size="24" font-weight="bold" fill="#fff">Neural Commits</text>'
            + f'<text x="965" y="168" text-anchor="end" font-family="{MONO}" font-size="12" letter-spacing="2.5" fill="#9f92cf">53 WEEKS · {tokens} TOKENS</text>'
            + cells
            + f'<rect x="{gx}" y="{gy}" width="60" height="{gh:.0f}" fill="url(#beam)" opacity=".6"><animate attributeName="x" values="{gx};{gx+840}" dur="8s" repeatCount="indefinite"/></rect>'
            + f'<rect x="{gx}" y="{gy+gh+22:.0f}" width="910" height="4" rx="2" fill="#2a1d5c"/>'
            + f'<rect x="{gx}" y="{gy+gh+22:.0f}" width="0" height="4" rx="2" fill="#b79cff"><animate attributeName="width" values="0;910" dur="8s" repeatCount="indefinite"/></rect>'
            + f'<text x="{gx}" y="{gy+gh+54:.0f}" font-family="{MONO}" font-size="12" letter-spacing="2.5" fill="#9f92cf">TRAINING… READING {active} ACTIVE DAYS</text>'
            + f'<text x="{gx+910}" y="{gy+gh+54:.0f}" text-anchor="end" font-family="{MONO}" font-size="12" letter-spacing="2.5" fill="#9f92cf">LOSS ↓ CURIOSITY ↑</text>' + border(W, H))
    emit(H, body, defs)


# ------------------------------------------------------------------ TOOLS
def tools():
    W, y = 1000, 130
    cats = CONFIG["tools"]
    total = sum(len(v) for v in cats.values())
    rows = ""
    yy = y + 100
    for cat, items in cats.items():
        yy += 30
        rows += f'<text x="40" y="{yy}" font-family="{MONO}" font-size="12.5" letter-spacing="3.5" fill="#a78bfa" font-weight="bold">{E(cat)}</text>'
        yy += 14
        x = 40
        for it in items:
            cw = len(it) * 9.6 + 52
            if x + cw > W - 50:
                x, yy = 40, yy + 46
            rows += (f'<rect x="{x}" y="{yy}" width="{cw:.0f}" height="34" rx="17" fill="#1a1040" stroke="#3b2a7a" stroke-width="1.3"/>'
                     f'<use xlink:href="#spark" transform="translate({x+20},{yy+17}) scale(.5)" fill="#e9d5ff"/>'
                     f'<text x="{x+36}" y="{yy+22}" font-family="{SANS}" font-size="15" font-weight="600" fill="#f5f3ff">{E(it)}</text>')
            x += cw + 12
        yy += 34 + 8
    H = yy + 40
    body = (bg(W, H, 50, 41) + f'<g>{divider_body("Tech Stack & Tools", "robot")}</g>' + panel(10, y, W - 20, H - y - 20)
            + f'<rect x="38" y="{y+22}" width="56" height="56" rx="14" fill="#1b1040" stroke="#3b2a7a"/>'
            + f'<text x="116" y="{y+44}" font-family="{MONO}" font-size="12" letter-spacing="3" fill="#a78bfa" font-weight="bold">THE STACK</text>'
            + f'<text x="116" y="{y+74}" font-family="{SANS}" font-size="28" font-weight="bold" fill="#fff">What I build with</text>'
            + f'<text x="{W-38}" y="{y+44}" text-anchor="end" font-family="{MONO}" font-size="12" letter-spacing="2.5" fill="#9f92cf">{total} TOOLS</text>'
            + f'<rect x="38" y="{y+96}" width="{W-76}" height="1" fill="#34246b"/>'
            + f'<g transform="translate(66,{y+50}) scale(.75)" fill="#e9d5ff"><rect x="-14" y="-14" width="12" height="12" rx="3" fill="none" stroke="#e9d5ff" stroke-width="2"/><rect x="2" y="-14" width="12" height="12" rx="3" fill="none" stroke="#e9d5ff" stroke-width="2"/><rect x="-14" y="2" width="12" height="12" rx="3" fill="none" stroke="#e9d5ff" stroke-width="2"/><rect x="2" y="2" width="12" height="12" rx="3"/></g>'
            + rows + border(W, H))
    emit(H, body)


def assemble():
    W = 1000
    total = sum(h for h, _, _ in SECTIONS)
    rnd = random.Random(5)
    parts = [f'<rect width="{W}" height="{total}" rx="20" fill="url(#bgg)"/>']
    for k in range(total // 650 + 1):
        parts.append(f'<ellipse cx="{(.18 if k % 2 == 0 else .85) * W:.0f}" cy="{k*650+320}" rx="340" ry="190" fill="url(#blob)"/>')
    parts.append(stars(210, W, total, rnd))
    y, defs = 0, ""
    for h, b, d in SECTIONS:
        parts.append(f'<g transform="translate(0,{y})">{b}</g>')
        y += h
        defs += d
    save("profile.svg", retheme(svg(W, total, "".join(parts), defs)))


def readme():
    c = CONFIG
    bgc, fgc = retheme("#1a0b3b")[1:], retheme("#c084fc")[1:]
    badges = " ".join(
        f'<a href="{u}"><img src="https://img.shields.io/badge/{n}-{bgc}?style=for-the-badge&logo={lg}&logoColor={fgc}" alt="{n}" /></a>'
        for n, u, lg in c["badges"])
    out = f"""<div align="center">

<img src="assets/profile.svg" alt="{E(c["name"])} - {E(c["role"])}" width="100%" />

{badges}

<sub>✉ <a href="mailto:mukulp812@gmail.com">mukulp812@gmail.com</a></sub>

</div>
"""
    (ROOT / "README.md").write_text(retheme(out), encoding="utf-8")


if __name__ == "__main__":
    for old in ASSETS.glob("*.svg"):
        old.unlink()
    hero()
    about()
    projects()
    stats()
    commits()
    tools()
    emit(120, divider_body("Connect", "globe"))
    assemble()
    readme()
    print("Built README.md + assets/profile.svg", "(live data)" if LIVE else "(seed data - run fetch_github.py or the workflow for live graphs)")
