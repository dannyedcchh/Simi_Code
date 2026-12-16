"""Reporte HTML autónomo del análisis de un lote (se abre en cualquier navegador)."""
from __future__ import annotations

import html
from datetime import datetime

from .detector import Resultado, resumen
from .fragmentos import bloques_coincidentes, html_resaltado, mapa_colores


def generar_html(res: Resultado, max_pares_detalle: int = 10, titulo: str = "Reporte de reutilización de código") -> str:
    r = resumen(res)
    filas = "".join(
        f"<tr><td>{i + 1}</td><td>{html.escape(p.a)}</td><td>{html.escape(p.b)}</td>"
        f"<td><b>{p.jaccard_exacto:.3f}</b></td><td>{p.jaccard_estimado:.3f}</td>"
        f"<td>{p.interseccion}/{p.union}</td></tr>"
        for i, p in enumerate(res.sospechosos)
    ) or '<tr><td colspan="6">No se encontraron pares sobre el umbral.</td></tr>'
    grupos = "".join(f"<li>Grupo {i + 1} ({len(g)} archivos): {html.escape(', '.join(g))}</li>"
                     for i, g in enumerate(res.grupos)) or "<li>Ninguno</li>"
    detalle = []
    for p in res.sospechosos[:max_pares_detalle]:
        da, db = res.documentos[p.a], res.documentos[p.b]
        bl = bloques_coincidentes(da, db)
        detalle.append(
            f"<h3>{html.escape(p.a)} ↔ {html.escape(p.b)} · J = {p.jaccard_exacto:.3f}</h3>"
            f'<div class="lado">{html_resaltado(da.codigo, mapa_colores(bl, "a"), p.a)}'
            f'{html_resaltado(db.codigo, mapa_colores(bl, "b"), p.b)}</div>'
        )
    c = res.config
    return f"""<!DOCTYPE html><html lang="es"><head><meta charset="utf-8">
<title>{html.escape(titulo)}</title>
<style>
body{{font-family:'IBM Plex Sans',system-ui,-apple-system,Segoe UI,Roboto,sans-serif;margin:32px auto;max-width:1200px;color:#1D2733;background:#F3F5F6;padding:0 16px}}
h1,h2,h3{{color:#17324F;letter-spacing:-.01em}} h1{{border-left:6px solid #D9A441;padding-left:12px}}
h1{{margin-bottom:4px}} .sub{{color:#666;margin-top:0}}
.tarjetas{{display:flex;gap:12px;flex-wrap:wrap;margin:18px 0}}
.t{{background:#fff;border:1px solid #D3DCE2;border-radius:10px;padding:10px 16px;min-width:140px}}
.t b{{display:block;font-size:24px;color:#17324F}} .t span{{color:#5A6B7B;font-size:13px}}
table{{border-collapse:collapse;width:100%;font-size:14px}}
table{{background:#fff}} th,td{{border-bottom:1px solid #E1E8ED;padding:6px 8px;text-align:left}} th{{background:#17324F;color:#fff;font-weight:600}}
.lado{{display:grid;grid-template-columns:1fr 1fr;gap:12px}}
.nota{{color:#5A6B7B;font-size:13px}}
</style></head><body>
<h1>{html.escape(titulo)}</h1>
<p class="sub">Generado por SimiCode el {datetime.now():%d/%m/%Y %H:%M} · k-gramas de {c.k} tokens ·
{c.num_perm} funciones hash · LSH con b = {res.b}, r = {res.r} · umbral J ≥ {c.umbral}</p>
<div class="tarjetas">
<div class="t"><b>{r['archivos']}</b><span>archivos</span></div>
<div class="t"><b>{r['pares_posibles']}</b><span>pares posibles C(n, 2)</span></div>
<div class="t"><b>{r['pares_candidatos']}</b><span>pares verificados ({r['porcentaje_comparaciones']} %)</span></div>
<div class="t"><b>{r['pares_sospechosos']}</b><span>pares sospechosos</span></div>
<div class="t"><b>{r['grupos']}</b><span>grupos de copia</span></div>
</div>
<h2>Ranking de pares sospechosos</h2>
<table><tr><th>#</th><th>Archivo A</th><th>Archivo B</th><th>Jaccard exacto</th><th>Jaccard estimado</th><th>k-gramas comunes / unión</th></tr>{filas}</table>
<h2>Grupos (clases de equivalencia del cierre transitivo)</h2><ul>{grupos}</ul>
<h2>Fragmentos coincidentes (primeros {min(max_pares_detalle, len(res.sospechosos))} pares)</h2>
{''.join(detalle)}
<p class="nota">La similitud alta indica que conviene revisar el par; no es por sí sola prueba de plagio.
Los nombres de variables, literales, comentarios y espacios se normalizan antes de comparar.</p>
</body></html>"""
