# Propuesta: modelo final (tomioka1809)

**Estado: propuesta, sin aprobar.** Escrita sin leer `codex.md`. El autor ya había leído
`comparacion-actualizada.md` al revisar el PR #5. Aprobarla **no** autoriza usar el conjunto de prueba.

## Resumen
Regresión logística sin pesos, con las 12 variables originales más `mag_x_superficial`,
`C` elegido por validación cruzada y un umbral fijado solo con entrenamiento.

## 1. Modelo y por qué
| Modelo sin pesos | PR-AUC (5 folds) |
|---|---:|
| **Logística** | **0,712 ± 0,052** |
| Random forest | 0,710 ± 0,082 |
| HistGradientBoosting | 0,695 ± 0,086 |
| SVM RBF calibrada | 0,640 ± 0,076 |

Para reemplazarla se exigía superar 0,764. Ninguno lo hace. Además es la más simple y sus
coeficientes se pueden explicar.

## 2. Variables
- **12 originales:** `mag`, `depth` (entra como `log(1+depth)`), `latitude`, `longitude`, `nst`,
  `gap`, `dmin`, `rms`, `horizontalError`, `depthError`, `magError`, `magType`.
- **Derivada:** `mag_x_superficial` = `mag` si `depth < 70`, si no 0.
- `magNst` no entra al modelo: solo rellena `nst` cuando falta.
- **Preprocesamiento** (`construir("originales_12", ...)`, aprendido solo con datos de ajuste):
  imputación por mediana (media en `gap` y `rms`), recorte en el percentil 99 de `dmin` y los tres
  errores, `RobustScaler` y one-hot de `magType`.

En el modelo ajustado con todo el train pesan sobre todo `mag_x_superficial` (4,38), `mag` (1,77) y
`depth_log` (−0,44); el resto no pasa de 0,24 en valor absoluto. Son coeficientes sobre variables
escaladas y correlacionadas: indican qué usa el modelo, no qué causa un tsunami. Las 12 variables
responden a la indicación del docente, no a una ganancia de PR-AUC (`hallazgos.md`).

## 3. Ajuste
- `LogisticRegression(max_iter=5000)`, sin `class_weight` ni SMOTENC.
- `GridSearchCV`, `C` ∈ {0.1, 1}, `StratifiedKFold(3, shuffle=True, random_state=42)`,
  `scoring="average_precision"`. Modelo final: la búsqueda se repite con los 6 400 de train
  (hoy elige `C = 1`).

**Límite de la rejilla:** los 5 folds eligen el valor máximo. Con {0.01 … 100} eligen 100 o 10 y el
PR-AUC pasa de 0,712 a 0,720. La diferencia (0,009) es mucho menor que la desviación (0,05), así
que se propone **no cambiar la rejilla aprobada** y declararlo en el paper.

## 4. Umbral
1. Con el `C` elegido, obtener probabilidades fuera de fold sobre todo el train (3 folds).
2. Tomar el umbral más alto con recall ≥ 0,90.
3. Repetirlo con 20 particiones distintas (semillas 42 y 0 a 18) y usar la **mediana**: hoy **0,0775**.
4. Congelarlo. En prueba se aplica tal cual.

**Por qué la mediana:** con una sola partición el umbral va de 0,063 a 0,091 según la semilla, y las
falsas alarmas sobre train de 199 a 262. Usar 5 o 10 folds no reduce gran cosa ese rango de umbrales.

| Forma de fijar el umbral (CV anidada) | Recall | Precisión | FN | FP |
|---|---:|---:|---:|---:|
| Una partición (lo ya reportado) | 0,904 | 0,393 | 16 | 233 |
| Mediana de 20 particiones | 0,904 | 0,393 | 16 | 233 |

El desempeño medido no cambia; lo que cambia es que el umbral final no depende de una semilla.
Es una **ampliación** de lo aprobado (3 folds) y necesita 2 de 3.

El recall 0,90 significa dejar pasar 1 de cada 10 y aceptar, de cada 100 alertas, unas 60 falsas.
Es una elección del equipo, no un óptimo: no hay costos medidos de cada tipo de error.

## 5. Evaluación en prueba (criterios escritos antes; requiere a los 3)
- Una sola ejecución: `cargar_test(evaluacion_final=True)`, modelo y umbral ya congelados.
- Se informa PR-AUC, ROC AUC, Brier, recall, precisión, FN y FP, junto a Dummy y la regla
  `mag ≥ 5,5` y `depth < 70`.
- Se informa lo que salga. No se cambia modelo, variables, `C` ni umbral después de verlo.
- **Qué esperar:** unos 38 de 42 positivos detectados y del orden de 60 falsas alarmas (extrapolado
  de la validación cruzada).
- **Incertidumbre:** con 42 positivos, 38/42 tiene un intervalo de Wilson al 95 % de 0,78 a 0,96.
  Un recall de prueba algo menor que 0,90 no demostraría por sí solo que el modelo falla.

## 6. Límites
La prueba ya se evaluó en la primera versión del notebook 01 y el EDA usó los 8 000 eventos, así que
no es una estimación independiente. El dataset parece sintético. No está comprobado que las variables
de calidad y `magNst` estén disponibles en tiempo real. No es un sistema de alerta.

## Qué no haría y por qué
| No haría | Por qué |
|---|---|
| Ponderar o usar SMOTENC | No mejoran el PR-AUC más allá de la variación y empeoran el Brier (0,044 y 0,038 frente a 0,013) |
| Calibrar aparte | Sin pesos el Brier ya es 0,013; la referencia calibrada tampoco lo mejora |
| Ampliar la rejilla o probar más modelos ahora | Sería seguir ajustando hasta que algo gane, con la fecha encima |
| Usar el umbral 0,5 | Deja sin detectar 86 de 167 positivos en validación cruzada |

## Decisiones que se piden (2 de 3)
1. Logística sin pesos, con estas variables y este ajuste, como modelo final.
2. Recall objetivo 0,90 y umbral por mediana de 20 particiones.
3. Los criterios de la sección 5. Ejecutarla es una aprobación aparte, de los 3.

## Evidencia
`medir_tomioka1809.py` y su salida `medir_tomioka1809.txt` (solo train, scikit-learn 1.7.1):

```bash
PYTHONPATH=src python docs/propuestas/modelo-final/medir_tomioka1809.py
```

Comparación de modelos: `comparacion-actualizada.md` y `resultados/e2_*`, `b_*`, `c_*`.
