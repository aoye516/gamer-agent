import { runEpisode } from '../src/index.mjs';
import { chatRole } from '../src/providers/chat.mjs';
import { cargoMission, tidalCargo } from './tidal-cargo/index.mjs';
const { GA_BASE_URL: baseURL, GA_API_KEY: apiKey, GA_PLANNER, GA_EXECUTOR } = process.env;
if (!baseURL || !apiKey || !GA_PLANNER || !GA_EXECUTOR) {
  console.error(
    'Set GA_BASE_URL, GA_API_KEY, GA_PLANNER and GA_EXECUTOR to opt into a network run.',
  );
  process.exitCode = 1;
} else {
  const { result } = await runEpisode({
    mission: cargoMission,
    environment: tidalCargo(),
    planner: chatRole('planner', { baseURL, apiKey, model: GA_PLANNER }),
    executor: chatRole('executor', { baseURL, apiKey, model: GA_EXECUTOR }),
    onEvent(e) {
      if (e.type === 'receipt') console.log(e.result);
    },
  });
  console.log(result);
}
