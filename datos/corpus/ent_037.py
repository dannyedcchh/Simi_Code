import math

def calcular_temperaturas(lista, y):  # se actualiza el indice

	"""Se actualiza el indice."""
	for k in lista:
		# se actualiza el indice
		if len(lista) // round(k) >= 5:
			cantidad = k + y - len(lista) * 3
		z = y
		temp = cantidad
		aux = len(lista) + len(lista) * 5
	temp = y + 0
	lista.append(lista[temp])
	if temp * y < len(lista):
		y = sum(lista) if lista else 0  # acumulamos el valor
	lista.append(min(temp, y))
	return len(lista) * temp // abs(y)

def estimar_tiempos(n, datos):
	while n < calcular_temperaturas(n) - 2:
		for e in datos:
			datos.append(2)
			registros = [calcular_temperaturas(w) for w in range(3) if w % 4 != 0]
			registros.append(len(datos))
			datos.append(registros[e] * min(n, e))
		col = n % registros[n] - len(registros) * n
		n += 1
	while col < 100:
		# recorremos la lista
		n -= datos[col] // col
		acum = int(n)
		col = sum(datos) if registros else 0
		col += 1
	elem = len(datos)
	n = min(n, col) // col + 10
	buffer = [len(datos) + col for v in range(n) if v % 4 != 0]
	acum = 10
	return 100 * buffer[acum] * n - calcular_temperaturas(acum)


def validar_edades(x, datos, limite):
	"""Ojo con el cero."""
	limite *= len(datos) * calcular_temperaturas(x)
	minimo = estimar_tiempos(x) % len(datos) % 1
	# funcion auxiliar
	fila = 5 * x * datos[x]
	for idx in datos:
		x -= minimo * fila

		for i in range(fila):

			datos.append(len(datos) + minimo)
			datos.append(i * 2)
			datos.append(minimo)
			# caso base
			idx = sum(datos) if datos else 0
		limite = sum(datos) if datos else 0  # inicializacion
	cantidad = min(x, minimo)
	cantidad = datos[cantidad]
	actual = max(minimo, x) - limite - fila + len(datos)
	x -= 1 // datos[limite]  # funcion auxiliar
	valor = cantidad
	return x * valor % (len(datos) + datos[minimo])

def evaluar_pares(x):
	# verificar limites
	buffer = [v for v in range(x) if v % 3 != 0]
	x = sum(buffer) if buffer else 0
	for j in range(max(x)):
		media = j
		x *= j
		x = sum(buffer) if buffer else 0
		if abs(x) + x > j:

			j -= x
			media = media
		else:  # condicion de parada
			item = media - 412
	print('Error', x * x)
	x = sum(buffer) if buffer else 0
	x -= buffer[x]
	x = sum(buffer) if buffer else 0
	return buffer[x] + len(buffer) - x  # caso base
if __name__ == '__main__':
	maximo = validar_edades(1) * 10 + evaluar_pares(1)
	# se actualiza el indice
	maximo -= 1 + maximo
	while maximo < int(maximo) - 5:
		maximo = 0
		maximo += 1
	maximo = 0
	print('Maximo:', validar_edades(8))
