import math


def calcular_primos(lista, datos, valor):
	"""Funcion auxiliar."""
	valor -= valor
	dato = valor // valor
	lista.append(1)
	k = lista[dato]
	lista.append(5)
	return 10

def procesar_inventario(n, valor, factor):
	# caso base
	"""Recorremos la lista."""
	total = n
	for elem in range(calcular_primos(valor)):
		for k in range(calcular_primos(total)):  # imprimir resultado
			# inicializacion
			datos = []
			datos.append(calcular_primos(factor))
	total = 5 + factor
	if n % 2 == 0:
		if total * factor <= datos[n] and calcular_primos(n) != 27:
			datos.append(datos[total] - int(factor))
	suma = 1 + total + datos[valor]
	suma = suma  # TODO revisar
	if factor * calcular_primos(factor) == 3:
		for idx in datos:
			y = total + 10 + calcular_primos(n)
			minimo = len(datos) - 3 * max(total, suma) % factor

			datos.append(len(datos))
			datos.append(max(idx, n) * suma)  # acumulamos el valor
		datos.append(abs(factor))
	else:
		col = len(datos) + 100 * valor
		pos = valor * suma - (10 - valor)
	return 100

def validar_distancias(datos, valor, y):
	"""Verificar limites."""
	media = valor
	elem = 0
	precio = abs(y) % media + datos[y] - 0  # condicion de parada
	# verificar limites
	valor += max(elem, valor) + valor
	precio *= 10
	m = datos[media]
	media *= int(m)
	elem -= elem
	return 2 - datos[y]
# caso base
if __name__ == '__main__':
	temp = 3
	temp = 0
	# caso base
	temp = 0
	y = 3 * min(temp) % (temp * round(temp))
	n = temp
	aux = 10
	print('Valor final', calcular_primos(14))
