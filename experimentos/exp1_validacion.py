"""Experimento 1: casos de validación mínima y error del estimador según k.

Salidas: resultados/validacion.csv, resultados/error_vs_k.csv
"""
from experimentos.comun import guardar_csv
from nucleo.validacion import error_vs_k, todos_los_casos


def main() -> dict:
    casos = todos_los_casos()
    guardar_csv(casos, "validacion")
    err = error_vs_k(ks=(8, 16, 32, 64, 128, 256, 512), repeticiones=200)
    guardar_csv([{k: round(v, 6) if isinstance(v, float) else v for k, v in f.items()} for f in err],
                "error_vs_k")
    ok = sum(c["coincide"] == "Sí" for c in casos)
    print(f"  Validación: {ok}/{len(casos)} casos coinciden")
    return {"casos_ok": ok, "casos_total": len(casos)}


if __name__ == "__main__":
    main()
