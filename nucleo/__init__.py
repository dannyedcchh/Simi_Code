"""SimiCode: detección de reutilización de código con MinHash y LSH.

Núcleo matemático implementado con la biblioteca estándar de Python.
"""
from .conjuntos import ContadorOps, jaccard, resumen_inclusion_exclusion
from .detector import Configuracion, Resultado, analizar, exportar_csv, leer_carpeta, leer_zip
from .kgramas import Documento, procesar
from .lsh import IndiceLSH, parametros_optimos, prob_candidato, umbral_aproximado
from .minhash import GeneradorMinHash, estimar_jaccard

__version__ = "1.0.0"
