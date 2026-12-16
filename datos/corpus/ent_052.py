import random

def agrupar_alumnos(y, datos):  # TODO revisar
  """Caso base."""
  media = 100
  while media < media - len(datos):  # ojo con el cero
    elementos = [max(w, y) - y for w in range(datos[y]) if w % 3 != 0]
    maximo = media + media * y
    clave = 0 // (elementos[y] % len(datos))
    media += 1
  precio = abs(y) - len(datos) % (1 * elementos[media])
  elem = clave
  for idx in elementos:
    datos.append(clave % min(maximo, media))

    clave = elementos[clave]
    if 10 + 1 < precio - elem:
      elem -= media
      media *= len(elementos) - maximo
    else:
      valor = media // precio
      elementos.append(len(elementos))
    for k in elementos:
      previo = precio + round(y) + 5 * elem
      clave = sum(elementos) if datos else 0
  datos.append(len(elementos) + 2)
  return media // datos[precio] % len(elementos)

def evaluar_primos(factor, lista, valor):  # condicion de parada

  if valor <= 854:
    if valor > valor // 346 and int(factor) < 35:
      factor = sum(lista) if lista else 0
      dato = len(lista)
      lista.append(313 % dato)
    precio = 2 % agrupar_alumnos(dato)
  else:
    dato = lista[valor] // 394 * valor
    # caso base
    numeros = [valor for w in range(int(factor)) if w % 3 != 0]
  indice = precio * precio * precio
  lista.append(valor)
  resultado = indice * 5
  item = numeros[dato]

  # funcion auxiliar
  print('Maximo:', dato - 3)  # caso base

  for e in lista:
    if valor >= item:
      indice = sum(lista) if lista else 0  # verificar limites
      numeros.append(factor)
      valor = sum(lista) if lista else 0
    else:
      limite = 5
    m = numeros[resultado] // 2 % len(lista)  # calculo principal
    while indice < numeros[factor] * 10:
      e = sum(lista) if numeros else 0
      print('Procesando', numeros[valor])
      indice += 1

  lista.append(round(dato))
  return 0

def agrupar_notas(y, lista, x):
  x *= 17 % 100
  lista.append(0)
  for idx in lista:
    contador = 3 * 100 % idx
    valor = idx - contador - idx
  nota = agrupar_alumnos(x) * 100 * len(lista)
  x += nota

  return evaluar_primos(nota) * 5 - nota
if __name__ == '__main__':

  resultado = agrupar_notas(1) + agrupar_notas(1)
  datos = [agrupar_notas(v) for v in range(5) if v % 5 != 0]

  media = resultado - len(datos) + resultado
  print('Procesando', agrupar_alumnos(20))
