# Integración de observaciones del paper

En la primera integración se comparó `paper-borrador-tomioka1809.md` (revisión de Jhon basada en `8830f26`) con `docs/revision-paper-eduardo.md` y con los JSON del repositorio. La revisión cruzada posterior de `2066f9b` se registra más abajo.

- Se añadieron el compromiso del bosque ponderado (213 FP frente a 233, con 16 FN en ambos), los errores OOF de magnitud, las importancias por permutación y el detalle de la selección y sensibilidad del umbral. Se comprobaron en `b_random_forest_umbral.json`, `b_random_forest_balanced.json`, `e2_logistica_umbrales.json`, `c_errores.json`, `c_interpretacion.json` y `modelo_final.json`.
- La tabla de eficiencia distingue medianas de tiempo y RSS de la suma de emisiones estimadas de diez corridas; proceden de `eficiencia.json`. La memoria RSS es del proceso, la inferencia usa train para medir tiempo y las emisiones no son medidas directamente ni representan el ciclo de vida completo. Se informa que la CPU se estimó con 4 W por hilo por modelo desconocido.
- Se completaron criterios de validación, limpieza, exposición histórica y limitación temporal; se incorporaron valores descriptivos de K-means y Brier de prueba. ROC AUC se añadió como media en la tabla de modelos.
- Se incorporaron referencias de métodos y dos antecedentes sobre pronóstico de olas: Cesario et al. (2024), basados en simulaciones y árboles, y Fauzi y Mizutani (2020), basados en asimilación y redes predictivas. No se comparan sus resultados numéricos con la clasificación retrospectiva de este trabajo. El portal USGS se cita por separado del enunciado original y no demuestra por sí solo cómo se preparó el CSV. Se eliminó la duplicación del DOI de Saito.
- No se repitió la evaluación de prueba. En esa etapa aún quedaban pendientes la ejecución en Google Colab de Luis, la revisión cruzada posterior y la aprobación final del equipo.

## Revisión cruzada posterior de Jhon

La revisión `paper-cruzada-tomioka1809.md` se basó en `2066f9b` y comprobó los resultados, la figura y la declaración de límites. Se incorporaron su tabla de requisitos y estados, los objetivos específicos completos, la prioridad alta de privacidad y factores culturales/sociales/ambientales, las necesidades como propuestas por validar, la explicación de la marca retrospectiva y una conclusión con precisión, errores por magnitud, importancia de variables, eficiencia y partición no temporal. En los resultados se usa «falsos positivos» para no sugerir alertas emitidas. El objetivo de evitar fuga se mantiene junto con la limitación explícita de exposición histórica, sin afirmar que se cumplió plenamente.

La ejecución en Google Colab de Luis, las condiciones de uso del CSV y la aprobación del equipo siguen pendientes de confirmación; no se han supuesto resueltos.

## Verificación de la versión ampliada (tomioka1809)

Las figuras coinciden byte a byte con las salidas del cuaderno; `resultados/eda_paper.json` se reproduce salvo redondeo (3e-16); los dos antecedentes dicen lo que el texto les atribuye. Se corrigió: la frase sobre Google Colab (ya ejecutado según el PR #20, aún sin merge), una referencia anticipada que desordenaba la numeración de figuras, las siglas Brier, RSS y OOF sin definir y las mayúsculas de ROC, SMOTE y PCM en las referencias. No se repitió la evaluación en prueba.
