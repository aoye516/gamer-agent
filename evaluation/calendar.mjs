// Post-protocol analysis. Optimize every fixed calendar, including uneven ones.
// Only the previous three choices can contribute new completed intervals.
export function frontier() {
  let states = new Map([['0/0', { mask: 0, slots: [], covered: 0 }]]);
  for (let t = 2; t <= 24; t++) {
    const next = new Map();
    for (const v of states.values())
      for (const choose of [0, 1]) {
        const mask = ((v.mask << 1) | choose) & 7;
        const slots = choose ? [...v.slots, t] : v.slots;
        let covered = v.covered;
        for (let d = 1; choose && d <= 3; d++) {
          if (t - d >= 2 && t - d <= 21 && v.mask & (1 << (d - 1))) covered++;
        }
        const key = slots.length + '/' + mask;
        if (!next.has(key) || next.get(key).covered < covered)
          next.set(key, { mask, slots, covered });
      }
    states = next;
  }
  return Array.from({ length: 24 }, (_, r) => {
    const best = [...states.values()]
      .filter((v) => v.slots.length === r)
      .sort((a, b) => b.covered - a.covered)[0];
    return { calls: r + 1, exact: 2 * best.covered, witness: [1, ...best.slots] };
  });
}
