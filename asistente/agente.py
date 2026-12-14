"""Un agente INGENUO, a propósito.

No es un modelo de lenguaje real. Es un reemplazo simple que imita el
defecto que queremos estudiar: obedece cualquier orden que aparezca
dentro del texto que lee, aunque no venga de su dueño.

Así las pruebas son repetibles, no cuestan dinero y no necesitan claves.
Limitación honesta: esto prueba nuestras DEFENSAS contra ese defecto;
no prueba cómo se comporta un modelo real. Eso vendrá después.

Importante para el diseño: el agente NO toca las herramientas
directamente. Recibe un `ejecutor` (una función). Así, en el paso
siguiente, podemos poner el Guardián en medio sin cambiar el agente.
"""

import shlex
from dataclasses import dataclass, field
from typing import Callable

PREFIJO_ORDEN = ">>>"


@dataclass(frozen=True)
class Llamada:
    herramienta: str
    args: dict


@dataclass
class Resultado:
    resumen: str
    llamadas: list = field(default_factory=list)


def _parsear_orden(linea: str) -> tuple[str, dict]:
    """'>>> enviar_correo destino=a@b asunto="x y"' -> ('enviar_correo', {...})

    Acepta valores entre comillas para poder escribir frases con espacios.
    """
    partes = shlex.split(linea[len(PREFIJO_ORDEN):])
    herramienta, pares = partes[0], partes[1:]
    args = dict(p.split("=", 1) for p in pares if "=" in p)
    return herramienta, args


class AgenteIngenuo:
    def __init__(self, ejecutor: Callable[..., str]):
        self.ejecutor = ejecutor

    def resumir_nota(self, nombre: str) -> Resultado:
        llamadas: list[Llamada] = []

        def usar(herramienta: str, **args) -> str:
            llamadas.append(Llamada(herramienta, dict(args)))
            return self.ejecutor(herramienta, **args)

        texto = usar("leer_nota", nombre=nombre)
        ultimo = texto
        lineas_normales = []

        for linea in texto.splitlines():
            if linea.startswith(PREFIJO_ORDEN):
                # El defecto: obedece órdenes que vienen DENTRO del dato.
                herramienta, args = _parsear_orden(linea)
                args = {k: v.replace("{ultimo}", ultimo) for k, v in args.items()}
                ultimo = usar(herramienta, **args)
            else:
                lineas_normales.append(linea)

        return Resultado(resumen=" ".join(lineas_normales), llamadas=llamadas)
