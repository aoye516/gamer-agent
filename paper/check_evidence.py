"""Auditable arithmetic from anonymous historical scorecards and the finite search grid."""

import json
from collections import Counter
from pathlib import Path
from random import Random
from statistics import mean, median

ROOT = Path(__file__).resolve().parent
DATA = json.loads((ROOT / "scorecards.json").read_text())
GRID = json.loads((ROOT.parent / "evaluation/interfaces.json").read_text())
DELEGATION = json.loads((ROOT / "delegation.json").read_text())
METHODS = ["whole", "indexed", "step"]


def table(name, data=DATA):
    spec = data[name]
    assert all(len(r) == len(spec["columns"]) for r in spec["rows"])
    return [dict(zip(spec["columns"], r)) for r in spec["rows"]]


def delegation(name):
    return table(name, DELEGATION)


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


def break_even(task):
    """Fields per query at which reporting the position and stepping cost the same."""
    a, b = "indexed", "step"
    fields = grid_mean(task, 4, a, "fields") - grid_mean(task, 4, b, "fields")
    return fields / (grid_mean(task, 4, b, "exchanges") - grid_mean(task, 4, a, "exchanges"))


def check_paper():
    """Figures derived for the main paper on top of the archived tables."""
    saved = {
        (t, n): 100 * (1 - grid_mean(t, n, "indexed", "exchanges") / grid_mean(t, n, "whole", "exchanges"))
        for t in ("roster", "pipeline")
        for n in (2, 3, 4)
    }
    assert [round(v, 1) for v in saved.values()] == [0.0, 12.1, 32.9, 14.5, 36.9, 58.1]
    assert [round(break_even(t), 2) for t in ("roster", "pipeline")] == [1.63, 1.89]
    # Share of best choices among sessions that were not cut off.
    whole = {arm: [r for r in by_history(arm) if not r["truncated"]] for arm in "DABC"}
    rates = [round(100 * sum(map(top, r)) / (16 * len(r)), 1) for r in whole.values()]
    assert rates == [33.9, 85.2, 86.9, 83.8]
    # Notes from 10 and 30 battles pooled, by reader and writer.
    pooled = {
        (who, by): tuple(map(sum, zip(*(reader(s, by, who) for s in ("domain10", "domain30")))))
        for who in ("ds", "glm")
        for by in ("ds", "glm")
    }
    assert list(pooled.values()) == [(5, 16), (5, 16), (2, 11), (2, 10)]
    orders = table("commands")
    means = [mean(r[k] for r in orders) for k in ("symbolTokens", "positionTokens")]
    assert [round(v) for v in means] == [520, 592]
    assert round((31 / 32) ** 24, 2) == 0.47
    print("PASS   Savings, break-even prices, complete sessions and pooled readers in the paper")


def check_delegation():
    """Small decisions, Jev and the calls to System 2."""
    trials = {}
    for r in delegation("frontTask"):
        trials.setdefault(r["arm"], []).append(r)
    summary = {}
    for arm, r in trials.items():
        now = [t["followed"] for t in r if t["followed"] is not None]
        assert len(r) == 60 and len(now) == 30
        summary[arm] = (sum(t["valid"] for t in r), sum(now), round(median(t["ms"] for t in r) / 1000, 1))
        print("front", arm, "valid/60, follow/30, median seconds", *summary[arm])
    assert summary["thinking"] == (59, 30, 32.3) and summary["feedback"] == (60, 27, 5.6)
    assert summary["steps3"] == (59, 29, 25.7)
    first = [t["calls"] == 1 for t in trials["feedback"]]
    assert (sum(first), len(first) - sum(first)) == (54, 6)
    opening = delegation("frontTaskFirstRound")
    assert [sum(t["valid"] for t in opening if t["arm"] == a) for a in ("thinking", "fast")] == [30, 18]

    for arm, expected in [("together", (1.3, 5.2, 108, 1, 8)), ("separate", (5.1, 9.0, 106, 22, 3))]:
        r = [t for t in delegation("granularity") if t["arm"] == arm]
        got = (round(mean(t["calls"] for t in r), 1), round(mean(t["ms"] for t in r) / 1000, 1))
        got += tuple(sum(t[k] for t in r) for k in ("orders", "undone", "ruleBreaks"))
        print("questions", arm, "calls, seconds, orders, undone, rule breaks", *got)
        assert len(r) == 36 and got == expected

    rows = delegation("jevOffline")
    n, same, sure, right, waits = [
        sum(r[k] for r in rows) for k in ("questions", "same", "confident", "confidentSame", "fastWaits")
    ]
    fast, jev = [sum(r[k] * r["questions"] for r in rows) / n / 1000 for k in ("fastMs", "jevMs")]
    print("Jev same", same, n, "confident", right, sure, "waits", waits, "seconds", round(fast, 2), round(jev, 2))
    assert (same, n, right, sure, waits) == (226, 276, 174, 185, 161)
    assert (round(fast, 2), round(jev, 2)) == (2.55, 0.61)
    daily = [r for r in rows if r["kind"] == "domestic_routine"]
    assert [sum(r[k] for r in daily) for k in ("same", "questions", "confidentSame", "confident")] == [84, 116, 65, 69]

    pairs, stops = delegation("jevPairs"), delegation("jevStops")
    old = DELEGATION["jevCombinedQuestion"]
    agreed = sum(r["sameChoice"] for r in pairs) + sum(r["jevDeclined"] for r in stops)
    print("escort same choice", sum(r["sameChoice"] for r in pairs), "of", len(pairs), "all", agreed, "stops", len(stops))
    assert (sum(r["sameChoice"] for r in pairs), len(pairs), agreed, len(stops)) == (87, 100, 91, 23)
    assert sum(r["jevDeclined"] for r in stops) == 4
    assert (round(100 * old["same"] / old["questions"]), round(100 * agreed / 123)) == (39, 74)

    live = delegation("live")
    total = {k: sum(r[k] for r in live) for k in live[0] if k not in ("run", "ending")}
    print("live", total)
    layers = ("rules", "jev", "fast", "system2")
    assert [total[k] for k in layers] == [240, 544, 1025, 7]
    assert [total[k + "Accepted"] for k in layers] == [67, 149, 434, 1]
    assert (total["turns"], total["system2Calls"], total["jevCalls"]) == (110, 120, 1779)

    early = delegation("earlyTurns")
    calls = sum(r["system2Calls"] for r in early)
    share = sum(r["system2Ms"] for r in early) / sum(r["turnMs"] for r in early)
    print("early turns", len(early), "calls", calls, "share", round(100 * share, 1), "commands", sum(r["commands"] for r in early))
    assert (len(early), calls, round(100 * share, 1), sum(r["commands"] for r in early)) == (25, 202, 67.5, 611)
    assert [round(median(r[k] for r in early) / 1000) for k in ("system2Ms", "turnMs")] == [322, 603]
    print("PASS   Delegated decisions, Jev and System 2 calls")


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
    check_paper()
    check_delegation()


if __name__ == "__main__":
    main()
