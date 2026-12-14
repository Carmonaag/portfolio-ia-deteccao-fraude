from src.fraud import Transaction, decision
def test_aprova_normal(): assert decision(Transaction(50, 14, "BR"))["acao"] == "aprovar"
def test_bloqueia_suspeita():
    d = decision(Transaction(9000, 2, "US", attempts_1h=8, merchant_risk=.9, device_new=True))
    assert d["acao"] == "bloquear" and d["motivos"]
