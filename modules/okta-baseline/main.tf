locals {
  threat_insight_actions = {
    log   = "audit"
    block = "block"
  }
}

resource "okta_group" "admins" {
  name        = var.admin_group_name
  description = "Membership grants the SUPER_ADMIN role."
}

resource "okta_group" "break_glass" {
  name        = var.break_glass_group_name
  description = "Emergency access accounts. This module assigns no role to this group."
}

resource "okta_group_role" "admins" {
  group_id  = okta_group.admins.id
  role_type = "SUPER_ADMIN"
}

resource "okta_policy_password" "admins" {
  name                          = "Baseline admin password"
  auth_provider                 = "OKTA"
  groups_included               = [okta_group.admins.id]
  password_min_length           = var.password_min_length
  password_history_count        = var.password_history_count
  password_max_lockout_attempts = var.password_max_lockout_attempts
  status                        = "ACTIVE"
}

resource "okta_policy_rule_password" "admins" {
  name            = "Baseline admin password rule"
  policy_id       = okta_policy_password.admins.id
  password_change = "ALLOW" # pragma: allowlist secret
  password_reset  = "ALLOW" # pragma: allowlist secret
  password_unlock = "DENY"  # pragma: allowlist secret
}

# Enrollment does not require a phishing-resistant factor at Admin Console sign-in.
# https://help.okta.com/oie/en-us/content/topics/security/mfa/mfa-enable-admins.htm
resource "okta_policy_mfa" "admins" {
  name            = "Baseline admin authenticator enrollment"
  groups_included = [okta_group.admins.id]
  is_oie          = true
  status          = "ACTIVE"

  webauthn = {
    enroll = "REQUIRED"
  }

  okta_verify = {
    enroll = "OPTIONAL"
  }
}

# This resource manages the Classic global session policy. Verify support alongside
# Identity Engine enrollment and review policy order in a test org before applying.
# https://registry.terraform.io/providers/okta/okta/latest/docs/resources/policy_signon
resource "okta_policy_signon" "admins" {
  name            = "Baseline admin global session"
  groups_included = [okta_group.admins.id]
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
