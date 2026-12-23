"""Carga del dataset y de las particiones fijas del equipo."""
from pathlib import Path

import pandas as pd
from sklearn.model_selection import PredefinedSplit

RAIZ = Path(__file__).resolve().parents[2]
RUTA_DATOS = RAIZ / "data" / "dataset_tsunami.csv"
RUTA_PARTICIONES = RAIZ / "data" / "particiones.csv"
OBJETIVO = "tsunami"


def _unir():
    datos = pd.read_csv(RUTA_DATOS)
    particiones = pd.read_csv(RUTA_PARTICIONES)
    return datos.merge(particiones, on="id", how="left", validate="one_to_one")


def cargar_train():
    """Devuelve X, y, cv. El orden de filas y los folds son iguales para todos."""
    datos = _unir()
    train = (datos[datos["particion"] == "train"]
             .sort_values("orden").reset_index(drop=True))
    X = train.drop(columns=[OBJETIVO, "particion", "fold", "orden"])
    y = train[OBJETIVO]
    cv = PredefinedSplit(train["fold"].astype(int))
    return X, y, cv


def cargar_test(evaluacion_final=False):
    """Conjunto de prueba. Solo para la evaluación final (regla 3 de AGENTS.md)."""
    if not evaluacion_final:
        raise RuntimeError(
            "El conjunto de prueba está congelado. Usa cargar_train() y validación "
            "cruzada; solo la evaluación final pasa evaluacion_final=True.")
    datos = _unir()
    test = datos[datos["particion"] == "test"].reset_index(drop=True)
    return test.drop(columns=[OBJETIVO, "particion", "fold", "orden"]), test[OBJETIVO]
