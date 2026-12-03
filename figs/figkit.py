"""SVG drawing kit for the ONE BIT report figures.

Coordinates are PostScript points: 1 unit = 1 pt on the printed page, so font
sizes are true print sizes. Everything stays vector in the PDF, and nothing is
transparent: depth comes from gradients and from layered opaque shapes whose colours
are blended here, in advance. A printer therefore never has to flatten (rasterise)
any part of a figure, and the artwork prints as line art at the device resolution.

Text markup understood by `text()`:
    *x*   italic      **x**  semibold      `x`  monospace
    a_{b} subscript   a^{b}  superscript   ~x~  serif italic (maths symbols)

Every text call records its bounding box (measured from the real font files), and
`save()` reports any two labels that overlap, so no figure ships with colliding text.
"""
import math
import re
import subprocess
from functools import lru_cache
from pathlib import Path
from xml.sax.saxutils import escape

from fontTools.ttLib import TTFont

# ---- palette: one genuinely different hue per role ----
NAVY_D, NAVY, NAVY_M, NAVY_L = "#071326", "#0D1F3C", "#1A3562", "#5B7DB1"     # issuer
ORANGE_D, ORANGE, ORANGE_L = "#AD4708", "#DD6316", "#F7A15C"                  # holder, wallet
PLUM_D, PLUM, PLUM_M, PLUM_L = "#2E1230", "#4E2150", "#6B3270", "#B88DBB"     # verifier
GOLD_D, GOLD, GOLD_L = "#8C6914", "#BE8E1E", "#EDCB73"                        # registry, secure hardware
RED_D, RED, RED_L = "#8B1A13", "#B8281F", "#E4695B"                           # adversary
TAUPE_D, TAUPE, TAUPE_L = "#4D4037", "#7B6A5B", "#BCA996"                     # platform, neutral
INK = "#000000"            # pure black: a printer lays it down as solid toner, never as a halftone
MUTE = "#3A4350"
SOFT = "#5F6A7A"
HAIR = "#AEB7C6"
WHITE = "#FFFFFF"

MIN_SIZE = 6.2          # no label is set smaller than this (print size in points, before the page scale)

SANS = "'Source Sans 3'"
MONO = "Source Code Pro"
SERIF = "'Source Serif 4'"

FONT_DIR = Path(__file__).resolve().parent.parent / "fonts"


def _hex(c):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def mix(a, b, t):
    """Colour `a` moved toward `b` by `t` (0 gives a, 1 gives b). The result is opaque."""
    ra, rb = _hex(a), _hex(b)
    return "#%02X%02X%02X" % tuple(round(x + (y - x) * t) for x, y in zip(ra, rb))


def _blend(colour, opacity, bg):
    """The opaque colour that `colour` at `opacity` shows on the background `bg`."""
    if opacity is None or colour in (None, "none"):
        return colour
    if bg is None or not str(colour).startswith("#") or not str(bg).startswith("#"):
        raise ValueError("opacity needs a plain colour and the plain background it sits on (bg=...)")
    return mix(bg, colour, opacity)


_TOKEN = re.compile(r"(\*\*.+?\*\*|\*.+?\*|`.+?`|~.+?~|_\{.+?\}|\^\{.+?\})", re.S)


@lru_cache(maxsize=None)
def _font(name):
    f = TTFont(str(FONT_DIR / name))
    return f.getBestCmap(), f["hmtx"].metrics, f["head"].unitsPerEm


def _fontfile(family, weight, italic):
    if family == MONO:
        return "SourceCodePro-Semibold.otf" if weight >= 600 else "SourceCodePro-Regular.otf"
    if family == SERIF:
        return "SourceSerif4-It.otf" if italic else "SourceSerif4-Regular.otf"
    w = "Bold" if weight >= 700 else ("Semibold" if weight >= 600 else "Regular")
    if italic:
        return f"SourceSans3-{w}It.otf" if w != "Regular" else "SourceSans3-It.otf"
    return f"SourceSans3-{w}.otf"


def _w(s, size, family=SANS, weight=400, italic=False):
    cmap, hmtx, upm = _font(_fontfile(family, weight, italic))
    tot = 0
    for ch in s:
        g = cmap.get(ord(ch))
        tot += hmtx[g][0] if g else upm * 0.5
    return tot * size / upm


def text_width(s, size, weight=400, family=SANS, italic=False, spacing=0.0):
    """Width in points of a marked-up string."""
    size = max(size, MIN_SIZE)
    w = 0.0
    n = 0
    for tok in _TOKEN.split(s):
        if not tok:
            continue
        if tok.startswith("**") and tok.endswith("**") and len(tok) > 4:
            t = tok[2:-2]; w += _w(t, size, family, max(weight, 600), italic)
        elif tok.startswith("*") and tok.endswith("*") and len(tok) > 2:
            t = tok[1:-1]; w += _w(t, size, family, weight, True)
        elif tok.startswith("`") and tok.endswith("`"):
            t = tok[1:-1]; w += _w(t, size * 0.9, MONO, weight, False)
        elif tok.startswith("~") and tok.endswith("~") and len(tok) > 2:
            t = tok[1:-1]; w += _w(t, size * 1.04, SERIF, 400, True)
        elif tok.startswith("_{") or tok.startswith("^{"):
            t = tok[2:-1]; w += _w(t, size * 0.72, family, weight, italic)
        else:
            t = tok; w += _w(t, size, family, weight, italic)
        n += len(t)
    return w + float(spacing or 0) * n


class Fig:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.parts, self.defs = [], []
        self._ids = {}
        self._n = 0
        self.boxes = []          # (x0, y0, x1, y1, text) of every label

    # ------------------------------------------------------------ plumbing
    def add(self, s):
        self.parts.append(s)

    def _id(self, key, make):
        if key not in self._ids:
            self._n += 1
            i = f"d{self._n}"
            self._ids[key] = i
            self.defs.append(make(i))
        return self._ids[key]

    def lin(self, stops, x1=0, y1=0, x2=0, y2=1):
        """Linear gradient; stops = [(offset, colour[, opacity])]. Returns a paint string."""
        if any(len(s) > 2 for s in stops):
            raise ValueError("gradient stops must be opaque")
        key = ("lin", tuple(stops), x1, y1, x2, y2)

        def make(i):
            st = "".join(
                f'<stop offset="{s[0]}" stop-color="{s[1]}"' + (f' stop-opacity="{s[2]}"' if len(s) > 2 else "") + "/>"
                for s in stops)
            return f'<linearGradient id="{i}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{st}</linearGradient>'
        return f"url(#{self._id(key, make)})"

    def rad(self, stops, cx=0.35, cy=0.3, r=0.8):
        if any(len(s) > 2 for s in stops):
            raise ValueError("gradient stops must be opaque")
        key = ("rad", tuple(stops), cx, cy, r)

        def make(i):
            st = "".join(
                f'<stop offset="{s[0]}" stop-color="{s[1]}"' + (f' stop-opacity="{s[2]}"' if len(s) > 2 else "") + "/>"
                for s in stops)
            return f'<radialGradient id="{i}" cx="{cx}" cy="{cy}" r="{r}">{st}</radialGradient>'
        return f"url(#{self._id(key, make)})"

    def clip_rect(self, x, y, w, h, r=0):
        key = ("clip", round(x, 2), round(y, 2), round(w, 2), round(h, 2), r)
        return self._id(key, lambda i: f'<clipPath id="{i}"><rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" '
                                       f'height="{h:.2f}" rx="{r}" ry="{r}"/></clipPath>')

    def group_open(self, clip=None, transform=None):
        a = ""
        if clip:
            a += f' clip-path="url(#{clip})"'
        if transform:
            a += f' transform="{transform}"'
        self.add(f"<g{a}>")

    def group_close(self):
        self.add("</g>")

    # ------------------------------------------------------------ shapes
    def rect(self, x, y, w, h, fill="none", stroke="none", sw=0.8, r=3, dash=None, opacity=None, bg=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        fill, stroke = _blend(fill, opacity, bg), _blend(stroke, opacity, bg)
        self.add(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{r}" ry="{r}" '
                 f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')

    def line(self, x1, y1, x2, y2, stroke=NAVY, sw=0.9, dash=None, cap="butt", opacity=None, bg=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        stroke = _blend(stroke, opacity, bg)
        self.add(f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{stroke}" '
                 f'stroke-width="{sw}" stroke-linecap="{cap}"{d}/>')

    def path(self, d, stroke="none", sw=0.9, fill="none", dash=None, cap="round", join="round", opacity=None,
             marker=None, bg=None):
        da = f' stroke-dasharray="{dash}"' if dash else ""
        fill, stroke = _blend(fill, opacity, bg), _blend(stroke, opacity, bg)
        m = f' marker-end="url(#{self._marker(marker)})"' if marker else ""
        self.add(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="{cap}" '
                 f'stroke-linejoin="{join}"{da}{m}/>')

    def circle(self, cx, cy, r, fill="none", stroke="none", sw=0.9, opacity=None, bg=None):
        fill, stroke = _blend(fill, opacity, bg), _blend(stroke, opacity, bg)
        self.add(f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')

    def ellipse(self, cx, cy, rx, ry, fill="none", stroke="none", sw=0.9, opacity=None, bg=None):
        fill, stroke = _blend(fill, opacity, bg), _blend(stroke, opacity, bg)
        self.add(f'<ellipse cx="{cx:.2f}" cy="{cy:.2f}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{stroke}" '
                 f'stroke-width="{sw}"/>')

    # ------------------------------------------------------------ depth
    def shadow(self, x, y, w, h, r=4, dy=1.1, spread=1.7, alpha=0.30, color=NAVY_D, layers=5, bg=WHITE):
        """Tight drop shadow: nested opaque shapes, each the colour a translucent layer would give on `bg`."""
        a = alpha / layers
        for n, k in enumerate(range(layers, 0, -1), start=1):
            e = spread * k / layers
            self.rect(x - e, y - e + dy, w + 2 * e, h + 2 * e, fill=mix(bg, color, 1 - (1 - a) ** n), r=r + e)

    def card(self, x, y, w, h, r=4, fill=WHITE, stroke=HAIR, sw=0.7, shadow=True, dy=1.0, spread=1.6, alpha=0.26,
             shadow_color=NAVY_D, bg=WHITE):
        if shadow:
            self.shadow(x, y, w, h, r=r, dy=dy, spread=spread, alpha=alpha, color=shadow_color, bg=bg)
        self.rect(x, y, w, h, fill=fill, stroke=stroke, sw=sw, r=r)

    def sheen(self, stops, strength=0.16, part=0.5, steps=4):
        """A vertical gradient with a white sheen over its upper `part`, baked into opaque stops.

        `stops` is [(offset, colour)], top to bottom. Returns a paint string."""
        stops = sorted(stops)

        def base(t):
            if t <= stops[0][0]:
                return stops[0][1]
            for (o0, c0), (o1, c1) in zip(stops, stops[1:]):
                if t <= o1:
                    return mix(c0, c1, (t - o0) / (o1 - o0)) if o1 > o0 else c1
            return stops[-1][1]

        offs = sorted(set([round(part * k / steps, 4) for k in range(steps + 1)] + [round(o, 4) for o, _ in stops]))
        out = []
        for t in offs:
            c = base(t)
            if t < part:
                c = mix(c, WHITE, strength * (1 - t / part))
            out.append((t, c))
        return self.lin(out)

    def glossdot(self, cx, cy, r, base, light, dark):
        self.circle(cx, cy, r, fill=self.rad([(0, light), (0.6, base), (1, dark)]), stroke=dark, sw=0.6)
        self.ellipse(cx - r * 0.3, cy - r * 0.38, r * 0.32, r * 0.19, fill=mix(light, WHITE, 0.7))

    # ------------------------------------------------------------ arrows
    def _marker(self, color):
        return self._id(("arr", color), lambda i:
                        f'<marker id="{i}" viewBox="0 0 10 10" refX="8.6" refY="5" markerWidth="6.2" markerHeight="6.2" '
                        f'orient="auto-start-reverse" markerUnits="userSpaceOnUse">'
                        f'<path d="M0.6,1.1 L9.4,5 L0.6,8.9 L2.7,5 Z" fill="{color}"/></marker>')

    def arrow(self, x1, y1, x2, y2, stroke=NAVY, sw=1.3, dash=None, both=False):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        mid = self._marker(stroke)
        ms = f' marker-start="url(#{mid})"' if both else ""
        self.add(f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{stroke}" '
                 f'stroke-width="{sw}"{d} stroke-linecap="butt" marker-end="url(#{mid})"{ms}/>')

    def flow(self, pts, stroke=NAVY, sw=1.3, dash=None, radius=5):
        """Arrow along a polyline with rounded corners."""
        d = f"M{pts[0][0]:.2f},{pts[0][1]:.2f}"
        for k in range(1, len(pts) - 1):
            (x0, y0), (x1, y1), (x2, y2) = pts[k - 1], pts[k], pts[k + 1]
            l1 = math.hypot(x1 - x0, y1 - y0); l2 = math.hypot(x2 - x1, y2 - y1)
            rr = min(radius, l1 / 2, l2 / 2)
            ax, ay = x1 - (x1 - x0) / l1 * rr, y1 - (y1 - y0) / l1 * rr
            bx, by = x1 + (x2 - x1) / l2 * rr, y1 + (y2 - y1) / l2 * rr
            d += f" L{ax:.2f},{ay:.2f} Q{x1:.2f},{y1:.2f} {bx:.2f},{by:.2f}"
        d += f" L{pts[-1][0]:.2f},{pts[-1][1]:.2f}"
        self.path(d, stroke=stroke, sw=sw, dash=dash, marker=stroke, cap="butt")

    # ------------------------------------------------------------ text
    def text(self, x, y, s, size=7.2, fill=INK, anchor="start", weight=400, family=SANS, italic=False,
             spacing=None, opacity=None, track=True, strike=False, bg=None):
        fill = _blend(fill, opacity, bg)
        size = max(size, MIN_SIZE)
        out = []
        for tok in _TOKEN.split(s):
            if not tok:
                continue
            if tok.startswith("**") and tok.endswith("**") and len(tok) > 4:
                out.append(f'<tspan font-weight="{max(weight, 600)}">{escape(tok[2:-2])}</tspan>')
            elif tok.startswith("*") and tok.endswith("*") and len(tok) > 2:
                out.append(f'<tspan font-style="italic">{escape(tok[1:-1])}</tspan>')
            elif tok.startswith("`") and tok.endswith("`"):
                out.append(f'<tspan font-family="{MONO}" font-size="{size*0.9:.2f}">{escape(tok[1:-1])}</tspan>')
            elif tok.startswith("~") and tok.endswith("~") and len(tok) > 2:
                out.append(f'<tspan font-family="{SERIF}" font-style="italic" font-weight="400" '
                           f'font-size="{size*1.04:.2f}">{escape(tok[1:-1])}</tspan>')
            elif tok.startswith("_{"):
                dy = size * 0.24
                out.append(f'<tspan dy="{dy:.2f}" font-size="{size*0.72:.2f}">{escape(tok[2:-1])}</tspan>'
                           f'<tspan dy="{-dy:.2f}" font-size="{size:.2f}">​</tspan>')
            elif tok.startswith("^{"):
                dy = -size * 0.36
                out.append(f'<tspan dy="{dy:.2f}" font-size="{size*0.72:.2f}">{escape(tok[2:-1])}</tspan>'
                           f'<tspan dy="{-dy:.2f}" font-size="{size:.2f}">​</tspan>')
            else:
                out.append(escape(tok))
        st = ' font-style="italic"' if italic else ""
        sp = f' letter-spacing="{spacing}"' if spacing else ""
        dec = ' text-decoration="line-through"' if strike else ""
        self.add(f'<text x="{x:.2f}" y="{y:.2f}" font-family="{family}" font-size="{size}" font-weight="{weight}" '
                 f'fill="{fill}" text-anchor="{anchor}"{st}{sp}{dec} xml:space="preserve">{"".join(out)}</text>')
        w = text_width(s, size, weight, family, italic, spacing)
        x0 = x if anchor == "start" else (x - w if anchor == "end" else x - w / 2)
        if track:
            self.boxes.append((x0, y - size * 0.74, x0 + w, y + size * 0.22, s))
        return w

    def caps(self, x, y, s, fill=NAVY, size=5.9, anchor="start", spacing="0.7", weight=600, opacity=None, bg=None):
        return self.text(x, y, s.upper(), size=size, fill=fill, weight=weight, anchor=anchor, spacing=spacing,
                         opacity=opacity, bg=bg)

    def plate(self, x, y, s, size=6.6, fill=INK, bg=WHITE, anchor="start", weight=400, pad=2.0, **kw):
        """Text on a small opaque plate, so a label never sits directly on a line."""
        w = text_width(s, size, weight, kw.get("family", SANS), kw.get("italic", False), kw.get("spacing"))
        x0 = x if anchor == "start" else (x - w if anchor == "end" else x - w / 2)
        self.rect(x0 - pad, y - size * 0.80, w + 2 * pad, size * 1.12, fill=bg, r=1.5)
        return self.text(x, y, s, size=size, fill=fill, anchor=anchor, weight=weight, **kw)

    def ring(self, cx, cy, n, color=NAVY, r=5.0, size=6.8, fill=WHITE):
        self.circle(cx, cy, r, fill=fill, stroke=color, sw=1.0)
        self.text(cx, cy + size * 0.345, str(n), size=size, fill=color, weight=700, anchor="middle")

    # ------------------------------------------------------------ icons (drawn on a 16-unit grid)
    def icon(self, name, x, y, s=10, color=NAVY, sw=1.1, accent=None):
        """Line icon with its top-left corner at (x, y) and edge length s."""
        k = s / 16.0
        acc = accent or color
        self.add(f'<g transform="translate({x:.2f},{y:.2f}) scale({k:.4f})" fill="none" stroke="{color}" '
                 f'stroke-width="{sw / k:.3f}" stroke-linecap="round" stroke-linejoin="round">')
        P = self.parts.append
        if name == "building":
            P('<path d="M1.8,6.2 L8,2 L14.2,6.2 Z"/><path d="M3.8,7.4 V12 M8,7.4 V12 M12.2,7.4 V12"/>'
              '<path d="M2.2,13.6 H13.8"/>')
        elif name == "phone":
            P('<rect x="4.2" y="1.4" width="7.6" height="13.2" rx="1.7"/>'
              f'<path d="M7,12.4 H9" stroke="{acc}"/>')
        elif name == "browser":
            P('<rect x="1.6" y="2.8" width="12.8" height="10.4" rx="1.6"/><path d="M1.6,6 H14.4"/>'
              f'<path d="M3.6,4.4 H3.7 M5.4,4.4 H5.5" stroke="{acc}"/>')
        elif name == "server":
            P('<rect x="2.4" y="2.6" width="11.2" height="4.4" rx="1.1"/>'
              '<rect x="2.4" y="9" width="11.2" height="4.4" rx="1.1"/>'
              f'<path d="M4.6,4.8 H4.7 M4.6,11.2 H4.7" stroke="{acc}"/><path d="M8.6,4.8 H11.4 M8.6,11.2 H11.4"/>')
        elif name == "shield":
            P('<path d="M8,1.8 L13.2,3.7 V8 C13.2,11 11,13.2 8,14.4 C5,13.2 2.8,11 2.8,8 V3.7 Z"/>'
              f'<path d="M5.7,8.1 L7.4,9.8 L10.5,6.4" stroke="{acc}"/>')
        elif name == "lock":
            P('<rect x="3.4" y="7" width="9.2" height="7" rx="1.3"/>'
              '<path d="M5.4,7 V5 A2.6,2.6 0 0 1 10.6,5 V7"/>'
              f'<path d="M8,9.8 V11.4" stroke="{acc}"/>')
        elif name == "key":
            P('<circle cx="5" cy="8" r="2.7"/><path d="M7.7,8 H14 M11.6,8 V10.4 M14,8 V9.8"/>')
        elif name == "chip":
            P('<rect x="4" y="4" width="8" height="8" rx="1.1"/>'
              f'<rect x="6.3" y="6.3" width="3.4" height="3.4" rx="0.5" stroke="{acc}"/>'
              '<path d="M6,4 V2 M8,4 V2 M10,4 V2 M6,12 V14 M8,12 V14 M10,12 V14 M4,6 H2 M4,8 H2 M4,10 H2 '
              'M12,6 H14 M12,8 H14 M12,10 H14"/>')
        elif name == "log":
            P('<rect x="3" y="1.8" width="10" height="12.4" rx="1.2"/>'
              '<path d="M5.2,5 H10.8 M5.2,8 H10.8 M5.2,11 H8.6"/>')
        elif name == "user":
            P('<circle cx="8" cy="5.2" r="2.7"/><path d="M2.8,14 C2.8,10.8 5,9.4 8,9.4 C11,9.4 13.2,10.8 13.2,14"/>')
        elif name == "laptop":
            P('<rect x="3" y="3" width="10" height="7.2" rx="1.1"/><path d="M1.4,12.6 H14.6"/>')
        elif name == "bluetooth":
            P('<path d="M5,5 L11,11 L8,13.6 V2.4 L11,5 L5,11"/>')
        elif name == "link":
            P('<path d="M6.8,9.2 A2.6,2.6 0 0 0 10.5,9.2 L12.6,7.1 A2.6,2.6 0 0 0 8.9,3.4 L8,4.3"/>'
              '<path d="M9.2,6.8 A2.6,2.6 0 0 0 5.5,6.8 L3.4,8.9 A2.6,2.6 0 0 0 7.1,12.6 L8,11.7"/>')
        elif name == "check":
            P('<path d="M3,8.4 L6.6,12 L13,4.6"/>')
        elif name == "cross":
            P('<path d="M4,4 L12,12 M12,4 L4,12"/>')
        elif name == "spark":
            P('<path d="M8,1.6 C8.5,5.6 10.4,7.5 14.4,8 C10.4,8.5 8.5,10.4 8,14.4 C7.5,10.4 5.6,8.5 1.6,8 '
              'C5.6,7.5 7.5,5.6 8,1.6 Z"/>')
        elif name == "eye":
            P('<path d="M1.6,8 C3.4,4.8 5.6,3.4 8,3.4 C10.4,3.4 12.6,4.8 14.4,8 C12.6,11.2 10.4,12.6 8,12.6 '
              'C5.6,12.6 3.4,11.2 1.6,8 Z"/><circle cx="8" cy="8" r="2.1"/>')
        elif name == "finger":
            P('<path d="M4.2,12.6 C3.4,10.6 3.2,8.8 3.6,7.2 C4.2,4.6 6,3.2 8.2,3.2 C10.6,3.2 12.6,5 12.6,7.6 '
              'C12.6,9.4 12.4,10.8 12,12"/><path d="M6,13.4 C5.4,11.4 5.4,9.4 5.8,7.8 C6.2,6.4 7.2,5.6 8.2,5.6 '
              'C9.6,5.6 10.4,6.6 10.4,8 C10.4,10 10.2,11.6 9.6,13.4"/><path d="M8.2,8 C8.2,10 8.1,11.6 7.6,13.6"/>')
        elif name == "clock":
            P('<circle cx="8" cy="8" r="5.8"/><path d="M8,4.8 V8 L10.2,9.6"/>')
        elif name == "search":
            P('<circle cx="7" cy="7" r="4.2"/><path d="M10.2,10.2 L13.8,13.8"/>')
        elif name == "doc":
            P('<path d="M4,1.8 H9.6 L12.6,4.8 V14.2 H4 Z"/><path d="M9.6,1.8 V4.8 H12.6"/>'
              '<path d="M6,8 H10.6 M6,10.6 H10.6"/>')
        elif name == "target":
            P('<circle cx="8" cy="8" r="5.8"/><circle cx="8" cy="8" r="2.6"/>')
        elif name == "warn":
            P('<path d="M8,2.2 L14.2,13.2 H1.8 Z"/><path d="M8,6.4 V9.6 M8,11.4 V11.5"/>')
        self.add("</g>")

    # ------------------------------------------------------------ output
    def overlaps(self, tol=0.6):
        hits = []
        b = self.boxes
        for i in range(len(b)):
            for j in range(i + 1, len(b)):
                ax0, ay0, ax1, ay1, sa = b[i]
                bx0, by0, bx1, by1, sb = b[j]
                if min(ax1, bx1) - max(ax0, bx0) > tol and min(ay1, by1) - max(ay0, by0) > tol:
                    hits.append((sa, sb))
        return hits

    def svg(self):
        defs = "<defs>" + "".join(self.defs) + "</defs>" if self.defs else ""
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}pt" height="{self.h}pt" '
                f'viewBox="0 0 {self.w} {self.h}">{defs}' + "".join(self.parts) + "</svg>")

    def save(self, stem, preview_zoom=4.0):
        here = Path(__file__).parent
        svg = here / f"{stem}.svg"
        svg.write_text(self.svg(), encoding="utf-8")
        subprocess.run(["rsvg-convert", "-f", "pdf", "-o", str(here / f"{stem}.pdf"), str(svg)], check=True)
        subprocess.run(["rsvg-convert", "-z", str(preview_zoom), "-b", "white", "-o",
                        str(here / f"{stem}.png"), str(svg)], check=True)
        out = [b for b in self.boxes if b[0] < -0.5 or b[2] > self.w + 0.5 or b[1] < -0.5 or b[3] > self.h + 0.5]
        hits = self.overlaps()
        print(f"{stem}: {len(self.boxes)} labels, {len(hits)} overlapping pairs, {len(out)} outside the canvas")
        for a, b in hits:
            print("   OVERLAP:", repr(a[:40]), "<->", repr(b[:40]))
        for b in out:
            print("   OUTSIDE:", repr(b[4][:50]), [round(v, 1) for v in b[:4]])
        return svg
