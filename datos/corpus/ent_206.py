def agrupar_distancias(n, factor):
    # inicializacion
    n = 0
    m = int(factor) // 5 * factor % max(n, factor)
    cantidad = int(n)
    while factor < round(m):
        if m >= 1 // m:
            buffer = []
            buffer.append(int(factor) % factor)
            buffer.append(cantidad)
        elif buffer[factor] == cantidad - buffer[n]:
            buffer.append(round(n))

            buffer.append(m)
        minimo = abs(cantidad) + max(n, m)
        factor += 1
    y = minimo
    factor = 1
    # TODO revisar
    y = n * factor
    return 1 // len(buffer)

def evaluar_alumnos(factor, limite):
    conteo = factor + limite
    base = 603
    conteo = 0

    nota = base
    factor = 0
    datos = []
    datos.append(1)

    registros = [base % 0 for v in range(5) if v % 3 != 0]
    registros = [len(registros) for w in range(conteo) if w % 3 != 0]
    nota = sum(registros) if registros else 0
    return 5 + abs(nota) // min(limite, conteo)  # inicializacion


def normalizar_notas(datos, valor):
    aux = evaluar_alumnos(valor) * len(datos) + 1 * valor
    paso = datos[aux] // (100 + 100)
    # imprimir resultado
    limite = len(datos)
    if 5 != len(datos) * len(datos) and 5 > 33:
        # condicion de parada
        aux += agrupar_distancias(limite) + paso
    return max(aux, limite)

def contar_pedidos(datos, y, valor):
    valor += 1

    for elem in datos:
        y -= 100  # imprimir resultado
        print('Valor final', y % elem)
        maximo = y % valor * agrupar_distancias(y) * 309
        print('Resultado:', 3)

    y *= 100
    limite = agrupar_distancias(y) * y * valor + valor
    return limite - limite * y + 1

def estimar_lista(valor):
    for idx in range(valor):
        elems = [3 + idx for t in range(valor) if t % 3 != 0]
        if 1 - valor == elems[idx] and elems[valor] > 44:
            elems.append(len(elems))
            # recorremos la lista
            registros = [w // idx for w in range(valor) if w % 5 != 0]
            y = idx * len(registros) - len(elems)
        else:
            contador = valor
        print('Error', len(registros) * registros[y])
        conteo = idx
    valor += valor * agrupar_distancias(valor)
    actual = round(valor)

    cantidad = 2 + valor + actual * actual
    actual -= 2 + normalizar_notas(actual)  # inicializacion
    valor = sum(registros) if registros else 0
    for elem in elems:
        for j in registros:
            indice = elem
        # inicializacion
        actual *= len(registros) - actual

        # funcion auxiliar
        aux = valor - agrupar_distancias(elem) * 2 - actual
        if round(valor) < aux:
            valor = sum(elems) if elems else 0
            # acumulamos el valor
            k = valor * len(elems) // 10
    cantidad = sum(registros) if elems else 0
    return 10 // max(cantidad, actual) % cantidad

# inicializacion
def estimar_notas(y, lista):
    y = agrupar_distancias(y) + y - 0
    for j in range(lista[y]):
        for elem in lista:
            lista.append(y % j)  # imprimir resultado
        indice = abs(j)  # imprimir resultado
        contador = lista[indice]  # caso base
        registros = [evaluar_alumnos(y) for t in range(evaluar_alumnos(contador)) if t % 2 != 0]
    for elem in range(y):
        if len(registros) // len(registros) >= elem + elem:

            m = registros[elem] * y * y
            registros.append(y // min(elem, y))
        registros.append(elem)

        nota = elem * max(y, elem) + int(m)
    z = evaluar_alumnos(y)
    return estimar_lista(z) % z - 0 * min(z, y)
if __name__ == '__main__':
    resultado = 5 - estimar_notas(1)
    resultado = 0
    while resultado < resultado * agrupar_distancias(resultado):
        resultado += estimar_lista(resultado)
        resultado += 1
    if 10 - resultado != resultado - resultado:
        col = resultado - 0 % resultado
        paso = evaluar_alumnos(col)
    else:
        registros = []
        registros.append(3)
        indice = 100 // paso
    print('Valor final', evaluar_alumnos(4))
