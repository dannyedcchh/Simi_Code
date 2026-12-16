// Utilidades compartidas: API, formato, avisos, tooltip y gráficos con D3.
export const C = {
  titicaca: "#17324F", lago: "#2E7FB8", quinua: "#C2407A", ichu: "#D9A441", totora: "#5E7F2A",
  tinta: "#1D2733", tinta2: "#5A6B7B", niebla: "#D3DCE2", niebla2: "#E6ECF0",
};
// Tintes para los bloques coincidentes (mismo orden que nucleo/fragmentos.py).
export const TINTES = ["#F6D7E4", "#F7E6C4", "#D5E6F3", "#E1EAD0", "#E8DDF0", "#F9E9DA",
  "#D3ECEA", "#EFD9D2", "#E4E9F2", "#EEF0D2"];

export const num = (x, d = 3) => Number(x).toFixed(d).replace(".", ",");
export const pct = (x, d = 0) => `${num(100 * x, d)} %`;
export const miles = (n) => Number(n).toLocaleString("es-PE").replace(/,/g, " ");
export const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
export const $ = (sel, raiz = document) => raiz.querySelector(sel);
export const $$ = (sel, raiz = document) => [...raiz.querySelectorAll(sel)];

export async function api(ruta, opciones = {}) {
  const init = { ...opciones };
  if (opciones.json !== undefined) {
    init.method = init.method || "POST";
    init.headers = { "Content-Type": "application/json" };
    init.body = JSON.stringify(opciones.json);
  }
  const r = await fetch(ruta, init);
  const datos = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(datos.error || `Error ${r.status} al consultar ${ruta}`);
  return datos;
}

let temporizador;
export function aviso(texto, error = false) {
  const el = $("#aviso");
  el.textContent = texto;
  el.classList.toggle("error", error);
  el.hidden = false;
  clearTimeout(temporizador);
  temporizador = setTimeout(() => (el.hidden = true), error ? 6000 : 3000);
}

const tip = document.createElement("div");
tip.className = "tooltip";
tip.hidden = true;
document.body.appendChild(tip);
export function mostrarTip(html, ev) {
  tip.innerHTML = html;
  tip.hidden = false;
  const x = Math.min(ev.clientX + 14, window.innerWidth - tip.offsetWidth - 10);
  const y = Math.min(ev.clientY + 14, window.innerHeight - tip.offsetHeight - 10);
  tip.style.left = `${x}px`;
  tip.style.top = `${y}px`;
}
export const ocultarTip = () => (tip.hidden = true);

export function debounce(f, ms = 300) {
  let t;
  return (...a) => { clearTimeout(t); t = setTimeout(() => f(...a), ms); };
}

/** Diagrama de Venn de inclusión-exclusión en un <svg> (o contenedor) dado. */
export function venn(contenedor, c, ancho = 300) {
  const alto = ancho * 0.62;
  const r = alto * 0.42, cy = alto * 0.55, cx1 = ancho * 0.36, cx2 = ancho * 0.64;
  contenedor.innerHTML = `<svg viewBox="0 0 ${ancho} ${alto}" width="100%" role="img"
    aria-label="Diagrama de Venn: ${c["|A−B|"]} solo en A, ${c["|A∩B|"]} en ambos, ${c["|B−A|"]} solo en B">
    <circle cx="${cx1}" cy="${cy}" r="${r}" fill="${C.lago}" fill-opacity=".22" stroke="${C.lago}" stroke-width="2"/>
    <circle cx="${cx2}" cy="${cy}" r="${r}" fill="${C.quinua}" fill-opacity=".22" stroke="${C.quinua}" stroke-width="2"/>
    <text x="${cx1 - r * 0.45}" y="${cy + 8}" text-anchor="middle" class="vn">${c["|A−B|"]}</text>
    <text x="${ancho / 2}" y="${cy + 8}" text-anchor="middle" class="vn">${c["|A∩B|"]}</text>
    <text x="${cx2 + r * 0.45}" y="${cy + 8}" text-anchor="middle" class="vn">${c["|B−A|"]}</text>
    <text x="${cx1 - r * 0.7}" y="${cy - r * 0.78}" fill="${C.lago}" font-weight="800" font-family="Bricolage">A</text>
    <text x="${cx2 + r * 0.62}" y="${cy - r * 0.78}" fill="${C.quinua}" font-weight="800" font-family="Bricolage">B</text>
    <style>.vn{font-family:Bricolage,sans-serif;font-weight:800;font-size:22px;fill:${C.titicaca}}</style></svg>`;
}

/** Gráfico de líneas sencillo con ejes, rejilla suave y tooltip. */
export function lineas(svgEl, series, opciones = {}) {
  const svg = d3.select(svgEl);
  svg.selectAll("*").remove();
  const { width: W, height: H } = svgEl.getBoundingClientRect();
  const m = { t: 20, r: 20, b: 46, l: 56, ...(opciones.margen || {}) };
  const todos = series.flatMap((s) => s.puntos);
  const x = (opciones.xlog ? d3.scaleLog() : d3.scaleLinear())
    .domain(opciones.xdom || d3.extent(todos, (p) => p[0])).range([m.l, W - m.r]);
  const y = d3.scaleLinear().domain(opciones.ydom || [0, d3.max(todos, (p) => p[1]) * 1.1]).nice().range([H - m.b, m.t]);
  const fmt = (v) => String(+v.toFixed(3)).replace(".", ",");
  const ejeX = d3.axisBottom(x).ticks(6).tickFormat(fmt).tickSizeOuter(0);
  if (opciones.xticks) ejeX.tickValues(opciones.xticks);
  svg.append("g").attr("transform", `translate(0,${H - m.b})`).call(ejeX).call(estiloEje);
  svg.append("g").attr("transform", `translate(${m.l},0)`)
    .call(d3.axisLeft(y).ticks(5).tickFormat(fmt).tickSize(-(W - m.l - m.r))).call(estiloEje)
    .call((g) => g.selectAll(".tick line").attr("stroke", C.niebla2));
  if (opciones.xtitulo) svg.append("text").attr("x", (m.l + W - m.r) / 2).attr("y", H - 8).attr("text-anchor", "middle").attr("class", "eje-t").text(opciones.xtitulo);
  if (opciones.ytitulo) svg.append("text").attr("transform", `rotate(-90)`).attr("x", -(m.t + H - m.b) / 2).attr("y", 15).attr("text-anchor", "middle").attr("class", "eje-t").text(opciones.ytitulo);
  svg.selectAll(".eje-t").attr("fill", C.tinta2).attr("font-size", 12.5);
  if (opciones.antes) opciones.antes(svg, x, y);
  const linea = d3.line().x((p) => x(p[0])).y((p) => y(p[1]));
  for (const s of series) {
    svg.append("path").datum(s.puntos).attr("fill", "none").attr("stroke", s.color)
      .attr("stroke-width", s.ancho || 2.2).attr("stroke-dasharray", s.guiones || null).attr("d", linea);
    if (s.marcas) {
      svg.append("g").selectAll("circle").data(s.puntos).join("circle")
        .attr("cx", (p) => x(p[0])).attr("cy", (p) => y(p[1])).attr("r", 5).attr("fill", s.color)
        .attr("stroke", "#fff").attr("stroke-width", 2)
        .on("mousemove", (ev, p) => mostrarTip(`${esc(s.nombre)}<br>${fmt(p[0])} → <b>${fmt(p[1])}</b>`, ev))
        .on("mouseleave", ocultarTip);
    }
  }
  // Leyenda directa arriba a la derecha.
  const ley = svg.append("g").attr("transform", `translate(${W - m.r - 10},${m.t + 4})`);
  series.filter((s) => s.nombre).forEach((s, i) => {
    const g = ley.append("g").attr("transform", `translate(0,${i * 19})`);
    g.append("line").attr("x1", -22).attr("x2", -4).attr("y1", 0).attr("y2", 0).attr("stroke", s.color).attr("stroke-width", 2.5).attr("stroke-dasharray", s.guiones || null);
    g.append("text").attr("x", -28).attr("y", 4).attr("text-anchor", "end").attr("font-size", 12).attr("fill", C.tinta).text(s.nombre);
  });
  if (opciones.despues) opciones.despues(svg, x, y);
  return { x, y, svg };
}

export function estiloEje(g) {
  g.selectAll(".domain").attr("stroke", C.niebla);
  g.selectAll(".tick text").attr("fill", C.tinta2).attr("font-size", 11.5).attr("font-family", "Plex, sans-serif");
  g.selectAll(".tick line").attr("stroke", C.niebla);
}

export const probCandidato = (s, b, r) => 1 - (1 - s ** r) ** b;
