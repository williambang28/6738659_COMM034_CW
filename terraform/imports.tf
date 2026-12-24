import {
  to = module.iam.google_service_account.accounts["web"]
  id = "projects/t-monument-511716-g5/serviceAccounts/text-analysis-web@t-monument-511716-g5.iam.gserviceaccount.com"
}

import {
  to = module.iam.google_service_account.accounts["worker"]
  id = "projects/t-monument-511716-g5/serviceAccounts/text-analysis-worker@t-monument-511716-g5.iam.gserviceaccount.com"
}

import {
  to = module.iam.google_service_account.accounts["invoker"]
  id = "projects/t-monument-511716-g5/serviceAccounts/text-analysis-invoker@t-monument-511716-g5.iam.gserviceaccount.com"
}

import {
  to = module.iam.google_service_account.accounts["scheduler"]
  id = "projects/t-monument-511716-g5/serviceAccounts/text-analysis-scheduler@t-monument-511716-g5.iam.gserviceaccount.com"
}

# Cloud Run services and job
import {
  to = module.compute.google_cloud_run_v2_service.frontend
  id = "projects/t-monument-511716-g5/locations/europe-west1/services/text-analytics"
}

import {
  to = module.compute.google_cloud_run_v2_service.worker
  id = "projects/t-monument-511716-g5/locations/europe-west1/services/text-analysis-worker"
}

import {
  to = module.compute.google_cloud_run_v2_job.pipeline
  id = "projects/t-monument-511716-g5/locations/europe-west1/jobs/text-analysis-pipeline"
}

# Cloud Scheduler
import {
  to = module.compute.google_cloud_scheduler_job.pipeline
  id = "projects/t-monument-511716-g5/locations/europe-west1/jobs/text-analysis-daily"
}

# BigQuery dataset and tables
import {
  to = module.data.google_bigquery_dataset.analytics
  id = "projects/t-monument-511716-g5/datasets/text_analytics"
}

import {
  to = module.data.google_bigquery_table.file_analyses
  id = "projects/t-monument-511716-g5/datasets/text_analytics/tables/file_analyses"
}

import {
  to = module.data.google_bigquery_table.pipeline_runs
  id = "projects/t-monument-511716-g5/datasets/text_analytics/tables/pipeline_runs"
}

# Cloud Tasks queue
import {
  to = module.storage.google_cloud_tasks_queue.processing
  id = "projects/t-monument-511716-g5/locations/europe-west1/queues/text-analysis-queue"
}

# Firestore database
import {
  to = module.storage.google_firestore_database.main
  id = "projects/t-monument-511716-g5/databases/text-analytics-database"
}

# Cloud Storage bucket
import {
  to = module.storage.google_storage_bucket.uploads
  id = "t-monument-511716-g5/text-analysis-files-comm034-6738659"
}

# Existing Google Cloud APIs
import {
  to = module.project.google_project_service.required_apis["artifactregistry.googleapis.com"]
  id = "t-monument-511716-g5/artifactregistry.googleapis.com"
}

import {
  to = module.project.google_project_service.required_apis["bigquery.googleapis.com"]
  id = "t-monument-511716-g5/bigquery.googleapis.com"
}

import {
  to = module.project.google_project_service.required_apis["cloudbuild.googleapis.com"]
  id = "t-monument-511716-g5/cloudbuild.googleapis.com"
}

import {
  to = module.project.google_project_service.required_apis["cloudscheduler.googleapis.com"]
  id = "t-monument-511716-g5/cloudscheduler.googleapis.com"
}

import {
  to = module.project.google_project_service.required_apis["cloudtasks.googleapis.com"]
  id = "t-monument-511716-g5/cloudtasks.googleapis.com"
}

import {
  to = module.project.google_project_service.required_apis["datastore.googleapis.com"]
  id = "t-monument-511716-g5/datastore.googleapis.com"
}

import {
  to = module.project.google_project_service.required_apis["firestore.googleapis.com"]
  id = "t-monument-511716-g5/firestore.googleapis.com"
}

import {
  to = module.project.google_project_service.required_apis["iam.googleapis.com"]
  id = "t-monument-511716-g5/iam.googleapis.com"
}

import {
  to = module.project.google_project_service.required_apis["run.googleapis.com"]
  id = "t-monument-511716-g5/run.googleapis.com"
}

import {
  to = module.project.google_project_service.required_apis["serviceusage.googleapis.com"]
  id = "t-monument-511716-g5/serviceusage.googleapis.com"
}

import {
  to = module.project.google_project_service.required_apis["storage.googleapis.com"]
  id = "t-monument-511716-g5/storage.googleapis.com"
}

# Web service account
import {
  to = module.iam.google_project_iam_member.application_roles["web-roles/bigquery-dataViewer"]
  id = "t-monument-511716-g5 roles/bigquery.dataViewer serviceAccount:text-analysis-web@t-monument-511716-g5.iam.gserviceaccount.com"
}

import {
  to = module.iam.google_project_iam_member.application_roles["web-roles/bigquery-jobUser"]
  id = "t-monument-511716-g5 roles/bigquery.jobUser serviceAccount:text-analysis-web@t-monument-511716-g5.iam.gserviceaccount.com"
}

import {
  to = module.iam.google_project_iam_member.application_roles["web-roles/cloudtasks-enqueuer"]
  id = "t-monument-511716-g5 roles/cloudtasks.enqueuer serviceAccount:text-analysis-web@t-monument-511716-g5.iam.gserviceaccount.com"
}

import {
  to = module.iam.google_project_iam_member.application_roles["web-roles/datastore-user"]
  id = "t-monument-511716-g5 roles/datastore.user serviceAccount:text-analysis-web@t-monument-511716-g5.iam.gserviceaccount.com"
}

import {
  to = module.iam.google_project_iam_member.application_roles["web-roles/storage-objectAdmin"]
  id = "t-monument-511716-g5 roles/storage.objectAdmin serviceAccount:text-analysis-web@t-monument-511716-g5.iam.gserviceaccount.com"
}

# Worker service account
import {
  to = module.iam.google_project_iam_member.application_roles["worker-roles/bigquery-dataEditor"]
  id = "t-monument-511716-g5 roles/bigquery.dataEditor serviceAccount:text-analysis-worker@t-monument-511716-g5.iam.gserviceaccount.com"
}

import {
  to = module.iam.google_project_iam_member.application_roles["worker-roles/datastore-user"]
  id = "t-monument-511716-g5 roles/datastore.user serviceAccount:text-analysis-worker@t-monument-511716-g5.iam.gserviceaccount.com"
}

import {
  to = module.iam.google_project_iam_member.application_roles["worker-roles/storage-objectViewer"]
  id = "t-monument-511716-g5 roles/storage.objectViewer serviceAccount:text-analysis-worker@t-monument-511716-g5.iam.gserviceaccount.com"
}

import {
  to = module.iam.google_cloud_run_v2_service_iam_member.worker_invoker
  id = "projects/t-monument-511716-g5/locations/europe-west1/services/text-analysis-worker roles/run.invoker serviceAccount:text-analysis-invoker@t-monument-511716-g5.iam.gserviceaccount.com"
}

import {
  to = module.iam.google_cloud_run_v2_job_iam_member.pipeline_invoker
  id = "projects/t-monument-511716-g5/locations/europe-west1/jobs/text-analysis-pipeline roles/run.invoker serviceAccount:text-analysis-scheduler@t-monument-511716-g5.iam.gserviceaccount.com"
}

import {
  to = module.iam.google_service_account_iam_member.invoker_user
  id = "projects/t-monument-511716-g5/serviceAccounts/text-analysis-invoker@t-monument-511716-g5.iam.gserviceaccount.com roles/iam.serviceAccountUser serviceAccount:text-analysis-web@t-monument-511716-g5.iam.gserviceaccount.com"
}

import {
  to = module.iam.google_service_account_iam_member.invoker_token_creator
  id = "projects/t-monument-511716-g5/serviceAccounts/text-analysis-invoker@t-monument-511716-g5.iam.gserviceaccount.com roles/iam.serviceAccountTokenCreator serviceAccount:service-781541784598@gcp-sa-cloudtasks.iam.gserviceaccount.com"
}

