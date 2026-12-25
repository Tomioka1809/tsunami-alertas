"""Ninguna de estas pruebas toca el conjunto de prueba: train hace de sustituto."""
import json

import numpy as np
import pytest

from tsunami import datos
from tsunami import evaluacion_prueba as ev

SHA = "a" * 40
FIRMAS = {"Eduardo": "ref-1", "Jhon": "ref-2", "Luis": "ref-3"}


@pytest.fixture(autouse=True)
def prueba_bloqueada(monkeypatch):
    def prohibido(*a, **k):
        raise AssertionError("se intentó cargar la prueba")
    monkeypatch.setattr(datos, "cargar_test", prohibido)


def git_limpio(*args):
    return SHA if args[0] == "rev-parse" else ""


def sustituto():
    X, y, _ = datos.cargar_train()
    return X.iloc[:800].copy(), y.iloc[:800]


def correr(tmp_path, cargar=sustituto, **kw):
    kw = {"commit": SHA, "autorizaciones": FIRMAS, "git_": git_limpio} | kw
    return ev.ejecutar(dir_resultados=tmp_path, dir_figuras=tmp_path / "fig", cargar=cargar, **kw)


def test_ensayo_reproduce_los_conteos_conocidos(tmp_path):
    r = ev.ensayo(tmp_path)
    assert (r["metricas"]["fn"], r["metricas"]["fp"]) == (16, 233)
    assert sum(g["FN"] for g in r["grupos"]["magnitud"].values()) == 16
    assert len(list(tmp_path.glob("ensayo_train_*.png"))) == 3


def test_wilson_y_casos_no_definidos():
    assert ev.wilson(38, 42) == pytest.approx([0.779, 0.962], abs=0.001)
    assert ev.wilson(0, 0) is None
    m = ev.calcular([0, 0], [0.1, 0.2], [0, 0])
    assert (m["precision"], m["recall"], m["roc_auc"], m["pr_auc"]) == (None, None, None, None)


def test_recorrido_completo_y_una_sola_vez(tmp_path):
    r = correr(tmp_path)
    assert r["metricas"]["eventos"] == 800
    pred = json.loads((tmp_path / ev.PREDICCIONES).read_text(encoding="utf-8"))
    assert "tsunami" not in pred and len(pred["id"]) == 800
    assert not (tmp_path / ev.MARCADOR).exists() and not (tmp_path / ev.CANDADO).exists()
    assert len(list((tmp_path / "fig").glob("prueba_*.png"))) == 3
    with pytest.raises(ev.Detenida, match="una sola vez"):
        correr(tmp_path, cargar=datos.cargar_test)


@pytest.mark.parametrize("cambio, mensaje", [
    ({"commit": "b" * 40}, "no es el actual"),
    ({"autorizaciones": {"Jhon": "x"}}, "Faltan autorizaciones"),
    ({"git_": lambda *a: SHA if a[0] == "rev-parse" else " M src/tsunami/datos.py"}, "sin confirmar"),
])
def test_se_detiene_antes_de_cargar(tmp_path, cambio, mensaje):
    with pytest.raises(ev.Detenida, match=mensaje):
        correr(tmp_path, cargar=datos.cargar_test, **cambio)
    assert not list(tmp_path.iterdir())


def test_interrupcion_sin_predicciones_no_se_repite(tmp_path):
    def con_nulos():
        X, y = sustituto()
        X.loc[0, "magType"] = None
        return X, y
    with pytest.raises(ValueError, match="magType"):
        correr(tmp_path, cargar=con_nulos)
    assert (tmp_path / ev.MARCADOR).exists()
    with pytest.raises(ev.Detenida, match="una sola vez"):
        correr(tmp_path, cargar=datos.cargar_test)
    with pytest.raises(ev.Detenida, match="decide el equipo"):
        correr(tmp_path, cargar=datos.cargar_test, recuperar=True)


def test_recuperacion_no_vuelve_a_predecir(tmp_path, monkeypatch):
    def falla(*a, **k):
        raise OSError("disco lleno")
    with monkeypatch.context() as m:
        m.setattr(ev, "graficar", falla)
        with pytest.raises(OSError):
            correr(tmp_path)
    antes = (tmp_path / ev.PREDICCIONES).read_bytes()

    modelo, umbral = ev.cargar_modelo_final()
    monkeypatch.setattr(modelo, "predict_proba", falla, raising=False)
    monkeypatch.setattr(ev, "cargar_modelo_final", lambda: (modelo, umbral))
    r = correr(tmp_path, recuperar=True)
    assert r["recuperada"] and (tmp_path / ev.PREDICCIONES).read_bytes() == antes
    assert np.isfinite(r["metricas"]["pr_auc"])


def test_referencias_solo_si_el_equipo_las_aprueba(tmp_path, monkeypatch):
    assert ev.INCLUIR_REFERENCIAS is False
    monkeypatch.setattr(ev, "INCLUIR_REFERENCIAS", True)
    assert set(correr(tmp_path)["referencias"]) == {"prevalencia_de_train", "regla_exploratoria"}
