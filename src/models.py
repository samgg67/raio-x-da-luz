from typing import Literal

from pydantic import BaseModel, Field


class Fatura(BaseModel):
    referencia: str  # ex.: "2026-11"
    dias_ciclo: int | None = Field(default=None, gt=0)
    consumo_faturado_kwh: float | None = Field(default=None, ge=0)
    consumo_medido_kwh: float | None = Field(default=None, ge=0)
    leitura_anterior_kwh: float | None = Field(default=None, ge=0)
    leitura_atual_kwh: float | None = Field(default=None, ge=0)
    tipo_leitura: Literal["real", "estimada", "desconhecida"] = "desconhecida"
    te_rs_kwh: float | None = Field(default=None, ge=0)
    tusd_rs_kwh: float | None = Field(default=None, ge=0)
    adicional_bandeira_rs_kwh: float | None = Field(default=None, ge=0)
    valor_bandeira_rs: float | None = Field(default=None, ge=0)
    tributos_rs: float | None = Field(default=None, ge=0)
    iluminacao_publica_rs: float | None = Field(default=None, ge=0)
    outros_lancamentos_rs: float | None = None  # pode ser crédito
    valor_total_rs: float | None = Field(default=None, ge=0)