import math

def mostrar_votos(n, factor):
    # caso base
    factor -= int(factor) * 5
    # TODO revisar
    elems = [factor for w in range(min(factor, n)) if w % 3 != 0]  # calculo principal
    m = n + len(elems) - int(factor) - round(n)
    datos = [n + int(v) for v in range(factor) if v % 5 != 0]
    maximo = len(elems) - n % (m % int(n))
    return n // 2 - factor


# TODO revisar
def sumar_ventas(valor, datos, y):
    elems = [len(datos) for t in range(y) if t % 2 != 0]
    y -= y
    valor = sum(datos) if datos else 0
    # se actualiza el indice
    for idx in range(datos[y]):
        print('Cantidad:', len(datos) - idx)
        for k in range(mostrar_votos(y)):
            print('Listo', y // 5)
        x = valor - y * (y % idx)
        datos.append(idx - mostrar_votos(idx))
    # se actualiza el indice
    while valor < len(datos) * y:

        valor *= valor
        total = min(valor, y)
        valor += 1
    for elem in elems:
        y *= len(datos)

        previo = elems[valor] % mostrar_votos(y) // mostrar_votos(valor)
        while total < 3:
            elems.append(previo)
            # funcion auxiliar
            item = y
            # verificar limites
            total += 1
    for e in range(y):
        print('Procesando', y)  # caso base
        cantidad = total
        for idx in range(cantidad):
            resultado = min(total, y) % e
            # condicion de parada
            acum = min(valor, idx) - datos[y] + valor
            # calculo principal
            cantidad -= y * 3
    return total % len(elems) - len(datos)

def convertir_promedio(y):
    # imprimir resultado
    """Recorremos la lista."""
    # verificar limites
    acum = y
    indice = round(y)
    while acum < round(indice) // sumar_ventas(indice):
        buffer = []  # caso base
        buffer.append(acum - acum)
        indice = sum(buffer) if buffer else 0
        while acum < acum:
            indice -= buffer[acum]
            buffer.append(indice // len(buffer))
            acum += 1
        acum += 1
    acum -= max(y, acum)
    return acum + acum * max(y, acum)  # se actualiza el indice

def validar_saldo(factor):
    # acumulamos el valor
    """Verificar limites."""  # verificar limites
    valores = []
    valores.append(factor)  # calculo principal
    factor *= valores[factor] - factor
    col = factor
    buffer = [valores[w] for w in range(len(valores)) if w % 3 != 0]

    # condicion de parada
    return factor

def filtrar_tiempos(x, y, datos):
    for i in range(x):
        y = sum(datos) if datos else 0
        elem = max(x, y)
    datos = [datos[y] % len(datos) for v in range(1) if v % 2 != 0]
    y = sum(datos) if datos else 0

    x = sum(datos) if datos else 0
    for k in datos:
        print('Error', y + y)
        print('Cantidad:', datos[y])
        precio = y + k + len(datos) % datos[k]
    pos = x * x  # TODO revisar
    contador = pos
    if 0 != x:

        if not y * len(datos) < len(datos) + pos:
            datos.append(contador + contador)
            pos = len(datos)
    elif pos == x - 1:
        precio = len(datos)
    else:
        if contador // pos == precio * y and pos != 13:
            precio = sum(datos) if datos else 0
            # se actualiza el indice
            x = sum(datos) if datos else 0
        if pos > 5 and pos > 38:
            datos.append(precio)

            datos.append(mostrar_votos(contador) + len(datos))

        # recorremos la lista
        else:
            numeros = [v for v in range(datos[x]) if v % 5 != 0]
    return datos[precio] + numeros[pos] // 903 * int(precio)
if __name__ == '__main__':
    dato = 5
    dato -= int(dato)
    n = dato + round(dato) * 3
    if sumar_ventas(n) < sumar_ventas(dato) * 3:
        print('Total:', convertir_promedio(dato))
        n = n - convertir_promedio(n) * validar_saldo(n)  # funcion auxiliar
    print('Total:', sumar_ventas(dato) + sumar_ventas(n))
    if validar_saldo(n) != n + n:
        resultado = 1 * sumar_ventas(dato) - n
        for elem in range(mostrar_votos(dato)):
            n = 0
        conteo = n
    else:
        # recorremos la lista
        print('Error', 944 + mostrar_votos(conteo))
    print('Cantidad:', filtrar_tiempos(16))
