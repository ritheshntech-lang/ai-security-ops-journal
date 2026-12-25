# Persistent diagnostic review budget

**Date:** 2026-12-25  
**Scope:** local Python standard-library / synthetic SQLite experiment. AI-assisted implementation, not proof of personal mastery.

Source code: [portfolio revision d01bfac](https://github.com/ritheshntech-lang/RITHESH/commit/d01bfac854916d5517d5b451a17e0eab84976bf1).

## Question

How can an interrupted review avoid charging its budget twice when resumed? A local run needs stable identity, immutable budget and approval tied to a precise request. A process-local counter disappears on restart, and checking a counter outside a transaction lets concurrent requests see the same free slot.

[LangGraph persistence documentation](https://docs.langchain.com/oss/python/langgraph/persistence) explains why persisted thread state matters for interruption and resumption. [SQLite transaction documentation](https://www.sqlite.org/lang_transaction.html) explains the write transaction and contention behavior of BEGIN IMMEDIATE. This lab is inspired by those concepts; it implements a separate local SQLite gate, not a LangGraph checkpointer.

## Design

- The trusted local fixture operator establishes a stable run ID and a budget of 0–100. Recreating the same run with the same budget is harmless; changing that budget is rejected.
- One allowlisted action, `record_diagnostic_review`, records a diagnostic review receipt only. Approval binds run, request, action, target and expiration. Approval is immutable. The fixed fixture clock is passed by trusted code; this is not time synchronization or production authentication.
- A unique `(run_id, request_id)` accepted receipt is the budget charge. In a single `BEGIN IMMEDIATE` transaction, check the existing receipt, exact approval, expiry and count; insert and commit, or reject and roll back. A matching accepted receipt after reopen is returned unchanged, even after expiry; that is a lookup of prior work, not new consent. New requests at or beyond expiry are rejected.
- Same-ID conflicting targets, missing approval, unknown run, wrong action, expired approval, exhausted capacity and invalid inputs are rejected. Error text omits payload and SQLite internal error details.

## Reproduce

From the linked revision with Python 3.10+:

```sh
cd portfolio-builds/incident-triage
python -B -m unittest -v
python -B review_budget.py
python -B triage.py
```

**Observed:** 19/19 unit tests passed in an isolated temporary directory (9 new tests and all 10 prior). They used actual on-disk temporary SQLite files. A two-thread/connection test synchronized competing requests and accepted exactly one final slot; an injected transaction failure left zero receipt rows, and a subsequent valid retry accepted one. The standalone CLI emitted:

```json
{"same_receipt_after_restart": true, "receipt_count": 1, "next_request": "Review budget exhausted.", "remediation_executed": false}
```

The existing triage CLI still reported 2 incidents, 4 distinct alerts and 2 citations. Exact changed files on GitHub matched the tested and documented content. The other seven portfolio labs were not rerun.

## Limits

No external tool was called by the review gate; it only writes a local synthetic receipt. No SDK LangGraph execution, production authentication, trusted identity service, multi-host distributed locking, power-loss resilience, real telemetry or real remediation was tested. Database writers must be trusted; local code can directly alter the database. The injected failure covers transaction rollback, not a real crash.

## Interview practice

**Why use BEGIN IMMEDIATE?** It acquires SQLite's write transaction before checking available capacity, so separate connections cannot both reserve the same last slot based on stale reads. This can serialize writers and produce contention; handle failures without treating them as authorization.

**Why store receipts instead of only a mutable counter?** A durable receipt provides an exact idempotency key and evidence of accepted work; the budget counts that same record. This avoids a separate counter/receipt update mismatch.

**Why can an expired approval still return an old receipt?** The review was already committed while valid. An exact replay simply retrieves that historical acceptance; it does not start an action or consume another slot.

## 30-minute personal exercise

Run the commands locally, then predict and check results for a zero-slot budget, a fresh request at the expiry boundary, and a replay after reopening. Inspect the two-connection and rollback tests. Explain aloud how durable identity and atomic receipt creation differ from a real authorization service. Mark complete only after independently reproducing the behavior.
