# Hallazgos y limitaciones conocidas

- El dataset parece **sintético**: fechas separadas a intervalos idénticos, ids consecutivos y
  `place` sin relación con las coordenadas (verificado el 2026-10-10).
- La marca depende casi solo de `mag` y `depth`.
- `magNst == floor(0.6 * nst)` en todas las filas.
- **El conjunto de prueba ya se evaluó en el notebook 01.** El paper no puede afirmar que se
  usó una sola vez.
