"""Registra los agregados de entrenamiento de dos figuras existentes del Colab."""
import json
from pathlib import Path
import numpy as np
from tsunami.datos import cargar_train

raiz = Path(__file__).resolve().parents[1]
X, y, _ = cargar_train()
variables = ['mag', 'depth', 'latitude', 'longitude', 'nst', 'gap', 'dmin', 'rms',
             'horizontalError', 'depthError', 'magError', 'magNst']

def histograma(valores, bins, density=False):
    valores = np.asarray(valores, dtype=float)
    valores = valores[np.isfinite(valores)]
    alturas, bordes = np.histogram(valores, bins=bins, density=density)
    return {'alturas': alturas.tolist(), 'bordes': bordes.tolist(), 'densidad': density}

res = {'conjunto': 'entrenamiento', 'fuente': 'notebooks/Proyecto_Tsunami_Colab.ipynb, celdas de exploración',
       'eventos': len(y), 'sin_marca': int((y == 0).sum()), 'con_marca': int((y == 1).sum()),
       'histogramas_numericos': {col: histograma(X[col], 40) for col in variables}, 'por_clase': {}}
for clase in (0, 1):
    m = y == clase
    res['por_clase'][str(clase)] = {
        'magnitud': histograma(X.loc[m, 'mag'], np.arange(4.5, 9.8, .2), True),
        'log_profundidad': histograma(np.log1p(X.loc[m, 'depth']), 35, True),
    }
ruta = raiz / 'resultados' / 'eda_paper.json'
if ruta.exists():
    raise SystemExit(f'El archivo ya existe: {ruta}; no se sobrescribe.')
ruta.write_text(json.dumps(res, ensure_ascii=False, indent=2, allow_nan=False) + '\n', encoding='utf-8')
print('Registrados agregados de entrenamiento:', ruta)
