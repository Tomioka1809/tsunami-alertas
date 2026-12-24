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
- La SVM se recalibró dentro del pipeline. Las celdas de interpretación con cifras anteriores se retiraron para evitar presentar conclusiones obsoletas; los JSON y los resultados impresos son la referencia actual.
- El boosting cambió de 0,6787 en el registro anterior (scikit-learn 1.10.0) a 0,6952 en el entorno común (1.7.1), sin que ello determine por sí solo la causa. Las versiones se documentan; falta verificar la instalación limpia del archivo de dependencias.
- Las variables de calidad y `magNst` necesitan verificación de disponibilidad temporal; el dataset parece sintético. La prueba ya estuvo expuesta históricamente y no se usó en esta ejecución. La evaluación final sobre prueba requiere aprobación de los tres integrantes.
- Esta rama reúne el código, notebooks y resultados para revisión; no integra los cambios de paper de las ramas originales ni sustituye la revisión cruzada y aprobación de merge.
