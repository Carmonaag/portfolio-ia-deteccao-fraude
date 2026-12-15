"""Detecção de fraude: regras explicáveis, validação e score de risco (0-100)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass
class Transaction:
    amount: float
    hour: int
    country: str
    home_country: str = "BR"
    attempts_1h: int = 0
    merchant_risk: float = 0.0
    device_new: bool = False

    def __post_init__(self) -> None:
        if self.amount < 0:
            raise ValueError("amount deve ser maior ou igual a 0.")
        if not 0 <= self.hour <= 23:
            raise ValueError("hour deve estar entre 0 e 23.")
        if not self.country or not self.country.strip():
            raise ValueError("country não pode ser vazio.")
        if not self.home_country or not self.home_country.strip():
            raise ValueError("home_country não pode ser vazio.")
        if self.attempts_1h < 0:
            raise ValueError("attempts_1h deve ser maior ou igual a 0.")
        if not 0.0 <= self.merchant_risk <= 1.0:
            raise ValueError("merchant_risk deve estar entre 0.0 e 1.0.")

        self.country = self.country.strip().upper()
        self.home_country = self.home_country.strip().upper()


def analyze_risk(tx: Transaction) -> tuple[int, list[str], dict[str, int]]:
    """Calcula o score (0-100), lista de motivos e detalhamento por fator."""
    total_score = 0
    reasons: list[str] = []
    factors: dict[str, int] = {}

    if tx.amount >= 5000:
        factors["valor"] = 30
        total_score += 30
        reasons.append("valor alto")
    elif tx.amount >= 1000:
        factors["valor"] = 15
        total_score += 15
        reasons.append("valor acima da média")

    if tx.hour < 5:
        factors["horario"] = 15
        total_score += 15
        reasons.append("madrugada")

    if tx.country != tx.home_country:
        factors["pais"] = 25
        total_score += 25
        reasons.append("país diferente do habitual")

    if tx.attempts_1h >= 5:
        factors["tentativas_1h"] = 20
        total_score += 20
        reasons.append("muitas tentativas em 1h")

    if tx.device_new:
        factors["dispositivo"] = 10
        total_score += 10
        reasons.append("dispositivo novo")

    merchant_points = int(tx.merchant_risk * 20)
    if merchant_points > 0:
        factors["risco_comerciante"] = merchant_points
        total_score += merchant_points
    if tx.merchant_risk >= 0.7:
        reasons.append("comerciante de alto risco")

    return min(total_score, 100), reasons, factors


def score(tx: Transaction) -> tuple[int, list[str]]:
    """Retorna apenas o score total e os motivos explicáveis."""
    total_score, reasons, _ = analyze_risk(tx)
    return total_score, reasons


def decision(tx: Transaction) -> dict[str, Any]:
    """Retorna a decisão explicável completa para uma transação."""
    total_score, reasons, factors = analyze_risk(tx)
    if total_score >= 70:
        action = "bloquear"
    elif total_score >= 40:
        action = "revisar"
    else:
        action = "aprovar"
    return {
        "score": total_score,
        "acao": action,
        "motivos": reasons,
        "fatores": factors,
    }


def decision_batch(transactions: list[Transaction]) -> dict[str, Any]:
    """Avalia um lote de transações e retorna resultados individuais + resumo."""
    results = [decision(tx) for tx in transactions]
    summary = {"aprovar": 0, "revisar": 0, "bloquear": 0}
    for item in results:
        summary[item["acao"]] += 1
    return {
        "total": len(results),
        "resumo": summary,
        "resultados": results,
    }
