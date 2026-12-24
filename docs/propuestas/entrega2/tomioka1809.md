# Propuesta: Entrega 2, línea base, modelos y mejoras (tomioka1809)

Meta: línea base, al menos tres modelos evaluados, estrategia de desbalance, ajuste, primera
mejora y comparación. Evidencia: `tomioka1809.py` (solo train, 5 folds, sin ajustar).

## Punto de partida
| Modelo (sin ajustar) | PR-AUC, 12 originales | PR-AUC, reducido (3) |
|---|---|---|
| Regresión logística | **0,712 ± 0,052** | **0,728 ± 0,056** |
| Random forest | 0,702 ± 0,087 | 0,706 ± 0,075 |
| Hist gradient boosting | 0,693 ± 0,077 | 0,710 ± 0,065 |
| SVM RBF | 0,633 ± 0,077 | 0,634 ± 0,071 |
| KNN (50) | 0,629 ± 0,035 | 0,704 ± 0,064 |
| Árbol (prof. 4) | 0,590 ± 0,038 | 0,642 ± 0,072 |

Ningún modelo supera a la logística. El paper no debe prometer un ganador: debe mostrar cuánto
aporta cada uno y por qué el techo parece venir de los datos.

## Plan
| # | Cambio | Detalle y motivo | Impacto | Costo | Prioridad |
|---|---|---|---|---|---|
| 1 | Referencias | Sin variables (0,026) y regla `mag>=5,5`, `depth<70` (0,201). La regla usa cortes vistos en todos los datos: es optimista | Muestra cuánto aporta aprender | Hecho | 1 |
| 2 | Tres modelos más la logística | Logística (interpretable), random forest, gradient boosting y SVM. KNN y árbol solo en una tabla breve | Cubre el requisito con familias distintas | Bajo | 1 |
| 3 | Ajuste anidado | Rejillas pequeñas elegidas dentro de cada fold externo. Árboles: profundidad y mínimo por hoja; boosting: además tasa e iteraciones; SVM: `C` y `gamma`; logística: `C` | Estimación sin optimismo | Medio | 1 |
| 4 | Desbalance | Comparar sin pesos, `class_weight` y SMOTENC, por PR-AUC y Brier; umbral elegido dentro de cada fold con recall >= 0,90 | Requisito explícito | Medio | 1 |
| 5 | Comparación por fold | Además de media y desviación, diferencia contra la logística en cada uno de los 5 folds | Los folds son iguales para todos: compara mejor que medias sueltas | Bajo | 1 |
| 6 | Mejora 1: decisión de alerta | Calibración, curva de umbrales y costo relativo de FN y FP | Es lo que más cambia el uso real; alimenta impacto social | Bajo | 1 |
| 7 | Mejora 2: validación por región | Análisis extra con grupos por celdas de latitud y longitud; no reemplaza los folds fijos | Lo sugiere el enunciado; mide si depende de la zona | Bajo | 2 |
| 8 | Mejora 3: ensamble | Promedio de logística y boosting; se adopta solo si gana en al menos 4 de 5 folds | Probable empate, barato de probar | Bajo | 3 |
| 9 | Interpretación | Coeficientes, importancia por permutación y análisis de FN y FP (incluidos los 10 FP profundos) | Entrega 3 y rúbrica | Bajo | 2 |

**Criterio de selección, fijado antes de ajustar:** un modelo reemplaza a la logística solo si su
PR-AUC media la supera en más que la desviación entre folds de la logística. Si no, gana la
logística por simplicidad. La prueba se evalúa después, una sola vez, con aprobación de los 3.

## Reparto y calendario
| Quién | Notebook | Sección del paper |
|---|---|---|
| Persona A | `02_logistica_y_referencias` y desbalance | Análisis y diseño |
| Persona B | `03_random_forest_y_boosting` | Aplicación de la solución |
| Persona C | `04_svm_y_validacion_por_region` | Interpretación de resultados |

- **24 mañana:** cerrar las 3 decisiones pendientes y esta propuesta. **24 tarde:** modelos ajustados.
- **25:** comparación, mejoras, elección del modelo y evaluación en prueba.
- **26:** paper y revisión cruzada.

## Qué no haría y por qué
- Redes neuronales o rejillas grandes: 167 positivos y diferencias menores que la variación entre folds.
- Enriquecer con fuentes externas: el dataset parece sintético y `place` no corresponde a las coordenadas.
- Derivadas de fecha o *target encoding*: no hay señal (notebook 01).
