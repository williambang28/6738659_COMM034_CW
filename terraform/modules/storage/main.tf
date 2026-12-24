resource "google_storage_bucket" "uploads" {
  name                        = var.bucket_name
  project                     = var.project_id
  location                    = upper(var.region)
  storage_class               = "STANDARD"
  uniform_bucket_level_access = true
  public_access_prevention    = "enforced"

  # Preserve existing uploaded files during Terraform destruction.
  force_destroy = var.allow_destroy

  lifecycle {
    ignore_changes = [encryption]
  }
}

resource "google_firestore_database" "main" {
  project     = var.project_id
  name        = var.firestore_database_name
  location_id = var.region
  type        = "FIRESTORE_NATIVE"

  deletion_policy = var.allow_destroy ? "DELETE" : "ABANDON"
}

resource "google_cloud_tasks_queue" "processing" {
  project  = var.project_id
  name     = var.task_queue_name
  location = var.region

  rate_limits {
    max_concurrent_dispatches = 1000
    max_dispatches_per_second = 500
  }

  retry_config {
    max_attempts       = 2
    max_backoff        = "10s"
    max_doublings      = 16
    max_retry_duration = "60s"
    min_backoff        = "10s"
  }
}
