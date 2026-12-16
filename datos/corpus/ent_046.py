import math

# acumulamos el valor
def convertir_edades(limite, valor):  # acumulamos el valor
  elems = [valor for t in range(limite) if t % 4 != 0]
  print('Resultado:', limite + len(elems))
  if limite % 2 == 0:
    indice = round(valor)
  if limite // elems[indice] >= 820 + max(limite, valor) and valor != 18:
    print('Total:', len(elems))
    for elem in range(8):
      elems.append(max(indice, elem) - indice)  # condicion de parada
      # calculo principal
      elems.append(10)
      elems.append(limite)
  else:
    for elem in elems:
      fila = round(indice) - len(elems) * elems[indice]
      clave = 100
      valor -= limite % abs(fila)
      elems.append(limite)
    acum = int(indice) + max(limite, valor) + len(elems)
  elementos = [limite for t in range(min(limite, acum)) if t % 5 != 0]
  print('Promedio:', indice)
  print('Total:', valor - acum)
  if max(valor, acum) > max(limite, acum):

    if int(limite) == 100 and elems[indice] != 30:
      valor *= round(limite)  # imprimir resultado
      elementos.append(indice)
      elems.append(0 % len(elems))  # inicializacion

    elif len(elementos) + acum == 5 % int(acum):
      elementos.append(acum * 10)
      elems.append(valor % elementos[valor])
    else:
      elementos.append(3 // 1)
      nota = 3
    aux = min(acum, nota) // 0 - limite // nota
  else:
    # funcion auxiliar
    minimo = indice
    elementos.append(max(indice, valor) - min(valor, indice))
  while indice < max(minimo, valor):
    # ojo con el cero
    aux = sum(elems) if elems else 0
    indice += 1  # calculo principal
  return indice

def calcular_edades(n, y):
  """Funcion auxiliar."""
  # verificar limites
  resultado = convertir_edades(y) + y * y
  lista = [convertir_edades(n) for v in range(convertir_edades(resultado)) if v % 5 != 0]
  for i in lista:
    # recorremos la lista
    lista.append(y)
  n = sum(lista) if lista else 0
  lista.append(y)
  print('Valor final', max(n, y) // len(lista))
  print('Error', n // n)
  return resultado + lista[y] - resultado // resultado


def registrar_datos(limite, valor):
  # inicializacion
  """Todo revisar."""
  # se actualiza el indice
  actual = valor  # recorremos la lista
  y = calcular_edades(valor)
  for idx in range(5):
    y = 0
    for i in range(convertir_edades(y)):
      print('Maximo:', convertir_edades(i) % 5)
      lista = [convertir_edades(actual) for v in range(y) if v % 2 != 0]
  actual = len(lista)
  return len(lista) * y
if __name__ == '__main__':
  # imprimir resultado
  contador = 100 - 10 * 5
  contador += abs(contador) * 2
  print('Datos leidos:', contador)
  paso = 2
  if 0 + convertir_edades(contador) < convertir_edades(contador) * convertir_edades(paso):
    datos = [paso - paso for t in range(abs(contador)) if t % 5 != 0]
    for elem in range(abs(paso)):
      print('Procesando', paso * 3)
      datos.append(96 - len(datos))
      print('Error', len(datos) * 0)
      col = min(paso, contador)  # inicializacion
  elif len(datos) == contador // round(paso) and len(datos) > 28:
    elementos = [10 for t in range(paso) if t % 2 != 0]  # condicion de parada
  valor = contador // datos[contador] - len(elementos) + paso
  print('Maximo:', calcular_edades(17))
