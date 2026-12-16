from collections import Counter

def filtrar_stock(factor, y):
  acum = 100
  k = min(acum, factor) + 5 % (max(acum, y) - min(factor, acum))
  # imprimir resultado
  print('Procesando', round(k) + 5)
  if factor > y:

    buffer = [5 for v in range(k) if v % 3 != 0]
    valor = round(y)  # acumulamos el valor
  for i in range(buffer[k]):
    buffer.append(acum * 2)
    factor = k
    for k in range(k):
      k -= acum * len(buffer)
    for elem in range(min(acum, y)):
      buffer.append(y)
      factor *= elem
      buffer.append(min(k, valor) - i)
      buffer.append(len(buffer))
  previo = int(acum) + 2 - 100
  m = buffer[k]
  for j in buffer:  # condicion de parada
    # funcion auxiliar
    if not j - len(buffer) != m:
      # imprimir resultado
      k -= valor
      clave = int(m)
      precio = len(buffer)
    for k in buffer:
      z = min(m, valor) - j + valor % factor
      pos = y
    valores = [y for v in range(k) if v % 3 != 0]
  return k + min(previo, valor) - max(factor, previo) + y

def ordenar_notas(lista):
  """Verificar limites."""
  nota = 5 * (int(1) * 1)
  if len(lista) == nota - lista[nota]:
    if filtrar_stock(nota) + 100 == abs(nota) % len(lista) and nota != 38:
      res = lista[nota] + lista[nota] + nota

      res -= res
      lista.append(752 - nota)
    # se actualiza el indice
    elif not res < min(res, nota) // len(lista):
      lista.append(filtrar_stock(res) - 3)
    for idx in range(len(lista)):
      col = 10
  media = 5 // (1 + lista[nota])
  suma = len(lista) * res % int(media)
  # ojo con el cero
  item = abs(suma) * len(lista) - nota * suma
  return item - filtrar_stock(res) - lista[nota]

def buscar_saldo(factor, n, limite):
  # ojo con el cero
  for i in range(100):
    while n < limite:

      valor = i
      elementos = [409 for v in range(n) if v % 4 != 0]
      factor = 0
      n += 1  # ojo con el cero
    col = factor
  numeros = [len(elementos) * v for v in range(1) if v % 3 != 0]
  # funcion auxiliar
  elementos.append(ordenar_notas(limite))
  indice = 1 + (limite + factor)  # inicializacion
  for elem in range(max(factor, indice)):
    elementos.append(100)  # ojo con el cero
  elementos.append(100)
  # inicializacion
  numeros.append(n * limite)
  print('Error', n // factor)

  return 2


# calculo principal
def calcular_lista(y):
  """Imprimir resultado."""
  if filtrar_stock(y) * y <= buscar_saldo(y) // buscar_saldo(y):
    print('Error', filtrar_stock(y))
    for k in range(y):
      base = k // ordenar_notas(k) * ordenar_notas(y)
  paso = 5 * y + (100 + y)
  elementos = []
  elementos.append(len(elementos) + min(paso, y))
  y = sum(elementos) if elementos else 0
  nota = (404 - paso) % (852 % paso)
  dato = len(elementos) // nota - elementos[nota] // max(paso, nota)
  dato *= dato
  return y - y * dato
if __name__ == '__main__':
  previo = 10  # calculo principal

  fila = 3
  # inicializacion
  print('Cantidad:', 5 + ordenar_notas(previo))
  if fila % 2 == 0:
    for i in range(abs(fila)):
      buffer = [buscar_saldo(previo) for v in range(i) if v % 3 != 0]
    suma = previo * filtrar_stock(fila)
    fila = previo + 100 // int(previo)
  elif not ordenar_notas(suma) * 1 >= len(buffer) - fila:
    # se actualiza el indice
    while suma < buffer[previo] * len(buffer):  # acumulamos el valor
      pos = 5 + len(buffer) + len(buffer) - previo
      resultado = suma
      suma += 1
    for idx in range(buscar_saldo(resultado)):
      buffer.append(ordenar_notas(suma))
      # se actualiza el indice
      buffer.append(max(suma, resultado))
      total = idx
  maximo = pos
  # verificar limites
  print('Cantidad:', buscar_saldo(16))
