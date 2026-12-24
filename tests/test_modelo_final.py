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


def test_hash_csv_no_depende_del_final_de_linea(tmp_path):
    from tsunami.modelo_final import _sha256
    a, b = tmp_path / "a.csv", tmp_path / "b.csv"
    a.write_bytes(b"a,b\n1,2\n")
    b.write_bytes(b"a,b\r\n1,2\r\n")
    assert _sha256(a) == _sha256(b)
    b.write_bytes(b"a,b\r\n1,3\r\n")
    assert _sha256(a) != _sha256(b)


def test_congelamiento_rechaza_version_alterada(tmp_path, monkeypatch):
    import pytest
    import tsunami.modelo_final as mf
    guardado = json.loads(mf.RUTA_RESULTADO.read_text(encoding="utf-8"))
    guardado["versiones"]["scikit-learn"] = "0.0.0"
    ruta = tmp_path / "modelo.json"
    ruta.write_text(json.dumps(guardado), encoding="utf-8")
    monkeypatch.setattr(mf, "RUTA_RESULTADO", ruta)
    with pytest.raises(RuntimeError, match="versiones"):
        mf.cargar_modelo_final()


def test_congelamiento_rechaza_intercepto_alterado(tmp_path, monkeypatch):
    import pytest
    import tsunami.modelo_final as mf
    guardado = json.loads(mf.RUTA_RESULTADO.read_text(encoding="utf-8"))
    guardado["intercepto"] += 10
    ruta = tmp_path / "modelo.json"
    ruta.write_text(json.dumps(guardado), encoding="utf-8")
    monkeypatch.setattr(mf, "RUTA_RESULTADO", ruta)
    with pytest.raises(RuntimeError, match="no coincide"):
        mf.cargar_modelo_final()
