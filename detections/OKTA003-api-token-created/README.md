# OKTA003 API token created

## What it detects
An unscoped API token was generated: [system.api_token.create](https://developer.okta.com/docs/reference/api/event-types/).

## Why it matters
Tokens inherit the permissions of the admin who created them and act without interactive sign-in or MFA. They expire after 30 days of inactivity, so an unused stolen token is short-lived but a used one is not.

## Filter
`eventType eq "system.api_token.create"`

Request: `GET /api/v1/logs` on example.okta.com with `filter` and `since` parameters.

## Triage
- Read `actor.id`, `actor.alternateId` and the `target` token entry.
- Check `client.ipAddress` and `authenticationContext` of the creating session.
- Find token use with `transaction.detail.requestApiTokenId eq "<token-id>"`.
- Confirm an owner and a purpose for the token.
- Related events: [system.api_token.revoke](https://developer.okta.com/docs/reference/api/event-types/), [system.api_token.request_outside_allowed_range](https://developer.okta.com/docs/reference/api/event-types/).

## False positives
- Legacy integration setup that still needs a token.
- Rotation of a known token.

## Response
- Revoke the token in the Admin Console if there is no owner.
- Review requests made with the token.
- Prefer an OAuth 2.0 service app with scoped access for the integration.
