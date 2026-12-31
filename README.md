<p align="center"><img src="docs/assets/mark.svg" width="84" alt="Gamer Agent"></p>

<h1 align="center">Gamer Agent</h1>
<p align="center"><strong>Can we make a hard task simple enough for the model we already have?</strong></p>
<p align="center">A two-system agent with a shared plan, verifiable actions and reusable experience.</p>

<p align="center">
<a href="paper/Gamer-Agent.pdf"><strong>Read the paper</strong></a> ·
<a href="#quick-start">Run the demo</a> ·
<a href="docs/architecture.md">Architecture</a> ·
<a href="paper/method.md">Experiments</a> ·
<a href="README.zh-CN.md">简体中文</a>
</p>

![An animated harbor. The first ship requests four boxes but loads two. The second carries three. The lighthouse receives exactly five.](docs/assets/tidal-cargo.gif)

**The ship accepted four boxes. It sailed with two. Should the agent call its planner back?**

The lighthouse needs five. Once the shipping tool reports what actually left the dock, the next decision is one subtraction. Send three more. The same goal, the same acceptance test and a much easier decision.

Gamer Agent separates the work that needs judgment from the work a good tool can simplify. **System 2** sets the goal and decides what can change. **System 1** acts on current evidence and can interrupt execution to request a new decision. Both read the same versioned plan, observations, selected memories and last receipt.

## Quick start

From a checkout with **Node.js 22+**. The offline path has zero package dependencies, needs no API key and makes no model requests.

```sh
npm run demo       # run both environments and replay three traces
npm test           # test the runtime, examples and provider contract
npm run verify     # regenerate and check the deterministic experiments
```

The first command runs the same delivery twice with different evidence, then demonstrates a three-step change of plan. These are deterministic policies. The [optional model example](docs/models.md) connects the same interfaces to an HTTPS model endpoint.

## One plan, two ways to finish

![Two matched delivery attempts. One sends a single extra box and falls short. The other reads the actual load and sends three.](docs/assets/compare.gif)

Both controllers made two accepted shipments. Only one met the contract. The measurement that matters here is the **delivered quantity**. In the full study, reading an exact freight manifest worked just as well as reading the tool receipt.

## Interrupt a plan without losing it

![The relay sends to B, temporarily diverts to E for slots 7 to 9 and returns to B at slot 10.](docs/assets/relay.gif)

A signal identifies the regular destination once. At slot 7 the relay must switch to rescue traffic. At slot 10 the alarm clears. The planner can restore the previous destination because it recorded **what was paused and when to reconsider it**.

Try it in a JavaScript module at the repository root.

```js
import { runEpisode, replay } from './src/index.mjs';
import { relayCase, signalRelay } from './examples/signal-relay/index.mjs';

const { trace, result } = await runEpisode(relayCase());
console.log(result);  // { won: true, errors: 0, failedReturn: false }

for (const event of trace.filter(e => e.type === 'plan')) {
  console.log(event.plan.revision, event.plan.stage);
}
await replay(trace, signalRelay());  // checks every event in a fresh sandbox
```

## When should the executor ask again?

<p align="center"><img src="paper/figures/calendar.svg" width="820" alt="With three calls, the best fixed calendar solves two of 120 cases. Reviewing on both alarm transitions solves all 120."></p>

In a 24-slot relay, **three well-timed planning calls** matched planning every slot. We also computed the strongest fixed calendar for every budget, including irregular schedules. See [Appendix A of the timing report](paper/Timing-Report.pdf) for the proof and [all 24 witnesses](evaluation/frontier.json) for the schedules.

| Timely signal, 120 cases | Planner calls per case | Entire sequence correct |
|---|---:|---:|
| Review every slot | 24 | 120 / 120 |
| Best fixed three-call calendar | 3 | 2 / 120 |
| Review on changes, erase destination | 3 | 60 / 120 |
| Review on changes, retain destination | 3 | **120 / 120** |
| Authorize both branches at opening | 1 | **120 / 120** |

The one-call policy has broader authority. The fixed-calendar optimum is computed separately from the runtime grid. **Delay the alarm by one slot and every tested relay policy fails the exact mission.** More frequent planning cannot supply evidence that has yet to arrive.

These are finite controller experiments. The counts measure planner invocations. They tell us nothing by themselves about model intelligence, latency or token savings.

## Same controller, different tasks

A roster that assigns the same worker twice cannot be fixed by changing later shifts. A pipeline with incompatible types has the same property. **Tell the agent where the conflict starts** and it can skip a whole set of bad answers.

![A four-shift example. Giving the conflict position reduces complete proposals from five to two. Checking one choice at a time uses only five fields.](paper/figures/prefix.svg)

On solvable four-step inputs, returning the first conflict reduced mean submissions by **32.9% in scheduling** and **58.1% in data conversion**. All answers matched an independent enumerator. A first-try success saves no submissions. These are deterministic protocol measurements.

```sh
node evaluation/interfaces.mjs --runtime   # all 135,648 episodes via runEpisode
```

[Run the experiment](evaluation/interfaces.mjs) · [Inspect the counts](evaluation/interfaces.json) · [Read the assumptions](paper/method.md)

## Under the hood

![System 2 revises the mandate. System 1 chooses an operation. The environment validates it and supplies the next observation.](paper/figures/architecture.svg)

| Component | Role |
|---|---|
| [Runtime](src/core/agent.mjs) | Own one ordered interaction with the environment |
| [Plan](src/core/plan.mjs) | Keep objectives identifiable across revisions and pauses |
| [Notebook](src/memory/notebook.mjs) | Select source-attributed experience for both roles |
| [Replay](src/core/replay.mjs) | Detect the first event that differs from a recorded run |
| [Provider](src/providers/chat.mjs) | Bind either role to a model, independently |

[Build an environment](docs/adapters.md) · [Follow the complete decision sequence](docs/architecture.md) · [Connect a model](docs/models.md)

## Evidence and scope

An archived model test exposed the limit of better formatting. Per-person choices made **24 of 24** orders executable, up from **1 of 24**. None scored best. In a separate study, a low-effort executor with chronological review notes chose a best option **327 of 384** times, up from **130**. Preparing the notes raised first-use cost. [Section 3 of the paper](paper/Gamer-Agent.pdf) separates valid commands, good decisions and cost.

This reference implementation grew out of a long-running game project. Of **352 complete turns** in one historical deployment, **87** included actions without a fresh planner call, while **47** reopened a decision during execution. The run included operator guidance and multiple software versions. Only [aggregate counts](evaluation/field.json) are included. These data motivate the design and do not evaluate this release.

We also recovered [three earlier single-agent sessions](paper/README.md). For consecutive routine commands, the median gap was **18.22 s** in the earlier Harness session and **4.17 s** in the later two-system campaign. The tools changed too. The second tool call alone took 61.4% of the earlier elapsed time. [Figures 4–6 of the timing report](paper/Timing-Report.pdf) separate tool time, workload and changes over a long session.

The public examples use original environments. The distribution excludes private integrations, commercial game assets, personal traces and domain-specific playbooks.

- [Technical report · PDF](paper/Gamer-Agent.pdf) and [editable manuscript](paper/manuscript.md)
- [Methods and upgrade experiment](paper/method.md), [2,900 control runs](evaluation/cases.jsonl) and [reproduction guide](paper/README.md)
- [Limitations and safety boundaries](SECURITY.md) and [contribution guide](CONTRIBUTING.md)

**Release candidate** · Local review build. License selection and public distribution are pending.
