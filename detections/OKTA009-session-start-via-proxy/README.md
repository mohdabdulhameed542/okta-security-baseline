# OKTA009 Session start through a proxy

## What it detects

A [user.session.start](https://developer.okta.com/docs/reference/api/event-types/) event where [`securityContext.isProxy`](https://developer.okta.com/okta-sdk-nodejs/jsdocs/LogSecurityContext.html) is boolean `true`. The event records an attempt and does not prove a usable session was established.

## Why it matters

A proxy can hide the origin of a sign-in attempt. The proxy flag alone does not establish misuse.

## Filter

`eventType eq "user.session.start"`

Request: [`GET /api/v1/logs`](https://developer.okta.com/docs/api/openapi/okta-management/management/tags/systemlog/other/listlogevents) on example.okta.com with `filter` and `since` parameters. OAuth scope: `okta.logs.read`.

After retrieval, keep only events where `securityContext.isProxy` is boolean `true`. The [query guide](https://developer.okta.com/docs/reference/system-log-query/) lists no server-side filter for this field, so filter after retrieval.

## Triage

- Read `actor.id` and `actor.alternateId` to identify the account.
- Review `client.ipAddress`, `client.userAgent`, and `outcome.result`.
- Check whether the connection used an approved proxy. Compare the attempt with recent sign-ins for the account.

## False positives

- A sign-in through an approved corporate proxy.
- A user signing in through a personal proxy.

## Response

- If other evidence indicates unauthorized access, clear the affected sessions and review application access.
- Record approved proxy use for tuning.
