from pathlib import Path

import pandas as pd

PROCESSADA = Path("data/tarifas_aneel_processadas.csv")

# Residencial comum, tarifa convencional. Sem tarifa social nem geração solar.
FILTROS = {
    "DscBaseTarifaria": "Tarifa de Aplicação",
    "DscSubGrupo": "B1",
    "DscModalidadeTarifaria": "Convencional",
    "DscClasse": "Residencial",
    "DscSubClasse": "Residencial",
    "DscDetalhe": "Não se aplica",
    "NomPostoTarifario": "Não se aplica",
    "DscUnidadeTerciaria": "MWh",
    "SigAgenteAcessante": "Não se aplica",
}


def para_rs_kwh(coluna):
    # "545,42" em R$/MWh vira 0.54542 em R$/kWh
    limpa = coluna.str.replace(".", "", regex=False)
    limpa = limpa.str.replace(",", ".", regex=False)
    return (pd.to_numeric(limpa) / 1000).round(5)


def processar(bruta):
    bruta = bruta.apply(lambda coluna: coluna.str.strip())
    for coluna, valor in FILTROS.items():
        bruta = bruta[bruta[coluna] == valor]
    return pd.DataFrame({
        "distribuidora": bruta["SigAgente"],
        "inicio": bruta["DatInicioVigencia"].str[:10],
        "fim": bruta["DatFimVigencia"].str[:10],
        "te_rs_kwh": para_rs_kwh(bruta["VlrTE"]),
        "tusd_rs_kwh": para_rs_kwh(bruta["VlrTUSD"]),
        "resolucao": bruta["DscREH"],
    }).drop_duplicates().sort_values(["distribuidora", "inicio"])


def carregar_tarifas(caminho=PROCESSADA):
    if not Path(caminho).exists():
        return None
    return pd.read_csv(caminho, dtype={"inicio": str, "fim": str})


def buscar_tarifas(tabela, distribuidora, data):
    """Tarifas vigentes na data. Pode haver mais de uma publicada."""
    if tabela is None or distribuidora is None or data is None:
        return []
    dia = data.isoformat() 
    vigentes = tabela[
        (tabela["distribuidora"] == distribuidora)
        & (tabela["inicio"] <= dia)
        & (tabela["fim"] >= dia)
    ]
    return vigentes.to_dict("records")