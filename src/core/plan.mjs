// Objectives retain an identity across reviews. Omission cannot silently retire one.
const states = new Set(['active', 'paused', 'achieved', 'retired', 'failed']);
const closed = new Set(['achieved', 'retired', 'failed']);

export function requireText(value, field) {
  if (typeof value !== 'string' || !value.trim()) throw new TypeError('Missing ' + field);
}

export function revise(previous, proposal) {
  const { stage, rationale, objectives } = structuredClone(proposal);
  requireText(stage, 'stage');
  requireText(rationale, 'rationale');
  if (!Array.isArray(objectives)) throw new TypeError('Missing objectives');
  const ids = new Map();
  for (const goal of objectives) {
    requireText(goal.id, 'objective id');
    if (ids.has(goal.id)) throw new Error('Duplicate objective ' + goal.id);
    requireText(goal.goal, 'goal');
    if (!Array.isArray(goal.keyResults) || !goal.keyResults.length)
      throw new Error('Missing key results');
    for (const kr of goal.keyResults) requireText(kr, 'key result');
    if (!states.has(goal.status)) throw new Error('Invalid status');
    if (goal.status === 'paused') requireText(goal.resumeWhen, 'resumeWhen');
    ids.set(goal.id, goal.status);
  }
  for (const old of previous?.objectives ?? []) {
    if (!ids.has(old.id)) throw new Error('Missing disposition for ' + old.id);
    if (closed.has(old.status) && ids.get(old.id) !== old.status)
      throw new Error('Closed goal ' + old.id);
  }
  if (!objectives.some((g) => g.status === 'active')) throw new Error('No active objective');
  return { revision: (previous?.revision ?? 0) + 1, stage, rationale, objectives };
}

export function authorize(plan, proposal, seen) {
  if (proposal.revision !== plan.revision) throw new Error('Stale plan revision');
  requireText(proposal.id, 'operation id');
  if (seen.has(proposal.id)) throw new Error('Duplicate operation id');
  requireText(proposal.tool, 'tool');
  if (!proposal.args || typeof proposal.args !== 'object' || Array.isArray(proposal.args)) {
    throw new TypeError('Expected an argument object');
  }
  if (!plan.objectives.some((g) => g.id === proposal.objective && g.status === 'active')) {
    throw new Error('Action requires an active objective');
  }
}
