variable "project_id" {
  type = string
}

variable "region" {
  type = string
}

variable "bucket_name" {
  type = string
}

variable "firestore_database_name" {
  type = string
}

variable "task_queue_name" {
  type = string
}

variable "allow_destroy" {
  description = "Allow destructive deletion of storage resources"
  type        = bool
  default     = false
}