"""Experimento 5 (Figura 3): matriz de similitud reordenada por agrupamiento.

Se calcula el Jaccard exacto de todos los pares y se reordenan las filas con
agrupamiento jerárquico de enlace simple (implementación propia). Las
familias de copias aparecen como bloques sobre la diagonal.
"""
import json

import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

from experimentos.comun import (K_GRAMA, RESULTADOS, TEXTO2, UMBRAL, cargar_corpus, guardar_csv,
                               guardar_figura)
from nucleo.agrupamiento import grupos, orden_enlace_simple
from nucleo.detector import Configuracion, matriz_similitud, procesar_lote

AZULES = LinearSegmentedColormap.from_list("azules", ["#FFFFFF", "#CFE1EF", "#6FA8D3", "#2E7FB8", "#17324F"])


def main() -> dict:
    docs = procesar_lote(cargar_corpus(), Configuracion(k=K_GRAMA))
    nombres, m = matriz_similitud(docs)
    n = len(nombres)
    orden = orden_enlace_simple(n, m)
    m_ord = [[m[i][j] for j in orden] for i in orden]
    guardar_csv([{"posicion": p, "archivo": nombres[i]} for p, i in enumerate(orden)], "orden_matriz")
    # Matriz compacta para la Fig. 3 interactiva: triángulo superior en milésimas.
    (RESULTADOS / "matriz_similitud.json").write_text(json.dumps(
        {"nombres": nombres, "tri": [round(1000 * m[i][j]) for i in range(n) for j in range(i + 1, n)]},
        separators=(",", ":")), encoding="utf-8")
    pares = [(nombres[i], nombres[j], m[i][j]) for i in range(n) for j in range(i + 1, n)]
    grp = grupos(nombres, pares, UMBRAL)
    guardar_csv([{"grupo": g + 1, "tamano": len(c), "archivos": " ".join(c)} for g, c in enumerate(grp)],
                "grupos_detectados")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 5.2))
    for ax, mat, tit in ((ax1, m, "Orden original de los archivos"),
                         (ax2, m_ord, "Reordenada por enlace simple")):
        im = ax.imshow(mat, cmap=AZULES, vmin=0, vmax=1, interpolation="nearest")
        ax.set_title(tit)
        ax.set_xticks([])
        ax.set_yticks([])
        ax.grid(False)
        for s in ax.spines.values():
            s.set_visible(False)
        ax.set_xlabel(f"{n} archivos", color=TEXTO2)
    cb = fig.colorbar(im, ax=[ax1, ax2], shrink=0.8, pad=0.02)
    cb.set_label("Jaccard exacto")
    cb.outline.set_visible(False)
    fig.suptitle(f"Matriz de similitud del corpus: {len(grp)} grupos con J ≥ {str(UMBRAL).replace('.', ',')} forman bloques en la diagonal",
                 fontsize=11.5, fontweight="bold")
    guardar_figura(fig, "fig3_matriz_similitud")
    print(f"  Matriz {n}×{n}; {len(grp)} grupos de copia con J ≥ {UMBRAL}")
    return {"n": n, "grupos": len(grp)}


if __name__ == "__main__":
    main()
