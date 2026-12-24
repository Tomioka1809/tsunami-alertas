"""Exploración para la propuesta de la Entrega 2. Solo train, modelos sin ajustar.
Uso: PYTHONPATH=src python docs/propuestas/entrega2/tomioka1809.py"""
import time
import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier as HGB, RandomForestClassifier as RF
from sklearn.linear_model import LogisticRegression as LR
from sklearn.neighbors import KNeighborsClassifier as KNN
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier as DT
from tsunami.evaluacion import evaluar_cv
from tsunami.modelos import construir

modelos = {
    "logistica": LR(max_iter=5000),
    "arbol_prof4": DT(max_depth=4, random_state=42),
    "random_forest": RF(500, min_samples_leaf=5, random_state=42, n_jobs=-1),
    "hist_gradient_boosting": HGB(max_depth=3, learning_rate=0.03, max_iter=200,
                                  early_stopping=False, random_state=42),
    "svm_rbf": SVC(probability=True, random_state=42),
    "knn_50": KNN(50),
}
for conjunto in ("originales_12", "reducido"):
    print(f"--- {conjunto}")
    for nombre, clf in modelos.items():
        t = time.time()
        r = evaluar_cv(construir(conjunto, clf))
        print(f"{nombre:24s} PR {r['pr_auc']:.3f}±{r['pr_auc_desv']:.3f} ROC {r['roc_auc']:.3f} ({time.time()-t:.0f}s)")
