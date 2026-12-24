# Comparación actualizada de modelos (entrenamiento)

Las tres ramas se ejecutaron en una copia integrada, sin evaluar prueba: `02_referencias_y_logistica.ipynb`, `03_random_forest_y_boosting.ipynb` y `04_svm_y_analisis_de_errores.ipynb`. Se usó Python 3.13, scikit-learn 1.7.1 y las versiones de `requirements-modelos-verificados.txt`. La calibración SVM envuelve ahora el pipeline completo; se usa validación interna estratificada de 3 folds para selección de umbral y ajuste, con semilla 42, dentro de los cinco folds externos fijos. La ejecución se hizo con un proceso por búsqueda (`n_jobs=1`). Resultados: `resultados/e2_*.json`, `b_*.json` y `c_*.json`.

| Modelo sin pesos | PR-AUC media | Desviación | ROC AUC media |
|---|---:|---:|---:|
| Logística | 0,7116 | 0,0521 | 0,9856 |
| Random forest | 0,7101 | 0,0823 | 0,9825 |
| HistGradientBoosting | 0,6952 | 0,0863 | 0,984 |
| SVM calibrada | 0,6398 | 0,0755 | 0,9350 |

El criterio acordado pide que el modelo alternativo supere la logística en más que su desviación: umbral aproximado 0,7637. Ninguno lo alcanza; se propone conservar la logística sin pesos como candidata. La elección de modelo final requiere la revisión y aprobación humana correspondiente. Esta regla no es una prueba estadística.

| Modelo sin pesos | Recall externo con objetivo interno 0,90 | Precisión | FN | FP | Brier |
|---|---:|---:|---:|---:|---:|
| Logística | 0,9042 | 0,3932 | 16 | 233 | 0,0130 |
| Random forest | 0,8982 | 0,3676 | 17 | 258 | 0,0126 |
| SVM calibrada | 0,9042 | 0,0976 | 16 | 1396 | 0,0149 |

Los umbrales se eligen con predicciones internas sin utilizar el fold externo, por lo que el recall externo puede quedar por debajo de 0,90. Brier no demuestra por sí solo una calibración perfecta. La comparación con boosting para este umbral no se calculó, pues el protocolo pide profundizar en el mejor modelo no lineal, que aquí fue random forest.

Para desbalance, la logística obtuvo PR-AUC 0,7092 ponderada y 0,7207 con SMOTENC; RF obtuvo 0,685 y 0,603 respectivamente. La distancia de SMOTENC depende de la escala de las variables antes del remuestreo; no interpretar la pequeña diferencia de PR-AUC como demostración de superioridad. La referencia calibrada de logística emplea C=1 y no equivale a la búsqueda ajustada.

## Verificación y límites

- `python -m pytest -q -p no:cacheprovider`: 6 pruebas pasaron. Se ejecutaron todas las celdas de los tres notebooks como scripts en orden, usando `MPLBACKEND=Agg` y datos de entrenamiento; los gráficos no se mostraron en pantalla.
- La SVM se recalibró dentro del pipeline. Las celdas de interpretación con cifras anteriores se retiraron y la revisión cruzada las repuso con las cifras actuales.
- El boosting cambió de 0,6787 en el registro anterior (scikit-learn 1.10.0) a 0,6952 en el entorno común (1.7.1), sin que ello determine por sí solo la causa. Las versiones se documentan y la revisión cruzada verificó la instalación limpia.
- Las variables de calidad y `magNst` necesitan verificación de disponibilidad temporal; el dataset parece sintético. La prueba ya estuvo expuesta históricamente y no se usó en esta ejecución. La evaluación final sobre prueba requiere aprobación de los tres integrantes.
- Esta rama reúne el código, notebooks y resultados para revisión; no integra los cambios de paper de las ramas originales ni sustituye la revisión cruzada y aprobación de merge.

## Revisión cruzada (parte C, 2026-12-23)

Entorno nuevo con Python 3.13.7 y `requirements-modelos-verificados.txt`; solo entrenamiento.

**Comprobado**
- Los notebooks 01 a 04 corren de principio a fin en un kernel de Jupyter. Todos los `e2_*`, `b_*` y `c_*` se reproducen; solo cambian la fecha y direcciones de memoria en el texto del modelo.
- Las métricas coinciden al recalcularlas desde las predicciones guardadas, con los folds de `particiones.csv`. Ningún notebook del 02 al 04 llama a `cargar_test`.
- La calibración de la SVM envuelve el pipeline completo. Su PR-AUC no cambia porque la sigmoide no altera el orden.

**Corregido**
1. `calibracion_y_umbral` había pasado de 5 a 3 folds para todos, y el notebook 01 dejaba de reproducir `auditoria_calibracion.json` (calibrada: 15 FN y 241 FP pasaban a 18 y 248). Ahora `folds` es un parámetro: 5 por defecto (auditoría) y 3 explícito en los notebooks 02, 03 y 04. Ninguna cifra de esta comparación cambia.
2. Los notebooks 03 y 04 no tenían salidas y sus lecturas eran un texto genérico. Se guardan ejecutados (también el 02) y con lecturas actualizadas.

**Aclaración sobre las falsas alarmas de la SVM**

| Calibración | Umbral con 5 folds (FN / FP) | Umbral con 3 folds (FN / FP) |
|---|---:|---:|
| Anterior, solo el clasificador | 17 / 1110 | 16 / 1378 |
| Corregida, pipeline completo | 17 / 1120 | 16 / 1396 |
| Logística, como referencia | 17 / 225 | 16 / 233 |

El aumento de 1110 a 1396 se debe casi todo al número de folds del umbral, no a la calibración. La conclusión es la misma con 3 y con 5.

**Boosting:** supera a la logística en 4 de 5 folds por 0,013 o menos y pierde 0,116 en el primero; su media queda 0,016 por debajo. Sigue sin cumplir el criterio.

**Entorno (aprobado, ver `decisiones.md`):** scikit-learn 1.7.1. `requirements.txt` apunta ahora a `requirements-modelos-verificados.txt`, así que el CI usa el entorno de esta comparación.

| PR-AUC | 1.7.1 | 1.10.0 (PR 3 y 4) |
|---|---:|---:|
| Logística | 0,712 | 0,712 |
| Random forest | 0,710 | 0,710 |
| Random forest ponderado | 0,685 | 0,669 |
| HistGradientBoosting | 0,695 | 0,679 |
| SVM | 0,640 | 0,640 |

Luis pidió la versión con mejor resultado, y es la 1.7.1. Esa diferencia no demuestra que el modelo sea mejor: es menor que la variación entre folds y la conclusión es la misma con las dos. El motivo para fijarla es que todas las cifras de esta comparación se reprodujeron con ella.

**Pendiente:** la sección del paper del PR 4 usa 5 folds para el umbral y scikit-learn 1.10.0; debe actualizarse si se adopta esta comparación.

## Revisión de las lecturas del notebook 03 (tomioka1809)

Entorno limpio (Python 3.13, scikit-learn 1.7.1): 6 pruebas pasan y los notebooks 01 a 04 corren sin errores. Las cifras de las lecturas del notebook 03 coinciden con sus salidas.

Umbral con 3 y con 5 folds internos (FN / FP), sin pesos salvo que se indique:

| Modelo | 3 folds | 5 folds |
|---|---:|---:|
| Logística | 16 / 233 | 17 / 225 |
| Random forest | 17 / 258 | 17 / 238 |
| Random forest ponderado | 16 / 213 | 17 / 254 |

La logística da menos falsas alarmas que random forest sin pesos en ambos casos. La ventaja del ponderado sobre el de sin pesos solo aparece con 3 folds, y así se indica ahora en el notebook.

Al reejecutar el notebook 01 con 1.7.1, las métricas de `notebook_*.json` no cambian; los archivos versionados siguen diciendo 1.10.0 en el campo `sklearn`.
