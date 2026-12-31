# Gamer Agent — Adapting the Task to the Model

[English paper](Gamer-Agent.pdf) · [中文论文](Gamer-Agent.zh-CN.pdf) · [Manuscript](manuscript.md) · [中文原稿](manuscript.zh-CN.md) · [Methods and proposed upgrade study](method.md)

Can a tool make a complex decision easier without lowering the standard for success? The main paper separates interface design, experience, planning frequency and field performance. Model upgrades are a hypothesis for a future paired test.

## Evidence and scope

| Main paper | Material | What can be checked here |
|---|---|---|
| §1 Controller | [Cargo and relay](protocol.md) | Replay the examples and recompute 2,900 runs |
| §2 Interface | [Search across two tasks](../evaluation/interfaces.mjs) | Run 135,648 episodes against independent final predicates |
| §3 Commands and notes | [Anonymous model scorecards](scorecards.json) | Recompute validity, reward counts, token use and paired intervals |
| §4 Delivery speed | [Timing supplement](Timing-Report.pdf) | Compare three earlier single-agent sessions, a later deployment and paired simulations |
| §5 Change of model or task | [Transfer cases](method.md) | Regroup logged outcomes by reader and effort. The four-cell upgrade study is proposed |

The historical sources predate the public release. No model requests were made to prepare this report. The published scorecards omit raw messages, personal data, recordings and private adapters. They support arithmetic checks. Only the deterministic mechanisms can be rerun end to end here.

## Check and rebuild

Run from the repository root with Node.js 22+ and Python 3.10+.

```sh
npm test
npm run demo
npm run verify
node evaluation/interfaces.mjs --runtime
python3 paper/check_evidence.py
python3 paper/check_timing.py
```

The checks need no model access. The fast verifier enumerates all menus through the search protocol. The longer command uses the same proposer and checker through the public runtime. The [scorecard definitions](method.md) specify which costs, missing responses and repeated cases are included.

To regenerate the English paper, timing report and vector figures, install [the rendering dependencies](requirements.txt) and run `python3 paper/build.py`. The typesetter uses Times New Roman in the system font directory or GA_FONTS if present. The portable fallback is ReportLab's Vera family. Figures are drawn by [adaptation.py](adaptation.py), [diagrams.py](diagrams.py) and [speed.py](speed.py). Run `node docs/traces.mjs` for Figure 2.

To also render the Chinese edition, install `fonttools==4.61.1` and set GA_CJK to a local [Noto Serif SC variable TTF](https://github.com/google/fonts/tree/main/ofl/notoserifsc). Run the same build. The checked-in edition uses source font SHA-256 `050080d9255a86808f2945bffac582b31ef32bc36411ce29563b4961670c66f9`. The typesetter subsets the font and uses the [Chinese figure labels](labels.zh-CN.json). No build step downloads a font.

## Timing supplement

[Measuring Execution Speed with Two Decision Systems](Timing-Report.pdf) · [Editable report](timing-report.md) · [Timing data](timing.json) · [Earlier live baselines](historical.json)

The figure and table numbers in the following sections refer to the five-page timing supplement.

## Reconstructing the earlier live baselines

The comparison is retrospective. We looked for single-conversation sessions with dated game transitions, timestamped tool results and identifiable commands. We recovered three. We counted a running log and its later checkpoint only once. No game state, prompt, identifier or player message is included in the public data.

| Series | Clock and inclusion | What the observations support |
|---|---|---|
| Pi A | 68 advances, omit the first boundary and 13 multi-turn advances | 54 single-turn intervals with few actions |
| Pi B | Four dated single-turn advances | Three intervals, too few for a stable estimate |
| Harness | 21 dated advances, all single-turn | 20 consecutive intervals, 273 model steps and 285 tool results |
| Two systems | 352 complete turns, timed through settlement | 4,822 accepted orders across multiple game stages |

The early sessions logged a DeepSeek V4.1 Flash model identifier. The later campaign used a different host configuration and changed during play. These are successive deployments, with no randomization or identical starting positions. All timing comparisons include the game interface. The paper uses the largest earlier series by **number of successful orders** for the detailed analysis. Both Pi sessions remain in Table 1.

**Boundaries.** In each earlier session, use the time between successive positive advance receipts when the latter advances exactly one date step. Check the calendar increment and that the previous end date equals the next start date. A zero advance contributes elapsed time within the interval. A multi-turn advance resets the clock. Exclude time before the first dated advance and after the last. A date may change before all dialogs clear. Restricting Harness to both endpoints ready and no user-role message retains 11 intervals. The median routine gap is 18.32 seconds. Mean turn length is 304.2 seconds versus 194.6 after standardizing the later campaign to those 11 order counts.

**Orders.** In earlier logs, require a successful non-preview gameplay tool result with submission or commitment recorded, no tool error and no explicit refusal. Count operational commands such as local orders, deployments, movement, recruitment and trade. Omit separate dialog acknowledgments, guidance prompts, reads and clock advances. A command can affect multiple characters. In the later archive use the accepted flag. The two catalogs differ, which is why Figure 4 also restricts comparisons to common operations. The six common routine kinds are recruitment, training, commerce, farming, fortification and patrol. For each pair of adjacent successful orders in the same turn, subtract timestamps. A failed order breaks adjacency. Inspections can take time between orders. The routine subset requires two routine orders. The narrower subset requires the same kind twice. Timestamps mark earlier tool results and later logged orders, respectively.

**Elapsed time.** Harness timestamps matched the native log for all 329 tool results in the display archive, including entries outside the study window. Pair each second tool call with its own result by ID. Across 91 routine pairs the calls occupied 1,122,130 of 1,828,425 ms. Figure 5 uses means so the two components add. The corresponding later call starts are unavailable. The 4.37 ratio uses the unrounded medians in Figure 4.

**Workload.** In [historical.json](historical.json), each control row gives order count, number of turns and total milliseconds. For each shared count, take the later mean and weight it by the fraction of earlier turns with that count. All 20 Harness turns have overlap. There are 135 later observations at those counts. Grouping on a policy outcome can introduce bias. This check does not identify a causal effect.

**Activity over time.** Blocks are consecutive quarters of the included turns in each series. Input size adds prompt and cache-read tokens before taking the median. A Harness model step ends at the assistant reply, before tool execution. One later display interval includes a user-role message. Omitting it leaves nine turns in the second half. The later runtime counts model wrapper calls across planning (426), execution (2,442), events (258) and review (23). These are different logging boundaries. Neither count is a network request audit. No quality label can be inferred from throughput alone.

**Aggregate format.** Durations use milliseconds. The three interval series are all successful adjacent orders, adjacent routine orders and same-kind routine repeats. The five quantiles are p10, p25, p50, p75 and p90. The checker recomputes means and rates, validates all split totals and tests the reported quantile ratios. The underlying record selection and quantiles require the private archives.

## Definitions for the timing archive

- **Field.** Records use the same complete-turn inclusion rule as the [historical SQL audit](../evaluation/audit.sql). Both groups used the two-system controller. Group by the presence of at least one planner request in that turn. Total turn time includes the action and settlement phases. Mid-turn review time is included in planning and removed from the action phase. Millisecond phase totals can differ from the turn timer by up to six milliseconds per turn.
- **Intervals.** Take the difference of adjacent logged command timestamps only when both orders were accepted in the same turn. Never bridge a refusal. Each eligible pair has unit weight. Quantiles use linear interpolation at index (n − 1)p in the sorted series. The ordered cdf counts use the thresholds in cutoffsSeconds. A gap is a measure of cadence, not a model response time. Video indexes were used to locate events, not to time individual operations.
- **Checks.** Each matchedCountsAndTotalMs row contains the turn count and elapsed milliseconds in each arm of one stratum. Arm order is no planner, planner called. Strata share a recording run and identical attempted-command count. We retained strata with both arms and weighted each stratum equally. Workload is endogenous, so the check is descriptive.
- **Simulator pairs.** We retained the earlier matched set. Within each pair the game build, controller revision, initial setup, game seed and planning effort agree. The seed controls the environment only. We sum elapsed turn times and accepted orders over the shorter common horizon. Each pair contributes one row to Figure 8. Block IDs distinguish configurations. The first ten pairs use off for both roles. Pair 11 uses low for the single policy and split planner, and off for execution.
- **Separate archive.** The single-policy comparison uses two 12-turn runs. In the other two groups, each of two initial seeds was run with two execution settings. Inline confirmation combines selection and confirmation in one operation. Separate confirmation uses an additional tool. Rates divide aggregate counts by aggregate recorded minutes. Model identifiers reproduce the historical logging labels.
- **Scope.** The timing checker validates arithmetic from grouped data. Raw observations are private. Orders can bundle different amounts of work. Model settings, tactical choices and task difficulty can all affect throughput.

## Supplementary mechanisms

[Original protocol](protocol.md) · [All 2,900 controller runs](../evaluation/cases.jsonl) · [Aggregate results](../evaluation/summary.json) · [Independent formulas](oracle.mjs) · [Calendar witnesses](../evaluation/frontier.json)

The earlier two-environment protocol is preserved separately from the timing analysis. Its cargo example illustrates receipt handling. Only the relay supports the fixed-workload comparison in the paper. See [the calendar algorithm](../evaluation/calendar.mjs) for Appendix A. The 2,900 runs are deterministic controller executions, not language-model calls.
