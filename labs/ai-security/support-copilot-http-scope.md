# Support Copilot: test the access boundary at the HTTP entry point

Date: 2026-12-22

## Problem and experiment

A retrieval filter is only useful if it is applied before ranking, and the request cannot select a more privileged scope. This AI-assisted synthetic localhost lab integrates the workspace/team fixture with the actual support-copilot FastAPI entry point. It does not implement production authentication.

[Implementation and tests](https://github.com/ritheshntech-lang/RITHESH/commit/11a2e2bbfb30aed2b6a72a223395dc8cdab374af).

The process selects one fictional principal through its startup environment. Three principal configurations cover different teams in the same workspace and the same team in different workspaces. The API accepts a question and retrieval mode, not a caller-selected workspace/team. Missing/unknown configured identity is denied; headers cannot grant another scope. Returned passages and citations must be restricted to allowed runbook IDs.

## Observed results

- 16 tests passed, one optional LangGraph test skipped because the optional dependency was not installed.
- 42 frozen questions × 3 fixture scopes × 2 retrieval modes = 252 HTTP responses checked. No out-of-scope citation IDs or full passages were returned in those tests.
- Missing/unknown principal returned HTTP 403. Attempting to add scope identity in JSON returned HTTP 422.
- Mocked pgvector query construction was constrained to permitted IDs and unexpected returned IDs failed closed. A live scoped PostgreSQL test was not run.
- The original unscoped CLI and frozen evaluation data and thresholds remained unchanged. The earlier near-miss supported-answer and handoff limitations still apply.

## Reproduce locally

From the [support-copilot project](https://github.com/ritheshntech-lang/RITHESH/tree/main/portfolio-builds/support-copilot), install the pinned project test dependencies and run:

```bash
python -m pip install -r requirements-test.txt
python -m unittest discover -s tests -v
```

Run the localhost API with the documented fixture principal using the project README. Inspect one permitted citation and one same-team/different-workspace denial. Explain why filtering after retrieval, or accepting a client-selected identity, would defeat the intended boundary.

## Limits and next step

The entire corpus is fictional and public. Anyone who can reach the demo process inherits the process-selected scope; this is not an authenticated multi-user system and must not be exposed publicly. Test count is not evidence of production security or answer accuracy. The next step is to personally reproduce the matrix, then validate scoped database behavior using a disposable local pgvector database. Keep a separately labeled holdout for any future answer-gate tuning.
