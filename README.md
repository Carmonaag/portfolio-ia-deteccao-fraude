# IA — Detecção de Fraude (portfólio)

Projeto de portfólio de **André Garcia Carmona** — Engenheiro de Dados Cloud e Desenvolvedor Backend Python Sênior.

Score de risco explicável (0–100) para transações, com API FastAPI. Cada decisão traz os motivos — essencial em fraude, onde bloquear sem explicar gera custo e reclamação.

## Como rodar
```bash
pip install -r requirements.txt
uvicorn src.api:app --reload   # POST /score
pytest -q
```

## Como decide
Sinais ponderados somam o score: valor, horário, país diferente do habitual, tentativas na última hora, dispositivo novo e risco do comerciante. A ação é `aprovar` (score < 40), `revisar` (40–69) ou `bloquear` (≥ 70) — sempre com os motivos, para a decisão ser auditável.

## Exemplo
`POST /score {"amount":9000,"hour":2,"country":"US","attempts_1h":8}`

```json
{"score": 90, "acao": "bloquear", "motivos": ["valor alto", "madrugada", "país diferente do habitual", "muitas tentativas em 1h"]}
```

Uma transação comum (`{"amount":50,"hour":14,"country":"BR"}`) retorna score 0 e ação `aprovar`. `GET /health` confirma que a API está no ar.

## Evolução planejada
Modelo ML (scikit-learn/XGBoost) treinado em dados sintéticos, features de velocidade, drift e monitoramento — sem usar dados reais de clientes.
