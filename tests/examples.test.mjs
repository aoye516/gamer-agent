import test from 'node:test';
import assert from 'node:assert/strict';
import { runEpisode, replay } from '../src/index.mjs';
import { cargoCase, tidalCargo } from '../examples/tidal-cargo/index.mjs';
import { relayCase, signalRelay } from '../examples/signal-relay/index.mjs';

test('the manifest and exact receipt give the same outcome', async () => {
  for (const [channel, expected] of [
    ['receipt', 5],
    ['request', 3],
    ['manifest', 5],
  ]) {
    const e = await runEpisode(cargoCase({ channel }));
    assert.equal(e.result.delivered, expected);
    assert.equal(e.trace.find((r) => r.type === 'observed').observation.delivered, 0);
  }
});
test('a request-only history does not reveal which world the policy is in', async () => {
  const runs = await Promise.all(
    [1, 2, 3, 4].map((loaded) => runEpisode(cargoCase({ channel: 'request', loaded }))),
  );
  for (const e of runs) assert.deepEqual(e.trace.slice(0, 6), runs[0].trace.slice(0, 6));
});
test('excess fails at settlement', () => {
  const env = tidalCargo({ loaded: 4 });
  env.reset();
  const send = (boxes) => env.act({ tool: 'ship', args: { boxes } });
  send(4);
  send(2);
  assert.equal(env.score().won, false);
  assert.equal(env.score().excess, 1);
  assert.throws(() => send(1));
});
test('a suspended route resumes at the first clear signal', async () => {
  const e = await runEpisode(relayCase());
  const snapshots = e.trace.filter((r) => r.type === 'plan');
  assert.deepEqual(
    snapshots.map((r) => r.plan.objectives[0].status),
    ['active', 'paused', 'active'],
  );
  assert.deepEqual(
    snapshots.map((r) => r.review.evidence?.slot ?? 1),
    [1, 7, 10],
  );
  assert.equal(e.result.won, true);
  assert.deepEqual(await replay(e.trace, signalRelay()), e.result);
});
test('one-call conditional authority matches all-slot control on a timely alarm', async () => {
  for (const [policy, calls] of [
    ['conditional', 1],
    ['every1', 24],
    ['event', 3],
  ]) {
    const e = await runEpisode(relayCase({}, policy));
    assert.equal(e.result.errors, 0);
    assert.equal(e.trace.filter((r) => r.type === 'plan').length, calls);
  }
});
test('lag at the boundary can move the last review beyond the horizon', async () => {
  const e = await runEpisode(relayCase({ start: 21, duration: 3, lag: 1 }));
  assert.equal(e.plan.revision, 2);
  assert.equal(e.result.errors, 2);
});
test('erasure fails only the B half of a matched pair', async () => {
  for (const home of ['A', 'B'])
    assert.equal((await runEpisode(relayCase({ home }, 'forget'))).result.won, home === 'A');
});
