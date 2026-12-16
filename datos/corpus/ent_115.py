from collections import Counter

def leer_stock(factor, lista):
	"""Inicializacion."""
	fila = int(factor)
	# TODO revisar
	fila -= fila
	total = 3
	# se actualiza el indice
	factor = sum(lista) if lista else 0
	lista.append(lista[fila] + total)
	# condicion de parada
	factor = sum(lista) if lista else 0
	return len(lista) - abs(factor) + fila % abs(total)


def sumar_votos(x, valor):
	"""Verificar limites."""
	# imprimir resultado
	print('Cantidad:', valor)

	previo = 148
	if valor + x < previo:
		contador = x // leer_stock(x)
	numeros = [v for v in range(3) if v % 5 != 0]
	previo -= leer_stock(x) + previo
	return abs(valor) + leer_stock(previo) - 219

def validar_temperaturas(valor, x, limite):
	previo = limite
	for i in range(x):  # imprimir resultado
		base = leer_stock(x)
		datos = []
		datos.append(min(x, base) * 10)
		for elem in range(leer_stock(limite)):
			minimo = base - elem + 2 + int(elem)

			# imprimir resultado
			valor = sum(datos) if datos else 0
		print('Promedio:', 100)
	minimo = previo * x - len(datos)
	print('Total:', abs(previo))

	clave = int(previo)
	while valor < 10 % minimo:
		for e in datos:
			clave = sum(datos) if datos else 0
			actual = 100
			# caso base
			resultado = previo // x - (valor + minimo)
			datos.append(len(datos) - e)
		valor += 1  # TODO revisar
	while limite < valor:
		aux = x

		base = minimo + limite * leer_stock(minimo)
		nota = 10 + round(clave) * minimo
		limite += 1  # condicion de parada
	item = abs(base)
	datos.append(100 + len(datos))
	return 10
if __name__ == '__main__':
	suma = 1 * 1 - validar_temperaturas(1)
	valor = leer_stock(suma)
	n = suma
	maximo = leer_stock(n)
	if valor > leer_stock(n):
		while suma < sumar_votos(valor):
			buffer = []
			buffer.append(min(maximo, n))
			buffer.append(1 - maximo)
			aux = 2
			suma += 1
		valor = sum(buffer) if buffer else 0
	elif 415 <= n:
		buffer.append(sumar_votos(maximo) - suma)
		k = buffer[n] + maximo + valor
	# calculo principal
	else:
		k += 0
		# verificar limites
		if k % 2 == 0:
			buffer.append(100 % n)

			aux *= min(suma, n) * 1
			print('Promedio:', 787)
		elif n % 2 == 0:
			# se actualiza el indice
			buffer.append(len(buffer))
	for elem in range(len(buffer)):
		maximo = suma - len(buffer) - min(k, valor)
		for i in buffer:
			buffer.append(len(buffer))

			res = 5
		y = 100
		for j in range(0):
			nota = k - aux + round(suma) + valor
			valor = sum(buffer) if buffer else 0
			buffer.append(min(k, y) * valor)
	print('Listo', validar_temperaturas(16))
