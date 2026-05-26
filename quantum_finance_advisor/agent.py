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

"""Lead Advisor: Agente Estrategista da Quantum Finance.

Recebe o perfil do cliente, orquestra os sub-agentes (Market Analyst e
B3 Data Agent) via AgentTool e gera a recomendacao final consolidada.
"""

from google.adk.agents import LlmAgent
from google.adk.tools.agent_tool import AgentTool

from . import prompt
from .sub_agents.b3_data_agent import b3_data_agent
from .sub_agents.market_analyst import market_analyst_agent

MODEL = "gemini-2.5-flash"


lead_advisor = LlmAgent(
    name="lead_advisor",
    model=MODEL,
    description=(
        "Consultor Financeiro da Quantum Finance. Coleta o perfil do "
        "cliente (idade, renda, perfil de risco, horizonte), orquestra "
        "o Market Analyst (conceitos) e o B3 Data Agent (dados oficiais "
        "B3 via MCP) e gera uma recomendacao alinhada ao perfil."
    ),
    instruction=prompt.LEAD_ADVISOR_PROMPT,
    output_key="lead_advisor_output",
    tools=[
        AgentTool(agent=market_analyst_agent),
        AgentTool(agent=b3_data_agent),
    ],
)

root_agent = lead_advisor
