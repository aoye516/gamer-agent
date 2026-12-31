# Gamer Agent · technical report

[Read the PDF](Gamer-Agent.pdf) · [Manuscript](manuscript.md) · [Protocol](protocol.md) · [Aggregate data](../evaluation/summary.json) · [Case-level data](../evaluation/cases.jsonl)

The public experiment contains deterministic controller decisions. It isolates observation quality and authority. The only deployment evidence is a grouped historical audit. Its raw records and game integration are private. It does not serve as a benchmark for the extracted runtime.

## Reproduce

From the repository root, use Node.js 22 or newer.

```sh
npm test
npm run demo
npm run verify
npm run evaluate
```

The verifier generates results in memory and checks every row, an independent formula for each group, a calendar optimization certificate and the arithmetic of the field table. To regenerate the synthetic data in another location, send stdout from `node evaluation/run.mjs --jsonl` or `node evaluation/run.mjs --json` to a file. The order is deterministic. Units of analysis and exclusions appear in the protocol.

- [Grid](../evaluation/grid.mjs) defines the 2,900 executions.
- [Oracle](oracle.mjs) computes counts from the interval rounding and information partition formulas.
- [Calendar](../evaluation/calendar.mjs) and [witnesses](../evaluation/frontier.json) provide a post-protocol comparison for all planning budgets. It is an analytical extension outside the 2,900 runs.
- [Historical summary](../evaluation/field.json) is aggregated by turn using the [read-only SQL audit](../evaluation/audit.sql). A refusal is an action not accepted by the tool. No troop, character, strategy, account or timestamp records are included.

## Data dictionary

Every row in cases.jsonl identifies a study, policy, observation lag and environment parameters. In cargo, c is first capacity, g is extra demand and k is actual first load. In relay, home is the regular destination, s is the first emergency slot and d is duration. Lag zero means timely observation. A binary won indicates exact success. Errors count missing boxes or misrouted packets. Excess counts overdelivery. FailedReturn flags a misrouted packet in the first ordinary slot after rescue. Plans and moves count planner invocations and environment actions respectively. The summary uses sums across rows within one policy and lag group.

## Figure sources

The PDF and SVGs are checked in. Rebuilding is optional. Use Python 3.12 with the packages in [requirements.txt](requirements.txt). The build reads the Markdown manuscript, the case summaries, the calendar certificate and the field counts. Vector graphics are drawn directly. A system Times New Roman family is used if available at the configured font path. Otherwise the build uses ReportLab's bundled Vera family. Font metrics can affect pagination. The original typesetting uses macOS system fonts.

```sh
python3 paper/build.py
python3 docs/animate.py
```

The second command additionally runs the deterministic JavaScript examples through Node. It produces the three GIFs from their traces. Illustration timing is editorial. It does not encode model latency.

## Status

Technical preprint for review. No peer review or venue acceptance is implied. A venue submission requires author details, contribution and disclosure statements, appropriate permissions and venue-specific formatting. No attempt was made to measure language-model learning or wall-clock acceleration.
