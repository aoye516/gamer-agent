import { randomUUID } from 'node:crypto';
import { runEpisode } from '../../src/index.mjs';
import { revise } from '../../src/core/plan.mjs';

// One continuous episode. A planner call parks the loop until the next DSH tool call.
// No action is replayed to reconstruct the state at a review.
export function episode({ game, mission, environment, route, executor }) {
  const controller = new AbortController();
  const state = { phase: 'new', game, route, executorCalls: 0, operations: [] };
  const status = () => structuredClone(state);
  let pending, reply;

  function planner(view) {
    controller.signal.throwIfAborted();
    pending = Promise.withResolvers();
    Object.assign(state, view, { phase: 'review', ticket: randomUUID() });
    reply(status());
    return pending.promise;
  }

  function execute(view, signal) {
    state.executorCalls++;
    return executor(view, signal);
  }

  function record(event) {
    if (event.type === 'plan') state.plan = event.plan;
    if (event.type === 'proposed') {
      state.operations.push({ choice: event.choice });
      state.actions++;
    }
    if (event.type === 'receipt') {
      state.operations.at(-1).receipt = event.result;
      state.lastReceipt = { id: event.id, result: event.result };
    }
    if (event.type === 'observed') state.observation = event.observation;
  }

  function finish(phase, details = {}) {
    Object.assign(state, details, { phase });
    reply(status());
  }

  async function advance(signal, proceed) {
    signal?.throwIfAborted();
    const ready = Promise.withResolvers();
    reply = ready.resolve;
    const abort = () => controller.abort();
    signal?.addEventListener('abort', abort, { once: true });
    state.phase = 'running';
    delete state.review;
    delete state.ticket;
    try {
      proceed();
      return await ready.promise;
    } finally {
      signal?.removeEventListener('abort', abort);
    }
  }

  function check(ticket) {
    if (state.phase !== 'review' || state.ticket !== ticket)
      throw new Error('Stale review ticket. Read game_status before deciding again.');
  }

  return {
    status,
    open(signal) {
      if (state.phase !== 'new') throw new Error('Episode already opened');
      return advance(signal, () => {
        runEpisode({
          mission,
          environment,
          planner,
          executor: execute,
          onEvent: record,
          signal: controller.signal,
        }).then(
          ({ result }) => finish('settled', { result }),
          (error) => {
            if (controller.signal.aborted) finish('stopped');
            else finish('failed', { error: error?.message ?? 'Episode failed' });
          },
        );
      });
    },
    submit({ ticket, ...plan }, signal) {
      check(ticket);
      // A correctable schema error must not consume a review or start the executor.
      revise(state.plan, plan);
      return advance(signal, () => {
        state.operations = [];
        pending.resolve(structuredClone(plan));
      });
    },
    stop(ticket) {
      check(ticket);
      return advance(undefined, () => {
        controller.abort();
        pending.reject(controller.signal.reason);
      });
    },
  };
}
