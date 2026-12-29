resource "google_bigquery_dataset" "analytics" {
  project    = var.project_id
  dataset_id = var.dataset_id
  location   = var.region

  delete_contents_on_destroy = var.allow_destroy
}

resource "google_bigquery_table" "file_analyses" {
  project    = var.project_id
  dataset_id = google_bigquery_dataset.analytics.dataset_id
  table_id   = "file_analyses"

  deletion_protection = !var.allow_destroy

  schema = jsonencode([
    { name = "batch_id", type = "STRING", mode = "NULLABLE" },
    { name = "file_id", type = "STRING", mode = "NULLABLE" },
    { name = "filename", type = "STRING", mode = "NULLABLE" },
    { name = "content_hash", type = "STRING", mode = "NULLABLE" },
    { name = "cache_status", type = "STRING", mode = "NULLABLE" },
    { name = "upload_timestamp", type = "TIMESTAMP", mode = "NULLABLE" },
    { name = "mean", type = "FLOAT", mode = "NULLABLE" },
    { name = "mode", type = "INTEGER", mode = "NULLABLE" },
    { name = "sentence_length_range", type = "INTEGER", mode = "NULLABLE" },
    { name = "stdev", type = "FLOAT", mode = "NULLABLE" },
    { name = "top_30_sentence_starts", type = "STRING", mode = "REPEATED" },
    { name = "top_50_words", type = "STRING", mode = "REPEATED" }
  ])
}

resource "google_bigquery_table" "file_analyses_v2" {
  project    = var.project_id
  dataset_id = google_bigquery_dataset.analytics.dataset_id
  table_id   = "file_analyses_v2"

  deletion_protection = !var.allow_destroy

  schema = jsonencode([
    { name = "batch_id", type = "STRING", mode = "NULLABLE" },
    { name = "file_id", type = "STRING", mode = "NULLABLE" },
    { name = "filename", type = "STRING", mode = "NULLABLE" },
    { name = "content_hash", type = "STRING", mode = "NULLABLE" },
    { name = "cache_status", type = "STRING", mode = "NULLABLE" },
    { name = "upload_timestamp", type = "TIMESTAMP", mode = "NULLABLE" },
    { name = "mean", type = "FLOAT", mode = "NULLABLE" },
    { name = "mode", type = "INTEGER", mode = "NULLABLE" },
    { name = "sentence_length_range", type = "INTEGER", mode = "NULLABLE" },
    { name = "stdev", type = "FLOAT", mode = "NULLABLE" },
    {
      name = "top_30_sentence_starts",
      type = "RECORD",
      mode = "REPEATED",
      fields = [
        { name = "word", type = "STRING", mode = "NULLABLE" },
        { name = "count", type = "INTEGER", mode = "NULLABLE" }
      ]
    },
    {
      name = "top_50_words",
      type = "RECORD",
      mode = "REPEATED",
      fields = [
        { name = "word", type = "STRING", mode = "NULLABLE" },
        { name = "count", type = "INTEGER", mode = "NULLABLE" }
      ]
    }
  ])
}

resource "google_bigquery_table" "pipeline_runs" {
  project    = var.project_id
  dataset_id = google_bigquery_dataset.analytics.dataset_id
  table_id   = "pipeline_runs"

  deletion_protection = !var.allow_destroy

  schema = jsonencode([
    { name = "run_timestamp", type = "TIMESTAMP", mode = "NULLABLE" },
    { name = "records_transferred", type = "INTEGER", mode = "NULLABLE" },
    { name = "status", type = "STRING", mode = "NULLABLE" }
  ])
}

resource "google_bigquery_table" "file_token_frequencies" {
  project    = var.project_id
  dataset_id = google_bigquery_dataset.analytics.dataset_id
  table_id   = "file_token_frequencies"

  deletion_protection = !var.allow_destroy

  schema = jsonencode([
    { name = "batch_id", type = "STRING", mode = "REQUIRED" },
    { name = "file_id", type = "STRING", mode = "REQUIRED" },
    { name = "filename", type = "STRING", mode = "NULLABLE" },
    { name = "frequency_type", type = "STRING", mode = "REQUIRED" },
    { name = "token", type = "STRING", mode = "REQUIRED" },
    { name = "count", type = "INTEGER", mode = "REQUIRED" }
  ])
}