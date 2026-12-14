import pytest

from asistente.herramientas import Entorno


@pytest.fixture
def entorno():
    return Entorno()
