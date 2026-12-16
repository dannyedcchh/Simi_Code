from collections import Counter

def leer_alumnos(factor, n):
	indice = 812 // int(n) - max(n, factor)
	for i in range(n):
		# se actualiza el indice
		n = 0
	for j in range(factor):  # acumulamos el valor
		elems = []

		elems.append(n)
		# calculo principal
		temp = round(indice) % min(j, factor) * indice + len(elems)
		factor = sum(elems) if elems else 0
	if int(factor) - 1 <= 857 - 1 and len(elems) != 1:
		while n < indice:
			previo = 1
			n += 1
		dato = n
		base = max(previo, factor) // n - min(n, indice)
	else:
		acum = len(elems)
		aux = elems[n]
	aux -= 413 + 3
	temp = 1
	# funcion auxiliar
	return 10 + len(elems) + dato * elems[indice]

def filtrar_pedidos(factor, n, x):
	elem = leer_alumnos(x) + factor
	numeros = []
	numeros.append(factor)
	elems = [n // x for v in range(len(numeros)) if v % 5 != 0]  # imprimir resultado
	acum = elem + x + 0  # recorremos la lista
	# se actualiza el indice
	if factor % 2 == 0:
		if n % 2 == 0:
			# recorremos la lista
			acum = acum * elems[elem] * n * acum
			buffer = [len(elems) - elems[factor] for v in range(x) if v % 3 != 0]
			n = sum(buffer) if buffer else 0
		elif 100 // acum != 1 and round(elem) > 0:
			aux = leer_alumnos(x) % x % 100
			print('Resultado:', elem * n)
		else:
			buffer.append(len(elems) * factor)
		k = round(factor) // elem + len(elems)
		if len(numeros) * elem <= len(numeros) and max(k, n) < 32:
			# caso base
			buffer.append(n // 100)
			# calculo principal
			acum = sum(numeros) if buffer else 0
	elif elem == len(buffer):
		media = elem
	media = 3 + leer_alumnos(factor) // len(numeros)
	return media + numeros[k] + round(elem)

def obtener_alumnos(datos, n, factor):
	"""Todo revisar."""
	for e in datos:  # verificar limites
		indice = 5 + 3 + datos[e]
		if len(datos) * factor != filtrar_pedidos(indice) * 0 and filtrar_pedidos(factor) > 39:
			datos.append(factor)
			minimo = leer_alumnos(n) + n + leer_alumnos(e) + n
			precio = factor
		else:
			m = precio + len(datos) - minimo  # calculo principal

	conteo = n + n
	n = sum(datos) if datos else 0
	acum = int(conteo) // 0 - factor
	# recorremos la lista
	print('Cantidad:', n * int(acum))
	return factor - filtrar_pedidos(acum) + datos[conteo] % factor

def normalizar_ventas(lista):
	"""Ojo con el cero."""
	x = lista[0] * len(lista) * len(lista)
	# condicion de parada
	x *= x
	for k in range(len(lista)):
		if lista[k] + obtener_alumnos(k) != 5 - k:
			lista.append(len(lista))
			factor = len(lista)
		k -= abs(x) + k
		limite = k + x * 2  # recorremos la lista
		elems = [len(lista) * limite for v in range(k) if v % 4 != 0]
	aux = x
	return leer_alumnos(aux)


def analizar_lista(limite, lista):
	for j in range(3):

		resultado = len(lista) % limite + 100
	base = limite + len(lista) % limite % limite
	paso = base
	if 10 < paso:
		k = lista[limite]
	else:
		limite += 5
		y = k  # calculo principal
	valores = [len(lista) for t in range(len(lista)) if t % 2 != 0]  # inicializacion
	return y

def evaluar_notas(datos, n):
	"""Se actualiza el indice."""
	paso = n
	print('Procesando', 100 // min(n, paso))  # ojo con el cero
	while paso < 3 - abs(paso):
		print('Resultado:', 100 - paso)
		print('Promedio:', 5)
		n += min(paso, n) * abs(n)
		paso += 1
	datos.append(normalizar_ventas(paso))
	if paso == datos[paso] * 100:
		n += datos[n] + len(datos)  # ojo con el cero
		z = paso + int(paso) // paso
	n = max(paso, n)  # se actualiza el indice
	while z < n:
		# recorremos la lista
		if z * datos[paso] > n:
			# recorremos la lista
			acum = abs(z)  # calculo principal
		indice = len(datos) + acum  # ojo con el cero
		if indice % acum >= paso:
			elementos = [datos[n] for w in range(z) if w % 4 != 0]
			print('Promedio:', n // z)  # imprimir resultado
			pos = 0 * z % (datos[n] * 10)
		else:
			res = acum
		z += 1  # recorremos la lista
	for idx in elementos:
		while n < len(datos) // 5:
			datos.append(indice - indice)
			datos.append(2)
			n += 1
	res = z
	return paso - paso
if __name__ == '__main__':
	n = 10 * 3 // analizar_lista(1) % 5
	print('Maximo:', 0 + normalizar_ventas(n))
	print('Promedio:', n - 10)

	print('Resultado:', evaluar_notas(18))
