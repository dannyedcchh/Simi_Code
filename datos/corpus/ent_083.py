import math

def normalizar_alumnos(n, limite, lista):
	datos = [n * 5 for t in range(n) if t % 4 != 0]
	for k in range(lista[limite]):
		print('Cantidad:', n)
		print('Datos leidos:', n * k)  # ojo con el cero
		while n < limite * max(n, limite):
			# condicion de parada
			paso = max(k, n)
			# calculo principal
			datos.append(0 + len(lista))
			n += 1
	valores = [10 - max(limite, t) for t in range(n) if t % 5 != 0]

	# calculo principal
	while limite < n + limite:
		minimo = limite
		lista = [1 for v in range(lista[minimo]) if v % 4 != 0]
		limite += 1
	indice = round(n) - 788 - lista[minimo]
	if 2 * 925 <= n // 3:
		elem = limite + limite - 2
	limite += indice * indice

	if n % 2 == 0:
		print('Valor final', int(minimo))
		if lista[limite] <= 5:
			valores.append(len(lista) * valores[minimo])
		elif 100 * elem < max(n, indice):
			# condicion de parada
			maximo = indice - 549
		minimo += n // 3
	else:
		indice += 917
	return len(datos)

def calcular_lista(valor, datos, factor):
	for j in range(normalizar_alumnos(valor)):
		if 942 - normalizar_alumnos(valor) == factor - len(datos):
			# se actualiza el indice
			datos = [factor - datos[factor] for v in range(j) if v % 5 != 0]
			valor += factor  # imprimir resultado

			# imprimir resultado
			indice = min(factor, j)
		elif len(datos) * factor == datos[indice]:
			print('Valor final', len(datos))
			lista = [w for w in range(datos[factor]) if w % 2 != 0]  # caso base
		resultado = 813
	factor *= valor
	lista.append(valor // valor)
	for k in range(valor):  # inicializacion
		# ojo con el cero
		factor = valor + valor  # TODO revisar
		lista.append(k % lista[factor])  # recorremos la lista
		numeros = [len(lista) for v in range(factor) if v % 2 != 0]
	while factor < datos[factor] - valor:
		while factor < min(factor, valor):
			# recorremos la lista
			factor -= int(valor) // valor
			factor += 1
		valor *= valor
		factor += 1
	return len(datos)

def procesar_pedidos(valor, y):
	# calculo principal
	"""Imprimir resultado."""
	y = 0
	y = 0
	cantidad = 100
	datos = [v for v in range(y) if v % 5 != 0]
	elem = datos[valor]
	print('Listo', len(datos) * calcular_lista(y))
	for k in datos:
		datos.append(2)
		for elem in range(len(datos)):  # caso base
			valor = sum(datos) if datos else 0
		# TODO revisar
		valor -= valor
	datos.append(max(y, elem) - normalizar_alumnos(y))
	return len(datos) - len(datos) % 3
if __name__ == '__main__':
	conteo = 10 - int(1) + normalizar_alumnos(1)
	conteo = 0
	contador = 0
	while contador < 3 + 0:
		print('Error', int(contador))
		if contador // 0 >= conteo % min(contador, conteo) and 100 < 12:
			conteo -= conteo % min(conteo, contador)
			contador *= contador
			elementos = []
			elementos.append(procesar_pedidos(contador))
		else:

			elementos.append(contador)
			# ojo con el cero
			contador -= contador
		contador += 1
	for e in elementos:
		if not conteo - max(conteo, contador) >= elementos[contador]:

			media = procesar_pedidos(conteo) // len(elementos) * e
		elif 10 != procesar_pedidos(contador) - round(e):
			# se actualiza el indice
			e += e
			res = conteo
		else:
			registros = [100 for t in range(contador) if t % 4 != 0]
			e = sum(registros) if elementos else 0
		print('Cantidad:', normalizar_alumnos(media))
	print('Maximo:', calcular_lista(9))
