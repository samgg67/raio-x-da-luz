import io
import re
from datetime import datetime

import pdfplumber

NUM = r"(\d[\d.]*(?:,\d+)?)"

# Para cada campo, do padrão mais específico ao mais genérico
PADROES = {
    "consumo": [
        ("alta", rf"consumo faturado[^\d\n]*{NUM}\s*kWh"),
        ("média", rf"consumo[^\d\n]*{NUM}\s*kWh"),
        ("baixa", rf"{NUM}\s*kWh"),
    ],
    "total": [
        ("alta", rf"total a pagar[^\d\n]*R\$\s*{NUM}"),
        ("média", rf"valor total[^\d\n]*R\$\s*{NUM}"),
    ],
    "te": [("alta", rf"\bTE\b[^\d\n]*R\$/kWh[^\d\n]*{NUM}")],
    "tusd": [("alta", rf"\bTUSD\b[^\d\n]*R\$/kWh[^\d\n]*{NUM}")],
    "bandeira": [("média", rf"bandeira[^\d\n]*R\$/kWh[^\d\n]*{NUM}")],
    "ilum": [("alta", rf"ilumina[çc][ãa]o p[úu]blica[^\d\n]*R\$\s*{NUM}")],
    "outros": [
        ("alta", rf"outros lan[çc]amentos[^\d\n]*R\$\s*{NUM}"),
        ("baixa", rf"(?:multa|juros|parcelamento)[^\d\n]*R\$\s*{NUM}"),
    ],
}


class ErroPdf(Exception):
    """Problema que a pessoa consegue entender e resolver."""


def extrair_texto(conteudo):
    try:
        # Lê da memória: nenhum arquivo é gravado no disco
        with pdfplumber.open(io.BytesIO(conteudo)) as pdf:
            texto = "\n".join(p.extract_text() or "" for p in pdf.pages)
    except Exception as erro:
        raise ErroPdf("Não consegui abrir este PDF. Digite os dados.") from erro
    if len(texto.strip()) < 50:
        raise ErroPdf(
            "Este PDF parece ser uma imagem, sem texto para ler. Digite os dados."
        )
    return texto


def para_numero(texto):
    return float(texto.replace(".", "").replace(",", "."))


def achar_dias(texto):
    datas = []
    for nome in ("anterior", "atual"):
        achado = re.search(
            rf"leitura {nome}[^\d\n]*(\d{{2}}/\d{{2}}/\d{{4}})", texto, re.I
        )
        if not achado:
            return None
        try:
            datas.append(datetime.strptime(achado.group(1), "%d/%m/%Y"))
        except ValueError:
            return None
    dias = (datas[1] - datas[0]).days
    return dias if 1 <= dias <= 100 else None


def achar_campos(texto):
    """Devolve {campo: (valor, confiança)}, só com o que foi encontrado."""
    campos = {}
    for campo, padroes in PADROES.items():
        for confianca, padrao in padroes:
            achado = re.search(padrao, texto, re.I)
            if achado:
                campos[campo] = (para_numero(achado.group(1)), confianca)
                break

    dias = achar_dias(texto)
    if dias is not None:
        campos["dias"] = (dias, "alta")

    icms = re.search(rf"\bICMS\b[^\d\n]*R\$\s*{NUM}", texto, re.I)
    pis = re.search(rf"\bPIS/COFINS\b[^\d\n]*R\$\s*{NUM}", texto, re.I)
    achados = [a for a in (icms, pis) if a]
    if achados:
        soma = round(sum(para_numero(a.group(1)) for a in achados), 2)
        # Se só um imposto apareceu, a soma pode estar incompleta
        campos["trib"] = (soma, "média" if len(achados) == 2 else "baixa")
    return campos