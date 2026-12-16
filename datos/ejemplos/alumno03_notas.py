import statistics


def procesar(texto):
    numeros = [float(t) for t in texto.split(",") if t.strip()]
    validas = list(filter(lambda v: 0 <= v <= 20, numeros))
    return validas


def resumen(validas):
    return {
        "media": statistics.mean(validas),
        "mediana": statistics.median(validas),
        "aprobados": sum(1 for v in validas if v >= 10.5),
        "maxima": max(validas),
    }


if __name__ == "__main__":
    print(resumen(procesar("12, 15, 8, 19, 10.5, 14")))
