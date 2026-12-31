import test from 'node:test';
import assert from 'node:assert/strict';
import { chatRole } from '../src/providers/chat.mjs';

const config = { model: 'test', baseURL: 'https://example.invalid/v1/', apiKey: 'fixture' };
test('two independent model settings use the same protocol without network', async () => {
  const fetchImpl = async (url, req) => {
    assert.equal(url.pathname, '/v1/chat/completions');
    assert.equal(req.redirect, 'error');
    const { messages, model } = JSON.parse(req.body);
    assert.equal(JSON.parse(messages[1].content).mission, 'toy');
    return {
      ok: true,
      json: async () => ({ choices: [{ message: { content: JSON.stringify({ model }) } }] }),
    };
  };
  for (const role of ['planner', 'executor']) {
    const call = chatRole(role, { ...config, model: role, fetchImpl });
    assert.deepEqual(await call({ mission: 'toy' }), { model: role });
  }
});
test('reject plaintext endpoints and credentials in URLs', () => {
  for (const baseURL of [
    'http://example.invalid',
    'https://user@example.invalid',
    'https://example.invalid/?query',
  ]) {
    assert.throws(() => chatRole('executor', { ...config, baseURL }), /HTTPS/);
  }
});
test('provider errors do not echo the response body', async () => {
  const call = chatRole('planner', {
    ...config,
    fetchImpl: async () => ({ ok: false, status: 403, body: 'fixture' }),
  });
  await assert.rejects(call({}), { message: 'Provider HTTP 403' });
});
