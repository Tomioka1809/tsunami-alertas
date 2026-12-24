"""Compara las formas de fijar el umbral de las tres propuestas. Solo train.
Uso: PYTHONPATH=src python docs/propuestas/modelo-final/verificar_final.py
Escribe resultados/modelo_final_comparacion.json."""
import json
import warnings

import numpy as np
from joblib import Parallel, delayed
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix
from sklearn.model_selection import GridSearchCV, StratifiedKFold, cross_val_predict

from tsunami.auditoria import umbral_para_recall
from tsunami.datos import cargar_train
from tsunami.evaluacion import DIR_RESULTADOS
from tsunami.modelos import construir

SEMILLAS = [42, *range(19)]  # las 20 de tomioka1809.md


def busqueda():
    return GridSearchCV(construir("originales_12", LogisticRegression(max_iter=5000)), {"clf__C": [0.1, 1.0]},
                        scoring="average_precision", cv=StratifiedKFold(3, shuffle=True, random_state=42))


def umbral(modelo, X, y, semilla):
    warnings.filterwarnings("ignore", category=FutureWarning)
    interno = StratifiedKFold(3, shuffle=True, random_state=semilla)
    return umbral_para_recall(y, cross_val_predict(modelo, X, y, cv=interno, method="predict_proba")[:, 1])


def main():
    X, y, cv = cargar_train()
    folds = list(cv.split())
    ajustados = [busqueda().fit(X.iloc[a], y.iloc[a]) for a, _ in folds]
    p = np.zeros(len(y))
    for m, (_, b) in zip(ajustados, folds):
        p[b] = m.predict_proba(X.iloc[b])[:, 1]
    final = busqueda().fit(X, y)

    with Parallel(n_jobs=6) as par:
        def umbrales(modelo, Xa, ya, semillas):
            return par(delayed(umbral)(modelo, Xa, ya, s) for s in semillas)

        # 1. CV anidada: umbrales[fold][semilla]
        externos = np.array([umbrales(m.best_estimator_, X.iloc[a], y.iloc[a], SEMILLAS)
                             for m, (a, _) in zip(ajustados, folds)])
        # 2. Umbral final con todo train: C ya elegido o búsqueda repetida dentro
        fijo = umbrales(final.best_estimator_, X, y, SEMILLAS)
        dentro = umbrales(busqueda(), X, y, SEMILLAS)
        # 3. ¿Cuánto cambia la mediana con otras semillas? 5 grupos de 20 que no se repiten
        grupos = [float(np.median(umbrales(final.best_estimator_, X, y, range(100 + 20 * g, 120 + 20 * g))))
                  for g in range(5)]

    def errores(us):
        pred = np.zeros(len(y), dtype=int)
        for u, (_, b) in zip(us, folds):
            pred[b] = p[b] >= u
        _, fp, fn, vp = (int(v) for v in confusion_matrix(y, pred).ravel())
        return {"fn": fn, "fp": fp, "recall": vp / (vp + fn), "precision": vp / (vp + fp)}

    salida = {
        "C": final.best_params_["clf__C"],
        "anidada_por_semilla": {str(s): errores(externos[:, i]) for i, s in enumerate(SEMILLAS)},
        "anidada_mediana": errores(np.median(externos, axis=1)),
        "umbral_final_C_fijo": dict(zip(map(str, SEMILLAS), fijo)),
        "umbral_final_busqueda_dentro": dict(zip(map(str, SEMILLAS), dentro)),
        "mediana_C_fijo": float(np.median(fijo)), "mediana_busqueda_dentro": float(np.median(dentro)),
        "medianas_de_otros_grupos": grupos,
        # sensibilidad: el mismo corte en los 5 folds; no es una estimación independiente
        "corte_unico": {n: errores([u] * 5) for n, u in [("una_particion", fijo[0]), ("mediana", float(np.median(fijo))),
                                                          ("minimo", min(fijo)), ("maximo", max(fijo))]},
        "nulos_magType": int(X["magType"].isna().sum()),
        "tipos_magType": sorted(X["magType"].dropna().unique()),
    }
    (DIR_RESULTADOS / "modelo_final_comparacion.json").write_text(json.dumps(salida, indent=1), encoding="utf-8")
    print(json.dumps(salida, indent=1))


if __name__ == "__main__":
    main()
