terraform {
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 7.0"
    }
  }
}

provider "google" {
  project = var.project_id
  region  = var.region
}

module "project" {
  source = "./modules/project"

  project_id = var.project_id
}

module "storage" {
  source = "./modules/storage"

  project_id              = var.project_id
  region                  = var.region
  bucket_name             = var.bucket_name
  firestore_database_name = var.firestore_database_name
  task_queue_name         = var.task_queue_name
  allow_destroy           = var.allow_destroy

  depends_on = [module.project]
}

module "data" {
  source = "./modules/data"

  project_id    = var.project_id
  region        = var.region
  dataset_id    = var.dataset_id
  allow_destroy = var.allow_destroy

  depends_on = [module.project]
}

module "compute" {
  source = "./modules/compute"

  project_id = var.project_id
  region     = var.region

  bucket_name = module.storage.bucket_name
  queue_name  = module.storage.task_queue_name

  web_service_account     = var.web_service_account
  worker_service_account  = var.worker_service_account
  invoker_service_account = var.invoker_service_account

  frontend_image = var.frontend_image
  worker_image   = var.worker_image
  pipeline_image = var.pipeline_image

  depends_on = [
    module.project,
    module.storage
  ]
  allow_destroy = var.allow_destroy

  scheduler_service_account = var.scheduler_service_account
}

module "iam" {
  source = "./modules/iam"

  project_id = var.project_id
  region     = var.region

  depends_on = [module.project]
}