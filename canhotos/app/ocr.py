"""Leitura de texto da imagem com Tesseract.

O OCR é opcional: se o pacote pytesseract ou o programa Tesseract não
estiverem instalados, `ler_texto` devolve None e o canhoto entra para
digitação manual. O motivo aparece na tela (rota /api/status).
"""
from __future__ import annotations

import os
import shutil
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageFilter, ImageOps

_CAMINHOS_WINDOWS = [
    Path(r"C:\Program Files\Tesseract-OCR\tesseract.exe"),
    Path(r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe"),
]

LARGURA_MINIMA = 1600  # Tesseract lê melhor letras com ~30 px de altura


def _localizar_tesseract() -> str | None:
    definido = os.environ.get("TESSERACT_CMD")
    if definido and Path(definido).is_file():
        return definido
    no_path = shutil.which("tesseract")
    if no_path:
        return no_path
    for caminho in _CAMINHOS_WINDOWS:
        if caminho.is_file():
            return str(caminho)
    return None


@lru_cache(maxsize=1)
def status() -> dict:
    """Diz se o OCR está disponível. Calculado uma vez por execução do servidor."""
    try:
        import pytesseract
    except ImportError:
        return {"disponivel": False, "idioma": None, "versao": None,
                "motivo": "pacote pytesseract não instalado"}

    comando = _localizar_tesseract()
    if not comando:
        return {"disponivel": False, "idioma": None, "versao": None,
                "motivo": "Tesseract não encontrado (instale ou defina TESSERACT_CMD)"}

    pytesseract.pytesseract.tesseract_cmd = comando
    try:
        idiomas = set(pytesseract.get_languages(config=""))
        versao = str(pytesseract.get_tesseract_version())
    except Exception as erro:  # programa presente mas quebrado
        return {"disponivel": False, "idioma": None, "versao": None,
                "motivo": f"Tesseract não respondeu: {erro}"}

    idioma = "por" if "por" in idiomas else "eng"
    return {"disponivel": True, "idioma": idioma, "versao": versao, "motivo": None}


def preparar(imagem: Image.Image) -> Image.Image:
    """Ajustes simples que ajudam em foto de celular: rotação, cinza, tamanho e contraste."""
    imagem = ImageOps.exif_transpose(imagem)
    imagem = imagem.convert("L")
    if imagem.width < LARGURA_MINIMA:
        fator = LARGURA_MINIMA / imagem.width
        imagem = imagem.resize(
            (round(imagem.width * fator), round(imagem.height * fator)), Image.LANCZOS
        )
    imagem = ImageOps.autocontrast(imagem, cutoff=1)
    return imagem.filter(ImageFilter.SHARPEN)


def ler_texto(caminho: Path) -> str | None:
    """Texto da imagem, ou None se o OCR não estiver disponível."""
    situacao = status()
    if not situacao["disponivel"]:
        return None
    import pytesseract

    with Image.open(caminho) as imagem:
        pronta = preparar(imagem)
    return pytesseract.image_to_string(pronta, lang=situacao["idioma"])
