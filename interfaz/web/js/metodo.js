// Modo Método: explicación interactiva del cálculo y laboratorio de bandas LSH.
import { $, $$, C, api, aviso, debounce, esc, lineas, num, probCandidato, venn } from "./util.js";

const RESERVADAS = new Set(["def", "return", "for", "in", "if", "else", "elif", "while", "import", "from", "class",
  "print", "len", "range", "and", "or", "not", "True", "False", "None", "int", "void", "public", "static"]);

let iniciado = false;

export function iniciarMetodo() {
  if (iniciado) { pintarCurva(); return; }
  iniciado = true;
  const recalcular = debounce(calcular, 280);
  ["#frag-a", "#frag-b"].forEach((s) => $(s).addEventListener("input", recalcular));
  for (const [id, salida] of [["#k-metodo", "#k-salida"], ["#nf-metodo", "#nf-salida"]]) {
    $(id).addEventListener("input", () => { $(salida).textContent = $(id).value; recalcular(); });
  }
  // Índice que sigue a la etapa visible.
  const obs = new IntersectionObserver((ent) => {
    ent.forEach((e) => { if (e.isIntersecting) $$(".indice a").forEach((a) => a.classList.toggle("activo", a.hash === `#${e.target.id}`)); });
  }, { rootMargin: "-30% 0px -60% 0px" });
  $$(".etapas article").forEach((a) => obs.observe(a));
  iniciarLaboratorio();
  calcular();
}

async function calcular() {
  let d;
  try {
    d = await api("/api/metodo/paso-a-paso", { json: { a: $("#frag-a").value, b: $("#frag-b").value, k: +$("#k-metodo").value, funciones: +$("#nf-metodo").value } });
  } catch (e) { aviso(e.message, true); return; }
  const k = +$("#k-metodo").value;
  const ficha = (t) => `<span class="ficha ${t === "ID" ? "id" : t === "NUM" || t === "STR" ? "lit" : RESERVADAS.has(t) ? "kw" : ""}">${esc(t)}</span>`;

  $("#c1").innerHTML = `<p>Se descartan los comentarios y los espacios. Cada nombre se reemplaza por <span class="ficha id">ID</span>,
    cada número por <span class="ficha lit">NUM</span> y cada texto por <span class="ficha lit">STR</span>; las palabras reservadas y los
    símbolos se conservan porque describen la estructura del programa. Dos programas que solo difieren en nombres quedan iguales.</p>
    <div class="dos"><div><div class="etq"><span class="chip a">A</span>${d.tokens_a.length} tokens</div><div class="fichas">${d.tokens_a.map(ficha).join("") || "(vacío)"}</div></div>
    <div><div class="etq"><span class="chip b">B</span>${d.tokens_b.length} tokens</div><div class="fichas">${d.tokens_b.map(ficha).join("") || "(vacío)"}</div></div></div>`;

  const ambos = d.kgramas.filter((g) => g.a && g.b).length;
  $("#c2").innerHTML = `<p>Un k-grama es una secuencia de ${k} tokens seguidos. Una secuencia de L tokens tiene L − k + 1 de ellos:
    A tiene ${d.tokens_a.length} − ${k} + 1 = <b>${d.n_kgramas[0]}</b> y B tiene <b>${d.n_kgramas[1]}</b>. Al quitar repetidos quedan los conjuntos
    A (${d.conjuntos["|A|"]} elementos) y B (${d.conjuntos["|B|"]} elementos).</p>
    <div class="leyenda-linea"><span><i style="background:#F7E6C4;border-color:${C.ichu}"></i>en A y en B (${ambos})</span>
    <span><i style="background:#D5E6F3;border-color:#9CC3E2"></i>solo en A (${d.conjuntos["|A−B|"]})</span>
    <span><i style="background:#F6D7E4;border-color:#E3A3BF"></i>solo en B (${d.conjuntos["|B−A|"]})</span></div>
    <div class="kgramas">${d.kgramas.map((g) => `<span class="kg ${g.a && g.b ? "ambos" : g.a ? "solo-a" : "solo-b"}">${esc(g.g)}</span>`).join("")}</div>`;

  const c = d.conjuntos;
  $("#c3").innerHTML = `<div class="jaccard-fila"><div id="venn-metodo"></div><div>
    <p>El índice de Jaccard mide qué fracción de todos los k-gramas distintos es compartida. Por el principio de inclusión-exclusión
    no hace falta construir la unión: basta con contar la intersección.</p>
    <div class="formula">|A ∩ B| = ${c["|A∩B|"]}<br>|A ∪ B| = |A| + |B| − |A ∩ B| = ${c["|A|"]} + ${c["|B|"]} − ${c["|A∩B|"]} = ${c["|A∪B|"]}<br>
    J(A, B) = ${c["|A∩B|"]} / ${c["|A∪B|"]} = <b>${num(d.j, 4)}</b></div></div></div>`;
  venn($("#venn-metodo"), c);

  $("#c4").innerHTML = `<p>Cada función h<sub>i</sub>(x) = (a<sub>i</sub>·x + b<sub>i</sub>) mod (2<sup>61</sup> − 1) desordena los k-gramas al azar.
    El menor de A coincide con el menor de B exactamente cuando el menor de toda la unión A ∪ B está en la intersección,
    y eso ocurre con probabilidad J. Contar coincidencias estima J sin comparar los conjuntos completos.</p>
    <div class="funciones"><div class="f cab"><span>Función</span><span>k-grama con menor hash en A</span><span>en B</span><span>¿Igual?</span></div>
    ${d.funciones.map((f) => `<div class="f"><span>h${f.i}</span><span title="${esc(f.a ?? "")}">${esc(f.a ?? "—")}</span><span title="${esc(f.b ?? "")}">${esc(f.b ?? "—")}</span>
    <span class="${f.igual ? "si" : "no"}">${f.igual ? "sí" : "no"}</span></div>`).join("")}</div>
    <div class="formula">Ĵ = ${d.funciones.filter((f) => f.igual).length} / ${d.funciones.length} = <b>${num(d.je, 4)}</b>, frente a J = ${num(d.j, 4)}.
    <br>Error típico esperado con ${d.funciones.length} funciones: √(J(1 − J)/k) = ${num(d.error, 4)}</div>`;

  $("#c5").innerHTML = `<p>Comparar cada entrega con todas las demás cuesta C(n, 2) = n(n − 1)/2 cálculos. LSH divide la firma de 128
    valores en b = ${d.lsh.b} bandas de r = ${d.lsh.r} filas y guarda cada banda en una tabla hash: solo los pares que coinciden por completo
    en alguna banda pasan a revisión. Una banda coincide con probabilidad s<sup>r</sup> (principio de multiplicación), ninguna con
    (1 − s<sup>r</sup>)<sup>b</sup>, y por complemento:</p>
    <div class="formula">P(candidato) = 1 − (1 − ${num(d.j)}<sup>${d.lsh.r}</sup>)<sup>${d.lsh.b}</sup> = <b>${num(d.lsh.p, 4)}</b></div>`;
}

// ------------------------------------------------------------------ laboratorio
const KS = [16, 32, 64, 128, 256, 512];
let lab = { k: 128, t: 0.8, b: 9, r: 13, opt: { b: 9, r: 13 }, fp: 0, fn: 0, real: 0 };

function iniciarLaboratorio() {
  const actualizar = debounce(async () => {
    lab.k = KS[+$("#lab-k").value];
    lab.t = +$("#lab-t").value / 100;
    $("#lab-k-salida").textContent = lab.k;
    $("#lab-t-salida").textContent = num(lab.t, 2);
    try {
      const o = await api(`/api/metodo/lsh?num_perm=${lab.k}&umbral=${lab.t}`);
      lab.opt = o;
      if (!$("#lab-manual").checked) { $("#lab-b").value = o.b; $("#lab-r").value = o.r; }
    } catch (e) { aviso(e.message, true); }
    $("#lab-b").max = lab.k;
    $("#lab-r").max = lab.k;
    pintarCurva();
  }, 120);
  ["#lab-k", "#lab-t"].forEach((s) => $(s).addEventListener("input", actualizar));
  ["#lab-b", "#lab-r"].forEach((s) => $(s).addEventListener("input", pintarCurva));
  $("#lab-manual").addEventListener("change", (ev) => {
    $("#lab-b").disabled = $("#lab-r").disabled = !ev.target.checked;
    if (!ev.target.checked) { $("#lab-b").value = lab.opt.b; $("#lab-r").value = lab.opt.r; }
    pintarCurva();
  });
  actualizar();
}

function integrar(f, a, b, n = 200) {
  if (b <= a) return 0;
  const h = (b - a) / n;
  let s = 0.5 * (f(a) + f(b));
  for (let i = 1; i < n; i++) s += f(a + i * h);
  return s * h;
}

function pintarCurva() {
  let b = +$("#lab-b").value, r = +$("#lab-r").value;
  if (b * r > lab.k) { r = Math.max(1, Math.floor(lab.k / b)); $("#lab-r").value = r; }
  $("#lab-b-salida").textContent = b;
  $("#lab-r-salida").textContent = r;
  const t = lab.t;
  const fp = integrar((s) => probCandidato(s, b, r), 0, t);
  const fn = integrar((s) => 1 - probCandidato(s, b, r), t, 1);
  $("#lab-cifras").innerHTML = `<dt>Funciones usadas</dt><dd>${b * r} de ${lab.k}</dd>
    <dt>Umbral real (1/b)<sup>1/r</sup></dt><dd>${num((1 / b) ** (1 / r))}</dd>
    <dt>Área de falsos positivos</dt><dd>${num(fp, 4)}</dd><dt>Área de falsos negativos</dt><dd>${num(fn, 4)}</dd>`;
  const xs = d3.range(0, 1.0001, 0.005);
  const curva = xs.map((s) => [s, probCandidato(s, b, r)]);
  if (!$("#curva-s").getBoundingClientRect().width) return;
  lineas($("#curva-s"), [{ puntos: curva, color: C.lago, ancho: 3 }], {
    xdom: [0, 1], ydom: [0, 1], xtitulo: "Similitud de Jaccard s", ytitulo: "P(el par llega a revisión)",
    antes: (svg, x, y) => {
      const izq = curva.filter((p) => p[0] <= t);
      const der = curva.filter((p) => p[0] >= t);
      svg.append("path").datum(izq).attr("fill", C.quinua).attr("fill-opacity", 0.22)
        .attr("d", d3.area().x((p) => x(p[0])).y0(y(0)).y1((p) => y(p[1])));
      svg.append("path").datum(der).attr("fill", C.lago).attr("fill-opacity", 0.16)
        .attr("d", d3.area().x((p) => x(p[0])).y0(y(1)).y1((p) => y(p[1])));
      svg.append("line").attr("x1", x(t)).attr("x2", x(t)).attr("y1", y(0)).attr("y2", y(1)).attr("stroke", C.ichu).attr("stroke-width", 2).attr("stroke-dasharray", "6 4");
      svg.append("text").attr("x", x(t) + 6).attr("y", y(0.04)).attr("fill", C.tinta2).attr("font-size", 12).text(`umbral ${num(t, 2)}`);
    },
  });
}
