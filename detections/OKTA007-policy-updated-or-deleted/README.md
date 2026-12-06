# OKTA007 Policy updated or deleted

## What it detects

A policy was updated (`policy.lifecycle.update`) or deleted (`policy.lifecycle.delete`). Both are listed in the [event type catalog](https://developer.okta.com/docs/reference/api/event-types/).

## Why it matters

A policy change can weaken access requirements or break sign-ins.

## Filter

`eventType eq "policy.lifecycle.update"`

`eventType eq "policy.lifecycle.delete"`

Run one query per event type.

Request: [`GET /api/v1/logs`](https://developer.okta.com/docs/api/openapi/okta-management/management/tags/systemlog/other/listlogevents) on example.okta.com with `filter` and `since` parameters. OAuth scope: `okta.logs.read`.

## Triage

- Read `actor.id` and `actor.alternateId` for the actor.
- Check `target` for the affected policy, then `published` and `outcome.result`.
- Compare the change with the approved record and the last known configuration.

## False positives

- A policy rollout or rollback that went through change control.
- Removal of a policy nobody uses any more.

## Response

- For an unauthorized change, keep the event and restore the approved configuration.
- Review sign-ins during the change window and other changes by the same actor.
