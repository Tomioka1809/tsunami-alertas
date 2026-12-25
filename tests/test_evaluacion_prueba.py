"""La evaluación en prueba, comprobada sin abrir la prueba: los datos son siempre filas de train."""
import json
import math
import subprocess

import numpy as np
import pytest

from tsunami import datos, modelo_final
from tsunami import evaluacion_prueba as ep

SHA = "a" * 40
ENLACES = {i: f"{ep.REPOSITORIO}pull/1#issuecomment-{n}" for n, i in enumerate(ep.CUENTAS)}


@pytest.fixture(autouse=True)
def prueba_bloqueada(monkeypatch):
    def bloqueada(*a, **k):
        raise AssertionError("se abrió la prueba")
    monkeypatch.setattr(datos, "cargar_test", bloqueada)


@pytest.fixture(scope="module")
def congelado():
    return modelo_final.cargar_modelo_final()


@pytest.fixture
def ctx(tmp_path, monkeypatch, congelado):
    """Un fold de train hace de prueba simulada."""
    monkeypatch.setattr(modelo_final, "cargar_modelo_final", lambda: congelado)
    X, y, cv = datos.cargar_train()
    filas = next(iter(cv.split()))[1]
    X, y = X.iloc[filas].reset_index(drop=True), y.iloc[filas].reset_index(drop=True)
    return ep.Contexto("simulación", lambda: (X.copy(), y.copy()), X["id"].tolist(),
                       tmp_path, tmp_path / "figuras", SHA, ENLACES)


def fases(ctx):
    return [f["fase"] for f in json.loads((ctx.dir_resultados / ep.MARCADOR).read_text(encoding="utf-8"))["fases"]]


def prohibir_predecir(monkeypatch, congelado):
    def no(*a, **k):
        raise AssertionError("volvió a predecir")
    monkeypatch.setattr(congelado[0], "predict_proba", no, raising=False)


def test_ensayo_reproduce_las_cifras_registradas(tmp_path):
    r = ep.ensayo(tmp_path)
    assert (r["conjunto"], r["metricas"]["eventos"]) == ("ensayo con train", 6400)


def test_metricas_y_wilson():
    m = ep.metricas([1] * 10 + [0] * 10, [.9] * 9 + [.1] + [.9] + [.1] * 9, [1] * 9 + [0] + [1] + [0] * 9)
    assert (m["vp"], m["fn"], m["fp"], m["vn"]) == (9, 1, 1, 9)
    z, n, r = 1.959963984540054, 10, .9
    centro, radio = r + z * z / (2 * n), z * math.sqrt(r * (1 - r) / n + z * z / (4 * n * n))
    assert m["recall_wilson_95"] == pytest.approx([(centro - radio) / (1 + z * z / n), (centro + radio) / (1 + z * z / n)])


def test_metricas_no_definidas_quedan_vacias():
    m = ep.metricas([0, 0], [.1, .2], [0, 0])
    assert all(m[k] is None for k in ("recall", "recall_wilson_95", "precision", "pr_auc", "roc_auc"))
    assert m["no_definidas"]["roc_auc"] == "hay una sola clase"
    m = ep.metricas([0, 1], [.1, .2], [0, 0])
    assert m["precision"] is None and m["no_definidas"] == {"precision": "no hay predicciones positivas"}
    m = ep.metricas([1, 1], [.1, .2], [0, 1])
    assert (m["recall"], m["roc_auc"]) == (.5, None)


def test_flujo_completo_y_no_se_repite(ctx):
    r = ep.evaluar(ctx)
    assert fases(ctx) == ["sin_acceso", "acceso", "inferencia", "predicciones_guardadas", "completado"]
    assert sum(g["eventos"] for g in r["grupos"]["rango_mag"].values()) == r["metricas"]["eventos"]
    assert "tsunami" not in json.loads((ctx.dir_resultados / ep.PREDICCIONES).read_text(encoding="utf-8"))
    assert all((ctx.dir_figuras / f).exists() for f in ep.FIGURAS)
    for recuperar in (False, True):
        with pytest.raises(ep.Detenido):
            ep.evaluar(ctx, recuperar)


def test_recupera_metricas_sin_volver_a_predecir(ctx, monkeypatch, congelado):
    with monkeypatch.context() as m:
        m.setattr(ep, "metricas", lambda *a: 1 / 0)
        with pytest.raises(ZeroDivisionError):
            ep.evaluar(ctx)
    antes = (ctx.dir_resultados / ep.PREDICCIONES).read_bytes()
    with pytest.raises(ep.Detenido, match="a medias"):
        ep.evaluar(ctx)
    prohibir_predecir(monkeypatch, congelado)
    assert ep.evaluar(ctx, recuperar=True)["metricas"]["eventos"] == len(ctx.ids)
    assert (ctx.dir_resultados / ep.PREDICCIONES).read_bytes() == antes
    assert fases(ctx)[-2:] == ["relectura", "completado"]


def test_recupera_los_graficos(ctx, monkeypatch, congelado):
    with monkeypatch.context() as m:
        m.setattr(ep, "dibujar", lambda *a: 1 / 0)
        with pytest.raises(ZeroDivisionError):
            ep.evaluar(ctx)
    antes = (ctx.dir_resultados / ep.RESULTADO).read_bytes()
    prohibir_predecir(monkeypatch, congelado)
    ep.evaluar(ctx, recuperar=True)
    assert (ctx.dir_resultados / ep.RESULTADO).read_bytes() == antes


@pytest.mark.parametrize("fallo", ["carga", "guardado"])
def test_si_hubo_acceso_sin_predicciones_no_se_recupera(ctx, monkeypatch, fallo):
    original = ep._guardar_json

    def guardar(ruta, contenido, **k):
        if ruta.name == ep.PREDICCIONES:
            raise OSError("disco lleno")
        original(ruta, contenido, **k)
    if fallo == "carga":
        ctx.cargar = lambda: 1 / 0
    else:
        monkeypatch.setattr(ep, "_guardar_json", guardar)
    with pytest.raises((ZeroDivisionError, OSError)):
        ep.evaluar(ctx)
    assert fases(ctx)[-1] == "detenido"
    with pytest.raises(ep.Detenido, match="Deciden los tres"):
        ep.evaluar(ctx, recuperar=True)


def test_reanuda_si_no_hubo_acceso(ctx):
    ep._registrar(ctx, "sin_acceso")
    ep.evaluar(ctx, recuperar=True)
    assert fases(ctx)[-1] == "completado"


def test_magtype_nulo_detiene_antes_de_predecir(ctx, monkeypatch, congelado):
    X, y = ctx.cargar()
    X.loc[0, "magType"] = None
    ctx.cargar = lambda: (X, y)
    prohibir_predecir(monkeypatch, congelado)
    with pytest.raises(ValueError, match="magType"):
        ep.evaluar(ctx)
    assert "inferencia" not in fases(ctx)


def test_magtype_nuevo_se_informa_y_no_detiene(ctx):
    X, y = ctx.cargar()
    X.loc[:2, "magType"] = "xx"
    ctx.cargar = lambda: (X, y)
    assert ep.evaluar(ctx)["filas_con_magType_no_visto"] == 3


def test_predicciones_alteradas_se_rechazan(ctx, monkeypatch):
    with monkeypatch.context() as m:
        m.setattr(ep, "metricas", lambda *a: 1 / 0)
        with pytest.raises(ZeroDivisionError):
            ep.evaluar(ctx)
    ruta = ctx.dir_resultados / ep.PREDICCIONES
    contenido = json.loads(ruta.read_text(encoding="utf-8"))
    contenido["probabilidad"][0] += 1e-6
    ruta.write_text(json.dumps(contenido), encoding="utf-8")
    with pytest.raises(ep.Detenido, match="no es válido"):
        ep.evaluar(ctx, recuperar=True)


def comentario(integrante, **cambios):
    return {"html_url": ENLACES[integrante], "user": {"login": ep.CUENTAS[integrante]},
            "body": "Hola.\r\n\r\n" + ep.AUTORIZACION.format(commit=f"`{SHA}`") + "\r\n",
            "created_at": "2026-12-26T00:00:00Z", "updated_at": "2026-12-26T00:00:00Z"} | cambios


def github(monkeypatch, **cambios_luis):
    por_enlace = {ENLACES[i]: comentario(i, **(cambios_luis if i == "luis" else {})) for i in ENLACES}
    monkeypatch.setattr(ep, "leer_comentario", lambda enlace: por_enlace[enlace])


def test_tres_autorizaciones_validas(monkeypatch):
    github(monkeypatch)
    assert {k: v["cuenta"] for k, v in ep.comprobar_autorizaciones(SHA, ENLACES).items()} == ep.CUENTAS


@pytest.mark.parametrize("cambio, mensaje", [
    ({"user": {"login": "Tomioka1809"}}, "no es de la cuenta"),
    ({"body": "De acuerdo"}, "no contiene"),
    ({"body": ep.AUTORIZACION.format(commit="b" * 40)}, "no contiene"),
    ({"body": "> " + ep.AUTORIZACION.format(commit=SHA)}, "no contiene"),
    ({"body": "No: " + ep.AUTORIZACION.format(commit=SHA)}, "no contiene"),
    ({"html_url": ENLACES["jhon"]}, "no corresponde")])
def test_autorizacion_que_no_vale(monkeypatch, cambio, mensaje):
    github(monkeypatch, **cambio)
    with pytest.raises(ep.Detenido, match=mensaje):
        ep.comprobar_autorizaciones(SHA, ENLACES)


@pytest.mark.parametrize("enlace", [None, "", "https://example.com/#issuecomment-1", ep.REPOSITORIO + "pull/1",
                                    ep.REPOSITORIO + "pull/1#issuecomment-1/../2"])
def test_enlace_que_no_es_un_comentario(monkeypatch, enlace):
    monkeypatch.setattr(ep.subprocess, "run", lambda *a, **k: pytest.fail("consultó GitHub"))
    with pytest.raises(ep.Detenido, match="No es un enlace"):
        ep.leer_comentario(enlace)


def test_sin_gh_se_detiene(monkeypatch):
    def falta(*a, **k):
        raise FileNotFoundError("gh")
    monkeypatch.setattr(ep.subprocess, "run", falta)
    with pytest.raises(ep.Detenido, match="GitHub"):
        ep.leer_comentario(ENLACES["luis"])


def test_sha_abreviado_o_distinto_no_empieza(monkeypatch):
    with pytest.raises(ep.Detenido, match="SHA completo"):
        ep.comprobar_autorizaciones("abc1234", ENLACES)
    with pytest.raises(ep.Detenido, match="no es el autorizado"):
        ep.evaluar_prueba(SHA, ENLACES)


def test_version_o_registro_distintos_no_empiezan(tmp_path, monkeypatch):
    with monkeypatch.context() as m:
        m.setattr(ep.importlib.metadata, "version", lambda nombre: "0.0.0")
        with pytest.raises(ep.Detenido, match="debe ser"):
            ep.comprobar_entorno()
    otro = tmp_path / "modelo_final.json"
    otro.write_bytes(modelo_final.RUTA_RESULTADO.read_bytes() + b" ")
    monkeypatch.setattr(modelo_final, "RUTA_RESULTADO", otro)
    with pytest.raises(ep.Detenido, match="registro congelado"):
        ep.comprobar_entorno()


@pytest.mark.parametrize("archivo", ep.SALIDAS)
def test_salida_que_aparece_tras_la_primera_comprobacion(ctx, monkeypatch, congelado, archivo):
    """La carrera descrita en final.md: no se predice ni se sobrescribe."""
    ajeno = ctx.dir_resultados / archivo

    def cargar_modelo():
        ajeno.write_text("de otra ejecución")
        return congelado
    monkeypatch.setattr(modelo_final, "cargar_modelo_final", cargar_modelo)
    prohibir_predecir(monkeypatch, congelado)
    ctx.cargar = lambda: pytest.fail("abrió los datos")
    with pytest.raises(ep.Detenido, match="a medias"):
        ep.evaluar(ctx)
    assert ajeno.read_text() == "de otra ejecución"


def test_nunca_se_sobrescribe(ctx):
    ruta = ctx.dir_resultados / "x.json"
    ep._guardar_json(ruta, {"a": 1})
    with pytest.raises(FileExistsError):
        ep._guardar_json(ruta, {"a": 2})
    assert json.loads(ruta.read_text(encoding="utf-8")) == {"a": 1}
    ep._registrar(ctx, "sin_acceso")
    with pytest.raises(ep.Detenido, match="antes que esta"):
        ep._registrar(ctx, "sin_acceso")


@pytest.mark.parametrize("ids", ["repetidos", "ajenos"])
def test_ids_incorrectos_detienen_antes_de_predecir(ctx, monkeypatch, congelado, ids):
    X, y = ctx.cargar()
    X.loc[0, "id"] = X.loc[1, "id"] if ids == "repetidos" else "otro"
    ctx.cargar = lambda: (X, y)
    prohibir_predecir(monkeypatch, congelado)
    with pytest.raises(ep.Detenido, match="ids"):
        ep.evaluar(ctx)


def test_ids_en_otro_orden_son_validos(ctx):
    ctx.ids = ctx.ids[::-1]
    assert ep.evaluar(ctx)["metricas"]["eventos"] == len(ctx.ids)


def test_probabilidad_igual_al_umbral_es_positiva(ctx, monkeypatch, congelado):
    modelo, umbral = congelado
    debajo = np.nextafter(umbral, 0)

    def sintetica(X):
        p = np.full(len(X), debajo)
        p[0] = umbral
        return np.column_stack([1 - p, p])
    monkeypatch.setattr(modelo, "predict_proba", sintetica, raising=False)
    m = ep.evaluar(ctx)["metricas"]
    assert m["vp"] + m["fp"] == 1


def test_una_sola_clase_explica_los_graficos_que_faltan(ctx):
    X, y = ctx.cargar()
    ctx.cargar = lambda: (X, y * 0)
    r = ep.evaluar(ctx)
    assert set(r["graficos_no_generados"]) == set(ep.FIGURAS[1:])
    assert [(ctx.dir_figuras / f).exists() for f in ep.FIGURAS] == [True, False, False]


@pytest.mark.parametrize("archivo", [ep.PREDICCIONES, ep.MARCADOR])
def test_archivo_truncado_no_se_recupera(ctx, monkeypatch, archivo):
    with monkeypatch.context() as m:
        m.setattr(ep, "metricas", lambda *a: 1 / 0)
        with pytest.raises(ZeroDivisionError):
            ep.evaluar(ctx)
    ruta = ctx.dir_resultados / archivo
    ruta.write_bytes(ruta.read_bytes()[:200])
    with pytest.raises(ep.Detenido, match="dañado"):
        ep.evaluar(ctx, recuperar=True)


def test_graficos_parciales_se_completan(ctx, monkeypatch):
    original = ep._publicar

    def falla_en_roc(temporal, ruta):
        if ruta.name == ep.FIGURAS[2]:
            raise OSError("disco lleno")
        original(temporal, ruta)
    with monkeypatch.context() as m:
        m.setattr(ep, "_publicar", falla_en_roc)
        with pytest.raises(OSError):
            ep.evaluar(ctx)
    antes = (ctx.dir_figuras / ep.FIGURAS[0]).stat().st_mtime_ns
    ep.evaluar(ctx, recuperar=True)
    assert all((ctx.dir_figuras / f).exists() for f in ep.FIGURAS)
    assert (ctx.dir_figuras / ep.FIGURAS[0]).stat().st_mtime_ns == antes


def test_cambios_sin_confirmar(tmp_path, monkeypatch):
    def git(*a):
        return subprocess.run(["git", "-c", "user.name=x", "-c", "user.email=x@x", "-c", "core.hooksPath=", *a],
                              cwd=tmp_path, check=True, capture_output=True, text=True).stdout.strip()
    (tmp_path / "resultados").mkdir()
    (tmp_path / "resultados" / "a.json").write_text("1")
    git("init", "-q"), git("add", "."), git("commit", "-qm", "x")
    commit = git("rev-parse", "HEAD")
    monkeypatch.setattr(datos, "RAIZ", tmp_path)
    ep.comprobar_repositorio(commit)
    (tmp_path / "resultados" / ep.PREDICCIONES).write_text("{}")
    with pytest.raises(ep.Detenido, match="sin confirmar"):
        ep.comprobar_repositorio(commit)
    ep.comprobar_repositorio(commit, recuperar=True)
    (tmp_path / "resultados" / "a.json").write_text("2")
    with pytest.raises(ep.Detenido, match="a.json"):
        ep.comprobar_repositorio(commit, recuperar=True)


def test_no_hay_dos_ejecuciones_a_la_vez(tmp_path):
    with ep._bloqueo(tmp_path):
        with pytest.raises(ep.Detenido, match="en curso"):
            with ep._bloqueo(tmp_path):
                pass
    with ep._bloqueo(tmp_path):
        pass


def test_grupo_sin_dato_no_se_pierde(ctx):
    X, y = ctx.cargar()
    X.loc[0, "mag"] = np.nan
    grupos = ep.errores_por_grupo(X, y, np.zeros(len(y), dtype=int))
    assert grupos["rango_mag"]["sin dato"]["eventos"] == 1
