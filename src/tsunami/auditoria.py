"""Experimentos de la auditoría del notebook 01. Uso: PYTHONPATH=src python -m tsunami.auditoria
Solo usa train. Escribe resultados/auditoria_*.json."""
import json

import numpy as np
from sklearn.base import BaseEstimator, ClassifierMixin, clone
from sklearn.calibration import CalibratedClassifierCV
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, confusion_matrix, precision_recall_curve
from sklearn.model_selection import StratifiedKFold, cross_val_predict

from tsunami.datos import cargar_train
from tsunami.evaluacion import DIR_RESULTADOS, evaluar_cv
from tsunami.modelos import CONJUNTOS, construir

RECALL_MINIMO = 0.90


class ReglaSimple(ClassifierMixin, BaseEstimator):
    """mag >= 5.5 y depth < 70. Cortes elegidos mirando todo el dataset: referencia optimista."""
    def fit(self, X, y):
        self.classes_ = np.array([0, 1])
        return self

    def predict_proba(self, X):
        p = ((X["mag"] >= 5.5) & (X["depth"] < 70)).to_numpy(dtype=float)
        return np.column_stack([1 - p, p])


def umbral_para_recall(y, p):
    _, recall, umbrales = precision_recall_curve(y, p)
    return float(umbrales[recall[:-1] >= RECALL_MINIMO].max())


def calibracion_y_umbral(modelo, folds=5):
    """Probabilidades fuera de fold y umbral elegido solo con la parte de ajuste de cada fold.

    `folds`: validación interna del umbral. La auditoría (notebook 01) usa 5; la Entrega 2, 3.
    """
    X, y, cv = cargar_train()
    interno = StratifiedKFold(folds, shuffle=True, random_state=42)
    p, pred = np.zeros(len(y)), np.zeros(len(y), dtype=int)
    umbrales = []
    for a, b in cv.split():
        p_interno = cross_val_predict(clone(modelo), X.iloc[a], y.iloc[a], cv=interno,
                                      method="predict_proba")[:, 1]
        u = umbral_para_recall(y.iloc[a], p_interno)
        p[b] = clone(modelo).fit(X.iloc[a], y.iloc[a]).predict_proba(X.iloc[b])[:, 1]
        pred[b] = p[b] >= u
        umbrales.append(u)
    vn, fp, fn, vp = confusion_matrix(y, pred).ravel()
    cortes = [0, .1, .3, .5, .7, .9, 1.01]
    grupos = [{"desde": a, "hasta": min(b, 1), "n": int(m.sum()),
               "proporcion_real": float(y[m].mean()) if m.any() else None}
              for a, b in zip(cortes, cortes[1:]) for m in [(p >= a) & (p < b)]]
    return {"media_predicha": float(p.mean()), "prevalencia": float(y.mean()),
            "brier": float(brier_score_loss(y, p)), "grupos": grupos,
            "umbrales": umbrales, "probabilidad": p.round(6).tolist(), "prediccion": pred.tolist(), "recall": float(vp / (vp + fn)),
            "precision": float(vp / (vp + fp)), "fn": int(fn), "fp": int(fp)}


def modelo_calibrado():
    """Calibra el pipeline completo dentro de cada fold de calibración."""
    return CalibratedClassifierCV(estimator=construir("originales_12"), cv=5)


def main():
    sin_pesos = LogisticRegression(max_iter=5000)
    experimentos = {
        "linea_base": construir("una_derivada", DummyClassifier(strategy="prior")),
        "regla_simple": ReglaSimple(),
    } | {f"logistica_{c}": construir(c) for c in CONJUNTOS}
    experimentos["logistica_originales_12_sin_pesos"] = construir("originales_12", sin_pesos)
    for nombre, modelo in experimentos.items():
        r = evaluar_cv(modelo, nombre=f"auditoria_{nombre}")
        print(f"{nombre:26s} PR {r['pr_auc']:.3f}±{r['pr_auc_desv']:.3f} ROC {r['roc_auc']:.3f} "
              f"recall {r['recall']:.3f} prec {r['precision']:.3f} FN {r['fn']} FP {r['fp']}")

    variantes = {
        "ponderada": construir("originales_12"),
        "sin_pesos": construir("originales_12", sin_pesos),
        "calibrada": modelo_calibrado(),
    }
    salida = {n: calibracion_y_umbral(m) for n, m in variantes.items()}
    (DIR_RESULTADOS / "auditoria_calibracion.json").write_text(json.dumps(salida, indent=1))
    for n, r in salida.items():
        print(f"{n:10s} media {r['media_predicha']:.3f} brier {r['brier']:.4f} | umbral "
              f"{np.mean(r['umbrales']):.3f} recall {r['recall']:.3f} prec {r['precision']:.3f} "
              f"FN {r['fn']} FP {r['fp']}")


if __name__ == "__main__":
    main()
