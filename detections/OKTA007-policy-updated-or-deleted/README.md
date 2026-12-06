# OKTA007 Policy updated or deleted

## What it detects

A policy update or deletion: [policy.lifecycle.update](https://developer.okta.com/docs/reference/api/event-types/) or [policy.lifecycle.delete](https://developer.okta.com/docs/reference/api/event-types/).

## Why it matters

A policy change can weaken access requirements or disrupt sign-ins. Check whether the change was approved and whether it had the intended effect.

## Filter

Run one query per event type:

- `eventType eq "policy.lifecycle.update"`
- `eventType eq "policy.lifecycle.delete"`

Request: [`GET /api/v1/logs`](https://developer.okta.com/docs/api/openapi/okta-management/management/tags/systemlog/other/listlogevents) on example.okta.com with `filter` and `since` parameters. OAuth scope: `okta.logs.read`.

## Triage

- Read `actor.id` and `actor.alternateId` to identify the actor.
- Check `target` for the affected policy. Review `published` and `outcome.result`.
- Compare the change with the approved change record and the last known policy configuration.

## False positives

- An approved policy rollout or rollback.
- Planned removal of an unused policy.

## Response

- If the change was unauthorized, preserve the event and restore the approved policy configuration.
- Review sign-ins during the change window and investigate other changes by the same actor.
