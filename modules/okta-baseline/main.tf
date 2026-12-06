locals {
  threat_insight_actions = {
    log   = "audit"
    block = "block"
  }

  admin_password_rule = {
    change              = "ALLOW"
    reset               = "ALLOW"
    self_service_unlock = "DENY"
  }
}

resource "okta_group" "admins" {
  name        = var.admin_group_name
  description = "Membership grants the SUPER_ADMIN role."
}

resource "okta_group" "break_glass" {
  name        = var.break_glass_group_name
  description = "Emergency access accounts. This module assigns no role and attaches no policy to this group."
}

resource "okta_group_role" "admins" {
  group_id  = okta_group.admins.id
  role_type = "SUPER_ADMIN"
}

# The okta_policy_* resources in provider 8.x accept groups_included only, with no
# groups_excluded argument. Each policy below applies to the admin group alone, so the
# break-glass group is outside every policy as long as its accounts are not members of
# the admin group. See docs/hardening.md.
resource "okta_policy_password" "admins" {
  name                          = "Baseline admin password"
  auth_provider                 = "OKTA"
  groups_included               = [okta_group.admins.id]
  password_min_length           = var.password_min_length
  password_history_count        = var.password_history_count
  password_max_lockout_attempts = var.password_max_lockout_attempts
  priority                      = var.password_policy_priority
  status                        = "ACTIVE"
}

resource "okta_policy_rule_password" "admins" {
  name            = "Baseline admin password rule"
  policy_id       = okta_policy_password.admins.id
  password_change = local.admin_password_rule.change
  password_reset  = local.admin_password_rule.reset
  password_unlock = local.admin_password_rule.self_service_unlock
}

# The FIDO2 (WebAuthn) authenticator must be active before the enrollment policy can
# require it. Key "webauthn" identifies it. If the org already has this authenticator,
# create acts as a soft import: the existing authenticator is adopted, not recreated.
# Delete only deactivates it, which affects the whole org, so prevent_destroy guards it.
# https://registry.terraform.io/providers/okta/okta/latest/docs/resources/authenticator
resource "okta_authenticator" "webauthn" {
  key    = "webauthn"
  name   = "FIDO2 (WebAuthn)"
  status = "ACTIVE"

  lifecycle {
    prevent_destroy = true
  }
}

# This policy controls enrollment. Requiring a phishing-resistant factor at Admin Console
# sign-in is a separate app sign-in policy setting.
# https://help.okta.com/oie/en-us/content/topics/security/mfa/mfa-enable-admins.htm
resource "okta_policy_mfa" "admins" {
  name            = "Baseline admin authenticator enrollment"
  groups_included = [okta_group.admins.id]
  is_oie          = true
  priority        = var.mfa_policy_priority
  status          = "ACTIVE"

  webauthn = {
    enroll = "REQUIRED"
  }

  okta_verify = {
    enroll = "OPTIONAL"
  }

  depends_on = [okta_authenticator.webauthn]
}

# okta_policy_signon manages the global session policy (policy type OKTA_SIGN_ON), which
# Identity Engine orgs also use. Policy order is set by priority; see signon_policy_priority.
# https://developer.okta.com/docs/api/openapi/okta-management/management/tag/Policy/
resource "okta_policy_signon" "admins" {
  name            = "Baseline admin global session"
  groups_included = [okta_group.admins.id]
  priority        = var.signon_policy_priority
  status          = "ACTIVE"
}

resource "okta_policy_rule_signon" "admins" {
  name                = "Baseline admin global session rule"
  policy_id           = okta_policy_signon.admins.id
  access              = "ALLOW"
  mfa_required        = true
  mfa_prompt          = "SESSION"
  mfa_remember_device = false
  session_lifetime    = var.global_session_lifetime_minutes
  session_idle        = var.global_session_idle_minutes
  session_persistent  = false

  lifecycle {
    precondition {
      condition     = var.global_session_idle_minutes <= var.global_session_lifetime_minutes
      error_message = "global_session_idle_minutes must not exceed global_session_lifetime_minutes."
    }
  }
}

# Warning: a wrong CIDR here blocks sign-in from those addresses before authentication,
# including admins and break-glass accounts. Check every range against admin egress IPs.
resource "okta_network_zone" "blocklist" {
  count = length(var.blocked_ip_cidrs) > 0 ? 1 : 0

  name     = "Baseline IP blocklist"
  type     = "IP"
  usage    = "BLOCKLIST"
  status   = "ACTIVE"
  gateways = toset(var.blocked_ip_cidrs)
}

resource "okta_threat_insight_settings" "baseline" {
  action = local.threat_insight_actions[var.threat_insight_action]
}
