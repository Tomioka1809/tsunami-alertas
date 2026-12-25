"""Evaluación final en prueba (docs/propuestas/evaluacion-prueba/protocolo.md).

Uso, con PYTHONPATH=src:
  python -m tsunami.evaluacion_prueba ensayo
      Recorre todo el flujo SOLO con train, en una carpeta temporal.
  python -m tsunami.evaluacion_prueba ejecutar --commit SHA --eduardo URL --jhon URL --luis URL
      Evalúa la prueba UNA vez. Necesita la autorización de los tres para ese commit.
  python -m tsunami.evaluacion_prueba recuperar (mismos argumentos)
      Termina una ejecución interrumpida. Nunca vuelve a predecir.
"""
import argparse
import hashlib
import importlib.metadata
import json
import os
import re
import subprocess
import tempfile
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

import numpy as np
import pandas as pd
from matplotlib.figure import Figure
from scipy.stats import binomtest
from sklearn.metrics import (average_precision_score, brier_score_loss, confusion_matrix,
                             precision_recall_curve, roc_auc_score, roc_curve)

from tsunami import datos, modelo_final

SHA256_MODELO = "123996e73e801009567f21ced95f6a8b4da8eda73b828cfdea7a278c9bab807d"
REPOSITORIO = "https://github.com/Tomioka1809/tsunami-alertas/"
INTEGRANTES = ("eduardo", "jhon", "luis")
PREDICCIONES = "evaluacion_prueba_predicciones.json"
RESULTADO = "evaluacion_prueba.json"
MARCADOR = "evaluacion_prueba_estado.json"
SALIDAS = (PREDICCIONES, RESULTADO, MARCADOR)
FIGURAS = ("prueba_matriz_confusion.png", "prueba_curva_pr.png", "prueba_curva_roc.png")
# Los mismos cortes que resultados/c_errores.json.
GRUPOS = {
    "rango_mag": ("mag", [-np.inf, 5, 5.5, 6, 6.5, np.inf],
                  ["<5,0", "5,0-5,4", "5,5-5,9", "6,0-6,4", ">=6,5"]),
    "rango_prof": ("depth", [-np.inf, 35, 70, np.inf], ["<35 km", "35-69 km", ">=70 km"]),
}


class Detenido(RuntimeError):
    """La evaluación no puede continuar sin que el equipo intervenga."""


@dataclass
class Contexto:
    conjunto: str                # "prueba" o "ensayo con train": rotula resultados y gráficos
    cargar: Callable             # devuelve X, y
    ids: list                    # ids esperados, sin mirar etiquetas
    dir_resultados: Path
    dir_figuras: Path
    commit: str
    autorizaciones: dict


# --- Métricas -------------------------------------------------------------------------------

def metricas(y, p, pred):
    """Métricas del protocolo. Las que no están definidas quedan en None."""
    y, p, pred = np.asarray(y), np.asarray(p), np.asarray(pred)
    vn, fp, fn, vp = (int(v) for v in confusion_matrix(y, pred, labels=[0, 1]).ravel())
    positivos = vp + fn
    wilson = binomtest(vp, positivos).proportion_ci(0.95, method="wilson") if positivos else None
    return {
        "eventos": len(y), "positivos": positivos, "prevalencia": positivos / len(y),
        "pr_auc": float(average_precision_score(y, p)) if positivos else None,
        "roc_auc": float(roc_auc_score(y, p)) if 0 < positivos < len(y) else None,
        "vp": vp, "fp": fp, "fn": fn, "vn": vn,
        "recall": vp / positivos if positivos else None,
        "recall_wilson_95": [float(wilson.low), float(wilson.high)] if wilson else None,
        "precision": vp / (vp + fp) if vp + fp else None,
        "brier": float(brier_score_loss(y, p, labels=[0, 1])),
    }


def errores_por_grupo(X, y, pred):
    """Descriptivo. Un evento sin magnitud o profundidad va a «sin dato»."""
    y, pred = np.asarray(y), np.asarray(pred)
    tabla = {}
    for nombre, (columna, cortes, etiquetas) in GRUPOS.items():
        grupo = pd.cut(X[columna], cortes, right=False, labels=etiquetas).astype(object)
        grupo = grupo.where(grupo.notna(), "sin dato").to_numpy()
        extra = ["sin dato"] if (grupo == "sin dato").any() else []
        tabla[nombre] = {}
        for etiqueta in etiquetas + extra:
            m = grupo == etiqueta
            tabla[nombre][etiqueta] = {
                "eventos": int(m.sum()), "positivos": int(y[m].sum()),
                "fn": int(((y == 1) & (pred == 0) & m).sum()),
                "fp": int(((y == 0) & (pred == 1) & m).sum())}
    return tabla


def dibujar(y, p, m, carpeta, conjunto):
    """Matriz de confusión, curva precisión-recall y curva ROC."""
    carpeta.mkdir(parents=True, exist_ok=True)

    def guardar(fig, nombre):
        temporal = carpeta / (nombre + ".tmp")
        fig.savefig(temporal, format="png", dpi=200, bbox_inches="tight")
        os.replace(temporal, carpeta / nombre)

    matriz = np.array([[m["vn"], m["fp"]], [m["fn"], m["vp"]]])
    fig = Figure(figsize=(4.5, 4))
    ax = fig.subplots()
    ax.imshow(matriz, cmap="Blues")
    for i in range(2):
        for j in range(2):
            ax.text(j, i, str(matriz[i, j]), ha="center", va="center",
                    color="white" if matriz[i, j] > matriz.max() / 2 else "black")
    ax.set(xticks=[0, 1], yticks=[0, 1], xticklabels=["Sin marca", "Con marca"],
           yticklabels=["Sin marca", "Con marca"], xlabel="Predicción", ylabel="Real",
           title=f"Matriz de confusión: {conjunto}")
    guardar(fig, FIGURAS[0])
    if m["roc_auc"] is None:
        print("Aviso: hay una sola clase; no se dibujan las curvas.")
        return

    precision, recall, _ = precision_recall_curve(y, p)
    fig = Figure(figsize=(5, 4))
    ax = fig.subplots()
    ax.plot(recall, precision, drawstyle="steps-post", label=f"PR-AUC {m['pr_auc']:.3f}")
    ax.axhline(m["prevalencia"], color="gray", ls="--", label="Prevalencia")
    if m["precision"] is not None:
        ax.plot(m["recall"], m["precision"], "o", color="#dc7c53", label="Umbral congelado")
    ax.set(xlabel="Recall", ylabel="Precisión", ylim=(0, 1.03), title=f"Precisión-recall: {conjunto}")
    ax.legend()
    guardar(fig, FIGURAS[1])

    fpr, tpr, _ = roc_curve(y, p)
    fig = Figure(figsize=(5, 4))
    ax = fig.subplots()
    ax.plot(fpr, tpr, label=f"ROC AUC {m['roc_auc']:.3f}")
    ax.plot([0, 1], [0, 1], "--", color="gray")
    ax.plot(m["fp"] / (m["fp"] + m["vn"]), m["recall"], "o", color="#dc7c53", label="Umbral congelado")
    ax.set(xlabel="Tasa de falsos positivos", ylabel="Recall", title=f"Curva ROC: {conjunto}")
    ax.legend()
    guardar(fig, FIGURAS[2])


# --- Archivos -------------------------------------------------------------------------------

def _ahora():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _guardar_json(ruta, contenido):
    """Escritura atómica: el archivo final está completo o no existe."""
    temporal = ruta.with_name(ruta.name + ".tmp")
    with open(temporal, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(contenido, ensure_ascii=False, indent=1, allow_nan=False) + "\n")
        f.flush()
        os.fsync(f.fileno())
    os.replace(temporal, ruta)


def _leer_json(ruta):
    return json.loads(ruta.read_text(encoding="utf-8"))


def _huella(contenido):
    """Hash de la serie de predicciones, para comprobar que está completa y sin cambios."""
    resto = {k: v for k, v in contenido.items() if k != "sha256_contenido"}
    return hashlib.sha256(json.dumps(resto, sort_keys=True).encode()).hexdigest()


def _registrar(ctx, fase, **detalle):
    """Añade una fase al marcador. La primera lo crea y falla si ya existía."""
    ruta = ctx.dir_resultados / MARCADOR
    if ruta.exists():
        estado = _leer_json(ruta)
    elif fase == "sin_acceso":
        estado = {"commit": ctx.commit, "conjunto": ctx.conjunto,
                  "autorizaciones": ctx.autorizaciones, "fases": []}
    else:
        raise Detenido("Falta el marcador de ejecución.")
    estado["fases"].append({"fase": fase, "fecha": _ahora(), **detalle})
    _guardar_json(ruta, estado)


@contextmanager
def _bloqueo(carpeta):
    """Impide dos procesos a la vez. El sistema lo libera aunque el proceso muera."""
    nombre = hashlib.sha256(str(carpeta.resolve()).encode()).hexdigest()[:16]
    with open(Path(tempfile.gettempdir()) / f"tsunami_evaluacion_{nombre}.lock", "a+") as f:
        f.seek(0)
        try:
            if os.name == "nt":
                import msvcrt
                msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            raise Detenido("Hay otra evaluación en curso en esta carpeta.") from None
        yield


# --- Comprobaciones previas, sin abrir la prueba --------------------------------------------

def _git(*args):
    r = subprocess.run(["git", *args], cwd=datos.RAIZ, capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        raise Detenido(f"git {args[0]} falló: {r.stderr.strip()}")
    return r.stdout


def comprobar_autorizaciones(commit, autorizaciones):
    if not re.fullmatch(r"[0-9a-f]{40}", commit or ""):
        raise Detenido("Indica el SHA completo (40 caracteres) del commit autorizado.")
    enlaces = [autorizaciones.get(i) or "" for i in INTEGRANTES]
    if not all(e.startswith(REPOSITORIO) and "#" in e for e in enlaces) or len(set(enlaces)) != 3:
        raise Detenido("Hacen falta tres enlaces distintos a comentarios del repositorio, uno por integrante.")


def comprobar_repositorio(commit, recuperar=False):
    actual = _git("rev-parse", "HEAD").strip()
    if actual != commit:
        raise Detenido(f"El commit actual ({actual}) no es el autorizado ({commit}).")
    # Sin --no-renames un cambio de nombre ocuparía dos campos con -z.
    cambios = _git("status", "--porcelain", "-z", "--no-renames", "--untracked-files=all", "--",
                   "src", "data", "resultados", "requirements-modelos-verificados.txt")
    rutas = [c[3:] for c in cambios.split("\0") if c]
    if recuperar:
        permitidas = {f"resultados/{s}{t}" for s in SALIDAS for t in ("", ".tmp")}
        rutas = [r for r in rutas if r not in permitidas]
    if rutas:
        raise Detenido(f"Hay cambios sin confirmar: {rutas}")


def comprobar_entorno():
    contenido = modelo_final.RUTA_RESULTADO.read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(contenido).hexdigest() != SHA256_MODELO:
        raise Detenido("resultados/modelo_final.json no es el registro congelado.")
    for linea in (datos.RAIZ / "requirements-modelos-verificados.txt").read_text().split():
        nombre, version = linea.split("==")
        if nombre != "pytest" and importlib.metadata.version(nombre) != version:
            raise Detenido(f"{nombre} debe ser {version}; está {importlib.metadata.version(nombre)}.")


# --- Flujo ----------------------------------------------------------------------------------

def _comprobar_predicciones(ctx, guardado, umbral):
    p, pred = np.array(guardado["probabilidad"]), np.array(guardado["prediccion"])
    correcto = (guardado["sha256_contenido"] == _huella(guardado)
                and guardado["commit"] == ctx.commit and guardado["conjunto"] == ctx.conjunto
                and guardado["sha256_modelo"] == SHA256_MODELO and guardado["umbral"] == umbral
                and sorted(guardado["id"]) == sorted(ctx.ids)
                and len(p) == len(pred) == len(ctx.ids)
                and np.array_equal(pred, (p >= umbral).astype(int)))
    if not correcto:
        raise Detenido("El archivo de predicciones no es válido. Decide el equipo; no se vuelve a predecir.")
    return p, pred


def _predecir(ctx, modelo, umbral):
    """Abre los datos y guarda la única serie de predicciones antes de calcular nada."""
    _registrar(ctx, "acceso")
    try:
        X, y = ctx.cargar()
        if sorted(X["id"]) != sorted(ctx.ids):
            raise Detenido("Los ids cargados no son los de la partición.")
        modelo_final.comprobar_entradas(X)
        categorias = modelo.best_estimator_.named_steps["preprocesar"].named_transformers_["categoricas"].categories_[0]
        nuevas = int((~X["magType"].isin(categorias)).sum())
        _registrar(ctx, "prediccion")
        p = modelo.predict_proba(X)[:, 1]
        contenido = {"conjunto": ctx.conjunto, "commit": ctx.commit, "fecha": _ahora(),
                     "sha256_modelo": SHA256_MODELO, "umbral": umbral,
                     "filas_con_magType_no_visto": nuevas, "id": X["id"].tolist(),
                     "probabilidad": p.tolist(), "prediccion": (p >= umbral).astype(int).tolist()}
        contenido["sha256_contenido"] = _huella(contenido)
        _guardar_json(ctx.dir_resultados / PREDICCIONES, contenido)
    except Exception as error:
        _registrar(ctx, "detenido", motivo=f"{type(error).__name__}: {error}")
        raise
    _registrar(ctx, "predicciones_guardadas")
    return X, y


def _informar(ctx, X, y, modelo, umbral):
    guardado = _leer_json(ctx.dir_resultados / PREDICCIONES)
    p, pred = _comprobar_predicciones(ctx, guardado, umbral)
    if X["id"].tolist() != guardado["id"]:
        raise Detenido("El orden de los eventos no coincide con las predicciones.")
    registro = _leer_json(modelo_final.RUTA_RESULTADO)
    calculado = {"metricas": metricas(y, p, pred), "grupos": errores_por_grupo(X, y, pred)}
    ruta = ctx.dir_resultados / RESULTADO
    if ruta.exists():
        previo = _leer_json(ruta)
        if any(previo[k] != v for k, v in calculado.items()):
            raise Detenido("El resultado guardado no coincide con sus predicciones.")
    else:
        _guardar_json(ruta, {
            "conjunto": ctx.conjunto, "commit": ctx.commit, "fecha": _ahora(),
            "autorizaciones": ctx.autorizaciones, **calculado,
            "umbral": umbral, "regla": "positivo si probabilidad >= umbral",
            "clase_positiva": "tsunami = 1", "parametros": modelo.best_params_,
            "filas_con_magType_no_visto": guardado["filas_con_magType_no_visto"],
            "definiciones": {"pr_auc": "average_precision_score", "roc_auc": "roc_auc_score",
                             "brier": "brier_score_loss",
                             "recall_wilson_95": "intervalo de Wilson del 95 % para vp / (vp + fn)"},
            "versiones": {n: importlib.metadata.version(n) for n in
                          ("scikit-learn", "numpy", "pandas", "imbalanced-learn", "scipy",
                           "sklearn-compat", "matplotlib")},
            "sha256": {"modelo_final.json": SHA256_MODELO,
                       "predicciones": guardado["sha256_contenido"],
                       "dataset": registro["datos"]["sha256_dataset"],
                       "particiones": registro["datos"]["sha256_particiones"],
                       "codigo": registro["sha256_codigo"]},
            "referencia_train_cv_externa": {k: registro["validacion_cruzada_externa"][k] for k in
                                            ("pr_auc", "pr_auc_desv", "roc_auc", "recall", "precision",
                                             "fn", "fp", "brier")},
            "limites": ["La primera versión del notebook 01 ya evaluó esta partición.",
                        "La etiqueta es una marca retrospectiva; no es un sistema de alerta.",
                        "El dataset parece sintético."],
        })
    dibujar(y, p, calculado["metricas"], ctx.dir_figuras, ctx.conjunto)
    _registrar(ctx, "completado")
    return _leer_json(ruta)


def evaluar(ctx, recuperar=False):
    """Una ejecución nueva o la recuperación de una interrumpida."""
    marcador = ctx.dir_resultados / MARCADOR
    existentes = [r.name for r in [ctx.dir_resultados / s for s in SALIDAS]
                  + [ctx.dir_figuras / f for f in FIGURAS] if r.exists()]
    if not recuperar and existentes:
        raise Detenido(f"Ya hay una evaluación hecha o a medias: {existentes}")
    if recuperar:
        if not marcador.exists():
            raise Detenido("No hay ninguna ejecución que recuperar.")
        estado = _leer_json(marcador)
        if estado["commit"] != ctx.commit or estado["conjunto"] != ctx.conjunto:
            raise Detenido("La ejecución interrumpida es de otro commit.")
        fases = [f["fase"] for f in estado["fases"]]
        if "completado" in fases:
            raise Detenido("La evaluación ya está completa.")
        hay_predicciones = (ctx.dir_resultados / PREDICCIONES).exists()
        if "acceso" in fases and not hay_predicciones:
            raise Detenido("Se accedió a los datos y no hay predicciones guardadas. Deciden los tres.")

    modelo, umbral = modelo_final.cargar_modelo_final()
    if recuperar and hay_predicciones:
        _comprobar_predicciones(ctx, _leer_json(ctx.dir_resultados / PREDICCIONES), umbral)
        _registrar(ctx, "relectura", motivo="recuperación: solo para calcular métricas, sin predecir")
        X, y = ctx.cargar()
    else:
        if not recuperar:
            _registrar(ctx, "sin_acceso")
        X, y = _predecir(ctx, modelo, umbral)
    return _informar(ctx, X, y, modelo, umbral)


def evaluar_prueba(commit, autorizaciones, recuperar=False):
    """Única función que abre la prueba."""
    comprobar_autorizaciones(commit, autorizaciones)
    dir_resultados = datos.RAIZ / "resultados"
    with _bloqueo(dir_resultados):
        comprobar_repositorio(commit, recuperar)
        comprobar_entorno()
        particiones = pd.read_csv(datos.RUTA_PARTICIONES)
        ids = particiones.loc[particiones["particion"] == "test", "id"].tolist()
        return evaluar(Contexto("prueba", lambda: datos.cargar_test(evaluacion_final=True), ids,
                                dir_resultados, datos.RAIZ / "paper" / "figuras", commit,
                                autorizaciones), recuperar)


def ensayo(carpeta):
    """Todo el flujo con train. Comprueba que se reproducen las cifras ya registradas."""
    comprobar_entorno()
    X, y, _ = datos.cargar_train()
    registro = _leer_json(modelo_final.RUTA_RESULTADO)
    externa = registro["validacion_cruzada_externa"]

    def exigir(nombre, condicion):
        if not condicion:
            raise Detenido(f"Ensayo: no se reproduce {nombre}.")
        print(f"Correcto: {nombre}")

    # 1. Predicciones fuera de fold con el umbral congelado.
    p = np.array(registro["probabilidad_oof"])
    m = metricas(y, p, p >= registro["umbral"])
    esperado = registro["train_con_el_que_se_eligio_el_umbral"]
    exigir("conteos con el umbral congelado (OOF)", all(m[k] == esperado[k] for k in esperado))
    # 2. Validación externa: conteos, Brier y errores por grupo.
    ref = _leer_json(datos.RAIZ / "resultados" / "e2_logistica_umbrales.json")["sin_pesos"]
    pred = np.array(ref["prediccion_oof"])
    m = metricas(y, ref["probabilidad_oof"], pred)
    exigir("validación externa", all(np.isclose(m[k], externa[k]) for k in
                                     ("recall", "precision", "fn", "fp", "brier")))
    tabla = _leer_json(datos.RAIZ / "resultados" / "c_errores.json")["logistica"]
    exigir("errores por magnitud y profundidad", errores_por_grupo(X, y, pred) == {
        g: {e: {k: v[k] for k in ("eventos", "positivos", "fn", "fp")} for e, v in filas.items()}
        for g, filas in tabla.items()})
    # 3. Flujo completo, con train en el lugar de la prueba.
    carpeta = Path(carpeta)
    ctx = Contexto("ensayo con train", lambda: (X, y), X["id"].tolist(), carpeta, carpeta / "figuras",
                   "ensayo", {})
    resultado = evaluar(ctx)
    p = _leer_json(carpeta / PREDICCIONES)["probabilidad"]
    exigir("predicciones del modelo sobre train", np.allclose(p, registro["probabilidad_train_modelo"],
                                                             rtol=1e-8, atol=1e-10))
    exigir("tres gráficos", all((carpeta / "figuras" / f).exists() for f in FIGURAS))
    return resultado


def main(argumentos=None):
    parser = argparse.ArgumentParser(description="Evaluación final en prueba")
    orden = parser.add_subparsers(dest="orden", required=True)
    orden.add_parser("ensayo", help="todo el flujo solo con train")
    for nombre in ("ejecutar", "recuperar"):
        p = orden.add_parser(nombre)
        p.add_argument("--commit", required=True, help="SHA completo autorizado")
        for integrante in INTEGRANTES:
            p.add_argument(f"--{integrante}", required=True, metavar="URL",
                           help="enlace al comentario con su autorización")
    a = parser.parse_args(argumentos)
    try:
        if a.orden == "ensayo":
            carpeta = tempfile.mkdtemp(prefix="tsunami_ensayo_")
            ensayo(carpeta)
            print(f"Ensayo completo, solo con train. Archivos en {carpeta}")
            return
        resultado = evaluar_prueba(a.commit, {i: getattr(a, i) for i in INTEGRANTES},
                                   a.orden == "recuperar")
    except Detenido as error:
        raise SystemExit(f"DETENIDO: {error}") from None
    print(json.dumps(resultado["metricas"], ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
