"""Comprobaciones de la comparación de propuestas. Solo train.
Uso: PYTHONPATH=src python docs/propuestas/entrega2/verificar_final.py"""
import json
import time

import numpy as np
from imblearn.over_sampling import SMOTENC
from sklearn.calibration import CalibratedClassifierCV
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV, StratifiedKFold
from sklearn.svm import SVC

from tsunami.datos import cargar_train
from tsunami.evaluacion import DIR_RESULTADOS, evaluar_cv
from tsunami.modelos import CONJUNTOS, construir, derivar

# 1. Cifras citadas en las propuestas frente a resultados/
for n in ("linea_base", "regla_simple", "logistica_originales_12", "logistica_originales_12_sin_pesos"):
    print(n, round(json.loads((DIR_RESULTADOS / f"auditoria_{n}.json").read_text())["pr_auc"], 3))

# 2. ¿GridSearchCV anidado funciona con evaluar_cv?
interno = StratifiedKFold(3, shuffle=True, random_state=42)
t = time.time()
r = evaluar_cv(GridSearchCV(construir("originales_12", LogisticRegression(max_iter=5000)),
                            {"clf__C": [0.1, 1.0]}, scoring="average_precision", cv=interno))
print(f"logistica anidada PR {r['pr_auc']:.3f} ({time.time()-t:.0f}s)")

# 3. SVM con predict_proba sin el parametro obsoleto probability=True
t = time.time()
r = evaluar_cv(construir("originales_12", CalibratedClassifierCV(SVC(), ensemble=False)))
print(f"svm calibrada PR {r['pr_auc']:.3f} ({time.time()-t:.0f}s)")

# 4. ¿SMOTENC sobre columnas derivadas produce filas incoherentes?
X, y, _ = cargar_train()
originales, derivadas, categoricas = CONJUNTOS["originales_12"]
num = ["depth_log" if c == "depth" else c for c in originales] + derivadas
ct = ColumnTransformer([("n", SimpleImputer(strategy="median"), num),
                        ("c", SimpleImputer(strategy="most_frequent"), categoricas)],
                       verbose_feature_names_out=False).set_output(transform="pandas")
Z = ct.fit_transform(derivar(X))
Zr, _ = SMOTENC(categorical_features=categoricas, random_state=42).fit_resample(Z, y)
s = Zr.iloc[len(Z):]
esperado = s["mag"] * (np.expm1(s["depth_log"]) < 70)
print(f"filas sinteticas: {len(s)} | incoherentes: {int((~np.isclose(s['mag_x_superficial'], esperado)).sum())}")
