"""Conjuntos de variables y pipeline comunes. Las transformaciones aprendidas se ajustan en cada fold."""
import numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, RobustScaler

NUMERICAS = ["mag", "depth", "latitude", "longitude", "nst", "gap", "dmin", "rms",
             "horizontalError", "depthError", "magError"]
ASIMETRICAS = ["dmin", "horizontalError", "depthError", "magError"]
SIMETRICAS = ["gap", "rms"]

# nombre -> (variables originales, derivadas, categóricas)
CONJUNTOS = {
    "una_derivada": ([], ["mag_x_superficial"], []),
    "reducido": (["mag"], ["depth_log", "mag_x_superficial"], []),
    "originales_12": (NUMERICAS, ["mag_x_superficial"], ["magType"]),
    "originales_13": (NUMERICAS, ["mag_x_superficial"], ["magType", "net"]),
}


def derivar(X):
    X = X.copy()
    X["depth_log"] = np.log1p(X["depth"])
    X["mag_x_superficial"] = X["mag"] * (X["depth"] < 70)
    X["nst"] = X["nst"].fillna((5 * X["magNst"] + 2) // 3)
    return X


class Winsorizador(FunctionTransformer):
    """Recorta la cola derecha en el percentil 99 aprendido en fit."""
    def __init__(self):
        super().__init__(feature_names_out="one-to-one")

    def fit(self, X, y=None):
        self.limite_ = np.nanpercentile(np.asarray(X, dtype=float), 99, axis=0)
        return super().fit(X, y)

    def transform(self, X):
        return np.minimum(np.asarray(X, dtype=float), self.limite_)


def preprocesador(conjunto):
    originales, derivadas, categoricas = CONJUNTOS[conjunto]
    # depth entra al modelo como depth_log
    numericas = ["depth_log" if c == "depth" else c for c in originales] + derivadas
    asimetricas = [c for c in numericas if c in ASIMETRICAS]
    simetricas = [c for c in numericas if c in SIMETRICAS]
    resto = [c for c in numericas if c not in ASIMETRICAS + SIMETRICAS]
    pasos = [("resto", Pipeline([("imputar", SimpleImputer(strategy="median")),
                                 ("escalar", RobustScaler())]), resto)]
    if simetricas:
        pasos.append(("simetricas", Pipeline([("imputar", SimpleImputer(strategy="mean")),
                                              ("escalar", RobustScaler())]), simetricas))
    if asimetricas:
        pasos.append(("asimetricas", Pipeline([("imputar", SimpleImputer(strategy="median")),
                                               ("recortar", Winsorizador()),
                                               ("escalar", RobustScaler())]), asimetricas))
    if categoricas:
        pasos.append(("categoricas", OneHotEncoder(handle_unknown="ignore"), categoricas))
    return ColumnTransformer(pasos)


def construir(conjunto, clasificador=None):
    if clasificador is None:
        clasificador = LogisticRegression(max_iter=5000, class_weight="balanced")
    return Pipeline([("derivar", FunctionTransformer(derivar)),
                     ("preprocesar", preprocesador(conjunto)),
                     ("clf", clasificador)])
