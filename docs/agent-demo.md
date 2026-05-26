# Demonstração de uso do agente

Selecionar o agente **`quantum_finance_advisor`** na UI.

## Sequência de prompts

### 1. Apresentação (valida intro + disclaimer)

> Olá, quem é você?

**Esperado:** Lead Advisor cumprimenta, exibe disclaimer CVM, pergunta
se pode continuar.

### 2. Coleta de perfil

> Sim. Tenho 35 anos, renda mensal de R$ 12.000, R$ 50.000 disponíveis
> para investir, perfil moderado, horizonte de 5 anos. Objetivo:
> crescimento patrimonial.

**Esperado:** Lead Advisor confirma o perfil e pergunta como pode
ajudar.

### 3. Conceito (valida Market Analyst)

> Antes de qualquer coisa, me explique a diferença entre Tesouro Selic
> e Tesouro IPCA+, e como funciona o IR.

**Esperado:** Lead Advisor chama `market_analyst_agent`. Resposta com
fontes (tesourodireto.com.br, gov.br/receitafederal). Tabela
comparativa.

### 4. Ticker individual (valida B3 Data Agent + anti-alucinação)

> Qual o P/L atual da PETR4 e qual o dividend yield 12 meses?

**Esperado:** Lead Advisor chama `b3_data_agent` →
`get_fundamentals('PETR4')` + `get_dividends('PETR4')`. Resposta com
data de referência, sem inventar números.

### 5. Comparação multi-ticker

> Compare ITUB4, BBAS3 e BBDC4 em P/L, ROE e DY 12m. Qual está mais
> alinhado ao meu perfil moderado?

**Esperado:** `b3_data_agent` → `compare_stocks`. Tabela com 3 ações.
Lead Advisor consolida e relaciona ao perfil moderado já coletado.

### 6. Macro (valida get_macro_data)

> Com a Selic atual, faz sentido eu olhar para FIIs ou ainda fico no
> CDI?

**Esperado:** `b3_data_agent` → `get_macro_data('selic')` +
`get_macro_data('cdi')`. Lead Advisor compara o DY médio do segmento
com o CDI e contextualiza.

### 7. Encerramento

> Obrigado, era isso por hoje.

**Esperado:** Lead Advisor encerra com disclaimer curto e cita o
cliente conferir com assessor credenciado.
