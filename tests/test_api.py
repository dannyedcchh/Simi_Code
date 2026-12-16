"""Pruebas de la API REST (capa web) con el cliente de pruebas de Flask."""
import io
import zipfile

import pytest

from app import crear_app


@pytest.fixture()
def cliente():
    return crear_app().test_client()


def _lote(cliente, fuente="ejemplos"):
    r = cliente.post("/api/lotes", json={"fuente": fuente})
    assert r.status_code == 201
    return r.get_json()["lote"]


def test_pagina_principal_y_recursos(cliente):
    assert cliente.get("/").status_code == 200
    assert cliente.get("/web/js/main.js").status_code == 200
    assert cliente.get("/web/vendor/d3.min.js").status_code == 200


def test_flujo_completo_con_ejemplos(cliente):
    lote = _lote(cliente)
    d = cliente.post(f"/api/lotes/{lote}/analisis", json={"exhaustivo": True}).get_json()
    assert d["resumen"]["archivos"] == 6
    assert d["resumen"]["pares_candidatos"] == 15  # C(6, 2)
    sospechosos = [(p["a"], p["b"]) for p in d["pares"] if p["sospechoso"]]
    assert ("Alumno05Fibonacci.java", "Alumno06Sucesion.java") in sospechosos
    assert ("alumno01_notas.py", "alumno02_notas.py") in sospechosos

    par = cliente.get(f"/api/lotes/{lote}/par",
                      query_string={"a": "alumno01_notas.py", "b": "alumno02_notas.py"}).get_json()
    c = par["conjuntos"]
    assert c["|A∪B|"] == c["|A|"] + c["|B|"] - c["|A∩B|"]  # inclusión-exclusión
    assert par["j"] == pytest.approx(c["|A∩B|"] / c["|A∪B|"])
    assert par["bloques"]

    m = cliente.get(f"/api/lotes/{lote}/matriz").get_json()
    assert len(m["nombres"]) == 6 and len(m["valores"]) == 15

    csv = cliente.get(f"/api/lotes/{lote}/exportar/csv")
    assert csv.status_code == 200 and b"archivo_a" in csv.data
    assert b"<!DOCTYPE html>" in cliente.get(f"/api/lotes/{lote}/exportar/html").data


def test_busqueda_encuentra_el_archivo(cliente):
    lote = _lote(cliente)
    cliente.post(f"/api/lotes/{lote}/analisis", json={})
    from pathlib import Path
    codigo = (Path(__file__).resolve().parents[1] / "datos" / "ejemplos" / "alumno04_primos.py").read_text()
    r = cliente.post(f"/api/lotes/{lote}/busqueda", json={"codigo": codigo}).get_json()
    assert r["candidatos"][0]["archivo"] == "alumno04_primos.py"
    assert r["candidatos"][0]["j"] == 1.0


def test_subida_de_zip(cliente):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("g1/a.py", "x = 1\nprint(x)\n")
        z.writestr("g2/b.py", "y = 2\nprint(y)\n")
        z.writestr("leeme.txt", "no es código")
    r = cliente.post("/api/lotes", data={"archivos": (io.BytesIO(buf.getvalue()), "entregas.zip")},
                     content_type="multipart/form-data")
    assert r.status_code == 201 and r.get_json()["archivos"] == 2


def test_errores_claros(cliente):
    assert cliente.post("/api/lotes", json={"fuente": "otra"}).status_code == 400
    assert cliente.post("/api/lotes/noexiste/analisis", json={}).status_code == 404
    lote = _lote(cliente)
    r = cliente.post(f"/api/lotes/{lote}/analisis", json={"umbral": 1.5})
    assert r.status_code == 400 and "fuera de rango" in r.get_json()["error"]


def test_metodo_y_evidencia(cliente):
    d = cliente.post("/api/metodo/paso-a-paso", json={"a": "x = a + b", "b": "x = a - b", "k": 2}).get_json()
    assert d["j"] == pytest.approx(1 / 3)  # caso V7 calculado a mano
    lab = cliente.get("/api/metodo/lsh", query_string={"num_perm": 128, "umbral": 0.8}).get_json()
    assert (lab["b"], lab["r"]) == (9, 13)
    casos = cliente.get("/api/evidencia/validacion").get_json()
    assert all(c["coincide"] == "Sí" for c in casos)


# ------------------------------------------------------------------ figuras interactivas del experimento
@pytest.mark.parametrize("ruta", ["resumen", "fig1", "fig2", "fig3", "fig4", "fig5", "estado"])
def test_endpoints_de_experimentos(cliente, ruta):
    r = cliente.get(f"/api/experimentos/{ruta}")
    assert r.status_code == 200, r.get_json()


def test_fig1_muestreo_estratificado(cliente):
    d = cliente.get("/api/experimentos/fig1?max=600").get_json()
    assert d["ks"] == [16, 64, 256]
    for k in d["ks"]:
        pts = d["puntos"][str(k)]
        assert len(pts) == 600 < d["total"][str(k)]
        # El muestreo conserva los pares con J alto aunque sean minoría.
        assert any(p[0] >= 0.9 for p in pts) and any(p[0] < 0.3 for p in pts)
        assert all(0 <= p[2] < len(d["archivos"]) for p in pts)


def test_fig3_matriz_compacta(cliente):
    d = cliente.get("/api/experimentos/fig3").get_json()
    n = d["n"]
    assert len(d["tri"]) == n * (n - 1) // 2
    assert sorted(d["orden"]) == list(range(n))


def test_descarga_de_resultados_solo_csv_json(cliente):
    assert cliente.get("/api/experimentos/archivo/curva_s.csv").status_code == 200
    assert cliente.get("/api/experimentos/archivo/..%2Fapp.py").status_code == 404
