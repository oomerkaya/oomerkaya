"""Yazıları vektör şekle çevirir.

Bazı tabletlerin karanlık modu SVG yazılarını koyulaştırıyor; şekillere dokunmuyor.
Harf çizimleri (glyphs.json) Inter fontundandır (SIL Open Font License 1.1, rsms.me/inter)."""
import json
import pathlib
import re

GLYPHS = json.loads(pathlib.Path(__file__).with_name("glyphs.json").read_text(encoding="utf-8"))


def word(text, x, y, size, weight, anchor, extra=""):
    font = GLYPHS["700" if int(weight) >= 700 else "600"]
    letters = [font.get(c, font["?"]) for c in text]
    width = sum(a for a, _ in letters)
    pen = -width / 2 if anchor == "middle" else 0
    paths = []
    for advance, d in letters:
        if d:
            paths.append(f'<path transform="translate({pen:.0f} 0)" d="{d}"/>')
        pen += advance
    return f'<g transform="translate({x} {y}) scale({size / 1000:.5f})"{extra}>{"".join(paths)}</g>'


def outline(svg):
    def swap(m):
        attrs = dict(re.findall(r'([\w-]+)="([^"]*)"', m.group(1)))
        extra = "".join(f' {k}="{attrs[k]}"' for k in ("fill", "opacity") if k in attrs)
        return word(m.group(2), attrs.get("x", 0), attrs.get("y", 0), float(attrs.get("font-size", 16)),
                    attrs.get("font-weight", 600), attrs.get("text-anchor"), extra)

    return re.sub(r"<text([^>]*)>([^<]*)</text>", swap, svg)
