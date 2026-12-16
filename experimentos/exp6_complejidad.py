"""Experimento 6 (Figura 5): complejidad por conteo de operaciones frente al tiempo.

(a) MinHash: el número de evaluaciones de hash es exactamente k·|S|.
    Se mide el tiempo para k ∈ {16, 32, 64, 128, 256} y |S| ∈ {100, 250, 500, 1000}.
(b) Comparaciones: todos los pares exige C(n, 2) = n(n − 1)/2 cálculos de
    Jaccard; LSH solo verifica los pares candidatos. Se usan subconjuntos del
    corpus con n ∈ {25, 50, 100, 150, 200, 244}.
Cada tiempo es la mediana de 30 repeticiones.
"""
import random
import statistics
import time

import matplotlib.pyplot as plt

from experimentos.comun import (AZUL, GRIS, K_GRAMA, NARANJA, NUM_PERM, REPETICIONES, TEXTO2,
                                UMBRAL, cargar_corpus, guardar_csv, guardar_figura)
from nucleo.conjuntos import ContadorOps, jaccard
from nucleo.detector import Configuracion, procesar_lote
from nucleo.lsh import IndiceLSH, parametros_optimos
from nucleo.minhash import GeneradorMinHash


def mediana_tiempo(f, reps=REPETICIONES):
    ts = []
    for _ in range(reps):
        t0 = time.perf_counter()
        f()
        ts.append(time.perf_counter() - t0)
    return statistics.median(ts)


def main() -> dict:
    rng = random.Random(5)
    filas_mh = []
    for tam in (100, 250, 500, 1000):
        conjunto = [rng.getrandbits(64) for _ in range(tam)]
        for k in (16, 32, 64, 128, 256):
            gen = GeneradorMinHash(k, 1)
            ops = ContadorOps()
            gen.firma(conjunto, ops)
            reps = REPETICIONES if k * tam <= 64000 else 10
            t = mediana_tiempo(lambda: gen.firma(conjunto), reps)
            filas_mh.append({"k": k, "tam_conjunto": tam, "ops_contadas": ops["evaluaciones_hash"],
                             "ops_teoricas": k * tam, "repeticiones": reps, "tiempo_s": t})
    guardar_csv(filas_mh, "complejidad_minhash")

    docs_all = procesar_lote(cargar_corpus(), Configuracion(k=K_GRAMA))
    nombres = sorted(docs_all)
    b, r = parametros_optimos(UMBRAL, NUM_PERM)
    gen = GeneradorMinHash(NUM_PERM, 1)
    firmas = {x: gen.firma(docs_all[x].hashes) for x in nombres}
    filas_n = []
    for n in (25, 50, 100, 150, 200, len(nombres)):
        sub = random.Random(n).sample(nombres, n)

        def exacto():
            ops = ContadorOps()
            for i in range(n):
                for j in range(i + 1, n):
                    jaccard(docs_all[sub[i]].conjunto, docs_all[sub[j]].conjunto, ops)
            return ops

        def con_lsh():
            ops = ContadorOps()
            idx = IndiceLSH(b, r)
            for x in sub:
                idx.insertar(x, firmas[x], ops)
            for a, c in idx.pares_candidatos():
                jaccard(docs_all[a].conjunto, docs_all[c].conjunto, ops)
            return ops

        ops_ex, ops_lsh = exacto(), con_lsh()
        reps = REPETICIONES if n <= 150 else 10
        filas_n.append({"n": n, "pares_teoricos": n * (n - 1) // 2,
                        "comparaciones_exacto": ops_ex["comparaciones_jaccard"],
                        "comparaciones_lsh": ops_lsh["comparaciones_jaccard"],
                        "busquedas_exacto": ops_ex["busquedas"], "busquedas_lsh": ops_lsh["busquedas"],
                        "repeticiones": reps,
                        "tiempo_exacto_s": mediana_tiempo(exacto, reps),
                        "tiempo_lsh_s": mediana_tiempo(con_lsh, reps)})
    guardar_csv(filas_n, "complejidad_comparaciones")

    # Ajuste por mínimos cuadrados: tiempo = c · ops  (MinHash)
    xs = [f["ops_contadas"] for f in filas_mh]
    ys = [f["tiempo_s"] for f in filas_mh]
    c = sum(x * y for x, y in zip(xs, ys)) / sum(x * x for x in xs)
    media = statistics.mean(ys)
    r2 = 1 - sum((y - c * x) ** 2 for x, y in zip(xs, ys)) / sum((y - media) ** 2 for y in ys)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4))
    ax1.plot(xs, ys, "o", color=AZUL, ms=6, mec="white", mew=1, label="Medido (mediana)")
    xr = [0, max(xs)]
    ax1.plot(xr, [c * x for x in xr], color=GRIS, ls="--", lw=1.5,
             label=f"Ajuste t = c·(k·|S|), R² = {r2:.3f}")
    ax1.set_xlabel("Evaluaciones de hash contadas (k·|S|)")
    ax1.set_ylabel("Tiempo por firma (s)")
    ax1.set_title("MinHash: tiempo lineal en k·|S|")
    ax1.legend(fontsize=8)

    ns = [f["n"] for f in filas_n]
    ax2.plot(ns, [f["pares_teoricos"] for f in filas_n], color=GRIS, ls="--", lw=1.5,
             label="Teórico C(n, 2) = n(n − 1)/2")
    ax2.plot(ns, [f["comparaciones_exacto"] for f in filas_n], "o", color=NARANJA, ms=6, mec="white",
             label="Contadas: todos los pares")
    pos = [f for f in filas_n if f["comparaciones_lsh"] > 0]  # log: se omiten los ceros
    ax2.plot([f["n"] for f in pos], [f["comparaciones_lsh"] for f in pos], "o-", color=AZUL, ms=6,
             mec="white", label="Contadas: solo candidatos LSH")
    ax2.set_yscale("log")
    ax2.set_xlabel("Número de archivos n")
    ax2.set_ylabel("Cálculos de Jaccard (escala log)")
    ax2.set_title("Comparaciones: todos los pares frente a LSH")
    ax2.legend(fontsize=8)
    ult = filas_n[-1]
    ax2.text(ns[-1], ult["comparaciones_lsh"] * 1.6,
             f"{100 * ult['comparaciones_lsh'] / ult['pares_teoricos']:.2f} %", ha="right",
             fontsize=8.5, color=TEXTO2)
    guardar_figura(fig, "fig5_complejidad")
    print(f"  MinHash: R² = {r2:.3f}; n = {ult['n']}: {ult['comparaciones_exacto']} vs {ult['comparaciones_lsh']} comparaciones")
    return {"r2_minhash": r2, "c_seg_por_op": c}


if __name__ == "__main__":
    main()
