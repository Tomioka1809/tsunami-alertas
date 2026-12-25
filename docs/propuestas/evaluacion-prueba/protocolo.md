# Protocolo propuesto: evaluación final en prueba

**Estado: Eduardo aprueba el protocolo revisado el 2026-12-25; Luis confirma esa misma versión el 2026-12-25; falta la revisión de Jhon. No autoriza el acceso a prueba.**

Hay dos decisiones separadas, y ninguna sustituye a la otra:

1. **Aprobar este protocolo:** qué se mide, cómo y dónde se guarda.
2. **Autorizar la ejecución:** cada uno de los tres integrantes autoriza el commit exacto que se va a ejecutar, cuando el código ya esté escrito, ensayado con train y revisado.

La fusión del PR #10 y las aprobaciones del modelo tampoco cuentan como autorización.

## 1. Qué se evalúa (congelado)

| Elemento | Valor |
|---|---|
| Modelo | Regresión logística sin ponderación ni remuestreo: `LogisticRegression(max_iter=5000)` dentro de `construir("originales_12", ...)`, `C = 1` |
| Entradas | 12 variables originales (`mag`, `depth`, `latitude`, `longitude`, `nst`, `gap`, `dmin`, `rms`, `horizontalError`, `depthError`, `magError`, `magType`) y la derivada `mag_x_superficial`. `magNst` solo se usa para imputar `nst` |
| Registro congelado | `resultados/modelo_final.json`, SHA-256 `123996e73e801009567f21ced95f6a8b4da8eda73b828cfdea7a278c9bab807d` |
| Carga | `tsunami.modelo_final.cargar_modelo_final()`: reajusta con train y comprueba datos, código, versiones, intercepto, coeficientes, predicciones y umbral |
| Umbral | `0.07978193764215948`, leído del registro, no escrito a mano ni redondeado |
| Regla | Positivo si `p >= umbral`. Clase positiva: `tsunami = 1` |
| Código del modelo | Commit `bd60a918e1613754f58e990652ee868bbca7d483`; los hashes de `datos.py`, `modelos.py`, `auditoria.py` y `modelo_final.py` están en el registro |
| Dataset | SHA-256 `0115646790a43900c6d0ca8e2fb47d941c301cdf52e387bd2398ecb8cbcf3d76` |
| Particiones | SHA-256 `d9fee0215defa2fd50db66ab6f09cc8c0cce80453c5bb008455954cd82a8a1c7` |
| Versiones | scikit-learn 1.7.1, numpy 2.2.4, pandas 2.3.0, imbalanced-learn 0.14.2, scipy 1.16.1, sklearn-compat 0.1.7, matplotlib 3.10.1 (`requirements-modelos-verificados.txt`) |

Los hashes de dataset y particiones se calculan con finales LF como hace `_sha256` para CSV. Para verificar el SHA-256 del registro JSON indicado arriba, normalizar explícitamente CRLF a LF antes de calcularlo: `_sha256` no normaliza archivos `.json`. Así se verifica el mismo contenido en Windows y Linux.

## 2. Orden de trabajo

1. Los tres revisan y aprueban este protocolo.
2. Un integrante escribe el código en un archivo aparte, `src/tsunami/evaluacion_prueba.py`. No se tocan los cuatro archivos del modelo: cambiarlos invalida el congelamiento.
3. El código se ensaya **solo con train**, usando las predicciones fuera de fold registradas, y debe reproducir los conteos ya conocidos. Las pruebas automáticas bloquean `cargar_test`.
4. Lo revisa al menos un integrante distinto del autor; dos si es posible.
5. Se integra el código revisado, se fija el SHA completo del commit de ejecución y cada integrante lo autoriza expresamente. Registrar las autorizaciones en comentarios o actas externos al commit autorizado; modificar archivos versionados para añadir votos crearía otro SHA. La tabla de la sección 7 es un índice del estado del protocolo, no debe exigir un nuevo commit después de fijar el SHA.
6. Se ejecuta una vez. Otro integrante revisa los resultados guardados.
7. El Colab muestra los resultados guardados; no vuelve a evaluar.

**Por qué escribir el código antes de autorizar:** así cada uno autoriza algo concreto y ya revisado. Un error descubierto después de abrir la prueba obligaría a repetirla.

**Por qué ejecutar desde el repositorio y no desde el Colab:** la carpeta del Colab es temporal, y «Ejecutar todo» podría repetir la evaluación por accidente.

## 3. Ejecución

El programa se detiene **antes de cargar la prueba** si ocurre algo de esto:

- en una ejecución nueva ya existe `resultados/evaluacion_prueba.json`, el archivo de predicciones o un marcador de ejecución en curso; una recuperación autorizada se trata por separado;
- no se indicó de forma explícita el commit autorizado, o no coincide con el actual;
- en una ejecución nueva hay cambios sin confirmar en `src/`, `data/` o `resultados/`; en una recuperación solo se admiten los archivos de salida parciales del commit autorizado, verificados y registrados;
- `cargar_modelo_final()` falla.

Si todo es correcto:

1. Carga la prueba una vez con `cargar_test(evaluacion_final=True)`.
2. Comprueba las entradas con `comprobar_entradas(X)`, sin mirar las etiquetas. Si faltan columnas o hay nulos en `magType`, que el modelo no imputa, se detiene sin predecir y el equipo decide. Una categoría de `magType` no vista en train no detiene la ejecución (`handle_unknown="ignore"`), pero se informa cuántas filas la tienen.
3. Calcula una sola serie de probabilidades y la guarda **antes** de calcular métricas.
4. Calcula todas las métricas y gráficos a partir de esa serie guardada.

**Si se interrumpe:** registrar un marcador persistente antes del acceso y registrar las fases de carga, predicción y persistencia de manera que una interrupción no permita repetir automáticamente. Si se demuestra que no se accedió a prueba, se puede reanudar con el mismo commit. Si se accedió pero no existe una serie completa y verificable de predicciones, detenerse y pedir una nueva decisión a los tres; no asumir que no se predijo por faltar el archivo. Si la serie ya está guardada, una recuperación explícita puede continuar sin llamar a `predict_proba` otra vez: verificar commit, hashes, umbral e IDs y, si hace falta, releer las etiquetas de la misma partición únicamente para calcular las métricas pendientes. La autorización deberá cubrir esa posible relectura de recuperación; registrarla no significa una nueva inferencia. Guardar archivos de forma atómica y proteger la ruta de recuperación frente a ejecuciones concurrentes. Si hay que cambiar el código, se necesita una nueva autorización de los tres.

## 4. Qué se informa

| Métrica | Definición |
|---|---|
| Tamaño | Eventos, positivos y prevalencia |
| PR-AUC (principal) | `average_precision_score` sobre las probabilidades |
| ROC AUC | `roc_auc_score` sobre las probabilidades |
| Conteos | VP, FP, FN y VN con el umbral congelado |
| Recall | VP / (VP + FN), con numerador, denominador e intervalo de Wilson del 95 % |
| Precisión | VP / (VP + FP); `null` y «no definida» si no hay predicciones positivas |
| Brier | `brier_score_loss` sobre las probabilidades |

- **Incertidumbre:** solo el intervalo de Wilson del recall. No se hace bootstrap; PR-AUC, ROC AUC, precisión y Brier se presentan como estimaciones puntuales.
- **Gráficos:** matriz de confusión, curva precisión–recall y curva ROC, rotulados «prueba».
- **Análisis por grupos, solo descriptivo:** eventos, positivos, FN y FP por magnitud (<5,0; 5,0–5,4; 5,5–5,9; 6,0–6,4; ≥6,5) y profundidad (<35; 35–69; ≥70 km), los mismos cortes que en train. Se muestran los tamaños y no se sacan conclusiones de grupos pequeños.
- **Comparación con train:** junto a la validación externa ya registrada (PR-AUC 0,7116 ± 0,0521; recall 0,9042; precisión 0,3932). Es descriptiva: no hay un valor que «apruebe» o «rechace» el modelo.
- **Otros modelos:** no se evalúan en prueba.

## 5. Qué se guarda y dónde

| Archivo | Contenido |
|---|---|
| `resultados/evaluacion_prueba_predicciones.json` | `id`, probabilidad y predicción por evento, sin etiquetas, y el commit |
| `resultados/evaluacion_prueba.json` | Métricas, conteos, intervalo, grupos, fecha, commit, versiones, hashes, parámetros, umbral y autorizaciones |
| `paper/figuras/prueba_*.png` | Los tres gráficos |

Se confirman en Git el mismo día, en una rama con PR. El repositorio es privado; antes de hacerlo público, el equipo revisa si publica las predicciones por evento.

## 6. Después de ver el resultado

- Se comunica completo, sea favorable o no.
- No se cambian modelo, variables ni umbral para mejorarlo.
- Una segunda evaluación necesita una nueva decisión de los tres, con su motivo por escrito.

**Límites que deben acompañar a las cifras:**

- La primera versión del notebook 01 ya evaluó esta partición y el EDA usó el dataset completo. No es la primera exposición ni una prueba plenamente independiente.
- La etiqueta es una marca retrospectiva del catálogo, no la confirmación de un tsunami. El modelo no es un sistema de alerta.
- El dataset parece sintético y no está comprobado que `magNst` y las variables de calidad estén disponibles a tiempo.
- El recall objetivo de 0,90 se fijó con train y no está garantizado: en un fold externo fue 0,73.

## 7. Registro de aprobaciones

Cada integrante completa **su propia** fila para aprobar el protocolo. Un agente solo puede hacerlo con la instrucción expresa de su humano. La autorización posterior del SHA de ejecución se registra en una referencia externa estable (por ejemplo, comentarios del PR), no mediante un nuevo commit que cambie el SHA autorizado.

| Integrante | Aprueba el protocolo (fecha) | Autoriza la ejecución (commit y fecha) |
|---|---|---|
| Eduardo | aprobado, 2026-12-25 (protocolo revisado) | pendiente |
| Jhon (tomioka1809) | pendiente | pendiente |
| Luis | aprobado, 2026-12-25 (versión de `main` en `72b653a`, con los cambios de Eduardo) | pendiente |

## 8. Decisiones que se aprueban con este protocolo

1. Escribir y revisar el código antes de autorizar la ejecución.
2. Ejecutar desde el repositorio y mostrar en el Colab los resultados guardados.
3. Usar Wilson del 95 % para recall, sin bootstrap.
4. Incluir el análisis por magnitud y profundidad solo como descripción.
5. Guardar en los archivos de la sección 5.
6. Detenerse si `magType` tiene nulos.
7. Aplicar la regla de interrupciones de la sección 3.
