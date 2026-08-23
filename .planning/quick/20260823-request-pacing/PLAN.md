---
type: quick
slug: request-pacing
status: complete
---

# Request Pacing

Add polite serialized request pacing and bounded server-directed backoff to the Archidekt transport so account imports do not issue a burst of requests.

Tasks:

- Add a configurable minimum interval between requests.
- Honor numeric and HTTP-date `Retry-After` values for 429 responses.
- Add transport pacing coverage and keep the default import sequential.
- Update the status message and verify the full test suite.
