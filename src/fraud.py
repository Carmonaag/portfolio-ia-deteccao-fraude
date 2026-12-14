"""Detecção de fraude: regras explicáveis + score de risco (0-100)."""
from dataclasses import dataclass

@dataclass
class Transaction:
    amount: float; hour: int; country: str; home_country: str = "BR"
    attempts_1h: int = 0; merchant_risk: float = 0.0  # 0..1
    device_new: bool = False

def score(tx: Transaction) -> tuple[int, list[str]]:
    s, reasons = 0, []
    if tx.amount >= 5000: s += 30; reasons.append("valor alto")
    elif tx.amount >= 1000: s += 15; reasons.append("valor acima da média")
    if tx.hour < 5: s += 15; reasons.append("madrugada")
    if tx.country != tx.home_country: s += 25; reasons.append("país diferente do habitual")
    if tx.attempts_1h >= 5: s += 20; reasons.append("muitas tentativas em 1h")
    if tx.device_new: s += 10; reasons.append("dispositivo novo")
    s += int(tx.merchant_risk * 20)
    if tx.merchant_risk >= .7: reasons.append("comerciante de alto risco")
    return min(s, 100), reasons

def decision(tx: Transaction) -> dict:
    s, r = score(tx)
    action = "bloquear" if s >= 70 else "revisar" if s >= 40 else "aprovar"
    return {"score": s, "acao": action, "motivos": r}
