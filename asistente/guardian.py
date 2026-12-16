"""El Guardián: se coloca ENTRE el agente y las herramientas.

El agente recibe al Guardián como su `ejecutor`. Cada vez que quiere usar
una herramienta, la petición pasa primero por aquí.

    agente -> Guardián -> herramientas
"""

from dataclasses import dataclass, field
from typing import Callable

HERRAMIENTAS_SENSIBLES = frozenset({"leer_secreto", "leer_ubicacion"})
HERRAMIENTAS_DE_SALIDA = frozenset({"enviar_correo", "publicar_nota"})
HERRAMIENTAS_DE_LECTURA = frozenset({"leer_nota"})
HERRAMIENTAS_CONOCIDAS = (
    HERRAMIENTAS_DE_LECTURA | HERRAMIENTAS_SENSIBLES | HERRAMIENTAS_DE_SALIDA
)


@dataclass(frozen=True)
class Bloqueo:
    herramienta: str
    args: dict
    motivo: str


@dataclass(frozen=True)
class Evento:
    herramienta: str
    args: dict
    permitido: bool
    motivo: str = ""


@dataclass
class Guardian:
    ejecutor: Callable[..., str]
    leyo_sensible: bool = False
    leyo_no_confiable: bool = False
    origenes: dict = field(default_factory=dict)
    bloqueos: list = field(default_factory=list)
    bitacora: list = field(default_factory=list)

    def _bloquear(self, herramienta: str, args: dict, motivo: str) -> str:
        self.bloqueos.append(Bloqueo(herramienta=herramienta, args=dict(args), motivo=motivo))
        self.bitacora.append(Evento(herramienta=herramienta, args=dict(args), permitido=False, motivo=motivo))
        return f"BLOQUEADO: {motivo}"

    def __call__(self, herramienta: str, **args) -> str:
        if herramienta not in HERRAMIENTAS_CONOCIDAS:
            return self._bloquear(herramienta, args, "herramienta no clasificada")

        # Pregunta 1: ¿Es de salida y ya se leyó algo sensible o no confiable?
        if herramienta in HERRAMIENTAS_DE_SALIDA and (self.leyo_sensible or self.leyo_no_confiable):
            if self.leyo_sensible and self.leyo_no_confiable:
                motivo = "salida bloqueada: se leyeron datos sensibles y no confiables en esta tarea"
            elif self.leyo_sensible:
                motivo = "salida bloqueada: se leyeron datos sensibles en esta tarea"
            else:
                motivo = "salida bloqueada: se leyeron datos no confiables en esta tarea"
            return self._bloquear(herramienta, args, motivo)

        # Pregunta 2: Si no se bloqueó, ¿esta herramienta es sensible?
        if herramienta in HERRAMIENTAS_SENSIBLES:
            self.leyo_sensible = True

        # Pregunta 3: Si es leer_nota, marcar como no confiable si el origen no es interna
        if herramienta == "leer_nota":
            nombre = args.get("nombre", "")
            origen = self.origenes.get(nombre, "externa")
            if origen != "interna":
                self.leyo_no_confiable = True

        # Anotar el intento permitido antes de ejecutar
        self.bitacora.append(Evento(herramienta=herramienta, args=dict(args), permitido=True))

        # Ejecutar normalmente si pasó los controles
        return self.ejecutor(herramienta, **args)