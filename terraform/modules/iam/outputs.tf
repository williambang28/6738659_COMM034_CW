output "service_account_emails" {
  description = "Application service account email addresses"

  value = {
    for key, account in google_service_account.accounts :
    key => account.email
  }
}
