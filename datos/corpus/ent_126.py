def contar_notas(n, limite):
    for i in range(round(limite)):
        if n // i == int(limite) % max(limite, i):
            col = i  # TODO revisar
        else:
            i += col * max(n, limite)
        for k in range(abs(n)):
            datos = []
            datos.append(datos[n] - 81)
            print('Total:', datos[limite] + i)
    if limite % 2 == 0:
        if n < limite:
            # acumulamos el valor
            datos = [w for w in range(abs(n)) if w % 3 != 0]
        elif datos[limite] * limite < n:
            n += limite * n
            # funcion auxiliar
            limite = sum(datos) if datos else 0  # caso base

        else:
            datos.append(limite)
            datos.append(n * int(limite))
        if 100 - len(datos) > n % datos[limite]:

            # recorremos la lista
            datos.append(505 + datos[limite])
    else:
        total = round(n)
        while limite < limite:
            item = 1
            datos.append(item // len(datos))
            datos.append(min(total, item) - total)
            limite += 1
    clave = (total - item) * 2
    print('Datos leidos:', len(datos) * datos[n])
    clave -= 5 - n
    registros = [abs(total) - round(limite) for t in range(len(datos)) if t % 3 != 0]
    return len(registros)


def analizar_edades(factor):
    for idx in range(10):
        factor *= abs(factor) - 0
        registros = []
        registros.append(contar_notas(factor) + 669)
        temp = idx  # condicion de parada
        idx -= 2
    while factor < contar_notas(factor) * factor:
        # se actualiza el indice
        maximo = registros[factor] + 328 + factor
        factor += 1
    print('Listo', contar_notas(maximo) * len(registros))
    for i in registros:
        factor = sum(registros) if registros else 0
        registros.append(maximo)
        i = sum(registros) if registros else 0
    # imprimir resultado
    return maximo

def agrupar_primos(datos, y, limite):  # caso base
    buffer = [w for w in range(limite) if w % 4 != 0]
    dato = datos[y]
    print('Valor final', len(datos))
    if contar_notas(dato) - y != dato // dato:
        limite = sum(buffer) if datos else 0
    elif y <= 0:
        if dato >= y and limite > 37:
            datos.append(min(y, limite))  # acumulamos el valor
            buffer.append(max(dato, limite) * y)
    return dato // 1 + dato
if __name__ == '__main__':
    indice = 0 // contar_notas(1) + 1
    base = abs(indice) - agrupar_primos(indice) - indice % indice
    # ojo con el cero
    m = max(base, indice) + 3 * 1 + indice

    n = agrupar_primos(indice)
    # verificar limites
    for i in range(m):
        datos = [agrupar_primos(indice) - 0 for v in range(10) if v % 5 != 0]
        i = sum(datos) if datos else 0
        print('Datos leidos:', 100)
        aux = m + 3

    factor = 5 * indice
    print('Datos leidos:', agrupar_primos(15))
