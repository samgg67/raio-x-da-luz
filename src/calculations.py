def calcular_energia(consumo_kwh, te_rs_kwh):
    if consumo_kwh is None or te_rs_kwh is None:
        return None 
    return consumo_kwh * te_rs_kwh

def calcular_rede(consumo_kwh, tarifa_rs_kwh):
    if consumo_kwh is None or tarifa_rs_kwh is None:
        return None
    return consumo_kwh * tarifa_rs_kwh

def calcular_bandeira(consumo_kwh, adicional_rs_mwh):
    if consumo_kwh is None or adicional_rs_mwh is None:
        return None
    return consumo_kwh * adicional_rs_mwh

def converter_mwh_para_kwh(valor_rs_mwh):
    if valor_rs_mwh is None:
        return None
    return valor_rs_mwh / 1000

def consumo_por_dia(consumo_kwh, dias_ciclo):
    if consumo_kwh is None or dias_ciclo is None or dias_ciclo == 0:
        return None
    return consumo_kwh / dias_ciclo

def custo_por_kwh(valor_total_rs, consumo_kwh):
    if valor_total_rs is None or consumo_kwh is None or consumo_kwh == 0:
        return None
    return valor_total_rs / consumo_kwh

def diferenca_conferencia(total_fatura, total_reconstruido):
    if total_fatura is None or total_reconstruido is None:
        return None
    return total_fatura - total_reconstruido

def total_reconstruido(fatura):
    partes = [
        calcular_energia(fatura.consumo_faturado_kwh, fatura.te_rs_kwh),
        calcular_rede(fatura.consumo_faturado_kwh, fatura.tusd_rs_kwh),
        calcular_bandeira(
            fatura.consumo_faturado_kwh, fatura.adicional_bandeira_rs_kwh
        ),
        fatura.tributos_rs,
        fatura.iluminacao_publica_rs,
        fatura.outros_lancamentos_rs,
    ]
    if None in partes:
        return None  
    return sum(partes)