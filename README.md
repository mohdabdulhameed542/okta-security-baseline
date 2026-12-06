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
  tflint --chdir="$dir" --config="$PWD/.tflint.hcl" --init
  tflint --chdir="$dir" --config="$PWD/.tflint.hcl"
done
# Needs Terraform 1.7 or later (mock provider).
terraform -chdir=modules/okta-baseline test -test-directory=mock-tests

python3 -m venv .venv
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

Use a recent time range for your org. `--limit` sets the page size, not the total number of events. When `--until` is omitted the script uses the current time, so the query ends instead of becoming an [open-ended polling request](https://developer.okta.com/docs/reference/system-log-query/) with endless next links. It follows `rel="next"` links, stops at an empty page, and writes one JSON object per line to standard output. On HTTP 429 it waits until the time in `X-Rate-Limit-Reset` and retries up to three times; see Okta's [rate limit guidance](https://developer.okta.com/docs/reference/rl-best-practices/). Check the exit status before treating the output as complete.

## Requirements and permissions

- Local checks need Terraform 1.6 or later, TFLint, Python 3.12 or later, and the packages in `requirements-dev.txt`. `terraform test` in `modules/okta-baseline` needs Terraform 1.7 or later for its mock provider. The query script uses only the Python standard library.
- Terraform plan and apply and live log queries need a real Okta Identity Engine org.
- Terraform uses an API service app with the OAuth 2.0 client credentials flow. Register the public key on the app and supply the private key to Terraform. Request only the scopes granted to the app and needed for the managed configuration. See [Okta's Terraform access guide](https://developer.okta.com/docs/guides/terraform-design-access-security/main/) and the [provider documentation](https://registry.terraform.io/providers/okta/okta/latest/docs).
- Grant the service app these [OAuth scopes](https://developer.okta.com/docs/api/oauth2/), which cover the module's resources: `okta.groups.manage`, `okta.roles.manage`, `okta.policies.manage`, `okta.networkZones.manage`, `okta.threatInsights.manage` and `okta.authenticators.manage`.
- [Assign an admin role to the service app](https://developer.okta.com/docs/guides/implement-oauth-for-okta-serviceapp/main/) as well. The module assigns `SUPER_ADMIN` to a group and manages org-wide policies, so the app's role must cover those operations.
- The module manages the FIDO2 (WebAuthn) authenticator with [`okta_authenticator`](https://registry.terraform.io/providers/okta/okta/latest/docs/resources/authenticator). Creating it adopts an authenticator that already exists in the org. Destroying it only deactivates the authenticator, for the whole org, so the resource sets `prevent_destroy`. To retire it deliberately, first change any authenticator enrollment policy that requires FIDO2. Then, in a reviewed change, remove the `okta_authenticator` resource block and its `prevent_destroy` from your copy of the module, and either run `terraform state rm` on that address so Terraform forgets the authenticator without deactivating it, or apply to deactivate it org-wide. A final plan should show no change for that address.
- The IP blocklist blocks requests before authentication. A wrong CIDR can lock out admins, including break-glass accounts. Check every range against admin egress addresses.
- The [System Log endpoint](https://developer.okta.com/docs/api/openapi/okta-management/management/tags/systemlog/other/listlogevents) requires `okta.logs.read`. The script uses an existing token; it does not obtain one.

## Design

- `modules/okta-baseline` defines admin and break-glass groups, a `SUPER_ADMIN` group role assignment, a password policy and rule, an MFA enrollment policy, a global session policy and rule, ThreatInsight settings, and an optional IP blocklist zone.
- `examples/basic` shows how to call the module with OAuth service app authentication.
- `detections/` contains detection drafts `OKTA001` through `OKTA009`. Use the [event catalog](https://developer.okta.com/docs/reference/api/event-types/) and [System Log query guide](https://developer.okta.com/docs/reference/system-log-query/) when reviewing their filters.
- [Hardening guidance](docs/hardening.md) covers org settings to review before rollout.

## Limitations

- CI has never applied the module to a live org. Validation and mocked log queries do not verify tenant behavior or service app permissions.
- Detection thresholds are untuned. Review event volume and false positives in your org before alerting.
- Policy evaluation order is not managed unless you set `password_policy_priority`, `mfa_policy_priority` and `signon_policy_priority`. Left at null, each policy is added last, so an existing policy with a broader scope can take precedence. Check the order in the Admin Console after apply.
- A rate-limited System Log query is retried three times. If the limit persists the script exits nonzero after printing the events it already received, so the saved output can be partial.
- The provider is pinned to `~> 8.0`. The `okta_policy_*` resources take `groups_included` only, so the break-glass group is kept out of the policies by never adding its accounts to the admin group.
