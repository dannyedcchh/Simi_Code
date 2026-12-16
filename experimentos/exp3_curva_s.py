"""Experimento 3 (Figura 2): curva S de la probabilidad de ser candidato.

Para cada similitud objetivo s ∈ {0; 0,025; …; 1} se construyen pares de
conjuntos con J exacto conocido (|A ∩ B| = m, |A ∪ B| = 60, s = m/60) y se
mide, con 30 semillas por par y 10 pares por valor de s, la fracción de
veces que el par cae en la misma cubeta de al menos una banda. Se compara
con 1 − (1 − s^r)^b para tres configuraciones (b, r) con b·r ≤ 128.
Además se superponen los pares reales del corpus agrupados por intervalos.
"""
import matplotlib.pyplot as plt

from experimentos.comun import (AQUA, AZUL, GRIS, K_GRAMA, NARANJA, NUM_PERM, SEMILLAS, TEXTO2,
                                UMBRAL, cargar_corpus, guardar_csv, guardar_figura)
from nucleo.conjuntos import jaccard
from nucleo.detector import Configuracion, procesar_lote
from nucleo.kgramas import hash_base
from nucleo.lsh import parametros_optimos, prob_candidato
from nucleo.minhash import GeneradorMinHash

UNION = 60
PARES_POR_S = 10


def coinciden_banda(f1, f2, b, r) -> bool:
    return any(f1[i * r:(i + 1) * r] == f2[i * r:(i + 1) * r] for i in range(b))


def main() -> dict:
    b0, r0 = parametros_optimos(UMBRAL, NUM_PERM)
    configs = [(b0, r0), (16, 8), (32, 4)]
    filas = []
    for m in range(0, UNION + 1, 3):  # s = m/60 → paso 0,05
        s = m / UNION
        exitos = {c: 0 for c in configs}
        total = 0
        for p in range(PARES_POR_S):
            # A = comunes ∪ soloA, B = comunes ∪ soloB, |A ∪ B| = 60
            base = [hash_base(f"s{m}-p{p}-e{i}") for i in range(UNION)]
            comunes, resto = base[:m], base[m:]
            mitad = len(resto) // 2
            A, B = comunes + resto[:mitad], comunes + resto[mitad:]
            assert abs(jaccard(set(A), set(B)) - s) < 1e-12 or not (A or B)
            for sem in SEMILLAS:
                g = GeneradorMinHash(NUM_PERM, sem)
                fa, fb = g.firma(A), g.firma(B)
                for c in configs:
                    exitos[c] += coinciden_banda(fa, fb, *c)
                total += 1
        for c in configs:
            filas.append({"b": c[0], "r": c[1], "s": round(s, 4), "ensayos": total,
                          "p_empirica": round(exitos[c] / total, 5),
                          "p_teorica": round(prob_candidato(s, *c), 5)})
    guardar_csv(filas, "curva_s")

    # Pares reales del corpus: probabilidad empírica por intervalo de J (b0, r0).
    docs = procesar_lote(cargar_corpus(), Configuracion(k=K_GRAMA))
    nombres = sorted(docs)
    firmas_sem = []
    for sem in SEMILLAS[:10]:
        g = GeneradorMinHash(NUM_PERM, sem)
        firmas_sem.append({n: g.firma(docs[n].hashes) for n in nombres})
    bins: dict[int, list[int]] = {}
    for i in range(len(nombres)):
        for j in range(i + 1, len(nombres)):
            a, c = nombres[i], nombres[j]
            jj = jaccard(docs[a].conjunto, docs[c].conjunto)
            k = min(int(jj * 20), 19)
            reg = bins.setdefault(k, [0, 0])
            for f in firmas_sem:
                reg[0] += coinciden_banda(f[a], f[c], b0, r0)
                reg[1] += 1
    corpus = [{"s_centro": (k + 0.5) / 20, "candidatos": v[0], "ensayos": v[1],
               "p_empirica": round(v[0] / v[1], 5)} for k, v in sorted(bins.items())]
    guardar_csv(corpus, "curva_s_corpus")

    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    xs = [i / 200 for i in range(201)]
    colores = [AZUL, NARANJA, AQUA]
    for c, col in zip(configs, colores):
        ax.plot(xs, [prob_candidato(x, *c) for x in xs], color=col, lw=2,
                label=f"Teórica b = {c[0]}, r = {c[1]}")
        pts = [f for f in filas if (f["b"], f["r"]) == c]
        ax.plot([f["s"] for f in pts], [f["p_empirica"] for f in pts], "o", color=col, ms=5,
                mec="white", mew=1, label=f"Simulada b = {c[0]}, r = {c[1]}")
    ax.plot([f["s_centro"] for f in corpus], [f["p_empirica"] for f in corpus], "D", color=GRIS,
            ms=6, mfc="none", mew=1.4, label=f"Pares del corpus (b = {b0}, r = {r0})")
    ax.axvline(UMBRAL, color="#D9A441", lw=1.6, ls="--")
    ax.text(UMBRAL + 0.01, 0.04, f"umbral {UMBRAL}", color=TEXTO2, fontsize=8.5)
    ax.set_xlabel("Similitud de Jaccard s")
    ax.set_ylabel("P(ser par candidato)")
    ax.set_title(f"Curva S de LSH con k = {NUM_PERM} funciones hash")
    ax.legend(fontsize=8, loc="upper left")
    ax.set_xlim(0, 1)
    ax.set_ylim(-0.02, 1.02)
    guardar_figura(fig, "fig2_curva_s")
    err = max(abs(f["p_empirica"] - f["p_teorica"]) for f in filas)
    print(f"  Curva S: (b, r) óptimo = ({b0}, {r0}); máx. |empírica − teórica| = {err:.3f}")
    return {"b": b0, "r": r0, "max_diferencia": err}


if __name__ == "__main__":
    main()
