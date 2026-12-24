import numpy as np
import pandas as pd
import pytest
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, RobustScaler

from tsunami.datos import RUTA_DATOS, RUTA_PARTICIONES, cargar_test, cargar_train
from tsunami.evaluacion import evaluar_cv
from tsunami.modelos import CONJUNTOS, construir


def reducidas(X):
    return np.column_stack([X["mag"], np.log1p(X["depth"]), X["mag"] * (X["depth"] < 70)])


def test_particiones():
    X, y, cv = cargar_train()
    assert (len(X), int(y.sum()), cv.get_n_splits()) == (6400, 167, 5)
    assert "tsunami" not in X


def test_prueba_congelada():
    with pytest.raises(RuntimeError):
        cargar_test()


def test_reproduce_notebook_01():
    modelo = Pipeline([
        ("variables", FunctionTransformer(reducidas)),
        ("escala", ColumnTransformer([("r", RobustScaler(), [0, 1, 2])])),
        ("clf", LogisticRegression(class_weight="balanced", max_iter=1000)),
    ])
    r = evaluar_cv(modelo)
    assert r["roc_auc"] == pytest.approx(0.987, abs=0.001)
    assert r["pr_auc"] == pytest.approx(0.733, abs=0.002)
    assert (r["fn"], r["fp"]) == (10, 379)


def test_particiones_coinciden_con_el_notebook():
    datos = pd.read_csv(RUTA_DATOS)
    particiones = pd.read_csv(RUTA_PARTICIONES)
    train, test = train_test_split(datos, test_size=0.2, stratify=datos["tsunami"], random_state=42)
    guardado = particiones[particiones["particion"] == "train"].sort_values("orden")
    assert guardado["id"].tolist() == train["id"].tolist()
    assert not set(train["id"]) & set(test["id"])
    assert set(particiones["id"]) == set(datos["id"])


def test_modelo_usa_al_menos_8_variables_originales():
    originales, _, categoricas = CONJUNTOS["originales_12"]
    assert len(originales + categoricas) == 12
    X, y, _ = cargar_train()
    modelo = construir("originales_12").fit(X, y)
    assert modelo.predict_proba(X.head()).shape == (5, 2)


def test_calibracion_incluye_preprocesamiento_en_cada_fold():
    from sklearn.calibration import CalibratedClassifierCV
    from tsunami.auditoria import modelo_calibrado

    modelo = modelo_calibrado()
    assert isinstance(modelo, CalibratedClassifierCV)
    assert isinstance(modelo.estimator, Pipeline)
    assert list(modelo.estimator.named_steps) == ["derivar", "preprocesar", "clf"]
    X, y, _ = cargar_train()
    modelo.fit(X, y)
    assert np.isfinite(modelo.predict_proba(X.iloc[:5])).all()
    assert all(hasattr(c.estimator.named_steps["preprocesar"], "transformers_")
               for c in modelo.calibrated_classifiers_)
