"""Figures for the main paper, drawn as SVG in English and Chinese.

Every number comes from the released data files. One unit is one point at the
printed width, so a font size here is the size on the page.

House style. Hairlines, square corners and the text face of the paper. Two hues
carry meaning everywhere: rust for System 2 and blue for System 1 or the revised
tool. Everything else is ink or gray, and bold is kept for panel letters.
"""

import json
from math import atan2, cos, hypot, log, log2, sin
from statistics import mean, median
from xml.sax.saxutils import escape

from check_evidence import areas, break_even, by_history, delegation, grid_mean, top
from figures import HERE, row

W = 456
INK, SUB, EDGE, AXIS, HAIR = "#1E252E", "#66707B", "#56606C", "#A9B1BA", "#E3E7EB"
TWO, ONE = "#A34A28", "#27507F"  # System 2 and System 1
TWO_WASH, ONE_WASH = "#F8EFEA", "#EDF2F8"  # their boxes
TWO_MID, ONE_MID = "#E6C9BB", "#9DB5CF"  # large areas and secondary series
GRAY, FOG = "#9AA3AD", "#F4F5F7"
LATIN = "'TeX Gyre Pagella', Palatino, 'Palatino Linotype', 'Book Antiqua', Georgia, serif"
HAN = "'Noto Serif CJK SC', 'Noto Serif SC', 'Source Han Serif SC', 'Songti SC', SimSun, serif"
lang = "en"


def T(en, zh):
    return en if lang == "en" else zh


class Plate:
    def __init__(self, name, h, title):
        self.name, self.h, self.title, self.out = name, h, title, []

    def rect(self, x, y, w, h, fill="none", stroke=None, sw=0.55, dash=None):
        self.out.append(
            f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" fill="{fill}"'
            + (f' stroke="{stroke}" stroke-width="{sw}"' if stroke else "")
            + (f' stroke-dasharray="{dash}"' if dash else "")
            + "/>"
        )

    def path(self, points, col=EDGE, sw=0.55, dash=None, arrow=False):
        """A polyline whose last point can carry a slender arrow head."""
        pts = [tuple(map(float, p)) for p in points]
        tip = pts[-1]
        if arrow:
            a = atan2(tip[1] - pts[-2][1], tip[0] - pts[-2][0])
            pts[-1] = tip[0] - 3.4 * cos(a), tip[1] - 3.4 * sin(a)
        d = "M" + "L".join(f"{x:.2f} {y:.2f}" for x, y in pts)
        self.out.append(
            f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{sw}" stroke-linejoin="miter"'
            + (f' stroke-dasharray="{dash}"' if dash else "")
            + "/>"
        )
        if arrow:
            u, v = (cos(a), sin(a)), (-sin(a), cos(a))
            wings = [(tip[0] - 4.6 * u[0] + k * v[0], tip[1] - 4.6 * u[1] + k * v[1]) for k in (1.45, -1.45)]
            notch = tip[0] - 3.5 * u[0], tip[1] - 3.5 * u[1]
            xy = " ".join(f"{x:.2f},{y:.2f}" for x, y in [tip, wings[0], notch, wings[1]])
            self.out.append(f'<polygon points="{xy}" fill="{col}"/>')

    def line(self, x, y, X, Y, col=AXIS, sw=0.5, dash=None):
        self.path([(x, y), (X, Y)], col, sw, dash)

    def flow(self, *points, col=EDGE, sw=0.6):
        self.path(points, col, sw, arrow=True)

    def dot(self, x, y, r=2.2, fill=ONE, stroke="none", sw=0.6):
        self.out.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')

    def text(self, x, y, s, size=8.4, col=INK, at="start", bold=False, slant=False, turn=None):
        self.out.append(
            f'<text x="{x:.2f}" y="{y:.2f}" font-size="{size}" fill="{col}"'
            + (f' text-anchor="{at}"' if at != "start" else "")
            + (' font-weight="700"' if bold else "")
            + (' font-style="italic"' if slant and lang == "en" else "")
            + (f' transform="rotate({turn} {x:.2f} {y:.2f})"' if turn else "")
            + f">{escape(str(s))}</text>"
        )

    def mid(self, x, y, s, size=8.4, col=INK, bold=False, slant=False):
        self.text(x, y, s, size, col, "middle", bold, slant)

    def note(self, x, y, s, at="start", col=SUB, size=7.8):
        """A secondary label, set in italics in English."""
        self.text(x, y, s, size, col, at, slant=True)

    def head(self, x, tag, s, y=8.4):
        self.text(x, y, tag, 9, INK, bold=True)
        self.text(x + 17, y, s, 9, INK)

    def box(self, x, y, w, h, title, sub=None, fill="#FFFFFF", edge=EDGE, col=INK, size=9, small=7.9):
        self.rect(x, y, w, h, fill, edge)
        c, m = x + w / 2, y + h / 2
        self.mid(c, m - 1.8 if sub else m + size * 0.34, title, size, col)
        if sub:
            self.mid(c, m + 8.8, sub, small, SUB)

    def frame(self, x, y, w, h):
        self.rect(x, y, w, h, "none", AXIS, 0.5, "2 1.8")

    def zoom(self, *pairs):
        """Dashed rays from a small part to the frame that enlarges it."""
        for a, b in pairs:
            self.path([a, b], AXIS, 0.5, "2 1.8")

    def side(self, x, y, s, col, size=8):
        """A label along a vertical line. Chinese is set upright, one character per row."""
        if lang == "en":
            self.text(x + 2.6, y, s, size, col, "middle", slant=True, turn=-90)
            return
        for i, c in enumerate(s):
            self.mid(x, y + (i - len(s) / 2) * (size + 0.9) + size * 0.88, c, size, col)

    def axis(self, x, X, y, ticks, place, form=str, size=7.4):
        """A horizontal axis with short outward ticks."""
        self.line(x, y, X, y, EDGE, 0.5)
        for v in ticks:
            self.line(place(v), y, place(v), y + 2.6, EDGE, 0.5)
            self.mid(place(v), y + 11, form(v), size, SUB)

    def scale(self, x, X, ticks, place, form=str, size=7.4):
        """Horizontal grid lines with their values on the left."""
        for v in ticks:
            self.line(x, place(v), X, place(v), EDGE if not v else HAIR, 0.5)
            self.text(x - 4, place(v) + 2.6, form(v), size, SUB, "end")

    def key(self, x, y, fill, s, w=8, h=5):
        self.rect(x, y - h - 0.4, w, h, fill)
        self.text(x + w + 4, y, s, 7.8, SUB)

    def save(self):
        suffix = "" if lang == "en" else ".zh-CN"
        svg = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-1 0 {W + 2} {self.h}" width="{2 * W + 4}"'
            f' height="{2 * self.h}" role="img" font-family="{LATIN if lang == "en" else HAN}">',
            f"<title>{escape(self.title)}</title>",
            f'<rect x="-1" width="{W + 2}" height="{self.h}" fill="#FFFFFF"/>',
            *self.out,
            "</svg>",
        ]
        (HERE / "figures" / f"{self.name}{suffix}.svg").write_text("\n".join(svg) + "\n")


def idea():
    """Where thinking time goes, and what each system is asked. Lengths are schematic."""
    f = Plate("idea", 206, T("Two ways to spend a model's thinking", "思考花在哪里"))
    f.head(0, "(a)", T("Where the thinking goes", "思考花在哪里"))
    x0, y1, y2, h = 78, 27, 57, 11

    def think(x, y, w):
        f.rect(x, y, w, h, TWO_MID)

    def tool(x, y):
        f.rect(x, y + 3, 4.6, h - 6, GRAY)

    f.text(0, y1 + 8.6, T("One large model", "一个大模型包办"), 8.4)
    f.text(0, y2 + 8.6, "Gamer Agent", 8.4)
    for y in (y1, y2):
        f.line(x0, y + h, W, y + h, AXIS, 0.5)
    for i in range(5):
        x = x0 + 75.6 * i
        think(x, y1, 66)
        tool(x + 68, y1)
        f.mid(x + 33, y1 + 8, T("think it all over", "从头想一遍"), 7.6, INK, slant=True)
    think(x0, y2, 66)
    f.mid(x0 + 33, y2 + 8, T("set the goal", "定目标和范围"), 7.6, INK, slant=True)
    x = x0 + 68.5
    starts = []
    for i in range(12):
        if i == 7:
            back = x
            think(x, y2, 50)
            f.mid(x + 25, y2 + 8, T("review", "重审"), 7.6, INK, slant=True)
            x += 52.5
        starts.append(x)
        f.rect(x, y2, 5.2, h, ONE)
        tool(x + 7.2, y2)
        x += 13.8
    f.flow((back, y2 - 8.5), (back, y2 - 0.6), col=TWO)
    f.note(back + 3.5, y2 - 3.6, T("the situation changed", "情况变了"), col=TWO)
    f.path([(x, y2 + 3), (x, y2 + 8)], SUB, 0.5)
    f.path([(W, y2 + 3), (W, y2 + 8)], SUB, 0.5)
    f.flow((x + 14, y2 + 5.5), (x + 0.8, y2 + 5.5), col=SUB, sw=0.5)
    f.flow((x + 14, y2 + 5.5), (W - 0.8, y2 + 5.5), col=SUB, sw=0.5)
    f.note((x + W) / 2, y2 + 0.5, T("saved", "省下的"), "middle")
    f.flow((x0, 80), (W, 80), col=AXIS, sw=0.5)
    f.note(W, 89, T("time", "时间"), "end")

    top_y, low = 104, 203
    f.head(10, "(b)", T("Asked of System 2, rarely", "问系统二的，很少问"), 118)
    f.frame(0, top_y, 158, low - top_y)
    f.zoom(((x0, y2 + h), (0, top_y)), ((x0 + 66, y2 + h), (158, top_y)))
    for i, (name, what) in enumerate([
        (T("Goal", "目标"), T("what counts as done", "做到什么算成")),
        (T("Limits", "范围"), T("what System 1 may decide", "系统一能自己定什么")),
        (T("Review", "重审"), T("when to ask again", "什么情况要回来问")),
    ]):
        y = top_y + 38 + 23 * i
        f.text(10, y, name, 8.8, TWO)
        f.text(46, y, what, 8.4)
        if i:
            f.line(10, y - 14.5, 148, y - 14.5, HAIR, 0.5)

    left = 178
    f.head(left + 10, "(c)", T("Asked of System 1, all the time", "问系统一的，一直在问"), 118)
    f.frame(left, top_y, W - left, low - top_y)
    f.zoom(((starts[4], y2 + h), (left, top_y)), ((starts[4] + 5.2, y2 + h), (W, top_y)))
    for i, (name, what) in enumerate([
        (T("Facts", "事实"), T("already worked out", "已经算好")),
        (T("Options", "选项"), T("already listed", "已经列出")),
    ]):
        y = top_y + 38 + 20 * i
        f.text(left + 10, y, name, 8.8)
        f.note(left + T(46, 38), y, what)
    c = top_y + 45
    u = left + T(114, 84)
    f.path([(u - 4, c - 15), (u, c - 15), (u, c + 15), (u - 4, c + 15)], AXIS, 0.5)
    f.flow((u, c), (left + 126, c))
    f.box(left + 126, c - 14, 58, 28, T("System 1", "系统一"), T("one choice", "选一个"), ONE_WASH, ONE)
    f.flow((left + 184, c), (left + 206, c))
    f.box(left + 206, c - 14, 62, 28, T("Tool", "工具"), T("check and act", "核对并执行"))
    f.flow((left + 237, c + 14), (left + 237, c + 30), (left + 155, c + 30), (left + 155, c + 14))
    f.mid(left + 196, c + 40, T("what went wrong, or what was done", "错在哪里，或者办成了什么"), 7.8, SUB, slant=True)
    return f


def breakdown():
    """One archived chain of decisions, from a goal to two receipts."""
    f = Plate("breakdown", 262, T("One goal becomes four small decisions", "一个目标拆成四道小决定"))
    a, b, c = 20, 138, 346
    f.line(0, 1, W, 1, INK, 0.9)
    f.text(0, 14.5, T("System 2", "系统二"), 9, TWO)
    f.text(T(44, 36), 14.5, T("Ande is under attack. Hold it. No conscription, no sorties.", "安德受攻，要守住。不征兵，不出城迎击。"), 9)
    f.line(0, 22, W, 22, INK, 0.5)
    for x, t in [(a, T("Small decision", "小决定")), (b, T("Facts and options from the tool", "工具摆出的事实和选项")), (c, T("System 1 answers", "系统一的回答"))]:
        f.note(x, 34, t)
    steps = [
        (T("Is anything short?", "缺不缺？缺多少？"), T("Will the city hold?", "这座城守得住吗"), [
            (T("Garrison", "守军"), "31,468", None),
            (T("Attackers", "来敌"), T("34,759, first in 9 days", "34,759，最快 9 天到"), None),
        ], T("12,750 short", "缺 12,750"), T("needed within 11 days", "要在 11 天内到")),
        (T("Where from?", "从哪里补？"), T("and how much from each", "各出多少"), [
            (T("Pingyuan", "平原"), T("10,295 to spare, 9 days", "可调 10,295，9 天到"), True),
            (T("Linzi", "临淄"), T("3,000 to spare, 6 days", "可调 3,000，6 天到"), True),
            (T("Leling", "乐陵"), T("12,000 to spare, 13 days, late", "可调 12,000，13 天到，赶不上"), False),
        ], T("Pingyuan 10,295", "平原 10,295"), T("and Linzi 2,455", "临淄 2,455")),
        (T("Who takes it?", "派谁去？"), T("the Pingyuan column", "平原这一队"), [
            (T("Huang Gai", "黄盖"), T("can lead 15,000", "最多带 15,000"), True),
            (T("Cao Zhen", "曹真"), T("can lead 20,000", "最多带 20,000"), False),
        ], T("Huang Gai", "黄盖"), T("Jev agrees, confidence 0.98", "Jev 答案相同，把握 0.98")),
        (T("Who takes it?", "派谁去？"), T("the Linzi column", "临淄这一队"), [
            (T("Wen Qiu", "文秋"), T("can lead 10,000", "最多带 10,000"), True),
            (T("Qiao Wei", "桥薇"), T("can lead 15,000", "最多带 15,000"), False),
        ], T("Wen Qiu", "文秋"), T("Jev differs, confidence 0.12", "Jev 选了桥薇，把握 0.12")),
    ]
    y, marks = 41, []
    for i, (q, about, options, answer, detail) in enumerate(steps):
        h = 14 * len(options) + 14
        f.line(a if i else 0, y, W, y, HAIR if i else AXIS, 0.5)
        m = y + h / 2
        marks.append(m)
        f.text(a, m - 1.6, q, 9)
        f.text(a, m + 9, about, 7.9, SUB)
        for j, (name, fact, chosen) in enumerate(options):
            v = m + 14 * (j - (len(options) - 1) / 2) + 2.9
            tint = SUB if chosen is False else INK
            if chosen is not None:
                f.dot(b + 3, v - 2.8, 2, ONE if chosen else "#FFFFFF", ONE if chosen else GRAY, 0.6)
            f.text(b + 12, v, name, 8.6, tint)
            f.text(b + T(60, 48), v, fact, 8.6, tint)
        f.text(c, m - 1.6, answer, 9, ONE)
        f.text(c, m + 9, detail, 7.9, SUB)
        y += h
    for i, m in enumerate(marks):
        if i:
            f.flow((5, marks[i - 1] + 6.4), (5, m - 6.4), col=ONE)
        f.dot(5, m, 5, "#FFFFFF", ONE, 0.6)
        f.mid(5, m + 2.7, i + 1, 7.8, ONE)
    f.line(0, y, W, y, INK, 0.5)
    f.text(0, y + 13.5, T("Receipt", "回执"), 9, SUB)
    f.text(T(44, 36), y + 13.5, T("Both columns left. Pingyuan keeps 27,000, exactly its floor.", "两队都已出发。平原还剩 27,000 人，正好守住底线。"), 9)
    f.line(0, y + 21, W, y + 21, INK, 0.9)
    f.h = y + 23
    return f


def same_goal():
    """What is left to work out when the tool says where a roster fails?"""
    f = Plate("same-goal", 172, T("One roster, two replies", "同一张排班表，两种回复"))
    f.head(0, "(a)", T("Goal and test", "目标和验收"))
    f.text(0, 27, T("Fill four shifts.", "排满四个班次，"), 8.4)
    f.text(0, 38, T("Nobody works twice.", "每人只值一班。"), 8.4)
    f.line(0, 47, 92, 47, INK, 0.5)
    for i, pair in enumerate(["AB", "AC", "BA", "DC"]):
        y = 60 + 17 * i
        f.text(0, y, T(f"Shift {i + 1}", f"第 {i + 1} 班"), 8.4)
        for j, name in enumerate(pair):
            f.mid(60 + 22 * j, y, name, 8.8)
        f.line(0, y + 5.5, 92, y + 5.5, INK if i == 3 else HAIR, 0.5)
    f.note(0, 132, T("Tried left to right", "先试左边的人"))

    x, w = 116, W - 116
    ask = [T("Which shift is wrong?", "哪一班排错了？"), T("What else fails with it?", "还有哪些也不行？"), T("Whom to try next?", "接下来换谁？")]
    known = [T("Shift 2", "第 2 班"), T("All that start AA", "所有以 AA 开头的"), None]
    for top_y, tag, title, tries, answers in [
        (0, "(b)", T("The tool says “rejected”", "工具只说“不通过”"), ["AABD", "AABC", "AAAD", "AAAC", "ACBD"], [None] * 3),
        (90, "(c)", T("The tool says where it fails", "工具说清错在哪里"), ["AABD", "ACBD"], known),
    ]:
        f.head(x, tag, title, top_y + 8.4)
        f.text(W, top_y + 8.4, T(f"{len(tries)} submissions", f"提交 {len(tries)} 次"), 9, INK, "end")
        y, step = top_y + 29, 60 if len(tries) > 2 else 180
        for i, t in enumerate(tries):
            u = x + step * i
            good = t == "ACBD"
            for j, ch in enumerate(t):
                f.mid(u + 4 + 8.6 * j, y, ch, 9.4, ONE if good else INK if j < 2 else GRAY)
            if not good:
                f.line(u - 0.4, y + 3.4, u + 17, y + 3.4, INK, 0.7)
            if i and len(tries) > 2:
                f.flow((u - 21, y - 3), (u - 5, y - 3), col=GRAY)
        if len(tries) == 2:
            f.flow((x + 40, y - 3), (x + 56, y - 3), col=GRAY)
            f.mid(x + 107, y, T("“shift 2 repeats A”", "“第 2 班重复了 A”"), 8.8, INK, slant=True)
            f.flow((x + 158, y - 3), (x + 174, y - 3), col=GRAY)
        for i, (q, reply) in enumerate(zip(ask, answers)):
            u, wide = x + 116 * i, 108
            f.line(u, top_y + 44, u + wide, top_y + 44, GRAY if reply else ONE, 0.6)
            f.text(u, top_y + 57, q, 8.6, SUB if reply else INK)
            if reply:
                f.text(u, top_y + 69, reply, 8.6, INK)
            else:
                f.note(u, top_y + 69, T("left for the model", "留给模型"), col=ONE)
    return f


def two_roles():
    """The control loop, two enlargements of it, and the work between runs."""
    f = Plate("two-roles", 366, T("Control within a run, improvement between runs", "单次运行与跨次改进"))
    left, wide, c = 40, 122, 101
    f.head(0, "(a)", T("Within a run", "单次运行"))
    f.box(left, 19, wide, 20, T("Initial observation", "开局局面"))
    steps = [
        (57, (TWO_WASH, TWO), T("System 2", "系统二"), T("sets or revises the plan", "制定或修改计划"), T("opening", "开局")),
        (108, ("#FFFFFF", EDGE), T("Shared record", "共享记录"), T("plan at version v", "计划第 v 版"), T("plan", "计划")),
        (159, (ONE_WASH, ONE), T("System 1", "系统一"), T("chooses the next step", "选定下一步"), T("snapshot", "快照")),
        (210, ("#FFFFFF", EDGE), T("Runtime", "运行时"), T("checks the proposal", "核对操作"), T("operation", "操作")),
        (261, ("#FFFFFF", EDGE), T("Tool adapter", "工具适配器"), T("acts, then reports", "执行并回报"), T("dispatch", "下发")),
    ]
    for y, (fill, edge), title, sub, label in steps:
        f.flow((c, y - 18), (c, y))
        f.note(c + 6, y - 6.4, label)
        f.box(left, y, wide, 33, title, sub, fill, edge)
    f.flow((left, 277.5), (9, 277.5), (9, 124.5), (left, 124.5), col=ONE, sw=0.8)
    f.side(17, 220, T("receipt and observation", "回执和新局面"), ONE)
    f.line(25, 121, 25, 128, "#FFFFFF", 3)
    f.flow((left, 175.5), (25, 175.5), (25, 73.5), (left, 73.5), col=TWO, sw=0.8)
    f.side(17, 98, T("review", "重审"), TWO)

    x, w = 204, W - 204
    mid = x + w / 2
    f.head(x, "(b)", T("One record, read by both", "两个系统读同一份记录"))
    f.zoom(((left + wide, 108), (x, 19)), ((left + wide, 141), (x, 148)))
    f.frame(x, 19, w, 129)
    rows = [
        (T("Plan v", "计划 v"), T("goals, status, key results", "目标、状态、关键结果")),
        (T("Observation", "局面"), T("what is true now", "现在是什么情况")),
        (T("Last receipt", "上次回执"), T("what the last step did", "上一步办成了什么")),
        (T("Experience", "经验"), T("notes selected for this run", "为这次运行挑选的笔记")),
    ]
    for i, (name, what) in enumerate(rows):
        y = 33.5 + 18 * i
        f.text(x + 12, y, name, 8.8)
        f.text(x + T(82, 70), y, what, 8.4, SUB)
        f.line(x + 12, y + 5.6, x + w - 12, y + 5.6, HAIR, 0.5)
    f.note(mid, 107, T("an independent copy for each", "各拿一份副本"), "middle")
    for u, fill, edge, name in [(x + 12, TWO_WASH, TWO, T("System 2", "系统二")), (x + w - 112, ONE_WASH, ONE, T("System 1", "系统一"))]:
        f.flow((u + 50, 110.5), (u + 50, 123), col=edge)
        f.box(u, 123, 100, 17, name, None, fill, edge)

    f.head(x, "(c)", T("One operation at a time", "一次只执行一个操作"), 168.4)
    f.zoom(((left + wide, 210), (x, 179)), ((left + wide, 243), (x, 294)))
    f.frame(x, 179, w, 115)
    f.box(x + 12, 187, w - 24, 18, T("current plan  ·  active goal  ·  unused identifier", "当前计划版本  ·  进行中的目标  ·  没用过的编号"), size=8.4)
    f.flow((mid, 205), (mid, 216))
    f.box(x + 12, 216, w - 24, 18, T("optional preview, then one tool call", "可以先预览，再调用一次工具"), size=8.4)
    f.path([(mid, 234), (mid, 240)], EDGE, 0.6)
    for u, label, title, sub in [
        (x + 12, T("receipt", "有回执"), T("Update the record", "更新记录"), T("accepted or refused", "受理或拒绝")),
        (x + w - 120, T("unknown effect", "结果不明"), T("Stop and log", "停下并记录"), T("no automatic retry", "不自动重试")),
    ]:
        f.flow((mid, 240), (u + 54, 240), (u + 54, 256))
        f.note(u + 58, 250.5, label)
        f.box(u, 256, 108, 30, title, sub, size=8.8)

    f.head(x, "(d)", T("Between runs, a developer revises one part", "两次运行之间，开发者每次只改一处"), 312)
    f.flow((c, 294), (c, 308), (52, 308), (52, 322))
    f.note(c + 6, 305, T("trace", "运行记录"))
    for i, (title, sub) in enumerate([
        (T("Read the trace", "看运行记录"), T("which step failed?", "哪一步没做好？")),
        (T("Find the gap", "找到缺口"), T("what was left unsaid?", "工具少说了什么？")),
        (T("Revise one part", "只改一处"), T("fact, option, error or note", "事实、选项、原因或经验")),
        (T("Retest", "复测"), T("same goal, same test", "同一目标，同一验收")),
    ]):
        u = 117.33 * i
        f.box(u, 322, 104, 30, title, sub, size=8.8)
        if i:
            f.flow((u - 13.33, 337), (u, 337))
    f.flow((404, 352), (404, 362), (52, 362), (52, 352))
    note = T("next run, new trace", "下次运行，新的记录")
    f.rect(228 - 42, 357, 84, 9, "#FFFFFF")
    f.note(228, 364.6, note, "middle")
    return f


def episode():
    """Messages of one run in order, for docs/architecture.md. English only."""
    f = Plate("episode", 330, "One episode")
    plan, record, step, world = 51, 169, 287, 405
    f.frame(0.5, 87, W - 1, 213)
    f.rect(7, 131, W - 14, 75, ONE_WASH)
    f.rect(7, 214, W - 14, 78, TWO_WASH)
    for x, fill, edge, name in [
        (plan, TWO_WASH, TWO, "System 2"),
        (record, "#FFFFFF", EDGE, "Shared record"),
        (step, ONE_WASH, ONE, "System 1"),
        (world, "#FFFFFF", EDGE, "Environment"),
    ]:
        f.line(x, 24, x, 324, edge, 0.5, "2 2")
        f.box(x - 50, 1, 100, 22, name, None, fill, edge)
    f.rect(8, 80, 124, 14, "#FFFFFF")
    f.note(13, 90, "Until the environment settles", size=8.8, col=INK)

    def send(y, a, b, label, col=EDGE):
        gap = (record + step) / 2 if {a, b} == {record, step} else (plan + record) / 2 if plan in (a, b) else (step + world) / 2
        f.flow((a, y), (b, y), col=col, sw=0.8)
        f.mid(gap, y - 4, label, 8)

    send(42, world, record, "Opening observation")
    send(56, record, plan, "Mission and facts")
    send(72, plan, record, "Revision 1, objectives", TWO)
    send(118, record, step, "Plan, facts, last receipt")
    for y, x, first, second, col in [
        (131, plan, "The plan holds", "System 1 acts", ONE),
        (214, world, "The plan is in doubt", "System 2 decides", TWO),
    ]:
        f.rect(x - 44, y + 24, 88, 27, ONE_WASH if col is ONE else TWO_WASH)
        f.mid(x, y + 35, first, 8.8, col)
        f.mid(x, y + 46.5, second, 8, SUB, slant=True)
    send(152, step, record, "One proposed operation", ONE)
    send(174, record, world, "Validate, then apply")
    send(196, world, record, "Receipt, new observation")
    send(236, step, record, "Reconsider, with evidence", ONE)
    send(258, record, plan, "Review request")
    send(280, plan, record, "New revision", TWO)
    send(317, world, record, "Independent score")
    return f


STYLE = [("whole", GRAY), ("indexed", ONE), ("step", ONE_MID)]


def conflict():
    f = Plate("conflict", 176, T("What a conflict position saves", "指出冲突位置能省多少"))
    names = [T("Verdict only", "只报对错"), T("Conflict position", "指出位置"), T("Step by step", "逐步核对")]
    for i, ((_, c), s) in enumerate(zip(STYLE, names)):
        f.key([0, 72, 162][i] if lang == "en" else [0, 62, 124][i], 173, c, s)
    groups = [("first", T("first try", "一次就对")), ("later", T("later try", "后来才对")), ("infeasible", T("no solution", "本就无解"))]
    size = {
        (t, s): next(r["cases"] for r in GRID4 if r["task"] == t and r["stratum"] == s)
        for t in ("roster", "pipeline")
        for s, _ in groups
    }

    def Y(v):
        return 132 - 98 * v / 16

    for tag, x0, task, label in [("(a)", 0, "roster", T("Roster", "排班")), ("(b)", 158, "pipeline", T("Data conversion", "数据转换"))]:
        f.head(x0, tag, label)
        f.note(x0, 20.5, T("mean queries per input", "每个输入的平均查询次数"))
        f.scale(x0 + 14, x0 + 142, (0, 4, 8, 12, 16), Y)
        for g, (stratum, caption) in enumerate(groups):
            left = x0 + 20 + 42 * g
            for k, (m, c) in enumerate(STYLE):
                v = grid_mean(task, 4, m, "exchanges", (stratum,))
                x = left + 11.4 * k
                f.rect(x, Y(v), 8.2, 132 - Y(v), c)
                f.mid(x + 4.1, Y(v) - 2.8, f"{v:.0f}" if v == round(v) else f"{v:.1f}", 7)
            f.mid(left + 15.5, 143, caption, 7.8)
            f.mid(left + 15.5, 153, f"n = {size[task, stratum]:,}", 7, SUB)

    x0, x1 = 336, 452
    f.head(316, "(c)", T("When a query costs more", "一次往返有多贵"))
    f.note(316, 20.5, T("total cost, verdict only = 1", "总代价，只报对错 = 1"))
    marks = [0.25, 0.5, 1, 2, 4, 8]

    def X(r):
        return x0 + (x1 - x0) * (log2(r) + 2) / 5

    def Z(v):
        return 132 - 98 * v / 1.5

    f.scale(x0, x1, (0, 0.5, 1, 1.5), Z, lambda v: f"{v:g}")
    for r in marks:
        f.line(X(r), 132, X(r), 134.6, EDGE, 0.5)
        f.mid(X(r), 143, {0.25: "¼", 0.5: "½"}.get(r, f"{r:g}"), 7.4, SUB)
    f.note((x0 + x1) / 2, 154, T("cost of a query, in fields", "一次查询相当于填几项"), "middle")
    f.line(x0, Z(1), x1, Z(1), GRAY, 1.1)
    for task, dash, label, dy in [("roster", None, T("roster", "排班"), -4.5), ("pipeline", "2.4 1.8", T("conversion", "转换"), 11)]:
        cost = {
            m: lambda r, m=m: grid_mean(task, 4, m, "fields") + r * grid_mean(task, 4, m, "exchanges")
            for m, _ in STYLE
        }
        for m, c in STYLE[1:]:
            pts = [(X(2 ** (-2 + 5 * i / 60)), Z(cost[m](2 ** (-2 + 5 * i / 60)) / cost["whole"](2 ** (-2 + 5 * i / 60)))) for i in range(61)]
            f.path(pts, c, 1.1, dash)
        even = break_even(task)
        v = cost["indexed"](even) / cost["whole"](even)
        f.dot(X(even), Z(v), 2, INK)
        f.text(X(even) + (-3 if dy < 0 else -10), Z(v) + dy, f"{label} {even:.2f}", 7.6, INK, "end" if dy < 0 else "start")
    return f


def experience():
    f = Plate("experience", 178, T("Notes from past play", "带上过去的经验"))
    f.head(0, "(a)", T("Best choices by area, of 48", "各领域的最优选择，满分 48"))
    names = [
        T("combat", "野战"),
        T("development", "内政"),
        T("staffing", "用人"),
        T("transfers", "运兵"),
        T("exploration", "探索"),
        T("trading", "市场"),
        T("rescue", "救援"),
        T("delegation", "委任"),
    ]
    data = sorted(zip(names, areas("D"), areas("A")), key=lambda r: r[1] - r[2])

    def X(v):
        return 58 + 2.3 * v

    f.axis(X(0), X(48), 146, (0, 12, 24, 36, 48), X)
    for i, (name, a, b) in enumerate(data):
        y = 26 + 15.6 * i
        f.text(52, y + 2.7, name, 8.2, INK, "end")
        f.line(X(0), y, X(48), y, HAIR, 0.5)
        f.line(X(a), y, X(b), y, AXIS, 0.9)
        f.dot(X(a), y, 2.3, "#FFFFFF", SUB, 0.8)
        f.dot(X(b), y, 2.5, ONE)
    f.dot(61, 170.4, 2.3, "#FFFFFF", SUB, 0.8)
    f.text(68, 173, T("no notes", "不带经验"), 7.8, SUB)
    f.dot(115, 170.4, 2.5, ONE)
    f.text(122, 173, T("chronological notes", "按时间复盘的经验"), 7.8, SUB)

    f.head(186, "(b)", T("Gain per history, of 16", "每份历史多选对几题"))
    gains = [top(a) - top(b) for a, b in zip(by_history("A"), by_history("D"))]

    def G(k):
        return 194 + 6.1 * k

    f.axis(191, 295, 146, (0, 4, 8, 12, 16), G)
    f.line(G(0), 30, G(0), 146, AXIS, 0.5, "2 1.8")
    f.note(198, 36, T("no change", "没有变化"))
    for k in set(gains):
        for j in range(gains.count(k)):
            f.dot(G(k), 142 - 6 * j, 2.3, ONE)
    f.text(198, 56, T("all 24 improved", "24 份全部提高"), 8.2)
    f.text(198, 66.5, T("median 8", "中位数 8 题"), 8.2)

    f.head(316, "(c)", T("Tokens per best choice", "每个最优选择的词元"))
    prep = sum(r["reviewTokens"] for r in by_history("A"))
    act = sum(r["actionTokens"] for r in by_history("A"))
    hits = sum(map(top, by_history("A")))
    cold = sum(r["actionTokens"] for r in by_history("D")) / sum(map(top, by_history("D")))

    def Y(v):
        return 146 - 116 * v / 2000

    f.scale(344, 454, (0, 500, 1000, 1500, 2000), Y, lambda v: f"{v:,}")
    f.line(344, Y(cold), 454, Y(cold), GRAY, 1.1)
    f.text(454, Y(cold) - 3.5, T("no notes 1,684", "不带经验 1,684"), 7.8, SUB, "end")
    pts = [(356 + 17.5 * i, Y((prep / (i + 1) + act) / hits)) for i in range(6)]
    f.path(pts, ONE, 0.8, "2.4 1.8")
    for i, (x, y) in enumerate(pts):
        f.dot(x, y, 2.4, ONE if not i else "#FFFFFF", ONE, 0.8)
        f.mid(x, 157, i + 1, 7.4, SUB)
    f.text(362, Y(1919) + 0.6, "1,919", 7.8)
    f.note(400, 173, T("times the notes are used", "同一份经验用几次"), "middle")
    f.note(368, 124, T("open points are projected", "空心点是推算值"))
    return f


def review():
    f = Plate("review", 176, T("When should the plan be reviewed?", "什么时候重审计划？"))
    f.head(0, "(a)", T("One case, alarm in slots 7 to 9", "一个例子，第 7 至 9 时段有警报"))
    x0, dx = 66, 9.1

    def at(i):
        return x0 + i * dx + 4

    f.rect(at(6) - dx / 2, 18, 3 * dx, 124, FOG)
    f.note(0, 30, T("send to", "目的地"))
    for i in range(24):
        inside = 6 <= i < 9
        f.mid(at(i), 30, "E" if inside else "B", 8, INK if inside else SUB)
    f.note(x0 + 24 * dx + 19, 30, T("calls", "次数"), "end")
    for j, (key, name, slots) in enumerate(
        [
            ("every1", T("every slot", "每步重审"), range(24)),
            ("event", T("on change", "有变才审"), (0, 6, 9)),
            ("conditional", T("pre-authorized", "事先授权"), (0,)),
        ]
    ):
        r = row(key)
        assert r["won"] == r["n"] == 120 and r["plans"] == 120 * len(slots)
        y = 62 + 36 * j
        f.text(0, y + 1, name, 8.6)
        f.line(x0, y, x0 + 24 * dx, y, AXIS, 0.5)
        for i in range(24):
            f.line(at(i), y, at(i), y + 7, ONE, 1.3)
            if i in slots:
                f.line(at(i), y - 14, at(i), y, TWO, 1.9)
        f.text(x0 + 24 * dx + 19, y + 1, len(slots), 9.4, INK, "end")
    for i in (0, 6, 9, 23):
        f.mid(at(i), 153, i + 1, 7.4, SUB)
    f.line(x0 + 2, 163, x0 + 2, 172, TWO, 1.9)
    f.text(x0 + 8, 170.6, T("System 2 plans", "系统二规划"), 7.8, SUB)
    f.line(x0 + 82, 165, x0 + 82, 172, ONE, 1.3)
    f.text(x0 + 88, 170.6, T("System 1 sends a packet", "系统一发出一个包裹"), 7.8, SUB)

    f.head(332, "(b)", T("Cases solved, of 120", "120 种局面中全程正确的"))
    curve = json.loads((HERE.parent / "evaluation/frontier.json").read_text())

    def X(n):
        return 361 + 91 * (n - 1) / 23

    def Y(v):
        return 142 - 110 * v / 120

    f.scale(353, 454, (0, 40, 80, 120), Y)
    f.path([(X(r["calls"]), Y(r["exact"])) for r in curve], GRAY, 1.1)
    f.dot(X(1), Y(120), 2.6, "#FFFFFF", TWO, 0.9)
    f.dot(X(3), Y(120), 2.8, TWO)
    f.dot(X(3), Y(2), 2.2, GRAY)
    f.text(X(1) - 3, Y(120) - 6.5, T("pre-authorized, 1 call", "事先授权，1 次"), 7.8)
    f.text(X(3) + 5, Y(120) + 10, T("on change, 3 calls", "有变才审，3 次"), 7.8)
    f.text(X(6), Y(4), T("3 calls, 2 cases", "3 次，2 种"), 7.8, SUB)
    f.text(X(13.4), Y(37), T("best fixed", "最好的"), 7.8, SUB)
    f.text(X(13.4), Y(27), T("schedule", "固定日程"), 7.8, SUB)
    for n in (1, 6, 12, 18, 24):
        f.line(X(n), 142, X(n), 144.6, EDGE, 0.5)
        f.mid(X(n), 153, n, 7.4, SUB)
    f.note(404, 170.6, T("planner calls per case", "每局规划次数"), "middle")
    return f


def small_models():
    """Does the smaller decision maker hold up once the question is small?"""
    f = Plate("small-models", 154, T("Faster answers on the same questions", "同样的问题，更快的回答"))
    trials = delegation("frontTask")
    f.head(0, "(a)", T("One allocation, same model", "一次资源安排，同一个模型"))
    f.note(0, 20.5, T("each dot is one answer, 60 per row", "每个点是一份答案，每行 60 份"))
    x0, x1, lo, hi = 4, 210, 3, 160

    def X(s):
        return x0 + (x1 - x0) * log(s / lo) / log(hi / lo)

    f.axis(x0, x1, 128, (3, 10, 30, 100), X)
    f.note((x0 + x1) / 2, 150, T("seconds, log scale", "秒，对数刻度"), "middle")
    for y, arm, name, col in [
        (55, "thinking", T("reasoning on", "开思考"), TWO),
        (102, "feedback", T("reasoning off, errors returned", "不开思考，工具退回原因"), ONE),
    ]:
        r = [t for t in trials if t["arm"] == arm]
        piles = {}
        for s in sorted(t["ms"] / 1000 for t in r):
            k = round((X(s) - x0) / 3.3)
            n = piles[k] = piles.get(k, 0) + 1
            f.dot(x0 + 3.3 * k, y + (n // 2) * 3.3 * (1 if n % 2 else -1), 1.4, col)
        s = median(t["ms"] for t in r) / 1000
        f.line(X(s), y - 19, X(s), y + 19, INK, 0.7)
        f.mid(X(s), y - 21.5, f"{s:.1f}", 8.6)
        if arm == "thinking":
            f.text(x0, y - 13, name, 8.6, col)
        else:
            f.text(x1 + 2, y + 2.8, name, 8.6, col, "end")

    f.head(236, "(b)", T("Same choice", "选择相同"))
    f.note(236, 20.5, T("percent, by Jev's confidence", "百分比，按 Jev 的把握"))
    rows = delegation("jevOffline")
    n, same, sure, right = [sum(r[k] for r in rows) for k in ("questions", "same", "confident", "confidentSame")]

    def Y(v):
        return 128 - 94 * v / 100

    f.scale(254, 352, (0, 50, 100), Y)
    for i, (name, a, b, c) in enumerate([
        (T("all", "全部"), same, n, ONE_MID),
        ("≥ 0.6", right, sure, ONE),
        ("< 0.6", same - right, n - sure, GRAY),
    ]):
        u = 262 + 31 * i
        f.rect(u, Y(100 * a / b), 18, 128 - Y(100 * a / b), c)
        f.mid(u + 9, Y(100 * a / b) - 3, f"{100 * a / b:.0f}", 8.6)
        f.mid(u + 9, 139, name, 8, INK)
        f.mid(u + 9, 150, f"{a}/{b}", 7.2, SUB)

    f.head(376, "(c)", T("Per question", "每题用时"))
    f.note(376, 20.5, T("mean seconds", "平均秒数"))

    def Z(v):
        return 128 - 94 * v / 3

    f.scale(388, W, (0, 1, 2, 3), Z)
    for i, (name, key, c) in enumerate([(T("fast model", "快模型"), "fastMs", GRAY), ("Jev", "jevMs", ONE)]):
        s = sum(r[key] * r["questions"] for r in rows) / n / 1000
        u = 397 + 32 * i
        f.rect(u, Z(s), 18, 128 - Z(s), c)
        f.mid(u + 9, Z(s) - 3, f"{s:.2f}", 8.6)
        f.mid(u + 9, 139, name, 8, INK)
    return f


def calls():
    f = Plate("calls", 113, T("How often the large model is needed", "大模型出场多少次"))
    early = delegation("earlyTurns")
    fields = json.loads((HERE / "timing.json").read_text())["field"]
    planner = json.loads((HERE / "historical.json").read_text())["dualCalls"]
    turns = sum(r["turns"] for r in fields)
    late_calls = planner["general"]["calls"] / turns
    late_share = 100 * sum(r["phaseTotalsMs"][0] for r in fields) / sum(r["elapsedMs"] for r in fields)
    share = 100 * sum(r["system2Ms"] for r in early) / sum(r["turnMs"] for r in early)
    rows = [(42, T("early", "早期"), T("25 turns", "25 回合")), (76, T("later", "后期"), T("352 turns", "352 回合"))]
    for y, name, n in rows:
        f.text(0, y + 0.6, name, 8.6)
        f.text(0, y + 10.4, n, 7.6, SUB)
    for tag, x, title, sub, one, avg, late, full, ticks, form in [
        ("(a)", 0, T("System 2 calls per turn", "每回合调用系统二"), T("dots are turns, bars are means", "点是回合，竖线是平均"),
         [r["system2Calls"] for r in early], mean(r["system2Calls"] for r in early), late_calls, 18, (0, 6, 12, 18), "{:.1f}"),
        ("(b)", 176, T("Its share of the turn", "占一回合的时间"), T("percent", "百分比"),
         [100 * r["system2Ms"] / r["turnMs"] for r in early], share, late_share, 100, (0, 50, 100), "{:.0f}"),
    ]:
        x0, wide = (50, 104) if not x else (180, 100)

        def X(v):
            return x0 + wide * v / full

        f.head(x, tag, title)
        f.note(x, 20.5, sub)
        f.axis(x0, x0 + wide, 98, ticks, X)
        piles = {}
        for v in sorted(one):
            k = round((X(v) - x0) / 3.6) if full == 100 else X(v)
            n = piles[k] = piles.get(k, 0) + 1
            f.dot(x0 + 3.6 * k if full == 100 else k, 46 + (n // 2) * 3.7 * (1 if n % 2 else -1), 1.6, GRAY)
        for y, v in ((46, avg), (80, late)):
            f.line(X(v), y - 13, X(v), y + 10, TWO, 1.1)
            f.text(X(v) + 4, y - 8 if y == 46 else y + 3, form.format(v), 8.8, TWO)

    f.head(312, "(c)", T("Length of a later turn", "后期一回合多长"))
    f.note(312, 20.5, T("seconds, 10th to 90th percentile", "秒，第 10 到第 90 百分位"))

    def S(v):
        return 356 + 96 * v / 330

    f.axis(S(0), S(330), 98, (0, 100, 200, 300), S)
    for y, r, name, n, col in [
        (46, fields[1], T("called", "有系统二"), T("265 turns", "265 回合"), TWO),
        (80, fields[0], T("not called", "无系统二"), T("87 turns", "87 回合"), ONE),
    ]:
        q = {k: v / 1000 for k, v in r["turnMs"].items()}
        f.text(312, y - 3.4, name, 8.6)
        f.text(312, y + 6.4, n, 7.6, SUB)
        f.line(S(q["p10"]), y, S(q["p90"]), y, col, 0.7)
        f.line(S(q["p25"]), y, S(q["p75"]), y, col, 3.2)
        f.dot(S(q["p50"]), y, 2.5, "#FFFFFF", col, 0.9)
        f.mid(S(q["p50"]), y - 6.5, f"{q['p50']:.0f}", 8.8)
    return f


GRID4 = [r for r in json.loads((HERE.parent / "evaluation/interfaces.json").read_text()) if r["n"] == 4]
PLATES = [idea, two_roles, breakdown, same_goal, small_models, review, calls, conflict, experience]


def draw():
    global lang
    for lang in ("en", "zh"):
        for plate in PLATES:
            plate().save()
    lang = "en"
    episode().save()


if __name__ == "__main__":
    draw()
