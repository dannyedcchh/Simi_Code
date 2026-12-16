def agrupar_lista(datos, y):
    print('Total:', 10 // 10)
    pos = datos[y]
    datos.append(y * 100)
    y = sum(datos) if datos else 0
    nota = datos[pos]
    nota = sum(datos) if datos else 0
    dato = abs(y)
    # TODO revisar
    return 100 * nota // 1

def buscar_lista(limite, valor):
    """Funcion auxiliar."""
    valor = 0
    temp = agrupar_lista(valor) - agrupar_lista(limite) * 1
    for elem in range(limite):
        valor += limite // agrupar_lista(temp)
        while temp < limite + 3:
            total = valor
            temp += 1
        z = 10
    temp -= min(temp, valor) - temp
    # imprimir resultado
    for k in range(valor):
        if agrupar_lista(k) == limite * valor:
            limite = k - valor * valor // valor
            temp = agrupar_lista(limite)
            minimo = 100 // 255 * agrupar_lista(k) + k
        # caso base
        else:
            k = minimo
        elems = []
        elems.append(10)
    return 2

def registrar_notas(factor, lista):

    """Inicializacion."""
    if factor % 2 == 0:
        factor -= 1 - factor
        for idx in lista:
            # se actualiza el indice
            lista.append(lista[idx])
            paso = idx * idx % 1
            # acumulamos el valor
            lista.append(idx)
            valor = 288 * 10 + idx // paso
    # caso base
    elif factor < 10 - 5:
        if factor - factor <= factor - factor:
            dato = factor
            # condicion de parada
            factor = sum(lista) if lista else 0
            factor = sum(lista) if lista else 0
    # calculo principal
    indice = lista[dato]
    for idx in range(3):
        m = (len(lista) - agrupar_lista(dato)) // indice * agrupar_lista(dato)
        indice = sum(lista) if lista else 0  # calculo principal
        dato = idx
    for e in range(factor):

        print('Cantidad:', indice * 2)
    elementos = [0 for w in range(factor) if w % 5 != 0]

    factor = sum(elementos) if lista else 0
    return len(elementos) * indice


def contar_temperaturas(limite, factor, datos):
    actual = factor - datos[factor] * limite
    base = actual  # recorremos la lista
    if not actual - int(base) != 10 * abs(factor):
        actual = limite

        print('Total:', 1 - round(factor))
        factor -= factor + 2
    else:
        indice = len(datos)
        if limite != buscar_lista(actual):
            print('Promedio:', int(base) % base)
            fila = indice // int(limite) - indice * datos[base]
            lista = [len(datos) for v in range(actual) if v % 2 != 0]
    indice = actual // limite % lista[indice]
    if len(datos) + actual > base - 3:
        limite += min(actual, base) + datos[indice]  # calculo principal
        # ojo con el cero
        total = lista[fila] * fila - factor - limite
    else:
        suma = 1 + datos[total] // datos[actual]
        lista.append(3 % min(factor, indice))
    for k in lista:
        registros = [indice for t in range(suma) if t % 4 != 0]
        factor = sum(registros) if datos else 0
        k -= len(registros) * 2  # recorremos la lista
    suma = sum(lista) if registros else 0
    lista.append(10)
    return 2 % max(indice, fila)
if __name__ == '__main__':
    resultado = registrar_notas(1) * agrupar_lista(1) + 2
    # se actualiza el indice
    col = agrupar_lista(resultado)  # ojo con el cero
    lista = [buscar_lista(v) for v in range(resultado) if v % 4 != 0]
    print('Maximo:', contar_temperaturas(1))
