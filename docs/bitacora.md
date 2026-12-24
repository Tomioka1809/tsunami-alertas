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

## 2026-12-23: parte B, random forest y boosting
**Qué pasó:** con ajuste anidado, RF PR-AUC 0,710 y HGB 0,679 frente a 0,712 de la logística.
**Qué decidí:** ninguno la reemplaza (criterio: +0,052). Sin pesos como referencia.
**Qué cambió en el plan:** `evaluar_cv` guarda PR-AUC y parámetros por fold; versiones fijadas en `requirements.txt`.
