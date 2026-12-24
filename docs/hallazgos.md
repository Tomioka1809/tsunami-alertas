# Hallazgos y limitaciones conocidas

- El dataset parece **sintético**: fechas separadas a intervalos idénticos, ids consecutivos y
  `place` sin relación con las coordenadas (verificado el 2026-10-10).
- La marca depende casi solo de `mag` y `depth`.
- `magNst == floor(0.6 * nst)` en todas las filas.
- **El conjunto de prueba ya se evaluó en la primera versión del notebook 01** y el EDA usó
  los 8 000 eventos. El paper no puede afirmar que es independiente ni que se usó una sola vez.
- Ampliar a 12 variables originales no mejora el PR-AUC frente a 1 o 3 columnas.
- En el experimento registrado, la variante ponderada muestra descalibración; esto no implica que toda ponderación tenga el mismo efecto.
