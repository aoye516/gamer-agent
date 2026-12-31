import { authorize, requireText, revise } from './plan.mjs';

function checkObservation(observation) {
  if (typeof observation?.done !== 'boolean') throw new TypeError('Observation requires done');
  return structuredClone(observation);
}

/**
 * A serial owner. One operation per executor choice. Each role sees a detached
 * snapshot. Any unknown external outcome ends the run without automatic retry.
 */
export async function runEpisode({
  mission,
  environment,
  planner,
  executor,
  memories = [],
  onEvent,
  signal,
}) {
  requireText(mission, 'mission');
  const trace = [],
    seen = new Set();
  const record = async (type, details) => {
    const event = structuredClone({ seq: trace.length, type, ...details });
    trace.push(event);
    if (onEvent) await onEvent(structuredClone(event));
  };
  const check = () => signal?.throwIfAborted();
  check();
  let observation = checkObservation(await environment.reset());
  let plan = null,
    lastReceipt = null,
    review = { reason: 'opening' };
  const shared = {
    mission,
    memories: structuredClone(memories),
    tools: structuredClone(environment.tools ?? []),
  };
  const snapshot = () =>
    structuredClone({
      ...shared,
      observation,
      plan,
      lastReceipt,
      review,
      actions: seen.size,
    });
  await record('start', { ...shared, observation });

  while (!observation.done) {
    check();
    if (review) {
      plan = revise(plan, await planner(snapshot(), signal));
      await record('plan', { plan, review });
      review = null;
    }
    check();
    const choice = structuredClone(await executor(snapshot(), signal));
    check();
    if (choice.type === 'reconsider') {
      requireText(choice.reason, 'reconsideration reason');
      review = { reason: choice.reason, evidence: choice.evidence ?? null };
      await record('reconsider', { revision: plan.revision, ...review });
      continue;
    }
    if (choice.type !== 'act') throw new Error('Expected act or reconsider');
    authorize(plan, choice, seen);
    if (environment.preview) {
      const verdict = await environment.preview(structuredClone(choice));
      if (verdict?.valid !== true)
        throw new Error('Invalid operation: ' + (verdict?.reason ?? choice.tool));
    }
    seen.add(choice.id);
    await record('proposed', { choice });
    check();
    let outcome;
    try {
      outcome = await environment.act(structuredClone(choice));
      if (typeof outcome?.accepted !== 'boolean') throw new Error('Malformed receipt');
    } catch (error) {
      await record('unresolved', { id: choice.id });
      throw error;
    }
    lastReceipt = { id: choice.id, result: structuredClone(outcome) };
    await record('receipt', lastReceipt);
    observation = checkObservation(await environment.observe());
    await record('observed', { observation });
  }

  const result = structuredClone(await environment.score());
  await record('settled', { result });
  return { result, trace, plan };
}
