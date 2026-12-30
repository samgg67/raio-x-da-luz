import streamlit as st

from src.models import Fatura


def campo_reais(rotulo, chave, ajuda=None, formato="%.2f"):
    return st.number_input(
        rotulo, min_value=0.0, value=None, format=formato, key=chave, help=ajuda
    )


def pedir_fatura(nome, chave):
    st.markdown(f"**{nome}**")
    consumo = campo_reais("Consumo do mês em kWh", f"{chave}_consumo")
    dias = st.number_input(
        "Quantos dias tem este ciclo?",
        min_value=1, max_value=100, value=None, step=1, key=f"{chave}_dias",
        help="Dias entre a leitura anterior e a atual.",
    )
    total = campo_reais("Valor total da conta (R$)", f"{chave}_total")

    with st.expander("Leitura do medidor (opcional)"):
        tipo = st.selectbox(
            "Tipo de leitura", ["real", "estimada"], index=None,
            key=f"{chave}_tipo", placeholder="Não sei",
        )
        leitura_ant = campo_reais("Leitura anterior (kWh)", f"{chave}_leitura_ant")
        leitura_atu = campo_reais("Leitura atual (kWh)", f"{chave}_leitura_atu")
        medido = campo_reais(
            "Consumo medido (kWh)", f"{chave}_medido",
            "Preencha só se a fatura mostrar medido e faturado separados.",
        )

    with st.expander("Detalhes da tarifa (opcional)"):
        te = campo_reais(
            "TE (R$ por kWh)", f"{chave}_te", "Preço da energia.", "%.5f"
        )
        tusd = campo_reais(
            "TUSD (R$ por kWh)", f"{chave}_tusd", "Preço do uso da rede.", "%.5f"
        )
        bandeira = campo_reais(
            "Adicional da bandeira (R$ por kWh)", f"{chave}_bandeira",
            "Na bandeira verde, digite 0.", "%.5f",
        )
        valor_bandeira = campo_reais(
            "Valor cobrado de bandeira (R$)", f"{chave}_valor_bandeira",
            "O valor total em reais, se aparecer na fatura.",
        )
        tributos = campo_reais("Impostos mostrados na fatura (R$)", f"{chave}_trib")
        iluminacao = campo_reais("Iluminação pública (R$)", f"{chave}_ilum")
        outros = campo_reais(
            "Outros valores (R$)", f"{chave}_outros",
            "Multa, juros ou parcelamento. Se não houver, digite 0.",
        )

    return Fatura(
        referencia=nome,
        dias_ciclo=dias,
        consumo_faturado_kwh=consumo,
        consumo_medido_kwh=medido,
        leitura_anterior_kwh=leitura_ant,
        leitura_atual_kwh=leitura_atu,
        tipo_leitura=tipo or "desconhecida",
        te_rs_kwh=te,
        tusd_rs_kwh=tusd,
        adicional_bandeira_rs_kwh=bandeira,
        valor_bandeira_rs=valor_bandeira,
        tributos_rs=tributos,
        iluminacao_publica_rs=iluminacao,
        outros_lancamentos_rs=outros,
        valor_total_rs=total,
    )