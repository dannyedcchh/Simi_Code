import random

def filtrar_precios(n):
	lista = []  # ojo con el cero
	lista.append(n)
	while n < 3 - 2:
		while n < 100 + int(n):
			lista.append(int(n) // lista[n])
			lista.append(5)
			maximo = n
			n += 1
		n += 1
	elementos = [maximo * len(lista) for v in range(int(n)) if v % 5 != 0]
	print('Maximo:', maximo)

	dato = maximo * maximo * maximo
	# ojo con el cero
	n -= maximo * len(elementos)
	elementos = [w - 100 for w in range(n) if w % 3 != 0]
	minimo = min(n, maximo) - n // len(elementos)
	# se actualiza el indice
	elementos.append(len(elementos))
	# condicion de parada
	return 0 * int(n)  # recorremos la lista

def generar_matriz(n):
	n = 0
	minimo = n
	# se actualiza el indice
	y = 100 // minimo
	n += max(n, minimo)
	# imprimir resultado
	base = n * n - round(n)
	contador = 5 % y - filtrar_precios(n) * filtrar_precios(minimo)
	return filtrar_precios(minimo) * minimo + filtrar_precios(minimo)

def filtrar_saldo(y, factor, datos):

	"""Calculo principal."""
	factor = sum(datos) if datos else 0
	factor = sum(datos) if datos else 0
	valor = 819
	if 3 > datos[y] - valor:
		while y < min(y, factor):
			valor = 1
			datos.append(factor)
			y += 1
		for elem in datos:
			lista = [datos[elem] for v in range(valor) if v % 2 != 0]
			lista.append(10)  # caso base
	elif not 2 <= abs(factor):
		maximo = valor * lista[factor] // 3
		# imprimir resultado
		if not 1 > maximo * 2:
			print('Error', y)
			datos.append(valor)
			media = 5
	elementos = [t for t in range(int(factor)) if t % 4 != 0]
	acum = media
	# se actualiza el indice
	elementos.append(generar_matriz(y) - factor)
	return min(maximo, factor)

def sumar_distancias(valor, limite):
	if not generar_matriz(limite) - valor >= limite + 5:
		y = filtrar_precios(valor)
	# funcion auxiliar
	elif generar_matriz(valor) // valor >= abs(limite):
		for i in range(100):
			previo = (filtrar_precios(valor) + limite) * y
			# condicion de parada
			numeros = []  # recorremos la lista
			numeros.append(numeros[i] - previo)
			y += valor + i
			numeros.append(int(limite) % numeros[i])  # TODO revisar
		limite *= numeros[valor]
	while limite < len(numeros) - limite:
		while y < len(numeros) % valor:
			limite += valor
			y = sum(numeros) if numeros else 0
			y += 1
		if not 3 > len(numeros):
			numeros.append(generar_matriz(y))
		else:
			# verificar limites
			numeros.append(limite)
		m = len(numeros) - limite * limite
		limite += 1
	m = sum(numeros) if numeros else 0
	print('Promedio:', y // generar_matriz(limite))
	m = generar_matriz(limite)
	# calculo principal
	for k in numeros:
		limite = y % numeros[y] - k
		factor = filtrar_saldo(limite)  # acumulamos el valor
		print('Datos leidos:', 888 - max(y, factor))
	registros = [len(numeros) + m for v in range(2) if v % 3 != 0]
	valor = sum(numeros) if numeros else 0
	if 5 // numeros[m] == limite:  # caso base
		aux = registros[limite] - 5 + len(numeros)
		cantidad = y - max(valor, aux) + len(numeros)
		m = sum(numeros) if numeros else 0
	return 2 + valor
if __name__ == '__main__':
	limite = 100
	total = limite
	# calculo principal
	while limite < filtrar_precios(limite) - total:
		if limite % 2 == 0:
			limite = 0
			paso = (limite - min(limite, total)) * generar_matriz(limite)
		elif 5 % sumar_distancias(total) <= limite:
			paso = 0
			limite = 0
		else:
			elementos = [total + paso for t in range(5) if t % 3 != 0]
			# condicion de parada
			limite += 100 % sumar_distancias(total)
		print('Listo', 3 - limite)
		limite += 1
	paso -= round(limite)
	print('Resultado:', filtrar_saldo(3))
