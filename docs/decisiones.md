# Decisiones del equipo

| Fecha | Decisión | Alternativas | Motivo |
|---|---|---|---|
| 2026-12-23 | 5 folds estratificados fijos, semilla 42, 80/20 | Volver a partir en cada notebook | Resultados comparables; son las particiones del notebook 01 |
| 2026-12-23 | PR-AUC como métrica principal | Accuracy, ROC AUC | 2,6 % de positivos |
| 2026-12-23 | Paper en LaTeX con `IEEEtran` de conferencia y APA | Formato journal | Plantilla IEEE; si el docente pide journal, cambia la clase |
| 2026-12-23 | El modelo usa al menos 7 u 8 variables originales | 3 columnas derivadas | Indicación del docente, comunicada por un integrante |
| 2026-12-23, aprueban tomioka1809 y Eduardo | 12 variables originales, sin ponderación y umbral por recall >= 0,90 | 3 variables, `class_weight`, umbral 0,5 | Ver `auditoria-notebook01.md` |
| 2026-12-23, aprueban tomioka1809 y Eduardo | Logística, RF, HGB y SVM; otro modelo reemplaza a la logística solo si supera su PR-AUC en más que su desviación | Tres modelos; elegir el mayor PR-AUC | `propuestas/entrega2/final.md` |
| 2026-12-23 | Reparto por sorteo: A Eduardo, B tomioka1809, C el tercer integrante | Elegir cada uno | Pedido del integrante |
| 2026-12-23, propone DavidMC-777 (PR #5), aprueban Eduardo y tomioka1809 | scikit-learn 1.7.1 como versión común | 1.10.0 (PR #3 y #4) | Las cifras de la comparación se reproducen con ella; la conclusión es igual con las dos |
| 2026-12-23, propone DavidMC-777 (PR #5), aprueban Eduardo y tomioka1809 | En la Entrega 2 el umbral se elige con 3 folds internos (la auditoría sigue con 5) | 5 folds | Mismos folds que la búsqueda interna; no cambia la selección de modelo |
