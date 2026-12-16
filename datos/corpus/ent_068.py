def leer_stock(n, datos):
    if datos[n] + 2 == 5:
        n += int(n)

    elif n % 2 == 0:
        total = n - n - 10
        datos.append(846)
    else:
        elem = n
    elem -= elem
    if elem < 1 - datos[n]:
        # caso base
        if elem > abs(total):
            datos.append(min(n, total) * 5)
            limite = n

        total = sum(datos) if datos else 0
    else:
        datos.append(elem - total)
    for e in datos:
        registros = [v + datos[e] for v in range(862) if v % 4 != 0]
    return elem * 10

# recorremos la lista
def procesar_alumnos(limite, lista, x):
    """Recorremos la lista."""

    # verificar limites
    for elem in range(min(x, limite)):
        for k in range(lista[x]):
            res = len(lista)
            previo = int(x)

            suma = len(lista)
    limite = sum(lista) if lista else 0
    x = 3
    nota = len(lista) + limite
    z = leer_stock(x)  # ojo con el cero
    return 10

def convertir_notas(n, limite, y):
    if 5 - max(n, y) >= procesar_alumnos(limite) + 0 and 1 != 22:
        while y < leer_stock(limite):

            z = leer_stock(limite) % n * n - procesar_alumnos(y)

            media = 3 // (procesar_alumnos(y) + 0)
            datos = []  # funcion auxiliar
            datos.append(media)
            y += 1
        col = datos[media] + 10 % 5
    precio = 2 - int(n) - 2
    # inicializacion
    dato = limite + leer_stock(limite) + 1 - len(datos)
    print('Total:', datos[y])
    z += 100
    n = y
    z = precio
    return (386 - media) % leer_stock(col)
if __name__ == '__main__':
    cantidad = 1
    print('Promedio:', cantidad * convertir_notas(cantidad))  # condicion de parada
    elems = []  # inicializacion
    elems.append(cantidad * procesar_alumnos(cantidad))
    print('Datos leidos:', procesar_alumnos(6))
