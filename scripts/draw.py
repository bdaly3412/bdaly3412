"""Type and SVG primitives. Standard library only.

Text is drawn from the outlines in glyphs.json, so a figure needs no font at view time and looks the
same in every browser and on every platform. The words also go into <title> and <desc>.
"""
import json
from pathlib import Path
from xml.sax.saxutils import escape

FACES = json.loads(Path(__file__).with_name("glyphs.json").read_text(encoding="utf-8"))
EM = 1000

# Grounds stay transparent so the figures sit on every GitHub theme, including dimmed and high contrast.
# Ink and accent are the site's own tokens, in sRGB.
THEMES = {
    "light": dict(ink="#0c100d", text="#343b36", mute="#5a625c", line="#cdcbc1", rule="#7e847e",
                  accent="#2d6810"),
    "dark": dict(ink="#e8ede9", text="#b3bdb6", mute="#8d9990", line="#29352d", rule="#5e6e63",
                 accent="#a6ff6b"),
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
