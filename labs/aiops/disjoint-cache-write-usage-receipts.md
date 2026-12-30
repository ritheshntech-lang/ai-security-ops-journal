# Disjoint cache-write usage receipts

**Date:** 2026-12-30  
**Scope:** AI-assisted, offline synthetic exercise; not a provider adapter, real billed amount, production deployment or proof of personal mastery.

[Runnable gateway revision](https://github.com/ritheshntech-lang/RITHESH/commit/c22a5cb7e077c5cc8024cb4c1e84bc4d258e50b8) · [Langfuse PR #2243](https://github.com/langfuse/langfuse-python/pull/2243) · [SDK v5.4.0](https://github.com/langfuse/langfuse-python/releases/tag/v5.4.0)

## Problem

If a count already includes two subcategories, summing the count and both subcategories double-counts usage. The source PR addresses overlapping Anthropic cache-creation counts in a callback. This independent lab uses a deliberately narrow fictional contract, not the upstream parser.

## Design

```text
aggregate + 5m + 1h
         |
  validate explicit integer counts
         |
  reject if 5m + 1h > aggregate
         |
  remainder = aggregate - 5m - 1h
         |
  disjoint components: 5m + 1h + remainder
```

## Reproduce

From the revision's `portfolio-builds/llm-gateway` folder:

```sh
python demo_usage_receipt.py
python -m unittest -v test_usage_receipt
# Also verify the original gateway after installing its requirements:
python -m pip install -r requirements.txt
python -m unittest -v
python demo.py
```

| Synthetic counts (aggregate,5m,1h) | Normalized total | Remainder |
| --- | ---: | ---: |
| (100,60,40) | 100 (rather than naive 200) | 0 |
| (100,60,20) | 100 (rather than naive 180) | 20 |
| (100,0,0) | 100 | 100 |
| (100,80,40) | rejected | rejected |

**Observed:** 17/17 local tests (8 new, 9 existing) passed twice, once before commit and once against byte-equal files fetched from the exact main commit. The new tests include 21 invalid-field subcases and 286 valid small aggregate/split combinations. Both demo entry functions passed in an in-memory import harness with Python 3.12; the existing mock FastAPI fallback still works. CI push query returned no runs. No live provider was called.

## Boundaries

This helper accepts already-known counts; it does not interpret missing data, provider schemas, streaming events, rates, retries, currency or billing. It deliberately rejects booleans and unsupported types or totals rather than guessing. The existing gateway's OpenAI-compatible adapter remains unchanged. A correct token count is not a verified invoice. No upstream code was copied or integration tested.

## Personal practice (35 minutes)

Run the standalone tests, predict results for the four fixtures, deliberately break normalization by keeping the full aggregate as the remainder, run tests, restore the correct logic, and explain what a real provider adapter would still need to verify. Personal completion remains pending until independently demonstrated.
