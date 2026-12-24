# Auditoría del notebook 01 (2026-12-23)

Alcance: `docs/propuestas/auditoria/final.md`. Números: `resultados/auditoria_*.json`, que se
regeneran con `PYTHONPATH=src python -m tsunami.auditoria`. Solo usan train.

## Hallazgos y qué se hizo
| # | Hallazgo | Corrección |
|---|---|---|
| 1 | La prueba se evaluaba en 3 celdas y el texto decía "una sola vez" | Se quitaron las tres; se declara la exposición histórica |
| 2 | El modelo usaba 3 columnas derivadas de 2 variables; el docente pide 7 u 8 como mínimo | Propuesta de 12 variables originales al clasificador, más `magNst` como entrada de imputación; inventario en la sección 3.5 |
| 3 | La variante ponderada muestra descalibración en este experimento (media 0,099 frente a 0,026; Brier 0,044 frente a 0,013) | Calibración del pipeline completo y umbral en cada fold; propuesta pendiente: sin pesos |
| 4 | El umbral 0,5 no respondía a ningún criterio | Objetivo interno de recall >= 0,90; la variante sin pesos obtuvo 0,898 fuera de fold |
| 5 | SMOTE no admite la variable categórica del conjunto ampliado | SMOTENC |
| 6 | Sin líneas base informativas | Añadidas una derivada sola y, en `resultados/`, la regla simple |
| 7 | El EDA usó los 8 000 eventos | No se rehace; queda como limitación |

## Comparación (regresión logística ponderada, umbral 0,5, 5 folds)
| Conjunto | PR-AUC | ROC AUC |
|---|---|---|
| Línea base | 0,026 | 0,500 |
| Regla `mag>=5,5` y `depth<70` (cortes vistos en todo el dataset) | 0,201 | 0,947 |
| `mag_x_superficial` | 0,738 | 0,987 |
| Reducido (3) | 0,733 | 0,987 |
| 12 originales | 0,709 | 0,985 |
| 13 originales | 0,708 | 0,984 |

En esta comparación las 12 variables no mejoran el desempeño. Su adopción está pendiente de decisión del equipo; el requisito comunicado es usar al menos 7 u 8 variables originales. `magNst` es una entrada adicional para imputar `nst`.

## Pendiente
- Decidir en equipo (2 de 3): conjunto de 12 variables, modelo sin pesos y recall mínimo de 0,90.
- 10 falsos positivos con 70 km o más: probar una variable o un modelo que lo corrija.
- Disponibilidad en tiempo real de las variables de calidad.
- Evaluación final en prueba: requiere a los 3.

## Corrección a la propuesta de tomioka1809
Decía que su script usaba solo train, pero una línea leía el dataset completo para listar el
positivo fuera de la zona. Los experimentos de esta auditoría no lo hacen.

## Revisión independiente posterior

La calibración incluye ahora el pipeline completo en sus folds internos. El notebook usa `tsunami.evaluacion.evaluar_cv` y guarda sus comparaciones, incluida SMOTENC, en `resultados/notebook_*.json`; PR-AUC es la media de los folds. Se eliminaron las salidas anteriores del notebook para evitar confundirlas con resultados de las celdas modificadas. El objetivo de recall y la selección del conjunto y ponderación siguen pendientes de aprobación del equipo. La disponibilidad temporal de las variables de calidad y de `magNst` requiere comprobación.
