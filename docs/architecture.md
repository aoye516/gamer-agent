# Inside Gamer Agent

[English](../README.md) · [中文](../README.zh-CN.md) · [Controller and task adaptation](../paper/Gamer-Agent.pdf) · [Detailed control loop, Fig. 1](../paper/Timing-Report.pdf)

A single host owns environmental effects. Two functions read independent copies of the same current record. They can share a model, use different models, or be ordinary JavaScript. The reference runner is asynchronous but operations are strictly ordered. A slow endpoint never has to race a fast one.

![System roles and the shared record](../paper/figures/architecture.svg)

## Who decides what?

| Boundary | Responsible component | What the runtime checks |
|---|---|---|
| Mission | Caller | Nonempty text |
| Stage and commitments | Planner | Objective identity, status and at least one nonempty key result |
| Current facts | Environment | An explicit boolean terminal flag |
| Next operation | Executor | A fresh ID, current revision and an active objective |
| Legality and effects | Adapter | Optional preview followed by an explicit receipt |
| Reconsideration | Executor requests, planner decides | A review executes no environment operation |
| Final outcome | Environment | Kept separate from the planner's claims |
| Past evidence | Host-selected memory | A source, tags and distinct entry IDs |

The host can check that a success criterion exists. Evaluating a natural-language criterion still belongs to the domain. Tool access, parameter constraints, timeouts, approval and transaction semantics are application concerns. A reference to an active objective proves no semantic alignment by itself.

## One episode

![One episode in order. The environment reports the opening observation and System 2 writes revision 1. While the plan holds, System 1 proposes one operation at a time, the runtime validates and applies it, and the receipt returns with a fresh observation. When the plan is in doubt, System 1 asks for a review and System 2 issues a new revision. The environment gives the final score.](../paper/figures/episode.svg)

A plan can contain several goals. An objective may be active, paused, achieved, retired or failed. Pausing needs a resume condition. Previously seen IDs must appear in a new decision and a closed status cannot be reopened. Conditions are evidence for the next decision. They are not executable code. Schedule a review in the executor or delegate a conditional action in advance.

## The view passed to both functions

```text
{
  mission,                 // durable overall outcome
  tools,                   // descriptions from the environment
  observation,             // current facts, including done
  plan,                    // null at opening, otherwise the current revision
  lastReceipt,             // null or { id, result }
  review,                  // opening or a new decision request, null during execution
  actions,                 // number of dispatched choices so far
  memories                 // selected, source-attributed notes
}
```

The executor should put an observable discrepancy in the review request. The planner sees that request alongside the current state. Both functions receive a detached snapshot. The append-only trace is collected for inspection and replay. A prior receipt does not remain in the default view forever. To preserve an obligation, carry it in an objective or store it with the host.

## Source map

| Location | Purpose |
|---|---|
| [agent.mjs](../src/core/agent.mjs) | Run loop, detached observations, ordered trace and cancellation |
| [plan.mjs](../src/core/plan.mjs) | Revision and lifecycle validation |
| [replay.mjs](../src/core/replay.mjs) | Compare a recorded trajectory against a fresh deterministic sandbox |
| [notebook.mjs](../src/memory/notebook.mjs) | Tag overlap, source attribution, export and restore |
| [chat.mjs](../src/providers/chat.mjs) | Optional HTTPS Chat Completions transport |
| [Tidal Cargo](../examples/tidal-cargo/index.mjs) | Partial fulfillment and exact settlement |
| [Signal Relay](../examples/signal-relay/index.mjs) | Changing authority and interrupted objectives |

## Persistence and error boundaries

`onEvent` receives a copy and is awaited. A host can persist it in order. A failed preview throws before the tool executes. An adapter may return a known refusal as `{accepted:false, reason}`, then report a fresh observation. If the tool throws or cannot report acceptance, the runtime records an unresolved operation and propagates the failure. It never retries on its own.

Operation IDs are unique within an episode. A crash after dispatch could leave an external effect unrecorded. Restore only after reconciling external state. Provide adapter-side idempotency when required. Use a new offline adapter explicitly marked `replaySafe` for replay. This flag is a declaration by a trusted implementer, not a sandbox. Do not point replay at live tools.

If a policy never makes progress the episode may continue indefinitely. The caller can supply an AbortSignal, including to both role callbacks. Cancellation cannot roll back a committed effect. Instrument expensive calls and choose the appropriate stopping policy for your application.

## DeepSeek Harness

The optional [game preset](dsh.md) connects the DSH conversation to the same `runEpisode` loop. A call to the planner returns control to the conversation. Each `game_plan` submission resumes that pending call exactly once. System 1 receives the current decision view through DSH’s model service. The [host tools](../integrations/dsh/plugin.mjs) return the latest batch of receipts and the next review or settlement. The [conversation card](../integrations/dsh/client.js) renders those records without executing any actions.

## Research scope

This release extracts the common control protocol into a small standalone implementation. The earlier private game bridge and streaming dashboard, game-specific knowledge, classifier routing, model-specific tuning, automatic skill evolution and full-history search are outside the release. The optional notebook performs explicit retrieval. There is no automatic learning claim.
