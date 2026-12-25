# Propuesta: ejecutar la evaluación en prueba (tomioka1809)

**Estado: propuesta, sin aprobar. No autoriza el acceso a prueba y la prueba no se ha evaluado.**

Se apoya en `protocolo.md` (qué medir y dónde guardarlo) y lo convierte en código:
`src/tsunami/evaluacion_prueba.py` con sus pruebas en `tests/test_evaluacion_prueba.py`.
No toca los cuatro archivos del modelo congelado.

## Cómo funciona
| Paso | Qué pasa | Por qué |
|---|---|---|
| 1 | Exige el commit actual, las tres autorizaciones y el repositorio sin cambios | Se ejecuta exactamente lo que se autorizó |
| 2 | Se niega si ya hay resultado, predicciones o marcador | Una sola evaluación |
| 3 | Reconstruye y verifica el modelo solo con train | Si algo cambió, se detiene antes de abrir la prueba |
| 4 | Deja un marcador, carga la prueba y comprueba las entradas | Una interrupción queda registrada |
| 5 | Predice una vez y guarda antes de medir | Un fallo al graficar no obliga a predecir de nuevo |
| 6 | Calcula métricas, grupos y gráficos desde lo guardado | Una sola serie para todo |

## Cambio que propongo al protocolo (2 de 3)
Informar también **dos referencias** en prueba: la prevalencia de train y la regla `mag >= 5,5` y
`depth < 70`. Sin ellas, las cifras de prueba no dicen cuánto aporta el modelo sobre no hacer nada o
sobre una regla de dos líneas. No sirven para elegir: el modelo y el umbral ya están congelados.
La regla sigue siendo optimista, porque sus cortes se observaron con todo el dataset.

El código las trae **apagadas** (`INCLUIR_REFERENCIAS = False`), como dice el protocolo aprobado.
Si se aprueba, se cambia a `True` antes de autorizar el commit y se actualizan las secciones 4 y 8.
No propongo bootstrap ni otros modelos.

## Orden de trabajo
1. **Ensayo** (cualquiera, las veces que quiera): `PYTHONPATH=src python -m tsunami.evaluacion_prueba ensayo`.
2. **Revisión** del código por 1 o 2 integrantes distintos del autor.
3. **Fusión** a `main` y se fija el SHA: `git switch main && git pull && git rev-parse HEAD`.
4. **Autorización**: cada uno comenta en el PR desde su cuenta: «Autorizo evaluar la prueba con el
   commit SHA». Si el commit cambia, se vuelve a autorizar.
5. **Ejecución**, una vez, en una sola máquina, en `main` limpio y con `requirements.txt` instalado:
   ```bash
   PYTHONPATH=src python -m tsunami.evaluacion_prueba ejecutar --commit SHA \
     --autorizacion Eduardo=URL --autorizacion Jhon=URL --autorizacion Luis=URL
   ```
6. **Guardar** el mismo día en una rama con PR: `resultados/evaluacion_prueba*.json` y
   `paper/figuras/prueba_*.png`. Otro integrante revisa las cifras.
7. **Después:** sección 7 del Colab (muestra lo guardado, sin evaluar), paper y diapositivas.

## Si algo falla
| Situación | Qué hacer |
|---|---|
| Se detiene antes del marcador | Corregir y repetir; la prueba no se cargó |
| Hay marcador y no hay predicciones | No repetir: deciden los tres |
| Hay marcador y predicciones, sin resultado | El mismo comando con `--recuperar`; no vuelve a predecir |
| Queda `evaluacion_prueba.lock` tras cerrar el proceso a la fuerza | Comprobar que no hay otra ejecución y borrarlo |

## Límites de estos candados
Son contra errores, no contra mala intención. El programa exige que haya una referencia por
integrante, pero no puede comprobar que el comentario exista: hay que mirarlo. La regla de «una sola
vez» vale en la copia donde se ejecuta hasta que el resultado se sube; por eso se hace en una sola
máquina y se confirma el mismo día.

## Qué se probó
Con train como sustituto y `cargar_test` bloqueado: recorrido completo, rechazo de la segunda
ejecución, commit distinto, firmas faltantes, repositorio con cambios, interrupción sin predicciones,
recuperación sin volver a predecir y referencias. El ensayo reproduce 16 omisiones y 233 falsas
alarmas. No se probó con la prueba real ni en Windows.
