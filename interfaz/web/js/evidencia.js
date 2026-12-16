// Modo Evidencia: validación en vivo, error de MinHash e hipótesis.
// Las figuras del experimento son interactivas y viven en experimentos.js.
import { $, C, api, aviso, esc, lineas, num } from "./util.js";

let iniciado = false;

export function iniciarEvidencia() {
  if (iniciado) return;
  iniciado = true;
  $("#btn-validar").onclick = validar;
  $("#btn-error-k").onclick = medirError;
  cargarExperimentos();
  validar().then(() => medirError(60));
}

async function validar() {
  const btn = $("#btn-validar");
  btn.disabled = true;
  btn.textContent = "Calculando…";
  try {
    const casos = await api("/api/evidencia/validacion");
    const ok = casos.filter((c) => c.coincide === "Sí").length;
    $("#tabla-validacion").innerHTML = `<p class="resumen-val">${ok} de ${casos.length} casos coinciden exactamente.</p>
      <table class="tabla"><thead><tr><th>Caso</th><th>Qué se calcula</th><th>Desarrollo a mano</th><th>Teórico</th><th>Software</th><th></th></tr></thead>
      <tbody>${casos.map((c) => `<tr><td>${c.id}</td><td>${esc(c.caso)}</td><td>${esc(c.desarrollo_a_mano)}</td>
      <td class="num">${coma(c.valor_teorico)}</td><td class="num">${coma(c.valor_software)}</td>
      <td class="${c.coincide === "Sí" ? "ok" : "mal"}">${c.coincide === "Sí" ? "✓ coincide" : "✗ difiere"}</td></tr>`).join("")}</tbody></table>`;
  } catch (e) { aviso(e.message, true); }
  btn.disabled = false;
  btn.textContent = "Volver a ejecutar";
}

async function medirError(repeticiones = 100) {
  if (typeof repeticiones !== "number") repeticiones = 100;
  const btn = $("#btn-error-k");
  btn.disabled = true;
  btn.textContent = "Midiendo…";
  try {
    const f = await api(`/api/evidencia/error-k?repeticiones=${repeticiones}`);
    const ks = f.map((x) => x.k);
    lineas($("#grafico-error"), [
      { puntos: f.map((x) => [x.k, x.error_teorico_esperado]), color: C.tinta2, guiones: "6 4", nombre: "teórico √(2/π)·√(J(1 − J)/k)" },
      { puntos: f.map((x) => [x.k, x.error_abs_medio]), color: C.lago, ancho: 2.6, marcas: true, nombre: "medido" },
    ], { xlog: true, xticks: ks, ydom: [0, d3.max(f, (x) => Math.max(x.error_abs_medio, x.error_teorico_esperado)) * 1.15],
         xtitulo: "Funciones hash k (escala log)", ytitulo: "Error absoluto medio de Ĵ" });
  } catch (e) { aviso(e.message, true); }
  btn.disabled = false;
  btn.textContent = "Medir otra vez con 100 repeticiones";
}

/** Vuelve a leer la hipótesis (tras «Ejecutar experimentos»). */
export async function recargarHipotesis() {
  if (iniciado) await cargarExperimentos();
}

async function cargarExperimentos() {
  let d;
  try { d = await api("/api/evidencia/experimentos"); } catch (e) { aviso(e.message, true); return; }
  const h = d.hipotesis;
  if (h) {
    const s = h.simicode, p = h.pruebas, dec = h.decision;
    const cifra = (v, e, meta, cumple) => `<div><div class="v">${v}</div><div class="e">${e}</div>
      ${meta ? `<div class="m" style="color:${cumple ? C.totora : C.quinua}">${meta}</div>` : ""}</div>`;
    $("#hipotesis").innerHTML = `<div class="cifras-h">
      ${cifra(`${num(100 * s.frac_comparaciones.mediana, 2)} %`, "de los pares se comparan", "meta: menos de 5 %", dec.comparaciones_menor_5pct)}
      ${cifra(`${num(100 * s.recuperacion_vs_exacto.mediana, 1)} %`, "de los pares con J ≥ 0,8 recuperados", "meta: al menos 90 %", dec.recuperacion_vs_exacto_al_menos_90pct)}
      ${cifra(`${num(100 * s.recuperacion.mediana, 1)} %`, "de todas las copias etiquetadas", "meta: al menos 90 %", dec.recuperacion_etiquetados_al_menos_90pct)}
      ${cifra(`${num(100 * s.precision.mediana, 1)} %`, "de precisión")}</div>
      <ul class="decision">
      <li class="${dec.comparaciones_menor_5pct ? "si" : "no"}">Menos del 5 % de comparaciones: prueba de Wilcoxon de una cola, p = ${num(p["wilcoxon_frac_comparaciones_menor_0.05_p"], 7)}.</li>
      <li class="${dec.recuperacion_vs_exacto_al_menos_90pct ? "si" : "no"}">Al menos 90 % de los pares con J ≥ 0,8: p = ${num(p["wilcoxon_recuperacion_vs_exacto_mayor_0.90_p"], 7)}.</li>
      <li class="${dec.recuperacion_etiquetados_al_menos_90pct ? "si" : "no"}">Al menos 90 % de todas las copias etiquetadas: no se cumple. Las copias con muchas sentencias insertadas quedan bajo el umbral; ni comparando todos los pares se supera el ${num(100 * h.exacto_todos_los_pares.recuperacion, 1)} %.</li>
      <li class="si">SimiCode y datasketch no difieren en recuperación (Wilcoxon pareada, p = ${num(p.wilcoxon_pareada_simicode_vs_datasketch_p, 2)}).</li></ul>
      <p class="nota" style="margin-top:.8rem">${h.n_archivos} entregas, ${miles2(h.pares_posibles)} pares posibles, ${h.parametros.repeticiones} repeticiones con semillas fijas.</p>`;
  } else {
    $("#hipotesis").innerHTML = `<p class="nota">Aún no hay resultados. Ejecuta <code>python -m experimentos.ejecutar_todo</code>.</p>`;
  }
}

const coma = (v) => esc(v).replace(/(\d)\.(\d)/g, "$1,$2");
const miles2 = (n) => String(n).replace(/\B(?=(\d{3})+(?!\d))/g, " ");
