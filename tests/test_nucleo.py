"""Pruebas unitarias del núcleo."""
import io
import zipfile

import pytest

from nucleo.agrupamiento import UnionFind, grupos, orden_enlace_simple
from nucleo.conjuntos import ContadorOps, jaccard, resumen_inclusion_exclusion, todos_los_pares
from nucleo.detector import Configuracion, analizar, exportar_csv, leer_zip
from nucleo.fragmentos import bloques_coincidentes, cobertura
from nucleo.kgramas import kgramas, procesar
from nucleo.lexico import detectar_lenguaje, texto_normalizado, tokenizar
from nucleo.lsh import (IndiceLSH, parametros_optimos, prob_candidato,
                        umbral_aproximado)
from nucleo.minhash import VACIO, GeneradorMinHash, banda_error, estimar_jaccard, k_para_error
from nucleo.validacion import todos_los_casos

PROG = '''def promedio(lista):
    """Calcula el promedio."""
    total = 0  # acumulador
    for x in lista:
        total += x
    return total / len(lista)
'''

PROG_RENOMBRADO = '''def media(valores):
    # otra versión
    s = 10
    for v in valores:
        s += v

    return s / len(valores)
'''


# ---------------------------------------------------------------- léxico
def test_normalizacion_ignora_nombres_comentarios_y_literales():
    a = texto_normalizado(tokenizar(PROG))
    b = texto_normalizado(tokenizar(PROG_RENOMBRADO))
    assert a == b


def test_normalizacion_opcional_conserva_nombres():
    t = tokenizar("total = 1", normalizar_identificadores=False, normalizar_literales=False)
    assert [x.valor for x in t] == ["total", "=", "1"]


def test_lenguaje_c_comentarios_y_lineas():
    codigo = "int a = 1; // uno\n/* bloque\n de dos */ int b = 2;\n"
    t = tokenizar(codigo, "c")
    assert texto_normalizado(t) == "int ID = NUM ; int ID = NUM ;"
    assert t[0].linea == 1 and t[-1].linea == 3


def test_detectar_lenguaje():
    assert detectar_lenguaje("Main.java") == "c"
    assert detectar_lenguaje("a.py") == "python"
    assert detectar_lenguaje("x.cpp") == "c"


# ---------------------------------------------------------------- k-gramas
@pytest.mark.parametrize("L,k", [(10, 3), (5, 5), (8, 1)])
def test_numero_de_kgramas(L, k):
    assert len(kgramas([str(i) for i in range(L)], k)) == L - k + 1


def test_kgramas_secuencia_corta_y_vacia():
    assert kgramas(["a", "b"], 5) == ["a b"]
    assert kgramas([], 3) == []
    with pytest.raises(ValueError):
        kgramas(["a"], 0)


def test_procesar_registra_posiciones():
    d = procesar("a.py", "x = 1\ny = 2\n", k=3)
    assert d.secuencia[0] == "ID = NUM"
    assert d.posiciones["ID = NUM"] == [(1, 1), (2, 2)]
    assert len(d.conjunto) == 3  # «ID = NUM», «= NUM ID», «NUM ID =»


# ---------------------------------------------------------------- conjuntos
def test_jaccard_casos_a_mano():
    assert jaccard({1, 2, 3, 4}, {3, 4, 5, 6}) == pytest.approx(1 / 3)
    assert jaccard({1}, {1}) == 1.0
    assert jaccard({1}, {2}) == 0.0
    assert jaccard(set(), set()) == 0.0


def test_inclusion_exclusion():
    r = resumen_inclusion_exclusion({1, 2, 3}, {2, 3, 4, 5})
    assert r["|A∪B|"] == len({1, 2, 3, 4, 5}) == 5
    assert r["|A−B|"] + r["|A∩B|"] + r["|B−A|"] == r["|A∪B|"]


def test_contador_de_operaciones():
    ops = ContadorOps()
    jaccard({1, 2}, {1, 2, 3, 4, 5}, ops)
    assert ops["busquedas"] == 2  # se recorre el conjunto menor


def test_todos_los_pares_es_combinacion():
    assert len(todos_los_pares("abcde")) == 10  # C(5, 2)


# ---------------------------------------------------------------- MinHash
def test_minhash_reproducible_con_semilla():
    s = [11, 22, 33, 44]
    assert GeneradorMinHash(32, 5).firma(s) == GeneradorMinHash(32, 5).firma(s)
    assert GeneradorMinHash(32, 5).firma(s) != GeneradorMinHash(32, 6).firma(s)


def test_minhash_conjuntos_iguales_y_vacios():
    g = GeneradorMinHash(64, 1)
    assert estimar_jaccard(g.firma([1, 2, 3]), g.firma([3, 2, 1])) == 1.0
    assert g.firma([]) == [VACIO] * 64
    assert estimar_jaccard(g.firma([]), g.firma([])) == 0.0


def test_minhash_estimacion_dentro_de_la_banda():
    A = list(range(0, 300))
    B = list(range(100, 400))  # J = 200/400 = 0,5
    g = GeneradorMinHash(256, 3)
    lo, hi = banda_error(0.5, 256, z=3.5)
    assert lo <= estimar_jaccard(g.firma(A), g.firma(B)) <= hi


def test_firmas_de_distinta_longitud():
    with pytest.raises(ValueError):
        estimar_jaccard([1, 2], [1])


def test_k_para_error():
    assert k_para_error(0.1) == 97  # (1,96 / 0,2)² = 96,04 → 97


# ---------------------------------------------------------------- LSH
def test_curva_s():
    assert prob_candidato(0.8, 20, 5) == pytest.approx(1 - (1 - 0.8**5) ** 20)
    assert prob_candidato(0.0, 9, 13) == 0.0
    assert prob_candidato(1.0, 9, 13) == 1.0
    assert umbral_aproximado(20, 5) == pytest.approx(0.0500 ** 0.2)


def test_parametros_respetan_presupuesto():
    b, r = parametros_optimos(0.8, 128)
    assert b * r <= 128


def test_indice_lsh_firmas_iguales_son_candidatas():
    idx = IndiceLSH(4, 2)
    idx.insertar("a", [1, 2, 3, 4, 5, 6, 7, 8])
    idx.insertar("b", [1, 2, 0, 0, 0, 0, 0, 0])  # comparte la banda 0
    idx.insertar("c", [9, 9, 9, 9, 9, 9, 9, 9])
    assert idx.pares_candidatos() == {("a", "b")}
    assert idx.consultar([9, 9, 1, 1, 1, 1, 1, 1]) == {"c"}


def test_indice_lsh_firma_corta():
    with pytest.raises(ValueError):
        IndiceLSH(4, 4).insertar("a", [1, 2, 3])


# ---------------------------------------------------------------- agrupamiento
def test_union_find_y_grupos():
    uf = UnionFind("abcd")
    uf.unir("a", "b")
    uf.unir("c", "d")
    assert uf.buscar("a") == uf.buscar("b") != uf.buscar("c")
    g = grupos("abcde", [("a", "b", 0.9), ("b", "c", 0.85), ("d", "e", 0.3)], 0.8)
    assert g == [["a", "b", "c"]]  # cierre transitivo: a ~ c


def test_orden_enlace_simple_es_permutacion():
    sim = [[1, .9, .1, .1], [.9, 1, .1, .1], [.1, .1, 1, .8], [.1, .1, .8, 1]]
    orden = orden_enlace_simple(4, sim)
    assert sorted(orden) == [0, 1, 2, 3]
    assert abs(orden.index(0) - orden.index(1)) == 1
    assert abs(orden.index(2) - orden.index(3)) == 1


# ---------------------------------------------------------------- detector
def _lote():
    return {"a.py": PROG, "b.py": PROG_RENOMBRADO,
            "c.py": "import math\nprint(math.sqrt(16))\nfor i in range(3):\n    print(i * i)\n"}


def test_detector_encuentra_la_copia():
    r = analizar(_lote(), Configuracion(k=4, num_perm=64, umbral=0.8))
    assert [(p.a, p.b) for p in r.sospechosos] == [("a.py", "b.py")]
    assert r.sospechosos[0].jaccard_exacto == 1.0
    assert r.grupos == [["a.py", "b.py"]]


def test_exportar_csv():
    r = analizar(_lote(), Configuracion(k=4, num_perm=64))
    texto = exportar_csv(r)
    assert texto.splitlines()[0].startswith("rango,archivo_a,archivo_b,jaccard_exacto")
    assert "a.py,b.py" in texto


def test_configuracion_manual_invalida():
    with pytest.raises(ValueError):
        Configuracion(num_perm=16, b=5, r=5).bandas()


def test_leer_zip():
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("grupo1/a.py", PROG)
        z.writestr("grupo1/notas.txt", "no es código")
        z.writestr("__MACOSX/._a.py", "basura")
    assert list(leer_zip(buf.getvalue())) == ["grupo1/a.py"]


def test_fragmentos_coincidentes():
    a = procesar("a.py", PROG, k=4)
    b = procesar("b.py", PROG_RENOMBRADO, k=4)
    bloques = bloques_coincidentes(a, b)
    assert bloques and cobertura(a, bloques, "a") == 1.0


# ---------------------------------------------------------------- validación
def test_casos_de_validacion_minima():
    casos = todos_los_casos()
    fallidos = [c for c in casos if c["coincide"] != "Sí"]
    assert not fallidos, fallidos


def test_modo_exhaustivo_verifica_todos_los_pares():
    r = analizar(_lote(), Configuracion(k=4, num_perm=64, exhaustivo=True))
    assert len(r.candidatos) == 3  # C(3, 2)
    assert [(p.a, p.b) for p in r.sospechosos] == [("a.py", "b.py")]
