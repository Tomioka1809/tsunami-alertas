"""Evaluación final en prueba, según docs/propuestas/evaluacion-prueba/protocolo.md.

Ensayo (solo train, se puede repetir):
    PYTHONPATH=src python -m tsunami.evaluacion_prueba ensayo
Ejecución real (una sola vez, con las tres autorizaciones):
    PYTHONPATH=src python -m tsunami.evaluacion_prueba ejecutar --commit SHA \\
        --autorizacion Eduardo=URL --autorizacion Jhon=URL --autorizacion Luis=URL
"""
import argparse
import hashlib
import json
import os
import subprocess
import tempfile
from datetime import datetime, timezone
from importlib.metadata import version
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import (average_precision_score, brier_score_loss, confusion_matrix,
                             precision_recall_curve, roc_auc_score, roc_curve)

from tsunami import datos
from tsunami.auditoria import ReglaSimple
from tsunami.evaluacion import DIR_RESULTADOS
from tsunami.modelo_final import RUTA_RESULTADO, cargar_modelo_final, comprobar_entradas

SHA256_REGISTRO = "123996e73e801009567f21ced95f6a8b4da8eda73b828cfdea7a278c9bab807d"
INTEGRANTES = ("Eduardo", "Jhon", "Luis")
# El protocolo aprobado no evalúa otros modelos. Solo se cambia si el equipo lo aprueba
# antes de autorizar el commit.
INCLUIR_REFERENCIAS = False
LIBRERIAS = ("scikit-learn", "numpy", "pandas", "imbalanced-learn", "scipy", "sklearn-compat", "matplotlib")

RESULTADO = "evaluacion_prueba.json"
PREDICCIONES = "evaluacion_prueba_predicciones.json"
MARCADOR = "evaluacion_prueba.en_curso.json"
CANDADO = "evaluacion_prueba.lock"
DIR_FIGURAS = datos.RAIZ / "paper" / "figuras"


class Detenida(RuntimeError):
    """La evaluación no puede continuar; el mensaje dice por qué."""


def git(*args):
    r = subprocess.run(["git", *args], cwd=datos.RAIZ, capture_output=True, text=True)
    if r.returncode:
        raise Detenida(f"git {' '.join(args)} falló: {r.stderr.strip()}")
    return r.stdout.rstrip("\n")


# ---------------------------------------------------------------- métricas y gráficos

def wilson(aciertos, total, z=1.959963984540054):
    if total == 0:
        return None
    p, z2 = aciertos / total, z * z
    centro = (p + z2 / (2 * total)) / (1 + z2 / total)
    ancho = z * np.sqrt(p * (1 - p) / total + z2 / (4 * total ** 2)) / (1 + z2 / total)
    return [float(max(0.0, centro - ancho)), float(min(1.0, centro + ancho))]


def calcular(y, p, pred):
    y, p, pred = np.asarray(y), np.asarray(p, dtype=float), np.asarray(pred, dtype=int)
    vn, fp, fn, vp = (int(v) for v in confusion_matrix(y, pred, labels=[0, 1]).ravel())
    dos_clases = len(np.unique(y)) == 2
    return {
        "eventos": len(y), "positivos": int(y.sum()), "prevalencia": float(y.mean()),
        "pr_auc": float(average_precision_score(y, p)) if y.sum() else None,
        "roc_auc": float(roc_auc_score(y, p)) if dos_clases else None,
        "brier": float(brier_score_loss(y, p)),
        "vp": vp, "fp": fp, "fn": fn, "vn": vn,
        "recall": vp / (vp + fn) if vp + fn else None,
        "recall_fraccion": f"{vp}/{vp + fn}",
        "recall_wilson_95": wilson(vp, vp + fn),
        "precision": vp / (vp + fp) if vp + fp else None,  # None = no definida
    }


def por_grupos(X, y, pred):
    t = pd.DataFrame({"real": np.asarray(y), "pred": np.asarray(pred)})
    t["FN"] = ((t.real == 1) & (t.pred == 0)).astype(int)
    t["FP"] = ((t.real == 0) & (t.pred == 1)).astype(int)
    cortes = {"magnitud": ("mag", [0, 5, 5.5, 6, 6.5, np.inf], ["<5,0", "5,0-5,4", "5,5-5,9", "6,0-6,4", ">=6,5"]),
              "profundidad": ("depth", [-np.inf, 35, 70, np.inf], ["<35", "35-69", ">=70"])}
    salida = {}
    for nombre, (col, bordes, etiquetas) in cortes.items():
        grupo = pd.cut(X[col].to_numpy(), bordes, right=False, labels=etiquetas)
        g = t.groupby(grupo, observed=False).agg(eventos=("real", "size"), positivos=("real", "sum"),
                                                 FN=("FN", "sum"), FP=("FP", "sum"))
        salida[nombre] = {str(i): {k: int(v) for k, v in fila.items()} for i, fila in g.iterrows()}
    return salida


def graficar(y, p, pred, carpeta, rotulo):
    carpeta.mkdir(parents=True, exist_ok=True)

    def guardar(fig, nombre):
        fig.tight_layout()
        fig.savefig(carpeta / f"{rotulo}_{nombre}.png", dpi=200)
        plt.close(fig)

    cm = confusion_matrix(y, pred, labels=[0, 1])
    fig, ax = plt.subplots(figsize=(4, 3.6))
    ax.imshow(cm, cmap="Blues")
    for i in range(2):
        for j in range(2):
            ax.text(j, i, str(cm[i, j]), ha="center", va="center",
                    color="white" if cm[i, j] > cm.max() / 2 else "black")
    ax.set(xticks=[0, 1], yticks=[0, 1], xlabel="Predicción", ylabel="Real",
           title=f"Matriz de confusión — {rotulo}")
    guardar(fig, "confusion")

    precision, recall, _ = precision_recall_curve(y, p)
    fig, ax = plt.subplots(figsize=(5, 4))
    ax.plot(recall, precision)
    ax.axhline(np.mean(y), color="gray", ls="--", label="Prevalencia")
    ax.set(xlabel="Recall", ylabel="Precisión", title=f"Precisión–recall — {rotulo}")
    ax.legend()
    guardar(fig, "pr")

    fpr, tpr, _ = roc_curve(y, p)
    fig, ax = plt.subplots(figsize=(5, 4))
    ax.plot(fpr, tpr)
    ax.plot([0, 1], [0, 1], "--", color="gray")
    ax.set(xlabel="Tasa de falsos positivos", ylabel="Tasa de verdaderos positivos", title=f"ROC — {rotulo}")
    guardar(fig, "roc")


def referencias(X, y):
    """Prevalencia de train y regla mag >= 5,5 con profundidad < 70 km."""
    _, y_train, _ = datos.cargar_train()
    prior = np.full(len(y), y_train.mean())
    regla = ReglaSimple().fit(X, y_train).predict_proba(X)[:, 1]
    return {"prevalencia_de_train": calcular(y, prior, prior >= 0.5),
            "regla_exploratoria": calcular(y, regla, regla >= 0.5)}


# ---------------------------------------------------------------- archivos

def _escribir(ruta, contenido):
    """Escritura atómica: el archivo queda completo o no queda."""
    tmp = ruta.with_name(ruta.name + ".tmp")
    tmp.write_text(json.dumps(contenido, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(tmp, ruta)


def _sha(ruta):
    return hashlib.sha256(ruta.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def _marcar(dir_resultados, **estado):
    _escribir(dir_resultados / MARCADOR, estado | {"fecha": datetime.now(timezone.utc).isoformat(timespec="seconds")})


# ---------------------------------------------------------------- ejecución

def comprobar_antes(commit, autorizaciones, dir_resultados, recuperar, git_=git):
    """Todo lo que debe cumplirse antes de tocar la prueba."""
    if set(autorizaciones) != set(INTEGRANTES) or not all(v.strip() for v in autorizaciones.values()):
        raise Detenida(f"Faltan autorizaciones: se necesita la referencia de {', '.join(INTEGRANTES)}.")
    actual = git_("rev-parse", "HEAD")
    if commit != actual:
        raise Detenida(f"El commit autorizado ({commit}) no es el actual ({actual}).")
    cambios = [l for l in git_("status", "--porcelain", "--untracked-files=all", "--",
                               "src", "data", "resultados").splitlines() if l]
    if recuperar:
        propios = (RESULTADO, PREDICCIONES, MARCADOR, CANDADO)
        cambios = [l for l in cambios if Path(l[3:]).name.removesuffix(".tmp") not in propios]
    if cambios:
        raise Detenida(f"Hay cambios sin confirmar: {cambios}")
    existentes = [n for n in (RESULTADO, PREDICCIONES, MARCADOR) if (dir_resultados / n).exists()]
    if not recuperar and existentes:
        raise Detenida(f"Ya existe {existentes}: la prueba se evalúa una sola vez.")
    if recuperar and ((dir_resultados / RESULTADO).exists() or not (dir_resultados / PREDICCIONES).exists()
                      or not (dir_resultados / MARCADOR).exists()):
        raise Detenida("No hay nada que recuperar: hace falta el marcador y las predicciones, sin resultado. "
                       "Si se accedió a la prueba sin guardar predicciones, decide el equipo.")


def ejecutar(commit, autorizaciones, recuperar=False, dir_resultados=DIR_RESULTADOS,
             dir_figuras=DIR_FIGURAS, cargar=None, git_=git):
    """Ejecuta (o recupera) la evaluación. `cargar` y `git_` solo se sustituyen en las pruebas."""
    cargar = cargar or (lambda: datos.cargar_test(evaluacion_final=True))
    comprobar_antes(commit, autorizaciones, dir_resultados, recuperar, git_)
    candado = dir_resultados / CANDADO
    try:
        candado.open("x").close()
    except FileExistsError:
        raise Detenida(f"Otra ejecución está en curso (o quedó colgada): {candado}") from None
    try:
        if _sha(RUTA_RESULTADO) != SHA256_REGISTRO:
            raise Detenida("El registro del modelo no es el del protocolo.")
        modelo, umbral = cargar_modelo_final()  # solo train; comprueba datos, código y versiones
        registro = json.loads(RUTA_RESULTADO.read_text(encoding="utf-8"))
        ruta_pred = dir_resultados / PREDICCIONES

        if recuperar:
            marcador = json.loads((dir_resultados / MARCADOR).read_text(encoding="utf-8"))
            guardado = json.loads(ruta_pred.read_text(encoding="utf-8"))
            if (guardado["commit"] != commit or guardado["umbral"] != umbral
                    or marcador.get("sha256_predicciones", _sha(ruta_pred)) != _sha(ruta_pred)):
                raise Detenida("Las predicciones guardadas no corresponden a este commit, umbral o marcador.")
            X, y = cargar()  # solo para releer etiquetas; no se vuelve a predecir
            if X["id"].tolist() != guardado["id"]:
                raise Detenida("Los IDs de las predicciones no son los de la partición.")
        else:
            _marcar(dir_resultados, fase="acceso", commit=commit, autorizaciones=autorizaciones)
            X, y = cargar()
            comprobar_entradas(X)  # no mira las etiquetas
            p = modelo.predict_proba(X)[:, 1]
            guardado = {"commit": commit, "umbral": umbral, "id": X["id"].tolist(),
                        "probabilidad": p.tolist(), "prediccion": (p >= umbral).astype(int).tolist()}
            _escribir(ruta_pred, guardado)
            _marcar(dir_resultados, fase="predicciones_guardadas", commit=commit,
                    autorizaciones=autorizaciones, sha256_predicciones=_sha(ruta_pred))

        # Desde aquí todo sale de las predicciones guardadas.
        p, pred = np.array(guardado["probabilidad"]), np.array(guardado["prediccion"])
        conocidas = set(datos.cargar_train()[0]["magType"])
        resultado = {
            "fecha": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "commit": commit, "recuperada": recuperar, "autorizaciones": autorizaciones,
            "versiones": {n: version(n) for n in LIBRERIAS}, "sha256_registro": SHA256_REGISTRO,
            "sha256_codigo": registro["sha256_codigo"], "datos": registro["datos"],
            "parametros": modelo.best_params_, "umbral": umbral, "regla": "positivo si p >= umbral",
            "filas_con_magType_no_visto": int((~X["magType"].isin(conocidas)).sum()),
            "metricas": calcular(y, p, pred),
            "grupos": por_grupos(X, y, pred),
            "validacion_cruzada_train": registro["validacion_cruzada_externa"],
        }
        if INCLUIR_REFERENCIAS:
            resultado["referencias"] = referencias(X, y)
        graficar(y, p, pred, dir_figuras, "prueba")
        _escribir(dir_resultados / RESULTADO, resultado)
        (dir_resultados / MARCADOR).unlink()
        return resultado
    finally:
        candado.unlink(missing_ok=True)


def ensayo(carpeta):
    """Recorre métricas, grupos y gráficos con las predicciones fuera de fold de train."""
    X, y, _ = datos.cargar_train()
    ref = json.loads((DIR_RESULTADOS / "e2_logistica_umbrales.json").read_text(encoding="utf-8"))["sin_pesos"]
    if ref["id"] != X["id"].tolist():
        raise Detenida("Los IDs registrados no coinciden con train.")
    p, pred = ref["probabilidad_oof"], ref["prediccion_oof"]
    metricas = calcular(y, p, pred)
    if (metricas["fn"], metricas["fp"]) != (ref["fn"], ref["fp"]) or not np.isclose(metricas["brier"], ref["brier"]):
        raise Detenida(f"El ensayo no reproduce los conteos conocidos: {metricas}")
    graficar(y, p, pred, carpeta, "ensayo_train")
    return {"metricas": metricas, "grupos": por_grupos(X, y, pred)}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="modo", required=True)
    sub.add_parser("ensayo", help="solo train")
    real = sub.add_parser("ejecutar", help="evalúa la prueba (una sola vez)")
    real.add_argument("--commit", required=True, help="SHA completo autorizado")
    real.add_argument("--autorizacion", action="append", default=[], metavar="NOMBRE=REFERENCIA")
    real.add_argument("--recuperar", action="store_true", help="terminar con las predicciones ya guardadas")
    a = ap.parse_args(argv)
    if a.modo == "ensayo":
        carpeta = Path(tempfile.mkdtemp(prefix="ensayo_prueba_"))
        print(json.dumps(ensayo(carpeta), ensure_ascii=False, indent=1))
        print("Gráficos del ensayo en", carpeta)
        return
    autorizaciones = dict(x.split("=", 1) for x in a.autorizacion if "=" in x)
    r = ejecutar(a.commit, autorizaciones, a.recuperar)
    print(json.dumps(r["metricas"], ensure_ascii=False, indent=1))
    print("Guardado. Confirmar en una rama con PR: resultados/evaluacion_prueba*.json y paper/figuras/prueba_*.png")


if __name__ == "__main__":
    main()
