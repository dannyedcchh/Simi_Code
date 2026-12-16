# SimiCode · Detección de reutilización de código fuente con MinHash y LSH

Trabajo final de **Estructuras Discretas I (070234)**, Escuela Profesional de Ingeniería de Software y Sistemas, Universidad Nacional de Juliaca. Semestre 2026-2.
**Proyecto 3.** Detección de reutilización de código fuente con MinHash y LSH.

SimiCode compara las entregas de un curso y ordena los pares de archivos según cuánto código comparten. Detecta la copia **aunque se hayan cambiado los nombres de las variables, los literales, los comentarios, los espacios o el orden de las funciones**. Para no comparar todos los archivos contra todos, usa firmas MinHash y un índice LSH por bandas.

---

## Instalación

Se necesita Python 3.10 o superior.

```bash
git clone https://github.com/dannyedcchh/Simi_Code.git
cd Simi_Code
python -m venv .venv
# Windows: .venv\Scripts\activate    ·    Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
```

## Ejecución

| Qué | Comando |
|---|---|
| Aplicación web | `python app.py` (abre http://127.0.0.1:5000 en el navegador) |
| Línea de comandos | `python cli.py datos/ejemplos --exhaustivo --reporte reporte.html` |
| Con código base y tamaño mínimo | `python cli.py entregas/ --plantilla esqueleto.py --min-tokens 40 --json ranking.json` |
| Todas las pruebas | `pytest` |
| **Regenerar todas las tablas y figuras** | `python -m experimentos.ejecutar_todo` (≈ 5 min) |
| Solo el corpus de prueba | `python -m experimentos.generar_corpus` |

## Estructura

```
simicode/
├── app.py                     Servidor Flask: API REST + cliente web
├── cli.py                     Uso por línea de comandos
├── interfaz/
│   ├── servicio.py            Capa de servicio: casos de uso del núcleo → JSON
│   └── web/                   Cliente propio: index.html, estilos.css, js/ (D3), fuentes/, vendor/
├── nucleo/                    Modelo matemático y algoritmos (solo biblioteca estándar)
│   ├── lexico.py              Tokenización y normalización (Python y familia C/Java/JS)
│   ├── kgramas.py             Conjunto de k-gramas de tokens, hash base de 64 bits
│   ├── conjuntos.py           Jaccard exacto por inclusión-exclusión, contador de operaciones
│   ├── minhash.py             Familia universal (ax + b) mod (2^61 − 1), firmas, banda de error
│   ├── lsh.py                 Índice por bandas, curva S, (b, r) óptimos por integración
│   ├── detector.py            Flujo completo, carga de carpetas/ZIP, exportación CSV
│   ├── fragmentos.py          Bloques coincidentes y resaltado de código
│   ├── agrupamiento.py        Union-Find (clases de equivalencia) y orden por enlace simple
│   ├── reporte.py             Reporte HTML autónomo
│   └── validacion.py          Casos de validación calculados a mano
├── experimentos/              Scripts de medición; resultados/ (CSV, JSON) y figuras/ (PNG 300 dpi)
├── tests/                     pytest + hypothesis + contraste con datasketch
└── datos/
    ├── ejemplos/              6 entregas legibles para la demostración (Python y Java)
    ├── corpus/                244 entregas ficticias generadas con semilla fija
    ├── verdad.csv             151 pares reutilizados (verdad de referencia)
    └── metadatos_corpus.csv   familia y nivel de modificación de cada archivo
```

## Arquitectura

SimiCode sigue una arquitectura **cliente-servidor en capas**. Cada capa depende solo de la de abajo:

```
 Cliente web (navegador)            interfaz/web   HTML + CSS + JavaScript (módulos ES) + D3
        │  JSON sobre HTTP
 API REST                           app.py         Flask: rutas /api/lotes, /api/metodo, /api/evidencia
        │  llamadas a funciones
 Capa de servicio                   interfaz/servicio.py   casos de uso y conversión a JSON
        │
 Núcleo matemático                  nucleo/        biblioteca estándar; sin dependencia de la interfaz
        ▲
 Línea de comandos (cli.py) y experimentos (experimentos/) usan el mismo núcleo
```

El núcleo no sabe que existe una interfaz web: la misma lógica atiende a la API, a la línea de comandos y a los experimentos. Por eso las pruebas del núcleo, las de la API (`tests/test_api.py`) y los experimentos validan el mismo código.

La interfaz se organiza en tres modos en lugar de páginas sueltas:

- **Revisión:** una mesa de trabajo con el ranking de pares a la izquierda y, en el centro, la *constelación* del lote. Es un grafo de fuerzas donde cada punto es una entrega y cada línea un par revisado; las familias de copia se agrupan solas. También se puede ver la matriz de similitud. Al elegir un par, la comparación se abre en el mismo lugar: lectura de J, diagrama de Venn, bloques compartidos enlazados con el código y navegación con ↑ ↓ Esc.
- **Método:** una explicación interactiva en seis etapas que se recalcula con el núcleo mientras escribes dos fragmentos, y termina en un laboratorio de bandas LSH con las áreas de falsos positivos y negativos sombreadas.
- **Evidencia:** validación mínima ejecutada en vivo, error de MinHash frente a 1/√k, decisión sobre la hipótesis y las cinco figuras del experimento como gráficos interactivos con D3 (tooltips, zoom sincronizado en la matriz, umbral arrastrable en la curva S, ampliar y descargar CSV/SVG). El botón «Ejecutar experimentos» lanza `experimentos/ejecutar_todo.py` en segundo plano y recarga los gráficos al terminar.

## Fundamento matemático

| Concepto del curso | Uso en el software |
|---|---|
| Función de normalización `norm: Σ* → T*` | Dos programas que solo difieren en nombres, literales, comentarios o espacios tienen la misma imagen |
| Conjuntos y cardinalidad | Cada archivo es el conjunto S(d) de sus k-gramas; una secuencia de L tokens tiene L − k + 1 k-gramas |
| Inclusión-exclusión | \|A ∪ B\| = \|A\| + \|B\| − \|A ∩ B\| ⇒ J(A, B) = \|A ∩ B\| / (\|A\| + \|B\| − \|A ∩ B\|) |
| Funciones y permutaciones | h(x) = (ax + b) mod p simula una permutación aleatoria; P[min h(A) = min h(B)] = J(A, B) |
| Principio de multiplicación y complemento | Una banda de r filas coincide con prob. s^r; ninguna de b bandas con (1 − s^r)^b ⇒ P(candidato) = 1 − (1 − s^r)^b |
| Combinaciones | Comparar todos los pares cuesta C(n, 2) = n(n − 1)/2 cálculos de Jaccard |
| Relaciones de equivalencia | Los grupos de copia son las clases del cierre reflexivo-transitivo de «J ≥ umbral» |

**Complejidad (conteo de operaciones):** normalización O(|código|); firma MinHash k·|S| evaluaciones de hash; índice LSH n·b inserciones; verificación exacta min(|A|, |B|) búsquedas por par candidato; línea base C(n, 2) cálculos de Jaccard.

## Validación mínima (12 de 12 casos coinciden)

| Caso | Valor teórico | Software |
|---|---|---|
| J({1,2,3,4}, {3,4,5,6}) | 2/6 = 1/3 | 1/3 ✔ |
| \|A ∪ B\| por inclusión-exclusión | 4 + 4 − 2 = 6 | 6 ✔ |
| «total = precio * cantidad» vs «suma = costo * unidades» (k = 3) | 1 | 1 ✔ |
| «x = a + b» vs «x = a − b» (k = 2) | 2/6 = 1/3 | 0,3333 ✔ |
| 3-gramas de 10 tokens | 10 − 3 + 1 = 8 | 8 ✔ |
| P(candidato), s = 0,8, b = 20, r = 5 | 1 − (1 − 0,8⁵)²⁰ ≈ 0,99964 | 0,9996 ✔ |
| Error del estimado al crecer k (J = 1/3, 200 rep.) | decreciente | 0,091 > 0,048 > 0,023 ✔ |

La tabla completa está en `experimentos/resultados/validacion.csv`, y se ejecuta en vivo en el modo **Evidencia** de la app.

## Experimento principal

**H1:** con 128 funciones hash y umbral 0,8, LSH recupera al menos el 90 % de los pares reutilizados realizando menos del 5 % de las comparaciones.

Datos: 244 entregas ficticias en Python (150 originales y 94 copias disfrazadas en cinco niveles, N1 a N5) y 151 pares reutilizados etiquetados. Se hicieron 30 repeticiones con las semillas 1 a 30. Líneas base: Jaccard exacto sobre todos los pares y `datasketch.MinHashLSH`.

| Métrica (mediana de 30 semillas) | SimiCode | datasketch | Todos los pares |
|---|---|---|---|
| Comparaciones realizadas | **0,43 %** (128 de 29 646) | 0,43 % | 100 % |
| Recuperación de pares con J ≥ 0,8 | **92,5 %** | 92,5 % | 100 % |
| Recuperación de todos los pares etiquetados | 81,5 % | 81,5 % | 88,1 % |
| Precisión | 100 % | 100 % | 100 % |

- Comparaciones < 5 %: Wilcoxon de una cola, p = 8,2 × 10⁻⁷. **Se cumple.**
- Recuperación ≥ 90 % respecto de los pares con J ≥ 0,8: p = 1,8 × 10⁻⁶. **Se cumple.**
- Recuperación ≥ 90 % respecto de todos los pares etiquetados: **no se cumple**. Las copias N5 (con muchas sentencias insertadas) tienen una similitud mediana de 0,80 y la mitad queda bajo el umbral. Ni siquiera la comparación exhaustiva llega al 90 % (88,1 %). Por lo tanto, el límite está en el umbral y en la representación por k-gramas, no en LSH.
- SimiCode y datasketch no difieren (Wilcoxon pareada, p = 0,26).
- Con n = 244 la comparación exhaustiva tarda 0,78 s y SimiCode 2,8 s, de los cuales casi todo es el cálculo de las firmas. LSH reduce las comparaciones de forma cuadrática, pero solo compensa en tiempo con lotes grandes o cuando hay que consultar el índice muchas veces.

| Figura | Archivo |
|---|---|
| Fig. 1 · Jaccard exacto vs. estimado (k = 16, 64, 256) con banda teórica | `experimentos/figuras/fig1_jaccard_exacto_vs_estimado.png` |
| Fig. 2 · Curva S teórica, simulada y del corpus | `experimentos/figuras/fig2_curva_s.png` |
| Fig. 3 · Matriz de similitud reordenada por agrupamiento | `experimentos/figuras/fig3_matriz_similitud.png` |
| Fig. 4 · Resultados de la hipótesis | `experimentos/figuras/fig4_resultados_hipotesis.png` |
| Fig. 5 · Complejidad: operaciones contadas vs. tiempo | `experimentos/figuras/fig5_complejidad.png` |

## Funciones adicionales (más allá del mínimo)

- **Arquitectura cliente-servidor** con API REST documentada en `app.py`. Otras herramientas pueden usarla.
- **Constelación del lote:** un grafo interactivo (zoom, arrastre, clic en un par) donde los grupos de copia se ven a simple vista.
- **Grupos de copia** como clases de equivalencia (Union-Find).
- **Mesa de revisión con teclado:** ↑ ↓ para recorrer los pares y Esc para volver.
- **Bloques compartidos enlazados:** al pasar el cursor por un bloque se aíslan sus líneas en ambos archivos.
- **Multilenguaje:** Python, Java, C, C++, C# y JavaScript. Las entregas se pueden arrastrar y soltar, o subir en un ZIP.
- **Buscar un fragmento** contra el índice LSH, como un motor de búsqueda.
- **Explicación interactiva del método** y **laboratorio de bandas LSH**.
- **Lotes pequeños (≤ 30 archivos):** se verifican todos los pares automáticamente. También hay un modo exhaustivo para auditar a LSH.
- **Código base del profesor:** el esqueleto que entregó el curso se descuenta de todas las entregas antes de comparar, para que no genere falsos positivos. En la app se pega en *Parámetros*; en la CLI, con `--plantilla`.
- **Tamaño mínimo de entrega** (`--min-tokens` o en *Parámetros*): descarta archivos casi vacíos que coinciden por casualidad.
- **Exclusión de archivos** con patrones glob (`--excluir "test_*"`), para ignorar pruebas, carpetas auxiliares o `__pycache__`.
- **Normalización configurable** también en la línea de comandos (`--sin-normalizar-ids`, `--sin-normalizar-literales`), para detectar solo copias literales.
- **Exportación** a CSV, JSON y a un reporte HTML; **interfaz de línea de comandos** (`cli.py`).
- **Funciona sin internet:** las tipografías y D3 vienen incluidas en el proyecto.

## Identidad visual «Altiplano»

La interfaz, las figuras y el reporte usan una paleta propia inspirada en el entorno de la UNAJ. Está validada para que sea legible con daltonismo:

| Nombre | Color | Uso |
|---|---|---|
| Titicaca | `#17324F` | tinta, títulos y barra lateral |
| Lago | `#2E7FB8` | archivo A, acciones y serie principal |
| Quinua | `#C2407A` | archivo B, código compartido y pares sospechosos |
| Ichu | `#D9A441` | umbrales e intersección A ∩ B |
| Totora | `#5E7F2A` | tercera serie |
| Sal | `#F3F5F6` | fondo |

Tipografías: Bricolage Grotesque (títulos), IBM Plex Sans (texto) y JetBrains Mono (código). Las tres tienen licencia SIL OFL y están incluidas en `interfaz/web/fuentes/`. Los estilos están en `interfaz/web/estilos.css`.

## Datos

No se usan datos personales. `datos/corpus/` se genera con `experimentos/generar_corpus.py` (semilla 2026). Los programas son aleatorios, y las copias se producen con transformaciones sobre el árbol sintáctico: renombrado, cambio de literales, reordenamiento, inserción de sentencias y cambio de operadores. Para usar el corpus público SOCO (FIRE 2014), descárgalo y analízalo con `python cli.py <carpeta_soco>` o desde la app (arrastrando el ZIP a la pantalla de inicio).

## Librerías de terceros

El núcleo solo usa la biblioteca estándar (`re`, `hashlib`, `random`, `csv`, `zipfile`, `fractions`). Las demás librerías se usan para la interfaz, las figuras, las pruebas y el contraste:
Flask (servidor web), D3.js 7 (gráficos interactivos del cliente; licencia ISC, incluido en `interfaz/web/vendor/`), Matplotlib y NumPy (figuras de los experimentos), SciPy (pruebas de Wilcoxon), **datasketch** (solo como línea base en `tests/test_contraste.py` y `experimentos/exp4_hipotesis_lsh.py`), pytest e hypothesis.

## Referencias clave

- A. Z. Broder, “On the resemblance and containment of documents,” *Proc. Compression and Complexity of SEQUENCES*, 1997.
- P. Indyk y R. Motwani, “Approximate nearest neighbors: towards removing the curse of dimensionality,” *Proc. STOC*, 1998.
- J. Leskovec, A. Rajaraman y J. D. Ullman, *Mining of Massive Datasets*, 3.ª ed., cap. 3, 2020.
- S. Schleimer, D. S. Wilkerson y A. Aiken, “Winnowing: local algorithms for document fingerprinting,” *Proc. ACM SIGMOD*, 2003.
- K. H. Rosen, *Discrete Mathematics and Its Applications*, 8.ª ed., McGraw-Hill, 2019.

## Uso de inteligencia artificial

[Declarar aquí qué herramientas de IA generativa se usaron y para qué, como exige el enunciado.]
