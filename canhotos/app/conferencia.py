"""Regras de conferência: o que merece a atenção de quem confere o canhoto."""
from __future__ import annotations

from datetime import date


def alertas(canhoto: dict, nota: dict | None, hoje: date | None = None) -> list[str]:
    hoje = hoje or date.today()
    avisos: list[str] = []

    if canhoto.get("nota_numero") is None:
        avisos.append("Número da nota não identificado")
    elif nota is None:
        avisos.append("Nota não encontrada no cadastro")

    data_texto = canhoto.get("data_recebimento")
    if not data_texto:
        avisos.append("Data de recebimento não identificada")
    else:
        recebido = date.fromisoformat(data_texto)
        if recebido > hoje:
            avisos.append("Data de recebimento no futuro")
        if nota and recebido < date.fromisoformat(nota["emissao"]):
            avisos.append("Recebimento anterior à emissão da nota")

    if not (canhoto.get("recebedor") or "").strip():
        avisos.append("Recebedor não identificado")

    return avisos


def situacao_cobranca(emissao: str, prazo_dias: int, hoje: date | None = None) -> dict:
    """Dias desde a emissão de uma nota sem canhoto e se ela já passou do prazo."""
    hoje = hoje or date.today()
    dias = (hoje - date.fromisoformat(emissao)).days
    return {"dias_desde_emissao": dias, "atrasada": dias > prazo_dias}
