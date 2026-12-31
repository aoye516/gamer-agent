"""Build both editions of the main paper, the timing supplement and all figures.

Typst sets the main paper from manuscript.typ and manuscript.zh-CN.typ. The timing
supplement keeps its own small typesetter, defined in the rest of this file.
"""

import os
import re
from pathlib import Path
from xml.sax.saxutils import escape

import reportlab
import typst
from reportlab.lib.enums import TA_JUSTIFY
from reportlab.lib.colors import HexColor as C
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics as pm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph
from adaptation import draw
from speed import plots

here = Path(__file__).resolve().parent
vera = Path(reportlab.__file__).parent / "fonts"
for name, file in [("UI", "Vera.ttf"), ("UIB", "VeraBd.ttf")]:
    pm.registerFont(TTFont(name, str(vera / file)))
folders = [Path(d) for d in (os.getenv("GA_FONTS"), "/System/Library/Fonts/Supplemental") if d]
times = next((d for d in folders if (d / "Times New Roman.ttf").exists()), folders[-1])
for name, file, backup in [
    ("Body", "Times New Roman", "Vera"),
    ("Strong", "Times New Roman Bold", "VeraBd"),
    ("It", "Times New Roman Italic", "VeraIt"),
]:
    f = times / (file + ".ttf")
    pm.registerFont(TTFont(name, str(f if f.exists() else vera / (backup + ".ttf"))))
pm.registerFontFamily("Body", normal="Body", bold="Strong", italic="It", boldItalic="Strong")

W, H = 595, 842
L, R = 77, 518
width = R - L
figs = plots()


def text(x, top, t, size=11, font="Body", align="left"):
    size = min(size, width / pm.stringWidth(t, font, 1))
    cv.setFillColor(C("#000000"))
    cv.setFont(font, size)
    length = pm.stringWidth(t, font, size)
    start = x - {"left": 0, "right": 1, "center": 0.5}[align] * length
    if start < L - 1 or start + length > R + 1:
        raise ValueError((t, length, start))
    cv.drawString(start, H - top, t)


def line(y, weight=0.7):
    cv.setStrokeColor(C("#000000"))
    cv.setLineWidth(weight)
    cv.line(L, H - y, R, H - y)


def paragraph(t, y, size, leading, draw, indent=0, justify=True):
    t = re.sub(
        r"arXiv:(\d{4}\.\d{5})", r'<link href="https://arxiv.org/abs/\1">arXiv:\1</link>', escape(t)
    )
    st = ParagraphStyle(
        "body",
        fontName="Body",
        fontSize=size,
        leading=leading,
        alignment=TA_JUSTIFY if justify else 0,
        splitLongWords=False,
    )
    p = Paragraph(t, st)
    _, h = p.wrap(width - 2 * indent, 900)
    if draw:
        p.drawOn(cv, L + indent, H - y - h)
    return y + h


def render(blocks, page, scale=1, draw=False):
    y = 68 if page else 82
    for index, b in enumerate(blocks):
        if page == 0 and index < 4:
            if draw:
                if index == 0:
                    line(74, 1.7)
                    text(W / 2, 105, b[2:], 21, "Strong", "center")
                if index == 1:
                    text(W / 2, 128, b[3:], 16.9, "Strong", "center")
                    line(144, 1.0)
                if index == 2:
                    text(W / 2, 174, b, 11.5, "Strong", "center")
                if index == 3:
                    text(W / 2, 218, b[4:], 12, "Strong", "center")
            y = 231
        elif b.startswith("# "):
            if index:
                y += 6
            if draw:
                text(L, y + 13, b[2:], 13.4, "Strong")
            y += 22
        elif b.startswith("## "):
            if draw:
                text(L, y + 12, b[3:], 12.1, "Strong")
            y += 19
        elif b.startswith("!["):
            f = figs[b.split("/")[-1].split(".")[0]]
            factor = width / 510
            y += 16 if not page else 6
            if draw:
                cv.saveState()
                cv.translate(L, H - y)
                cv.scale(factor, factor)
                f.draw(cv, 0, 0)
                cv.restoreState()
            y += f.h * factor + 10
        elif b.startswith("*"):
            y = paragraph(b[1:-1], y, 10.7 * scale, 13.3 * scale, draw) + 10
        elif b.startswith("|"):
            table = [
                [v.strip() for v in row.split("|")[1:-1]]
                for row in b.splitlines()
                if "---" not in row
            ]
            h = 16.5 * scale
            if draw:
                line(y, 1.1)
            for ri, values in enumerate(table):
                size = 10.6 * scale if (times / "Times New Roman.ttf").exists() else 8.45
                font = "Body" if ri else "Strong"
                xlist = {
                    3: [L + 4, 375, 514],
                    4: [L + 4, 288, 405, 514],
                    5: [L + 4, 279, 353, 417, 514],
                }[len(values)]
                prev = L
                for ci, (x, t) in enumerate(zip(xlist, values)):
                    length = pm.stringWidth(t, font, size)
                    start = x if ci == 0 else x - length
                    if start < prev + 2:
                        raise ValueError(("Column overlap", t))
                    prev = start + length
                    if draw:
                        text(x, y + 0.71 * h, t, size, font, "left" if ci == 0 else "right")
                y += h
                if ri == 0 and draw:
                    line(y, 0.5)
            if draw:
                line(y, 1.05)
            y += 8
        elif b.startswith("["):
            y = paragraph(b, y, 10 * scale, 12 * scale, draw, justify=False) + 4
        else:
            y = (
                paragraph(
                    b,
                    y,
                    (11.7 if not page else 11.6) * scale,
                    (15.8 if not page else 14.7) * scale,
                    draw,
                    indent=11 if page == 0 else 0,
                )
                + 9
            )
    return y


def build(source, destination):
    global cv
    body = (here / source).read_text().strip()
    title, subtitle = body.split("\n\n")[:2]
    cv = canvas.Canvas(str(here / destination), pagesize=(W, H), invariant=1)
    cv.setTitle(title[2:] + " — " + subtitle[3:])
    cv.setAuthor("Gamer Agent Project")
    print(destination)
    for i, raw in enumerate(body.split("<!-- page -->")):
        blocks = raw.strip().split("\n\n")
        cv.bookmarkPage("p" + str(i))
        cv.addOutlineEntry(blocks[0][2:], "p" + str(i))
        scale = 1.0 if (times / "Times New Roman.ttf").exists() else 0.86
        while render(blocks, i, scale) > 759 and scale > 0.82:
            scale -= 0.01
        h = render(blocks, i, scale, True)
        if h > 760:
            raise ValueError((i, h))
        print("page", i + 1, "bottom", round(h), "scale", round(scale, 2))
        if i > 0:
            text(W / 2, 793, str(i + 1), 11, "Body", "center")
        cv.showPage()
    cv.save()


def main_paper(source, destination):
    fonts = [os.environ["GA_FONTS"]] if os.getenv("GA_FONTS") else []
    typst.compile(
        str(here / source), output=str(here / destination), root=str(here.parent), font_paths=fonts
    )
    print(destination)


if __name__ == "__main__":
    draw()
    main_paper("manuscript.typ", "Gamer-Agent.pdf")
    main_paper("manuscript.zh-CN.typ", "Gamer-Agent.zh-CN.pdf")
    for figure in figs.values():
        figure.svg()
    build("timing-report.md", "Timing-Report.pdf")
