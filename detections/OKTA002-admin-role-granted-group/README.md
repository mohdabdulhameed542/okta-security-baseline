# OKTA002 Admin role granted to a group

## What it detects
An admin role was assigned to a group: [group.privilege.grant](https://developer.okta.com/docs/reference/api/event-types/).

## Why it matters
Every current and future member of the group inherits the role, so one grant can reach many accounts and later membership changes extend it silently.

## Filter
`eventType eq "group.privilege.grant"`

Request: `GET /api/v1/logs` on example.okta.com with `filter` and `since` parameters.

## Triage
- Read `actor.id` and `actor.alternateId`: who made the grant.
- Read `target` items: the group `id` and `displayName`.
- List the group members in the Admin Console and check for unexpected accounts.
- Check the actor `client.ipAddress` and `authenticationContext`.
- Compare with the change ticket or the `okta_group_role` resource in Terraform.

## False positives
- Planned delegation of a role to an admin group.
- Terraform applying `okta_group_role`.

## Response
- If unapproved, remove the role from the group and check for [group.privilege.revoke](https://developer.okta.com/docs/reference/api/event-types/).
- Remove unexpected members and review what they did since the grant.
- Investigate the actor session as in OKTA001.
