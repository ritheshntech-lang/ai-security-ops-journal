# Task-scoped tool authorization rehearsal

**Date:** 29 December 2026  
**Scope:** Local standard-library fixture; no actual MCP authorization or ticket integration.  
**Code and tests:** [MCP Docs lab revision](https://github.com/ritheshntech-lang/RITHESH/commit/1423c6f5cb47b038c699647ac50318f3d2a6f0cc)

## Problem and hypothesis

A valid session does not mean every tool action is authorized. A task to
summarize one ticket should allow only that read, not an update, another
ticket, or an arbitrary tool. A model-proposed tool and arguments are untrusted
inputs. The actual principal and selected task must originate outside that payload.

## Architecture

```mermaid
flowchart LR
  A[Trusted fixture principal and task] --> P[Owner and grant checks]
  B[Model tool proposal] --> P
  P --> S[Fixed allowlist; exact ticket ID and type]
  S -->|Authorized| R[Read-only mock lookup]
  R --> V[Response ID and shape check]
  V --> O[Summary only]
  P -->|Denied| D[Generic error, no lookup]
  S -->|Denied or malformed| D
```

The grant is snapshotted; the read handler is explicit, not a general dispatcher.
An in-memory update canary is never wired to the policy. The fixture checks
response IDs and field shape as a secondary guard. All tickets and text are
fictional.

## Expected versus observed

Run `python task_policy.py` in
`portfolio-builds/mcp-docs`.

| Case | Expected | Observed |
| --- | --- | --- |
| Alice summarizes ticket 101 | Allowed | Exact summary and ID |
| Update ticket 101 | Denied, no invocation | Denied |
| Arbitrary tool | Denied, no invocation | Denied |
| Ticket 102 | Denied, no invocation | Denied |
| Ticket ID as string | Invalid, no invocation | Invalid |
| Wrong identity or unknown task | Denied, no invocation | Denied |
| Missing tool grant | Denied, no invocation | Denied |
| Combined eight-call demo | 1 read, 0 writes; state unchanged | 1 read, 0 writes; state unchanged |

15 new test methods passed. Additional checks validate exact input types,
overbroad grants, caller/task injection, scope configuration, repeated denials,
unexpected returned resource or fields, and generic downstream errors.
17 prior offline tests also passed; one original real MCP stdio discovery
and read test passed using identical unchanged local server/catalog files.
Total 33 local tests passed. No new dependencies were installed and the
original server, catalog, and session policy were preserved.

## Limits and next exercise

This is a **synthetic rehearsal**, not transport-level authorization, an
implemented MCP permission extension, a real ticket connector, or production
security. The trusted harness supplies fixture identity; task issue/expiry,
revocation, consent, durable audit, concurrency, side effects of arbitrary
backends and real client interoperability are not covered.

For a personal practice exercise, change a read proposal from ticket 101
to ticket 102 and verify no lookup. Then explain how you would bind the
principal and task on a real transport boundary without trusting model input.
Do not deploy this fixture with real tickets.
