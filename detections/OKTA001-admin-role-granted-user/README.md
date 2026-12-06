# OKTA001 Admin role granted to a user

## What it detects
An admin role was granted to or changed for a user: [user.account.privilege.grant](https://developer.okta.com/docs/reference/api/event-types/).

## Why it matters
A new admin is the fastest path to full tenant control and a common persistence step after account takeover.

## Filter
`eventType eq "user.account.privilege.grant"`

Request: `GET /api/v1/logs` on example.okta.com with `filter` and `since` parameters.

## Triage
- Read `actor.id` and `actor.alternateId`: who granted the role.
- Read `target` items: who received it.
- Check `client.ipAddress`, `client.userAgent` and `authenticationContext` of the actor session.
- Compare with the change ticket or the Terraform plan if `okta_user_admin_roles` manages it.
- Related events: [app.oauth2.client.privilege.grant](https://developer.okta.com/docs/reference/api/event-types/), [iam.resourceset.bindings.add](https://developer.okta.com/docs/reference/api/event-types/).

## False positives
- Planned onboarding of an administrator.
- Applying Terraform with an admin role resource.

## Response
- If unapproved, remove the role in the Admin Console and check for [user.account.privilege.revoke](https://developer.okta.com/docs/reference/api/event-types/).
- Review everything the actor did in the same session by filtering on `actor.id`.
- Treat the actor account as compromised if the grant was not theirs.
