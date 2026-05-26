# Quantum Finance Advisor

Sistema de IA agêntica que atua como **Consultor Financeiro** para
clientes da empresa fictícia **Quantum Finance**, com diferencial de
consumir **dados oficiais da B3 em tempo real** (anti-alucinação).

Entrega FIAP MBA — IA Multi-Agentes (peso **8,0** na nota).

> Adaptado do sample oficial
> [Google ADK Financial Advisor](https://github.com/google/adk-samples/tree/main/python/agents/financial-advisor),
> reduzido aos 3 agentes do enunciado, traduzido para PT-BR e
> integrado ao MCP server **bolsai-mcp** para dados da B3.

---

## Grupo

| Nome | RM |
|------|----|
| Rodrigo | 363289 |
| William | 364253 |
| Isabelle | 363495 |

---

## Arquitetura

```
                      ┌──────────────────────────┐
   Cliente  ─────────►│   Lead Advisor           │   (root, gemini-2.5-flash)
   (perfil:           │   quantum_finance_       │
    idade, risco,     │       advisor            │
    horizonte)        └────────────┬─────────────┘
                                   │ AgentTool
                  ┌────────────────┼─────────────────┐
                  ▼                                  ▼
       ┌────────────────────┐               ┌────────────────────┐
       │  Market Analyst    │               │   B3 Data Agent    │
       │  google_search     │               │   MCPToolset       │
       │  (CDB, Tesouro,    │               │   uvx bolsai-mcp   │
       │   FIIs, conceitos) │               │  (10 tools B3)     │
       └────────────────────┘               └────────────────────┘
                                                  │ stdio
                                                  ▼
                                            ┌──────────────┐
                                            │  bolsai-mcp  │
                                            │   (PyPI)     │
                                            └──────┬───────┘
                                                   │ HTTPS
                                                   ▼
                                          ┌────────────────────┐
                                          │  api.usebolsai.com │
                                          │  (CVM/B3/BCB)      │
                                          └────────────────────┘
```

### Os 3 agentes (atendendo o enunciado)

| # | Agente | Papel | Modelo | Ferramentas |
|---|--------|-------|--------|-------------|
| 1 | **Market Analyst** (Pesquisador) | Explica conceitos: CDB, LCI, LCA, Tesouro, FIIs, FGC, IR, etc. | gemini-2.5-flash | `google_search` |
| 2 | **B3 Data Agent** | Consulta cotações, fundamentos, FIIs e indicadores macro reais da B3 | gemini-2.5-flash | `MCPToolset` → `uvx bolsai-mcp` |
| 3 | **Lead Advisor** (Estrategista) | Orquestra os subagentes, coleta perfil do cliente, consolida recomendação | gemini-2.5-flash | `AgentTool(market_analyst)`, `AgentTool(b3_data_agent)` |

Padrão de orquestração: **AgentTool** (igual ao sample original).
O Lead Advisor decide via prompt qual sub-agente chamar a cada turno.

---

## Fluxo de tools (decisão do Lead Advisor)

| Pergunta do cliente | Sub-agente acionado | Tool MCP/ADK |
|---|---|---|
| "O que é Tesouro Selic?" / "Como funciona FGC?" | `market_analyst` | `google_search` |
| "Quais os tipos de FII?" | `market_analyst` | `google_search` |
| "Qual o P/L da PETR4?" | `b3_data` | `get_fundamentals` |
| "Cotação do ITUB4 hoje?" | `b3_data` | `get_stock_quote` |
| "Compare BBAS3, ITUB4, BBDC4." | `b3_data` | `compare_stocks` |
| "FIIs de logística com DY > 9%." | `b3_data` | `screen_stocks` / `get_fii_data` |
| "Selic / CDI / IPCA atuais?" | `b3_data` | `get_macro_data` |
| "Recomende uma carteira pro meu perfil." | **ambos** | `b3_data` (tickers) + `market_analyst` (conceitos), Lead Advisor consolida |

### Anti-alucinação (regra crítica do enunciado)

O prompt do Lead Advisor (`quantum_finance_advisor/prompt.py`) força a
chamada ao **B3 Data Agent ANTES** de qualquer afirmação numérica sobre
tickers específicos. Sem o MCP, o agente declara explicitamente a falha
em vez de adivinhar.

---

## Prompts

| Arquivo | Conteúdo |
|---|---|
| [`quantum_finance_advisor/prompt.py`](quantum_finance_advisor/prompt.py) | Lead Advisor: workflow, regra anti-alucinação, disclaimer CVM, roteamento entre subagentes |
| [`quantum_finance_advisor/sub_agents/market_analyst/prompt.py`](quantum_finance_advisor/sub_agents/market_analyst/prompt.py) | Market Analyst: escopo de produtos BR, fontes oficiais (CVM, B3, BCB, Tesouro, ANBIMA), formato de saída |
| [`quantum_finance_advisor/sub_agents/b3_data_agent/prompt.py`](quantum_finance_advisor/sub_agents/b3_data_agent/prompt.py) | B3 Data Agent: regra de ouro anti-alucinação, mapa pergunta→ferramenta MCP, comportamento em rate-limit (429) |

---

## Setup

Ver a documentação [getting-starter.md](docs/getting-starter.md) para o setup completo.

---

## Estrutura do repositório

```
quantum-finance-advisor/
├── quantum_finance_advisor/
│   ├── __init__.py             # carrega .env + auth Vertex
│   ├── agent.py                # root_agent = lead_advisor
│   ├── prompt.py               # prompt do Lead Advisor
│   └── sub_agents/
│       ├── market_analyst/     # Agente Pesquisador (google_search)
│       └── b3_data_agent/      # Agente de Dados B3 (MCP bolsai)
├── deployment/
│   ├── deploy.py               # cria/lista/deleta Agent Engine
│   ├── test_deployment.py      # REPL contra agente remoto
│   └── terraform/              # APIs, IAM, Secret Manager, GCS
├── eval/
│   ├── test_eval.py            # AgentEvaluator (ADK)
│   └── data/quantum-finance-advisor.test.json
├── tests/
│   └── test_agents.py          # smoke tests com InMemoryRunner
├── docs/
│   └── agent-demo.md           # demonstração de uso do agente
│   └── getting-starter.md      # setup completo
├── pyproject.toml
├── .env.example
└── README.md (este arquivo)
```

---

## Pontos de atenção (limitações conhecidas)

- **Quota Bolsai gratuita**: 200 requisições/dia. Para gravação do vídeo,
  cuide para não estourar (cada chamada de tool MCP conta). Plano Pro
  R$29/mês = 10.000 req/dia se necessário.
- **MCP no Agent Engine**: o servidor MCP roda como subprocesso (`uvx
  bolsai-mcp`) dentro do container do Agent Engine. Caso o `uvx` não
  esteja disponível no runtime, o `pyproject.toml` já lista
  `bolsai-mcp` como dep e pode-se trocar para `command="python", args=
  ["-m", "bolsai_mcp"]` no `b3_data_agent/agent.py`.
- **Custo Vertex Flash**: irrisório no escopo da entrega. Sem
  `min_instances` configurado.
- **Terraform state local**: para entrega individual. Backend GCS é
  overkill aqui.
