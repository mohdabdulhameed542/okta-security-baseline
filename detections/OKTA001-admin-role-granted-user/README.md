# OKTA001 Admin role granted to a user

## What it detects

An admin role was granted to or changed for a user (`user.account.privilege.grant`, listed in the [event type catalog](https://developer.okta.com/docs/reference/api/event-types/)).

## Why it matters

A new admin is a common persistence step after account takeover. Impact depends on the role granted: Super Administrator gives control of the whole org, while a role scoped to a group or app limits what the new admin can change.

## Filter

`eventType eq "user.account.privilege.grant"`

Run this filter as described in [Request and scope](../README.md#request-and-scope).

## Triage

- Read `actor.id` and `actor.alternateId` for who granted the role, and the `target` items for who received it.
- Check `client.ipAddress`, `client.userAgent` and `authenticationContext` of the actor session.
- Match the grant to a change ticket, or to the Terraform plan if `okta_user_admin_roles` manages it.
- Related events: `app.oauth2.client.privilege.grant` and `iam.resourceset.bindings.add`.

## False positives

- Planned onboarding of an administrator.
- A Terraform apply that includes an admin role resource.

## Response

- If unapproved, remove the role in the Admin Console and look for a matching `user.account.privilege.revoke`.
- Filter on `authenticationContext.externalSessionId` to review everything done in the same session. If that field is empty, filter on `actor.id` within a time window as a broader fallback.
- If the actor did not make the grant, treat that account as compromised.
