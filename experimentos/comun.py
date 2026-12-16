"""Utilidades comunes de los experimentos: rutas, datos, estilo y guardado."""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

RAIZ = Path(__file__).resolve().parents[1]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

DATOS = RAIZ / "datos"
CORPUS = DATOS / "corpus"
VERDAD = DATOS / "verdad.csv"
METADATOS = DATOS / "metadatos_corpus.csv"
RESULTADOS = RAIZ / "experimentos" / "resultados"
FIGURAS = RAIZ / "experimentos" / "figuras"

# Parámetros fijos del experimento principal (enunciado del proyecto 3).
K_GRAMA = 5
NUM_PERM = 128
UMBRAL = 0.8
REPETICIONES = 30
SEMILLAS = list(range(1, REPETICIONES + 1))

# Paleta «Altiplano» (la misma de la interfaz), validada para daltonismo, en orden fijo:
# Lago, Quinua, Totora; Ichu para umbrales; Titicaca para la tinta.
AZUL, NARANJA, AQUA = "#2E7FB8", "#C2407A", "#5E7F2A"   # Lago, Quinua, Totora
ICHU, TITICACA = "#D9A441", "#17324F"
GRIS, GRIS_CLARO, TEXTO, TEXTO2 = "#7D8C99", "#D3DCE2", "#1D2733", "#5A6B7B"

plt.rcParams.update({
    "figure.dpi": 100,
    "savefig.dpi": 300,
    "font.size": 10,
    "axes.titlesize": 11,
    "axes.titleweight": "bold",
    "axes.titlecolor": "#17324F",
    "axes.labelcolor": TEXTO,
    "axes.edgecolor": GRIS_CLARO,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "axes.axisbelow": True,
    "grid.color": "#ececec",
    "grid.linewidth": 0.8,
    "xtick.color": TEXTO2,
    "ytick.color": TEXTO2,
    "legend.frameon": False,
    "lines.linewidth": 2,
})


def asegurar_carpetas() -> None:
    RESULTADOS.mkdir(parents=True, exist_ok=True)
    FIGURAS.mkdir(parents=True, exist_ok=True)


def guardar_figura(fig, nombre: str) -> Path:
    asegurar_carpetas()
    ruta = FIGURAS / f"{nombre}.png"
    fig.savefig(ruta, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return ruta


def guardar_csv(filas: list[dict], nombre: str) -> Path:
    asegurar_carpetas()
    ruta = RESULTADOS / f"{nombre}.csv"
    with ruta.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0].keys()))
        w.writeheader()
        w.writerows(filas)
    return ruta


def guardar_json(datos: dict, nombre: str) -> Path:
    asegurar_carpetas()
    ruta = RESULTADOS / f"{nombre}.json"
    ruta.write_text(json.dumps(datos, indent=2, ensure_ascii=False), encoding="utf-8")
    return ruta


def cargar_corpus() -> dict[str, str]:
    from nucleo.detector import leer_carpeta
    if not CORPUS.exists() or not any(CORPUS.glob("*.py")):
        from experimentos.generar_corpus import generar
        generar()
    return leer_carpeta(CORPUS)


def cargar_verdad() -> dict[tuple[str, str], int]:
    """Pares reutilizados (ordenados) → nivel de modificación máximo."""
    with VERDAD.open(encoding="utf-8") as f:
        return {tuple(sorted((r["archivo_a"], r["archivo_b"]))): int(r["nivel_max"])
                for r in csv.DictReader(f)}


def metricas(detectados: set[tuple[str, str]], relevantes: set[tuple[str, str]]) -> dict[str, float]:
    vp = len(detectados & relevantes)
    p = vp / len(detectados) if detectados else 1.0
    r = vp / len(relevantes) if relevantes else 1.0
    f1 = 2 * p * r / (p + r) if p + r else 0.0
    return {"precision": p, "recuperacion": r, "f1": f1, "vp": vp,
            "fp": len(detectados - relevantes), "fn": len(relevantes - detectados)}


def bootstrap_mediana(valores: list[float], b: int = 2000, semilla: int = 0) -> tuple[float, float]:
    """IC del 95 % de la mediana por remuestreo bootstrap (percentiles)."""
    import random
    import statistics
    rng = random.Random(semilla)
    meds = sorted(statistics.median(rng.choices(valores, k=len(valores))) for _ in range(b))
    return meds[int(0.025 * b)], meds[int(0.975 * b) - 1]
