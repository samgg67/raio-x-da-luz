CAMPOS_BASE =(
    "dias_ciclo",
    "consumo_faturado_kwh",
    "te_rs_kwh",
    "tusd_rs_kwh",
)

def decompor_variacao(ref, atual):
    if ref.valor_total_rs is None or atual.valor_total_rs is None:
        return None
    diferenca = atual.valor_total_rs - ref.valor_total_rs

    for campo in CAMPOS_BASE:
        if getattr(ref, campo) is None or getattr(atual, campo) is None:
            return {"nao_separado": diferenca}

    dia_ref = ref.consumo_faturado_kwh / ref.dias_ciclo
    dia_atual = atual.consumo_faturado_kwh / atual.dias_ciclo
    tarifa_ref = ref.te_rs_kwh + ref.tusd_rs_kwh
    tarifa_atual = atual.te_rs_kwh + atual.tusd_rs_kwh

    tem_bandeira = (ref.adicional_bandeira_rs_kwh is not None and atual.adicional_bandeira_rs_kwh is not None)
    band_ref = ref.adicional_bandeira_rs_kwh if tem_bandeira else 0
    band_atual = atual.adicional_bandeira_rs_kwh if tem_bandeira else 0

    t0 = dia_ref * ref.dias_ciclo * (tarifa_ref + band_ref)
    t1 = dia_atual * ref.dias_ciclo * (tarifa_ref + band_ref)
    t2 = dia_atual * atual.dias_ciclo * (tarifa_ref + band_ref)
    t3 = dia_atual * atual.dias_ciclo * (tarifa_atual + band_ref)
    t4 = dia_atual * atual.dias_ciclo * (tarifa_atual + band_atual)

    causas = {
        "consumo_por_dia": t1 - t0,
        "dias_ciclo": t2 - t1,
        "tarifa": t3 - t2,
        "bandeira": t4 - t3 if tem_bandeira else None,
    }

    for campo in ("tributos_rs", "iluminacao_publica_rs", "outros_lancamentos_rs"):
        antes = getattr(ref, campo)
        depois = getattr(atual, campo)
        if antes is None or depois is None:
            causas[campo] = None
        else:
            causas[campo] = depois - antes

    explicado = sum(valor for valor in causas.values() if valor is not None)
    causas["residuo"] = diferenca - explicado
    return causas
