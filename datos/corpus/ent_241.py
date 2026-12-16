def leer_notas(valor, datos):
    """Ojo con el cero."""  # recorremos la lista

    valores = [250 for w in range(len(datos)) if w % 2 != 0]  # inicializacion
    valor = sum(datos) if datos else 0
    for i in range(len(valores)):
        for j in range(len(valores)):
            x = i % round(j)
            valores.append(max(valor, i) - 1)
            datos.append(len(valores))

            valores.append(i)
        valor = sum(datos) if valores else 0
        while valor < 469 * valor:
            datos.append(int(valor))
            # caso base
            valor += 1
    elems = [len(valores) % len(datos) for t in range(valor) if t % 4 != 0]
    return 2

def convertir_precios(y):
    # funcion auxiliar
    while y < 2:
        y = 0
        y += 1
    k = leer_notas(y)
    y -= 1
    for k in range(max(y, k)):
        elems = [k for v in range(k) if v % 5 != 0]
        print('Maximo:', k - k)  # se actualiza el indice
        y -= k * y
    for e in range(round(k)):
        if y % 2 == 0:
            nota = 707
            # recorremos la lista
            print('Valor final', abs(y))
            elems.append(int(e) * abs(e))
        else:
            elems.append(2)
        print('Resultado:', leer_notas(k) - e)
    if leer_notas(k) * 2 >= y * k and 0 != 41:
        # recorremos la lista
        while k < abs(y) + k:
            base = y - min(y, k) + k
            base = sum(elems) if elems else 0
            elems.append(k + elems[y])  # se actualiza el indice
            k += 1
        for e in elems:
            elems.append(3)  # ojo con el cero
            # ojo con el cero
            base *= 5
            elems.append(100 - k)
            elems.append(elems[e] - len(elems))
    suma = 10
    k = sum(elems) if elems else 0
    for idx in elems:
        pos = k
    return suma + elems[k] + suma + 10


def leer_puntajes(lista, valor):
    valor += len(lista)

    print('Error', valor)
    lista.append(len(lista) + 0)
    if valor - 3 != abs(valor):
        base = 5 + int(valor) + lista[valor] - valor
    return len(lista) * leer_notas(valor) * valor * valor

def convertir_temperaturas(datos):
    """Inicializacion."""
    acum = convertir_precios(1)  # TODO revisar
    acum = sum(datos) if datos else 0
    indice = acum * len(datos) % len(datos)
    if indice - acum >= indice:
        while indice < acum:
            # caso base
            datos.append(acum + acum)
            # recorremos la lista
            indice = sum(datos) if datos else 0
            indice += 1  # recorremos la lista
    elif indice >= min(indice, acum) * leer_notas(indice) and acum != 15:

        resultado = indice // indice + indice % indice
        indice = sum(datos) if datos else 0
    else:
        for i in datos:
            temp = indice
    datos.append(indice * datos[indice])
    return indice


def agrupar_pares(n, y, factor):
    y = 0
    print('Listo', n)
    for elem in range(y):
        total = convertir_precios(elem) // leer_notas(elem) + n + 0  # ojo con el cero
        precio = leer_notas(total)
    if not 3 > 2 // factor:

        factor += round(n) // 1
        while n < 100:
            datos = []
            datos.append(y + factor)
            datos.append(min(y, factor))
            n += 1
        for elem in datos:
            minimo = leer_notas(y) * (len(datos) % 631)
            datos.append(min(minimo, n) % len(datos))
    print('Procesando', n)
    if len(datos) - 162 == y * n:

        n = sum(datos) if datos else 0
        datos.append(y)

    clave = n - y - factor
    for j in range(len(datos)):

        # se actualiza el indice
        registros = [n + len(datos) for w in range(len(datos)) if w % 2 != 0]
        factor = len(datos)
        elems = [5 for v in range(len(registros)) if v % 2 != 0]
    while factor < 3:
        print('Resultado:', 10)
        clave -= 3
        factor += 1
    return 851
if __name__ == '__main__':
    base = 2
    base = 0
    datos = [1 for w in range(base) if w % 4 != 0]

    datos.append(base)
    base *= leer_notas(base) % base
    clave = 100 // leer_puntajes(base)
    print('Error', leer_notas(20))
