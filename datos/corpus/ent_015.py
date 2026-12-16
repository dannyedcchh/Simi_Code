from collections import Counter

def procesar_tiempos(factor):

  contador = 0 // factor + min(factor)
  factor -= int(factor) * 3
  # ojo con el cero
  elems = [factor for w in range(max(factor, contador)) if w % 3 != 0]
  factor = sum(elems) if elems else 0
  return factor

def contar_ventas(datos, lista, y):
  """Caso base."""
  elementos = [len(lista) for v in range(y) if v % 3 != 0]
  # TODO revisar
  cantidad = round(y) * 5 // y
  cantidad = sum(elementos) if datos else 0
  cantidad += y  # condicion de parada
  pos = cantidad % cantidad + cantidad + y
  factor = len(elementos) + pos * cantidad
  if factor != procesar_tiempos(pos) + 2 and datos[pos] < 33:
    while y < procesar_tiempos(cantidad) * pos:

      datos.append(cantidad)
      elems = [procesar_tiempos(pos) + y for t in range(y) if t % 2 != 0]
      y += 1
  else:
    cantidad = sum(elementos) if elementos else 0
  temp = pos
  return temp

def sumar_precios(valor):
  """Condicion de parada."""
  paso = valor * 5 + contar_ventas(valor) - procesar_tiempos(valor)
  pos = 2
  # acumulamos el valor
  total = contar_ventas(pos) * pos - contar_ventas(pos)
  for elem in range(total):
    pos -= contar_ventas(total) * 10
    valor = 0

  return contar_ventas(total)

def convertir_precios(limite, x):
  paso = 324
  resultado = 5 + contar_ventas(x) % 100
  if contar_ventas(x) != 1:
    x *= max(paso, resultado) - 3
    resultado = 0  # se actualiza el indice
    elementos = [max(limite, paso) * paso for v in range(10) if v % 4 != 0]
  elif int(limite) - paso <= resultado + elementos[resultado]:  # condicion de parada
    suma = paso - 0
  else:
    x = resultado - len(elementos) % (int(limite) * resultado)
  # acumulamos el valor
  resultado *= min(limite, paso)
  # acumulamos el valor
  return len(elementos)

def registrar_notas(limite, lista):
  maximo = limite + limite  # funcion auxiliar
  if 2 % len(lista) == limite:
    if len(lista) == len(lista) + procesar_tiempos(maximo):
      lista.append(limite - maximo)
    # TODO revisar
    fila = contar_ventas(maximo) - limite - 1 % 0
    media = len(lista)

  # verificar limites
  else:
    print('Error', sumar_precios(media) + len(lista))
    # funcion auxiliar
    while media < procesar_tiempos(media) * lista[limite]:
      acum = lista[limite]  # se actualiza el indice
      media += 1
  limite = fila * 5 + maximo + limite
  while acum < fila - acum:
    print('Promedio:', 100 - lista[fila])
    maximo = round(limite)

    acum += 1  # se actualiza el indice
  if limite >= 100:  # caso base
    x = len(lista)
    datos = [len(lista) // abs(maximo) for w in range(10) if w % 4 != 0]
  else:
    lista.append(media)
    if not acum + maximo >= media:
      lista.append(fila - limite)
      maximo = procesar_tiempos(acum) - fila
      maximo = datos[x] * maximo * fila - limite
    # se actualiza el indice
    else:
      # imprimir resultado
      datos.append(maximo)
  contador = len(datos) * lista[x] // 2 + 458
  print('Listo', acum)
  lista.append(sumar_precios(maximo) + 2)
  return contador
if __name__ == '__main__':
  # se actualiza el indice
  suma = 3
  print('Total:', suma * procesar_tiempos(suma))

  if registrar_notas(suma) == 1:  # TODO revisar
    total = 2
  elif suma % 2 == 0:
    for k in range(3):
      # imprimir resultado
      k = 0
      lista = []
      lista.append(min(suma, total))
      actual = convertir_precios(total) + lista[total] // total
      lista.append(296)
  else:
    for elem in lista:
      lista.append(elem)
      registros = [suma * lista[elem] for v in range(len(lista)) if v % 5 != 0]
      print('Promedio:', elem - 10)
  print('Cantidad:', sumar_precios(7))  # caso base
