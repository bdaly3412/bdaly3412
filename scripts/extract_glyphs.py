"""Rebuild scripts/glyphs.json, the letter outlines every figure is drawn from.

Only needed to add a character or a face. Needs fontTools; nothing else in this repository does.

    python scripts/extract_glyphs.py InstrumentSans[wdth,wght].ttf IBMPlexMono-Regular.ttf IBMPlexMono-Medium.ttf
"""
import json
import sys
from pathlib import Path

from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

ASCII = "".join(map(chr, range(32, 127)))
EXTRA = "·–—−×→≥’£…"


class PathPen(BasePen):
    """Integer SVG path data, y pointing down."""

    def __init__(self, glyphs):
        super().__init__(glyphs)
        self.out = []

    def _add(self, op, *pts):
        self.out.append(op + " ".join(f"{round(x)} {round(-y)}" for x, y in pts))

    def _moveTo(self, p): self._add("M", p)
    def _lineTo(self, p): self._add("L", p)
    def _qCurveToOne(self, a, p): self._add("Q", a, p)
    def _curveToOne(self, a, b, p): self._add("C", a, b, p)
    def _closePath(self): self.out.append("Z")


def kerning(font, names):
    """Pair kerning for the characters we carry, as {"AB": units}."""
    if "GPOS" not in font:
        return {}
    gpos = font["GPOS"].table
    wanted = {i for f in gpos.FeatureList.FeatureRecord if f.FeatureTag == "kern" for i in f.Feature.LookupListIndex}
    pairs = {}
    for index in sorted(wanted):
        for sub in gpos.LookupList.Lookup[index].SubTable:
            sub = getattr(sub, "ExtSubTable", sub)
            if sub.LookupType != 2:
                continue
            for a, left in names.items():
                if left not in sub.Coverage.glyphs:
                    continue
                for b, right in names.items():
                    if a + b in pairs:
                        continue
                    if sub.Format == 1:
                        records = sub.PairSet[sub.Coverage.glyphs.index(left)].PairValueRecord
                        value = next((r.Value1 for r in records if r.SecondGlyph == right), None)
                    else:
                        c1 = sub.ClassDef1.classDefs.get(left, 0)
                        c2 = sub.ClassDef2.classDefs.get(right, 0)
                        value = sub.Class1Record[c1].Class2Record[c2].Value1
                    if value is not None and getattr(value, "XAdvance", 0):
                        pairs[a + b] = value.XAdvance
    return pairs


def face(font, chars):
    cmap, glyphs = font.getBestCmap(), font.getGlyphSet()
    names = {c: cmap[ord(c)] for c in chars if ord(c) in cmap}
    out = {}
    for char, name in names.items():
        pen = PathPen(glyphs)
        glyphs[name].draw(pen)
        out[char] = [round(glyphs[name].width), "".join(pen.out)]
    return {"glyphs": out, "kern": kerning(font, names)}


def main(sans, mono, medium):
    def instance(width, weight):
        return instantiateVariableFont(TTFont(sans), {"wdth": width, "wght": weight})

    faces = {
        "display": face(instance(80, 600), ASCII + EXTRA),
        "sans": face(instance(100, 450), ASCII + EXTRA),
        "mono": face(TTFont(mono), ASCII + EXTRA),
        "medium": face(TTFont(medium), ASCII + EXTRA),
    }
    target = Path(__file__).with_name("glyphs.json")
    target.write_text(json.dumps(faces, ensure_ascii=False, separators=(",", ":"), sort_keys=True) + "\n", encoding="utf-8")
    print(f"{target}: {target.stat().st_size:,} bytes")


if __name__ == "__main__":
    main(*sys.argv[1:4])
