variable "project_id" {
  description = "GCP project ID onde o agente sera implantado."
  type        = string
  default     = "bolsai-495803"
}

variable "region" {
  description = "Regiao do Vertex AI Agent Engine e dos demais recursos."
  type        = string
  default     = "us-central1"
}

variable "bolsai_api_key" {
  description = "Chave da API Bolsai (https://usebolsai.com/dashboard). Sera armazenada no Secret Manager."
  type        = string
  sensitive   = true
}

variable "service_account_id" {
  description = "Account ID (parte antes do @) da service account usada pelo Agent Engine."
  type        = string
  default     = "quantum-finance-advisor-sa"
}

variable "staging_bucket_name" {
  description = "Bucket GCS para staging do Vertex AI Agent Engine."
  type        = string
  default     = "bolsai-495803-agent-engine"
}
