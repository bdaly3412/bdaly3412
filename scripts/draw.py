"""Type and SVG primitives. Standard library only.

Text is drawn from the outlines in glyphs.json, so a figure needs no font at view time and looks the
same in every browser and on every platform. The words also go into <title> and <desc>.
"""
import json
import re
from functools import cache
from pathlib import Path
from xml.sax.saxutils import escape

FACES = json.loads(Path(__file__).with_name("glyphs.json").read_text(encoding="utf-8"))
EM = 1000

# Grounds stay transparent so the figures sit on every GitHub theme, including dimmed and high contrast.
# Ink and accent are the site's own tokens, in sRGB.
THEMES = {
    "light": dict(ink="#0c100d", text="#343b36", mute="#5a625c", line="#cdcbc1", rule="#7e847e",
                  accent="#2d6810", dim="#bebcb1", ground="#ffffff"),
    "dark": dict(ink="#e8ede9", text="#b3bdb6", mute="#8d9990", line="#29352d", rule="#5e6e63",
                 accent="#a6ff6b", dim="#3b4b41", ground="#0d1117"),
}


def num(value):
    """Shortest stable form of a coordinate, so equal figures are equal bytes."""
    text = f"{value:.2f}".rstrip("0").rstrip(".")
    return "0" if text == "-0" else text


def layout(text, face, tracking=0):
    """[(char, x)] in font units, and the total advance."""
    glyphs, kern = FACES[face]["glyphs"], FACES[face]["kern"]
    x, out = 0, []
    for i, char in enumerate(text):
        if char not in glyphs:
            raise ValueError(f"{char!r} is not in the {face} outlines; run scripts/extract_glyphs.py")
        out.append((char, x))
        x += glyphs[char][0] + tracking + kern.get(text[i:i + 2], 0)
    return out, x - (tracking if text else 0)


def width(text, size, face="mono", tracking=0):
    return layout(text, face, tracking)[1] * size / EM


class Figure:
    def __init__(self, w, h, theme, title, desc):
        self.w, self.h, self.title, self.desc = w, h, title, desc
        self.c = THEMES[theme]
        self.used, self.defs, self.body = {}, [], []

    def _use(self, face, char):
        path = FACES[face]["glyphs"][char][1]
        if not path:
            return None
        ref = f"{face[:2]}{ord(char):x}"  # "mo" and "me" are different faces
        self.used[ref] = path
        return ref

    def text(self, x, y, text, size=13, face="mono", fill="text", anchor="start", tracking=0):
        """Draw one line on baseline y and return its width."""
        run, advance = layout(text, face, tracking)
        scale = size / EM
        x -= {"start": 0, "middle": 0.5, "end": 1}[anchor] * advance * scale
        uses = "".join(f'<use href="#{ref}" x="{gx}"/>' if gx else f'<use href="#{ref}"/>'
                       for char, gx in run if (ref := self._use(face, char)))
        self.body.append(f'<g fill="{self.c.get(fill, fill)}" transform="translate({num(x)} {num(y)}) scale({scale:g})">{uses}</g>')
        return advance * scale

    def page(self, lines, size, leading, selected):
        """Set lines of mono text, then show some cells in reverse video, the way a terminal shows a selection.

        selected: {fill: [(row, first, last)]} in cells, last exclusive. The text is stored once as words and
        drawn twice: dim everywhere, then in the ground colour inside the selection.
        """
        cell, words, rows = size * 0.6, {}, []
        for r, line in enumerate(lines):
            for m in re.finditer(r"\S+", line):
                ref = words.setdefault(m[0], f"w{len(words)}")
                rows.append(f'<use href="#{ref}" x="{m.start() * 600}" y="{round((r + 0.78) * leading * EM / size)}"/>')
        for word, ref in words.items():
            self.defs.append(f'<g id="{ref}">' + "".join(
                f'<use href="#{self._use("medium", ch)}" x="{i * 600}"/>' for i, ch in enumerate(word)) + "</g>")
        self.defs.append(f'<g id="page" transform="scale({size / EM:g})">{"".join(rows)}</g>')
        shapes = {fill: "".join(f"M{num(a * cell)} {num(r * leading)}H{num(b * cell)}V{num((r + 1) * leading)}H{num(a * cell)}Z"
                                for r, a, b in runs) for fill, runs in selected.items()}
        self.defs.append(f'<clipPath id="sel"><path d="{"".join(shapes.values())}"/></clipPath>')
        self.body.append(f'<use href="#page" fill="{self.c["dim"]}"/>')
        for fill, path in shapes.items():
            self.body.append(f'<path fill="{self.c[fill]}" stroke="{self.c[fill]}" stroke-width=".3" d="{path}"/>')
        self.body.append(f'<g clip-path="url(#sel)" opacity=".75"><use href="#page" fill="{self.c["ground"]}"/></g>')

    def line(self, x1, y1, x2, y2, stroke="line", w=1, dash=None):
        extra = f' stroke-dasharray="{dash}"' if dash else ""
        self.body.append(f'<path d="M{num(x1)} {num(y1)}L{num(x2)} {num(y2)}" stroke="{self.c.get(stroke, stroke)}" stroke-width="{num(w)}"{extra}/>')

    def rect(self, x, y, w, h, fill=None, stroke=None, sw=1):
        inset = sw / 2 if stroke else 0
        paint = f'fill="{self.c.get(fill, fill)}"' if fill else 'fill="none"'
        if stroke:
            paint += f' stroke="{self.c.get(stroke, stroke)}" stroke-width="{num(sw)}"'
        self.body.append(f'<rect x="{num(x + inset)}" y="{num(y + inset)}" width="{num(w - 2 * inset)}" height="{num(h - 2 * inset)}" {paint}/>')

    def svg(self):
        defs = "".join(f'<path id="{ref}" d="{path}"/>' for ref, path in sorted(self.used.items()))
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {num(self.w)} {num(self.h)}" width="{num(self.w)}" height="{num(self.h)}" role="img" aria-labelledby="t d">'
                f'<title id="t">{escape(self.title)}</title><desc id="d">{escape(self.desc)}</desc>'
                f"<defs>{defs}{''.join(self.defs)}</defs>\n" + "\n".join(self.body) + "\n</svg>\n")


# Rasterising: used to set large letters out of small ones.

@cache
def segments(face, char, steps=6):
    """Outline of a glyph as straight segments."""
    out, start, here = [], None, None
    for op, args in re.findall(r"([MLQCZ])([^MLQCZ]*)", FACES[face]["glyphs"][char][1]):
        v = [float(n) for n in args.split()]
        if op == "M":
            start = here = (v[0], v[1])
        elif op == "Z":
            out.append((here, start))
        else:
            pts = [here] + list(zip(v[::2], v[1::2]))
            n = 1 if op == "L" else steps
            for i in range(1, n + 1):
                layer = pts
                while len(layer) > 1:
                    layer = [((1 - i / n) * a[0] + i / n * b[0], (1 - i / n) * a[1] + i / n * b[1]) for a, b in zip(layer, layer[1:])]
                out.append((here, layer[0]))
                here = layer[0]
    return out


def sample(shape, xs, ys):
    """Which points of a grid are inside a shape (nonzero winding). shape: segments; returns rows of 0/1."""
    rows = []
    for y in ys:
        hits = []
        for (x1, y1), (x2, y2) in shape:
            if (y1 <= y) != (y2 <= y):
                hits.append((x1 + (y - y1) * (x2 - x1) / (y2 - y1), 1 if y2 > y1 else -1))
        hits.sort()
        row, wind, k = [], 0, 0
        for x in xs:
            while k < len(hits) and hits[k][0] <= x:
                wind += hits[k][1]
                k += 1
            row.append(1 if wind else 0)
        rows.append(row)
    return rows
