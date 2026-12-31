import { cargoMission, tidalCargo } from '../../examples/tidal-cargo/index.mjs';
import { relayMission, signalRelay } from '../../examples/signal-relay/index.mjs';
import { episode } from './episode.mjs';
import { dshExecutor, modelRoute } from './executor.mjs';

export const name = 'gamer-agent';
export const inject = ['tools', 'llm'];

const games = new Map([
  ['tidal-cargo', { mission: cargoMission, create: tidalCargo }],
  ['signal-relay', { mission: relayMission, create: signalRelay }],
]);

const string = { type: 'string', minLength: 1 };
const object = (properties, required = Object.keys(properties)) => ({
  type: 'object',
  properties,
  required,
  additionalProperties: false,
});
const objective = object(
  {
    id: string,
    goal: string,
    keyResults: { type: 'array', minItems: 1, items: string },
    status: { type: 'string', enum: ['active', 'paused', 'achieved', 'retired', 'failed'] },
    resumeWhen: string,
    data: { type: 'object', description: 'Facts to preserve across reviews.' },
  },
  ['id', 'goal', 'keyResults', 'status'],
);
const ticket = { ...string, description: 'Copy the ticket from the current review.' };

export function apply(ctx, config = {}) {
  const sessions = new WeakMap();
  const fixed = config.executor === undefined ? undefined : modelRoute(config.executor);

  function register(name, description, parameters, run) {
    ctx.tools.register({
      name,
      description,
      parameters,
      host: 'independent',
      output: { schema: {}, render: (_, value) => [{ type: 'text', text: JSON.stringify(value) }] },
      execute(args, exec) {
        exec.signal?.throwIfAborted();
        const session = exec.agent.session;
        return run(args, exec, sessions.get(session));
      },
    });
  }

  register(
    'game_open',
    'Open a new public sandbox. Read the mission and first review before planning.',
    object({ game: { type: 'string', enum: [...games.keys()] } }),
    async ({ game }, exec, previous) => {
      if (previous && ['running', 'review'].includes(previous.status().phase))
        throw new Error('A game is already open. Read game_status.');
      const spec = games.get(game);
      if (!spec) throw new Error('Unknown sandbox');
      const route = fixed ?? modelRoute(exec.agent.model.current());
      const { session } = exec.agent;
      const run = episode({
        game,
        route,
        mission: spec.mission,
        environment: spec.create(),
        executor: dshExecutor(ctx.llm, route, session.id),
      });
      sessions.set(session, run);
      return run.open(exec.signal);
    },
  );

  register(
    'game_status',
    'Read the current game and receipts since the last plan. No execution.',
    object({}),
    (_, __, run) => run?.status() ?? { phase: 'idle' },
  );

  register(
    'game_plan',
    'Submit a complete plan for this review. Keep previous objective IDs, include a key result for each and resumeWhen for paused objectives. System 1 makes additional DSH model calls until review or settlement.',
    object({
      stage: string,
      ticket,
      rationale: string,
      objectives: { type: 'array', minItems: 1, items: objective },
    }),
    (plan, exec, run) => current(run).submit(plan, exec.signal),
  );

  register(
    'game_stop',
    'End this sandbox at a review without performing another action.',
    object({ ticket }),
    ({ ticket }, _, run) => current(run).stop(ticket),
  );
}

function current(run) {
  if (!run) throw new Error('No open game in this session');
  return run;
}
