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
