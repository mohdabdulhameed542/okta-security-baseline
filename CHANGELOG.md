# Changelog

## [0.1.0] - 2026-12-06

### Added

- `modules/okta-baseline`: admin and break-glass groups, password, authenticator enrollment and global session policies, ThreatInsight settings and an optional IP blocklist zone that rejects /0 ranges, covered by a `terraform test` file with a mock provider. Policy priorities are optional inputs.
- `examples/basic`, a call to the module that authenticates as an OAuth service app.
- Detection write-ups `OKTA001` to `OKTA009` for admin role grants, API token creation, MFA resets, ThreatInsight, policy and network zone changes, and proxied sign-ins.
- `scripts/query_system_log.py`, which writes System Log events as JSON Lines. It defaults `--until` to the current time, stops at an empty page, refuses next links to another origin and retries HTTP 429 up to three times.
- Offline pytest suite, CI for Terraform and Python, and `docs/hardening.md`.

### Changed

- The WebAuthn authenticator resource sets `prevent_destroy`, because destroying it deactivates the authenticator for the whole org.
