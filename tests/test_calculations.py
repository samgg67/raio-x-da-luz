import pytest
from src.calculations import (calcular_energia, calcular_rede, calcular_bandeira, converter_mwh_para_kwh,consumo_por_dia, custo_por_kwh, diferenca_conferencia,)

def test_energia():
    assert calcular_energia(200, 0.40) == pytest.approx(80.0)

def test_rede():
    assert calcular_rede(200, 0.30) == pytest.approx(60.0)

def test_rede_sem_tarifa():
    assert calcular_rede(200, None) is None

def test_bandeira():
    assert calcular_bandeira(200, 0.02) == pytest.approx(4.0)

def test_conversao():
    assert converter_mwh_para_kwh(400) == pytest.approx(0.40)

def test_consumo_por_dia():
    assert consumo_por_dia(180, 30) == pytest.approx(6.0)

def test_custo_por_kwh():
    assert custo_por_kwh(160, 200) == pytest.approx(0.80)

def test_custo_com_consumo_zero():
    assert custo_por_kwh(160, 0) is None

def test_diferenca():
    assert diferenca_conferencia(157.44, 150.00) == pytest.approx(7.44)