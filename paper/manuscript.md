# Gamer Agent

## Adapting the Task to the Model

Gamer Agent Project

### Abstract

When a task gets harder, we often ask how much stronger the model must become. Can we make the task simple enough for the model we have today?

We adapt the task to the model while keeping the goal and acceptance test fixed. We expose missing facts, split difficult commands into small choices and reuse lessons from prior attempts. A planner sets the scope for a cheaper executor. In two finite tasks, identifying the first conflict reduced submissions with identical solutions. In a relay, planning at transitions cut planner calls from 24 to 3. In archived model trials, one interface change made 24 of 24 commands executable, yet none was optimal. In a separate study, notes improved decisions in all 24 histories at greater initial cost. We propose a test of whether these gains survive a model upgrade.

![Controller and developer-assisted improvement between runs](figures/adaptation.svg)

*Figure 1. One controller, different task adapters. A developer uses the trace to refine the interface or test a lesson, which a model can draft. The original acceptance test stays in place.*

<!-- page -->

# 1.   What still requires a planner?

System 2 sets a goal, a success criterion and the scope for action. System 1 reads the same plan and the latest receipt. A local choice may need only a classifier. If the plan is in doubt, System 1 requests review before acting [1, 2].

![A shipment and an interrupted relay](figures/sequence.svg)

*Figure 2. Top, the tool reports a partial load. The executor can correct the quantity. Bottom, the executor asks to change the destination. The planner records what was paused and when to restore it.*

## Two orders, five boxes

An order for four boxes loads only two. To deliver exactly five, subtracting the order leaves one more to send. Subtracting the load leaves three. The arithmetic is equally simple. Only the second calculation uses the fact that matters.

Across 140 combinations of capacity, contract and first load, the order ledger succeeded 28 times. Receipts and an independent manifest each succeeded 140 times. Every run used two shipments and one plan.

## One plan, 24 deliveries

An alarm changes the required destination for one to three slots. The opening destination appears once. All 120 schedules require one delivery in each of 24 slots.

![Three ways to schedule planning under the same alarm](figures/work.svg)

*Figure 3. Green marks are deliveries. Orange marks are planner calls. All three policies serve every slot with timely observations. A conditional plan authorizes the executor to switch and return.*

Review at transitions saves 21 calls. A fixed three-call calendar with one destination per plan covers at most two cases, since both later calls must match the alarm edges. Delaying the signal by one slot defeats all three policies. These tests use deterministic controllers.

<!-- page -->

# 2.   Make the next decision smaller

Each shift offers two workers. No worker may serve twice. If the first two shifts both select A, changing the last two cannot help. An interface can expose this fact without telling the agent whom to choose.

![One assignment using three different validation protocols](figures/prefix.svg)

*Figure 4. The menus are in shift order. Red marks a rejected proposal. All three searches return ACBD. A conflict at shift two rules out four assignments beginning with AA, three still untried.*

Now connect data converters from type 0 to type 1. Each stage offers two of four binary type mappings. A type mismatch also invalidates every continuation. The task changes, but the search and the meaning of a conflict carry over.

## What changes when the tool replies differently?

A fixed proposer tries the left option first and backtracks. Whole submits a complete assignment for a yes or no answer. Indexed also receives the first failing position. Step checks one choice at a time and retains verified prefixes. One field is one binary choice. One query is one exchange with the checker.

![Mean proposed fields and queries under identical search order](figures/tradeoff.svg)

*Figure 5. Means over all solvable four-step inputs, 15,264 schedules and 8,224 converter chains. Each task has 12 ordered pairs per step. All option orders are included. The two columns use different scales.*

At depths two to four, all methods agreed with an independent enumerator on 45,216 inputs, including infeasible ones. Indexed skips only failed trials under any fixed option order. The argument holds if a stronger model supplies a better order. The gain vanishes when the first proposal succeeds.

Step proposes fewer fields on average, yet a first-try success at depth four takes four exchanges instead of one. Counting fields alone misses the cost of communication. Neither count measures model inference.

<!-- page -->

# 3.   A valid command can still be a poor choice

In an archived simulator study, DeepSeek V4.1 Flash selected one of two abilities for each of five people. Each of eight cases ran with no notes, chronological notes and grouped notes. The first format requested five symbols in order. A follow-up froze the cases and notes and requested a left or right choice keyed by person.

Only 1 of 24 original orders was executable. All 24 revised orders were executable. None reached the best mean score among 32 combinations replayed on 8,192 common seeds. The new format preserved individual choices but left their interactions hard to judge.

## Can experience improve the choice itself?

A separate experiment generated 24 histories of 532 actions each. A high-effort reviewer read a history before seeing any questions. A fresh low-effort executor using the same model received the notes and answered two new questions in each of eight areas. We count choices that attained the best available reward. Missing answers score zero.

![Optimal actions in eight areas and paired gains from chronological notes](figures/experience.svg)

*Figure 6. Chronological review versus no notes. Left, each area has 48 questions. Right, each dot is a history with 16 paired questions. With notes, 208 choices became optimal and 11 ceased to be optimal.*

| Review method | Best / 384 | Valid / 384 | Tokens / batch |
|---|---:|---:|---:|
| No notes | 130 | 384 | 9,122 |
| One chronological review | 327 | 384 | 26,149 |
| One grouped review | 292 | 336 | 27,072 |
| Eight separate reviews | 268 | 320 | 36,806 |

*Table 1. Input and output tokens include review and one execution batch. The request also included a separately graded joint question. Seven truncated responses remain in the results.*

The original comparison was separate versus grouped review. The difference was −6.25 percentage points, with a paired 95% bootstrap interval of [−24.48, 11.72]. The exploratory chronological comparison against no notes gained 51.30 points [45.05, 57.55]. At first use it cost 1,919 tokens per best choice, against 1,684 without notes. Reuse would have to repay the extra work.

<!-- page -->

# 4.   Does the agent finish useful work sooner?

We recovered three early single-agent sessions and a later two-system campaign in Romance of the Three Kingdoms IX. We use the early session with the most accepted orders for the detailed comparison. The later controller handled 87 of 352 complete turns without planning again, issuing 1,231 accepted orders on those turns.

![Routine command intervals and observed turns at equal order counts](figures/comparison.svg)

*Figure 7. Earlier Harness and later campaign. Left, medians, quartiles and 10th–90th percentiles for routine pairs and same-kind repeats. Right, mean turn times at shared order counts.*

The median gap between routine commands fell from 18.22 to 4.17 seconds. The second tool call alone took 61.4% of the earlier aggregate interval. Tools, models, game states and human guidance changed. This comparison describes operation in the field.

![Split control divided by a single policy in eleven paired simulations](figures/pairs.svg)

*Figure 8. Eleven simulator pairs shared a model, seed, opening and revision within each pair. Only three split runs had shorter turns. None issued more accepted orders per minute.*

In pair 11 the split controller used 20.32 seconds per turn against 39.68 for the single policy, yet issued only 83 orders against 332 over 36 turns. A short turn can hide omitted work. The relevant test is time to the same verified outcome, counting failures.

<!-- page -->

# 5.   What survives a change of model or task?

A receipt records what happened, even for a model that rarely makes mistakes. Whether it saves work depends on the model and task [2–4]. We test the portability of one kind of experience and propose a separate test for model upgrades.

## Changing the reader

In 32 transfers we verified that both readers received identical notes for each writer and case. Neither model was designated stronger.

| Writer and past battles | DeepSeek reader | GLM reader |
|---|---:|---:|
| No notes | 0 best, 8 valid | 0 best, 3 valid |
| DeepSeek, 10 | 2 best, 8 valid | 1 best, 5 valid |
| GLM, 10 | 3 best, 8 valid | 1 best, 5 valid |
| DeepSeek, 30 | 3 best, 8 valid | 1 best, 6 valid |
| GLM, 30 | 2 best, 8 valid | 1 best, 5 valid |

*Table 2. Eight orders per cell. DeepSeek V4.1 Flash and GLM-5.3 used high effort to review grouped records and low effort to act. The same eight simulated cases recur. Invalid orders count as failures.*

We also tested one scheduling note on six other tasks, three times each. With reasoning off, two gains and two regressions left success at 12 of 18. Low effort rose from 17 to 18. A reusable method need not yield a portable lesson.

## A test for future models

![Within-model comparisons before and after an upgrade](figures/upgrade.svg)

*Figure 9. Proposed test. A through D denote costs. A positive difference in both rows would show that the change retains value at both model levels.*

Choose a stronger model on independent tasks. Freeze both interfaces. Count preparation, failures and execution. Also test harder tasks at fixed cost. The central question is whether a better model can spend the saved effort on decisions that still require judgment.

# References

[1] Lin et al. SwiftSage: A Generative Agent with Fast and Slow Thinking for Complex Interactive Tasks. arXiv:2305.17390, 2023.

[2] Yang et al. SWE-agent: Agent-Computer Interfaces Enable Automated Software Engineering. arXiv:2405.15793, 2024.

[3] Wang et al. Voyager: An Open-Ended Embodied Agent with Large Language Models. arXiv:2305.16291, 2023.

[4] Hu et al. Beyond the Model: Demystifying Harness Effects in Software Engineering Agents. arXiv:2609.32459, 2026.
