"""A small vector drawing layer emits the same primitives to SVG and PDF."""

import json
import math
from pathlib import Path
from xml.sax.saxutils import escape
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics

HERE = Path(__file__).resolve().parent
DATA = json.loads((HERE.parent / "evaluation/summary.json").read_text())
FIELD = json.loads((HERE.parent / "evaluation/field.json").read_text())["complete"]


def row(name, delay=0):
    return next(r for r in DATA if r["policy"] == name and r["lag"] == delay)


ink = "#11293D"
muted = "#475F70"
rule = "#CFDBE2"
blue = "#3154B4"
sea = "#00786C"
amber = "#AE5317"
aqua = "#E4F4F0"
ice = "#ECF0FC"
sand = "#FBEEDC"
paper = "#F5F8FA"
white = "#FFFFFF"
W = 510


class Chart:
    def __init__(self, name, h):
        self.name = name
        self.h = h
        self.ops = []

    def rect(self, x, y, w, h, col, r=0):
        self.ops.append(("rect", x, y, w, h, col, r))

    def text(self, x, y, t, size=9, col=ink, align="start", bold=False):
        self.ops.append(("text", x, y, str(t), size, col, align, bold))

    def line(self, x, y, X, Y, col=rule, w=1):
        self.ops.append(("line", x, y, X, Y, col, w))

    def dot(self, x, y, r, col):
        self.rect(x - r, y - r, 2 * r, 2 * r, col, r)

    def arrow(self, x, y, X, Y, col=muted):
        self.line(x, y, X, Y, col, 1)
        a = math.atan2(Y - y, X - x)
        for b in (a + 0.5, a - 0.5):
            self.line(X, Y, X - 4 * math.cos(b), Y - 4 * math.sin(b), col, 1)

    def triangle(self, x, y, pts, color):
        self.ops.append(("triangle", x, y, pts, color))

    def vertical(self, x, y, text, col, size=10):
        self.ops.append(("vertical", x, y, text, size, col, "middle", False))

    def svg(self):
        out = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {self.h}" width="{W * 2}" height="{self.h * 2}" role="img" aria-label="{self.name}">',
            '<rect width="100%" height="100%" fill="white"/>',
        ]
        for op, x, y, *args in self.ops:
            if op in ("text", "vertical"):
                t, s, c, a, b = args
                rotate = f' transform="rotate(-90 {x} {y})"' if op == "vertical" else ""
                out.append(
                    f'<text{rotate} x="{x}" y="{y}" text-anchor="{a}" fill="{c}" font-size="{s}" font-family="DejaVu Sans,Arial,sans-serif" font-weight="{700 if b else 400}">{escape(t)}</text>'
                )
            elif op == "triangle":
                pts, col = args
                coords = " ".join(f"{u:.3f},{v:.3f}" for u, v in [(x, y), *pts])
                out.append(f'<polygon points="{coords}" fill="{col}"/>')
            elif op == "line":
                X, Y, c, w = args
                out.append(
                    f'<line x1="{x}" y1="{y}" x2="{X}" y2="{Y}" stroke="{c}" stroke-width="{w}"/>'
                )
            else:
                w, h, c, r = args
                out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}"/>')
        (HERE / "figures" / (self.name + ".svg")).write_text("\n".join(out + ["</svg>"]) + "\n")

    def draw(self, cv, left, top, labels=None):
        for op, x, y, *args in self.ops:
            if op in ("text", "vertical"):
                t, s, c, a, b = args
                font = "UIB" if b else "UI"
                if labels and t in labels:
                    font = "HanB" if b else "Han"
                    t = labels[t]
                cv.setFillColor(HexColor(c))
                cv.setFont(font, s)
                dx = {"start": 0, "middle": 0.5, "end": 1}[a] * pdfmetrics.stringWidth(t, font, s)
                cv.saveState()
                cv.translate(left + x, top - y)
                if op == "vertical":
                    cv.rotate(90)
                cv.drawString(-dx, 0, t)
                cv.restoreState()
            elif op == "triangle":
                pts, col = args
                path = cv.beginPath()
                path.moveTo(left + x, top - y)
                for u, v in pts:
                    path.lineTo(left + u, top - v)
                path.close()
                cv.setFillColor(HexColor(col))
                cv.drawPath(path, stroke=0, fill=1)
            elif op == "line":
                X, Y, c, w = args
                cv.setStrokeColor(HexColor(c))
                cv.setLineWidth(w)
                cv.line(left + x, top - y, left + X, top - Y)
            else:
                w, h, c, r = args
                cv.setFillColor(HexColor(c))
                cv.roundRect(left + x, top - y - h, w, h, r, stroke=0, fill=1)


def overview():
    f = Chart("overview", 170)
    f.text(1, 12, "A    LOCAL CORRECTION", 8.5, sea, bold=True)
    f.text(509, 12, "Mandate stays valid", 8.5, muted, "end")
    for i, (a, b) in enumerate(
        [
            ("Target", "5 due"),
            ("Request", "4 boxes"),
            ("Receipt", "2 loaded"),
            ("Adjust", "5 − 2 = 3"),
            ("Settle", "5 / 5"),
        ]
    ):
        x = 105 * i
        f.rect(x, 22, 90, 46, aqua if i > 1 else paper, 4)
        f.text(x + 45, 39, a, 8.5, muted, "middle")
        f.text(x + 45, 56, b, 10, sea if i > 1 else ink, "middle", True)
        if i < 4:
            f.arrow(x + 92, 45, x + 103, 45)
    f.line(0, 83, W, 83)
    f.text(1, 103, "B    PLAN REVISION", 8.5, blue, bold=True)
    f.text(509, 103, "Mandate changes twice", 8.5, muted, "end")
    for x, width, title, body, bg, c in [
        (0, 159, "01    Regular service", "Send to B", ice, blue),
        (175, 160, "07    Alarm raised", "Pause B, serve E", sand, amber),
        (351, 159, "10    Alarm cleared", "Resume B", ice, blue),
    ]:
        f.rect(x, 114, width, 49, bg, 4)
        f.text(x + 12, 132, title, 8.8, c, bold=True)
        f.text(x + 12, 151, body, 10, ink)
    f.arrow(161, 139, 173, 139)
    f.arrow(337, 139, 349, 139)
    return f


def architecture():
    from diagrams import control

    return control()


def partial():
    f = Chart("partial", 131)
    labels = ["Controller", "First request", "First load", "Second load", "Delivered"]
    for x, t in zip([6, 156, 250, 350, 455], labels):
        f.text(x, 12, t, 8, muted, "middle" if x > 6 else "start", True)
    f.line(0, 21, W, 21)
    for y, name, n, c in [(47, "Request only", 1, amber), (89, "Actual receipt", 3, sea)]:
        f.text(6, y + 3, name, 9, c, bold=True)
        for j, (x, k) in enumerate(zip([156, 250, 350, 455], [4, 2, n, 2 + n])):
            for a in range(5):
                fill = (c if j >= 2 else ink) if a < k else "#E3EAF0"
                f.rect(x - 29 + 12 * a, y - 6, 10, 12, fill, 1)
            if j < 3:
                f.arrow(x + 37, y, x + 47, y)
        f.text(507, y + 3, str(2 + n), 9, c, "end", True)
    f.line(0, 112, W, 112)
    f.text(
        6,
        126,
        "One square = one box.   Target = five.   The request-only controller cannot see the first load.",
        8,
        muted,
    )
    return f


def delivery():
    f = Chart("delivery", 145)
    for v in [0, 35, 70, 105, 140]:
        x = 111 + 345 * v / 140
        f.line(x, 20, x, 139)
        f.text(x, 12, str(v), 8, muted, "middle")
    for i, (label, name) in enumerate(
        [
            ("Request only", "request"),
            ("Width 4", "bin4"),
            ("Width 2", "bin2"),
            ("Actual receipt", "receipt"),
            ("Exact manifest", "manifest"),
        ]
    ):
        n = row(name)["won"]
        y = 30 + 24 * i
        w = 345 * n / 140
        f.text(1, y + 8, label, 8.8)
        f.rect(111, y, w, 10, [amber, blue, blue, sea, sea][i], 1)
        f.text(119 + w, y + 8, str(n), 9, ink, bold=True)
    return f


def windows():
    f = Chart("windows", 145)
    for i in range(24):
        x = 103 + i * 16.9
        if i in [0, 3, 6, 8, 11, 15, 19, 23]:
            f.text(x + 7, 13, i + 1, 8, muted, "middle")
    for j, (name, em, plans) in enumerate(
        [
            ("Required", [7, 8, 9], []),
            ("Every 8", list(range(9, 17)), [1, 9, 17]),
            ("Event", [7, 8, 9], [1, 7, 10]),
            ("Conditional", [7, 8, 9], [1]),
        ]
    ):
        y = 23 + 25 * j
        f.text(1, y + 11, name, 9, ink, bold=j == 0)
        for i in range(1, 25):
            x = 103 + (i - 1) * 16.9
            f.rect(x, y, 15.2, 15, amber if i in em else blue, 1.2)
            if i in plans:
                f.rect(x + 5, y - 4, 5, 3, ink, 0)
    for x, c, t in [
        (103, blue, "Regular"),
        (213, amber, "Emergency"),
        (350, ink, "Planner invocation"),
    ]:
        f.rect(x, 129, 8, 8 if c != ink else 4, c)
        f.text(x + 14, 136, t, 8.2)
    return f


def scheduling():
    f = Chart("scheduling", 162)

    def X(x):
        return 42 + (x - 1) * 18

    def Y(y):
        return 125 - 0.85 * y

    for y in (0, 30, 60, 90, 120):
        f.line(42, Y(y), 480, Y(y))
        f.text(31, Y(y) + 3, y, 8, muted, "end")
    for x in [1, 3, 6, 12, 24]:
        f.line(X(x), 23, X(x), 125, rule, 0.6)
        f.text(X(x), 139, x, 8, muted, "middle")
    f.text(2, 9, "Exact cases / 120", 8, muted)
    f.text(260, 156, "Planning invocations per case", 8.3, muted, "middle")
    for name, c in [
        ("fixed", amber),
        ("every8", blue),
        ("every4", blue),
        ("every2", blue),
        ("every1", blue),
        ("event", sea),
        ("forget", amber),
        ("conditional", sea),
    ]:
        r = row(name)
        f.dot(X(r["plans"] / 120), Y(r["won"]), 3.8, c)
    for x, y, t, c in [
        (39, 39, "Conditional", sea),
        (88, 20, "Event", sea),
        (387, 38, "Every slot", blue),
        (87, 70, "Event, erase", amber),
        (266, 103, "Every 2", blue),
        (38, 112, "Fixed", amber),
        (84, 116, "Every 8", blue),
        (150, 118, "Every 4", blue),
    ]:
        f.text(x, y, t, 8, c, bold=True)
    return f


def delay():
    f = Chart("delay", 155)
    for x, c, t in [(288, sea, "On time"), (391, amber, "One slot late")]:
        f.dot(x, 8, 3, c)
        f.text(x + 8, 11, t, 8.3)
    for i in [0, 200, 400, 600, 800]:
        x = 104 + i * 0.424
        f.line(x, 25, x, 133)
        f.text(x, 148, i, 8, muted, "middle")
    for i, (name, label) in enumerate(
        [
            ("event", "Event"),
            ("every1", "Every slot"),
            ("every2", "Every 2"),
            ("every8", "Every 8"),
            ("forget", "Event, erase"),
        ]
    ):
        y = 33 + i * 23
        f.text(0, y + 3, label, 8.7)
        a, b = [row(name, j)["errors"] for j in (0, 1)]
        x1, x2 = 104 + a * 0.424, 104 + b * 0.424
        f.line(x1, y, x2, y, "#8FA2AF", 1.5)
        f.dot(x1, y, 3.4, sea)
        f.dot(x2, y, 3.4, amber)
        f.text(x1 - 8, y + 3, a, 7.5, sea, "end")
        f.text(x2 + 8, y + 3, b, 7.5, amber)
    f.text(1, 11, "Incorrect packets", 8.6, ink, bold=True)
    return f


def field():
    f = Chart("field", 142)
    for x, t, c in [(0, "Without planner", sea), (175, "With planner", blue)]:
        f.rect(x, 4, 9, 9, c)
        f.text(x + 15, 12, t, 8.6, c, bold=True)
    for j, (k, t) in enumerate([("turns", "Complete turns"), ("accepted", "Accepted actions")]):
        a, b = [i[k] for i in FIELD]
        w = 389 * a / (a + b)
        y = 30 + j * 43
        f.text(0, y + 16, t, 8.7, ink, bold=True)
        f.rect(110, y, w, 25, sea)
        f.rect(110 + w, y, 389 - w, 25, blue)
        f.text(
            110 + w * 0.5, y + 16, f"{a:,}   {100 * a / (a + b):.1f}%", 8.2, white, "middle", True
        )
        f.text(
            110 + w + (389 - w) * 0.5,
            y + 16,
            f"{b:,}   {100 * b / (a + b):.1f}%",
            8.2,
            white,
            "middle",
            True,
        )
    f.line(0, 112, W, 112)
    f.text(0, 131, "49 reconsiderations", 9.4, blue, bold=True)
    f.text(125, 131, "occurred during 47 of the 265 turns with planner involvement.", 8.7)
    return f


def charts():
    return {
        fn.__name__: fn()
        for fn in (
            overview,
            architecture,
            partial,
            delivery,
            windows,
            scheduling,
            delay,
            field,
            calendar,
        )
    }


def calendar():
    data = json.loads((HERE.parent / "evaluation/frontier.json").read_text())
    f = Chart("calendar", 179)

    def X(t):
        return 40 + (t - 1) * 19.3

    def Y(n):
        return 139 - n * 0.93

    for y in [0, 30, 60, 90, 120]:
        f.line(40, Y(y), 484, Y(y), rule, 0.65)
        f.text(30, Y(y) + 3, y, 8, muted, "end")
    for t in (1, 3, 6, 9, 12, 15, 18, 21, 24):
        f.text(X(t), 154, t, 8, muted, "middle")
    for a, b in zip(data, data[1:]):
        f.line(X(a["calls"]), Y(a["exact"]), X(b["calls"]), Y(b["exact"]), blue, 1.6)
    for a in data:
        f.dot(X(a["calls"]), Y(a["exact"]), 2.2, blue)
    f.line(X(3), Y(2), X(3), Y(120), sea, 0.85)
    f.dot(X(3), Y(120), 3.9, sea)
    f.text(89, 24, "Event review   120 / 120", 8.5, sea, bold=True)
    f.text(89, 102, "Fixed   2 / 120", 8.5, blue, bold=True)
    f.text(322, 93, "Best fixed calendar", 8.6, blue, bold=True)
    f.text(2, 10, "Exact cases / 120", 8, muted)
    f.text(262, 172, "Calls including the opening plan", 8.3, muted, "middle")
    return f
