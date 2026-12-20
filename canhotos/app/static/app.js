"use strict";

// Todo texto vindo da API entra na página por textContent, nunca por innerHTML.

const estado = { filtro: "", canhotos: [], selecionado: null };
const $ = (id) => document.getElementById(id);

const NOMES_SITUACAO = { pendente: "Pendente", conferido: "Conferido", divergente: "Divergente" };
const NOMES_OCR = {
  lido: "lido por OCR",
  sem_ocr: "OCR indisponível no envio",
  falhou: "OCR falhou",
  demo: "exemplo sem imagem",
};

// ---------------------------------------------------------------- utilidades

async function api(caminho, opcoes = {}) {
  const resposta = await fetch(caminho, opcoes);
  if (!resposta.ok) {
    let mensagem = `Erro ${resposta.status}`;
    try {
      const corpo = await resposta.json();
      if (typeof corpo.detail === "string") mensagem = corpo.detail;
      else if (Array.isArray(corpo.detail)) mensagem = corpo.detail.map((d) => d.msg).join("; ");
    } catch { /* corpo não era JSON */ }
    throw new Error(mensagem);
  }
  return resposta.status === 204 ? null : resposta.json();
}

function el(tag, propriedades = {}, ...filhos) {
  const elemento = document.createElement(tag);
  Object.assign(elemento, propriedades);
  elemento.append(...filhos);
  return elemento;
}

const formatarData = (iso) => (iso ? iso.split("-").reverse().join("/") : "—");
const formatarNota = (n) => (n == null ? "—" : n.toLocaleString("pt-BR"));
const formatarMoeda = (v) => v.toLocaleString("pt-BR", { style: "currency", currency: "BRL" });

function mostrarMensagem(alvo, texto, erro = false) {
  alvo.textContent = texto;
  alvo.classList.toggle("erro", erro);
}

// ---------------------------------------------------------------- status do OCR

async function carregarStatus() {
  const selo = $("ocr-status");
  try {
    const { empresa, ocr } = await api("/api/status");
    $("empresa").textContent = `${empresa} · dados fictícios`;
    if (ocr.disponivel) {
      selo.textContent = `OCR ativo · Tesseract ${ocr.versao} · idioma ${ocr.idioma}`;
      selo.className = "selo ok";
    } else {
      selo.textContent = `OCR desligado: ${ocr.motivo}. Os campos podem ser digitados.`;
      selo.className = "selo aviso";
    }
  } catch (erro) {
    selo.textContent = `Servidor indisponível: ${erro.message}`;
    selo.className = "selo ruim";
  }
}

// ---------------------------------------------------------------- lista

async function carregarLista() {
  estado.canhotos = await api("/api/canhotos");
  desenharLista();
  desenharDetalhe();
}

// ---------------------------------------------------------------- cobrança

async function carregarCobranca() {
  const { prazo_dias, atrasadas, notas } = await api("/api/cobranca");
  $("cobranca-resumo").textContent =
    `${notas.length} sem canhoto · ${atrasadas} atrasada(s) · prazo de ${prazo_dias} dias após a emissão`;
  $("cobranca-linhas").replaceChildren(...notas.map((n) => el("tr", {},
    el("td", { textContent: formatarNota(n.numero) }),
    el("td", { textContent: n.cliente }),
    el("td", { textContent: n.cidade }),
    el("td", { textContent: formatarData(n.emissao) }),
    el("td", { textContent: n.dias_desde_emissao }),
    el("td", {}, el("span", {
      className: `etiqueta ${n.atrasada ? "divergente" : "conferido"}`,
      textContent: n.atrasada ? "Atrasada" : "No prazo",
    })),
  )));
  $("cobranca-vazia").hidden = notas.length > 0;
}

const atualizarCobranca = () => carregarCobranca().catch(() => { /* o cartão fica como estava */ });

function desenharLista() {
  for (const botao of $("filtros").querySelectorAll("button")) {
    const situacao = botao.dataset.status;
    const total = estado.canhotos.filter((c) => !situacao || c.status === situacao).length;
    botao.querySelector(".contagem").textContent = total;
    botao.classList.toggle("ativo", situacao === estado.filtro);
  }

  const visiveis = estado.canhotos.filter((c) => !estado.filtro || c.status === estado.filtro);
  const corpo = $("linhas");
  corpo.replaceChildren(...visiveis.map(linhaDaTabela));
  $("lista-vazia").hidden = visiveis.length > 0;
}

function linhaDaTabela(c) {
  const situacao = el("td", {},
    el("span", { className: `etiqueta ${c.status}`, textContent: NOMES_SITUACAO[c.status] }));
  if (c.alertas.length) {
    situacao.append(el("span", {
      className: "qtd-alertas",
      textContent: `⚠ ${c.alertas.length}`,
      title: c.alertas.join("\n"),
    }));
  }
  const tr = el("tr", { tabIndex: 0 },
    el("td", { textContent: c.id }),
    el("td", { textContent: formatarNota(c.nota_numero) }),
    el("td", { textContent: c.nota ? c.nota.cliente : "—" }),
    el("td", { textContent: formatarData(c.data_recebimento) }),
    el("td", { textContent: c.recebedor || "—" }),
    situacao,
  );
  tr.classList.toggle("selecionada", c.id === estado.selecionado);
  tr.addEventListener("click", () => selecionar(c.id));
  tr.addEventListener("keydown", (e) => { if (e.key === "Enter") selecionar(c.id); });
  return tr;
}

function selecionar(id) {
  estado.selecionado = id;
  mostrarMensagem($("d-msg"), "");
  desenharLista();
  desenharDetalhe();
}

function substituir(canhoto) {
  const i = estado.canhotos.findIndex((c) => c.id === canhoto.id);
  if (i >= 0) estado.canhotos[i] = canhoto;
  else estado.canhotos.unshift(canhoto);
  desenharLista();
  desenharDetalhe();
}

// ---------------------------------------------------------------- detalhe

function desenharDetalhe() {
  const c = estado.canhotos.find((x) => x.id === estado.selecionado);
  $("detalhe").hidden = !c;
  $("detalhe-vazio").hidden = Boolean(c);
  if (!c) return;

  $("d-titulo").textContent = `Canhoto #${c.id} · ${NOMES_SITUACAO[c.status]}`;
  const enviado = c.enviado_em.replace("T", " ").slice(0, 16);
  $("d-origem").textContent =
    `${c.nome_original || "sem arquivo"} · enviado em ${enviado} · ${NOMES_OCR[c.ocr_status]}`;

  const caixaImagem = $("d-imagem");
  if (c.tem_imagem) {
    const endereco = `/api/canhotos/${c.id}/imagem`;
    caixaImagem.replaceChildren(el("a", { href: endereco, target: "_blank", rel: "noopener" },
      el("img", { src: endereco, alt: `Foto do canhoto ${c.id}` })));
  } else {
    caixaImagem.replaceChildren(el("p", { className: "vazio", textContent: "Sem imagem (exemplo)" }));
  }

  $("d-alertas").replaceChildren(...(c.alertas.length
    ? c.alertas.map((a) => el("li", { textContent: a }))
    : [el("li", { className: "sem-alerta", textContent: "Nenhum alerta: os dados batem com o cadastro." })]));

  $("d-nota").textContent = c.nota
    ? `Nota ${formatarNota(c.nota.numero)} série ${c.nota.serie} · ${c.nota.cliente} (${c.nota.cidade}) · ` +
      `emitida em ${formatarData(c.nota.emissao)} · ${formatarMoeda(c.nota.valor)}`
    : "";

  const form = $("d-form");
  form.nota_numero.value = c.nota_numero ?? "";
  form.data_recebimento.value = c.data_recebimento ?? "";
  form.recebedor.value = c.recebedor ?? "";
  form.observacao.value = c.observacao ?? "";
  $("d-reprocessar").disabled = !c.tem_imagem;
  $("d-texto").textContent = c.texto_ocr || "(nenhum texto lido)";
}

function valoresDoFormulario() {
  const form = $("d-form");
  const numero = form.nota_numero.value.trim();
  return {
    nota_numero: numero ? Number(numero) : null,
    data_recebimento: form.data_recebimento.value || null,
    recebedor: form.recebedor.value.trim() || null,
    observacao: form.observacao.value.trim() || null,
  };
}

async function salvar(extra = {}) {
  const corpo = { ...valoresDoFormulario(), ...extra };
  try {
    const atualizado = await api(`/api/canhotos/${estado.selecionado}`, {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(corpo),
    });
    substituir(atualizado);
    atualizarCobranca();
    mostrarMensagem($("d-msg"), "Salvo.");
  } catch (erro) {
    mostrarMensagem($("d-msg"), erro.message, true);
  }
}

$("d-form").addEventListener("submit", (evento) => {
  evento.preventDefault();
  salvar();
});

for (const botao of document.querySelectorAll("[data-situacao]")) {
  botao.addEventListener("click", () => {
    const situacao = botao.dataset.situacao;
    const atual = estado.canhotos.find((c) => c.id === estado.selecionado);
    if (situacao === "conferido" && atual.alertas.length &&
        !confirm(`Este canhoto tem ${atual.alertas.length} alerta(s). Marcar como conferido mesmo assim?`)) {
      return;
    }
    salvar({ status: situacao });
  });
}

$("d-reprocessar").addEventListener("click", async () => {
  if (!confirm("Ler a imagem de novo? Os campos serão substituídos pelo que o OCR encontrar.")) return;
  mostrarMensagem($("d-msg"), "Lendo a imagem…");
  try {
    substituir(await api(`/api/canhotos/${estado.selecionado}/reprocessar`, { method: "POST" }));
    atualizarCobranca();
    mostrarMensagem($("d-msg"), "Imagem lida de novo.");
  } catch (erro) {
    mostrarMensagem($("d-msg"), erro.message, true);
  }
});

$("d-excluir").addEventListener("click", async () => {
  if (!confirm(`Excluir o canhoto #${estado.selecionado} e a imagem dele?`)) return;
  try {
    await api(`/api/canhotos/${estado.selecionado}`, { method: "DELETE" });
    estado.canhotos = estado.canhotos.filter((c) => c.id !== estado.selecionado);
    estado.selecionado = null;
    desenharLista();
    desenharDetalhe();
    atualizarCobranca();
  } catch (erro) {
    mostrarMensagem($("d-msg"), erro.message, true);
  }
});

// ---------------------------------------------------------------- envio

async function enviar(arquivos) {
  const mensagem = $("envio-msg");
  let ultimo = null;
  let falhas = 0;
  for (const [i, arquivo] of [...arquivos].entries()) {
    mostrarMensagem(mensagem, `Lendo ${arquivo.name} (${i + 1} de ${arquivos.length})…`);
    const dados = new FormData();
    dados.append("arquivo", arquivo);
    try {
      ultimo = await api("/api/canhotos", { method: "POST", body: dados });
      estado.canhotos.unshift(ultimo);
    } catch (erro) {
      falhas += 1;
      mostrarMensagem(mensagem, `${arquivo.name}: ${erro.message}`, true);
    }
  }
  if (ultimo) {
    estado.filtro = "";
    selecionar(ultimo.id);
    atualizarCobranca();
  }
  if (!falhas) {
    mostrarMensagem(mensagem, arquivos.length === 1
      ? "Canhoto lançado. Confira os campos ao lado."
      : `${arquivos.length} canhotos lançados.`);
  }
}

$("arquivo").addEventListener("change", (evento) => {
  if (evento.target.files.length) enviar(evento.target.files);
  evento.target.value = "";
});

const areaSoltar = $("soltar");
for (const tipo of ["dragenter", "dragover"]) {
  areaSoltar.addEventListener(tipo, (e) => { e.preventDefault(); areaSoltar.classList.add("arrastando"); });
}
for (const tipo of ["dragleave", "drop"]) {
  areaSoltar.addEventListener(tipo, () => areaSoltar.classList.remove("arrastando"));
}
areaSoltar.addEventListener("drop", (e) => {
  e.preventDefault();
  if (e.dataTransfer.files.length) enviar(e.dataTransfer.files);
});

$("filtros").addEventListener("click", (evento) => {
  const botao = evento.target.closest("button");
  if (!botao) return;
  estado.filtro = botao.dataset.status;
  desenharLista();
});

// ---------------------------------------------------------------- início

// O endereço pode abrir a tela já filtrada e com um canhoto aberto:
// /?filtro=pendente&canhoto=4 (útil para mandar o link de um canhoto a alguém).
function lerEndereco() {
  const parametros = new URLSearchParams(location.search);
  const filtro = parametros.get("filtro");
  if (filtro in NOMES_SITUACAO) estado.filtro = filtro;
  const id = Number(parametros.get("canhoto"));
  if (Number.isInteger(id) && id > 0) estado.selecionado = id;
}

lerEndereco();
carregarStatus();
carregarLista().catch((erro) => mostrarMensagem($("envio-msg"), erro.message, true));
atualizarCobranca();
