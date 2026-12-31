"""Figures for the main report. Shared primitives draw both PDF and editable SVG."""

from diagrams import Diagram, EXEC, PLAN, STATE, HOST, ENV, WHITE, INK, NOTE, GUIDE
from check_evidence import areas, grid_mean, by_history, top

RED = "#FDECE9", "#AF4942"
LINE = "#D7DEE4"
MINT = "#11705B"


def method():
    f = Diagram("adaptation", 333)
    f.text(0, 12, "(a)  One controller", 12.3, INK, bold=True)
    f.flow((413, 48), (413, 28), (80, 28), (80, 47), col=PLAN[1])
    f.rect(150, 19.5, 192, 16, WHITE)
    f.label(246, 31, "Request a change of plan", 10.4, False, PLAN[1])
    for x, s, a, b in [
        (10, PLAN, "System 2", "Set goal and scope"),
        (180, STATE, "Shared record", "Plan, facts, receipt"),
        (350, EXEC, "System 1", "Choose the next step"),
    ]:
        f.box(x, 48, 138, 42, s, a, b, 11.6, 10.4)
    f.flow((148, 69), (179, 69))
    f.flow((318, 69), (349, 69))
    f.flow((418, 90), (418, 118), col=EXEC[1])
    f.text(425, 108, "Action", 10.1, EXEC[1])
    f.flow((250, 119), (250, 91), col=STATE[1])
    f.text(257, 108, "Evidence", 10.1, STATE[1])
    f.box(
        180,
        119,
        308,
        42,
        ENV,
        "Task adapter",
        "Expose facts, check inputs, report effects",
        11.5,
        10.4,
    )
    f.box(10, 119, 138, 42, HOST, "Episode trace", "Actions and outcomes", 11.5, 10.2)
    f.flow((180, 140), (149, 140))
    f.dashed(0, 177, 510, 177, GUIDE)
    f.flow((79, 161), (79, 209), col=HOST[1])
    f.text(99, 197, "(b)  Between runs, with a developer", 12.2, INK, bold=True)
    for x, a, b in [
        (10, "Locate a failure", "Which step failed?"),
        (180, "Revise one input", "Tool, fact or lesson"),
        (350, "Retest", "Same goal and grader"),
    ]:
        f.box(x, 210, 138, 40, HOST, a, b, 11.0, 10.1)
    f.flow((148, 230), (179, 230), col=HOST[1])
    f.flow((318, 230), (349, 230), col=HOST[1])
    f.flow((488, 230), (501, 230), (501, 140), (489, 140), col=HOST[1])
    f.text(10, 274, "Task", 10.4, NOTE, bold=True)
    f.text(134, 274, "What the tool reports", 10.4, NOTE, bold=True)
    f.text(339, 274, "Fixed acceptance test", 10.4, NOTE, bold=True)
    f.line(8, 280, 501, 280, GUIDE, 0.75)
    for y, a, b, c in [
        (298, "Staff scheduling", "First conflicting shift", "Cover shifts without repeats"),
        (320, "Data conversion", "First incompatible type", "Return the requested type"),
    ]:
        for x, t in [(10, a), (134, b), (339, c)]:
            f.text(x, y, t, 10.7, INK)
    return f


def proposals():
    f = Diagram("prefix", 186)
    f.text(0, 13, "Four shifts, four distinct workers", 11.7, INK, bold=True)
    for i, t in enumerate(["A / B", "A / C", "B / A", "D / C"]):
        f.box(274 + 59 * i, 0, 54, 20, ENV, t, size=10.5, solid=False)
    f.text(0, 42, "Reply", 10.6, NOTE, bold=True)
    f.text(116, 42, "Proposals in order", 10.6, NOTE, bold=True)
    f.label(427, 42, "Fields", 10.4, True, NOTE)
    f.label(485, 42, "Queries", 10.4, True, NOTE)
    f.line(0, 48, 510, 48, GUIDE, 0.7)
    for idx, (title, draws, counts) in enumerate(
        [
            ("Accept / reject", ["AABD", "AABC", "AAAD", "AAAC", "ACBD"], (20, 5)),
            ("Conflict index", ["AABD", "ACBD"], (8, 2)),
            ("One step", ["A", "A", "C", "B", "D"], (5, 5)),
        ]
    ):
        y = 58 + 44 * idx
        f.text(0, y + 16, title, 10.8, INK, bold=True)
        for i, t in enumerate(draws):
            x = 116 + i * 56
            if i:
                f.flow((x - 13, y + 12), (x - 2, y + 12), col=NOTE)
            fail = t.startswith("AA") or (idx == 2 and i == 1)
            f.box(x, y, 40, 24, RED if fail else EXEC, t, size=10.6)
        if idx == 1:
            f.text(223, y + 16, "Skip three invalid suffixes", 10.6, NOTE)
        for x, t in zip([427, 485], counts):
            f.label(x, y + 16, str(t), 11.6, True)
        if idx < 2:
            f.line(0, y + 34, 510, y + 34, LINE, 0.55)
    f.line(0, 180, 510, 180, GUIDE, 0.75)
    return f


def learning():
    f = Diagram("experience", 202)
    f.text(0, 12, "(a)  Best choices by task", 12, INK, bold=True)
    f.text(276, 12, "(b)  Paired histories", 12, INK, bold=True)
    f.line(258, 1, 258, 201, LINE, 0.7)
    for x, style, t in [(1, STATE, "Without notes"), (132, EXEC, "With notes")]:
        f.dot(x + 4, 28, 3.3, style[1])
        f.text(x + 12, 31, t, 10, NOTE)
    base, with_notes = areas("D"), areas("A")
    names = [
        "Combat",
        "Development",
        "Staffing",
        "Transfers",
        "Exploration",
        "Trading",
        "Rescue",
        "Delegation",
    ]
    for i in (0, 12, 24, 36, 48):
        x = 96 + i * 3.07
        f.line(x, 43, x, 180, LINE, 0.65)
        f.label(x, 196, str(i), 9.6, False, NOTE)
    for i, (a, b, name) in enumerate(zip(base, with_notes, names)):
        y = 50 + i * 17.5
        f.text(0, y + 3.4, name, 10.2, INK)
        x, z = 96 + a * 3.07, 96 + b * 3.07
        f.line(x, y, z, y, "#99ABA9", 1.4)
        f.dot(x, y, 3.4, STATE[1])
        f.dot(z, y, 3.4, EXEC[1])
    f.text(276, 31, "Extra best choices per history (of 16)", 10.1, NOTE)
    gains = [top(a) - top(b) for a, b in zip(by_history("A"), by_history("D"))]
    assert len(gains) == 24
    for k in [0, 4, 8, 12, 16]:
        x = 289 + k * 12.9
        f.line(x, 44, x, 180, LINE, 0.7)
        f.label(x, 196, str(k), 9.6, False, NOTE)
    for k in sorted(set(gains)):
        x = 289 + k * 12.9
        for j in range(gains.count(k)):
            f.dot(x, 172 - 13 * j, 4.6, EXEC[1])
    f.line(289, 180, 495.4, 180, GUIDE, 0.7)
    f.label(392, 57, "24 gains in 24 histories", 10.8, True, MINT)
    f.label(392, 74, "Median gain of 8", 10.7, False, NOTE)
    return f


def tradeoff():
    f = Diagram("tradeoff", 147)
    for origin, task, label in [
        (0, "roster", "(a)  Shift assignment"),
        (266, "pipeline", "(b)  Data conversion"),
    ]:
        f.text(origin, 13, label, 11.7, INK, bold=True)
        f.text(origin + 76, 35, "Fields", 10.5, NOTE, bold=True)
        f.text(origin + 176, 35, "Queries", 10.5, NOTE, bold=True)
        for j, (name, m, style) in enumerate(
            [("Whole", "whole", ENV), ("Indexed", "indexed", STATE), ("Step", "step", EXEC)]
        ):
            y = 49 + 30 * j
            f.text(origin, y + 9, name, 10.6, INK)
            for x, metric, scale in [(75, "fields", 2.09), (175, "exchanges", 4.8)]:
                value = grid_mean(task, 4, m, metric)
                f.rect(origin + x, y, scale * value, 11, style[1], 1)
                f.text(origin + x + scale * value + 3.4, y + 9, f"{value:.2f}", 9.9, INK)
    f.line(254, 2, 254, 131, LINE, 0.7)
    f.line(0, 138, 510, 138, GUIDE, 0.65)
    return f


def upgrades():
    f = Diagram("upgrade", 171)
    f.text(0, 13, "Proposed test", 11.8, INK, bold=True)
    f.label(200, 13, "Original interface", 10.9, True)
    f.label(367, 13, "Revised interface", 10.9, True)
    for y, a, b, c, style in [
        (29, "Current model", "A", "B", STATE),
        (92, "Newer model", "C", "D", EXEC),
    ]:
        f.text(0, y + 21, a, 11.1, INK, bold=True)
        f.box(142, y, 116, 34, style, b, size=12.2)
        f.box(309, y, 116, 34, style, c, size=12.2)
        f.flow((258, y + 17), (308, y + 17), col=style[1])
        f.text(439, y + 21, b + " − " + c, 11.6, style[1], bold=True)
    f.flow((200, 63), (200, 91), col=NOTE)
    f.flow((367, 63), (367, 91), col=NOTE)
    f.label(283, 81, "Freeze tools", 10, False, NOTE)
    f.line(0, 138, 510, 138, GUIDE, 0.7)
    f.label(
        255,
        158,
        "Within each row, compare cost at the same success rate on held-out tasks.",
        10.7,
        False,
        INK,
    )
    return f


def additions():
    return {g.name: g for g in [method(), proposals(), tradeoff(), learning(), upgrades()]}
