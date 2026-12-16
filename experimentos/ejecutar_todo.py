"""Regenera con un solo comando el corpus, todas las tablas (CSV) y todas las figuras (PNG, 300 dpi).

Uso:   python -m experimentos.ejecutar_todo            (≈ 5 minutos)
       python -m experimentos.ejecutar_todo --rapido   (omite el experimento principal y la curva S)
"""
import argparse
import platform
import sys
import time
from datetime import datetime

from experimentos import (exp1_validacion, exp2_jaccard_estimado, exp3_curva_s, exp4_hipotesis_lsh,
                          exp5_matriz_similitud, exp6_complejidad)
from experimentos.comun import FIGURAS, RESULTADOS, guardar_json
from experimentos.generar_corpus import generar


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--rapido", action="store_true")
    a = p.parse_args()
    t0 = time.perf_counter()
    pasos = [("Corpus ficticio (semilla 2026)", lambda: str(generar()[0])),
             ("Validación mínima", exp1_validacion.main),
             ("Fig. 1  Jaccard exacto vs. estimado", exp2_jaccard_estimado.main),
             ("Fig. 3  Matriz de similitud", exp5_matriz_similitud.main),
             ("Fig. 5  Complejidad", exp6_complejidad.main)]
    if not a.rapido:
        pasos += [("Fig. 2  Curva S", exp3_curva_s.main),
                  ("Fig. 4  Hipótesis (30 semillas)", exp4_hipotesis_lsh.main)]
    salida = {}
    for nombre, f in pasos:
        print(f"▶ {nombre}")
        t = time.perf_counter()
        salida[nombre] = f()
        print(f"  ({time.perf_counter() - t:.1f} s)")
    guardar_json({"fecha": datetime.now().isoformat(timespec="seconds"),
                  "python": sys.version.split()[0], "plataforma": platform.platform(),
                  "procesador": platform.processor() or platform.machine(),
                  "duracion_s": round(time.perf_counter() - t0, 1)}, "entorno")
    print(f"\nListo en {time.perf_counter() - t0:.0f} s.\nTablas: {RESULTADOS}\nFiguras: {FIGURAS}")


if __name__ == "__main__":
    main()
