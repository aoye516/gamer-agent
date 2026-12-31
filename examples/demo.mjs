import { runEpisode, replay } from '../src/index.mjs';
import { cargoCase, tidalCargo } from './tidal-cargo/index.mjs';
import { relayCase, signalRelay } from './signal-relay/index.mjs';

console.log('\n  GAMER AGENT    /    deterministic demo    /    no model requests');
for (const channel of ['request', 'receipt']) {
  const { trace, result } = await runEpisode(cargoCase({ channel }));
  console.log('\n  TIDAL CARGO    /    ' + channel);
  for (const { result: r } of trace.filter((e) => e.type === 'receipt')) {
    console.log(
      '  ' + r.ship.padEnd(8) + 'requested ' + r.requested + '   loaded ' + (r.loaded ?? 'unknown'),
    );
  }
  console.log(
    '  Settled ' +
      result.delivered +
      '/' +
      result.target +
      '   ' +
      (result.won ? 'COMPLETE' : 'SHORT BY ' + result.shortage),
  );
  await replay(trace, tidalCargo({ channel }));
}
console.log('\n  SIGNAL RELAY   /    standing instructions');
const { trace, result } = await runEpisode(relayCase());
for (const e of trace.filter((e) => e.type === 'plan')) {
  console.log(
    '  Slot ' +
      String(e.review.evidence?.slot ?? 1).padStart(2, '0') +
      '   ' +
      e.plan.stage.padEnd(17) +
      e.plan.rationale,
  );
}
await replay(trace, signalRelay());
console.log(
  '  ' + (24 - result.errors) + '/24 packets correct    /    all three traces replayed\n',
);
