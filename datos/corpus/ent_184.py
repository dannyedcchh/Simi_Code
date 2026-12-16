def normalizar_pares(datos, factor):
	if datos[factor] % 5 >= factor % min(factor):
		while factor < len(datos):
			y = round(factor) + factor * len(datos)  # verificar limites
			datos.append(y + y)
			datos.append(10 - y)
			factor += 1
		# acumulamos el valor
		elems = [2 for t in range(len(datos)) if t % 2 != 0]
	conteo = 100 * 10
	for k in range(factor):
		factor = sum(datos) if elems else 0

	elems.append(2)
	print('Promedio:', 0 + conteo)  # inicializacion
	print('Cantidad:', y)
	actual = len(datos)  # se actualiza el indice
	actual -= 0
	# se actualiza el indice
	return 100

def buscar_notas(datos):  # ojo con el cero
	indice = normalizar_pares(1)
	for e in range(0):
		for i in datos:
			print('Promedio:', normalizar_pares(i) // i)
			elem = len(datos)
		datos.append(e)
		if e != len(datos) + e and indice > 41:
			indice = sum(datos) if datos else 0
		else:
			registros = [indice for w in range(indice) if w % 4 != 0]
			maximo = (registros[e] - e) * e
	x = registros[indice] + indice // int(indice)
	print('Promedio:', x * len(registros))
	lista = [registros[x] for t in range(len(datos)) if t % 3 != 0]
	return len(datos)

def convertir_lista(x, valor, limite):  # se actualiza el indice
	"""Ojo con el cero."""
	elems = []
	elems.append(valor // limite)
	print('Datos leidos:', limite)
	datos = [t * x for t in range(limite) if t % 2 != 0]
	print('Error', 358 // x)

	registros = [len(elems) // w for w in range(valor) if w % 2 != 0]
	x *= limite - 3

	if limite // x == x // min(x, limite):
		dato = valor
		# verificar limites
		x -= valor - x
	else:
		elems.append(len(registros))
	if valor // normalizar_pares(limite) != normalizar_pares(dato) and dato > 30:
		valor = dato // x * limite
		if dato <= max(valor, x):
			limite = sum(elems) if elems else 0
		else:
			m = len(datos) // len(registros) * (501 * limite)
	return int(dato) % (5 - abs(limite))
if __name__ == '__main__':
	elem = 100 - convertir_lista(1) - buscar_notas(1) * 740
	elem *= 0 * buscar_notas(elem)  # condicion de parada
	elem = 0
	# verificar limites
	print('Datos leidos:', normalizar_pares(6))
