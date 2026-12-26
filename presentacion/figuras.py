"""Figuras de la exposición, con letra legible a 4:3. Solo usa train y resultados ya guardados.

Uso, desde la raíz del repositorio: PYTHONPATH=src python presentacion/figuras.py
"""
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from tsunami.datos import RAIZ, cargar_train

SALIDA = RAIZ / "presentacion" / "images"
VINO, AMBAR, AZUL, GRIS, TINTA = "#A0324B", "#C88C28", "#2a78d6", "#b9bdc2", "#3c4043"
CM = 1 / 2.54
plt.rcParams.update({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": "#9aa0a6", "axes.labelcolor": TINTA, "text.color": TINTA,
                     "xtick.color": TINTA, "ytick.color": TINTA, "legend.frameon": False})


def leer(nombre):
    return json.loads((RAIZ / "resultados" / f"{nombre}.json").read_text(encoding="utf-8"))


def coma(x, n=3):
    return f"{x:.{n}f}".replace(".", ",")


def guardar(fig, nombre):
    fig.savefig(SALIDA / nombre, dpi=300, metadata={"CreationDate": None})
    plt.close(fig)


def magnitud():
    clases = leer("eda_paper")["por_clase"]
    fig, ax = plt.subplots(figsize=(5.9 * CM, 4.5 * CM), layout="constrained")
    for clave, etiqueta, color in [("0", "Sin marca", GRIS), ("1", "Con marca", VINO)]:
        h = clases[clave]["magnitud"]
        ax.stairs(h["alturas"], h["bordes"], fill=True, color=color, alpha=.75, label=etiqueta)
    ax.set(xlabel="Magnitud", ylabel="Densidad por clase")
    ax.set_yticks([0, .5, 1, 1.5], [coma(t, 1) for t in (0, .5, 1, 1.5)])
    ax.legend(fontsize=8)
    guardar(fig, "eda_magnitud.pdf")


def comparacion():
    filas = [("Prevalencia", "e2_dummy"), ("Regla exploratoria", "e2_regla"), ("SVM calibrada", "c_svm_rbf"),
             ("Gradient boosting", "b_hist_gradient_boosting"), ("Bosque aleatorio", "b_random_forest"),
             ("Regresión logística", "e2_logistica_sin_pesos")]
    r = [leer(a) for _, a in filas]
    media, desv = [x["pr_auc"] for x in r], [x["pr_auc_desv"] for x in r]
    fig, ax = plt.subplots(figsize=(11 * CM, 4.6 * CM), layout="constrained")
    ax.barh([n for n, _ in filas], media, height=.6, color=[GRIS] * 5 + [VINO],
            xerr=desv, error_kw={"ecolor": TINTA, "elinewidth": .9, "capsize": 2.5})
    for i, (m, d) in enumerate(zip(media, desv)):
        dentro = m > .5  # dentro de la barra, para no chocar con la línea del criterio
        ax.text(.015 if dentro else m + d + .015, i, coma(m), va="center",
                color="white" if i == 5 else TINTA, fontweight="bold" if i == 5 else None)
    limite = media[-1] + desv[-1]
    ax.axvline(limite, color=AMBAR, ls="--", lw=1.2)
    ax.text(limite + .012, .0, f"Para reemplazarla:\nmás de {coma(limite)}", va="center", fontsize=7.5)
    ax.set(xlim=(0, 1), xlabel="PR-AUC media ± desviación entre folds")
    ax.set_xticks([0, .2, .4, .6, .8, 1], [coma(t, 1) for t in (0, .2, .4, .6, .8, 1)])
    ax.tick_params(axis="y", length=0)
    guardar(fig, "comparacion.pdf")


def errores():
    X, y, _ = cargar_train()
    pred, real = np.asarray(leer("e2_logistica_umbrales")["sin_pesos"]["prediccion_oof"]), y.to_numpy()
    grupos = [("Negativo", (real == 0) & (pred == 0), GRIS, 2, "o"),
              ("Falsa alarma", (real == 0) & (pred == 1), AMBAR, 9, "^"),
              ("Detectado", (real == 1) & (pred == 1), AZUL, 9, "o"),
              ("Omisión", (real == 1) & (pred == 0), VINO, 22, "X")]
    fig, ax = plt.subplots(figsize=(6.6 * CM, 5.9 * CM), layout="constrained")
    for nombre, m, color, tam, marca in grupos:
        n = f"{m.sum():,}".replace(",", " ")
        ax.scatter(X.mag[m], X.depth[m] + 1, s=tam, c=color, marker=marca, linewidths=0,
                   label=f"{nombre} ({n})", rasterized=True)
    ax.axhline(71, color=TINTA, ls="--", lw=.7)
    ax.set_yscale("log")
    ax.invert_yaxis()
    ax.set_yticks([1, 11, 71, 701], ["0", "10", "70", "700"])
    ax.minorticks_off()
    ax.set(xlabel="Magnitud", ylabel="Profundidad (km)")
    fig.legend(loc="outside upper center", ncols=2, fontsize=7, handletextpad=.1, columnspacing=.8, markerscale=1.2)
    guardar(fig, "errores.pdf")


if __name__ == "__main__":
    magnitud()
    comparacion()
    errores()
    print("Figuras guardadas en", SALIDA.relative_to(RAIZ))
