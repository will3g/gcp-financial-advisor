resource "google_secret_manager_secret" "bolsai_api_key" {
  secret_id = "bolsai-api-key"

  replication {
    auto {}
  }

  depends_on = [google_project_service.required]
}

resource "google_secret_manager_secret_version" "bolsai_api_key_v1" {
  secret      = google_secret_manager_secret.bolsai_api_key.id
  secret_data = var.bolsai_api_key
}
