# Propuesta: cómo evaluar la prueba (Luis)

**Estado: propuesta con código, pendiente de revisión. La prueba no se ha evaluado y este documento no lo autoriza.**

Pone en práctica `protocolo.md` sin cambiarlo e incorpora las correcciones de `final.md`, que sigue pendiente de aprobación del equipo. El código está en `src/tsunami/evaluacion_prueba.py` y sus pruebas en `tests/test_evaluacion_prueba.py`. No se tocó ningún archivo del modelo congelado.

## Qué se propone

| # | Qué hace | Evidencia | Por qué |
|---|---|---|---|
| 1 | `ensayo` recorre todo el flujo solo con train | Reproduce 151 VP, 215 FP y 16 FN con el umbral congelado; 16 FN y 233 FP en validación externa; y los errores por grupo de `c_errores.json` | Detectar los errores antes de abrir la prueba |
| 2 | `ejecutar` exige el SHA completo y lee en GitHub el comentario de cada integrante: cuenta, commit y texto exacto | `test_tres_autorizaciones_validas`, `test_autorizacion_que_no_vale` y `test_sha_abreviado_o_distinto_no_empieza` | Que nadie la ejecute por accidente ni con otro código |
| 3 | Las predicciones se guardan antes de calcular métricas | `test_recupera_metricas_sin_volver_a_predecir` | Un fallo posterior no obliga a predecir otra vez |
| 4 | Un marcador registra cada fase | `test_flujo_completo_y_no_se_repite` y `test_si_hubo_acceso_sin_predicciones_no_se_recupera` | No repetir la evaluación sin que lo decidan los tres |
| 5 | `recuperar` termina lo pendiente sin predecir | `test_recupera_los_graficos` y `test_predicciones_alteradas_se_rechazan` | Aplicar la regla de interrupciones |
| 6 | El bloqueo se toma antes de comprobar nada y ningún archivo se sobrescribe | `test_salida_que_aparece_tras_la_primera_comprobacion` y `test_nunca_se_sobrescribe` | Corregir la carrera descrita en `final.md` |
| 7 | El Colab solo lee resultados guardados; `python -m tsunami.colab` los incorpora | `tests/test_colab.py` | Que «Ejecutar todo» no evalúe nada |

Las pruebas usan un fold de train como prueba simulada y bloquean `cargar_test`.

**Un archivo más de los previstos:** `resultados/evaluacion_prueba_estado.json` es el marcador que pide la sección 3 del protocolo. La sección 5 no lo nombra. Se propone guardarlo también en Git, como constancia de que se ejecutó una vez.

## Pasos

1. **Revisar el código.** Al menos un integrante distinto de Luis; dos si es posible. Comprueba:
   ```bash
   pip install -r requirements.txt
   pytest
   PYTHONPATH=src python -m tsunami.evaluacion_prueba ensayo
   ```
   En PowerShell, la última línea es `$env:PYTHONPATH="src"; python -m tsunami.evaluacion_prueba ensayo`.
2. **Cerrar el protocolo.** Falta que Jhon lo apruebe y que Luis confirme los cambios posteriores a `40de8d5`.
3. **Integrar en `main` y fijar el SHA.** Es el commit de `main` que resulte de la fusión: `git rev-parse origin/main`.
4. **Autorizar.** Cada integrante escribe, desde su propia cuenta, un comentario en el PR con esta línea exacta y el SHA completo. No vale citarla con `>`:

   ```text
   Autorizo ejecutar una vez la evaluación en prueba con el commit <SHA>, según el protocolo. Si se interrumpe con las predicciones ya guardadas, autorizo releer las etiquetas para terminar las métricas, sin volver a predecir.
   ```

   Cuentas: Eduardo `EduAch2025`, Jhon `Tomioka1809`, Luis `DavidMC-777`.
5. **Ejecutar una vez**, una sola persona, en un clon limpio situado en ese commit y con `gh` instalado y la sesión iniciada (`gh auth status`):
   ```bash
   git checkout <SHA>
   PYTHONPATH=src python -m tsunami.evaluacion_prueba ejecutar --commit <SHA> \
     --eduardo "<enlace>" --jhon "<enlace>" --luis "<enlace>"
   ```
6. **Guardar.** Crear una rama, confirmar los tres JSON y los tres gráficos `prueba_*.png`, y abrir un PR el mismo día.
7. **Revisar los resultados.** Otro integrante recalcula las métricas desde las predicciones guardadas.
8. **Mostrarlos** en el Colab con `PYTHONPATH=src python -m tsunami.colab`, ejecutarlo completo y guardarlo. Después, en el paper, junto a los límites del protocolo.

Si se interrumpe: mismo comando con `recuperar`. Si responde «Deciden los tres», no se insiste: se consulta al equipo.

## Lo que el código no puede garantizar

- **Comprueba la cuenta, no la persona.** Un agente puede comentar desde la cuenta de su humano. Quien ejecuta confirma antes con cada integrante que la autorización es suya.
- **El marcador es local.** Otro clon no sabe que ya se ejecutó hasta que los resultados estén en Git. Por eso ejecuta una sola persona.
- **`cargar_train()` lee el CSV completo** y luego descarta las filas de prueba, como hasta ahora. «Abrir la prueba» significa llamar a `cargar_test`.

## Qué no haría y por qué

- **Evaluar los otros modelos en prueba:** invita a elegir con ella.
- **Ejecutarla desde el Colab:** su carpeta es temporal y «Ejecutar todo» podría repetirla.
- **Añadir bootstrap u otras métricas:** el protocolo ya fija cuáles se informan.
- **Permitir forzar una repetición con una opción:** una segunda evaluación requiere una decisión de los tres, no un parámetro.
