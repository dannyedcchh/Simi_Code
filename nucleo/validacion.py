"""Casos de validación mínima calculados a mano.

Cada caso compara el valor teórico (obtenido con lápiz y papel con las
fórmulas del curso) con el valor que calcula el software.
"""
from __future__ import annotations

import math
import random
from fractions import Fraction

from .conjuntos import jaccard, resumen_inclusion_exclusion
from .kgramas import kgramas, procesar
from .lsh import prob_candidato, umbral_aproximado
from .minhash import GeneradorMinHash, estimar_jaccard, error_estandar


def _fila(id_, caso, desarrollo, teorico, software, tol=1e-9):
    if isinstance(teorico, (int, Fraction)) and isinstance(software, (int, Fraction)):
        ok = teorico == software
    else:
        ok = abs(float(teorico) - float(software)) <= tol
    fmt = lambda v: str(v) if isinstance(v, (int, Fraction, str)) else f"{v:.4f}"
    return {"id": id_, "caso": caso, "desarrollo_a_mano": desarrollo,
            "valor_teorico": fmt(teorico), "valor_software": fmt(software),
            "coincide": "Sí" if ok else "No"}


def casos_conjuntos() -> list[dict]:
    filas = []
    A, B = {1, 2, 3, 4}, {3, 4, 5, 6}
    filas.append(_fila("V1", "J({1,2,3,4}, {3,4,5,6})",
                       "|A∩B| = 2; |A∪B| = 4 + 4 − 2 = 6; J = 2/6 = 1/3",
                       Fraction(1, 3), Fraction(jaccard(A, B)).limit_denominator(1000)))
    r = resumen_inclusion_exclusion(A, B)
    filas.append(_fila("V2", "|A∪B| por inclusión-exclusión",
                       "|A| + |B| − |A∩B| = 4 + 4 − 2 = 6", 6, r["|A∪B|"]))
    filas.append(_fila("V3", "J({a,b,c}, {a,b,c})", "|A∩B| = 3 = |A∪B| → J = 1",
                       1.0, jaccard({"a", "b", "c"}, {"a", "b", "c"})))
    filas.append(_fila("V4", "J({a,b}, {c,d}) (disjuntos)", "|A∩B| = 0 → J = 0",
                       0.0, jaccard({"a", "b"}, {"c", "d"})))
    A2, B2 = {"x", "y", "z", "w", "v"}, {"y", "z", "w", "u"}
    filas.append(_fila("V5", "J({v,w,x,y,z}, {u,w,y,z})",
                       "|A∩B| = 3; |A∪B| = 5 + 4 − 3 = 6; J = 3/6 = 0,5",
                       0.5, jaccard(A2, B2)))
    return filas


def casos_codigo() -> list[dict]:
    filas = []
    a = procesar("a.py", "total = precio * cantidad\n", k=3)
    b = procesar("b.py", "suma = costo * unidades  # renombrado\n", k=3)
    filas.append(_fila("V6", "Renombrado: «total = precio * cantidad» vs «suma = costo * unidades»",
                       "Ambos se normalizan a «ID = ID * ID»; 3-gramas iguales → J = 1",
                       1.0, jaccard(a.conjunto, b.conjunto)))
    a = procesar("a.py", "x = a + b\n", k=2)
    b = procesar("b.py", "x = a - b\n", k=2)
    filas.append(_fila("V7", "«x = a + b» vs «x = a − b» con k = 2",
                       "A = {ID =, = ID, ID +, + ID}; B = {ID =, = ID, ID −, − ID}; "
                       "|A∩B| = 2, |A∪B| = 6 → J = 1/3",
                       1 / 3, jaccard(a.conjunto, b.conjunto)))
    sec = ["t1", "t2", "t3", "t4", "t5", "t6", "t7", "t8", "t9", "t10"]
    filas.append(_fila("V8", "Número de 3-gramas de una secuencia de 10 tokens",
                       "L − k + 1 = 10 − 3 + 1 = 8", 8, len(kgramas(sec, 3))))
    a = procesar("a.py", "# comentario largo\n\n\nx=1\n", k=2)
    b = procesar("b.py", "x   =   1   # otro comentario\n", k=2)
    filas.append(_fila("V9", "Comentarios y espacios no alteran el conjunto",
                       "Ambos se normalizan a «ID = NUM» → J = 1",
                       1.0, jaccard(a.conjunto, b.conjunto)))
    return filas


def casos_lsh() -> list[dict]:
    s, b, r = 0.8, 20, 5
    teo = 1 - (1 - 0.8**5) ** 20
    filas = [_fila("V10", "P(candidato) con s = 0,8, b = 20, r = 5",
                   "1 − (1 − 0,8⁵)²⁰ = 1 − 0,67232²⁰ ≈ 0,99964", teo, prob_candidato(s, b, r))]
    filas.append(_fila("V11", "Umbral aproximado con b = 20, r = 5",
                       "(1/20)^(1/5) ≈ 0,5493", (1 / 20) ** (1 / 5), umbral_aproximado(b, r)))
    return filas


def error_vs_k(ks=(16, 64, 256), repeticiones: int = 200, semilla: int = 7) -> list[dict]:
    """Error absoluto medio del estimador para un par con J = 1/3 conocido.

    A = {0, …, 199}, B = {100, …, 299}: |A∩B| = 100, |A∪B| = 300, J = 1/3.
    """
    from .kgramas import hash_base
    A = sorted(hash_base(str(i)) for i in range(0, 200))
    B = sorted(hash_base(str(i)) for i in range(100, 300))
    J = 1 / 3
    rng = random.Random(semilla)
    filas = []
    for k in ks:
        errores = []
        for _ in range(repeticiones):
            g = GeneradorMinHash(k, rng.randrange(1 << 30))
            errores.append(abs(estimar_jaccard(g.firma(A), g.firma(B)) - J))
        filas.append({"k": k, "error_abs_medio": sum(errores) / len(errores),
                      "error_teorico_esperado": error_estandar(J, k) * math.sqrt(2 / math.pi)})
    return filas


def caso_error_decrece() -> dict:
    filas = error_vs_k()
    e = [f["error_abs_medio"] for f in filas]
    decrece = all(e[i] > e[i + 1] for i in range(len(e) - 1))
    return {"id": "V12", "caso": "El error del estimado disminuye al aumentar k (J = 1/3; 200 repeticiones)",
            "desarrollo_a_mano": "σ = √(J(1 − J)/k): 0,118 (k=16), 0,059 (k=64), 0,029 (k=256)",
            "valor_teorico": "decreciente",
            "valor_software": " > ".join(f"{x:.4f}" for x in e),
            "coincide": "Sí" if decrece else "No"}


def todos_los_casos() -> list[dict]:
    return casos_conjuntos() + casos_codigo() + casos_lsh() + [caso_error_decrece()]
