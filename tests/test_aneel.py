from datetime import date

import pandas as pd
import pytest
from src.alerts import gerar_alertas
from src.aneel import FILTROS, buscar_tarifas, carregar_tarifas, processar
from src.models import Fatura

# Linha fictícia no formato real da ANEEL
LINHA = {
    **FILTROS,
    "SigAgente": "EXEMPLO",
    "DatInicioVigencia": "2026-01-01",
    "DatFimVigencia": "2026-12-31",
    "DscREH": "RESOLUÇÃO FICTÍCIA",
    "VlrTE": "440,00",
    "VlrTUSD": "1.380,00",
}


def tabela(**mudancas):
    return processar(pd.DataFrame([{**LINHA, **mudancas}]))


def test_converte_mwh_para_kwh():
    linha = tabela().iloc[0]
    assert linha["te_rs_kwh"] == pytest.approx(0.44)
    assert linha["tusd_rs_kwh"] == pytest.approx(1.38)


def test_filtro_descarta_base_economica_e_tarifa_social():
    assert tabela(DscBaseTarifaria="Base Econômica").empty
    assert tabela(DscSubClasse="Baixa Renda").empty


def test_busca_respeita_a_vigencia():
    assert len(buscar_tarifas(tabela(), "EXEMPLO", date(2026, 6, 1))) == 1
    assert buscar_tarifas(tabela(), "EXEMPLO", date(2027, 6, 1)) == []


def test_sem_arquivo_nao_quebra():
    assert carregar_tarifas("data/nao_existe.csv") is None
    assert buscar_tarifas(None, "EXEMPLO", date(2026, 6, 1)) == []


@pytest.mark.parametrize("te, tem_alerta", [(0.44, False), (0.60, True)])
def test_alerta_de_tarifa(te, tem_alerta):
    oficiais = buscar_tarifas(
        tabela(VlrTUSD="380,00"), "EXEMPLO", date(2026, 6, 1)
    )
    fatura = Fatura(referencia="2026-06", te_rs_kwh=te, tusd_rs_kwh=0.38)
    titulos = [a["titulo"] for a in gerar_alertas(fatura, [], oficiais)]
    assert ("Tarifa diferente da oficial" in titulos) == tem_alerta