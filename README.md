# Okta Security Baseline

This repository defines an Okta baseline in Terraform and provides System Log detections and a query tool. Use it to review identity controls and monitor changes to them.

## Quickstart

### Checks without an Okta org

Run from the repository root. Installation and initialization can download dependencies; none of these checks requires Okta credentials.

```sh
terraform fmt -check -recursive
for dir in modules/okta-baseline examples/basic; do
  terraform -chdir="$dir" init -backend=false
  terraform -chdir="$dir" validate
  tflint --chdir="$dir" --init
  tflint --chdir="$dir"
done

python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-dev.txt
ruff check
ruff format --check
mypy --strict scripts tests
pytest
```

### Plan in a development org

Create `examples/basic/example.tfvars` using the inputs declared by the example. Set the service app and org inputs for your development org. Keep the private key in a secrets manager and supply it separately; do not put it in the tfvars file or commit it.

```sh
terraform -chdir=examples/basic init
terraform -chdir=examples/basic plan -var-file=example.tfvars
```

Review the plan before applying. Confirm admin access and break-glass access before enforcing changes.

### Query the System Log

Set `OKTA_ORG_URL` to the full HTTPS org URL, such as `https://example.okta.com`. Set `OKTA_ACCESS_TOKEN` from your secret store to an OAuth bearer access token with `okta.logs.read`.

```sh
python3.12 scripts/query_system_log.py \
  --since 2026-12-05T12:00:00Z \
  --until 2026-12-05T13:00:00Z \
  --filter 'eventType eq "group.privilege.grant"' \
  --limit 100
```

Use a recent time range for your org. `--limit` sets the page size, not the total number of events. The script follows `rel="next"` links and writes one JSON object per line to standard output. Check the exit status before treating the output as complete.

## Requirements and permissions

- Local checks need Terraform, TFLint, Python 3.12, and the packages in `requirements-dev.txt`. The query script uses only the Python standard library.
- Terraform plan and apply and live log queries need a real Okta Identity Engine org.
- Terraform uses an API service app with the OAuth 2.0 client credentials flow. Register the public key on the app and supply the private key to Terraform. Request only the scopes granted to the app and needed for the managed configuration. See [Okta's Terraform access guide](https://developer.okta.com/docs/guides/terraform-design-access-security/main/) and the [provider authentication docs](https://raw.githubusercontent.com/okta/terraform-provider-okta/master/docs/index.md).
- [Okta's scope catalog](https://developer.okta.com/docs/api/oauth2/) lists `okta.policies.manage`, `okta.networkZones.manage`, `okta.groups.manage`, `okta.roles.manage`, `okta.behaviors.manage`, `okta.threatInsights.manage`, and `okta.authenticators.manage`. It also lists `okta.policies.read`, `okta.networkZones.read`, and `okta.groups.read`. This is not a grant list. The verified sources do not map these scopes to individual Terraform resources. Verify the minimum grants for the configuration in a development org before rollout.
- The [System Log endpoint](https://developer.okta.com/docs/api/openapi/okta-management/management/tags/systemlog/other/listlogevents) requires `okta.logs.read`. The script uses an existing token; it does not obtain one.

## Design

- `modules/okta-baseline` defines admin and break-glass groups, a `SUPER_ADMIN` group role assignment, a password policy and rule, an MFA enrollment policy, a global session policy and rule, ThreatInsight settings, and an optional IP blocklist zone.
- `examples/basic` shows how to call the module with OAuth service app authentication.
- `detections/` contains detection drafts `OKTA001` through `OKTA009`. Use the [event catalog](https://developer.okta.com/docs/reference/api/event-types/) and [System Log query guide](https://developer.okta.com/docs/reference/system-log-query/) when reviewing their filters.
- [Hardening guidance](docs/hardening.md) covers org settings to review before rollout.

## Limitations

- CI has never applied the module to a live org. Validation and mocked log queries do not verify tenant behavior or service app permissions.
- Detection thresholds are untuned. Review event volume and false positives in your org before alerting.
- Provider resource docs were read from the master branch, which may be ahead of release `8.0.0`. Check the [provider release listing](https://registry.terraform.io/v1/providers/okta/okta) and verify arguments against the pinned version before release.
