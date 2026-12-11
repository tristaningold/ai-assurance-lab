variable "project_id" {
  type        = string
  description = "Existing dedicated, billing-enabled learning project."
}

variable "region" {
  type        = string
  description = "Approved regional bucket location, e.g. us-west1."
  validation {
    condition     = can(regex("^[a-z]+-[a-z]+[0-9]+$", var.region))
    error_message = "Use a single regional location."
  }
}

variable "raw_bucket" {
  type        = string
  description = "Unused globally unique raw-input bucket name."
}

variable "approved_bucket" {
  type        = string
  description = "Different unused globally unique training-input bucket name."
}

variable "operator_member" {
  type        = string
  description = "One explicitly approved user or service account to impersonate the three lab readers."
  validation {
    condition     = can(regex("^(user|serviceAccount):[^[:space:]@]+@[^[:space:]@]+$", var.operator_member))
    error_message = "Provide an individual user: or serviceAccount: member."
  }
}
