# Guardián

Proyecto de aprendizaje en seguridad de agentes de IA. Se defiende un
asistente **propio y ficticio**, en un entorno de pruebas. No contiene datos
reales ni ataca sistemas ajenos.

> Estado: línea base. Existe el asistente ingenuo y dos ataques (fuga directa
> y fuga disimulada) con pruebas que demuestran que es vulnerable. Aún no hay
> defensa.

Lee primero [`THREAT_MODEL.md`](THREAT_MODEL.md).

## Ejecutar las pruebas

```
python -m venv venv
venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
python -m pytest
```
