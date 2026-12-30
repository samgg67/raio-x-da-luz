"""Mede os alertas em 10 cenários FICTÍCIOS com problemas plantados.

Uso: python -m scripts.validar_cenarios
"""
from src.alerts import gerar_alertas
from src.calculations import total_reconstruido
from src.models import Fatura

NORMAL = {
    "referencia": "2026-12", "dias_ciclo": 30, "consumo_faturado_kwh": 150,
    "te_rs_kwh": 0.44, "tusd_rs_kwh": 0.38, "adicional_bandeira_rs_kwh": 0.02,
    "tributos_rs": 31.50, "iluminacao_publica_rs": 12,
    "outros_lancamentos_rs": 0, "tipo_leitura": "real",
}


def conta(cobrado_a_mais=0, **mudancas):
    fatura = Fatura(**{**NORMAL, **mudancas})
    total = total_reconstruido(fatura) + cobrado_a_mais
    return fatura.model_copy(update={"valor_total_rs": total})


# (cenário, fatura, alertas que deveriam aparecer)
CENARIOS = [
    ("Conta normal", conta(), set()),
    ("Consumo 50% maior", conta(consumo_faturado_kwh=225),
     {"Consumo por dia acima do normal"}),
    ("Ciclo de 36 dias", conta(dias_ciclo=36, consumo_faturado_kwh=180),
     {"Ciclo de leitura fora do comum"}),
    ("Leitura estimada", conta(tipo_leitura="estimada"), {"Leitura estimada"}),
    ("Faturado maior que o medido", conta(consumo_medido_kwh=120),
     {"Consumo faturado diferente do medido"}),
    ("Multa de R$ 18", conta(outros_lancamentos_rs=18), {"Lançamento avulso"}),
    ("R$ 15 a mais no total", conta(cobrado_a_mais=15),
     {"Diferença a esclarecer no total"}),
    ("Leituras não batem",
     conta(leitura_anterior_kwh=1000, leitura_atual_kwh=1120),
     {"Leituras não batem com o consumo"}),
    # Casos difíceis de propósito
    ("Consumo só 20% maior", conta(consumo_faturado_kwh=180),
     {"Consumo por dia acima do normal"}),
    ("Duas bandeiras no mesmo ciclo, cobrança correta",
     conta(valor_bandeira_rs=4.50), set()),
]


def medir():
    historico = [conta() for _ in range(6)]
    certos = perdidos = falsos = 0
    linhas = []
    for nome, fatura, esperados in CENARIOS:
        achados = {a["titulo"] for a in gerar_alertas(fatura, historico)}
        certos += len(achados & esperados)
        perdidos += len(esperados - achados)
        falsos += len(achados - esperados)
        linhas.append(f"{'ok  ' if achados == esperados else 'ERRO'} {nome}")
    return certos, perdidos, falsos, linhas


if __name__ == "__main__":
    certos, perdidos, falsos, linhas = medir()
    print("\n".join(linhas))
    print(f"\nAlertas certos: {certos}")
    print(f"Problemas não percebidos: {perdidos}")
    print(f"Falsos alertas: {falsos}")