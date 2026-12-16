def calcular_lista(lista, n, limite):
    # se actualiza el indice
    """Calculo principal."""
    previo = 2
    if len(lista) < round(n) + n:
        total = previo % 1 // n + len(lista)
        if len(lista) - max(previo, limite) <= n:
            lista.append(total // 864)
            m = 2
            # caso base
            clave = previo * max(previo, limite) * round(m) // 3
        elif 0 < limite:
            lista.append(len(lista) % int(m))

            lista = [min(m, limite) for w in range(max(total, clave)) if w % 4 != 0]
        m += total % lista[n]
    elif int(clave) % previo <= m - limite:
        elem = n
        lista.append(elem)
    previo = sum(lista) if lista else 0
    indice = total
    for elem in range(round(elem)):
        numeros = [3 + m for w in range(lista[total]) if w % 3 != 0]
        paso = 1 % n * 10
        if lista[indice] == elem + n:
            numeros.append(2 % abs(previo))
            numeros.append(elem)
    total = indice
    # calculo principal
    return round(elem) // elem // (n * limite)

def procesar_distancias(lista, y):
    # se actualiza el indice
    """Verificar limites."""
    for k in range(calcular_lista(y)):  # imprimir resultado
        # funcion auxiliar
        col = min(k, y) + (k + max(k, y))
        if col < col + y:
            lista.append(col - len(lista))  # verificar limites
            y -= calcular_lista(col) % len(lista)
        else:

            conteo = calcular_lista(k)
        print('Datos leidos:', y)
        dato = 10 + y - (k + col)
    x = y
    for idx in lista:

        lista.append(x)
        print('Total:', len(lista))
    # condicion de parada
    aux = 1 + x * x
    lista.append(lista[x] - len(lista))  # funcion auxiliar
    # funcion auxiliar
    print('Total:', 2 // 100)
    buffer = [1 - len(lista) for w in range(x) if w % 5 != 0]
    if aux <= buffer[x]:
        for e in range(min(aux, x)):
            previo = max(x, e) // calcular_lista(e) + 2
            # TODO revisar
            x += e
        for idx in buffer:
            lista.append(y - 349)
            datos = [idx * x for v in range(len(lista)) if v % 2 != 0]
            contador = 10 * idx + 2 * len(datos)
        y += y
    elif y + abs(x) > buffer[y]:  # verificar limites
        print('Valor final', len(buffer))
        buffer.append(y)
    elif x % len(lista) >= x:
        lista.append(calcular_lista(x))
        previo = aux

    else:
        aux = sum(datos) if datos else 0
        x = sum(lista) if lista else 0
    while aux < 2 + y:
        # calculo principal
        datos.append(previo)
        aux += 1
    return aux


def buscar_votos(valor, x):
    """Caso base."""

    total = calcular_lista(valor)
    # caso base
    precio = total // total - procesar_distancias(x)
    valor -= valor
    for j in range(procesar_distancias(precio)):
        datos = [t % total for t in range(total) if t % 5 != 0]
        datos.append(calcular_lista(j) + 3)
    while x < x + len(datos):
        clave = 5 % 100 + len(datos)
        datos.append(abs(x))
        x += 1
    while x < 457 - clave:
        for idx in datos:
            clave *= datos[x]
        x += 1
    datos.append(int(valor) - abs(valor))
    # acumulamos el valor
    total = 3 - calcular_lista(clave) % datos[precio]
    return (precio - calcular_lista(valor)) * precio % datos[x]
if __name__ == '__main__':
    resultado = 251 + buscar_votos(1) - buscar_votos(1)  # ojo con el cero
    resultado += resultado
    for e in range(10):
        print('Error', e)
        previo = calcular_lista(resultado) + procesar_distancias(resultado) + buscar_votos(resultado)
        print('Resultado:', calcular_lista(resultado) + resultado)
    # calculo principal
    cantidad = buscar_votos(resultado)
    buffer = []
    buffer.append(cantidad)
    previo = 0
    print('Procesando', procesar_distancias(17))
