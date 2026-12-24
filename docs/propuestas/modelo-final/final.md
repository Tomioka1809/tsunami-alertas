# Propuesta final: modelo final

**Estado: aprobada por Luis el 2026-12-23 (decisiones 1, 2A y 3); falta un segundo voto.** Compara `eduardo-codex.md` (rama `codex/propuesta-modelo-final`, 0c7c35d),
`tomioka1809.md` (PR #6, 655a625) y `luis.md`. La comparó el agente de Luis, **autor de una de las tres**.
Comprobaciones: `verificar_final.py`, que escribe `resultados/modelo_final_comparacion.json` (solo train).
Aprobarla **no autoriza usar la prueba**.

## Comparación
| Tema | Eduardo | tomioka1809 | Luis | Queda |
|---|---|---|---|---|
| Modelo | Logística sin pesos | Igual | Igual | **Las tres** |
| Variables | 12 originales y `mag_x_superficial` | Igual | Igual | **Las tres** |
| `C` | {0,1; 1}, 3 folds, semilla 42 | Igual | Igual | **Las tres** |
| Recall objetivo | 0,90 | 0,90 | 0,90 | **Las tres** |
| Umbral final | Una partición, semilla 42 | Mediana de 20 particiones | Una partición, semilla 42 | **Una partición**; ver abajo |
| `C` al buscar el umbral | Búsqueda repetida dentro | `C` ya elegido | Búsqueda repetida dentro | **Dentro**; aquí da los mismos 20 umbrales |
| Referencias en la prueba | No previstas | Dummy y la regla simple | No previstas | **tomioka1809** |
| Incertidumbre del recall | No prevista | Intervalo de Wilson | Aproximación de ±9 puntos | **tomioka1809**; con 42 casos Wilson es más adecuado |
| Incertidumbre del PR-AUC | No prevista | No prevista | *Bootstrap* | **Luis** |
| Trazabilidad y `magNst` como campo requerido | Detallada | Parcial | Parcial | **Eduardo** |

## El único desacuerdo: cómo fijar el umbral
| Medición | Una partición (semilla 42) | Mediana de 20 |
|---|---:|---:|
| Umbral final | 0,0798 | 0,0775 |
| CV anidada, FN / FP | 16 / 233 | 16 / 233 |
| Mismo corte en los 5 folds, FN / FP (solo sensibilidad) | 16 / 214 | 16 / 218 |
| Cuánto varía al cambiar de semillas | 0,063 a 0,091 | 0,070 a 0,078 |

- **tomioka1809 tiene razón en que una partición depende del azar.** En la CV anidada, según la semilla, resultan de 15 a 19 omitidos y
  de 215 a 258 falsas alarmas.
- **La mediana reduce esa dependencia a menos de un tercio, pero no la elimina.** Con otros cinco grupos de 20 semillas da entre
  0,070 y 0,076.
- **En la práctica casi no cambia nada:** 4 falsas alarmas entre 6 400 eventos.

**Recomendación: una partición con semilla 42.** Es lo ya aprobado, es más simple y el desempeño medido es igual; es el criterio de
`AGENTS.md` §5 para desacuerdos. En el paper se declara el rango de 0,063 a 0,091. Si el equipo valora más la estabilidad,
la mediana también es correcta. Lo que no se debe hacer es elegir entre las dos **después** de ver la prueba.

## Procedimiento que se aprobaría
1. **Entradas:** `mag`, `depth` (como `log(1 + depth)`), `latitude`, `longitude`, `nst`, `gap`, `dmin`, `rms`, `horizontalError`,
   `depthError`, `magError`, `magType` y la derivada `mag_x_superficial`. Se necesita además `magNst`, solo para imputar `nst`.
2. **Pipeline:** `construir("originales_12", LogisticRegression(max_iter=5000))`, con scikit-learn 1.7.1. `magType` no tiene imputador;
   en train no hay nulos.
3. **Ajuste:** `GridSearchCV` del pipeline completo sobre todo train, `C` en {0,1; 1}, `average_precision`,
   `StratifiedKFold(3, shuffle=True, random_state=42)`. Resultado: **`C = 1`**.
4. **Umbral:** probabilidades fuera de fold de todo train con esos 3 folds y la búsqueda repetida dentro; el mayor corte con
   recall >= 0,90. Resultado: **0,0798** (el valor completo está en el JSON). Se avisa si la probabilidad es mayor o igual.
5. **Congelar** el commit, `C`, el umbral y las versiones antes de cualquier evaluación.

**Desempeño esperado (CV anidada):** PR-AUC 0,712 ± 0,052; recall 0,904, precisión 0,393, 16 FN y 233 FP. El recall por fold va
de 0,73 a 0,97: el objetivo de 0,90 no está garantizado.

## Evaluación en prueba (aprobación aparte, de los 3)
- Una sola ejecución, con todo congelado. Se publica lo que salga y no se cambia nada después.
- Se informa PR-AUC (con *bootstrap* del 95 %), ROC AUC, Brier, recall (con Wilson), precisión, FN y FP, junto a Dummy y la
  regla `mag >= 5,5` y `depth < 70`.
- La prueba tiene unos 42 positivos. Con 38 detectados, el intervalo de Wilson va de 0,78 a 0,96.
- Se declara que la prueba ya se evaluó en la primera versión del notebook 01 y que el EDA usó los 8 000 eventos.

## Qué se descartó y por qué
| Descartado | Por qué |
|---|---|
| Ampliar la rejilla de `C` | Hasta 100 da 0,720 (+0,009), menos que la desviación, y vuelve a elegir casi siempre el borde |
| SMOTENC o pesos | PR-AUC 0,721 y 0,709: diferencias menores que la desviación, con peor Brier (0,038 y 0,044 frente a 0,013) |
| Recall objetivo 0,95 | 7 omisiones menos a cambio de 244 falsas alarmas más |
| Promediar los 5 umbrales externos | Pertenecen a modelos distintos (Eduardo) |

**Límites:** etiqueta retrospectiva, dataset probablemente sintético y disponibilidad temporal de las variables sin comprobar. No es un
sistema de alerta.

## Votación
| # | Decisión | Quién | Eduardo | tomioka1809 | Luis |
|---|---|---|---|---|---|
| 1 | Logística sin pesos, con estas variables, `C` en {0,1; 1} y recall 0,90 | 2 de 3 | | | Sí |
| 2 | Umbral: **A)** una partición, 0,0798 (recomendada) o **B)** mediana de 20, 0,0775 | 2 de 3 | | | A |
| 3 | Criterios de la evaluación en prueba | 2 de 3 | | | Sí |
| 4 | Ejecutarla una sola vez | Los 3 | | | |
