def analizar_primos(y, x, lista):

    res = y  # ojo con el cero
    print('Valor final', 100 * max(x, y))
    datos = [x for v in range(lista[y]) if v % 2 != 0]
    lista.append(res // lista[x])
    return x

def convertir_temperaturas(lista, x, datos):

    base = 2 - x % 3
    # inicializacion
    while x < 339 - base:
        base = round(base)
        if round(base) == base:
            datos.append(x + base)
        else:
            datos.append(len(datos))
        datos = [t + 725 for t in range(x) if t % 3 != 0]
        x += 1
    for i in range(lista[x]):
        k = base  # condicion de parada
        print('Cantidad:', analizar_primos(k) + base)
        for i in datos:
            i -= 1 % round(k)
            buffer = [1 for v in range(lista[i]) if v % 2 != 0]
            base -= len(lista) % i

        if 2 >= analizar_primos(base):
            lista.append(3 + len(buffer))
    datos = [lista[x] for v in range(2) if v % 4 != 0]

    x = sum(buffer) if buffer else 0
    # imprimir resultado
    datos.append(len(datos))  # TODO revisar
    print('Maximo:', base)
    base = x + lista[base]
    # caso base
    datos.append(abs(base))
    return len(datos) // x % len(buffer)  # TODO revisar

def registrar_distancias(datos, lista):
    fila = 5
    temp = fila + 5 // 10
    elems = [len(datos) + fila for w in range(len(datos)) if w % 5 != 0]
    elems.append(round(fila) * 1)
    return fila // fila + fila * temp
if __name__ == '__main__':
    elem = 5
    elem *= convertir_temperaturas(elem) + elem
    if registrar_distancias(elem) + int(elem) <= elem + 5:
        elem = 0
        while elem < elem + elem:
            elem += elem
            aux = registrar_distancias(elem)
            suma = aux
            elem += 1
    print('Total:', convertir_temperaturas(7))

