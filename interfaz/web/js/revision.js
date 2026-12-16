// Modo Revisión: franja de cifras, ranking, constelación, matriz y comparación de un par.
import { estado } from "./estado.js";
import { $, $$, C, TINTES, api, aviso, esc, estiloEje, miles, mostrarTip, num, ocultarTip, pct, venn } from "./util.js";

let simulacion = null;

export function pintarLote() {
  const d = estado.datos;
  const r = d.resumen;
  $("#bienvenida").hidden = true;
  $("#mesa").hidden = false;
  $("#estado-lote").innerHTML = `${esc(d.origen)}: <b>${r.archivos} archivos</b>`;
  $("#franja").innerHTML = [
    [r.archivos, "archivos"],
    [miles(r.pares_posibles), "pares posibles, C(n, 2)"],
    [r.pares_candidatos, r.porcentaje_comparaciones >= 100 ? "pares revisados (todos)" : `pares revisados (${num(r.porcentaje_comparaciones, 2)} %)`],
    [r.pares_sospechosos, `pares con J ≥ ${num(d.config.umbral, 2)}`],
    [r.grupos, "grupos de copia"],
    [`${r.b} × ${r.r}`, "bandas × filas de LSH"],
    [`${num(r.tiempo_total_s, 2)} s`, "tiempo de análisis"],
  ].map(([v, e]) => `<div><div class="v">${v}</div><div class="e">${e}</div></div>`).join("");
  pintarAjustes();
  pintarRanking();
  pintarGrupos();
  estado.matriz = null;
  if (estado.seleccion && !d.pares.some((p) => p.a === estado.seleccion.a && p.b === estado.seleccion.b)) estado.seleccion = null;
  if (estado.seleccion) abrirPar(estado.seleccion.a, estado.seleccion.b);
  else mostrarVista(estado.vista);
}

// ------------------------------------------------------------------ ajustes activos
function pintarAjustes() {
  const a = estado.datos.ajustes || {};
  const el = $("#ajustes");
  const chips = [];
  if (a.codigo_base) {
    chips.push(`<span class="ajuste">Código base «${esc(a.nombre_base || "base")}»: se descontaron <b>${miles(a.kgramas_descontados)}</b> k-gramas comunes</span>`);
  }
  if (a.min_tokens > 0) {
    chips.push(`<span class="ajuste">Mínimo de ${a.min_tokens} tokens: <b>${a.omitidos_tamano}</b> ${a.omitidos_tamano === 1 ? "entrega omitida" : "entregas omitidas"}</span>`);
  }
  el.hidden = !chips.length;
  el.innerHTML = chips.length ? `<span class="ajustes-etq">Ajustes activos</span>${chips.join("")}` : "";
}

// ------------------------------------------------------------------ riesgo y grupos
function riesgoDe(j, umbral) {
  if (j >= 0.9) return { clase: "alta", texto: "Riesgo alto" };
  if (j >= umbral) return { clase: "media", texto: "Riesgo medio" };
  return { clase: "baja", texto: "Riesgo bajo" };
}

function grupoDePar(p) {
  const g = estado.datos.archivos;
  const ga = g.find((x) => x.nombre === p.a)?.grupo;
  const gb = g.find((x) => x.nombre === p.b)?.grupo;
  return ga !== null && ga !== undefined && ga === gb ? ga : null;
}

// ------------------------------------------------------------------ ranking
function paresVisibles() {
  const f = estado.filtro.toLowerCase();
  return estado.datos.pares.filter((p) => (estado.ver === "todos" || p.sospechoso)
    && (!f || p.a.toLowerCase().includes(f) || p.b.toLowerCase().includes(f)));
}

export function pintarRanking() {
  const lista = $("#lista-pares");
  const pares = paresVisibles();
  const u = estado.datos.config.umbral;
  if (!pares.length) {
    lista.innerHTML = `<li class="vacio">${estado.ver === "sospechosos"
      ? `Ningún par alcanza J ≥ ${num(u, 2)}. Prueba con «Todos» o baja el umbral en Parámetros.`
      : "Ningún par coincide con el filtro."}</li>`;
    return;
  }
  lista.innerHTML = pares.map((p, i) => {
    const sel = estado.seleccion && estado.seleccion.a === p.a && estado.seleccion.b === p.b;
    const r = riesgoDe(p.j, u);
    const g = grupoDePar(p);
    return `<li data-i="${i}" class="${sel ? "sel" : ""}" tabindex="0">
      <div class="cab-par"><span class="riesgo ${r.clase}">${r.texto}</span>${g !== null ? `<span class="grupo-chip">Grupo ${g + 1}</span>` : ""}</div>
      <div class="nombres"><span class="mini-chip a">A</span><span title="${esc(p.a)}">${esc(p.a)}</span>
      <span class="mini-chip b">B</span><span title="${esc(p.b)}">${esc(p.b)}</span></div>
      <div class="medidor"><div class="pista"><i style="width:${100 * p.j}%;background:${p.sospechoso ? C.quinua : C.lago}"></i>
      <u style="left:calc(${100 * u}% - 1px)"></u></div><b>${num(p.j)}</b></div></li>`;
  }).join("");
  $$("li[data-i]", lista).forEach((li) => {
    const p = pares[+li.dataset.i];
    li.onclick = () => abrirPar(p.a, p.b);
    li.onkeydown = (ev) => { if (ev.key === "Enter") abrirPar(p.a, p.b); };
  });
}

function pintarGrupos() {
  const g = estado.datos.grupos;
  $("#grupos").innerHTML = g.length
    ? `<details ${g.length <= 3 ? "open" : ""}><summary><h3>Grupos de copia (${g.length})</h3></summary>
       ${g.map((x, i) => `<p><b>Grupo ${i + 1}</b> (${x.length}): ${x.map(esc).join(", ")}</p>`).join("")}</details>`
    : `<h3>Grupos de copia</h3><p>Ningún grupo supera el umbral.</p>`;
}

// ------------------------------------------------------------------ vistas
export function mostrarVista(v) {
  estado.vista = v;
  $$(".escenario-cab [data-vista]").forEach((b) => b.classList.toggle("activo", b.dataset.vista === v));
  $("#escenario-cab").hidden = false;
  $("#vista-constelacion").hidden = v !== "constelacion";
  $("#vista-matriz").hidden = v !== "matriz";
  $("#vista-par").hidden = true;
  $("#ayuda-vista").textContent = v === "constelacion"
    ? (estado.datos.config.exhaustivo
      ? "Cada punto es una entrega y cada línea, un par verificado. Haz clic en una línea para comparar."
      : "Cada punto es una entrega y cada línea, un par que LSH envió a revisión. Haz clic en una línea para comparar.")
    : "Similitud de todos contra todos, reordenada para que los grupos queden juntos en la diagonal.";
  if (v === "constelacion") requestAnimationFrame(pintarConstelacion);
  else pintarMatriz();
}

function pintarConstelacion() {
  const d = estado.datos;
  const svgEl = $("#grafo");
  const { width: W, height: H } = svgEl.getBoundingClientRect();
  const svg = d3.select(svgEl);
  svg.selectAll("*").remove();
  if (simulacion) simulacion.stop();
  const nodos = d.archivos.map((a) => ({ ...a, id: a.nombre }));
  const enGrupo = new Set(d.grupos.flat());
  const aristas = d.pares.map((p) => ({ source: p.a, target: p.b, j: p.j, sospechoso: p.sospechoso, a: p.a, b: p.b }));
  const radio = d3.scaleSqrt().domain(d3.extent(nodos, (n) => n.kgramas)).range(nodos.length > 60 ? [3, 7] : [7, 14]);
  const etiquetas = nodos.length <= 30;

  const capa = svg.append("g");
  svg.call(d3.zoom().scaleExtent([0.3, 5]).on("zoom", (ev) => capa.attr("transform", ev.transform)));
  const lin = capa.append("g").selectAll("line").data(aristas).join("line").attr("class", "arista")
    .attr("stroke", (e) => (e.sospechoso ? C.quinua : "#AEBDC9"))
    .attr("stroke-opacity", (e) => (e.sospechoso ? 0.85 : 0.6))
    .attr("stroke-width", (e) => 1 + 5 * e.j)
    .on("mousemove", (ev, e) => mostrarTip(`${esc(e.a)}<br>${esc(e.b)}<br>J = <b>${num(e.j)}</b>`, ev))
    .on("mouseleave", ocultarTip)
    .on("click", (_ev, e) => { ocultarTip(); abrirPar(e.a, e.b); });
  const nod = capa.append("g").selectAll("circle").data(nodos).join("circle").attr("class", "nodo")
    .attr("r", (n) => radio(n.kgramas))
    .attr("fill", (n) => (enGrupo.has(n.id) ? C.titicaca : "#fff"))
    .attr("stroke", (n) => (enGrupo.has(n.id) ? "#fff" : "#8FA3B5")).attr("stroke-width", 1.6)
    .on("mousemove", (ev, n) => mostrarTip(`<b>${esc(n.nombre)}</b><br>${n.lineas} líneas, ${n.kgramas} k-gramas distintos`
      + (n.grupo !== null && n.grupo !== undefined ? `<br>Grupo ${n.grupo + 1}` : ""), ev))
    .on("mouseleave", ocultarTip)
    .on("click", (_ev, n) => { $("#filtro").value = n.nombre; estado.filtro = n.nombre; estado.ver = "todos";
      $$(".ranking [data-ver]").forEach((b) => b.classList.toggle("activo", b.dataset.ver === "todos")); pintarRanking(); })
    .call(d3.drag()
      .on("start", (ev, n) => { if (!ev.active) simulacion.alphaTarget(0.2).restart(); n.fx = n.x; n.fy = n.y; })
      .on("drag", (ev, n) => { n.fx = ev.x; n.fy = ev.y; })
      .on("end", (ev, n) => { if (!ev.active) simulacion.alphaTarget(0); n.fx = null; n.fy = null; }));
  const txt = etiquetas ? capa.append("g").selectAll("text").data(nodos).join("text").text((n) => n.nombre).attr("dy", -12).attr("text-anchor", "middle") : null;

  simulacion = d3.forceSimulation(nodos)
    .force("enlace", d3.forceLink(aristas).id((n) => n.id)
      .distance((e) => (nodos.length > 60 ? 18 : 70) + (nodos.length > 60 ? 90 : 160) * (1 - e.j))
      .strength((e) => (e.sospechoso ? 0.9 : 0.15)))
    .force("carga", d3.forceManyBody().strength(nodos.length > 60 ? -26 : -700))
    .force("centro", d3.forceCenter(W / 2, H / 2))
    .force("x", d3.forceX(W / 2).strength(0.05)).force("y", d3.forceY(H / 2).strength(0.07))
    .force("choque", d3.forceCollide().radius((n) => radio(n.kgramas) + 2))
    .on("tick", () => {
      lin.attr("x1", (e) => e.source.x).attr("y1", (e) => e.source.y).attr("x2", (e) => e.target.x).attr("y2", (e) => e.target.y);
      nod.attr("cx", (n) => n.x).attr("cy", (n) => n.y);
      if (txt) txt.attr("x", (n) => n.x).attr("y", (n) => n.y);
    });
  $("#leyenda-grafo").innerHTML = `
    <span><i style="width:12px;height:12px;border-radius:50%;background:${C.titicaca}"></i>entrega que pertenece a un grupo de copia</span>
    <span><i style="width:12px;height:12px;border-radius:50%;border:1.6px solid #8FA3B5"></i>entrega sin pares sospechosos</span>
    <span><i style="width:22px;height:4px;background:${C.quinua}"></i>par con J ≥ ${num(d.config.umbral, 2)} (más gruesa, más parecida)</span>
    <span><i style="width:22px;height:2px;background:#AEBDC9"></i>par revisado bajo el umbral</span>`;
}

async function pintarMatriz() {
  try {
    if (!estado.matriz) estado.matriz = await api(`/api/lotes/${estado.lote}/matriz`);
  } catch (e) { aviso(e.message, true); return; }
  const m = estado.matriz;
  const n = m.nombres.length;
  const cont = $(".matriz-cont");
  const lado = Math.min(cont.clientWidth - 10, window.innerHeight - 260, 760);
  const celda = Math.max(1, Math.floor(lado / n));
  const cv = $("#lienzo-matriz");
  cv.width = cv.height = celda * n;
  cv.style.width = cv.style.height = `${celda * n}px`;
  const ctx = cv.getContext("2d");
  const color = d3.scaleLinear().domain([0, 0.3, 0.6, 0.85, 1]).range(["#FFFFFF", "#CFE1EF", "#6FA8D3", C.lago, C.titicaca]);
  for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) { ctx.fillStyle = color(m.z[i][j]); ctx.fillRect(j * celda, i * celda, celda, celda); }
  cv.onmousemove = (ev) => {
    const r = cv.getBoundingClientRect();
    const j = Math.floor((ev.clientX - r.left) / celda), i = Math.floor((ev.clientY - r.top) / celda);
    if (i >= 0 && j >= 0 && i < n && j < n) mostrarTip(`${esc(m.nombres[i])}<br>${esc(m.nombres[j])}<br>J = <b>${num(m.z[i][j])}</b>`, ev);
  };
  cv.onmouseleave = ocultarTip;
  cv.onclick = (ev) => {
    const r = cv.getBoundingClientRect();
    const j = Math.floor((ev.clientX - r.left) / celda), i = Math.floor((ev.clientY - r.top) / celda);
    if (i !== j && i < n && j < n) { ocultarTip(); const [a, b] = [m.nombres[i], m.nombres[j]].sort(); abrirPar(a, b); }
  };
  pintarHistograma(m.valores);
}

function pintarHistograma(valores) {
  const svgEl = $("#histograma");
  svgEl.style.width = "100%";
  svgEl.style.height = "300px";
  const svg = d3.select(svgEl);
  svg.selectAll("*").remove();
  const { width: W, height: H } = svgEl.getBoundingClientRect();
  const m = { t: 10, r: 10, b: 40, l: 46 };
  const bins = d3.bin().domain([0, 1]).thresholds(40)(valores);
  const x = d3.scaleLinear().domain([0, 1]).range([m.l, W - m.r]);
  const y = d3.scaleSymlog().domain([0, d3.max(bins, (b) => b.length)]).range([H - m.b, m.t]);
  const u = estado.datos.config.umbral;
  svg.append("g").selectAll("rect").data(bins).join("rect")
    .attr("x", (b) => x(b.x0) + 1).attr("width", (b) => Math.max(0, x(b.x1) - x(b.x0) - 2))
    .attr("y", (b) => y(b.length)).attr("height", (b) => y(0) - y(b.length)).attr("rx", 2)
    .attr("fill", (b) => (b.x0 >= u - 1e-9 ? C.quinua : C.lago))
    .on("mousemove", (ev, b) => mostrarTip(`J entre ${num(b.x0, 3)} y ${num(b.x1, 3)}<br><b>${b.length}</b> pares`, ev))
    .on("mouseleave", ocultarTip);
  svg.append("line").attr("x1", x(u)).attr("x2", x(u)).attr("y1", m.t).attr("y2", H - m.b).attr("stroke", C.ichu).attr("stroke-width", 2).attr("stroke-dasharray", "5 4");
  svg.append("g").attr("transform", `translate(0,${H - m.b})`).call(d3.axisBottom(x).ticks(5).tickFormat((v) => num(v, 1))).call(estiloEje);
  const marcas = [0, 1, 10, 100, 1000, 10000, 100000].filter((v) => v <= y.domain()[1] * 1.01);
  svg.append("g").attr("transform", `translate(${m.l},0)`)
    .call(d3.axisLeft(y).tickValues(marcas).tickFormat((v) => miles(v))).call(estiloEje);
  svg.append("text").attr("x", (W + m.l) / 2).attr("y", H - 6).attr("text-anchor", "middle").attr("font-size", 12).attr("fill", C.tinta2).text("Jaccard exacto (pares por intervalo, escala log)");
}

// ------------------------------------------------------------------ comparación de un par
export async function abrirPar(a, b) {
  estado.seleccion = { a, b };
  pintarRanking();
  const cont = $("#vista-par");
  cont.classList.add("cargando");
  let p;
  try { p = await api(`/api/lotes/${estado.lote}/par?a=${encodeURIComponent(a)}&b=${encodeURIComponent(b)}`); }
  catch (e) { aviso(e.message, true); cont.classList.remove("cargando"); return; }
  if (simulacion) simulacion.stop();
  $("#escenario-cab").hidden = true;
  $("#vista-constelacion").hidden = true;
  $("#vista-matriz").hidden = true;
  cont.hidden = false;
  cont.classList.remove("cargando");
  cont.scrollTop = 0;
  const alto = p.j >= p.umbral;
  const c = p.conjuntos;
  cont.innerHTML = `
    <div class="par-cab">
      <button class="btn-texto" id="volver">← Volver a la ${estado.vista === "matriz" ? "matriz" : "constelación"}</button>
      <div class="archivos"><span><span class="chip a">A</span>${esc(p.a)}</span><span><span class="chip b">B</span>${esc(p.b)}</span></div>
      <span class="atajos"><kbd>↑</kbd> <kbd>↓</kbd> cambiar de par &nbsp;&nbsp; <kbd>Esc</kbd> volver</span>
    </div>
    <div class="lectura">
      <div class="j">${num(p.j)}<small>índice de Jaccard exacto</small></div>
      <div><span class="veredicto ${alto ? "alto" : "bajo"}">${alto ? "Supera el umbral: conviene revisarlo" : "Bajo el umbral"}</span>
        <div class="regla"><i style="width:${100 * p.j}%;background:${alto ? C.quinua : C.lago}"></i><u style="left:calc(${100 * p.umbral}% - 1px)"></u></div>
        <div class="detalle">MinHash lo estima en <b>${num(p.je)}</b> (banda del 95 %: ${num(p.banda[0], 2)} a ${num(p.banda[1], 2)}).
        El ${pct(p.contencion_ab)} de los k-gramas de A aparece en B y el ${pct(p.contencion_ba)} de los de B aparece en A.
        LSH ${p.candidato ? "lo envió a revisión" : "no lo envió a revisión"}. La marca dorada es el umbral ${num(p.umbral, 2)}.</div></div>
    </div>
    <div class="par-medio">
      <div><h3>Inclusión-exclusión</h3><div id="venn-par"></div>
        <div class="formula">|A ∪ B| = ${c["|A|"]} + ${c["|B|"]} − ${c["|A∩B|"]} = ${c["|A∪B|"]}<br>J = ${c["|A∩B|"]} / ${c["|A∪B|"]} = <b>${num(p.j, 4)}</b></div></div>
      <div><h3>Bloques de código compartido</h3>
        ${p.bloques.length ? `<ul class="bloques">${p.bloques.map((bl) => `<li data-b="${bl.id}">
          <i style="background:${TINTES[bl.id % TINTES.length]}"></i>
          <span>Líneas ${bl.a[0]} a ${bl.a[1]} de A con ${bl.b[0]} a ${bl.b[1]} de B</span><small>${bl.kgramas} k-gramas</small></li>`).join("")}</ul>
          <p class="nota" style="margin-top:.5rem">El ${pct(p.cobertura[0])} de las líneas de A y el ${pct(p.cobertura[1])} de las de B están en algún bloque. Pasa el cursor por un bloque para aislarlo.</p>`
        : `<p class="nota">No hay fragmentos comunes de al menos dos k-gramas seguidos.</p>`}</div>
    </div>
    <div class="codigos">
      <div><div class="codigo-etq"><span class="chip a">A</span>${esc(p.a)}</div><div class="codigo" id="cod-a">${codigo(p.codigo_a, p.bloque_linea_a)}</div></div>
      <div><div class="codigo-etq"><span class="chip b">B</span>${esc(p.b)}</div><div class="codigo" id="cod-b">${codigo(p.codigo_b, p.bloque_linea_b)}</div></div>
    </div>
    <details class="tokens"><summary>Ver lo que compara el algoritmo (tokens normalizados)</summary>
      <p class="nota">A</p><pre>${esc(p.normalizado_a)}</pre><p class="nota">B</p><pre>${esc(p.normalizado_b)}</pre></details>`;
  venn($("#venn-par"), c);
  $("#volver").onclick = cerrarPar;
  $$(".bloques li", cont).forEach((li) => {
    const id = li.dataset.b;
    li.onmouseenter = () => aislar(id);
    li.onmouseleave = () => aislar(null);
    li.onclick = () => {
      for (const lado of ["#cod-a", "#cod-b"]) {
        const ln = $(`${lado} .ln[data-b="${id}"]`);
        if (ln) $(lado).scrollTo({ top: ln.offsetTop - 40, behavior: "smooth" });
      }
    };
  });
}

function codigo(lineas, bloques) {
  return lineas.map((t, i) => {
    const b = bloques[i + 1];
    const fondo = b !== undefined ? `style="background:${TINTES[b % TINTES.length]}" data-b="${b}"` : "";
    return `<div class="ln" ${fondo}><span>${i + 1}</span><span>${esc(t) || " "}</span></div>`;
  }).join("");
}

function aislar(id) {
  $$("#vista-par .ln").forEach((ln) => ln.classList.toggle("dim", id !== null && ln.dataset.b !== id));
}

export function cerrarPar() {
  estado.seleccion = null;
  pintarRanking();
  mostrarVista(estado.vista);
}

export function moverSeleccion(delta) {
  if (!estado.seleccion) return;
  const pares = paresVisibles();
  const i = pares.findIndex((p) => p.a === estado.seleccion.a && p.b === estado.seleccion.b);
  const sig = pares[i + delta];
  if (sig) {
    abrirPar(sig.a, sig.b);
    const li = $(`#lista-pares li[data-i="${i + delta}"]`);
    if (li) li.scrollIntoView({ block: "nearest" });
  }
}
