# OKTA009 Session start through a proxy

## What it detects

A `user.session.start` event (listed in the [event type catalog](https://developer.okta.com/docs/reference/api/event-types/)) where [`securityContext.isProxy`](https://developer.okta.com/okta-sdk-nodejs/jsdocs/LogSecurityContext.html) is boolean `true`. The event records an attempt and does not prove that a usable session was established.

## Why it matters

A proxy can hide where a sign-in attempt came from, but the flag alone does not show misuse.

## Filter

`eventType eq "user.session.start"`

After retrieval, keep only events where `securityContext.isProxy` is boolean `true`. The [query guide](https://developer.okta.com/docs/reference/system-log-query/) lists no server-side filter for this field.

The [shared request explanation](../README.md#request-and-scope) covers the System Log call and its scope.

## Triage

- Read `actor.id` and `actor.alternateId` for the account.
- Review `client.ipAddress`, `client.userAgent` and `outcome.result`.
- Decide whether the connection came through an approved proxy, and compare it with the account's recent sign-ins.

## False positives

- Sign-ins through an approved corporate proxy.
- A user on a personal proxy.

## Response

- When other evidence points to unauthorized access, clear the affected sessions and review application access.
- Record approved proxy use for tuning.
