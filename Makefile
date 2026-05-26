# Quantum Finance Advisor -- Makefile
# Targets para desenvolvimento, testes e deploy GCP do consultor financeiro.

SHELL := /bin/bash
.SHELLFLAGS := -eu -o pipefail -c
.DEFAULT_GOAL := help

PROJECT_ID ?= bolsai-495803
LOCATION   ?= us-central1
TF_DIR     := deployment/terraform

# --------------------------------------------------------------------
# Help
# --------------------------------------------------------------------

.PHONY: help
help: ## Lista os targets disponíveis
	@grep -E '^[a-zA-Z0-9_-]+:.*?## .*$$' $(MAKEFILE_LIST) \
		| awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-22s\033[0m %s\n", $$1, $$2}'

# --------------------------------------------------------------------
# Setup local
# --------------------------------------------------------------------

.PHONY: install
install: ## uv sync + dev deps
	uv sync

.PHONY: install-deploy
install-deploy: ## uv sync com group deployment (absl-py)
	uv sync --group deployment

.PHONY: env
env: ## Copia .env.example para .env (não sobrescreve se já existir)
	@if [ -f .env ]; then \
		echo ".env ja existe -- nao sobrescrevendo."; \
	else \
		cp .env.example .env && echo ".env criado a partir de .env.example. Edite-o com a BOLSAI_API_KEY."; \
	fi

# --------------------------------------------------------------------
# Qualidade de código
# --------------------------------------------------------------------

.PHONY: lint
lint: ## ruff check
	uv run ruff check .

.PHONY: format
format: ## ruff format
	uv run ruff format .

.PHONY: typecheck
typecheck: ## mypy no pacote principal
	uv run mypy quantum_finance_advisor/

.PHONY: test
test: ## pytest do tests/ (smoke tests + LLM-backed)
	uv run pytest tests/ -v

.PHONY: test-static
test-static: ## Apenas testes estáticos (sem LLM)
	uv run pytest tests/test_agents.py::test_root_agent_tem_dois_subagentes \
	               tests/test_agents.py::test_root_agent_usa_gemini_flash -v

.PHONY: eval
eval: ## Roda o eval ADK (PT-BR)
	uv run pytest eval/test_eval.py -v

.PHONY: check
check: lint test-static ## lint + smoke tests estáticos

# --------------------------------------------------------------------
# Execução local
# --------------------------------------------------------------------

.PHONY: web
web: ## adk web (UI nativa em http://localhost:8000)
	uv run adk web

.PHONY: cli
cli: ## adk run no terminal
	uv run adk run quantum_finance_advisor

# --------------------------------------------------------------------
# Terraform (infra GCP)
# --------------------------------------------------------------------

.PHONY: tf-init
tf-init: ## terraform init
	cd $(TF_DIR) && terraform init

.PHONY: tf-validate
tf-validate: ## terraform validate
	cd $(TF_DIR) && terraform validate

.PHONY: tf-fmt
tf-fmt: ## terraform fmt
	cd $(TF_DIR) && terraform fmt

.PHONY: tf-plan
tf-plan: ## terraform plan (requer terraform.tfvars)
	cd $(TF_DIR) && terraform plan

.PHONY: tf-apply
tf-apply: ## terraform apply (provisiona APIs, IAM, Secret, GCS)
	cd $(TF_DIR) && terraform apply

.PHONY: tf-destroy
tf-destroy: ## terraform destroy (remove tudo da infra)
	cd $(TF_DIR) && terraform destroy

.PHONY: tf-output
tf-output: ## Mostra outputs do Terraform (SA email, bucket, secret name)
	cd $(TF_DIR) && terraform output

# --------------------------------------------------------------------
# Vertex AI Agent Engine
# --------------------------------------------------------------------

.PHONY: deploy
deploy: install-deploy ## Cria o agente no Vertex AI Agent Engine
	uv run deployment/deploy.py --create --project_id=$(PROJECT_ID) --location=$(LOCATION)

.PHONY: deploy-list
deploy-list: install-deploy ## Lista agentes deployados
	uv run deployment/deploy.py --list --project_id=$(PROJECT_ID) --location=$(LOCATION)

.PHONY: deploy-delete
deploy-delete: install-deploy ## Remove um agente (RESOURCE_ID=...)
	@if [ -z "$(RESOURCE_ID)" ]; then \
		echo "Uso: make deploy-delete RESOURCE_ID=<id>"; exit 1; \
	fi
	uv run deployment/deploy.py --delete --resource_id=$(RESOURCE_ID) --project_id=$(PROJECT_ID)

.PHONY: deploy-test
deploy-test: install-deploy ## REPL contra agente remoto (RESOURCE_ID=... USER_ID=...)
	@if [ -z "$(RESOURCE_ID)" ]; then \
		echo "Uso: make deploy-test RESOURCE_ID=<id> [USER_ID=william]"; exit 1; \
	fi
	uv run deployment/test_deployment.py \
		--resource_id=$(RESOURCE_ID) \
		--user_id=$${USER_ID:-william}

# --------------------------------------------------------------------
# Atalhos GCP
# --------------------------------------------------------------------

.PHONY: gcloud-setup
gcloud-setup: ## gcloud auth + project ($(PROJECT_ID))
	gcloud auth login
	gcloud auth application-default login
	gcloud config set project $(PROJECT_ID)
	gcloud auth application-default set-quota-project $(PROJECT_ID)

.PHONY: clean
clean: ## Remove caches Python/uv/pytest
	find . -type d -name __pycache__ -prune -exec rm -rf {} +
	rm -rf .pytest_cache .mypy_cache .ruff_cache
