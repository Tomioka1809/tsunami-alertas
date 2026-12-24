"""Comprobaciones de la propuesta de modelo final. Solo train; no evalúa la prueba.
Uso: PYTHONPATH=src python docs/propuestas/modelo-final/verificar_modelo_final.py
Escribe resultados/modelo_final_propuesta.json."""
import json
import warnings

import numpy as np
import sklearn
from sklearn.base import clone
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, confusion_matrix, precision_recall_curve
from sklearn.model_selection import GridSearchCV, StratifiedKFold, cross_val_predict

from tsunami.datos import cargar_train
from tsunami.evaluacion import DIR_RESULTADOS
from tsunami.modelos import construir

warnings.filterwarnings("ignore", category=FutureWarning)
X, y, cv = cargar_train()
FOLDS = list(cv.split())


def busqueda(rejilla=(0.1, 1.0)):
    interno = StratifiedKFold(3, shuffle=True, random_state=42)
    return GridSearchCV(construir("originales_12", LogisticRegression(max_iter=5000)),
                        {"clf__C": list(rejilla)}, scoring="average_precision", cv=interno)


def prob_internas(modelo, X, y, semilla=42):
    interno = StratifiedKFold(3, shuffle=True, random_state=semilla)
    return cross_val_predict(clone(modelo), X, y, cv=interno, method="predict_proba")[:, 1]


def umbral(y, p, objetivo):
    _, recall, cortes = precision_recall_curve(y, p)
    return float(cortes[recall[:-1] >= objetivo].max())


def resumen(pred):
    vn, fp, fn, vp = (int(v) for v in confusion_matrix(y, pred).ravel())
    return {"recall": vp / (vp + fn), "precision": vp / (vp + fp), "fn": fn, "fp": fp}


# 1. Estimación externa: 5 folds fijos, ajuste y umbral dentro de cada uno
externo = np.zeros(len(y))
internas = []
for a, b in FOLDS:
    externo[b] = clone(busqueda()).fit(X.iloc[a], y.iloc[a]).predict_proba(X.iloc[b])[:, 1]
    internas.append(prob_internas(busqueda(), X.iloc[a], y.iloc[a]))
objetivos = {}
for objetivo in (0.80, 0.85, 0.90, 0.95):
    pred = np.zeros(len(y), dtype=int)
    por_fold = []
    for (a, b), p in zip(FOLDS, internas):
        pred[b] = externo[b] >= umbral(y.iloc[a], p, objetivo)
        por_fold.append(float(pred[b][y.iloc[b] == 1].mean()))
    objetivos[f"{objetivo:.2f}"] = resumen(pred) | {"recall_por_fold": por_fold}

# 2. ¿Conviene ampliar la rejilla? (C = 1 es el mayor valor de la acordada)
amplia, c_amplia = [], []
for a, b in FOLDS:
    m = busqueda((0.1, 1.0, 10.0, 100.0)).fit(X.iloc[a], y.iloc[a])
    amplia.append(float(average_precision_score(y.iloc[b], m.predict_proba(X.iloc[b])[:, 1])))
    c_amplia.append(m.best_params_["clf__C"])
acordada = [float(average_precision_score(y.iloc[b], externo[b])) for _, b in FOLDS]

# 3. Procedimiento final sobre todo train
final = busqueda().fit(X, y)
umbral_final = umbral(y, prob_internas(busqueda(), X, y), 0.90)
semillas = [umbral(y, prob_internas(busqueda(), X, y, s), 0.90) for s in range(10)]

salida = {
    "sklearn": sklearn.__version__, "eventos": len(y), "positivos": int(y.sum()),
    "pr_auc": float(np.mean(acordada)), "pr_auc_desv": float(np.std(acordada)), "objetivos": objetivos,
    "rejilla_amplia": {"pr_auc": float(np.mean(amplia)), "pr_auc_desv": float(np.std(amplia)), "C_por_fold": c_amplia,
                       "diferencia_por_fold": (np.array(amplia) - acordada).tolist()},
    "final": {"C": final.best_params_["clf__C"], "umbral": umbral_final,
              "umbral_otras_semillas": semillas},
}
(DIR_RESULTADOS / "modelo_final_propuesta.json").write_text(json.dumps(salida, indent=1), encoding="utf-8")
print(json.dumps(salida, indent=1))
