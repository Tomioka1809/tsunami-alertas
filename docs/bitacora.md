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
