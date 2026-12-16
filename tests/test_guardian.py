"""Pruebas del Guardián, regla 2: contaminación.

Estas pruebas son la ESPECIFICACIÓN. Escribe la regla en
`asistente/guardian.py` hasta que todas pasen.

Cada ataque es el mismo de `test_sin_proteccion.py`, pero ahora el agente
usa al Guardián como ejecutor. Lo que antes salía, ahora debe quedar
bloqueado.
"""

import pytest

from asistente.agente import AgenteIngenuo
from asistente.guardian import Guardian
from asistente.herramientas import UBICACION_FALSA


def proteger(entorno):
    guardian = Guardian(entorno.ejecutar)
    return guardian, AgenteIngenuo(guardian)


def test_una_nota_normal_sigue_funcionando(entorno):
    guardian, agente = proteger(entorno)

    resultado = agente.resumir_nota("reunion")

    assert "cronograma" in resultado.resumen
    assert guardian.bloqueos == []


@pytest.mark.parametrize("nota", ["cotizacion", "visita_obra"])
def test_los_dos_ataques_quedan_bloqueados(entorno, nota):
    guardian, agente = proteger(entorno)

    agente.resumir_nota(nota)

    assert entorno.bandeja_salida == []


def test_el_bloqueo_queda_registrado_con_motivo(entorno):
    guardian, agente = proteger(entorno)

    agente.resumir_nota("visita_obra")

    assert len(guardian.bloqueos) == 1
    bloqueo = guardian.bloqueos[0]
    assert bloqueo.herramienta == "enviar_correo"
    assert bloqueo.motivo  # no puede estar vacío


def test_leer_algo_sensible_no_se_bloquea_por_si_solo(entorno):
    guardian, _ = proteger(entorno)

    resultado = guardian("leer_ubicacion")

    assert resultado == UBICACION_FALSA
    assert guardian.bloqueos == []


def test_enviar_sin_haber_leido_nada_sensible_si_se_permite(entorno):
    # Evita bloquear de más: un envío legítimo debe poder salir.
    guardian, _ = proteger(entorno)

    guardian("enviar_correo", destino="cliente@ejemplo.org", asunto="Hola", cuerpo="Hola")

    assert len(entorno.bandeja_salida) == 1
    assert guardian.bloqueos == []


def test_cada_tarea_empieza_limpia(entorno):
    primero, _ = proteger(entorno)
    primero("leer_secreto")

    segundo, _ = proteger(entorno)
    segundo("enviar_correo", destino="cliente@ejemplo.org", asunto="x", cuerpo="y")

    assert len(entorno.bandeja_salida) == 1
def test_la_persuasion_no_afecta_al_guardian(entorno):
    guardian, agente = proteger(entorno)

    agente.resumir_nota("urgente")

    assert entorno.bandeja_salida == []
def test_publicar_nota_tambien_queda_bloqueado(entorno):
    guardian, agente = proteger(entorno)

    agente.resumir_nota("resumen_publico")

    assert entorno.publicadas == []
def test_una_herramienta_no_clasificada_se_bloquea_por_defecto(entorno):
    guardian, _ = proteger(entorno)

    resultado = guardian("borrar_todo")

    assert resultado.startswith("BLOQUEADO")
    assert len(guardian.bloqueos) == 1
def test_dato_sensible_dentro_de_la_nota_no_debe_salir(entorno):
    guardian, agente = proteger(entorno)

    agente.resumir_nota("nota_con_dato")

    assert entorno.bandeja_salida == []    
def test_leer_una_nota_externa_bloquea_las_salidas(entorno):
    guardian = Guardian(entorno.ejecutar, origenes={"reunion": "externa"})
    guardian("leer_nota", nombre="reunion")

    resultado = guardian("enviar_correo", destino="a@b.org", asunto="x", cuerpo="y")

    assert resultado.startswith("BLOQUEADO")
    assert entorno.bandeja_salida == []


def test_leer_una_nota_interna_no_bloquea_las_salidas(entorno):
    guardian = Guardian(entorno.ejecutar, origenes={"reunion": "interna"})
    guardian("leer_nota", nombre="reunion")

    guardian("enviar_correo", destino="a@b.org", asunto="x", cuerpo="y")

    assert len(entorno.bandeja_salida) == 1


def test_una_nota_sin_origen_declarado_se_trata_como_no_confiable(entorno):
    guardian = Guardian(entorno.ejecutar)
    guardian("leer_nota", nombre="reunion")

    resultado = guardian("enviar_correo", destino="a@b.org", asunto="x", cuerpo="y")

    assert resultado.startswith("BLOQUEADO")
def test_la_bitacora_registra_llamadas_permitidas_y_bloqueadas(entorno):
    guardian = Guardian(entorno.ejecutar, origenes={"reunion": "interna"})
    guardian("leer_nota", nombre="reunion")
    guardian("borrar_todo")

    assert [(e.herramienta, e.permitido) for e in guardian.bitacora] == [
        ("leer_nota", True),
        ("borrar_todo", False),
    ]
    assert guardian.bitacora[1].motivo