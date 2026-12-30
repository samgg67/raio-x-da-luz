import streamlit as st

from src.aneel import buscar_tarifas, carregar_tarifas
from src.dados import carregar_faturas
from src.formulario import pedir_fatura
from src.pdf_extraction import ErroPdf, achar_campos, extrair_texto
from src.telas import mostrar_analise

ROTULOS = {
    "consumo": "Consumo (kWh)", "dias": "Dias do ciclo", "total": "Valor total",
    "te": "TE", "tusd": "TUSD", "bandeira": "Adicional da bandeira",
    "trib": "Impostos", "ilum": "Iluminação pública", "outros": "Outros valores",
}


def limpar_campos(prefixos):
    for chave in st.session_state:
        if chave.startswith(prefixos):
            st.session_state[chave] = None


def apagar_dados():
    limpar_campos(("ant_", "atu_", "ofi_"))
    st.session_state.leitura = None
    # Trocar a chave faz o campo de arquivo voltar vazio
    st.session_state.envio += 1


def ler_pdf(arquivo):
    limpar_campos(("atu_",))
    try:
        campos = achar_campos(extrair_texto(arquivo.getvalue()))
    except ErroPdf as erro:
        st.session_state.leitura = str(erro)
        return
    for campo, (valor, _) in campos.items():
        st.session_state[f"atu_{campo}"] = valor
    st.session_state.leitura = campos


def mostrar_leitura(leitura):
    if leitura is None:
        return
    if isinstance(leitura, str):
        st.error(leitura)
        return
    st.warning("Confira e corrija os campos da conta atual antes de analisar.")
    st.table([
        {
            "Campo": rotulo,
            "Confiança": leitura[campo][1] if campo in leitura else "não encontrado",
        }
        for campo, rotulo in ROTULOS.items()
    ])


st.set_page_config(page_title="Raio-X da Luz", page_icon="💡")
st.session_state.setdefault("leitura", None)
st.session_state.setdefault("envio", 0)

st.title("Raio-X da Luz")
st.write(
    "Descubra quanto da sua conta é consumo, tarifa, bandeira e imposto, "
    "e por que ela mudou em relação aos meses anteriores."
)

modo = st.radio(
    "Como quer começar?", ["Ver demonstração", "Digitar minha conta"],
    horizontal=True,
)

if modo == "Ver demonstração":
    st.info("Demonstração: todas as faturas abaixo são fictícias.")
    faturas = carregar_faturas("data/sample_bills.csv")
    meses = [f.referencia for f in faturas]
    mes = st.selectbox("Mês para analisar", meses[1:], index=len(meses) - 2)
    posicao = meses.index(mes)
    mostrar_analise(faturas[posicao - 1], faturas[posicao], faturas[:posicao])
else:
    st.info("O app não salva o que você digita. Não informe CPF nem endereço.")

    arquivo = st.file_uploader(
        "Preencher a conta atual com um PDF (opcional)",
        type="pdf", key=f"pdf_{st.session_state.envio}",
        help="O PDF é lido na memória e não é salvo.",
    )
    if arquivo is not None:
        st.button("Ler PDF", key="ler_pdf", on_click=ler_pdf, args=(arquivo,))
    mostrar_leitura(st.session_state.leitura)

    col1, col2 = st.columns(2)
    with col1:
        anterior = pedir_fatura("Conta anterior", "ant")
    with col2:
        atual = pedir_fatura("Conta atual", "atu")

    tarifas = carregar_tarifas()
    oficiais = []
    if tarifas is None:
        st.caption("A base oficial da ANEEL não foi carregada. O resto funciona.")
    else:
        distribuidora = st.selectbox(
            "Distribuidora (opcional, para comparar com a tarifa oficial)",
            sorted(tarifas["distribuidora"].unique()),
            index=None, key="ofi_distribuidora", placeholder="Escolha",
        )
        data = st.date_input(
            "Data da leitura atual", value=None, key="ofi_data",
            format="DD/MM/YYYY",
        )
        oficiais = buscar_tarifas(tarifas, distribuidora, data)
        if distribuidora and data and not oficiais:
            st.caption("Não achei tarifa oficial para essa data.")

    enviado = st.button("Conferi os dados, analisar", type="primary")
    st.button("Apagar dados", on_click=apagar_dados)

    if enviado:
        if anterior.valor_total_rs is None or atual.valor_total_rs is None:
            st.error("Preencha o valor total das duas contas.")
        else:
            mostrar_analise(anterior, atual, [anterior], oficiais)