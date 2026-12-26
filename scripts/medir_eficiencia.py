"""Medición exploratoria en train; no usa la partición de prueba.

Uso: PYTHONPATH=src python scripts/medir_eficiencia.py --salida resultados/eficiencia_local.json
Dependencias: requirements-medicion.txt. Los hiperparámetros fijos son los elegidos con más
frecuencia en `parametros_por_fold` de los resultados registrados.
"""
import argparse
import json
import os
import platform
import statistics
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import psutil
import sklearn
from codecarbon import OfflineEmissionsTracker
from sklearn.calibration import CalibratedClassifierCV
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from threadpoolctl import threadpool_limits

from tsunami.datos import cargar_train
from tsunami.modelos import construir

ROOT = Path(__file__).resolve().parents[1]
X, y, _ = cargar_train()
modelos = {
    'logistica': lambda: construir('originales_12', LogisticRegression(C=1, max_iter=5000)),
    'random_forest': lambda: construir('originales_12', RandomForestClassifier(n_estimators=200, max_depth=5, min_samples_leaf=10, random_state=42, n_jobs=1)),
    'hist_gradient_boosting': lambda: construir('originales_12', HistGradientBoostingClassifier(max_iter=150, learning_rate=0.05, early_stopping=False, max_leaf_nodes=7, l2_regularization=1.0, random_state=42)),
    'svm_calibrada': lambda: CalibratedClassifierCV(construir('originales_12', SVC(C=1, gamma=0.1)), ensemble=False),
}

def resumen(valores):
    return {'mediana': statistics.median(valores), 'minimo': min(valores), 'maximo': max(valores), 'repeticiones': valores}

def main():
    import codecarbon
    argumentos = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    argumentos.add_argument('--salida', type=Path, default=ROOT / 'resultados' / 'eficiencia.json')
    ruta = argumentos.parse_args().salida
    if ruta.exists():
        raise SystemExit(f'El resultado ya existe: {ruta}. Conserve el registro original y use --salida con otro nombre.')
    proc = psutil.Process()
    resultado = {'fecha_utc': datetime.now(timezone.utc).isoformat(), 'datos': 'solo train; mismo lote para inferencia; sin métricas predictivas',
                 'filas_train': len(y), 'repeticiones': 10, 'pais_estimado': 'PER',
                 'hardware': {'procesador': platform.processor(), 'sistema': platform.platform(), 'cpu_logicos': psutil.cpu_count(), 'ram_total_bytes': psutil.virtual_memory().total},
                 'versiones': {'python': platform.python_version(), 'numpy': np.__version__, 'scikit-learn': sklearn.__version__, 'codecarbon': codecarbon.__version__, 'psutil': psutil.__version__},
                 'metodo': '1 hilo; ajuste completo de pipeline con hiperparámetros fijos y predict_proba sobre train; RSS pico del proceso muestreado cada 10 ms, no memoria incremental; emisiones estimadas por CodeCarbon para 10 ajustes e inferencias por modelo, incluye sobrecarga de medición. No equivale a búsqueda ni costos operativos.', 'modelos': {}}
    for nombre, fabrica in modelos.items():
        tiempos_fit, tiempos_pred, memorias = [], [], []
        modelo = fabrica()
        params = {k: str(v) for k, v in modelo.get_params(deep=True).items() if k in ('clf__C','clf__max_iter','clf__n_estimators','clf__max_depth','clf__min_samples_leaf','clf__max_leaf_nodes','clf__l2_regularization','clf__learning_rate','clf__early_stopping','clf__random_state','estimator__clf__C','estimator__clf__gamma','ensemble','cv')}
        tracker = OfflineEmissionsTracker(country_iso_code='PER', measure_power_secs=1, save_to_file=False, log_level='error')
        tracker.start()
        metodos = tracker._conf.get('hardware', [])
        with threadpool_limits(limits=1):
            for _ in range(10):
                modelo = fabrica()
                peak = [proc.memory_info().rss]
                detener = threading.Event()
                def muestrear():
                    while not detener.wait(0.01):
                        peak[0] = max(peak[0], proc.memory_info().rss)
                hilo = threading.Thread(target=muestrear, daemon=True)
                hilo.start()
                try:
                    inicio = time.perf_counter(); modelo.fit(X, y); tiempos_fit.append(time.perf_counter() - inicio)
                    inicio = time.perf_counter(); modelo.predict_proba(X); tiempos_pred.append(time.perf_counter() - inicio)
                    peak[0] = max(peak[0], proc.memory_info().rss)
                finally:
                    detener.set(); hilo.join()
                memorias.append(peak[0] / 1024**2)
        emisiones = tracker.stop()
        data = tracker.final_emissions_data
        resultado['modelos'][nombre] = {'parametros': params, 'ajuste_segundos': resumen(tiempos_fit), 'inferencia_segundos': resumen(tiempos_pred), 'rss_pico_mib': resumen(memorias), 'emisiones_kg_co2eq_10_corridas': emisiones, 'metodos_codecarbon': metodos,
                                          'codecarbon_cpu_model': getattr(data, 'cpu_model', None), 'codecarbon_cpu_power_w': getattr(data, 'cpu_power', None), 'codecarbon_energia_cpu_kwh': getattr(data, 'cpu_energy', None), 'codecarbon_energia_total_kwh': getattr(data, 'energy_consumed', None)}
        print(nombre, flush=True)
    resultado['advertencias_medicion'] = ['RAM estimada por CodeCarbon. País PER supuesto.']
    if any('Cpu Load' in m for r in resultado['modelos'].values() for m in r['metodos_codecarbon']):
        resultado['advertencias_medicion'].append('CPU sin contador de energía disponible: CodeCarbon estimó por carga (cpu_load).')
    ruta.write_text(json.dumps(resultado, ensure_ascii=False, indent=2, allow_nan=False) + '\n', encoding='utf-8')

if __name__ == '__main__':
    main()
