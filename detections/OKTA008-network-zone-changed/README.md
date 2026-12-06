# OKTA008 Network zone changed

## What it detects

A network zone was created, updated, deleted, activated, deactivated, added to the blocklist or removed from it. The event types are `zone.create`, `zone.update`, `zone.delete`, `zone.activate`, `zone.deactivate`, `zone.make_blacklist` and `zone.remove_blacklist`, all in the [event type catalog](https://developer.okta.com/docs/reference/api/event-types/).

## Why it matters

An attacker with admin access can remove a hostile range from a blocklist zone, or add their own egress to a zone that sign-on policies treat as trusted and so prompt less for MFA. A mistaken edit to a blocklist zone can block admin egress before authentication.

## Filter

One query per event type:

- `eventType eq "zone.create"`
- `eventType eq "zone.update"`
- `eventType eq "zone.delete"`
- `eventType eq "zone.activate"`
- `eventType eq "zone.deactivate"`
- `eventType eq "zone.make_blacklist"`
- `eventType eq "zone.remove_blacklist"`

For the endpoint and token scope, read [Request and scope](../README.md#request-and-scope).

## Triage

- Read `actor.id` and `actor.alternateId` for the actor.
- Check `target` for the zone, then `published` and `outcome.result`.
- Compare the zone with its approved ranges and list the policies that reference it.

## False positives

- A scheduled update to approved network ranges.
- Planned activation or retirement of a zone.

## Response

- For an unauthorized change, keep the event and restore the approved zone.
- Review access during the change window for the policies that use the zone.
