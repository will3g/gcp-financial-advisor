resource "google_service_account" "agent_engine_sa" {
  account_id   = var.service_account_id
  display_name = "Quantum Finance Advisor (Agent Engine runtime)"
  description  = "Service account usada pelo Vertex AI Agent Engine que executa o lead_advisor."

  depends_on = [google_project_service.required]
}

# Permissoes minimas para o runtime do Agent Engine.
locals {
  agent_sa_roles = [
    "roles/aiplatform.user",
    "roles/storage.objectAdmin",
    "roles/logging.logWriter",
  ]
}

resource "google_project_iam_member" "agent_sa_roles" {
  for_each = toset(local.agent_sa_roles)

  project = var.project_id
  role    = each.key
  member  = "serviceAccount:${google_service_account.agent_engine_sa.email}"
}

# Acesso ao secret bolsai-api-key.
resource "google_secret_manager_secret_iam_member" "agent_sa_bolsai_secret_access" {
  secret_id = google_secret_manager_secret.bolsai_api_key.id
  role      = "roles/secretmanager.secretAccessor"
  member    = "serviceAccount:${google_service_account.agent_engine_sa.email}"
}
