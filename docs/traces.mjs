// Rendering uses offline examples only. No credentials or external input.
import { runEpisode } from '../src/index.mjs';
import { cargoCase } from '../examples/tidal-cargo/index.mjs';
import { relayCase } from '../examples/signal-relay/index.mjs';
const traces = {};
for (const channel of ['request', 'receipt'])
  traces[channel] = await runEpisode(cargoCase({ channel }));
traces.relay = await runEpisode(relayCase());
console.log(JSON.stringify(traces));
