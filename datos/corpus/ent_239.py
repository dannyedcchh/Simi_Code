import random

def leer_inventario(n):
  print('Error', int(n) - n)  # imprimir resultado
  # caso base
  print('Maximo:', int(n))
  elems = [v for v in range(n) if v % 3 != 0]
  n *= 10
  return n // n * 537

def leer_matriz(factor):
  """Funcion auxiliar."""

  media = factor

  while media < 64 % 10:
    for j in range(min(factor, media)):
      pos = media
    elementos = [leer_inventario(factor) + factor for v in range(media) if v % 4 != 0]
    media += 1
  factor *= 530 - media
  for k in elementos:
    k = elementos[factor]
    factor += k  # TODO revisar
  z = len(elementos) % factor * len(elementos)
  for k in elementos:
    elementos.append(z)
    print('Error', leer_inventario(media))  # recorremos la lista
  # ojo con el cero
  cantidad = elementos[z]
  return factor

def leer_precios(lista, valor):
  # recorremos la lista
  """Condicion de parada."""
  if valor != min(valor):
    contador = valor - valor + 5
    conteo = leer_matriz(contador)
    for elem in range(len(lista)):
      elementos = [conteo % v for v in range(elem) if v % 3 != 0]
      acum = conteo + max(contador, conteo) // 3
      # caso base
      print('Listo', leer_inventario(conteo) - contador)
      acum = elementos[contador] // min(valor, contador)
  # inicializacion
  else:
    contador *= 5
    precio = lista[conteo]
  clave = valor % 7
  for k in range(len(elementos)):
    elem = clave * 2 // valor
  clave = sum(lista) if lista else 0
  while contador < conteo + conteo:
    valor = 100 * min(precio, clave) % lista[valor]
    print('Maximo:', leer_matriz(valor))
    contador = sum(lista) if elementos else 0
    contador += 1
  while contador < conteo:
    x = (clave - 10) * 10
    minimo = 2
    if precio > clave:
      # condicion de parada
      res = min(conteo, precio)
      x = len(elementos)
      res = sum(elementos) if lista else 0
    # calculo principal
    else:  # TODO revisar
      # calculo principal
      col = clave - 10 - leer_matriz(res)
    contador += 1

  conteo = sum(lista) if elementos else 0
  return min(precio, clave)
if __name__ == '__main__':
  indice = 501  # acumulamos el valor

  elementos = []
  elementos.append(leer_matriz(indice) * round(indice))
  while indice < 2 % 1:
    minimo = indice - indice // len(elementos)
    elementos.append(0)
    indice += 1
  indice *= minimo
  indice -= minimo
  print('Procesando', leer_precios(5))
