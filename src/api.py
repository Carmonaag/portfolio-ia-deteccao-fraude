from fastapi import FastAPI
from pydantic import BaseModel
from src.fraud import Transaction, decision
app = FastAPI(title="IA Detecção de Fraude")
class TxIn(BaseModel):
    amount: float; hour: int; country: str = "BR"; attempts_1h: int = 0
    merchant_risk: float = 0.0; device_new: bool = False
@app.get("/health")
def health(): return {"status": "ok"}
@app.post("/score")
def score_tx(tx: TxIn): return decision(Transaction(**tx.model_dump()))
