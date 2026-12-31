import { runEpisode } from '../src/index.mjs';
import { cargoCase } from '../examples/tidal-cargo/index.mjs';
import { relayCase } from '../examples/signal-relay/index.mjs';

export function* design() {
  for (const policy of ['request', 'receipt', 'manifest', 'bin1', 'bin2', 'bin4', 'bin8']) {
    for (let c = 2; c <= 8; c++)
      for (let g = 1; g <= 4; g++)
        for (let k = 1; k <= c; k++) {
          const channel = policy.startsWith('bin')
            ? { channel: 'bin', width: Number(policy.slice(3)) }
            : { channel: policy };
          yield [
            { study: 'cargo', policy, lag: 0, c, g, k },
            cargoCase({ capacity: c, gap: g, loaded: k, ...channel }),
          ];
        }
  }
  for (const lag of [0, 1])
    for (const policy of [
      'fixed',
      'every1',
      'every2',
      'every4',
      'every8',
      'event',
      'forget',
      'conditional',
    ]) {
      for (const home of ['A', 'B'])
        for (let s = 2; s <= 21; s++)
          for (let d = 1; d <= 3; d++) {
            yield [
              { study: 'relay', policy, lag, home, s, d },
              relayCase({ home, start: s, duration: d, lag }, policy),
            ];
          }
    }
}
export async function evaluate() {
  const rows = [];
  for (const [key, spec] of design()) {
    const { trace, result } = await runEpisode(spec);
    const count = (type) => trace.filter((e) => e.type === type).length;
    const moves = count('receipt'),
      plans = count('plan');
    if (
      moves !== count('proposed') ||
      trace.some((e) => e.type === 'receipt' && !e.result.accepted) ||
      plans !== count('reconsider') + 1
    )
      throw new Error('Incomplete protocol run');
    const fields =
      key.study === 'cargo'
        ? { errors: result.shortage, excess: result.excess }
        : { errors: result.errors, failedReturn: Number(result.failedReturn) };
    rows.push({ ...key, won: Number(result.won), ...fields, plans, moves });
  }
  return rows;
}

export function summarize(rows) {
  const groups = new Map();
  for (const { study, policy, lag, ...data } of rows) {
    const key = [study, policy, lag].join('/');
    if (!groups.has(key)) groups.set(key, { study, policy, lag, n: 0 });
    const group = groups.get(key);
    group.n++;
    for (const name of ['won', 'errors', 'failedReturn', 'excess', 'plans', 'moves']) {
      if (name in data) group[name] = (group[name] ?? 0) + data[name];
    }
  }
  return [...groups.values()];
}
