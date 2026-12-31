# Gamer Agent — Measuring Execution Speed with Two Decision Systems

[Four-page paper](Gamer-Agent.pdf) · [Manuscript](manuscript.md) · [Timing data](timing.json)

We measure the time between commands, the duration of a full turn and the number of accepted commands per minute. These answer different questions. The paper concerns execution speed and planning frequency. It makes no claim about skill acquisition or transfer.

## Evidence

| Section | Material | Reproducible here |
|---|---|---|
| Live operation | 352 complete turns in one historical campaign | Aggregates, rates and stratified check |
| Single-policy comparison | 11 paired simulator runs and a separate ten-run archive | Per-run timings, counts, ratios and plots |
| Fixed workload | 24-slot relay with a known score | Every case, every controller and a separate calendar bound |

The first two sources come from pre-extraction systems. The metrics describe those archived runs. The current public runtime executes the fixed-workload study. The live recordings, individual commands, model messages and private adapter are excluded. No new model requests were made for this report.

## Check and rebuild

Run from the repository root. The timing check uses Python 3.10+ and the standard library. The offline controller check uses Node.js 22+.

```sh
python3 paper/check_timing.py
npm run verify
```

To regenerate the PDF and its four vector figures, install [the rendering dependencies](requirements.txt) and run `python3 paper/build.py`. The typesetter uses a Times New Roman family if available in the system font directory or the directory passed through GA_FONTS. The portable fallback is ReportLab's bundled Vera family. The current [figure code](speed.py) reads the released numbers directly.

## Definitions for the timing archive

- **Field.** Records use the same complete-turn inclusion rule as the [historical SQL audit](../evaluation/audit.sql). Both groups used the two-system controller. Group by the presence of at least one planner request in that turn. Total turn time includes the action and settlement phases. Mid-turn review time is included in planning and removed from the action phase. Millisecond phase totals can differ from the turn timer by up to six milliseconds per turn.
- **Intervals.** Take the difference of adjacent logged command timestamps only when both orders were accepted in the same turn. Never bridge a refusal. Each eligible pair has unit weight. Quantiles use linear interpolation at index (n − 1)p in the sorted series. The ordered cdf counts use the thresholds in cutoffsSeconds. A gap is a measure of cadence, not a model response time. Video indexes were used to locate events, not to time individual operations.
- **Checks.** Each matchedCountsAndTotalMs row contains the turn count and elapsed milliseconds in each arm of one stratum. Arm order is no planner, planner called. Strata share a recording run and identical attempted-command count. We retained strata with both arms and weighted each stratum equally. Workload is endogenous, so the check is descriptive.
- **Simulator pairs.** We retained the earlier matched set. Within each pair the game build, controller revision, initial setup, game seed and planning effort agree. The seed controls the environment only. We sum elapsed turn times and accepted orders over the shorter common horizon. Each pair contributes one row to Figure 3. Block IDs distinguish configurations. The first ten pairs use off for both roles. Pair 11 uses low for the single policy and split planner, and off for execution.
- **Separate archive.** The single-policy comparison uses two 12-turn runs. In the other two groups, each of two initial seeds was run with two execution settings. Inline confirmation combines selection and confirmation in one operation. Separate confirmation uses an additional tool. Rates divide aggregate counts by aggregate recorded minutes. Model identifiers reproduce the historical logging labels.
- **Scope.** The timing checker validates arithmetic from grouped data. Raw observations are private. Orders can bundle different amounts of work. Model settings, tactical choices and task difficulty can all affect throughput.

## Supplementary mechanisms

[Original protocol](protocol.md) · [All 2,900 controller runs](../evaluation/cases.jsonl) · [Aggregate results](../evaluation/summary.json) · [Independent formulas](oracle.mjs) · [Calendar witnesses](../evaluation/frontier.json)

The earlier two-environment protocol is preserved separately from the timing analysis. Its cargo example illustrates receipt handling. Only the relay supports the fixed-workload comparison in the paper. See [the calendar algorithm](../evaluation/calendar.mjs) for Appendix A. The 2,900 runs are deterministic controller executions, not language-model calls.
