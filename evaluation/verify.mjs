import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { predictions } from '../paper/oracle.mjs';
import { evaluate, summarize } from './grid.mjs';

const read = (file) => readFileSync(new URL(file, import.meta.url), 'utf8');
const rows = await evaluate();
assert.equal(rows.length, 2900);
const recorded = read('cases.jsonl')
  .trim()
  .split('\n')
  .map((line) => JSON.parse(line));
assert.equal(recorded.length, rows.length);
const ids = new Set();
for (const [i, row] of rows.entries()) {
  assert.deepEqual(row, recorded[i], 'Different case at row ' + (i + 1));
  const { study, policy, lag, c, g, k, home, s, d } = row;
  ids.add(JSON.stringify([study, policy, lag, c, g, k, home, s, d]));
  if (study === 'cargo') {
    const b = { request: 8, receipt: 1, manifest: 1, bin1: 1, bin2: 2, bin4: 4, bin8: 8 }[policy];
    assert.equal(row.errors, Math.min(c, b * Math.ceil(k / b)) - k);
    assert.equal(row.won, Number(!row.errors));
  } else {
    const p = {
      fixed: 24,
      every1: 1,
      every2: 2,
      every4: 4,
      every8: 8,
      event: 1,
      conditional: 1,
      forget: 1,
    }[policy];
    const q = (t) => Math.min(25, 1 + p * Math.ceil((t + lag - 1) / p));
    const a = q(s),
      b = q(s + d),
      lost = policy === 'forget' && home === 'B';
    const errors = d + b - a - 2 * Math.max(0, Math.min(s + d, b) - a) + (lost ? 25 - b : 0);
    assert.equal(row.errors, errors);
    assert.equal(row.won, Number(errors === 0));
    assert.equal(row.failedReturn, Number((s + d >= a && s + d < b) || (lost && s + d >= b)));
  }
}
assert.equal(ids.size, rows.length);
assert.deepEqual(summarize(rows), predictions());
assert.deepEqual(summarize(rows), JSON.parse(read('summary.json')));
const field = JSON.parse(read('field.json'));
const total = (items, key) => items.reduce((n, r) => n + r[key], 0);
const all = [...field.complete, ...field.excluded];
assert.deepEqual(
  ['turns', 'accepted', 'refused'].map((k) => total(all, k)),
  [366, 4939, 17],
);
assert.deepEqual(
  ['turns', 'accepted', 'refused', 'reopenedTurns', 'reconsiderations'].map((k) =>
    total(field.complete, k),
  ),
  [352, 4822, 15, 47, 49],
);
console.log('PASS   2,900 unique cases · 23 analytical comparisons · field arithmetic only');

const { frontier } = await import('./calendar.mjs');
const calendars = frontier();
assert.deepEqual(calendars, JSON.parse(read('frontier.json')));
for (const { calls, exact, witness } of calendars) {
  const r = calls - 1;
  const upper =
    r === 23
      ? 60
      : r === 22
        ? 59
        : Array.from({ length: r }, (_, i) => Math.min(3, i)).reduce((a, b) => a + b, 0);
  assert.equal(exact, 2 * upper);
  const slots = new Set(witness);
  assert.equal(slots.size, calls);
  assert.ok(slots.has(1));
  let completed = 0;
  for (let s = 2; s <= 21; s++)
    for (let d = 1; d <= 3; d++) {
      let alarm = false,
        correct = true;
      for (let t = 1; t <= 24; t++) {
        const actual = t >= s && t < s + d;
        if (slots.has(t)) alarm = actual;
        if (alarm !== actual) correct = false;
      }
      completed += 2 * Number(correct);
    }
  assert.equal(completed, exact);
}
console.log('PASS   fixed-calendar optima and witnesses for all 24 budgets');

const { grid } = await import('./interfaces.mjs');
const rowsByInterface = await grid();
assert.deepEqual(rowsByInterface, JSON.parse(read('interfaces.json')));
console.log('PASS   45,216 ordered inputs · 3 interfaces · identical solutions and infeasibility');
