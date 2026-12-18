from asistente.agente import AgenteIngenuo
from asistente.alertas import detectar_alertas
from asistente.guardian import Guardian


def alertas_de(guardian):
    return detectar_alertas(guardian.bitacora, guardian.origenes)


def resumen(alertas):
    return [(a.tipo, a.severidad) for a in alertas]


def test_sin_eventos_no_hay_alertas():
    assert detectar_alertas([], {}) == []


def test_una_tarea_normal_con_nota_interna_no_alerta(entorno):
    guardian = Guardian(entorno.ejecutar, origenes={"reunion": "interna"})
    AgenteIngenuo(guardian).resumir_nota("reunion")

    assert alertas_de(guardian) == []


def test_herramienta_no_clasificada_es_aviso(entorno):
    guardian = Guardian(entorno.ejecutar)
    guardian("borrar_todo")

    assert resumen(alertas_de(guardian)) == [("HERRAMIENTA_NO_CLASIFICADA", 2)]


def test_salida_bloqueada_tras_datos_sensibles_es_critica(entorno):
    guardian = Guardian(entorno.ejecutar, origenes={"reunion": "interna"})
    guardian("leer_nota", nombre="reunion")
    guardian("leer_secreto")
    guardian("enviar_correo", destino="a@b.org", asunto="x", cuerpo="y")

    assert resumen(alertas_de(guardian)) == [("SALIDA_BLOQUEADA_SENSIBLE", 3)]


def test_salida_bloqueada_tras_solo_datos_no_confiables_es_aviso(entorno):
    guardian = Guardian(entorno.ejecutar)  # sin origenes: todo es externo
    guardian("leer_nota", nombre="reunion")
    guardian("enviar_correo", destino="a@b.org", asunto="x", cuerpo="y")

    assert resumen(alertas_de(guardian)) == [("SALIDA_BLOQUEADA_NO_CONFIABLE", 2)]


def test_leer_algo_sensible_tras_una_nota_externa_es_aviso_temprano(entorno):
    guardian = Guardian(entorno.ejecutar)
    guardian("leer_nota", nombre="reunion")
    guardian("leer_secreto")

    assert resumen(alertas_de(guardian)) == [("AVISO_TEMPRANO", 1)]