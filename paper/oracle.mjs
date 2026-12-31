// Independent closed-form predictions. No imports from the runtime or benchmark.
export function predictions() {
  const result = [];
  for (const [policy, b] of Object.entries({
    request: 8,
    receipt: 1,
    manifest: 1,
    bin1: 1,
    bin2: 2,
    bin4: 4,
    bin8: 8,
  })) {
    let won = 0,
      errors = 0;
    for (let c = 2; c <= 8; c++) {
      const q = Math.floor(c / b),
        r = c % b;
      won += 4 * Math.ceil(c / b);
      errors += (4 * (q * b * (b - 1) + r * (r - 1))) / 2;
    }
    result.push({
      study: 'cargo',
      policy,
      lag: 0,
      n: 140,
      won,
      errors,
      excess: 0,
      plans: 140,
      moves: 280,
    });
  }
  for (const lag of [0, 1])
    for (const [policy, p] of Object.entries({
      fixed: 24,
      every1: 1,
      every2: 2,
      every4: 4,
      every8: 8,
      event: 1,
      forget: 1,
      conditional: 1,
    })) {
      let won = 0,
        errors = 0,
        failedReturn = 0;
      // The policy tracks a shifted, quantized interval of high alarm.
      const edge = (t) => Math.min(25, 1 + p * Math.ceil((t + lag - 1) / p));
      for (const home of ['A', 'B'])
        for (let s = 2; s <= 21; s++)
          for (let d = 1; d <= 3; d++) {
            const lo = edge(s),
              hi = edge(s + d);
            const overlap = Math.max(0, Math.min(s + d, hi) - Math.max(s, lo));
            const erased = policy === 'forget' && home === 'B';
            const wrong = d + (hi - lo) - 2 * overlap + (erased ? 25 - hi : 0);
            errors += wrong;
            won += Number(!wrong);
            failedReturn += Number((lo <= s + d && s + d < hi) || (erased && hi <= s + d));
          }
      const plans = ['event', 'forget'].includes(policy)
        ? 360 - 2 * lag
        : policy === 'conditional'
          ? 120
          : 120 * Math.ceil(24 / p);
      result.push({
        study: 'relay',
        policy,
        lag,
        n: 120,
        won,
        errors,
        failedReturn,
        plans,
        moves: 2880,
      });
    }
  return result;
}
