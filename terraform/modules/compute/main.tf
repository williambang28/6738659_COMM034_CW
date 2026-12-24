resource "google_cloud_run_v2_service" "frontend" {
  project              = var.project_id
  name                 = "text-analytics"
  location             = var.region
  ingress              = "INGRESS_TRAFFIC_ALL"
  invoker_iam_disabled = true
  deletion_protection  = false

  scaling {
    max_instance_count = 5
  }

  template {
    service_account                  = var.web_service_account
    timeout                          = "300s"
    max_instance_request_concurrency = 80

    containers {
      image = var.frontend_image

      ports {
        container_port = 8080
      }

      resources {
        limits = {
          cpu    = "1000m"
          memory = "512Mi"
        }

        cpu_idle          = true
        startup_cpu_boost = true
      }

      env {
        name  = "PROJECT_ID"
        value = var.project_id
      }

      env {
        name  = "REGION"
        value = var.region
      }

      env {
        name  = "BUCKET_NAME"
        value = var.bucket_name
      }

      env {
        name  = "QUEUE_NAME"
        value = var.queue_name
      }

      env {
        name  = "WORKER_URL"
        value = google_cloud_run_v2_service.worker.urls[0]
      }

      env {
        name  = "TASK_SERVICE_ACCOUNT"
        value = var.invoker_service_account
      }
    }
  }

  lifecycle {
    ignore_changes = [
      template[0].containers[0].image,
      template[0].containers[0].name,
      template[0].labels
    ]
  }
}

resource "google_cloud_run_v2_service" "worker" {
  project             = var.project_id
  name                = "text-analysis-worker"
  location            = var.region
  ingress             = "INGRESS_TRAFFIC_ALL"
  deletion_protection = !var.allow_destroy

  scaling {
    max_instance_count = 20
  }

  template {
    service_account                  = var.worker_service_account
    timeout                          = "300s"
    max_instance_request_concurrency = 80

    containers {
      image = var.worker_image

      ports {
        container_port = 8080
      }

      resources {
        limits = {
          cpu    = "1000m"
          memory = "512Mi"
        }

        cpu_idle          = true
        startup_cpu_boost = true
      }

      env {
        name  = "BUCKET_NAME"
        value = var.bucket_name
      }
    }
  }

  lifecycle {
    ignore_changes = [
      template[0].containers[0].image
    ]
  }
}

resource "google_cloud_run_v2_job" "pipeline" {
  project             = var.project_id
  name                = "text-analysis-pipeline"
  location            = var.region
  deletion_protection = !var.allow_destroy

  template {
    task_count = 1

    template {
      service_account = var.worker_service_account
      max_retries     = 1
      timeout         = "600s"

      containers {
        image = var.pipeline_image

        resources {
          limits = {
            cpu    = "1000m"
            memory = "512Mi"
          }
        }

        env {
          name  = "PROJECT_ID"
          value = var.project_id
        }
      }
    }
  }
}

resource "google_cloud_scheduler_job" "pipeline" {
  project   = var.project_id
  region    = var.region
  name      = "text-analysis-daily"
  schedule  = "0 2 * * *"
  time_zone = "Europe/London"
  paused    = false

  http_target {
    http_method = "POST"
    uri         = "https://run.googleapis.com/v2/projects/${var.project_id}/locations/${var.region}/jobs/text-analysis-pipeline:run"

    oauth_token {
      service_account_email = var.scheduler_service_account
      scope                 = "https://www.googleapis.com/auth/cloud-platform"
    }
  }

  depends_on = [
    google_cloud_run_v2_job.pipeline
  ]
  retry_config {
    retry_count          = 0
    max_retry_duration   = "0s"
    min_backoff_duration = "5s"
    max_backoff_duration = "3600s"
    max_doublings        = 5
  }
}
