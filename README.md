<h1 align="center"><img src="docs/assets/mark.svg" width="42" alt=""> Gamer Agent</h1>

<p align="center"><strong>Can we make a hard task simple enough for today’s models to do well?</strong></p>

<p align="center">
<a href="#why-we-built-it">Why</a> ·
<a href="#how-it-works">How it works</a> ·
<a href="#does-it-help">Results</a> ·
<a href="#try-it">Try it</a> ·
<a href="paper/Gamer-Agent.pdf">Paper</a> ·
<a href="README.zh-CN.md">简体中文</a>
</p>

Gamer Agent is a framework for tasks that take many steps and last a long time. Two kinds of model share the work. **System 2** thinks slowly and sets the goal. **System 1** answers quickly and works through the steps, and it calls System 2 back when something happens that the plan did not cover.

We develop and test it in the strategy game *Romance of the Three Kingdoms IX*. We have also checked the same ideas on small tasks such as rosters, shipping and routing signals.

[![Live play in Romance of the Three Kingdoms IX. System 2 decides to move troops first, then System 1 issues one order after another. Click for the full-quality clip.](docs/assets/live/turn-242.en.webp)](docs/assets/live/turn-242.en.mp4)

This is recorded live play. The AI is on turn 242 of a campaign as the warlord Liu Bei, and each turn covers ten days in the game. The line under the picture shows who is acting. The orange dot is System 2, which thought for 11 seconds and chose to move troops from the rear to the front. The green dot is System 1, which then issued one order after another.

System 2’s thinking plays at 4×. System 1 plays at 1×. The clip leaves out 31 seconds of a nearly still screen, and the [full version](docs/assets/live/turn-242-full.en.mp4) has no cuts.

## Why we built it

*Romance of the Three Kingdoms IX* is a turn-based strategy game. You lead one faction, and a campaign can run for hundreds of turns. Each turn brings a few big questions, such as whom to attack and what to defend. It also brings a long list of small ones, such as who escorts a convoy, who farms and who recruits.

In our early version, one large reasoning model handled all of it. It thought hard, and it was slow. Over 25 turns that we measured, it was called eight times per turn on average. Its thinking took a median of more than five minutes and filled two thirds of the turn.

The time was wasted in two places.

- **Small questions were treated as large ones.** Once the candidates and their limits are listed, choosing an escort means picking from two or three names. Mixed in with strategy, that question went to the slowest model.
- **The direction was decided again when it had not changed.** The goal is often the same from one turn to the next, and the large model still judged the whole situation afresh.

People do not play this way. We work out what this turn is for, click through it, and stop to think again only when something surprises us. In *Thinking, Fast and Slow*, the psychologist Daniel Kahneman calls the quick kind of thought System 1 and the slow kind System 2. This project borrows both names.

The usual question about a hard task is how much stronger the model has to be. We turned it around. **Can we make the task simple enough for the model we already have?**

## How it works

There are two ideas. Make each decision small, then separate fast from slow.

![Above, one large model thinks every step through from the start. Below, System 2 sets the goal, System 1 makes a run of small decisions, and System 2 returns only when something changes.](paper/figures/idea.svg)

### Make each decision small

A goal is split into subtasks, and each subtask into small decisions. A decision is small enough when three things hold. The numbers it needs are in view, the answer is a pick from a few options, and a wrong pick shows at once.

Here is an offline trial on a situation taken from live play. The city of Ande is under attack and has to be held. Nobody can execute “hold the city” directly, so it becomes four questions. Will it hold? Where should reinforcements come from? Who escorts each of the two columns? The program works out travel times, spare troops and command limits, and the model only chooses. It answered all four with reasoning off, in 9.3 seconds.

![The goal of holding Ande becomes four small decisions. Will it hold, where to draw troops from, and who escorts each of two columns. The tool lays out the facts and options for each.](paper/figures/breakdown.svg)

How hard a question is depends largely on what the tool says. Suppose five boxes must be delivered. The first ship asks to load four and only two fit. If the tool just replies “accepted”, the model believes one box is missing. If it replies “two loaded”, the model knows to send three. The goal is the same and the model is no stronger, yet the task has become easier.

### Separate fast from slow

Once decisions are small, System 1 can keep going. System 2 writes the plan and steps back. The plan lists the goals, their status and how success will be judged. Both systems read the same record, so System 1 never has to guess what System 2 had in mind, and System 2 can see what has already been done when it returns.

System 1 calls System 2 back in three situations.

- The conditions behind the plan have changed.
- No workable step can be found within the plan’s limits.
- A choice would trade one goal against another.

Otherwise the plan stands and System 2 is left alone. The [architecture guide](docs/architecture.md) has the full diagram.

### One turn from start to finish

Back to the recording, step by step.

1. **The situation.** There is fighting at Beiping on the front. Behind it, the city of Ye holds 191,336 troops and only three officers.
2. **System 2 sets the direction.** It thinks once, for 11 seconds. Too many troops sit in the rear and none were moved last turn, so this turn ships troops first and sees to domestic work second.
3. **System 1 moves the troops.** It looks up garrisons and transport options, rewards two officers and sends three convoys with 50,000 troops toward the front.
4. **System 1 runs the cities.** It settles 16 routine matters in eleven cities, such as training, farming and recruiting.
5. **The result.** All 20 orders are accepted, the last one 88 seconds after the first. The three convoys arrive the following turn.

Twenty orders took one act of slow thinking. The [order-by-order record](docs/live-demo.md) lists the time and content of each.

## Does it help?

### The same 24 seconds

[![An earlier single agent beside the later two systems, both at real speed. In 24 seconds the left side adds one order and the right side adds six. Click for the full-quality clip.](docs/assets/live/twenty-four-seconds.en.webp)](docs/assets/live/twenty-four-seconds.en.mp4)

On the left is a recording from early November, when one agent did everything. On the right are the two systems in late December. Both have just trained their troops to a morale of 96, and both farm next. Over the following 24 seconds the left side completes **1 order** and the right side **6**. Both play at 1× with every wait left in.

The tools, models and game positions differ, so the gap cannot all be credited to the split. [How we timed it](docs/live-demo.md#how-we-timed-it)

### What we measured

A recording gives only an impression. The table shows the measurements from the paper. Jev is a model that writes no text. Given a few options, it says which one it would pick and how confident it is.

| Question | Result | Keep in mind |
|---|---|---|
| Does it work with reasoning off? | Planning a battle front takes a median of **5.6 s** instead of 32.3, and all 60 answers were valid | 27 of 30 followed the plan, against 30 of 30 with reasoning on |
| Can a judgment-only model help? | On 185 confident answers, Jev agreed with the fast model **94%** of the time | Agreement is not correctness |
| Does a clearer tool matter? | Exact deliveries rise from 28 to **140** of 140 cases | Run by fixed rules, with no model involved |
| How often is System 2 needed? | **426 calls** over 352 live turns and 4,822 orders | The system kept changing and had human guidance |
| Is a split faster by itself? | **No.** In 11 paired simulations the two systems completed fewer orders per minute every time | In most pairs both systems were equally slow, so there was no time to save |

The last row matters. The time saved comes from the gap between fast and slow. The split pays only when System 2 is clearly slower or more expensive than System 1.

### What we have not shown

- We have not run a full comparison from the same opening to see whether the split or a single agent reaches the same result first.
- System 1 has been DeepSeek V4.1 Flash with reasoning off, or Jev. Smaller general models are untested.
- System 1 is still unsteady on judgments that involve the whole situation. We asked the first question in the figure, whether Ande would hold, six times. Only the run shown said no. Questions like that belong to System 2.
- Developers improved the tools over many rounds, and that time is not counted.

The [paper](paper/Gamer-Agent.pdf) states the conditions of each experiment. The [reproduction guide](paper/README.md) says what can be rerun and what can only be recomputed.

## Try it

You need **Node.js 22 or later**. There is nothing to install and no API key. From the repository root, this command runs two small tasks from start to finish.

```sh
npm run demo
```

The first is the delivery described above, which needs exactly five boxes. It runs twice, and the only difference is what the tool says. The notes on the right are added here.

```text
TIDAL CARGO    /    request             plan by what was requested
Gull    requested 4   loaded unknown    the first ship asks for 4
Sail    requested 1   loaded 1          the second sends only 1
Settled 3/5   SHORT BY 2

TIDAL CARGO    /    receipt             plan by what was loaded
Gull    requested 4   loaded 2          the first ship took 2
Sail    requested 3   loaded 3          the second sends 3
Settled 5/5   COMPLETE
```

The second is a signal relay. Packets normally go to one fixed destination. An alarm diverts them for a while, and then they must return to the original route. It tests whether an interrupted goal is remembered.

The demo uses written rules in place of a model, so it is free and gives the same result every time. `npm test` runs the tests. `npm run verify` reruns and checks the deterministic experiments.

### Play with a real model

DeepSeek Harness (DSH) is DeepSeek’s open-source agent harness. The Liu Bei campaign in the recording ran in a game preset inside it. Install this repository in DSH as a local plugin, open a new chat, select **游戏模式** (game mode) and ask “Play `tidal-cargo`.” System 2 plans in the chat, System 1 carries out the steps, and every receipt can be opened. It uses the model you have set up in DSH, which may cost money. [Installation](docs/dsh.md)

## Use it on your own task

A good fit has three features. It takes many steps, its goal holds for a while, and the result of each step can be read back. If the options cannot be listed, or if every step affects the whole, the slow model still has to do the thinking.

To connect a new task you write an adapter. It tells the framework what the situation is, which operations are available and what each one did. [Bring an environment](docs/adapters.md) explains how, with two worked examples. Either system can be any model, or an ordinary rule. See [Connecting a model](docs/models.md).

## Questions

**Do System 1 and System 2 have to be different models?**<br>
No. In the paper, System 2 is a large model with reasoning on. System 1 is the same model with reasoning off, or Jev, or a rule.

**Can I play *Romance of the Three Kingdoms IX* with this download?**<br>
No. The repository holds the general framework, two original small tasks and the DSH plugin. The part that connects to the game is not public.

**Does it get better with practice?**<br>
Experience can be written down as notes for System 1 to use again. In one experiment, review notes raised the best choices from 130 to 327 of 384. Improving the tools themselves is still done by a developer between runs.

## What is in this repository

| Location | Contents |
|---|---|
| [src/](src) | The framework, with the run loop, plans, notes and replay |
| [examples/](examples) | The delivery and signal relay tasks |
| [integrations/dsh/](integrations/dsh) | The DSH plugin |
| [evaluation/](evaluation) | Experiments you can rerun and anonymous data |
| [paper/](paper/README.md) | The paper in English and Chinese, figures and the reproduction guide |
| [docs/](docs) | Architecture, adapters and the live record |

Read the [safety boundaries](SECURITY.md) before running it on anything real. To take part, see [Contributing](CONTRIBUTING.md).

---

<sub>No license has been chosen yet. Game footage comes from the project’s own recordings of *Romance of the Three Kingdoms IX*. All rights to the game belong to Koei Tecmo and the respective owners.</sub>
