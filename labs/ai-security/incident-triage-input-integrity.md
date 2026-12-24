# Synthetic incident triage: validate before trusting evidence

**Date:** 2026-12-24  
**Scope:** Local, fictional telemetry; AI-assisted engineering exercise.  
**Code revision:** [60b8e16](https://github.com/ritheshntech-lang/RITHESH/commit/60b8e16b628f69bb2aa3b314e55b91274f0f6265)

## Problem

Incident triage summaries should be independent of the sequence in which equivalent alerts and logs arrive. The original implementation kept the first alert for a repeated ID but the last log with that ID; same-time alert ordering also depended on input order. This can hide conflicting evidence or alter a report even when the set of events is unchanged. Duplicate delivery of an identical record is different from two records making different claims under one identity.

The [CNCF December 9 Zero-Trust Telemetry article](https://www.cncf.io/blog/2026/12/09/zero-trust-telemetry-stopping-ai-powered-poisoning-attacks-on-observability-pipelines/) describes why operational systems must not assume collected telemetry is accurate, and points to layered controls for source authentication, validation, access boundaries and monitoring. This small local lab exercises one narrower invariant: record integrity and deterministic grouping. Neither syntactic validation nor a flag called synthetic establishes the truth of a real observation.

## Design

1. Validate the entire JSON list before producing a report: IDs, services and signals must be nonblank strings; only alert and log kinds are accepted; timestamps must have the exact integer type (Boolean values are rejected); the synthetic flag must be true; logs need a nonblank message. Reject repeated JSON object fields.
2. Canonicalize JSON objects with sorted keys. A repeated ID with the same canonical record is idempotent; a repeated ID that differs in any field rejects the batch with a generic error. Do not echo the ID or payload in an error.
3. Sort accepted records by timestamp, then ID. Group by service, signal and a five-minute window. Rank matching evidence by time proximity to the first alert, then timestamp and ID.
4. Offer a runbook only if matching evidence exists. Keep all output in human-review status; no execution path for remediation exists in the demo.

A first-wins or last-wins selector would choose one of two unverified claims without resolving their disagreement. For a small offline fixture, rejecting the whole batch is a useful fail-closed rule. In a live production pipeline, that policy could itself affect availability; use explicit quarantine and independent integrity signals rather than silently discard good events or pick an arbitrary winner.

The following is a minimal synthetic illustration, not an attack against a live system:

```python
from triage import run, InvalidBatch

alert = dict(id="a-1", service="checkout", signal="database",
             kind="alert", ts=1000, synthetic=True)
assert run([alert, alert])["incidents"][0]["alert_ids"] == ["a-1"]
try:
    run([alert, {**alert, "service": "catalog"}])
except InvalidBatch:
    pass
else:
    raise AssertionError("Expected batch rejection")
```

## Reproduce

From a checkout of the portfolio repository at revision `60b8e16b628f69bb2aa3b314e55b91274f0f6265`, with Python 3.10+:

```sh
cd portfolio-builds/incident-triage
python -B -m unittest -v
python -B triage.py
printf '%s' '[{"id":"local-test"}]' | python -B triage.py --input /dev/stdin
# Expected exit 2; message: Invalid synthetic telemetry event.
# On Windows, place the JSON in a local test file and pass its path.
python -B triage.py --serve --port 8085
# In another terminal:
curl -fsS http://127.0.0.1:8085/metrics
# Stop the local server with Ctrl+C.
```

**Expected:** the default fixture reports two incidents, four unique alerts and two citations; bad input fails before a report or HTTP listener can start.

**Observed before the fix:** switching the order of conflicting alert variants changed the service; switching conflicting log variants changed the cited text; switching same-time alert IDs changed their output order; a Boolean timestamp was accepted.

**Observed after the fix (2026-12-24):** 10 unit tests passed, including a test cycling through all 120 permutations of a five-record synthetic list with one duplicate. The default CLI report matched the previous output byte-for-byte. The malformed one-field input exited 2 with only the generic message shown above. The localhost metrics smoke check returned `triage_incidents 2`, `triage_grouped_alerts 4`, and `triage_evidence_refs 2`. The edited source and tests were executed in memory using Python's compiler in a read-only workspace; the CLI entry point and HTTP server ran normally with that source. Exact committed files were checked against the tested code.

**Not established:** the LangGraph SDK was unavailable in this run; no LangGraph execution, container deployment, live Prometheus/Grafana, real telemetry, authentication, source provenance, production performance or actual incident remediation was tested. The lab does not establish personal proficiency or imply independent human completion.

## Interview practice

**Q: Why validate everything before grouping?**  
A: The grouping and evidence steps assume a consistent schema and identity; otherwise a successful partial report can hide a malformed or conflicting record.

**Q: Why distinguish a Boolean from an integer in Python?**  
A: Boolean is a subtype of integer, so a generic integer check accepts it. The event schema requires an integer timestamp, not a flag, so the check uses the exact type.

**Q: Does deterministic output imply trustworthy telemetry?**  
A: No. Determinism lets us reproduce an outcome from valid inputs. Real telemetry also needs separate authentication, integrity and access controls; correctness at ingestion remains a separate question.

## 30-minute exercise

- 0–5 min: run the unit tests and identify the original synthetic fixture.
- 5–15 min: change a copy of one alert's ID and timestamp, then predict grouping before executing. Add an unrelated service log and predict whether it will be cited.
- 15–25 min: add one identical duplicate and one conflicting same-ID record in separate synthetic files. Confirm the duplicate is counted once, the conflict rejects the batch with exit 2, and changing event order does not change valid output.
- 25–30 min: explain the difference between record validation, truthful evidence, and authorized remediation aloud. Record the test results and uncertainties in your own words. Mark this exercise complete only after personally running and explaining it.
