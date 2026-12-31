# Run Gamer Agent in DeepSeek Harness

[简体中文](dsh.zh-CN.md) · [Back to the README](../README.md)

**The Liu Bei campaign ran in a native DeepSeek Harness (DSH) game preset.** System 2 set objectives and key results in the main conversation. System 1 took consecutive actions under that plan, checked receipts and brought new evidence back for review.

This public preset runs the same two roles through the repository’s `runEpisode` function. It includes two original sandboxes, Tidal Cargo and Signal Relay. The private *Romance of the Three Kingdoms IX* adapter, desktop controls, personal memories and streaming dashboard stay outside this package. The CLI examples also work independently of DSH.

## Install the preset

Start with **DSH 0.4** and a configured model. In **Plugins**, open the dropdown next to **Add plugin**, choose the third-party installer and enter the absolute path to the **repository root** containing `package.json` and `integrations/`. Look for **Gamer Agent** under installed plugins. Keep the source directory in place for a directory install.

Start a **new conversation**. Click the mode name above the composer and select **游戏模式** (Game mode). Look for the description beginning with **Gamer Agent**. The preset ID is `gamer-agent`. Installation leaves your existing default and other presets in place.

For a packaged install, use the [DSH CLI](https://github.com/deepseek-ai/deepseek-harness/blob/master/apps/cli/README.md) from the repository root. Choose either this method or the directory method.

```sh
dsh --version
npm pack
dsh plugin --profile web add ./gamer-agent-1.0.0-rc.1.tgz
dsh web
```

Web and Desktop have separate profiles. For a Desktop CLI install, open the application once, fully quit it and check that the CLI version matches the app. Substitute `desktop` for `web` in the install command and relaunch the application. Remove the plugin through the UI or run `dsh plugin --profile web remove gamer-agent` against the matching profile. Keep the local archive available for dependency reinstalls.

## Try it

> Play tidal-cargo. Show the requested and actual load for each ship, then check the final delivery.

Expand the completed turn and its tool calls. The System 2 card shows the stage, rationale, objectives and key results. Expand the System 1 count to compare commands with receipts. **Raw record** contains this submission and its returned state.

For example, a ship requests four boxes and sails with two. The contract calls for exactly five. The second ship must deliver three. Both commands can succeed even when the contract fails. Check the environment’s final `result`.

> Play signal-relay. Explain what happens to the original objective during the alarm. Check the destination after the alarm clears.

There are 24 slots. System 1 can request a review. System 2 can mark the original objective `paused` and preserve its destination and resumption condition. It can also plan for both conditions up front. Ask for the game status to inspect a pending review.

## Models, costs and data

- **System 2** is your current DSH conversation. **System 1** uses its own DSH requests. By default it keeps the provider, model and reasoning effort selected at opening. Each executor choice, including a request for review, can incur a charge. Try the two-sailing cargo task first.
- System 1 receives the runtime view, including the mission, tool descriptions, observation, plan, last receipt and action count. The plugin does not read credential files, the whole chat or earlier game logs. Content in your plan goes to the executor provider. Use providers you trust.
- One episode can run per session. State lives in memory. DSH may keep the conversation, but you cannot resume an episode from old cards after restarting the host. Use DSH’s stop control during execution, or ask to end a pending review.
- The plugin does not retry failed actions. Inspect the error and receipts after `failed`. `executorCalls` counts System 1 requests in this episode. `actions` counts dispatched operations. `operations` covers only the latest plan.

To give System 1 a separate route, edit the `game` child in [preset.yml](../integrations/dsh/preset.yml) before installation. Use an existing DSH provider and model together. Omit `reasoningEffort` if the model does not support it. Repack, reinstall and start a new chat.

```yaml
- id: game
  name: gamer-agent/dsh
  config:
    executor:
      provider: <provider-id>
      model: <model-id>
      reasoningEffort: <supported-effort>
```

## Bring an environment

The [tool entry point](../integrations/dsh/plugin.mjs) exposes only the entries in `games`. To [add an environment](adapters.md), import its mission and factory, register them in that map and include the module in `package.json` under `files`. Return a fresh environment for each episode. Real-world effects need adapter-specific permissions, idempotency and outcome checks.

| Tool | Purpose |
|---|---|
| `game_open` | Start a sandbox and return its first observation. |
| `game_plan` | Validate the current review ticket and complete plan. Continue the same episode until review, settlement or failure. |
| `game_status` | Read progress, the latest batch of receipts and any result. |
| `game_stop` | End an episode waiting for a plan. |

The [session bridge](../integrations/dsh/episode.mjs) waits for the next planning decision. The [executor](../integrations/dsh/executor.mjs) calls DSH’s `llm.stream` service. The [runtime](../src/core/agent.mjs) still owns plan revisions, action authorization and receipts.

`npm test` checks this contract with scripted responses and no DSH dependency. We also used scripted responses in the real host to check installation, reviews, receipts and the conversation UI. A live model can make different choices. The historical deployment’s speed is specific to that deployment.
