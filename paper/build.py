"""Build the eleven-page English report and its editable vector figures."""

import os, re, reportlab
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor as C
from reportlab.pdfbase import pdfmetrics as pm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from xml.sax.saxutils import escape
from figures import charts, ink, muted, rule, blue, sea, white, ice, paper

here = Path(__file__).resolve().parent
vera = Path(reportlab.__file__).parent / "fonts"
for name, file in [("UI", "Vera.ttf"), ("UIB", "VeraBd.ttf")]:
    pm.registerFont(TTFont(name, str(vera / file)))
times = Path(os.getenv("GA_FONTS", "/System/Library/Fonts/Supplemental"))
for name, file, backup in [
    ("Body", "Times New Roman", "Vera"),
    ("Strong", "Times New Roman Bold", "VeraBd"),
    ("It", "Times New Roman Italic", "VeraIt"),
]:
    f = times / (file + ".ttf")
    pm.registerFont(TTFont(name, str(f if f.exists() else vera / (backup + ".ttf"))))
pm.registerFontFamily("Body", normal="Body", bold="Strong", italic="It", boldItalic="Strong")
output = here / "Gamer-Agent.pdf"
cv = canvas.Canvas(str(output), pagesize=(612, 792), invariant=1)
cv.setTitle("Gamer Agent — When should an executor call the planner back?")
cv.setAuthor("Gamer Agent Project")
figs = charts()
for f in figs.values():
    f.svg()


def text(x, top, t, s=9, font="UI", c=ink, align="left"):
    cv.setFillColor(C(c))
    cv.setFont(font, s)
    {"left": cv.drawString, "right": cv.drawRightString, "center": cv.drawCentredString}[align](
        x, 792 - top, t
    )


def line(y, x=51, w=510):
    cv.setStrokeColor(C(rule))
    cv.setLineWidth(0.55)
    cv.line(x, 792 - y, x + w, 792 - y)


def rect(x, t, w, h, c):
    cv.setFillColor(C(c))
    cv.rect(x, 792 - t - h, w, h, fill=1, stroke=0)


def par(t, y, size, leading, kind="Body", color=ink, width=510, draw=True):
    st = ParagraphStyle(
        "body",
        fontName=kind,
        fontSize=size,
        leading=leading,
        textColor=C(color),
        splitLongWords=False,
    )
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", escape(t))
    t = re.sub(
        r"arXiv:(\d{4}\.\d{5})",
        r'<link color="#3154B4" href="https://arxiv.org/abs/\1">arXiv:\1</link>',
        t,
    )
    p = Paragraph(t, st)
    w, h = p.wrap(width, 1000)
    if draw:
        p.drawOn(cv, 51, 792 - y - h)
    return y + h


def render(content, i, scale=1, draw=False):
    y = 57
    for j, b in enumerate(content):
        if i == 0 and j < 4:
            if draw:
                if j == 0:
                    text(51, 102, "Gamer Agent", 42, "Strong")
                if j == 1:
                    text(51, 138, b[3:], 21.5, "Strong", blue)
                if j == 2:
                    text(51, 164, b[4:], 13.2, "It", muted)
                if j == 3:
                    text(51, 192, b, 9, "UIB", sea)
                    line(207)
            y = 216
        elif b.startswith("# "):
            if draw:
                text(51, y + 20, b[2:], 20, "Strong")
            y += 33
        elif b.startswith("## "):
            if draw:
                text(51, y + 13, b[3:], 13.5, "Strong", blue)
            y += 20
        elif b.startswith("!["):
            f = figs[b.split("/")[-1].split(".")[0]]
            if draw:
                f.draw(cv, 51, 792 - y - 4)
            y += f.h + 11
        elif b.startswith("*") and not b.startswith("**"):
            y = par(b[1:-1], y, 9.8 * scale, 12.2 * scale, "It", muted, draw=draw) + 13 * scale
        elif b.startswith("|"):
            rows = [
                [z.strip() for z in r.split("|")[1:-1]] for r in b.splitlines() if "---" not in r
            ]
            size = 8.4 * scale
            h = 17.2 * scale
            for ix, row in enumerate(rows):
                if draw:
                    rect(51, y, 510, h, ink if ix == 0 else white if ix % 2 else paper)
                    for k, v in enumerate(row):
                        x = 58 if k == 0 else 554 - (len(row) - 1 - k) * (373 / (len(row) - 1))
                        text(
                            x,
                            y + h * 0.69,
                            v,
                            size,
                            "UIB" if ix == 0 else "UI",
                            white if ix == 0 else ink,
                            "left" if k == 0 else "right",
                        )
                y += h
            if draw:
                line(y)
            y += 7
        elif b.startswith("> "):
            a = b.splitlines()
            if draw:
                rect(51, y, 510, len(a) * 14 + 12, ice)
                rect(51, y, 2, len(a) * 14 + 12, blue)
                for k, v in enumerate(a):
                    text(66, y + 15 + 14 * k, v[2:], 10, "UI", blue)
            y += len(a) * 14 + 22
        elif b.startswith("["):
            y = par(b, y, 9.6 * scale, 11.5 * scale, "Body", muted, draw=draw) + 4
        elif b.startswith("**Keywords"):
            y = par(b, y, 10.5, 13, "Body", sea, draw=draw) + 7
        else:
            y = par(b, y, 11.8 * scale, 15.4 * scale, draw=draw) + 9 * scale
    return y


pages = (here / "manuscript.md").read_text().strip().split("<!-- page -->")
for i, raw in enumerate(pages):
    blocks = raw.strip().split("\n\n")
    title = blocks[0][2:].splitlines()[0]
    cv.bookmarkPage("p" + str(i))
    cv.addOutlineEntry(title, "p" + str(i))
    rect(51, 25, 6, 10, sea)
    rect(59, 25, 6, 10, blue)
    text(73, 34, "GAMER AGENT", 8.2, "UIB", ink)
    text(561, 34, "TECHNICAL REPORT     /     PREPRINT", 7.7, "UIB", muted, "right")
    line(44)
    scale = 1.05
    while render(blocks, i, scale) > 741 and scale > 0.74:
        scale -= 0.01
    h = render(blocks, i, scale, True)
    if h > 742:
        raise ValueError((i, h))
    print("page", i + 1, "bottom", round(h), "scale", round(scale, 2))
    line(750)
    text(51, 766, "SEQUENTIAL DECISIONS     /     SHARED STATE", 7.3, "UIB", muted)
    text(561, 766, f"{i + 1:02}   /   {len(pages):02}", 8, "UIB", ink, "right")
    cv.showPage()
cv.save()
