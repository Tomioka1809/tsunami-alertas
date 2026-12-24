# Propuesta de modelo final: regresión logística

**Estado: pendiente de aprobación del equipo.** Preparada por la parte C (Luis) a partir de `codex.md` y
`comparacion-actualizada.md`. Aprobarla **no autoriza usar la prueba**: eso requiere a los tres.
Cifras: `resultados/modelo_final_propuesta.json`, que genera `verificar_modelo_final.py` (solo train).

## Qué se propone
| Elemento | Propuesta | Por qué |
|---|---|---|
| Modelo | Regresión logística, sin pesos ni remuestreo | Ningún otro la supera en más que su desviación; es la más simple y se puede explicar |
| Variables | 12 originales y una derivada | Decisión ya aprobada; el docente pide al menos 7 u 8 |
| Ajuste | `C` en {0,1; 1}, con 3 folds internos y PR-AUC | Protocolo de la Entrega 2 |
| Umbral | El mayor con recall interno >= 0,90, con 3 folds | Decisión ya aprobada; prioriza no omitir eventos |
| Entorno | scikit-learn 1.7.1 | Decisión ya aprobada |

## 1. Por qué la logística
| Modelo sin pesos | PR-AUC | Recall | Precisión | FN | FP |
|---|---:|---:|---:|---:|---:|
| **Logística** | 0,712 ± 0,052 | 0,904 | 0,393 | 16 | 233 |
| Random forest | 0,710 ± 0,082 | 0,898 | 0,368 | 17 | 258 |
| HistGradientBoosting | 0,695 ± 0,086 | – | – | – | – |
| SVM calibrada | 0,640 ± 0,076 | 0,904 | 0,098 | 16 | 1 396 |

Para reemplazarla había que llegar a 0,764 de PR-AUC (0,712 + 0,052). El criterio se fijó antes de ejecutar.

## 2. Variables
- **Numéricas (11):** `mag`, `depth`, `latitude`, `longitude`, `nst`, `gap`, `dmin`, `rms`, `horizontalError`,
  `depthError`, `magError`. **Categórica (1):** `magType`.
- **Derivada:** `mag_x_superficial`, la magnitud si la profundidad es menor que 70 km y 0 si no. `depth` entra como `log(1 + depth)`.
- **`magNst`** solo sirve para imputar `nst`; no entra al clasificador.
- **Preprocesamiento** (`construir("originales_12")`): imputación por mediana (media en `gap` y `rms`), recorte en el
  percentil 99 de las variables asimétricas, `RobustScaler` y codificación *one-hot*. Todo se aprende dentro de cada ajuste.

Casi toda la señal viene de `mag` y `depth` (el PR-AUC baja 0,667 y 0,326 al permutarlas; con las demás, menos de 0,006).
Las otras diez se mantienen por el requisito del docente, no porque mejoren el resultado.

## 3. Ajuste y umbral
1. `GridSearchCV` sobre el pipeline completo, con todo train: `StratifiedKFold(3, shuffle=True, random_state=42)`,
   `average_precision`, `max_iter=5000`.
2. Probabilidades de todo train con validación cruzada de 3 folds (misma semilla), repitiendo la búsqueda de `C` dentro.
3. Umbral: el mayor valor con recall >= 0,90 en esas probabilidades.
4. Modelo final: el del paso 1, ajustado con los 6 400 eventos. Se avisa si la probabilidad es mayor o igual que el umbral.

**Resultado con train: `C = 1` y umbral 0,0798.** El umbral es bajo porque solo el 2,6 % de los eventos tiene marca. Con otras 10
semillas queda entre 0,072 y 0,091. Se usa la semilla 42 acordada; no se elige la que dé mejor resultado.

## 4. Qué esperar
**El recall varía mucho entre folds:** 0,73; 0,97; 0,94; 0,94 y 0,94. El objetivo de 0,90 no está garantizado en datos nuevos.
Además, la logística omite 13 de los 14 positivos de magnitud 5,5 a 5,9 y ninguno desde 6,5.

| Objetivo de recall | Recall externo | Precisión | FN | FP |
|---|---:|---:|---:|---:|
| 0,80 | 0,826 | 0,468 | 29 | 157 |
| 0,85 | 0,844 | 0,438 | 26 | 181 |
| **0,90** | 0,904 | 0,393 | 16 | 233 |
| 0,95 | 0,946 | 0,249 | 9 | 477 |

Pasar de 0,90 a 0,95 evita 7 omisiones a cambio de 244 falsas alarmas más. Se propone mantener 0,90, ya aprobado. Si el equipo
prefiere otro valor, debe decidirlo **antes** de abrir la prueba.

## 5. Evaluación final en prueba (requiere a los tres)
- Congelar antes el commit, `C` y el umbral. Evaluar **una sola vez** y publicar el resultado, sea cual sea.
- Informar PR-AUC, ROC AUC, recall, precisión, FN, FP y Brier, con intervalos *bootstrap* del 95 %.
- La prueba tiene unos 42 positivos (por la estratificación): cada omisión mueve el recall unos 2,4 puntos y su margen
  aproximado es de ±9 puntos.
- No cambiar modelo, variables ni umbral después de verla.
- Declarar que la prueba ya se consultó en la primera versión del notebook 01: no es una estimación independiente.

## Qué no haría y por qué
- **Ampliar la rejilla de `C`.** Con {0,1; 1; 10; 100} el PR-AUC sube a 0,720 (+0,009; mejora en 4 de 5 folds), menos que la
  desviación entre folds, y casi siempre elige 100, otra vez el borde. Gana poco y reduce la regularización.
- **Usar SMOTENC o pesos.** Dan 0,721 y 0,709 de PR-AUC: diferencias menores que la desviación, con peor Brier (0,038 y 0,044 frente a 0,013).
- **Presentarlo como sistema de alerta.** La etiqueta es retrospectiva, el dataset parece sintético y no se comprobó
  qué variables existen en los primeros minutos. `latitude`, `longitude` y las de calidad necesitan esa verificación.

## Decisiones que se piden
| # | Decisión | Quién | Eduardo | tomioka1809 | Luis |
|---|---|---|---|---|---|
| 1 | Logística sin pesos como modelo final | 2 de 3 | | | |
| 2 | Mantener `C` en {0,1; 1} | 2 de 3 | | | |
| 3 | Mantener el recall objetivo en 0,90 | 2 de 3 | | | |
| 4 | Evaluar una vez en prueba con el plan de la sección 5 | Los 3 | | | |
