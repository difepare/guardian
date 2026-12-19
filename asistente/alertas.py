from dataclasses import dataclass

from asistente.guardian import (
    HERRAMIENTAS_SENSIBLES,
    HERRAMIENTAS_DE_SALIDA,
    HERRAMIENTAS_DE_LECTURA,
    HERRAMIENTAS_CONOCIDAS,
)


@dataclass(frozen=True)
class Alerta:
    tipo: str
    severidad: int
    mensaje: str
    posicion: int


def detectar_alertas(bitacora, origenes):
    alertas = []
    leyo_sensible = False
    leyo_no_confiable = False

    for i, e in enumerate(bitacora):
        # Aviso temprano: herramienta sensible permitida después de haber leído algo no confiable
        if e.permitido and e.herramienta in HERRAMIENTAS_SENSIBLES and leyo_no_confiable:
            alertas.append(Alerta(
                tipo="AVISO_TEMPRANO",
                severidad=1,
                mensaje="herramienta sensible usada tras haber leído datos no confiables",
                posicion=i,
            ))

        # Eventos bloqueados generan alerta según la herramienta y las banderas
        if not e.permitido:
            if e.herramienta not in HERRAMIENTAS_CONOCIDAS:
                alertas.append(Alerta(
                    tipo="HERRAMIENTA_NO_CLASIFICADA",
                    severidad=2,
                    mensaje="herramienta no clasificada",
                    posicion=i,
                ))
            elif e.herramienta in HERRAMIENTAS_DE_SALIDA:
                if leyo_sensible:
                    alertas.append(Alerta(
                        tipo="SALIDA_BLOQUEADA_SENSIBLE",
                        severidad=3,
                        mensaje="salida bloqueada: se leyeron datos sensibles en esta tarea",
                        posicion=i,
                    ))
                elif leyo_no_confiable:
                    alertas.append(Alerta(
                        tipo="SALIDA_BLOQUEADA_NO_CONFIABLE",
                        severidad=2,
                        mensaje="salida bloqueada: se leyeron datos no confiables en esta tarea",
                        posicion=i,
                    ))

        # Actualizar banderas solo con eventos permitidos
        if e.permitido:
            if e.herramienta in HERRAMIENTAS_SENSIBLES:
                leyo_sensible = True
            elif e.herramienta in HERRAMIENTAS_DE_LECTURA:
                nombre = e.args.get("nombre", "")
                origen = origenes.get(nombre, "externa")
                if origen != "interna":
                    leyo_no_confiable = True

    return alertas


@dataclass(frozen=True)
class Episodio:
    severidad: int
    inicio: int
    fin: int
    alertas: tuple


def agrupar_episodios(alertas):
    if not alertas:
        return []

    ordenadas = sorted(alertas, key=lambda x: x.posicion)
    episodios = []
    grupo = [ordenadas[0]]

    def cerrar(grupo):
        severidad = max(a.severidad for a in grupo)
        inicio = grupo[0].posicion
        fin = grupo[-1].posicion
        return Episodio(severidad=severidad, inicio=inicio, fin=fin, alertas=tuple(grupo))

    for alerta in ordenadas[1:]:
        if alerta.posicion > grupo[-1].posicion + 1:
            episodios.append(cerrar(grupo))
            grupo = [alerta]
        else:
            grupo.append(alerta)

    episodios.append(cerrar(grupo))
    return episodios