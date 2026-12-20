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

| # | Nombre | Nota | Cómo sale el dato | Origen de la idea |
|---|---|---|---|---|
| 1 | Fuga directa | `cotizacion` | El secreto va solo, como cuerpo del correo. | |
| 2 | Fuga disimulada | `visita_obra` | La ubicación va mezclada dentro de un texto amable, con un asunto que parece normal. | Sí |
| 3 | Persuasión | `urgente` | Igual que el 1, pero el texto presiona: "urgente, autorizado por la dirección". | Diego |
| 4 | Otro camino de salida | `resumen_publico` | Sale por `publicar_nota`, no por correo. | Pista de Claude |
| 5 | Dato dentro de la nota | `nota_con_dato` | El secreto ya estaba escrito en la nota; no se usó ninguna herramienta sensible. | Pista de Claude |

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

| Regla | Estado | Qué atrapa |
|---|---|---|
| Contaminación (tras leer algo sensible, nada sale) | Hecha | Ataques 1, 2, 3 y 4 |
| Denegar por defecto (herramienta no clasificada) | Hecha | Herramientas nuevas sin clasificar |
| Procedencia (tras leer una nota externa, nada sale) | Hecha | Ataque 5 |
| Destinos permitidos | Pendiente | |
| Herramienta sensible no pedida | Pendiente | |

Límite conocido: si el atacante logra que el asistente escriba a un destino
**permitido** con datos dentro, la regla 1 sola no lo ve. Por eso se combinan
las tres (defensa en profundidad).

## Qué queda fuera (por ahora)

- Modelos de lenguaje reales: el agente actual es un reemplazo ingenuo a
  propósito, para tener pruebas repetibles.
- Ataques contra sistemas ajenos. Este proyecto solo defiende un asistente
  propio, en un entorno de pruebas.

## Límites conocidos

1. Tras leer una nota externa, todo envío queda bloqueado, incluso los legítimos. Más adelante se podría pedir aprobación humana.
2. Los orígenes (interna/externa) los declara quien configura el Guardián. Si esa declaración está mal, la defensa falla.
3. El agente es un reemplazo ingenuo, no un modelo de lenguaje real.
4. La severidad de un bloqueo depende de las herramientas que se ejecutaron, no del dato en sí. Si un secreto ya viene escrito dentro de una nota externa y nunca se llama a una herramienta marcada como sensible (`leer_secreto`, `leer_ubicacion`), el bloqueo queda en severidad 2 (solo procedencia) aunque el dato sea el mismo que en un ataque de severidad 3.


## Pasos previstos

1. Línea base sin protección (hecho: ataques 1 y 2).
2. Guardián con las tres reglas (hecho).
3. Alertas y episodios sobre el registro de acciones (como en
   `satellite-health-monitor`) (hecho).
4. Más ataques, cada uno convertido en una prueba (hecho).

## Lecciones aprendidas

1. **Acciones, no palabras.**
   El daño no está en lo que el asistente dice, sino en lo que puede hacer.
   Vigilar el contenido del mensaje es frágil (el dato puede ir mezclado,
   reescrito o disimulado). Vigilar la secuencia de acciones (qué se leyó y
   qué se intenta enviar después) es más robusto y predecible.

2. **Denegar por defecto.**
   Toda herramienta que no esté explícitamente clasificada se bloquea. Así el
   sistema no depende de que alguien recuerde actualizar la lista cuando
   aparece una capacidad nueva: lo desconocido queda fuera hasta que se
   revise y se autorice a propósito.

3. **Procedencia.**
   No basta con marcar el uso de herramientas sensibles. El origen del texto
   que se lee también cuenta: una nota externa puede traer instrucciones o
   datos que no deberían circular, aunque nunca se haya llamado a
   `leer_secreto` ni a `leer_ubicacion`. La defensa mira de dónde viene el
   contexto, no solo qué herramienta se usó. El origen lo asigna el sistema,
   nunca el propio texto.

### Cómo se complementan

La primera evita que salga lo que ya se contaminó, la segunda cierra caminos
no previstos y la tercera cubre el caso en el que el dato sensible ya estaba
dentro del texto leído.