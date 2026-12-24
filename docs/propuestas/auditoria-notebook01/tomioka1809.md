# Propuesta: auditoría del notebook 01 (tomioka1809)

Verificación: `PYTHONPATH=src python docs/propuestas/auditoria-notebook01/tomioka1809.py`
(solo usa train). No se encontraron errores de ejecución: el notebook corre completo.

| # | Hallazgo y cambio | Evidencia | Impacto | Costo | Prioridad |
|---|---|---|---|---|---|
| 1 | **El conjunto de prueba se usa 3 veces** y los textos dicen que una. Quitar las evaluaciones de prueba de 3.4 y 3.6, mover la de 3.5 a la evaluación final y corregir los textos | Celdas 78, 88 y 93 usan `y_test`; las celdas 66 y 88 afirman "una sola vez"; 94 y 95 citan resultados de prueba | Alto: invalida la afirmación central de rigor | Bajo | 1 |
| 2 | **Las probabilidades no son probabilidades** con `class_weight='balanced'`. Calibrar (o no ponderar) y elegir el umbral con predicciones fuera de fold | Media predicha 0,106 frente a 0,026 real. Entre 0,5 y 0,7 solo el 3,0 % está marcado; sin pesos, 59 % | Alto para "uso responsable" de las alertas | Medio | 1 |
| 3 | **Una sola variable iguala al modelo elegido:** `mag_x_superficial`. Añadirla a la comparación y reportarla | PR-AUC 0,738 (1 variable) frente a 0,733 (3 variables); ROC 0,987 en ambos | Alto: por la regla del modelo más simple cambia la conclusión | Bajo | 1 |
| 4 | **Faltan líneas base informativas.** Añadir la regla `mag >= 5,5 y depth < 70` | La regla: recall 1,00 y precisión 0,20 en train | Medio: dice cuánto aporta aprender un modelo | Bajo | 2 |
| 5 | **Los modelos de la Entrega 2 probablemente no superen a la regresión logística** con `mag` y `depth`. Planear el paper alrededor de eso, no de buscar un ganador | Sin ajustar, PR-AUC: HGB 0,721; KNN 0,702; RF 0,700; árbol 0,515; SVM 0,503. Falta probarlos ajustados y con todas las variables | Alto para el enfoque | Medio | 1 |
| 6 | **Comparar modelos a umbral 0,5 engaña.** Comparar por PR-AUC y fijar el umbral por un criterio común (p. ej. recall >= 0,90) | Recall a 0,5: de 0,13 (SVM) a 0,98 (árbol) según cómo se pondera | Alto | Bajo | 1 |
| 7 | **Decisiones del EDA tomadas con los 8 000 datos**, incluida la prueba. Declararlo como limitación (no rehacer el EDA) | Celdas 18, 26, 28, 30 y 39 usan `data` completo | Medio: optimismo en la evaluación final | Bajo | 2 |
| 8 | **El notebook duplica la partición y la evaluación.** Que la sección 3.5 use `tsunami.datos` y `tsunami.evaluacion` | Celdas 65 y 84; `tests/test_base.py` confirma que dan lo mismo | Medio: una sola fuente para los números del paper | Medio | 2 |
| 9 | Repetir la validación cruzada (varias semillas) solo para informar la variabilidad | Desviación de PR-AUC 0,059 entre folds, mayor que las diferencias entre modelos | Medio | Bajo | 3 |
| 10 | El análisis de impacto social, económico y ambiental que pide la rúbrica casi no está | El notebook solo comenta el costo de los errores (celda 87) | Alto en la nota; va en el paper | Medio | 2 |

## Qué no haría y por qué
- No añadir fecha, `place` ni *target encoding*: no hay señal (celdas 36, 39, 69 y 78).
- No insistir con SMOTE: empata con `class_weight` (0,733) y tampoco calibra.
- No eliminar la sección 3.4: es parte de la guía del curso; basta con no evaluarla en prueba.
