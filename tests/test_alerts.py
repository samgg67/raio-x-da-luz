import pytest
from src.alerts import gerar_alertas
from src.dados import carregar_faturas
from src.models import Fatura

FATURAS = carregar_faturas("data/sample_bills.csv")


@pytest.mark.parametrize("posicao, esperado", [
    (1, ["Histórico curto"]),
    (3, ["Consumo por dia acima do normal"]),
    (4, ["Ciclo de leitura fora do comum"]),
    (5, []),
    (6, ["Leitura estimada"]),
    (8, ["Lançamento avulso"]),
    (10, ["Diferença a esclarecer no total"]),
])
def test_alertas(posicao, esperado):
    alertas = gerar_alertas(FATURAS[posicao], FATURAS[:posicao])
    assert [a["titulo"] for a in alertas] == esperado


@pytest.mark.parametrize("campos, titulo", [
    (
        {"consumo_faturado_kwh": 180, "consumo_medido_kwh": 150},
        "Consumo faturado diferente do medido",
    ),
    (
        {"leitura_anterior_kwh": 900, "leitura_atual_kwh": 20},
        "Leitura atual menor que a anterior",
    ),
    (
        {"consumo_faturado_kwh": 180, "leitura_anterior_kwh": 1000,
         "leitura_atual_kwh": 1150},
        "Leituras não batem com o consumo",
    ),
    (
        {"consumo_faturado_kwh": 200, "adicional_bandeira_rs_kwh": 0.02,
         "valor_bandeira_rs": 10},
        "Valor da bandeira diferente do esperado",
    ),
])
def test_alertas_de_leitura_e_bandeira(campos, titulo):
    alertas = gerar_alertas(Fatura(referencia="2026-12", **campos), FATURAS[:11])
    assert titulo in [a["titulo"] for a in alertas]
    assert titulo not in [
        a["titulo"] for a in gerar_alertas(FATURAS[5], FATURAS[:5])
    ]