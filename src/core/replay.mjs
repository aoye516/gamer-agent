import { isDeepStrictEqual } from 'node:util';
import { runEpisode } from './agent.mjs';

// Re-execute decisions against a fresh DETERMINISTIC sandbox. Do not pass a live adapter.
export async function replay(trace, environment) {
  if (environment.replaySafe !== true)
    throw new Error('Replay requires an isolated, replaySafe environment');
  if (trace[0]?.type !== 'start' || trace.at(-1)?.type !== 'settled')
    throw new Error('Incomplete trace');
  let cursor = 0;
  const { mission, memories } = trace[0];
  const episode = await runEpisode({
    mission,
    memories,
    environment,
    planner: () => trace[cursor].plan,
    executor: () => {
      const next = trace[cursor];
      return next.type === 'reconsider'
        ? { type: 'reconsider', reason: next.reason, evidence: next.evidence }
        : next.choice;
    },
    onEvent: (event) => {
      if (!isDeepStrictEqual(event, trace[cursor]))
        throw new Error('Divergence at event ' + cursor);
      cursor++;
    },
  });
  if (cursor !== trace.length) throw new Error('Trailing records');
  return episode.result;
}
