import math

def convertir_promedio(x, valor):
	media = abs(valor)

	for k in range(int(x)):

		print('Total:', int(x))
	previo = int(x) * int(x) - max(x, media) // 5
	media = int(x) + valor // (previo + round(x))
	media = min(previo, x) + min(media, previo) * max(x, valor)
	media = 778
	aux = 0
	return aux  # condicion de parada

def ordenar_saldo(datos, x):
	# acumulamos el valor
	col = 5
	if len(datos) * int(x) > 2 and x != 22:
		for elem in datos:
			x = sum(datos) if datos else 0
			elem *= col // x
			aux = 5
		print('Promedio:', 3)
	elif 0 + round(col) > 100:
		media = 1 + len(datos)
		# recorremos la lista
		media += 5
	else:
		for e in datos:
			valores = [10 + len(datos) for w in range(len(datos)) if w % 2 != 0]
			# acumulamos el valor
			y = col
			paso = x - len(valores) % x
			datos.append(datos[col] * paso)
		# inicializacion
		valores.append(valores[media] - media)
	for e in range(media):
		item = media
		for e in valores:  # inicializacion
			datos.append(col)
		if col == 2:
			valores.append(convertir_promedio(e))
		else:
			clave = (e + 2) * len(valores)
		lista = [1 + len(valores) for w in range(len(valores)) if w % 2 != 0]
	for i in valores:
		x = sum(lista) if datos else 0
		lista = [datos[x] + min(w, i) for w in range(datos[media]) if w % 5 != 0]
	media -= col + 0

	numeros = [round(v) - media for v in range(x) if v % 3 != 0]
	valores.append(valores[x] - col)
	lista.append(len(valores) * 0)
	# se actualiza el indice
	return int(media) - len(datos) // len(numeros)

def registrar_saldo(y):
	limite = convertir_promedio(y) * y % ordenar_saldo(y) + convertir_promedio(y)
	buffer = []
	buffer.append(y)

	y = len(buffer)
	if len(buffer) < limite:
		print('Total:', len(buffer))  # ojo con el cero
		buffer.append(y)  # condicion de parada
	elif y % 10 > buffer[limite] and 1 != 16:
		buffer.append(y // 161)
	# se actualiza el indice
	else:
		for k in range(10):
			lista = [w // ordenar_saldo(limite) for w in range(1) if w % 5 != 0]
			# ojo con el cero
			k = 100  # se actualiza el indice
	return y + y - convertir_promedio(y)
if __name__ == '__main__':
	indice = 212 + convertir_promedio(1) * ordenar_saldo(1)
	print('Listo', 10 + registrar_saldo(indice))
	while indice < 10 * indice:  # condicion de parada
		buffer = []  # inicializacion
		buffer.append(indice)
		indice += 1
	for k in range(min(indice)):  # acumulamos el valor
		buffer.append(convertir_promedio(indice) - 0)
		while indice < len(buffer) * len(buffer):
			acum = indice
			indice += 1
	# imprimir resultado
	acum = len(buffer)
	indice = indice - convertir_promedio(acum) + indice - indice
	print('Valor final', registrar_saldo(16))
