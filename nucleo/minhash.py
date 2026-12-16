"""Firmas MinHash (Broder, 1997).

Se usa la familia universal de funciones hash

    h_{a,b}(x) = (a·x + b) mod p,   p = 2^61 − 1 (primo de Mersenne),
    a ∈ {1, …, p − 1},  b ∈ {0, …, p − 1},

que se comporta como una permutación aleatoria de {0, …, p − 1}. Para cada
una de las k funciones, la firma guarda el mínimo sobre el conjunto:

    sig_i(S) = min_{x ∈ S} h_i(x).

Propiedad fundamental: si h es una permutación aleatoria,
P[min h(A) = min h(B)] = |A ∩ B| / |A ∪ B| = J(A, B), porque el mínimo de
A ∪ B es igualmente probable en cualquiera de sus elementos y ambos
mínimos coinciden exactamente cuando ese elemento está en A ∩ B.

Por tanto, Ĵ = (1/k)·#{i : sig_i(A) = sig_i(B)} es un estimador insesgado
con varianza J(1 − J)/k (suma de k ensayos de Bernoulli independientes).
El error típico decrece como 1/√k.
"""
from __future__ import annotations

import math
import random
from typing import Sequence

from .conjuntos import ContadorOps

PRIMO = (1 << 61) - 1
VACIO = PRIMO  # valor de la firma para un conjunto vacío (mayor que cualquier hash)


class GeneradorMinHash:
    """Familia de k funciones hash universales con semilla fija."""

    def __init__(self, num_perm: int = 128, semilla: int = 1) -> None:
        if num_perm <= 0:
            raise ValueError("num_perm debe ser positivo")
        self.num_perm = num_perm
        self.semilla = semilla
        rng = random.Random(semilla)
        self.a = [rng.randrange(1, PRIMO) for _ in range(num_perm)]
        self.b = [rng.randrange(0, PRIMO) for _ in range(num_perm)]

    def firma(self, hashes: Sequence[int], ops: ContadorOps | None = None) -> list[int]:
        """Firma MinHash de un conjunto dado por sus hashes base.

        Costo: k·|S| evaluaciones de h_i (O(k·|S|)).
        """
        if not hashes:
            return [VACIO] * self.num_perm
        p = PRIMO
        xs = [x % p for x in hashes]
        firma = [min([(a * x + b) % p for x in xs]) for a, b in zip(self.a, self.b)]
        if ops is not None:
            ops.sumar("evaluaciones_hash", self.num_perm * len(xs))
        return firma


def estimar_jaccard(f1: Sequence[int], f2: Sequence[int]) -> float:
    """Ĵ = fracción de posiciones donde las firmas coinciden."""
    if len(f1) != len(f2):
        raise ValueError("Las firmas deben tener la misma longitud")
    if not f1:
        return 0.0
    iguales = sum(1 for x, y in zip(f1, f2) if x == y and x != VACIO)
    return iguales / len(f1)


def error_estandar(j: float, k: int) -> float:
    """Desviación estándar teórica del estimador: √(J(1 − J)/k)."""
    return math.sqrt(max(j * (1 - j), 0.0) / k)


def banda_error(j: float, k: int, z: float = 1.96) -> tuple[float, float]:
    """Banda teórica J ± z·√(J(1 − J)/k), recortada a [0, 1]."""
    e = z * error_estandar(j, k)
    return max(0.0, j - e), min(1.0, j + e)


def k_para_error(epsilon: float, z: float = 1.96) -> int:
    """Número de funciones hash que garantiza error ≤ ε con J = 0,5 (peor caso).

    De z·√(0,25/k) ≤ ε se obtiene k ≥ (z / (2ε))².
    """
    return math.ceil((z / (2 * epsilon)) ** 2)
