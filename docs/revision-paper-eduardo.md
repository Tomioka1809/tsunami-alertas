# Revisión del paper: planteamiento, diseño e interpretación

**Base revisada:** `paper/main.tex` del commit `8830f26`; comparación con los dos enunciados del proyecto, el Colab final de esa rama, `docs/decisiones.md`, `docs/hallazgos.md`, `resultados/modelo_final.json` y `resultados/evaluacion_prueba.json`. Esta revisión no reemplaza la revisión cruzada de Jhon ni la ejecución de Luis en Colab.

## Hallazgos y correcciones propuestas

1. **Objetivos:** el borrador original resumía los objetivos específicos en una sola frase y no explicitaba todos los verbos del enunciado. Se reformularon en la introducción para incluir necesidades y criterios verificables, preparación sin nuevas fugas, referencia y al menos tres modelos, técnica no supervisada, desempeño y eficiencia, errores y uso responsable. La existencia de estas metas no implica que un uso operativo esté validado.
2. **Interesados:** las necesidades estaban redactadas como hechos ya contrastados con comunidades. Se aclara que se deducen del problema y requieren validación con los interesados; no hubo entrevistas documentadas en la evidencia revisada.
3. **Restricciones:** se explica por qué la seguridad pública y la integridad son prioritarias y se diferencia la prioridad de costos y recursos en el prototipo. Se mantienen las seis familias, los impactos como riesgos no medidos y los límites de privacidad, ciberseguridad y carbono. No se concluye que el sistema sea seguro o apto para despliegue.
4. **Interpretación:** `resultados/evaluacion_prueba.json` registra 42 positivos, 35 verdaderos positivos, 7 falsos negativos y 67 falsos positivos; por tanto, 35 de 102 predicciones positivas corresponden a la marca, precisión 0,343. El recobrado 0,833 y Wilson 95 % 0,694–0,917 coinciden con el archivo. Se explica la precisión y se aclara que no son alertas reales; la comparación con CV sigue siendo descriptiva y la exposición previa de prueba se mantiene.
5. **Conclusiones:** se distinguen las actividades técnicas realizadas, la meta de recobrado no alcanzada en esta prueba y los requisitos operativos pendientes. Las recomendaciones futuras no se presentan como verificaciones ya realizadas.

## Para la revisión cruzada de Jhon

- Comprobar que los objetivos y prioridades reflejan el enunciado y las decisiones del equipo; discutir cualquier prioridad que el equipo prefiera expresar de otro modo.
- Confirmar que las necesidades de analistas, autoridades y comunidades se describen como propuestas y que no se atribuyen costos o impactos medidos inexistentes.
- Verificar en `resultados/evaluacion_prueba.json` las cifras y en el Colab la lectura del umbral, las limitaciones y la fuente declarada por los docentes. No repetir la evaluación en prueba.
- Revisar la figura y el texto sobre grupos pequeños; el resultado del grupo 5,5–5,9 se basa en cuatro positivos y no demuestra una tasa general.
- Confirmar con Luis el resultado de ejecutar en Colab e incorporar cualquier cambio de su notebook antes de cerrar el paper. Verificar preparación y condiciones de uso del CSV cuando exista evidencia.

**Verificación realizada:** lectura y contraste de archivos, sin entrenar ni volver a inferir sobre prueba. Las correcciones del paper requieren revisión cruzada antes de la versión final.
