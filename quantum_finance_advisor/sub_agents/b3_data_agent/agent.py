# Copyright 2025 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0

"""b3_data_agent: dados oficiais da B3 via MCP bolsai.

Conecta ao servidor MCP `bolsai-mcp` (PyPI) executado localmente via
`uvx bolsai-mcp`. Expoe 10 ferramentas (get_stock_quote, get_fundamentals,
get_fund_history, get_dividends, get_financial_statements, screen_stocks,
compare_stocks, get_fii_data, get_macro_data, list_tickers).

Chave de acesso obrigatoria: variavel de ambiente BOLSAI_API_KEY.
"""

from __future__ import annotations

import os

from google.adk.agents import LlmAgent
from google.adk.tools.mcp_tool.mcp_session_manager import StdioConnectionParams
from google.adk.tools.mcp_tool.mcp_toolset import McpToolset
from mcp import StdioServerParameters

from . import prompt

MODEL = "gemini-2.5-flash"


def _build_bolsai_toolset() -> McpToolset:
    """Constroi o McpToolset apontando para o bolsai-mcp via stdio.

    Le a chave da Bolsai no momento da construcao (importacao do modulo)
    para que erros de configuracao falhem cedo, com mensagem clara.
    """
    api_key = os.environ.get("BOLSAI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "BOLSAI_API_KEY ausente. Defina no .env local ou injete via "
            "Secret Manager no deploy. Crie a chave gratuita em "
            "https://usebolsai.com/dashboard."
        )
    return McpToolset(
        connection_params=StdioConnectionParams(
            server_params=StdioServerParameters(
                command="uvx",
                args=["bolsai-mcp"],
                env={"BOLSAI_API_KEY": api_key},
            ),
            timeout=30.0,
        )
    )


b3_data_agent = LlmAgent(
    model=MODEL,
    name="b3_data_agent",
    description=(
        "Especialista em dados oficiais da B3. Consulta cotacoes, "
        "fundamentos, dividendos, FIIs e indicadores macro via servidor "
        "MCP bolsai-mcp. Unica fonte de verdade para numeros de tickers."
    ),
    instruction=prompt.B3_DATA_AGENT_PROMPT,
    output_key="b3_data_output",
    tools=[_build_bolsai_toolset()],
)
