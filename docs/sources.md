# References

Official pages behind the settings, resources and queries in this repository. Examples use example.okta.com.

## Terraform provider and authentication

- [okta/okta provider documentation](https://registry.terraform.io/providers/okta/okta/latest/docs): provider arguments (`org_name`, `base_url`, `client_id`, `scopes`, `private_key`, `api_token`) and the resource pages used here: [okta_group](https://registry.terraform.io/providers/okta/okta/latest/docs/resources/group), [okta_group_role](https://registry.terraform.io/providers/okta/okta/latest/docs/resources/group_role), [okta_policy_password](https://registry.terraform.io/providers/okta/okta/latest/docs/resources/policy_password), [okta_policy_rule_password](https://registry.terraform.io/providers/okta/okta/latest/docs/resources/policy_rule_password), [okta_policy_mfa](https://registry.terraform.io/providers/okta/okta/latest/docs/resources/policy_mfa), [okta_authenticator](https://registry.terraform.io/providers/okta/okta/latest/docs/resources/authenticator), [okta_policy_signon](https://registry.terraform.io/providers/okta/okta/latest/docs/resources/policy_signon), [okta_policy_rule_signon](https://registry.terraform.io/providers/okta/okta/latest/docs/resources/policy_rule_signon), [okta_network_zone](https://registry.terraform.io/providers/okta/okta/latest/docs/resources/network_zone) and [okta_threat_insight_settings](https://registry.terraform.io/providers/okta/okta/latest/docs/resources/threat_insight_settings).
- The `okta_policy_password`, `okta_policy_mfa` and `okta_policy_signon` resources take `groups_included` and have no `groups_excluded` argument. The provider pins to `~> 8.0`.
- `okta_authenticator` identifies the FIDO2 (WebAuthn) authenticator with `key = "webauthn"`.
- [Terraform access and security design guide](https://developer.okta.com/docs/guides/terraform-design-access-security/main/): use an API service app with the client credentials flow, hold the private key in a secrets manager, grant least-privilege scopes. API tokens inherit the creating admin's permissions and expire after 30 days of inactivity.
- [Implement OAuth for Okta with a service app](https://developer.okta.com/docs/guides/implement-oauth-for-okta-serviceapp/main/): the section "Assign admin roles to the OAuth 2.0 service app" covers the role the app needs.
- [Okta OAuth 2.0 scopes](https://developer.okta.com/docs/api/oauth2/): `okta.groups.manage`, `okta.roles.manage`, `okta.policies.manage`, `okta.networkZones.manage`, `okta.threatInsights.manage`, `okta.authenticators.manage`, `okta.logs.read`.

## Hardening guidance

- [Require MFA for the Admin Console](https://help.okta.com/oie/en-us/content/topics/security/mfa/mfa-enable-admins.htm)
- [Global session lifetime (HealthInsight)](https://help.okta.com/en-us/content/topics/security/healthinsight/session-lifetime.htm): two hours or less.
- [Admin Console session settings](https://help.okta.com/en-us/content/topics/security/policies/configure-admin-session.htm): 12-hour lifetime and 15-minute idle timeout recommended; the lifetime must be at least the idle timeout.
- [Configure ThreatInsight](https://help.okta.com/en-us/content/topics/security/threat-insight/configure-threatinsight.htm) and [ThreatInsight System Log events](https://help.okta.com/en-us/content/topics/security/threat-insight/configure-threatinsight-system-log.htm): log only, or log and enforce (rate limit at low threat, block at high threat). Add trusted IP zones as exemptions first.
- [Enhanced dynamic zones](https://help.okta.com/en-us/content/topics/security/network/about-enhanced-dynamic-zones.htm): `DefaultEnhancedDynamicZone` starts inactive and cannot be renamed or deleted. Used as a blocklist it blocks before authentication and logs `security.request.blocked`. Conditions inside a zone are combined with AND.

## System Log

- [List log events](https://developer.okta.com/docs/api/openapi/okta-management/management/tags/systemlog/other/listlogevents): `GET /api/v1/logs`, scope `okta.logs.read`. Parameters: `since`, `until`, `after`, `filter`, `q`, `limit` (0 to 1000, default 100) and `sortOrder`. Pagination follows the `Link` header.
- [System Log query guide](https://developer.okta.com/docs/reference/system-log-query/): filter operators `eq`, `ne`, `sw`, `co`, `ew` and `and`; events from the last 90 days; a request without `until` is a polling request with endless next links, so the script sets it; each query times out after 30 seconds.
- [LogEvent object](https://developer.okta.com/okta-sdk-nodejs/jsdocs/LogEvent.html): `actor`, `client`, `outcome`, `securityContext`, `target`, `debugContext` and the other top-level fields.
- [Event type catalog](https://developer.okta.com/docs/reference/api/event-types/): every `eventType` string used in `detections/`.
- [Rate limit best practices](https://developer.okta.com/docs/reference/rl-best-practices/): `X-Rate-Limit-Reset` is the UTC epoch time in seconds at which the limit resets; retry 429 responses with backoff.
