# Good first issues

## Test that pagination rejects links outside the org

- Labels: `good first issue`, `tests`
- Description: Add a mocked System Log page whose next link points to another origin.
- Acceptance criteria: The first page is printed, the command exits nonzero, and the mocked client records exactly one request.

## Test invalid System Log response shapes

- Labels: `good first issue`, `tests`
- Description: Cover a response with a top-level object and an array containing a non-object event.
- Acceptance criteria: Both cases exit nonzero, report the response shape error on standard error, and produce no standard output.

## Document how to handle a rate-limited export

- Labels: `good first issue`, `documentation`
- Description: Add a short troubleshooting note for a System Log query that stops with HTTP 429.
- Acceptance criteria: Link to the official query guide, explain that saved output may be partial, and show how to rerun a bounded query without appending to the partial file.

## Test the page-size boundaries

- Labels: `good first issue`, `tests`
- Description: Add parameterized CLI tests for `--limit`.
- Acceptance criteria: Values `0` and `1000` reach the mocked request unchanged. Values `-1` and `1001` produce an argparse error before any request.
