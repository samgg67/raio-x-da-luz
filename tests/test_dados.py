from src.dados import carregar_faturas

def test_carrega_12_meses():
    faturas = carregar_faturas("data/sample_bills.csv")
    assert len(faturas) == 12
    assert faturas[0].referencia == "2026-01"

def test_celula_vazia_vira_none(tmp_path):
    arquivo = tmp_path / "teste.csv"
    arquivo.write_text("referencia,dias_ciclo,tributos_rs\n2026-01,30,\n")
    fatura = carregar_faturas(arquivo)[0]
    assert fatura.tributos_rs is None