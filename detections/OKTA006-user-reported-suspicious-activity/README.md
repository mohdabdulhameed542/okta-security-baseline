# OKTA006 End user reported suspicious activity

## What it detects
A user reported activity on their account as suspicious: [user.account.report_suspicious_activity_by_enduser](https://developer.okta.com/docs/reference/api/event-types/).

## Why it matters
The user saw a notification for something they did not do. That is direct evidence of attempted or successful access by someone else.

## Filter
`eventType eq "user.account.report_suspicious_activity_by_enduser"`

Request: `GET /api/v1/logs` on example.okta.com with `filter` and `since` parameters.

## Triage
- Read `actor.id` and `actor.alternateId`: the reporting user.
- List their recent sessions: `eventType eq "user.session.start" and actor.id eq "<user-id>"`.
- Check `client.ipAddress`, `client.userAgent` and `outcome.result` of those sessions.
- Look for password or factor changes: [user.account.update_password](https://developer.okta.com/docs/reference/api/event-types/), [user.mfa.factor.deactivate](https://developer.okta.com/docs/reference/api/event-types/).
- Contact the user through a known channel.

## False positives
- The user did not recognize their own new device or travel.
- A report made by mistake.

## Response
- If the activity is not the user's, expire the password and clear sessions and factors.
- Review applications reached from the suspicious session.
- Record the outcome for tuning.
