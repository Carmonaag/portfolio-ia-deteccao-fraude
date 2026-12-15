import pytest
from fastapi.testclient import TestClient

from src.api import app
from src.fraud import Transaction, decision, decision_batch

client = TestClient(app)


def test_aprova_normal():
    res = decision(Transaction(50, 14, "BR"))
    assert res["acao"] == "aprovar"
    assert res["score"] == 0
    assert res["fatores"] == {}


def test_revisa_risco_moderado():
    res = decision(Transaction(1500, 14, "US", home_country="BR"))
    assert res["acao"] == "revisar"
    assert 40 <= res["score"] < 70
    assert "pais" in res["fatores"]


def test_bloqueia_suspeita():
    res = decision(
        Transaction(9000, 2, "US", attempts_1h=8, merchant_risk=0.9, device_new=True)
    )
    assert res["acao"] == "bloquear"
    assert res["score"] == 100
    assert res["motivos"]
    assert res["fatores"]["valor"] == 30


@pytest.mark.parametrize(
    "kwargs",
    [
        {"amount": -10, "hour": 12, "country": "BR"},
        {"amount": 100, "hour": -1, "country": "BR"},
        {"amount": 100, "hour": 24, "country": "BR"},
        {"amount": 100, "hour": 12, "country": "BR", "attempts_1h": -1},
        {"amount": 100, "hour": 12, "country": "BR", "merchant_risk": 1.5},
        {"amount": 100, "hour": 12, "country": "  "},
    ],
)
def test_transaction_validation_rejects_invalid_values(kwargs):
    with pytest.raises(ValueError):
        Transaction(**kwargs)


def test_decision_batch():
    batch = decision_batch(
        [
            Transaction(50, 14, "BR"),
            Transaction(1500, 14, "US"),
            Transaction(9000, 2, "US", attempts_1h=8),
        ]
    )
    assert batch["total"] == 3
    assert batch["resumo"] == {"aprovar": 1, "revisar": 1, "bloquear": 1}


def test_api_health_and_score():
    health_resp = client.get("/health")
    assert health_resp.status_code == 200
    assert health_resp.json() == {"status": "ok"}

    score_resp = client.post(
        "/score",
        json={"amount": 9000, "hour": 2, "country": "us", "attempts_1h": 8},
    )
    assert score_resp.status_code == 200
    body = score_resp.json()
    assert body["acao"] == "bloquear"
    assert body["score"] == 90


def test_api_rejects_invalid_payload_with_422():
    resp = client.post("/score", json={"amount": -5, "hour": 30, "country": "123"})
    assert resp.status_code == 422


def test_api_batch_endpoint():
    resp = client.post(
        "/score/batch",
        json={
            "transactions": [
                {"amount": 50, "hour": 14, "country": "BR"},
                {"amount": 9000, "hour": 2, "country": "US", "attempts_1h": 8},
            ]
        },
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] == 2
    assert data["resumo"] == {"aprovar": 1, "revisar": 0, "bloquear": 1}
