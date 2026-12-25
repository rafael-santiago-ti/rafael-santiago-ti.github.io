// Visor da lista de sistemas: mostra a tela do projeto em foco.
const sistemas = [...document.querySelectorAll(".sistema")];

function mostrar(item) {
  if (item.classList.contains("atual")) return;
  sistemas.forEach((s) => s.classList.toggle("atual", s === item));
  const telas = document.querySelectorAll(".visor-tela");
  telas.forEach((t) => {
    t.classList.toggle("saindo", t.classList.contains("ativo"));
    t.classList.remove("ativo");
  });
  const nova = document.querySelector(`[data-tela="${item.dataset.visor}"]`);
  nova.classList.remove("saindo");
  nova.classList.add("ativo");
}

if (sistemas.length) {
  sistemas[0].classList.add("atual");
  const aoRolar = new IntersectionObserver(
    (entradas) => entradas.forEach((e) => e.isIntersecting && mostrar(e.target)),
    { rootMargin: "-38% 0px -60% 0px" }
  );
  sistemas.forEach((s) => {
    aoRolar.observe(s);
    s.addEventListener("pointerenter", () => mostrar(s));
    s.addEventListener("focusin", () => mostrar(s));
  });
}

// Marca no menu (ou no índice da página) a seção que está na tela.
const links = [...document.querySelectorAll(".topo nav a, .indice a")].filter(
  (a) => a.pathname === location.pathname && a.hash
);
const secoes = new IntersectionObserver(
  (entradas) =>
    entradas.forEach((e) => {
      const link = links.find((a) => a.hash === `#${e.target.id}`);
      if (!link) return;
      if (e.isIntersecting) link.setAttribute("aria-current", "true");
      else link.removeAttribute("aria-current");
    }),
  { rootMargin: "-30% 0px -69% 0px" }
);
document.querySelectorAll("[data-secao]").forEach((s) => secoes.observe(s));

// Ampliar as telas. Sem JavaScript, o link abre a imagem direto.
const ampliaveis = document.querySelectorAll(".ampliar");
if (ampliaveis.length) {
  const lupa = document.createElement("dialog");
  lupa.className = "lupa";
  lupa.setAttribute("aria-label", "Imagem ampliada");
  const fechar = document.createElement("button");
  fechar.type = "button";
  fechar.textContent = "Fechar";
  const img = document.createElement("img");
  lupa.append(fechar, img);
  document.body.append(lupa);
  lupa.addEventListener("click", () => lupa.close());
  ampliaveis.forEach((a) =>
    a.addEventListener("click", (e) => {
      if (e.ctrlKey || e.metaKey || e.shiftKey) return;
      e.preventDefault();
      img.src = a.href;
      img.alt = a.querySelector("img").alt;
      lupa.showModal();
    })
  );
}
