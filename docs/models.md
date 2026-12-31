# Connecting a model

Both roles accept ordinary async functions. The optional example sends the synthetic cargo state to an HTTPS endpoint supporting the Chat Completions message format. It expects one JSON object in the first choice's message content. It does not use vendor-specific tool calls. Some models may need a different provider adapter.

Set these environment variables in your shell or secret manager before running `npm run demo:model`.

| Variable | Meaning |
|---|---|
| GA_BASE_URL | HTTPS API base including any version path, e.g. `https://example.invalid/v1` |
| GA_API_KEY | Credential for the selected endpoint |
| GA_PLANNER | Planning model identifier |
| GA_EXECUTOR | Execution model identifier |

The URL above is a non-routable example. The adapter appends `/chat/completions`. Use the provider you trust. Both roles send their snapshots to the selected endpoint, including attached memories. Do not add secrets or private observations. No network connection is needed for the other examples, tests, verification or visualization.

```sh
npm run demo:model
```

The example can incur provider charges. It exits on malformed responses, protocol violations or network failure and does not retry. A model can ask for repeated reconsideration. The host may pass an AbortSignal to runEpisode and should cancel an unwanted run. The reference provider is tested with an injected transport. No hosted model result appears in the controlled tables.
