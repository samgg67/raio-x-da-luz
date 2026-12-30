"""Baixa a tabela oficial de tarifas da ANEEL e mostra como ela é por dentro."""
from pathlib import Path

import pandas as pd
import requests

URL = (
    "https://dadosabertos.aneel.gov.br/dataset/"
    "5a583f3e-1646-4f67-bf0f-69db4203e89e/resource/"
    "fcf2906c-7c32-4b9b-a637-054e7a5234f4/download/"
    "tarifas-homologadas-distribuidoras-energia-eletrica.csv"
)
DESTINO = Path("data/bruto/tarifas_aneel.csv")


def baixar():
    if DESTINO.exists():
        print("Já baixado, usando a cópia local.")
        return
    DESTINO.parent.mkdir(parents=True, exist_ok=True)
    parcial = DESTINO.with_suffix(".parcial")
    print("Baixando cerca de 87 MB, aguarde...")
    with requests.get(URL, stream=True, timeout=60) as resposta:
        resposta.raise_for_status()
        with open(parcial, "wb") as arquivo:
            for pedaco in resposta.iter_content(1024 * 1024):
                arquivo.write(pedaco)
    parcial.replace(DESTINO) 

def descobrir_codificacao():
    try:
        with open(DESTINO, encoding="utf-8-sig") as arquivo:
            for _ in arquivo:
                pass
        return "utf-8-sig"
    except UnicodeDecodeError:
        return "latin-1"


baixar()
codificacao = descobrir_codificacao()
with open(DESTINO, encoding=codificacao) as arquivo:
    cabecalho = arquivo.readline().strip()
separador = max(";,\t", key=cabecalho.count)

print("CODIFICAÇÃO:", codificacao)
print("SEPARADOR:", repr(separador))
print("CABEÇALHO:", cabecalho)

tabela = pd.read_csv(DESTINO, sep=separador, encoding=codificacao, dtype=str)
print("LINHAS:", len(tabela))

print("\nVALORES POSSÍVEIS")
for coluna in tabela.columns:
    valores = tabela[coluna].dropna().unique()
    if len(valores) <= 30:
        print(f"- {coluna}: {sorted(valores)}")

print("\n3 LINHAS DO SUBGRUPO B1")
eh_b1 = tabela.apply(lambda coluna: coluna.str.strip() == "B1").any(axis=1)
for linha in tabela[eh_b1].tail(3).to_dict("records"):
    print(linha)