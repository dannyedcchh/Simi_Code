"""Flujo completo de detección sobre un lote de entregas.

1. Cada archivo d se convierte en su conjunto de k-gramas S(d).
2. Se calcula la firma MinHash de S(d) con k funciones hash.
3. Las firmas se insertan en el índice LSH de b bandas y r filas.
4. Solo los pares candidatos se verifican con el Jaccard exacto.
5. Los pares con J ≥ umbral se ordenan de mayor a menor (ranking).

Comparar todos los pares cuesta C(n, 2) cálculos de Jaccard; LSH reduce
ese número a los pares candidatos.
"""
from __future__ import annotations

import csv
import io
import json
import time
import zipfile
from dataclasses import dataclass, field, replace
from fnmatch import fnmatch
from pathlib import Path

from .agrupamiento import grupos
from .conjuntos import ContadorOps, jaccard
from .kgramas import Documento, hash_base, procesar
from .lexico import EXTENSIONES
from .lsh import IndiceLSH, parametros_optimos, umbral_aproximado
from .minhash import GeneradorMinHash, estimar_jaccard


@dataclass
class Configuracion:
    k: int = 5  # longitud de los k-gramas de tokens
    num_perm: int = 128  # número de funciones hash de MinHash
    umbral: float = 0.8
    b: int | None = None  # bandas (None → óptimo para el umbral)
    r: int | None = None  # filas por banda
    semilla: int = 1
    normalizar_identificadores: bool = True
    normalizar_literales: bool = True
    exhaustivo: bool = False  # verificar los C(n, 2) pares (lotes pequeños o auditoría)
    # Opciones de depuración del análisis (por defecto desactivadas):
    codigo_base: str = ""  # esqueleto entregado por el profesor; sus k-gramas no cuentan como copia
    nombre_base: str = "base.py"  # nombre con extensión, para saber el lenguaje del código base
    min_tokens: int = 0  # descartar entregas con menos tokens (0 = sin mínimo)

    def bandas(self) -> tuple[int, int]:
        if self.b and self.r:
            if self.b * self.r > self.num_perm:
                raise ValueError("b·r no puede superar el número de funciones hash")
            return self.b, self.r
        return parametros_optimos(self.umbral, self.num_perm)


@dataclass
class Par:
    a: str
    b: str
    jaccard_estimado: float
    jaccard_exacto: float | None = None
    interseccion: int = 0
    union: int = 0

    def como_fila(self) -> dict:
        return {
            "archivo_a": self.a,
            "archivo_b": self.b,
            "jaccard_exacto": None if self.jaccard_exacto is None else round(self.jaccard_exacto, 4),
            "jaccard_estimado": round(self.jaccard_estimado, 4),
            "kgramas_comunes": self.interseccion,
            "kgramas_union": self.union,
        }


@dataclass
class Resultado:
    config: Configuracion
    b: int
    r: int
    documentos: dict[str, Documento]
    firmas: dict[str, list[int]]
    candidatos: list[Par]
    sospechosos: list[Par]
    grupos: list[list[str]]
    tiempos: dict[str, float]
    ops: dict[str, int]
    indice: IndiceLSH = field(repr=False, default=None)
    # Qué ajustes de depuración se aplicaron (para mostrarlos al usuario).
    ajustes: dict = field(default_factory=dict)

    @property
    def n(self) -> int:
        return len(self.documentos)

    @property
    def total_pares(self) -> int:
        return self.n * (self.n - 1) // 2

    @property
    def fraccion_comparaciones(self) -> float:
        return len(self.candidatos) / self.total_pares if self.total_pares else 0.0


def procesar_lote(archivos: dict[str, str], cfg: Configuracion) -> dict[str, Documento]:
    return {
        nombre: procesar(nombre, codigo, cfg.k, None,
                         cfg.normalizar_identificadores, cfg.normalizar_literales)
        for nombre, codigo in sorted(archivos.items())
    }


def _sin_kgramas(doc: Documento, quitar: set[str]) -> Documento:
    """Copia de la entrega sin los k-gramas indicados.

    Solo se modifican ``conjunto`` y ``hashes``: la secuencia conserva sus
    posiciones, así que los bloques coincidentes ignoran los k-gramas
    quitados (solo se marcan los que están en ambos conjuntos).
    """
    conj = doc.conjunto - quitar
    return replace(doc, conjunto=conj, hashes=sorted({hash_base(g) for g in conj}))


def aplicar_filtros(docs: dict[str, Documento], cfg: Configuracion,
                    info: dict | None = None) -> dict[str, Documento]:
    """Aplica las opciones de depuración: tamaño mínimo y código base del profesor.

    Si se pasa ``info``, se llena con lo que se descontó: entregas omitidas,
    k-gramas del código base y k-gramas efectivamente quitados.
    """
    info = info if info is not None else {}
    total = len(docs)
    if cfg.min_tokens > 0:
        docs = {n: d for n, d in docs.items() if len(d.tokens) >= cfg.min_tokens}
    info["omitidos_tamano"] = total - len(docs)
    info["kgramas_base"] = 0
    info["kgramas_descontados"] = 0
    if cfg.codigo_base.strip():
        base = procesar(cfg.nombre_base, cfg.codigo_base, cfg.k, None,
                        cfg.normalizar_identificadores, cfg.normalizar_literales)
        info["kgramas_base"] = len(base.conjunto)
        nuevos = {}
        for n, d in docs.items():
            quitados = d.conjunto & base.conjunto
            info["kgramas_descontados"] += len(quitados)
            nuevos[n] = _sin_kgramas(d, base.conjunto)
        docs = nuevos
    info["codigo_base"] = bool(cfg.codigo_base.strip())
    info["nombre_base"] = cfg.nombre_base if cfg.codigo_base.strip() else None
    info["min_tokens"] = cfg.min_tokens
    return docs


def analizar(archivos: dict[str, str], cfg: Configuracion | None = None,
             documentos: dict[str, Documento] | None = None) -> Resultado:
    """Ejecuta el flujo completo y devuelve el ranking de pares sospechosos."""
    cfg = cfg or Configuracion()
    ops = ContadorOps()
    t: dict[str, float] = {}

    t0 = time.perf_counter()
    ajustes: dict = {}
    docs = aplicar_filtros(documentos or procesar_lote(archivos, cfg), cfg, ajustes)
    t["kgramas"] = time.perf_counter() - t0

    t0 = time.perf_counter()
    gen = GeneradorMinHash(cfg.num_perm, cfg.semilla)
    firmas = {n: gen.firma(d.hashes, ops) for n, d in docs.items()}
    t["minhash"] = time.perf_counter() - t0

    t0 = time.perf_counter()
    b, r = cfg.bandas()
    indice = IndiceLSH(b, r)
    for nombre, f in firmas.items():
        indice.insertar(nombre, f, ops)
    if cfg.exhaustivo:
        nombres = sorted(docs)
        pares = [(nombres[i], nombres[j]) for i in range(len(nombres)) for j in range(i + 1, len(nombres))]
    else:
        pares = sorted(indice.pares_candidatos())
    t["lsh"] = time.perf_counter() - t0

    t0 = time.perf_counter()
    candidatos: list[Par] = []
    for a, c in pares:
        sa, sc = docs[a].conjunto, docs[c].conjunto
        j = jaccard(sa, sc, ops)
        inter = len(sa & sc)
        candidatos.append(Par(a, c, estimar_jaccard(firmas[a], firmas[c]), j,
                              inter, len(sa) + len(sc) - inter))
    t["verificacion"] = time.perf_counter() - t0

    sospechosos = sorted((p for p in candidatos if p.jaccard_exacto >= cfg.umbral),
                         key=lambda p: (-p.jaccard_exacto, p.a, p.b))
    grp = grupos(docs.keys(), ((p.a, p.b, p.jaccard_exacto) for p in candidatos), cfg.umbral)
    ops_d = ops.como_dict()
    ops_d["pares_candidatos"] = len(candidatos)
    return Resultado(cfg, b, r, docs, firmas, candidatos, sospechosos, grp, t, ops_d, indice, ajustes)


def todos_los_pares_exacto(docs: dict[str, Documento], ops: ContadorOps | None = None
                           ) -> list[tuple[str, str, float]]:
    """Línea base: Jaccard exacto sobre los C(n, 2) pares."""
    nombres = sorted(docs)
    res = []
    for i in range(len(nombres)):
        for j in range(i + 1, len(nombres)):
            a, b = nombres[i], nombres[j]
            res.append((a, b, jaccard(docs[a].conjunto, docs[b].conjunto, ops)))
    return res


def matriz_similitud(docs: dict[str, Documento]) -> tuple[list[str], list[list[float]]]:
    nombres = sorted(docs)
    n = len(nombres)
    pos = {x: i for i, x in enumerate(nombres)}
    m = [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]
    for a, b, j in todos_los_pares_exacto(docs):
        ia, ib = pos[a], pos[b]
        m[ia][ib] = m[ib][ia] = j
    return nombres, m


# --------------------------------------------------------------------------
# Carga y exportación
# --------------------------------------------------------------------------
def es_codigo(nombre: str) -> bool:
    return any(nombre.lower().endswith(e) for e in EXTENSIONES)


def _decodificar(datos: bytes) -> str:
    for enc in ("utf-8", "latin-1"):
        try:
            return datos.decode(enc)
        except UnicodeDecodeError:
            continue
    return datos.decode("utf-8", errors="replace")


def _excluido(ruta_relativa: str, patrones: tuple[str, ...] | list[str]) -> bool:
    """True si la ruta (o solo su nombre) coincide con algún patrón tipo glob (p. ej. ``test_*``)."""
    nombre = ruta_relativa.rsplit("/", 1)[-1]
    return any(fnmatch(ruta_relativa, p) or fnmatch(nombre, p) for p in patrones)


def leer_texto(ruta: str | Path) -> str:
    """Lee un archivo de código (UTF-8 o Latin-1) como texto."""
    return _decodificar(Path(ruta).read_bytes())


def leer_carpeta(ruta: str | Path, excluir: tuple[str, ...] | list[str] = ()) -> dict[str, str]:
    """Lee recursivamente los archivos de código de una carpeta.

    ``excluir`` acepta patrones glob sobre la ruta relativa o el nombre del archivo.
    """
    ruta = Path(ruta)
    archivos = {}
    for p in sorted(ruta.rglob("*")):
        if not (p.is_file() and es_codigo(p.name)):
            continue
        rel = p.relative_to(ruta).as_posix()
        if not _excluido(rel, excluir):
            archivos[rel] = _decodificar(p.read_bytes())
    return archivos


def leer_zip(datos: bytes, excluir: tuple[str, ...] | list[str] = ()) -> dict[str, str]:
    """Lee los archivos de código de un ZIP (por ejemplo, la descarga del aula virtual)."""
    archivos = {}
    with zipfile.ZipFile(io.BytesIO(datos)) as z:
        for info in z.infolist():
            if info.is_dir() or not es_codigo(info.filename) or "__MACOSX" in info.filename:
                continue
            if _excluido(info.filename, excluir):
                continue
            archivos[info.filename] = _decodificar(z.read(info))
    return archivos


def a_csv(filas: list[dict]) -> str:
    """Convierte una lista de diccionarios en texto CSV."""
    if not filas:
        return ""
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=list(filas[0].keys()))
    w.writeheader()
    w.writerows(filas)
    return buf.getvalue()


def exportar_csv(res: Resultado, ruta: str | Path | None = None, solo_sospechosos: bool = True) -> str:
    pares = res.sospechosos if solo_sospechosos else sorted(
        res.candidatos, key=lambda p: -(p.jaccard_exacto or 0))
    filas = [dict(rango=i + 1, **p.como_fila()) for i, p in enumerate(pares)]
    texto = a_csv(filas) or "rango,archivo_a,archivo_b,jaccard_exacto,jaccard_estimado,kgramas_comunes,kgramas_union\n"
    if ruta:
        Path(ruta).write_text(texto, encoding="utf-8")
    return texto


def exportar_json(res: Resultado, ruta: str | Path | None = None) -> str:
    """Resumen, ranking de sospechosos y grupos de copia en JSON (para otras herramientas)."""
    datos = {
        "resumen": resumen(res),
        "parametros": {"k": res.config.k, "num_perm": res.config.num_perm,
                       "umbral": res.config.umbral, "b": res.b, "r": res.r,
                       "codigo_base": bool(res.config.codigo_base),
                       "min_tokens": res.config.min_tokens},
        "pares_sospechosos": [dict(rango=i + 1, **p.como_fila())
                              for i, p in enumerate(res.sospechosos)],
        "grupos": res.grupos,
    }
    texto = json.dumps(datos, ensure_ascii=False, indent=2)
    if ruta:
        Path(ruta).write_text(texto, encoding="utf-8")
    return texto


def resumen(res: Resultado) -> dict:
    return {
        "archivos": res.n,
        "pares_posibles": res.total_pares,
        "pares_candidatos": len(res.candidatos),
        "porcentaje_comparaciones": round(100 * res.fraccion_comparaciones, 2),
        "pares_sospechosos": len(res.sospechosos),
        "grupos": len(res.grupos),
        "b": res.b,
        "r": res.r,
        "umbral_aproximado_curva_s": round(umbral_aproximado(res.b, res.r), 4),
        "tiempo_total_s": round(sum(res.tiempos.values()), 4),
    }
