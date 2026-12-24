output "bucket_name" {
  value = google_storage_bucket.uploads.name
}

output "firestore_database_name" {
  value = google_firestore_database.main.name
}

output "task_queue_name" {
  value = google_cloud_tasks_queue.processing.name
}
