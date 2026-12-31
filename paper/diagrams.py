"""Vector illustrations of the two control paths and the measured schedules."""

from math import hypot
from figures import Chart, row

INK = "#202B34"
NOTE = "#465665"
GUIDE = "#9AA8B1"
PLAN = "#FDE4C0", "#A45A18"
EXEC = "#CDEEE1", "#146C58"
STATE = "#DCEBFA", "#346297"
HOST = "#EBE5F5", "#68538E"
ENV = "#F0F2F5", "#515D6D"
WHITE = "#FFFFFF"


class Diagram(Chart):
    def label(self, x, y, text, size=11, bold=False, col=INK):
        self.text(x, y, text, size, col, "middle", bold)

    def dashed(self, x, y, X, Y, col=GUIDE, width=0.8, step=5):
        n = max(1, round(hypot(X - x, Y - y) / step))
        dx, dy = (X - x) / n, (Y - y) / n
        for i in range(n):
            self.line(x + i * dx, y + i * dy, x + (i + 0.56) * dx, y + (i + 0.56) * dy, col, width)

    def frame(self, x, y, w, h, col=GUIDE):
        for a, b, X, Y in (
            (x, y, x + w, y),
            (x, y + h, x + w, y + h),
            (x, y, x, y + h),
            (x + w, y, x + w, y + h),
        ):
            self.dashed(a, b, X, Y, col)

    def flow(self, *points, col=INK, width=1.1):
        for (x, y), (X, Y) in zip(points, points[1:]):
            self.line(x, y, X, Y, col, width)
        x, y = points[-2]
        X, Y = points[-1]
        a, b = X - x, Y - y
        length = hypot(a, b)
        a, b = a / length, b / length
        self.triangle(
            X, Y, [(X - 5 * a + s * 2.35 * b, Y - 5 * b - s * 2.35 * a) for s in (-1, 1)], col
        )

    def box(self, x, y, w, h, style, l1, l2=None, size=11.4, sub=10.1, solid=True):
        bg, stroke = style
        self.rect(x, y, w, h, stroke, 3.4)
        self.rect(x + 0.88, y + 0.88, w - 1.76, h - 1.76, bg, 2.7)
        self.label(x + w / 2, y + h / 2 + size * 0.34 - (7 if l2 else 0), l1, size, solid)
        if l2:
            self.label(x + w / 2, y + h / 2 + 10, l2, sub)

    def zoom(self, y, Y, t, T, style):
        for left, right in ((y, t), (Y, T)):
            self.dashed(189, left, 222, right, style[1], 0.76, 4)


def control():
    f = Diagram("architecture", 384)
    f.label(103, 14, "(a) Serial control loop", 12.6, True)
    f.box(46, 30, 143, 27, ENV, "Initial observation", size=11, solid=False)
    f.box(46, 78, 143, 40, PLAN, "System 2", "Set or revise the plan")
    f.box(46, 139, 143, 40, STATE, "Shared record", "Plan at revision v")
    f.box(46, 201, 143, 40, EXEC, "System 1", "Choose the next step")
    f.box(46, 265, 143, 40, HOST, "Runtime", "Check the proposal")
    f.box(46, 329, 143, 40, ENV, "Environment", "Act, then observe")
    for a, b, t in [
        (57, 78, "Opening"),
        (118, 139, "Plan"),
        (179, 201, "Snapshot"),
        (241, 265, "Action"),
        (305, 329, "Dispatch"),
    ]:
        f.flow((117.5, a), (117.5, b - 1))
        f.text(124, (a + b) / 2 + 3.4, t, 9.6, NOTE)
    f.flow((46, 349), (9, 349), (9, 159), (45, 159), col=EXEC[1], width=1.45)
    f.vertical(20, 282, "Receipt + observation", EXEC[1], 9.9)
    f.line(30, 154, 30, 164, WHITE, 4)
    f.flow((46, 221), (30, 221), (30, 98), (45, 98), col=PLAN[1], width=1.45)
    f.vertical(26, 122, "Review", PLAN[1], 9.5)
    f.zoom(139, 179, 24, 179, STATE)
    f.frame(222, 24, 286, 155, STATE[1])
    f.label(365, 14, "(b) Shared decision state", 12.6, True)
    for y, label, what, fill in [
        (34, "Episode", "Mission, tools, memory", ENV),
        (60, "Plan v", "Objectives, status, KRs", PLAN),
        (86, "Evidence", "Observation, last receipt", STATE),
    ]:
        f.rect(232, y, 77, 23, fill[0], 2)
        f.label(270.5, y + 15, label, 10.5, True)
        f.text(317, y + 15, what, 11, INK)
    f.line(232, 116, 498, 116, GUIDE, 0.65)
    f.label(365, 130, "Independent copies of one record", 10.5, False, NOTE)
    for x, style, t in [(236, PLAN, "System 2"), (376, EXEC, "System 1")]:
        f.flow((x + 59, 134), (x + 59, 145), col=style[1])
        f.box(x, 146, 118, 23, style, t, size=10.8)
    f.zoom(265, 305, 213, 378, HOST)
    f.frame(222, 213, 286, 165, HOST[1])
    f.label(365, 203, "(c) One operation at a time", 12.6, True)
    f.box(
        234,
        224,
        262,
        24,
        HOST,
        "Active objective  ·  current v  ·  fresh ID",
        size=10.7,
        solid=False,
    )
    f.flow((365, 248), (365, 263))
    f.box(234, 264, 262, 25, ENV, "Optional preview, then one tool call", size=10.9, solid=False)
    f.line(365, 289, 365, 301, INK, 1.1)
    for x, caption, style, first, second in [
        (298, "Receipt", STATE, "Update state", "Accept or refuse"),
        (432, "Unknown effect", ENV, "Stop and log", "No automatic retry"),
    ]:
        f.flow((365, 301), (x, 301), (x, 328))
        f.rect(x - 52, 307, 104, 13, WHITE)
        f.label(x, 317, caption, 9.8, False, NOTE)
        f.box(x - 62, 329, 124, 38, style, first, second, size=10.8, sub=9.8)
    return f


def traces():
    f = Diagram("sequence", 140)
    for i, (title, events) in enumerate(
        [
            (
                "(a) A partial result changes the next action",
                [
                    (PLAN, "Plan v1", "Deliver 5"),
                    (EXEC, "Request", "4 boxes"),
                    (STATE, "Receipt", "2 loaded"),
                    (EXEC, "Adjust", "5 − 2 = 3"),
                    (ENV, "Result", "5 delivered"),
                ],
            ),
            (
                "(b) A changed condition reopens the plan",
                [
                    (PLAN, "Plan v1", "Serve B"),
                    (EXEC, "Alarm on", "Ask to revise"),
                    (PLAN, "Plan v2", "Pause B, use E"),
                    (EXEC, "Alarm off", "Ask to revise"),
                    (PLAN, "Plan v3", "Resume B"),
                ],
            ),
        ]
    ):
        y = 72 * i
        f.text(1, y + 12, title, 11.6, INK, bold=True)
        for j, (s, a, b) in enumerate(events):
            x = 105 * j
            if j:
                f.flow((x - 15, y + 42), (x - 1, y + 42))
            f.box(x, y + 21, 90, 42, s, a, b, 11.1, 10.1)
    return f


def schedule():
    f = Diagram("work", 173)
    start = 119
    dx = 14.35
    f.text(0, 14, "Time slot", 10.3, NOTE)
    f.label(488, 14, "Calls", 10.5, True)
    f.rect(start + dx * 6 - 2, 21, dx * 3 + 3, 132, "#EDF4FC")
    for i in range(24):
        x = start + i * dx
        if i in (0, 3, 6, 9, 12, 15, 18, 21, 23):
            f.label(x + 6.4, 14, str(i + 1), 10.1)
        f.box(
            x,
            24,
            12.8,
            18,
            STATE if 6 <= i < 9 else ENV,
            "E" if 6 <= i < 9 else "B",
            size=9.2,
            solid=False,
        )
    f.text(0, 37, "Destination", 10.5, INK)
    for j, (policy, label, slots) in enumerate(
        [
            ("every1", "Every slot", range(24)),
            ("event", "On change", [0, 6, 9]),
            ("conditional", "Conditional", [0]),
        ]
    ):
        r = row(policy)
        assert (
            r["won"] == r["n"] == 120 and r["moves"] == 24 * 120 and r["plans"] == len(slots) * 120
        )
        y = 53 + j * 36
        f.text(0, y + 15, label, 11, INK)
        f.label(488, y + 15, len(slots), 12, True)
        for i in range(24):
            x = start + i * dx
            if i in slots:
                f.rect(x, y, 12.8, 9, PLAN[1], 0.8)
            else:
                f.line(x + 1, y + 4.5, x + 11.8, y + 4.5, "#C7CFD7", 0.7)
            f.rect(x, y + 11, 12.8, 10, EXEC[1], 0.8)
    for x, t, c in [
        (55, "System 2 plans", PLAN),
        (201, "System 1 acts", EXEC),
        (345, "Alarm active", STATE),
    ]:
        f.rect(x, 159, 13, 9, c[1] if c != STATE else c[0])
        f.text(x + 18, 168, t, 10, INK)
    return f
