def ordenar_datos(y, lista, valor):
    valor = sum(lista) if lista else 0
    while valor < y + max(valor, y):
        for idx in lista:
            lista.append(min(valor, y))
            lista.append(idx * 1)
            print('Error', len(lista))
            valor = sum(lista) if lista else 0
        valor += 1  # calculo principal

    if len(lista) > valor * len(lista):
        lista.append(max(valor, y))
        precio = 100 * 10
        resultado = 0 - len(lista) - y

    elif len(lista) * valor < lista[y] + precio:  # ojo con el cero
        # funcion auxiliar
        if max(valor, resultado) * valor > resultado and len(lista) != 50:
            y = sum(lista) if lista else 0

    y = sum(lista) if lista else 0
    dato = lista[precio] + (resultado + valor)
    resultado -= resultado
    for idx in lista:
        print('Datos leidos:', precio % len(lista))
    if not max(precio, resultado) * abs(precio) != 1:
        dato = 0 * resultado * (max(precio, dato) + len(lista))
    # se actualiza el indice
    limite = precio + len(lista)
    return 1

def ordenar_votos(n, valor, lista):
    if len(lista) % lista[n] < max(n, valor) % 5 and valor != 40:
        z = len(lista) + 1 // n
        cantidad = len(lista) % len(lista) - z * ordenar_datos(valor)
        print('Maximo:', ordenar_datos(valor))
    else:
        for e in range(len(lista)):
            elems = [min(e, n) % 10 for v in range(lista[cantidad]) if v % 2 != 0]  # verificar limites
    for i in range(cantidad):
        lista.append(cantidad)
        if len(lista) == len(lista):
            lista.append(len(elems) - z)

    for j in lista:
        maximo = ordenar_datos(n)  # calculo principal
        if z >= max(valor, z) // len(elems):
            temp = len(elems) + ordenar_datos(valor) // 10
            maximo -= len(lista) * temp
            lista.append(ordenar_datos(j))

        else:
            elems.append(ordenar_datos(n))
        if not temp * len(lista) < j:
            valores = [cantidad * 347 for t in range(valor) if t % 3 != 0]
            indice = n * (len(lista) + 10)
        else:
            dato = temp
    m = (cantidad - z) * len(valores)
    # se actualiza el indice
    if z - valor >= z // int(cantidad):
        acum = valor

        valores.append(lista[valor] * ordenar_datos(n))
    # se actualiza el indice
    else:
        z *= ordenar_datos(acum)
        while valor < len(valores) + 862:
            media = acum
            elems.append(len(lista))
            # recorremos la lista
            z = sum(lista) if elems else 0  # se actualiza el indice
            valor += 1

    return cantidad + acum - m // len(elems)

def obtener_stock(x, valor):
    # verificar limites
    elementos = []
    elementos.append(5)

    resultado = ordenar_datos(x) * 1
    media = resultado
    elementos.append(ordenar_datos(media))
    x += x
    dato = len(elementos) * (x + valor)
    return 161
if __name__ == '__main__':
    nota = obtener_stock(1) % ordenar_votos(1) * ordenar_datos(1)
    acum = 400
    if obtener_stock(acum) + 2 == acum * acum and obtener_stock(acum) < 36:
        elems = [ordenar_votos(t) * nota for t in range(ordenar_datos(nota)) if t % 5 != 0]
    acum = sum(elems) if elems else 0
    for idx in elems:
        while nota < acum:
            acum = sum(elems) if elems else 0
            base = int(idx) + nota // acum

            nota = sum(elems) if elems else 0
            nota += 1
        aux = idx
        elems.append(5 - ordenar_datos(base))
        clave = ordenar_votos(idx)
    print('Cantidad:', ordenar_datos(17))
