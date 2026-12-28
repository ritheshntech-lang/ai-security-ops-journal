# Offline sender outbox rehearsal — 28 Dec 2026

## Problem and tradeoff

A field app may collect data without connectivity. Save the event locally before sending; retry with a stable ID and immutable payload. Do not interpret a timeout as proof the server rejected it. This pattern is useful for connectivity gaps and durable API integrations, not when the device must never retain the data or when the server cannot deduplicate.

## Reproduce

[Exact Webhook Gateway revision](https://github.com/ritheshntech-lang/RITHESH/tree/5c6e65439c299562968cb939fb368783a0ddcabb/portfolio-builds/webhook-gateway).

From the lab directory use the documented virtual environment and dependencies:

```sh
python -m unittest -v test_outbox
python -m unittest -v
```

```mermaid
flowchart LR
    A[Capture fictional entry] --> B[(Local immutable outbox)]
    B -->|Retry same ID and body| C[Signed gateway intake]
    C --> D[(Gateway queue)]
    D --> E[Worker]
    E --> F[(Mock CRM)]
    C -->|Matching positive ACK| B
```

Expected: the sender keeps pending state after a lost reply, retries with the original ID and body and acknowledges only an accepted/duplicate response matching that ID. A new signature is created per attempt; no signing secret is persisted in the outbox.

## Observed locally

- 16 baseline tests passed; 6 additional tests passed with the full Webhook Gateway suite (22/22). Python 3.12, FastAPI 0.141.1, Pydantic 2.13.4, HTTPX 0.28.1.
- A distinct capture process exited before any network access. Reopening its SQLite database preserved the pending entry with zero attempts.
- Local FastAPI accepted the event but the fixture lost the response. The receiver worker delivered one synthetic CRM row; the sender persisted pending/one attempt. After reopening, the sender retried identical bytes with a fresh signature 301 synthetic seconds later, received duplicate ACK and reached acknowledged/two attempts. The existing worker had no additional record to deliver.
- A changed same-ID payload was rejected locally and by the gateway, while an invalid/mismatched ACK or connection error left the row pending. A positive gateway ACK can coexist with zero CRM rows: delivery is a separate stage.
- No new HTTP endpoint, no real data or hosted services.

## Limitations and personal exercise

This AI-assisted local rehearsal is single-sender and manually polled. There is no real device/network, queue scheduler, encryption at rest, multi-sender locking, live PostgreSQL or actual CRM integration. It does not establish exactly-once transport. Attempt count records the start of a transmission attempt, not proof that bytes were sent. Real field data requires consent, secure storage, deletion/retention and access control. Production retries need bounded backoff, error classification and a way to recover deliberately quarantined items.

Run the tests yourself, then intentionally change the same ID to a new ID on retry. Predict the outcome, observe it, fix it, and explain the difference between gateway acceptance and destination delivery.

**Interview question:** Why not mark the record delivered as soon as HTTP 202 returns?

**Answer:** It is only acceptance into the gateway queue. The CRM worker may still be pending, fail, or retry. The local client can mark acceptance acknowledged while preserving a separate destination delivery state.

References: [SQLite transactions](https://www.sqlite.org/lang_transaction.html), [SQLite UPSERT](https://www.sqlite.org/lang_upsert.html).
