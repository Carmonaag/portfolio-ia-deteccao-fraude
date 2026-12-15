from fastapi import FastAPI
from pydantic import BaseModel, Field, field_validator

from src.fraud import Transaction, decision, decision_batch

app = FastAPI(title="IA Detecção de Fraude", version="1.1.0")


class TxIn(BaseModel):
    amount: float = Field(..., ge=0, description="Valor da transação (>= 0)")
    hour: int = Field(..., ge=0, le=23, description="Hora da transação (0..23)")
    country: str = Field(default="BR", min_length=2, max_length=2)
    home_country: str = Field(default="BR", min_length=2, max_length=2)
    attempts_1h: int = Field(default=0, ge=0)
    merchant_risk: float = Field(default=0.0, ge=0.0, le=1.0)
    device_new: bool = False

    @field_validator("country", "home_country")
    @classmethod
    def normalize_country(cls, value: str) -> str:
        cleaned = value.strip().upper()
        if len(cleaned) != 2 or not cleaned.isalpha():
            raise ValueError("Código de país deve conter exatamente 2 letras (ex.: BR, US).")
        return cleaned


class BatchTxIn(BaseModel):
    transactions: list[TxIn] = Field(..., min_length=1, max_length=100)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/score")
def score_tx(tx: TxIn):
    return decision(Transaction(**tx.model_dump()))


@app.post("/score/batch")
def score_tx_batch(payload: BatchTxIn):
    tx_list = [Transaction(**item.model_dump()) for item in payload.transactions]
    return decision_batch(tx_list)
