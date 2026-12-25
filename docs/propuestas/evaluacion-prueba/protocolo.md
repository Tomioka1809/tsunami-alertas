# Protocolo propuesto: evaluación final en prueba

**Estado: pendiente de revisión y autorización expresa, separada, de los tres integrantes.** Este documento prepara la evaluación; no la ejecuta ni autoriza el acceso a prueba. El Colab mantiene esa sección sin celda ejecutable hasta que se complete la autorización. La aprobación anterior de omitir la revisión de Luis para el PR #10 no sustituye la aprobación de los tres para usar prueba.

## Antes de acceder a prueba

1. Revisar el Colab único y su integración con `main`; conservar el código corregido del modelo congelado del PR #10. Registrar el commit definitivo, versiones de `requirements-modelos-verificados.txt`, hashes de código y datos, 12 variables al clasificador y `magNst` para imputación.
2. Verificar con entrenamiento que `cargar_modelo_final()` reconstruye y comprueba el modelo congelado. La referencia registrada es `C=1` y umbral aproximado `0,07978194`; usar el valor completo del archivo congelado y la regla de positivo si `p >= umbral`, no el redondeado. No modificar parámetros o umbral después de observar prueba.
3. Confirmar que el equipo acepta por adelantado el plan de métricas, incertidumbre, gráficos y persistencia de abajo. Registrar por separado la autorización explícita de **Eduardo, Jhon/tomioka1809 y Luis** para la evaluación. Si falta cualquiera de las autorizaciones, no invocar `cargar_test(evaluacion_final=True)` ni calcular métricas sobre prueba.
4. Implementar y revisar la celda final solo después de la autorización. La celda no debe ejecutarse accidentalmente al usar «Ejecutar todo»: el equipo deberá acordar un control explícito de ejecución, y conservar el resultado para evitar repeticiones. Un interruptor en memoria no garantiza por sí solo que no pueda repetirse tras reiniciar Colab.

## Ejecución propuesta, una vez autorizada

1. En una sesión identificada, reconstruir y verificar el modelo congelado sin abrir prueba. Si fallan las verificaciones, detenerse y volver al equipo.
2. Cargar la partición de prueba una vez mediante la función del proyecto y obtener una sola serie de probabilidades y predicciones del modelo congelado. Usar esa misma serie para todas las métricas y gráficos. No ajustar el pipeline, escoger umbral ni cambiar variables con prueba.
3. Calcular: average precision (la PR-AUC utilizada en el proyecto), ROC AUC, recall, precisión, Brier, verdaderos y falsos positivos y negativos, con definición de clases y regla de umbral. Informar el número de eventos y positivos; gestionar explícitamente denominadores cero y métricas no definidas, sin inventar valores.
4. Calcular el intervalo de Wilson del 95 % para recall a partir de VP y FN; mostrar el numerador y el denominador. No asumir un resultado de prueba concreto. Cualquier bootstrap u otra referencia requiere un protocolo acordado previamente: semilla, número y unidad de remuestreo y tratamiento de muestras con una sola clase.
5. Mostrar matriz de confusión, curva precisión–recall y curva ROC de prueba. Identificar claramente que son resultados de prueba, distintos de los gráficos OOF de entrenamiento. Análisis por magnitud y profundidad, si se aprueba antes, debe indicar los tamaños pequeños de los grupos.
6. Guardar de inmediato resultados, métricas y metadatos: fecha, commit, versiones, hashes, parámetros, umbral, autorización registrada, definiciones de métricas e identificadores necesarios para trazabilidad. Como el Colab usa una carpeta temporal, exportar el JSON y las figuras a un destino persistente acordado por el equipo y confirmar que se conservaron. No subir las etiquetas o predicciones individuales a un lugar compartido sin verificar que sea apropiado.
7. Comunicar el resultado completo, favorable o no. No volver a elegir modelo, variables o umbral para mejorar esas cifras. Cualquier ejecución adicional o cambio motivado por prueba debe documentarse y requiere una nueva decisión del equipo.

## Interpretación y límites que deben quedar en el Colab

- La etiqueta es una marca retrospectiva del catálogo; no confirma la ocurrencia física de un tsunami y el modelo no es un sistema de alerta operativo.
- El dataset presenta indicios de ser sintético y no está comprobada la disponibilidad temporal de `magNst` y las variables de calidad.
- La primera versión ya evaluó el conjunto de prueba y el EDA histórico incluyó el dataset completo. No describir la evaluación como la primera exposición ni como plenamente independiente.
- Explicar el desbalance y el costo de falsas alarmas y omisiones. El recall objetivo de entrenamiento no es una garantía para prueba o para eventos futuros.

## Entregable posterior

Una vez autorizada y realizada la evaluación: sección final del Colab con resultados y gráficos, archivos persistidos, revisión independiente por otro integrante, y una nota que distinga los resultados sobre train y prueba. Después, integrar las cifras verificadas en el paper y preparar la exposición.
