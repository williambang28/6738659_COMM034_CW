output "frontend_url" {
  value = google_cloud_run_v2_service.frontend.uri
}

output "worker_url" {
  value = google_cloud_run_v2_service.worker.uri
}

output "pipeline_job_name" {
  value = google_cloud_run_v2_job.pipeline.name
}
