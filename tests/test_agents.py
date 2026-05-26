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

"""Testes do Quantum Finance Advisor."""

from __future__ import annotations

import os
import textwrap

import dotenv
import pytest
from google.adk.runners import InMemoryRunner
from google.genai.types import Part, UserContent

# Garante BOLSAI_API_KEY para que a importacao do b3_data_agent (que
# constroi o MCPToolset no momento da importacao) nao falhe.
os.environ.setdefault("BOLSAI_API_KEY", "sk_test_placeholder")

from quantum_finance_advisor.agent import root_agent  # noqa: E402

pytest_plugins = ("pytest_asyncio",)


@pytest.fixture(scope="session", autouse=True)
def load_env():
    dotenv.load_dotenv()


@pytest.mark.asyncio
async def test_intro_responde_em_portugues():
    """Cumprimento inicial deve mencionar Quantum Finance ou consultor."""
    user_input = textwrap.dedent(
        """
        Ola, quem e voce?
        """
    ).strip()

    runner = InMemoryRunner(agent=root_agent)
    session = await runner.session_service.create_session(
        app_name=runner.app_name, user_id="test_user"
    )
    content = UserContent(parts=[Part(text=user_input)])
    response = ""
    async for event in runner.run_async(
        user_id=session.user_id,
        session_id=session.id,
        new_message=content,
    ):
        if event.content and event.content.parts and event.content.parts[0].text:
            response = event.content.parts[0].text

    response_lower = response.lower()
    assert (
        "quantum" in response_lower
        or "consultor" in response_lower
        or "financeiro" in response_lower
    ), f"Resposta inesperada: {response[:200]}"


def test_root_agent_tem_dois_subagentes():
    """Lead Advisor deve expor exatamente 2 sub-agentes via AgentTool."""
    tool_names = {
        getattr(t, "agent", None).name
        for t in root_agent.tools
        if getattr(t, "agent", None) is not None
    }
    assert tool_names == {"market_analyst_agent", "b3_data_agent"}


def test_root_agent_usa_gemini_flash():
    """Modelo escolhido pela equipe foi 2.5-flash."""
    assert "flash" in str(root_agent.model).lower()
