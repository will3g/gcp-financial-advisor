# Provisionamento via terraform

## Passo a passo

```bash
cd ~/quantum-finance-advisor
```

### 1. Preencher Terraform vars

```bash
cd deployment/terraform
cp terraform.tfvars.example terraform.tfvars
# Editar terraform.tfvars: substituir bolsai_api_key pelo valor real
# (já está em quantum-finance-advisor/.env: sk_fc5316...)
cd ../..
```

### 2. Login GCP (uma única vez)

```bash
make gcloud-setup
# Equivale a:
#   gcloud auth login
#   gcloud auth application-default login
#   gcloud config set project bolsai-xpto123
#   gcloud auth application-default set-quota-project bolsai-xpto123
```

### 3. Provisionar infra GCP

```bash
make tf-init
make tf-plan       # revisar antes
make tf-apply      # confirma 'yes' quando pedir
```

Cria: APIs habilitadas, SA `quantum-finance-advisor-sa`, secret
`bolsai-api-key` no Secret Manager, bucket `bolsai-xpto123-agent-engine`.

### 4. Testar local com `adk web`

```bash
make web
# abrir http://localhost:8000 e testar prompts de docs/DEMO.md
```

### 5. Rodar testes que precisam de Vertex

```bash
make test       # agora deve passar todos
make eval       # AgentEvaluator com 3 cenários PT-BR
```

### 6. Deploy no Vertex AI Agent Engine

```bash
make deploy
# Anote o RESOURCE_ID retornado (algo como projects/.../reasoningEngines/12345)
```

### 7. Smoke test do agente remoto

```bash
make deploy-test RESOURCE_ID=<RESOURCE_ID> USER_ID=william
# REPL contra o agente remoto
```

### 8. Limpeza (quando entregar)

```bash
make tf-destroy                       # remove infra GCP
make deploy-delete RESOURCE_ID=<id>   # se ainda houver agente vivo
```
