output "service_account_email" {
  description = "Email da SA usada pelo Agent Engine."
  value       = google_service_account.agent_engine_sa.email
}

output "staging_bucket" {
  description = "Bucket GCS de staging para o Agent Engine."
  value       = google_storage_bucket.agent_engine_staging.name
}

output "bolsai_secret_name" {
  description = "Nome qualificado do secret no Secret Manager (use em deploy.py)."
  value       = google_secret_manager_secret.bolsai_api_key.name
}

output "bolsai_secret_id" {
  description = "Apenas o secret_id (sem prefixo de projeto)."
  value       = google_secret_manager_secret.bolsai_api_key.secret_id
}
