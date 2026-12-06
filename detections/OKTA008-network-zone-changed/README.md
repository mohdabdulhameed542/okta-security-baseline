# OKTA008 Network zone changed

## What it detects

A network zone was created, updated, deleted, activated, deactivated, added to the blocklist, or removed from the blocklist: [zone.create](https://developer.okta.com/docs/reference/api/event-types/), [zone.update](https://developer.okta.com/docs/reference/api/event-types/), [zone.delete](https://developer.okta.com/docs/reference/api/event-types/), [zone.activate](https://developer.okta.com/docs/reference/api/event-types/), [zone.deactivate](https://developer.okta.com/docs/reference/api/event-types/), [zone.make_blacklist](https://developer.okta.com/docs/reference/api/event-types/), or [zone.remove_blacklist](https://developer.okta.com/docs/reference/api/event-types/).

## Why it matters

A zone change can admit traffic that should be blocked or block traffic that should be admitted.

## Filter

Run one query per event type:

- `eventType eq "zone.create"`
- `eventType eq "zone.update"`
- `eventType eq "zone.delete"`
- `eventType eq "zone.activate"`
- `eventType eq "zone.deactivate"`
- `eventType eq "zone.make_blacklist"`
- `eventType eq "zone.remove_blacklist"`

Request: [`GET /api/v1/logs`](https://developer.okta.com/docs/api/openapi/okta-management/management/tags/systemlog/other/listlogevents) on example.okta.com with `filter` and `since` parameters. OAuth scope: `okta.logs.read`.

## Triage

- Read `actor.id` and `actor.alternateId` to identify the actor.
- Check `target` for the affected zone. Review `published` and `outcome.result`.
- Compare the zone with its approved configuration and identify policies that use it.

## False positives

- A scheduled update to approved network ranges.
- Planned activation or retirement of a zone.

## Response

- If the change was unauthorized, preserve the event and restore the approved zone configuration.
- Review access during the change window for policies that use the zone.
