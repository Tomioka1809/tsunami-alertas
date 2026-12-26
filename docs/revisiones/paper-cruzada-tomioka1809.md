# Revisión cruzada: planteamiento, restricciones, interpretación y conclusiones (tomioka1809)

Base: `eduardo/borrador-paper`, commit `2066f9b`, con `docs/revision-paper-eduardo.md` como guía.
No se editó `paper/main.tex` ni se repitió la evaluación en prueba.

## Qué se comprobó

- Todas las cifras de interpretación y conclusiones **coinciden** con `evaluacion_prueba.json` y
  `modelo_final.json`: 35 de 42, 7 FN, 67 FP, precisión 0,343, PR-AUC 0,653, ROC AUC 0,976,
  Wilson 0,694–0,917 y los errores por magnitud. La figura muestra la misma matriz.
- La exposición histórica de la prueba, las regularidades sintéticas y el carácter retrospectivo
  de la marca están declarados. No se presentan resultados como alertas operativas.
- No se afirman impactos sociales, económicos o ambientales medidos.
- El paper compila: 3 páginas.
- `docs/decisiones.md` no fija prioridades de restricciones; la referencia es la matriz del
  cuaderno (propuesta final, punto 2).

## Correcciones propuestas

| # | Línea | Observación | Evidencia | Texto o cambio propuesto |
|---|---|---|---|---|
| 1 | 39 | Los objetivos específicos pierden partes del enunciado: requisitos funcionales y no funcionales y restricciones; justificación y estrategia de validación; métricas para desbalance; sustentar la selección. | Word actualizado, «Objetivos específicos» | Ver el texto de abajo. |
| 2 | 39 | «Evitando nuevas fugas» rebaja el objetivo del enunciado. El objetivo es «sin fuga de información»; la exposición histórica se declara como limitación, donde ya está. | Word actualizado | Restituir «sin fuga de información». |
| 3 | 42-45 | Falta la tabla de requisitos funcionales y no funcionales, con criterio, prioridad y estado. El enunciado la pide en esta sección y el cuaderno ya la tiene. | Word, entregable A; celda «Necesidades, requisitos y restricciones» | Trasladar la tabla, incluido «No medido» para oportunidad y eficacia real. |
| 4 | 48 | La privacidad no tiene prioridad; el cuaderno le da «Alta». | Matriz del cuaderno | Añadir «prioridad alta». |
| 5 | 50 | Lo cultural, social y ambiental figura como «riesgos prioritarios»; conviene usar la misma escala. | Matriz del cuaderno | «prioridad alta». Valorar una tabla con las 6 familias. |
| 6 | 48 | «Los falsos negativos pueden contribuir a omisiones» es circular. | — | «En un eventual uso, un falso negativo significaría no priorizar un evento relevante, y un falso positivo podría causar movilizaciones innecesarias.» |
| 7 | 43 | Las necesidades se afirman antes de decir que son propuestas. Además, el prototipo no entrega la incertidumbre de cada evento. | Notebook: solo probabilidad y umbral | «Se propone que los analistas necesitan priorizar eventos y conocer las limitaciones de cada probabilidad.» |
| 8 | 54 o 105 | No se dice qué implica que la marca sea retrospectiva. El enunciado original pide considerarlo. | `docs/enunciado.docx` | «La marca la asignan analistas del USGS a posteriori; no está comprobado que las variables usadas estuvieran disponibles al momento del sismo.» |
| 9 | 103, y 92 | «Falsas alarmas» sugiere alertas emitidas. | Línea 92: «no son alertas operativas» | Usar «falsos positivos» al hablar de resultados. |
| 10 | 105 | «El ejercicio satisface la comparación y la documentación técnica previstas» es una autoevaluación sin criterio, con la tabla de requisitos ausente y Colab sin ejecutar. | Línea 87 | Sustituir por lo conseguido: comparación de cuatro familias, K-means y mediciones de recursos. |
| 11 | 103-105 | Las conclusiones no recogen la precisión, la dependencia de magnitud y profundidad, los errores en 5,5–5,9, la eficiencia ni la partición aleatoria. | `c_errores.json`, `c_interpretacion.json`, `eficiencia.json` | «La logística fue además la más rápida. En prueba la precisión fue 0,343. El modelo depende sobre todo de magnitud y profundidad, y en validación omitió 13 de 14 positivos de magnitud 5,5 a 5,9. La partición es aleatoria, no temporal.» |

### Texto propuesto para el punto 1

> Los objetivos específicos son: identificar las necesidades de los interesados y definir requisitos
> funcionales y no funcionales verificables y criterios de diseño medibles, justificando las
> restricciones realistas pertinentes; explorar y preprocesar los datos sin fuga de información,
> justificando las decisiones y definiendo la validación; desarrollar una línea base, al menos tres
> modelos supervisados y una técnica no supervisada; comparar las alternativas con métricas para
> clases desbalanceadas e indicadores de eficiencia, sustentando la selección; e interpretar los
> resultados, analizar los errores y documentar las limitaciones y el uso responsable.

## Al integrar las dos revisiones

- `2066f9b` no movió líneas, así que la numeración de `paper-borrador-tomioka1809.md` sigue válida.
- El punto 11 de aquí y los puntos 2 y 3 de aquella usan las mismas cifras: decirlas completas en
  interpretación y resumidas en conclusiones.
- Siguen pendientes la ejecución en Google Colab y la verificación de las condiciones de uso del CSV.
