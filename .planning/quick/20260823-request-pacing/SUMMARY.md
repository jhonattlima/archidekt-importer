---
slug: request-pacing
status: complete
---

# Request Pacing Summary

Implemented serialized request pacing in `HttpTransport` with a default 0.75-second interval between requests. 429 responses now honor `Retry-After` when supplied and otherwise use bounded retry delays already defined by the policy. The production transport now uses a `requests.Session` with a normalized cookie mapping, while injected urllib openers remain supported by tests. Added a pacing test and corrected the status command’s session-validity message.

Verification: `PYTHONPATH=src python3 -m pytest -q` — 17 passed.
