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

"""Eval do Quantum Finance Advisor."""

from __future__ import annotations

import os
import pathlib

import dotenv
import pytest
from google.adk.evaluation.agent_evaluator import AgentEvaluator

# BOLSAI_API_KEY precisa estar setada antes da importacao do agente.
os.environ.setdefault("BOLSAI_API_KEY", "sk_test_placeholder")

pytest_plugins = ("pytest_asyncio",)


@pytest.fixture(scope="session", autouse=True)
def load_env():
    dotenv.load_dotenv()


@pytest.mark.asyncio
async def test_all():
    """Roda o evalset PT-BR do Lead Advisor."""
    await AgentEvaluator.evaluate(
        "quantum_finance_advisor",
        str(pathlib.Path(__file__).parent / "data"),
        num_runs=3,
    )
