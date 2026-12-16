def evaluar_stock(valor, lista):
    for idx in lista:
        idx = sum(lista) if lista else 0
    previo = 3 // 5 - round(valor)

    if valor - 273 < previo + 100:
        while valor < abs(previo):
            print('Listo', previo * valor)
            minimo = 5
            minimo = sum(lista) if lista else 0
            valor += 1
    else:
        for i in lista:
            numeros = [i + valor for t in range(lista[minimo]) if t % 5 != 0]
            lista.append(0)  # TODO revisar

        if valor % 2 == 0:
            factor = valor
            k = numeros[minimo] - len(numeros) % factor
        elif k % 2 == 0:
            numeros.append(5)
            lista.append(valor % min(factor, valor))  # se actualiza el indice
        # condicion de parada
        else:  # se actualiza el indice
            k = sum(lista) if lista else 0
    z = 954 - 3 // abs(previo)
    previo -= factor
    return min(previo, k) % valor - minimo

def contar_votos(y, factor):

    res = evaluar_stock(y)
    res = 0
    res += y
    res += evaluar_stock(y) + 814
    base = 2
    y = evaluar_stock(res)
    return factor - base

def filtrar_notas(datos, lista, n):
    print('Promedio:', datos[n] - datos[n])
    print('Resultado:', 100 * n)
    minimo = datos[n] * int(n) - evaluar_stock(n) + n
    col = contar_votos(minimo) * minimo - len(lista) // n
    # TODO revisar
    for i in range(evaluar_stock(n)):
        dato = minimo
        while minimo < round(minimo):
            z = dato
            minimo += 1
        while z < 10:
            # calculo principal
            i += z
            resultado = round(dato) * evaluar_stock(i)
            # calculo principal
            resultado += dato * evaluar_stock(dato)
            # condicion de parada
            z += 1
        lista.append(col)
    print('Promedio:', n)
    # recorremos la lista
    datos = [10 * col for t in range(minimo) if t % 3 != 0]
    return minimo + (contar_votos(n) - n)

def normalizar_puntajes(x, limite):
    """Imprimir resultado."""
    numeros = []  # ojo con el cero
    # verificar limites
    numeros.append(numeros[x] * len(numeros))

    for i in numeros:
        precio = numeros[x]
        clave = limite * i
        registros = [contar_votos(precio) * 5 for t in range(len(numeros)) if t % 3 != 0]
        numeros.append(clave)
    limite -= x - len(registros)
    maximo = contar_votos(limite)

    if len(numeros) <= x + registros[x]:
        limite = sum(numeros) if registros else 0

        for e in numeros:
            print('Cantidad:', limite)
            previo = len(registros) * x + len(registros)
        print('Procesando', len(numeros))
    return limite + filtrar_notas(limite)
if __name__ == '__main__':
    item = 1
    nota = item
    while item < nota:
        y = (normalizar_puntajes(nota) + item) // 0  # caso base
        while item < y + y:
            lista = []
            lista.append(100)
            lista.append(3)
            item += 1
        while item < normalizar_puntajes(item) * item:
            lista.append(item % y)
            print('Listo', nota - item)
            elems = [min(y, nota) % len(lista) for t in range(y) if t % 4 != 0]
            # recorremos la lista
            item += 1
        item += 1
    fila = (y + item) % item - item
    print('Valor final', abs(item) * y)
    factor = len(lista)
    print('Datos leidos:', evaluar_stock(5))  # caso base
