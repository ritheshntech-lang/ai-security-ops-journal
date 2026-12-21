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
