# Gamer Agent

## When should an executor call the planner back?

### A study of partial actions and interrupted goals in a shared-state agent

Gamer Agent Project  ·  Systems research report  ·  Preprint

## Abstract

A tool can accept a request without producing the intended effect. An urgent task can also displace a goal that remains valid. We study these two failures in a sequential agent whose planner and executor share a versioned decision record. We ask when an executor can repair a discrepancy locally and when it needs a new decision. Two small, exhaustively enumerated environments separate information quality from decision authority. In 140 delivery cases, controllers with exact fulfillment information meet all contracts, compared with 28 for a controller that substitutes requested quantities. An independently readable manifest performs equally well. In 120 interrupted routing cases, a controller that revisits a fixed instruction at both transitions matches per-slot planning with three planner invocations instead of 24. Even the best fixed three-call calendar covers just two cases. A conditional instruction achieves full coverage with one call. Delaying observations by one slot eliminates exact success for every evaluated routing policy. An aggregate audit of 352 complete turns from an earlier deployment motivates the protocol. All controlled results use deterministic policies. They characterize what information and authority enable, leaving learned policy quality and wall-clock speed open.

![Overview](figures/overview.svg)

*Figure 1. A goal survives a surprising tool result. Local correction changes the next quantity. A change outside the current mandate instead requires a new decision. The two studies isolate these cases.*

**Keywords**  sequential decisions, interactive agents, tool feedback, plan revision, reproducibility

<!-- page -->

# 1   The decision to deliberate

In a long interaction, doing more reasoning on every move can conceal two engineering mistakes. The reasoning process may see an intention where it needs the observed effect of an action. Or it may receive a recent emergency without the goal that the emergency interrupted. Repeating the same decision procedure on either input leaves the missing information missing.

Consider a contract requiring five boxes by the end of the turn. A ship accepts a request for four boxes and loads two. A second ship is available. A controller can fill the shortfall without revising the contract if it knows the actual load and has authority to choose the quantity. Now consider a relay instructed to serve one destination. An alarm changes which service is mandatory. A controller with authority over only one route must obtain a new instruction. When the alarm clears it must know where regular traffic belonged.

## 1.1   Questions and contributions

**Q1   Observation.** How much exact completion can a controller achieve when different outcomes produce the same observation? We give a tight counting bound for a two-action delivery family, then realize it with executable policies.

**Q2   Authority.** Which planning schedules preserve service during a diversion? We distinguish a single authorized destination from a conditional instruction. A matched-call comparison separates timing from frequency. A delay intervention isolates the value of timely evidence.

**Q3   Operational relevance.** How often did an earlier deployed system act without a new planning call, and how often did it reopen a decision during execution? We report an aggregate audit with explicit exclusions. The field trace motivates the test cases. It cannot identify the causal effect of the new implementation.

## 1.2   Relation to earlier systems

ReAct [1] interleaves reasoning and environmental action. SwiftSage [2] combines a fast policy and deliberative reasoning for interactive tasks. AdaPlanner [3] uses feedback to adapt a plan. These precedents make a broad claim of priority for fast and slow control untenable. Our narrower question concerns the information and authorization boundary between these functions. We expose that boundary as a testable software interface.

Voyager [4] accumulates reusable skills and Reflexion [5] uses verbal feedback across trials. A retrieved skill could influence either function in our design. Our experiments hold the policies fixed and disable cross-episode recall. They cannot establish learning from experience.

## 1.3   Evaluation unit

We intervene on an observation or a controller rule within the same case. The unit of comparison is the paired environment configuration. The analysis reports both exact completion and the magnitude of each failure. An error of one slot and an error of twenty slots have the same binary label.

<!-- page -->

# 2   A shared record for sequential control

Let x be the hidden environment state, o an observation, m a mission, P a current plan and L an ordered record. Each decision receives a snapshot of the mission, observation, current plan and recent evidence. Within a decision the snapshot is isolated from subsequent mutations. The planner (System 2) and executor (System 1) are roles. They may be callbacks, model endpoints or two settings of the same model.

![Architecture](figures/architecture.svg)

*Figure 2. One adapter owns environmental effects. The executor may request reconsideration. Only a new planner decision changes the active mandate. A receipt and a new observation refer to different facts and both can be useful.*

## 2.1   Decision and execution

A plan includes a stage, a decision rationale and objectives with identifiers, success checks and lifecycle states. An active objective can authorize work. A paused objective records a condition for review. A decision to abandon a goal is explicit. A plan revision preserves the identity of prior goals or records their disposition. The reference implementation treats the planner's declared success checks as text. The environment supplies the independent outcome.

The executor proposes one operation under a specific revision or requests reconsideration. A reconsideration is a control event with no environment side effect. The next executor call sees the revised record and must choose a fresh operation. An accepted operation returns a receipt. The runtime records the result before the following choice. Effects already committed are never repeated by the reconsideration operation itself.

## 2.2   What the record cannot enforce

The runtime can reject a stale revision, a duplicate operation identifier and an action attached to a paused goal. It cannot infer whether a valid action serves a natural-language objective. Permission to choose among routes in Study B is a property of the evaluated policy. A production adapter would need a separate authorization check for sensitive tools.

<!-- page -->

# 3   Study A   /   How much feedback is enough?

A contract specifies a final quantity T = c + g. First capacity c ranges from 2 to 8. Extra demand g ranges from 1 to 4. The first ship requests c and loads a hidden k in {1, ..., c}. The second can carry any integer from 1 through T − 1. Both ships arrive after the second choice. The environment accepts every action in the experiment. Excess and shortage both fail. We evaluate each of the 140 triples once per policy. Equal weight per triple places more mass on larger capacities.

![Partial load](figures/partial.svg)

*Figure 3. Both policies receive two accepted tool calls. The first ship loads only two boxes. One policy subtracts the request and one subtracts the actual load. The objective is evaluated after arrival.*

## 3.1   A tight information bound

**Proposition 1.** Fix c and g. Suppose the second decision sees k only through a partition into B nonempty observations. With no other signals revealing k, a policy can satisfy at most B of the c cases exactly. Under uniform k this bounds even a randomized policy's expected success by B / c.

**Proof.** In a single observation class the policy must use the same distribution of second loads for every possible k. The required second loads T − k are distinct. The sum of their assigned probabilities cannot exceed one. Sum over observation classes. Picking one feasible representative per class attains the bound. This argument assumes the first request is fixed and forbids probing or a third action.

## 3.2   Controllers

We group k in adjacent bins of width b, starting at 1. Choosing the largest k in each bin avoids overdelivery and attains the bound. Width one reveals the load. Width eight makes the entire possible range one class. The request controller assumes k = c. The manifest controller instead reads an independent exact observation of pending freight. No controller uses a language model, retries an operation or reads the scoring state.

## 3.3   An intervention check

Before the second choice, the request-only controller sees identical histories across all k for the same c and g. Only the evaluator and the environment know k. Changing the feedback channel does not change the two ships, the target, the hidden draw or the number of decisions.

<!-- page -->

# 4   Results   /   The value of measured effects

Across capacities the exact-match ceiling for bins of width b is four times the sum of ceil(c / b), for c from 2 through 8. All observed counts match the predictions. The manifest control shows that a reliable fresh observation can substitute for a detailed receipt.

![Delivery results](figures/delivery.svg)

*Figure 4. Exact contracts out of 140. The theoretical ceilings are calculated from the partition alone. Separate runs feed the same policies exact, coarse or uninformative observations.*

| Feedback available | Exact / 140 | Missing boxes | Excess | Plans / episode |
|---|---:|---:|---:|---:|
| Request only | 28 | 336 | 0 | 1 |
| Width 8 | 28 | 336 | 0 | 1 |
| Width 4 | 44 | 176 | 0 | 1 |
| Width 2 | 76 | 64 | 0 | 1 |
| Width 1 | 140 | 0 | 0 | 1 |
| Actual receipt | 140 | 0 | 0 | 1 |
| Exact manifest | 140 | 0 | 0 | 1 |

*Table 1. Counts are totals over the grid. Width one and width eight are deliberate endpoint checks. Each episode has two executor actions. The 980 runs cover 140 distinct situations.*

## 4.1   Interpretation

In the 112 cases where the first ship carries less than requested, the request controller always falls short. In the remaining 28 it matches the receipt controller. The choice of the largest representative makes errors one-sided. A controller optimizing absolute error might prefer a median representative, although it still cannot exceed the exact-match bound. A tool acceptance counter is constant across these policies and therefore provides no evidence of contract fulfillment.

**Design implication.** For an exact residual decision, log the quantity affected or expose a state read that identifies it. A generic success flag collapses outcomes requiring different actions. Multiple measurements of the same quantity provide no additional distinguishability in this grid.

<!-- page -->

# 5   Study B   /   Interrupting a standing goal

A relay sends one packet per slot for H = 24 slots. At opening a signal identifies the regular destination A or B. The signal disappears after the first slot. Rescue traffic E has priority during the half-open interval [s, s + d), with s from 2 to 21 and d from 1 to 3. The cross product gives 120 cases. All three routes are legal. Only the terminal evaluator knows the full required sequence. It scores a case as exact only if every packet is correct.

![Service windows](figures/windows.svg)

*Figure 5. A three-slot diversion starting at slot 7. Tick marks show planner invocations. Both the event controller and the period-eight controller make three calls. Only one revises its mandate at both transitions.*

## 5.1   Timing and authority

**Fixed and periodic.** The planner reads the current alarm at slot 1 and every p slots thereafter. It issues one destination until the next review. We use p = 1, 2, 4, 8 and 24. The last setting holds the initial decision throughout.

**Event and erasure.** The executor asks for a new destination at each observed alarm transition. The planner pauses regular service and retains its original destination. The erasure intervention removes the destination from the suspended plan, then uses A when regular service returns. It does not change the invocation schedule. This is deliberate information loss in the controller's decision state. An unrestricted agent could recover the cue by searching a complete history.

**Conditional.** A single opening plan authorizes regular service and rescue as separate branches. The executor can choose either branch based on the alarm. This stronger comparator carries more authority per instruction.

## 5.2   Delay intervention

The delayed condition shifts both observed edges one slot later. The true service window and all scoring rules remain fixed. At the latest return, the clear signal arrives in slot 25, beyond the horizon. We count only planner calls made inside the episode.

<!-- page -->

# 6   Results   /   Timing and permission

![Scheduling results](figures/scheduling.svg)

*Figure 6. Timely observation. Each point represents 120 cases. The conditional plan is a useful negative control for the proposition that repeated deliberation is always necessary. Each count excludes executor calls.*

| Policy | Plans | Exact | Errors | Return errors | Lagged errors |
|---|---:|---:|---:|---:|---:|
| Fixed | 1 | 0 | 240 | 0 | 240 |
| Every 8 | 3 | 0 | 352 | 24 | 400 |
| Every 4 | 6 | 0 | 280 | 60 | 400 |
| Every 2 | 12 | 20 | 120 | 60 | 320 |
| Every slot | 24 | 120 | 0 | 0 | 240 |
| Event, erase | 3 | 60 | 690 | 60 | 870 |
| Event, retain | 3 | 120 | 0 | 0 | 240 |
| Conditional | 1 | 120 | 0 | 0 | 240 |

*Table 2. Plans per timely case. Exact cases and errors on the first return are out of 120. Errors count wrong packets out of 2,880 per policy. All delayed exact counts are zero. A fixed plan can score perfectly on return by ignoring every alarm.*

## 6.1   Three calls can mean different things

With timely alarms the event policy uses 87.5% fewer planning invocations than per-slot review for the same destination sequence. This is a count of decisions. Both issue 24 tool operations. Event handling also requires the executor to detect a transition and request review. The conditional policy handles both transitions with the opening mandate. At equal planner count, periodic review every eight slots misses exact service in all cases. Appendix A gives the optimum over all fixed calendars.

**Proposition 2.** When a plan can authorize only one constant destination, each contiguous run of a different required destination requires a distinct instruction. The initial route, diversion and return form three nonempty runs. Three calls are necessary. Timely event review attains this bound. Conditional authority changes the feasible instruction set and removes that lower bound.

<!-- page -->

# 7   Error analysis and an independent check

## 7.1   Periodic review as interval rounding

A periodic planner acts at 1, 1 + p, 1 + 2p and so on. Let l denote alarm delay. For any true edge t, the next decision that can observe the change is

> r(t) = min(25, 1 + p ceil((t + l − 1) / p)).

Its effective emergency interval is [r(s), r(s + d)). Errors count the slots belonging to exactly one of the true and effective intervals. This expression also covers a missed alarm when both edges round to the same slot. In timely service, period two is exact precisely for odd starts and duration two. There are ten such starts and two regular destinations, hence 20 exact cases. Periods four and eight cannot align both edges because d is always smaller than the review interval.

![Failure analysis](figures/delay.svg)

*Figure 7. Packet errors under timely and delayed observations. Per-slot review cannot repair an alarm the controller has not yet observed. The held instruction can outperform stale switching on total errors, even when both fail every exact mission.*

## 7.2   Where the goal went

Erasing the destination leaves the same return signal for A and B. With balanced destinations and no other cue, any single choice at that point succeeds on at most one member of each pair. Choosing A makes all 60 B cases fail. The number of wrong packets depends on how early the diversion ends. Summing the remaining regular slots over B cases gives 690. Retaining one bit is sufficient for this task.

## 7.3   Limits of the delay result

A one-slot delay moves every first rescue packet ahead of its warning. Our tested controllers cannot anticipate that packet. A forecaster with a known schedule, or an adapter giving advance notice, could obtain a different result. At one-slot lag the event policies make 358 calls across 120 cases because two last returns fall beyond the horizon. The released rows specify the actual count.

<!-- page -->

# 8   Field audit   /   Why preserve both paths?

We examined an existing sequential game deployment that preceded this extraction. It spans multiple software revisions and restarts, and includes human guidance. Its chronological log contains 366 turns. Thirteen interrupted records and one terminal record are excluded from decisions, leaving 352 complete turns. Each included turn joins to one decision record. We grouped tool rows by turn and checked their accepted and refused counts against turn summaries. No included turn disagreed.

![Operational evidence](figures/field.svg)

*Figure 8. Historical operation counts with two different denominators. The regions show activity with and without planner involvement. Aggregated data are available. The private environment and raw traces are excluded.*

| Decision path | Turns | Attempts | Accepted | Reopened turns |
|---|---:|---:|---:|---:|
| Without planner | 87 | 1,231 | 1,231 | 0 |
| With planner | 265 | 3,606 | 3,591 | 47 |
| Complete | 352 | 4,837 | 4,822 | 47 |

*Table 3. Forty-nine reconsideration events occurred in 47 turns. Including interrupted and terminal records brings the total to 4,956 attempts, of which 4,939 were accepted.*

## 8.1   Scope of inference

Some complete turns had no planner invocation and substantial tool activity. Other turns reopened the plan mid-execution. These findings motivate representing both paths explicitly. Workload, controller version, difficulty and intervention history are confounded. A lower refusal count in one group does not establish better decisions. We neither compare latency between groups nor interpret acceptance as progress toward a mission.

The audit is descriptive evidence from one operational lineage. It is not an independent validation of the public implementation. Readers can verify aggregate arithmetic from the supplied table. They cannot regenerate those counts from the private logs.

<!-- page -->

# 9   Reproduction and research boundaries

## 9.1   Reproduction

Run the commands below from a clean checkout with Node.js 22 or newer. Controlled runs need no credentials or network. The verifier recomputes every case, compares the released records, checks event counts and tests analytical predictions from a separate module. No random seeds are required.

> npm test
> npm run verify
> npm run demo

Study A runs seven policies over 140 cases. Study B runs eight policies over 120 cases at each of two observation delays. The total is 2,900 executions over 380 distinct environment settings including the delay condition. Settings are reused across policies. These are finite populations, so we give exact counts. Treating repeated policies on the same setting as independent trials for significance testing would misstate the design.

## 9.2   Limitations and next experiments

All controlled policies are written by the experimenters. Their observability restrictions are explicit inputs to the comparison. They impose no upper bound on an unconstrained model with tools, independent history search or broader action authority. The environments are small and transitions are deterministic. Serial execution also assumes a single owner. A process crash after an external effect needs reconciliation by the host.

A stronger evaluation would hold model, tool protocol and input budget fixed across randomized paired runs, blind the controller to terminal labels and test unseen environments. Report goal completion, unnecessary interruptions, returns to suspended goals, elapsed time, tokens and refusal reasons together. For learning claims, isolate transfer episodes and compare no memory, raw history and retrieved cases under equal context budgets.

## 9.3   Conclusion

An executable distinction separates two questions. What actually happened? What may the executor change without asking? Accurate evidence closes a local quantity gap. Remembered intent makes recovery possible. A conditional decision can remove the need for additional planning when the relevant branches are already known. A delayed signal can defeat even a planner invoked at every step.

## References

[1] Yao et al. ReAct: Synergizing Reasoning and Acting in Language Models. arXiv:2210.03629, 2022.

[2] Lin et al. SwiftSage: A Generative Agent with Fast and Slow Thinking for Complex Interactive Tasks. arXiv:2305.17390, 2023.

[3] Sun et al. AdaPlanner: Adaptive Planning from Feedback with Language Models. arXiv:2305.16653, 2023.

[4] Wang et al. Voyager: An Open-Ended Embodied Agent with Large Language Models. arXiv:2305.16291, 2023.

[5] Shinn et al. Reflexion: Language Agents with Verbal Reinforcement Learning. arXiv:2303.11366, 2023.

<!-- page -->

# A   Can a better fixed calendar close the gap?

The period-eight policy in Table 2 uses the same number of calls as the event policy. A periodic baseline could be unusually weak. We therefore added a post-protocol analysis covering every fixed calendar, including unevenly spaced reviews. This analysis assumes timely observations, a single authorized destination at any time and exact service as the metric.

![Calendar frontier](figures/calendar.svg)

*Figure 9. Best possible fixed calendar for each decision budget, compared with transition-triggered review. With three calls, the best fixed calendar covers one of the 60 intervals, or two of 120 destination assignments. The event policy covers all of them. The conditional policy lies outside the single-destination assumption.*

## A.1   Exact frontier

**Proposition 3.** Let r be the number of additional reviews after slot 1. For r from 0 through 21, the maximum number of covered intervals is the sum of min(3, i) for i from 0 to r − 1. For r equal to 22 and 23 the maxima are 59 and 60. Each interval corresponds to two assignments.

**Proof.** A fixed calendar can switch exactly at both true edges if and only if both are reviews. Represent each possible interval by an edge from its start to its end. Sort the selected review slots. Slot i, numbered from zero, completes at most i earlier pairs and at most three possible durations. Choosing consecutive slots starting at 2 attains the sum through r = 21 because the last selected endpoint is at most 22. With 22 slots at least one edge is missing since every slot from 2 through 24 belongs to some edge. Omitting slot 24 loses just the edge from 21 to 24. Selecting all slots covers every edge.

## A.2   Independent certificate

A dynamic program scans slots 2 through 24. The state stores the number of reviews used and three bits indicating recent selections. Including a slot adds one for every selected valid start in the last three slots. For each state retain the largest count and one witness calendar. The verifier compares all 24 optima with the formula, then plays each witness against all possible intervals. This computation compares access to interruption timing. It assigns no cost to observing an alarm or detecting a transition.
