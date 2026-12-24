"""Modelo final aprobado (docs/propuestas/modelo-final/final.md). Solo usa train.

Uso: PYTHONPATH=src python -m tsunami.modelo_final   -> escribe resultados/modelo_final.json
"""
import hashlib
import json
import subprocess
from datetime import datetime, timezone

import imblearn
import numpy as np
import pandas as pd
import sklearn
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix
from sklearn.model_selection import GridSearchCV, StratifiedKFold, cross_val_predict

from tsunami.auditoria import RECALL_MINIMO, umbral_para_recall
from tsunami.datos import RAIZ, RUTA_DATOS, RUTA_PARTICIONES, cargar_train
from tsunami.evaluacion import DIR_RESULTADOS
from tsunami.modelos import CONJUNTOS, construir

RUTA_RESULTADO = DIR_RESULTADOS / "modelo_final.json"
CONJUNTO = "originales_12"
REJILLA = {"clf__C": [0.1, 1.0]}
SEMILLA = 42


def folds(semilla=SEMILLA):
    return StratifiedKFold(3, shuffle=True, random_state=semilla)


def busqueda():
    """Pipeline completo con la búsqueda de C. Todo lo aprendido ocurre dentro de `fit`."""
    return GridSearchCV(construir(CONJUNTO, LogisticRegression(max_iter=5000)), REJILLA,
                        scoring="average_precision", cv=folds(), refit=True, error_score="raise")


def comprobar_entradas(X):
    """Campos que el pipeline necesita. magType no tiene imputador; magNst solo rellena nst."""
    originales, _, categoricas = CONJUNTOS[CONJUNTO]
    faltan = set(originales + categoricas + ["magNst"]) - set(X.columns)
    if faltan:
        raise ValueError(f"Faltan columnas: {sorted(faltan)}")
    if X[categoricas].isna().any().any():
        raise ValueError("magType tiene nulos y el pipeline no los imputa: volver al equipo.")
    if (X["nst"].isna() & X["magNst"].isna()).any():
        print("Aviso: hay filas sin nst ni magNst; nst se imputará con la mediana.")


def probabilidades_fuera_de_fold(X, y, semilla=SEMILLA):
    """Cada fila la predice una búsqueda (C incluido) que no la vio."""
    return cross_val_predict(busqueda(), X, y, cv=folds(semilla), method="predict_proba")[:, 1]


def ajustar():
    """Devuelve (modelo ajustado con todo train, umbral, probabilidades fuera de fold)."""
    X, y, _ = cargar_train()
    comprobar_entradas(X)
    p = probabilidades_fuera_de_fold(X, y)
    return busqueda().fit(X, y), umbral_para_recall(y, p), p


def cargar_modelo_final():
    """Reajusta y comprueba que coincide con lo congelado. Devuelve (modelo, umbral)."""
    guardado = json.loads(RUTA_RESULTADO.read_text(encoding="utf-8"))
    for nombre, ruta in (("dataset", RUTA_DATOS), ("particiones", RUTA_PARTICIONES)):
        if _sha256(ruta) != guardado["datos"][f"sha256_{nombre}"]:
            raise RuntimeError(f"Cambió el archivo de {nombre}: el modelo congelado no es válido.")
    versiones = {"scikit-learn": sklearn.__version__, "numpy": np.__version__,
                 "pandas": pd.__version__, "imbalanced-learn": imblearn.__version__}
    if versiones != guardado.get("versiones"):
        raise RuntimeError("Las versiones no coinciden con el modelo congelado.")
    if _hashes_codigo() != guardado.get("sha256_codigo"):
        raise RuntimeError("El código del modelo ha cambiado desde el congelamiento.")
    X, _, _ = cargar_train()
    modelo, umbral, oof = ajustar()
    coeficientes = _coeficientes(modelo)
    iguales = (modelo.best_params_ == guardado["parametros"]
               and np.isclose(modelo.best_estimator_.named_steps["clf"].intercept_[0], guardado["intercepto"], rtol=0, atol=1e-10)
               and np.allclose(oof, guardado["probabilidad_oof"], rtol=1e-8, atol=1e-10)
               and np.allclose(modelo.predict_proba(X)[:, 1], guardado["probabilidad_train_modelo"], rtol=1e-8, atol=1e-10)
               and coeficientes.keys() == guardado["coeficientes"].keys()
               and np.allclose(list(coeficientes.values()),
                               [guardado["coeficientes"][k] for k in coeficientes], atol=1e-3)
               and np.isclose(umbral, guardado["umbral"], rtol=0, atol=1e-12))
    if not iguales:
        raise RuntimeError(f"El reajuste no coincide con el modelo congelado (scikit-learn "
                           f"{sklearn.__version__}; congelado con {guardado['versiones']['scikit-learn']}).")
    # se devuelve el umbral guardado, no el recalculado
    return modelo, guardado["umbral"]


def _sha256(ruta):
    contenido = ruta.read_bytes()
    # Git puede convertir finales de línea sin cambiar los datos CSV o el código.
    if ruta.suffix.lower() in (".csv", ".py"):
        contenido = contenido.replace(b"\r\n", b"\n")
    return hashlib.sha256(contenido).hexdigest()


def _hashes_codigo():
    archivos = ("datos.py", "modelos.py", "auditoria.py", "modelo_final.py")
    return {nombre: _sha256(RAIZ / "src" / "tsunami" / nombre) for nombre in archivos}


def _coeficientes(modelo):
    final = modelo.best_estimator_
    nombres = final.named_steps["preprocesar"].get_feature_names_out()
    return {str(n): float(c) for n, c in zip(nombres, final.named_steps["clf"].coef_[0])}


def _commit():
    """Commit del código usado; None si no hay git."""
    def git(*args):
        return subprocess.run(["git", *args], cwd=RAIZ, capture_output=True, text=True).stdout.strip()
    try:
        cambios = git("status", "--porcelain", "--", "src", "data")
        return (git("rev-parse", "HEAD") + ("+cambios" if cambios else "")) or None
    except OSError:
        return None


def _conteos(y, prediccion):
    vn, fp, fn, vp = confusion_matrix(y, prediccion, labels=[0, 1]).ravel()
    return {"recall": float(vp / (vp + fn)), "precision": float(vp / (vp + fp)),
            "vp": int(vp), "fp": int(fp), "fn": int(fn), "vn": int(vn)}


def _evaluacion_externa(y, fold):
    """Cifras de la validación cruzada anidada ya registradas (no se recalculan aquí)."""
    def leer(nombre):
        return json.loads((DIR_RESULTADOS / f"{nombre}.json").read_text(encoding="utf-8"))
    base, umbrales = leer("e2_logistica_sin_pesos"), leer("e2_logistica_umbrales")["sin_pesos"]
    pred = np.array(umbrales["prediccion_oof"])
    recall_por_fold = [float(pred[(fold == k) & (y == 1)].mean()) for k in sorted(set(fold))]
    return {"fuente": ["e2_logistica_sin_pesos.json", "e2_logistica_umbrales.json"],
            "pr_auc": base["pr_auc"], "pr_auc_desv": base["pr_auc_desv"], "roc_auc": base["roc_auc"],
            "brier": umbrales["brier"], "recall": umbrales["recall"],
            "precision": umbrales["precision"], "fn": umbrales["fn"], "fp": umbrales["fp"],
            "recall_por_fold": recall_por_fold}


def _sensibilidad(X, y):
    """Umbral con 20 particiones distintas. Informativo: no sustituye al umbral aprobado."""
    semillas = [SEMILLA, *range(19)]
    umbrales = [umbral_para_recall(y, probabilidades_fuera_de_fold(X, y, s)) for s in semillas]
    return {"semillas": semillas, "umbrales": umbrales, "minimo": min(umbrales),
            "maximo": max(umbrales), "mediana": float(np.median(umbrales))}


def main():
    X, y, cv = cargar_train()
    modelo, umbral, p = ajustar()
    particiones = pd.read_csv(RUTA_PARTICIONES)
    fold = particiones[particiones["particion"] == "train"].sort_values("orden")["fold"].to_numpy()
    resultado = {
        "fecha": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "commit_codigo": _commit(),
        "versiones": {"scikit-learn": sklearn.__version__, "numpy": np.__version__,
                      "pandas": pd.__version__, "imbalanced-learn": imblearn.__version__},
        "datos": {"sha256_dataset": _sha256(RUTA_DATOS), "sha256_particiones": _sha256(RUTA_PARTICIONES),
                  "filas_train": len(X), "positivos_train": int(y.sum())},
        "procedimiento": {"conjunto": CONJUNTO, "rejilla": REJILLA, "scoring": "average_precision",
                          "folds": 3, "semilla": SEMILLA, "recall_minimo": RECALL_MINIMO,
                          "regla": "positivo si probabilidad >= umbral"},
        "sha256_codigo": _hashes_codigo(),
        "probabilidad_train_modelo": modelo.predict_proba(X)[:, 1].tolist(),
        "parametros": modelo.best_params_,
        "umbral": umbral,
        "intercepto": float(modelo.best_estimator_.named_steps["clf"].intercept_[0]),
        "coeficientes": _coeficientes(modelo),
        # Optimista: son las mismas predicciones con las que se eligió el umbral.
        "train_con_el_que_se_eligio_el_umbral": _conteos(y, p >= umbral),
        "validacion_cruzada_externa": _evaluacion_externa(y.to_numpy(), fold),
        "sensibilidad_20_particiones": _sensibilidad(X, y),
        "id": X["id"].tolist(),
        "probabilidad_oof": p.tolist(),
    }
    RUTA_RESULTADO.write_text(json.dumps(resultado, ensure_ascii=False, indent=1), encoding="utf-8")
    s, v = resultado["sensibilidad_20_particiones"], resultado["validacion_cruzada_externa"]
    print(f"C = {resultado['parametros']['clf__C']} | umbral = {umbral:.8f}")
    print(f"CV externa: PR-AUC {v['pr_auc']:.4f} recall {v['recall']:.4f} precisión "
          f"{v['precision']:.4f} FN {v['fn']} FP {v['fp']}")
    print(f"Sensibilidad del umbral: {s['minimo']:.4f} a {s['maximo']:.4f} (mediana {s['mediana']:.4f})")


if __name__ == "__main__":
    main()
