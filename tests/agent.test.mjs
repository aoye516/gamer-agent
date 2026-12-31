import test from 'node:test';
import assert from 'node:assert/strict';
import { runEpisode, notebook, replay } from '../src/index.mjs';
import {
  cargoCase,
  cargoPlanner,
  cargoExecutor,
  tidalCargo,
} from '../examples/tidal-cargo/index.mjs';

const changeAction = (patch) =>
  runEpisode({ ...cargoCase(), executor: (view) => ({ ...cargoExecutor(view), ...patch }) });

test('authorization ties a tool action to a current revision', async () => {
  await assert.rejects(changeAction({ revision: 0 }), /Stale/);
});
test('one operation id cannot dispatch twice', async () => {
  await assert.rejects(changeAction({ id: 'same' }), /Duplicate operation/);
});
test('work needs an active objective', async () => {
  await assert.rejects(changeAction({ objective: 'absent' }), /active objective/);
});
test('goals require a checkable result and paused goals require a return condition', async () => {
  for (const [patch, expected] of [
    [{ keyResults: [] }, /key results/],
    [{ status: 'paused' }, /resumeWhen/],
  ]) {
    await assert.rejects(
      runEpisode({
        ...cargoCase(),
        planner: (v) => {
          const p = cargoPlanner(v);
          Object.assign(p.objectives[0], patch);
          return p;
        },
      }),
      expected,
    );
  }
});
test('a revision cannot silently drop a prior goal', async () => {
  await assert.rejects(
    runEpisode({
      ...cargoCase(),
      planner: (v) => {
        const p = cargoPlanner(v);
        if (v.plan) p.objectives[0].id = 'changed';
        return p;
      },
      executor: () => ({ type: 'reconsider', reason: 'new terms' }),
    }),
    /Missing disposition/,
  );
});
test('review retains the last receipt and executes only a new decision', async () => {
  const e = await runEpisode({
    ...cargoCase(),
    executor: (v) =>
      v.lastReceipt && v.plan.revision === 1
        ? { type: 'reconsider', reason: 'confirm gap', tool: 'ship', args: { boxes: 1 } }
        : cargoExecutor(v),
    planner: async (v) => {
      if (v.plan) assert.equal(v.lastReceipt.result.loaded, 2);
      return cargoPlanner(v);
    },
  });
  assert.equal(e.plan.revision, 2);
  assert.deepEqual(
    e.trace.filter((e) => e.type === 'receipt').map((e) => e.result.loaded),
    [2, 3],
  );
  assert.deepEqual(await replay(e.trace, tidalCargo()), e.result);
});
test('observer and executor changes cannot alter the recorded plan', async () => {
  const e = await runEpisode({
    ...cargoCase(),
    onEvent: (e) => {
      if (e.plan) e.plan.revision = 100;
    },
    executor: (v) => {
      const choice = cargoExecutor(v);
      v.plan.objectives.length = 0;
      return choice;
    },
  });
  assert.equal(e.trace[1].plan.revision, 1);
  assert.equal(e.plan.objectives.length, 1);
});
test('a preview refusal cannot trigger an effect', async () => {
  let hits = 0;
  const c = cargoCase();
  c.environment.act = () => hits++;
  await assert.rejects(
    runEpisode({ ...c, executor: (v) => ({ ...cargoExecutor(v), args: { boxes: 100 } }) }),
    /Invalid/,
  );
  assert.equal(hits, 0);
});
test('an ambiguous external failure is recorded once, never retried', async () => {
  let hits = 0;
  const events = [],
    c = cargoCase();
  c.environment.act = async () => {
    hits++;
    throw Error('unknown outcome');
  };
  await assert.rejects(runEpisode({ ...c, onEvent: (e) => events.push(e) }), /unknown outcome/);
  assert.equal(hits, 1);
  assert.equal(events.at(-1).type, 'unresolved');
});
test('cancel between intent and dispatch', async () => {
  const ctrl = new AbortController(),
    c = cargoCase();
  let hits = 0;
  c.environment.act = () => hits++;
  await assert.rejects(
    runEpisode({
      ...c,
      signal: ctrl.signal,
      onEvent: (e) => {
        if (e.type === 'proposed') ctrl.abort();
      },
    }),
    /abort/i,
  );
  assert.equal(hits, 0);
});
test('replay rejects live adapters and any changed receipt', async () => {
  const e = await runEpisode(cargoCase());
  await assert.rejects(replay(e.trace, {}), /isolated/);
  await assert.rejects(replay(e.trace, tidalCargo({ loaded: 1 })), /Divergence/);
});
test('the two roles receive the same memory with source intact', async () => {
  const db = notebook();
  db.remember({
    id: '1',
    source: 'player',
    tags: ['shoal'],
    claim: 'Measure what actually sailed.',
  });
  db.remember({ id: '2', source: 'episode', tags: ['other'], claim: 'Unrelated note.' });
  const memories = notebook(db.export()).recall(['shoal']);
  assert.equal(memories.length, 1);
  const check = (v) => assert.equal(v.memories[0].source, 'player');
  await runEpisode({
    ...cargoCase(),
    memories,
    planner: (v) => {
      check(v);
      v.memories.length = 0;
      return cargoPlanner(v);
    },
    executor: (v) => {
      check(v);
      return cargoExecutor(v);
    },
  });
});
