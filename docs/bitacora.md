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

## 2026-12-23: parte C, SVM y análisis de errores
**Qué pasó:** con ajuste anidado, la SVM RBF obtiene PR-AUC 0,640 frente a 0,712 de la logística y pierde en los 5 folds. Con recall 0,898 en ambas, da 1 110 falsas alarmas frente a 225.
**Por qué fallan:** la logística omite 13 de los 14 positivos de magnitud 5,5 a 5,9; 11 de sus 17 omisiones también son de la SVM.
**Qué decidí:** la SVM no reemplaza a la logística (criterio: +0,052).
**Qué cambió en el plan:** nada. Se añadió la validación por región, exploratoria.
