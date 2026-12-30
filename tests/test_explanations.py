from src.alerts import gerar_alertas
from src.dados import carregar_faturas
from src.explanations import gerar_texto
from src.models import Fatura

FATURAS = carregar_faturas("data/sample_bills.csv")


def test_texto_traz_os_fatos():
    alertas = gerar_alertas(FATURAS[10], FATURAS[:10])
    texto = gerar_texto(FATURAS[10], alertas)
    assert "2026-11" in texto
    assert "R$ 183,75" in texto
    assert "R$ 18,00" in texto
    assert "protocolo" in texto


def test_campo_ausente_nao_aparece():
    fatura = Fatura(referencia="Conta atual", valor_total_rs=100)
    texto = gerar_texto(fatura, [])
    assert "Consumo:" not in texto
    assert "[preencha o mês]" in texto


def test_historico_curto_fica_fora():
    alertas = gerar_alertas(FATURAS[1], FATURAS[:1])
    assert "Histórico curto" not in gerar_texto(FATURAS[1], alertas)