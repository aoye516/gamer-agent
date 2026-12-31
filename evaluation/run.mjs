import { evaluate, summarize } from './grid.mjs';
const rows = await evaluate();
if (process.argv.includes('--jsonl')) {
  for (const r of rows) console.log(JSON.stringify(r));
} else if (process.argv.includes('--json')) {
  console.log(JSON.stringify(summarize(rows), null, 2));
} else {
  for (const group of ['cargo', 'relay'])
    console.table(summarize(rows).filter((r) => r.study === group));
}
