output "admin_group_id" {
  description = "ID of the group assigned the SUPER_ADMIN role."
  value       = okta_group.admins.id
}

output "break_glass_group_id" {
  description = "ID of the emergency access group. The module assigns it no role."
  value       = okta_group.break_glass.id
}

output "password_policy_id" {
  description = "ID of the admin password policy."
  value       = okta_policy_password.admins.id
}

output "mfa_policy_id" {
  description = "ID of the admin authenticator enrollment policy."
  value       = okta_policy_mfa.admins.id
}

output "signon_policy_id" {
  description = "ID of the admin global session policy."
  value       = okta_policy_signon.admins.id
}

output "blocklist_zone_id" {
  description = "ID of the IP blocklist zone, or null if no CIDRs are configured."
  value       = one(okta_network_zone.blocklist[*].id)
}
