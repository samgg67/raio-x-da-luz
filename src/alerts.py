from statistics import median

from src.calculations import (
    calcular_bandeira,
    consumo_por_dia,
    diferenca_conferencia,
    total_reconstruido,
)


def reais(valor):
    texto = f"{abs(valor):,.2f}"
    texto = texto.replace(",", "X").replace(".", ",").replace("X", ".")
    sinal = "-" if valor < 0 else ""
    return f"{sinal}R$ {texto}"


def numero(valor):
    return f"{valor:.1f}".replace(".", ",")


def tarifa(valor):
    return f"{valor:.5f}".replace(".", ",")


def gerar_alertas(atual, anteriores, oficiais=()):
    alertas = []

    por_dia = [
        consumo_por_dia(f.consumo_faturado_kwh, f.dias_ciclo) for f in anteriores
    ]
    por_dia = [v for v in por_dia if v is not None]
    hoje = consumo_por_dia(atual.consumo_faturado_kwh, atual.dias_ciclo)

    if len(por_dia) < 3:
        alertas.append({
            "titulo": "Histórico curto",
            "observado": f"Só há {len(por_dia)} mês(es) anterior(es) para comparar.",
            "pode_ser": "É normal no começo do uso.",
            "conferir": "Adicione mais meses antes de tirar conclusões.",
            "confianca": "alta",
        })
    elif hoje is not None and hoje > 1.3 * median(por_dia):
        alertas.append({
            "titulo": "Consumo por dia acima do normal",
            "observado": (
                f"{numero(hoje)} kWh por dia, contra "
                f"{numero(median(por_dia))} na mediana dos meses anteriores."
            ),
            "pode_ser": "Calor, visitas ou um aparelho novo.",
            "conferir": "Compare a leitura da fatura com o medidor.",
            "confianca": "média",
        })

    if atual.dias_ciclo is not None and not 27 <= atual.dias_ciclo <= 33:
        alertas.append({
            "titulo": "Ciclo de leitura fora do comum",
            "observado": f"Este ciclo teve {atual.dias_ciclo} dias.",
            "pode_ser": "Feriados ou mudança na rota de leitura.",
            "conferir": "Veja as datas de leitura na fatura.",
            "confianca": "alta",
        })

    if atual.tipo_leitura == "estimada":
        alertas.append({
            "titulo": "Leitura estimada",
            "observado": "A fatura informa que a leitura foi estimada.",
            "pode_ser": "O leiturista pode não ter conseguido ver o medidor.",
            "conferir": "Anote o número do medidor e compare na próxima conta.",
            "confianca": "alta",
        })

    medido = atual.consumo_medido_kwh
    faturado = atual.consumo_faturado_kwh
    if medido is not None and faturado is not None and abs(faturado - medido) >= 1:
        alertas.append({
            "titulo": "Consumo faturado diferente do medido",
            "observado": (
                f"Faturado: {numero(faturado)} kWh. Medido: {numero(medido)} kWh."
            ),
            "pode_ser": "Consumo mínimo cobrado ou acerto de uma leitura anterior.",
            "conferir": "Pergunte qual regra definiu o consumo faturado.",
            "confianca": "alta",
        })

    informado = medido if medido is not None else faturado
    if atual.leitura_anterior_kwh is not None and atual.leitura_atual_kwh is not None:
        pelas_leituras = atual.leitura_atual_kwh - atual.leitura_anterior_kwh
        if pelas_leituras < 0:
            alertas.append({
                "titulo": "Leitura atual menor que a anterior",
                "observado": (
                    f"Anterior: {numero(atual.leitura_anterior_kwh)}. "
                    f"Atual: {numero(atual.leitura_atual_kwh)}."
                ),
                "pode_ser": "O medidor pode ter sido trocado ou zerado.",
                "conferir": "Veja se houve troca de medidor no período.",
                "confianca": "média",
            })
        elif informado is not None and abs(pelas_leituras - informado) >= 1:
            alertas.append({
                "titulo": "Leituras não batem com o consumo",
                "observado": (
                    f"As leituras dão {numero(pelas_leituras)} kWh, "
                    f"mas a fatura mostra {numero(informado)} kWh."
                ),
                "pode_ser": "Alguns medidores usam uma constante de multiplicação.",
                "conferir": "Procure a constante do medidor na fatura.",
                "confianca": "média",
            })

    esperado = calcular_bandeira(faturado, atual.adicional_bandeira_rs_kwh)
    diferenca_bandeira = diferenca_conferencia(atual.valor_bandeira_rs, esperado)
    if diferenca_bandeira is not None and abs(diferenca_bandeira) >= 1:
        alertas.append({
            "titulo": "Valor da bandeira diferente do esperado",
            "observado": (
                f"Cobrado: {reais(atual.valor_bandeira_rs)}. "
                f"Pelo adicional informado, seria {reais(esperado)}."
            ),
            "pode_ser": "O valor pode incluir impostos ou o ciclo pegou duas bandeiras.",
            "conferir": "Veja quais bandeiras valeram entre as duas leituras.",
            "confianca": "baixa",
        })

    if atual.outros_lancamentos_rs is not None and atual.outros_lancamentos_rs > 0:
        alertas.append({
            "titulo": "Lançamento avulso",
            "observado": f"{reais(atual.outros_lancamentos_rs)} em outros valores.",
            "pode_ser": "Multa, juros ou parcelamento já combinado.",
            "conferir": "Procure a descrição desse valor na fatura.",
            "confianca": "alta",
        })

    diferenca = diferenca_conferencia(
        atual.valor_total_rs, total_reconstruido(atual)
    )
    if diferenca is not None and abs(diferenca) >= 1:
        alertas.append({
            "titulo": "Diferença a esclarecer no total",
            "observado": f"O total difere em {reais(diferenca)} da soma dos itens.",
            "pode_ser": "Algum item da fatura que não foi informado.",
            "conferir": "Peça a memória de cálculo à distribuidora.",
            "confianca": "média",
        })

    if oficiais and atual.te_rs_kwh is not None and atual.tusd_rs_kwh is not None:
        informada = atual.te_rs_kwh + atual.tusd_rs_kwh
        publicadas = [o["te_rs_kwh"] + o["tusd_rs_kwh"] for o in oficiais]
        # Compara com a mais próxima, se houver mais de uma publicada
        oficial = min(publicadas, key=lambda valor: abs(valor - informada))
        if abs(informada - oficial) > 0.01 * oficial:
            alertas.append({
                "titulo": "Tarifa diferente da oficial",
                "observado": (
                    f"TE + TUSD somam R$ {tarifa(informada)} por kWh. "
                    f"A ANEEL publica R$ {tarifa(oficial)}, sem impostos."
                ),
                "pode_ser": (
                    "Muitas faturas mostram a tarifa já com impostos, e a "
                    "tarifa pode ter mudado no meio do ciclo."
                ),
                "conferir": "Procure na fatura a tarifa sem impostos.",
                "confianca": "baixa",
            })

    return alertas