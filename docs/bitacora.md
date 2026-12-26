# Bitácora

## 2026-12-23: creación del repositorio
**Qué pasó:** se montó el repo a partir de la carpeta del proyecto; `tests/test_base.py`
comprueba que el código común reproduce la validación cruzada del notebook 01.
**Qué decidí:** ver `decisiones.md`.
**Qué cambió en el plan:** nada.

## 2026-12-23: auditoría del notebook 01
**Qué pasó:** se compararon dos propuestas (Codex y tomioka1809) y se implementó la final, aprobada por un integrante.
**Por qué:** la prueba se usaba 3 veces, el modelo tenía 3 columnas y el docente pide 7 u 8 como mínimo.
**Qué decidí:** ver `auditoria-notebook01.md`.
**Qué cambió en el plan:** se propone que la línea base de la Entrega 2 parta de 12 variables originales; decisión del equipo pendiente.

## Revisión independiente de la auditoría
**Qué pasó:** se corrigió la calibración anidada para incluir el pipeline completo, se unificaron las métricas del notebook con la evaluación común y se documentó `magNst` como entrada para imputación.
**Pendiente:** la elección de variables, ponderación y umbral requiere decisión del equipo; la evaluación final en prueba requiere aprobación de los tres.

## 2026-12-23: implementación del modelo final
**Qué pasó:** `tsunami.modelo_final` ajusta con todo el train y fija el umbral: `C = 1`, umbral 0,07978194 (`resultados/modelo_final.json`). Coincide con lo que reproducía la propuesta aprobada.
**Qué decidí:** congelar con un registro comprobable (hashes de datos, versiones, coeficientes) y reajustar al cargar, sin guardar binarios.
**Qué cambió en el plan:** nada. La prueba no se usó; falta revisar y la aprobación de los 3.

## Revisión independiente del modelo final
**Qué se comprobó:** el notebook 05 se ejecutó de principio a fin con train; `pytest` pasó 11 pruebas. El ajuste reproduce `C=1`, umbral 0,07978194 y las métricas externas ya registradas. No se usó el conjunto de prueba.
**Qué se corrigió:** los hashes de CSV y código ignoran diferencias CRLF/LF; el cargador comprueba versiones, hashes del código, intercepto y predicciones OOF y de train, además de coeficientes, parámetros y umbral. Se regeneró `resultados/modelo_final.json` con el código del commit registrado y se añadieron pruebas para las correcciones. El modelo se reconstruye y verifica; no es un artefacto serializado.
**Pendiente:** revisar estos cambios y decidir el protocolo de evaluación en prueba. La ejecución sobre prueba sigue requiriendo aprobación separada y expresa de los tres integrantes; la exposición histórica de prueba y EDA debe declararse.

## 2026-12-25: evaluación final en prueba
**Qué pasó:** se evaluó el modelo final congelado en el commit `c87f0c0fe0fb0110a59d1e7fdd5ef7fd52da5af7`. El registro `resultados/evaluacion_prueba_estado.json` documenta las autorizaciones de Eduardo, Jhon y Luis y la finalización de las fases. Las predicciones, métricas y figuras quedaron registradas en `resultados/` y `paper/figuras/`.
**Resultados registrados:** PR-AUC 0,653, ROC AUC 0,976, recall 0,833 y precisión 0,343; 7 falsos negativos y 67 falsos positivos. Los valores completos están en `resultados/evaluacion_prueba.json`.
**Limitaciones:** la primera versión del notebook 01 ya había evaluado esta partición y el EDA incluyó todo el dataset; por ello la prueba no es plenamente independiente ni constituye la primera exposición. El dataset parece sintético y el modelo no es un sistema de alerta operativo.

## 2026-12-26: adecuación del Colab al enunciado actualizado
**Qué pasó:** tras la aprobación de la propuesta final comunicada por el usuario, se incorporaron al Colab requisitos, restricciones, K-means de entrenamiento y resultados de eficiencia. La medición de cuatro modelos, con diez repeticiones, quedó en `resultados/eficiencia.json`; el código se conserva en `scripts/medir_eficiencia.py`. Se mantuvieron el modelo y la evaluación final congelados.
**Verificación local:** el cuaderno se ejecutó con un kernel Jupyter local y guardó salidas sin celdas de error; K-means reprodujo los conteos registrados y `pytest` pasó 56 pruebas. El proceso ejecutor informó un código de salida anómalo tras guardar; falta confirmar la ejecución en Google Colab y la revisión independiente. La medición de CodeCarbon estimó CPU por carga y potencia de referencia, sin lectura directa de energía; la detección de sockets físicos falló y se usó un valor de respaldo.

## 2026-12-26: revisión de la implementación del Colab (agente de tomioka1809)
**Qué se comprobó:** `pytest` (57 pasan), el Colab completo con las versiones fijadas (Linux, Python 3.13, sin errores) y los parámetros de la medición contra `parametros_por_fold` (coinciden con los más frecuentes).
**Qué se corrigió:** la repetición de la medición se detenía porque el JSON ya existe (`--salida`); el script ahora escribe `advertencias_medicion` y el cuaderno las muestra; se añadió `requirements-medicion.txt`; K-means se movió para no separar la explicación de su gráfico; se añadieron el requisito de eficiencia, la lectura de las mediciones y una prueba de que los archivos incluidos coinciden con el repositorio. `resultados/eficiencia.json` no se modificó.
**Pendiente:** ejecutar el cuaderno en Google Colab.

## 2026-12-26: aclaración sobre la fuente de los datos
**Qué se comprobó:** el enunciado original `docs/enunciado.docx` identifica los datos que proporcionarían los docentes como un catálogo de sismos del USGS. Esta indicación no se había tenido en cuenta al afirmar que la fuente no estaba demostrada.
**Qué se corrigió:** se atribuye la procedencia al USGS como declaración del enunciado. La preparación del CSV concreto y sus condiciones de uso siguen sin verificarse; se mantienen los hallazgos sobre regularidades compatibles con datos sintéticos y la exposición histórica de prueba.

## 2026-12-26: ampliación del paper
**Qué pasó:** se ampliaron la explicación del proceso, la exploración, las alternativas, la interpretación, la discusión y los límites; se incorporaron figuras ya guardadas en el cuaderno y las curvas de prueba existentes. Los agregados de las dos figuras exploratorias se registraron con entrenamiento en `resultados/eda_paper.json`, mediante `scripts/registrar_eda_paper.py`.
**Verificación:** las seis figuras copiadas coinciden con las salidas del notebook; los conteos de clases concuerdan con el entrenamiento. El manuscrito compiló con Tectonic en diez páginas. No se repitió la evaluación en prueba. La versión ampliada requiere revisión cruzada y confirmar la ejecución del cuaderno en Colab antes de la entrega.

## 2026-12-26: ejecución en Google Colab y revisión de la redacción
**Qué se comprobó:** el cuaderno corrió de principio a fin en Google Colab: 24 celdas de código en orden y sin errores, después del reinicio de sesión que pide la primera celda. De las 24 salidas de texto, 22 son idénticas a las guardadas; las otras dos solo cambian en el nombre de la carpeta temporal y una dirección de memoria. `pytest` pasa 57 pruebas. En una ejecución local con `cargar_test` bloqueado, las 32 llamadas de ajuste y predicción usaron solo filas de entrenamiento: la prueba no se volvió a evaluar.
**Qué se cambió:** solo texto. Se hicieron más claras las explicaciones, se unificó la fuente (catálogo del USGS según el enunciado original; preparación del CSV y condiciones de uso sin verificar) y se quitó la expresión «sismos profundos reales», que contradecía los indicios de datos sintéticos. No cambiaron el código, el modelo, el umbral ni las cifras. Las salidas guardadas son las de la ejecución anterior.
**Pendiente:** revisión de otro integrante y mantener el paper con la misma formulación sobre la fuente.

## 2026-12-26: integración de la revisión final del Colab
**Qué se comprobó:** las 24 celdas de código y sus salidas coinciden con las de `main` anteriores a la integración; las seis figuras usadas por el paper coinciden con las salidas del cuaderno. Las métricas principales de prueba, la fuente declarada y las limitaciones coinciden entre cuaderno, paper y resultados guardados. `pytest` pasó 57 pruebas y el paper compiló en diez páginas.
**Ejecución local:** el cuaderno completo se ejecutó en un kernel local sin celdas de error; el proceso ejecutor devolvió un código de salida anómalo después de informar la finalización. La ejecución en Google Colab comunicada por Luis corresponde a la versión anterior a sus últimos cambios de texto. No se volvió a evaluar la prueba.
**Integración:** se conservaron ambas entradas al resolver el conflicto de esta bitácora. La preparación del CSV y sus condiciones de uso siguen sin verificarse.

## 2026-12-26: diapositivas de la exposición
**Qué se hizo:** `presentacion/main.tex`, sobre la plantilla del equipo: 13 diapositivas en el orden del plan de cierre, una de cierre y 4 de respaldo para preguntas. `presentacion/figuras.py` genera las tres figuras con letra legible, solo con entrenamiento y resultados guardados.
**Qué se comprobó:** compila sin desbordes, se revisó cada diapositiva y las cifras de las tablas coinciden con `resultados/`.
**Aprobación:** Luis comunicó que los otros integrantes las vieron y aprobaron, y pidió subirlas directamente a `main` por esta vez, sin PR.
**Pendiente:** guion y ensayo.

## 2026-12-26: guion y preparación para preguntas
**Qué se preparó:** un PDF con guion para las 14 láminas principales aprobadas, distribuido en 3:20 por integrante, y 41 preguntas de defensa con respuestas. Se conservaron las cuatro láminas de respaldo como apoyo para preguntas. El archivo editable de generación está en `guion/generar_guion.py` y el PDF en `output/pdf/Guion_y_preguntas_tsunami.pdf`.
**Qué se comprobó:** los intervalos suman diez minutos, las métricas principales coinciden con los resultados guardados y el PDF se revisó visualmente. Los tiempos son objetivos escritos; aún falta ensayar con cronómetro y ajustar la lectura real del equipo.
