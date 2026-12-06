# Good first issues

## Add a `--q` option to the log query script

Labels: `good first issue`, `enhancement`

The List log events endpoint accepts a `q` keyword parameter next to `filter`. Expose it as `--q`, send it URL-encoded, and add one test in `tests/test_query_system_log.py` that checks the parameter on the first request. Mention it in the README query example.

## Write to a file only after a query succeeds

Labels: `good first issue`, `enhancement`

Add `--output PATH`. Events are collected in a temporary file next to the target and renamed over it only when the script exits 0, so a failed run never leaves a partial export.

Done when:

1. A mocked run that ends in HTTP 500 leaves no output file.
2. A mocked run that succeeds produces the same lines as standard output.

## Reject catch-all CIDRs in `blocked_ip_cidrs`

Labels: `good first issue`, `terraform`

A blocklist entry of `0.0.0.0/0` or `::/0` would block every sign-in, break-glass accounts included. Extend the validation in `modules/okta-baseline/variables.tf` so those ranges fail with a clear message, and keep the existing CIDR check.

Acceptance is a `terraform test` file (`.tftest.hcl`) that runs with explicit variable values: each prohibited range (`0.0.0.0/0` and `::/0`) fails variable validation, and a permitted range passes.

## Document the module inputs

Labels: `good first issue`, `documentation`

Create `modules/okta-baseline/README.md` with a table of every input, its type, default and the Okta setting it controls, plus the outputs. Link each row to the provider resource page. Keep the table in the same order as `variables.tf`.
