import pytest
from pydantic import ValidationError
from src.models import Fatura

def test_campo_ausente_fica_none():
    fatura = Fatura(referencia="2026-11")
    assert fatura.valor_total_rs is None

def test_dias_zero_da_erro():
    with pytest.raises(ValidationError):
        Fatura(referencia="2026-11", dias_ciclo=0)