"""Capa de servicio: traduce los objetos del núcleo a estructuras JSON para la API.

Arquitectura en capas de SimiCode:

    núcleo (modelo matemático, sin dependencias)
        ↑
    servicio (este módulo: casos de uso y conversión a JSON)
        ↑
    API REST (app.py, Flask)
        ↑
    cliente web (interfaz/web: HTML + CSS + JavaScript con D3)

El núcleo no conoce la interfaz; la misma lógica sirve a la API, a la línea
de comandos (cli.py) y a los experimentos.
"""
from __future__ import annotations

import csv as _csv
import json as _json
import os
import random as _random
import subprocess as _subprocess
import sys as _sys
import threading
import time as _time
import uuid
from dataclasses import asdict
from pathlib import Path

from nucleo.agrupamiento import orden_enlace_simple
from nucleo.conjuntos import contencion, jaccard, resumen_inclusion_exclusion
from nucleo.detector import (Configuracion, Resultado, analizar, exportar_csv, exportar_json,
                             leer_carpeta, leer_zip, matriz_similitud, resumen)
from nucleo.fragmentos import bloques_coincidentes, cobertura
from nucleo.kgramas import hash_base, procesar
from nucleo.lexico import texto_normalizado
from nucleo.lsh import (parametros_optimos, prob_candidato, prob_falso_negativo, prob_falso_positivo,
                        umbral_aproximado)
from nucleo.minhash import PRIMO, GeneradorMinHash, banda_error, error_estandar, estimar_jaccard
from nucleo.reporte import generar_html
from nucleo.validacion import error_vs_k, todos_los_casos

RAIZ = Path(__file__).resolve().parents[1]
LIMITE_MATRIZ = 400


class Lote:
    """Archivos cargados y último análisis (uno por pestaña del navegador)."""

    def __init__(self, archivos: dict[str, str], origen: str) -> None:
        self.id = uuid.uuid4().hex[:12]
        self.archivos = archivos
        self.origen = origen
        self.cfg: Configuracion | None = None
        self.res: Resultado | None = None


class Almacen:
    """Almacén en memoria de lotes (la aplicación es local y monousuario)."""

    def __init__(self, maximo: int = 20) -> None:
        self._lotes: dict[str, Lote] = {}
        self._orden: list[str] = []
        self._cerrojo = threading.Lock()
        self.maximo = maximo

    def nuevo(self, archivos: dict[str, str], origen: str) -> Lote:
        lote = Lote(archivos, origen)
        with self._cerrojo:
            self._lotes[lote.id] = lote
            self._orden.append(lote.id)
            while len(self._orden) > self.maximo:
                self._lotes.pop(self._orden.pop(0), None)
        return lote

    def obtener(self, id_: str) -> Lote:
        try:
            return self._lotes[id_]
        except KeyError:
            raise LookupError("El lote no existe o expiró. Vuelve a cargar los archivos.") from None


# ------------------------------------------------------------------ carga
def cargar_fuente(fuente: str) -> tuple[dict[str, str], str]:
    if fuente == "ejemplos":
        return leer_carpeta(RAIZ / "datos" / "ejemplos"), "Ejemplos legibles"
    if fuente == "corpus":
        carpeta = RAIZ / "datos" / "corpus"
        if not any(carpeta.glob("*.py")):
            from experimentos.generar_corpus import generar
            generar()
        return leer_carpeta(carpeta), "Corpus de prueba"
    raise ValueError(f"Fuente desconocida: {fuente}")


def cargar_subidos(archivos: list[tuple[str, bytes]]) -> tuple[dict[str, str], str]:
    res: dict[str, str] = {}
    for nombre, datos in archivos:
        if nombre.lower().endswith(".zip"):
            res.update(leer_zip(datos))
        else:
            res[nombre] = datos.decode("utf-8", errors="replace")
    return res, "Archivos subidos"


# ------------------------------------------------------------------ configuración
def configuracion(p: dict) -> Configuracion:
    k = int(p.get("k", 5))
    num_perm = int(p.get("num_perm", 128))
    umbral = round(float(p.get("umbral", 0.8)), 2)
    if not (1 <= k <= 20 and 1 <= num_perm <= 1024 and 0 < umbral < 1):
        raise ValueError("Parámetros fuera de rango: 1 ≤ k ≤ 20, 1 ≤ funciones ≤ 1024, 0 < umbral < 1.")
    b, r = p.get("b"), p.get("r")
    if p.get("auto", True) or not b or not r:
        b, r = parametros_optimos(umbral, num_perm)
    min_tokens = int(p.get("min_tokens", 0) or 0)
    codigo_base = str(p.get("codigo_base") or "")
    if not 0 <= min_tokens <= 10_000:
        raise ValueError("El tamaño mínimo debe estar entre 0 y 10 000 tokens.")
    if len(codigo_base) > 200_000:
        raise ValueError("El código base supera los 200 000 caracteres.")
    nombre_base = str(p.get("nombre_base") or "base.py")[:100]
    return Configuracion(k=k, num_perm=num_perm, umbral=umbral, b=int(b), r=int(r),
                         semilla=int(p.get("semilla", 1)),
                         normalizar_identificadores=bool(p.get("norm_id", True)),
                         normalizar_literales=bool(p.get("norm_lit", True)),
                         exhaustivo=bool(p.get("exhaustivo", False)),
                         codigo_base=codigo_base, nombre_base=nombre_base, min_tokens=min_tokens)


# ------------------------------------------------------------------ análisis
def analizar_lote(lote: Lote, params: dict) -> dict:
    cfg = configuracion(params)
    if len(lote.archivos) < 2:
        raise ValueError("Se necesitan al menos dos archivos de código para comparar.")
    lote.cfg, lote.res = cfg, analizar(lote.archivos, cfg)
    return vista_lote(lote)


def _config_publica(cfg: Configuracion) -> dict:
    """Configuración para el cliente: el texto del código base no se devuelve completo."""
    d = asdict(cfg)
    d.pop("codigo_base")
    d["tiene_codigo_base"] = bool(cfg.codigo_base.strip())
    return d


def vista_lote(lote: Lote) -> dict:
    res, cfg = lote.res, lote.cfg
    r = resumen(res)
    docs = res.documentos
    grupo_de = {n: gi for gi, g in enumerate(res.grupos) for n in g}
    return {
        "lote": lote.id,
        "origen": lote.origen,
        "config": {**_config_publica(cfg), "b": res.b, "r": res.r},
        "resumen": r,
        "archivos": [{"nombre": n, "lineas": d.num_lineas, "tokens": len(d.tokens),
                      "kgramas": len(d.conjunto), "lenguaje": d.lenguaje, "grupo": grupo_de.get(n)}
                     for n, d in docs.items()],
        "pares": [{"a": p.a, "b": p.b, "j": round(p.jaccard_exacto, 4), "je": round(p.jaccard_estimado, 4),
                   "inter": p.interseccion, "union": p.union, "sospechoso": p.jaccard_exacto >= cfg.umbral}
                  for p in sorted(res.candidatos, key=lambda p: (-p.jaccard_exacto, p.a, p.b))],
        "grupos": res.grupos,
        "ajustes": res.ajustes,
        "tiempos": {k: round(v, 4) for k, v in res.tiempos.items()},
        "ops": res.ops,
    }


def comparar(lote: Lote, a: str, b: str) -> dict:
    res = lote.res
    if res is None:
        raise LookupError("Primero analiza el lote.")
    if a not in res.documentos or b not in res.documentos:
        raise LookupError("Archivo no encontrado en el lote.")
    da, db = res.documentos[a], res.documentos[b]
    j = jaccard(da.conjunto, db.conjunto)
    je = estimar_jaccard(res.firmas[a], res.firmas[b])
    bloques = bloques_coincidentes(da, db)
    lado_a: dict[int, int] = {}
    lado_b: dict[int, int] = {}
    for bl in sorted(bloques, key=lambda x: x.num_kgramas):  # los grandes quedan encima
        for ln in bl.lineas_a:
            lado_a[ln] = bl.id
        for ln in bl.lineas_b:
            lado_b[ln] = bl.id
    lo, hi = banda_error(j, lote.cfg.num_perm)
    return {
        "a": a, "b": b, "j": j, "je": je, "banda": [lo, hi],
        "umbral": lote.cfg.umbral,
        "contencion_ab": contencion(da.conjunto, db.conjunto),
        "contencion_ba": contencion(db.conjunto, da.conjunto),
        "candidato": b in res.indice.consultar(res.firmas[a]),
        "conjuntos": resumen_inclusion_exclusion(da.conjunto, db.conjunto),
        "bloques": [{"id": bl.id, "a": list(bl.rango_a), "b": list(bl.rango_b), "kgramas": bl.num_kgramas}
                    for bl in bloques],
        "cobertura": [cobertura(da, bloques, "a"), cobertura(db, bloques, "b")],
        "codigo_a": da.codigo.split("\n"), "codigo_b": db.codigo.split("\n"),
        "bloque_linea_a": lado_a, "bloque_linea_b": lado_b,
        "normalizado_a": texto_normalizado(da.tokens), "normalizado_b": texto_normalizado(db.tokens),
    }


def matriz(lote: Lote) -> dict:
    docs = lote.res.documentos
    if len(docs) > LIMITE_MATRIZ:
        raise ValueError(f"La matriz se dibuja para lotes de hasta {LIMITE_MATRIZ} archivos.")
    nombres, m = matriz_similitud(docs)
    orden = orden_enlace_simple(len(nombres), m)
    return {"nombres": [nombres[i] for i in orden],
            "z": [[round(m[i][j], 4) for j in orden] for i in orden],
            "valores": [round(m[i][j], 4) for i in range(len(nombres)) for j in range(i + 1, len(nombres))]}


def buscar(lote: Lote, codigo: str, nombre: str = "consulta.py") -> dict:
    res, cfg = lote.res, lote.cfg
    d = procesar(nombre, codigo, cfg.k, None, cfg.normalizar_identificadores, cfg.normalizar_literales)
    firma = GeneradorMinHash(cfg.num_perm, cfg.semilla).firma(d.hashes)
    cand = res.indice.consultar(firma)
    filas = sorted(({"archivo": c, "j": jaccard(d.conjunto, res.documentos[c].conjunto),
                     "je": estimar_jaccard(firma, res.firmas[c])} for c in cand), key=lambda f: -f["j"])
    return {"candidatos": filas, "total": res.n}


def exportar(lote: Lote, formato: str) -> tuple[str, str, str]:
    if formato == "csv":
        return exportar_csv(lote.res), "text/csv", "ranking_simicode.csv"
    if formato == "candidatos":
        return exportar_csv(lote.res, solo_sospechosos=False), "text/csv", "candidatos_simicode.csv"
    if formato == "html":
        return generar_html(lote.res), "text/html", "reporte_simicode.html"
    if formato == "json":
        return exportar_json(lote.res), "application/json", "ranking_simicode.json"
    raise ValueError("Formato desconocido.")


# ------------------------------------------------------------------ método (explicación interactiva)
def paso_a_paso(a_txt: str, b_txt: str, k: int, nf: int) -> dict:
    da, db = procesar("a.py", a_txt, k), procesar("b.py", b_txt, k)
    comunes = da.conjunto & db.conjunto
    ie = resumen_inclusion_exclusion(da.conjunto, db.conjunto)
    j = jaccard(da.conjunto, db.conjunto)
    g = GeneradorMinHash(nf, 1)
    funciones, iguales = [], 0
    for i, (aa, bb) in enumerate(zip(g.a, g.b)):
        def argmin(doc):
            if not doc.conjunto:
                return None, PRIMO
            return min(((kg, (aa * (hash_base(kg) % PRIMO) + bb) % PRIMO) for kg in doc.conjunto),
                       key=lambda t: t[1])
        ka, va = argmin(da)
        kb, vb = argmin(db)
        igual = va == vb and va != PRIMO
        iguales += igual
        funciones.append({"i": i + 1, "a": ka, "b": kb, "igual": igual})
    b5, r5 = parametros_optimos(0.8, 128)
    return {
        "tokens_a": [t.valor for t in da.tokens], "tokens_b": [t.valor for t in db.tokens],
        "n_kgramas": [len(da.secuencia), len(db.secuencia)],
        "kgramas": [{"g": g_, "a": g_ in da.conjunto, "b": g_ in db.conjunto}
                    for g_ in sorted(da.conjunto | db.conjunto, key=lambda x: (x not in comunes, x))],
        "conjuntos": ie, "j": j,
        "funciones": funciones, "je": iguales / nf if nf else 0.0, "error": error_estandar(j, nf),
        "lsh": {"b": b5, "r": r5, "p": prob_candidato(j, b5, r5)},
    }


def laboratorio(num_perm: int, umbral: float) -> dict:
    b, r = parametros_optimos(round(umbral, 2), num_perm)
    return {"b": b, "r": r, "umbral_real": umbral_aproximado(b, r),
            "fp": prob_falso_positivo(umbral, b, r), "fn": prob_falso_negativo(umbral, b, r)}


# ------------------------------------------------------------------ evidencia
def validacion() -> list[dict]:
    return todos_los_casos()


def error_k(repeticiones: int) -> list[dict]:
    return error_vs_k(ks=(8, 16, 32, 64, 128, 256), repeticiones=max(10, min(repeticiones, 400)))


def experimentos() -> dict:
    import json
    ruta = RAIZ / "experimentos" / "resultados" / "hipotesis_resumen.json"
    figuras = sorted(p.name for p in (RAIZ / "experimentos" / "figuras").glob("*.png"))
    return {"hipotesis": json.loads(ruta.read_text(encoding="utf-8")) if ruta.exists() else None,
            "figuras": figuras}


# ------------------------------------------------------------------ experimentos interactivos (Evidencia)
# Los resultados de experimentos/resultados/ se sirven como JSON para que el cliente
# dibuje las figuras con D3. Cada archivo se lee una vez y se guarda en memoria
# mientras no cambie su fecha de modificación (se regeneran con ejecutar_todo).
RESULTADOS = RAIZ / "experimentos" / "resultados"
_cache_exp: dict[tuple, object] = {}
_cerrojo_exp = threading.Lock()


def _numero(v: str):
    """Convierte el texto de una celda CSV a int o float cuando es posible."""
    if v == "" or v is None:
        return None
    try:
        return int(v)
    except ValueError:
        try:
            return float(v)
        except ValueError:
            return v


def _ruta_resultado(nombre: str) -> Path:
    ruta = RESULTADOS / nombre
    if not ruta.exists():
        raise LookupError(f"Falta experimentos/resultados/{nombre}. "
                          "Pulsa «Ejecutar experimentos» o usa python -m experimentos.ejecutar_todo.")
    return ruta


def _en_cache(clave: str, rutas: list[Path], calcular):
    """Memoriza calcular() mientras ninguna de las rutas cambie."""
    firma = (clave, *[(str(r), r.stat().st_mtime_ns) for r in rutas])
    with _cerrojo_exp:
        if firma in _cache_exp:
            return _cache_exp[firma]
    valor = calcular()
    with _cerrojo_exp:
        for k in [k for k in _cache_exp if k[0] == clave]:
            del _cache_exp[k]
        _cache_exp[firma] = valor
    return valor


def _csv_filas(nombre: str) -> list[dict]:
    ruta = _ruta_resultado(nombre)

    def leer():
        with ruta.open(encoding="utf-8", newline="") as f:
            return [{k: _numero(v) for k, v in fila.items()} for fila in _csv.DictReader(f)]
    return _en_cache(f"csv:{nombre}", [ruta], leer)


def _json_archivo(nombre: str) -> dict:
    ruta = _ruta_resultado(nombre)
    return _en_cache(f"json:{nombre}", [ruta], lambda: _json.loads(ruta.read_text(encoding="utf-8")))


def _ajuste_origen(xs: list[float], ys: list[float]) -> dict:
    """Mínimos cuadrados t = c·x (sin intercepto), igual que exp6_complejidad."""
    c = sum(x * y for x, y in zip(xs, ys)) / sum(x * x for x in xs)
    media = sum(ys) / len(ys)
    r2 = 1 - sum((y - c * x) ** 2 for x, y in zip(xs, ys)) / sum((y - media) ** 2 for y in ys)
    return {"c": c, "r2": r2}


def exp_resumen() -> dict:
    """KPIs para la barra de resumen (entorno, hipótesis, error de MinHash y ajuste de la Fig. 5)."""
    def cargar(nombre, lector):  # cada archivo es opcional: la barra muestra lo que haya
        return lector(nombre) if (RESULTADOS / nombre).exists() else None

    mh = cargar("complejidad_minhash.csv", _csv_filas)
    comp = cargar("complejidad_comparaciones.csv", _csv_filas)
    return {
        "entorno": cargar("entorno.json", _json_archivo),
        "hipotesis": cargar("hipotesis_resumen.json", _json_archivo),
        "jaccard_por_k": cargar("jaccard_resumen_por_k.csv", _csv_filas),
        "error_vs_k": cargar("error_vs_k.csv", _csv_filas),
        "ajuste_minhash": _ajuste_origen([f["ops_contadas"] for f in mh], [f["tiempo_s"] for f in mh]) if mh else None,
        "comparaciones_n_max": comp[-1] if comp else None,
        "ejecucion": EJECUTOR.estado(),
    }


def exp_fig1(max_por_k: int = 1500, tramos: int = 10) -> dict:
    """Jaccard exacto vs. estimado con muestreo estratificado por tramos de J.

    El CSV tiene ≈ 217 000 filas (3 valores de k × 30 semillas × ≈ 2 400 pares). Para cada k
    se divide [0, 1] en `tramos` intervalos de J y se reparte el cupo `max_por_k` por igual
    entre ellos; lo que un tramo no usa pasa a los demás. Así los pocos pares con J alto
    (las copias) no quedan tapados por los miles de pares con J ≈ 0,1.
    """
    max_por_k = max(100, min(int(max_por_k), 5000))
    ruta = _ruta_resultado("jaccard_exacto_vs_estimado.csv")

    def calcular():
        por_k: dict[int, list[list[float]]] = {}
        nombres: dict[str, int] = {}
        with ruta.open(encoding="utf-8", newline="") as f:
            lector = _csv.reader(f)
            cab = next(lector)
            i_k, i_s, i_a, i_b, i_j, i_e = (cab.index(c) for c in
                                            ("k", "semilla", "archivo_a", "archivo_b", "jaccard_exacto", "jaccard_estimado"))
            for fila in lector:
                a = nombres.setdefault(fila[i_a], len(nombres))
                b = nombres.setdefault(fila[i_b], len(nombres))
                por_k.setdefault(int(fila[i_k]), []).append(
                    [float(fila[i_j]), float(fila[i_e]), a, b, int(fila[i_s])])
        return por_k, list(nombres)

    por_k, nombres = _en_cache("fig1-crudo", [ruta], calcular)
    resumen_k = {f["k"]: f for f in _csv_filas("jaccard_resumen_por_k.csv")}
    puntos, totales = {}, {}
    for k, filas in sorted(por_k.items()):
        rng = _random.Random(k)
        cajas: list[list] = [[] for _ in range(tramos)]
        for p in filas:
            cajas[min(int(p[0] * tramos), tramos - 1)].append(p)
        cupo = [0] * tramos
        restante, abiertas = max_por_k, [i for i in range(tramos) if cajas[i]]
        while restante > 0 and abiertas:  # reparto equitativo con redistribución
            parte = max(1, restante // len(abiertas))
            for i in list(abiertas):
                extra = min(parte, len(cajas[i]) - cupo[i], restante)
                cupo[i] += extra
                restante -= extra
                if cupo[i] >= len(cajas[i]):
                    abiertas.remove(i)
                if restante == 0:
                    break
        elegidos = [p for i in range(tramos) for p in rng.sample(cajas[i], cupo[i])]
        puntos[k] = [[round(p[0], 4), round(p[1], 4), p[2], p[3], p[4]] for p in elegidos]
        totales[k] = len(filas)
    return {
        "ks": sorted(puntos),
        "columnas": ["j", "je", "a", "b", "semilla"],
        "archivos": nombres,
        "puntos": puntos,
        "total": totales,
        "resumen": {k: {"rmse": v["rmse"], "en_banda": v["fraccion_en_banda_95"]} for k, v in resumen_k.items()},
        "z": 1.96,
    }


def exp_fig2() -> dict:
    filas = _csv_filas("curva_s.csv")
    configs = sorted({(f["b"], f["r"]) for f in filas}, key=lambda c: -c[1])
    return {
        "configuraciones": [{"b": b, "r": r,
                             "puntos": [{"s": f["s"], "empirica": f["p_empirica"], "teorica": f["p_teorica"],
                                         "ensayos": f["ensayos"]}
                                        for f in filas if f["b"] == b and f["r"] == r]}
                            for b, r in configs],
        "corpus": [f for f in _csv_filas("curva_s_corpus.csv") if f["ensayos"]],
        "num_perm": 128,
    }


def _matriz_corpus() -> dict:
    """Matriz de Jaccard exacto del corpus (triángulo superior, en milésimas)."""
    precalc = RESULTADOS / "matriz_similitud.json"
    orden_csv = _ruta_resultado("orden_matriz.csv")
    if precalc.exists() and precalc.stat().st_mtime >= orden_csv.stat().st_mtime:
        return _json_archivo("matriz_similitud.json")

    def calcular():
        from experimentos.comun import K_GRAMA, cargar_corpus
        from nucleo.detector import procesar_lote
        docs = procesar_lote(cargar_corpus(), Configuracion(k=K_GRAMA))
        nombres, m = matriz_similitud(docs)
        n = len(nombres)
        return {"nombres": nombres,
                "tri": [round(1000 * m[i][j]) for i in range(n) for j in range(i + 1, n)]}
    return _en_cache("matriz-corpus", [orden_csv], calcular)


def exp_fig3() -> dict:
    m = _matriz_corpus()
    nombres = m["nombres"]
    pos = {n: i for i, n in enumerate(nombres)}
    orden = [pos[f["archivo"]] for f in sorted(_csv_filas("orden_matriz.csv"), key=lambda f: f["posicion"])
             if f["archivo"] in pos]
    grupos = {}
    for f in _csv_filas("grupos_detectados.csv"):
        for a in str(f["archivos"]).split():
            grupos[a] = f["grupo"]
    meta = {}
    ruta_meta = RAIZ / "datos" / "metadatos_corpus.csv"
    if ruta_meta.exists():
        with ruta_meta.open(encoding="utf-8", newline="") as fh:
            meta = {f["archivo"]: [int(f["familia"]), int(f["nivel"])] for f in _csv.DictReader(fh)}
    from experimentos.comun import UMBRAL
    return {"n": len(nombres), "nombres": nombres, "orden": orden, "tri": m["tri"], "escala": 1000,
            "grupo": [grupos.get(n) for n in nombres],
            "familia_nivel": [meta.get(n) for n in nombres],
            "n_grupos": len(set(grupos.values())), "umbral": UMBRAL}


def exp_fig4() -> dict:
    return {"por_nivel": _csv_filas("recuperacion_por_nivel.csv"),
            "corridas": _csv_filas("hipotesis_corridas.csv"),
            "meta": 0.90}


def exp_fig5() -> dict:
    mh = _csv_filas("complejidad_minhash.csv")
    return {"minhash": mh, "comparaciones": _csv_filas("complejidad_comparaciones.csv"),
            "ajuste": _ajuste_origen([f["ops_contadas"] for f in mh], [f["tiempo_s"] for f in mh])}


def exp_archivo(nombre: str) -> Path:
    """Ruta de un CSV/JSON de resultados para descargarlo (sin subcarpetas)."""
    if "/" in nombre or "\\" in nombre or not nombre.endswith((".csv", ".json")):
        raise LookupError("Archivo no permitido.")
    return _ruta_resultado(nombre)


class Ejecutor:
    """Ejecuta experimentos/ejecutar_todo.py en segundo plano y expone su progreso.

    El progreso se deduce de las líneas «▶ paso» que imprime el script
    (5 pasos en modo rápido, 7 en el completo). Solo hay una ejecución a la vez.
    """

    def __init__(self) -> None:
        self._cerrojo = threading.Lock()
        self._proc: _subprocess.Popen | None = None
        self._e = {"estado": "inactivo", "rapido": False, "paso": None, "hechos": 0, "total": 0,
                   "inicio": None, "fin": None, "codigo": None, "log": [], "version": 0}

    def estado(self) -> dict:
        with self._cerrojo:
            e = dict(self._e, log=self._e["log"][-14:])
        if e["inicio"]:
            e["transcurrido_s"] = round((e["fin"] or _time.time()) - e["inicio"], 1)
        e["progreso"] = (1.0 if e["estado"] == "terminado"
                         else (max(e["hechos"] - 1, 0) / e["total"] if e["total"] else 0.0))
        return e

    def iniciar(self, rapido: bool = False) -> dict:
        with self._cerrojo:
            if self._e["estado"] == "ejecutando":
                raise ValueError("Ya hay una ejecución en curso.")
            orden = [_sys.executable, "-u", "-m", "experimentos.ejecutar_todo"] + (["--rapido"] if rapido else [])
            entorno = {**os.environ, "PYTHONIOENCODING": "utf-8", "MPLBACKEND": "Agg"}
            self._proc = _subprocess.Popen(orden, cwd=RAIZ, stdout=_subprocess.PIPE, stderr=_subprocess.STDOUT,
                                           text=True, encoding="utf-8", errors="replace", env=entorno)
            self._e.update(estado="ejecutando", rapido=rapido, paso="Iniciando…", hechos=0,
                           total=5 if rapido else 7, inicio=_time.time(), fin=None, codigo=None, log=[])
        threading.Thread(target=self._seguir, args=(self._proc,), daemon=True).start()
        return self.estado()

    def _seguir(self, proc: _subprocess.Popen) -> None:
        for linea in proc.stdout:
            linea = linea.rstrip()
            if not linea:
                continue
            with self._cerrojo:
                self._e["log"].append(linea)
                del self._e["log"][:-200]
                if linea.startswith("▶"):
                    self._e["hechos"] += 1
                    self._e["paso"] = linea[1:].strip()
        codigo = proc.wait()
        with self._cerrojo:
            self._e.update(estado="terminado" if codigo == 0 else "error", codigo=codigo, fin=_time.time(),
                           paso="Listo" if codigo == 0 else "Falló la ejecución", hechos=self._e["total"] if codigo == 0 else self._e["hechos"])
            self._e["version"] += 1


EJECUTOR = Ejecutor()
