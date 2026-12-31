"""Auditable arithmetic from anonymous historical scorecards and the finite search grid."""

import json
from collections import Counter
from pathlib import Path
from random import Random
from statistics import mean, median

ROOT = Path(__file__).resolve().parent
DATA = json.loads((ROOT / "scorecards.json").read_text())
GRID = json.loads((ROOT.parent / "evaluation/interfaces.json").read_text())
METHODS = ["whole", "indexed", "step"]


def table(name):
    spec = DATA[name]
    assert all(len(r) == len(spec["columns"]) for r in spec["rows"])
    return [dict(zip(spec["columns"], r)) for r in spec["rows"]]


def grid_mean(task, n, method, metric, strata=("first", "later")):
    rows = [r for r in GRID if r["task"] == task and r["n"] == n and r["stratum"] in strata]
    return sum(x[method][metric] for x in rows) / sum(x["cases"] for x in rows)


def by_history(arm):
    return sorted([r for r in table("review") if r["arm"] == arm], key=lambda x: x["history"])


def top(row):
    return row["answers"].count("2")


def areas(arm):
    rows = by_history(arm)
    return [sum(r["answers"][i : i + 2].count("2") for r in rows) for i in range(0, 16, 2)]


def reader(source, writer, model):
    entries = [
        r
        for r in table("readers")
        if (r["source"], r["writer"], r["reader"]) == (source, writer, model)
    ]
    assert sorted(r["case"] for r in entries) == list(range(1, 9))
    return sum(r["answer"] == 2 for r in entries), sum(r["answer"] != 0 for r in entries)


def interval(values):
    # Resample a complete history pair, preserving all 16 within-history questions.
    rng = Random(913)
    estimates = sorted(sum(rng.choices(values, k=len(values))) for _ in range(20_000))
    return tuple(100 * estimates[i] / (16 * len(values)) for i in (499, 19499))


def main():
    assert len(GRID) == 18
    for task in ["roster", "pipeline"]:
        for n in [2, 3, 4]:
            cases = [r for r in GRID if r["task"] == task and r["n"] == n]
            assert sum(r["cases"] for r in cases) == 12**n
            for r in cases:
                whole, idx, step = (r[m] for m in METHODS)
                assert idx["exchanges"] <= whole["exchanges"]
                assert step["checks"] <= idx["checks"] <= whole["checks"]
                assert step["exchanges"] == step["fields"] == step["checks"]
                assert all(t["fields"] == n * t["exchanges"] for t in [whole, idx])
                if r["stratum"] == "first":
                    assert whole == idx and whole["exchanges"] == r["cases"]
                    assert step["exchanges"] == n * r["cases"]
            print(
                task, n, "solvable", sum(r["cases"] for r in cases if r["stratum"] != "infeasible")
            )
            for m in METHODS:
                print(
                    " ",
                    m,
                    *[
                        round(grid_mean(task, n, m, x), 3)
                        for x in ["fields", "exchanges", "checks"]
                    ],
                )

    e = table("commands")
    assert len(e) == 24 and len({(r["case"], r["notes"]) for r in e}) == 24
    for k in ["symbols", "positions"]:
        assert all(r[k] in (0, 1, 2) for r in e)
        print(k, "top/valid", sum(r[k] == 2 for r in e), sum(r[k] > 0 for r in e))
    assert sum(r["symbols"] > 0 for r in e) == 1 and all(r["positions"] == 1 for r in e)
    assert all(r["symbols"] != 2 for r in e)

    assert len(table("review")) == 96
    totals = {}
    for arm, expected in zip("DABC", [(130, 384, 0), (327, 384, 0), (292, 336, 3), (268, 320, 4)]):
        r = by_history(arm)
        assert [q["history"] for q in r] == list(range(1, 25))
        assert all(len(q["answers"]) == 16 and not set(q["answers"]) - set("012") for q in r)
        hits, valid, stops = (
            sum(map(top, r)),
            sum(16 - q["answers"].count("0") for q in r),
            sum(q["truncated"] for q in r),
        )
        assert (hits, valid, stops) == expected
        prep = sum(q["reviewTokens"] for q in r)
        run = sum(q["actionTokens"] for q in r)
        totals[arm] = (hits, prep, run)
        print(
            arm,
            "top/valid/truncated",
            hits,
            valid,
            stops,
            "top by area",
            areas(arm),
            "mean preparation/action/total tokens",
            round(prep / 24, 2),
            round(run / 24, 2),
            round((prep + run) / 24, 2),
        )
    for left, right in [("C", "B"), ("A", "D")]:
        pairs = list(zip(by_history(left), by_history(right)))
        diff = [top(a) - top(b) for a, b in pairs]
        print(
            left,
            right,
            "history wins/ties/losses",
            sum(i > 0 for i in diff),
            sum(i == 0 for i in diff),
            sum(i < 0 for i in diff),
            "median extra",
            median(diff),
            "pp",
            round(mean(diff) * 100 / 16, 2),
            "95% percentile interval",
            [round(i, 2) for i in interval(diff)],
        )
        flips = Counter(
            (x == "2", y == "2") for a, b in pairs for x, y in zip(a["answers"], b["answers"])
        )
        print("newly best / no longer best", flips[True, False], flips[False, True])
    hits, prep, run = totals["A"]
    base, _, cold = totals["D"]
    for uses in [1, 2, 4]:
        print(
            "uses",
            uses,
            "tokens / top choice",
            round((prep / uses + run) / hits, 2),
            "baseline",
            round(cold / base, 2),
        )

    assert len(table("readers")) == 96
    for m, other in [("ds", "glm"), ("glm", "ds")]:
        print("reader", m, "top/valid")
        for s, w in [
            ("cold", "none"),
            ("old10", m),
            ("domain10", m),
            ("domain10", other),
            ("domain30", m),
            ("domain30", other),
        ]:
            print(s, w, reader(s, w, m))
    assert len(table("transfer")) == 42
    for level in ("off", "low"):
        r = [x for x in table("transfer") if x["effort"] == level]
        assert len(r) == len({(q["task"], q["trial"]) for q in r}) == 21
        feasible = [q for q in r if q["task"] != "scarce"]
        assert len(feasible) == 18
        print(level, "all achievable", Counter((q["baseline"], q["notes"]) for q in feasible))
        print(
            "all 21 mean execution seconds",
            *[round(mean(q[k] for q in r) / 1000, 2) for k in ("baselineMs", "notesMs")],
        )
    print("PASS   Interface arithmetic and archived scorecards")


if __name__ == "__main__":
    main()
