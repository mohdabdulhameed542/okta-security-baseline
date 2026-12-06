# OKTA003 API token created

## What it detects

An unscoped API token was generated (`system.api_token.create`, listed in the [event type catalog](https://developer.okta.com/docs/reference/api/event-types/)).

## Why it matters

A token inherits the permissions of the admin who created it and works without interactive sign-in or MFA. It expires after 30 days of inactivity, so an unused stolen token is short-lived but a token in regular use is not.

## Filter

`eventType eq "system.api_token.create"`

See [Request and scope](../README.md#request-and-scope) for how to send this query.

## Triage

- Read `actor.id`, `actor.alternateId` and the `target` token entry.
- Check `client.ipAddress` and `authenticationContext` of the creating session.
- Find token use with `transaction.detail.requestApiTokenId eq "<token-id>"`.
- Ask who owns the token and what it is for.
- Related events: `system.api_token.revoke` and `system.api_token.request_outside_allowed_range`.

## False positives

- Setting up a legacy integration that still needs a token.
- Replacing a token that is already known and owned.

## Response

- Revoke the token in the Admin Console when nobody owns it.
- Review the requests made with it.
- For the integration itself, move to an OAuth 2.0 service app with scoped access.
