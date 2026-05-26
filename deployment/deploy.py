# Copyright 2025 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.

"""Deploy do Quantum Finance Advisor no Vertex AI Agent Engine.

Le a BOLSAI_API_KEY do Secret Manager (provisionado pelo Terraform) e
injeta como variavel de ambiente no Agent Engine, alem de configurar a
service account do runtime.

Uso:

    uv sync --group deployment
    uv run deployment/deploy.py --create
    uv run deployment/deploy.py --list
    uv run deployment/deploy.py --delete --resource_id=<RESOURCE_ID>
"""

from __future__ import annotations

import os

import vertexai
from absl import app, flags
from dotenv import load_dotenv
from google.cloud import secretmanager
from vertexai import agent_engines
from vertexai.preview.reasoning_engines import AdkApp

FLAGS = flags.FLAGS
flags.DEFINE_string("project_id", None, "GCP project ID.")
flags.DEFINE_string("location", None, "GCP location (regiao Vertex AI).")
flags.DEFINE_string("bucket", None, "Bucket GCS de staging.")
flags.DEFINE_string("resource_id", None, "Resource ID do Agent Engine.")
flags.DEFINE_string(
    "service_account",
    None,
    "Email da service account que executa o agente (override do env).",
)
flags.DEFINE_string(
    "bolsai_secret",
    None,
    "Nome do secret no Secret Manager (default: bolsai-api-key).",
)

flags.DEFINE_bool("list", False, "Lista os agentes deployados.")
flags.DEFINE_bool("create", False, "Cria um novo deployment.")
flags.DEFINE_bool("delete", False, "Remove um deployment existente.")
flags.mark_bool_flags_as_mutual_exclusive(["create", "delete"])


def _fetch_secret(project_id: str, secret_id: str) -> str:
    """Busca a versao mais recente do secret no Secret Manager."""
    client = secretmanager.SecretManagerServiceClient()
    name = f"projects/{project_id}/secrets/{secret_id}/versions/latest"
    response = client.access_secret_version(request={"name": name})
    return response.payload.data.decode("utf-8")


def create(
    project_id: str,
    bolsai_api_key: str,
    service_account: str | None,
) -> None:
    """Deploya o lead_advisor no Vertex AI Agent Engine."""
    # A importacao do root_agent constroi o MCPToolset que exige
    # BOLSAI_API_KEY. Garantimos no env antes de importar.
    os.environ["BOLSAI_API_KEY"] = bolsai_api_key
    from quantum_finance_advisor.agent import root_agent

    adk_app = AdkApp(agent=root_agent, enable_tracing=True)

    create_kwargs: dict[str, object] = {
        "display_name": root_agent.name,
        "requirements": [
            "google-adk (>=1.0.0)",
            "google-cloud-aiplatform[adk,agent-engines] (>=1.93.0)",
            "google-genai (>=1.9.0,<2.0.0)",
            "google-cloud-secret-manager (>=2.20.0)",
            "pydantic (>=2.10.6,<3.0.0)",
            "absl-py (>=2.2.1,<3.0.0)",
            "mcp (>=1.0.0)",
            "bolsai-mcp",
        ],
        "extra_packages": ["./quantum_finance_advisor"],
        "env_vars": {
            "BOLSAI_API_KEY": bolsai_api_key,
            "GOOGLE_GENAI_USE_VERTEXAI": "True",
        },
    }
    if service_account:
        create_kwargs["service_account"] = service_account

    remote_agent = agent_engines.create(adk_app, **create_kwargs)
    print(f"Created remote agent: {remote_agent.resource_name}")


def delete(resource_id: str) -> None:
    remote_agent = agent_engines.get(resource_id)
    remote_agent.delete(force=True)
    print(f"Deleted remote agent: {resource_id}")


def list_agents() -> None:
    remote_agents = agent_engines.list()
    template = """
{agent.name} ("{agent.display_name}")
- Create time: {agent.create_time}
- Update time: {agent.update_time}
"""
    print(
        "All remote agents:\n"
        + "\n".join(template.format(agent=a) for a in remote_agents)
    )


def main(argv: list[str]) -> None:
    del argv
    load_dotenv(override=True)

    project_id = FLAGS.project_id or os.getenv("GOOGLE_CLOUD_PROJECT")
    location = FLAGS.location or os.getenv("GOOGLE_CLOUD_LOCATION")
    bucket = FLAGS.bucket or os.getenv("GOOGLE_CLOUD_STORAGE_BUCKET")
    service_account = FLAGS.service_account or os.getenv("AGENT_ENGINE_SA")
    bolsai_secret = (
        FLAGS.bolsai_secret
        or os.getenv("BOLSAI_API_KEY_SECRET")
        or "bolsai-api-key"
    )

    print(f"PROJECT: {project_id}")
    print(f"LOCATION: {location}")
    print(f"BUCKET: {bucket}")
    print(f"SERVICE ACCOUNT: {service_account or '(default Vertex)'}")
    print(f"BOLSAI SECRET ID: {bolsai_secret}")

    missing = [
        name
        for name, value in (
            ("GOOGLE_CLOUD_PROJECT", project_id),
            ("GOOGLE_CLOUD_LOCATION", location),
            ("GOOGLE_CLOUD_STORAGE_BUCKET", bucket),
        )
        if not value
    ]
    if missing:
        print(f"Variaveis obrigatorias ausentes: {', '.join(missing)}")
        return

    vertexai.init(
        project=project_id,
        location=location,
        staging_bucket=f"gs://{bucket}",
    )

    if FLAGS.list:
        list_agents()
    elif FLAGS.create:
        # Tenta ler do Secret Manager (deploy GCP). Em fallback usa o env
        # local (util para dev / smoke test).
        bolsai_api_key = os.getenv("BOLSAI_API_KEY")
        try:
            print(f"Lendo secret '{bolsai_secret}' do Secret Manager...")
            bolsai_api_key = _fetch_secret(project_id, bolsai_secret)
            print("Secret obtido com sucesso.")
        except Exception as exc:  # noqa: BLE001
            if not bolsai_api_key:
                print(
                    "Falha ao ler secret e BOLSAI_API_KEY ausente no env: "
                    f"{exc}"
                )
                return
            print(
                f"Aviso: usando BOLSAI_API_KEY do env (fallback). Motivo: {exc}"
            )

        create(project_id, bolsai_api_key, service_account)
    elif FLAGS.delete:
        if not FLAGS.resource_id:
            print("--resource_id e obrigatorio para --delete")
            return
        delete(FLAGS.resource_id)
    else:
        print("Use --create, --list ou --delete.")


if __name__ == "__main__":
    app.run(main)
