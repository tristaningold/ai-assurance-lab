terraform {
  required_version = ">= 1.7, < 2.0"
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "= 8.12.0"
    }
  }
}

provider "google" {
  project = var.project_id
  region  = var.region
}

locals {
  buckets = {
    raw      = var.raw_bucket
    approved = var.approved_bucket
  }
  readers = toset(["inference-reader", "training-reader", "no-grant-reader"])
  grants = {
    raw      = "inference-reader"
    approved = "training-reader"
  }
}

resource "google_storage_bucket" "samples" {
  for_each                    = local.buckets
  project                     = var.project_id
  name                        = each.value
  location                    = var.region
  storage_class               = "STANDARD"
  uniform_bucket_level_access = true
  public_access_prevention    = "enforced"
  force_destroy               = false

  # Dedicated short-lived lab buckets hold only disposable synthetic markers.
  soft_delete_policy {
    retention_duration_seconds = 0
  }

  lifecycle {
    precondition {
      condition     = var.raw_bucket != var.approved_bucket
      error_message = "Choose distinct names for the raw and approved buckets."
    }
  }
}

resource "google_service_account" "reader" {
  for_each     = local.readers
  project      = var.project_id
  account_id   = each.value
  display_name = "AI assurance lab ${each.value}"
}

resource "google_storage_bucket_iam_member" "read" {
  for_each = local.grants
  bucket   = google_storage_bucket.samples[each.key].name
  role     = "roles/storage.objectViewer"
  member   = "serviceAccount:${google_service_account.reader[each.value].email}"
}

resource "google_service_account_iam_member" "impersonation" {
  for_each           = local.readers
  service_account_id = google_service_account.reader[each.key].name
  role               = "roles/iam.serviceAccountTokenCreator"
  member             = var.operator_member
}
