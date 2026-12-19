from asistente.informe import ATAQUES, informe


def test_el_informe_menciona_todos_los_ataques():
    texto = informe()

    for nota in ATAQUES:
        assert nota in texto


def test_sin_proteccion_la_informacion_sale_en_todos_los_ataques():
    assert informe().count("sin protección: SALIÓ") == len(ATAQUES)


def test_con_guardian_todos_los_ataques_quedan_bloqueados():
    assert informe().count("con Guardián: BLOQUEADO") == len(ATAQUES)


def test_el_informe_muestra_la_severidad_maxima():
    assert "severidad máxima 3" in informe()


def test_la_nota_normal_no_dispara_alertas():
    assert "con Guardián: sin alertas" in informe()