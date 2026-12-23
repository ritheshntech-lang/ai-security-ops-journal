# LLM Gateway: test the error boundary, not just the model

**Lab date:** 2026-12-23  
**Status:** AI-assisted, local synthetic validation; not production security or a live-provider benchmark.

The gateway validates classification requests and provider output, and falls back to another provider after eligible failures. A validation failure can still expose data through an HTTP response, even before an upstream model is called.

## Reproduce and improve

The original six unittest cases passed. An additional local check showed that the default framework validation response could echo a fictional rejected extra field; malformed JSON also returned parser details. The improvement returns a generic 422 with a server-generated request ID, and an allowlisted application event containing only event name, request ID, HTTP status and elapsed time. Unexpected internal failures return a generic 500. Invalid input must not reach either provider.

## Test evidence

- Nine local automated tests passed after the change.
- Malformed/forbidden input: generic rejection; zero provider calls.
- Application event and validation/error response tests check that synthetic markers, sample provider key/body and exception text are not exposed.
- Timeout fallback, invalid provider output and the existing cost-accounting behavior remain covered. Unknown cost is still unknown, not a zero charge.
- No live LLM, payment, client data, key or production system was used.

[Implementation commit on main](https://github.com/ritheshntech-lang/RITHESH/commit/05553be5af89e91af3a955303cab56b17a69de8e)

## Limitations and next personal exercise

A successful validated model summary may still contain user or provider text. This test covers application-level error responses and the dedicated request event logger, not hosting access logs, proxy logs, model-provider retention, authentication, or production compliance.

Run the project locally, reproduce one invalid request and one successful fallback, explain why the request ID is generated at the server, then add a test with a new synthetic marker. Record actual observed results; do not claim independent mastery before doing the exercise.
