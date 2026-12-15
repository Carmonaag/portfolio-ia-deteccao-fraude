# IA — Detecção de Fraude (`portfolio-ia-deteccao-fraude`)

Projeto de portfólio de **André Garcia Carmona** — Engenheiro de Dados Cloud e Desenvolvedor Backend Python Sênior.

Score de risco explicável (0–100) para transações individuais e em lote, com validação estrita via Pydantic/FastAPI e detalhamento por fator de risco.

## Como rodar
```bash
git clone https://github.com/Carmonaag/portfolio-ia-deteccao-fraude.git
cd portfolio-ia-deteccao-fraude
pip install -r requirements.txt
uvicorn src.api:app --reload
pytest -q
```

## Endpoints
- `GET /health` — verifica disponibilidade da API (`{"status": "ok"}`).
- `POST /score` — avalia uma transação única com validação (`amount >= 0`, `hour` entre `0` e `23`, `country`/`home_country` ISO-2, `attempts_1h >= 0`, `merchant_risk` entre `0.0` e `1.0`).
- `POST /score/batch` — avalia até 100 transações em lote, retornando `total`, `resumo` (`aprovar`, `revisar`, `bloquear`) e `resultados`.

## Como decide
Sinais ponderados somam o score: valor, horário, país diferente do habitual, tentativas na última hora, dispositivo novo e risco do comerciante. A ação é `aprovar` (score < 40), `revisar` (40–69) ou `bloquear` (≥ 70) — sempre com `motivos` e `fatores` para auditoria.

## Exemplo (`POST /score`)
```json
{"amount": 9000, "hour": 2, "country": "US", "attempts_1h": 8}
```

Resposta:
```json
{
  "score": 90,
  "acao": "bloquear",
  "motivos": ["valor alto", "madrugada", "país diferente do habitual", "muitas tentativas em 1h"],
  "fatores": {"valor": 30, "horario": 15, "pais": 25, "tentativas_1h": 20}
}
```

## Evolução planejada
Modelo ML (scikit-learn/XGBoost) treinado em dados sintéticos, features de velocidade, drift e monitoramento — sem usar dados reais de clientes.
