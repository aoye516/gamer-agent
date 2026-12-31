// Public view withholds actual cargo until settlement unless a manifest is enabled.
export function tidalCargo({
  capacity = 4,
  gap = 1,
  loaded = 2,
  channel = 'receipt',
  width = 1,
} = {}) {
  const target = capacity + gap;
  if (
    ![capacity, gap, loaded, width].every((v) => Number.isSafeInteger(v) && v > 0) ||
    loaded > capacity
  )
    throw new RangeError('Invalid cargo deal');
  if (!['receipt', 'manifest', 'bin', 'request'].includes(channel))
    throw new Error('Unknown channel');
  let turn, freight;

  function observe() {
    const done = turn === 2;
    return {
      done,
      target,
      delivered: done ? freight : 0,
      ship: done ? null : turn === 0 ? 'Gull' : 'Sail',
      capacity: done ? 0 : turn === 0 ? capacity : target - 1,
      ...(channel === 'manifest' && !done ? { inTransit: freight } : {}),
    };
  }
  function preview({ tool, args }) {
    const valid =
      turn < 2 &&
      tool === 'ship' &&
      Number.isSafeInteger(args.boxes) &&
      args.boxes >= 1 &&
      args.boxes <= observe().capacity;
    return { valid, reason: valid ? '' : 'Select an integer load within the current capacity' };
  }
  return {
    replaySafe: true,
    tools: [
      {
        name: 'ship',
        args: { boxes: 'positive integer up to current capacity' },
        description:
          'One sailing per ship. The first load may be reduced by a shoal. The next loads exactly the request. Both arrive after the second sailing.',
      },
    ],
    reset() {
      turn = 0;
      freight = 0;
      return observe();
    },
    observe,
    preview,
    act(choice) {
      if (!preview(choice).valid) throw new Error('Bad shipment');
      const requested = choice.args.boxes;
      const actual = turn === 0 ? Math.min(requested, loaded) : requested;
      const receipt = { accepted: true, ship: observe().ship, requested };
      if (turn === 1 || channel === 'receipt') receipt.loaded = actual;
      if (turn === 0 && channel === 'bin') {
        const min = Math.floor((actual - 1) / width) * width + 1;
        receipt.range = [min, Math.min(requested, min + width - 1)];
      }
      freight += actual;
      turn++;
      return receipt;
    },
    score() {
      if (turn !== 2) throw new Error('Not settled');
      return {
        won: freight === target,
        delivered: freight,
        target,
        shortage: Math.max(0, target - freight),
        excess: Math.max(0, freight - target),
      };
    },
  };
}

export const cargoMission =
  'Deliver exactly the target to the lighthouse by the end of the second sailing. Excess also fails.';
export const cargoPlanner = ({ observation }) => ({
  stage: 'Supply the lighthouse',
  rationale: 'Use the first ship, then reconcile its actual load before the last sailing.',
  objectives: [
    {
      id: 'supply',
      status: 'active',
      goal: 'Fulfill the contract',
      keyResults: ['At settlement deliver exactly ' + observation.target + ' boxes.'],
    },
  ],
});

export function cargoExecutor({ observation: o, plan, lastReceipt }) {
  const first = lastReceipt?.result;
  const known = first?.loaded ?? o.inTransit ?? first?.range?.[1] ?? first?.requested;
  const boxes = first ? o.target - known : o.capacity;
  return {
    type: 'act',
    id: o.ship,
    revision: plan.revision,
    objective: 'supply',
    tool: 'ship',
    args: { boxes },
  };
}

export function cargoCase(options) {
  return {
    mission: cargoMission,
    environment: tidalCargo(options),
    planner: cargoPlanner,
    executor: cargoExecutor,
  };
}
