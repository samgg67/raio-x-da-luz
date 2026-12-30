from pathlib import Path

import pytest
from fpdf import FPDF
from src.pdf_extraction import ErroPdf, achar_campos, extrair_texto


def test_le_a_fatura_ficticia():
    conteudo = Path("data/fatura_ficticia.pdf").read_bytes()
    campos = achar_campos(extrair_texto(conteudo))
    valores = {campo: valor for campo, (valor, _) in campos.items()}
    assert valores == {
        "consumo": 192, "dias": 32, "total": 213.60,
        "te": 0.44, "tusd": 0.38, "bandeira": 0.02,
        "trib": 40.32, "ilum": 12, "outros": 0,
    }


def test_numero_com_milhar():
    campos = achar_campos("Total a pagar: R$ 1.234,56")
    assert campos["total"] == (1234.56, "alta")


def test_campo_nao_encontrado_fica_de_fora():
    assert "te" not in achar_campos("Total a pagar: R$ 100,00")


def test_padrao_generico_tem_confianca_menor():
    assert achar_campos("Consumo: 150 kWh")["consumo"] == (150, "média")


def test_pdf_sem_texto_avisa():
    pdf = FPDF()
    pdf.add_page()
    with pytest.raises(ErroPdf, match="imagem"):
        extrair_texto(bytes(pdf.output()))


def test_arquivo_invalido_avisa():
    with pytest.raises(ErroPdf, match="abrir"):
        extrair_texto(b"isto nao e um pdf")