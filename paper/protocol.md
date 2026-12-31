# Gamer Agent · evaluation protocol 1

**Question.** Under which observation and authority assumptions can an executor repair a plan locally, and when must a suspended goal return to a planner? This is a finite controller study. Planning invocation count is a work proxy. No model quality, speed, cost or game-winning claim follows from that proxy.

## Study A · partial fulfillment

One contract requires exactly c + g items. Choose each integer capacity c ∈ [2,8] and gap g ∈ [1,4], and one hidden first fulfillment k ∈ [1,c]. All 140 triples have equal weight. Both tools accept the requested quantity. The first carries k of c, the second carries the requested remainder, up to c + g − 1. Both arrive together after both choices. No probing or third move. All policies request c first. The public pre-settlement view excludes the actual amount in transit except in the manifest control.

1. Request ledger. Subtract c from the contract.
2. Receipt ledger. Subtract k from the contract.
3. Manifest control. Ignore receipt amounts and read an exact manifest instead.
4. Coarse observations. Partition k in consecutive bins of size b starting at 1. Choose the largest feasible k in each observed bin. Test b = 1, 2, 4, 8.

Measure exact delivery, total shortage and excess, planner and executor calls. Pair by the triple. Include every case. Record the bin-wise exact-match upper bound. The worked example uses c = 4, g = 1, k = 2. A first load is never counted as delivered until settlement.

## Study B · interruption and return

H = 24 slots. Initial destination A or B is observed only at opening. Rescue replaces regular service for d consecutive slots starting at s, with s ∈ [2,21], d ∈ [1,3]. All 120 assignments have equal weight. The regular destination is hidden after opening. One accepted packet per slot, no per-slot correctness signal. Score at the end. Primary outcome is all 24 packets routed correctly. Also count wrong packets, planner calls and errors on the first regular slot after rescue. Each policy sees the same opening and public alarm. Controller code has no access to s, d or scoring state.

Compare fixed initial plan, periodic replanning at intervals 1, 2, 4 and 8 starting at slot 1, replanning when the observed alarm changes, the same policy erasing the suspended destination and choosing A on return, and a one-plan conditional policy with advance authority for rescue. Evaluate once with timely alarms and once with a one-slot delay on both edges. The conditional baseline deliberately has broader authority. No policy receives a hidden clock schedule.

## Study C · descriptive field audit

Tabulate counts from an existing private, mixed-version, human-assisted run. Exclude incomplete and terminal steps from decision comparisons. State denominators separately. No causal or task-quality inference. Release only aggregate counts. No raw observations, identities, game-specific tools or strategy data.

## Reporting commitments

Reproduce synthetic results by running the actual public runtime with deterministic callbacks. Include raw rows, an independently computed check, negative controls and a counterexample to universal planner superiority. Enumerating finite populations eliminates sampling uncertainty only within those grids. Report exact counts, not confidence intervals for unrelated populations. Distinguish the extracted implementation from the earlier field system. These are author-designed mechanism tests, not a preregistered or independent benchmark.
