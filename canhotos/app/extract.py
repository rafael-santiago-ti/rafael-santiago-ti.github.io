"""Extrai número da nota, data de recebimento e recebedor do texto de um canhoto.

Texto de OCR sobre foto de canhoto vem com erros (acentos trocados, "Nº" lido
como "N2", colunas misturadas). As regras aqui são tolerantes, e cada campo
pode voltar vazio: quem confere completa na tela. Nada aqui depende do OCR,
então dá para testar só com texto.
"""
from __future__ import annotations

import re
import unicodedata
from dataclasses import asdict, dataclass
from datetime import date


@dataclass
class Campos:
    nota_numero: int | None = None
    data_recebimento: str | None = None  # AAAA-MM-DD
    recebedor: str | None = None

    def como_dict(self) -> dict:
        return asdict(self)


def normalizar(texto: str) -> str:
    """Maiúsculas e sem acento, para achar rótulos mesmo quando o OCR erra o acento."""
    decomposto = unicodedata.normalize("NFKD", texto)
    return "".join(c for c in decomposto if not unicodedata.combining(c)).upper()


# ---------------------------------------------------------------- número da nota

# "000.001.024", "1.024", "1024": milhar com ponto ou espaço, ou dígitos corridos.
# O OCR às vezes põe espaço junto do ponto ("000.001 .025"), por isso o " ?".
_NUMERO = r"(\d{1,3}(?: ?\. ?\d{3}| \d{3}){1,2}|\d{1,9})"

_RE_NOTA = [
    # "NF-e Nº 000.001.024", "Nota fiscal 1024" (rótulo e número na mesma linha)
    re.compile(r"\b(?:NF-?E|NFE|NOTA\s+FISCAL|NF)\b[^\d\n]{0,25}?" + _NUMERO),
    # "Nº 000.001.024", "Número: 1024" (no DANFE o "NF-e" costuma ficar na linha de cima)
    re.compile(r"\bN(?:O|R|UMERO)\b\.?\s*:?\s*" + _NUMERO),
]


def _corrigir_simbolo_numero(texto: str) -> str:
    # OCR costuma ler "Nº" como "N°" ou "N2"; tudo vira "NO".
    return re.sub(r"\bN\s*°|\bN2(?=\s*\d)", "NO", texto)


def extrair_nota(texto: str) -> int | None:
    norm = _corrigir_simbolo_numero(normalizar(texto))
    for regra in _RE_NOTA:
        for achado in regra.finditer(norm):
            numero = int(re.sub(r"\D", "", achado.group(1)))
            if 0 < numero <= 999_999_999:
                return numero
    return None


# ---------------------------------------------------------------- data

_RE_DATA = re.compile(
    r"(?<!\d)(\d{1,2})\s?[/.\-]\s?(\d{1,2})\s?[/.\-]\s?(\d{4}|\d{2})(?!\d)"
)


def _datas_validas(texto: str):
    for achado in _RE_DATA.finditer(texto):
        dia, mes, ano = (int(g) for g in achado.groups())
        if ano < 100:
            ano += 2000
        if not 2000 <= ano <= 2100:
            continue
        try:
            yield date(ano, mes, dia)
        except ValueError:  # 31/02, 15/13...
            continue


def extrair_data(texto: str) -> str | None:
    """Prefere a primeira data depois de "RECEBIMENTO"; senão, a primeira data válida."""
    norm = normalizar(texto)
    posicao = norm.find("RECEBIMENTO")
    if posicao >= 0:
        for encontrada in _datas_validas(norm[posicao:]):
            return encontrada.isoformat()
    for encontrada in _datas_validas(norm):
        return encontrada.isoformat()
    return None


# ---------------------------------------------------------------- recebedor

_RE_ROTULO_RECEBEDOR = re.compile(r"RECEBEDOR|RECEBIDO\s+POR|\bNOME\b")
_RE_PALAVRA_DE_ROTULO = re.compile(
    r"\b(DATA|RECEBIMENTO|ASSINATURA|IDENTIFICACAO|RECEBEDOR|RECEBEMOS|NOTA|FISCAL"
    r"|SERIE|NF-?E|NOME|DOCUMENTO|RG|CPF)\b"
)
_PARTICULAS = {"da", "de", "do", "das", "dos", "e"}


def _formatar_nome(nome: str) -> str:
    if not nome.isupper():
        return nome
    palavras = nome.lower().split()
    return " ".join(p if p in _PARTICULAS and i > 0 else p.capitalize()
                    for i, p in enumerate(palavras))


def _limpar_nome(candidato: str) -> str | None:
    if _RE_PALAVRA_DE_ROTULO.search(normalizar(candidato)):
        return None  # é outra linha de rótulo, não um nome
    sem_datas = _RE_DATA.sub(" ", candidato)
    so_letras = re.sub(r"[^A-Za-zÀ-ÿ.' ]", " ", sem_datas)
    palavras = [p for p in so_letras.split() if len(p.strip(".")) > 1 or p.lower() == "e"]
    nome = " ".join(palavras).strip(" .'")
    if sum(c.isalpha() for c in nome) < 3 or len(nome) > 60:
        return None
    return _formatar_nome(nome)


def extrair_recebedor(texto: str) -> str | None:
    """Procura o rótulo do recebedor e lê o nome no resto da linha ou nas linhas seguintes."""
    linhas = texto.splitlines()
    for i, linha in enumerate(linhas):
        norm = normalizar(linha)
        rotulo = _RE_ROTULO_RECEBEDOR.search(norm)
        if not rotulo:
            continue
        # A normalização quase sempre mantém o tamanho da linha; se não manteve,
        # usa a versão normalizada (perde acentos, mas não corta o nome no lugar errado).
        base = linha if len(norm) == len(linha) else norm
        candidatos = [base[rotulo.end():].lstrip(" :-|")]
        # O OCR intercala linhas em branco e linhas de outras caixas (ex.: "SÉRIE 1"),
        # então olha as próximas 3 linhas com conteúdo, por mais brancos que haja.
        candidatos += [l for l in linhas[i + 1:] if l.strip()][:3]
        for candidato in candidatos:
            nome = _limpar_nome(candidato)
            if nome:
                return nome
    return None


def extrair_campos(texto: str) -> Campos:
    if not texto or not texto.strip():
        return Campos()
    return Campos(
        nota_numero=extrair_nota(texto),
        data_recebimento=extrair_data(texto),
        recebedor=extrair_recebedor(texto),
    )
