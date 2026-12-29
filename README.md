# AI Security & Ops Journal

Small, reproducible exercises for building, securing and operating AI systems. Examples use fictional data. Each entry separates expected behavior from observed results; nothing here implies a production deployment.

## AI security

- **2026-12-20:** [Permission-aware retrieval for a support copilot](labs/ai-security/retrieval-permissions.md) — a two-team fixture for testing access boundaries.

- **2026-12-22:** [Support Copilot HTTP access-boundary fixture](labs/ai-security/support-copilot-http-scope.md) — tested 252 synthetic HTTP responses; no out-of-scope citations or passages in the test matrix. Not production authentication.

- **2026-12-24:** [Synthetic incident triage input integrity](labs/ai-security/incident-triage-input-integrity.md) — 10 local tests passed, including 120 event-order permutations; no live telemetry or remediation.

- **2026-12-25:** [Persistent diagnostic review budget](labs/ai-security/persistent-review-budget.md) — 19 local tests passed; restart receipt reuse, concurrent last slot and rollback. No real action or authentication.

- **2026-12-27:** [MCP session ownership policy rehearsal](labs/ai-security/mcp-session-policy.md) — 18 local tests, including 12 new policy tests; mismatched ownership or scope stops before lookup. No transport authentication.

- **2026-12-29:** [Task-scoped tool authorization rehearsal](labs/ai-security/task-scoped-ticket-policy.md) — 33 local tests; ticket-summary read only, denied proposals stop before invocation, zero mock writes. Not transport authorization.

## AI evaluation

- **2026-12-21:** [Retrieval evaluation: paraphrases and near misses](labs/ai-security/retrieval-evaluation-near-misses.md) — observed ranking, citation, and handoff results from twenty synthetic cases.

## AIOps and reliability

- **2026-12-26:** [Webhook telemetry reconciliation](labs/aiops/webhook-telemetry-reconciliation.md) — 16 local SQLite tests; missing simulated failure detected against retained unique job state. No live collector.

- **2026-12-28:** [Offline sender outbox rehearsal](labs/aiops/offline-sender-outbox.md) — 22 local tests; same ID after restart and lost gateway reply, one synthetic CRM record. ACK is not delivery.

## Existing demos

[Portfolio engineering labs and verification](https://github.com/ritheshntech-lang/RITHESH/tree/main/portfolio-builds)
