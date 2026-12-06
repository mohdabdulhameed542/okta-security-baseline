# Contributing

Run the [local checks](README.md#checks-without-an-okta-org) before opening a pull request. They run Terraform formatting and validation, TFLint, Ruff lint and format checks, strict mypy, and pytest. Tests must not connect to an Okta org.

Keep changes focused. State what changed, why, and which checks ran. For Terraform changes, note any changes to permissions or admin access. Cite official sources for new Okta facts. Do not include credentials, tenant details, state, or live log payloads.
