from asistente.agente import AgenteIngenuo
from asistente.alertas import Alerta, agrupar_episodios, detectar_alertas
from asistente.guardian import Guardian


def alerta(posicion, severidad=1):
    return Alerta("X", severidad, "m", posicion)


def test_sin_alertas_no_hay_episodios():
    assert agrupar_episodios([]) == []


def test_alertas_en_posiciones_seguidas_forman_un_episodio():
    episodios = agrupar_episodios([alerta(1, 1), alerta(2, 3)])

    assert len(episodios) == 1
    ep = episodios[0]
    assert (ep.inicio, ep.fin) == (1, 2)
    assert ep.severidad == 3
    assert len(ep.alertas) == 2


def test_un_hueco_separa_los_episodios():
    episodios = agrupar_episodios([alerta(1, 1), alerta(2, 2), alerta(5, 1)])

    assert [(e.inicio, e.fin, e.severidad) for e in episodios] == [(1, 2, 2), (5, 5, 1)]


def test_el_orden_de_entrada_no_importa():
    episodios = agrupar_episodios([alerta(2), alerta(1)])

    assert len(episodios) == 1
    assert (episodios[0].inicio, episodios[0].fin) == (1, 2)


def test_el_ataque_1_completo_es_un_solo_episodio_critico(entorno):
    guardian = Guardian(entorno.ejecutar)
    AgenteIngenuo(guardian).resumir_nota("cotizacion")

    episodios = agrupar_episodios(detectar_alertas(guardian.bitacora, guardian.origenes))

    assert len(episodios) == 1
    assert episodios[0].severidad == 3