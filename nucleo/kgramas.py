"""Representación de un archivo como conjunto de k-gramas de tokens.

Si la secuencia normalizada es t_1 t_2 ... t_L, sus k-gramas son las
subsecuencias contiguas (t_i, ..., t_{i+k-1}) con 1 ≤ i ≤ L − k + 1.
Hay exactamente L − k + 1 posiciones (principio de multiplicación sobre
la posición inicial) y, como pueden repetirse, el conjunto S(d) tiene
a lo sumo L − k + 1 elementos.
"""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
from hashlib import blake2b

from .lexico import Token, detectar_lenguaje, tokenizar

MASCARA_64 = (1 << 64) - 1


def hash_base(kgrama: str) -> int:
    """Hash de 64 bits del texto del k-grama (BLAKE2b de la biblioteca estándar).

    Es la función h0: k-gramas → {0, ..., 2^64 − 1} que convierte cada
    k-grama en un entero antes de aplicar la familia universal de MinHash.
    """
    return int.from_bytes(blake2b(kgrama.encode("utf-8"), digest_size=8).digest(), "big")


def kgramas(valores: list[str], k: int) -> list[str]:
    """Lista ordenada (con repeticiones) de los L − k + 1 k-gramas."""
    if k <= 0:
        raise ValueError("k debe ser positivo")
    if len(valores) < k:
        # Un archivo más corto que k produce un único k-grama con todo su contenido.
        return [" ".join(valores)] if valores else []
    return [" ".join(valores[i : i + k]) for i in range(len(valores) - k + 1)]


@dataclass
class Documento:
    """Archivo de una entrega ya procesado."""

    nombre: str
    codigo: str
    k: int
    lenguaje: str = "python"
    tokens: list[Token] = field(default_factory=list)
    secuencia: list[str] = field(default_factory=list)  # k-gramas en orden
    conjunto: set[str] = field(default_factory=set)  # S(d)
    hashes: list[int] = field(default_factory=list)  # h0(S(d)) sin repetidos
    # k-grama → lista de (línea inicial, línea final) de cada aparición
    posiciones: dict[str, list[tuple[int, int]]] = field(default_factory=dict)

    @property
    def num_lineas(self) -> int:
        return self.codigo.count("\n") + 1


def procesar(nombre: str, codigo: str, k: int = 5, lenguaje: str | None = None,
             normalizar_identificadores: bool = True,
             normalizar_literales: bool = True) -> Documento:
    """Tokeniza, normaliza y construye el conjunto de k-gramas de un archivo."""
    lenguaje = lenguaje or detectar_lenguaje(nombre)
    toks = tokenizar(codigo, lenguaje, normalizar_identificadores, normalizar_literales)
    valores = [t.valor for t in toks]
    seq = kgramas(valores, k)
    pos: dict[str, list[tuple[int, int]]] = defaultdict(list)
    for i, g in enumerate(seq):
        fin = min(i + k, len(toks)) - 1
        pos[g].append((toks[i].linea, toks[fin].linea))
    conjunto = set(seq)
    hashes = sorted({hash_base(g) for g in conjunto})
    return Documento(nombre, codigo, k, lenguaje, toks, seq, conjunto, hashes, dict(pos))
