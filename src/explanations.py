from src.alerts import numero, reais


def gerar_texto(fatura, alertas):
    # Na conta digitada não pedimos o mês, então a pessoa completa
    mes = fatura.referencia
    if not mes[0].isdigit():
        mes = "[preencha o mês]"

    linhas = [
        "Olá,",
        "",
        f"Gostaria de esclarecimentos sobre minha fatura de energia de {mes}.",
        "",
    ]
    if fatura.valor_total_rs is not None:
        linhas.append(f"Valor total: {reais(fatura.valor_total_rs)}")
    if fatura.consumo_faturado_kwh is not None:
        linhas.append(f"Consumo: {numero(fatura.consumo_faturado_kwh)} kWh")

    # Histórico curto é limite do app, não dúvida sobre a fatura
    duvidas = [a for a in alertas if a["titulo"] != "Histórico curto"]
    if duvidas:
        linhas += ["", "Pontos que gostaria de entender:"]
        for alerta in duvidas:
            linhas.append(f"- {alerta['titulo']}: {alerta['observado']}")

    linhas += [
        "",
        "Por favor, enviem:",
        "- a memória de cálculo da fatura;",
        "- as datas e o tipo da leitura (real ou estimada);",
        "- a tarifa e a bandeira aplicadas;",
        "- a descrição de outros lançamentos, se houver;",
        "- o número de protocolo deste atendimento.",
        "",
        "Obrigado(a).",
    ]
    return "\n".join(linhas)