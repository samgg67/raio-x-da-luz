"""Cria uma fatura FICTÍCIA em PDF para testar o app."""
from fpdf import FPDF

LINHAS = [
    "FATURA FICTÍCIA PARA TESTE - Distribuidora Exemplo",
    "Leitura anterior: 01/11/2026",
    "Leitura atual: 03/12/2026",
    "Consumo faturado: 192 kWh",
    "TE (R$/kWh): 0,44000",
    "TUSD (R$/kWh): 0,38000",
    "Adicional da bandeira (R$/kWh): 0,02000",
    "ICMS: R$ 30,00",
    "PIS/COFINS: R$ 10,32",
    "Iluminação pública: R$ 12,00",
    "Outros lançamentos: R$ 0,00",
    "Total a pagar: R$ 213,60",
]

pdf = FPDF()
pdf.add_page()
pdf.set_font("Helvetica", size=12)
for linha in LINHAS:
    pdf.cell(0, 10, linha, new_x="LMARGIN", new_y="NEXT")
pdf.output("data/fatura_ficticia.pdf")
print("Criado: data/fatura_ficticia.pdf")