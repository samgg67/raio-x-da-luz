"""Baixa as tarifas oficiais da ANEEL e guarda só o residencial convencional.

Uso: python -m scripts.baixar_tarifas_aneel
Para baixar de novo: python -m scripts.baixar_tarifas_aneel --atualizar
"""
import json
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd
import requests

from src.aneel import PROCESSADA, processar

URL = (
    "https://dadosabertos.aneel.gov.br/dataset/"
    "5a583f3e-1646-4f67-bf0f-69db4203e89e/resource/"
    "fcf2906c-7c32-4b9b-a637-054e7a5234f4/download/"
    "tarifas-homologadas-distribuidoras-energia-eletrica.csv"
)
BRUTA = Path("data/bruto/tarifas_aneel.csv")
FONTE = Path("data/tarifas_aneel_fonte.json")


def baixar():
    BRUTA.parent.mkdir(parents=True, exist_ok=True)
    parcial = BRUTA.with_suffix(".parcial")
    print("Baixando cerca de 87 MB, aguarde...")
    with requests.get(URL, stream=True, timeout=60) as resposta:
        resposta.raise_for_status()
        with open(parcial, "wb") as arquivo:
            for pedaco in resposta.iter_content(1024 * 1024):
                arquivo.write(pedaco)
    parcial.replace(BRUTA)


def ler_bruta():
    try:
        return pd.read_csv(BRUTA, sep=";", encoding="utf-8-sig", dtype=str)
    except UnicodeDecodeError:
        return pd.read_csv(BRUTA, sep=";", encoding="latin-1", dtype=str)


def main():
    if "--atualizar" in sys.argv or not BRUTA.exists():
        try:
            baixar()
        except requests.RequestException as erro:
            sys.exit(f"Não consegui baixar da ANEEL: {erro}")

    bruta = ler_bruta()
    tarifas = processar(bruta)
    if tarifas.empty:
        sys.exit("Nenhuma tarifa passou no filtro. O arquivo da ANEEL mudou?")
    tarifas.to_csv(PROCESSADA, index=False)

    baixado_em = datetime.fromtimestamp(BRUTA.stat().st_mtime)
    FONTE.write_text(json.dumps({
        "fonte": URL,
        "licenca": "Open Data Commons Open Database License (ODbL)",
        "baixado_em": baixado_em.isoformat(timespec="minutes"),
        "gerado_pela_aneel_em": bruta["DatGeracaoConjuntoDados"].iloc[0],
    }, indent=2, ensure_ascii=False), encoding="utf-8")

    print("Tarifas guardadas:", len(tarifas))
    print("Distribuidoras:", tarifas["distribuidora"].nunique())
    print("Vigências: de", tarifas["inicio"].min(), "a", tarifas["fim"].max())
    print(tarifas.tail(3).to_string(index=False))


if __name__ == "__main__":
    main()