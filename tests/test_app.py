from streamlit.testing.v1 import AppTest


def abrir_formulario():
    app = AppTest.from_file("../app.py", default_timeout=30).run()
    return app.radio[0].set_value("Digitar minha conta").run()


def test_demonstracao_abre():
    app = AppTest.from_file("../app.py", default_timeout=30).run()
    assert not app.exception


def test_conta_digitada_mostra_diferenca():
    app = abrir_formulario()
    app.number_input(key="ant_total").set_value(150.0)
    app.number_input(key="atu_total").set_value(192.44)
    app.button[0].click().run()
    assert not app.exception
    assert app.metric[1].delta == "R$ 42,44"


def test_sem_total_pede_para_preencher():
    app = abrir_formulario()
    app.button[0].click().run()
    assert app.error[0].value == "Preencha o valor total das duas contas."

def test_apagar_dados_limpa_o_formulario():
    app = abrir_formulario()
    app.number_input(key="ant_total").set_value(150.0).run()
    assert app.number_input(key="ant_total").value == 150.0
    app.button[1].click().run()
    assert app.number_input(key="ant_total").value is None