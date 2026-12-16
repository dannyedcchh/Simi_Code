"""SimiCode: servidor web (Flask) con API REST y cliente propio.

Ejecutar:   python app.py          → abre http://127.0.0.1:5000
Opciones:   python app.py --puerto 8080 --sin-navegador

Rutas de la API (todas responden JSON):
    POST /api/lotes                   crea un lote (fuente=ejemplos|corpus o archivos subidos/ZIP)
    POST /api/lotes/<id>/analisis     analiza con los parámetros enviados
    GET  /api/lotes/<id>/par?a=&b=    comparación detallada de un par
    GET  /api/lotes/<id>/matriz       matriz de similitud reordenada
    POST /api/lotes/<id>/busqueda     busca un fragmento en el índice LSH
    GET  /api/lotes/<id>/exportar/<csv|candidatos|html|json>
    POST /api/metodo/paso-a-paso      cálculo didáctico sobre dos fragmentos
    GET  /api/metodo/lsh?num_perm=&umbral=
    GET  /api/evidencia/validacion    casos de validación mínima (en vivo)
    GET  /api/evidencia/error-k?repeticiones=
    GET  /api/evidencia/experimentos  resumen de la hipótesis y lista de figuras
    GET  /api/experimentos/resumen    KPIs: entorno, hipótesis, error por k y ajuste lineal
    GET  /api/experimentos/fig1..fig5 datos de cada figura interactiva (fig1 con muestreo estratificado)
    GET  /api/experimentos/archivo/<nombre>  descarga un CSV/JSON de experimentos/resultados
    POST /api/experimentos/ejecutar   lanza experimentos/ejecutar_todo.py en segundo plano
    GET  /api/experimentos/estado     progreso de esa ejecución
"""
from __future__ import annotations

import argparse
import threading
import webbrowser
from pathlib import Path

from flask import Flask, Response, jsonify, request, send_from_directory

from interfaz import servicio

RAIZ = Path(__file__).resolve().parent
WEB = RAIZ / "interfaz" / "web"
FIGURAS = RAIZ / "experimentos" / "figuras"


def crear_app() -> Flask:
    app = Flask(__name__, static_folder=None)
    app.config["MAX_CONTENT_LENGTH"] = 200 * 1024 * 1024
    app.json.ensure_ascii = False
    almacen = servicio.Almacen()

    # ---------------------------------------------------------- errores como JSON
    @app.errorhandler(ValueError)
    def _valor(e):
        return jsonify(error=str(e)), 400

    @app.errorhandler(LookupError)
    def _buscar(e):
        return jsonify(error=str(e)), 404

    @app.errorhandler(413)
    def _grande(_e):
        return jsonify(error="El archivo supera el límite de 200 MB."), 413

    # ---------------------------------------------------------- cliente web
    @app.get("/")
    def inicio():
        return send_from_directory(WEB, "index.html")

    @app.get("/web/<path:ruta>")
    def web(ruta):
        return send_from_directory(WEB, ruta)

    @app.get("/figuras/<path:nombre>")
    def figuras(nombre):
        return send_from_directory(FIGURAS, nombre)

    # ---------------------------------------------------------- lotes
    @app.post("/api/lotes")
    def crear_lote():
        if request.files:
            subidos = [(f.filename, f.read()) for f in request.files.getlist("archivos")]
            archivos, origen = servicio.cargar_subidos(subidos)
        else:
            datos = request.get_json(silent=True) or {}
            archivos, origen = servicio.cargar_fuente(datos.get("fuente", ""))
        if len(archivos) < 2:
            raise ValueError("No se encontraron al menos dos archivos de código "
                             "(.py, .java, .c, .cpp, .cs, .js) en lo que subiste.")
        lote = almacen.nuevo(archivos, origen)
        return jsonify(lote=lote.id, origen=origen, archivos=len(archivos)), 201

    @app.post("/api/lotes/<id_>/analisis")
    def analizar(id_):
        return jsonify(servicio.analizar_lote(almacen.obtener(id_), request.get_json(silent=True) or {}))

    @app.get("/api/lotes/<id_>/par")
    def par(id_):
        return jsonify(servicio.comparar(almacen.obtener(id_), request.args["a"], request.args["b"]))

    @app.get("/api/lotes/<id_>/matriz")
    def matriz(id_):
        return jsonify(servicio.matriz(almacen.obtener(id_)))

    @app.post("/api/lotes/<id_>/busqueda")
    def busqueda(id_):
        d = request.get_json(silent=True) or {}
        return jsonify(servicio.buscar(almacen.obtener(id_), d.get("codigo", ""), d.get("nombre") or "consulta.py"))

    @app.get("/api/lotes/<id_>/exportar/<formato>")
    def exportar(id_, formato):
        texto, tipo, nombre = servicio.exportar(almacen.obtener(id_), formato)
        return Response(texto, mimetype=tipo,
                        headers={"Content-Disposition": f'attachment; filename="{nombre}"'})

    # ---------------------------------------------------------- método
    @app.post("/api/metodo/paso-a-paso")
    def paso_a_paso():
        d = request.get_json(silent=True) or {}
        k = max(1, min(int(d.get("k", 3)), 10))
        nf = max(1, min(int(d.get("funciones", 8)), 64))
        return jsonify(servicio.paso_a_paso(d.get("a", ""), d.get("b", ""), k, nf))

    @app.get("/api/metodo/lsh")
    def lsh():
        return jsonify(servicio.laboratorio(int(request.args.get("num_perm", 128)),
                                            float(request.args.get("umbral", 0.8))))

    # ---------------------------------------------------------- evidencia
    @app.get("/api/evidencia/validacion")
    def validacion():
        return jsonify(servicio.validacion())

    @app.get("/api/evidencia/error-k")
    def error_k():
        return jsonify(servicio.error_k(int(request.args.get("repeticiones", 100))))

    @app.get("/api/evidencia/experimentos")
    def experimentos():
        return jsonify(servicio.experimentos())

    # ---------------------------------------------------------- experimentos interactivos
    @app.get("/api/experimentos/resumen")
    def exp_resumen():
        return jsonify(servicio.exp_resumen())

    @app.get("/api/experimentos/fig1")
    def exp_fig1():
        return jsonify(servicio.exp_fig1(int(request.args.get("max", 1500))))

    @app.get("/api/experimentos/fig2")
    def exp_fig2():
        return jsonify(servicio.exp_fig2())

    @app.get("/api/experimentos/fig3")
    def exp_fig3():
        return jsonify(servicio.exp_fig3())

    @app.get("/api/experimentos/fig4")
    def exp_fig4():
        return jsonify(servicio.exp_fig4())

    @app.get("/api/experimentos/fig5")
    def exp_fig5():
        return jsonify(servicio.exp_fig5())

    @app.get("/api/experimentos/archivo/<nombre>")
    def exp_archivo(nombre):
        ruta = servicio.exp_archivo(nombre)
        return send_from_directory(ruta.parent, ruta.name, as_attachment=True)

    @app.post("/api/experimentos/ejecutar")
    def exp_ejecutar():
        d = request.get_json(silent=True) or {}
        return jsonify(servicio.EJECUTOR.iniciar(bool(d.get("rapido", False)))), 202

    @app.get("/api/experimentos/estado")
    def exp_estado():
        return jsonify(servicio.EJECUTOR.estado())

    return app


app = crear_app()

if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Servidor web de SimiCode")
    p.add_argument("--puerto", type=int, default=5000)
    p.add_argument("--sin-navegador", action="store_true")
    a = p.parse_args()
    url = f"http://127.0.0.1:{a.puerto}"
    if not a.sin_navegador:
        threading.Timer(1.0, lambda: webbrowser.open(url)).start()
    print(f"SimiCode en {url}  (Ctrl+C para detener)")
    app.run(host="127.0.0.1", port=a.puerto, debug=False, threaded=True)
