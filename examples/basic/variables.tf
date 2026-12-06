variable "org_name" {
  type        = string
  description = "Okta org subdomain."
}

variable "base_url" {
  type        = string
  description = "Okta domain suffix."
}

variable "client_id" {
  type        = string
  description = "OAuth 2.0 service app client ID."
}

variable "scopes" {
  type        = list(string)
  description = "OAuth 2.0 scopes granted to the service app and requested by the provider."
}

variable "private_key" {
  type        = string
  description = "Path to the unencrypted PKCS#1 private key for the service app."
  sensitive   = true
}

variable "admin_group_name" {
  type        = string
  description = "Name of the group that receives the SUPER_ADMIN role."
  default     = "Baseline admins"
}

variable "break_glass_group_name" {
  type        = string
  description = "Name of the emergency access group. The module assigns it no role."
  default     = "Baseline break-glass"
}

variable "global_session_lifetime_minutes" {
  type        = number
  description = "Maximum global session lifetime in minutes."
  default     = 120
}

variable "global_session_idle_minutes" {
  type        = number
  description = "Global session idle timeout in minutes. Must not exceed the session lifetime."
  default     = 30
}

variable "password_min_length" {
  type        = number
  description = "Minimum password length."
  default     = 14
}

variable "password_history_count" {
  type        = number
  description = "Number of previous passwords that cannot be reused."
  default     = 24
}

variable "password_max_lockout_attempts" {
  type        = number
  description = "Failed sign-in attempts before the account is locked."
  default     = 5
}

variable "blocked_ip_cidrs" {
  type        = list(string)
  description = "CIDR ranges to block. An empty list omits the blocklist zone."
  default     = []
}

variable "threat_insight_action" {
  type        = string
  description = "ThreatInsight mode: log records suspicious requests; block records and blocks them."
  default     = "log"
}

variable "password_policy_priority" {
  type        = number
  description = "Evaluation priority of the password policy. Null keeps the API default (last)."
  default     = null
}

variable "mfa_policy_priority" {
  type        = number
  description = "Evaluation priority of the authenticator enrollment policy. Null keeps the API default (last)."
  default     = null
}

variable "signon_policy_priority" {
  type        = number
  description = "Evaluation priority of the global session policy. Null keeps the API default (last)."
  default     = null
}
