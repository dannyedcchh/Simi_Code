"""Pruebas de las opciones de depuración: código base, tamaño mínimo, exclusiones y JSON."""
import io
import json
import subprocess
import sys
import zipfile
from pathlib import Path

import pytest

from app import crear_app
from nucleo.detector import (Configuracion, analizar, aplicar_filtros, exportar_json, leer_carpeta,
                             leer_zip, procesar_lote)

RAIZ = Path(__file__).resolve().parents[1]

# Esqueleto que entrega el profesor: todos los alumnos lo copian tal cual.
ESQUELETO = '''def main():
    entrada = input("Dato: ")
    datos = []
    for linea in entrada.split(","):
        datos.append(linea.strip())
    print("Listo")
    return datos
'''

CUERPO_A = '''    total = 0
    for x in datos:
        total += x * 2
    return total
'''

CUERPO_B = '''    n = 10
    while n > 0:
        n -= 3
        print(n)
    return n
'''


def _entrega(cuerpo: str) -> str:
    """Esqueleto del profesor más el cuerpo propio del alumno."""
    return ESQUELETO.replace("    return datos\n", "") + cuerpo


def _cfg(**kw):
    base = dict(k=5, umbral=0.5, exhaustivo=True)
    base.update(kw)
    return Configuracion(**base)


# ------------------------------------------------------------------ valores por defecto
def test_valores_por_defecto_no_cambian_el_analisis():
    archivos = {"a.py": _entrega(CUERPO_A), "b.py": _entrega(CUERPO_B)}
    cfg = Configuracion()
    assert cfg.codigo_base == "" and cfg.min_tokens == 0
    docs = procesar_lote(archivos, cfg)
    filtrados = aplicar_filtros(docs, cfg)
    assert filtrados.keys() == docs.keys()
    for n in docs:
        assert filtrados[n].conjunto == docs[n].conjunto


# ------------------------------------------------------------------ código base
def test_codigo_base_elimina_la_similitud_que_solo_viene_de_la_plantilla():
    archivos = {"a.py": _entrega(CUERPO_A), "b.py": _entrega(CUERPO_B)}
    sin_base = analizar(archivos, _cfg())
    con_base = analizar(archivos, _cfg(codigo_base=ESQUELETO))
    j_sin = sin_base.candidatos[0].jaccard_exacto
    j_con = con_base.candidatos[0].jaccard_exacto if con_base.candidatos else 0.0
    assert j_sin > 0.4          # el esqueleto compartido parece copia
    assert j_con < 0.1          # sin el esqueleto, no hay nada en común
    assert con_base.sospechosos == []


def test_codigo_base_no_oculta_una_copia_real():
    copia = _entrega(CUERPO_A).replace("total", "suma").replace("x", "v")
    archivos = {"a.py": _entrega(CUERPO_A), "copia.py": copia, "otro.py": _entrega(CUERPO_B)}
    res = analizar(archivos, _cfg(codigo_base=ESQUELETO))
    pares = {(p.a, p.b) for p in res.sospechosos}
    assert ("a.py", "copia.py") in pares


def test_codigo_base_de_otro_lenguaje_se_interpreta_con_su_extension():
    java_base = "public class A { void f() { int x = 1; } }"
    archivo = {"a.java": java_base + "\nclass B { int y = 2; }"}
    cfg_sin = _cfg()
    cfg_con = _cfg(codigo_base=java_base, nombre_base="base.java")
    sin = procesar_lote(archivo, cfg_sin)["a.java"].conjunto
    con = aplicar_filtros(procesar_lote(archivo, cfg_con), cfg_con)["a.java"].conjunto
    # El k-grama del código base se descuenta, pero el resto del archivo se conserva.
    assert con < sin
    assert con


def test_bloques_coincidentes_ignoran_la_plantilla():
    from nucleo.fragmentos import bloques_coincidentes
    res = analizar({"a.py": _entrega(CUERPO_A), "b.py": _entrega(CUERPO_B)}, _cfg(codigo_base=ESQUELETO))
    bloques = bloques_coincidentes(res.documentos["a.py"], res.documentos["b.py"])
    assert bloques == []


# ------------------------------------------------------------------ tamaño mínimo
def test_tamano_minimo_descarta_entregas_cortas():
    archivos = {"a.py": _entrega(CUERPO_A), "b.py": _entrega(CUERPO_A), "corto.py": "x = 1\n"}
    res = analizar(archivos, _cfg(min_tokens=20))
    assert "corto.py" not in res.documentos
    assert res.n == 2
    assert res.sospechosos  # los dos largos siguen comparándose


def test_sin_tamano_minimo_se_conservan_todas():
    archivos = {"a.py": _entrega(CUERPO_A), "corto.py": "x = 1\n"}
    assert analizar(archivos, _cfg()).n == 2


# ------------------------------------------------------------------ exclusiones y lectura
def test_leer_carpeta_con_exclusiones(tmp_path):
    (tmp_path / "entrega.py").write_text("x = 1\n", encoding="utf-8")
    (tmp_path / "test_entrega.py").write_text("y = 2\n", encoding="utf-8")
    sub = tmp_path / "pruebas"
    sub.mkdir()
    (sub / "caso.py").write_text("z = 3\n", encoding="utf-8")
    todos = leer_carpeta(tmp_path)
    assert set(todos) == {"entrega.py", "test_entrega.py", "pruebas/caso.py"}
    filtrados = leer_carpeta(tmp_path, excluir=["test_*", "pruebas/*"])
    assert set(filtrados) == {"entrega.py"}


def test_leer_zip_con_exclusiones():
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("ana/tarea.py", "x = 1\n")
        z.writestr("ana/test_tarea.py", "y = 2\n")
    archivos = leer_zip(buf.getvalue(), excluir=["test_*"])
    assert set(archivos) == {"ana/tarea.py"}


# ------------------------------------------------------------------ exportación JSON
def test_exportar_json_es_valido_y_tiene_las_claves_esperadas():
    res = analizar({"a.py": _entrega(CUERPO_A), "b.py": _entrega(CUERPO_A)},
                   _cfg(min_tokens=5, codigo_base=ESQUELETO))
    datos = json.loads(exportar_json(res))
    assert set(datos) == {"resumen", "parametros", "pares_sospechosos", "grupos"}
    assert datos["parametros"]["codigo_base"] is True
    assert datos["parametros"]["min_tokens"] == 5
    assert datos["pares_sospechosos"][0]["rango"] == 1


# ------------------------------------------------------------------ CLI
def test_cli_acepta_las_nuevas_opciones(tmp_path):
    plantilla = tmp_path / "esqueleto.py"
    plantilla.write_text(ESQUELETO, encoding="utf-8")
    salida = tmp_path / "ranking.json"
    r = subprocess.run(
        [sys.executable, "cli.py", "datos/ejemplos", "--plantilla", str(plantilla),
         "--min-tokens", "10", "--excluir", "nada_*", "--json", str(salida),
         "--sin-normalizar-literales"],
        cwd=RAIZ, capture_output=True, text=True, timeout=120)
    assert r.returncode == 0, r.stderr
    assert "Código base" in r.stdout
    assert json.loads(salida.read_text(encoding="utf-8"))["parametros"]["codigo_base"] is True


# ------------------------------------------------------------------ API
@pytest.fixture()
def cliente():
    return crear_app().test_client()


def _lote(cliente):
    return cliente.post("/api/lotes", json={"fuente": "ejemplos"}).get_json()["lote"]


def test_api_acepta_codigo_base_y_tamano_minimo(cliente):
    lote = _lote(cliente)
    d = cliente.post(f"/api/lotes/{lote}/analisis",
                     json={"exhaustivo": True, "codigo_base": ESQUELETO, "min_tokens": 15,
                           "nombre_base": "base.py"}).get_json()
    assert d["config"]["tiene_codigo_base"] is True
    assert "codigo_base" not in d["config"]          # el texto no vuelve al cliente
    assert d["config"]["min_tokens"] == 15


def test_api_rechaza_tamano_minimo_fuera_de_rango(cliente):
    lote = _lote(cliente)
    r = cliente.post(f"/api/lotes/{lote}/analisis", json={"min_tokens": 99999})
    assert r.status_code == 400


def test_api_exporta_json(cliente):
    lote = _lote(cliente)
    cliente.post(f"/api/lotes/{lote}/analisis", json={"exhaustivo": True})
    r = cliente.get(f"/api/lotes/{lote}/exportar/json")
    assert r.status_code == 200
    assert r.mimetype == "application/json"
    assert "resumen" in json.loads(r.get_data(as_text=True))


def test_analisis_reporta_los_ajustes_aplicados():
    archivos = {"a.py": _entrega(CUERPO_A), "b.py": _entrega(CUERPO_B), "corto.py": "x = 1\n"}
    res = analizar(archivos, _cfg(codigo_base=ESQUELETO, min_tokens=20))
    assert res.ajustes["omitidos_tamano"] == 1
    assert res.ajustes["codigo_base"] is True
    assert res.ajustes["kgramas_descontados"] > 0
    assert res.ajustes["kgramas_base"] > 0


def test_sin_ajustes_el_reporte_queda_en_cero():
    res = analizar({"a.py": _entrega(CUERPO_A), "b.py": _entrega(CUERPO_B)}, _cfg())
    assert res.ajustes["omitidos_tamano"] == 0
    assert res.ajustes["codigo_base"] is False
    assert res.ajustes["kgramas_descontados"] == 0
