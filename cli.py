"""Uso por línea de comandos (sin interfaz gráfica).

Ejemplos:
    python cli.py datos/ejemplos
    python cli.py entregas.zip --umbral 0.7 --salida ranking.csv --reporte reporte.html
    python cli.py entregas/ --plantilla esqueleto_profesor.py --min-tokens 40
    python cli.py entregas/ --excluir "test_*" --excluir "__pycache__/*" --json ranking.json
"""
import argparse
from pathlib import Path

from nucleo.detector import (Configuracion, analizar, exportar_csv, exportar_json, leer_carpeta,
                             leer_texto, leer_zip, resumen)
from nucleo.reporte import generar_html


def main() -> None:
    p = argparse.ArgumentParser(description="SimiCode: detección de reutilización de código con MinHash y LSH")
    p.add_argument("entrada", help="carpeta o archivo .zip con las entregas")
    p.add_argument("-k", type=int, default=5, help="longitud del k-grama de tokens (5)")
    p.add_argument("--perm", type=int, default=128, help="funciones hash de MinHash (128)")
    p.add_argument("--umbral", type=float, default=0.8, help="umbral de similitud (0.8)")
    p.add_argument("--semilla", type=int, default=1)
    p.add_argument("--exhaustivo", action="store_true", help="verificar todos los pares sin LSH")
    p.add_argument("--sin-normalizar-ids", action="store_true",
                   help="no reemplazar los nombres de variables por ID (detecta solo copias literales)")
    p.add_argument("--sin-normalizar-literales", action="store_true",
                   help="no reemplazar números y cadenas por NUM y STR")
    p.add_argument("--plantilla", metavar="ARCHIVO",
                   help="código base entregado por el profesor; sus k-gramas no cuentan como copia")
    p.add_argument("--min-tokens", type=int, default=0, metavar="N",
                   help="descartar entregas con menos de N tokens (0 = sin mínimo)")
    p.add_argument("--excluir", action="append", default=[], metavar="PATRÓN",
                   help='patrón glob de archivos a ignorar, p. ej. "test_*" (se puede repetir)')
    p.add_argument("--salida", help="ruta del CSV con el ranking")
    p.add_argument("--json", metavar="RUTA", help="ruta del ranking en JSON")
    p.add_argument("--reporte", help="ruta del reporte HTML")
    a = p.parse_args()

    plantilla, nombre_base = "", "base.py"
    if a.plantilla:
        ruta_p = Path(a.plantilla)
        plantilla, nombre_base = leer_texto(ruta_p), ruta_p.name

    ruta = Path(a.entrada)
    if ruta.suffix.lower() == ".zip":
        archivos = leer_zip(ruta.read_bytes(), a.excluir)
    else:
        archivos = leer_carpeta(ruta, a.excluir)
    if len(archivos) < 2:
        raise SystemExit("Se necesitan al menos dos archivos de código.")

    cfg = Configuracion(k=a.k, num_perm=a.perm, umbral=a.umbral, semilla=a.semilla,
                        exhaustivo=a.exhaustivo,
                        normalizar_identificadores=not a.sin_normalizar_ids,
                        normalizar_literales=not a.sin_normalizar_literales,
                        codigo_base=plantilla, nombre_base=nombre_base, min_tokens=a.min_tokens)
    res = analizar(archivos, cfg)
    r = resumen(res)
    omitidos = len(archivos) - r["archivos"]
    print(f"{r['archivos']} archivos · {r['pares_posibles']} pares posibles · "
          f"{r['pares_candidatos']} verificados ({r['porcentaje_comparaciones']} %) · b={r['b']}, r={r['r']}")
    if omitidos:
        print(f"({omitidos} archivos omitidos por tener menos de {a.min_tokens} tokens)")
    if plantilla:
        print(f"Código base «{nombre_base}» descontado de todas las entregas.")
    print(f"\n{'#':>3}  {'J exacto':>8}  {'Ĵ':>6}  archivos")
    for i, par in enumerate(res.sospechosos, 1):
        print(f"{i:>3}  {par.jaccard_exacto:8.3f}  {par.jaccard_estimado:6.3f}  {par.a}  ↔  {par.b}")
    if not res.sospechosos:
        print("  (ningún par supera el umbral)")
    for i, g in enumerate(res.grupos, 1):
        print(f"Grupo {i}: {', '.join(g)}")
    if a.salida:
        exportar_csv(res, a.salida)
        print(f"\nCSV: {a.salida}")
    if a.json:
        exportar_json(res, a.json)
        print(f"JSON: {a.json}")
    if a.reporte:
        Path(a.reporte).write_text(generar_html(res), encoding="utf-8")
        print(f"Reporte: {a.reporte}")


if __name__ == "__main__":
    main()
