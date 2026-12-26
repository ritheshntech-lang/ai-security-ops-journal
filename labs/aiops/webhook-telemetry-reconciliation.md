# Webhook telemetry reconciliation

**Date:** 2026-12-26  
**Scope:** AI-assisted, local synthetic SQLite experiment; not evidence of personal mastery or production deployment.

[Runnable gateway revision](https://github.com/ritheshntech-lang/RITHESH/commit/7d7eea92b3d600b4a439ec14901f12430794b8ff) · [OpenTelemetry: missing telemetry](https://opentelemetry.io/docs/concepts/instrumentation/telemetry-completeness/)

## Why this matters

A team may see no reported errors while an outcome event is missing. The dashboard is not the durable record. This check helps flag a discrepancy after the observation window has settled. It is not a determination that a job failed or was lost; investigate the retained state and telemetry pipeline separately.

## Design

```text
Signed HTTP -> unique SQLite event -> leased worker -> synthetic CRM
                       |                       |
                       +-> retained state      +-> simulated observer
                            aggregate              snapshot
                                  \                /
                                    compare counts
                                        |
                                match / investigate
                                or inconclusive
```

Three fictional accepted IDs: A delivered, B dead, C queued. Repeated A is a duplicate, not another job. A lease or retry keeps a job pending. The database gives a single grouped snapshot over one isolated retained set. The synthetic monitoring snapshot includes a caller-supplied scope, logical cut and counter epoch. A mismatch in those fields or an unsettled collection lag is inconclusive.

## Reproduce

Clone or download the linked revision; from its gateway folder:

```sh
python -m pip install -r requirements.txt
python -m unittest -v test_reconcile
python -m unittest -v
python demo.py
```

Expected (fixture): accepted 3 = delivered 1 + dead 1 + pending 1. Drop failure telemetry, leaving observed counts (3, 1, 0, 1). After lag the diagnostic should return:

```json
{"status":"investigate","observed_gap":1,"retained_minus_observed":{"accepted":0,"delivered":0,"dead":1,"pending":0}}
```

Observed: 16/16 local SQLite tests passed twice (10 new, 6 prior). Tests exercised actual signed HTTP intake, worker state and reopening, missing failure and category swaps despite balanced totals, duplicate/retry/lease, collection lag, mismatched scope/cut/epoch, unknown state and invalid counts. Original demo still delivers one CRM record after two attempts. Only aggregate counts and category deltas are returned, not identifiers or payloads.

## When not to use this check

Do not compare cumulative event counters across resets with a pending gauge from a different population or time. This schema does not store historical transitions; cut and epoch are supplied by the trusted fixture and the collector is simulated. A sampled-out trace does not establish lost execution. A matched count can hide compensating omissions or duplicates. Production use requires stable cohort definitions, state/history retention, counter reset tracking, independent exporter observability, authorization and retention rules. Live PostgreSQL and a real OpenTelemetry collector were not tested for this extension.

## Interview question

**Why not alert when the observed failure count is zero?** Zero may mean no failures or missing telemetry. Reconcile against durable unique acceptance and terminal/pending state for a comparable scope, allowing delivery lag; investigate sustained per-state gaps and watch collector health independently.

## 30-minute personal practice

Run the tests, modify the missing-failure fixture to omit success instead, then make the observed counts sum to three while swapping two outcome categories. Predict the status and run the tests. Explain why count equality does not establish completeness and why a reset makes the comparison inconclusive. Mark personal completion only after independent execution.
