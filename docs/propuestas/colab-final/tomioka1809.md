# Propuesta: cambios al Colab final (tomioka1809)

Fuente: `docs/Proyecto_semestral_Tsunami_2026-2.docx`. Notebook revisado:
`notebooks/Proyecto_Tsunami_Colab.ipynb` en `e7d84a3` (celdas numeradas desde 0).
No cambia el modelo, el umbral ni los folds, y no vuelve a evaluar la prueba.

| # | Hallazgo o cambio | Evidencia (celda, comando y número) | Impacto | Costo | Prioridad |
|---|---|---|---|---|---|
| 1 | Añadir interesados, requisitos funcionales y no funcionales, criterio medible, prioridad y estado | Ningún encabezado ni celda los define | Objetivo específico 1 y sección de análisis del paper | 45 min | 1 |
| 2 | Añadir matriz de restricciones (las 6 familias del enunciado): prioridad, cómo se atiende o por qué no aplica | La celda 44 solo trata desbalance, errores, validez, entradas y alcance | Criterio AG_C09 | 45 min | 1 |
| 3 | Ejecutar K-means en el Colab (5 grupos, coordenadas de train, semilla 42) | La celda 48 lo menciona y la 49 solo lee `c_regiones.json`; el cálculo está en el notebook 04 | El enunciado pide integrar una técnica no supervisada | 30 min | 1 |
| 4 | Medir tiempo de ajuste, tiempo de inferencia y memoria de los 4 modelos | No hay mediciones en `resultados/` | Objetivo específico 4; sustenta elegir el modelo más simple | 60 min | 1 |
| 5 | Estimar huella de carbono con CodeCarbon sobre las mismas corridas del punto 4 | El enunciado la cita como ejemplo | Restricción de cero carbono neto | 20 min | 2 |
| 6 | Declarar procedencia y licencia del dataset como no demostradas, salvo que alguien aporte la fuente | La celda 54 cita USGS; el dataset parece sintético (celda 25) | Privacidad e integridad; evita una atribución falsa | 20 min | 1 |
| 7 | Sección de ciberseguridad: versiones fijadas, semillas, hashes y lo que no protegen | Celdas 2 y 40 lo hacen, sin explicarlo como restricción | Restricción de ciberseguridad | 15 min | 2 |

## Criterios de aceptación

- 1 y 2: cada requisito tiene una medida y un estado (cumple, no cumple o no medido). El recall
  figura como no cumplido en prueba: 0,833 frente a la meta de 0,90 (celda 53).
- 3: los 5 grupos reproducen los conteos de eventos y positivos de `resultados/c_regiones.json`.
- 4: 10 repeticiones por modelo, mismos datos de train y misma máquina; se reportan mediana,
  rango, hardware y versiones en `resultados/eficiencia.json`. Hiperparámetros fijos, anotados.
- 5: se rotula como estimación; si CodeCarbon no puede medir, se declara como no medido.
- Todo: el Colab corre de principio a fin en una sesión nueva y `pytest` pasa.

## Orden y reparto

Puntos 1, 2, 6 y 7 (texto), luego 3, 4 y 5 (código). Un solo responsable edita el notebook.
El paper se redacta después, con estas cifras.

## Qué no haría y por qué

- Cambiar el modelo o el umbral: ya se evaluó en prueba y no habría evaluación independiente.
- PCA o detección de anomalías como entrada del clasificador: abre otra comparación sin tiempo para revisarla.
- Repetir las búsquedas de hiperparámetros: los resultados ya están registrados.
