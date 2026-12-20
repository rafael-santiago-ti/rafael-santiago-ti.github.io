"""Gera imagens de canhotos fictícios em exemplos/ para testar o envio.

Uso (na raiz do projeto, com o ambiente virtual ativo):
    python scripts/gerar_exemplos.py

Os casos cobrem o caminho feliz e os alertas da conferência: nota que não
existe no cadastro e recebimento anterior à emissão.
"""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

EMPRESA = "ROTA EXEMPLO DISTRIBUIDORA LTDA."
PASTA = Path(__file__).resolve().parent.parent / "exemplos"

# (nota, data de recebimento, recebedor, nome do arquivo)
CASOS = [
    (1024, "14/11/2026", "Ana Paula Moreira", "canhoto_nf1024_ok.png"),
    (1027, "20/11/2026", "Ricardo Tavares", "canhoto_nf1027_ok.png"),
    (1030, "03/12/2026", "Juliana Prado", "canhoto_nf1030_ok.png"),
    (4321, "05/12/2026", "Marcos Lima", "canhoto_nf4321_nota_inexistente.png"),
    (1025, "28/10/2026", "Beatriz Nunes", "canhoto_nf1025_antes_da_emissao.png"),
]


def _fonte(nomes: list[str], tamanho: int) -> ImageFont.ImageFont:
    for nome in nomes:
        try:
            return ImageFont.truetype(nome, tamanho)
        except OSError:
            continue
    return ImageFont.load_default(size=tamanho)


def _numero_formatado(numero: int) -> str:
    texto = f"{numero:09d}"
    return f"{texto[0:3]}.{texto[3:6]}.{texto[6:9]}"


def desenhar(numero: int, data: str, recebedor: str) -> Image.Image:
    largura, altura = 1700, 380
    imagem = Image.new("RGB", (largura, altura), "white")
    d = ImageDraw.Draw(imagem)

    impressa = _fonte(["arial.ttf", "DejaVuSans.ttf", "LiberationSans-Regular.ttf"], 24)
    impressa_negrito = _fonte(["arialbd.ttf", "DejaVuSans-Bold.ttf"], 30)
    manuscrita = _fonte(["segoepr.ttf", "comic.ttf", "DejaVuSans-Oblique.ttf"], 40)

    preto = (25, 25, 25)
    caneta = (20, 40, 120)
    divisa = 1330  # onde começa a caixa do número da NF-e

    d.rectangle((10, 10, largura - 10, altura - 10), outline=preto, width=3)
    d.line((divisa, 10, divisa, altura - 10), fill=preto, width=3)
    d.line((10, 150, divisa, 150), fill=preto, width=3)
    d.line((420, 150, 420, altura - 10), fill=preto, width=3)

    d.text((30, 30), f"RECEBEMOS DE {EMPRESA} OS PRODUTOS E/OU SERVIÇOS",
           font=impressa, fill=preto)
    d.text((30, 70), "CONSTANTES DA NOTA FISCAL ELETRÔNICA INDICADA AO LADO",
           font=impressa, fill=preto)

    d.text((divisa + 40, 60), "NF-e", font=impressa_negrito, fill=preto)
    d.text((divisa + 40, 140), f"Nº {_numero_formatado(numero)}", font=impressa_negrito, fill=preto)
    d.text((divisa + 40, 220), "SÉRIE 1", font=impressa_negrito, fill=preto)

    d.text((30, 165), "DATA DE RECEBIMENTO", font=impressa, fill=preto)
    d.text((440, 165), "IDENTIFICAÇÃO E ASSINATURA DO RECEBEDOR", font=impressa, fill=preto)
    d.text((50, 240), data, font=manuscrita, fill=caneta)
    d.text((470, 240), recebedor, font=manuscrita, fill=caneta)

    # Simula uma foto: papel levemente girado sobre um fundo cinza.
    foto = Image.new("RGB", (largura + 120, altura + 120), (205, 203, 198))
    foto.paste(imagem, (60, 60))
    return foto.rotate(0.8, resample=Image.BICUBIC, fillcolor=(205, 203, 198))


def main() -> None:
    PASTA.mkdir(exist_ok=True)
    for numero, data, recebedor, arquivo in CASOS:
        desenhar(numero, data, recebedor).save(PASTA / arquivo)
        print(f"gerado: exemplos/{arquivo}")


if __name__ == "__main__":
    main()
