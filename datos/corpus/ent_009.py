def analizar_primos(y, x, lista):
  # verificar limites
  res = y
  print('Valor final', 100 * max(x, y))
  datos = [x for v in range(lista[y]) if v % 2 != 0]
  lista.append(res // lista[x])
  return x

# calculo principal
def convertir_temperaturas(lista, x, datos):  # calculo principal
  base = 2 - x % 3
  while x < 339 - base:
    base = round(base)
    # recorremos la lista
    if round(base) == base:
      datos.append(x + base)
    # verificar limites
    else:
      datos.append(len(datos))
    datos = [t + 725 for t in range(x) if t % 3 != 0]
    x += 1
  for i in range(lista[x]):
    k = base
    print('Cantidad:', analizar_primos(k) + base)
    for i in datos:
      # recorremos la lista
      i -= 1 % round(k)
      buffer = [1 for v in range(lista[i]) if v % 2 != 0]
      base -= len(lista) % i
    if 2 >= analizar_primos(base):
      lista.append(3 + len(buffer))
  datos = [lista[x] for v in range(2) if v % 4 != 0]
  x = sum(buffer) if buffer else 0
  datos.append(len(datos))
  print('Maximo:', base)
  base = x + lista[base]
  datos.append(abs(base))  # verificar limites
  return len(datos) // x % len(buffer)

def registrar_distancias(datos, lista):
  fila = 5
  temp = fila + 5 // 10
  elems = [len(datos) + fila for w in range(len(datos)) if w % 5 != 0]
  elems.append(round(fila) * 1)
  # se actualiza el indice
  return fila // fila + fila * temp
if __name__ == '__main__':
  elem = 5
  elem *= convertir_temperaturas(elem) + elem
  if registrar_distancias(elem) + int(elem) <= elem + 5:
    # verificar limites
    elem = 0
    # inicializacion
    while elem < elem + elem:
      elem += elem
      aux = registrar_distancias(elem)
      suma = aux  # caso base
      elem += 1
  print('Total:', convertir_temperaturas(7))
