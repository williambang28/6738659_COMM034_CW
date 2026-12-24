variable "project_id" {
  type = string
}

variable "region" {
  type = string
}

variable "bucket_name" {
  type = string
}

variable "queue_name" {
  type = string
}

variable "web_service_account" {
  type = string
}

variable "worker_service_account" {
  type = string
}

variable "invoker_service_account" {
  type = string
}

variable "frontend_image" {
  type = string
}

variable "worker_image" {
  type = string
}

variable "pipeline_image" {
  type = string
}

variable "scheduler_service_account" {
  type = string
}

variable "allow_destroy" {
  description = "Allow destructive deletion of compute resources"
  type        = bool
  default     = false
}