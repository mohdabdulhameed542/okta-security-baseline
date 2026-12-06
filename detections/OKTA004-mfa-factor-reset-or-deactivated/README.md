# OKTA004 MFA factor reset or deactivated

## What it detects

All factors of a user were reset (`user.mfa.factor.reset_all`) or a single factor was deactivated (`user.mfa.factor.deactivate`). Both are listed in the [event type catalog](https://developer.okta.com/docs/reference/api/event-types/).

## Why it matters

Resetting factors lets an attacker enroll a device of their own on a hijacked account, and it is a routine step in helpdesk social engineering.

## Filter

`eventType eq "user.mfa.factor.reset_all"`

`eventType eq "user.mfa.factor.deactivate"`

Run one query per event type.

Request: [`GET /api/v1/logs`](https://developer.okta.com/docs/api/openapi/okta-management/management/tags/systemlog/other/listlogevents) on example.okta.com with `filter` and `since` parameters. OAuth scope: `okta.logs.read`.

## Triage

- Compare `actor` with `target` to tell self service from an admin action.
- Check `client.ipAddress` and `outcome.result`.
- Look for an enrollment right after (`user.mfa.factor.activate`) and a nearby `user.account.reset_password`.
- Look for `system.email.mfa_reset_notification.sent_message`, then ask the user.

## False positives

- A lost or replaced phone handled by the helpdesk.
- A planned move from one authenticator to another.

## Response

- Suspend the account and reset the password if the reset was unexpected.
- Re-enroll factors only after identity is verified out of band.
- Review sessions that started after the reset.
