import pandas as pd

from src.models import Fatura


def carregar_faturas(caminho):
    tabela = pd.read_csv(caminho, dtype={"referencia": str})
    faturas = []
    for linha in tabela.to_dict("records"):
        limpa = {c: (None if pd.isna(v) else v) for c, v in linha.items()}
        faturas.append(Fatura(**limpa))
    return faturas