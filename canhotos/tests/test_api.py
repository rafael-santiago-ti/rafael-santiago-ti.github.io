"""Testes da API. O OCR é substituído por um texto fixo, então não precisam do Tesseract."""
import io

import pytest
from fastapi.testclient import TestClient
from PIL import Image

TEXTO_OCR = """\
NF-e
Nº 000.001.024
DATA DE RECEBIMENTO        IDENTIFICAÇÃO E ASSINATURA DO RECEBEDOR
14/11/2026                 Ana Paula Moreira
"""


@pytest.fixture
def cliente(tmp_path, monkeypatch):
    monkeypatch.setenv("CANHOTOS_DATA_DIR", str(tmp_path))
    from app import main, ocr

    monkeypatch.setattr(ocr, "ler_texto", lambda caminho: TEXTO_OCR)
    with TestClient(main.app) as c:
        yield c


def _png() -> bytes:
    buffer = io.BytesIO()
    Image.new("RGB", (60, 30), "white").save(buffer, "PNG")
    return buffer.getvalue()


def _enviar(cliente):
    return cliente.post("/api/canhotos", files={"arquivo": ("canhoto.png", _png(), "image/png")})


def test_banco_comeca_com_exemplos(cliente):
    canhotos = cliente.get("/api/canhotos").json()
    assert len(canhotos) == 3
    assert len(cliente.get("/api/notas").json()) == 14


def test_envio_le_campos_e_cruza_com_a_nota(cliente):
    resposta = _enviar(cliente)
    assert resposta.status_code == 201
    canhoto = resposta.json()
    assert canhoto["nota_numero"] == 1024
    assert canhoto["data_recebimento"] == "2026-11-14"
    assert canhoto["recebedor"] == "Ana Paula Moreira"
    assert canhoto["nota"]["cliente"] == "Restaurante Sabor da Serra"
    assert canhoto["status"] == "pendente"
    assert canhoto["ocr_status"] == "lido"
    assert "arquivo" not in canhoto

    imagem = cliente.get(f"/api/canhotos/{canhoto['id']}/imagem")
    assert imagem.status_code == 200
    assert imagem.content == _png()


def test_rejeita_arquivo_que_nao_e_imagem(cliente):
    resposta = cliente.post(
        "/api/canhotos", files={"arquivo": ("nota.txt", b"isto nao e imagem", "text/plain")})
    assert resposta.status_code == 415


def test_sem_ocr_o_canhoto_entra_para_digitacao(cliente, monkeypatch):
    from app import ocr

    monkeypatch.setattr(ocr, "ler_texto", lambda caminho: None)
    canhoto = _enviar(cliente).json()
    assert canhoto["ocr_status"] == "sem_ocr"
    assert canhoto["nota_numero"] is None
    assert "Número da nota não identificado" in canhoto["alertas"]


def test_correcao_e_conferencia(cliente):
    id_ = _enviar(cliente).json()["id"]
    resposta = cliente.patch(f"/api/canhotos/{id_}", json={
        "recebedor": "  Ana P. Moreira ", "status": "conferido"})
    assert resposta.status_code == 200
    assert resposta.json()["recebedor"] == "Ana P. Moreira"
    conferidos = cliente.get("/api/canhotos", params={"status": "conferido"}).json()
    assert id_ in [c["id"] for c in conferidos]


def test_campo_ausente_nao_apaga_e_null_apaga(cliente):
    id_ = _enviar(cliente).json()["id"]
    cliente.patch(f"/api/canhotos/{id_}", json={"observacao": "ok"})
    canhoto = cliente.get(f"/api/canhotos/{id_}").json()
    assert canhoto["recebedor"] == "Ana Paula Moreira"
    canhoto = cliente.patch(f"/api/canhotos/{id_}", json={"recebedor": None}).json()
    assert canhoto["recebedor"] is None


def test_validacao_da_atualizacao(cliente):
    id_ = _enviar(cliente).json()["id"]
    assert cliente.patch(f"/api/canhotos/{id_}", json={"status": "aprovado"}).status_code == 422
    assert cliente.patch(f"/api/canhotos/{id_}", json={"status": None}).status_code == 422
    assert cliente.patch(f"/api/canhotos/{id_}", json={"nota_numero": 0}).status_code == 422
    assert cliente.patch("/api/canhotos/99999", json={"observacao": "x"}).status_code == 404


def test_reprocessar_e_excluir(cliente):
    id_ = _enviar(cliente).json()["id"]
    cliente.patch(f"/api/canhotos/{id_}", json={"status": "conferido", "nota_numero": 1})
    canhoto = cliente.post(f"/api/canhotos/{id_}/reprocessar").json()
    assert canhoto["nota_numero"] == 1024
    assert canhoto["status"] == "pendente"

    assert cliente.delete(f"/api/canhotos/{id_}").status_code == 204
    assert cliente.get(f"/api/canhotos/{id_}").status_code == 404


def test_cobranca_lista_notas_sem_canhoto(cliente):
    cobranca = cliente.get("/api/cobranca").json()
    numeros = [n["numero"] for n in cobranca["notas"]]
    # 1021 e 1022 têm canhoto de exemplo; 9876 (divergente) não é nota do cadastro.
    assert 1021 not in numeros and 1022 not in numeros
    assert 1024 in numeros
    assert cobranca["atrasadas"] == sum(n["atrasada"] for n in cobranca["notas"])

    _enviar(cliente)  # canhoto da nota 1024 chega e ela sai da cobrança
    numeros = [n["numero"] for n in cliente.get("/api/cobranca").json()["notas"]]
    assert 1024 not in numeros


def test_canhoto_divergente_mantem_a_nota_na_cobranca(cliente):
    id_ = _enviar(cliente).json()["id"]
    cliente.patch(f"/api/canhotos/{id_}", json={"status": "divergente"})
    numeros = [n["numero"] for n in cliente.get("/api/cobranca").json()["notas"]]
    assert 1024 in numeros


def test_exemplo_sem_imagem_nao_reprocessa(cliente):
    assert cliente.post("/api/canhotos/1/reprocessar").status_code == 409
    assert cliente.get("/api/canhotos/1/imagem").status_code == 404
