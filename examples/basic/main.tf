terraform {
  required_version = ">= 1.6"

  required_providers {
    okta = {
      source  = "okta/okta"
      version = "~> 8.0"
    }
  }
}

provider "okta" {
  org_name    = var.org_name
  base_url    = var.base_url
  client_id   = var.client_id
  scopes      = var.scopes
  private_key = var.private_key
}

module "okta_baseline" {
  source = "../../modules/okta-baseline"

  admin_group_name                = var.admin_group_name
  break_glass_group_name          = var.break_glass_group_name
  global_session_lifetime_minutes = var.global_session_lifetime_minutes
  global_session_idle_minutes     = var.global_session_idle_minutes
  password_min_length             = var.password_min_length
  password_history_count          = var.password_history_count
  password_max_lockout_attempts   = var.password_max_lockout_attempts
  blocked_ip_cidrs                = var.blocked_ip_cidrs
  threat_insight_action           = var.threat_insight_action
  password_policy_priority        = var.password_policy_priority
  mfa_policy_priority             = var.mfa_policy_priority
  signon_policy_priority          = var.signon_policy_priority
}
