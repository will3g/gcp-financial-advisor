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
# See the License for the specific language governing permissions and
# limitations under the License.

"""market_analyst_agent: pesquisa publica via Google Search.

Explica conceitos e produtos do mercado financeiro brasileiro
(CDB, LCI, LCA, Tesouro Direto, FIIs, debentures, ETFs, etc.) usando
fontes oficiais (CVM, B3, BCB, Tesouro Nacional, ANBIMA).

NAO consulta cotacoes ou indicadores especificos de tickers --
isso e responsabilidade do b3_data_agent (MCP bolsai).
"""

from google.adk import Agent
from google.adk.tools import google_search

from . import prompt

MODEL = "gemini-2.5-flash"

market_analyst_agent = Agent(
    model=MODEL,
    name="market_analyst_agent",
    instruction=prompt.MARKET_ANALYST_PROMPT,
    output_key="market_research_output",
    tools=[google_search],
)
