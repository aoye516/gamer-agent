# Gamer Agent — Adapting the Task to the Model

[English paper](Gamer-Agent.pdf) · [中文论文](Gamer-Agent.zh-CN.pdf) · [Manuscript](manuscript.typ) · [中文原稿](manuscript.zh-CN.typ) · [Methods and scoring rules](method.md)

When a task gets harder, we usually ask how much stronger the model has to be. The main paper asks whether the task can be made simple enough for today's models instead, and makes two points. Breaking a goal into small, well-posed decisions lets a model with reasoning off, and in part a judgment-only model, handle most steps. Separating System 1 from System 2 then keeps the large model out of the steps that do not need it.

## Evidence and scope

| Main paper | Material | What can be checked here |
|---|---|---|
| §2.3 Moving between tasks | [Shared controller](../src/index.mjs) | Run all four public tasks through one runtime |
| §3.2 Receipts, §4.1 Review on change | [Cargo and relay](protocol.md) | Replay the examples and recompute 2,900 runs |
| §3.2 Conflict position | [Search across two tasks](../evaluation/interfaces.mjs) | Run 135,648 episodes against independent final predicates |
| §3.2 Option rows and experience | [Anonymous model scorecards](scorecards.json) | Recompute validity, reward counts, token use and paired intervals |
| §3.3 Reasoning off and Jev, §3.4 Question size | [Anonymous decision scores](delegation.json) | Recompute validity, plan following, agreement and medians |
| §4.2 Calls in live play | [Early turns and runs with Jev](delegation.json), [later campaign](timing.json) | Recompute calls per turn, shares and matched groups |
| §4.3 When the split does not pay | [Paired simulations](timing.json) | Recompute time per turn and orders per minute |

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

To rebuild everything, install [the rendering dependencies](requirements.txt) and run `python3 paper/build.py`. The main paper is written in [Typst](https://typst.app), which arrives as a Python package and needs no LaTeX installation. [report.typ](report.typ) holds the shared layout, [references.bib](references.bib) the bibliography, and the two manuscripts hold the text. Tables 5, 7, 8 and 9 read the released JSON directly.

| Text | Preferred font | Fallback on macOS |
|---|---|---|
| Latin | [TeX Gyre Pagella](https://www.gust.org.pl/projects/e-foundry/tex-gyre/pagella) | Palatino |
| Chinese | [Noto Serif CJK SC](https://github.com/notofonts/noto-cjk) | Songti SC |
| Figures | The same two faces as the text | The same |

Installed fonts are found automatically. Set GA_FONTS to a directory to add others. The checked-in PDFs use the preferred fonts, so a build with the fallbacks can break lines and pages differently. No build step downloads a font.

[adaptation.py](adaptation.py) draws all nine figures of the main paper in both languages. Each label is written there as an English and Chinese pair, and every plotted value comes from the released data. It also draws the episode diagram in [the architecture guide](../docs/architecture.md), in English only. The house style is hairlines, square corners and two hues. Rust stands for System 2, blue for System 1 or the revised tool, and everything else is ink or gray. [diagrams.py](diagrams.py) and [speed.py](speed.py) draw the timing supplement, which has its own small typesetter in [build.py](build.py). It uses Times New Roman from the system font directory or GA_FONTS, or ReportLab's Vera family. Editing an exported SVG has no lasting effect, because the next build overwrites it.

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
