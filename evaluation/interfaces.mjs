/**
 * Exact, model-free comparison. Menu entries are opaque to the proposer.
 * Each adapter owns a local test and a separately written final predicate.
 * No controller reads a score or receives a witness from the final predicate.
 */
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';
import { runEpisode } from '../src/index.mjs';

export const tasks = {
  roster: {
    // One worker per shift. No worker can take two shifts.
    extend: (prior, worker) => !prior.includes(worker),
    passes: (workers) => new Set(workers).size === workers.length,
  },
  pipeline: {
    // Converter ID = 2 * inputType + outputType. Required type change is 0 -> 1.
    extend: (prior, id, n) =>
      Math.floor(id / 2) === (prior.length ? prior.at(-1) % 2 : 0) &&
      (prior.length < n - 1 || id % 2 === 1),
    passes: (ids) => {
      const converters = ['00', '01', '10', '11'];
      const chain = ids.map((id) => converters[id]);
      return (
        chain[0][0] === '0' &&
        chain.at(-1)[1] === '1' &&
        chain.slice(1).every((pair, i) => pair[0] === chain[i][1])
      );
    },
  },
};

const positions = [0, 1, 2, 3];
const pairs = positions.flatMap((a) => positions.filter((b) => b !== a).map((b) => [a, b]));
const options = [0, 1];
export const methods = ['whole', 'indexed', 'step'];

function* product(values, n, prefix = []) {
  if (prefix.length === n) yield prefix;
  else for (const v of values) yield* product(values, n, [...prefix, v]);
}

// An independent exhaustive oracle. Never used for making a proposal.
export function reference(task, menus) {
  for (const bits of product(options, menus.length)) {
    if (task.passes(bits.map((bit, i) => menus[i][bit]))) return bits;
  }
  return null;
}

function empty() {
  return { fields: 0, exchanges: 0, checks: 0 };
}

// A policy can access only these replies. Prefix handles are local to a run.
// In an incremental protocol a previously checked prefix is already on the tool side.
export function validator(task, menus, method, stats) {
  const n = menus.length;
  const test = (prior, bit) => {
    stats.checks++;
    return task.extend(prior, menus[prior.length][bit], n);
  };
  const handles = [[]];
  return ({ parent = 0, fields }) => {
    assert(fields.every((bit) => bit === 0 || bit === 1));
    stats.fields += fields.length;
    stats.exchanges++;
    if (method === 'whole' || method === 'indexed') {
      assert.equal(fields.length, n);
      const prior = [];
      for (let i = 0; i < n; i++) {
        if (!test(prior, fields[i])) {
          return method === 'whole' ? { ok: false } : { ok: false, at: i };
        }
        prior.push(menus[i][fields[i]]);
      }
      return { ok: true };
    }
    const prior = handles[parent];
    assert(Number.isInteger(parent) && prior && prior.length < n, 'Unknown prefix');
    assert.equal(method, 'step');
    assert.equal(fields.length, 1);
    const ok = test(prior, fields[0]);
    if (!ok) return { ok: false };
    const child = [...prior, menus[prior.length][fields[0]]];
    return { ok: true, handle: handles.push(child) - 1 };
  };
}

// Identical priority at every choice. The indexed protocol may skip all
// continuations below a failed prefix. No future-dependent failure is pruned.
export function* propose(n, method) {
  if (method === 'whole' || method === 'indexed') {
    const fields = Array(n).fill(0);
    while (true) {
      const reply = yield { fields: [...fields] };
      if (reply.ok) return fields;
      let i = reply.at ?? n - 1;
      while (i >= 0 && fields[i] === 1) i--;
      if (i < 0) return null;
      fields[i] = 1;
      fields.fill(0, i + 1);
    }
  }
  function* visit(prefix, parent) {
    if (prefix.length === n) return prefix;
    for (const bit of options) {
      const reply = yield { parent, fields: [bit] };
      if (!reply.ok) continue;
      const result = yield* visit([...prefix, bit], reply.handle);
      if (result) return result;
    }
    return null;
  }
  return yield* visit([], 0);
}

export function evaluateOne(task, menus, method) {
  const stats = empty();
  const check = validator(task, menus, method, stats);
  const policy = propose(menus.length, method);
  let step = policy.next();
  while (!step.done) step = policy.next(check(step.value));
  return { answer: step.value, ...stats };
}

// Integration witnesses use the same proposer and validator in the public runtime.
// A probe is read-only. A negative verdict is a successful query, never a mutation.
export async function witness(task, menus, method) {
  const stats = empty();
  const check = validator(task, menus, method, stats);
  const search = propose(menus.length, method);
  let done = false;
  let answer;
  const mission = 'Find the first feasible assignment in menu order, or prove none exists.';
  return runEpisode({
    mission,
    planner: () => ({
      stage: 'Search',
      rationale: 'Keep the stated priority order.',
      objectives: [
        {
          id: 'a',
          status: 'active',
          goal: mission,
          keyResults: ['Match the independent final predicate and priority order.'],
        },
      ],
    }),
    executor: ({ plan, actions, lastReceipt }) => {
      const result = search.next(lastReceipt?.result.reply);
      return {
        type: 'act',
        revision: plan.revision,
        id: String(actions + 1),
        objective: 'a',
        tool: result.done ? 'submit' : 'query',
        args: result.done ? { answer: result.value } : result.value,
      };
    },
    environment: {
      reset: () => ({ done: false, steps: menus.length }),
      act: ({ tool, args }) => {
        if (tool === 'query') return { accepted: true, reply: check(args) };
        assert.equal(tool, 'submit');
        done = true;
        answer = args.answer;
        return { accepted: true };
      },
      observe: () => ({ done, steps: menus.length }),
      score: () => {
        assert.deepEqual(answer, reference(task, menus));
        return { answer, ...stats };
      },
    },
  });
}

export async function grid(throughRuntime = false) {
  const rows = [];
  for (const [name, task] of Object.entries(tasks)) {
    for (const n of [2, 3, 4]) {
      const bins = {};
      for (const stratum of ['first', 'later', 'infeasible']) {
        bins[stratum] = { task: name, n, stratum, cases: 0 };
        for (const method of methods) bins[stratum][method] = empty();
      }
      for (const menus of product(pairs, n)) {
        const wanted = reference(task, menus);
        const bin = bins[!wanted ? 'infeasible' : wanted.includes(1) ? 'later' : 'first'];
        bin.cases++;
        for (const method of methods) {
          const { answer, ...stats } = throughRuntime
            ? (await witness(task, menus, method)).result
            : evaluateOne(task, menus, method);
          assert.deepEqual(answer, wanted);
          for (const key of Object.keys(stats)) bin[method][key] += stats[key];
        }
      }
      assert.equal(
        Object.values(bins).reduce((s, x) => s + x.cases, 0),
        12 ** n,
      );
      rows.push(...Object.values(bins));
    }
  }
  return rows;
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const runtime = process.argv.includes('--runtime');
  const rows = await grid(runtime);
  if (runtime || process.argv.includes('--check')) {
    const saved = JSON.parse(readFileSync(new URL('interfaces.json', import.meta.url), 'utf8'));
    assert.deepEqual(rows, saved);
    const runs = rows.reduce((s, x) => s + x.cases, 0) * methods.length;
    console.log(
      'PASS   ' +
        runs +
        (runtime ? ' runEpisode executions' : ' protocol checks') +
        ', all outcomes and costs match',
    );
  } else console.log(JSON.stringify(rows, null, 2));
}
