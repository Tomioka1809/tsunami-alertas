"""Copia al Colab único los resultados de prueba ya guardados y revisados. No evalúa nada.

Uso, después de la evaluación: PYTHONPATH=src python -m tsunami.colab
Luego hay que ejecutar el cuaderno completo y guardarlo.
"""
import base64
import gzip
import json
import re

from tsunami.datos import RAIZ
from tsunami.evaluacion_prueba import FIGURAS, MARCADOR, PREDICCIONES, RESULTADO, _huella

CUADERNO = RAIZ / "notebooks" / "Proyecto_Tsunami_Colab.ipynb"


def comprobar(raiz):
    """La evaluación terminó y sus archivos son de la misma ejecución."""
    r, p, m = (json.loads((raiz / "resultados" / n).read_text(encoding="utf-8"))
               for n in (RESULTADO, PREDICCIONES, MARCADOR))
    if not (r["conjunto"] == p["conjunto"] == m["conjunto"] == "prueba"
            and r["commit"] == p["commit"] == m["commit"]
            and r["sha256"]["predicciones"] == p["sha256_contenido"] == _huella(p)
            and m["fases"][-1]["fase"] == "completado"):
        raise SystemExit("Los archivos no son de una misma evaluación de prueba completa.")
    return r


def incorporar(cuaderno=CUADERNO, raiz=RAIZ):
    resultado = comprobar(raiz)
    rutas = [f"resultados/{RESULTADO}"] + [f"paper/figuras/{f}" for f in FIGURAS
                                          if f not in resultado["graficos_no_generados"]]
    nb = json.loads(cuaderno.read_text(encoding="utf-8"))
    celdas = [c for c in nb["cells"] if "ARCHIVOS = {" in "".join(c["source"])]
    if len(celdas) != 1:
        raise SystemExit("No se encontró la celda de archivos incluidos.")
    fuente = "".join(celdas[0]["source"])
    actual = re.search(r"ARCHIVOS = (\{.*?\})\n", fuente)
    archivos = json.loads(actual[1])
    for ruta in rutas:
        contenido = (raiz / ruta).read_bytes()
        if ruta.endswith(".json"):
            contenido = contenido.replace(b"\r\n", b"\n")
        archivos[ruta] = base64.b64encode(gzip.compress(contenido, mtime=0)).decode()
    nuevo = json.dumps(archivos, separators=(",", ":"))
    celdas[0]["source"] = (fuente[:actual.start(1)] + nuevo + fuente[actual.end(1):]).splitlines(keepends=True)
    cuaderno.write_text(json.dumps(nb, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    return rutas


if __name__ == "__main__":
    print("Incorporados:", *incorporar(), "Ahora ejecuta el cuaderno completo y guárdalo.", sep="\n")
