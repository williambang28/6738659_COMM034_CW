variable "project_id" {
  description = "Google Cloud project ID"
  type        = string
}

variable "region" {
  description = "Google Cloud deployment region"
  type        = string
  default     = "europe-west1"
}

variable "bucket_name" {
  description = "Cloud Storage bucket for uploaded files"
  type        = string
  default     = "text-analysis-files-comm034-6738659"
}

variable "firestore_database_name" {
  description = "Firestore database name"
  type        = string
  default     = "text-analytics-database"
}

variable "task_queue_name" {
  description = "Cloud Tasks queue name"
  type        = string
  default     = "text-analysis-queue"
}

variable "dataset_id" {
  description = "BigQuery analytics dataset"
  type        = string
  default     = "text_analytics"
}


variable "web_service_account" {
  type    = string
  default = "text-analysis-web@t-monument-511716-g5.iam.gserviceaccount.com"
}

variable "worker_service_account" {
  type    = string
  default = "text-analysis-worker@t-monument-511716-g5.iam.gserviceaccount.com"
}

variable "invoker_service_account" {
  type    = string
  default = "text-analysis-invoker@t-monument-511716-g5.iam.gserviceaccount.com"
}

variable "frontend_image" {
  type    = string
  default = "europe-west1-docker.pkg.dev/t-monument-511716-g5/cloud-run-source-deploy/williambang28-6738659_comm034_cw/text-analytics:a343c93e76a1efea97d826a3813e40794b17dcc6"
}

variable "worker_image" {
  type    = string
  default = "europe-west1-docker.pkg.dev/t-monument-511716-g5/cloud-run-source-deploy/text-analysis-worker:latest"
}

variable "pipeline_image" {
  type    = string
  default = "europe-west1-docker.pkg.dev/t-monument-511716-g5/cloud-run-source-deploy/text-analysis-pipeline@sha256:732806c4827b5bf87bd8e2af8532cad2aa9debc9e87f8995755870c8051bc514"
}

variable "scheduler_service_account" {
  type    = string
  default = "text-analysis-scheduler@t-monument-511716-g5.iam.gserviceaccount.com"
}

variable "allow_destroy" {
  description = "Allow destructive deletion of coursework resources"
  type        = bool
  default     = false
}