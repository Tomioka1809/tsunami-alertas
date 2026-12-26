"""El Colab solo lee resultados guardados. Los de esta prueba son simulados con filas de train."""
import base64
import gzip
import json
import re
import shutil

import pytest

from tsunami import colab, datos, modelo_final
from tsunami import evaluacion_prueba as ep


def fuentes(cuaderno):
    nb = json.loads(cuaderno.read_text(encoding="utf-8"))
    return ["".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code"]


@pytest.fixture
def simulada(tmp_path, monkeypatch):
    monkeypatch.setattr(datos, "cargar_test", lambda *a, **k: pytest.fail("se abrió la prueba"))
    X, y, _ = datos.cargar_train()
    X, y = X.iloc[:800], y.iloc[:800]
    (tmp_path / "resultados").mkdir()
    ep.evaluar(ep.Contexto("prueba", lambda: (X, y), X["id"].tolist(), tmp_path / "resultados",
                           tmp_path / "paper" / "figuras", "a" * 40, {}))
    return tmp_path


def test_el_cuaderno_no_puede_evaluar_la_prueba():
    for fuente in fuentes(colab.CUADERNO):
        codigo = "\n".join(l for l in fuente.splitlines() if not l.startswith("ARCHIVOS = "))
        assert "cargar_test" not in codigo and "evaluacion_final" not in codigo
        assert "evaluacion_prueba.py" not in fuente


def test_incorpora_y_muestra_resultados(simulada, capsys):
    cuaderno = simulada / "copia.ipynb"
    shutil.copy(colab.CUADERNO, cuaderno)
    colab.incorporar(cuaderno, simulada)
    una_vez = cuaderno.read_bytes()
    colab.incorporar(cuaderno, simulada)
    assert cuaderno.read_bytes() == una_vez
    celdas = fuentes(cuaderno)
    assert "resultados/evaluacion_prueba.json" in next(f for f in celdas if "ARCHIVOS = {" in f)
    import pandas as pd
    umbral = json.loads(modelo_final.RUTA_RESULTADO.read_text(encoding="utf-8"))["umbral"]
    celda = next(f for f in celdas if f.startswith("# Solo lectura"))
    exec(celda, {"RAIZ": simulada, "json": json, "pd": pd, "umbral_final": umbral})
    salida = capsys.readouterr().out
    assert "PRUEBA: 800 eventos" in salida and "Wilson" in salida and "Límites" in salida


def test_rechaza_una_evaluacion_incompleta(simulada):
    ruta = simulada / "resultados" / ep.MARCADOR
    estado = json.loads(ruta.read_text(encoding="utf-8"))
    estado["fases"].pop()
    ruta.write_text(json.dumps(estado), encoding="utf-8")
    with pytest.raises(SystemExit, match="completa"):
        colab.comprobar(simulada)


def test_los_archivos_incluidos_coinciden_con_el_repositorio():
    fuente = next(f for f in fuentes(colab.CUADERNO) if "ARCHIVOS = {" in f)
    archivos = json.loads(re.search(r"ARCHIVOS = (\{.*?\})\n", fuente)[1])
    for ruta, contenido in archivos.items():
        incluido = gzip.decompress(base64.b64decode(contenido)).replace(b"\r\n", b"\n")
        assert incluido == (datos.RAIZ / ruta).read_bytes().replace(b"\r\n", b"\n"), ruta
