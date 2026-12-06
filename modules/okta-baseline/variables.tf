variable "admin_group_name" {
  type        = string
  description = "Name of the group that receives the SUPER_ADMIN role."

  validation {
    condition     = length(trimspace(var.admin_group_name)) > 0
    error_message = "admin_group_name must not be empty."
  }
}

variable "break_glass_group_name" {
  type        = string
  description = "Name of the group for emergency access accounts. The module creates the group only: no role, no policy. Keep these accounts out of the admin group so the baseline policies do not apply to them."

  validation {
    condition     = length(trimspace(var.break_glass_group_name)) > 0
    error_message = "break_glass_group_name must not be empty."
  }
}

variable "global_session_lifetime_minutes" {
  type        = number
  description = "Maximum global session lifetime in minutes. Okta HealthInsight recommends two hours or less."
  default     = 120

  validation {
    condition     = var.global_session_lifetime_minutes >= 1 && var.global_session_lifetime_minutes <= 120
    error_message = "global_session_lifetime_minutes must be between 1 and 120."
  }
}

variable "global_session_idle_minutes" {
  type        = number
  description = "Global session idle timeout in minutes. Must not exceed global_session_lifetime_minutes."
  default     = 30

  validation {
    condition     = var.global_session_idle_minutes >= 1 && var.global_session_idle_minutes <= 120
    error_message = "global_session_idle_minutes must be between 1 and 120."
  }
}

variable "password_min_length" {
  type        = number
  description = "Minimum password length."
  default     = 14

  validation {
    condition     = var.password_min_length >= 8
    error_message = "password_min_length must be at least 8."
  }
}

variable "password_history_count" {
  type        = number
  description = "Number of previous passwords that cannot be reused."
  default     = 24

  validation {
    condition     = var.password_history_count >= 0
    error_message = "password_history_count must be 0 or greater."
  }
}

variable "password_max_lockout_attempts" {
  type        = number
  description = "Failed sign-in attempts before the account is locked."
  default     = 5

  validation {
    condition     = var.password_max_lockout_attempts >= 1
    error_message = "password_max_lockout_attempts must be at least 1. Zero would mean no limit."
  }
}

variable "blocked_ip_cidrs" {
  type        = list(string)
  description = "CIDR ranges for the IP blocklist network zone, created only when the list is not empty. Warning: a wrong range can lock out admins and break-glass accounts, so check each one against admin egress addresses."
  default     = []

  validation {
    condition     = alltrue([for cidr in var.blocked_ip_cidrs : can(cidrhost(cidr, 0))])
    error_message = "Every entry in blocked_ip_cidrs must be a valid CIDR range."
  }

  validation {
    condition     = alltrue([for cidr in var.blocked_ip_cidrs : !can(cidrhost(cidr, 0)) || try(tonumber(split("/", cidr)[1]) > 0, false)])
    error_message = "blocked_ip_cidrs must not contain a /0 range such as 0.0.0.0/0 or ::/0, which would block every sign-in."
  }
}

variable "threat_insight_action" {
  type        = string
  description = "ThreatInsight mode. log maps to the provider action audit and logs suspicious requests. block maps to the provider action block and logs and enforces by threat level."
  default     = "log"

  validation {
    condition     = contains(["log", "block"], var.threat_insight_action)
    error_message = "threat_insight_action must be log or block."
  }
}

variable "password_policy_priority" {
  type        = number
  description = "Evaluation priority of the password policy. Null leaves the provider and API default, which places the policy last. The provider rejects an invalid priority."
  default     = null
}

variable "mfa_policy_priority" {
  type        = number
  description = "Evaluation priority of the authenticator enrollment policy. Null leaves the provider and API default, which places the policy last. The provider rejects an invalid priority."
  default     = null
}

variable "signon_policy_priority" {
  type        = number
  description = "Evaluation priority of the global session policy. Null leaves the provider and API default, which places the policy last. The provider rejects an invalid priority."
  default     = null
}
