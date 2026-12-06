# OKTA002 Admin role granted to a group

## What it detects

An admin role was assigned to a group (`group.privilege.grant`, listed in the [event type catalog](https://developer.okta.com/docs/reference/api/event-types/)).

## Why it matters

Every current and future member of the group inherits the role, so one grant can reach many accounts and later membership changes extend it silently.

## Filter

`eventType eq "group.privilege.grant"`

Request: [`GET /api/v1/logs`](https://developer.okta.com/docs/api/openapi/okta-management/management/tags/systemlog/other/listlogevents) on example.okta.com with `filter` and `since` parameters. OAuth scope: `okta.logs.read`.

## Triage

- Read `actor.id` and `actor.alternateId` for who made the grant, and `target` for the group `id` and `displayName`.
- List the group members in the Admin Console and look for accounts that should not be there.
- Check the actor's `client.ipAddress` and `authenticationContext`.
- Compare with the change ticket or the `okta_group_role` resource in Terraform.

## False positives

- Delegating a role to a standing admin group.
- Terraform applying `okta_group_role`, including this module.

## Response

- If unapproved, remove the role from the group and look for a matching `group.privilege.revoke`.
- Remove unexpected members, then review what they did after the grant.
- Review the actor session as described in OKTA001.
