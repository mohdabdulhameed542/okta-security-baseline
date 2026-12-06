# System Log detections

Nine detections for the Okta System Log. Each folder has a filter for `GET /api/v1/logs` on example.okta.com (OAuth scope `okta.logs.read`), triage steps, false positives and response. Event type strings come from the [event type catalog](https://developer.okta.com/docs/reference/api/event-types/).

| ID | Name | eventType | Severity |
| --- | --- | --- | --- |
| [OKTA001](OKTA001-admin-role-granted-user/README.md) | Admin role granted to a user | [user.account.privilege.grant](https://developer.okta.com/docs/reference/api/event-types/) | High |
| [OKTA002](OKTA002-admin-role-granted-group/README.md) | Admin role granted to a group | [group.privilege.grant](https://developer.okta.com/docs/reference/api/event-types/) | High |
| [OKTA003](OKTA003-api-token-created/README.md) | API token created | [system.api_token.create](https://developer.okta.com/docs/reference/api/event-types/) | High |
| [OKTA004](OKTA004-mfa-factor-reset-or-deactivated/README.md) | MFA factor reset or deactivated | [user.mfa.factor.reset_all](https://developer.okta.com/docs/reference/api/event-types/), [user.mfa.factor.deactivate](https://developer.okta.com/docs/reference/api/event-types/) | Medium |
| [OKTA005](OKTA005-threatinsight-threat-detected/README.md) | ThreatInsight threat detected | [security.threat.detected](https://developer.okta.com/docs/reference/api/event-types/) | Medium |
| [OKTA006](OKTA006-user-reported-suspicious-activity/README.md) | End user reported suspicious activity | [user.account.report_suspicious_activity_by_enduser](https://developer.okta.com/docs/reference/api/event-types/) | High |
| [OKTA007](OKTA007-policy-updated-or-deleted/README.md) | Policy updated or deleted | [policy.lifecycle.update](https://developer.okta.com/docs/reference/api/event-types/), [policy.lifecycle.delete](https://developer.okta.com/docs/reference/api/event-types/) | High |
| [OKTA008](OKTA008-network-zone-changed/README.md) | Network zone changed | [zone.create](https://developer.okta.com/docs/reference/api/event-types/), [zone.update](https://developer.okta.com/docs/reference/api/event-types/), [zone.delete](https://developer.okta.com/docs/reference/api/event-types/) and related zone.* events | Medium |
| [OKTA009](OKTA009-session-start-via-proxy/README.md) | Session start through a proxy | [user.session.start](https://developer.okta.com/docs/reference/api/event-types/) | Low |

Severity is the triage priority this repo assigns. It is not the LogEvent `severity` field.

## Using the filters

- Filter syntax: https://developer.okta.com/docs/reference/system-log-query/
- Endpoint and parameters: https://developer.okta.com/docs/api/openapi/okta-management/management/tags/systemlog/other/listlogevents
- The query guide documents `eq`, `ne`, `sw`, `co`, `ew` and `and`. Detections with several event types therefore use one query per event type. `scripts/query_system_log.py` sends `--filter` unchanged, so an expression with `or` or parentheses reaches Okta exactly as typed.
- The System Log returns events from the last 90 days. Poll with ascending sort and follow the next Link header.
- Late-arriving events can make bounded queries incomplete. Re-query overlapping windows.
