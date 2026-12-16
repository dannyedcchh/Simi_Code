"""Experimento 4 (principal): prueba de la hipótesis.

H1: con 128 funciones hash y umbral 0,8, LSH recupera al menos el 90 % de los
pares reutilizados realizando menos del 5 % de las comparaciones.

Métodos comparados en 30 repeticiones (semillas 1…30):
* SimiCode: núcleo propio (MinHash + LSH + verificación exacta).
* datasketch.MinHashLSH (línea base) con la misma verificación exacta.
* Jaccard exacto sobre todos los pares (línea base determinista).

Se informa la recuperación frente a dos referencias:
(a) los pares reutilizados etiquetados en ``datos/verdad.csv``;
(b) los pares con Jaccard exacto ≥ 0,8 (lo que LSH promete encontrar).

Estadística: prueba de Wilcoxon de rangos con signo de una cola contra 0,90
(recuperación) y contra 0,05 (fracción de comparaciones); prueba de Wilcoxon
pareada entre SimiCode y datasketch; IC 95 % bootstrap de la mediana.
"""
import statistics
import time

import matplotlib.pyplot as plt
from scipy import stats

from experimentos.comun import (AZUL, GRIS, K_GRAMA, NARANJA, NUM_PERM, SEMILLAS, TEXTO2, UMBRAL,
                                bootstrap_mediana, cargar_corpus, cargar_verdad, guardar_csv,
                                guardar_figura, guardar_json, metricas)
from nucleo.detector import Configuracion, analizar, procesar_lote, todos_los_pares_exacto


def correr_datasketch(docs, semilla):
    from datasketch import MinHash, MinHashLSH
    lsh = MinHashLSH(threshold=UMBRAL, num_perm=NUM_PERM)
    firmas = {}
    for n, d in docs.items():
        m = MinHash(num_perm=NUM_PERM, seed=semilla)
        m.update_batch([g.encode() for g in d.conjunto])
        firmas[n] = m
        lsh.insert(n, m)
    cand = set()
    for n, m in firmas.items():
        for o in lsh.query(m):
            if o != n:
                cand.add(tuple(sorted((n, o))))
    return cand


def main() -> dict:
    archivos = cargar_corpus()
    cfg = Configuracion(k=K_GRAMA, num_perm=NUM_PERM, umbral=UMBRAL)
    docs = procesar_lote(archivos, cfg)
    verdad = cargar_verdad()
    relevantes = set(verdad)
    n = len(docs)
    total_pares = n * (n - 1) // 2

    t0 = time.perf_counter()
    exactos = {(a, b): j for a, b, j in todos_los_pares_exacto(docs)}
    t_exacto = time.perf_counter() - t0
    similares = {p for p, j in exactos.items() if j >= UMBRAL}
    m_exacto = metricas(similares, relevantes)

    filas = []
    for s in SEMILLAS:
        cfg.semilla = s
        t0 = time.perf_counter()
        res = analizar(archivos, cfg, documentos=docs)
        t_propio = time.perf_counter() - t0
        cand = {(p.a, p.b) for p in res.candidatos}
        det = {(p.a, p.b) for p in res.sospechosos}
        m = metricas(det, relevantes)
        filas.append({"metodo": "SimiCode", "semilla": s, "b": res.b, "r": res.r,
                      "candidatos": len(cand), "frac_comparaciones": len(cand) / total_pares,
                      "precision": m["precision"], "recuperacion": m["recuperacion"], "f1": m["f1"],
                      "recuperacion_vs_exacto": len(det & similares) / len(similares),
                      "tiempo_s": t_propio})

        t0 = time.perf_counter()
        cand_ds = correr_datasketch(docs, s)
        det_ds = {p for p in cand_ds if exactos[p] >= UMBRAL}
        t_ds = time.perf_counter() - t0
        m = metricas(det_ds, relevantes)
        filas.append({"metodo": "datasketch", "semilla": s, "b": "", "r": "",
                      "candidatos": len(cand_ds), "frac_comparaciones": len(cand_ds) / total_pares,
                      "precision": m["precision"], "recuperacion": m["recuperacion"], "f1": m["f1"],
                      "recuperacion_vs_exacto": len(det_ds & similares) / len(similares),
                      "tiempo_s": t_ds})
    filas.append({"metodo": "Jaccard exacto (todos los pares)", "semilla": "-", "b": "", "r": "",
                  "candidatos": total_pares, "frac_comparaciones": 1.0,
                  "precision": m_exacto["precision"], "recuperacion": m_exacto["recuperacion"],
                  "f1": m_exacto["f1"], "recuperacion_vs_exacto": 1.0, "tiempo_s": t_exacto})
    guardar_csv([{k: round(v, 6) if isinstance(v, float) else v for k, v in f.items()} for f in filas],
                "hipotesis_corridas")

    # ---------- recuperación por nivel de modificación (SimiCode, semilla 1)
    cfg.semilla = 1
    res1 = analizar(archivos, cfg, documentos=docs)
    det1 = {(p.a, p.b) for p in res1.sospechosos}
    por_nivel = []
    for nivel in sorted(set(verdad.values())):
        rel = {p for p, nv in verdad.items() if nv == nivel}
        por_nivel.append({"nivel": nivel, "pares": len(rel),
                          "recuperados": len(rel & det1),
                          "recuperacion": round(len(rel & det1) / len(rel), 4),
                          "jaccard_mediano": round(statistics.median(exactos[p] for p in rel), 4),
                          "con_jaccard_mayor_igual_umbral": sum(exactos[p] >= UMBRAL for p in rel)})
    guardar_csv(por_nivel, "recuperacion_por_nivel")

    # ---------- estadística
    prop = [f for f in filas if f["metodo"] == "SimiCode"]
    ds = [f for f in filas if f["metodo"] == "datasketch"]
    rec = [f["recuperacion"] for f in prop]
    rec_ex = [f["recuperacion_vs_exacto"] for f in prop]
    frac = [f["frac_comparaciones"] for f in prop]

    def wilcoxon_mayor(valores, ref):
        d = [v - ref for v in valores]
        if all(x == 0 for x in d):
            return float("nan")
        return float(stats.wilcoxon(d, alternative="greater", zero_method="zsplit").pvalue)

    def wilcoxon_menor(valores, ref):
        d = [v - ref for v in valores]
        return float(stats.wilcoxon(d, alternative="less", zero_method="zsplit").pvalue)

    def resumen(v):
        lo, hi = bootstrap_mediana(v)
        return {"mediana": statistics.median(v), "ic95": [lo, hi], "media": statistics.mean(v),
                "min": min(v), "max": max(v)}

    rec_ds = [f["recuperacion"] for f in ds]
    dif = [a - b for a, b in zip(rec, rec_ds)]
    p_pareada = (float(stats.wilcoxon(rec, rec_ds, zero_method="zsplit").pvalue)
                 if any(x != 0 for x in dif) else 1.0)
    # Tamaño del efecto r = Z / √n a partir del valor p de una cola.
    p_rec = wilcoxon_mayor(rec, 0.90)
    p_rec_ex = wilcoxon_mayor(rec_ex, 0.90)
    p_frac = wilcoxon_menor(frac, 0.05)
    z_frac = abs(stats.norm.ppf(p_frac)) if p_frac > 0 else float("inf")
    hip = {
        "n_archivos": n, "pares_posibles": total_pares, "pares_reutilizados": len(relevantes),
        "pares_con_J_mayor_igual_umbral": len(similares),
        "parametros": {"k_grama": K_GRAMA, "num_perm": NUM_PERM, "umbral": UMBRAL,
                       "b": prop[0]["b"], "r": prop[0]["r"], "repeticiones": len(SEMILLAS)},
        "simicode": {"recuperacion": resumen(rec), "recuperacion_vs_exacto": resumen(rec_ex),
                     "precision": resumen([f["precision"] for f in prop]),
                     "f1": resumen([f["f1"] for f in prop]),
                     "frac_comparaciones": resumen(frac),
                     "tiempo_s": resumen([f["tiempo_s"] for f in prop])},
        "datasketch": {"recuperacion": resumen(rec_ds),
                       "recuperacion_vs_exacto": resumen([f["recuperacion_vs_exacto"] for f in ds]),
                       "precision": resumen([f["precision"] for f in ds]),
                       "frac_comparaciones": resumen([f["frac_comparaciones"] for f in ds])},
        "exacto_todos_los_pares": {**m_exacto, "tiempo_s": t_exacto},
        "pruebas": {
            "wilcoxon_recuperacion_mayor_0.90_p": p_rec,
            "wilcoxon_recuperacion_vs_exacto_mayor_0.90_p": p_rec_ex,
            "wilcoxon_frac_comparaciones_menor_0.05_p": p_frac,
            "tamano_efecto_r_frac": z_frac / len(frac) ** 0.5,
            "wilcoxon_pareada_simicode_vs_datasketch_p": p_pareada,
        },
    }
    med_rec = hip["simicode"]["recuperacion"]["mediana"]
    med_frac = hip["simicode"]["frac_comparaciones"]["mediana"]
    hip["decision"] = {
        "comparaciones_menor_5pct": bool(med_frac < 0.05 and p_frac < 0.05),
        "recuperacion_etiquetados_al_menos_90pct": bool(med_rec >= 0.90),
        "recuperacion_vs_exacto_al_menos_90pct": bool(hip["simicode"]["recuperacion_vs_exacto"]["mediana"] >= 0.90),
    }
    guardar_json(hip, "hipotesis_resumen")

    # ---------- figura de resultados
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4), gridspec_kw={"width_ratios": [1.15, 1]})
    niveles = [f"N{f['nivel']}" for f in por_nivel]
    ax1.bar(niveles, [100 * f["recuperacion"] for f in por_nivel], color=AZUL, width=0.6)
    for i, f in enumerate(por_nivel):
        ax1.text(i, 100 * f["recuperacion"] + 1.5, f"{100 * f['recuperacion']:.0f} %\n({f['pares']} pares)",
                 ha="center", fontsize=8, color=TEXTO2)
    ax1.axhline(90, color="#D9A441", ls="--", lw=1.6)
    ax1.text(len(niveles) - 0.5, 91, "meta 90 %", ha="right", fontsize=8, color=TEXTO2)
    ax1.set_ylim(0, 118)
    ax1.set_yticks(range(0, 101, 20))
    ax1.set_ylabel("Recuperación (%)")
    ax1.set_xlabel("Nivel de modificación de la copia")
    ax1.set_title("Recuperación por nivel de disfraz (semilla 1)")

    etiquetas = ["Recuperación\n(etiquetados)", "Recuperación\n(J ≥ 0,8)", "Comparaciones\nrealizadas"]
    v_prop = [100 * med_rec, 100 * hip["simicode"]["recuperacion_vs_exacto"]["mediana"], 100 * med_frac]
    v_ds = [100 * hip["datasketch"]["recuperacion"]["mediana"],
            100 * hip["datasketch"]["recuperacion_vs_exacto"]["mediana"],
            100 * hip["datasketch"]["frac_comparaciones"]["mediana"]]
    x = range(3)
    w = 0.36
    ax2.bar([i - w / 2 - 0.01 for i in x], v_prop, w, color=AZUL, label="SimiCode (propio)")
    ax2.bar([i + w / 2 + 0.01 for i in x], v_ds, w, color=NARANJA, label="datasketch")
    for i in x:
        ax2.text(i - w / 2, v_prop[i] + 1.5, f"{v_prop[i]:.1f}", ha="center", fontsize=8, color=TEXTO2)
        ax2.text(i + w / 2, v_ds[i] + 1.5, f"{v_ds[i]:.1f}", ha="center", fontsize=8, color=TEXTO2)
    ax2.set_xticks(list(x))
    ax2.set_xticklabels(etiquetas, fontsize=8.5)
    ax2.set_ylim(0, 112)
    ax2.set_ylabel("Mediana en 30 semillas (%)")
    ax2.set_title("SimiCode frente a datasketch")
    ax2.legend(fontsize=8, loc="upper center", ncol=2)
    guardar_figura(fig, "fig4_resultados_hipotesis")

    print(f"  Recuperación (etiquetados): mediana {100 * med_rec:.1f} %  p(>0,90) = {p_rec:.3g}")
    print(f"  Recuperación (J ≥ 0,8):    mediana {100 * hip['simicode']['recuperacion_vs_exacto']['mediana']:.1f} %")
    print(f"  Comparaciones:             mediana {100 * med_frac:.2f} %  p(<0,05) = {p_frac:.3g}")
    print(f"  Wilcoxon pareada vs datasketch: p = {p_pareada:.3g}")
    return hip


if __name__ == "__main__":
    main()
