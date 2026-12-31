# Bring an environment

The core never asks what a box, destination or alarm means. It asks for a snapshot, an operation and an outcome. The environment can implement synchronous or asynchronous methods.

## Run the smallest adapter

Run from the project root with Node.js 22 or later.

```js
import { runEpisode } from './src/index.mjs';

let total;
const view = () => ({ done: total === 2, total });
const environment = {
  tools: [{ name: 'increment', args: {} }],
  reset() { total = 0; return view(); },
  observe: view,
  preview({tool}) { return {valid: tool === 'increment' && total < 2}; },
  act({tool}) {
    if (tool !== 'increment' || total >= 2) throw Error('Invalid action');
    total++;
    return {accepted: true, total};
  },
  score() { return {won: total === 2, total}; }
};
const episode = await runEpisode({
  mission: 'Count to two',
  environment,
  planner: () => ({
    stage: 'Count', rationale: 'Advance one step per move.',
    objectives: [{id: 'O1', status: 'active', goal: 'Count to two', keyResults: ['total equals 2']}]
  }),
  executor: ({plan, actions}) => ({
    type: 'act', revision: plan.revision, objective: 'O1',
    id: String(actions + 1), tool: 'increment', args: {}
  })
});
console.log(episode.result);
```

## Adapter checklist

1. Use serializable plain data throughout. Provide tool names, argument descriptions and relevant mechanics to the policy.
2. Separate a requested operation, its acceptance, the amount actually affected, and the settled result. Do not expose future observations to a controller.
3. Keep preview read-only. Revalidate in the effectful method. Put domain rules at this boundary.
4. Return terminal state from reset or observe. Include completion metrics in score.
5. Use a fresh operation identifier for each decision. Never retry an unknown outcome blindly.
6. Test invalid moves, partial effects, delayed settlement and a changed objective. Exercise replay only against deterministic, isolated state.

## Reconsideration

An executor can return an object like the following in place of an operation.

```js
({ type: 'reconsider', reason: 'The agreed route is unavailable',
   evidence: { currentRouteOpen: false } })
```

The planner receives this question in `review` and must issue a full updated plan. A question cannot smuggle through another tool call. Carry forward paused goals with a `resumeWhen` clause.

## Memory by explicit selection

```js
import { notebook } from './src/index.mjs';
const notes = notebook();
notes.remember({
  id: 'lesson-1', source: 'operator', tags: ['fulfillment'],
  claim: 'Check the delivered amount before scheduling the final shipment.',
  evidence: ['example-run/receipt-1']
});
const memories = notes.recall(['fulfillment']);
// Pass memories to runEpisode. Save notes.export() in host-owned storage if needed.
```

The host decides which evidence to keep and which tags to retrieve. Entries can be mistaken or contradictory. Keep original sources available for review.
