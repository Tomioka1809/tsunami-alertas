# Decisiones del equipo

| Fecha | Decisión | Alternativas | Motivo |
|---|---|---|---|
| 2026-12-23 | 5 folds estratificados fijos, semilla 42, 80/20 | Volver a partir en cada notebook | Resultados comparables; son las particiones del notebook 01 |
| 2026-12-23 | PR-AUC como métrica principal | Accuracy, ROC AUC | 2,6 % de positivos |
| 2026-12-23 | Paper en LaTeX con `IEEEtran` de conferencia y APA | Formato journal | Plantilla IEEE; si el docente pide journal, cambia la clase |
| 2026-12-23 | El modelo usa al menos 7 u 8 variables originales | 3 columnas derivadas | Indicación del docente, comunicada por un integrante |
| Pendiente (2 de 3) | 12 variables originales, sin ponderación y umbral por recall >= 0,90 | 3 variables, `class_weight`, umbral 0,5 | Ver `auditoria-notebook01.md` |
