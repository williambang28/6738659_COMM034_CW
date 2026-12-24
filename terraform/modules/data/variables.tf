variable "project_id" {
  type = string
}

variable "region" {
  type = string
}

variable "dataset_id" {
  type = string
}

variable "allow_destroy" {
  description = "Allow destructive deletion of BigQuery resources"
  type        = bool
  default     = false
}