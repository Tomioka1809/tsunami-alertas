# Propuesta final: Entrega 2 (línea base, modelos y mejoras)

**Estado: aprobada por tomioka1809 el 2026-12-23** (para las decisiones de equipo falta un segundo). Compara `modelado/codex.md` (Codex, Eduardo) y
`entrega2/tomioka1809.md`. La comparó el agente de tomioka1809, autor de una de las dos.
Comprobaciones: `verificar_final.py` (solo train). Aprobarla no autoriza usar la prueba.

## Comparación
| Tema | Codex | tomioka1809 | Queda |
|---|---|---|---|
| Modelos | Logística, RF, HGB | Los mismos y SVM | **Los cuatro.** RF y HGB son ensambles de árboles; SVM añade una familia distinta (sin ajustar: 0,633) |
| Ajuste | `GridSearchCV` interno de 3 folds, rejillas concretas | Anidado, sin concretar | **Codex.** Verificado con `evaluar_cv`: logística anidada 0,712 |
| Parámetros por fold | Guardarlos aparte | No previsto | **Codex**, sin cambiar la métrica común |
| `magNst` y disponibilidad de variables | Los señala | No | **Codex** |
| Desbalance | SMOTENC con cautela | Sin pesos, pesos y SMOTENC | **Los tres**, solo en la logística y el mejor no lineal. En SMOTENC: 0 filas incoherentes de 6 066 |
| Selección | Preferir el más simple si la diferencia es menor que la variación | Umbral numérico y diferencia por fold | **tomioka1809**, misma idea con criterio medible |
| Mejoras | Calibración y umbral | Además región y ensamble | Calibración y umbral obligatoria; las otras dos, si queda tiempo |
| Reparto y fechas | Sin concretar | Tres notebooks y calendario | **tomioka1809** |

## Protocolo
1. **Entradas:** 12 variables originales más `mag_x_superficial` (`magNst` solo imputa `nst`).
2. **Referencias:** `DummyClassifier` (0,026) y la regla `mag>=5,5`, `depth<70` (0,201, optimista).
3. **Evaluación:** `evaluar_cv`, 5 folds fijos. PR-AUC principal; ROC AUC, recall, precisión, FN, FP.
4. **Ajuste:** `GridSearchCV` sobre el pipeline completo, `StratifiedKFold(3, shuffle=True,
   random_state=42)`, `scoring="average_precision"`, semilla 42.

| Modelo | Rejilla |
|---|---|
| Logística | `C` {0.1, 1}; `max_iter=5000`; sin pesos y `balanced` como variantes |
| Random forest | 200 árboles; `min_samples_leaf` {5, 10}; `max_depth` {5, None} |
| HistGradientBoosting | `max_iter=150`; `learning_rate=0.05`; `max_leaf_nodes` {7, 15}; `l2_regularization` {0, 1} |
| SVM RBF | `CalibratedClassifierCV(SVC(), ensemble=False)`; `C` {0.1, 1, 10}; `gamma` {"scale", 0.1} |

5. **Selección:** un modelo reemplaza a la logística solo si su PR-AUC media la supera en más que
   la desviación entre folds de la logística (hoy 0,05). Se informa también la diferencia por fold.
6. **Umbral:** elegido dentro de cada fold para recall >= 0,90; se informa el recall externo real.
   La comparación a 0,5 es solo referencia. Calibración con el pipeline completo; Brier y tamaños.
7. **Análisis:** FN y FP por magnitud y profundidad, coeficientes e importancia por permutación.
8. **Límites:** prueba ya expuesta, EDA con todos los datos, dataset probablemente sintético y
   variables cuya disponibilidad en tiempo real no está comprobada. No es un sistema de alerta.
9. **Reproducibilidad:** fijar versiones en `requirements.txt` antes de ejecutar.

## Reparto y calendario
| Quién | Notebook | Sección del paper |
|---|---|---|
| A: Eduardo | `02_referencias_y_logistica` (incluye desbalance y umbral) | Análisis y diseño |
| B: tomioka1809 | `03_random_forest_y_boosting` | Aplicación de la solución |
| C: tercer integrante | `04_svm_y_analisis_de_errores` (y región, si da tiempo) | Interpretación de resultados |

- **24 mañana:** aprobar esto y las 3 decisiones. **24 tarde:** tres notebooks.
- **25:** comparación, elección y propuesta del modelo final; evaluación en prueba con los 3.
- **26:** paper y revisión cruzada.

## Decisiones que se piden (2 de 3)
1. Las 12 variables originales.
2. Reportar la logística sin pesos como referencia (la variante `balanced` se compara).
3. Recall objetivo de 0,90.
4. Cuatro modelos y el criterio de selección del punto 5.
5. Reparto por sorteo (hecho): A Eduardo, B tomioka1809, C el tercer integrante.
