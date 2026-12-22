"""Draws the animated SVGs in assets/ (everything except stats.svg).

    python scripts/art.py

Pure stdlib. Animations are CSS @keyframes and SMIL only, fonts are system
stacks, nothing is loaded from outside the file, so GitHub renders it all
inside a plain <img>.
"""
import math
import random
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"

SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"

BG0, BG1 = "#1d0f24", "#2d1434"      # cocoa-plum night
CREAM, MUTED = "#fff1e6", "#c9a3b9"
PINK, HOT = "#ff8fc7", "#ff5fa2"
DOUGH, DOUGH_DARK = "#eba45b", "#bf7434"
SPRINKLES = ["#ffd166", "#7ee0ff", "#b9a2ff", "#8ee88a", "#ff6b8b", "#fff6e9"]
GLAZES = {  # top, rim
    "pink": ("#ff8fc7", "#ff6fb1"),
    "choc": ("#7a4330", "#5c2f20"),
    "vanilla": ("#fff0d6", "#f0d3a6"),
    "matcha": ("#a6d98b", "#7fbf62"),
    "blue": ("#8fd3ff", "#62b8ee"),
    "lilac": ("#cdb4ff", "#a98cf0"),
}


def f(x):
    return f"{x:.2f}".rstrip("0").rstrip(".")


def svg_open(w, h, label, extra=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" role="img" aria-label="{label}"{extra}>')


def smooth_closed(pts):
    """Closed Catmull-Rom spline through pts, as cubic beziers."""
    n = len(pts)
    d = f"M{f(pts[0][0])},{f(pts[0][1])}"
    for i in range(n):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d += f"C{f(c1[0])},{f(c1[1])} {f(c2[0])},{f(c2[1])} {f(p2[0])},{f(p2[1])}"
    return d + "Z"


def sprinkle(x, y, rot, color, ln=7.0, w=2.4, extra=""):
    return (f'<rect x="{f(x - ln / 2)}" y="{f(y - w / 2)}" width="{f(ln)}" height="{f(w)}" '
            f'rx="{f(w / 2)}" fill="{color}" transform="rotate({f(rot)} {f(x)} {f(y)})"{extra}/>')


def star(s, fill, extra=""):
    """4-point sparkle centered on 0,0."""
    return (f'<path d="M0,{f(-s)}Q0,0 {f(s)},0Q0,0 0,{f(s)}Q0,0 {f(-s)},0Q0,0 0,{f(-s)}Z" '
            f'fill="{fill}"{extra}/>')


def donut(r, glaze="pink", seed=1, n_sprinkles=None, spin_class=None, face=False,
          shine=True, sprinkle_colors=SPRINKLES):
    """A top-down donut centered on 0,0. The hole is see-through.
    spin_class goes on the part that may rotate (dough, glaze, sprinkles);
    the shadow, highlight and face stay put."""
    rng = random.Random(seed)
    ri = r * 0.32
    top, rim = GLAZES[glaze]
    mid, sw = (r + ri) / 2, r - ri
    back = (f'<circle r="{f(mid)}" cy="{f(r * .07)}" fill="none" stroke="{DOUGH_DARK}" '
            f'stroke-width="{f(sw)}"/>')
    body = [f'<circle r="{f(mid)}" fill="none" stroke="{DOUGH}" stroke-width="{f(sw)}"/>']
    ph = [rng.uniform(0, 6.3) for _ in range(3)]
    outer = [((r * .85 + r * .055 * math.sin(5 * a + ph[0]) + r * .03 * math.sin(9 * a + ph[1])) * math.cos(a),
              (r * .85 + r * .055 * math.sin(5 * a + ph[0]) + r * .03 * math.sin(9 * a + ph[1])) * math.sin(a))
             for a in (i * math.tau / 40 for i in range(40))]
    inner = [((ri * 1.25 + ri * .1 * math.sin(4 * a + ph[2])) * math.cos(a),
              (ri * 1.25 + ri * .1 * math.sin(4 * a + ph[2])) * math.sin(a))
             for a in (i * math.tau / 24 for i in range(24))]
    gpath = smooth_closed(outer) + smooth_closed(inner)
    body.append(f'<path d="{gpath}" fill="{top}" fill-rule="evenodd" stroke="{rim}" '
                f'stroke-width="{f(max(1, r * .035))}"/>')
    avoid = []
    if face:
        avoid = [(-r * .3, -r * .55, r * .22), (r * .3, -r * .55, r * .22), (0, r * .6, r * .26),
                 (-r * .5, -r * .38, r * .14), (r * .5, -r * .38, r * .14)]
    n = n_sprinkles if n_sprinkles is not None else max(6, int(r * .5))
    lo, hi = ri * 1.55, r * .74
    for k in range(n):
        # stratified angle + rotating radial band keeps them evenly spread;
        # slots that land on the face are simply skipped
        a = (k + rng.uniform(.1, .9)) / n * math.tau
        rad = lo + (hi - lo) * ((k % 3) / 3 + rng.uniform(0, 1 / 3))
        x, y = rad * math.cos(a), rad * math.sin(a)
        if any(math.hypot(x - ax, y - ay) < ar for ax, ay, ar in avoid):
            continue
        body.append(sprinkle(x, y, rng.uniform(0, 180), sprinkle_colors[k % len(sprinkle_colors)],
                             ln=r * .17, w=r * .06))
    spin = f' class="{spin_class}"' if spin_class else ""
    out = back + f"<g{spin}>" + "".join(body) + "</g>"
    if shine:
        a0, a1 = math.radians(200), math.radians(245)
        hr = r * .7
        out += (f'<path d="M{f(hr * math.cos(a0))},{f(hr * math.sin(a0))}A{f(hr)},{f(hr)} 0 0 1 '
                f'{f(hr * math.cos(a1))},{f(hr * math.sin(a1))}" fill="none" stroke="#fff" '
                f'stroke-opacity=".55" stroke-width="{f(r * .07)}" stroke-linecap="round"/>'
                f'<circle cx="{f(hr * math.cos(math.radians(258)))}" cy="{f(hr * math.sin(math.radians(258)))}" '
                f'r="{f(r * .035)}" fill="#fff" fill-opacity=".55"/>')
    if face:
        out += face_parts(r)
    return out


def face_parts(r, blink_class="blink"):
    ex, ey = r * .3, r * .55
    eye = lambda x: (f'<ellipse cx="{f(x)}" cy="{f(-ey)}" rx="{f(r * .075)}" ry="{f(r * .1)}" fill="#2b1420"/>'
                     f'<circle cx="{f(x + r * .025)}" cy="{f(-ey - r * .035)}" r="{f(r * .028)}" fill="#fff"/>')
    return (f'<g class="{blink_class}" style="transform-origin:0 {f(-ey)}px">{eye(-ex)}{eye(ex)}</g>'
            f'<ellipse cx="{f(-r * .5)}" cy="{f(-r * .38)}" rx="{f(r * .09)}" ry="{f(r * .055)}" fill="{HOT}" fill-opacity=".55"/>'
            f'<ellipse cx="{f(r * .5)}" cy="{f(-r * .38)}" rx="{f(r * .09)}" ry="{f(r * .055)}" fill="{HOT}" fill-opacity=".55"/>'
            f'<path d="M{f(-r * .12)},{f(r * .56)}Q0,{f(r * .7)} {f(r * .12)},{f(r * .56)}" fill="none" '
            f'stroke="#2b1420" stroke-width="{f(r * .045)}" stroke-linecap="round"/>')


def keyframes(name, frames, total, prop="transform"):
    """frames: [(t_seconds, value, timing_fn_or_None)] -> @keyframes over a cycle of `total`."""
    out = []
    for t, v, ease in frames:
        pct = max(0.0, min(100.0, t / total * 100))
        tf = f"animation-timing-function:{ease};" if ease else ""
        out.append(f"{pct:.3f}%{{{prop}:{v};{tf}}}")
    return f"@keyframes {name}{{{''.join(out)}}}"


BLINK_CSS = ("@keyframes blink{0%,92%,100%{transform:scaleY(1)}95%{transform:scaleY(.1)}}"
             ".blink{animation:blink 4.2s infinite}")


# --------------------------------------------------------------------------- header
TYPED = [
    "i leave sprinkles in the code.",
    "i pair on pull requests.",
    "currently baking: myshopee.",
    "fuelled by sugar & coffee.",
]


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def typed_line(x0, y, cw, phrases, size=22, color=CREAM):
    """Per-character SMIL typing with real backspacing. Every glyph sits on a
    fixed grid, so it lines up whatever monospace font the viewer has."""
    t_type, t_hold, t_del, t_gap = .065, 1.9, .028, .4
    spans, cursor_x, cursor_t = [], [], []
    t = .6
    sched = []
    for p in phrases:
        n = len(p)
        start = t
        appear = [start + i * t_type for i in range(n)]
        t = start + n * t_type + t_hold
        gone = [t + (n - 1 - i) * t_del for i in range(n)]
        t += n * t_del + t_gap
        sched.append((p, appear, gone))
    T = t
    for k, (p, appear, gone) in enumerate(sched):
        for i, ch in enumerate(p):
            if ch == " ":
                continue
            a, b = appear[i] / T, gone[i] / T
            base = "1" if k == 0 else "0"
            spans.append(
                f'<tspan x="{f(x0 + i * cw)}" fill-opacity="{base}">{esc(ch)}'
                f'<animate attributeName="fill-opacity" values="0;1;0" keyTimes="0;{a:.4f};{b:.4f}" '
                f'calcMode="discrete" dur="{T:.2f}s" repeatCount="indefinite"/></tspan>')
    # cursor positions: after each keystroke / deletion
    events = [(0, 0)]
    for p, appear, gone in sched:
        n = len(p)
        for i in range(n):
            events.append((appear[i], i + 1))
        for i in reversed(range(n)):
            events.append((gone[i], i))
    events.sort()
    vals = ";".join(f(x0 + c * cw) for _, c in events)
    kts = ";".join(f"{tt / T:.4f}" for tt, _ in events)
    cursor = (f'<rect class="caret" x="{f(x0 + len(phrases[0]) * cw)}" y="{f(y - size * .82)}" width="{f(cw * .8)}" '
              f'height="{f(size * 1.05)}" rx="2" fill="{HOT}">'
              f'<animate attributeName="x" values="{vals}" keyTimes="{kts}" calcMode="discrete" '
              f'dur="{T:.2f}s" repeatCount="indefinite"/></rect>')
    text = (f'<text y="{f(y)}" font-family="{MONO}" font-size="{size}" fill="{color}" '
            f'xml:space="preserve">{"".join(spans)}</text>')
    return text + cursor


def chip(x, y, label, color):
    cw = 8.4
    w = len(label) * cw + 26
    return (f'<g><rect x="{f(x)}" y="{f(y - 17)}" width="{f(w)}" height="26" rx="13" fill="{color}" '
            f'fill-opacity=".14" stroke="{color}" stroke-opacity=".55"/>'
            f'<text x="{f(x + 13)}" y="{f(y)}" font-family="{MONO}" font-size="14" fill="{color}" '
            f'textLength="{f(len(label) * cw)}" lengthAdjust="spacingAndGlyphs">{esc(label)}</text></g>'), w


def header():
    W, H = 1000, 360
    rng = random.Random(7)
    css = [
        "@keyframes fall{from{transform:translateY(0) rotate(0)}to{transform:translateY(420px) rotate(540deg)}}",
        ".fall{animation:fall linear infinite}",
        "@keyframes bob{0%,100%{transform:translateY(0) rotate(-5deg)}50%{transform:translateY(-14px) rotate(5deg)}}",
        ".bob{animation:bob 3.6s ease-in-out infinite}",
        "@keyframes shadow{0%,100%{transform:scale(1);opacity:.5}50%{transform:scale(.8);opacity:.28}}",
        ".shadow{animation:shadow 3.6s ease-in-out infinite}",
        "@keyframes twinkle{0%,100%{transform:scale(0) rotate(0)}50%{transform:scale(1) rotate(90deg)}}",
        ".tw{animation:twinkle 2.4s ease-in-out infinite;transform:scale(0)}",
        "@keyframes rise{from{opacity:0;transform:translateY(14px)}}",
        ".rise{animation:rise .9s cubic-bezier(.2,.8,.2,1) both}",
        "@keyframes caret{0%,100%{opacity:1}50%{opacity:.15}}",
        ".caret{animation:caret 1s steps(1) infinite}",
        "@keyframes drift{0%,100%{transform:translate(0,0)}50%{transform:translate(18px,-10px)}}",
        ".drift{animation:drift 9s ease-in-out infinite}",
        BLINK_CSS,
    ]
    o = [svg_open(W, H, "hey, i'm donut. i leave sprinkles in the code and pair on pull requests."),
         "<defs>",
         f'<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{BG0}"/>'
         f'<stop offset="1" stop-color="{BG1}"/></linearGradient>',
         f'<radialGradient id="gp" cx="800" cy="185" r="270" gradientUnits="userSpaceOnUse">'
         f'<stop offset="0" stop-color="{HOT}" stop-opacity=".38"/><stop offset="1" stop-color="{HOT}" stop-opacity="0"/></radialGradient>',
         '<radialGradient id="gw" cx="120" cy="380" r="340" gradientUnits="userSpaceOnUse">'
         '<stop offset="0" stop-color="#ffb347" stop-opacity=".2"/><stop offset="1" stop-color="#ffb347" stop-opacity="0"/></radialGradient>',
         '<linearGradient id="tg" x1="64" y1="0" x2="600" y2="0" gradientUnits="userSpaceOnUse">'
         '<stop offset="0" stop-color="#ffc2e0"/><stop offset=".5" stop-color="#ff7ab8"/><stop offset="1" stop-color="#ffb86b"/></linearGradient>',
         '<linearGradient id="sh" x1="-260" y1="0" x2="-60" y2="0" gradientUnits="userSpaceOnUse">'
         '<stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".85"/>'
         '<stop offset="1" stop-color="#fff" stop-opacity="0"/>'
         '<animateTransform attributeName="gradientTransform" type="translate" values="0;0;900" keyTimes="0;.55;1" '
         'dur="6s" repeatCount="indefinite"/></linearGradient>',
         f'<clipPath id="card"><rect width="{W}" height="{H}" rx="26"/></clipPath>',
         "</defs>",
         f"<style>{''.join(css)}</style>",
         '<g clip-path="url(#card)">',
         f'<rect width="{W}" height="{H}" fill="url(#bg)"/>',
         f'<rect width="{W}" height="{H}" fill="url(#gp)"/><rect width="{W}" height="{H}" fill="url(#gw)"/>']
    # faint dots grid
    o.append('<g fill="#fff" fill-opacity=".05">' + "".join(
        f'<circle cx="{x}" cy="{y}" r="1.2"/>' for x in range(20, W, 40) for y in range(20, H, 40)) + "</g>")
    # falling sprinkles
    o.append('<g opacity=".7">')
    for i in range(30):
        x = rng.uniform(10, W - 10)
        dur = rng.uniform(7, 13)
        o.append(f'<g transform="translate({f(x)} -30)"><g class="fall" style="animation-duration:{f(dur)}s;'
                 f'animation-delay:-{f(rng.uniform(0, dur))}s">'
                 + sprinkle(0, 0, rng.uniform(0, 180), SPRINKLES[i % 6], ln=rng.uniform(7, 11), w=3) + "</g></g>")
    o.append("</g>")
    # text block
    o.append(f'<g class="rise"><text x="64" y="92" font-family="{MONO}" font-size="15" fill="{MUTED}">'
             f'<tspan fill="{PINK}">notsodonut@bakery</tspan>:<tspan fill="#7ee0ff">~</tspan>$ whoami</text></g>')
    title = (f'x="60" y="158" font-family="{SANS}" font-size="64" font-weight="800" letter-spacing="-1"')
    o.append(f'<g class="rise" style="animation-delay:.15s"><text {title} fill="url(#tg)">hey, i\'m donut</text>'
             f'<text {title} fill="url(#sh)">hey, i\'m donut</text></g>')
    o.append(f'<g class="rise" style="animation-delay:.3s"><text x="64" y="212" font-family="{MONO}" font-size="22" '
             f'fill="{HOT}">&gt;</text>' + typed_line(92, 212, 13.2, TYPED) + "</g>")
    x = 64
    chips = [("html", "#ffb86b"), ("node.js", "#8ee88a"), ("mongodb", "#7ee0ff"), ("css", "#b9a2ff"), ("sprinkles", PINK)]
    o.append('<g class="rise" style="animation-delay:.45s">')
    for label, col in chips:
        s, w = chip(x, 262, label, col)
        o.append(s)
        x += w + 10
    o.append("</g>")
    o.append(f'<g class="rise" style="animation-delay:.6s"><text x="64" y="318" font-family="{SANS}" font-size="14" '
             f'fill="{MUTED}">typical donut · baking since 2023 · pairs well with coffee</text></g>')
    # mascot
    o.append(f'<g transform="translate(800 318)"><ellipse class="shadow" rx="92" ry="12" fill="#000"/></g>')
    o.append('<g transform="translate(800 178)"><g class="bob">' + donut(118, "pink", seed=3, face=True) + "</g></g>")
    for i, (sx, sy, s, c) in enumerate([(668, 70, 11, "#ffd166"), (940, 96, 8, "#fff6e9"), (930, 270, 12, "#7ee0ff"),
                                        (690, 288, 7, "#fff6e9"), (872, 34, 6, "#ffd166"), (560, 40, 7, "#b9a2ff")]):
        o.append(f'<g transform="translate({sx} {sy})"><g class="tw" style="animation-delay:{i * .45:.2f}s">'
                 + star(s, c) + "</g></g>")
    o.append(f'<g transform="translate(934 210)"><g class="drift" style="animation-delay:-3s">'
             + donut(16, "blue", seed=11, n_sprinkles=5, shine=False) + "</g></g>")
    o.append(f'<g transform="translate(655 150)"><g class="drift">'
             + donut(12, "lilac", seed=12, n_sprinkles=4, shine=False) + "</g></g>")
    o.append("</g>")
    o.append(f'<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="25.5" fill="none" '
             f'stroke="{PINK}" stroke-opacity=".35" stroke-width="1.5"/>')
    o.append("</svg>")
    return "".join(o)


# Saturated sprinkles for pieces drawn on a transparent background: they have
# to read on GitHub's white and its #0d1117 alike.
BRIGHT = ["#ffb000", "#29b6e8", "#9b7bff", "#3fbf62", "#ff5f7e", "#ff6fb1"]


def section(label):
    W, H = 1000, 64
    cy = 32
    cw = 10.2
    tl = len(label) * cw
    pw = tl + 34 + 40
    px = (W - pw) / 2
    css = ("@keyframes hop{0%,30%,100%{transform:translateY(0)}12%{transform:translateY(-7px)}}"
           ".hop{animation:hop 2.6s ease-in-out infinite}"
           "@keyframes spin{to{transform:rotate(360deg)}}.spin{animation:spin 6s linear infinite}"
           "@keyframes glow{0%,100%{stroke-opacity:.45}50%{stroke-opacity:1}}.glow{animation:glow 2.6s ease-in-out infinite}")
    o = [svg_open(W, H, label), f"<style>{css}</style>"]
    for side in (-1, 1):
        k = 0
        d = pw / 2 + 22
        while d < W / 2 - 24:
            x = W / 2 + side * d
            fade = 1 - (d - pw / 2) / (W / 2 - pw / 2)
            o.append(f'<g transform="translate({f(x)} {cy})" opacity="{f(.25 + .75 * fade)}"><g class="hop" '
                     f'style="animation-delay:{f((d - pw / 2) * .0035)}s">'
                     + sprinkle(0, 0, 35 if k % 2 else -35, BRIGHT[(k + (side > 0) * 3) % 6], ln=10, w=3.4)
                     + "</g></g>")
            k += 1
            d += 24
    o.append(f'<rect class="glow" x="{f(px)}" y="{cy - 20}" width="{f(pw)}" height="40" rx="20" fill="{BG0}" '
             f'stroke="{PINK}" stroke-width="1.5"/>')
    o.append(f'<g transform="translate({f(px + 30)} {cy})"><g class="spin">'
             + donut(11, "pink", seed=5, n_sprinkles=5, shine=False) + "</g></g>")
    o.append(f'<text x="{f(px + 50)}" y="{cy + 6}" font-family="{MONO}" font-size="17" font-weight="700" '
             f'fill="{CREAM}" textLength="{f(tl)}" lengthAdjust="spacingAndGlyphs">{esc(label)}</text>')
    o.append("</svg>")
    return "".join(o)


def footer():
    W, H = 1000, 110
    glazes = ["matcha", "choc", "pink", "blue", "lilac"]
    css = ("@keyframes jump{0%,40%,100%{transform:translateY(0) scale(1,1)}6%{transform:translateY(0) scale(1.12,.86)}"
           "18%{transform:translateY(-30px) scale(.94,1.06)}32%{transform:translateY(0) scale(1.1,.9)}}"
           ".jump{animation:jump 2.2s ease-in-out infinite;transform-origin:0 22px}"
           "@keyframes sq{0%,40%,100%{transform:scale(1);opacity:.35}18%{transform:scale(.55);opacity:.15}}"
           ".sq{animation:sq 2.2s ease-in-out infinite}" + BLINK_CSS)
    o = [svg_open(W, H, "five donuts doing a little hop"), f"<style>{css}</style>"]
    for i, g in enumerate(glazes):
        x = W / 2 + (i - 2) * 78
        dl = f"animation-delay:{i * .14:.2f}s"
        o.append(f'<g transform="translate({f(x)} 92)"><ellipse class="sq" style="{dl}" rx="22" ry="5" fill="#6b4a5c"/></g>')
        o.append(f'<g transform="translate({f(x)} 66)"><g class="jump" style="{dl}">'
                 + donut(22, g, seed=20 + i, face=(i == 2), n_sprinkles=9) + "</g></g>")
    o.append("</svg>")
    return "".join(o)


def card(name, repo, lines, lang, lang_color, icon, accent):
    W, H = 460, 190
    css = ("@keyframes sweep{0%,62%{transform:translateX(-200px)}100%{transform:translateX(720px)}}"
           ".sweep{animation:sweep 6s ease-in-out infinite}"
           "@keyframes up{from{transform:translateY(0) rotate(0)}to{transform:translateY(-230px) rotate(360deg)}}"
           ".up{animation:up linear infinite}"
           "@keyframes float{0%,100%{transform:translateY(0)}50%{transform:translateY(-5px)}}"
           ".float{animation:float 3s ease-in-out infinite}"
           "@keyframes nudge{0%,100%{transform:translateX(0)}50%{transform:translateX(5px)}}"
           ".nudge{animation:nudge 1.4s ease-in-out infinite}"
           "@keyframes led{0%,100%{opacity:.25}50%{opacity:1}}.led{animation:led 1.2s steps(1) infinite}"
           "@keyframes tw{0%,100%{transform:scale(0)}50%{transform:scale(1)}}.tw{animation:tw 2s ease-in-out infinite}"
           "@keyframes slow{to{transform:rotate(360deg)}}.slow{animation:slow 40s linear infinite}")
    rng = random.Random(len(name))
    o = [svg_open(W, H, f"{name}: {' '.join(lines)}"),
         "<defs>",
         f'<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{BG0}"/>'
         f'<stop offset="1" stop-color="{BG1}"/></linearGradient>',
         f'<linearGradient id="ic" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{accent[0]}"/>'
         f'<stop offset="1" stop-color="{accent[1]}"/></linearGradient>',
         '<linearGradient id="sw" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
         '<stop offset=".5" stop-color="#fff" stop-opacity=".09"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>',
         f'<clipPath id="c"><rect width="{W}" height="{H}" rx="18"/></clipPath>',
         "</defs>", f"<style>{css}</style>",
         '<g clip-path="url(#c)">',
         f'<rect width="{W}" height="{H}" fill="url(#bg)"/>',
         f'<g transform="translate({W - 34} 36)" opacity=".09"><g class="slow">'
         + donut(92, "vanilla", seed=9, n_sprinkles=0, shine=False) + "</g></g>"]
    for i in range(9):
        dur = rng.uniform(6, 10)
        o.append(f'<g transform="translate({f(rng.uniform(130, W - 10))} {H + 15})" opacity=".45"><g class="up" '
                 f'style="animation-duration:{f(dur)}s;animation-delay:-{f(rng.uniform(0, dur))}s">'
                 + sprinkle(0, 0, rng.uniform(0, 180), SPRINKLES[i % 6], ln=8, w=2.6) + "</g></g>")
    o.append('<g class="sweep"><rect x="0" y="-40" width="140" height="280" fill="url(#sw)" transform="skewX(-20)"/></g>')
    o.append(f'<g class="float"><rect x="24" y="26" width="78" height="78" rx="20" fill="url(#ic)"/>{icon}</g>')
    o.append(f'<text x="124" y="58" font-family="{SANS}" font-size="27" font-weight="800" fill="{CREAM}">{esc(name)}</text>')
    o.append(f'<text x="125" y="82" font-family="{MONO}" font-size="13" fill="{MUTED}">{esc(repo)}</text>')
    for i, ln in enumerate(lines):
        o.append(f'<text x="124" y="{117 + i * 21}" font-family="{SANS}" font-size="15" fill="#ecd7e3">{esc(ln)}</text>')
    o.append(f'<circle cx="31" cy="164" r="6" fill="{lang_color}"/>'
             f'<text x="44" y="169" font-family="{MONO}" font-size="13" fill="{MUTED}">{esc(lang)}</text>')
    o.append(f'<g class="nudge"><text x="{W - 24}" y="169" text-anchor="end" font-family="{MONO}" font-size="13" '
             f'font-weight="700" fill="{PINK}">open repo →</text></g>')
    o.append("</g>")
    o.append(f'<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="17.25" fill="none" '
             f'stroke="{accent[0]}" stroke-opacity=".45" stroke-width="1.5"/>')
    o.append("</svg>")
    return "".join(o)


def card_myshopee():
    # shopping bag with a donut logo, little sparkles
    icon = ('<path d="M44 52h46l-3 40a4 4 0 0 1-4 4H51a4 4 0 0 1-4-4z" fill="#fff6e9"/>'
            '<path d="M55 54v-6a12 12 0 0 1 24 0v6" fill="none" stroke="#fff6e9" stroke-width="4" stroke-linecap="round"/>'
            '<path d="M44 52h46l-.6 8H44.6z" fill="#000" fill-opacity=".08"/>'
            '<g transform="translate(67 76)">' + donut(11, "pink", seed=31, n_sprinkles=5, shine=False) + "</g>"
            '<g transform="translate(92 38)"><g class="tw">' + star(6, "#fff") + "</g></g>"
            '<g transform="translate(36 90)"><g class="tw" style="animation-delay:1s">' + star(4.5, "#fff") + "</g></g>")
    return card("myshopee", "notsodonut/Myshopee",
                ["my little storefront: where i put", "my store items and link them out."],
                "html", "#e34c26", icon, ("#ff7ab8", "#ffb86b"))


def card_api():
    slats = []
    for i in range(3):
        y = 44 + i * 17
        slats.append(f'<rect x="40" y="{y}" width="54" height="13" rx="4" fill="#fff6e9"/>'
                     f'<rect x="47" y="{y + 5}" width="22" height="3" rx="1.5" fill="#2d1434" fill-opacity=".35"/>'
                     f'<circle class="led" style="animation-delay:{i * .4:.1f}s" cx="86" cy="{y + 6.5}" r="2.6" '
                     f'fill="{["#3fbf62", "#ff5fa2", "#29b6e8"][i]}"/>')
    icon = ("".join(slats)
            + '<g transform="translate(88 40)">' + donut(10, "choc", seed=41, n_sprinkles=5, shine=False) + "</g>"
            + '<g transform="translate(34 96)"><g class="tw" style="animation-delay:.6s">' + star(5, "#fff") + "</g></g>")
    return card("school api", "notsodonut/SDCA-IT303-API",
                ["backend api for IT303, built", "with node.js and mongodb."],
                "node.js · mongodb", "#3fbf62", icon, ("#9b7bff", "#29b6e8"))


def card_safeship():
    # shield with a check mark
    icon = ('<path d="M63 36l24 9v17c0 16-10 27-24 33-14-6-24-17-24-33V45z" fill="#fff6e9"/>'
            '<path d="M52 65l8 8 15-16" fill="none" stroke="#2d1434" stroke-opacity=".55" stroke-width="5" '
            'stroke-linecap="round" stroke-linejoin="round"/>'
            '<g transform="translate(90 92)">' + donut(10, "pink", seed=51, n_sprinkles=5, shine=False) + "</g>"
            '<g transform="translate(36 36)"><g class="tw">' + star(5, "#fff") + "</g></g>")
    return card("safeship mcp", "Shiroe28/safeship-mcp",
                ["mcp server that catches security", "holes before you ship. co-built."],
                "typescript", "#3178c6", icon, ("#3fbf62", "#29b6e8"))


def card_layoutkit():
    # little layout grid
    icon = ('<rect x="38" y="38" width="52" height="52" rx="7" fill="#fff6e9"/>'
            '<rect x="44" y="44" width="40" height="9" rx="3" fill="#ff7ab8"/>'
            '<rect x="44" y="57" width="17" height="27" rx="3" fill="#9b7bff"/>'
            '<rect x="65" y="57" width="19" height="12" rx="3" fill="#29b6e8"/>'
            '<rect x="65" y="72" width="19" height="12" rx="3" fill="#ffb86b"/>'
            '<g transform="translate(92 94)">' + donut(10, "vanilla", seed=61, n_sprinkles=5, shine=False) + "</g>"
            '<g transform="translate(94 36)"><g class="tw" style="animation-delay:.8s">' + star(5, "#fff") + "</g></g>")
    return card("layoutkit skill", "Shiroe28/layoutkit-skill",
                ["design a page in your browser,", "then one prompt builds it. co-built."],
                "javascript", "#f1e05a", icon, ("#ffb86b", "#ff7ab8"))


# --------------------------------------------------------------------------- donut dash
def mug():
    return ('<path d="M14 -30a9 9 0 0 1 0 18" fill="none" stroke="#fff6e9" stroke-width="5"/>'
            '<rect x="-16" y="-38" width="32" height="38" rx="6" fill="#fff6e9"/>'
            '<ellipse cx="0" cy="-36" rx="13" ry="3" fill="#6b3a26"/>'
            '<path d="M0 -14l-6 -6a3.5 3.5 0 0 1 6 -4a3.5 3.5 0 0 1 6 4z" fill="#ff6fb1"/>'
            '<g class="steam"><path d="M-5 -44q-5 -7 0 -13t0 -13M6 -46q-5 -6 0 -12" fill="none" stroke="#fff" '
            'stroke-opacity=".5" stroke-width="2.5" stroke-linecap="round"/></g>')


def fork():
    tines = "".join(f'<rect x="{x}" y="-56" width="3.4" height="22" rx="1.7" fill="#d9deea"/>' for x in (-12, -5.2, 1.8, 8.6))
    return (tines + '<rect x="-13" y="-38" width="25" height="9" rx="4" fill="#d9deea"/>'
            '<rect x="-3.5" y="-31" width="7" height="31" rx="3" fill="#b9c0d3"/>'
            '<rect x="-1.5" y="-30" width="2" height="26" rx="1" fill="#fff" fill-opacity=".6"/>')


def cubes():
    c = lambda x, y: (f'<rect x="{x}" y="{y}" width="19" height="19" rx="3" fill="#fffaf2"/>'
                      f'<rect x="{x}" y="{y + 13}" width="19" height="6" rx="3" fill="#e8dccd"/>'
                      f'<circle cx="{x + 6}" cy="{y + 6}" r="1.3" fill="#e8dccd"/>')
    return c(-20, -19) + c(1, -19) + c(-9.5, -39) + '<g transform="translate(14 -40)"><g class="tw">' + star(5, "#fff") + "</g></g>"


def cupcake():
    return ('<path d="M-15 -20h30l-5 20h-20z" fill="#7ee0ff"/>'
            '<path d="M-10 -20l2 20M-3 -20v20M4 -20l-1 20M11 -20l-3 20" stroke="#29b6e8" stroke-width="2"/>'
            '<path d="M-18 -19a8 8 0 0 1 4 -12a10 10 0 0 1 12 -8a10 10 0 0 1 14 6a8 8 0 0 1 6 14z" fill="#ff8fc7"/>'
            '<circle cx="2" cy="-44" r="5.5" fill="#ff3d6e"/><path d="M2 -49q3 -6 8 -7" fill="none" stroke="#3fbf62" stroke-width="2"/>'
            + sprinkle(-8, -28, 30, "#ffd166", 6, 2.2) + sprinkle(6, -30, -40, "#fff6e9", 6, 2.2) + sprinkle(-1, -24, 80, "#9b7bff", 6, 2.2))


def donut_dash():
    W, H = 900, 320
    G = 232                        # ground line
    PX, PR = 170, 24               # player x, radius
    PY = G - PR
    V, T = 220, 10.0               # world speed px/s, loop length s
    SPAWN = 960
    TC = (SPAWN - PX) / V          # local time when a spawned object reaches the player
    JH, JD = 86, .42               # jump height, half duration
    obstacles = [(1.2, cupcake), (3.6, fork), (6.3, cubes), (8.7, mug)]
    stars_air = [3.6, 8.7]
    bits = [2.2, 2.38, 2.56, 4.9, 5.08, 7.5]
    rng = random.Random(4)

    def delay(tc):
        return f"animation-delay:-{(TC - tc) % T:.3f}s"

    jump = [(0, "translateY(0)", None)]
    squash = [(0, "scale(1,1)", None)]
    shadow = [(0, "scale(1)", None)]
    for tc, _ in obstacles:
        jump += [(tc - JD, "translateY(0)", "cubic-bezier(.25,.7,.45,1)"), (tc, f"translateY(-{JH}px)", "cubic-bezier(.55,0,.75,.3)"),
                 (tc + JD, "translateY(0)", None)]
        squash += [(tc - JD - .06, "scale(1,1)", None), (tc - JD + .02, "scale(1.14,.86)", None), (tc - JD + .14, "scale(.9,1.12)", None),
                   (tc - .05, "scale(1,1)", None), (tc + JD, "scale(1,1)", None), (tc + JD + .06, "scale(1.2,.8)", None),
                   (tc + JD + .2, "scale(1,1)", None)]
        shadow += [(tc - JD, "scale(1)", "ease-out"), (tc, "scale(.45)", "ease-in"), (tc + JD, "scale(1)", None)]
    jump.append((T, "translateY(0)", None))
    squash.append((T, "scale(1,1)", None))
    shadow.append((T, "scale(1)", None))
    got = TC / T * 100
    css = [
        keyframes("jump", jump, T), keyframes("squash", squash, T), keyframes("pshadow", shadow, T),
        f".jump{{animation:jump {T}s infinite}}.squash{{animation:squash {T}s infinite;transform-origin:0 {PR}px}}",
        f".pshadow{{animation:pshadow {T}s infinite}}",
        f"@keyframes roll{{to{{transform:rotate(360deg)}}}}.roll{{animation:roll {math.tau * PR / V:.3f}s linear infinite}}",
        f"@keyframes mv{{to{{transform:translateX(-{V * T:.0f}px)}}}}.mv{{animation:mv {T}s linear infinite}}",
        f"@keyframes got{{0%,{got:.2f}%{{opacity:1;transform:scale(1)}}{got + 1.4:.2f}%,100%{{opacity:0;transform:scale(2)}}}}"
        f".got{{animation:got {T}s linear infinite}}",
        f"@keyframes pop{{0%{{opacity:1;transform:translateY(0)}}8%,100%{{opacity:0;transform:translateY(-34px)}}}}"
        f".pop{{animation:pop {T}s ease-out infinite;opacity:0}}",
        f"@keyframes puff{{0%{{opacity:.8;transform:scale(.3)}}5%,100%{{opacity:0;transform:scale(1.5)}}}}"
        f".puff{{animation:puff {T}s ease-out infinite;opacity:0}}",
        "@keyframes far{to{transform:translateX(-900px)}}.far{animation:far 45s linear infinite}",
        "@keyframes mid{to{transform:translateX(-900px)}}.mid{animation:mid 15s linear infinite}",
        f"@keyframes floor{{to{{transform:translateX(-48px)}}}}.floor{{animation:floor {48 / V:.4f}s linear infinite}}",
        "@keyframes tw{0%,100%{opacity:.2}50%{opacity:1}}.star{animation:tw 3s ease-in-out infinite}",
        "@keyframes spin{to{transform:rotate(360deg)}}.moon{animation:spin 30s linear infinite}.sign{animation:spin 8s linear infinite}",
        "@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-5px)}}.bob{animation:bob 1s ease-in-out infinite}",
        "@keyframes steam{0%{opacity:0;transform:translateY(4px)}50%{opacity:1}100%{opacity:0;transform:translateY(-6px)}}"
        ".steam{animation:steam 1.6s ease-in-out infinite}",
        "@keyframes tws{0%,100%{transform:scale(.3)}50%{transform:scale(1)}}.tw{animation:tws 1.4s ease-in-out infinite}",
        "@keyframes zip{0%,100%{opacity:.15}50%{opacity:.7}}.zip{animation:zip .3s linear infinite}",
        "@keyframes flash{0%,49%{opacity:1}50%,100%{opacity:0}}.flash{animation:flash 1s steps(1) infinite}",
        "@keyframes win{0%,100%{fill:#ff8fc7}50%{fill:#ffd166}}",
        BLINK_CSS,
    ]
    for k, per in enumerate([1, 10, 100, 1000]):
        css.append(f"@keyframes d{k}{{to{{transform:translateY(-200px)}}}}.d{k}{{animation:d{k} {per}s steps(10) infinite}}")

    o = [svg_open(W, H, "donut dash: a little donut rolls through a night-time bakery street, hopping over "
                        "cupcakes, forks, sugar cubes and coffee, collecting sprinkles"),
         "<defs>",
         '<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#160c28"/>'
         '<stop offset=".7" stop-color="#3a1640"/><stop offset="1" stop-color="#5a1e4a"/></linearGradient>',
         '<radialGradient id="mg"><stop offset="0" stop-color="#ffe7c4" stop-opacity=".35"/><stop offset="1" stop-color="#ffe7c4" stop-opacity="0"/></radialGradient>',
         '<radialGradient id="lg"><stop offset="0" stop-color="#ffd88a" stop-opacity=".5"/><stop offset="1" stop-color="#ffd88a" stop-opacity="0"/></radialGradient>',
         '<radialGradient id="vig" cx=".5" cy=".5" r=".75"><stop offset=".6" stop-color="#000" stop-opacity="0"/>'
         '<stop offset="1" stop-color="#000" stop-opacity=".5"/></radialGradient>',
         '<pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1.6" fill="#000" fill-opacity=".22"/></pattern>',
         '<clipPath id="scr"><rect x="14" y="14" width="872" height="266" rx="14"/></clipPath>',
         '<clipPath id="dg"><rect x="700" y="26" width="90" height="22"/></clipPath>',
         "</defs>", f"<style>{''.join(css)}</style>",
         f'<rect width="{W}" height="{H}" rx="22" fill="#140a18"/>',
         f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="21" fill="none" stroke="{PINK}" stroke-opacity=".35" stroke-width="2"/>',
         '<g clip-path="url(#scr)">',
         '<rect x="14" y="14" width="872" height="266" fill="url(#sky)"/>']
    for i in range(34):
        o.append(f'<circle class="star" style="animation-delay:-{rng.uniform(0, 3):.2f}s" cx="{rng.uniform(20, 880):.0f}" '
                 f'cy="{rng.uniform(55, 170):.0f}" r="{rng.choice([.8, 1.1, 1.5])}" fill="#fff"/>')
    o.append('<circle cx="760" cy="86" r="60" fill="url(#mg)"/>'
             '<g transform="translate(760 86)"><g class="moon">' + donut(26, "vanilla", seed=8, n_sprinkles=10, shine=False) + "</g></g>")
    # far skyline (one 900px tile drawn twice)
    sky = []
    x = 0
    while x < 900:
        w = rng.randint(34, 70)
        h = rng.randint(45, 110)
        sky.append(f'<rect x="{x}" y="{G - h}" width="{w}" height="{h}" fill="#2a1438"/>')
        for wx in range(x + 7, x + w - 8, 12):
            for wy in range(G - h + 9, G - 12, 15):
                if rng.random() < .22:
                    sky.append(f'<rect x="{wx}" y="{wy}" width="5" height="7" fill="#ffcf7a" fill-opacity=".55"/>')
        x += w + rng.randint(0, 8)
    tile = "".join(sky)
    o.append(f'<g class="far"><g>{tile}</g><g transform="translate(900 0)">{tile}</g></g>')
    # mid layer: lamps + bakery with a spinning donut sign
    mid = []
    for lx in (120, 720):
        mid.append(f'<circle cx="{lx}" cy="{G - 92}" r="40" fill="url(#lg)"/><rect x="{lx - 2}" y="{G - 90}" width="4" height="90" fill="#45204f"/>'
                   f'<rect x="{lx - 9}" y="{G - 100}" width="18" height="12" rx="4" fill="#ffd88a"/>')
    bx = 360
    awn = "".join(f'<path d="M{bx + i * 20} {G - 92}h20v14a10 10 0 0 1 -20 0z" fill="{"#ff8fc7" if i % 2 else "#fff6e9"}"/>' for i in range(9))
    mid.append(f'<rect x="{bx - 6}" y="{G - 112}" width="192" height="112" fill="#3a1b47"/>'
               f'<rect x="{bx + 16}" y="{G - 68}" width="96" height="48" rx="4" fill="#ffcf7a" fill-opacity=".8"/>'
               f'<rect x="{bx + 128}" y="{G - 62}" width="34" height="62" rx="3" fill="#24112d"/>' + awn
               + f'<text x="{bx + 90}" y="{G - 98}" text-anchor="middle" font-family="{MONO}" font-size="11" font-weight="700" '
                 f'fill="#ffcf7a" letter-spacing="3">BAKERY</text>'
               + f'<rect x="{bx + 88}" y="{G - 150}" width="4" height="40" fill="#45204f"/>'
               + f'<g transform="translate({bx + 90} {G - 150})"><g class="sign">' + donut(22, "pink", seed=2, n_sprinkles=10, shine=False) + "</g></g>")
    for i, (cx, cy) in enumerate([(bx + 34, G - 44), (bx + 64, G - 44), (bx + 94, G - 44)]):
        mid.append(f'<g transform="translate({cx} {cy})">' + donut(10, ["choc", "matcha", "blue"][i], seed=60 + i, n_sprinkles=4, shine=False) + "</g>")
    tile = "".join(mid)
    o.append(f'<g class="mid"><g>{tile}</g><g transform="translate(900 0)">{tile}</g></g>')
    # floor
    o.append(f'<rect x="14" y="{G}" width="872" height="60" fill="#1f0f26"/>')
    sq = "".join(f'<rect x="{14 + i * 24}" y="{G + 4}" width="24" height="22" fill="{"#3b1c44" if i % 2 else "#2a1432"}"/>' for i in range(39))
    o.append(f'<g class="floor">{sq}</g><rect x="14" y="{G}" width="872" height="4" fill="#ff6fb1" fill-opacity=".85"/>'
             f'<rect x="14" y="{G + 26}" width="872" height="2" fill="#ff6fb1" fill-opacity=".25"/>')
    # world objects
    for tc, art in obstacles:
        o.append(f'<g transform="translate({SPAWN} {G})"><g class="mv" style="{delay(tc)}">{art()}</g></g>')
    for tc in stars_air:
        o.append(f'<g transform="translate({SPAWN} {PY - JH})"><g class="mv" style="{delay(tc)}"><g class="got" style="{delay(tc)}">'
                 f'<g class="bob"><circle r="16" fill="#ffd166" fill-opacity=".18"/>' + star(14, "#ffd166") + star(6, "#fff") + "</g></g></g></g>")
    for i, tc in enumerate(bits):
        o.append(f'<g transform="translate({SPAWN} {PY})"><g class="mv" style="{delay(tc)}"><g class="got" style="{delay(tc)}">'
                 f'<g class="bob" style="animation-delay:-{i * .2:.1f}s"><circle r="10" fill="{BRIGHT[i % 6]}" fill-opacity=".22"/>'
                 + sprinkle(0, 0, 45 + i * 30, BRIGHT[i % 6], 13, 5) + "</g></g></g></g>")
    # player
    o.append(f'<g transform="translate({PX} {G})"><ellipse class="pshadow" rx="22" ry="4.5" fill="#000" fill-opacity=".45"/></g>')
    for tc, _ in obstacles:
        o.append(f'<g transform="translate({PX - 8} {G - 4})"><g class="puff" style="animation-delay:{tc + JD:.2f}s">'
                 '<circle cx="-10" r="6" fill="#fff" fill-opacity=".5"/><circle cx="2" cy="-3" r="5" fill="#fff" fill-opacity=".4"/>'
                 '<circle cx="-20" cy="-2" r="4" fill="#fff" fill-opacity=".35"/></g></g>')
    o.append(f'<g transform="translate({PX} {PY})"><g class="jump">'
             + "".join(f'<rect class="zip" style="animation-delay:-{i * .1:.1f}s" x="{-PR - 26 - i * 6}" y="{-10 + i * 9}" '
                       f'width="{18 - i * 3}" height="2.5" rx="1.25" fill="#fff"/>' for i in range(3))
             + f'<g class="squash">' + donut(PR, "pink", seed=3, face=True, spin_class="roll") + "</g></g></g>")
    for tc in bits + stars_air:
        y = (PY - JH if tc in stars_air else PY) - 36
        o.append(f'<g transform="translate({PX} {y})"><text class="pop" style="animation-delay:{tc:.2f}s" text-anchor="middle" '
                 f'font-family="{MONO}" font-size="15" font-weight="800" fill="#ffd166">+{50 if tc in stars_air else 10}</text></g>')
    # HUD
    o.append(f'<g transform="translate(40 37)">' + donut(10, "pink", seed=5, n_sprinkles=4, shine=False) + "</g>"
             f'<text x="58" y="43" font-family="{MONO}" font-size="17" font-weight="800" fill="{PINK}" letter-spacing="2">DONUT DASH</text>'
             f'<text class="flash" x="450" y="43" text-anchor="middle" font-family="{MONO}" font-size="15" font-weight="700" fill="#ffd166">1UP</text>'
             f'<text x="560" y="43" font-family="{MONO}" font-size="13" fill="{MUTED}">HI 042000</text>'
             f'<text x="652" y="43" font-family="{MONO}" font-size="13" fill="{MUTED}">SCORE</text>')
    digits = []
    for k in range(6):
        x = 700 + (5 - k) * 14 + 7
        col = "".join(f'<text x="{x}" y="{43 + 20 * d}" text-anchor="middle">{d}</text>' for d in range(10))
        digits.append(f'<g class="d{k}">{col}</g>' if k < 4 else f'<text x="{x}" y="43" text-anchor="middle">0</text>')
    o.append(f'<g clip-path="url(#dg)" font-family="{MONO}" font-size="18" font-weight="800" fill="{CREAM}">{"".join(digits)}</g>')
    o.append('<rect x="14" y="14" width="872" height="266" fill="url(#scan)"/>'
             '<rect x="14" y="14" width="872" height="266" fill="url(#vig)"/>'
             '<path d="M14 14h330l-140 266H14z" fill="#fff" fill-opacity=".025"/>')
    o.append("</g>")
    o.append(f'<circle class="flash" cx="34" cy="300" r="4" fill="#ff5f7e"/><circle cx="50" cy="300" r="4" fill="#3fbf62"/>'
             f'<text x="450" y="304" text-anchor="middle" font-family="{MONO}" font-size="12" fill="{MUTED}" letter-spacing="1">'
             f'demo mode · the donut plays itself · insert sprinkles to continue</text>')
    o.append("</svg>")
    return "".join(o)


if __name__ == "__main__":
    ASSETS.mkdir(exist_ok=True)
    for name, fn in [("header.svg", header),
                     ("section-oven.svg", lambda: section("fresh out the oven")),
                     ("section-arcade.svg", lambda: section("the arcade")),
                     ("section-stats.svg", lambda: section("baker's high scores")),
                     ("card-myshopee.svg", card_myshopee),
                     ("card-school-api.svg", card_api),
                     ("section-collab.svg", lambda: section("baked together")),
                     ("card-safeship.svg", card_safeship),
                     ("card-layoutkit.svg", card_layoutkit),
                     ("footer.svg", footer),
                     ("donut-dash.svg", donut_dash)]:
        (ASSETS / name).write_text(fn(), encoding="utf-8", newline="\n")
        print("wrote", name, (ASSETS / name).stat().st_size, "bytes")
