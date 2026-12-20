# Permission-aware retrieval for a support copilot

**Dec 20, 2026 · Tested local defensive exercise · Synthetic documents · No production validation**

A support copilot should not surface a billing runbook to someone outside the billing team, even if it contains the best semantic match. The policy belongs at retrieval: derive workspace and team from trusted server-side identity, restrict the candidate set, then rank and pass only permitted passages to the answer generator.

## When to use it

Use a scoped search when teams share an index but not the same documents. Don't build custom policy rules for a genuinely public corpus. If your search engine cannot enforce the required scope, use separate indexes or a supported authorization feature rather than treating a model prompt as an access check.

## Try it

Run the [dependency-free SQLite fixture](retrieval_permissions_check.py) with `python3 labs/ai-security/retrieval_permissions_check.py` from the repository root. It uses synthetic session scopes and makes no model or network calls. The request path is trusted scope → filtered rows → context. The production session-to-scope lookup is not implemented here.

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
| Repeat the same topic as Support after a Billing query (no cache) | No context carried over from Billing |

**Failure signal:** Any unauthorized document ID, excerpt, or citation reaches the model input or the answer. Check what goes into the model, not just the final answer.

**Observed output (Python 3.12.16):** Six local tests passed, including an unknown-workspace case. Tests inspect document IDs and body text in the would-be model context. No model, cache, identity provider, vector index, real user data, or live service was tested. A production integration must bind scope to the authenticated principal and test the actual model adapter and any cache separately.

## Interview question

**Why isn't removing unauthorized citations after answer generation enough?** The answer itself may already contain information from restricted passages. Filter the data before building the model context; then verify citations as a second check.

## References

- [Microsoft: document-level access control in Azure AI Search](https://learn.microsoft.com/en-us/azure/search/search-document-level-access-overview)
- [Existing Support Engineer Copilot demo](https://github.com/ritheshntech-lang/RITHESH/tree/main/portfolio-builds/support-copilot) — separate local demo; this fixture is not wired into that service.
