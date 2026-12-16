// Punto de entrada del cliente: modos, paneles, carga de lotes y parámetros.
import { estado } from "./estado.js";
import { iniciarEvidencia, recargarHipotesis } from "./evidencia.js";
import { cerrarModal as cerrarModalExperimento, iniciarExperimentos, repintarTodo as repintarExperimentos } from "./experimentos.js";
import { iniciarMetodo } from "./metodo.js";
import { abrirPar, cerrarPar, mostrarVista, moverSeleccion, pintarLote, pintarRanking } from "./revision.js";
import { $, $$, api, aviso, esc, num } from "./util.js";

// ------------------------------------------------------------------ modos
function cambiarModo(modo) {
  $$(".modos button").forEach((b) => b.classList.toggle("activo", b.dataset.modo === modo));
  $$(".modo").forEach((s) => s.classList.toggle("activo", s.id === `modo-${modo}`));
  document.title = { revision: "SimiCode: revisión de entregas", metodo: "SimiCode: cómo se calcula", evidencia: "SimiCode: evidencia" }[modo];
  history.replaceState(null, "", `#${modo}`);
  if (modo === "metodo") iniciarMetodo();
  if (modo === "evidencia") { iniciarEvidencia(); iniciarExperimentos(); }
  if (modo === "revision" && estado.datos && !estado.seleccion) mostrarVista(estado.vista);
}
$$("[data-modo]").forEach((b) => b.addEventListener("click", (ev) => { ev.preventDefault(); cambiarModo(b.dataset.modo); }));

// ------------------------------------------------------------------ paneles
function abrirPanel(nombre) {
  cerrarPaneles();
  $("#velo").hidden = false;
  $(`#panel-${nombre}`).hidden = false;
  if (nombre === "parametros") sincronizarFormulario();
}
function cerrarPaneles() {
  $$(".panel").forEach((p) => (p.hidden = true));
  $("#velo").hidden = true;
  $("#menu-exportar").hidden = true;
}
$$("[data-abrir]").forEach((b) => b.addEventListener("click", () => abrirPanel(b.dataset.abrir)));
$$(".panel .cerrar").forEach((b) => b.addEventListener("click", cerrarPaneles));
$("#velo").addEventListener("click", cerrarPaneles);
$("#visor").addEventListener("click", () => ($("#visor").hidden = true));

// ------------------------------------------------------------------ carga de lotes
async function cargar(cuerpo, etiqueta) {
  cerrarPaneles();
  aviso(`Cargando ${etiqueta}…`);
  document.body.classList.add("cargando");
  try {
    const r = cuerpo instanceof FormData
      ? await api("/api/lotes", { method: "POST", body: cuerpo })
      : await api("/api/lotes", { json: cuerpo });
    estado.lote = r.lote;
    estado.seleccion = null;
    // En lotes pequeños se verifican todos los pares: es barato y no se pierde ninguno.
    estado.params.exhaustivo = r.archivos <= 30;
    if (estado.params.exhaustivo) aviso(`Lote pequeño (${r.archivos} archivos): se verificarán los ${r.archivos * (r.archivos - 1) / 2} pares sin LSH.`);
    estado.filtro = "";
    $("#filtro").value = "";
    await analizar();
    cambiarModo("revision");
  } catch (e) { aviso(e.message, true); }
  document.body.classList.remove("cargando");
}

async function analizar() {
  const t0 = performance.now();
  estado.datos = await api(`/api/lotes/${estado.lote}/analisis`, { json: estado.params });
  pintarLote();
  $$("[data-abrir='parametros'], [data-abrir='buscar'], #btn-exportar").forEach((b) => (b.disabled = false));
  const r = estado.datos.resumen;
  aviso(`${r.archivos} archivos analizados: ${r.pares_sospechosos} pares sobre el umbral`
    + (estado.datos.config.exhaustivo ? ", verificando todos los pares" : "") + ` (${num((performance.now() - t0) / 1000, 1)} s).`);
}

$$("[data-fuente]").forEach((b) => b.addEventListener("click", () =>
  cargar({ fuente: b.dataset.fuente }, b.dataset.fuente === "corpus" ? "el corpus de prueba" : "los ejemplos")));

function subir(archivos) {
  if (!archivos.length) return;
  const fd = new FormData();
  [...archivos].forEach((f) => fd.append("archivos", f, f.name));
  cargar(fd, archivos.length === 1 ? archivos[0].name : `${archivos.length} archivos`);
}
$("#entrada-archivos").addEventListener("change", (ev) => subir(ev.target.files));
$("#entrada-panel").addEventListener("change", (ev) => subir(ev.target.files));
const zona = $("#zona-soltar");
["dragenter", "dragover"].forEach((t) => zona.addEventListener(t, (ev) => { ev.preventDefault(); zona.classList.add("encima"); }));
["dragleave", "drop"].forEach((t) => zona.addEventListener(t, () => zona.classList.remove("encima")));
zona.addEventListener("drop", (ev) => { ev.preventDefault(); subir(ev.dataTransfer.files); });

// ------------------------------------------------------------------ parámetros
const form = $("#form-parametros");
// El código base se interpreta con el lenguaje de las entregas (p. ej. base.java si son Java).
function nombreBase() {
  const primero = estado.datos?.archivos?.[0]?.nombre || "";
  const ext = primero.includes(".") ? primero.slice(primero.lastIndexOf(".")) : ".py";
  return `base${ext}`;
}
function sincronizarFormulario() {
  const p = estado.params;
  form.k.value = p.k; form.num_perm.value = p.num_perm; form.umbral.value = p.umbral;
  form.auto.checked = p.auto; form.exhaustivo.checked = p.exhaustivo;
  form.norm_id.checked = p.norm_id; form.norm_lit.checked = p.norm_lit; form.semilla.value = p.semilla;
  form.min_tokens.value = p.min_tokens; form.codigo_base.value = p.codigo_base;
  if (estado.datos) { form.b.value = estado.datos.config.b; form.r.value = estado.datos.config.r; }
  actualizarSalidas();
}
function actualizarSalidas() {
  $("output[data-para=k]").textContent = form.k.value;
  $("output[data-para=num_perm]").textContent = "";
  $("output[data-para=umbral]").textContent = num(+form.umbral.value, 2);
  form.b.disabled = form.r.disabled = form.auto.checked;
  const b = +form.b.value, r = +form.r.value, k = +form.num_perm.value;
  $("#nota-bandas").textContent = form.auto.checked
    ? "Con la opción automática se eligen b y r que minimizan los falsos positivos y negativos para el umbral."
    : b * r > k ? `b × r = ${b * r} supera las ${k} funciones hash disponibles.` : `Umbral real de la curva S: ${num((1 / b) ** (1 / r))}.`;
}
form.addEventListener("input", actualizarSalidas);
form.addEventListener("submit", async (ev) => {
  ev.preventDefault();
  const p = {
    k: +form.k.value, num_perm: +form.num_perm.value, umbral: +form.umbral.value, auto: form.auto.checked,
    b: +form.b.value, r: +form.r.value, exhaustivo: form.exhaustivo.checked, norm_id: form.norm_id.checked,
    norm_lit: form.norm_lit.checked, semilla: +form.semilla.value,
    min_tokens: +form.min_tokens.value || 0, codigo_base: form.codigo_base.value.trim(),
    nombre_base: nombreBase(),
  };
  if (p.min_tokens < 0 || p.min_tokens > 10000) { aviso("El tamaño mínimo debe estar entre 0 y 10 000 tokens.", true); return; }
  if (!p.auto && p.b * p.r > p.num_perm) { aviso("b × r no puede superar el número de funciones hash.", true); return; }
  estado.params = p;
  cerrarPaneles();
  try { await analizar(); } catch (e) { aviso(e.message, true); }
});

// Presets: llenan el formulario; el usuario confirma con «Volver a analizar».
const PRESETS = {
  tarea: { k: 4, umbral: 0.7, min_tokens: 15, norm_id: true, norm_lit: true },
  proyecto: { k: 6, umbral: 0.85, min_tokens: 60, norm_id: true, norm_lit: true },
  examen: { k: 5, umbral: 0.9, min_tokens: 0, norm_id: false, norm_lit: false },
};
$$("[data-preset]").forEach((b) => b.addEventListener("click", () => {
  const p = PRESETS[b.dataset.preset];
  form.k.value = p.k; form.umbral.value = p.umbral; form.min_tokens.value = p.min_tokens;
  form.norm_id.checked = p.norm_id; form.norm_lit.checked = p.norm_lit;
  actualizarSalidas();
  aviso(`Preset «${b.textContent.trim()}» aplicado. Pulsa «Volver a analizar» para verlo.`);
}));

// ------------------------------------------------------------------ búsqueda
$("#btn-buscar").addEventListener("click", async () => {
  const codigo = $("#texto-buscar").value;
  if (!codigo.trim()) { aviso("Pega primero el código que quieres buscar.", true); return; }
  try {
    const r = await api(`/api/lotes/${estado.lote}/busqueda`, { json: { codigo } });
    $("#resultado-busqueda").innerHTML = `<p class="nota">El índice devolvió <b>${r.candidatos.length}</b> candidatos de ${r.total} entregas,
      así que solo hizo falta comparar con el ${num(100 * r.candidatos.length / r.total, 1)} % del lote.</p>`
      + (r.candidatos.length ? `<table class="tabla"><thead><tr><th>Entrega</th><th>J exacto</th><th>Ĵ estimado</th></tr></thead><tbody>
      ${r.candidatos.map((c) => `<tr><td>${esc(c.archivo)}</td><td class="num">${num(c.j)}</td><td class="num">${num(c.je)}</td></tr>`).join("")}</tbody></table>`
        : `<p>Ninguna entrega se parece lo suficiente a este fragmento.</p>`);
  } catch (e) { aviso(e.message, true); }
});

// ------------------------------------------------------------------ exportar
$("#btn-exportar").addEventListener("click", (ev) => { ev.stopPropagation(); $("#menu-exportar").hidden = !$("#menu-exportar").hidden; });
document.addEventListener("click", () => ($("#menu-exportar").hidden = true));
$$("#menu-exportar a").forEach((a) => a.addEventListener("click", () => {
  window.location.href = `/api/lotes/${estado.lote}/exportar/${a.dataset.formato}`;
}));

// ------------------------------------------------------------------ ranking y vistas
$("#filtro").addEventListener("input", (ev) => { estado.filtro = ev.target.value; pintarRanking(); });
$$(".ranking [data-ver]").forEach((b) => b.addEventListener("click", () => {
  estado.ver = b.dataset.ver;
  $$(".ranking [data-ver]").forEach((x) => x.classList.toggle("activo", x === b));
  pintarRanking();
}));
$$(".escenario-cab [data-vista]").forEach((b) => b.addEventListener("click", () => mostrarVista(b.dataset.vista)));
window.addEventListener("resize", () => {
  if (estado.datos && !estado.seleccion && $("#modo-revision").classList.contains("activo")) mostrarVista(estado.vista);
  if ($("#modo-evidencia").classList.contains("activo")) repintarExperimentos();
});
// Al terminar «Ejecutar experimentos» también se actualiza el bloque de la hipótesis.
document.addEventListener("simicode:experimentos", recargarHipotesis);

document.addEventListener("keydown", (ev) => {
  const escribiendo = ["INPUT", "TEXTAREA", "SELECT"].includes(document.activeElement.tagName);
  if (ev.key === "Escape") {
    if (!$("#visor").hidden) { $("#visor").hidden = true; return; }
    if (cerrarModalExperimento()) return;
    if (!$("#velo").hidden) { cerrarPaneles(); return; }
    if (estado.seleccion && !escribiendo) cerrarPar();
  }
  if (escribiendo || !estado.seleccion) return;
  if (ev.key === "ArrowDown") { ev.preventDefault(); moverSeleccion(1); }
  if (ev.key === "ArrowUp") { ev.preventDefault(); moverSeleccion(-1); }
});

// Abrir el primer par sospechoso desde la consola de pruebas o un enlace (#revision).
window.simicode = { estado, abrirPar };
const inicial = location.hash.replace("#", "");
cambiarModo(["metodo", "evidencia"].includes(inicial) ? inicial : "revision");
