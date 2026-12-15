# Guardián
![tests](https://github.com/difepare/guardian/actions/workflows/tests.yml/badge.svg)

Proyecto de aprendizaje en seguridad de agentes de IA. Se defiende un
asistente **propio y ficticio**, en un entorno de pruebas. No contiene datos
reales ni ataca sistemas ajenos.

> Estado: el asistente ingenuo tiene dos ataques documentados (fuga directa y
> fuga disimulada) y un primer guardián con la regla de contaminación, que
> los bloquea a ambos. Siguiente paso: buscar ataques que esa regla no vea.

Lee primero [`THREAT_MODEL.md`](THREAT_MODEL.md).

## Ejecutar las pruebas

```
python -m venv venv
venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
python -m pytest
```
