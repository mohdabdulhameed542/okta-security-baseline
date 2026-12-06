# Checks who receives administrative privilege and which group the admin
# policies target. Uses a mock provider, so it needs Terraform 1.7 or later
# and no Okta org. The mock assigns IDs on apply.

mock_provider "okta" {}

variables {
  admin_group_name       = "Okta Admins"
  break_glass_group_name = "Okta Break Glass"
}

run "super_admin_goes_to_admin_group_only" {
  command = apply

  assert {
    condition     = okta_group_role.admins.role_type == "SUPER_ADMIN"
    error_message = "The admin group role must be SUPER_ADMIN."
  }

  assert {
    condition     = okta_group_role.admins.group_id == okta_group.admins.id
    error_message = "SUPER_ADMIN must be assigned to the admin group."
  }

  assert {
    condition     = okta_group_role.admins.group_id != okta_group.break_glass.id
    error_message = "The break-glass group must not receive the SUPER_ADMIN role."
  }
}

run "admin_policies_target_admin_group_only" {
  command = apply

  assert {
    condition     = length(okta_policy_password.admins.groups_included) == 1 && contains(okta_policy_password.admins.groups_included, okta_group.admins.id)
    error_message = "The password policy must include only the admin group."
  }

  assert {
    condition     = length(okta_policy_mfa.admins.groups_included) == 1 && contains(okta_policy_mfa.admins.groups_included, okta_group.admins.id)
    error_message = "The enrollment policy must include only the admin group."
  }

  assert {
    condition     = length(okta_policy_signon.admins.groups_included) == 1 && contains(okta_policy_signon.admins.groups_included, okta_group.admins.id)
    error_message = "The global session policy must include only the admin group."
  }
}
