output "dataset_id" {
  value = google_bigquery_dataset.analytics.dataset_id
}

output "file_analyses_table_id" {
  value = google_bigquery_table.file_analyses.table_id
}

output "pipeline_runs_table_id" {
  value = google_bigquery_table.pipeline_runs.table_id
}
