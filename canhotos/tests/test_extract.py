from datetime import date

from app.conferencia import alertas, situacao_cobranca
from app.extract import extrair_campos, extrair_data, extrair_nota, extrair_recebedor

CANHOTO_DANFE = """\
RECEBEMOS DE ROTA EXEMPLO DISTRIBUIDORA LTDA. OS PRODUTOS E/OU SERVIÇOS
CONSTANTES DA NOTA FISCAL ELETRÔNICA INDICADA AO LADO
NF-e
Nº 000.001.024
SÉRIE 1
DATA DE RECEBIMENTO        IDENTIFICAÇÃO E ASSINATURA DO RECEBEDOR
14/11/2026                 Ana Paula Moreira
"""


def test_canhoto_no_formato_danfe():
    campos = extrair_campos(CANHOTO_DANFE)
    assert campos.nota_numero == 1024
    assert campos.data_recebimento == "2026-11-14"
    assert campos.recebedor == "Ana Paula Moreira"


# Saída real do Tesseract 5.4 (idioma eng) para exemplos/canhoto_nf1025_antes_da_emissao.png:
# linhas em branco entre os blocos, "SÉRIE 1" no meio e espaço antes do ponto no número.
SAIDA_REAL_TESSERACT = """\
RECEBEMOS DE ROTA EXEMPLO DISTRIBUIDORA LTDA. OS PRODUTOS E/OU SERVIGOS

CONSTANTES DA NOTA FISCAL ELETRONICA INDICADA AO LADO NF-e

x N° 000.001 .025

DATA DE RECEBIMENTO IDENTIFICAGAO E ASSINATURA DO RECEBEDOR

SERIE 1

28/10/2026 Beatriz Nunes
"""


def test_saida_real_do_tesseract():
    campos = extrair_campos(SAIDA_REAL_TESSERACT)
    assert campos.nota_numero == 1025
    assert campos.data_recebimento == "2026-10-28"
    assert campos.recebedor == "Beatriz Nunes"


def test_ocr_le_zero_como_letra_o_na_data():
    assert extrair_data("DATA DE RECEBIMENTO\nO5/12/2026 Marcos Lima") == "2026-12-05"


def test_rotulos_na_mesma_linha_e_nome_em_maiusculas():
    texto = "NF-e N° 1.031 Série 1\nData de recebimento: 02/12/26\nRecebido por: JOÃO CARLOS DA SILVA"
    campos = extrair_campos(texto)
    assert campos.nota_numero == 1031
    assert campos.data_recebimento == "2026-12-02"
    assert campos.recebedor == "João Carlos da Silva"


def test_ocr_le_simbolo_de_numero_como_n2():
    assert extrair_nota("NF-e\nN2 4567\nSERIE 1") == 4567


def test_sem_acentos_e_numero_corrido():
    assert extrair_nota("NOTA FISCAL 000245") == 245


def test_prefere_a_data_depois_de_recebimento():
    texto = "EMISSAO 01/11/2026\nDATA DE RECEBIMENTO 05/11/2026"
    assert extrair_data(texto) == "2026-11-05"


def test_ignora_data_impossivel():
    assert extrair_data("DATA DE RECEBIMENTO 31/02/2026 ou 01/03/2026") == "2026-03-01"


def test_linha_de_rotulo_nao_vira_nome():
    texto = "IDENTIFICACAO E ASSINATURA DO RECEBEDOR\nDATA DE RECEBIMENTO\n"
    assert extrair_recebedor(texto) is None


def test_texto_ilegivel_nao_inventa_campos():
    campos = extrair_campos("~~ ### ilegível ...")
    assert campos.nota_numero is None
    assert campos.data_recebimento is None
    assert campos.recebedor is None


def test_texto_vazio():
    assert extrair_campos("").como_dict() == {
        "nota_numero": None, "data_recebimento": None, "recebedor": None,
    }


# ---------------------------------------------------------------- conferência

NOTA = {"numero": 1024, "emissao": "2026-11-10"}
HOJE = date(2026, 12, 19)


def test_canhoto_completo_sem_alertas():
    canhoto = {"nota_numero": 1024, "data_recebimento": "2026-11-14", "recebedor": "Ana"}
    assert alertas(canhoto, NOTA, HOJE) == []


def test_alertas_de_campos_vazios():
    avisos = alertas({"nota_numero": None, "data_recebimento": None, "recebedor": " "}, None, HOJE)
    assert avisos == [
        "Número da nota não identificado",
        "Data de recebimento não identificada",
        "Recebedor não identificado",
    ]


def test_situacao_de_cobranca_respeita_o_prazo():
    assert situacao_cobranca("2026-12-12", 7, HOJE) == {"dias_desde_emissao": 7, "atrasada": False}
    assert situacao_cobranca("2026-12-11", 7, HOJE) == {"dias_desde_emissao": 8, "atrasada": True}


def test_alertas_de_nota_e_datas():
    assert "Nota não encontrada no cadastro" in alertas(
        {"nota_numero": 9999, "data_recebimento": "2026-11-14", "recebedor": "Ana"}, None, HOJE)
    assert "Recebimento anterior à emissão da nota" in alertas(
        {"nota_numero": 1024, "data_recebimento": "2026-11-01", "recebedor": "Ana"}, NOTA, HOJE)
    assert "Data de recebimento no futuro" in alertas(
        {"nota_numero": 1024, "data_recebimento": "2027-01-05", "recebedor": "Ana"}, NOTA, HOJE)
