"""Paper figures. Each chart uses aggregate measurements or deterministic replays."""

import json

from figures import HERE, Chart, row

data = json.loads((HERE / "timing.json").read_text())
black, grid, mid = "#191919", "#d7d7d7", "#666666"
navy, sky, light = "#16467c", "#91bcdf", "#eff5fa"


def pace():
    f = Chart("pace", 259)
    for x, color, label in [(101, navy, "No planner call"), (272, sky, "Planner called")]:
        f.rect(x, 5, 17, 10, color)
        f.text(x + 24, 14, label, 11, black)
    fields = data["field"]
    for panel, (key, title, ticks) in enumerate(
        [
            ("gapMs", "Time between commands (s)", [0, 3, 6, 9, 12, 15]),
            ("turnMs", "Full turn duration (s)", [0, 70, 140, 210, 280, 350]),
        ]
    ):
        start = 29 + panel * 259
        end = start + 214
        f.text((start + end) / 2, 44, title, 11, black, "middle", True)

        def y(value):
            return 227 - 164 * value / ticks[-1]

        for tick in ticks:
            f.line(start, y(tick), end, y(tick), grid, 0.6)
            f.text(start - 6, y(tick) + 3.5, tick, 10, mid, "end")
        for j, p in enumerate(["p50", "p90"]):
            center = start + 54 + j * 106
            f.text(center, 246, ["Median", "90th percentile"][j], 10.3, black, "middle")
            for g, fill in enumerate([navy, sky]):
                value = fields[g][key][p] / 1000
                x = center - 43 + 44 * g
                f.rect(x, y(value), 41, 227 - y(value), fill)
                f.text(
                    x + 20.5,
                    y(value) - 5,
                    format(value, ".1f" if panel else ".2f"),
                    10,
                    black,
                    "middle",
                )
        f.line(start, 227, end, 227, black, 0.75)
    return f


def sequence():
    f = Chart("sequence", 132)
    for y, title in [(29, "System 2"), (68, "System 1"), (107, "Game")]:
        f.text(2, y + 3, title, 10.3, black, bold=True)
        f.line(70, y, 507, y, grid, 0.7)
    for x, y, X, Y in [
        (104, 30, 125, 66),
        (147, 68, 163, 106),
        (179, 107, 214, 69),
        (245, 68, 271, 106),
        (297, 107, 320, 69),
        (347, 68, 379, 30),
        (420, 29, 446, 68),
        (468, 69, 496, 107),
    ]:
        f.arrow(x, y, X, Y, mid)
    for x, y, s in [
        (104, 29, "Plan"),
        (136, 68, "Act"),
        (171, 107, "Partial load"),
        (229, 68, "Adjust"),
        (283, 107, "New event"),
        (334, 68, "Ask"),
        (397, 29, "Revise"),
        (457, 68, "Act"),
        (496, 107, "Result"),
    ]:
        f.dot(x, y, 3.2, navy if y != 107 else mid)
        f.text(x, y + 17 if y == 107 else y - 9, s, 9.4, black, "middle")
    return f


def pairs():
    f = Chart("pairs", 244)
    rows = data["simulatorPairs"]
    for x, t in [(166, "Seconds per turn"), (395, "Commands per minute")]:
        f.text(x, 11, t, 10.6, black, "middle", True)
    f.text(2, 32, "Pair", 9.2, mid)
    f.text(39, 32, "Turns", 9.2, mid, "middle")
    f.line(0, 39, 504, 39, grid, 0.8)
    for j, (x, limit, ticks) in enumerate(
        [(67, 2.3, [0, 0.5, 1, 1.5, 2]), (291, 1.2, [0, 0.25, 0.5, 0.75, 1])]
    ):

        def pos(r):
            return x + 193 * r / limit

        for tick in ticks:
            f.line(
                pos(tick), 39, pos(tick), 225, mid if tick == 1 else grid, 1.0 if tick == 1 else 0.5
            )
            f.text(pos(tick), 32, f"{tick:g}", 9, black, "middle")
        for i, r in enumerate(rows):
            s, t = r["solo"], r["split"]
            v = t["elapsedMs"] / s["elapsedMs"]
            if j:
                v = t["accepted"] / s["accepted"] / v
            y = 50 + i * 16.5
            if j == 0:
                f.text(4, y + 3, f"{i + 1:02}", 9.3, black)
                f.text(39, y + 3, s["turns"], 9.3, black, "middle")
            f.line(pos(1), y, pos(v), y, navy, 1.3)
            f.dot(pos(v), y, 3.1, navy)
            f.text(
                pos(v) + (5 if v >= 1 else -5),
                y + 3,
                f"{v:.2f}",
                8.9,
                black,
                "start" if v >= 1 else "end",
            )
    f.line(0, 207, 502, 207, mid, 0.5)
    f.text(258, 240, "Split / single policy     (1 = equal)", 9.5, black, "middle")
    return f


def work():
    f = Chart("work", 117)
    for i in [0, 6, 12, 18, 24]:
        x = 148 + i * 13.5
        f.line(x, 7, x, 88, grid, 0.6)
        f.text(x, 102, i, 9.5, mid, "middle")
    for i, (p, t) in enumerate(
        [
            ("every1", "Review every slot"),
            ("event", "Review on change"),
            ("conditional", "Conditional plan"),
        ]
    ):
        a = row(p)
        assert a["won"] == a["n"] == 120 and a["moves"] == 24 * a["n"]
        n = a["plans"] // a["n"]
        y = 12 + i * 28
        f.text(138, y + 11, t, 10.6, black, "end")
        f.rect(148, y, n * 13.5, 15, navy)
        f.text(155 + n * 13.5, y + 11, n, 10.6, black)
    f.text(310, 116, "Planner calls per case", 9.4, black, "middle")
    return f


def plots():
    return {g.name: g for g in [pace(), sequence(), pairs(), work()]}
