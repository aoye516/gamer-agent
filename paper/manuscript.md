# Gamer Agent

## Measuring Execution Speed with Two Decision Systems

Gamer Agent Project

### Abstract

How quickly can a game agent act while a slower planner manages its goals? We study a controller that allows System 1 to continue an existing plan or ask System 2 to revise it. Across 352 complete turns of a strategy game, 87 turns ran without a new planner request and produced 1,231 accepted commands. The median gap between commands was 4.28 seconds on those turns and 4.29 seconds on turns involving the planner. At the 90th percentile, the gaps were 6.90 and 12.76 seconds, respectively. In 11 paired simulator comparisons, the two-system controller finished turns sooner in three pairs and issued fewer accepted commands per minute in all eleven. We report both measures because a controller can finish earlier by doing less.

![Observed command intervals and turn duration](figures/pace.svg)

*Figure 1. Live play with the same two-system controller. Left, gaps between successive accepted commands within a turn. Right, elapsed time for the entire turn, including settlement. Both groups use System 1. The agent chose when to call System 2, so the workloads differ.*

<!-- page -->

# 1.   How the two systems cooperate

Following earlier work on interleaved action and deliberation [1, 2], we separate two decisions. System 2 sets a goal, a success criterion and the scope of work. System 1 chooses actions from the current observation, reads the tool result and continues. A partial result can change the next action while the goal stays fixed. If the plan needs revision, System 1 sends evidence back to System 2. The next action uses the revised plan. Earlier effects remain committed.

![Sequence of cooperation](figures/sequence.svg)

*Figure 2. A local correction takes no planner call. A change of mandate requires a new decision. The diagram shows message order. Horizontal spacing does not encode time.*

# 2.   Timing live play

One Romance of the Three Kingdoms IX campaign included software changes and human guidance. Of 366 turns, 13 were interrupted and one was terminal. We grouped the remaining 352 by actual planner invocation. We timed commands from the logs. The video index covers 93 complete turns and uses the same clock.

| Measure | No planner call | Planner called |
|---|---:|---:|
| Complete turns | 87 | 265 |
| Accepted / attempted commands | 1,231 / 1,231 | 3,591 / 3,606 |
| Accepted commands per minute | 4.75 | 3.55 |
| Mean planning time (s) | 0.01 | 20.34 |
| Mean action phase (s) | 117.34 | 134.40 |
| Mean settlement phase (s) | 61.50 | 74.59 |
| Mean full turn (s) | 178.85 | 229.34 |

*Table 1. Rates divide total accepted commands by total recorded turn minutes. Planning includes 49 mid-turn reviews across 47 turns. The action phase includes tool use and model calls. Phase means are rounded independently.*

We measured 4,457 gaps between adjacent accepted commands, excluding turn boundaries and gaps crossing a refusal. Their 90th percentiles differed by 5.86 seconds. We cannot assign that difference to planner latency. Planning may precede the first command, and difficult situations can both trigger review and slow execution.

Matching by run and number of attempted commands left 99 turns in 31 groups. Mean turn time was shorter without a planner call in 26 groups. Command count itself depends on the policy.

<!-- page -->

# 3.   Does a faster turn deliver more work?

We compared archived runs of an earlier controller using the same hosted model for both roles. In the single-policy condition, one model planned and acted directly. The split controller used the same planning setting and disabled extra reasoning for execution. Each pair used the same initial state, simulation seed, instructions for the game and software revision. We measured each pair only through the last turn both runs reached. Their actions and subsequent states could differ.

![Paired simulation results](figures/pairs.svg)

*Figure 3. Eleven paired runs with the recorded model identifier deepseek-v4.1-flash. Each row compares two controllers on a common turn horizon. Values are relative to the single policy. A value below one on the left means shorter turns. Higher values on the right mean more accepted commands per minute.*

With extra reasoning off throughout, the split controller had shorter turns in two of ten pairs. In the low-reasoning pair, both runs lasted 36 turns. Mean turn time was 39.68 seconds per turn for the single policy and 20.32 for the split policy. The split policy retained one city and had 83 commands accepted. The single policy retained two cities and had 332 accepted.

A second archive used a different hosted model. Both split variants finished turns sooner but issued fewer commands per minute. These are historical comparisons across revisions, with two opening seeds and no controlled replay of identical decisions.

| Controller | Turns | Seconds / turn | Accepted | Accepted / min |
|---|---:|---:|---:|---:|
| Single policy | 24 | 27.62 | 81 | 7.33 |
| Split, inline confirmation | 48 | 19.88 | 40 | 2.52 |
| Split, separate confirmation | 48 | 22.85 | 49 | 2.68 |

*Table 2. Archived gpt-6-luna runs. Planning used medium reasoning. Each split row combines low and off execution settings. All ten episodes lasted twelve turns. Time includes network and host overhead.*

<!-- page -->

# 4.   Separating planning work from elapsed time

To hold work constant, we tested the public runtime on a 24-slot relay. One packet must be sent in every slot. An alarm temporarily changes the destination from slot s through s + d − 1. We enumerate two opening destinations, 20 alarm starts and three durations. With timely observations, a planner invoked at opening and at both transitions matches a planner called every slot. Both send exactly 24 packets.

![Planner calls on a fixed workload](figures/work.svg)

*Figure 4. Deterministic controllers with identical successful deliveries over all 120 cases. Conditional authority allows System 1 to handle both transitions itself. Bars count planner decisions. They do not measure model latency.*

For the transition policy, each case avoids 21 of 24 planner calls (87.5%). Time saved depends on the latency of those calls and the additional cost of checking for changes. Delaying both alarm edges by one slot causes every tested policy to miss at least one packet.

# 5.   Interpretation

System 1 sustained play under an existing plan. Its typical command interval barely changed across the two paths. Longer pauses differed more. A speed claim about useful work still requires timing the same task to the same outcome, with unfinished tasks counted. Command acceptance alone cannot measure strategic value.

# Appendix A.   The best fixed schedule

If each decision authorizes one constant destination, exact service requires reviews on both alarm edges. A fixed three-call calendar has only two reviews after opening and can cover one of 60 intervals, hence at most two of 120 cases. With r additional reviews, the i-th selected slot, numbered from zero, can close at most min(3, i) intervals. Consecutive selections starting at slot 2 attain the sum for r up to 21. With 22 or 23 reviews, omitting only slot 24 or none gives 59 or 60 intervals. Every candidate slot belongs to an interval. The code verifies all budgets independently.

# References

[1] Yao et al. ReAct: Synergizing Reasoning and Acting in Language Models. arXiv:2210.03629, 2022.

[2] Lin et al. SwiftSage: A Generative Agent with Fast and Slow Thinking for Complex Interactive Tasks. arXiv:2305.17390, 2023.
