import pytest
from src.decomposition import decompor_variacao
from src.models import Fatura

REF = Fatura(
    referencia="2026-10", dias_ciclo=30, consumo_faturado_kwh=150, te_rs_kwh=0.50, tusd_rs_kwh=0.30, adicional_bandeira_rs_kwh=0, tributos_rs=20, iluminacao_publica_rs=10.00, outros_lancamentos_rs=0, valor_total_rs=150.00
)

ATUAL = Fatura(
    referencia="2026-11", dias_ciclo=32, consumo_faturado_kwh=192, te_rs_kwh=0.50, tusd_rs_kwh=0.30, adicional_bandeira_rs_kwh=0.02, tributos_rs=25, iluminacao_publica_rs=10, outros_lancamentos_rs=0, valor_total_rs=192.44
)

def test_causas():
    causas = decompor_variacao(REF, ATUAL)
    assert causas["consumo_por_dia"] == pytest.approx(24.00)
    assert causas["dias_ciclo"] == pytest.approx(9.60)
    assert causas["tarifa"] == pytest.approx(0, abs=0.01)
    assert causas["bandeira"] == pytest.approx(3.84) 
    assert causas["tributos_rs"] == pytest.approx(5.00)
    assert causas["residuo"] == pytest.approx(0.00, abs=0.01)
    assert sum(causas.values()) == pytest.approx(42.44)

def test_tributo_ausente_vai_para_o_residuo():
    atual = ATUAL.model_copy(update={"tributos_rs": None})
    causas = decompor_variacao(REF, atual)
    assert causas["tributos_rs"] is None
    assert causas["residuo"] == pytest.approx(5.00)

def test_sem_dias_nao_separa():
    atual = ATUAL.model_copy(update={"dias_ciclo": None})
    causas = decompor_variacao(REF, atual)
    assert causas == {"nao_separado": pytest.approx(42.44)}