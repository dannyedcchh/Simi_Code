"""Agrupamiento de entregas sospechosas.

La relación «a y b son similares (J ≥ umbral)» es reflexiva y simétrica,
pero no transitiva. Su cierre reflexivo-transitivo es una relación de
equivalencia cuyas clases son los grupos de copia; se calculan con la
estructura unión-búsqueda (Union-Find) en tiempo casi lineal.

El orden de la matriz de similitud se obtiene por agrupamiento jerárquico
de enlace simple: se procesan los pares de mayor a menor similitud y, al
unir dos grupos, se concatenan sus listas de hojas.
"""
from __future__ import annotations

from typing import Hashable, Iterable, Sequence


class UnionFind:
    def __init__(self, elementos: Iterable[Hashable]) -> None:
        self.padre = {e: e for e in elementos}
        self.rango = {e: 0 for e in self.padre}

    def buscar(self, x: Hashable) -> Hashable:
        raiz = x
        while self.padre[raiz] != raiz:
            raiz = self.padre[raiz]
        while self.padre[x] != raiz:  # compresión de caminos
            self.padre[x], x = raiz, self.padre[x]
        return raiz

    def unir(self, x: Hashable, y: Hashable) -> bool:
        rx, ry = self.buscar(x), self.buscar(y)
        if rx == ry:
            return False
        if self.rango[rx] < self.rango[ry]:
            rx, ry = ry, rx
        self.padre[ry] = rx
        if self.rango[rx] == self.rango[ry]:
            self.rango[rx] += 1
        return True


def grupos(elementos: Iterable[Hashable], pares: Iterable[tuple[Hashable, Hashable, float]],
           umbral: float) -> list[list[Hashable]]:
    """Clases de equivalencia (tamaño ≥ 2) del cierre de «J ≥ umbral»."""
    elementos = list(elementos)
    uf = UnionFind(elementos)
    for a, b, j in pares:
        if j >= umbral:
            uf.unir(a, b)
    clases: dict[Hashable, list[Hashable]] = {}
    for e in elementos:
        clases.setdefault(uf.buscar(e), []).append(e)
    res = [sorted(c) for c in clases.values() if len(c) > 1]
    res.sort(key=lambda c: (-len(c), c[0]))
    return res


def orden_enlace_simple(n: int, sim: Sequence[Sequence[float]]) -> list[int]:
    """Permutación de 0..n−1 que deja juntos los elementos más parecidos."""
    hojas = {i: [i] for i in range(n)}
    uf = UnionFind(range(n))
    aristas = sorted(((sim[i][j], i, j) for i in range(n) for j in range(i + 1, n)),
                     reverse=True)
    for _, i, j in aristas:
        ri, rj = uf.buscar(i), uf.buscar(j)
        if ri == rj:
            continue
        li, lj = hojas.pop(ri), hojas.pop(rj)
        uf.unir(ri, rj)
        hojas[uf.buscar(ri)] = li + lj
    orden: list[int] = []
    for lista in hojas.values():
        orden.extend(lista)
    return orden
