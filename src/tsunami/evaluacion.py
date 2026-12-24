"""Validación cruzada con las mismas métricas para todos los modelos."""
import json
from datetime import datetime, timezone

import numpy as np
import sklearn
from sklearn.base import clone
from sklearn.metrics import average_precision_score, confusion_matrix, roc_auc_score

from tsunami.datos import RAIZ, cargar_train

DIR_RESULTADOS = RAIZ / "resultados"


def evaluar_cv(modelo, nombre=None, umbral=0.5):
    """Evalúa `modelo` sobre los 5 folds de train. Si hay `nombre`, guarda el resultado."""
    X, y, cv = cargar_train()
    oof = np.zeros(len(y))
    pr, roc, parametros = [], [], []
    for i_train, i_val in cv.split():
        ajustado = clone(modelo).fit(X.iloc[i_train], y.iloc[i_train])
        oof[i_val] = ajustado.predict_proba(X.iloc[i_val])[:, 1]
        pr.append(average_precision_score(y.iloc[i_val], oof[i_val]))
        roc.append(roc_auc_score(y.iloc[i_val], oof[i_val]))
        parametros.append(getattr(ajustado, "best_params_", None))

    vn, fp, fn, vp = confusion_matrix(y, oof >= umbral, labels=[0, 1]).ravel()
    resultado = {
        "pr_auc": float(np.mean(pr)), "pr_auc_desv": float(np.std(pr)),
        "roc_auc": float(np.mean(roc)), "roc_auc_desv": float(np.std(roc)),
        "recall": float(vp / (vp + fn)),
        "precision": float(vp / (vp + fp)) if vp + fp else 0.0,
        "vp": int(vp), "fp": int(fp), "fn": int(fn), "vn": int(vn),
        "umbral": umbral,
        "pr_auc_por_fold": [float(v) for v in pr],
        "parametros_por_fold": parametros,
    }
    if nombre:
        DIR_RESULTADOS.mkdir(exist_ok=True)
        registro = resultado | {
            "nombre": nombre,
            "fecha": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "sklearn": sklearn.__version__,
            "modelo": repr(modelo),
            "id": X["id"].tolist(),
            "probabilidad_oof": [round(float(p), 6) for p in oof],
        }
        (DIR_RESULTADOS / f"{nombre}.json").write_text(json.dumps(registro, ensure_ascii=False))
    return resultado
