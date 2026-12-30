import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from src.alerts import gerar_alertas, reais
from src.calculations import (
    calcular_bandeira,
    calcular_energia,
    calcular_rede,
    consumo_por_dia,
    custo_por_kwh,
    diferenca_conferencia,
    total_reconstruido,
)
from src.decomposition import decompor_variacao
from src.explanations import gerar_texto

NOMES = {
    "consumo_por_dia": "Consumo por dia",
    "dias_ciclo": "Dias do ciclo",
    "tarifa": "Tarifa",
    "bandeira": "Bandeira",
    "tributos_rs": "Tributos",
    "iluminacao_publica_rs": "Iluminação pública",
    "outros_lancamentos_rs": "Outros lançamentos",
    "residuo": "Sem explicação",
    "nao_separado": "Não foi possível separar",
}


def sem_formula(texto):
    # O Streamlit lê texto entre dois $ como fórmula matemática
    return texto.replace("$", "\\$")


def ou_nao_informado(valor):
    return "não informado" if valor is None else reais(valor)


def tela_resultado(ref, atual):
    col1, col2 = st.columns(2)
    col1.metric(ref.referencia, reais(ref.valor_total_rs))
    col2.metric(
        atual.referencia,
        reais(atual.valor_total_rs),
        delta=reais(atual.valor_total_rs - ref.valor_total_rs),
        delta_color="inverse",
    )

    consumo = atual.consumo_faturado_kwh
    itens = {
        "Energia (TE)": calcular_energia(consumo, atual.te_rs_kwh),
        "Rede (TUSD)": calcular_rede(consumo, atual.tusd_rs_kwh),
        "Bandeira": calcular_bandeira(consumo, atual.adicional_bandeira_rs_kwh),
        "Tributos": atual.tributos_rs,
        "Iluminação pública": atual.iluminacao_publica_rs,
        "Outros lançamentos": atual.outros_lancamentos_rs,
    }
    st.subheader("Para onde foi o dinheiro")
    st.table(pd.DataFrame({
        "Item": list(itens),
        "Valor": [ou_nao_informado(v) for v in itens.values()],
    }).set_index("Item"))

    total = total_reconstruido(atual)
    if total is None:
        faltam = [nome for nome, valor in itens.items() if valor is None]
        st.warning("Não dá para conferir o total. Faltam: " + ", ".join(faltam))
        return
    diferenca = diferenca_conferencia(atual.valor_total_rs, total)
    if abs(diferenca) < 0.05:
        st.success("A soma dos itens bate com o total da fatura.")
    else:
        st.warning(sem_formula(
            f"Soma dos itens: {reais(total)}. "
            f"Diferença a esclarecer: {reais(diferenca)}."
        ))


def tela_variacao(ref, atual):
    causas = decompor_variacao(ref, atual)
    # Só mostra o que mudou pelo menos 1 centavo
    visiveis = {
        c: v for c, v in causas.items() if v is not None and abs(v) >= 0.01
    }
    nomes = [NOMES[c] for c in visiveis]
    valores = list(visiveis.values())

    grafico = go.Figure(
        go.Waterfall(
            x=[ref.referencia] + nomes + [atual.referencia],
            y=[ref.valor_total_rs] + valores + [0],
            measure=["absolute"] + ["relative"] * len(valores) + ["total"],
            text=[reais(ref.valor_total_rs)]
            + [reais(v) for v in valores]
            + [reais(atual.valor_total_rs)],
            cliponaxis=False,
            increasing={"marker": {"color": "#D9534F"}},
            decreasing={"marker": {"color": "#3C9D6B"}},
            totals={"marker": {"color": "#4A6FA5"}},
        )
    )
    grafico.update_layout(yaxis_title="R$", xaxis_type="category")
    st.plotly_chart(grafico, key="cascata")
    for nome, valor in zip(nomes, valores):
        st.write(f"- **{nome}:** {reais(valor)}")

    if "nao_separado" in causas:
        st.warning(
            "Para separar as causas, preencha consumo, dias, TE e TUSD "
            "nas duas contas."
        )
    faltando = [NOMES[c] for c, v in causas.items() if v is None]
    if faltando:
        st.caption("Não informado: " + ", ".join(faltando))


def tela_historico(faturas):
    meses = [f.referencia for f in faturas]
    graficos = {
        "Valor da conta (R$)": [f.valor_total_rs for f in faturas],
        "Consumo por dia (kWh)": [
            consumo_por_dia(f.consumo_faturado_kwh, f.dias_ciclo) for f in faturas
        ],
        "Custo por kWh (R$)": [
            custo_por_kwh(f.valor_total_rs, f.consumo_faturado_kwh)
            for f in faturas
        ],
    }
    for titulo, valores in graficos.items():
        st.markdown(f"**{titulo}**")
        if all(v is None for v in valores):
            st.caption("Não informado.")
            continue
        grafico = go.Figure(go.Bar(x=meses, y=valores, marker_color="#4A6FA5"))
        grafico.update_layout(
            height=220, margin={"t": 10, "b": 10}, xaxis_type="category"
        )
        st.plotly_chart(grafico, key=titulo)


def tela_alertas(atual, anteriores, oficiais):
    alertas = gerar_alertas(atual, anteriores, oficiais)
    if not alertas:
        st.success("Nada fora do comum neste mês.")
    for alerta in alertas:
        with st.expander(alerta["titulo"], expanded=True):
            st.write(sem_formula(f"**O que vimos:** {alerta['observado']}"))
            st.write(f"**Pode não ser erro:** {alerta['pode_ser']}")
            st.write(f"**O que conferir:** {alerta['conferir']}")
            st.caption(f"Confiança: {alerta['confianca']}")

    st.subheader("Texto para pedir esclarecimento")
    st.write("Revise antes de enviar. Para copiar, use o botão no canto do quadro.")
    st.code(gerar_texto(atual, alertas), language=None, wrap_lines=True)


def tela_metodologia():
    st.markdown("""
**Palavras da conta**
- **kWh:** a medida de quanta energia você usou.
- **TE:** o preço da energia.
- **TUSD:** o preço de usar a rede que leva a energia até você.
- **Bandeira:** um adicional cobrado quando gerar energia fica mais caro.

**Como explicamos a variação**

Partimos da conta anterior e trocamos um fator por vez pelo valor atual:
consumo por dia, dias, tarifa e bandeira. Depois somamos as mudanças em
tributos, iluminação pública e outros lançamentos. O que sobra aparece como
"Sem explicação". A ordem das trocas influencia um pouco cada parte.

**Quando geramos alertas** (limites escolhidos para este projeto)
- Consumo por dia mais de 30% acima da mediana dos meses anteriores.
- Ciclo com menos de 27 ou mais de 33 dias.
- Qualquer valor em outros lançamentos.
- Diferença de R\\$ 1,00 ou mais entre o total e a soma dos itens.

**Fonte oficial**

Tarifas de aplicação das distribuidoras, do
[Portal de Dados Abertos da ANEEL](https://dadosabertos.aneel.gov.br/pt_BR/dataset/tarifas-distribuidoras-energia-eletrica),
com licença ODbL. Usamos o subgrupo B1, residencial convencional, e
convertemos de R\\$/MWh para R\\$/kWh.

**Limitações**
- Só contas residenciais com tarifa convencional.
- A tarifa oficial não inclui impostos, e a da sua fatura pode incluir.
- Uma diferença não prova erro: a fatura pode ter itens não informados.

**Privacidade**

O app não salva o que você digita. É um projeto educativo e não substitui a
memória de cálculo da distribuidora nem orientação jurídica.
""")


def mostrar_analise(ref, atual, anteriores, oficiais=()):
    abas = st.tabs([
        "Resultado", "Por que variou?", "Histórico",
        "Alertas e contestação", "Metodologia",
    ])
    with abas[0]:
        tela_resultado(ref, atual)
    with abas[1]:
        tela_variacao(ref, atual)
    with abas[2]:
        tela_historico(anteriores + [atual])
    with abas[3]:
        tela_alertas(atual, anteriores, oficiais)
    with abas[4]:
        tela_metodologia()