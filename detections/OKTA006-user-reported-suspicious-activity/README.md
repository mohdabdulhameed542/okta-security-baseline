# OKTA006 End user reported suspicious activity

## What it detects

A user reported activity on their account as suspicious (`user.account.report_suspicious_activity_by_enduser`, listed in the [event type catalog](https://developer.okta.com/docs/reference/api/event-types/)).

## Why it matters

The user received a notification for something they did not do, which is direct evidence that someone else tried or managed to use the account.

## Filter

`eventType eq "user.account.report_suspicious_activity_by_enduser"`

The request format and OAuth scope are covered in the [common request section](../README.md#request-and-scope).

## Triage

- Read `actor.id` and `actor.alternateId` for the reporting user.
- List their recent sessions: `eventType eq "user.session.start" and actor.id eq "<user-id>"`.
- Check `client.ipAddress`, `client.userAgent` and `outcome.result` on those sessions.
- Look for password or factor changes such as `user.account.update_password` and `user.mfa.factor.deactivate`.
- Contact the user through a channel you already trust.

## False positives

- The user did not recognize their own new device or a trip.
- A report submitted by mistake.

## Response

- If the activity is not the user's, expire the password and clear sessions and factors.
- Review the applications reached from the suspicious session.
- Note the outcome so the detection can be tuned.
