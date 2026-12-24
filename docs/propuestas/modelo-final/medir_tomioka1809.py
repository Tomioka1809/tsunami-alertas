"""Mediciones para la propuesta del modelo final. Solo train. Uso: PYTHONPATH=src python <este archivo>"""
import json
import numpy as np, pandas as pd, sklearn
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss
from sklearn.model_selection import GridSearchCV, StratifiedKFold, cross_val_predict
from tsunami.auditoria import umbral_para_recall
from tsunami.datos import cargar_train
from tsunami.evaluacion import evaluar_cv
from tsunami.modelos import construir

X, y, cv = cargar_train()
print("sklearn", sklearn.__version__)

def buscar(rejilla):
    return GridSearchCV(construir("originales_12", LogisticRegression(max_iter=5000)), {"clf__C": rejilla},
                        scoring="average_precision", cv=StratifiedKFold(3, shuffle=True, random_state=42))

print("\n1. Rejilla de C (CV anidada)")
for rejilla in ([0.1, 1.0], [0.01, 0.1, 1.0, 10.0, 100.0]):
    r = evaluar_cv(buscar(rejilla))
    print(rejilla, "PR %.4f ± %.4f" % (r["pr_auc"], r["pr_auc_desv"]), [p["clf__C"] for p in r["parametros_por_fold"]])

print("\n2. Umbral único con todo el train")
for rejilla in ([0.1, 1.0], [0.01, 0.1, 1.0, 10.0, 100.0]):
    g = buscar(rejilla).fit(X, y)
    print("rejilla", rejilla, "-> C =", g.best_params_["clf__C"])
    modelo = g.best_estimator_
    for k in (3, 5, 10):
        u, fp = [], []
        for semilla in range(20):
            s = 42 if semilla == 0 else semilla - 1
            p = cross_val_predict(modelo, X, y, cv=StratifiedKFold(k, shuffle=True, random_state=s),
                                  method="predict_proba")[:, 1]
            t = umbral_para_recall(y, p)
            u.append(t); fp.append(int(((p >= t) & (y == 0)).sum()))
        print(f"  {k:2d} folds | semilla 42: umbral {u[0]:.4f}, FP {fp[0]} | 20 particiones: umbral "
              f"{min(u):.4f}-{max(u):.4f} (mediana {np.median(u):.4f}), FP {min(fp)}-{max(fp)}")

print("\n3. Coeficientes (todo train, variables escaladas)")
m = buscar([0.1, 1.0]).fit(X, y).best_estimator_
nombres = m.named_steps["preprocesar"].get_feature_names_out()
print(pd.Series(m[-1].coef_[0], index=nombres).sort_values(key=abs, ascending=False).round(2).to_string())

print("\n4. Intervalo de Wilson 95 % del recall en prueba (42 positivos)")
for vp in (36, 38, 40):
    n, p, z = 42, vp / 42, 1.96
    c = (p + z*z/(2*n)) / (1 + z*z/n); h = z*np.sqrt(p*(1-p)/n + z*z/(4*n*n)) / (1 + z*z/n)
    print(f"  {vp}/42 = {p:.3f} -> [{c-h:.3f}, {c+h:.3f}]")

print("\n5. CV anidada según cómo se fije el umbral (3 folds internos)")
def mediana_umbral(modelo, Xa, ya, semillas):
    return float(np.median([umbral_para_recall(ya, cross_val_predict(
        modelo, Xa, ya, cv=StratifiedKFold(3, shuffle=True, random_state=s), method="predict_proba")[:, 1])
        for s in semillas]))
for nombre, semillas in [("una partición (semilla 42)", [42]), ("mediana de 20 particiones", [42, *range(19)])]:
    pred, us = np.zeros(len(y), dtype=int), []
    for a, b in cv.split():
        g = buscar([0.1, 1.0]).fit(X.iloc[a], y.iloc[a])
        u = mediana_umbral(g.best_estimator_, X.iloc[a], y.iloc[a], semillas)
        pred[b] = g.predict_proba(X.iloc[b])[:, 1] >= u
        us.append(u)
    vp = int(((pred == 1) & (y == 1)).sum()); fp = int(((pred == 1) & (y == 0)).sum()); fn = int(y.sum()) - vp
    print(f"  {nombre:28s} recall {vp/y.sum():.3f} precisión {vp/(vp+fp):.3f} FN {fn} FP {fp} "
          f"umbrales {min(us):.4f}-{max(us):.4f}")
final = buscar([0.1, 1.0]).fit(X, y).best_estimator_
u = mediana_umbral(final, X, y, [42, *range(19)])
print(f"  umbral final (mediana, todo el train): {u:.4f}")
