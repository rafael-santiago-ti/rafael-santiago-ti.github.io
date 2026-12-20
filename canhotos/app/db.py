"""Acesso ao SQLite: esquema, conexão e carga inicial."""
from __future__ import annotations

import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager

from . import config, seed

ESQUEMA = """
CREATE TABLE IF NOT EXISTS notas_fiscais (
    numero   INTEGER PRIMARY KEY,
    serie    INTEGER NOT NULL DEFAULT 1,
    cliente  TEXT    NOT NULL,
    cidade   TEXT    NOT NULL,
    emissao  TEXT    NOT NULL,          -- AAAA-MM-DD
    valor    REAL    NOT NULL
);

CREATE TABLE IF NOT EXISTS canhotos (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    arquivo          TEXT,               -- nome interno em data/uploads (NULL nos exemplos sem imagem)
    nome_original    TEXT,
    enviado_em       TEXT    NOT NULL,
    texto_ocr        TEXT,
    ocr_status       TEXT    NOT NULL
                     CHECK (ocr_status IN ('lido', 'sem_ocr', 'falhou', 'demo')),
    nota_numero      INTEGER,
    data_recebimento TEXT,               -- AAAA-MM-DD
    recebedor        TEXT,
    status           TEXT    NOT NULL DEFAULT 'pendente'
                     CHECK (status IN ('pendente', 'conferido', 'divergente')),
    observacao       TEXT,
    atualizado_em    TEXT
);

CREATE INDEX IF NOT EXISTS ix_canhotos_status ON canhotos (status);
"""


@contextmanager
def conexao() -> Iterator[sqlite3.Connection]:
    config.data_dir().mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(config.db_path())
    con.row_factory = sqlite3.Row
    try:
        yield con
        con.commit()
    except Exception:
        con.rollback()
        raise
    finally:
        con.close()


def inicializar() -> None:
    """Cria as tabelas e, se o banco estiver vazio, carrega os dados fictícios."""
    config.upload_dir().mkdir(parents=True, exist_ok=True)
    with conexao() as con:
        con.executescript(ESQUEMA)
        if con.execute("SELECT COUNT(*) FROM notas_fiscais").fetchone()[0] == 0:
            con.executemany(
                "INSERT INTO notas_fiscais (numero, serie, cliente, cidade, emissao, valor)"
                " VALUES (?, ?, ?, ?, ?, ?)",
                seed.NOTAS,
            )
        if con.execute("SELECT COUNT(*) FROM canhotos").fetchone()[0] == 0:
            con.executemany(
                "INSERT INTO canhotos (enviado_em, ocr_status, nota_numero, data_recebimento,"
                " recebedor, status, observacao) VALUES (?, 'demo', ?, ?, ?, ?, ?)",
                seed.CANHOTOS_DEMO,
            )
