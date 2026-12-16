// Modo Evidencia · Figuras del experimento: cinco gráficos interactivos con D3,
// alimentados por /api/experimentos/* (datos de experimentos/resultados/).
// Cada figura tiene un estado de vista propio (k elegido, series ocultas, umbral, zoom…)
// que comparten la tarjeta y su versión ampliada en el modal.
import { $, $$, C, api, aviso, debounce, esc, estiloEje, miles, mostrarTip, num, ocultarTip, pct, probCandidato } from "./util.js";

const DUR = matchMedia("(prefers-reduced-motion: reduce)").matches ? 0 : 450;
const SERIE = [C.lago, C.quinua, C.totora, C.ichu];          // orden fijo de la paleta «Altiplano»
const AZULES = ["#FFFFFF", "#CFE1EF", "#6FA8D3", "#2E7FB8", "#17324F"]; // misma escala que exp5
const f2 = (v) => num(v, 2);
const fCorto = (v) => String(+(+v).toFixed(3)).replace(".", ",");

const FIGURAS = {
  fig1: {
    titulo: "Fig. 1 · ¿Qué tan bien estima MinHash el índice de Jaccard?",
    sub: "Cada punto es un par de entregas: su similitud real (J) frente a la que estima MinHash (Ĵ). Con más funciones hash (k) los puntos se pegan a la diagonal y la banda teórica del 95 % se estrecha.",
    archivos: ["jaccard_exacto_vs_estimado.csv", "jaccard_resumen_por_k.csv"],
    pintar: pintarFig1,
  },
  fig2: {
    titulo: "Fig. 2 · Curva S de LSH con 128 funciones hash",
    sub: "Probabilidad de que un par llegue a revisión según su similitud s. Arrastra la línea dorada para probar otro umbral y compara tres formas de repartir las 128 funciones en bandas (b) y filas (r).",
    archivos: ["curva_s.csv", "curva_s_corpus.csv"],
    pintar: pintarFig2,
  },
  fig3: {
    titulo: "Fig. 3 · Matriz de similitud del corpus",
    sub: "Cada celda es el Jaccard exacto entre dos entregas. Al reordenar las filas por enlace simple, las familias de copia aparecen como bloques oscuros sobre la diagonal.",
    archivos: ["orden_matriz.csv", "grupos_detectados.csv", "matriz_similitud.json"],
    pintar: pintarFig3,
    exportar: exportarFig3,
  },
  fig4: {
    titulo: "Fig. 4 · Resultados de la hipótesis",
    sub: "¿Recupera LSH al menos el 90 % de las copias revisando pocos pares? Mira cómo baja la recuperación cuando el disfraz es más fuerte y cómo rinde la implementación propia frente a datasketch.",
    archivos: ["recuperacion_por_nivel.csv", "hipotesis_corridas.csv"],
    pintar: pintarFig4,
  },
  fig5: {
    titulo: "Fig. 5 · Escalabilidad y operaciones",
    sub: "El tiempo de una firma MinHash crece en línea recta con k·|S|, y LSH evita casi todas las comparaciones que exige revisar todos los pares.",
    archivos: ["complejidad_minhash.csv", "complejidad_comparaciones.csv"],
    pintar: pintarFig5,
  },
};

const datos = {};            // respuesta de cada endpoint (fig1…fig5, resumen)
const vista = {
  fig1: { k: "64" },
  fig2: { s: 0.8, ocultas: new Set() },
  fig3: { t: { k: 1, x: 0, y: 0 } },   // zoom normalizado al lado del mapa
  fig4: { vista: "nivel" },
  fig5: { ocultas: new Set() },
};
let iniciado = false;
let enModal = null;          // id de la figura ampliada
let sondeo = null;           // temporizador del estado de ejecución
let versionVista = null;     // versión de resultados ya dibujada

// ================================================================== entrada pública
export function iniciarExperimentos() {
  if (iniciado) { repintarTodo(); return; }
  iniciado = true;
  construirTarjetas();
  $("#btn-exp-ejecutar").addEventListener("click", ejecutar);
  $("#exp-modal").addEventListener("click", (ev) => { if (ev.target.id === "exp-modal") cerrarModal(); });
  $("#exp-modal .cerrar").addEventListener("click", cerrarModal);
  cargarTodo();
}

/** Vuelve a dibujar con el tamaño actual (al cambiar el ancho de la ventana). */
export const repintarTodo = debounce(() => Object.keys(FIGURAS).forEach(pintar), 150);

/** Cierra el modal; devuelve true si estaba abierto (para la tecla Esc de main.js). */
export function cerrarModal() {
  if ($("#exp-modal").hidden) return false;
  $("#exp-modal").hidden = true;
  const id = enModal;
  enModal = null;
  $("#exp-modal-cuerpo").innerHTML = "";
  ocultarTip();
  if (id) pintar(id);
  return true;
}

// ================================================================== tarjetas, carga y modal
function construirTarjetas() {
  $("#exp-rejilla").innerHTML = Object.entries(FIGURAS).map(([id, f]) => `
    <article class="exp-tarjeta" data-fig="${id}" aria-labelledby="t-${id}">
      <header class="exp-cab">
        <div><h3 id="t-${id}">${esc(f.titulo)}</h3><p>${esc(f.sub)}</p></div>
        <div class="exp-herr">
          <button class="exp-btn" data-accion="ampliar" title="Ver en grande">⤢ Ampliar</button>
          <div class="menu-export">
            <button class="exp-btn" data-accion="descargar" aria-haspopup="true">↓ Descargar</button>
            <div class="menu" hidden>
              ${f.archivos.map((a) => `<a href="/api/experimentos/archivo/${a}" download>${esc(a)}</a>`).join("")}
              <a data-svg>Gráfico actual (SVG)</a>
            </div>
          </div>
        </div>
      </header>
      <div class="exp-cuerpo">${esqueleto()}</div>
    </article>`).join("");

  $$(".exp-tarjeta").forEach((t) => {
    const id = t.dataset.fig;
    $("[data-accion=ampliar]", t).onclick = () => abrirModal(id);
    const menu = $(".menu", t);
    $("[data-accion=descargar]", t).onclick = (ev) => {
      ev.stopPropagation();
      $$(".exp-tarjeta .menu").forEach((m) => { if (m !== menu) m.hidden = true; });
      menu.hidden = !menu.hidden;
    };
    $("[data-svg]", t).onclick = () => descargarSVG(id, $(".exp-cuerpo", t));
  });
  document.addEventListener("click", () => $$(".exp-tarjeta .menu").forEach((m) => (m.hidden = true)));
}

const esqueleto = () => `<div class="exp-esqueleto" aria-busy="true" aria-label="Cargando gráfico">
  <i style="width:38%"></i><i style="width:24%"></i><b></b></div>`;

function cuerposDe(id) {
  const r = [$(`.exp-tarjeta[data-fig="${id}"] .exp-cuerpo`)];
  if (enModal === id) r.push($("#exp-modal-cuerpo"));
  return r.filter(Boolean);
}

function pintar(id) {
  if (!datos[id]) return;
  for (const c of cuerposDe(id)) {
    if (!c.clientWidth) continue;            // pestaña oculta: se dibuja al volver
    try { FIGURAS[id].pintar(c, datos[id], vista[id]); }
    catch (e) { console.error(e); c.innerHTML = `<p class="exp-error">No se pudo dibujar: ${esc(e.message)}</p>`; }
  }
}

async function cargarTodo() {
  $$(".exp-tarjeta .exp-cuerpo").forEach((c) => (c.innerHTML = esqueleto()));
  $("#exp-kpis").innerHTML = [1, 2, 3, 4].map(() => `<div class="exp-kpi"><div class="exp-esqueleto mini"><i></i><i></i></div></div>`).join("");
  ocultarTip();
  cargarResumen();
  await Promise.all(Object.keys(FIGURAS).map(async (id) => {
    try {
      datos[id] = await api(`/api/experimentos/${id}`);
      pintar(id);
    } catch (e) {
      datos[id] = null;
      const c = $(`.exp-tarjeta[data-fig="${id}"] .exp-cuerpo`);
      c.innerHTML = `<div class="exp-error"><p>${esc(e.message)}</p><button class="btn-secundario">Reintentar</button></div>`;
      $("button", c).onclick = () => cargarTodo();
    }
  }));
}

function abrirModal(id) {
  enModal = id;
  $("#exp-modal-titulo").textContent = FIGURAS[id].titulo;
  $("#exp-modal-sub").textContent = FIGURAS[id].sub;
  $("#exp-modal").hidden = false;
  const c = $("#exp-modal-cuerpo");
  c.innerHTML = datos[id] ? "" : esqueleto();
  requestAnimationFrame(() => pintar(id));
  $("#exp-modal .cerrar").focus();
}

// ================================================================== barra de resumen y ejecución
async function cargarResumen() {
  let r;
  try { r = await api("/api/experimentos/resumen"); } catch (e) { $("#exp-kpis").innerHTML = `<p class="exp-error">${esc(e.message)}</p>`; return; }
  datos.resumen = r;
  const h = r.hipotesis, kpis = [];
  if (h) {
    const s = h.simicode;
    kpis.push(kpi(pct(s.recuperacion_vs_exacto.mediana, 1), "Recuperación de pares con J ≥ 0,8",
      "meta: al menos 90 %", h.decision.recuperacion_vs_exacto_al_menos_90pct));
    kpis.push(kpi(pct(s.frac_comparaciones.mediana, 2), `de los ${miles(h.pares_posibles)} pares se comparan con LSH`,
      "meta: menos de 5 %", h.decision.comparaciones_menor_5pct));
  }
  if (r.ajuste_minhash) kpis.push(kpi(num(r.ajuste_minhash.r2, 3), "Ajuste lineal R² del tiempo de firma frente a k·|S|", "Fig. 5"));
  const porK = r.jaccard_por_k || [];
  if (porK.length) {
    const ult = porK[porK.length - 1], pri = porK[0];
    kpis.push(kpi(num(ult.rmse, 3), `RMSE de Ĵ con k = ${ult.k} (con k = ${pri.k} era ${num(pri.rmse, 3)})`, "Fig. 1"));
  }
  $("#exp-kpis").innerHTML = kpis.join("") || `<p class="nota">Aún no hay resultados: pulsa «Ejecutar experimentos».</p>`;
  const e = r.entorno;
  $("#exp-entorno").textContent = e ? `Última ejecución: ${new Date(e.fecha).toLocaleString("es-PE")} · ${num(e.duracion_s / 60, 1)} min · Python ${e.python}` : "";
  versionVista ??= r.ejecucion.version;
  mostrarEjecucion(r.ejecucion);
  if (r.ejecucion.estado === "ejecutando") vigilar();
}

function kpi(valor, etiqueta, meta, cumple) {
  const marca = cumple === undefined ? "" : cumple ? `<span class="ok">✓</span> ` : `<span class="mal">✗</span> `;
  return `<div class="exp-kpi"><div class="v">${valor}</div><div class="e">${esc(etiqueta)}</div>
    <div class="m">${marca}${esc(meta)}</div></div>`;
}

async function ejecutar() {
  const rapido = $("#exp-rapido").checked;
  try {
    mostrarEjecucion(await api("/api/experimentos/ejecutar", { json: { rapido } }));
    aviso(rapido ? "Experimentos en marcha (modo rápido)." : "Experimentos en marcha: tarda unos 5 minutos. Puedes seguir usando la app.");
    vigilar();
  } catch (e) { aviso(e.message, true); }
}

function vigilar() {
  clearTimeout(sondeo);
  sondeo = setTimeout(async () => {
    let e;
    try { e = await api("/api/experimentos/estado"); } catch { vigilar(); return; }
    mostrarEjecucion(e);
    if (e.estado === "ejecutando") { vigilar(); return; }
    if (e.estado === "terminado" && e.version !== versionVista) {
      versionVista = e.version;
      aviso(`Experimentos terminados en ${num(e.transcurrido_s / 60, 1)} min. Gráficos actualizados.`);
      cargarTodo();
      document.dispatchEvent(new CustomEvent("simicode:experimentos"));
    } else if (e.estado === "error") {
      aviso(`La ejecución falló: ${e.log[e.log.length - 1] || "revisa la consola del servidor"}`, true);
    }
  }, 1500);
}

function mostrarEjecucion(e) {
  const btn = $("#btn-exp-ejecutar"), caja = $("#exp-progreso");
  const corriendo = e.estado === "ejecutando";
  btn.disabled = corriendo;
  $("#exp-rapido").disabled = corriendo;
  btn.textContent = corriendo ? "Ejecutando…" : "Ejecutar experimentos";
  caja.hidden = e.estado === "inactivo";
  caja.classList.toggle("error", e.estado === "error");
  $("i", caja).style.width = `${Math.round(100 * (corriendo ? Math.max(e.progreso, 0.03) : e.progreso))}%`;
  const reloj = e.transcurrido_s ? ` · ${Math.floor(e.transcurrido_s / 60)}:${String(Math.floor(e.transcurrido_s % 60)).padStart(2, "0")}` : "";
  $("span", caja).textContent = corriendo ? `Paso ${e.hechos} de ${e.total}: ${e.paso}${reloj}`
    : e.estado === "terminado" ? `Listo${reloj}` : e.estado === "error" ? `Error (código ${e.codigo})` : "";
  caja.title = (e.log || []).join("\n");
}

// ================================================================== utilidades de dibujo
const el = (padre, tag, clase, html) => {
  const n = document.createElement(tag);
  if (clase) n.className = clase;
  if (html !== undefined) n.innerHTML = html;
  padre.appendChild(n);
  return n;
};
const esGrande = (cont) => cont.id === "exp-modal-cuerpo";
const altura = (cont, base) => (esGrande(cont) ? Math.max(base + 80, Math.round(window.innerHeight * 0.6)) : base);

function nuevoSvg(cont, alto, etiqueta) {
  const W = Math.max(320, Math.floor(cont.clientWidth));
  const svg = d3.select(cont).append("svg").attr("class", "exp-svg").attr("width", W).attr("height", alto)
    .attr("viewBox", `0 0 ${W} ${alto}`).attr("role", "img").attr("aria-label", etiqueta);
  return { svg, W, H: alto };
}

/** Ejes con rejilla horizontal suave; usa los rangos de las escalas (sirve para subgráficos). */
function ejes(svg, x, y, o = {}) {
  const [x0, x1] = x.range(), [y0, y1] = y.range();
  const ex = d3.axisBottom(x).tickFormat(o.xfmt || (x.bandwidth ? (t) => t : fCorto)).tickSizeOuter(0);
  if (o.xvals) ex.tickValues(o.xvals); else ex.ticks(o.xticks || 6);
  const gx = svg.append("g").attr("transform", `translate(0,${y0})`).call(ex).call(estiloEje);
  const ey = d3.axisLeft(y).tickFormat(o.yfmt || fCorto).tickSize(-(x1 - x0));
  if (o.yvals) ey.tickValues(o.yvals); else ey.ticks(o.yticks || 5);
  svg.append("g").attr("transform", `translate(${x0},0)`).call(ey).call(estiloEje)
    .call((g) => g.selectAll(".tick line").attr("stroke", C.niebla2))
    .call((g) => g.select(".domain").remove());
  const t = (txt, attrs) => { const n = svg.append("text").attr("class", "eje-t").text(txt); Object.entries(attrs).forEach(([k, v]) => n.attr(k, v)); };
  if (o.xt) t(o.xt, { x: (x0 + x1) / 2, y: y0 + 38, "text-anchor": "middle" });
  if (o.yt) t(o.yt, { transform: "rotate(-90)", x: -(y0 + y1) / 2, y: x0 - (o.ytDist || 42), "text-anchor": "middle" });
  if (o.titulo) svg.append("text").attr("class", "exp-subt").attr("x", x0).attr("y", y1 - 8).text(o.titulo);
  return gx;
}

/** Interruptor segmentado con la clase .interruptor ya definida en estilos.css. */
function interruptor(padre, opciones, activo, alCambiar, etiqueta) {
  const g = el(padre, "div", "interruptor");
  g.setAttribute("role", "group");
  g.setAttribute("aria-label", etiqueta);
  opciones.forEach(([valor, texto]) => {
    const b = el(g, "button", valor === activo ? "activo" : "", esc(texto));
    b.setAttribute("aria-pressed", valor === activo);
    b.onclick = () => { if (valor !== activo) alCambiar(valor); };
  });
  return g;
}

/** Leyenda HTML; los elementos con clave son botones que muestran u ocultan la serie. */
function leyenda(padre, items, ocultas, alCambiar) {
  const ley = el(padre, "div", "exp-leyenda");
  items.forEach((it) => {
    const muestra = `<i class="m-${it.tipo}" style="--c:${it.color}"></i>`;
    if (!it.clave) { el(ley, "span", "", `${muestra}${esc(it.texto)}`); return; }
    const b = el(ley, "button", ocultas.has(it.clave) ? "apagada" : "", `${muestra}${esc(it.texto)}`);
    b.setAttribute("aria-pressed", !ocultas.has(it.clave));
    b.title = "Mostrar u ocultar";
    b.onclick = () => { ocultas.has(it.clave) ? ocultas.delete(it.clave) : ocultas.add(it.clave); alCambiar(); };
  });
  return ley;
}

const crecer = (sel) => (DUR ? sel.transition().duration(DUR).ease(d3.easeCubicOut) : sel);

// ================================================================== Fig. 1 · Jaccard exacto vs. estimado
function pintarFig1(cont, d, v) {
  cont.innerHTML = "";
  const ctl = el(cont, "div", "exp-controles");
  interruptor(ctl, [...d.ks.map((k) => [String(k), `k = ${k}`]), ["todos", "Comparar los tres"]], v.k,
    (val) => { v.k = val; pintar("fig1"); }, "Funciones hash");
  const ks = v.k === "todos" ? d.ks : [+v.k];
  el(ctl, "div", "exp-lectura", ks.map((k) => {
    const r = d.resumen[k] || {};
    return `<span><b>k = ${k}</b> RMSE ${num(r.rmse, 3)} · ${pct(r.en_banda, 1)} dentro de la banda</span>`;
  }).join(""));

  const { svg, W, H } = nuevoSvg(cont, altura(cont, 380), "Jaccard exacto frente a estimado");
  const m = { t: ks.length > 1 ? 30 : 14, r: 14, b: 48, l: 58 }, gap = 30;
  const ancho = (W - m.l - m.r - gap * (ks.length - 1)) / ks.length;
  const y = d3.scaleLinear([0, 1], [H - m.b, m.t]);
  const arch = d.archivos;

  ks.forEach((k, i) => {
    const x0 = m.l + i * (ancho + gap);
    const x = d3.scaleLinear([0, 1], [x0, x0 + ancho]);
    ejes(svg, x, y, { xt: "J exacto", yt: i === 0 ? "Ĵ estimado por MinHash" : null, yfmt: i === 0 ? fCorto : () => "",
      xticks: ancho < 260 ? 4 : 6, titulo: ks.length > 1 ? `k = ${k}` : null });
    const radio = (j) => d.z * Math.sqrt((j * (1 - j)) / k);
    const banda = d3.range(0, 1.0001, 0.005).map((j) => [j, Math.max(0, j - radio(j)), Math.min(1, j + radio(j))]);
    const g = svg.append("g");
    g.append("path").datum(banda).attr("fill", C.lago).attr("fill-opacity", 0.14)
      .attr("d", d3.area().x((p) => x(p[0])).y0((p) => y(p[1])).y1((p) => y(p[2])));
    g.append("line").attr("x1", x(0)).attr("y1", y(0)).attr("x2", x(1)).attr("y2", y(1))
      .attr("stroke", C.tinta2).attr("stroke-dasharray", "5 4").attr("stroke-width", 1.2);
    const pts = d.puntos[k];
    const fuera = (p) => Math.abs(p[1] - p[0]) > radio(p[0]) + 1e-9;
    const puntos = g.append("g").selectAll("circle").data(pts).join("circle")
      .attr("cx", (p) => x(p[0])).attr("cy", (p) => y(p[1])).attr("r", ks.length > 1 ? 2 : 2.7)
      .attr("fill", (p) => (fuera(p) ? C.quinua : C.lago)).attr("fill-opacity", 0.5).attr("opacity", 0);
    crecer(puntos).attr("opacity", 1);

    // Tooltip con el punto más cercano (Delaunay), sin un manejador por círculo.
    const del = d3.Delaunay.from(pts, (p) => x(p[0]), (p) => y(p[1]));
    const aro = g.append("circle").attr("r", 6.5).attr("fill", "none").attr("stroke", C.titicaca).attr("stroke-width", 2).style("display", "none");
    svg.append("rect").attr("x", x0).attr("y", m.t).attr("width", ancho).attr("height", H - m.t - m.b).attr("fill", "transparent")
      .style("cursor", "crosshair")
      .on("pointermove", (ev) => {
        const [px, py] = d3.pointer(ev);
        const p = pts[del.find(px, py)];
        if (!p || Math.hypot(x(p[0]) - px, y(p[1]) - py) > 28) { aro.style("display", "none"); ocultarTip(); return; }
        aro.attr("cx", x(p[0])).attr("cy", y(p[1])).style("display", null);
        const err = p[1] - p[0];
        mostrarTip(`<b>${esc(arch[p[2]])}</b> ↔ <b>${esc(arch[p[3]])}</b><br>
          J exacto <b>${num(p[0], 3)}</b> · Ĵ estimado <b>${num(p[1], 3)}</b><br>
          Error ${err >= 0 ? "+" : "−"}${num(Math.abs(err), 3)} (banda ±${num(radio(p[0]), 3)}) ${fuera(p) ? "· <span class='mal'>fuera</span>" : "· <span class='ok'>dentro</span>"}<br>
          <span class="nota">k = ${k} · semilla ${p[4]} · RMSE de k = ${k}: ${num(d.resumen[k].rmse, 3)}</span>`, ev);
      })
      .on("pointerleave", () => { aro.style("display", "none"); ocultarTip(); });
  });

  leyenda(cont, [
    { tipo: "area", color: C.lago, texto: "Banda teórica 95 %: J ± 1,96·√(J(1 − J)/k)" },
    { tipo: "guion", color: C.tinta2, texto: "Ĵ = J (estimación perfecta)" },
    { tipo: "punto", color: C.lago, texto: "Estimación dentro de la banda" },
    { tipo: "punto", color: C.quinua, texto: "Fuera de la banda" },
  ], new Set());
  el(cont, "p", "nota exp-pie", `Se muestran ${miles(d.puntos[ks[0]].length)} de ${miles(d.total[ks[0]])} estimaciones por cada k
    (muestreo estratificado por tramos de J para que los pocos pares copiados no queden tapados). El RMSE y el % en banda usan todas.`);
}

// ================================================================== Fig. 2 · Curva S
function pintarFig2(cont, d, v) {
  cont.innerHTML = "";
  const ctl = el(cont, "div", "exp-controles");
  const rango = el(ctl, "label", "exp-rango", `Umbral s <output></output><input type="range" min="0" max="1" step="0.01" aria-label="Umbral de similitud s">`);
  const entrada = $("input", rango), salida = $("output", rango);
  const lectura = el(ctl, "div", "exp-lectura");

  const { svg, W, H } = nuevoSvg(cont, altura(cont, 380), "Curva S de LSH");
  const m = { t: 18, r: 18, b: 48, l: 58 };
  const x = d3.scaleLinear([0, 1], [m.l, W - m.r]);
  const y = d3.scaleLinear([0, 1], [H - m.b, m.t]);
  ejes(svg, x, y, { xt: "Similitud de Jaccard s", yt: "P(el par llega a revisión)" });
  const visible = (c) => !v.ocultas.has(c);
  const capa = svg.append("rect").attr("x", m.l).attr("y", m.t).attr("width", W - m.l - m.r).attr("height", H - m.t - m.b)
    .attr("fill", "transparent").style("cursor", "pointer");

  const fino = d3.range(0, 1.0001, 0.005);
  d.configuraciones.forEach((c, i) => {
    if (!visible(`c${i}`)) return;
    const col = SERIE[i];
    if (visible("teorica")) {
      const path = svg.append("path").datum(fino).attr("fill", "none").attr("stroke", col).attr("stroke-width", 2.4)
        .attr("pointer-events", "none")
        .attr("d", d3.line().x((s) => x(s)).y((s) => y(probCandidato(s, c.b, c.r))));
      const L = path.node().getTotalLength();
      if (DUR && !cont.dataset.animado) path.attr("stroke-dasharray", `${L} ${L}`).attr("stroke-dashoffset", L).transition().duration(DUR * 1.6).attr("stroke-dashoffset", 0)
        .on("end", function () { d3.select(this).attr("stroke-dasharray", null); });
    }
    if (visible("simulada")) {
      svg.append("g").selectAll("circle").data(c.puntos).join("circle")
        .attr("cx", (p) => x(p.s)).attr("cy", (p) => y(p.empirica)).attr("r", 4).attr("fill", "#fff")
        .attr("stroke", col).attr("stroke-width", 2)
        .on("pointermove", (ev, p) => mostrarTip(`<b>b = ${c.b}, r = ${c.r}</b> · s = ${num(p.s, 2)}<br>
          Simulada: <b>${num(p.empirica, 3)}</b> (${p.ensayos} ensayos)<br>Teórica: ${num(p.teorica, 3)}`, ev))
        .on("pointerleave", ocultarTip);
    }
  });
  cont.dataset.animado = "1";
  if (visible("corpus")) {
    const tam = d3.scaleLog(d3.extent(d.corpus, (p) => p.ensayos), [7, 13]);
    svg.append("g").selectAll("path").data(d.corpus).join("path")
      .attr("transform", (p) => `translate(${x(p.s_centro)},${y(p.p_empirica)}) rotate(45)`)
      .attr("d", (p) => { const r = tam(p.ensayos); return `M${-r / 1.6},${-r / 1.6}h${r * 1.25}v${r * 1.25}h${-r * 1.25}z`; })
      .attr("fill", C.titicaca).attr("fill-opacity", 0.85).attr("stroke", "#fff")
      .on("pointermove", (ev, p) => mostrarTip(`<b>Pares reales del corpus</b> · J ≈ ${num(p.s_centro, 3)}<br>
        ${miles(p.candidatos)} de ${miles(p.ensayos)} llegaron a revisión: <b>${num(p.p_empirica, 3)}</b><br>
        <span class="nota">b = 9, r = 13 · 10 semillas</span>`, ev))
      .on("pointerleave", ocultarTip);
  }

  // Línea de umbral arrastrable (también con clic en el gráfico, el deslizador o las flechas).
  const gU = svg.append("g").attr("class", "exp-umbral").attr("tabindex", 0).attr("role", "slider")
    .attr("aria-label", "Umbral s").attr("aria-valuemin", 0).attr("aria-valuemax", 1).style("cursor", "ew-resize");
  gU.append("rect").attr("x", -8).attr("width", 16).attr("y", m.t).attr("height", H - m.t - m.b).attr("fill", "transparent");
  gU.append("line").attr("y1", m.t).attr("y2", H - m.b).attr("stroke", C.ichu).attr("stroke-width", 2.4);
  gU.append("circle").attr("cy", m.t + 2).attr("r", 7).attr("fill", C.ichu).attr("stroke", "#fff").attr("stroke-width", 2);
  const etq = gU.append("text").attr("y", H - m.b - 8).attr("font-size", 12).attr("font-weight", 600).attr("fill", C.titicaca);
  const marcas = svg.append("g").attr("pointer-events", "none");

  function mover(s, final = false) {
    v.s = Math.round(Math.max(0, Math.min(1, s)) * 100) / 100;
    gU.attr("transform", `translate(${x(v.s)},0)`).attr("aria-valuenow", v.s);
    etq.text(`s = ${num(v.s, 2)}`).attr("x", v.s > 0.85 ? -8 : 8).attr("text-anchor", v.s > 0.85 ? "end" : "start");
    entrada.value = v.s;
    salida.textContent = num(v.s, 2);
    const vis = d.configuraciones.map((c, i) => [c, i]).filter(([, i]) => visible(`c${i}`));
    marcas.selectAll("circle").data(vis).join("circle").attr("r", 5).attr("fill", ([, i]) => SERIE[i]).attr("stroke", "#fff").attr("stroke-width", 2)
      .attr("cx", x(v.s)).attr("cy", ([c]) => y(probCandidato(v.s, c.b, c.r)));
    lectura.innerHTML = vis.map(([c, i]) => `<span><i class="m-linea" style="--c:${SERIE[i]}"></i>b = ${c.b}, r = ${c.r}:
      <b>${pct(probCandidato(v.s, c.b, c.r), 1)}</b> <small>(umbral ≈ ${num((1 / c.b) ** (1 / c.r), 2)})</small></span>`).join("")
      || `<span class="nota">Activa alguna configuración en la leyenda.</span>`;
    if (final) cuerposDe("fig2").filter((c) => c !== cont).forEach((c) => pintarFig2(c, d, v));  // sincroniza tarjeta y modal
  }
  gU.call(d3.drag().on("drag", (ev) => mover(x.invert(ev.x))).on("end", () => mover(v.s, true)));
  gU.on("keydown", (ev) => {
    const paso = { ArrowRight: 0.01, ArrowUp: 0.01, ArrowLeft: -0.01, ArrowDown: -0.01, PageUp: 0.1, PageDown: -0.1 }[ev.key];
    if (paso) { ev.preventDefault(); mover(v.s + paso, true); }
  });
  capa.on("click", (ev) => mover(x.invert(d3.pointer(ev)[0]), true));
  entrada.oninput = () => mover(+entrada.value);
  entrada.onchange = () => mover(+entrada.value, true);
  mover(v.s);

  leyenda(cont, [
    ...d.configuraciones.map((c, i) => ({ clave: `c${i}`, tipo: "linea", color: SERIE[i], texto: `b = ${c.b}, r = ${c.r}` })),
    { clave: "teorica", tipo: "linea", color: C.tinta2, texto: "Teórica 1 − (1 − sʳ)ᵇ" },
    { clave: "simulada", tipo: "aro", color: C.tinta2, texto: `Simulada (${d.configuraciones[0]?.puntos[0]?.ensayos ?? 300} ensayos por punto)` },
    { clave: "corpus", tipo: "rombo", color: C.titicaca, texto: "Pares reales del corpus (b = 9, r = 13)" },
  ], v.ocultas, () => pintar("fig2"));
}

// ================================================================== Fig. 3 · Matrices de similitud
function prepararFig3(d) {
  if (d._listo) return;
  const n = d.n;
  const pos = new Array(n);
  d.orden.forEach((idx, p) => (pos[idx] = p));
  d._pos = pos;
  d.jac = (a, b) => {
    if (a === b) return 1;
    if (a > b) [a, b] = [b, a];
    return d.tri[a * n - (a * (a + 1)) / 2 + (b - a - 1)] / d.escala;
  };
  const color = d3.scaleLinear([0, 0.25, 0.5, 0.75, 1], AZULES).clamp(true);
  const lut = d3.range(0, d.escala + 1).map((v) => d3.rgb(color(v / d.escala)));
  const imagen = (idx) => {
    const cv = document.createElement("canvas");
    cv.width = cv.height = n;
    const ctx = cv.getContext("2d");
    const img = ctx.createImageData(n, n);
    for (let i = 0; i < n; i++) {
      for (let j = 0; j < n; j++) {
        const c = lut[Math.round(d.jac(idx(i), idx(j)) * d.escala)];
        const o = 4 * (i * n + j);
        img.data[o] = c.r; img.data[o + 1] = c.g; img.data[o + 2] = c.b; img.data[o + 3] = 255;
      }
    }
    ctx.putImageData(img, 0, 0);
    return cv;
  };
  d._img = { orig: imagen((i) => i), ord: imagen((i) => d.orden[i]) };
  d._listo = true;
}

function pintarFig3(cont, d, v) {
  prepararFig3(d);
  cont.innerHTML = "";
  const n = d.n;
  const ctl = el(cont, "div", "exp-controles");
  const btnReset = el(ctl, "button", "exp-btn", "⟲ Restablecer zoom");
  el(ctl, "div", "exp-lectura", `<span><b>${n} × ${n}</b> entregas</span><span><b>${d.n_grupos}</b> grupos con J ≥ ${num(d.umbral, 1)}</span>
    <span class="nota">Rueda o pellizco para acercar, arrastra para mover. El zoom va sincronizado en ambos mapas.</span>`);

  const fila = el(cont, "div", "exp-mapas");
  const lado = Math.max(220, Math.min(Math.floor((cont.clientWidth - 28) / 2), esGrande(cont) ? Math.round(window.innerHeight * 0.62) : 460));
  const cs = lado / n;
  const dpr = window.devicePixelRatio || 1;
  const paneles = [
    { clave: "orig", titulo: "Orden original de los archivos", idx: (i) => i, en: (a) => a },
    { clave: "ord", titulo: "Reordenada por enlace simple", idx: (i) => d.orden[i], en: (a) => d._pos[a] },
  ];
  for (const p of paneles) {
    const caja = el(fila, "figure", "exp-mapa");
    el(caja, "figcaption", "", esc(p.titulo));
    const lienzo = el(caja, "div", "exp-lienzo");
    lienzo.style.width = lienzo.style.height = `${lado}px`;
    const cv = el(lienzo, "canvas");
    cv.width = cv.height = Math.round(lado * dpr);
    cv.style.width = cv.style.height = `${lado}px`;
    p.cv = cv;
    p.ctx = cv.getContext("2d");
    p.svg = d3.select(lienzo).append("svg").attr("width", lado).attr("height", lado).attr("aria-label", `Mapa de calor: ${p.titulo}`);
    p.marca = p.svg.append("g");
    p.celda = p.marca.append("rect").attr("fill", "none").attr("stroke", C.ichu).attr("stroke-width", 2)
      .attr("vector-effect", "non-scaling-stroke").style("display", "none");
    p.guia = p.marca.append("path").attr("stroke", C.ichu).attr("stroke-opacity", 0.55).attr("fill", "none")
      .attr("vector-effect", "non-scaling-stroke").attr("stroke-dasharray", "3 3").style("display", "none");
  }
  const gradiente = el(cont, "div", "exp-gradiente", `<span>0</span><i style="background:linear-gradient(90deg,${AZULES.join(",")})"></i><span>1</span> Jaccard exacto`);
  gradiente.setAttribute("aria-hidden", "true");

  const dibujar = (p, t) => {
    const ctx = p.ctx;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, lado, lado);
    ctx.imageSmoothingEnabled = false;
    ctx.translate(t.x, t.y);
    ctx.scale(t.k, t.k);
    ctx.drawImage(d._img[p.clave], 0, 0, lado, lado);
    p.marca.attr("transform", t);
  };
  const zoom = d3.zoom().scaleExtent([1, 30]).extent([[0, 0], [lado, lado]]).translateExtent([[0, 0], [lado, lado]])
    .on("zoom", (ev) => {
      const t = ev.transform;
      v.t = { k: t.k, x: t.x / lado, y: t.y / lado };
      for (const p of paneles) { p.svg.node().__zoom = t; dibujar(p, t); }   // sincroniza sin re-emitir eventos
    });

  const marcar = (a, b) => {
    for (const p of paneles) {
      const i = p.en(a), j = p.en(b);
      p.celda.style("display", null).attr("x", j * cs).attr("y", i * cs).attr("width", cs).attr("height", cs);
      p.guia.style("display", null).attr("d", `M0,${(i + 0.5) * cs}H${lado}M${(j + 0.5) * cs},0V${lado}`);
    }
  };
  const desmarcar = () => { paneles.forEach((p) => { p.celda.style("display", "none"); p.guia.style("display", "none"); }); ocultarTip(); };
  const desc = (a) => {
    const g = d.grupo[a], fn = d.familia_nivel[a];
    const partes = [g ? `grupo ${g}` : "sin grupo"];
    if (fn) partes.push(fn[1] ? `copia N${fn[1]} de la familia ${fn[0]}` : `original de la familia ${fn[0]}`);
    return partes.join(" · ");
  };
  for (const p of paneles) {
    p.svg.call(zoom).on("dblclick.zoom", null)
      .on("pointermove", (ev) => {
        const [ux, uy] = d3.zoomTransform(p.svg.node()).invert(d3.pointer(ev));
        const i = Math.floor(uy / cs), j = Math.floor(ux / cs);
        if (i < 0 || j < 0 || i >= n || j >= n) { desmarcar(); return; }
        const a = p.idx(i), b = p.idx(j), J = d.jac(a, b);
        marcar(a, b);
        const mismo = d.grupo[a] && d.grupo[a] === d.grupo[b] && a !== b;
        mostrarTip(`<b>A:</b> ${esc(d.nombres[a])} <span class="nota">${desc(a)}</span><br>
          <b>B:</b> ${esc(d.nombres[b])} <span class="nota">${desc(b)}</span><br>
          J exacto = <b>${num(J, 3)}</b>${mismo ? ` · <span class="ok">mismo grupo detectado</span>` : ""}${J >= d.umbral && a !== b ? " · sobre el umbral" : ""}`, ev);
      })
      .on("pointerleave", desmarcar);
  }
  const t0 = d3.zoomIdentity.translate(v.t.x * lado, v.t.y * lado).scale(v.t.k);
  paneles.forEach((p) => p.svg.call(zoom.transform, t0));
  btnReset.onclick = () => paneles[0].svg.transition().duration(DUR).call(zoom.transform, d3.zoomIdentity);
  cont._fig3 = { paneles, lado };
}

/** SVG de la Fig. 3: los dos lienzos tal como se ven (con el zoom actual) más la escala de color. */
function exportarFig3(cont) {
  const f = cont._fig3;
  if (!f) return null;
  const { paneles, lado } = f, gap = 30, W = 2 * lado + gap, H = lado + 80;
  const ns = "http://www.w3.org/2000/svg";
  const svg = document.createElementNS(ns, "svg");
  svg.setAttribute("xmlns", ns);
  svg.setAttribute("width", W);
  svg.setAttribute("height", H);
  svg.innerHTML = `<defs><linearGradient id="g3">${AZULES.map((c, i) => `<stop offset="${i / (AZULES.length - 1)}" stop-color="${c}"/>`).join("")}</linearGradient></defs>`
    + paneles.map((p, i) => `<text x="${i * (lado + gap)}" y="16" class="exp-subt">${esc(p.titulo)}</text>
      <image x="${i * (lado + gap)}" y="26" width="${lado}" height="${lado}" href="${p.cv.toDataURL("image/png")}"/>`).join("")
    + `<rect x="0" y="${lado + 44}" width="220" height="12" fill="url(#g3)" stroke="${C.niebla}"/>
      <text x="0" y="${lado + 72}" font-size="11">0</text><text x="220" y="${lado + 72}" font-size="11" text-anchor="end">1</text>
      <text x="232" y="${lado + 55}" font-size="12">Jaccard exacto</text>`;
  return svg;
}

// ================================================================== Fig. 4 · Hipótesis
const METRICAS = [
  ["recuperacion", "Recuperación (copias etiquetadas)", 0.9, "≥"],
  ["recuperacion_vs_exacto", "Recuperación (pares con J ≥ 0,8)", 0.9, "≥"],
  ["precision", "Precisión", null],
  ["frac_comparaciones", "Comparaciones realizadas", 0.05, "<"],
];

function pintarFig4(cont, d, v) {
  cont.innerHTML = "";
  const ctl = el(cont, "div", "exp-controles");
  interruptor(ctl, [["nivel", "Recuperación por nivel de disfraz"], ["metodos", "SimiCode (propio) vs. datasketch"]], v.vista,
    (val) => { v.vista = val; pintar("fig4"); }, "Vista de la figura 4");
  const lectura = el(ctl, "div", "exp-lectura");
  const { svg, W, H } = nuevoSvg(cont, altura(cont, 360), "Resultados de la hipótesis");
  const m = { t: 22, r: 18, b: 54, l: 58 };
  const y = d3.scaleLinear([0, 1.08], [H - m.b, m.t]);
  const pctEje = (t) => `${Math.round(t * 100)} %`;
  const meta = (x1, x2, valor, texto, lado = "arriba") => {
    svg.append("line").attr("x1", x1).attr("x2", x2).attr("y1", y(valor)).attr("y2", y(valor))
      .attr("stroke", C.ichu).attr("stroke-width", 2).attr("stroke-dasharray", "6 4");
    const t = svg.append("text").attr("font-size", 11.5).attr("font-weight", 600).attr("fill", "#8A6514").text(texto);
    if (lado === "arriba") t.attr("x", x2).attr("y", y(valor) - 6).attr("text-anchor", "end");
    else if (lado === "derecha") t.attr("x", x2 + 5).attr("y", y(valor) + 4);
    else t.attr("x", x1 - 5).attr("y", y(valor) + 4).attr("text-anchor", "end");
  };
  const barras = (sel) => crecer(sel.attr("y", y(0)).attr("height", 0)).attr("y", (p) => y(p.v)).attr("height", (p) => y(0) - y(p.v));
  // Rótulo al pie de la barra si cabe (deja libre la cima para los puntos de cada corrida); si no, encima.
  const dentro = (p) => y(0) - y(p.v) > 26;
  const rotulos = (g, datos, x, xs) => g.selectAll("text.rot").data(datos).join("text").attr("class", "rot")
    .attr("x", (p) => x(p.grupo) + xs(p.serie) + xs.bandwidth() / 2).attr("y", (p) => (dentro(p) ? y(0) - 9 : y(p.v) - 6))
    .attr("text-anchor", "middle").attr("font-size", 11.5).attr("font-weight", 600).attr("pointer-events", "none")
    .attr("fill", (p) => (dentro(p) ? "#fff" : C.tinta2)).text((p) => p.rot);

  if (v.vista === "nivel") {
    const filas = d.por_nivel;
    const x = d3.scaleBand(filas.map((f) => `N${f.nivel}`), [m.l, W - m.r]).paddingInner(0.28).paddingOuter(0.12);
    const series = ["lsh", "techo"];
    const xs = d3.scaleBand(series, [0, x.bandwidth()]).padding(0.08);
    ejes(svg, x, y, { xt: "Nivel de disfraz de la copia (N1 = literal … N5 = muy modificada)", yt: "Recuperación", yfmt: pctEje, yvals: [0, 0.2, 0.4, 0.6, 0.8, 1] });
    const datos = filas.flatMap((f) => [
      { grupo: `N${f.nivel}`, serie: "lsh", v: f.recuperacion, rot: pct(f.recuperacion, 0), f },
      { grupo: `N${f.nivel}`, serie: "techo", v: f.con_jaccard_mayor_igual_umbral / f.pares, rot: pct(f.con_jaccard_mayor_igual_umbral / f.pares, 0), f },
    ]);
    const g = svg.append("g");
    barras(g.selectAll("rect").data(datos).join("rect")
      .attr("x", (p) => x(p.grupo) + xs(p.serie)).attr("width", xs.bandwidth()).attr("rx", 3)
      .attr("fill", (p) => (p.serie === "lsh" ? C.lago : C.totora))
      .on("pointermove", (ev, p) => mostrarTip(`<b>${p.grupo}</b> · ${p.f.pares} pares reutilizados<br>
        Recuperados por LSH: <b>${p.f.recuperados}</b> (${pct(p.f.recuperacion, 1)})<br>
        Con J ≥ 0,8: <b>${p.f.con_jaccard_mayor_igual_umbral}</b> (${pct(p.f.con_jaccard_mayor_igual_umbral / p.f.pares, 1)})<br>
        J mediano del nivel: ${num(p.f.jaccard_mediano, 3)}`, ev))
      .on("pointerleave", ocultarTip));
    rotulos(g, datos, x, xs);
    meta(m.l, W - m.r, d.meta, "meta 90 %");
    const total = d3.sum(filas, (f) => f.recuperados), pares = d3.sum(filas, (f) => f.pares);
    lectura.innerHTML = `<span><b>${total}</b> de ${pares} pares reutilizados recuperados (${pct(total / pares, 1)}, semilla 1)</span>`;
    leyenda(cont, [
      { tipo: "barra", color: C.lago, texto: "Recuperados por LSH (b = 9, r = 13)" },
      { tipo: "barra", color: C.totora, texto: "Con J ≥ 0,8: lo máximo que permite el umbral" },
      { tipo: "guion", color: C.ichu, texto: "Meta de la hipótesis" },
    ], new Set());
  } else {
    const metodos = ["SimiCode", "datasketch"];
    const col = { SimiCode: C.lago, datasketch: C.quinua };
    const x = d3.scaleBand(METRICAS.map((mt) => mt[1]), [m.l, W - m.r]).paddingInner(0.26).paddingOuter(0.1);
    const xs = d3.scaleBand(metodos, [0, x.bandwidth()]).padding(0.1);
    ejes(svg, x, y, { yt: "Mediana en 30 semillas", yfmt: pctEje, yvals: [0, 0.2, 0.4, 0.6, 0.8, 1] })
      .selectAll(".tick text").call(envolver, x.bandwidth());
    const datos = METRICAS.flatMap(([clave, nombre]) => metodos.map((mt) => {
      const vals = d.corridas.filter((c) => c.metodo === mt && c[clave] !== null).map((c) => c[clave]);
      const med = d3.median(vals);
      return { grupo: nombre, serie: mt, v: med, vals, rot: pct(med, clave === "frac_comparaciones" ? 2 : 1), clave };
    }));
    const g = svg.append("g");
    barras(g.selectAll("rect").data(datos).join("rect")
      .attr("x", (p) => x(p.grupo) + xs(p.serie)).attr("width", xs.bandwidth()).attr("rx", 3)
      .attr("fill", (p) => col[p.serie]).attr("fill-opacity", 0.9)
      .on("pointermove", (ev, p) => mostrarTip(`<b>${p.serie}</b> · ${esc(p.grupo)}<br>Mediana <b>${pct(p.v, 2)}</b><br>
        Mín. ${pct(d3.min(p.vals), 2)} · máx. ${pct(d3.max(p.vals), 2)} · ${p.vals.length} corridas`, ev))
      .on("pointerleave", ocultarTip));
    // Cada corrida como un punto: muestra la variación entre semillas.
    g.append("g").attr("pointer-events", "none").selectAll("circle")
      .data(datos.flatMap((p) => p.vals.map((val, i) => ({ p, val, i })))).join("circle")
      .attr("cx", ({ p, i }) => x(p.grupo) + xs(p.serie) + xs.bandwidth() * (0.25 + 0.5 * ((i * 0.618) % 1)))
      .attr("cy", ({ val }) => y(val)).attr("r", 1.8).attr("fill", C.titicaca).attr("fill-opacity", 0.35);
    rotulos(g, datos, x, xs);
    METRICAS.forEach(([, nombre, objetivo, signo], i) => {
      if (objetivo !== null) meta(x(nombre), x(nombre) + x.bandwidth(), objetivo, `${signo} ${Math.round(objetivo * 100)} %`,
        i === METRICAS.length - 1 ? "izquierda" : "derecha");
    });
    const ds = d.corridas.filter((c) => c.metodo === "SimiCode");
    lectura.innerHTML = `<span>Las barras son la mediana; cada punto es una de las ${ds.length} corridas (semillas 1 a ${ds.length}).</span>`;
    leyenda(cont, [
      { tipo: "barra", color: C.lago, texto: "SimiCode (implementación propia)" },
      { tipo: "barra", color: C.quinua, texto: "datasketch (biblioteca de referencia)" },
      { tipo: "guion", color: C.ichu, texto: "Meta de la hipótesis" },
    ], new Set());
  }
}

/** Parte en varias líneas los rótulos largos del eje x. */
function envolver(textos, ancho) {
  textos.each(function () {
    const t = d3.select(this), palabras = t.text().split(" ");
    t.text(null);
    let linea = [], ts = t.append("tspan").attr("x", 0).attr("dy", "0.71em");
    for (const p of palabras) {
      linea.push(p);
      ts.text(linea.join(" "));
      if (ts.node().getComputedTextLength() > ancho && linea.length > 1) {
        linea.pop();
        ts.text(linea.join(" "));
        linea = [p];
        ts = t.append("tspan").attr("x", 0).attr("dy", "1.15em").text(p);
      }
    }
  });
}

// ================================================================== Fig. 5 · Complejidad
function pintarFig5(cont, d, v) {
  cont.innerHTML = "";
  const ctl = el(cont, "div", "exp-controles");
  const ult = d.comparaciones[d.comparaciones.length - 1];
  el(ctl, "div", "exp-lectura", `<span>Ajuste t = c·(k·|S|): <b>R² = ${num(d.ajuste.r2, 3)}</b>, c ≈ ${num(d.ajuste.c * 1e9, 1)} ns por evaluación</span>
    <span>Con n = ${ult.n}: LSH compara <b>${miles(ult.comparaciones_lsh)}</b> de ${miles(ult.pares_teoricos)} pares
    (<b>${pct(ult.comparaciones_lsh / ult.pares_teoricos, 2)}</b>)</span>`);
  const { svg, W, H } = nuevoSvg(cont, altura(cont, 370), "Escalabilidad de MinHash y LSH");
  const apilar = W < 700;
  const m = { t: 30, r: 16, b: 52, l: 74 }, gap = 84;
  const anchoP = apilar ? W - m.l - m.r : (W - m.l - m.r - gap) / 2;
  const ocultas = v.ocultas;

  // (a) MinHash: tiempo frente a k·|S|
  const tamanos = [...new Set(d.minhash.map((f) => f.tam_conjunto))];
  const colT = (t) => SERIE[tamanos.indexOf(t) % SERIE.length];
  const xa = d3.scaleLinear([0, d3.max(d.minhash, (f) => f.ops_contadas) * 1.04], [m.l, m.l + anchoP]);
  const altoA = apilar ? (H - m.t - m.b) : H - m.t - m.b;
  const ya = d3.scaleLinear([0, Math.max(d3.max(d.minhash, (f) => f.tiempo_s), d.ajuste.c * xa.domain()[1]) * 1000 * 1.08], [m.t + altoA, m.t]).nice();
  ejes(svg, xa, ya, { xt: "Evaluaciones de hash k·|S|", yt: "Tiempo por firma (ms)", titulo: "MinHash: tiempo lineal en k·|S|",
    xfmt: (t) => (t >= 1000 ? `${t / 1000} mil` : t), xticks: 5 });
  svg.append("line").attr("x1", xa(0)).attr("y1", ya(0)).attr("x2", xa.range()[1]).attr("y2", ya(d.ajuste.c * xa.domain()[1] * 1000))
    .attr("stroke", C.tinta2).attr("stroke-dasharray", "6 4").attr("stroke-width", 1.6);
  svg.append("text").attr("x", xa(0) + 8).attr("y", m.t + 14).attr("font-size", 12).attr("fill", C.tinta2)
    .text(`t = c·(k·|S|) · R² = ${num(d.ajuste.r2, 3)}`);
  const puntosA = d.minhash.filter((f) => !ocultas.has(`S${f.tam_conjunto}`));
  crecer(svg.append("g").selectAll("circle").data(puntosA).join("circle")
    .attr("cx", (f) => xa(f.ops_contadas)).attr("cy", (f) => ya(f.tiempo_s * 1000)).attr("r", 0)
    .attr("fill", (f) => colT(f.tam_conjunto)).attr("stroke", "#fff").attr("stroke-width", 1.5)
    .on("pointermove", (ev, f) => mostrarTip(`<b>k = ${f.k}, |S| = ${f.tam_conjunto}</b><br>
      ${miles(f.ops_contadas)} evaluaciones (teóricas: ${miles(f.ops_teoricas)})<br>
      Tiempo: <b>${num(f.tiempo_s * 1000, 3)} ms</b> · ajuste: ${num(d.ajuste.c * f.ops_contadas * 1000, 3)} ms<br>
      <span class="nota">mediana de ${f.repeticiones} repeticiones</span>`, ev))
    .on("pointerleave", ocultarTip)).attr("r", 5.5);

  // (b) Comparaciones en escala log
  if (apilar) svg.attr("height", 2 * H).attr("viewBox", `0 0 ${W} ${2 * H}`);
  const x0b = apilar ? m.l : m.l + anchoP + gap;
  const yOff = apilar ? H : 0;
  const filas = d.comparaciones;
  const xb = d3.scaleLinear([0, d3.max(filas, (f) => f.n) * 1.04], [x0b, x0b + anchoP]);
  const maxY = d3.max(filas, (f) => f.pares_teoricos);
  const yb = d3.scaleLog([1, 10 ** Math.ceil(Math.log10(maxY))], [yOff + H - m.b, yOff + m.t]);
  const potencias = d3.range(0, Math.log10(yb.domain()[1]) + 1).map((e) => 10 ** e);
  ejes(svg, xb, yb, { xt: "Número de archivos n", yt: "Cálculos de Jaccard (escala log)", titulo: "Comparaciones: todos los pares frente a LSH",
    yvals: potencias, yfmt: (t) => miles(t), xvals: filas.map((f) => f.n), ytDist: 58 });
  const linea = (cy) => d3.line().x((f) => xb(f.n)).y(cy);
  if (!ocultas.has("teorico")) {
    const [nMin, nMax] = d3.extent(filas, (f) => f.n);
    const fino = d3.range(nMin, nMax + 1).map((n) => ({ n, c: (n * (n - 1)) / 2 }));
    svg.append("path").datum(fino).attr("fill", "none").attr("stroke", C.tinta2).attr("stroke-dasharray", "6 4").attr("stroke-width", 1.6)
      .attr("d", linea((f) => yb(f.c)));
  }
  const serieB = (clave, campo, color, unir) => {
    if (ocultas.has(clave)) return;
    const pts = filas.filter((f) => f[campo] > 0);   // log: los ceros no se pueden dibujar
    if (unir) svg.append("path").datum(pts).attr("fill", "none").attr("stroke", color).attr("stroke-width", 2.2).attr("d", linea((f) => yb(f[campo])));
    svg.append("g").attr("pointer-events", "none").selectAll("circle").data(pts).join("circle")
      .attr("cx", (f) => xb(f.n)).attr("cy", (f) => yb(f[campo])).attr("r", 5.5).attr("fill", color).attr("stroke", "#fff").attr("stroke-width", 1.5);
  };
  serieB("exacto", "comparaciones_exacto", C.quinua, false);
  serieB("lsh", "comparaciones_lsh", C.lago, true);
  if (!ocultas.has("lsh")) {
    svg.append("text").attr("x", xb(ult.n)).attr("y", yb(Math.max(ult.comparaciones_lsh, 1)) + 22).attr("text-anchor", "end")
      .attr("font-size", 12).attr("font-weight", 600).attr("fill", C.lago).text(pct(ult.comparaciones_lsh / ult.pares_teoricos, 2));
  }
  // Guía vertical en el n más cercano, con todos los valores de esa columna.
  const guia = svg.append("line").attr("y1", yb.range()[1]).attr("y2", yb.range()[0]).attr("stroke", C.ichu).attr("stroke-width", 1.5).style("display", "none");
  svg.append("rect").attr("x", x0b).attr("y", yb.range()[1]).attr("width", anchoP).attr("height", yb.range()[0] - yb.range()[1]).attr("fill", "transparent")
    .on("pointermove", (ev) => {
      const px = d3.pointer(ev)[0];
      const f = d3.least(filas, (r) => Math.abs(xb(r.n) - px));
      guia.attr("x1", xb(f.n)).attr("x2", xb(f.n)).style("display", null);
      mostrarTip(`<b>n = ${f.n} archivos</b><br>Todos los pares C(n, 2): <b>${miles(f.pares_teoricos)}</b> (${num(f.tiempo_exacto_s * 1000, 1)} ms)<br>
        Solo candidatos LSH: <b>${miles(f.comparaciones_lsh)}</b> (${num(f.tiempo_lsh_s * 1000, 2)} ms)<br>
        LSH evita el ${pct(1 - f.comparaciones_lsh / f.pares_teoricos, 2)} de las comparaciones`, ev);
    })
    .on("pointerleave", () => { guia.style("display", "none"); ocultarTip(); });

  leyenda(cont, [
    ...tamanos.map((t) => ({ clave: `S${t}`, tipo: "punto", color: colT(t), texto: `|S| = ${t}` })),
    { tipo: "guion", color: C.tinta2, texto: "Ajuste lineal t = c·(k·|S|)" },
    { clave: "teorico", tipo: "guion", color: C.tinta2, texto: "Teórico C(n, 2) = n(n − 1)/2" },
    { clave: "exacto", tipo: "punto", color: C.quinua, texto: "Todos los pares (contadas)" },
    { clave: "lsh", tipo: "linea", color: C.lago, texto: "Solo candidatos LSH (contadas)" },
  ], ocultas, () => pintar("fig5"));
}

// ================================================================== descargas
function descargarSVG(id, cont) {
  let nodo = FIGURAS[id].exportar ? FIGURAS[id].exportar(cont) : cont.querySelector("svg.exp-svg")?.cloneNode(true);
  if (!nodo) { aviso("El gráfico aún no está listo.", true); return; }
  nodo.setAttribute("xmlns", "http://www.w3.org/2000/svg");
  const estilo = document.createElementNS("http://www.w3.org/2000/svg", "style");
  estilo.textContent = `text{font-family:"IBM Plex Sans","Plex",system-ui,sans-serif;fill:${C.tinta}}
    .exp-subt{font-family:"Bricolage Grotesque","Bricolage",sans-serif;font-weight:700;font-size:13px;fill:${C.titicaca}}
    .eje-t{font-size:12.5px;fill:${C.tinta2}}`;
  nodo.insertBefore(estilo, nodo.firstChild);
  const fondo = document.createElementNS("http://www.w3.org/2000/svg", "rect");
  fondo.setAttribute("width", "100%"); fondo.setAttribute("height", "100%"); fondo.setAttribute("fill", "#fff");
  nodo.insertBefore(fondo, estilo.nextSibling);
  const blob = new Blob([new XMLSerializer().serializeToString(nodo)], { type: "image/svg+xml" });
  const a = Object.assign(document.createElement("a"), { href: URL.createObjectURL(blob), download: `${id}_simicode.svg` });
  document.body.appendChild(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}
