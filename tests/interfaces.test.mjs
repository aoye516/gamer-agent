import assert from 'node:assert/strict';
import test from 'node:test';
import {
  evaluateOne,
  methods,
  reference,
  tasks,
  validator,
  witness,
} from '../evaluation/interfaces.mjs';

const example = [
  [0, 1],
  [0, 2],
  [1, 0],
  [3, 2],
];

test('the paper example skips only suffixes with the same impossible prefix', () => {
  const answer = [0, 1, 0, 0];
  const expected = [
    { answer, fields: 20, exchanges: 5, checks: 12 },
    { answer, fields: 8, exchanges: 2, checks: 6 },
    { answer, fields: 5, exchanges: 5, checks: 5 },
  ];
  for (const [i, method] of methods.entries()) {
    assert.deepEqual(evaluateOne(tasks.roster, example, method), expected[i]);
  }
});

test('a successful first proposal is cheaper to check in one message', () => {
  const menus = [
    [0, 2],
    [1, 0],
    [3, 2],
    [2, 0],
  ];
  for (const method of methods) {
    assert.deepEqual(evaluateOne(tasks.roster, menus, method), {
      answer: [0, 0, 0, 0],
      fields: 4,
      exchanges: method === 'step' ? 4 : 1,
      checks: 4,
    });
  }
});

test('the prefix protocol never accepts an unverified parent', () => {
  const call = validator(tasks.roster, example, 'step', { fields: 0, checks: 0, exchanges: 0 });
  assert.throws(() => call({ parent: 1, fields: [1] }));
  assert.deepEqual(call({ parent: 0, fields: [0] }), { ok: true, handle: 1 });
  assert.deepEqual(call({ parent: 1, fields: [0] }), { ok: false });
  assert.throws(() => call({ parent: 2, fields: [1] }));
});

test('all protocols run through the public serial controller on both adapters', async () => {
  for (const [task, menus, answer] of [
    [tasks.roster, example, [0, 1, 0, 0]],
    [
      tasks.pipeline,
      [
        [0, 1],
        [2, 3],
        [2, 3],
        [0, 1],
      ],
      [1, 1, 0, 1],
    ],
    [
      tasks.roster,
      [
        [0, 1],
        [1, 0],
        [0, 1],
      ],
      null,
    ],
    [
      tasks.pipeline,
      [
        [2, 3],
        [1, 3],
      ],
      null,
    ],
  ]) {
    assert.deepEqual(reference(task, menus), answer);
    for (const method of methods) {
      const { trace, result } = await witness(task, menus, method);
      assert.deepEqual(result, evaluateOne(task, menus, method));
      assert.equal(trace.filter((x) => x.type === 'plan').length, 1);
      const proposals = trace.filter((x) => x.type === 'proposed').map((x) => x.choice);
      assert.equal(proposals.length, result.exchanges + 1);
      assert(proposals.slice(0, -1).every((p) => p.tool === 'query'));
      assert.equal(proposals.at(-1).tool, 'submit');
      assert.deepEqual(proposals.at(-1).args.answer, answer);
    }
  }
});
