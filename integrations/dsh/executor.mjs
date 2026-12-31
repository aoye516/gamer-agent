import { decisionPrompt } from '../../src/providers/chat.mjs';

const instructions =
  decisionPrompt('executor') +
  ' Use "op-" followed by actions + 1 for the id. Output plain JSON without Markdown.';

// Only the operator can configure a route. Credentials and transport stay in DSH.
export function modelRoute(selection) {
  const { provider, model, reasoningEffort } = selection ?? {};
  if (![provider, model].every((x) => typeof x === 'string' && x.trim()))
    throw new Error('Select a DSH provider and model before opening a game');
  return { provider, model, ...(reasoningEffort === undefined ? {} : { reasoningEffort }) };
}

export function dshExecutor(llm, route, sessionId) {
  return async (view, signal) => {
    const text = new Map();
    let finish;
    try {
      const stream = llm.stream({
        ...route,
        sessionId,
        signal,
        system: instructions,
        messages: [{ role: 'user', content: [{ type: 'text', text: JSON.stringify(view) }] }],
      });
      for await (const part of stream) {
        if (part.type === 'text-delta')
          text.set(part.index, (text.get(part.index) ?? '') + part.text);
        if (part.type === 'block-end' && part.block.type === 'text')
          text.set(part.index, part.block.text);
        if (part.type === 'finish') finish = part.reason.kind;
      }
    } catch {
      signal?.throwIfAborted();
      throw new Error('System 1 model request failed');
    }
    signal?.throwIfAborted();
    if (finish !== 'stop') throw new Error('System 1 did not finish: ' + (finish ?? 'incomplete'));
    try {
      return JSON.parse([...text.values()].join(''));
    } catch {
      throw new Error('System 1 returned invalid JSON');
    }
  };
}
