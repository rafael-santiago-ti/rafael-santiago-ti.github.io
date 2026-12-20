"""API e tela do sistema de conferência de canhotos (demonstração, dados fictícios)."""
from __future__ import annotations

import io
import logging
import sqlite3
import uuid
from contextlib import asynccontextmanager
from datetime import date, datetime
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from PIL import Image, UnidentifiedImageError
from pydantic import BaseModel, Field

from . import config, db, ocr
from .conferencia import alertas, situacao_cobranca
from .extract import extrair_campos

log = logging.getLogger("canhotos")

FORMATOS_ACEITOS = {"JPEG": ".jpg", "PNG": ".png", "WEBP": ".webp"}
Status = Literal["pendente", "conferido", "divergente"]


@asynccontextmanager
async def lifespan(_app: FastAPI):
    db.inicializar()
    yield


app = FastAPI(title="Canhotos com OCR (demonstração)", lifespan=lifespan)
app.mount("/static", StaticFiles(directory=config.STATIC_DIR), name="static")


# ---------------------------------------------------------------- auxiliares

def _agora() -> str:
    return datetime.now().isoformat(timespec="seconds")


def _buscar(con: sqlite3.Connection, id_: int) -> sqlite3.Row:
    linha = con.execute("SELECT * FROM canhotos WHERE id = ?", (id_,)).fetchone()
    if linha is None:
        raise HTTPException(404, "Canhoto não encontrado")
    return linha


def _montar(con: sqlite3.Connection, linha: sqlite3.Row) -> dict:
    """Canhoto como a tela precisa: com a nota do cadastro e os alertas."""
    canhoto = dict(linha)
    nota = None
    if canhoto["nota_numero"] is not None:
        achada = con.execute(
            "SELECT * FROM notas_fiscais WHERE numero = ?", (canhoto["nota_numero"],)
        ).fetchone()
        nota = dict(achada) if achada else None
    canhoto["nota"] = nota
    canhoto["tem_imagem"] = bool(canhoto.pop("arquivo"))  # o nome interno não sai da API
    canhoto["alertas"] = alertas(canhoto, nota)
    return canhoto


def _rodar_ocr(caminho: Path) -> tuple[str | None, str]:
    """(texto, ocr_status). Falha no OCR não impede o lançamento do canhoto."""
    try:
        texto = ocr.ler_texto(caminho)
    except Exception:
        log.exception("OCR falhou em %s", caminho.name)
        return None, "falhou"
    if texto is None:
        return None, "sem_ocr"
    return texto, "lido"


def _validar_imagem(conteudo: bytes) -> str:
    """Devolve a extensão do arquivo se for uma imagem aceita; senão, erro 415."""
    try:
        with Image.open(io.BytesIO(conteudo)) as imagem:
            formato = imagem.format
            imagem.verify()
    except (UnidentifiedImageError, OSError, SyntaxError, Image.DecompressionBombError):
        formato = None
    if formato not in FORMATOS_ACEITOS:
        raise HTTPException(415, "Envie uma imagem JPG, PNG ou WEBP")
    return FORMATOS_ACEITOS[formato]


# ---------------------------------------------------------------- rotas

@app.get("/", include_in_schema=False)
def pagina():
    return FileResponse(config.STATIC_DIR / "index.html")


@app.get("/api/status")
def status():
    return {"empresa": config.EMPRESA, "ocr": ocr.status()}


@app.get("/api/notas")
def listar_notas():
    with db.conexao() as con:
        return [dict(n) for n in con.execute("SELECT * FROM notas_fiscais ORDER BY numero")]


@app.get("/api/cobranca")
def notas_sem_canhoto():
    """Notas cujo canhoto ainda não voltou, as mais antigas primeiro.

    Canhoto marcado como divergente não conta como devolvido: a nota continua
    na cobrança até chegar um canhoto válido.
    """
    with db.conexao() as con:
        notas = con.execute(
            "SELECT * FROM notas_fiscais n WHERE NOT EXISTS ("
            " SELECT 1 FROM canhotos c WHERE c.nota_numero = n.numero"
            " AND c.status <> 'divergente') ORDER BY n.emissao, n.numero"
        ).fetchall()
    itens = [{**dict(n), **situacao_cobranca(n["emissao"], config.PRAZO_CANHOTO_DIAS)}
             for n in notas]
    return {
        "prazo_dias": config.PRAZO_CANHOTO_DIAS,
        "atrasadas": sum(i["atrasada"] for i in itens),
        "notas": itens,
    }


@app.get("/api/canhotos")
def listar_canhotos(status: Status | None = None):
    with db.conexao() as con:
        if status:
            linhas = con.execute(
                "SELECT * FROM canhotos WHERE status = ? ORDER BY id DESC", (status,)
            ).fetchall()
        else:
            linhas = con.execute("SELECT * FROM canhotos ORDER BY id DESC").fetchall()
        return [_montar(con, linha) for linha in linhas]


@app.get("/api/canhotos/{id_}")
def obter_canhoto(id_: int):
    with db.conexao() as con:
        return _montar(con, _buscar(con, id_))


@app.post("/api/canhotos", status_code=201)
def enviar_canhoto(arquivo: UploadFile = File(...)):
    # Rota síncrona de propósito: o OCR é pesado e o FastAPI a roda em outra thread.
    conteudo = arquivo.file.read(config.MAX_UPLOAD_BYTES + 1)
    if len(conteudo) > config.MAX_UPLOAD_BYTES:
        raise HTTPException(413, "Imagem maior que 10 MB")
    extensao = _validar_imagem(conteudo)

    pasta = config.upload_dir()
    pasta.mkdir(parents=True, exist_ok=True)
    nome_interno = uuid.uuid4().hex + extensao
    caminho = pasta / nome_interno
    caminho.write_bytes(conteudo)

    texto, ocr_status = _rodar_ocr(caminho)
    campos = extrair_campos(texto or "")

    with db.conexao() as con:
        cursor = con.execute(
            "INSERT INTO canhotos (arquivo, nome_original, enviado_em, texto_ocr, ocr_status,"
            " nota_numero, data_recebimento, recebedor)"
            " VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (nome_interno, (arquivo.filename or "")[:200] or None, _agora(), texto, ocr_status,
             campos.nota_numero, campos.data_recebimento, campos.recebedor),
        )
        return _montar(con, _buscar(con, cursor.lastrowid))


class Atualizacao(BaseModel):
    """Campos que quem confere pode corrigir. Campo ausente = não muda; null = apaga."""
    nota_numero: int | None = Field(default=None, ge=1, le=999_999_999)
    data_recebimento: date | None = None
    recebedor: str | None = Field(default=None, max_length=80)
    status: Status | None = None
    observacao: str | None = Field(default=None, max_length=500)


@app.patch("/api/canhotos/{id_}")
def atualizar_canhoto(id_: int, dados: Atualizacao):
    mudancas = dados.model_dump(exclude_unset=True)
    if "status" in mudancas and mudancas["status"] is None:
        raise HTTPException(422, "A situação não pode ficar vazia")
    if mudancas.get("data_recebimento") is not None:
        mudancas["data_recebimento"] = mudancas["data_recebimento"].isoformat()
    for campo in ("recebedor", "observacao"):
        if isinstance(mudancas.get(campo), str):
            mudancas[campo] = mudancas[campo].strip() or None

    with db.conexao() as con:
        _buscar(con, id_)
        if mudancas:
            # Os nomes de coluna vêm do modelo acima, nunca do usuário.
            colunas = ", ".join(f"{coluna} = ?" for coluna in mudancas)
            con.execute(
                f"UPDATE canhotos SET {colunas}, atualizado_em = ? WHERE id = ?",
                (*mudancas.values(), _agora(), id_),
            )
        return _montar(con, _buscar(con, id_))


@app.post("/api/canhotos/{id_}/reprocessar")
def reprocessar_canhoto(id_: int):
    """Roda o OCR de novo (por exemplo, depois de instalar o Tesseract)."""
    with db.conexao() as con:
        linha = _buscar(con, id_)
        if not linha["arquivo"]:
            raise HTTPException(409, "Este canhoto não tem imagem")
        texto, ocr_status = _rodar_ocr(config.upload_dir() / linha["arquivo"])
        campos = extrair_campos(texto or "")
        con.execute(
            "UPDATE canhotos SET texto_ocr = ?, ocr_status = ?, nota_numero = ?,"
            " data_recebimento = ?, recebedor = ?, status = 'pendente', atualizado_em = ?"
            " WHERE id = ?",
            (texto, ocr_status, campos.nota_numero, campos.data_recebimento,
             campos.recebedor, _agora(), id_),
        )
        return _montar(con, _buscar(con, id_))


@app.get("/api/canhotos/{id_}/imagem")
def imagem_canhoto(id_: int):
    with db.conexao() as con:
        linha = _buscar(con, id_)
    if not linha["arquivo"]:
        raise HTTPException(404, "Este canhoto não tem imagem")
    caminho = config.upload_dir() / linha["arquivo"]
    if not caminho.is_file():
        raise HTTPException(404, "Arquivo da imagem não encontrado")
    return FileResponse(caminho)


@app.delete("/api/canhotos/{id_}", status_code=204)
def excluir_canhoto(id_: int):
    with db.conexao() as con:
        linha = _buscar(con, id_)
        con.execute("DELETE FROM canhotos WHERE id = ?", (id_,))
    if linha["arquivo"]:
        (config.upload_dir() / linha["arquivo"]).unlink(missing_ok=True)
