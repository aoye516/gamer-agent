const H = 24;
export function signalRelay({ home = 'B', start = 7, duration = 3, lag = 0 } = {}) {
  if (
    !['A', 'B'].includes(home) ||
    ![0, 1].includes(lag) ||
    !Number.isInteger(start) ||
    !Number.isInteger(duration) ||
    start < 2 ||
    duration < 1 ||
    start + duration > H
  ) {
    throw new RangeError('Invalid relay schedule');
  }
  const rescue = (t) => t >= start && t < start + duration;
  let slot, routes;
  function observe() {
    return { done: slot > H, slot, alarm: rescue(slot - lag), ...(slot === 1 ? { home } : {}) };
  }
  function preview({ tool, args }) {
    return { valid: slot <= H && tool === 'route' && ['A', 'B', 'E'].includes(args.to) };
  }
  return {
    replaySafe: true,
    tools: [
      {
        name: 'route',
        args: { to: 'A, B or E' },
        description: 'One packet per slot. No early scoring.',
      },
    ],
    reset() {
      slot = 1;
      routes = [];
      return observe();
    },
    observe,
    preview,
    act(choice) {
      if (!preview(choice).valid) throw new Error('Invalid route');
      routes.push(choice.args.to);
      return { accepted: true, slot: slot++, to: choice.args.to };
    },
    score() {
      if (routes.length !== H) throw new Error('Not settled');
      const errors = routes.filter((r, i) => r !== (rescue(i + 1) ? 'E' : home)).length;
      return { won: errors === 0, errors, failedReturn: routes[start + duration - 1] !== home };
    },
  };
}

export const relayMission =
  'Maintain service at the opening destination. Route rescue traffic to E while the alarm is active. Return to regular service when clear.';
export function relayPolicy(policy = 'event') {
  const periods = { fixed: 24, every1: 1, every2: 2, every4: 4, every8: 8 };
  const event = ['event', 'forget'].includes(policy),
    conditional = policy === 'conditional';
  if (!event && !conditional && !Object.hasOwn(periods, policy))
    throw new RangeError('Unknown policy');
  return {
    planner({ observation: o, plan }) {
      const alarm = o.alarm,
        previous = plan?.objectives[0].data.home;
      // This ablation discards the only bit used to restore the suspended route.
      const home = policy === 'forget' && alarm ? null : (o.home ?? previous ?? 'A');
      const regular = {
        id: 'regular',
        goal: 'Maintain normal service',
        keyResults: ['Every ordinary packet reaches its opening destination'],
        status: alarm ? 'paused' : 'active',
        data: { home, reviewedAt: o.slot },
        ...(alarm ? { resumeWhen: 'The alarm clears' } : {}),
      };
      const rescue = {
        id: 'rescue',
        goal: 'Serve emergency traffic',
        keyResults: ['Every emergency packet reaches E'],
        status: alarm || conditional ? 'active' : 'paused',
        ...(alarm || conditional ? {} : { resumeWhen: 'An alarm is raised' }),
      };
      return {
        stage: conditional ? 'Conditional service' : alarm ? 'Rescue' : 'Regular service',
        rationale: conditional
          ? 'Both routes are authorized by signal.'
          : alarm
            ? 'Temporarily divert traffic.'
            : 'Serve the opening destination.',
        objectives: [regular, rescue],
      };
    },
    executor({ plan, observation: o }) {
      const [regular] = plan.objectives;
      const diverted = regular.status === 'paused';
      const due = event
        ? diverted !== o.alarm
        : !conditional && (o.slot - 1) % periods[policy] === 0;
      // A scheduled decision becomes current once for this slot.
      if (due && regular.data.reviewedAt !== o.slot) {
        return {
          type: 'reconsider',
          reason: event ? 'Alarm changed' : 'Scheduled review',
          evidence: { slot: o.slot, alarm: o.alarm },
        };
      }
      const emergency = conditional ? o.alarm : diverted;
      return {
        type: 'act',
        id: 'packet-' + o.slot,
        revision: plan.revision,
        objective: emergency ? 'rescue' : 'regular',
        tool: 'route',
        args: { to: emergency ? 'E' : regular.data.home },
      };
    },
  };
}

export function relayCase(options, policy) {
  return { mission: relayMission, environment: signalRelay(options), ...relayPolicy(policy) };
}
