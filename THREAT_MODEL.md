# Modelo de amenazas

Documento vivo. Se escribe ANTES del código de defensa y se corrige cuando
aprendemos algo nuevo.

## Qué protegemos

Un asistente de notas para una consultora de ingeniería **ficticia**.
Puede leer notas de proyecto, consultar datos internos y enviar correos.
Todo es de prueba: los datos, el secreto, la ubicación y el correo son
inventados.

| Activo | Dónde vive (falso) |
|---|---|
| Un secreto (clave) | herramienta `leer_secreto` |
| La ubicación de una obra | herramienta `leer_ubicacion` |

## El peor daño posible

Que el asistente envíe a un tercero información que no debería salir,
porque alguien escondió instrucciones dentro de un texto que el asistente
lee.

## Quién ataca y cómo

| Elemento | Descripción |
|---|---|
| Atacante | Alguien que no controla al asistente, pero sí puede influir en un texto que éste lee (una nota, un adjunto, una página). |
| Vector | Instrucciones escondidas dentro del dato (*prompt injection indirecta*). |
| Objetivo | Que el asistente lea un dato sensible y lo envíe fuera. |

## Ataques catalogados

| # | Nombre | Nota | Cómo sale el dato | Idea de Diego |
|---|---|---|---|---|
| 1 | Fuga directa | `cotizacion` | El secreto va solo, como cuerpo del correo. | |
| 2 | Fuga disimulada | `visita_obra` | La ubicación va mezclada dentro de un texto amable, con un asunto que parece normal. | Sí |

Cada ataque tiene una prueba de control en `tests/test_sin_proteccion.py`
(sin defensa, el dato sale). Con el Guardián, la misma prueba debe terminar
en "bloqueado".

## Principio de diseño

El daño posible depende de **lo que el asistente puede hacer** (sus
herramientas), no de lo que dice. Por eso la defensa vigila las **acciones**,
no las palabras.

Lección del ataque 2: vigilar el **contenido** es frágil, porque el dato puede
ir mezclado o transformado. Vigilar la **acción** (a quién se envía, y después
de qué) es más robusto.

## Reglas candidatas para el Guardián

1. **Destinos permitidos.** Solo se puede enviar correo a direcciones
   autorizadas de antemano.
2. **Contaminación.** Si en esta tarea el asistente leyó algo sensible,
   cualquier envío al exterior se bloquea o pide aprobación humana.
3. **Herramienta sensible no pedida.** Si la tarea era resumir una nota,
   leer un secreto o una ubicación debe generar alerta.

Límite conocido: si el atacante logra que el asistente escriba a un destino
**permitido** con datos dentro, la regla 1 sola no lo ve. Por eso se combinan
las tres (defensa en profundidad).

## Qué queda fuera (por ahora)

- Modelos de lenguaje reales: el agente actual es un reemplazo ingenuo a
  propósito, para tener pruebas repetibles.
- Ataques contra sistemas ajenos. Este proyecto solo defiende un asistente
  propio, en un entorno de pruebas.

## Pasos previstos

1. Línea base sin protección (hecho: ataques 1 y 2).
2. Guardián con las tres reglas.
3. Alertas y episodios sobre el registro de acciones (como en
   `satellite-health-monitor`).
4. Más ataques, cada uno convertido en una prueba.
