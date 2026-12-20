"""Configuração do sistema.

Os caminhos de dados são lidos do ambiente a cada chamada, para que os testes
possam apontar para uma pasta temporária com a variável CANHOTOS_DATA_DIR.
"""
from __future__ import annotations

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = Path(__file__).resolve().parent / "static"

MAX_UPLOAD_BYTES = 10 * 1024 * 1024  # 10 MB por imagem

# Dias, a partir da emissão da nota, para o canhoto assinado voltar.
# Passado o prazo sem canhoto, a nota entra como atrasada na lista de cobrança.
PRAZO_CANHOTO_DIAS = 7

# Empresa fictícia usada na demonstração.
EMPRESA = "Rota Exemplo Distribuidora Ltda."


def data_dir() -> Path:
    return Path(os.environ.get("CANHOTOS_DATA_DIR", BASE_DIR / "data"))


def db_path() -> Path:
    return data_dir() / "canhotos.db"


def upload_dir() -> Path:
    return data_dir() / "uploads"
