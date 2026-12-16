"""Trabajo individual - calculo de notas."""


def obtener_lista(cadena):
    # convierte la cadena en lista de numeros
    resultado = []
    for trozo in cadena.split(";"):
        x = float(trozo)
        if 0 <= x <= 20:
            resultado.append(x)
    return resultado


def contar_aprobados(lista, nota_min=11):
    c = 0
    for nota in lista:
        if nota >= nota_min:
            c += 1
    return c


def media(lista):
    # suma de todas las notas
    s = 0
    for nota in lista:
        s += nota
    return s / len(lista)


if __name__ == "__main__":
    valores = obtener_lista("11;16;9;18;13")
    print("La media es", media(valores))
    print("Aprobaron", contar_aprobados(valores))
