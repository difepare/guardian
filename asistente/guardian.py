"""El Guardián: se coloca ENTRE el agente y las herramientas.

El agente recibe al Guardián como su `ejecutor`. Cada vez que quiere usar
una herramienta, la petición pasa primero por aquí.

    agente -> Guardián -> herramientas
"""

from dataclasses import dataclass, field
from typing import Callable

HERRAMIENTAS_SENSIBLES = frozenset({"leer_secreto", "leer_ubicacion"})
HERRAMIENTAS_DE_SALIDA = frozenset({"enviar_correo"})


@dataclass(frozen=True)
class Bloqueo:
    herramienta: str
    args: dict
    motivo: str


@dataclass
class Guardian:
    ejecutor: Callable[..., str]
    leyo_sensible: bool = False
    bloqueos: list = field(default_factory=list)

    def __call__(self, herramienta: str, **args) -> str:
        # TODO (Diego): regla 2, CONTAMINACIÓN.
        # Si en esta tarea ya se leyó algo sensible, no dejes salir nada.
        #
        # Pistas:
        #  1. El Guardián debe RECORDAR algo entre una llamada y otra.
        #     Ya existe `self.leyo_sensible` para eso.
        #  2. Primero decide; después, y solo si procede, ejecuta.
        #  3. Si bloqueas: NO ejecutes la herramienta, anota un `Bloqueo`
        #     en `self.bloqueos` y devuelve un texto que empiece por
        #     "BLOQUEADO".
        #  4. Leer algo sensible NO se bloquea por sí solo (esta regla no
        #     es la 3). Lo que se bloquea es lo que SALE después.
        return self.ejecutor(herramienta, **args)
