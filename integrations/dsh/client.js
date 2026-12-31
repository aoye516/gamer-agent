// The Web and Desktop clients provide React. Render recorded evidence without running a tool.
window.__ModuleLoader__.load({
  id: 'gamer-agent',
  factory(require) {
    const h = require('react').createElement;
    const zh = (document.documentElement.lang || navigator.language).startsWith('zh');
    const label = (cn, en) => (zh ? cn : en);
    const wrap = { whiteSpace: 'pre-wrap', overflowWrap: 'anywhere', fontSize: 'inherit' };
    const line = {
      borderInlineStart: '2px solid currentColor',
      paddingInlineStart: 12,
      marginBlock: 8,
    };
    const muted = { opacity: 0.72, fontSize: '0.92em' };
    const read = (text) => {
      try {
        return JSON.parse(text);
      } catch {
        return null;
      }
    };
    function fields(object) {
      return Object.entries(object)
        .map(
          ([key, value]) => key + ' ' + (typeof value === 'string' ? value : JSON.stringify(value)),
        )
        .join('   ·   ');
    }

    function operation({ choice, receipt }) {
      const { accepted, ...facts } = receipt ?? {};
      const status = !receipt
        ? label('未收到回执', 'Unresolved')
        : accepted
          ? label('受理', 'Accepted')
          : label('未受理', 'Rejected');
      return h(
        'div',
        { key: choice.id, style: { marginBlock: 6 } },
        h('div', null, h('code', null, choice.tool), ' ', fields(choice.args)),
        h('div', { style: muted }, '↳ ', status, ' · ', choice.id, ' · ', fields(facts)),
      );
    }

    function outcome(state) {
      if (state.error) return label('中断 · ', 'Stopped · ') + state.error;
      if (state.review) return label('请求重审 · ', 'Review · ') + state.review.reason;
      if (!state.result) return state.phase;
      const { won, ...metrics } = state.result;
      const status =
        won === undefined
          ? label('结算', 'Settled')
          : won
            ? label('达成目标', 'Goal met')
            : label('未达标', 'Goal missed');
      return [status, fields(metrics)].filter(Boolean).join(' · ');
    }

    function Plan({ phase, block }) {
      const args = read(block.call?.argsRaw ?? block.argsRaw);
      const stage = typeof args?.stage === 'string' ? args.stage : 'Gamer Agent';
      const heading = label('系统二', 'System 2') + ' · ' + stage;
      if (phase !== 'result') return h('span', null, heading + ' …');
      const text = block.content.map((part) => part.text ?? '').join('\n');
      const state = read(text);
      if (block.isError || !state?.plan || !Array.isArray(state.operations))
        return h('details', null, h('summary', null, heading), h('pre', { style: wrap }, text));

      const { plan, operations } = state;
      const count = operations.filter((op) => op.receipt?.accepted === true).length;
      const system = label('系统一 · ', 'System 1 · ');
      const summary = system + count + '/' + operations.length + label(' 单受理', ' accepted');
      return h(
        'div',
        { style: { lineHeight: 1.6, overflowWrap: 'anywhere' } },
        h(
          'div',
          { style: line },
          h('strong', null, heading),
          h('div', null, plan.rationale),
          ...plan.objectives.map((goal) =>
            h(
              'div',
              { key: goal.id, style: { marginTop: 4 } },
              h('b', null, goal.goal),
              h('span', { style: muted }, ' · ', goal.id, ' · ', goal.status),
              ...goal.keyResults.map((kr, i) => h('div', { key: i }, 'KR ' + (i + 1) + ' · ' + kr)),
              goal.status === 'paused' &&
                h('div', null, label('恢复条件 · ', 'Resume · ') + goal.resumeWhen),
            ),
          ),
        ),
        operations.length
          ? h(
              'details',
              null,
              h('summary', { style: { cursor: 'pointer' } }, summary),
              ...operations.map(operation),
            )
          : h('div', null, system + label('尚未执行动作', 'No actions dispatched')),
        h('div', null, outcome(state)),
        h(
          'details',
          { style: muted },
          h('summary', { style: { cursor: 'pointer' } }, label('原始记录', 'Raw record')),
          h('pre', { style: wrap }, JSON.stringify({ input: args, output: state }, null, 2)),
        ),
      );
    }

    return {
      inject: ['slots'],
      apply(ctx) {
        const name = 'tool.call.toolview';
        ctx.slots.inject(name, () => ctx.slots.register({ name, key: 'game_plan' }, Plan));
      },
    };
  },
});
