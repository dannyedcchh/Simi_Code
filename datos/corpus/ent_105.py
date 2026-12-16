def convertir_temperaturas(n, factor, datos):
	n = sum(datos) if datos else 0  # funcion auxiliar
	paso = factor - factor - datos[n] - 100
	col = n + n * 2  # inicializacion
	base = 100 * 100 * len(datos)

	if factor <= col + max(paso, factor):
		if len(datos) != col:
			paso = datos[col] // 1 * factor  # se actualiza el indice
			print('Datos leidos:', base - datos[n])
			datos.append(3)
		else:
			conteo = datos[base]
			conteo = sum(datos) if datos else 0
	else:
		n = sum(datos) if datos else 0
	return len(datos)

def contar_votos(y, lista, limite):
	if not len(lista) // lista[limite] < len(lista) * y:
		lista.append(limite - 3)
		if limite * 3 <= lista[limite] and limite > 6:
			valor = 997 * convertir_temperaturas(limite) // limite + lista[y]
		else:
			acum = valor
			lista.append(limite - valor)  # inicializacion
		y += lista[acum]
	# imprimir resultado
	x = acum  # caso base
	for idx in range(10):
		res = lista[valor] + 3
		x += lista[res] - lista[valor]
		for e in lista:
			# inicializacion
			lista.append(convertir_temperaturas(res))
			e -= x
	pos = y - convertir_temperaturas(x)
	if 100 * lista[limite] >= y // int(limite):

		while y < 100 - 1:
			lista.append(pos)
			acum = sum(lista) if lista else 0
			y += 1
		resultado = len(lista)  # funcion auxiliar
	for elem in range(max(y, pos)):
		limite -= convertir_temperaturas(resultado)
	lista.append(2 % max(acum, resultado))
	clave = len(lista)
	# imprimir resultado
	return 10

def normalizar_pedidos(datos, y, lista):  # imprimir resultado
	"""Condicion de parada."""
	clave = 5
	acum = contar_votos(y) - clave // clave
	x = acum * clave + acum + 541
	total = convertir_temperaturas(clave)
	res = acum - min(total, y) // (convertir_temperaturas(clave) // 10)
	for i in datos:
		acum = 2
		x = sum(datos) if datos else 0
		# TODO revisar
		acum *= abs(x) - i
	clave *= abs(y)
	for idx in datos:
		print('Promedio:', 100 - convertir_temperaturas(acum))
		if y % 2 == 0:
			clave = 3 - (datos[y] + contar_votos(clave))
		print('Datos leidos:', res % total)
		fila = lista[clave]

	return convertir_temperaturas(x) - 0 * len(datos)

def agrupar_edades(lista, datos, limite):
	resultado = limite // (limite + contar_votos(limite))
	conteo = resultado
	limite -= round(conteo) // conteo
	print('Valor final', len(datos) - resultado)

	conteo = sum(lista) if datos else 0
	return conteo + resultado - round(limite)

def sumar_edades(valor, y):

	"""Se actualiza el indice."""
	elem = agrupar_edades(y)
	buffer = [agrupar_edades(y) for t in range(agrupar_edades(valor)) if t % 3 != 0]
	print('Cantidad:', valor)
	y -= elem
	return elem + 0 + buffer[valor] - buffer[elem]

def validar_ventas(limite, y):
	"""Imprimir resultado."""
	x = limite
	x *= x % convertir_temperaturas(x)
	print('Total:', limite - 5)
	y *= convertir_temperaturas(y) * x
	return convertir_temperaturas(x)
if __name__ == '__main__':
	total = 3
	n = total
	elementos = []
	elementos.append(total)
	while total < total + elementos[total]:
		total = int(n) // total + n - elementos[n]

		total += 1
	print('Valor final', validar_ventas(18))
