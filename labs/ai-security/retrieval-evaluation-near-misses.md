# Retrieval evaluation: paraphrases and near misses

**Dec 21, 2026 · Tested locally on synthetic data · Not a production or access-control benchmark**

A support copilot can rank the right document high and still fail to return a safe, useful response. Track ranking and the decision to answer separately. For a query whose exact answer is not in the runbooks, require a handoff with no citations even if the topic itself looks familiar.

## Reproduce

From the Support Engineer Copilot directory in the [source commit](https://github.com/ritheshntech-lang/RITHESH/commit/8438baff19587b67a82b0f6cee7c93519a4a2640), run:

```sh
python3 evaluate_paraphrases.py
```

The fixture uses ten supported paraphrases and ten unsupported queries, including related-but-unanswerable questions. The script keeps the original scoring and thresholds, runs both modes against the same runbooks and prints each mismatch.

## What we observed

| Mode | Correct supported responses | Supported recall@3 | Unsupported handoffs |
| --- | ---: | ---: | ---: |
| Vector | 3/10 | 9/10 | 7/10 |
| Hybrid | 4/10 | 9/10 | 6/10 |

Both modes handed off a covered query about replacement Kubernetes Pods failing to become ready. Conversely, a query asking for an exact rollout setting it cannot substantiate should hand off even when a runbook mentions rollouts. These results use synthetic examples and no learned embedding, live users, model calls or tenant authentication.

## Decisions and checks

- If the expected source is missing from the top three, investigate retrieval. If it's present but not returned, inspect the selected source and evidence gate before changing either.
- Keep the test set fixed. If you tune on its mistakes, label it development data and collect a new blind set. Do not use this small fixture alone to choose a production threshold.
- Keep [workspace and team isolation](retrieval-permissions.md) in a separate access-control check. A relevant result can still be out of scope.

**Interview question:** What can improve recall without improving user outcomes? A ranking change can place more relevant documents in the top three while the answer gate still abstains, or while near-match unsupported requests get an unwarranted answer. Check both outcomes on the same labeled questions.

Reference: [NIST TREC test collections and relevance judgments](https://trec.nist.gov/howto.html).

## Dec 22 follow-up: trace the failure before tuning

**Observed with the same committed Python implementation and runbooks, unchanged thresholds.** The table shows the leading result, score, lead over second place, and actual decision for two frozen queries. Scores are rounded for display.

| Query | Mode | First result | Score | Lead | Decision |
| --- | --- | --- | ---: | ---: | --- |
| Replacement Pods never become ready | Vector | RB-06 | 0.0747 | 0.0085 | Handoff |
| Replacement Pods never become ready | Hybrid | RB-04 | 0.3228 | 0.2982 | Handoff |
| Exact maxSurge for three Pods | Vector | RB-04 | 0.2399 | 0.1639 | Answered (incorrect) |
| Exact maxSurge for three Pods | Hybrid | RB-04 | 0.4180 | 0.3929 | Answered (incorrect) |

For the supported readiness question, RB-04 appears third in vector and first in hybrid. Hybrid matches two of seven distinct query terms (0.2857 coverage) and has a clear lead, but its 0.3228 score is below the 0.33 minimum. Vector ranks a document with zero matching terms first, so it fails the match and score checks. For the unsupported exact-value question, the same two-of-seven coverage and a stronger score pass both gates even though RB-04 contains no maxSurge setting. The returned passage is real but the answer is not responsive to the requested fact.

**Proposed next check (not implemented):** distinguish a requested concrete parameter/value from a related topic. The evidence should include the requested fact before returning an answer. Avoid treating a score threshold as an entailment or authorization check. Do not tune the threshold on these now-inspected questions and call them a blind test. Preserve the observed baseline, design a separate development fixture, then evaluate on unseen labeled examples.

Reproduction from the [copilot source](https://github.com/ritheshntech-lang/RITHESH/blob/main/portfolio-builds/support-copilot/copilot.py): use `Search().rank(question, mode)` to inspect scores, coverage and matched terms, and `Search().run(question, mode)` for the final citation state. No API boundary, authentication or live production behavior was exercised in this follow-up.
