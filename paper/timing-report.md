# Gamer Agent

## Measuring Execution Speed with Two Decision Systems

Gamer Agent Project

### Abstract

How often must a game agent plan before it acts? In Gamer Agent, System 2 sets objectives and System 1 acts on the latest observation and tool receipt. On a fixed 24-step task, reviewing only at transitions reduced planning calls from 24 to 3 without missing a delivery. In live game archives, the median interval between routine commands was 18.22 seconds in an earlier single-agent session and 4.17 seconds in a later two-system campaign. Tool latency accounts for much of the earlier interval. In paired simulations, fewer seconds per turn did not imply more work per minute.

![Control loop, shared record and operation checks](figures/architecture.svg)

*Figure 1. Gamer Agent. The short loop updates the facts and returns control to System 1. The review loop sends a reason and optional evidence to System 2 before another operation can run. Both read the current record. Only the runtime dispatches an action.*

<!-- page -->

# 1.   When does the planner need to return?

Building on tool-using agents [1] and fast and slow reasoning [2], we separate a change of action from a change of plan. System 2 records objectives, their status and measurable key results (KRs). System 1 can correct an action within this scope. A request to change scope runs no tool and returns control to System 2.

![Two execution traces from the reference controller](figures/sequence.svg)

*Figure 2. In the cargo task, only two of four requested boxes were loaded. System 1 ships the remaining three under the same plan. In the relay task, System 2 pauses delivery to B and later restores it. The opening destination survives both revisions.*

Each proposal identifies an active objective, the current plan revision and a fresh operation ID. A stale proposal fails before dispatch. If a tool returns no definite outcome, execution stops. The reference implementation makes no guarantee about recovery after a process crash.

# 2.   Holding the amount of work fixed

The relay must deliver one packet in each of 24 slots. Its destination changes during one alarm. We enumerate two home destinations, 20 possible alarm starts and three durations. All three schedules below deliver every packet in all 120 cases with timely observations.

![Planner and executor invocations for one relay instance](figures/work.svg)

*Figure 3. One instance with an alarm in slots 7–9. Each green mark is a delivery. Orange marks are planner calls. A conditional plan delegates both transitions to System 1.*

Review on change avoids 21 of 24 planner calls (87.5%). The best fixed three-call calendar succeeds in only 2 of 120 cases (Appendix A). Delaying both alarm edges by one slot defeats all three policies. These tests count planner calls. They do not time model inference.

<!-- page -->

# 3.   Earlier single agents and a later two-system campaign

In three early sessions of Romance of the Three Kingdoms IX, one conversation handled planning and tool use. We compared them with a later two-system campaign. Tools, models, game states and human interventions differed.

| Live controller | Turns | Seconds / turn | Orders | Orders / min |
|---|---:|---:|---:|---:|
| Pi A | 54 | 295.2 | 57 | 0.21 |
| Pi B | 3 | 1,025.6 | 24 | 0.47 |
| Harness | 20 | 323.7 | 144 | 1.33 |
| Two systems | 352 | 216.9 | 4,822 | 3.79 |

*Table 1. Earlier turns span successive game dates in a single-agent session. Later turns use a runtime timer through settlement. One successful order can involve several characters.*

![Gaps for the same action families and exact count strata](figures/comparison.svg)

*Figure 4. Left, median, interquartile range and 10th–90th percentiles for adjacent routine orders (91 and 2,994 pairs) and repeats of one kind (34 and 932). Right, means at nine shared order counts.*

Across six routine activities, the median gap was 4.37 times as long in Harness. Weighting 135 later turns by the order counts of the 20 Harness turns gives 193.9 versus 323.7 seconds per turn. Order count alone cannot capture difficulty.

![Mean elapsed time between routine orders and the measured tool component](figures/clock.svg)

*Figure 5. Mean gap between routine orders. The second tool call consumed 61.4% of the earlier interval. Time to that call includes model work and any intervening reads.*

Harness logged 273 model steps for 144 orders (1.90 per order). The later controller recorded 3,149 model calls for 4,822 orders (0.65 per order). Logging boundaries differ. Neither these counts nor the shorter intervals establish an architecture-only speedup.

<!-- page -->

# 4.   Did performance deteriorate during play?

Harness completed 81 orders in its first ten turns and 63 in its last ten. Mean turn duration barely changed, from 322.2 to 325.2 seconds.

![Context size and completed orders per minute over four successive blocks](figures/longitudinal.svg)

*Figure 6. Median input per model step includes cached tokens. The two throughput panels share a scale. Each divides its own archive into four consecutive blocks.*

Median input grew from 246,785 to 491,952 tokens between halves. Mean step latency rose only from 8.49 to 8.57 seconds. Throughput fell from 1.51 to 1.16 orders per minute, or 1.26 excluding one turn with a user-role message. These observations do not identify a cause.

# 5.   What changes on turns without planning?

Excluding 13 interruptions and one terminal record left 352 turns. System 1 handled 87 without review (1,231 accepted orders). System 2 participated in 265 (3,591 orders).

![Command interval and turn duration by planner invocation](figures/pace.svg)

*Figure 7. Across 4,457 within-turn gaps, medians differ by 0.01 seconds and 90th percentiles by 5.86 seconds. Timestamps come from logs. Video indexes cover 93 turns.*

Turns without review averaged 4.75 orders per minute, compared with 3.55 with review. At equal attempted order counts within a run, turns without review were shorter in 26 of 31 groups. Harder turns may invite review.

<!-- page -->

# 6.   Paired comparisons in simulation

Each pair shared a model, game seed, opening, instructions, revision and planning effort. The split executor used no extra reasoning. We compared only turns reached by both agents.

![Time per turn and throughput ratios for eleven matched pairs](figures/pairs.svg)

*Figure 8. Split relative to single policy, using the logged model deepseek-v4.1-flash. Green marks indicate shorter turns. Planning effort was off for pairs 1–10 and low for pair 11. No pair delivered more accepted orders per minute under split control.*

Only three pairs had faster split turns. Over 36 turns in pair 11, the split policy averaged 20.32 seconds and kept one city (83 orders). The single policy averaged 39.68 seconds and kept two (332 orders).

| Controller | Turns | Seconds / turn | Orders | Orders / min |
|---|---:|---:|---:|---:|
| Single policy | 24 | 27.62 | 81 | 7.33 |
| Split, inline confirmation | 48 | 19.88 | 40 | 2.52 |
| Split, separate confirmation | 48 | 22.85 | 49 | 2.68 |

*Table 2. Ten 12-turn gpt-6-luna runs. Medium planning, split execution pooled over low and off.*

A stronger test would hold tools fixed, time both agents to one objective and count failures.

# Appendix A.   The best fixed schedule

With a constant destination per plan, exact service requires a review on both edges of an alarm. Three calls leave two reviews after opening, covering just one of 60 intervals and both home destinations. Choosing slots 1, 2 and 3 attains the bound.

# References

[1] Yao et al. ReAct: Synergizing Reasoning and Acting in Language Models. arXiv:2210.03629, 2022.

[2] Lin et al. SwiftSage: A Generative Agent with Fast and Slow Thinking for Complex Interactive Tasks. arXiv:2305.17390, 2023.
