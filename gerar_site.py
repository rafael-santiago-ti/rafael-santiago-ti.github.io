"""Gera as páginas HTML do portfólio a partir dos README.md.

Os README são a única fonte do conteúdo: edite o texto neles e rode

    python gerar_site.py

Só usa a biblioteca padrão do Python. O visual fica em assets/.
"""

import html
import re
import struct
import unicodedata
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
SITE = "https://rafael-santiago-ti.github.io/"
GITHUB = "https://github.com/rafael-santiago-ti"
AUTOR = "Rafael Santiago"

# Trecho do resultado que ganha destaque na lista da página inicial.
DESTAQUES = {
    "01-central-do-cliente": "sem pedir reenvio à retaguarda",
    "02-propostas-comerciais": "Nenhum preço entra no ERP sem aprovação",
    "03-liberacao-de-precos": "de 30 s para menos de 1 s",
    "04-carteira-de-clientes": "de 95 ms para 22 ms",
    "05-portais-de-bi": "mais de 90% das licenças de Power BI cortadas",
    "06-monitor-de-infraestrutura": "2 discos acima de 90% no primeiro ciclo",
    "07-estoque-de-recapados": "17 blocos de 10 vagas",
    "08-portal-corporativo-de-ti": "19 sistemas documentados num lugar só",
    "09-migracao-de-email": "Custo de e-mail 54% menor",
    "10-economias-em-ti": "custo anual 73% menor",
}
# Projetos sem tela: o visor mostra o resultado em texto.
PLACAS = {
    "09-migracao-de-email": ("54% menor", "Custo de e-mail"),
    "10-economias-em-ti": ("73% menor", "Custo anual do antivírus"),
}

SETA = ('<svg class="seta" viewBox="0 0 20 20" width="20" height="20" fill="none" '
        'stroke="currentColor" stroke-width="1.6" stroke-linecap="round" '
        'stroke-linejoin="round" aria-hidden="true"><path d="M4 10h12M11 5l5 5-5 5"/></svg>')


# ---------- Markdown (só o que os README usam) ----------

def slug(texto):
    limpo = unicodedata.normalize("NFKD", re.sub(r"<[^>]+>", "", texto))
    limpo = limpo.encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", limpo).strip("-")


def destino(url):
    return re.sub(r"README\.md$", "", url)


def tamanho_png(caminho):
    return struct.unpack(">II", caminho.read_bytes()[16:24])


def imagem(alt, src, base, extra='loading="lazy" decoding="async"'):
    larg, alt_px = tamanho_png(base / src)
    return (f'<img src="{html.escape(src)}" alt="{html.escape(alt)}" '
            f'width="{larg}" height="{alt_px}" {extra}>')


def inline(texto, base):
    guardados = []

    def guardar(trecho):
        guardados.append(trecho)
        return f"\x00{len(guardados) - 1}\x00"

    def link(m):
        url, rotulo = destino(m[2]), m[1]
        return guardar(f'<a href="{html.escape(url)}">') + rotulo + guardar("</a>")

    texto = re.sub(r"`([^`]+)`", lambda m: guardar(f"<code>{html.escape(m[1])}</code>"), texto)
    texto = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)",
                   lambda m: guardar(imagem(m[1], m[2], base)), texto)
    texto = re.sub(r"<(https?://[^>]+)>",
                   lambda m: guardar(f'<a href="{html.escape(m[1])}">{html.escape(m[1])}</a>'), texto)
    texto = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", link, texto)
    texto = html.escape(texto, quote=False)
    texto = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", texto, flags=re.S)
    texto = re.sub(r"\*(.+?)\*", r"<em>\1</em>", texto, flags=re.S)
    while "\x00" in texto:
        texto = re.sub(r"\x00(\d+)\x00", lambda m: guardados[int(m[1])], texto)
    return texto


def celulas(linha):
    return [c.strip() for c in linha.strip().strip("|").split("|")]


ITEM = re.compile(r"^(\s*)([-*]|\d+\.)\s+(.*)$")


def lista(linhas, base):
    ordenada = linhas[0].lstrip()[0].isdigit()
    itens = []
    for linha in linhas:
        m = ITEM.match(linha)
        if m and not m[1]:
            itens.append((len(m[2]) + 1, [m[3]]))
        else:
            recuo = itens[-1][0]
            itens[-1][1].append(linha[recuo:] if not linha[:recuo].strip() else linha.lstrip())
    marca = "ol" if ordenada else "ul"
    corpo = ""
    for _, conteudo in itens:
        miolo = markdown("\n".join(conteudo), base)
        corpo += "<li>" + re.sub(r"^<p>(.*?)</p>", r"\1", miolo, count=1, flags=re.S) + "</li>\n"
    return f"<{marca}>\n{corpo}</{marca}>"


def markdown(texto, base):
    linhas, saida, i = texto.split("\n"), [], 0
    while i < len(linhas):
        linha = linhas[i]
        if not linha.strip():
            i += 1
        elif linha.startswith("```"):
            fim = i + 1
            while not linhas[fim].startswith("```"):
                fim += 1
            codigo = html.escape("\n".join(linhas[i + 1:fim]))
            saida.append(f'<pre tabindex="0"><code>{codigo}</code></pre>')
            i = fim + 1
        elif m := re.match(r"(#{2,4}) (.+)", linha):
            n, titulo = len(m[1]), inline(m[2], base)
            saida.append(f'<h{n} id="{slug(titulo)}">{titulo}</h{n}>')
            i += 1
        elif linha.startswith("|"):
            fim = i
            while fim < len(linhas) and linhas[fim].startswith("|"):
                fim += 1
            cab = celulas(linhas[i])
            topo = "".join(f'<th scope="col">{inline(c, base)}</th>' for c in cab)
            corpo = "".join(
                "<tr>" + "".join(f'<td data-rotulo="{html.escape(r)}">{inline(c, base)}</td>'
                                 for r, c in zip(cab, celulas(x))) + "</tr>\n"
                for x in linhas[i + 2:fim])
            saida.append(f'<table>\n<thead><tr>{topo}</tr></thead>\n<tbody>\n{corpo}</tbody>\n</table>')
            i = fim
        elif linha.startswith(">"):
            fim = i
            while fim < len(linhas) and linhas[fim].startswith(">"):
                fim += 1
            miolo = "\n".join(x[1:].removeprefix(" ") for x in linhas[i:fim])
            saida.append(f"<blockquote>{markdown(miolo, base)}</blockquote>")
            i = fim
        elif ITEM.match(linha):
            fim = i + 1
            while fim < len(linhas) and (linhas[fim].startswith(" ") or ITEM.match(linhas[fim])):
                fim += 1
            saida.append(lista(linhas[i:fim], base))
            i = fim
        else:
            fim = i + 1
            while (fim < len(linhas) and linhas[fim].strip()
                   and not re.match(r"```|#{2,4} |\||>", linhas[fim]) and not ITEM.match(linhas[fim])):
                fim += 1
            saida.append(f"<p>{inline(chr(10).join(linhas[i:fim]), base)}</p>")
            i = fim
    return "\n".join(saida)


def ler(caminho):
    """Devolve (título, abertura, [(título da seção, corpo)]) de um README."""
    texto = caminho.read_text(encoding="utf-8-sig").replace("\r\n", "\n")
    partes = re.split(r"^## (.+)$", texto, flags=re.M)
    titulo, _, abertura = partes[0].strip().partition("\n")
    secoes = [(t.strip(), c.strip()) for t, c in zip(partes[1::2], partes[2::2])]
    return titulo.removeprefix("# "), abertura.strip(), secoes


# ---------- Páginas ----------

def pagina(titulo, descricao, raiz, url, imagem_og, corpo, classe):
    descricao = html.escape(re.sub(r"\s+", " ", re.sub(r"[*`>]", "", descricao)).strip())
    titulo = html.escape(titulo)
    inicio = raiz or "./"
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{titulo} | {AUTOR}</title>
<meta name="description" content="{descricao}">
<meta name="theme-color" content="#0b3531">
<link rel="canonical" href="{SITE}{url}">
<meta property="og:type" content="website">
<meta property="og:locale" content="pt_BR">
<meta property="og:title" content="{titulo}">
<meta property="og:description" content="{descricao}">
<meta property="og:url" content="{SITE}{url}">
<meta property="og:image" content="{SITE}{imagem_og}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{raiz}assets/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,400..700&family=Hanken+Grotesk:ital,wght@0,400..700;1,400..700&display=swap">
<link rel="stylesheet" href="{raiz}assets/site.css">
<script src="{raiz}assets/site.js" defer></script>
</head>
<body class="{classe}">
<a class="pular" href="#conteudo">Ir para o conteúdo</a>
<header class="topo">
<div class="faixa topo-linha">
<a class="marca" href="{inicio}">{AUTOR}</a>
<nav aria-label="Principal">
<a href="{inicio}#projeto-aberto">Projeto aberto</a>
<a href="{inicio}#sistemas">Sistemas</a>
<a href="{inicio}#outros-sistemas">Outros sistemas</a>
<a href="{inicio}#tecnologias">Tecnologias</a>
</nav>
<a class="botao botao-contorno" href="{GITHUB}">GitHub</a>
</div>
</header>
<main id="conteudo">
{corpo}
</main>
<footer class="rodape">
<div class="faixa rodape-linha">
<p class="rodape-nome">{AUTOR}</p>
<nav aria-label="Rodapé">
<a href="{inicio}#projeto-aberto">Projeto aberto</a>
<a href="{inicio}#sistemas">Sistemas</a>
<a href="{inicio}#outros-sistemas">Outros sistemas</a>
<a href="{inicio}#tecnologias">Tecnologias</a>
</nav>
<p><a href="{GITHUB}">github.com/rafael-santiago-ti</a></p>
<p><a href="#conteudo">Voltar ao topo</a></p>
</div>
</footer>
</body>
</html>
"""


def titulo_partido(titulo):
    """'Nome: complemento' vira título grande + complemento menor."""
    nome, sep, resto = titulo.partition(": ")
    if not sep:
        return html.escape(titulo)
    return (f'<span class="t-nome">{html.escape(nome)}:</span> '
            f'<span class="t-resto">{html.escape(resto)}</span>')


def tela_de(pasta):
    """Primeira imagem do README do projeto: (alt, caminho a partir da raiz)."""
    texto = (RAIZ / pasta / "README.md").read_text(encoding="utf-8-sig")
    m = re.search(r"!\[([^\]]*)\]\(([^)]+)\)", texto)
    return (m[1].replace("\n", " "), f"{pasta}/{m[2]}") if m else None


def linhas_da_tabela(corpo):
    return [celulas(x) for x in corpo.split("\n") if x.startswith("|")][2:]


def link_md(celula):
    m = re.match(r"\[(.+)\]\((.+)\)", celula)
    return m[1], destino(m[2])


def inicio():
    titulo, abertura, secoes = ler(RAIZ / "README.md")
    s = dict(secoes)
    blocos = markdown(abertura, RAIZ).split("\n<p>")
    intro = blocos[0]
    ordem, nota = ("<p>" + blocos[1]).split("\n<blockquote>")
    nota = "<blockquote>" + nota

    nome_aberto, desc_aberto = linhas_da_tabela(s["Projeto aberto, com código e prints"])[0]
    t_aberto, u_aberto = link_md(nome_aberto)
    canhoto = imagem("Canhoto lido pelo OCR, com os campos ao lado da foto",
                     "canhotos/docs/prints/02-canhoto-lido-pelo-ocr.png", RAIZ)

    itens, visor, projetos = "", "", []
    for n, celula, resultado in linhas_da_tabela(s["Sistemas da empresa"]):
        nome, url = link_md(celula)
        pasta = url.strip("/")
        projetos.append((pasta, nome))
        texto = inline(resultado, RAIZ)
        marca = DESTAQUES[pasta]
        if marca not in texto:
            raise SystemExit(f"Destaque não encontrado no README: {pasta}: {marca}")
        texto = texto.replace(marca, f"<strong>{marca}</strong>", 1)
        tela = tela_de(pasta) if pasta not in PLACAS else None
        figura = imagem(tela[0], tela[1], RAIZ) if tela else ""
        itens += f"""<li class="sistema" data-visor="{pasta}">
<span class="sistema-n">{n}</span>
<div>
<h3><a href="{url}">{html.escape(nome)}</a></h3>
<p>{texto}</p>
{figura}
</div>
{SETA}
</li>
"""
        ativo = " ativo" if n == "1" else ""
        if tela:
            visor += (f'<div class="visor-tela{ativo}" data-tela="{pasta}">'
                      f'{imagem("", tela[1], RAIZ)}</div>\n')
        else:
            valor, rotulo = PLACAS[pasta]
            visor += (f'<div class="visor-tela placa{ativo}" data-tela="{pasta}">'
                      f'<p>{rotulo}</p><strong>{valor}</strong></div>\n')

    hero = "".join(
        f'<div class="pilha-tela">{imagem("", src, RAIZ, 'decoding="sync"')}</div>\n'
        for src in ("07-estoque-de-recapados/telas/mapa-do-estoque.png",
                    "03-liberacao-de-precos/telas/liberacao-de-precos.png",
                    "06-monitor-de-infraestrutura/telas/painel.png"))

    corpo = f"""<section class="hero">
<div class="faixa hero-grade">
<div class="hero-texto">
<div class="autor">
<img src="assets/rafael-santiago.jpg" alt="Foto de {AUTOR}" width="480" height="480" fetchpriority="high">
<p>{AUTOR}</p>
</div>
<h1>{titulo_partido(titulo)}</h1>
{intro}
<div class="acoes">
<a class="botao botao-cheio" href="#sistemas">Ver os sistemas {SETA}</a>
<a class="botao botao-contorno" href="#projeto-aberto">Projeto aberto</a>
</div>
</div>
<div class="pilha" aria-hidden="true">
{hero}</div>
</div>
</section>

<section class="faixa abertura" aria-label="Sobre este portfólio">
<div class="abertura-ordem">{ordem}</div>
{nota}
</section>

<section class="faixa aberto" id="projeto-aberto" data-secao>
<h2>Projeto aberto, com código e prints</h2>
<div class="aberto-grade">
<a class="aberto-tela" href="{u_aberto}" tabindex="-1" aria-hidden="true">{canhoto}</a>
<div class="aberto-texto">
<h3><a href="{u_aberto}">{html.escape(t_aberto)}</a></h3>
<p>{inline(desc_aberto, RAIZ)}</p>
<a class="botao botao-escuro" href="{u_aberto}">Abrir o projeto {SETA}</a>
</div>
</div>
</section>

<section class="faixa" id="sistemas" data-secao>
<h2>Sistemas da empresa</h2>
<div class="sistemas-grade">
<ol class="sistemas">
{itens}</ol>
<div class="visor" aria-hidden="true">
<div class="visor-quadro">
{visor}</div>
</div>
</div>
</section>

<section class="campo" id="outros-sistemas" data-secao>
<div class="faixa campo-grade">
<h2>Outros sistemas</h2>
{markdown(s["Outros sistemas"], RAIZ)}
</div>
</section>

<section class="faixa tecnologias" id="tecnologias" data-secao>
<h2>Tecnologias que aparecem em vários projetos</h2>
{markdown(s["Tecnologias que aparecem em vários projetos"], RAIZ)}
</section>"""
    (RAIZ / "index.html").write_text(
        pagina(titulo, blocos[0].replace("<p>", "").replace("</p>", ""), "", "",
               "06-monitor-de-infraestrutura/telas/painel.png", corpo, "inicio"),
        encoding="utf-8", newline="\n")
    return [("canhotos", t_aberto)] + projetos


def projeto(pasta, anterior, proximo):
    base = RAIZ / pasta
    titulo, abertura, secoes = ler(base / "README.md")
    indice = "".join(f'<li><a href="#{slug(t)}">{html.escape(t)}</a></li>\n' for t, _ in secoes)
    corpo = ""
    for t, conteudo in secoes:
        classe = "bloco"
        if t == "Resultado":
            classe += " bloco-resultado"
        elif "![" in conteudo:
            classe += " bloco-tela"
        miolo = markdown(conteudo, base)
        # Imagem sozinha no parágrafo vira figura ampliável.
        miolo = re.sub(r"<p>(<img [^>]+src=\"([^\"]+)\"[^>]*>|<img src=\"([^\"]+)\"[^>]*>)</p>",
                       lambda m: f'<a class="ampliar" href="{m[2] or m[3]}">{m[1]}</a>', miolo)
        corpo += (f'<section class="{classe}" id="{slug(t)}" data-secao>\n'
                  f"<h2>{html.escape(t)}</h2>\n{miolo}\n</section>\n")

    def vizinho(p, rotulo, classe):
        return (f'<a class="{classe}" href="../{p[0]}/"><span>{rotulo}</span>'
                f"<strong>{html.escape(p[1])}</strong></a>")

    tela = tela_de(pasta)
    capa = (f'<div class="capa" aria-hidden="true">'
            f'{imagem("", tela[1].removeprefix(pasta + "/"), base, 'decoding="sync"')}</div>\n') if tela else ""
    conteudo = f"""<section class="hero hero-projeto">
<div class="faixa hero-projeto-grade">
<div>
<a class="voltar" href="../#sistemas">{SETA} Todos os sistemas</a>
<h1>{titulo_partido(titulo)}</h1>
{markdown(abertura, base)}
</div>
{capa}</div>
</section>
<div class="faixa projeto-grade">
<nav class="indice" aria-label="Nesta página">
<ul>
{indice}</ul>
</nav>
<article>
{corpo}</article>
</div>
<nav class="faixa vizinhos" aria-label="Outros projetos">
{vizinho(anterior, "Anterior", "ant")}
{vizinho(proximo, "Próximo", "prox")}
</nav>"""
    descricao = re.sub(r"\s+", " ", secoes[0][1].split("\n\n")[0])
    if descricao.startswith("|"):
        descricao = titulo
    (base / "index.html").write_text(
        pagina(titulo, descricao, "../", f"{pasta}/",
               tela[1] if tela else "06-monitor-de-infraestrutura/telas/painel.png",
               conteudo, "projeto"),
        encoding="utf-8", newline="\n")


def main():
    projetos = inicio()
    for i, (pasta, _) in enumerate(projetos):
        projeto(pasta, projetos[i - 1], projetos[(i + 1) % len(projetos)])
    print(f"{len(projetos) + 1} páginas geradas.")


if __name__ == "__main__":
    main()
