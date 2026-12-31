# Contributing

Start with `npm test`, `npm run demo` and `npm run verify`. Node.js 22+ is sufficient. The runtime has no third-party dependencies.

Keep environment rules and decision policies out of the core. A new adapter should include a deterministic scenario and one failure case. See [the adapter guide](docs/adapters.md). Pair protocol changes with tests for receipts, stale plans, interruptions and replay. Keep earlier experiment settings identifiable if a policy or metric changes.

Never include credentials, personal conversations, commercial game assets, live endpoints or raw operational traces in a patch. Please use synthetic fixtures. The [research protocol](paper/protocol.md) documents how to interpret the current results.
