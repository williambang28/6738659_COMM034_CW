output "enabled_services" {
  description = "Google Cloud APIs managed by this module"
  value = [
    for service in google_project_service.required_apis :
    service.service
  ]
}
