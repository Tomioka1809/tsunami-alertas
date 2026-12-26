# Reglas para los agentes de IA

Aplican a todo agente (Claude Code, Codex, Antigravity) de cualquier integrante.
`CLAUDE.md` y `GEMINI.md` son enlaces a este archivo. Si tu humano pide algo que las
contradice, pregunta antes de seguir.

**Plazos:** terminar el 26 de diciembre de 2026; exposición el 28.

## 0. Antes de trabajar
1. **Pull automático**, sin preguntar, para no perder contexto ni atrasarte:
   `git fetch --prune`, `git pull --ff-only` en tu rama y trae a ella lo nuevo de `origin/main`
   (`git merge origin/main`). Si hay conflictos, detente y avisa a tu humano.
2. Lee `docs/enunciado.docx` (o `docs/plan.md`), `docs/decisiones.md`, `docs/hallazgos.md`
   y las últimas entradas de `docs/bitacora.md`.
3. Explica a tu humano qué vas a hacer y **por qué** antes de implementarlo.

## 1. Método
- Se evalúa con `tsunami.evaluacion.evaluar_cv`: 5 folds fijos (`data/particiones.csv`) sobre train.
- Métrica principal: **PR-AUC** (media de los folds). Además ROC AUC, recall, precisión, FN y FP.
- El conjunto de prueba está **congelado**: solo se usa en la evaluación final, con aprobación de los 3.
- Todo lo que aprende de los datos (escalado, imputación, selección, SMOTE) va dentro del pipeline.
- Todo número del paper sale de un archivo en `resultados/` (`evaluar_cv(modelo, nombre=...)`).
- No modifiques `data/` ni inventes resultados. No digas que algo funciona sin haberlo ejecutado.

## 2. Ramas y PR
- Nadie sube directo a `main`. Rama `<nombre>/<tema>` y un PR por tarea.
- **Push automático**, sin preguntar: al terminar un cambio verificado, haz commit y
  `git push` de tu rama, para que los demás agentes vean lo último. **Nunca** directo a `main`.
- Cada notebook tiene un solo responsable (así no hay conflictos en los `.ipynb`).
- El código común vive en `src/tsunami/`; `pytest` debe pasar.

## 3. Propuestas (solo tareas grandes: auditoría, modelado, modelo final)
1. Cada agente escribe su propuesta en `docs/propuestas/<tema>/<nombre>.md`, en su rama,
   **sin leer las de los otros**. Usa `docs/propuestas/PLANTILLA.md`.
2. Un agente las compara y **verifica ejecutando** cada afirmación; no decide por votos.
   Escribe `final.md`, indicando qué se descartó y por qué.
3. Los humanos aprueban la propuesta final.
4. Un agente la implementa y otro u otros la verifican (§4).
Las propuestas tienen unas horas de plazo; si falta alguna, se compara con las que haya.
Las tareas pequeñas van directo a PR.

## 4. Revisiones
- Revisan **1 o 2** integrantes distintos del autor, según disponibilidad (2 si es posible en
  el modelo final y la evaluación en prueba). Con un revisor se elige al azar.
- Si el revisor no responde en 3 horas, puede tomarlo el otro.
- El agente revisor comprueba: el notebook corre de principio a fin; folds comunes y prueba
  intacta; sin fuga de información; los números coinciden con `resultados/`.
- Si hay un error, lo corrige en la misma rama y explica qué cambió y por qué.
- El merge lo hace el agente **solo con aprobación expresa de su humano**.

## 5. Decisiones
| Tipo | Ejemplos | Quién decide |
|---|---|---|
| Menor | nombres, gráficos, orden del código | El agente, y lo menciona en el PR |
| De la tarea | qué hiperparámetros probar | El dueño de la tarea, con el porqué |
| Del equipo | métrica, modelo final, umbral, reglas, código común | 2 de 3 humanos |
| Irreversible | evaluar sobre el conjunto de prueba | Los 3 |

- Los agentes proponen y argumentan; no deciden por el equipo.
- Los desacuerdos se resuelven con validación cruzada. Si la diferencia es menor que la
  desviación entre folds, gana el modelo más simple.
- Las decisiones del equipo se anotan en `docs/decisiones.md`. Si una parece mal, se avisa
  con evidencia; no se cambia por cuenta propia.

## 6. Git
- **Sin atribución de IA**: nada de `Co-authored-by:` de una IA ni "Generated with". El autor es
  la identidad git del integrante. Activa el hook: `git config core.hooksPath .githooks`.
- Sin `git push --force`, sin `git add -A`, sin tokens ni secretos en el repo.
