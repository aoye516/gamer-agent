"""Paper figures. Each chart uses aggregate measurements or deterministic replays."""

import json

from figures import HERE, Chart
from diagrams import control, traces, schedule, Diagram, EXEC, PLAN, STATE, NOTE, INK

history = json.loads((HERE / "historical.json").read_text())

data = json.loads((HERE / "timing.json").read_text())
black, grid, mid = "#191919", "#d7d7d7", "#666666"
navy, sky, light = "#16467c", "#91bcdf", "#eff5fa"


def pace():
    f = Chart("pace", 186)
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
        f.text((start + end) / 2, 38, title, 11, black, "middle", True)

        def y(value):
            return 155 - 101 * value / ticks[-1]

        for tick in ticks:
            f.line(start, y(tick), end, y(tick), grid, 0.6)
            f.text(start - 6, y(tick) + 3.5, tick, 10, mid, "end")
        for j, p in enumerate(["p50", "p90"]):
            center = start + 54 + j * 106
            f.text(center, 174, ["Median", "90th percentile"][j], 10.3, black, "middle")
            for g, fill in enumerate([navy, sky]):
                value = fields[g][key][p] / 1000
                x = center - 43 + 44 * g
                f.rect(x, y(value), 41, 155 - y(value), fill)
                f.text(
                    x + 20.5,
                    y(value) - 5,
                    format(value, ".1f" if panel else ".2f"),
                    10,
                    black,
                    "middle",
                )
        f.line(start, 155, end, 155, black, 0.75)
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
            hue = EXEC[1] if (v < 1 if j == 0 else v > 1) else navy
            f.line(pos(1), y, pos(v), y, hue, 1.4)
            f.dot(pos(v), y, 3.1, hue)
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


def history_plot():
    """Quantiles for adjacent routine receipts and turn means at equal order counts."""
    f = Diagram("comparison", 214)
    f.label(121, 11, "(a) Routine command gaps", 11.4, True)
    f.label(388, 11, "(b) Turn duration by workload", 11.4, True)
    f.line(251, 2, 251, 189, grid, 0.7)
    for x, s, c in [(119, "Harness", PLAN), (269, "Two systems", EXEC)]:
        f.rect(x, 24, 15, 9, c[1], 1)
        f.text(x + 21, 32, s, 10.5, INK)
    # Same time scale for both distributions. Absolute values in seconds.
    for j, (name, kind) in enumerate(
        [("All routine pairs", "adjacent"), ("Same kind twice", "same")]
    ):
        y = 52 + j * 64
        f.text(4, y, name, 10.1, INK, bold=True)
        for i, (group, hue) in enumerate([("Harness", PLAN), ("Dual", EXEC)]):
            v = history["cohorts"][group][kind]
            yy = y + 15 + i * 19
            a, b, m, d, e = [5 + 7 * t / 1000 for t in v["quantilesMs"]]
            f.line(a, yy, e, yy, hue[1], 1.3)
            for t in [a, e]:
                f.line(t, yy - 3.5, t, yy + 3.5, hue[1], 0.9)
            f.rect(b, yy - 5, d - b, 10, hue[1], 0.3)
            f.rect(b + 0.7, yy - 4.3, d - b - 1.4, 8.6, hue[0], 0.2)
            f.line(m, yy - 5, m, yy + 5, hue[1], 1.8)
            f.text(e + 6, yy + 3.5, f"{v['quantilesMs'][2] / 1000:.2f} s", 10.2, hue[1], bold=True)
    for t in range(0, 31, 5):
        x = 5 + 7 * t
        f.line(x, 166, x, 170, NOTE, 0.7)
        f.label(x, 182, t, 9.3, False, NOTE)
    f.line(5, 166, 215, 166, NOTE, 0.8)
    f.label(115, 203, "Seconds between receipts", 10.1)
    # No line interpolation between workload levels.
    bins = {
        g: {n: ms / num / 1000 for n, num, ms in vals} for g, vals in history["control"].items()
    }

    def ordinate(n):
        return 166 - 118 * (n - 120) / 310

    for s in [150, 200, 250, 300, 350, 400]:
        y = ordinate(s)
        f.line(291, y, 503, y, grid, 0.6)
        f.text(285, y + 3.2, s, 9.4, NOTE, "end")
    for j, n in enumerate(sorted(bins["Harness"])):
        x = 303 + j * 23.8
        a = ordinate(bins["Harness"][n])
        b = ordinate(bins["Dual"][n])
        f.line(x, a, x, b, "#A5ACB7", 1.5)
        f.rect(x - 3.45, a - 3.45, 6.9, 6.9, PLAN[1], 0.4)
        f.dot(x, b, 3.7, EXEC[1])
        f.label(x, 182, n, 9.5, False, NOTE)
    f.line(291, 166, 503, 166, NOTE, 0.8)
    f.text(263, 48, "s", 9.5, NOTE)
    f.label(392, 203, "Orders in a turn", 10.1)
    return f


def drift():
    f = Diagram("longitudinal", 178)
    for j, (label, values, high, ticks, color) in enumerate(
        [
            (
                "(a) Input tokens",
                [r["inputMedian"] / 1000 for r in history["harnessBlocks"]],
                650,
                [0, 200, 400, 600],
                STATE,
            ),
            (
                "(b) Harness",
                [60000 * r["orders"] / r["ms"] for r in history["harnessBlocks"]],
                4.6,
                [0, 1, 2, 3, 4],
                PLAN,
            ),
            (
                "(c) Two systems",
                [60000 * r["orders"] / r["ms"] for r in history["dualBlocks"]],
                4.6,
                [0, 1, 2, 3, 4],
                EXEC,
            ),
        ]
    ):
        start = 28 + j * 170
        f.label(start + 62, 12, label, 11.2, True)
        f.label(
            start + 62,
            29,
            "Harness, thousands" if j == 0 else "Orders per minute",
            10.1,
            False,
            NOTE,
        )

        def y(v):
            return 136 - 91 * v / high

        for v in ticks:
            f.line(start, y(v), start + 135, y(v), grid, 0.6)
            f.text(start - 5, y(v) + 3.5, v, 9.1, NOTE, "end")
        xs = [start + 16 + i * 34 for i in range(4)]
        for x, val in zip(xs, values):
            f.rect(x - 11.4, y(val), 22.8, 136 - y(val), color[0])
            f.line(x - 11.4, y(val), x + 11.4, y(val), color[1], 1.8)
            f.label(x, y(val) - 5, format(val, ".0f" if j == 0 else ".2f"), 9.6, True, color[1])
        for i, x in enumerate(xs):
            f.label(x, 150, str(i + 1), 9.5)
        f.line(start, 136, start + 135, 136, NOTE, 0.8)
        f.label(start + 66, 170, "5-turn blocks" if j < 2 else "88-turn blocks", 9.9, False, NOTE)
    return f


def breakdown():
    f = Diagram("clock", 68)
    old = history["cohorts"]["Harness"]
    new = history["cohorts"]["Dual"]
    mean_ms = old["adjacent"]["totalMs"] / old["adjacent"]["n"]
    first = mean_ms - old["toolGapMs"] / old["adjacent"]["n"]
    current = new["adjacent"]["totalMs"] / new["adjacent"]["n"]
    a = 95
    b = a + 365 * first / mean_ms
    c = a + 365
    f.text(0, 18, "Harness", 11, INK, bold=True)
    f.box(a, 1, b - a, 26, STATE, f"To next call   {first / 1000:.2f} s", size=10.2, solid=False)
    f.box(
        b,
        1,
        c - b,
        26,
        PLAN,
        f"Tool call to receipt   {(mean_ms - first) / 1000:.2f} s",
        size=10.6,
        solid=False,
    )
    f.text(508, 18, f"{mean_ms / 1000:.2f} s", 10.4, INK, "end", True)
    f.text(0, 53, "Two systems", 11, INK, bold=True)
    w = 365 * current / mean_ms
    f.box(a, 36, w, 26, EXEC, f"{current / 1000:.2f} s", size=10.6)
    f.text(a + w + 8, 53, "Only the total interval is available.", 10.4, NOTE)
    return f


def plots():
    return {
        g.name: g
        for g in [
            control(),
            traces(),
            schedule(),
            history_plot(),
            breakdown(),
            drift(),
            pace(),
            pairs(),
        ]
    }
