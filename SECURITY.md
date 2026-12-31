# Execution boundaries

The offline examples are local, deterministic and independent of external accounts. The model example is opt-in and sends the current decision view to the selected HTTPS endpoint.

- The [DSH Gamer Agent preset](docs/dsh.md) uses the configured DSH providers. Executor calls can incur additional charges and share the plan and sandbox state with the execution provider. Keep secrets out of plans and receipts.
- Only connect adapters whose actions you understand. Implement authorization, validation and idempotency in the adapter that owns the effects. A plan identifier alone cannot prove that a proposed action is safe.
- Treat all generated commands as untrusted. Preview must be read-only. The effectful method must revalidate changing state.
- Do not retry an unresolved external outcome until you reconcile the actual state. Local traces do not provide transactional recovery.
- Use replay only with isolated, deterministic sandboxes. A flag is not a security boundary.
- Store secrets outside the repository. Do not publish raw traces with personal or provider data. Share minimal synthetic reproductions with maintainers privately before disclosing sensitive details.
