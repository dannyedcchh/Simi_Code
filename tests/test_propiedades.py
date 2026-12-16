"""Pruebas de propiedades con hypothesis."""
from hypothesis import given, settings
from hypothesis import strategies as st

from nucleo.conjuntos import jaccard, resumen_inclusion_exclusion
from nucleo.kgramas import kgramas
from nucleo.lexico import texto_normalizado, tokenizar
from nucleo.lsh import prob_candidato
from nucleo.minhash import GeneradorMinHash, estimar_jaccard

conjuntos = st.sets(st.integers(0, 60), max_size=40)


@given(conjuntos, conjuntos)
def test_jaccard_simetrico_y_acotado(a, b):
    j = jaccard(a, b)
    assert 0.0 <= j <= 1.0
    assert j == jaccard(b, a)


@given(conjuntos, conjuntos)
def test_jaccard_es_inclusion_exclusion(a, b):
    if a | b:
        assert jaccard(a, b) == len(a & b) / len(a | b)


@given(conjuntos, conjuntos)
def test_formula_de_la_union(a, b):
    assert resumen_inclusion_exclusion(a, b)["|A∪B|"] == len(a | b)


@given(st.sets(st.integers(0, 60), min_size=1, max_size=40))
def test_jaccard_reflexivo(a):
    assert jaccard(a, a) == 1.0


@given(st.sets(st.integers(0, 60), min_size=1), st.sets(st.integers(61, 120), min_size=1))
def test_disjuntos_tienen_jaccard_cero(a, b):
    assert jaccard(a, b) == 0.0


@settings(max_examples=40, deadline=None)
@given(conjuntos, conjuntos, st.integers(0, 1000))
def test_minhash_acotado_y_simetrico(a, b, semilla):
    g = GeneradorMinHash(32, semilla)
    fa, fb = g.firma(sorted(a)), g.firma(sorted(b))
    e = estimar_jaccard(fa, fb)
    assert 0.0 <= e <= 1.0
    assert e == estimar_jaccard(fb, fa)


@settings(max_examples=40, deadline=None)
@given(st.sets(st.integers(0, 10**9), min_size=1, max_size=40), st.integers(0, 1000))
def test_minhash_no_depende_del_orden(a, semilla):
    g = GeneradorMinHash(16, semilla)
    assert g.firma(sorted(a)) == g.firma(sorted(a, reverse=True))


@settings(max_examples=40, deadline=None)
@given(st.sets(st.integers(0, 10**6), min_size=1, max_size=30),
       st.sets(st.integers(0, 10**6), min_size=1, max_size=30))
def test_firma_de_la_union_es_el_minimo(a, b):
    """sig(A ∪ B) = min(sig(A), sig(B)) posición a posición."""
    g = GeneradorMinHash(16, 1)
    fa, fb, fu = g.firma(list(a)), g.firma(list(b)), g.firma(list(a | b))
    assert fu == [min(x, y) for x, y in zip(fa, fb)]


@given(st.lists(st.sampled_from(["ID", "=", "+", "NUM", "(", ")"]), max_size=50),
       st.integers(1, 8))
def test_cantidad_de_kgramas(tokens, k):
    n = len(kgramas(tokens, k))
    if len(tokens) >= k:
        assert n == len(tokens) - k + 1
    else:
        assert n == (1 if tokens else 0)


@given(st.floats(0, 1), st.floats(0, 1), st.integers(1, 30), st.integers(1, 20))
def test_curva_s_monotona(s1, s2, b, r):
    lo, hi = min(s1, s2), max(s1, s2)
    assert prob_candidato(lo, b, r) <= prob_candidato(hi, b, r) + 1e-12


IDENT = st.from_regex(r"[a-z]{3,8}", fullmatch=True).filter(
    lambda s: s not in {"for", "and", "not", "def", "del", "try", "len", "sum", "max", "min",
                        "abs", "int", "str", "set", "zip", "map", "pop", "get", "add", "put",
                        "log", "out", "std", "cin", "new", "var", "let", "char", "long", "void",
                        "auto", "case", "else", "enum", "from", "goto", "list", "dict", "elif",
                        "with", "pass", "none", "true", "keys", "push", "size", "true", "null",
                        "this", "byte", "while", "range", "print", "input", "float", "tuple",
                        "split", "strip", "lower", "upper", "items", "round", "class", "break",
                        "yield", "raise", "async", "await", "match", "const", "short", "super",
                        "throw", "false", "final", "catch", "union", "using", "endl", "join",
                        "open", "sorted", "values", "append", "extend", "insert", "format",
                        "length", "string", "struct", "static", "return", "import", "lambda",
                        "global", "assert", "except", "public", "double", "switch", "delete",
                        "inline", "friend", "signed", "sizeof", "extern", "native", "typedef",
                        "boolean", "println", "printf", "scanf", "malloc", "strlen", "strcpy",
                        "vector", "console", "unsigned", "register", "volatile", "continue",
                        "finally", "nonlocal", "abstract", "function", "operator", "template",
                        "typename", "virtual", "default", "extends", "package", "private",
                        "reversed", "isinstance", "enumerate", "filter", "divmod", "main",
                        "is", "in", "or", "if", "as", "do", "pow", "any", "all", "math"})


@given(IDENT, IDENT, IDENT, IDENT, st.integers(0, 999), st.integers(0, 999))
def test_renombrar_no_cambia_la_normalizacion(a, b, c, d, n1, n2):
    p1 = f"{a} = {b} + {n1}\nprint({a})"
    p2 = f"{c} = {d} + {n2}  # cambio\nprint({c})"
    assert texto_normalizado(tokenizar(p1)) == texto_normalizado(tokenizar(p2))
