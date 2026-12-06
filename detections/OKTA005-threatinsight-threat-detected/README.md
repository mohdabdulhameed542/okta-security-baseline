# OKTA005 ThreatInsight threat detected

## What it detects

ThreatInsight judged a request high threat (`security.threat.detected`, listed in the [event type catalog](https://developer.okta.com/docs/reference/api/event-types/)). The event carries no username.

## Why it matters

It marks credential stuffing or password spraying from IP addresses Okta rates as malicious. `outcome.result` shows whether the request was denied, rate limited or allowed (DENY, RATE_LIMIT, ALLOW per the ThreatInsight help page).

## Filter

`eventType eq "security.threat.detected"`

Request: [`GET /api/v1/logs`](https://developer.okta.com/docs/api/openapi/okta-management/management/tags/systemlog/other/listlogevents) on example.okta.com with `filter` and `since` parameters. OAuth scope: `okta.logs.read`.

## Triage

- Read `outcome.result` and `client.ipAddress`.
- Find sign-ins from that address: `eventType eq "user.session.start" and client.ipAddress eq "<ip-address>"`.
- Look for successes among them. `debugContext.debugData.threatSuspected` holds the string `true` on flagged sign-ins, but debugData keys can change.
- Find out whether ThreatInsight runs in audit or enforce mode.

## False positives

- Trusted corporate or partner addresses that are not exempt zones.
- Security scanners aimed at the tenant.

## Response

- Treat any account with a successful sign-in from the address as compromised.
- After exempting trusted zones, switch ThreatInsight from log only to enforcement.
- Put the address in a blocklist network zone if it keeps returning.
