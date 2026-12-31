"""Check the published aggregate arithmetic. No private data or dependencies needed."""

import json
from pathlib import Path
from statistics import mean

here = Path(__file__).resolve().parent
data = json.loads((here / "timing.json").read_text())
audit = json.loads((here.parent / "evaluation/field.json").read_text())
a, b = data["field"]


def per_turn(row):
    return row["elapsedMs"] / row["turns"] / 1000


def per_minute(row):
    return 60000 * row["accepted"] / row["elapsedMs"]


def summarize(rows):
    rows = list(rows)
    return {key: sum(r[key] for r in rows) for key in ("turns", "accepted", "elapsedMs")}


for group, published in zip(data["field"], audit["complete"], strict=True):
    for k in ("turns", "planner", "accepted", "refused", "reconsiderations"):
        assert group[k] == published[k]
    assert group["reopened"] == published["reopenedTurns"]
    assert abs(group["elapsedMs"] - sum(group["phaseTotalsMs"])) <= 6 * group["turns"]
    assert group["cdf"] == sorted(group["cdf"])
    assert len(group["cdf"]) == len(data["cutoffsSeconds"])
    assert group["cdf"][-1] <= group["gapCount"]
    print(
        "Planner called",
        group["planner"],
        "mean seconds/turn",
        round(per_turn(group), 2),
        "accepted/min",
        round(per_minute(group), 2),
    )
assert a["gapCount"] + b["gapCount"] == 4457
assert a["indexed"] + b["indexed"] == 93
assert [round(g["gapMs"]["p90"] / 1000, 2) for g in [a, b]] == [6.90, 12.76]
assert [round(g["gapMs"]["p50"] / 1000, 2) for g in [a, b]] == [4.28, 4.29]
assert [round(per_minute(g), 2) for g in [a, b]] == [4.75, 3.55]
strata = data["matchedCountsAndTotalMs"]
assert len(strata) == 31
assert sum(x[0] + y[0] for x, y in strata) == 99
assert sum(x[1] / x[0] < y[1] / y[0] for x, y in strata) == 26
print(
    "Equal-weight group means (s)",
    [round(mean(r[i][1] / r[i][0] for r in strata) / 1000, 2) for i in [0, 1]],
)

pairs = data["simulatorPairs"]
assert len(pairs) == 11
assert all(p["solo"]["turns"] == p["split"]["turns"] for p in pairs)
assert sum(per_turn(p["split"]) < per_turn(p["solo"]) for p in pairs) == 3
assert all(per_minute(p["split"]) < per_minute(p["solo"]) for p in pairs)
assert [p["thinking"] for p in pairs] == ["off"] * 10 + ["low"]
assert [
    (round(per_turn(pairs[-1][g]), 2), pairs[-1][g]["accepted"]) for g in ("solo", "split")
] == [(39.68, 332), (20.32, 83)]
print("Common-horizon pairs", len(pairs), "shorter split turns 3, higher split throughput 0")
for mode, expected in zip(
    ("solo", "integrated", "separate"),
    [(24, 27.62, 81, 7.33), (48, 19.88, 40, 2.52), (48, 22.85, 49, 2.68)],
):
    row = summarize(r for r in data["simulatorReference"] if r["path"] == mode)
    observed = row["turns"], round(per_turn(row), 2), row["accepted"], round(per_minute(row), 2)
    assert observed == expected
    print(mode, observed)

# Cross-check the archival comparison from published aggregates. An order here
# is a successful command record, not a count of officers or resulting effects.
history = json.loads((here / "historical.json").read_text())
live = history["cohorts"]
old, new = live["Harness"], live["Dual"]


def rate(r):
    return 60000 * r["orders"] / r["ms"]


def combine(blocks, aggregate):
    for key in (
        "n",
        "ms",
        "orders",
        "civic",
        "requests",
        "modelMs",
        "toolGapMs",
        "tools",
        "errors",
    ):
        if key in aggregate:
            assert sum(b[key] for b in blocks) == aggregate[key], key
    for key in ("gaps", "adjacent", "same"):
        for field in ("n", "totalMs"):
            assert sum(b[key][field] for b in blocks) == aggregate[key][field]


def standardized(counts, group):
    later = {n: (freq, ms) for n, freq, ms in history["control"]["Dual"]}
    assert len(counts) == len({n for n, _, _ in counts})
    assert sum(num for n, num, ms in counts) == group["n"]
    assert sum(ms for n, num, ms in counts) == group["ms"]
    assert sum(n * num for n, num, ms in counts) == group["orders"]
    n_later = sum(later[n][0] for n, _, _ in counts)
    elapsed = sum(num * later[n][1] / later[n][0] for n, num, _ in counts)
    return n_later, round(elapsed / group["n"] / 1000, 1)


for k, expected in {
    "PiA": (54, 295.2, 57, 0.21),
    "PiB": (3, 1025.6, 24, 0.47),
    "Harness": (20, 323.7, 144, 1.33),
    "Dual": (352, 216.9, 4822, 3.79),
}.items():
    r = live[k]
    assert (r["n"], round(r["ms"] / r["n"] / 1000, 1), r["orders"], round(rate(r), 2)) == expected
    assert r["same"]["n"] <= r["adjacent"]["n"] <= r["gaps"]["n"] < r["orders"]
    for label in ("same", "adjacent", "gaps"):
        v = r[label]["quantilesMs"]
        assert len(v) == 5 and sorted(v) == v and min(v) > 0
    print(k, expected)

for label, agg in [
    ("harnessBlocks", old),
    ("harnessHalves", old),
    ("dualBlocks", new),
    ("piHalves", live["PiA"]),
]:
    combine(history[label], agg)
    assert len({r["n"] for r in history[label]}) == 1
assert new["ms"] == a["elapsedMs"] + b["elapsedMs"]
assert new["orders"] == a["accepted"] + b["accepted"]
assert new["gaps"]["n"] == a["gapCount"] + b["gapCount"]
assert standardized(history["control"]["Dual"], new) == (352, 216.9)
assert standardized(history["control"]["Harness"], old) == (135, 193.9)
assert len(history["control"]["Harness"]) == 9
filtered = history["sensitivity"]["ready"]
assert filtered["n"] == 11 and filtered["user"] == 0
assert standardized(filtered["counts"], filtered)[1] == 194.6
assert round(filtered["adjacent"]["quantilesMs"][2] / 1000, 2) == 18.32
for group, counts, medians in [(old, [91, 34], [18.22, 18.24]), (new, [2994, 932], [4.17, 4.15])]:
    keys = ["adjacent", "same"]
    assert [group[k]["n"] for k in keys] == counts
    assert [round(group[k]["quantilesMs"][2] / 1000, 2) for k in keys] == medians
assert round(old["adjacent"]["quantilesMs"][2] / new["adjacent"]["quantilesMs"][2], 2) == 4.37
assert round(100 * old["toolGapMs"] / old["adjacent"]["totalMs"], 1) == 61.4
first, last = history["harnessHalves"]
assert [first["orders"], last["orders"]] == [81, 63]
assert [t["inputMedian"] for t in [first, last]] == [246785, 491952]
assert [round(rate(t), 2) for t in [first, last]] == [1.51, 1.16]
assert [round(t["modelMs"] / t["requests"] / 1000, 2) for t in [first, last]] == [8.49, 8.57]
no_user = history["sensitivity"]["noUser"]
assert first["user"] == 0 and last["user"] == 1 and no_user["n"] == 19
assert (
    round((no_user["orders"] - first["orders"]) * 60000 / (no_user["ms"] - first["ms"]), 2) == 1.26
)
measured = sum(t["calls"] for t in history["dualCalls"].values())
assert measured == 3149 and old["requests"] == 273
assert [round(old["requests"] / old["orders"], 2), round(measured / new["orders"], 2)] == [
    1.90,
    0.65,
]
print("Orders matched at 9 counts. Tool share 61.4%. Logged model steps/order 1.90 vs 0.65.")
