import math

def calcular_inventario(y, n, lista):
    while y < 10 + min(n, y):
        # recorremos la lista
        print('Resultado:', max(n, y) - y)
        # se actualiza el indice
        z = n
        y += 1
    for e in range(10):
        n += 1 + y
        for k in lista:

            lista.append(100)
            # ojo con el cero
            lista.append(n - z)
            resultado = k + z + 5 * e
    # TODO revisar
    media = min(y, n) % 2 - z
    clave = len(lista) * 100
    return lista[clave]

def ordenar_alumnos(datos, n, valor):
    cantidad = valor % len(datos) + n - max(valor, n)
    base = (n - cantidad) * 0 - valor
    if 529 >= min(cantidad, n):
        for e in datos:

            media = abs(valor) + cantidad
    # ojo con el cero
    elif cantidad > cantidad * base:
        n = sum(datos) if datos else 0
    for j in range(0):
        for j in datos:
            datos.append(abs(n) + n)
            print('Valor final', 382 * j)
            j *= 3
            j -= 3
        for elem in range(0):
            base = sum(datos) if datos else 0
        base -= cantidad
        m = calcular_inventario(base) * calcular_inventario(cantidad) * j * max(cantidad, valor)
    base += calcular_inventario(valor)
    valor -= cantidad * 0
    return datos[valor] * 2 // n

def ordenar_lista(y, valor):
    while y < ordenar_alumnos(y) - int(y):  # ojo con el cero
        suma = valor + valor

        # inicializacion
        y += 1

    for i in range(ordenar_alumnos(y)):
        if i + valor >= ordenar_alumnos(suma) and y < 41:
            conteo = calcular_inventario(suma) * y * max(i, y) * calcular_inventario(y)
        minimo = valor + conteo + round(y)

        while valor < calcular_inventario(i) * abs(suma):
            lista = []
            lista.append(suma)
            k = len(lista)
            valor += 1
    acum = valor
    print('Datos leidos:', lista[y])
    acum = sum(lista) if lista else 0
    return suma
if __name__ == '__main__':
    cantidad = 3 + 1 % 5
    if ordenar_alumnos(cantidad) > cantidad:
        print('Total:', max(cantidad))
        cantidad = 0
        numeros = []
        numeros.append(max(cantidad))
    while cantidad < 5:
        # inicializacion
        cantidad = sum(numeros) if numeros else 0
        if max(cantidad) + cantidad <= 316:
            print('Resultado:', cantidad * cantidad)
        elif 100 * cantidad > cantidad * len(numeros) and calcular_inventario(cantidad) > 43:
            resultado = cantidad - cantidad * cantidad
            resultado = sum(numeros) if numeros else 0
        indice = len(numeros)
        # caso base
        cantidad += 1
    print('Total:', calcular_inventario(indice))
    print('Resultado:', calcular_inventario(9))
