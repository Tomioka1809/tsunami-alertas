import json

from tsunami.modelo_final import RUTA_RESULTADO, cargar_modelo_final
from tsunami.datos import cargar_train


def test_modelo_congelado_se_reproduce_sin_la_prueba(monkeypatch):
    import tsunami.datos

    monkeypatch.setattr(tsunami.datos, "cargar_test",
                        lambda *a, **k: (_ for _ in ()).throw(AssertionError("se usó la prueba")))
    guardado = json.loads(RUTA_RESULTADO.read_text(encoding="utf-8"))
    modelo, umbral = cargar_modelo_final()
    assert modelo.best_params_ == {"clf__C": 1.0}
    assert umbral == guardado["umbral"]
    assert guardado["id"] == cargar_train()[0]["id"].tolist()


def test_umbral_cumple_el_recall_y_es_el_mayor():
    guardado = json.loads(RUTA_RESULTADO.read_text(encoding="utf-8"))
    y = cargar_train()[1].to_numpy()
    p, u = guardado["probabilidad_oof"], guardado["umbral"]
    recall = lambda corte: sum(pi >= corte for pi, yi in zip(p, y) if yi) / y.sum()
    assert recall(u) >= 0.90
    assert recall(min(pi for pi in p if pi > u)) < 0.90
