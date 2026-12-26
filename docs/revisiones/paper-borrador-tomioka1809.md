# Revisión del borrador del paper (tomioka1809)

Base: `eduardo/borrador-paper`, commit `8830f26`. No se editó `paper/main.tex`.
Las líneas son las de ese commit. Alcance: datos y preprocesamiento; validación y selección;
métricas y resultados; eficiencia; referencias.

## Qué se comprobó

- Las cifras de la tabla I, de la validación cruzada, de la prueba, los errores por magnitud y las
  medianas de ajuste **coinciden** con `resultados/`. No encontré ninguna cifra errónea.
- El texto distingue train, validación cruzada y prueba, declara la exposición histórica y no
  atribuye al modelo capacidad operativa.
- `pytest`: 57 pasan. El paper compila con `tectonic`: **3 páginas** de 12 permitidas.
- La atribución al USGS está en `docs/enunciado.docx`. Los enlaces de NTHMP y scikit-learn
  responden y el DOI de Saito y Rehmsmeier es correcto.

Los problemas son sobre todo **omisiones**, y hay espacio de sobra para cubrirlas.

## Prioridad 1: cambia lo que entiende el lector

| # | Línea | Observación | Evidencia | Texto o cambio propuesto |
|---|---|---|---|---|
| 1 | 80 | No se dice que random forest ponderado, con las mismas 16 omisiones, da 20 falsas alarmas menos que la logística. Sin eso, la selección parece más clara de lo que es. | `b_random_forest_umbral.json`, `b_random_forest_balanced.json` | «Con el mismo procedimiento de umbral, el bosque aleatorio ponderado produjo 213 falsas alarmas frente a 233, con 16 omisiones en ambos; se mantuvo la logística porque su PR-AUC media, la métrica principal, fue mayor (0,712 frente a 0,685).» |
| 2 | 90-94 | Falta el patrón de errores de validación cruzada, la limitación más importante. El recall global de 0,904 lo oculta. | `c_errores.json` | «En validación externa se omitieron 13 de los 14 positivos de magnitud 5,5 a 5,9 y ninguno de los 112 de magnitud 6,5 o más.» Añadir que 14 positivos dan una cifra muy incierta. |
| 3 | 58, 90 | No se dice que el modelo depende casi solo de magnitud y profundidad, ni por qué se conservan las otras diez variables. | `c_interpretacion.json`; `docs/decisiones.md` | «Al permutar, la PR-AUC cae 0,667 con magnitud y 0,326 con profundidad; las otras diez quedan por debajo de 0,006 en valor absoluto. Se conservan por la indicación docente de usar al menos 7 u 8 variables originales.» |
| 4 | 85 | El enunciado pide tiempo, memoria y huella: se habla de memoria y emisiones **sin dar ningún valor** y faltan los tiempos de inferencia. | `eficiencia.json` | Añadir la tabla de abajo. |

| Modelo | Ajuste (s) | Inferencia, 6 400 filas (s) | RSS pico (MiB) | CO2eq estimado, 10 corridas (mg) |
|---|---|---|---|---|
| Logística | 0,034 | 0,011 | 161 | 0,55 |
| Bosque aleatorio | 1,357 | 0,048 | 163 | 14,3 |
| Gradient boosting | 0,207 | 0,066 | 164 | 2,85 |
| SVM calibrada | 0,693 | 0,186 | 172 | 8,98 |

Tiempos y memoria son medianas de 10 repeticiones.

## Prioridad 2: rigor y reproducibilidad

| # | Línea | Observación | Evidencia | Cambio propuesto |
|---|---|---|---|---|
| 5 | 85 | No se describe el equipo. | `eficiencia.json` | «Intel Core i7-1355U, 12 hilos lógicos, Windows 11, Python 3.13.2.» |
| 6 | 85 | Límites incompletos: la inferencia se cronometró sobre train; la CPU se estimó con 4 W por hilo al no reconocerse el modelo; la RAM también es estimada y pesa más que la CPU en el total. | `eficiencia.json`: `advertencias_medicion`, energías total y de CPU | Añadirlo. Precisar que los hiperparámetros fijos son los más elegidos en los folds. |
| 7 | 54, 61 | Falta que la partición y los folds son estratificados, con semilla 42, y que la partición es aleatoria, no temporal. | `docs/decisiones.md` | Añadirlo y citar la partición aleatoria como limitación. |
| 8 | 56 | La exposición histórica se declara, pero no que el EDA sobre todos los datos pudo influir en decisiones de diseño (p. ej. el corte de 70 km). | `docs/hallazgos.md`; `docs/auditoria-notebook01.md` | «El análisis inicial sobre el conjunto completo pudo influir en decisiones de diseño.» |
| 9 | 58 | El preprocesamiento no se puede reproducir desde el texto. | Celdas 26 y 29 del notebook | Detallar: media en `gap` y `rms`, mediana en el resto; `nst` como `floor((5·magNst+2)/3)`; p99 en `dmin` y los tres errores; se excluyen `id`, `time`, `place`, `type` y `net`. |
| 10 | 54 | La exploración se anuncia sin ningún resultado. | Celdas 8 a 21 del notebook | Añadir: nulos cercanos al 2 % en siete variables, sin duplicados ni valores fuera de rango; los 167 positivos tienen magnitud ≥ 5,5 y profundidad < 70 km. Valorar una figura. |
| 11 | 80 | No se explica cómo se eligió el umbral ni su sensibilidad; tampoco por qué se descartó la logística ponderada. | `modelo_final.json`; `e2_logistica_umbrales.json` | «Mayor umbral con recall ≥ 0,90 en entrenamiento, con 3 folds y semilla 42; en 20 particiones varió entre 0,063 y 0,091.» Ponderada: 270 falsas alarmas y Brier 0,044 frente a 233 y 0,013. |
| 12 | 65-78 | El texto anuncia ROC AUC, recall, precisión y errores, pero la tabla solo trae PR-AUC. | `b_*`, `c_*`, `e2_*` | Añadir columna ROC AUC (0,500; 0,947; 0,986; 0,983; 0,984; 0,935, en el orden de la tabla). |
| 13 | 82 | La técnica no supervisada no muestra ningún resultado. | `c_regiones.json` | «Los grupos tienen entre 1 097 y 1 409 eventos y entre 24 y 43 positivos. Dejando uno fuera cada vez, la PR-AUC media de la logística fue 0,720, frente a 0,716 con los folds comunes.» |
| 14 | 87 | «La revisión del repositorio registra 57 pruebas» es lenguaje de bitácora; la frase sobre Colab caducará. | — | Reescribir como verificación y confirmar Colab antes de entregar. |
| 15 | 92-94 | Faltan el Brier de prueba (0,015) y que el único positivo de 70 km o más se omitió; en train no había ninguno. | `evaluacion_prueba.json` | Añadirlo como descripción, sin cambiar el modelo. |

## Prioridad 3: referencias

| # | Observación | Cambio propuesto |
|---|---|---|
| 16 | No hay cita para los métodos usados y el enunciado pide sustentar con antecedentes. | Añadir: Breiman (2001), `10.1023/A:1010933404324`; Cortes y Vapnik (1995), `10.1007/BF00994018`; Friedman (2001), `10.1214/aos/1013203451`; Lloyd (1982), `10.1109/TIT.1982.1056489`; Chawla et al. (2002), `10.1613/jair.953`. Los cinco DOI resuelven al título y autores indicados. |
| 17 | No hay antecedentes sobre predicción de tsunami con aprendizaje automático. | Buscar 2 o 3 y leerlos antes de citarlos. No se propone ninguno sin verificar. |
| 18 | El catálogo USGS no se cita directamente. | Citar https://earthquake.usgs.gov/ como fuente declarada por el enunciado. |
| 19 | La entrada `enunciado` no dice cuál de los dos documentos es; la atribución al USGS está en el original, no en el Word actualizado. | Separar en dos entradas o nombrar el archivo. |
| 20 | El DOI de Saito sale impreso dos veces. | Quitar `howpublished` de `saito2015`. |

## Para la revisión cruzada

Planteamiento, objetivos, restricciones, interpretación y conclusiones se revisan en la segunda
ronda; aquí solo se anotó lo que toca resultados.
