# Variable validation for blocked_ip_cidrs. Uses a mock provider, so it needs
# Terraform 1.7 or later and no Okta org.

mock_provider "okta" {}

variables {
  admin_group_name       = "Okta Admins"
  break_glass_group_name = "Okta Break Glass"
}

run "rejects_ipv4_zero_prefix" {
  command = plan
  variables {
    blocked_ip_cidrs = ["0.0.0.0/0"]
  }
  expect_failures = [var.blocked_ip_cidrs]
}

run "rejects_ipv6_zero_prefix" {
  command = plan
  variables {
    blocked_ip_cidrs = ["192.0.2.0/24", "::/0"]
  }
  expect_failures = [var.blocked_ip_cidrs]
}

run "rejects_zero_padded_prefix" {
  command = plan
  variables {
    blocked_ip_cidrs = ["0.0.0.0/00"]
  }
  expect_failures = [var.blocked_ip_cidrs]
}

run "rejects_malformed_entry" {
  command = plan
  variables {
    blocked_ip_cidrs = ["not-a-cidr"]
  }
  expect_failures = [var.blocked_ip_cidrs]
}

run "accepts_documentation_range" {
  command = plan
  variables {
    blocked_ip_cidrs = ["203.0.113.0/24", "2001:db8::/32"]
  }
}
