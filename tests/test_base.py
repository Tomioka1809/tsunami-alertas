import numpy as np
import pytest
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, RobustScaler

from tsunami.datos import cargar_test, cargar_train
from tsunami.evaluacion import evaluar_cv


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
