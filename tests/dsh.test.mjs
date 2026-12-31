import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { runInNewContext } from 'node:vm';
import { apply } from 'gamer-agent/dsh';
import { cargoExecutor, cargoPlanner } from '../examples/tidal-cargo/index.mjs';
import { relayPolicy } from '../examples/signal-relay/index.mjs';

const selection = { provider: 'fixture', model: 'planner', reasoningEffort: 'high' };

// Exercise the actual tool boundary with scripted DSH stream chunks, without a provider.
function harness(decide = cargoExecutor, config) {
  const tools = new Map(),
    calls = [];
  const llm = {
    async *stream(request) {
      const view = JSON.parse(request.messages[0].content[0].text);
      calls.push({ request, view });
      const choice = await decide(view, request.signal);
      if (Array.isArray(choice)) return yield* choice;
      const text = JSON.stringify(choice);
      yield { type: 'reasoning-delta', index: 0, text: 'not a decision' };
      yield { type: 'text-delta', index: 1, text: text.slice(0, 12) };
      yield { type: 'text-delta', index: 1, text: text.slice(12) };
      yield { type: 'block-end', index: 1, block: { type: 'text', text } };
      yield { type: 'finish', reason: { kind: 'stop' } };
    },
  };
  apply({ tools: { register: (tool) => tools.set(tool.name, tool) }, llm }, config);
  function chat(id) {
    const agent = {
      session: { id },
      model: { current: () => ({ ...selection, extra: 'private' }) },
    };
    return async (name, args = {}, signal) => {
      const tool = tools.get(name);
      const value = await tool.execute(args, { agent, signal });
      return JSON.parse(tool.output.render(args, value)[0].text);
    };
  }
  return { calls, tools, chat };
}

const open = (send, game = 'tidal-cargo') => send('game_open', { game });
const plan = (view, decide = cargoPlanner) => ({ ticket: view.ticket, ...decide(view) });

test('the installable DSH bundle adds a preset without changing the default', () => {
  const root = new URL('../', import.meta.url);
  const load = (path) => readFileSync(new URL(path, root), 'utf8');
  const manifest = JSON.parse(load('package.json'));
  const patch = load(manifest.dsh.bundle.patch);
  assert.match(patch, /@deepseek-ai\/dsh-agent-preset/);
  assert.match(patch, /name: gamer-agent\/dsh/);
  assert.doesNotMatch(patch, /agent-preset-registry|!!js/);
  // DSH reads the overview from the physical locale/ directory, independent of exports.
  for (const lang of ['en', 'zh']) {
    const { meta } = JSON.parse(load('locale/' + lang + '.json'));
    assert.ok(meta.title);
    assert.ok(manifest.files.includes(meta.detail));
    assert.match(load(meta.detail), lang === 'zh' ? /在 DeepSeek Harness 里玩/ : /DeepSeek Harness/);
  }
  assert.deepEqual([...harness().tools.keys()].sort(), [
    'game_open',
    'game_plan',
    'game_status',
    'game_stop',
  ]);
});

test('the current DSH route runs System 1, sharing the real receipt and plan', async () => {
  const { calls, chat } = harness();
  const send = chat('one');
  const opening = await open(send);
  assert.deepEqual(opening.route, selection);
  assert.equal(opening.review.reason, 'opening');
  assert.equal(calls.length, 0);
  const end = await send('game_plan', plan(opening));
  assert.equal(end.phase, 'settled');
  assert.equal(end.result.delivered, 5);
  assert.equal(end.executorCalls, 2);
  assert.equal(end.actions, 2);
  assert.deepEqual(
    end.operations.map((x) => x.receipt.loaded),
    [2, 3],
  );
  assert.deepEqual(calls[1].view.plan, end.plan);
  assert.equal(calls[1].view.lastReceipt.result.loaded, 2);
  assert.equal(calls[1].request.sessionId, 'one');
  assert.equal(calls[1].request.model, 'planner');
  assert.equal(calls[1].request.reasoningEffort, 'high');
  assert.equal(calls[1].request.extra, undefined);
  assert.equal(calls[1].request.messages.length, 1);
  assert.deepEqual(await send('game_status'), end);
  assert.equal(calls.length, 2);
});

test('a separate DSH executor can return control twice without replaying a slot', async () => {
  const policy = relayPolicy();
  const executor = { provider: 'fixture', model: 'fast', reasoningEffort: 'low' };
  const { calls, chat } = harness(policy.executor, { executor });
  const send = chat('relay');
  const start = await open(send, 'signal-relay');
  const alarm = await send('game_plan', plan(start, policy.planner));
  assert.equal(alarm.review.evidence.slot, 7);
  const clear = await send('game_plan', plan(alarm, policy.planner));
  assert.equal(clear.review.evidence.slot, 10);
  assert.equal(clear.plan.objectives[0].status, 'paused');
  const end = await send('game_plan', plan(clear, policy.planner));
  assert.equal(end.plan.revision, 3);
  assert.equal(end.result.won, true);
  assert.deepEqual(
    [alarm, clear, end].flatMap((r) => r.operations.map((x) => x.receipt.slot)),
    Array.from({ length: 24 }, (_, i) => i + 1),
  );
  assert.equal(calls.length, 26);
  assert.equal(end.executorCalls, calls.length);
  assert.ok(calls.every((c) => c.request.model === 'fast' && c.request.reasoningEffort === 'low'));
});

test('invalid or duplicate submissions cannot dispatch, restart or consume a review', async () => {
  const { calls, chat } = harness();
  const send = chat('one'),
    other = chat('two');
  await assert.rejects(open(send, '../../private'), /Unknown sandbox/);
  const start = await open(send);
  await assert.rejects(open(send), /already open/);
  assert.deepEqual(await other('game_status'), { phase: 'idle' });
  const second = await open(other);
  await assert.rejects(other('game_plan', plan(start)), /Stale/);
  const invalid = plan(start);
  invalid.objectives[0].keyResults = [];
  await assert.rejects(send('game_plan', invalid), /key results/);
  assert.deepEqual(await send('game_status'), start);
  assert.equal(calls.length, 0);
  const running = send('game_plan', plan(start));
  await assert.rejects(send('game_plan', plan(start)), /Stale/);
  assert.equal((await running).result.won, true);
  assert.equal((await other('game_stop', { ticket: second.ticket })).phase, 'stopped');
  const next = await open(send);
  await assert.rejects(send('game_plan', plan(start)), /Stale/);
  assert.equal((await send('game_stop', { ticket: next.ticket })).actions, 0);
  assert.equal(calls.length, 2);
});

test('an aborted tool cancels the in-flight model, with no dispatch or retry', async () => {
  const reached = Promise.withResolvers();
  const { chat, calls } = harness(
    (_, signal) =>
      new Promise((resolve, reject) => {
        signal.addEventListener('abort', () => reject(signal.reason), { once: true });
        reached.resolve();
      }),
  );
  const send = chat('cancel');
  const start = await open(send);
  const controller = new AbortController();
  const running = send('game_plan', plan(start), controller.signal);
  await reached.promise;
  controller.abort();
  assert.equal((await running).phase, 'stopped');
  assert.equal((await send('game_status')).actions, 0);
  assert.equal(calls.length, 1);
});

test('incomplete streams, malformed output and invalid actions stop without fallback', async () => {
  for (const [decide, problem] of [
    [
      () => {
        throw new Error('private provider detail');
      },
      /request failed/,
    ],
    [
      () => [{ type: 'finish', reason: { kind: 'error', failure: 'private provider detail' } }],
      /finish: error/,
    ],
    [() => [{ type: 'text-delta', index: 0, text: '{}' }], /incomplete/],
    [() => [{ type: 'finish', reason: { kind: 'stop' } }], /invalid JSON/],
    [(v) => ({ ...cargoExecutor(v), revision: 0 }), /Stale plan/],
    [(v) => ({ ...cargoExecutor(v), args: { boxes: 100 } }), /Invalid operation/],
  ]) {
    const { chat, calls } = harness(decide);
    const send = chat('failure');
    const state = await send('game_plan', plan(await open(send)));
    assert.equal(state.phase, 'failed');
    assert.match(state.error, problem);
    assert.doesNotMatch(JSON.stringify(state), /private provider detail/);
    assert.equal(state.actions, 0);
    assert.equal(calls.length, 1);
  }
});

test('a late abort from an earlier tool call does not cancel a new review', async () => {
  const policy = relayPolicy();
  const { chat } = harness(policy.executor);
  const send = chat('signals');
  const first = new AbortController(),
    second = new AbortController();
  const start = await send('game_open', { game: 'signal-relay' }, first.signal);
  first.abort();
  const alarm = await send('game_plan', plan(start, policy.planner), second.signal);
  second.abort();
  await assert.rejects(send('game_stop', { ticket: start.ticket }), /Stale/);
  const end = await send('game_plan', plan(alarm, policy.planner));
  assert.equal(end.review.evidence.slot, 10);
  await send('game_stop', { ticket: end.ticket });
});

test('the DSH plan card renders receipts from the tool result without making calls', async () => {
  const { chat, calls } = harness();
  const send = chat('card');
  const input = plan(await open(send));
  const result = await send('game_plan', input);
  const source = readFileSync(new URL('../integrations/dsh/client.js', import.meta.url), 'utf8');
  for (const lang of ['en', 'zh-CN']) {
    let render;
    const slots = {
      inject: (_, register) => register(),
      register({ name, key }, view) {
        assert.equal(name, 'tool.call.toolview');
        assert.equal(key, 'game_plan');
        render = view;
      },
    };
    const react = { createElement: (_, props, ...children) => children.join(' ') };
    const load = ({ factory }) => factory(() => react).apply({ slots });
    runInNewContext(source, {
      window: { __ModuleLoader__: { load } },
      document: { documentElement: { lang } },
    });
    const block = {
      call: { argsRaw: JSON.stringify(input) },
      content: [{ text: JSON.stringify(result) }],
    };
    const text = render({ phase: 'result', block });
    assert.match(text, lang === 'en' ? /System 1 · 2\/2 accepted/ : /系统一 · 2\/2 单受理/);
    assert.ok(text.includes(input.objectives[0].keyResults[0]));
    assert.match(text, /requested 4.*loaded 2.*delivered 5/);
    assert.match(text, /"executorCalls": 2/);
    const failed = render({
      phase: 'result',
      block: { ...block, isError: true, content: [{ text: 'rejected' }] },
    });
    assert.match(failed, /rejected/);
    assert.doesNotMatch(failed, /2\/2/);
  }
  assert.equal(calls.length, 2);
});
