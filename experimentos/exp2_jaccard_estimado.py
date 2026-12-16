"""Experimento 2 (Figura 1): Jaccard exacto frente a estimado para k = 16, 64 y 256.

Se toma una muestra de unos 70 archivos (familias con copias y archivos
independientes, semilla fija) y todos sus pares. Para cada k se repite la estimación con 30
semillas y se cuenta qué fracción de estimaciones cae en la banda teórica
J ± 1,96·√(J(1 − J)/k) (se espera ≈ 95 %).
"""
import math
import random

import matplotlib.pyplot as plt

from experimentos.comun import (AZUL, GRIS, K_GRAMA, SEMILLAS, TEXTO2, cargar_corpus,
                                cargar_verdad, guardar_csv, guardar_figura)
from nucleo.conjuntos import jaccard
from nucleo.detector import Configuracion, procesar_lote
from nucleo.minhash import GeneradorMinHash, banda_error, estimar_jaccard

KS = (16, 64, 256)


def main() -> dict:
    docs = procesar_lote(cargar_corpus(), Configuracion(k=K_GRAMA))
    verdad = cargar_verdad()
    # Muestra: archivos de familias con copias (≈ 50) + 20 archivos independientes,
    # y todos los pares entre ellos (incluye pares reutilizados y no reutilizados).
    rng = random.Random(11)
    con_copia = sorted({x for p in verdad for x in p})
    familias: dict[str, set[str]] = {}
    for a, b in verdad:
        familias.setdefault(a, set()).update((a, b))
    muestra: set[str] = set()
    for fam in rng.sample(sorted(familias), len(familias)):
        if len(muestra) >= 50:
            break
        muestra |= familias[fam]
    independientes = [n for n in sorted(docs) if n not in con_copia]
    muestra |= set(rng.sample(independientes, 20))
    muestra_l = sorted(muestra)
    pares = [(muestra_l[i], muestra_l[j]) for i in range(len(muestra_l))
             for j in range(i + 1, len(muestra_l))]
    exactos = {p: jaccard(docs[p[0]].conjunto, docs[p[1]].conjunto) for p in pares}

    # Para cada semilla se calcula una firma de 256 funciones; las firmas con
    # k = 16 y 64 son sus prefijos (las primeras k funciones de la familia).
    kmax = max(KS)
    firmas_por_semilla = []
    for s in SEMILLAS:
        gen = GeneradorMinHash(kmax, s)
        firmas_por_semilla.append({x: gen.firma(docs[x].hashes) for x in muestra_l})

    filas, resumen = [], {}
    for k in KS:
        dentro, errores = 0, []
        for s, firmas in zip(SEMILLAS, firmas_por_semilla):
            for a, b in pares:
                j = exactos[(a, b)]
                e = estimar_jaccard(firmas[a][:k], firmas[b][:k])
                lo, hi = banda_error(j, k)
                dentro += lo - 1e-12 <= e <= hi + 1e-12
                errores.append(e - j)
                filas.append({"k": k, "semilla": s, "archivo_a": a, "archivo_b": b,
                              "jaccard_exacto": round(j, 5), "jaccard_estimado": round(e, 5)})
        n = len(pares) * len(SEMILLAS)
        rmse = math.sqrt(sum(x * x for x in errores) / n)
        resumen[k] = {"en_banda": dentro / n, "rmse": rmse}
    guardar_csv(filas, "jaccard_exacto_vs_estimado")
    guardar_csv([{"k": k, "fraccion_en_banda_95": round(v["en_banda"], 4), "rmse": round(v["rmse"], 5)}
                 for k, v in resumen.items()], "jaccard_resumen_por_k")

    # ---- figura
    fig, ejes = plt.subplots(1, 3, figsize=(11, 3.8), sharey=True)
    xs = [i / 200 for i in range(201)]
    for ax, k in zip(ejes, KS):
        pts = [f for f in filas if f["k"] == k and f["semilla"] == SEMILLAS[0]]
        lo = [banda_error(x, k)[0] for x in xs]
        hi = [banda_error(x, k)[1] for x in xs]
        ax.fill_between(xs, lo, hi, color=AZUL, alpha=0.13, linewidth=0, label="Banda teórica 95 %")
        ax.plot(xs, xs, color=GRIS, lw=1.2, ls="--", label="Ĵ = J")
        ax.scatter([p["jaccard_exacto"] for p in pts], [p["jaccard_estimado"] for p in pts],
                   s=9, color=AZUL, alpha=0.7, linewidths=0, label="Par (semilla 1)")
        ax.set_title(f"k = {k}")
        ax.set_xlabel("Jaccard exacto J")
        ax.set_xlim(0, 1.02)
        ax.set_ylim(0, 1.02)
        ax.text(0.98, 0.04, f"{100 * resumen[k]['en_banda']:.1f} % en la banda\nRMSE = {resumen[k]['rmse']:.3f}",
                ha="right", va="bottom", fontsize=8.5, color=TEXTO2, transform=ax.transAxes)
    ejes[0].set_ylabel("Jaccard estimado Ĵ")
    ejes[0].legend(loc="upper left", fontsize=8)
    fig.suptitle(f"Jaccard exacto frente a estimado por MinHash ({len(pares)} pares, 30 semillas)",
                 fontsize=11.5, fontweight="bold", y=1.02)
    guardar_figura(fig, "fig1_jaccard_exacto_vs_estimado")
    for k, v in resumen.items():
        print(f"  k={k:>3}: {100 * v['en_banda']:.1f} % en banda, RMSE {v['rmse']:.4f}")
    return {str(k): v for k, v in resumen.items()}


if __name__ == "__main__":
    main()
