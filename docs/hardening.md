# Okta hardening

## Admin Console MFA

Enable at least two authenticators for the org. At least one must be phishing-resistant: Okta FastPass or a passkey using FIDO2 WebAuthn. Confirm every admin is enrolled in at least two authenticators before enforcing the policy. Require a phishing-resistant possession factor in the Admin Console app sign-on rule, prompt every time the user signs in, and require MFA in the catch-all rule. Verify break-glass access before enforcing the change.

## Break-glass accounts

The provider's `okta_policy_password`, `okta_policy_mfa` and `okta_policy_signon` resources accept `groups_included` and have no `groups_excluded` argument. Each policy in the module applies only to the admin group, so accounts that are not in that group are unaffected. Keep break-glass accounts in the break-glass group and out of the admin group. If you need them under a policy, add them separately.

The enrollment policy requires the FIDO2 (WebAuthn) authenticator to be active. The module manages it with [`okta_authenticator`](https://registry.terraform.io/providers/okta/okta/latest/docs/resources/authenticator). Okta never deletes an authenticator, so creating the resource adopts an existing WebAuthn authenticator and destroying it only deactivates it, which affects the whole org. The module marks it `prevent_destroy`.

Source: [Require MFA for the Admin Console](https://help.okta.com/oie/en-us/content/topics/security/mfa/mfa-enable-admins.htm).

## Session settings

Set the global session lifetime to two hours or less, per Okta HealthInsight. Review the Admin Console session separately from sign-on policies. Okta recommends a 12-hour Admin Console session lifetime and a 15-minute idle timeout. The lifetime must be at least the idle timeout.

Sources: [Global session lifetime](https://help.okta.com/en-us/content/topics/security/healthinsight/session-lifetime.htm) and [Admin Console session settings](https://help.okta.com/en-us/content/topics/security/policies/configure-admin-session.htm).

## ThreatInsight

Add trusted IP zones as exemptions before enabling ThreatInsight. Choose between logging suspicious authentication requests and logging with enforcement. In the module, `threat_insight_action = "log"` sets the provider action `audit` and `"block"` sets `block`. Enforcement rate limits requests at low threat and blocks requests at high threat. Review `security.threat.detected` in the System Log when assessing the change.

Sources: [Configure ThreatInsight](https://help.okta.com/en-us/content/topics/security/threat-insight/configure-threatinsight.htm) and [ThreatInsight System Log events](https://help.okta.com/en-us/content/topics/security/threat-insight/configure-threatinsight-system-log.htm).

## Network zones

Review who would be affected before enabling a blocklist. A wrong CIDR in `blocked_ip_cidrs` can lock out admins and break-glass accounts, because blocked requests are rejected before authentication. `DefaultEnhancedDynamicZone` covers anonymizing proxies, starts inactive, and cannot be renamed or deleted. An enhanced dynamic zone used as a blocklist blocks before authentication and records `security.request.blocked` for each block. Conditions within a zone are combined with AND; use separate zones for either-or conditions.

Source: [Enhanced dynamic zones](https://help.okta.com/en-us/content/topics/security/network/about-enhanced-dynamic-zones.htm).

## Module inputs and outputs

Inputs of `modules/okta-baseline`, in the order of `variables.tf`:

| Name | Type | Default | What it controls |
| --- | --- | --- | --- |
| `admin_group_name` | `string` | none (required) | Name of the group that receives the SUPER_ADMIN role. Must not be empty. |
| `break_glass_group_name` | `string` | none (required) | Name of the group for emergency access accounts. The module creates the group only: no role, no policy. Keep these accounts out of the admin group so the baseline policies do not apply to them. Must not be empty. |
| `global_session_lifetime_minutes` | `number` | `120` | Maximum global session lifetime in minutes. Okta HealthInsight recommends two hours or less. Must be between 1 and 120. |
| `global_session_idle_minutes` | `number` | `30` | Global session idle timeout in minutes. Must not exceed `global_session_lifetime_minutes`. Must be between 1 and 120. |
| `password_min_length` | `number` | `14` | Minimum password length. Must be at least 8. |
| `password_history_count` | `number` | `24` | Number of previous passwords that cannot be reused. Must be 0 or greater. |
| `password_max_lockout_attempts` | `number` | `5` | Failed sign-in attempts before the account is locked. Must be at least 1; zero would mean no limit. |
| `blocked_ip_cidrs` | `list(string)` | `[]` | CIDR ranges for the IP blocklist network zone, created only when the list is not empty. A wrong range can lock out admins and break-glass accounts, so check each one against admin egress addresses. Every entry must be a valid CIDR range, and a `/0` range such as `0.0.0.0/0` or `::/0` is rejected because it would block every sign-in. |
| `threat_insight_action` | `string` | `"log"` | ThreatInsight mode. `log` maps to the provider action `audit` and logs suspicious requests. `block` maps to the provider action `block` and logs and enforces by threat level. Must be `log` or `block`. |
| `password_policy_priority` | `number` | `null` | Evaluation priority of the password policy. Null leaves the provider and API default, which places the policy last. The provider rejects an invalid priority. |
| `mfa_policy_priority` | `number` | `null` | Evaluation priority of the authenticator enrollment policy. Null leaves the provider and API default, which places the policy last. The provider rejects an invalid priority. |
| `signon_policy_priority` | `number` | `null` | Evaluation priority of the global session policy. Null leaves the provider and API default, which places the policy last. The provider rejects an invalid priority. |

Outputs of `modules/okta-baseline`, in the order of `outputs.tf`:

| Name | Description |
| --- | --- |
| `admin_group_id` | ID of the group assigned the SUPER_ADMIN role. |
| `break_glass_group_id` | ID of the emergency access group. The module assigns it no role. |
| `password_policy_id` | ID of the admin password policy. |
| `mfa_policy_id` | ID of the admin authenticator enrollment policy. |
| `signon_policy_id` | ID of the admin global session policy. |
| `blocklist_zone_id` | ID of the IP blocklist zone, or null if no CIDRs are configured. |
