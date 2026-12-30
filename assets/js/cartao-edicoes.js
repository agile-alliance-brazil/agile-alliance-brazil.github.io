/*
 * Cartão "Ver todas as edições".
 *
 * Aparece no canto inferior esquerdo das páginas das edições (/2010/ a /2026/) e leva de
 * volta ao site principal. Cada página de edição carrega este arquivo com uma linha
 * (<script src="/assets/js/cartao-edicoes.js" defer></script>), posta pelo
 * .github/scripts/cartao_edicoes.py. Texto, cores e posição mudam só aqui.
 *
 * O cartão fica num shadow DOM, para o CSS de cada edição não mexer nele nem ele no site.
 */
(function () {
  "use strict";

  var NOME = "ab-cartao-edicoes";
  var achado = /^\/(20\d\d)(?:\/|$)/.exec(location.pathname);
  if (!achado) return;
  try {
    if (window.top !== window.self) return;
  } catch (erro) {
    return;
  }

  var ano = achado[1];
  var ingles = /^\/20\d\d\/en(?:\/|$)/.test(location.pathname);
  var linha1 = ingles ? ano + " edition" : "Edição de " + ano;
  var linha2 = ingles ? "See all editions" : "Ver todas as edições";

  var ESTILO =
    ":host{all:initial}" +
    "a{display:inline-flex;align-items:center;gap:12px;height:56px;box-sizing:border-box;" +
    "padding:0 12px 0 14px;border-radius:14px;background:#fff;color:#172b34;text-decoration:none;" +
    'font:400 14px/18px "AB Instrument Sans",system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;' +
    "box-shadow:0 0 0 1px rgba(23,43,52,.14),0 8px 22px rgba(10,22,28,.18);" +
    "-webkit-tap-highlight-color:transparent;transition:box-shadow .15s ease}" +
    "a:hover{box-shadow:0 0 0 2px #44ad4b,0 8px 22px rgba(10,22,28,.18)}" +
    "a:focus-visible{outline:3px solid #ffa506;outline-offset:3px}" +
    "img{display:block;width:72px;height:30px;border:0}" +
    ".fio{width:1px;height:30px;background:#dde5e1}" +
    ".texto{display:flex;flex-direction:column;gap:1px}" +
    ".ano{font-size:12px;line-height:16px;color:#4d626c;white-space:nowrap}" +
    ".acao{font-size:14px;line-height:18px;font-weight:600;white-space:nowrap}" +
    "svg{flex:none}" +
    "@media (prefers-reduced-motion:reduce){a{transition:none}}" +
    "@media print{a{display:none}}";

  function montar() {
    if (!document.body || document.querySelector(NOME)) return;
    var cartao = document.createElement(NOME);
    if (!cartao.attachShadow) return;

    var fonte = document.createElement("style");
    fonte.textContent =
      '@font-face{font-family:"AB Instrument Sans";' +
      'src:url("/assets/fonts/instrument-sans-latin.woff2") format("woff2");' +
      "font-weight:400 700;font-style:normal;font-display:swap}";
    document.head.appendChild(fonte);

    var lugar = cartao.style;
    lugar.setProperty("position", "fixed", "important");
    lugar.setProperty("left", "clamp(12px, 2.2vw, 16px)", "important");
    lugar.setProperty("bottom", "clamp(12px, 2.2vw, 16px)", "important");
    lugar.setProperty("top", "auto", "important");
    lugar.setProperty("right", "auto", "important");
    lugar.setProperty("z-index", "2147483000", "important");
    lugar.setProperty("margin", "0", "important");
    lugar.setProperty("padding", "0", "important");

    var link = document.createElement("a");
    link.href = "/";
    link.setAttribute("aria-label", "Agile Brazil. " + linha1 + ". " + linha2);
    link.innerHTML =
      '<img src="/assets/img/logo-agile-brazil-pequeno.png" alt="" width="72" height="30">' +
      '<span class="fio"></span>' +
      '<span class="texto"><span class="ano"></span><span class="acao"></span></span>' +
      '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#147332" stroke-width="2.2" ' +
      'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 6l6 6-6 6"/></svg>';
    link.querySelector(".ano").textContent = linha1;
    link.querySelector(".acao").textContent = linha2;

    var estilo = document.createElement("style");
    estilo.textContent = ESTILO;
    var raiz = cartao.attachShadow({ mode: "open" });
    raiz.appendChild(estilo);
    raiz.appendChild(link);
    document.body.appendChild(cartao);
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", montar);
  } else {
    montar();
  }
})();
