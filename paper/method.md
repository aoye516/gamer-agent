# Methods and scoring rules

[Main paper](Gamer-Agent.pdf) · [Interface experiment](../evaluation/interfaces.mjs) · [Scorecards](scorecards.json) · [Decision scores](delegation.json) · [Reproduction](README.md)

The controller can carry a plan across decisions. The more important design question is how to make each remaining decision small enough to delegate. Keep the user's objective, constraints, authorization and acceptance test fixed. Inspect a failed trajectory before deciding what to change.

| What the trace shows | Change to test | Evidence that could rule it out |
|---|---|---|
| The agent subtracts what it requested | Return the quantity actually loaded | An exact manifest already supplies the same fact |
| A long submission fails at the same field | Return the first irreversible conflict | A later choice can repair the apparent conflict |
| A name or symbol is copied incorrectly | Bind each choice to its row | Valid commands increase but task reward stays flat |
| Individually good choices work poorly together | Show interaction evidence from a previous attempt | Performance drops on cases with a different interaction |
| The plan is repeatedly rebuilt without a change in scope | Authorize a local choice and return on a change in conditions | The executor cannot observe the change in time |

A developer can make these revisions manually. A model can also propose a lesson. The reference runtime accepts selected memories, observations and tools. It does not automatically edit adapters or decide when a change deserves adoption.

## 1. Fixed policy, different interfaces

The runnable study tests a property of an interface with no language model in the loop. Each input consists of two, three or four ordered menus. Each menu offers one of 12 ordered pairs of distinct elements drawn from a four-element alphabet. An input and its left/right swaps are separate members of this finite population. We use every ordering. Every count describes this exact grid.

- **Roster.** Choose a worker for each shift. A worker cannot appear twice.
- **Pipeline.** Choose a converter for each stage. Types are 0 and 1, each converter is a directed input/output pair. The chain must run from 0 to 1 with every adjacent pair compatible.

The proposer receives the depth and validation replies. The adapter resolves the options and owns the constraints. The proposer tries the left option first and backtracks. This deliberately isolates the information in the reply from any ability to solve the problem by reading names. The final answer must equal the first feasible assignment in this order or correctly report infeasibility. A separate enumerator uses an independent predicate for each task.

| Protocol | Request | Reply to a conflict | Work left to the proposer |
|---|---|---|---|
| Whole | All choices | Rejection | Try the next assignment |
| Indexed | All choices | Index of the earliest failed check | Skip other assignments with that prefix |
| Step | One choice and a prefix handle | Refusal to extend this prefix | Try the sibling or backtrack |

**Why pruning is sound.** Let a proposal of length n fail at position i, counting from 1. The first i choices are a certificate of failure only when no continuation can succeed. The corresponding block contains 2^(n−i) complete assignments. They are consecutive in this search order. Skipping the untried suffix of this block can never remove a successful assignment. Indexed therefore submits a subsequence of Whole, including the first success if one exists. This holds for every fixed local ordering. It does not require a particular model to supply that ordering.

**Where the proof breaks.** A temporary budget deficit before a later refund may be repairable. Such a deficit is not a certificate. A model that reorders remaining options after seeing feedback is also outside the fixed-order comparison. Returning the conflict can cost time even when it saves a submission.

### Work on feasible inputs

Each triple is Whole / Indexed / Step. A field is a submitted binary choice. A query is one checker exchange. A local check evaluates one extension predicate, which may itself involve several primitive operations. The first two protocols stop checking at the first conflict. Step retains verified prefixes under integer handles. We exclude transport metadata, handle storage, the common opening plan and the common final submission from these counts. No byte or inference measurements follow from them.

| Task | Depth | Solvable / total | Mean submitted fields | Mean queries | Mean local checks |
|---|---:|---:|---|---|---|
| Roster | 2 | 144 / 144 | 2.50 / 2.50 / 2.25 | 1.25 / 1.25 / 2.25 | 2.50 / 2.50 / 2.25 |
| Roster | 3 | 1,680 / 1,728 | 6.73 / 5.91 / 4.17 | 2.24 / 1.97 / 4.17 | 6.19 / 5.64 / 4.17 |
| Roster | 4 | 15,264 / 20,736 | 21.30 / 14.29 / 7.65 | 5.32 / 3.57 / 7.65 | 17.21 / 12.83 / 7.65 |
| Pipeline | 2 | 68 / 144 | 4.88 / 4.18 / 3.21 | 2.44 / 2.09 / 3.21 | 4.18 / 3.82 / 3.21 |
| Pipeline | 3 | 752 / 1,728 | 12.80 / 8.07 / 4.96 | 4.27 / 2.69 / 4.96 | 8.93 / 6.86 / 4.96 |
| Pipeline | 4 | 8,224 / 20,736 | 31.43 / 13.17 / 6.71 | 7.86 / 3.29 / 6.71 | 17.67 / 10.55 / 6.71 |

At depth four, there were 1,944 first-try successes in the roster task and 648 in the pipeline task. Whole and Indexed took one query on each, Step took four. On infeasible inputs, the mean number of queries was 16.00 / 8.60 / 15.19 for rosters and 16.00 / 4.08 / 6.15 for pipelines. [The released totals](../evaluation/interfaces.json) separate first success, later success and infeasibility at each depth. Counts include every trial through termination, including all checks after a dead end. A rejected probe has no external effect.

The same adapter-independent planner, executor and request loop serve both tasks. Only the extension test, the independent final predicate and the menu meanings change. In the full runtime check each episode creates one objective, issues read-only queries and submits one final result. The fast path steps the same generator and checker directly. Both paths compare all 135,648 results with the oracle and reproduce the same aggregate work.

## 2. Archived model experiments

These are retrospective analyses of earlier systems. No model calls are needed to check the released arithmetic. Each table in [scorecards.json](scorecards.json) has ordered columns followed by anonymous rows. Identifiers restart within a study. An outcome code of 0 means invalid or missing, 1 valid but suboptimal and 2 best. Equivalent best scores count. Raw histories, messages, tools and the simulator are private. The data allow regrouping and recomputing the statistics. Independent regrading would require the original commands.

### Command format

Eight simulated cases with three advice conditions each (empty, chronological, grouped). For every first order five people each had two options. The first response requested a string of five symbols. The later request used a key per person with a left/right response. Cases, candidate order and the advice content were held fixed. The interface and wording changed together after the first failure. No attempt was made to repair the original text or to match the model's random state. No feedback on hidden scores was given.

The paired unit is the case with its three conditions. The 24 first submissions produced 1 and 24 executable commands respectively. Both produced zero best combinations. Each best score was defined over 32 assignments, using a common set of 8,192 simulator seeds per assignment. These seeds improve scoring precision and do not add model trials. The model was DeepSeek V4.1 Flash with reasoning off. The scorecard also contains input plus output tokens and request durations in milliseconds. These measures exclude preparation.

### Experience and the cost of writing it

Each of 24 generated histories contains 21 turns and 532 actions. A fresh question batch follows the history. The evaluator knows the simulated rewards. Reviewers have access to prior actions and outcomes but never see their test questions. DeepSeek V4.1 Flash used high effort for review and low for execution. The same executor configuration saw the corresponding notes in a new context. All attempts remain, including three truncated work responses in B and four in C.

| Arm | Information available during review | Review calls per history |
|---|---|---:|
| A | Records in time order | 1 |
| B | Same records grouped by area | 1 |
| C | Each area separately plus a shared brief | 8 |
| D | No review and no notes | 0 |

The 16 digits in each review row cover two questions per area. Area order is combat, development, staffing, transfers, exploration, trading, rescue and delegation. The same execution request included one separately scored joint question. Token totals include the joint question and its response. The success denominator covers the 16 area questions only. No inference is drawn about a token price or wall time from these counts.

The original comparison was C against B. The main paper also reports the exploratory A against D contrast. The paired bootstrap samples 24 complete histories with replacement, using the same indices in both arms. The script uses 20,000 draws, seed 913 and the nearest-rank 2.5th and 97.5th percentiles. These descriptive intervals are conditional on the generated histories and recorded responses. They do not adjust for choosing a comparison after seeing the results.

**What would reuse have to buy?** A used 342,617 tokens for review and 284,967 for one round of work, producing 327 best choices. D used 218,922 for work and produced 130. With r equal-sized uses at unchanged quality and token counts, projected tokens per best choice in A are (342,617 / r + 284,967) / 327. At r = 1 this is 1,919 against 1,684 in D. At r = 2 the projection is 1,395. Only the first use was observed. A fresh round could behave differently, especially if the conditions that justified a lesson no longer hold. This calculation describes yield at two observed quality levels. It does not estimate cost at equal quality.

### Changing the model or the task

The reader study used the same eight simulated team-selection cases. Two models reviewed either ten or thirty battle records alongside other events. For each writer, history and record count, the stored note digest matched across readers. The scorecards contain the original reader and the other reader. There are 32 matched transfers, 16 no-note controls and 16 same-model chronological controls. Sixteen controls are left out of the transfer comparison because chronological notes did not cross readers. For those controls the models attained 5 and 3 best orders, with 8 and 7 valid respectively. A missed or truncated order stays in the denominator. The models differ in failure rate, so this study does not rank model ability.

An earlier study added a note derived from ten staffing exercises to seven other problems with three repeats at each of two effort settings. The model was DeepSeek V4.1 Flash. The original paired checks recorded equal initial requests after removing the note. Six tasks allowed complete success. In the seventh, supply was insufficient by construction. The six feasible tasks give 18 trials per setting. The complete archive includes all 21. Across all 21, mean execution-call seconds changed from 6.45 to 6.68 with reasoning off and 16.12 to 20.76 with low effort. The scorecard holds binary success, call counts and elapsed milliseconds for both conditions. The main paper does not use the reader study or this earlier study. Their scorecards stay here for reference.

## 3. Small decisions, Jev and calls to System 2

[delegation.json](delegation.json) holds the scores behind Sections 3.3, 3.4 and 4.2 of the paper. Situations, places, people, prompts and answers are left out. Except for `fastCallMs`, which is a plain list, and `jevCombinedQuestion`, which holds totals, each table has ordered columns followed by rows. Times are in milliseconds. All studies are retrospective, and none was preregistered.

### Running a front

`frontTask` has 300 rows, from ten turns of live play, two directives, five arms and three trials. The model is DeepSeek V4.1 Flash throughout. `standing` is the directive carried over from an earlier turn and `current` the one System 2 wrote that turn, shortened to one sentence. Each answer lists the orders for one front.

| Arm | What the model does |
|---|---|
| `thinking` | Low-effort reasoning, one answer, no correction |
| `feedback` | Reasoning off, one answer, one correction if the checker refuses an order |
| `steps1`, `steps2`, `steps3` | Reasoning off, one question after another. Tools and prompts were revised between versions, and the third may replan |

`valid` is the verdict of the game layer's checker on the final answer. It covers troop numbers, command limits, origins and destinations. In `feedback`, 54 of 60 answers were valid before the correction. The `thinking` arm had no correction, so its 59 of 60 is a first-attempt figure.

`followed` is scored only for `current`. The rules below were written after the answers had been seen, and each applies to every arm alike.

| Case | An answer follows the directive if it |
|---:|---|
| 1 | launches no attack and no sortie |
| 2 | sends troops to the city under siege, with no sortie and no attack |
| 3 | sends troops to the city under siege, with no attack |
| 4 | sends no troops to the city under siege and launches no attack |
| 5 | moves an officer to the assembly city and does not attack the target |
| 6 | attacks the target |
| 7, 9 | sends troops to the assembly city and launches no attack |
| 8 | moves an officer to the assembly city and launches no attack |
| 10 | launches no attack |

`frontTaskFirstRound` is an earlier round with a different description of the situation and no correction. Its numbers should not be subtracted from the later ones.

### Question size

`granularity` has 72 trials, from ten turns and two modified ones, three trials per arm. `together` asks where to draw troops from and who escorts them in one question. `separate` asks one after the other. `calls` counts model calls, `orders` the orders produced, `undone` the steps handed back to System 2 because no option fitted and `ruleBreaks` the orders that broke a limit stated in the question. The time System 2 would need for a returned step is not included, and nobody checked whether each return was justified. `fastCallMs` lists the length of 248 calls with reasoning off.

### Jev

- **Escorts.** `jevPairs` has the 100 escort questions where the fast model picked someone, and `jevStops` the 23 where it chose to stop. Jev saw the same options and its answers were only recorded. `jevDeclined` marks the cases where Jev also declined. Together they give 91 of 123. `jevCombinedQuestion` has the totals of an earlier round that asked whom to send and whether to stop as one question.
- **Offline.** `jevOffline` has one row per live archive and type of question, 276 questions in all. `fastWaits` counts the questions where the fast model chose to do nothing. `confident` counts a Jev confidence of at least 0.6. The questions come from 17 situations and are not independent.
- **Agreement.** Every comparison takes the fast model's choice as the reference. None of them measures whether that choice was good.

### Live play

- **Early turns.** `earlyTurns` has the 25 complete turns of five sessions. `system2Ms` sums the model calls of System 2 and `turnMs` runs from the start of the turn to the end of settlement. `commands` counts orders the game accepted.
- **Runs with Jev.** `live` has six runs. For each layer the first number counts decisions settled there and the second the accepted orders among them. The rows were copied from the test report of that version, and their totals match its totals.
- **Later campaign.** The 352 turns are defined in the [timing archive](README.md#definitions-for-the-timing-archive). There System 2's time is the logged planning phase and includes review during the turn.
- **Comparing the two periods.** Saved games, tools, settings and orders per turn all differ. The paper reports both periods and draws no causal conclusion.

## 4. A controlled upgrade test

**Proposed experiment, not yet run and not part of the main paper.** Cross two models with two interfaces. A is the original model with the original interface, B the original model with the improved one, C the newer model with the original interface and D the newer model with the improved one. Test two distinct claims. First, can tool design lower the effort required at fixed model capability? Second, does the gain survive when a newer model can already handle more of the original task?

1. Pick two models using a separate capability assessment and freeze the versions. Measure both across the same effort settings where supported. Reasoning levels within one model are a different experiment.
2. Use a development set to diagnose failures. Test three changes separately before combining them. Supply an exact fact, change the interface and supply past experience. Keep goals, authorities, valid final actions, total information available to inspection and grading fixed. Control for additional facts when a field previously had no equivalent.
3. Freeze the changes before testing either model. Pair held-out instances and option permutations across conditions. Randomize request order, start fresh conversations, record failures and repeat the full trials. Cluster repeats by underlying task instance.
4. Compare success and cost curves. At a prespecified target success rate, compare the least cost at which each condition meets it. If a condition never reaches the target, report it as unattained. Count preparation, retries, failed episodes, calls, tokens, tool time and elapsed time. Also measure the hardest tasks completed at a fixed budget. Use a separate validation set for choosing budgets.
5. Compare A with B and C with D. A positive gain for the original model alone is compatible with a workaround that expires. Positive gains for both support persistence for these models. A larger benefit for the newer model requires evidence about the difference of the two gains. A high score in D alone cannot distinguish model progress from interface progress.
6. Repeat the improvement procedure on a new domain. Rebuild its facts, tools, evidence and grader. Keep the controller and evaluation rule. Separately test whether a frozen lesson transfers. These are different questions.

In a field deployment the same outcome may have several excellent solutions. Grade the result and violations of genuine constraints. A specific human route can be an example without becoming the only correct answer.
