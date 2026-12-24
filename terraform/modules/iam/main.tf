
locals {
  service_accounts = {
    web = {
      account_id   = "text-analysis-web"
      display_name = "Text Analysis Frontend"
    }
    worker = {
      account_id   = "text-analysis-worker"
      display_name = "Text Analysis Worker"
    }
    invoker = {
      account_id   = "text-analysis-invoker"
      display_name = "Text Analysis Task Invoker"
    }
    scheduler = {
      account_id   = "text-analysis-scheduler"
      display_name = "Text Analysis Scheduler"
    }
  }

  project_roles = {
    web = [
      "roles/bigquery.dataViewer",
      "roles/bigquery.jobUser",
      "roles/cloudtasks.enqueuer",
      "roles/datastore.user",
      "roles/storage.objectAdmin"
    ]
    worker = [
      "roles/bigquery.dataEditor",
      "roles/datastore.user",
      "roles/storage.objectViewer"
    ]
  }
}

resource "google_service_account" "accounts" {
  for_each = local.service_accounts

  project      = var.project_id
  account_id   = each.value.account_id
  display_name = each.value.display_name
}

resource "google_project_iam_member" "application_roles" {
  for_each = {
    for pair in flatten([
      for account, roles in local.project_roles : [
        for role in roles : {
          key     = "${account}-${replace(role, ".", "-")}"
          account = account
          role    = role
        }
      ]
    ]) : pair.key => pair
  }

  project = var.project_id
  role    = each.value.role
  member  = "serviceAccount:${google_service_account.accounts[each.value.account].email}"
}

resource "google_cloud_run_v2_service_iam_member" "worker_invoker" {
  project  = var.project_id
  location = var.region
  name     = "text-analysis-worker"
  role     = "roles/run.invoker"
  member   = "serviceAccount:${google_service_account.accounts["invoker"].email}"
}

resource "google_cloud_run_v2_job_iam_member" "pipeline_invoker" {
  project  = var.project_id
  location = var.region
  name     = "text-analysis-pipeline"
  role     = "roles/run.invoker"
  member   = "serviceAccount:${google_service_account.accounts["scheduler"].email}"
}

resource "google_service_account_iam_member" "invoker_user" {
  service_account_id = google_service_account.accounts["invoker"].name
  role               = "roles/iam.serviceAccountUser"
  member             = "serviceAccount:${google_service_account.accounts["web"].email}"
}

resource "google_service_account_iam_member" "invoker_token_creator" {
  service_account_id = google_service_account.accounts["invoker"].name
  role               = "roles/iam.serviceAccountTokenCreator"
  member             = "serviceAccount:service-781541784598@gcp-sa-cloudtasks.iam.gserviceaccount.com"
}
