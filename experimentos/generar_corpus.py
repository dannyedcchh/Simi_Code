"""Generador del corpus ficticio de entregas con reutilización etiquetada.

Se generan programas Python originales al azar (semilla fija) y, para una
parte de ellos, copias «disfrazadas» con cinco niveles de modificación:

N1  copia con otros comentarios, espacios y líneas en blanco
N2  N1 + renombrado de todos los identificadores y cambio de literales
N3  N2 + reordenamiento de las funciones
N4  N3 + inserción de 1 a 3 sentencias y modificación de 1 a 2 operadores
N5  N3 + inserción de 4 a 8 sentencias y modificación de 3 a 5 operadores

Todos los pares de una misma familia (original y sus copias) se etiquetan
como reutilizados en ``datos/verdad.csv``. No se usan datos personales:
los nombres de archivo son códigos ficticios.

Uso:  python -m experimentos.generar_corpus
"""
from __future__ import annotations

import argparse
import ast
import builtins
import csv
import keyword
import random
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
DATOS = RAIZ / "datos"

VERBOS = ["calcular", "obtener", "buscar", "contar", "filtrar", "procesar", "validar",
          "ordenar", "sumar", "generar", "convertir", "analizar", "leer", "mostrar",
          "actualizar", "agrupar", "normalizar", "evaluar", "registrar", "estimar"]
SUSTANTIVOS = ["promedio", "notas", "precios", "datos", "lista", "matriz", "inventario",
               "ventas", "alumnos", "edades", "pares", "primos", "saldo", "puntajes",
               "temperaturas", "pedidos", "stock", "votos", "distancias", "tiempos"]
VARIABLES = ["total", "suma", "contador", "indice", "valor", "resultado", "acum", "maximo",
             "minimo", "actual", "previo", "temp", "aux", "nota", "precio", "cantidad",
             "limite", "paso", "base", "factor", "media", "conteo", "item", "elem",
             "fila", "col", "clave", "dato", "x", "y", "z", "n", "m", "k", "pos", "res"]
LISTAS = ["lista", "valores", "elementos", "datos", "numeros", "registros", "elems", "buffer"]
MENSAJES = ["Resultado:", "Total:", "Promedio:", "Valor final", "Procesando", "Error",
            "Maximo:", "Cantidad:", "Listo", "Datos leidos:"]
COMENTARIOS = ["recorremos la lista", "caso base", "acumulamos el valor", "verificar limites",
               "TODO revisar", "calculo principal", "inicializacion", "se actualiza el indice",
               "condicion de parada", "imprimir resultado", "funcion auxiliar", "ojo con el cero"]


class GeneradorProgramas:
    def __init__(self, rng: random.Random) -> None:
        self.rng = rng

    # ---------------- expresiones ----------------
    def atomo(self, vs: list[str], ls: list[str], fs: list[str]) -> str:
        r = self.rng.random()
        if r < 0.40 and vs:
            return self.rng.choice(vs)
        if r < 0.62:
            return str(self.rng.choice([0, 1, 2, 3, 5, 10, 100, self.rng.randint(2, 999)]))
        if r < 0.75 and ls:
            return f"len({self.rng.choice(ls)})"
        if r < 0.83 and ls:
            return f"{self.rng.choice(ls)}[{self.rng.choice(vs) if vs else 0}]"
        if r < 0.91 and fs:
            f = self.rng.choice(fs)
            return f"{f}({self.rng.choice(vs) if vs else 1})"
        fn = self.rng.choice(["abs", "max", "min", "round", "int"])
        if fn in ("max", "min") and len(vs) >= 2:
            a, b = self.rng.sample(vs, 2)
            return f"{fn}({a}, {b})"
        return f"{fn}({self.rng.choice(vs) if vs else 1})"

    def expr(self, vs, ls, fs, prof=0) -> str:
        if prof >= 2 or self.rng.random() < 0.45:
            return self.atomo(vs, ls, fs)
        op = self.rng.choice(["+", "-", "*", "//", "%", "+", "-", "*"])
        e = f"{self.expr(vs, ls, fs, prof + 1)} {op} {self.expr(vs, ls, fs, prof + 1)}"
        return f"({e})" if self.rng.random() < 0.3 else e

    def cond(self, vs, ls, fs) -> str:
        c = f"{self.expr(vs, ls, fs, 1)} {self.rng.choice(['<', '>', '<=', '>=', '==', '!='])} {self.expr(vs, ls, fs, 1)}"
        r = self.rng.random()
        if r < 0.2:
            c += f" and {self.atomo(vs, ls, fs)} {self.rng.choice(['>', '<', '!='])} {self.rng.randint(0, 50)}"
        elif r < 0.3:
            c = f"not ({c})"
        elif r < 0.4 and vs:
            c = f"{self.rng.choice(vs)} % 2 == 0"
        return c

    # ---------------- sentencias ----------------
    def bloque(self, nivel: int, vs: list[str], ls: list[str], fs: list[str], n: int) -> list[str]:
        lineas: list[str] = []
        ind = "    " * nivel
        for _ in range(n):
            r = self.rng.random()
            if self.rng.random() < 0.12:
                lineas.append(f"{ind}# {self.rng.choice(COMENTARIOS)}")
            if r < 0.30 or not vs:
                v = self.rng.choice(VARIABLES)
                lineas.append(f"{ind}{v} = {self.expr(vs, ls, fs)}")
                if v not in vs:
                    vs.append(v)
            elif r < 0.40:
                lineas.append(f"{ind}{self.rng.choice(vs)} {self.rng.choice(['+=', '-=', '*='])} {self.expr(vs, ls, fs, 1)}")
            elif r < 0.52 and nivel < 3:
                lineas.append(f"{ind}if {self.cond(vs, ls, fs)}:")
                lineas += self.bloque(nivel + 1, vs, ls, fs, self.rng.randint(1, 3))
                if self.rng.random() < 0.3:
                    lineas.append(f"{ind}elif {self.cond(vs, ls, fs)}:")
                    lineas += self.bloque(nivel + 1, vs, ls, fs, self.rng.randint(1, 2))
                if self.rng.random() < 0.5:
                    lineas.append(f"{ind}else:")
                    lineas += self.bloque(nivel + 1, vs, ls, fs, self.rng.randint(1, 2))
            elif r < 0.64 and nivel < 3:
                it = self.rng.choice(["i", "j", "k", "idx", "e", "elem"])
                if ls and self.rng.random() < 0.5:
                    lineas.append(f"{ind}for {it} in {self.rng.choice(ls)}:")
                else:
                    lineas.append(f"{ind}for {it} in range({self.atomo(vs, ls, fs)}):")
                vs2 = vs + [it]
                lineas += self.bloque(nivel + 1, vs2, ls, fs, self.rng.randint(1, 4))
            elif r < 0.70 and nivel < 3:
                v = self.rng.choice(vs)
                lineas.append(f"{ind}while {v} < {self.expr(vs, ls, fs, 1)}:")
                lineas += self.bloque(nivel + 1, vs, ls, fs, self.rng.randint(1, 3))
                lineas.append(f"{ind}    {v} += 1")
            elif r < 0.78:
                if not ls:
                    l = self.rng.choice(LISTAS)
                    ls.append(l)
                    lineas.append(f"{ind}{l} = []")
                lineas.append(f"{ind}{self.rng.choice(ls)}.append({self.expr(vs, ls, fs, 1)})")
            elif r < 0.84:
                l = self.rng.choice(LISTAS)
                v = self.rng.choice(["v", "t", "w"])
                lineas.append(f"{ind}{l} = [{self.expr(vs + [v], ls, fs, 1)} for {v} in range({self.atomo(vs, ls, fs)}) if {v} % {self.rng.randint(2, 5)} != 0]")
                if l not in ls:
                    ls.append(l)
            elif r < 0.92:
                lineas.append(f'{ind}print("{self.rng.choice(MENSAJES)}", {self.expr(vs, ls, fs, 1)})')
            else:
                lineas.append(f"{ind}{self.rng.choice(vs)} = sum({self.rng.choice(ls)}) if {self.rng.choice(ls) if ls else 'True'} else 0" if ls
                              else f"{ind}{self.rng.choice(vs)} = 0")
        return lineas

    def funcion(self, nombre: str, fs: list[str]) -> list[str]:
        nparams = self.rng.randint(1, 3)
        params = self.rng.sample(["n", "lista", "valor", "limite", "datos", "x", "y", "factor"], nparams)
        vs = [p for p in params if p not in LISTAS]
        ls = [p for p in params if p in LISTAS]
        lineas = [f"def {nombre}({', '.join(params)}):"]
        if self.rng.random() < 0.4:
            lineas.append(f'    """{self.rng.choice(COMENTARIOS).capitalize()}."""')
        lineas += self.bloque(1, vs, ls, fs, self.rng.randint(4, 9))
        lineas.append(f"    return {self.expr(vs, ls, fs)}")
        return lineas

    def programa(self) -> str:
        lineas: list[str] = []
        if self.rng.random() < 0.5:
            lineas.append(self.rng.choice(["import math", "import random", "from collections import Counter"]))
            lineas.append("")
        nombres: list[str] = []
        for _ in range(self.rng.randint(3, 6)):
            nom = f"{self.rng.choice(VERBOS)}_{self.rng.choice(SUSTANTIVOS)}"
            while nom in nombres:
                nom = f"{self.rng.choice(VERBOS)}_{self.rng.choice(SUSTANTIVOS)}"
            lineas += self.funcion(nom, list(nombres))
            lineas += ["", ""]
            nombres.append(nom)
        lineas.append('if __name__ == "__main__":')
        vs: list[str] = []
        ls: list[str] = []
        lineas += self.bloque(1, vs, ls, nombres, self.rng.randint(3, 6))
        lineas.append(f'    print("{self.rng.choice(MENSAJES)}", {self.rng.choice(nombres)}({self.rng.randint(1, 20)}))')
        return "\n".join(lineas) + "\n"


# --------------------------------------------------------------------------
# Transformaciones de «disfraz»
# --------------------------------------------------------------------------
PROTEGIDOS = set(dir(builtins)) | set(keyword.kwlist) | {"__name__", "math", "random", "Counter"}


class Renombrar(ast.NodeTransformer):
    def __init__(self, rng: random.Random) -> None:
        self.rng, self.mapa = rng, {}

    def nuevo(self, nombre: str) -> str:
        if nombre in PROTEGIDOS:
            return nombre
        if nombre not in self.mapa:
            base = self.rng.choice(["var", "tmp", "dato", "num", "val", "obj", "q", "p", "aux", "w"])
            cand = f"{base}{self.rng.randint(1, 99)}"
            while cand in self.mapa.values():
                cand = f"{base}{self.rng.randint(100, 999)}"
            self.mapa[nombre] = cand
        return self.mapa[nombre]

    def visit_Name(self, node):
        node.id = self.nuevo(node.id)
        return node

    def visit_arg(self, node):
        node.arg = self.nuevo(node.arg)
        return node

    def visit_FunctionDef(self, node):
        node.name = self.nuevo(node.name)
        self.generic_visit(node)
        return node


class CambiarLiterales(ast.NodeTransformer):
    def __init__(self, rng):
        self.rng = rng

    def visit_Constant(self, node):
        if isinstance(node.value, bool) or node.value is None:
            return node
        if isinstance(node.value, int):
            node.value = node.value + self.rng.choice([0, 1, 2, 3, 7])
        elif isinstance(node.value, str) and node.value != "__main__":
            node.value = self.rng.choice(MENSAJES) + "!"
        return node


OPS_BIN = [ast.Add, ast.Sub, ast.Mult, ast.FloorDiv, ast.Mod]
OPS_CMP = [ast.Lt, ast.Gt, ast.LtE, ast.GtE, ast.Eq, ast.NotEq]


def modificar_operadores(arbol: ast.Module, rng: random.Random, m: int) -> None:
    nodos = [n for n in ast.walk(arbol) if isinstance(n, (ast.BinOp, ast.Compare))]
    for n in rng.sample(nodos, min(m, len(nodos))):
        if isinstance(n, ast.BinOp):
            n.op = rng.choice(OPS_BIN)()
        else:
            n.ops = [rng.choice(OPS_CMP)()]


def insertar_sentencias(arbol: ast.Module, rng: random.Random, m: int) -> None:
    funciones = [n for n in arbol.body if isinstance(n, ast.FunctionDef)]
    gen = GeneradorProgramas(rng)
    for _ in range(m):
        f = rng.choice(funciones)
        vs = [a.arg for a in f.args.args]
        nuevas = gen.bloque(0, vs, [], [], 1)
        try:
            cuerpo = ast.parse("\n".join(nuevas)).body
        except SyntaxError:
            continue
        pos = rng.randint(0, max(0, len(f.body) - 1))
        f.body[pos:pos] = cuerpo


def formatear(codigo: str, rng: random.Random) -> str:
    """Cambia comentarios, espacios, sangría y líneas en blanco."""
    ind = rng.choice(["    ", "  ", "\t"])
    salida = []
    for linea in codigo.split("\n"):
        sin = linea.lstrip(" ")
        nivel = (len(linea) - len(sin)) // 4
        nueva = ind * nivel + sin
        if sin and rng.random() < 0.10:
            salida.append(ind * nivel + "# " + rng.choice(COMENTARIOS))
        if sin and rng.random() < 0.08:
            nueva += "  # " + rng.choice(COMENTARIOS)
        salida.append(nueva)
        if rng.random() < 0.06:
            salida.append("")
    return "\n".join(salida) + "\n"


def disfrazar(original: str, nivel: int, rng: random.Random) -> str:
    arbol = ast.parse(original)
    # quitar comentarios originales: ast.unparse ya los elimina
    if nivel >= 2:
        arbol = Renombrar(rng).visit(arbol)
        arbol = CambiarLiterales(rng).visit(arbol)
    if nivel >= 3:
        funcs = [n for n in arbol.body if isinstance(n, ast.FunctionDef)]
        otros_ini = [n for n in arbol.body if isinstance(n, (ast.Import, ast.ImportFrom))]
        resto = [n for n in arbol.body if n not in funcs and n not in otros_ini]
        rng.shuffle(funcs)
        arbol.body = otros_ini + funcs + resto
    if nivel == 4:
        insertar_sentencias(arbol, rng, rng.randint(1, 3))
        modificar_operadores(arbol, rng, rng.randint(1, 2))
    if nivel >= 5:
        insertar_sentencias(arbol, rng, rng.randint(4, 8))
        modificar_operadores(arbol, rng, rng.randint(3, 5))
    ast.fix_missing_locations(arbol)
    return formatear(ast.unparse(arbol), rng)


def generar(num_originales: int = 150, num_familias: int = 50, semilla: int = 2026,
            destino: Path = DATOS) -> tuple[Path, Path]:
    rng = random.Random(semilla)
    gen = GeneradorProgramas(rng)
    carpeta = destino / "corpus"
    carpeta.mkdir(parents=True, exist_ok=True)
    for viejo in carpeta.glob("*.py"):
        viejo.unlink()

    originales = []
    for i in range(num_originales):
        # ast.parse garantiza que el programa es sintácticamente válido; el
        # original pasa por el mismo formateador que las copias, de modo que
        # las diferencias entre familias se deben solo al nivel de disfraz.
        codigo = formatear(ast.unparse(ast.parse(gen.programa())), rng)
        originales.append(codigo)

    archivos: list[tuple[str, int, int, str]] = []  # nombre, familia, nivel, código
    for i, cod in enumerate(originales):
        archivos.append((f"e{i:03d}_orig", i, 0, cod))
    familias = rng.sample(range(num_originales), num_familias)
    for fam in familias:
        for c in range(rng.randint(1, 3)):
            nivel = rng.choices([1, 2, 3, 4, 5], weights=[1, 2, 2, 3, 2])[0]
            archivos.append((f"e{fam:03d}_copia{c + 1}_n{nivel}", fam, nivel,
                             disfrazar(originales[fam], nivel, rng)))

    # Nombres opacos (ent_###) para que el nombre no revele la familia.
    rng.shuffle(archivos)
    meta = []
    for idx, (etq, fam, nivel, cod) in enumerate(archivos):
        nombre = f"ent_{idx:03d}.py"
        (carpeta / nombre).write_text(cod, encoding="utf-8")
        meta.append({"archivo": nombre, "familia": fam, "nivel": nivel, "etiqueta": etq})

    ruta_meta = destino / "metadatos_corpus.csv"
    with ruta_meta.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["archivo", "familia", "nivel", "etiqueta"])
        w.writeheader()
        w.writerows(sorted(meta, key=lambda d: d["archivo"]))

    por_familia: dict[int, list[dict]] = {}
    for d in meta:
        por_familia.setdefault(d["familia"], []).append(d)
    ruta_verdad = destino / "verdad.csv"
    with ruta_verdad.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["archivo_a", "archivo_b", "familia", "nivel_max"])
        for fam, miembros in sorted(por_familia.items()):
            miembros = sorted(miembros, key=lambda d: d["archivo"])
            for x in range(len(miembros)):
                for y in range(x + 1, len(miembros)):
                    a, b = miembros[x], miembros[y]
                    w.writerow([a["archivo"], b["archivo"], fam, max(a["nivel"], b["nivel"])])
    return carpeta, ruta_verdad


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--originales", type=int, default=150)
    p.add_argument("--familias", type=int, default=50)
    p.add_argument("--semilla", type=int, default=2026)
    a = p.parse_args()
    carpeta, verdad = generar(a.originales, a.familias, a.semilla)
    n = len(list(carpeta.glob("*.py")))
    print(f"Corpus: {n} archivos en {carpeta}\nVerdad de referencia: {verdad}")


if __name__ == "__main__":
    main()
