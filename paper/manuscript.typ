#import "report.typ": *

#show: report.with(
  lang: "en",
  title: "Gamer Agent",
  subtitle: "Adapting the Task to the Model",
  authors: "Gamer Agent Project",
  abstract: [
    When a task gets harder, we usually ask how much stronger the model has to be. Turn the question around. Can the task be made simple enough for today's models to do it well?

    Gamer Agent is a general agent framework built around that question. The goal and the acceptance test stay as they are. What changes is the form in which the task reaches the model.

    *First, make each decision small.* A goal is broken down until each step is a choice among listed options. Tools compute the facts, lay out the options and say exactly what went wrong, so all that is left for the model is to choose. With reasoning switched off, one model then settled an allocation problem with many constraints in a median of 5.6 seconds, against 32.3 with it on. Every order was valid and nine in ten answers followed the plan, against ten in ten with reasoning on. Jev, a model that returns judgments and writes no text, can take over part of the work. Where Jev was confident, 94% of its answers matched those of the model with reasoning off, and they took about a quarter as long.

    *Second, separate fast from slow.* System 2, a large model with reasoning on, sets only the goal and its limits. System 1 works through the steps from the same plan and calls System 2 back when the plan no longer holds.

    Shipping, rostering, data conversion and relay tasks all run on one controller, which contains no rule written for any of them. The longest trial took place in a commercial strategy game, where 352 turns and 4,822 orders needed 426 calls to System 2, and 87 turns needed none.
  ],
)

= Introduction

When an agent struggles with a complex task, the usual remedy is a stronger model that thinks the whole problem through at every step. This works, and it is expensive. The longer the task, the more steps it has, and each one is charged at the price of the deepest thinking.

Yet most steps in a complex task are not complex themselves. Restocking a chain of shops comes down to which shop will run out, which warehouse should supply it and which truck should go. Filling a roster comes down to who is still free for this shift. The hard part is that the facts are scattered, the options are not listed and nobody says where a failed attempt went wrong, so the model has to fill in all of it by itself. Tools can do that work. The more they do, the smaller the judgment left for the model, and the more models are able to make it.

We began by measuring the cost. The test bed is _Romance of the Three Kingdoms IX_, a turn-based strategy game that brings the difficulties of long tasks together in one place. A campaign runs for hundreds of turns with a dozen or more orders in each. People and supplies are always short, opponents act as well, and the effect of a decision may show only many turns later. At first the large model set the strategy and also managed the details of every column. Over 25 turns it was called eight times per turn on average. Its thinking took a median of more than five minutes and filled two thirds of the turn.

Two kinds of thought are wasted here. One is *treating small questions as large ones*. Choosing who should deliver a load is a matter of two or three names once the candidates and their capacities are listed, yet it is mixed in with the whole picture and answered by the slowest model. The other is *deciding the direction again when it has not changed*. The goal is often the same from one turn to the next, and the large model still judges the whole situation afresh.

Neither kind is peculiar to games. Any task with many steps and goals that last for a while may suffer from both. Gamer Agent answers each with one idea (@fig-idea). These are the two contributions of this report.

*Idea 1: make each decision small, so that a small model can make it quickly and well.* A goal is split into subtasks, and each subtask into small decisions. Tools then pose each question properly. They compute the facts, list the options and explain any mistake. At that size a model can answer with reasoning off, and some questions can go to a judgment-only model such as Jev.

*Idea 2: separate fast from slow, so that the large model is rarely needed.* System 2 sets the goal and its limits. System 1 keeps working from the plan. As long as the plan holds, System 2 is left alone.

#plate("idea")[*Two ways to stop overpaying for thought.* (a) Rust is the large model thinking, blue a small and fast model choosing, gray the tools at work. Lengths are schematic and do not show measured time. (b) What System 2 is asked. (c) What System 1 is asked.]

#block(sticky: true)[*Main results*]
- *Reasoning can be switched off.* With small questions and errors returned by the tool, the same model needed about a sixth of the time. All its orders were valid and nine in ten followed the plan.
- *Jev can take the questions it is sure of.* At a confidence of 0.6 or more it matched the model with reasoning off on 94% of choices, at 0.61 seconds per question on average.
- *A clear tool removes the guesswork.* In the shipping task, once the receipt stated the quantity actually loaded, exact deliveries rose from 28 to all 140 cases.
- *The large model is seldom called.* The live campaign made one call to System 2 for every 11 orders. Turns without a call took a median of 163 seconds, against 221 with one.
- *The framework carries over.* One controller runs all four public tasks and contains no rule written for any of them.
- *Splitting the roles is not faster by itself.* If both systems are equally slow, there is no time to save. In eleven paired simulations the split controller completed fewer orders per minute every time. @limits-section gives the conditions.

= How Gamer Agent works

== Where the time is saved

Both ideas act on the same bill. Let System 2 be called $N_2$ times at $t_2$ seconds each, and System 1 $N_1$ times at $t_1$. The time a task spends on thinking is roughly

$ T approx N_1 t_1 + N_2 t_2. $

When one large model does everything, every step is charged at $t_2$. The first idea moves most steps to $t_1$ and pushes $t_1$ down. The second makes $N_2$ small. Neither works alone. If decisions are too large, System 1 cannot take them and keeps calling System 2 back. If the goal is unclear, the task cannot be broken down at all.

== Two systems and one record

@fig-two-roles(a) follows one run. _System 2_ writes the plan, which lists the goals, their status and how success will be judged. _System 1_ picks one step at a time under an active goal. Either role can be filled by anything that answers questions. In this report System 2 is a large model with reasoning on. System 1 is the same model with reasoning off, or Jev, or a rule.

Both systems read the same record of the plan, the current situation, the last receipt and selected notes from experience (@fig-two-roles(b)). This matters. System 1 never has to guess what System 2 had in mind, and System 2 returns to find what has already been done.

#plate("two-roles")[*The structure of Gamer Agent.* (a) Operations pass down the column one at a time. The blue loop returns each receipt to the record. The rust loop asks System 2 to review the plan. (b) What the record holds. (c) The runtime dispatches an operation only if it cites the current plan version, an active goal and an unused identifier. (d) Between runs, a developer improves the tools from the recorded trace.]

Before each step the runtime checks that the plan version is current, that the goal is still active and that the identifier is new (@fig-two-roles(c)). Afterwards the receipt and the new situation go into the record. If a tool cannot say whether an operation took effect, the run stops. Nothing is retried automatically.

== What a new task has to bring

The framework contains no rule that belongs to a particular task. Plans, records, checks and reviews work the same way everywhere. A new task brings three things. Its *tools* compute facts, list options and report results. Its *knowledge* is a store of experience to select from. Its *acceptance test* reads only the final outcome. @tab-domains lists the five kinds of task in this report.

#grid-table("domains", float: false,
  [*Five kinds of task, broken down in the same way.* Fixed rules make the choices in the first four, which test whether the framework carries over and say nothing about model ability. Models make them in the strategy game, which ran on an early version of this project whose adapter is not public.],
  (auto, 1fr, 1.2fr, 1.15fr), (left, left, left, left),
  ([Task], [One small decision], [What the tool states], [What counts as done]),
  [Shipping], [How many boxes next], [What the last ship loaded], [Delivery equals contract],
  [Rostering], [Who takes this shift], [Which shift clashes first], [Shifts full, no repeats],
  [Data conversion], [Which converter here], [Where types first mismatch], [The whole chain fits],
  [Relay], [Where this packet goes], [When the alarm starts, stops], [All 24 packets correct],
  [Strategy game], [Where from, who goes], [Distances, reserves, limits], [Orders accepted, progress],
)

== One handover in live play

The strategy game shows best how the two systems work together. Take turn 242 of one campaign. There is fighting at Beiping on the front. Behind it, the city of Ye holds 191,336 troops and only three officers.

System 2 thought once, for 10.9 seconds. Its judgment was that too many troops sat in the rear and none had been moved the turn before, so this turn should ship troops first and see to domestic work second.

System 1 did the rest. It looked up garrisons and transport options, sent three columns with 50,000 troops toward the front and then settled 16 routine matters in eleven cities. This took four model calls and 34.5 seconds. The game accepted 20 orders, the last one 88 seconds after the first. All three columns arrived the following turn.

Twenty orders took one act of large-model thinking. The next two sections explain why System 1 can carry the rest, and when System 2 has to come back.

= Idea 1: decisions a small model can make

== How small is small enough?

A decision can go to System 1 if it meets three conditions.

+ *The facts are there.* The numbers it needs are in view, with nothing left to look up or calculate.
+ *The options can be listed.* The answer is a pick from a list or a number within stated bounds.
+ *Mistakes show at once.* The tool refuses a wrong choice, or the receipt reveals it.

@fig-breakdown shows a real case from the strategy game. The goal is to hold Ande, which is under attack. It first becomes a judgment. Is anything short, and by how much? Once the shortfall is known, the next question is where to make it up from. The last two ask who should go. Travel times, spare troops and command limits are all computed by the program. Leling is 13 days away and would arrive too late, and the option says so. The model only has to weigh one option against another. It answered all four questions with reasoning off, in 9.3 seconds from start to finish.

#plate("breakdown")[*One goal becomes four small decisions.* One of six offline trials on a situation taken from live play. Filled dots mark the chosen options. Jev answered the escort questions alongside. Its answers were recorded for comparison and did not affect the run.]

In another field the questions stay the same. For a chain of shops they are which shop will run out and by how much, which warehouse should supply it and which truck should go. Only the numbers the tool has to work out are different.

Arithmetic belongs to the program and judgment to the model. The line matters most for small models. Jev's developer likewise advises keeping counting, arithmetic and date comparison in code @jev.

== Let the tool pose the question

How hard a question is depends largely on what the tool says. One more sentence from the tool can spare the model a whole stretch of reasoning. @tab-tools lists four such changes. Each changed one thing and left the goal and the acceptance test alone.

#grid-table("tools", float: false,
  [*Four improvements to a tool.* Fixed rules ran the first two over every case. DeepSeek V4.1 Flash ran the last two. Submissions are counted on solvable four-step inputs.],
  (auto, 1.45fr, 1.25fr), (left, left, left),
  ([The tool adds], [Example], [Effect]),
  [What happened], [The receipt states the quantity loaded], [Exact deliveries 28 → 140 of 140],
  [What went wrong], [The reply names the first conflict], [Submissions down 32.9% and 58.1%],
  [One option per row], [Left or right beside each name], [Valid orders 1 → 24 of 24],
  [Past experience], [Review notes in chronological order], [Best choices 130 → 327 of 384],
)

@fig-same-goal illustrates the second change with a roster of four shifts on which nobody may work twice. Trying the options in order, the first submission is AABD. If the tool says only that it is rejected, the model has to work out which shift is wrong, which other rosters fail for the same reason and whom to try next. If the tool adds that shift 2 repeats A, the first two questions are settled, because no roster that starts with AA can pass. Only the replacement for shift 2 is left, and five submissions become two.

#plate("same-goal")[*One roster, two replies.* The goal, the options and the order of trying them are the same in (b) and (c). Underlining marks the clash. Blue questions are left for the model. Gray ones are answered by the reply.]

The four changes do different work. The first three make the question clear. Only the last improves the judgment itself. With one option per row all 24 orders became valid, and not one was the best available. Knowing how to write a choice down is different from knowing what to choose. Choosing well takes experience, which System 2 can write once for System 1 to use again and again.

For now a developer improves the tools between runs (@fig-two-roles(d)). The developer reads the trace, finds the step that went wrong, changes one thing and retests against the same goal.

== Does it still work with reasoning off?

*The same model with and without reasoning.* We needed a question that is hard enough, where stocks, people, distances and risk all have to be weighed together. The live records are full of them. We took ten turns and asked one question about each. How should this front be run this turn? The answer covers how many troops each city keeps, whom to move, how much to ship and whether to attack. System 2's directive came in two wordings and every case was run three times, giving 60 answers per arm. Both arms used DeepSeek V4.1 Flash. One reasoned at low effort and answered once. The other had reasoning off, and if an order could not be carried out, the tool returned the reason and allowed one correction.

With reasoning off, 54 answers were valid at the first attempt, and the other six were all put right once the reason was given. The reasons were specific, for example that Ande had 14,967 troops while the officers named could lead only 10,000. The median time was 5.6 seconds, against 32.3 with reasoning on (@fig-small-models(a)).

A valid order still has to do what System 2 asked. For 30 of the answers the directive could be checked item by item. With reasoning off, 27 followed it. With reasoning on, all 30 did. The model took about a sixth of the time and strayed from the plan about once in ten.

#plate("small-models")[*Faster answers on the same questions.* (a) Ten live turns, 60 answers per arm. Vertical lines mark medians. (b, c) 276 questions from 17 live situations. The fast model is DeepSeek V4.1 Flash with reasoning off. Agreement is measured against the fast model and does not mean correctness.]

*A model that only judges.* Jev writes no text. It returns a probability for each listed option @jev. We gave the same 276 questions to Jev and to DeepSeek V4.1 Flash with reasoning off, called the fast model from here on. They made the same choice on 226, or 82%. On the 185 questions where Jev's confidence was at least 0.6 they agreed on 174, or 94%. On the other 91 agreement fell to 57% (@fig-small-models(b)). Jev took 0.61 seconds per question on average and the fast model 2.55.

On 161 of these questions the fast model chose to do nothing, which is easier to agree on. In the daily business of running each city, 84 of 116 choices matched, or 72%. Among the 69 of these where Jev was confident, 65 still matched. Confidence can therefore serve as the signal for handing over. If it is high, Jev decides. If it is low, that one question goes to the fast model.

Jev also shows how single-minded a question has to be. At first we asked whom to send and whether to stop as one question, and Jev agreed with the fast model on 39% of 297. Asked as two questions, they agreed on 74% of 123. The two rounds did not use identical questions, so the comparison shows only a direction. Even when asked separately, of the 23 times the fast model judged it better to stop, Jev declined to pick anyone only four times. It is good at choosing among options. Whether to stop is a question for the level above.

== Is smaller always better?

No. Every extra question is an extra wait.

In a separate set of reinforcement trials, where to draw troops from and who should escort them could be asked together or apart. Together they took 1.3 model calls and 5.2 seconds per trial. Apart they took 5.1 calls and 9.0 seconds. When asked apart, however, the model looked at the limits once more at the escort step. Of 108 orders from the combined question, 8 broke a stated limit. Of 106 from the separate ones, 3 did. It also stopped more often. It handed 22 steps back to System 2 because no option fitted, against 1 when asked together. The time System 2 would then need is not part of the 9.0 seconds.

We also tried running the front one step at a time. That gave 59 valid answers, with 29 of 30 following the plan, the closest to reasoning on. It took a median of about 26 seconds, so nearly all the time saved was spent again.

Three rules of thumb follow. Ask together the questions that rest on the same facts. Give a step that touches risk or a prohibition a second look of its own. Ask unrelated questions at the same time.

= Idea 2: call the large model rarely

== When should System 2 come back?

Once decisions are small, System 1 can keep going. It calls System 2 back in three situations. The conditions behind the plan have changed, no workable step can be found within its limits, or a choice would trade one goal against another. Otherwise the plan stands.

A small task lets us count exactly how many calls this saves. A relay sends one packet in each of 24 slots, and the regular destination is announced only at the start. At some point an alarm sounds for one to three slots, during which packets must go to E instead. Destinations, starting times and durations make 120 cases, and a case is solved only if all 24 packets are routed correctly.

Asking System 2 at every slot solves all 120 cases with 24 calls each. Asking only when the alarm starts and stops also solves all 120, with 3 calls (@fig-review(a)). What counts is the timing, far more than the number. If the 3 calls are fixed in advance, the best possible schedule solves only 2 cases (@fig-review(b)). @proofs has the derivation.

#plate("review")[*Reviewing on change against reviewing by the clock.* (a) Three policies on one of the 120 cases. All three solve every case when the alarm is seen in time. (b) The gray line is the best fixed schedule for each number of calls. The filled point is review on change. The open point is a plan that authorizes both routes from the start.]

Calling System 2 less often rests on two things. *The interrupted goal must stay in the plan.* If the plan drops the regular destination when the alarm sounds, solved cases fall from 120 to 60. *The change must be seen in time.* If the alarm arrives one slot late, no policy solves a single case, not even one that reviews at every slot.

== How often is it called in live play?

@fig-calls compares two periods of live play. Early on, System 2 handled both strategy and detail. Over 25 turns it was called 8.1 times per turn and took 68% of the time. Later it handled only goals and limits. Over 352 complete turns it was called 426 times, or 1.2 times per turn, and took 7% of the time.

#plate("calls")[*How often the large model is needed.* (a, b) Each early dot is one turn. Only the mean is shown for the later period. The means in (b) are ratios of total time. Tools, saved games and settings also changed between the periods. (c) Turns of the same campaign, grouped by whether System 2 was called. Thin lines run from the 10th to the 90th percentile, thick lines cover the middle half and circles mark medians.]

Tools, saved games and model settings all changed between the two periods, and the early turns contained more orders. The gap cannot all be credited to the split. Per 100 orders, System 2 was called 33 times in the early period and 9 times in the later one.

Within the later campaign, 87 turns made no call to System 2. They took a median of 163 seconds and carried 14.1 orders each. The other 265 took 221 seconds and carried 13.6. When turns are matched on the number of orders, those without a call were faster in 26 of 31 groups. Difficult turns are more likely to need System 2 in the first place, and we cannot rule out that this explains part of the difference.

*Who makes the small decisions?* Jev took part in six further live runs, with 110 turns and 1,816 small decisions (@tab-layers). Rules, Jev and the fast model are tried in that order, and a question moves up only if a level cannot settle it. Jev settled 30% of them. System 2 settled 7 directly and spent nearly all of its 120 calls on setting goals.

#grid-table("layers", float: false,
  [*Who settled 1,816 small decisions.* Six live runs combined. Many questions are answered by doing nothing, so there are fewer accepted orders than decisions.],
  (1.6fr, auto, auto, auto), (left, right, right, right),
  ([Settled by], [Decisions], [Share], [Orders accepted]),
  [Rules], [240], [13%], [67],
  [Jev], [544], [30%], [149],
  [Fast model, reasoning off], [1,025], [56%], [434],
  [System 2, directly], [7], [0.4%], [1],
)

These runs test whether the division of labor works. They do not measure playing strength. Four of the six ended with the player's faction eliminated, and the other two reached their planned length.

== When does the split not pay? <limits-section>

By $T approx N_1 t_1 + N_2 t_2$, the saving comes from the gap between $t_1$ and $t_2$. If both systems are equally slow the gap is zero, and the handover itself is a cost.

Eleven paired simulations happened to test this. Within a pair, both controllers had the same model, random seed and opening. One did everything, the other was split in two. In ten pairs the all-in-one model and System 2 both had reasoning off, so neither was slower than System 1, and the split controller had shorter turns in only two. In the eleventh, the all-in-one model and System 2 reasoned at low effort. The split cut the time per turn from 39.7 to 20.3 seconds. But it completed 83 orders against 332 and ended with one city fewer. In all eleven pairs the split controller completed fewer orders per minute (@tab-pairs).

The split therefore has two conditions. System 2 must be clearly slower or more expensive than System 1. And System 1 must finish the work rather than hand over the turn after a few orders. A shorter turn is not the same as a faster task. The measure that counts is the time taken to reach the same result.

= Limitations

*How general it is.* The four public tasks show that the framework carries over. They do not show that the gains are the same everywhere. Rules make the choices in them, and all the model studies come from the strategy game and simulated problems modeled on it. In a new field the breakdown and the tools have to be built again, and the time saved has to be measured again.

*What counts as a small model.* System 1 in this report is DeepSeek V4.1 Flash with reasoning off, or Jev. We have not tested a general model with fewer parameters. Agreement between Jev and the fast model is not accuracy either. One audit found that Jev's confidence is a rescaling of its top probability and no independent estimate of uncertainty @jevaudit. How confidence relates to accuracy has to be checked again for each new task.

*Some judgments are unstable.* The first question in @fig-breakdown asks whether the city will hold. It was asked six times. Only this once was the answer no. The other five trials sent no troops, while System 2 had chosen to reinforce in the live game. A judgment that affects the whole position belongs in the goal, where System 2 can make it.

*No complete comparison yet.* We have not run a whole task from the same opening to see whether the split or the all-in-one controller reaches the same result first. The live data come from a system that kept changing and had human guidance. They show that the division of labor runs, and how often the large model was called.

*Tool building is not counted.* The hours developers spend improving tools should be spread over the number of times those tools are used.

The approach suits tasks with many steps, goals that last for a while and results that can be read back after each step. Where options cannot be listed, or every step affects the whole, the work still belongs to System 2.

= Related work

*Breaking down tasks and improving interfaces.* ReAct interleaves reasoning with action @react. SWE-agent showed that the design of the interface changes what the same model can do in software engineering @sweagent, and later work separates the effect of the harness from that of the model @harness. Tam et al. found that strict output formats can weaken reasoning @format. We come at it from the other side and ask how small a question must be, and how clear the tool, before reasoning can be left out.

*Fast and slow thinking.* The two systems take their names from Kahneman @kahneman. SwiftSage switches between a small imitation model and a large planner @swiftsage. Talker-Reasoner gives conversation and planning to separate roles @talker. FrugalGPT passes each query through a chain of models to save cost @frugal. In Gamer Agent the handover depends on a versioned plan. System 1 acts while it holds and passes the question up when it does not. Recomputing only on events is also a long-standing idea in control theory @event.

*Learning from experience.* Voyager stores skills as code @voyager. Reflexion and ExpeL distill past attempts into written lessons @reflexion @expel, and ACE maintains an evolving playbook @ace. We follow the same line, with System 2 writing the notes and System 1 using them.

= Conclusion

How much stronger does the model have to be? Often, no stronger at all. Break the goal into small decisions and let the tools state the facts, the options and the errors, and a model with reasoning off can handle most of them. The ones Jev is sure of can go to Jev. System 2 can then step back and appear only to set a goal, or when a goal no longer holds.

The two ideas belong together. Small decisions are what allow System 1 to take over, and the split is what turns that into time saved. The next step is a complete comparison from the same opening, to see whether this division of labor reaches the same result sooner.

Models will keep getting stronger. We have not measured what these changes will be worth then. Our expectation is that a fact stated clearly by a tool helps any model that reads it, and that the thinking saved can go to the judgments that are truly hard.

#heading(numbering: none)[References]
#references

#show: appendix

= Overview of studies and reproduction <studies>

#grid-table("evidence", float: false,
  [*Studies in this report.* Rerunnable studies can be repeated from the repository without a model. For the others the repository keeps anonymous scores or totals that reproduce the arithmetic.],
  (1.25fr, 1.2fr, 1.2fr, auto), (left, left, left, left),
  ([Study], [Who decides], [Size], [Repeatable]),
  [Shipment and relay (§3.2, §4.1)], [Rules], [140 and 120 cases], [Rerun],
  [Roster and conversion (§3.2)], [Search rule], [45,216 inputs], [Rerun],
  [Order format (§3.2)], [DeepSeek V4.1 Flash], [48 orders, 8 cases], [Scores],
  [Experience (§3.2)], [DeepSeek V4.1 Flash], [96 sessions, 24 histories], [Scores],
  [Running a front (§3.3, §3.4)], [DeepSeek V4.1 Flash], [360 answers, 10 turns], [Scores],
  [Reinforcement and escorts (§3.3, §3.4)], [DeepSeek V4.1 Flash, Jev 1.14], [72 trials, 420 paired questions], [Scores],
  [Jev offline (§3.3)], [DeepSeek V4.1 Flash, Jev 1.14], [276 questions, 17 situations], [Totals],
  [Live runs with Jev (§4.2)], [Rules, Jev, DeepSeek V4.1 Flash], [110 turns], [Totals],
  [Live campaigns (§1, §4.2)], [Several versions, human guidance], [25 early and 352 later turns], [Totals],
  [Paired simulation (§4.3)], [DeepSeek V4.1 Flash], [11 pairs], [Totals],
)

All model studies are retrospective and use material recorded during development. Raw conversations, recordings and the game adapter are not released.

The deterministic studies need Node.js 22 or later and no model. `npm run verify` regenerates the shipment and relay runs, the best schedules and the search study, and compares them with independent formulas and enumerators. `python3 paper/check_evidence.py` and `python3 paper/check_timing.py` recompute the statistics in this report from anonymous scores and totals.

= Proofs <proofs>

#proposition([sound skipping])[Let a proposal consist of $n$ choices, and suppose that a failure at step $i$ rules out every way of completing the first $i$ choices. Then, for any fixed order of the options, a search told the position $i$ skips only proposals that would fail. It returns the same answer as a search told only the verdict, and never needs more queries.]
#proof[Each choice comes from an ordered pair of options, and proposals are visited in lexicographic order. The $2^(n-i)$ proposals that share the first $i$ choices form one consecutive block. If a proposal fails at step $i$, no proposal in its block can pass, so skipping the rest of the block removes only failures. The proposals that are visited form a subsequence of the original ones and keep every passing proposal in its original order. If a solution exists, both searches find the same first one. If none exists, both exhaust the list and report that. The argument is the same for more than two options per step.]

The technique is known in constraint solving as backjumping @prosser. The guarantee lapses when an apparent conflict can still be repaired later, for example a budget deficit that a refund will cover.

*Fixed schedules.* In the relay, let a schedule plan at slot 1 and review at $r$ later slots, and let each plan name one destination. An alarm that starts at $s$ and lasts $d$ slots is served correctly exactly when both $s$ and $s + d$ are review slots. A missed start sends packet $s$ to the wrong place, and a missed end does the same to packet $s + d$. A schedule therefore handles as many alarms as it has pairs of later review slots at most three slots apart. The $j$-th later slot, counting from 0, has at most $min(3, j)$ earlier ones within that distance. With two regular destinations, the number of cases solved is at most
$ 2 sum_(j=0)^(r-1) min(3, j). $
For three calls, $r = 2$ and the bound is 2. A dynamic program over all schedules gives at most 118 cases for 23 calls and 120 for 24.

= Details of the tool improvements

*Receipts.* The contract exceeds the first ship's capacity by 1 to 4 boxes, capacities run from 2 to 8, and every possible first load is included, 140 cases in all. If the second ship makes up the difference to the quantity ordered, delivery is exact only in the 28 cases where the first ship happened to load in full. If it uses the reported load, all 140 are exact. A silent receipt with a separate manifest does equally well, so what matters is the fact and not the channel that carries it.

*Conflict position.* In the roster task nobody may work twice. In the conversion task neighboring types must match and the chain must turn type 0 into type 1. Each input has two to four ordered menus, each one of the 12 ordered pairs of distinct items from an alphabet of four. @fig-conflict and @tab-search compare three kinds of reply. If the first submission is already right, the position adds nothing. Checking step by step enters the fewest fields but needs more round trips. Naming the position is cheaper once a round trip costs more than 1.63 field entries for rosters or 1.89 for conversion.

#plate("conflict")[*What a conflict position saves.* Four-step inputs, all orders of the options included. (a, b) Mean queries, split by whether the first proposal passes, a later one passes or no solution exists. (c) Total cost on solvable inputs when a query costs as much as the given number of field entries. Solid lines are rosters and dotted lines conversion. Dots mark where conflict position and step by step cost the same.]

#let rows = json("../evaluation/interfaces.json")
#let fmt(x) = { let s = str(calc.round(x, digits: 2)); let p = s.split("."); if p.len() == 1 { s + ".00" } else { p.at(0) + "." + p.at(1) + "0" * (2 - p.at(1).len()) } }
#let comma(n) = { let s = str(n); if s.len() > 3 { s.slice(0, s.len() - 3) + "," + s.slice(s.len() - 3) } else { s } }
#let mean(task, n, method, metric) = {
  let r = rows.filter(r => r.task == task and r.n == n and r.stratum != "infeasible")
  fmt(r.map(r => r.at(method).at(metric)).sum() / r.map(r => r.cases).sum())
}
#grid-table("search", size: 8.6pt,
  [*Mean work on solvable inputs.* F is fields and Q is queries, for verdict only (V), conflict position (P) and step by step (S). For S the two coincide.],
  (1fr, auto, auto, auto, auto, auto, auto, auto, auto), (left, right, right, right, right, right, right, right, right),
  ([Task], [Steps], [Solvable / all], [F, V], [F, P], [F, S], [Q, V], [Q, P], [Q, S]),
  ..for (task, label) in (("roster", "Roster"), ("pipeline", "Conversion")) {
    for n in (2, 3, 4) {
      let r = rows.filter(r => r.task == task and r.n == n)
      let ok = r.filter(r => r.stratum != "infeasible").map(r => r.cases).sum()
      (label, str(n), comma(ok) + " / " + comma(r.map(r => r.cases).sum()),
        ..for metric in ("fields", "exchanges") { for m in ("whole", "indexed", "step") { (mean(task, n, m, metric),) } })
    }
  },
)

*One option per row.* DeepSeek V4.1 Flash with reasoning off gave each of five people one of two abilities, in eight cases under three note conditions. Asked for five symbols in order, it produced 1 valid order in 24. Asked for left or right beside each name, it produced 24. All 32 combinations of each case were scored on the same 8,192 random seeds, and no order in either format reached the best mean score. With so few orders this does not show that the format leaves quality untouched.

*Experience.* There are 24 histories, each with 21 turns and 532 actions. DeepSeek V4.1 Flash read one history at high effort and wrote notes without seeing the test questions. In a new conversation, the same model read the notes at low effort and answered 16 new questions. Best choices rose from 130 to 327 of 384, and all 24 histories improved (@fig-experience). Experience has a price. With the whole review charged to its first use, each best choice cost 1,919 tokens, against 1,684 without notes. Spread over two uses, the projected figure is 1,395. The comparison is exploratory.

#plate("experience")[*Notes from past play.* Chronological review against no notes, 24 histories with 16 questions each. (a) Best choices per area. (b) Each dot is one history. (c) Tokens for review and answers divided by best choices. Only the first use was observed. Open points assume unchanged quality.]

= Details of the small-decision studies <trials>

*Running a front.* The ten turns cover quiet periods, attacks, preparation and turns where it is unclear whether to strike. System 2's directive came in two forms, the standing one from an earlier turn and a new one written that turn. The game layer's checker decided whether an answer was valid, covering troop numbers, command limits, origins and destinations. Whether an answer followed the plan was scored only for the new directives. We wrote ten rules for this after seeing the answers, one per turn. For example, "reinforce Ande, no sorties" requires at least one column bound for Ande and no sortie or attack.

#grid-table("front", float: false,
  [*Five ways to ask about a front.* Each arm has 60 answers. Following the plan is scored on the 30 with a new directive. Tools and prompts changed between the three step-by-step versions.],
  (1.9fr, auto, auto, auto), (left, right, right, right),
  ([Arm], [Valid], [Follows plan], [Median seconds]),
  [Low-effort reasoning, one answer], [59 / 60], [30 / 30], [32.3],
  [Reasoning off, one correction from the tool], [60 / 60], [27 / 30], [5.6],
  [Reasoning off, step by step, version 1], [45 / 60], [24 / 30], [10.6],
  [Reasoning off, step by step, version 2], [56 / 60], [26 / 30], [21.6],
  [Reasoning off, step by step, version 3, may replan], [59 / 60], [29 / 30], [25.7],
)

An earlier round used a different description of the situation and returned no reasons. There, 18 of 30 answers were valid with reasoning off and all 30 with low-effort reasoning. Without the reasons, a model with reasoning off is more likely to give orders that cannot be carried out. The descriptions differ, so the numbers of the two rounds cannot be subtracted from each other.

*Reinforcement and escorts.* Ten turns and two modified ones were run 36 times under each way of asking. Broken limits include drawing troops from a city under attack and conscripting where this was ruled out. Jev answered the same escort questions for the record only. On the 100 questions where the fast model picked someone, Jev made the same pick 87 times.

*Offline comparison.* The 276 questions come from 17 situations in three live records. A script put each question to both models. One situation yields several questions, so they are not independent. @tab-jev lists the results by type.

#let offline = json("delegation.json").jevOffline.rows
#let kinds = (
  ("domestic_routine", "Daily business of a city"), ("appointment", "Appointments"), ("diplomacy", "Diplomacy"), ("stratagem", "Stratagems"),
  ("personnel", "Personnel"), ("officer_transfer", "Moving officers"), ("market_trade", "Buying and selling food"), ("corps_management", "Corps"),
  ("defense_response", "Defense"), ("unit_control", "Units in the field"),
)
#grid-table("jev", size: 8.6pt,
  [*Agreement between Jev and the fast model by type of question.* No action means that the fast model chose to do nothing.],
  (1.6fr, auto, auto, auto, auto), (left, right, right, right, right),
  ([Question], [Total], [No action], [Same choice], [Same, confidence ≥ 0.6]),
  ..for (key, label) in kinds {
    let r = offline.filter(r => r.at(1) == key)
    let s(i) = r.map(x => x.at(i)).sum()
    (label, str(s(2)), str(s(3)), str(s(4)) + " / " + str(s(2)), if s(5) == 0 { "—" } else { str(s(6)) + " / " + str(s(5)) })
  },
)

= Live and simulated data

*Two periods of live play.* The 25 early turns are the complete turns of five sessions on December 15. A turn runs from its start to the end of settlement, and System 2's time is the sum of its model calls, 202 in all. These turns accepted 611 orders. The 352 later turns come from one continuous campaign, where System 2's time is the planning phase logged by the runtime. The two periods differ in saved game, tools and settings. The timing supplement in the repository gives the inclusion rules, sensitivity checks and further measurements for the later campaign.

*Six runs with Jev.* Runs 1 to 4 started from the same Liu Bei save and ended in elimination on turns 17, 18, 19 and 20. Runs 5 and 6 started from a Sun Ce save and completed their planned 18 turns. The program was repaired once along the way.

#let live = json("delegation.json").live.rows
#grid-table("live", size: 8.6pt,
  [*Six live runs with Jev.* Each layer shows decisions settled and, of those, orders accepted.],
  (auto, auto, auto, 1fr, 1fr, 1fr, 1fr), (right, right, right, right, right, right, right),
  ([Run], [Turns], [System 2 calls], [Rules], [Jev], [Fast model], [System 2]),
  ..for r in live {
    let p(i) = str(r.at(i)) + " / " + str(r.at(i + 1))
    (str(r.at(0)), str(r.at(1)), str(r.at(3)), p(5), p(7), p(9), p(11))
  },
)

#let pairs = json("timing.json").simulatorPairs
#grid-table("pairs", size: 8.6pt,
  [*Paired simulations.* The logged model is deepseek-v4.1-flash. Effort applies to the all-in-one model and to System 2. System 1 always ran with reasoning off.],
  (auto, auto, 1fr, 1fr, 1fr, 1fr, auto), (right, right, right, right, right, right, right),
  ([Pair], [Turns], [Sec./turn, one], [Sec./turn, split], [Orders, one], [Orders, split], [Effort]),
  ..for (i, p) in pairs.enumerate() {
    let s(r) = fmt(r.elapsedMs / r.turns / 1000)
    (str(i + 1), str(p.solo.turns), s(p.solo), s(p.split), str(p.solo.accepted), str(p.split.accepted), p.thinking)
  },
)
