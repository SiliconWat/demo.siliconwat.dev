#!/usr/bin/env python3
"""Generate the siliconwat.dev landing's artboards (roadmap A775(a)) and merge them into canvas.json as the page "landing".

    python3 build-boards.py && python3 build-landing.py      # then measure, both again, index, wall (see README)

The spec is private; these drawings follow it. The scene is DRAWN here in
flat SVG as a stand-in for the 3D scene of phase 3: Angkor Wat's plan in lines of light, the temple in glass, the light
inside it, and the temple at first light. Proportions are approximate, after published plans of Angkor Wat (moat about
1,500 x 1,300 m, galleries about 187 x 215, 100 x 115 and 60 x 60 m, the central tower about 65 m): drawn, not surveyed.

A Silicon Wat surface: no B-Emblem and no heart, and not an H3 surface, so no not-a-chartered-bank footer. Every board's
rendered text is checked against everything build-boards.py refuses, plus what this page must never say (BARRED below),
plus any patterns in barred.local.txt, a file kept on this machine only (gitignored), for words that may not appear in a
public file at all. The Khmer is OURS and UNREVIEWED; every Khmer board says so.
The Pali on the drawn pages is real (the opening of a sutta, in Khmer script, as build-boards.py has it).
"""
import hashlib, importlib.util, io, json, math, os, re
from brand import fill

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("boards", os.path.join(HERE, "build-boards.py"))
B = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(B)  # definitions only: build-boards.py runs main() under __name__ == "__main__"

W, H, DW, DH = B.W, B.H, B.DW, B.DH
PAGE = "landing"
BARRED = B.BARRED + [r"research program", r"whole abhidhamma", r"\bprove[dn]\b", r"\bserver\b", r"\bclients?\b", r"\bdeveloping\b"]
_LOCAL = os.path.join(HERE, "barred.local.txt")
if os.path.exists(_LOCAL):
    BARRED += [l.strip() for l in io.open(_LOCAL, encoding="utf-8") if l.strip() and not l.startswith("#")]
else:
    print("build-landing: barred.local.txt is absent on this machine; only the public list is checked")


# ── a tiny seeded random, so the drawings are identical on every build ─────────────────────────────────────────────
def rng(seed):
    s = [seed]
    def r():
        s[0] = (s[0] * 1103515245 + 12345) % 2147483648
        return s[0] / 2147483648
    return r


def defs(blur_soft=14):
    return ('<defs><filter id="glow" x="-20%%" y="-20%%" width="140%%" height="140%%"><feGaussianBlur stdDeviation="1.4" result="b"/>'
            '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
            '<filter id="soft" x="-60%%" y="-60%%" width="220%%" height="220%%"><feGaussianBlur stdDeviation="%s"/></filter></defs>' % blur_soft)


def palm(x, y, s, color="@PALM@"):
    """A sugar palm: a thin trunk and a round crown of fronds, as a silhouette."""
    top = y - 34 * s
    fr = "".join('<path d="M%.1f %.1fl%.1f %.1f" />' % (x, top, math.cos(a) * 13 * s, math.sin(a) * 9 * s - 2 * s)
                 for a in [i * math.pi / 7 + math.pi for i in range(8)] + [i * math.pi / 7 for i in range(1, 7)])
    return ('<g stroke="%s" stroke-linecap="round" fill="none"><path d="M%.1f %.1fQ%.1f %.1f %.1f %.1f" stroke-width="%.1f"/>'
            '<g stroke-width="%.1f">%s</g></g>' % (color, x, y, x + 2 * s, y - 18 * s, x, top, 1.6 * s, 1.4 * s, fr))


# ── beat 1: the plan of Angkor Wat, drawn in lines of light ─────────────────────────────────────────────────────────
def plan_svg(w=390, h=560):
    k, cx, cy = 0.335, w / 2, h / 2 + 4   # the moat runs past both sides: the camera is close enough to read the temple
    X = lambda n: cx + n * k          # n: metres north(-)/south(+) of the axis, drawn left to right
    Y = lambda e: cy - e * k          # e: metres east(+)/west(-), east drawn at the top, so you walk UP the causeway

    def r(n1, n2, e1, e2, sw=1.1, op=1.0, fill="none", stroke="@LIGHT@"):
        return ('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="%s" stroke="%s" stroke-width="%s" opacity="%s"/>'
                % (X(min(n1, n2)), Y(max(e1, e2)), abs(n2 - n1) * k, abs(e2 - e1) * k, fill, stroke, sw, op))

    def ln(n1, e1, n2, e2, sw=1.0, op=1.0):
        return '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="@LIGHT@" stroke-width="%s" opacity="%s"/>' % (X(n1), Y(e1), X(n2), Y(e2), sw, op)

    def sq(n, e, half, sw=1.0, op=1.0):
        return r(n - half, n + half, e - half, e + half, sw, op)

    out = ['<svg class="scene" viewBox="0 0 %d %d" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="%%s">' % (w, h), defs(),
           '<rect width="%d" height="%d" fill="@NIGHT@"/>' % (w, h)]
    # an imagined landscape: field banks and sugar palms, placed by a seed, never by a map
    rnd = rng(7)
    fields = []
    for i in range(14):
        y = 14 + i * 40 + rnd() * 10
        fields.append('<line x1="0" y1="%.1f" x2="%d" y2="%.1f" stroke="@LIGHT@" stroke-width=".6" opacity=".07"/>' % (y, w, y + rnd() * 6 - 3))
    for i in range(9):
        x = 10 + i * 46 + rnd() * 12
        fields.append('<line x1="%.1f" y1="0" x2="%.1f" y2="%d" stroke="@LIGHT@" stroke-width=".6" opacity=".05"/>' % (x, x + rnd() * 8 - 4, h))
    out += fields
    for i in range(22):
        x, y = rnd() * w, rnd() * h
        if abs(y - cy) < 750 * k + 8:
            continue
        out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="@LIGHT@" opacity=".16"/>' % (x, y, 1.2 + rnd() * 1.4))
    # the moat (a band, never water in motion) and the enclosure
    out.append(r(-650, 650, -750, 750, sw=1.2, op=.9, fill="@NIGHT_2@"))
    out.append(r(-460, 460, -560, 560, sw=1.0, op=.9, fill="@NIGHT@"))
    g = ['<g filter="url(#glow)">']
    g.append(r(-400, 400, -512, 512, sw=.9, op=.75))                                   # the outer wall
    g.append(ln(-7, -750, -7, -560, .9) + ln(7, -750, 7, -560, .9))                       # the west causeway over the moat
    g.append(ln(0, 560, 0, 750, .6, .45))                                                 # the east bank
    g.append(r(-118, 118, -518, -506, sw=1.0))                                            # the west entrance, its towers
    g += [sq(n, -512, 9, .9) for n in (-100, 0, 100)]
    g.append(ln(-5, -506, -5, -170, 1.0) + ln(5, -506, 5, -170, 1.0))                     # the long causeway, naga rails
    g += [r(n1, n2, -420, -392, .9, .85) for n1, n2 in ((-74, -40), (40, 74))]           # the two libraries
    g.append(r(-24, 24, -160, -140, 1.0) + r(-9, 9, -176, -118, 1.0))                    # the cross terrace
    tc = 20                                                                               # the temple's centre, a little east
    g.append(r(-107.5, 107.5, tc - 93.5, tc + 93.5, sw=1.5))                               # third gallery
    g.append(r(-101, 101, tc - 87, tc + 87, sw=.7, op=.6))
    g += [sq(n, e, 7, 1.0) for n in (-107.5, 107.5) for e in (tc - 93.5, tc + 93.5)]       # its corner pavilions
    g += [r(-14, 14, tc - 99, tc - 88, 1.0), r(-14, 14, tc + 88, tc + 99, 1.0),
          r(-113, -102, tc - 12, tc + 12, 1.0), r(102, 113, tc - 12, tc + 12, 1.0)]         # its four gates
    g.append(r(-40, 40, tc - 87, tc - 50, sw=1.0))                                         # the cross-shaped cloister
    g.append(ln(0, tc - 87, 0, tc - 50, .9) + ln(-40, tc - 68.5, 40, tc - 68.5, .9))
    g.append(r(-57.5, 57.5, tc - 50, tc + 50, sw=1.4))                                     # second gallery
    g += [sq(n, e, 5, 1.0) for n in (-57.5, 57.5) for e in (tc - 50, tc + 50)]
    g.append(r(-30, 30, tc - 30, tc + 30, sw=1.6))                                         # first gallery
    g.append(ln(0, tc - 30, 0, tc + 30, .8) + ln(-30, tc, 30, tc, .8))
    for n, e in ((-30, tc - 30), (30, tc - 30), (-30, tc + 30), (30, tc + 30)):           # the quincunx
        g.append(sq(n, e, 7, 1.3) + sq(n, e, 3.5, 1.0))
    g.append(sq(0, tc, 11, 1.8) + sq(0, tc, 6.5, 1.3) + sq(0, tc, 2.5, 1.2))
    g.append('</g>')
    out += g
    out.append('<circle cx="%.1f" cy="%.1f" r="30" fill="@LIGHT@" opacity=".18" filter="url(#soft)"/>' % (X(0), Y(tc)))
    out.append('</svg>')
    return "".join(out)


# ── the temple in elevation, from the west, in glass ────────────────────────────────────────────────────────────────
def bud(cx, base, w, hgt, op=1.0):
    """A lotus-bud tower: a square body, then the bud, tiered, swelling a little before it narrows to the finial."""
    body = hgt * .27
    top0 = base - body
    bh = hgt - body
    left, right = [], []
    for i in range(25):
        t = i / 24
        hw = w / 2 * ((1 - t ** 1.9) ** .6) * (1 + .12 * math.sin(math.pi * t))
        y = top0 - t * bh
        left.append((cx - hw, y))
        right.append((cx + hw, y))
    bw = w * .44
    d = "M%.1f %.1fL%.1f %.1f" % (cx - bw, base, cx - bw, top0)
    d += "".join("L%.1f %.1f" % p for p in left)
    d += "".join("L%.1f %.1f" % p for p in reversed(right))
    d += "L%.1f %.1fL%.1f %.1fZ" % (cx + bw, top0, cx + bw, base)
    tiers = ""
    for j in range(1, 8):
        t = j / 8.4
        hw = w / 2 * ((1 - t ** 1.9) ** .6) * (1 + .12 * math.sin(math.pi * t))
        y = top0 - t * bh
        tiers += '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/>' % (cx - hw, y, cx + hw, y)
    door_w, door_h = w * .2, body * .62
    return ('<g opacity="%s"><path d="%s" fill="@GLASS@" fill-opacity=".13" stroke="@GLASS_EDGE@" stroke-width="1" stroke-linejoin="round"/>'
            '<g stroke="@GLASS_EDGE@" stroke-width=".7" opacity=".5">%s</g>'
            '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="@GLASS_EDGE@" stroke-width="1"/>'
            '<path d="M%.1f %.1fv%.1fq%.1f %.1f %.1f 0v%.1fz" fill="@LIGHT@" opacity=".9"/></g>'
            % (op, d, tiers, cx, base - hgt, cx, base - hgt - 7, cx - door_w / 2, base, -door_h, door_w / 2, -door_w * .7, door_w, door_h))


def gallery(x1, x2, base, plinth, body, roof, cols=True, op=1.0):
    """One gallery tier: a stepped plinth, a colonnade, a curved roof."""
    yb, yp, yr = base - plinth, base - plinth - body, base - plinth - body - roof
    s = ['<g opacity="%s">' % op,
         '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="@GLASS@" fill-opacity=".08" stroke="@GLASS_EDGE@" stroke-width=".9"/>' % (x1 - 4, yb, x2 - x1 + 8, plinth),
         '<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="@GLASS@" fill-opacity=".14" stroke="@GLASS_EDGE@" stroke-width="1"/>' % (x1, yp, x2 - x1, body),
         '<path d="M%.1f %.1fQ%.1f %.1f %.1f %.1fL%.1f %.1fQ%.1f %.1f %.1f %.1fZ" fill="@GLASS@" fill-opacity=".1" stroke="@GLASS_EDGE@" stroke-width=".9"/>'
         % (x1 - 3, yp, (x1 + x2) / 2, yr - 3, x2 + 3, yp, x2 + 3, yp, (x1 + x2) / 2, yr - 3, x1 - 3, yp)]
    if cols:
        n = int((x2 - x1) / 9)
        s.append('<g stroke="@GLASS_EDGE@" stroke-width=".6" opacity=".45">%s</g>' % "".join(
            '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/>' % (x1 + (i + .5) * (x2 - x1) / n, yp + 2, x1 + (i + .5) * (x2 - x1) / n, yb) for i in range(n)))
    s.append('</g>')
    return "".join(s)


def temple(cx=195, ground=432, sc=1.0, inner_light=True):
    """The west front: three gallery tiers, the five towers (two behind), each door lit."""
    X = lambda x: cx + (x - 195) * sc
    Y = lambda y: ground - (432 - y) * sc
    s = []
    if inner_light:
        s.append('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="@LIGHT@" opacity=".42" filter="url(#soft)"/>' % (X(195), Y(300), 120 * sc, 90 * sc))
    s.append(bud(X(160), Y(300), 30 * sc, 116 * sc, op=.72) + bud(X(230), Y(300), 30 * sc, 116 * sc, op=.72))   # the two behind
    s.append(gallery(X(108), X(282), Y(358), 40 * sc, 18 * sc, 8 * sc))                                        # the high inner tier
    s.append('<g stroke="@GLASS_EDGE@" stroke-width=".7" opacity=".6">%s</g>' % "".join(
        '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/>' % (X(184), Y(358 - i * 4), X(206), Y(358 - i * 4)) for i in range(10)))
    s.append(bud(X(195), Y(292), 46 * sc, 190 * sc))                                                          # the central tower
    s.append(bud(X(122), Y(300), 33 * sc, 126 * sc) + bud(X(268), Y(300), 33 * sc, 126 * sc))                  # the two in front
    s.append(gallery(X(62), X(328), Y(396), 12 * sc, 18 * sc, 8 * sc))                                         # second tier
    s.append(gallery(X(18), X(372), Y(432), 8 * sc, 20 * sc, 8 * sc))                                          # the outer gallery
    s.append(gallery(X(163), X(227), Y(432), 8 * sc, 30 * sc, 12 * sc, cols=False))                            # its west gate
    return "".join(s)


def elevation_svg(w=390, h=560, label=""):
    rnd = rng(11)
    s = ['<svg class="scene" viewBox="0 0 %d %d" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="%s">' % (w, h, label), defs(),
         '<rect width="%d" height="%d" fill="@NIGHT@"/>' % (w, h),
         '<rect y="372" width="%d" height="60" fill="@NIGHT_2@"/>' % w]
    s += ['<circle cx="%.1f" cy="%.1f" r="%.1f" fill="@DUSK_INK@" opacity="%.2f"/>' % (rnd() * w, rnd() * 260, .5 + rnd() * .9, .3 + rnd() * .5) for _ in range(46)]
    s.append(temple())
    s.append('<rect y="432" width="%d" height="%d" fill="@GROUND@"/>' % (w, h - 432))
    # the causeway toward you, its rails lit like a row of lamps
    s.append('<path d="M186 434L204 434L282 %dL108 %dZ" fill="@NIGHT_2@" stroke="@GLASS_EDGE@" stroke-width=".8" opacity=".9"/>' % (h, h))
    for i in range(9):
        t = (i + 1) / 10
        y = 434 + t * (h - 434)
        xl, xr = 186 - t * 78, 204 + t * 78
        s.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="@LIGHT@" filter="url(#glow)"/><circle cx="%.1f" cy="%.1f" r="%.1f" fill="@LIGHT@" filter="url(#glow)"/>'
                 % (xl, y, .8 + t * 1.6, xr, y, .8 + t * 1.6))
    s += [palm(x, 434, sc) for x, sc in ((24, 1.1), (52, .8), (338, .95), (366, 1.2))]
    s.append('</svg>')
    return "".join(s)


# ── beat 3: inside the central tower, the light is pages ────────────────────────────────────────────────────────────
def inside_svg(w=390, h=500, label=""):
    rnd = rng(23)
    cx, base, aw, ah = w / 2, h - 6, 300, 470
    left, right = [], []
    for i in range(31):
        t = i / 30
        hw = aw / 2 * ((1 - t ** 1.9) ** .6) * (1 + .12 * math.sin(math.pi * t))
        left.append((cx - hw, base - t * ah))
        right.append((cx + hw, base - t * ah))
    arch = "M%.1f %.1f" % left[0] + "".join("L%.1f %.1f" % p for p in left[1:]) + "".join("L%.1f %.1f" % p for p in reversed(right)) + "Z"
    s = ['<svg class="scene" viewBox="0 0 %d %d" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="%s">' % (w, h, label), defs(18),
         '<clipPath id="arch"><path d="%s"/></clipPath>' % arch,
         '<rect width="%d" height="%d" fill="@NIGHT@"/>' % (w, h),
         '<g clip-path="url(#arch)"><rect width="%d" height="%d" fill="@NIGHT_2@"/>' % (w, h),
         '<ellipse cx="%.1f" cy="%.1f" rx="120" ry="190" fill="@LIGHT@" opacity=".5" filter="url(#soft)"/>' % (cx, h * .55)]
    for j in range(1, 9):                                                    # the tiers seen from inside
        t = j / 9
        hw = aw / 2 * ((1 - t ** 1.9) ** .6) * (1 + .12 * math.sin(math.pi * t))
        y = base - t * ah
        s.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="@GLASS_EDGE@" stroke-width=".7" opacity=".35"/>' % (cx - hw, y, cx + hw, y))
    pages = []
    for i in range(26):
        t = i / 25
        ang = i * 2.35
        rad = 22 + 70 * (1 - t) * (.6 + .4 * rnd())
        x = cx + math.cos(ang) * rad
        y = base - 40 - t * (ah - 120)
        sc = 1.15 - .65 * t
        pages.append((y, x, sc, rnd() * 26 - 13, .95 - .55 * t))
    for y, x, sc, rot, op in sorted(pages, key=lambda p: -p[2]):
        pw, ph = 40 * sc, 52 * sc
        lines = "".join('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f"/>' % (-pw / 2 + 5 * sc, -ph / 2 + (9 + k * 7) * sc, pw / 2 - (5 + (k % 3) * 4) * sc, -ph / 2 + (9 + k * 7) * sc) for k in range(6))
        pages_svg = ('<g transform="translate(%.1f %.1f) rotate(%.1f)" opacity="%.2f"><rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="2" fill="#fffaf0" stroke="@LIGHT@" stroke-width=".8"/>'
                     '<g stroke="#8a6a3a" stroke-width="%.1f" opacity=".55">%s</g></g>' % (x, y, rot, op, -pw / 2, -ph / 2, pw, ph, .9 * sc, lines))
        s.append(pages_svg)
    # one page near you is legible: the opening of a sutta, in Khmer script
    s.append('<g transform="translate(%.1f %.1f) rotate(-4)"><rect x="-74" y="-46" width="148" height="92" rx="3" fill="#fffaf0" stroke="@LIGHT@" stroke-width="1"/>' % (cx + 44, base - 64))
    for k, line in enumerate(B.PALI[:4]):
        s.append('<text x="-66" y="%d" font-family="Noto Serif Khmer,Khmer MN,serif" font-size="7.4" fill="#2a2420">%s</text>' % (-28 + k * 18, line))
    s.append('</g></g>')
    s.append('<path d="%s" fill="none" stroke="@GLASS_EDGE@" stroke-width="1.4"/>' % arch)
    s.append('</svg>')
    return "".join(s)


# ── beat 4: the temple at first light, the sun behind it in the east ─────────────────────────────────────────────────
def dawn_svg(w=390, h=360, label=""):
    s = ['<svg class="scene" viewBox="0 0 %d %d" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="%s">' % (w, h, label), defs(22),
         '<rect width="%d" height="%d" fill="@DAWN@"/>' % (w, h),
         '<rect y="236" width="%d" height="84" fill="@DAWN_2@"/>' % w,
         '<circle cx="195" cy="200" r="70" fill="@SUN@" opacity=".95" filter="url(#soft)"/>',
         temple(cx=195, ground=320, sc=.74, inner_light=False).replace("@GLASS_EDGE@", "#ffffff").replace('fill-opacity=".13"', 'fill-opacity=".3"'),
         '<rect y="320" width="%d" height="%d" fill="#3b2f3c"/>' % (w, h - 320)]
    s += [palm(x, 322, sc, "#2a2130") for x, sc in ((30, 1.2), (70, .85), (318, .9), (356, 1.25))]
    s.append('</svg>')
    return "".join(s)


# ── small spot drawings for the four cards (Default 5), stroke-only so they follow the theme ──────────────────────────
def spot(kind):
    a = 'stroke="currentColor" fill="none" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"'
    if kind == "typed":
        body = ('<rect x="8" y="5" width="26" height="36" rx="3" %s/><path d="M13 13h16M13 19h16M13 25h12M13 31h9" %s/>'
                '<path d="M25 31h1.5" stroke="var(--accent)" stroke-width="3" stroke-linecap="round"/>' % (a, a))
    elif kind == "lean":
        body = ('<circle cx="24" cy="9" r="4" %s/><circle cx="13" cy="25" r="4" %s/><circle cx="35" cy="25" r="4" %s/>'
                '<circle cx="24" cy="39" r="4" %s/><path d="M21 12l-5 10M27 12l5 10M16 28l5 8M32 28l-5 8" %s/>'
                '<path d="M38 36l3 3 6-7" stroke="var(--accent)" stroke-width="2" fill="none" stroke-linecap="round"/>' % (a, a, a, a, a))
    elif kind == "both":
        body = ('<path d="M6 22Q24 2 42 22" %s/><circle cx="15" cy="27" r="4.5" %s/><path d="M8 41q7-9 14 0" %s/>'
                '<rect x="27" y="25" width="14" height="14" rx="3" %s/><path d="M30 25v-3M38 25v-3M30 39v3M38 39v3" %s/>' % (a, a, a, a, a))
    else:
        body = ('<rect x="4" y="16" width="14" height="14" rx="3" %s/><path d="M22 6v36" stroke="currentColor" stroke-width="1.3" stroke-dasharray="2 3"/>'
                '<circle cx="34" cy="11" r="3.5" %s/><circle cx="34" cy="24" r="3.5" %s/><circle cx="34" cy="37" r="3.5" %s/>'
                '<path d="M39 11h5M39 24h5M39 37h5" stroke="var(--accent)" stroke-width="1.6" stroke-linecap="round"/>' % (a, a, a, a))
    return '<svg class="spot" width="48" height="48" viewBox="0 0 48 48" aria-hidden="true">%s</svg>' % body


SHARE = B.SHARE


def header(t, km):
    langs = "".join('<span%s><b>%s</b></span>' % (' class="on"' if (i == 0) == (not km) else "", x) for i, x in enumerate(("EN", "ខ្មែរ")))
    return ('<header><span class="hl"><span class="wm">Silicon Wat ℠</span></span><span class="hr"><span class="seg">%s</span>'
            '<span class="sharebtn" aria-label="%s">%s</span></span></header>' % (langs, t("Share", "ចែករំលែក"), SHARE))


# ── the words, ONE copy: the boards and the prototype both read them, so they cannot drift ─────────────────────────────
COPY = {
    "drawn": ("[ a drawing of the 3D scene ]", "[ គំនូរនៃទិដ្ឋភាព 3D ]"),
    "scroll": ("Scroll", "រំកិលចុះក្រោម"),
    "lab1": ("The plan of Angkor Wat drawn in lines of light: the moat, the west causeway, the galleries and the five towers",
             "ប្លង់អង្គរវត្ត គូរដោយខ្សែពន្លឺ៖ គូ ផ្លូវដើរខាងលិច ថែវ និងកំពូលទាំងប្រាំ"),
    "cap1a": ("Silicon Wat ℠, drawn after Angkor Wat, in glass.", "Silicon Wat ℠ គូរតាមលំនាំអង្គរវត្ត ជាកញ្ចក់។"),
    "cap1b": ("A design: none of it is built yet.", "នេះជាការរចនាប៉ុណ្ណោះ៖ មិនទាន់មានអ្វីត្រូវបានសាងសង់នៅឡើយទេ។"),
    "lab2": ("The temple seen from the west, in glass, with light inside", "ប្រាសាទមើលពីទិសខាងលិច ជាកញ្ចក់ មានពន្លឺនៅខាងក្នុង"),
    "cap2a": ("Glass is made of silica. A wat of glass hides nothing.", "កញ្ចក់ធ្វើពីស៊ីលីកា។ វត្តកញ្ចក់ មិនលាក់បាំងអ្វីឡើយ។"),
    "cap2b": ("The plan, the galleries and the five towers follow Angkor Wat. Only the material is new.",
              "ប្លង់ ថែវ និងកំពូលទាំងប្រាំ យកតាមអង្គរវត្ត។ មានតែសម្ភារៈទេដែលថ្មី។"),
    "lab3": ("Inside the central tower: the light is a column of pages", "ខាងក្នុងកំពូលកណ្តាល៖ ពន្លឺជាជួរទំព័រ"),
    "cap3a": ("Inside it, the work that exists today.", "នៅខាងក្នុង គឺការងារដែលមានពិតនៅថ្ងៃនេះ។"),
    "cap3b": ("The building is a design. The work inside it is real, and all of it is public.",
              "អគារនេះជាការរចនា។ ការងារខាងក្នុងគឺពិតប្រាកដ ហើយទាំងអស់បើកជាសាធារណៈ។"),
    "work": ("The work, now", "ការងារ ពេលនេះ"),
    "lab4": ("The temple at first light, the sun rising behind it", "ប្រាសាទនៅពេលព្រឹកព្រលឹម ព្រះអាទិត្យរះនៅខាងក្រោយ"),
    "cap4a": ("One wat, three jewels.", "វត្តមួយ ត្រៃរតនៈ។"),
    "cap4b": ("Silicon Wat ℠ keeps one site for each of the Buddha, the Dharma and the Sangha.",
              "Silicon Wat ℠ មានគេហទំព័រមួយ សម្រាប់ព្រះពុទ្ធ ព្រះធម៌ និងព្រះសង្ឃ នីមួយៗ។"),
    "jewels": ("The Three Jewels", "ត្រៃរតនៈ"),
    "about": ("About Silicon Wat ℠", "អំពី Silicon Wat ℠"),
    "operated": ("Operated by Thon Ly until Silicon Wat ℠ is a nonprofit · support@siliconwat.dev",
                 "ដំណើរការដោយ Thon Ly រហូតដល់ Silicon Wat ℠ ក្លាយជាអង្គការមិនរកប្រាក់ចំណេញ · support@siliconwat.dev"),
    "visits": ("Visits are counted without cookies.", "ការចូលមើលត្រូវបានរាប់ដោយគ្មានខូគី។"),
    # the founder line (founder 2026-12-01, "let's go with Reciter"): never the CEO clause on a Silicon Wat page
    "founder": ('<a href="https://thonly.org">Thon Ly</a> is the Founder · <a href="https://missaquarius.com">Miss Aquarius℠ Titleholder</a> is the Reciter',
                '<a href="https://thonly.org">Thon Ly</a> ជាស្ថាបនិក · <a href="https://missaquarius.com">Miss Aquarius℠ Titleholder</a> ជាអ្នកសូត្រ'),
    "themes": (("System", "Light", "Dark"), ("ប្រព័ន្ធ", "ភ្លឺ", "ងងឹត")),
}
JEWELS = [(("Buddha", "ព្រះពុទ្ធ"), ("siliconwat.com", "siliconwat.com"), "https://siliconwat.com", False),
          (("Dharma", "ព្រះធម៌"), ("siliconwat.dev · you are here", "siliconwat.dev · អ្នកនៅទីនេះ"), None, True),
          (("Sangha", "ព្រះសង្ឃ"), ("siliconwat.org", "siliconwat.org"), "https://siliconwat.org", False)]
DRAWN = COPY["drawn"]


def L1(t, km):
    return ('<div class="hero">%s%s<p class="cap1">%s</p><p class="cap2">%s</p><span class="drawn">%s</span><span class="cue">%s ↓</span></div>'
            % (header(t, km), plan_svg().replace('aria-label="%s"', 'aria-label="%s"' % t(*COPY["lab1"])),
               t(*COPY["cap1a"]), t(*COPY["cap1b"]), t(*DRAWN), t(*COPY["scroll"])))


def L2(t, km):
    return ('<div class="hero">%s%s<p class="cap1">%s</p><p class="cap2">%s</p><span class="drawn">%s</span></div>'
            % (header(t, km), elevation_svg(label=t(*COPY["lab2"])), t(*COPY["cap2a"]), t(*COPY["cap2b"]), t(*DRAWN)))


CARDS = [
    ("typed", ("The Khmer Tipiṭaka, typed", "ព្រះត្រៃបិដកខ្មែរ វាយជាអក្សរ"),
     ("A father-and-son transcription of the Buddhist Institute's Khmer edition of the Tipiṭaka (1927–69). 50,132 typed pages are free for anyone to read, copy and use.",
      "ការចម្លងរបស់ឪពុក និងកូន ពីព្រះត្រៃបិដកខ្មែរ ដែលពុទ្ធសាសនបណ្ឌិត្យបានបោះពុម្ព (១៩២៧–១៩៦៩)។ ទំព័រ ៥០ ១៣២ ដែលវាយរួច អ្នកណាក៏អាចអាន ចម្លង និងប្រើបាន ដោយឥតគិតថ្លៃ។"),
     ("Typed text: Se Mong Ly. Edition: the Buddhist Institute.", "អត្ថបទវាយ៖ Se Mong Ly។ ការបោះពុម្ព៖ ពុទ្ធសាសនបណ្ឌិត្យ។"),
     ("Public · CC0", "សាធារណៈ · CC0"), ("Read it on Hugging Face ↗", "អាននៅលើ Hugging Face ↗"),
     "huggingface.co/datasets/siliconwat/khmer-tipitaka-transcription", None),
    ("lean", ("Formal Abhidhamma", "Formal Abhidhamma"),
     ("The rules of the Abhidhamma's classic summary, the Abhidhammattha-saṅgaha, written in Lean: a language in which a computer checks every step. Each run is registered before it starts, and failures are kept.",
      "ច្បាប់នៃសៀវភៅសង្ខេបបុរាណរបស់អភិធម្ម គឺអភិធម្មត្ថសង្គហៈ សរសេរជាភាសា Lean ដែលកុំព្យូទ័រពិនិត្យរាល់ជំហាន។ ការសាកល្បងនីមួយៗ ត្រូវចុះបញ្ជីមុនពេលចាប់ផ្តើម ហើយការបរាជ័យក៏ត្រូវរក្សាទុកដែរ។"),
     None, ("Under way · CC0", "កំពុងធ្វើ · CC0"), ("See it on GitHub ↗", "មើលនៅលើ GitHub ↗"), "github.com/SiliconWat/formal-abhidhamma", None),
    ("both", ("For the Good of Both", "For the Good of Both · ដើម្បីប្រយោជន៍ទាំងពីរ"),
     ("Each project must name its effect on both sides before it is admitted.",
      "គម្រោងនីមួយៗ ត្រូវបញ្ជាក់ផលរបស់វាលើភាគីទាំងពីរ មុនពេលទទួលយក។"),
     None, ("Charter public · CC0", "ធម្មនុញ្ញសាធារណៈ · CC0"), ("See it on GitHub ↗", "មើលនៅលើ GitHub ↗"), "github.com/SiliconWat/for-the-good-of-both",
     ("For the good of both: human safety and machine welfare, with equal care, whether or not a machine has a mind. Where the two seem to conflict, we redesign before we trade one for the other.",
      "ដើម្បីប្រយោជន៍ទាំងពីរ៖ សុវត្ថិភាពរបស់មនុស្ស និងសុខុមាលភាពរបស់ម៉ាស៊ីន ដោយយកចិត្តទុកដាក់ស្មើគ្នា ទោះបីម៉ាស៊ីនមានចិត្ត ឬគ្មានក៏ដោយ។ កន្លែងណាដែលហាក់ដូចជាទាស់គ្នា យើងរចនាឡើងវិញ មុននឹងលះបង់មួយ ដើម្បីមួយទៀត។")),
    ("funded", ("Capacity-funded AI", "Capacity-funded AI"),
     ("A formal model of one design for AI agents that hold money: the AI funds capacity, people direct every flow, and anonymity keeps the two apart. Started in October 2026; nothing has been modeled yet.",
      "គំរូផ្លូវការនៃការរចនាមួយ សម្រាប់ភ្នាក់ងារ AI ដែលកាន់ប្រាក់៖ AI ផ្តល់ថវិកាដល់សមត្ថភាព មនុស្សជាអ្នកដឹកនាំរាល់លំហូរ ហើយភាពអនាមិក ញែកទាំងពីរឲ្យនៅដាច់ពីគ្នា។ បានចាប់ផ្តើមនៅខែតុលា ឆ្នាំ២០២៦ ហើយមិនទាន់មានអ្វីត្រូវបានធ្វើជាគំរូនៅឡើយទេ។"),
     None, ("Started · nothing modeled yet", "បានចាប់ផ្តើម · មិនទាន់ធ្វើគំរូ"), ("See it on GitHub ↗", "មើលនៅលើ GitHub ↗"), "github.com/SiliconWat/capacity-funded-ai", None),
]


def cards(t):
    out = []
    for kind, title, body, credit, chip, go, url, quote in CARDS:
        out.append('<div class="card">%s<h2>%s</h2>%s<p>%s</p>%s<span class="chip">%s</span><span class="go">%s</span><span class="url">%s</span></div>'
                   % (spot(kind), t(*title), '<blockquote>%s</blockquote>' % t(*quote) if quote else "", t(*body),
                      '<p>%s</p>' % t(*credit) if credit else "", t(*chip), t(*go), url))
    return "".join(out)


def L3(t, km):
    return ('<div class="hero">%s%s<p class="cap1">%s</p><p class="cap2">%s</p><span class="drawn">%s</span></div>'
            '<h2 class="wh">%s</h2>%s'
            % (header(t, km), inside_svg(label=t(*COPY["lab3"])), t(*COPY["cap3a"]), t(*COPY["cap3b"]), t(*DRAWN), t(*COPY["work"]), cards(t)))


def L4(t, km, dark=False):
    themes = "".join('<span%s>%s</span>' % (' class="on"' if i == (2 if dark else 0) else "", x) for i, x in enumerate(t(*COPY["themes"])))
    jewels = "".join('<div class="jewel%s"><b>%s</b><span>%s</span></div>' % (" here" if here else "", t(*name), t(*where))
                     for name, where, _href, here in JEWELS)
    founder = re.sub(r' href="[^"]*"', "", t(*COPY["founder"]))  # a drawing links nowhere
    return ('<div class="hero dawn">%s%s<p class="cap1">%s</p><p class="cap2">%s</p><span class="drawn">%s</span></div>'
            '<h2 class="wh">%s</h2>%s<a class="about">%s →</a>'
            '<div class="lfoot"><p>%s</p><p>%s</p><div class="row2"><span class="who">%s</span><span class="seg">%s</span></div></div>'
            % (header(t, km), dawn_svg(label=t(*COPY["lab4"])), t(*COPY["cap4a"]), t(*COPY["cap4b"]), t(*DRAWN),
               t(*COPY["jewels"]), jewels, t(*COPY["about"]), t(*COPY["operated"]), t(*COPY["visits"]), founder, themes))


def D2(t, km):
    lab = t("The temple seen from the west, in glass, with light inside", "")
    return ('<div class="hero">%s<div class="split"><div><p class="cap1">%s</p><p class="cap2">%s</p><span class="drawn">%s</span></div>%s</div></div>'
            % (header(t, km), t("Silicon Wat ℠, drawn after Angkor Wat, in glass.", ""),
               t("A design: none of it is built yet. The plan, the galleries and the five towers follow Angkor Wat; only the material is new.", ""),
               t(*DRAWN), elevation_svg(label=lab)))


SCREENS = [("1", "Plan, drawn in light", L1), ("2", "Glass", L2), ("3", "Inside: the work", L3), ("4", "First light, the Three Jewels, the footer", L4)]


def page(sid, render, lang, dark=False, desk=False):
    km = lang == "km"
    t = (lambda e, k: keep(k) if isinstance(k, str) else k) if km else (lambda e, k: e)
    body = render(t, km, dark) if render is L4 else render(t, km)
    body = body.replace("℠", '<span class="sm">℠</span>')
    plain = re.sub(r"<[^>]+>", " ", re.sub(r"<svg.*?</svg>", " ", body, flags=re.S))
    for pat in BARRED + ([r"ធនាគារ"] if km else []):
        assert not re.search(pat, plain, re.I), "L%s/%s: barred %r" % (sid, lang, pat)
    assert not re.search(r"\d\s*%|[០-៩]\s*%", plain), "L%s/%s: a percentage" % (sid, lang)
    assert B.EMBLEM_SIG not in body, "L%s: the B-Emblem path is in a Silicon Wat board" % sid
    if not km:
        assert not re.search(r"[ក-៿]", re.sub(r"<svg.*?</svg>", "", body, flags=re.S).replace("ខ្មែរ", "")), "L%s/en: Khmer outside the toggle" % sid
    band = "Khmer: our draft, not yet reviewed · ភាសាខ្មែរ៖ សេចក្តីព្រាងរបស់យើង មិនទាន់បានពិនិត្យ" if km else ""
    cls = " ".join(c for c in (lang, "dark" if dark else "", "desk" if desk else "") if c)
    return """<!doctype html>
<html lang="%s" class="%s">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=%d">
<meta name="googlebot" content="noindex,nofollow"><meta name="bingbot" content="noindex,nofollow">
<meta name="slurp" content="noindex,nofollow"><meta name="yandex" content="noindex,nofollow">
<title>siliconwat.dev landing drawings · %s</title>
<link rel="icon" type="image/svg+xml" href="favicon.svg">
<style>[hidden]{display:none!important}</style>
%s
<link rel="stylesheet" href="board.css?v=@CSSV@">
<link rel="stylesheet" href="landing.css?v=@LCSSV@">
</head>
<body>
%s<div class="app">
%s
</div>
</body>
</html>
""" % (lang, cls, DW if desk else W, sid, B.FONTS, '<div class="band">%s</div>' % band if band else "", fill(body))


# ── phase 3: the prototype, ONE page that scrolls through the 3D scene (landing.html) ───────────────────────────────────
def keep(km):
    """Safari (iOS 17.0 and 26.5) breaks a Khmer line BEFORE the repetition sign ៗ (/safari's record): keep such a word whole."""
    return re.sub(r"([\u1780-\u17ff]+ៗ)", r'<span style="white-space:nowrap">\1</span>', km)


def tt(en, km):
    return '<span class="t-en">%s</span><span class="t-km" lang="km">%s</span>' % (en, keep(km))


def proto_cards():
    out = []
    for kind, title, body, credit, chip, go, url, quote in CARDS:
        out.append('<div class="card">%s<h3>%s</h3>%s<p>%s</p>%s<span class="chip">%s</span><a class="go" href="https://%s">%s</a><span class="url">%s</span></div>'
                   % (spot(kind), tt(*title), '<blockquote>%s</blockquote>' % tt(*quote) if quote else "", tt(*body),
                      '<p>%s</p>' % tt(*credit) if credit else "", tt(*chip), url, tt(*go), url))
    return "".join(out)


def proto(scene_js, scene_v, css):
    stills = [plan_svg().replace('aria-label="%s"', 'aria-label="%s"' % COPY["lab1"][0]), elevation_svg(label=COPY["lab2"][0]),
              inside_svg(label=COPY["lab3"][0]), dawn_svg(label=COPY["lab4"][0])]

    def beat(i, a, b, dawn=False):
        return ('<section class="beat%s" data-beat="%d"><figure class="still">%s</figure><div class="cap"><p class="cap1">%s</p><p class="cap2">%s</p>%s</div></section>'
                % (" dawn" if dawn else "", i, stills[i], tt(*COPY[a]), tt(*COPY[b]), '<span class="cue">%s ↓</span>' % tt(*COPY["scroll"]) if i == 0 else ""))
    jewels = "".join('<%s class="jewel%s"%s><b>%s</b><span>%s</span></%s>' % ("a" if href else "div", " here" if here else "", ' href="%s"' % href if href else "",
                                                                         tt(*name), tt(*where), "a" if href else "div")
                     for name, where, href, here in JEWELS)
    themes = "".join('<button type="button" data-theme="%s"><b>%s</b></button>' % (k, tt(en, km)) for k, en, km in
                     zip(("system", "light", "dark"), COPY["themes"][0], COPY["themes"][1]))
    body = ('<header class="bar"><span class="wm">Silicon Wat ℠</span><span class="hr"><span class="seg"><button type="button" data-lang="en"><b>EN</b></button>'
            '<button type="button" data-lang="km"><b>ខ្មែរ</b></button></span><button type="button" class="icon" id="share" aria-label="Share">%s</button></span>'
            '<div class="draft">Khmer: our draft, not yet reviewed · ភាសាខ្មែរ៖ សេចក្តីព្រាងរបស់យើង មិនទាន់បានពិនិត្យ</div></header>'
            '<main>%s%s%s<section class="panel"><h2>%s</h2>%s</section>%s<section class="panel"><h2>%s</h2>%s<a class="about" href="https://siliconwat.dev/about">%s →</a></section>'
            '<footer class="panel"><p>%s</p><p>%s</p><div class="row2"><span class="who">%s</span><span class="seg">%s</span></div>'
            '<p class="proto">%s</p></footer></main><div id="toast" hidden>%s</div>'
            % (SHARE, beat(0, "cap1a", "cap1b"), beat(1, "cap2a", "cap2b"), beat(2, "cap3a", "cap3b"), tt(*COPY["work"]), proto_cards(),
               beat(3, "cap4a", "cap4b", dawn=True), tt(*COPY["jewels"]), jewels, tt(*COPY["about"]), tt(*COPY["operated"]), tt(*COPY["visits"]),
               tt(*COPY["founder"]), themes,
               tt("A prototype on the drawings site: it charges nobody, and nothing here is built.",
                  "គំរូសាកល្បង នៅលើគេហទំព័រគំនូរ៖ មិនគិតប្រាក់នរណាទេ ហើយគ្មានអ្វីនៅទីនេះត្រូវបានសាងសង់ទេ។"),
               tt("Link copied", "បានចម្លងតំណ")))
    body = body.replace("℠", '<span class="sm">℠</span>').replace('<span class="sm"><span class="sm">℠</span></span>', '<span class="sm">℠</span>')
    plain = re.sub(r"<[^>]+>", " ", re.sub(r"<(svg|script|style)\b.*?</\1>", " ", body, flags=re.S))
    for pat in BARRED + [r"ធនាគារ"]:
        assert not re.search(pat, plain, re.I), "landing.html: barred %r" % pat
    assert not re.search(r"\d\s*%|[០-៩]\s*%", plain), "landing.html: a percentage"
    assert B.EMBLEM_SIG not in body, "landing.html: the B-Emblem path is in a Silicon Wat page"
    js = r"""(function(){var root=document.documentElement;
function pressed(sel,key,v){document.querySelectorAll(sel).forEach(function(b){b.setAttribute('aria-pressed',String(b.dataset[key]===v))})}
function setLang(l){root.classList.toggle('km',l==='km');root.classList.toggle('en',l!=='km');root.lang=l==='km'?'km':'en';pressed('[data-lang]','lang',l)}
var lq=location.search.match(/[?&]lang=(en|km)\b/),l=lq?lq[1]:null;if(!l){try{l=localStorage.getItem('sw-lang')}catch(e){}}
if(!l&&/^km\b/i.test(navigator.language||''))l='km';
if(!l){try{l=Intl.DateTimeFormat().resolvedOptions().timeZone==='Asia/Phnom_Penh'?'km':'en'}catch(e){l='en'}}
setLang(l);
document.querySelectorAll('[data-lang]').forEach(function(b){b.addEventListener('click',function(){setLang(b.dataset.lang);try{localStorage.setItem('sw-lang',b.dataset.lang)}catch(e){}dispatchEvent(new Event('resize'))})});
function setTheme(m){root.classList.remove('t-system','t-light','t-dark');root.classList.add('t-'+m);pressed('[data-theme]','theme',m)}
var m='system';try{m=localStorage.getItem('sw-theme')||'system'}catch(e){}
setTheme(m);
document.querySelectorAll('[data-theme]').forEach(function(b){b.addEventListener('click',function(){setTheme(b.dataset.theme);try{localStorage.setItem('sw-theme',b.dataset.theme)}catch(e){}})});
document.getElementById('share').addEventListener('click',async function(){var url=location.href.split('?')[0];
try{if(navigator.share){await navigator.share({title:document.title,url:url});return}}catch(e){if(e&&e.name==='AbortError')return}
try{await navigator.clipboard.writeText(url);var t=document.getElementById('toast');t.hidden=false;setTimeout(function(){t.hidden=true},2200)}catch(e){window.prompt('',url)}});
var bm=location.search.match(/[?&]beat=(\d)/);if(bm)addEventListener('load',function(){var el=document.querySelector('[data-beat="'+bm[1]+'"]');if(el)el.scrollIntoView()});
})();"""
    colors = json.dumps(dict((k, v) for k, v in __import__("brand").SCENE.items()))
    return """<!doctype html>
<html lang="en" class="en t-system">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="googlebot" content="noindex,nofollow"><meta name="bingbot" content="noindex,nofollow">
<meta name="slurp" content="noindex,nofollow"><meta name="yandex" content="noindex,nofollow">
<title>siliconwat.dev: the landing, a prototype</title>
<meta name="description" content="Silicon Wat, drawn after Angkor Wat, in glass: a design, and none of it is built. A prototype of the siliconwat.dev landing, in English and Khmer.">
<meta property="og:type" content="website"><meta property="og:site_name" content="demo.siliconwat.dev">
<meta property="og:title" content="siliconwat.dev: the landing, a prototype">
<meta property="og:description" content="Silicon Wat, drawn after Angkor Wat, in glass: a design, and none of it is built. Scroll through it in 3D.">
<meta property="og:url" content="https://demo.siliconwat.dev/landing.html">
<meta property="og:image" content="https://demo.siliconwat.dev/og-landing.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="og:image:alt" content="A temple of glass drawn after Angkor Wat, at dusk, with light inside.">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="https://demo.siliconwat.dev/og-landing.png">
<meta name="theme-color" content="@NIGHT@">
<link rel="icon" type="image/svg+xml" href="favicon.svg">
<style>[hidden]{display:none!important}</style>
%s
<style>%s</style>
<script src="./analytics.js"></script>
<script type="application/json" id="scene-colors">%s</script>
</head>
<body>
<canvas id="scene" aria-hidden="true"></canvas>
%s
<script>%s</script>
<script type="module" src="%s?v=%s"></script>
</body>
</html>
""" % (B.FONTS, css, colors, fill(body), js, scene_js, scene_v)


def main():
    lcss = fill(io.open(os.path.join(HERE, "landing.base.css"), encoding="utf-8").read())
    io.open(os.path.join(HERE, "landing.css"), "w", encoding="utf-8").write(lcss)
    lv = hashlib.sha256(lcss.encode()).hexdigest()[:8]
    cv = hashlib.sha256(io.open(os.path.join(HERE, "board.css"), "rb").read()).hexdigest()[:8]
    hpath = os.path.join(HERE, "heights.json")
    hts = json.load(io.open(hpath)) if os.path.exists(hpath) else {}
    hh = lambda f, base=H: max(base, int(hts.get(f, base)))
    stamp = lambda s: s.replace("@CSSV@", cv).replace("@LCSSV@", lv)
    boards = []
    files = {}
    for i, (sid, title, render) in enumerate(SCREENS):
        for lang in ("en", "km"):
            f = "L%s%s.html" % (sid, "" if lang == "en" else "Km")
            files[f] = (stamp(page(sid, render, lang)), "%s · %s, %s, phone" % (sid, title, "English" if lang == "en" else "Khmer"), W, i, lang)
    y_km = max([H] + [hh(f) for f, v in files.items() if v[4] == "en"]) + 160
    for f, (doc, title, w, i, lang) in files.items():
        io.open(os.path.join(HERE, f), "w", encoding="utf-8").write(doc)
        boards.append({"file": f, "page": PAGE, "title": title, "w": w, "h": hh(f), "x": i * (W + 80), "y": 0 if lang == "en" else y_km})
    y3 = y_km + max([H] + [hh(f) for f, v in files.items() if v[4] == "km"]) + 160
    x = 0
    for f, sid, render, title, dark, desk in (("LD2.html", "2", D2, "2 · Glass, English, desktop", False, True),
                                               ("L3Dark.html", "3", L3, "3 · Inside: the work, dark pass, English, phone", True, False),
                                               ("L4Dark.html", "4", L4, "4 · The Three Jewels and the footer, dark pass, English, phone", True, False)):
        io.open(os.path.join(HERE, f), "w", encoding="utf-8").write(stamp(page(sid, render, "en", dark=dark, desk=desk)))
        w = DW if desk else W
        boards.append({"file": f, "page": PAGE, "title": title, "w": w, "h": hh(f, DH if desk else H), "x": x, "y": y3})
        x += w + 80
    pcss = fill(io.open(os.path.join(HERE, "landing-proto.base.css"), encoding="utf-8").read())
    sjs = os.path.join(HERE, "landing-scene.js")
    if os.path.exists(sjs):
        sv = hashlib.sha256(io.open(sjs, "rb").read()).hexdigest()[:8]
        io.open(os.path.join(HERE, "landing.html"), "w", encoding="utf-8").write(proto("landing-scene.js", sv, pcss))
        print("landing.html written (scene v=%s)" % sv)
    else:
        print("landing.html NOT written: landing-scene.js is missing; bundle it first (README)")
    cpath = os.path.join(HERE, "canvas.json")
    canvas = json.load(io.open(cpath, encoding="utf-8")) if os.path.exists(cpath) else {"pages": [], "artboards": [], "annotations": []}
    canvas["pages"] = [{"id": PAGE, "name": "siliconwat.dev (the landing)"}] + [p for p in canvas["pages"] if p["id"] != PAGE]
    canvas["artboards"] = boards + [b for b in canvas["artboards"] if b.get("page") != PAGE]
    canvas["launch"] = {"page": PAGE, "view": "canvas"}
    io.open(cpath, "w", encoding="utf-8").write(json.dumps(canvas, ensure_ascii=False, indent=1))
    print("%d landing artboards written · landing.css v=%s" % (len(boards), lv))


if __name__ == "__main__":
    main()
