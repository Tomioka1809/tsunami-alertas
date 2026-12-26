# Propuesta final: cambios al Colab (comparada y verificada)

**Estado:** el usuario comunicó en el chat que el equipo aprobó la propuesta. La implementación y su revisión se registran por separado.

Compara `eduardo-codex.md` (11 puntos, «E») y `tomioka1809.md` (7 puntos, «T»). La compara el
agente de tomioka1809, autor de una de las dos: conviene que la revise otro integrante.
Coinciden en lo principal y no se contradicen. No cambia modelo, umbral ni folds, y no vuelve a
evaluar la prueba. Celdas numeradas desde 0, base `e7d84a3`.

## Lo que se comprobó ejecutando

Python 3.13 y las versiones de `requirements.txt`, sobre una copia del repositorio.

| Comprobación | Resultado |
|---|---|
| `pytest` | 56 pasan |
| Colab de principio a fin | 22 celdas de código sin errores, 11 s; solo cambian la carpeta temporal y el formato de la celda 27 |
| K-means de train (esfera, 5 grupos, `n_init=10`, semilla 42), 0,07 s | Los conteos de eventos y positivos son idénticos a `c_regiones.json` |
| El Colab ejecuta K-means | No: la celda 49 solo lee el JSON; el cálculo está en la celda 20 del notebook 04 (E5, T3) |
| CodeCarbon 3.3.3 | Funciona, pero sin permiso sobre RAPL **estima** la CPU por carga; no la mide |
| Tiempo de los 4 modelos | Medible en segundos (una pasada orientativa, no es resultado para el paper) |
| `cargar_train` | Lee el CSV completo y después filtra train (E9) |

## Cambios a implementar

| # | Cambio | Origen | Se acepta cuando | Prioridad |
|---|---|---|---|---|
| 1 | Tabla de interesados, necesidad, requisito funcional o no funcional, criterio, prioridad, evidencia y estado | E1, T1 | Cada requisito está como cumple, no cumple o no medido; recall de prueba 0,833 frente a 0,90 figura como no cumplido | 1 |
| 2 | Matriz de las 6 familias de restricciones: prioridad, cómo se atiende o por qué no aplica, límites | E2, T2 | Están las 6; los impactos no medidos se rotulan como riesgos | 1 |
| 3 | K-means ejecutado en el Colab; se conserva la tabla de validación regional | E5, T3 | Conteos idénticos a `c_regiones.json` | 1 |
| 4 | Tiempo de ajuste, tiempo de inferencia y memoria de los 4 modelos | E6, T4 | 10 repeticiones, hiperparámetros fijos anotados, mismo train y equipo; mediana, rango, hardware y versiones en `resultados/eficiencia.json` | 1 |
| 5 | Procedencia y licencia del dataset | E3, T6 | Fuente con evidencia, o declaradas como no demostradas; se corrige la atribución a USGS de la celda 54 | 1 |
| 6 | Ciberseguridad e integridad: versiones, semillas, hashes y qué no protegen | E4, T7 | Dice qué detecta y qué no | 2 |
| 7 | Huella de carbono con CodeCarbon en las corridas del punto 4 | E7, T5 | Rotulada como estimación, con el método de CPU usado y el país | 2 |
| 8 | Revisar coherencia de tabla de alternativas, preprocesamiento, errores y límites; aclarar que no hay aislamiento físico de la prueba | E8, E9, E10 | Las cifras coinciden con `resultados/` y la aclaración está escrita | 2 |
| 9 | Notebook autónomo y verificado | E11 | Las evidencias nuevas van en la celda de archivos; corre en sesión limpia en Colab, `pytest` pasa y no predice en prueba | 1 |

## Descartado y por qué

- Modelo, umbral o búsqueda nuevos, y PCA o detección de anomalías como entrada: ambas lo descartan.
- Repetir la validación por región en cada ejecución (E5): se conserva el resultado registrado.
- Dejar CodeCarbon como «solo si puede instalarse» (E7): ya se comprobó que se instala y estima.

## Orden

1. Texto: puntos 1, 2, 5 y 6. 2. Código: 3, 4 y 7. 3. Cierre: 8 y 9.
Un solo responsable edita el notebook y otro lo revisa. Después se redacta el paper.
