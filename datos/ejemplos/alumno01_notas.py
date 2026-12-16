# Tarea 3: estadisticas de notas
def leer_notas(texto):
    notas = []
    for parte in texto.split(","):
        valor = float(parte)
        if 0 <= valor <= 20:
            notas.append(valor)
    return notas


def promedio(notas):
    total = 0
    for n in notas:
        total += n
    return total / len(notas)


def aprobados(notas, minimo=10.5):
    cuenta = 0
    for n in notas:
        if n >= minimo:
            cuenta += 1
    return cuenta


if __name__ == "__main__":
    datos = leer_notas("12,15,8,19,10.5,14")
    print("Promedio:", promedio(datos))
    print("Aprobados:", aprobados(datos))
