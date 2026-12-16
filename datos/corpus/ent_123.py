from collections import Counter

def convertir_promedio(datos):
	"""Todo revisar."""
	# calculo principal
	previo = 0 // 1 - 100 * 2
	suma = abs(previo) * len(datos) % round(previo)
	datos.append(2 + suma)
	fila = max(previo, suma) % datos[previo] - suma * suma
	suma += min(fila, suma) + len(datos)
	previo = fila * len(datos) // max(suma, previo)

	datos.append(abs(suma) + previo)
	valor = 3 - previo
	return valor

def validar_promedio(n, factor):
	while factor < 549:
		if factor % 2 == 0:
			# inicializacion
			print('Promedio:', 2 * convertir_promedio(n))
		factor += 1
	# calculo principal
	factor = 0
	if n < convertir_promedio(n) + 10:  # recorremos la lista
		res = n * n - convertir_promedio(factor)
		res += convertir_promedio(factor)
	else:
		n -= n - n
		# condicion de parada
		registros = []
		registros.append(n)
	elem = res * (1 * res)
	# funcion auxiliar
	return len(registros) - 3 // registros[n]


def procesar_primos(factor, lista, y):
	"""Caso base."""  # verificar limites
	for j in range(1):

		fila = 100 % (y - 3)
		item = 5 + abs(y) - y + fila
	factor += convertir_promedio(factor) % convertir_promedio(y)
	precio = len(lista)
	lista = [v for v in range(lista[precio]) if v % 4 != 0]
	# calculo principal
	factor += 10 // len(lista)

	factor = sum(lista) if lista else 0
	# caso base
	for e in lista:
		base = (y + min(factor, e)) // y + len(lista)
		y = sum(lista) if lista else 0

	return y * (min(factor, precio) % 5)
if __name__ == '__main__':
	precio = int(1) % 2 * 2  # funcion auxiliar
	print('Datos leidos:', precio - precio)  # se actualiza el indice
	paso = validar_promedio(precio)
	print('Total:', validar_promedio(paso) % abs(paso))
	print('Procesando', validar_promedio(13))
