"""Prueba de contraste: el núcleo propio frente a la librería datasketch.

datasketch solo se usa aquí, para comparar; el núcleo no la importa.
"""
import random

import pytest

datasketch = pytest.importorskip("datasketch")
from datasketch import MinHash, MinHashLSH  # noqa: E402
from datasketch.lsh import _optimal_param  # noqa: E402

from nucleo.conjuntos import jaccard  # noqa: E402
from nucleo.lsh import IndiceLSH, parametros_optimos  # noqa: E402
from nucleo.minhash import GeneradorMinHash, error_estandar, estimar_jaccard  # noqa: E402


@pytest.mark.parametrize("umbral", [0.5, 0.6, 0.7, 0.8, 0.9])
@pytest.mark.parametrize("num_perm", [64, 128, 256])
def test_parametros_lsh_iguales_a_datasketch(umbral, num_perm):
    assert parametros_optimos(umbral, num_perm) == _optimal_param(umbral, num_perm, 0.5, 0.5)


def _pares_aleatorios(n=25, semilla=0):
    rng = random.Random(semilla)
    universo = [f"g{i}" for i in range(400)]
    pares = []
    for _ in range(n):
        base = set(rng.sample(universo, 120))
        otro = set(rng.sample(sorted(base), rng.randint(20, 120))) | set(rng.sample(universo, rng.randint(0, 60)))
        pares.append((base, otro))
    return pares


def test_estimaciones_comparables_con_datasketch():
    """Ambos estimadores quedan dentro de 4σ del Jaccard exacto."""
    from nucleo.kgramas import hash_base
    gen = GeneradorMinHash(256, 42)
    for a, b in _pares_aleatorios():
        j = jaccard(a, b)
        propio = estimar_jaccard(gen.firma([hash_base(x) for x in a]),
                                 gen.firma([hash_base(x) for x in b]))
        ma, mb = MinHash(num_perm=256, seed=42), MinHash(num_perm=256, seed=42)
        for x in a:
            ma.update(x.encode())
        for x in b:
            mb.update(x.encode())
        ref = ma.jaccard(mb)
        tol = 4 * error_estandar(j, 256) + 1e-9
        assert abs(propio - j) <= tol
        assert abs(ref - j) <= tol


def test_candidatos_lsh_coinciden_con_datasketch_en_copias_exactas():
    """Documentos idénticos son candidatos en ambos índices; disjuntos en ninguno."""
    from nucleo.kgramas import hash_base
    docs = {
        "a": {f"x{i}" for i in range(100)},
        "b": {f"x{i}" for i in range(100)},
        "c": {f"y{i}" for i in range(100)},
        "d": {f"x{i}" for i in range(5)} | {f"z{i}" for i in range(95)},
    }
    gen = GeneradorMinHash(128, 1)
    b, r = parametros_optimos(0.8, 128)
    propio = IndiceLSH(b, r)
    ref = MinHashLSH(threshold=0.8, num_perm=128)
    for k, s in docs.items():
        propio.insertar(k, gen.firma([hash_base(x) for x in s]))
        m = MinHash(num_perm=128, seed=1)
        for x in s:
            m.update(x.encode())
        ref.insert(k, m)
    pares_ref = set()
    for k in docs:
        m = MinHash(num_perm=128, seed=1)
        for x in docs[k]:
            m.update(x.encode())
        for otro in ref.query(m):
            if otro != k:
                pares_ref.add(tuple(sorted((k, otro))))
    assert propio.pares_candidatos() == pares_ref == {("a", "b")}
