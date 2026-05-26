# Terraform — Quantum Finance Advisor (GCP)

Provisiona o mínimo necessário para o Vertex AI Agent Engine rodar o
`lead_advisor` no projeto **bolsai-495803**:

- APIs habilitadas (Vertex AI, Secret Manager, IAM, GCS, Logging)
- Service Account `quantum-finance-advisor-sa` com least privilege
- Bucket GCS para staging do Agent Engine
- Secret Manager com a `BOLSAI_API_KEY`

## Pré-requisitos

```bash
# 1. Logar e setar o projeto
gcloud auth login
gcloud auth application-default login
gcloud config set project bolsai-495803

# 2. Terraform >= 1.6
brew install terraform   # macOS
```

## Aplicar

```bash
cd deployment/terraform
cp terraform.tfvars.example terraform.tfvars
# editar terraform.tfvars e colocar a BOLSAI_API_KEY real
terraform init
terraform plan
terraform apply
```

Saída esperada:

```
service_account_email = "quantum-finance-advisor-sa@bolsai-495803.iam.gserviceaccount.com"
staging_bucket        = "bolsai-495803-agent-engine"
bolsai_secret_name    = "projects/<num>/secrets/bolsai-api-key"
bolsai_secret_id      = "bolsai-api-key"
```

## Destruir

```bash
terraform destroy
```

## State

State local em `terraform.tfstate` (gitignored). Para entrega individual,
backend GCS é overkill. Não execute `terraform apply` em paralelo a partir
de máquinas diferentes.
