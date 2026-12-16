"""Operaciones con conjuntos e índice de Jaccard exacto.

Por el principio de inclusión-exclusión para dos conjuntos,

    |A ∪ B| = |A| + |B| − |A ∩ B|,

de modo que el índice de Jaccard

    J(A, B) = |A ∩ B| / |A ∪ B| = |A ∩ B| / (|A| + |B| − |A ∩ B|)

se obtiene calculando solo la intersección. Con tablas hash, |A ∩ B|
cuesta min(|A|, |B|) consultas: se recorre el conjunto menor y se busca
cada elemento en el mayor.
"""
from __future__ import annotations

from collections import Counter
from typing import Hashable, Iterable


class ContadorOps:
    """Contador de operaciones elementales, para el análisis de complejidad."""

    def __init__(self) -> None:
        self.c: Counter[str] = Counter()

    def sumar(self, clave: str, n: int = 1) -> None:
        self.c[clave] += n

    def __getitem__(self, clave: str) -> int:
        return self.c[clave]

    def total(self) -> int:
        return sum(self.c.values())

    def como_dict(self) -> dict[str, int]:
        return dict(self.c)


def interseccion_contada(a: set, b: set, ops: ContadorOps | None = None) -> int:
    """|A ∩ B| recorriendo el conjunto menor (min(|A|, |B|) búsquedas)."""
    if len(a) > len(b):
        a, b = b, a
    n = 0
    for x in a:
        if x in b:
            n += 1
    if ops is not None:
        ops.sumar("busquedas", len(a))
    return n


def jaccard(a: set[Hashable], b: set[Hashable], ops: ContadorOps | None = None) -> float:
    """Índice de Jaccard exacto, por inclusión-exclusión.

    Convención: si ambos conjuntos son vacíos se devuelve 0.0, para que dos
    archivos vacíos no se reporten como copia.
    """
    inter = interseccion_contada(a, b, ops)
    union = len(a) + len(b) - inter
    if ops is not None:
        ops.sumar("comparaciones_jaccard")
    return inter / union if union else 0.0


def resumen_inclusion_exclusion(a: set, b: set) -> dict[str, int]:
    """Cardinales que aparecen en la fórmula de inclusión-exclusión."""
    inter = len(a & b)
    return {
        "|A|": len(a),
        "|B|": len(b),
        "|A∩B|": inter,
        "|A∪B|": len(a) + len(b) - inter,
        "|A−B|": len(a) - inter,
        "|B−A|": len(b) - inter,
    }


def contencion(a: set, b: set) -> float:
    """Contención C(A, B) = |A ∩ B| / |A| (qué fracción de A aparece en B)."""
    return len(a & b) / len(a) if a else 0.0


def todos_los_pares(nombres: Iterable[str]) -> list[tuple[str, str]]:
    """Los C(n, 2) = n(n − 1)/2 pares no ordenados, en orden lexicográfico."""
    lista = sorted(nombres)
    return [(lista[i], lista[j]) for i in range(len(lista)) for j in range(i + 1, len(lista))]
