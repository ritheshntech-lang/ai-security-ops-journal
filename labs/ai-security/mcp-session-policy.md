# MCP session ownership policy rehearsal — 27 Dec 2026

## Why

A server-side session ID identifies context, not the identity or permissions of the requester. A release of the MCP Everything reference server added a principal-binding check for legacy authenticated HTTP sessions. The example below rehearses that design principle independently; it does not implement or reproduce that server's transport patch.

## Reproduce

Source: [MCP Docs lab, exact revision](https://github.com/ritheshntech-lang/RITHESH/tree/ca526811dacbf2b17d9ad1a32438beda66fa8f4b/portfolio-builds/mcp-docs).

From the lab directory, install the documented dependencies into a virtual environment and run:

```sh
python -m unittest discover -s tests -v
```

The fixture supplies an authenticated principal separately from the model's payload and binds a session to a fixture owner and allowed API versions.

```mermaid
flowchart LR
    A[Trusted fixture principal] --> C{Session owner matches?}
    B[Session ID and exact route] --> C
    C -- No --> D[Generic denial]
    C -- Yes --> E{Route version and metadata scope allowed?}
    E -- No --> D
    E -- Yes --> F[Read synthetic catalog]
    F --> G[Exact source citation]
```

## Observed locally

- Python 3.12.16; MCP 1.29.0. Six original tests, including actual stdio discovery and tool call, plus twelve new isolated policy tests: 18/18 passed twice.
- Alice can read her permitted route and obtains source `docs.json#D-101`. Bob cannot use Alice's session, even when requesting a version that Alice could read.
- Wrong owner, wrong version, cross-version metadata without scope, malformed requests, claimed identity and repeated denials do not invoke the catalog.
- A simulated lookup error and invalid payload return generic responses; tested application logs exclude synthetic marker strings.
- No changes to the original stdio server or dependency version.

## Boundaries and next exercise

This is an AI-assisted local synthetic fixture, **not** production authentication, an HTTP transport, session creation/revocation/expiry, or an integration with real API data. Search/changelog and original stdio calls are not secured by this separate helper. Successful payloads, external/proxy logs and policy configuration in live infrastructure are not tested.

For personal practice: add an independent table of allowed and rejected version/owner combinations, predict lookup counts before running tests, change one test to prove the gate fails, restore it, and explain why authentication differs from resource authorization.

Reference: [MCP reference servers v2.10.0](https://github.com/modelcontextprotocol/servers/releases/tag/v2.10.0).
