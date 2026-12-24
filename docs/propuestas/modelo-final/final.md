# Propuesta final conjunta: regresión logística y umbral

**Estado: aprobada por Eduardo y tomioka1809 el 2026-12-23** (2 de 3: modelo, entradas, rejilla y umbral de una partición; Luis votó lo mismo en el PR #7). Eduardo indicó que esta versión sea la propuesta conjunta de referencia. La propuesta conjunta de la rama de Luis queda como antecedente, no como documento elegido. La aprobación de Eduardo no autoriza evaluar el conjunto de prueba. Comparación de las propuestas de Eduardo/Codex (`codex/propuesta-modelo-final`, commit `0c7c35d`), Luis (`luis/propuesta-modelo-final`, `82515a6`) y tomioka1809 (`tomioka1809/propuesta-modelo-final`, `655a625`). Aprobar esta propuesta no autoriza la evaluación en prueba: esta requiere aprobación expresa y separada de los tres integrantes.

## Comparación y verificación

| Tema | Coincidencias y diferencias | Propuesta conjunta y motivo |
|---|---|---|
| Modelo | Los tres proponen regresión logística sin pesos ni remuestreo. | Mantenerla: PR-AUC media externa 0,7116 ± 0,0521; RF 0,7101, boosting 0,6952 y SVM 0,6398. Ninguna alternativa supera la logística en más de su desviación, según el criterio acordado. |
| Variables | Los tres proponen 12 originales, `depth_log` y `mag_x_superficial`. | Mantener las 12 y declarar `magNst` como entrada adicional requerida para imputar `nst`. Confirmar disponibilidad antes de cualquier pretensión de uso temporal. |
| Ajuste | Todos proponen `C` en {0,1; 1}, validación interna de tres folds y average precision. | Mantener el protocolo y semilla 42. La rejilla ampliada produjo 0,7204 frente a 0,7116 en validación externa, una diferencia de aproximadamente 0,0088, menor que la desviación observada de la referencia; no demuestra una mejora concluyente ni obliga a cambiar la rejilla aprobada. El óptimo de la rejilla ampliada llegó a un extremo en cuatro folds: registrar esta limitación. |
| Umbral final | Eduardo/Codex y Luis proponen una partición de 3 folds, semilla 42, con búsqueda de `C` dentro de cada ajuste; tomioka1809 propone mediana de 20 particiones, tras elegir `C` con todos los datos de ajuste. | Mantener el procedimiento ya acordado: una partición de 3 folds, semilla 42, búsqueda anidada. Registrar la mediana como análisis de sensibilidad, no sustituir por ella el protocolo final sin una decisión nueva y evaluación equivalente. |
| Prueba | Los tres la reservan a aprobación de los tres. Luis sugiere intervalos bootstrap; tomioka1809 sugiere intervalo Wilson y referencias adicionales. | Separar la aprobación del modelo de la autorización de prueba. Si los tres autorizan una evaluación final, fijar antes métricas y método de incertidumbre. Proponer Wilson 95 % para recall, con denominador y conteos; cualquier bootstrap adicional debe especificar remuestreo, semilla y manejo de muestras sin ambas clases. No proyectar resultados de prueba como si fueran observados. |

**Comprobaciones ejecutadas solo con entrenamiento:** en una copia aislada con scikit-learn 1.7.1 se ejecutaron `verificar_modelo_final.py` de Luis y `medir_tomioka1809.py` de tomioka1809. El JSON regenerado del primero coincidió exactamente con su archivo `resultados/modelo_final_propuesta.json`. Se reprodujeron PR-AUC de la rejilla acordada 0,7116 y de la amplia 0,7204; `C=1` y umbral 0,07978193764215948 con el procedimiento de tres folds y semilla 42; recall externo 0,9042, precisión 0,3932, FN 16 y FP 233 para objetivo 0,90. Se reprodujeron también umbral de sensibilidad mediano 0,0775 y el mismo recuento agregado 16/233 en el experimento de las 20 particiones. Se contrastó `resultados/c_errores.json`: el grupo de magnitud 5,5–5,9 contiene 14 positivos y 13 FN en entrenamiento. Estas comprobaciones no evalúan prueba.

El experimento de 20 particiones proporciona una indicación de sensibilidad, no una demostración de superioridad o estabilidad fuera de estos datos. Su código elige primero `C` con toda la parte de ajuste y luego usa el estimador seleccionado para las predicciones internas de umbral; Eduardo/Codex y Luis vuelven a buscar `C` dentro de cada ajuste de ese umbral. Ambas comparaciones mantienen el fold externo apartado, pero no miden exactamente el mismo procedimiento interno. Obtener los mismos conteos agregados tampoco prueba que las predicciones sean idénticas. La sensibilidad de 0,0632–0,0912 procede de particiones de entrenamiento, no de una validación independiente.

## Modelo y entradas propuestos

- **Modelo:** `LogisticRegression(max_iter=5000, class_weight=None)`, sin SMOTENC, dentro de `construir("originales_12", ...)`.
- **12 variables originales al clasificador:** `mag`, `depth`, `latitude`, `longitude`, `nst`, `gap`, `dmin`, `rms`, `horizontalError`, `depthError`, `magError` y `magType`. `depth` entra como `log1p(depth)` y se añade la derivada `mag_x_superficial = mag * (depth < 70)`; las derivadas y columnas one-hot no se cuentan como originales.
- **Entrada adicional:** `magNst` se necesita para imputar `nst`, aunque no llega directamente al clasificador. `id` sirve solo para trazabilidad. Confirmar disponibilidad de los campos, especialmente `magNst` y los de calidad, en el momento de uso previsto; una sustitución requiere nueva revisión y validación.
- **Preprocesamiento:** las transformaciones fijas y aprendidas siguen `src/tsunami/modelos.py`: imputaciones numéricas, recorte superior p99 para `dmin` y errores, `RobustScaler` y one-hot de `magType`, con todo lo aprendido ajustado dentro de cada fold. El codificador categórico actual no tiene imputación categórica propia: comprobar nulos y disponibilidad, y volver al equipo si se necesita cambiarlo.

## Ajuste, umbral y congelamiento

1. Crear `GridSearchCV` del pipeline completo, con `clf__C` en {0.1, 1.0}, `scoring="average_precision"`, `StratifiedKFold(n_splits=3, shuffle=True, random_state=42)` y `refit=True`. Ajustar sobre todo train solo después de aprobar la propuesta; conservar versión de librerías, semilla, parámetros y hashes o identificadores de datos y commit.
2. Para fijar el **único umbral final**, sobre todo train obtener una predicción fuera de fold por fila con `cross_val_predict` de la **búsqueda completa**, usando los mismos tres folds estratificados y semilla 42. En cada ajuste de ese cálculo se vuelve a seleccionar `C` y ajustar el pipeline sin ver el fold de umbral.
3. Con las probabilidades OOF y etiquetas de train, elegir el mayor umbral candidato con recall ≥ 0,90 mediante `precision_recall_curve`; predecir positivo cuando la probabilidad sea ≥ umbral. Guardar umbral exacto, predicciones OOF, identificadores y procedimiento. La reproducción preparatoria dio aproximadamente 0,07978194 y `C=1`; son resultados sobre train, no cifras de prueba y deben comprobarse al implementar.
4. Ajustar la búsqueda con todo train y congelar el modelo y umbral elegidos antes de cualquier uso de prueba. Los cinco umbrales de la validación externa evalúan el procedimiento y no deben promediarse para obtener el umbral final. El recall de las predicciones usadas para escoger el umbral no es una estimación independiente de su rendimiento.
5. Informar la evaluación externa anidada ya registrada: PR-AUC media 0,7116 ± 0,0521; recall 0,9042, precisión 0,3932, FN 16 y FP 233. El recall externo por fold para objetivo 0,90 fue aproximadamente 0,73, 0,97, 0,94, 0,94 y 0,94; el objetivo interno no garantiza un mínimo en cada fold o en datos nuevos.

## Uso de prueba y límites

La aprobación de los puntos anteriores **no** autoriza evaluar prueba. Para hacerlo se requiere una decisión separada de los tres integrantes, con commit, pipeline, datos, parámetros, umbral y plan de reporte congelados. Proponer informar PR-AUC, ROC AUC, recall, precisión, FN, FP y Brier, así como intervalo de Wilson del 95 % para recall; cualquier análisis adicional o referencia se define antes. Tras ejecutar una evaluación autorizada, reportar el resultado completo sin escoger cambios con base en ella.

La prueba ya se evaluó en la primera versión del notebook 01 y el EDA incluyó todo el dataset: no es un conjunto nunca visto ni plenamente independiente. El dataset presenta indicios de ser sintético, la etiqueta es retrospectiva y no confirma ocurrencia física de tsunami. No describir el resultado como alerta operativa ni afirmar que las puntuaciones están perfectamente calibradas. Los impactos de falsos negativos y falsas alarmas deben discutirse en contexto.

## Decisiones para el equipo

1. Aprobar o solicitar cambios al modelo, entradas y rejilla aquí descritos; el recall objetivo de 0,90 y la versión scikit-learn 1.7.1 ya figuran acordados en `docs/decisiones.md`.
2. Confirmar el procedimiento de un único umbral final con tres folds, semilla 42 y búsqueda de `C` dentro de cada ajuste; mantener las 20 particiones como sensibilidad salvo decisión posterior.
3. Revisar la implementación y sus resultados. Una eventual evaluación en prueba necesita autorización expresa de los tres, por separado.

## Qué no se adopta y por qué

- No se adopta la mediana de 20 particiones como regla final: no mejoró los conteos externos agregados en la comprobación disponible y amplía el procedimiento ya acordado. Puede analizarse después con un protocolo anidado comparable si el equipo lo considera necesario.
- No se amplía la rejilla ni se cambia a SMOTENC o ponderación como decisión final: las diferencias observadas son menores que la desviación entre folds de referencia y no establecen superioridad.
- No se toma el umbral de una evaluación externa ni se escoge el modelo, umbral o conjunto de variables usando prueba. No se realizan pronósticos del número de aciertos o falsas alarmas en prueba.
