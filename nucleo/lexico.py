"""Análisis léxico y normalización de código fuente.

Cada archivo se transforma en una secuencia de elementos léxicos (tokens).
La normalización elimina lo que un copiador suele cambiar para ocultar la copia:

* comentarios y espacios en blanco (se descartan),
* nombres de identificadores (se reemplazan por ``ID``),
* literales numéricos y de texto (se reemplazan por ``NUM`` y ``STR``).

Las palabras reservadas, los operadores y las funciones predefinidas se
conservan, porque describen la estructura del programa.

Formalmente, la normalización es una función ``norm: Σ* → T*`` que asigna a
cada texto una palabra sobre el alfabeto finito de tipos de token ``T``.
Dos programas que solo difieren en nombres, literales, comentarios o
espacios tienen la misma imagen bajo ``norm``.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

# --------------------------------------------------------------------------
# Lenguajes soportados
# --------------------------------------------------------------------------
EXTENSIONES = {
    ".py": "python",
    ".java": "c",
    ".c": "c",
    ".h": "c",
    ".cpp": "c",
    ".cc": "c",
    ".hpp": "c",
    ".cs": "c",
    ".js": "c",
    ".ts": "c",
}

PALABRAS_RESERVADAS = {
    # Python
    "False", "None", "True", "and", "as", "assert", "async", "await", "break",
    "class", "continue", "def", "del", "elif", "else", "except", "finally",
    "for", "from", "global", "if", "import", "in", "is", "lambda", "nonlocal",
    "not", "or", "pass", "raise", "return", "try", "while", "with", "yield",
    "match", "case",
    # C, C++, Java, C#, JavaScript
    "abstract", "auto", "boolean", "byte", "char", "const", "default", "do",
    "double", "enum", "extends", "extern", "final", "float", "goto",
    "implements", "instanceof", "int", "interface", "long", "native", "new",
    "null", "package", "private", "protected", "public", "register", "short",
    "signed", "sizeof", "static", "struct", "super", "switch", "synchronized",
    "this", "throw", "throws", "transient", "typedef", "union", "unsigned",
    "void", "volatile", "true", "false", "catch", "function", "var", "let",
    "string", "bool", "using", "namespace", "template", "typename", "virtual",
    "delete", "operator", "friend", "inline",
}

# Funciones y nombres de biblioteca que se conservan: indican qué hace el código.
PREDEFINIDAS = {
    "print", "len", "range", "input", "int", "float", "str", "list", "dict",
    "set", "tuple", "abs", "max", "min", "sum", "sorted", "enumerate", "zip",
    "map", "filter", "open", "round", "append", "extend", "pop", "insert",
    "keys", "values", "items", "split", "join", "strip", "lower", "upper",
    "format", "isinstance", "reversed", "any", "all", "pow", "divmod",
    "printf", "scanf", "malloc", "free", "strlen", "strcpy", "main",
    "System", "out", "println", "Scanner", "String", "Math", "length",
    "size", "add", "get", "put", "cout", "cin", "endl", "std", "vector",
    "console", "log", "push",
}

OPERADORES = sorted(
    [
        "**=", "//=", ">>=", "<<=", "...", "->", "==", "!=", "<=", ">=", "&&",
        "||", "++", "--", "+=", "-=", "*=", "/=", "%=", "&=", "|=", "^=",
        "**", "//", "<<", ">>", "::", ":=",
    ],
    key=len,
    reverse=True,
)

_OPS = "|".join(re.escape(o) for o in OPERADORES)
_UNICOS = r"[+\-*/%=<>!&|^~?:;,.(){}\[\]@#]"

_CADENAS = (
    r'"""[\s\S]*?"""|' r"'''[\s\S]*?'''|"
    r'"(?:\\.|[^"\\\n])*"|' r"'(?:\\.|[^'\\\n])*'"
)
_NUMERO = r"0[xX][0-9a-fA-F]+|\d+\.\d*(?:[eE][+-]?\d+)?|\.\d+(?:[eE][+-]?\d+)?|\d+(?:[eE][+-]?\d+)?[lLfFdD]?"

_PATRONES = {
    "python": re.compile(
        rf"(?P<com>\#[^\n]*)|(?P<str>[rRbBfFuU]{{0,2}}(?:{_CADENAS}))|"
        rf"(?P<num>{_NUMERO})|(?P<id>[A-Za-z_]\w*)|(?P<op>{_OPS}|{_UNICOS})|"
        rf"(?P<nl>\n)|(?P<esp>[ \t\r\f\v\\]+)|(?P<otro>.)"
    ),
    "c": re.compile(
        rf"(?P<com>//[^\n]*|/\*[\s\S]*?\*/)|(?P<pre>\#[^\n]*)|(?P<str>{_CADENAS}|`[^`]*`)|"
        rf"(?P<num>{_NUMERO})|(?P<id>[A-Za-z_$][\w$]*)|(?P<op>{_OPS}|{_UNICOS})|"
        rf"(?P<nl>\n)|(?P<esp>[ \t\r\f\v\\]+)|(?P<otro>.)"
    ),
}


@dataclass(frozen=True)
class Token:
    """Elemento léxico: valor normalizado, texto original y línea (desde 1)."""

    valor: str
    original: str
    linea: int


def detectar_lenguaje(nombre: str) -> str:
    """Devuelve ``python`` o ``c`` (familia C/Java/JS) según la extensión."""
    nombre = nombre.lower()
    for ext, leng in EXTENSIONES.items():
        if nombre.endswith(ext):
            return leng
    return "python"


def tokenizar(
    codigo: str,
    lenguaje: str = "python",
    normalizar_identificadores: bool = True,
    normalizar_literales: bool = True,
) -> list[Token]:
    """Convierte el código en la lista de tokens normalizados.

    Recorre el texto una sola vez con una expresión regular: el costo es
    lineal en la longitud del archivo, O(|código|).
    """
    patron = _PATRONES.get(lenguaje, _PATRONES["python"])
    tokens: list[Token] = []
    linea = 1
    for m in patron.finditer(codigo):
        tipo = m.lastgroup
        texto = m.group()
        if tipo == "nl":
            linea += 1
            continue
        if tipo in ("com", "esp", "pre"):
            linea += texto.count("\n")
            continue
        if tipo == "str":
            valor = "STR" if normalizar_literales else texto
        elif tipo == "num":
            valor = "NUM" if normalizar_literales else texto
        elif tipo == "id":
            if texto in PALABRAS_RESERVADAS or texto in PREDEFINIDAS:
                valor = texto
            else:
                valor = "ID" if normalizar_identificadores else texto
        else:  # operador u otro símbolo
            valor = texto
        tokens.append(Token(valor, texto, linea))
        linea += texto.count("\n")
    if lenguaje == "python":
        tokens = _quitar_docstrings(tokens)
    return tokens


def _quitar_docstrings(tokens: list[Token]) -> list[Token]:
    """Elimina las cadenas de documentación (se tratan como comentarios).

    Una docstring es una cadena entre comillas triples que ocupa sola sus
    líneas: el token anterior termina en una línea previa y el siguiente
    empieza en una línea posterior.
    """
    res = []
    for i, t in enumerate(tokens):
        if t.original.lstrip("rRbBuUfF")[:3] in ('"""', "'''"):
            fin = t.linea + t.original.count("\n")
            antes = i == 0 or tokens[i - 1].linea < t.linea
            despues = i == len(tokens) - 1 or tokens[i + 1].linea > fin
            if antes and despues:
                continue
        res.append(t)
    return res


def texto_normalizado(tokens: list[Token]) -> str:
    """Representación legible de la secuencia normalizada."""
    return " ".join(t.valor for t in tokens)
