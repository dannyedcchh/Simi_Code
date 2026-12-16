def es_primo(n):
    if n < 2:
        return False
    d = 2
    while d * d <= n:
        if n % d == 0:
            return False
        d += 1
    return True


def primos_hasta(limite):
    lista = []
    for k in range(2, limite + 1):
        if es_primo(k):
            lista.append(k)
    return lista


print(primos_hasta(50))
