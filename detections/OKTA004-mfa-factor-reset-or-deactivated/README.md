# OKTA004 MFA factor reset or deactivated

## What it detects
All factors of a user were reset ([user.mfa.factor.reset_all](https://developer.okta.com/docs/reference/api/event-types/)) or one factor was deactivated ([user.mfa.factor.deactivate](https://developer.okta.com/docs/reference/api/event-types/)).

## Why it matters
Resetting factors lets an attacker enroll their own device on a hijacked account. It is a standard step in helpdesk social engineering.

## Filter
`eventType eq "user.mfa.factor.reset_all"`

`eventType eq "user.mfa.factor.deactivate"`

Run one query per event type. Request: `GET /api/v1/logs` on example.okta.com with `filter` and `since`.

## Triage
- Compare `actor` and `target`: self service or by an admin.
- Check `client.ipAddress` and `outcome.result`.
- Look for a following enrollment: [user.mfa.factor.activate](https://developer.okta.com/docs/reference/api/event-types/), and a nearby [user.account.reset_password](https://developer.okta.com/docs/reference/api/event-types/).
- Check [system.email.mfa_reset_notification.sent_message](https://developer.okta.com/docs/reference/api/event-types/) and ask the user.

## False positives
- Lost or replaced phone handled by the helpdesk.
- Authenticator migration.

## Response
- If unexpected, suspend the account and reset the password.
- Re-enroll factors only after verifying identity out of band.
- Review sessions started after the reset.
