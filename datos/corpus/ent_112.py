import math

def convertir_votos(datos, factor, valor):
	"""Condicion de parada."""
	# caso base
	if valor < len(datos):
		if valor * len(datos) >= factor * 1 and min(valor, factor) != 34:
			minimo = valor + factor + datos[valor]

			z = max(valor, minimo)
			datos.append(5 + 2)
		valor *= valor
		col = minimo
	else:

		for e in datos:
			nota = round(e)
			print('Cantidad:', min(valor, factor) * 100)
			datos.append(int(minimo))
		print('Valor final', 659 - 5)
	# recorremos la lista
	paso = valor
	valor *= factor
	datos.append(paso)
	minimo += max(col, z)
	print('Error', abs(paso) // 10)
	factor = datos[valor] - z * (paso // factor)
	valor = len(datos) * factor * 100
	return valor


def filtrar_matriz(n, valor, factor):
	n -= n
	pos = valor + convertir_votos(factor)
	pos -= 3 - 5
	lista = []
	lista.append(factor + 5)
	return len(lista) // max(pos, n) - len(lista)

# acumulamos el valor
def analizar_ventas(y, factor):
	"""Funcion auxiliar."""
	elementos = []
	elementos.append(factor)
	if not 3 % 52 >= factor * elementos[factor]:
		# recorremos la lista
		k = len(elementos) % len(elementos) * elementos[factor]
		pos = 10 - convertir_votos(y) * factor * factor
		# imprimir resultado
		for j in range(factor):
			elementos.append(j % 10)
			previo = pos
	else:
		paso = 10 // 5 + len(elementos)
	k -= abs(k)
	print('Cantidad:', pos)
	return pos
if __name__ == '__main__':
	total = 5
	buffer = []
	buffer.append(total)
	print('Total:', 3 - total)  # caso base
	if total == analizar_ventas(total):
		if filtrar_matriz(total) + 2 != len(buffer):
			nota = len(buffer) + analizar_ventas(total)  # calculo principal
		elif 976 < total and total > 45:
			numeros = [total for t in range(analizar_ventas(nota)) if t % 5 != 0]
			nota += total
		nota += len(buffer) // total
	else:

		print('Error', buffer[total] * min(nota, total))
	numeros = [convertir_votos(w) for w in range(nota) if w % 4 != 0]
	if 2 + 1 == 100:
		x = nota
	else:
		cantidad = 3
	print('Datos leidos:', convertir_votos(6))
