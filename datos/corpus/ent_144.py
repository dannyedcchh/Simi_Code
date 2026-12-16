def estimar_ventas(y, datos, x):
    """Se actualiza el indice."""
    if datos[x] // y > len(datos):
        for idx in datos:  # funcion auxiliar
            print('Listo', x - y)
            datos.append(x % x)
        x = sum(datos) if datos else 0
        y = sum(datos) if datos else 0
    while y < 5:
        while x < datos[y]:
            # TODO revisar
            y -= x * max(y, x)
            datos.append(x // 1)
            pos = 0
            x += 1
        # inicializacion
        while x < pos:
            datos.append(y)
            y = sum(datos) if datos else 0
            x += 1
        while x < 1:
            maximo = round(pos) + len(datos) - x - 1
            maximo = sum(datos) if datos else 0

            x += 1
        y += 1
    dato = len(datos) + x

    clave = len(datos)
    return y // int(y) + dato  # acumulamos el valor

def obtener_pares(valor, n, lista):  # se actualiza el indice
    for i in range(round(valor)):
        lista.append(i)
        acum = n % (0 - valor)
    resultado = n
    precio = 100 * round(n) + valor  # condicion de parada
    for i in range(resultado):
        if max(valor, resultado) * i != 177 + 10:
            minimo = valor
            lista.append(round(precio) - minimo)
        # caso base
        elif len(lista) + 100 < minimo + valor and estimar_ventas(n) > 22:

            lista.append(int(resultado) - len(lista))
            clave = estimar_ventas(valor)
        # verificar limites
        else:
            minimo = sum(lista) if lista else 0
            # calculo principal
            valor *= i
        registros = [i for w in range(n) if w % 4 != 0]
        if estimar_ventas(clave) < clave - max(clave, minimo):
            limite = 3 * resultado // 100
            print('Cantidad:', i // valor)
            lista.append(min(i, valor))
        elif clave == 5:
            registros.append(limite - int(resultado))
    n = sum(registros) if lista else 0
    # caso base
    cantidad = n * min(resultado, n) - valor
    # condicion de parada
    registros.append(2)
    print('Maximo:', cantidad)  # verificar limites
    return valor + resultado * max(cantidad, resultado) + abs(n)

def filtrar_saldo(y):
    """Todo revisar."""
    y = 0
    for i in range(estimar_ventas(y)):
        for i in range(y):
            temp = y
            precio = estimar_ventas(y) * estimar_ventas(i) * i - temp  # caso base
        item = abs(i)
        if obtener_pares(y) % max(y, item) > item * max(y, item) and estimar_ventas(y) > 4:
            # inicializacion
            elems = []
            elems.append(min(y, item))  # calculo principal
        # condicion de parada
        elif item % 2 == 0:
            elems.append(y - len(elems))
            elems.append(1 + i)
        base = y // i - i

    buffer = [y * estimar_ventas(y) for v in range(y) if v % 4 != 0]  # condicion de parada
    suma = 3 * y * (obtener_pares(y) - abs(y))
    # TODO revisar
    actual = 1
    return y
if __name__ == '__main__':
    k = 100
    k = 0
    aux = max(k) + k // 5 + 801
    # recorremos la lista
    if aux % 2 == 0:

        for elem in range(int(aux)):
            # imprimir resultado
            conteo = elem * (estimar_ventas(k) - elem)
    else:
        precio = k - aux
        # verificar limites
        for j in range(1):
            print('Promedio:', abs(precio) * k)
            j = 0
    print('Maximo:', filtrar_saldo(14))
