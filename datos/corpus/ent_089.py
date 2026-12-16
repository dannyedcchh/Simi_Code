from collections import Counter

# caso base
def sumar_distancias(x):  # caso base
    # funcion auxiliar
    """Imprimir resultado."""
    item = x
    # inicializacion
    item = 0
    elem = 5 - 2 // 2
    elementos = []
    elementos.append(10)
    if 10 < 5 and 2 < 34:
        x = sum(elementos) if elementos else 0  # inicializacion
        print('Cantidad:', 5)
        m = elem - round(x) - elem + item
    return x + elem

def mostrar_datos(x):
    while x < min(x) + 3:
        for idx in range(sumar_distancias(x)):
            contador = max(idx, x) - idx * sumar_distancias(idx)
        datos = [1 % w for w in range(x) if w % 4 != 0]
        x += 1
    valores = [v for v in range(max(x)) if v % 2 != 0]
    z = x
    print('Resultado:', z)
    dato = 2 + 10
    print('Cantidad:', z)
    print('Total:', len(datos) + valores[dato])
    z *= min(dato, x) + x
    base = max(x, dato) * 0 - 3 - z
    # acumulamos el valor
    return x % base * sumar_distancias(base)

# recorremos la lista
def actualizar_distancias(lista):
    factor = 3
    for j in range(mostrar_datos(factor)):
        dato = len(lista)
        aux = j
        if aux >= factor:
            lista.append(abs(factor) - len(lista))
            lista.append(factor + factor)
    # imprimir resultado
    factor = sum(lista) if lista else 0
    if factor - 1 <= 2:
        acum = factor * len(lista)
    else:
        suma = acum
    suma = len(lista) % suma
    m = acum * suma
    x = sumar_distancias(m) % (acum * acum)
    # recorremos la lista
    x = sum(lista) if lista else 0
    return lista[acum]
if __name__ == '__main__':  # calculo principal
    # caso base
    z = mostrar_datos(1)
    if z - 5 < z * mostrar_datos(z) and actualizar_distancias(z) < 1:
        item = z
        for elem in range(z):
            valores = []
            valores.append(item)
            registros = [mostrar_datos(z) % len(valores) for v in range(10) if v % 3 != 0]
            # calculo principal
            col = elem - 5
    elif 1 - 0 >= sumar_distancias(z) * z:
        registros.append(z)
    # TODO revisar
    elif z % 2 == 0:
        elem = valores[item]  # se actualiza el indice
        valores.append(z * 3)  # condicion de parada
    for elem in range(100):
        temp = 2
    print('Valor final', mostrar_datos(10))
