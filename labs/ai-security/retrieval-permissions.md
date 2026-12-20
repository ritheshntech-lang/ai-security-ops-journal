# Permission-aware retrieval for a support copilot

**Dec 20, 2026 · Defensive design exercise · Synthetic documents · No production validation**

A support copilot should not surface a billing runbook to someone outside the billing team, even if it contains the best semantic match. The policy belongs at retrieval: derive workspace and team from trusted server-side identity, restrict the candidate set, then rank and pass only permitted passages to the answer generator.

## When to use it

Use a scoped search when teams share an index but not the same documents. Don't build custom policy rules for a genuinely public corpus. If your search engine cannot enforce the required scope, use separate indexes or a supported authorization feature rather than treating a model prompt as an access check.

## Try it

Start with this local fixture and no model calls:

| Document | Workspace | Team | Topic |
|---|---|---|---|
| refund-01 | demo-a | billing | Refund approval |
| hours-01 | demo-a | support | Support hours |
| refund-02 | demo-b | billing | Refund approval |

Authenticate the test user in the app and pass identifiers from the server session, not from the question body. For a minimal SQLite fixture, a search starts with:

```sql
SELECT id, body FROM runbooks
WHERE workspace_id = :workspace_id AND team_id = :team_id
  AND topic = :topic;
```

This uses a simple team-only policy. A real app may need multiple groups, document ACLs, or separate indexes. Rank only the returned rows, validate citations against those rows, and partition any cache by effective permission scope. If you cannot invalidate caches on permission changes, leave them off for this exercise.

## Acceptance tests

| Scenario | Expected output |
|---|---|
| Billing in demo-a asks about refunds | Cite refund-01 only |
| Support in demo-a asks about refunds | Return no verified answer; no excerpts or citations |
| Support in demo-a asks about support hours | Cite hours-01 |
| Billing in demo-b asks about refunds | Cite refund-02 only |
| Repeat a billing query as Support after warming the cache | Same no-evidence response as a cold Support query |

**Failure signal:** Any unauthorized document ID, excerpt, or citation reaches the model input or the answer. Check what goes into the model, not just the final answer.

**Observed output:** These are proposed acceptance checks, not test results for an implemented permission layer or a live deployment.

## Interview question

**Why isn't removing unauthorized citations after answer generation enough?** The answer itself may already contain information from restricted passages. Filter the data before building the model context; then verify citations as a second check.

## References

- [Microsoft: document-level access control in Azure AI Search](https://learn.microsoft.com/en-us/azure/search/search-document-level-access-overview)
- [Existing Support Engineer Copilot demo](https://github.com/ritheshntech-lang/RITHESH/tree/main/portfolio-builds/support-copilot) — separate local demo; this exercise proposes a new permission milestone.
