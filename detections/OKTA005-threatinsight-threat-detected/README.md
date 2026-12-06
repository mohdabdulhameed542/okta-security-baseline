# OKTA005 ThreatInsight threat detected

## What it detects
ThreatInsight judged a request high threat: [security.threat.detected](https://developer.okta.com/docs/reference/api/event-types/). The event has no username.

## Why it matters
It marks credential stuffing or password spraying from IPs Okta rates as malicious. The `outcome.result` shows whether the request was denied, rate limited or allowed (DENY, RATE_LIMIT, ALLOW per the ThreatInsight help page).

## Filter
`eventType eq "security.threat.detected"`

Request: `GET /api/v1/logs` on example.okta.com with `filter` and `since` parameters.

## Triage
- Read `outcome.result` and `client.ipAddress`.
- Find sign-ins from that IP: `eventType eq "user.session.start" and client.ipAddress eq "<ip-address>"`.
- Look for success among them. `debugContext.debugData.threatSuspected` holds the string `true` on flagged sign-ins, but debugData keys can change.
- Check whether ThreatInsight runs in audit or enforce mode.

## False positives
- Trusted corporate or partner IPs not set as exempt zones.
- Security scanners run against the tenant.

## Response
- If any sign-in from the IP succeeded, treat that account as compromised.
- Move ThreatInsight from log only to enforcement after exempting trusted zones.
- Add the IP to a blocklist network zone if needed.
