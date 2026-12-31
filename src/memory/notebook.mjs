// The host chooses what to keep. Recall does not silently promote a claim to fact.
import { requireText } from '../core/plan.mjs';

export function notebook(entries = []) {
  const data = new Map();
  function remember({ id, source, claim, tags, evidence = [] }) {
    for (const [field, value] of Object.entries({ id, source, claim })) requireText(value, field);
    if (data.has(id)) throw new Error('Duplicate memory');
    if (!Array.isArray(tags) || !tags.length || !Array.isArray(evidence))
      throw new TypeError('Expected tags and evidence');
    for (const tag of tags) requireText(tag, 'tag');
    data.set(id, structuredClone({ id, source, claim, tags: [...new Set(tags)], evidence }));
  }
  entries.forEach(remember);
  return {
    remember,
    export: () => structuredClone([...data.values()]),
    recall(tags) {
      const keys = new Set(tags);
      const hits = (item) => item.tags.filter((t) => keys.has(t)).length;
      return structuredClone([...data.values()].filter(hits).sort((a, b) => hits(b) - hits(a)));
    },
  };
}
