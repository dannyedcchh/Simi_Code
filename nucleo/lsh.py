"""Índice LSH por bandas (Indyk y Motwani, 1998; Leskovec et al., cap. 3).

La firma de k = b·r valores se divide en b bandas de r filas. Dos documentos
son candidatos si coinciden en todas las filas de al menos una banda.

Si J(A, B) = s, cada fila coincide con probabilidad s; por el principio de
multiplicación (filas independientes) una banda coincide con probabilidad
s^r, y por el complemento ninguna de las b bandas coincide con probabilidad
(1 − s^r)^b. Así,

    P(candidato | s) = 1 − (1 − s^r)^b,                       (curva S)

y el umbral donde la curva sube más rápido es aproximadamente (1/b)^(1/r).
"""
from __future__ import annotations

from collections import defaultdict
from functools import lru_cache
from typing import Hashable, Sequence

from .conjuntos import ContadorOps


def prob_candidato(s: float, b: int, r: int) -> float:
    """Probabilidad de que un par con similitud s sea candidato."""
    return 1.0 - (1.0 - s**r) ** b


def umbral_aproximado(b: int, r: int) -> float:
    """t ≈ (1/b)^(1/r)."""
    return (1.0 / b) ** (1.0 / r)


def _integrar(f, a: float, c: float, n: int = 200) -> float:
    """Regla del trapecio con n subintervalos."""
    if c <= a:
        return 0.0
    h = (c - a) / n
    total = 0.5 * (f(a) + f(c))
    for i in range(1, n):
        total += f(a + i * h)
    return total * h


def prob_falso_positivo(umbral: float, b: int, r: int) -> float:
    """Área bajo la curva S para s < umbral (pares disimilares que pasan)."""
    return _integrar(lambda s: prob_candidato(s, b, r), 0.0, umbral)


def prob_falso_negativo(umbral: float, b: int, r: int) -> float:
    """Área sobre la curva S para s ≥ umbral (pares similares que se pierden)."""
    return _integrar(lambda s: 1.0 - prob_candidato(s, b, r), umbral, 1.0)


@lru_cache(maxsize=256)
def parametros_optimos(umbral: float, num_perm: int,
                       peso_fp: float = 0.5, peso_fn: float = 0.5) -> tuple[int, int]:
    """(b, r) con b·r ≤ num_perm que minimiza peso_fp·FP + peso_fn·FN.

    Se exploran todos los pares (b, r): a lo sumo num_perm·H(num_perm) casos.
    """
    if not 0.0 < umbral < 1.0:
        raise ValueError("El umbral debe estar en (0, 1)")
    mejor = (float("inf"), 1, num_perm)
    for b in range(1, num_perm + 1):
        for r in range(1, num_perm // b + 1):
            costo = (peso_fp * prob_falso_positivo(umbral, b, r)
                     + peso_fn * prob_falso_negativo(umbral, b, r))
            if costo < mejor[0]:
                mejor = (costo, b, r)
    return mejor[1], mejor[2]


class IndiceLSH:
    """Tablas hash por banda: (banda, valores de la banda) → claves."""

    def __init__(self, b: int, r: int) -> None:
        if b <= 0 or r <= 0:
            raise ValueError("b y r deben ser positivos")
        self.b, self.r = b, r
        self.tablas: list[dict[tuple, list[Hashable]]] = [defaultdict(list) for _ in range(b)]
        self.claves: list[Hashable] = []

    def insertar(self, clave: Hashable, firma: Sequence[int],
                 ops: ContadorOps | None = None) -> None:
        if len(firma) < self.b * self.r:
            raise ValueError(f"La firma tiene {len(firma)} valores y se necesitan b·r = {self.b * self.r}")
        for i in range(self.b):
            banda = tuple(firma[i * self.r : (i + 1) * self.r])
            self.tablas[i][banda].append(clave)
        self.claves.append(clave)
        if ops is not None:
            ops.sumar("inserciones_banda", self.b)

    def consultar(self, firma: Sequence[int]) -> set[Hashable]:
        """Claves que comparten al menos una banda con la firma dada."""
        res: set[Hashable] = set()
        for i in range(self.b):
            res.update(self.tablas[i].get(tuple(firma[i * self.r : (i + 1) * self.r]), ()))
        return res

    def pares_candidatos(self) -> set[tuple[Hashable, Hashable]]:
        """Pares no ordenados que comparten al menos una cubeta."""
        pares: set[tuple] = set()
        for tabla in self.tablas:
            for cubeta in tabla.values():
                if len(cubeta) < 2:
                    continue
                ordenada = sorted(set(cubeta))
                for x in range(len(ordenada)):
                    for y in range(x + 1, len(ordenada)):
                        pares.add((ordenada[x], ordenada[y]))
        return pares

    def tamano_cubetas(self) -> list[int]:
        return [len(c) for t in self.tablas for c in t.values()]
