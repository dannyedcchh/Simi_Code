"""Localización de los fragmentos coincidentes entre dos archivos.

Un bloque es una racha maximal de posiciones consecutivas de A cuyos
k-gramas también están en B. Para cada bloque se marcan las líneas que
cubre en A y las líneas donde aparecen esos mismos k-gramas en B.
"""
from __future__ import annotations

import html
from dataclasses import dataclass

from .kgramas import Documento

# Tintes de la paleta «Altiplano» (quinua, ichu, lago, totora y mezclas suaves).
COLORES = [
    "#F6D7E4", "#F7E6C4", "#D5E6F3", "#E1EAD0", "#E8DDF0", "#F9E9DA",
    "#D3ECEA", "#EFD9D2", "#E4E9F2", "#EEF0D2",
]


@dataclass
class Bloque:
    id: int
    lineas_a: set[int]
    lineas_b: set[int]
    num_kgramas: int

    @property
    def rango_a(self) -> tuple[int, int]:
        return min(self.lineas_a), max(self.lineas_a)

    @property
    def rango_b(self) -> tuple[int, int]:
        return min(self.lineas_b), max(self.lineas_b)


def bloques_coincidentes(a: Documento, b: Documento, minimo: int = 2) -> list[Bloque]:
    """Bloques de al menos ``minimo`` k-gramas compartidos consecutivos."""
    comunes = a.conjunto & b.conjunto
    bloques: list[Bloque] = []
    i, n = 0, len(a.secuencia)
    while i < n:
        if a.secuencia[i] not in comunes:
            i += 1
            continue
        j = i
        while j < n and a.secuencia[j] in comunes:
            j += 1
        if j - i >= minimo:
            la: set[int] = set()
            lb: set[int] = set()
            # En A se marcan las líneas de esta racha concreta.
            for pos in range(i, j):
                la.update(range(*_rango_posicion(a, pos)))
            # En B, todas las apariciones de los k-gramas de la racha.
            for g in set(a.secuencia[i:j]):
                for ini, fin in b.posiciones[g]:
                    lb.update(range(ini, fin + 1))
            bloques.append(Bloque(len(bloques), la, lb, j - i))
        i = j
    bloques.sort(key=lambda bl: -bl.num_kgramas)
    for idx, bl in enumerate(bloques):
        bl.id = idx
    return bloques


def _rango_posicion(doc: Documento, pos: int) -> tuple[int, int]:
    """Líneas [inicio, fin + 1) del k-grama que empieza en el token ``pos``."""
    ini = doc.tokens[pos].linea
    fin = doc.tokens[min(pos + doc.k, len(doc.tokens)) - 1].linea
    return ini, fin + 1


def mapa_colores(bloques: list[Bloque], lado: str) -> dict[int, str]:
    """línea → color; los bloques más grandes se pintan al final (quedan encima)."""
    m: dict[int, str] = {}
    for bl in sorted(bloques, key=lambda x: x.num_kgramas):
        lineas = bl.lineas_a if lado == "a" else bl.lineas_b
        for ln in lineas:
            m[ln] = COLORES[bl.id % len(COLORES)]
    return m


def html_resaltado(codigo: str, colores: dict[int, str], titulo: str = "") -> str:
    """Código con números de línea y las líneas coincidentes resaltadas."""
    filas = []
    for i, linea in enumerate(codigo.split("\n"), start=1):
        fondo = colores.get(i, "transparent")
        filas.append(
            f'<div style="background:{fondo};white-space:pre;'
            f'font-family:JetBrains Mono,ui-monospace,Consolas,monospace;'
            f'font-size:12.5px;line-height:1.55;color:#1D2733">'
            f'<span style="color:#8FA0AF;display:inline-block;width:3.2em;text-align:right;'
            f'margin-right:.9em;padding-right:.6em;border-right:1px solid #E1E8ED;user-select:none">'
            f'{i}</span>{html.escape(linea) or " "}</div>'
        )
    cab = f'<div style="font-weight:600;margin-bottom:4px">{html.escape(titulo)}</div>' if titulo else ""
    return (f'{cab}<div style="border:1px solid #D3DCE2;border-radius:8px;padding:8px 6px;'
            f'max-height:560px;overflow:auto;background:#fff">{"".join(filas)}</div>')


def cobertura(doc: Documento, bloques: list[Bloque], lado: str) -> float:
    """Fracción de líneas con código del archivo que caen en algún bloque."""
    lineas_codigo = {t.linea for t in doc.tokens}
    if not lineas_codigo:
        return 0.0
    marcadas: set[int] = set()
    for bl in bloques:
        marcadas |= bl.lineas_a if lado == "a" else bl.lineas_b
    return len(marcadas & lineas_codigo) / len(lineas_codigo)
