# AI Assessments

Toolkit del curso **AI Assessments: del problema de negocio a la decisión de inversión**. El caso Briarwell Equipment Services, su personal, sus datos operativos y sus decisiones son ficticios. El repositorio lleva una excepción de servicio a una decisión trazable de alcance, prueba e inversión.

## Preparación

Con [uv](https://docs.astral.sh/uv/) y Python 3.12 disponibles, ejecuta desde el clon.

~~~sh
uv sync --locked --no-python-downloads
uv run --offline --locked --no-python-downloads python scripts/check.py
uv run --offline --locked --no-python-downloads python -m assessment_toolkit --help
~~~

En Windows, `scripts/check.ps1` es el atajo. `COURSE_UV` y `UV_PYTHON` permiten fijar los ejecutables instalados. En el laboratorio se usaron Python 3.12.12 y los pins de `uv.lock`. Para reproducir una captura o probar el caso basta el entorno resuelto. El repositorio escribe dentro del clon. `COURSE_STUDIO_ASSETS` activa el espejo editorial.

## Demos

Anteponer `uv run --offline --locked --no-python-downloads python -m assessment_toolkit` a los subcomandos.

| Demo | Subcomando | Evidencia |
|---|---|---|
| D1 | `extract --replay`, `review` | Respuesta real saneada y cotejo fechado. |
| D2 | `seed-db`, `discover` | SQL en modo lectura, duplicados, alcance y portal. |
| D3 | `score` | Votos, prioridad, ruta y traza de garantía. |
| D4 | `readiness` | Madurez, permiso por acción e inventario. |
| D5 | `design`, `check-poc-contract` | Permiso previo y cuatro controles del contrato. |
| D6 | `model` | Costos de hoy, 37 flujos y caja por alcance. |
| D7 | `sensitivity` | Palancas, grilla, regresiones y escenarios. |
| D8 | `deliver --complete`, `check-delivery` | Pedido ejecutivo, variante, actas y traspaso. |

Ejecuta D2 antes de D3 y D6, D6 antes de D7 y D1/D3/D5/D7 antes de D8. Cada demo acepta `--capture-dir` con una ubicación del clon. `lesson asm-2-3` genera el paquete de esa lección y `artifacts/captures/INDEX.md` documenta las 16 vistas. `stdout.txt` y `stderr.txt` conservan la salida original. El manifiesto declara la huella SHA-256 y las versiones.

`extract --live-claude` requiere Claude Code con suscripción, se limita a la transcripción ficticia congelada y reutiliza el caché si existe. El ID se toma del resultado real. Los offsets se validan automáticamente y el cotejo humano está en `cases/briarwell/review/`. El precio de inferencia de referencia se usa en el modelo financiero.

## Recálculo y exportación

Los libros originales tienen fórmulas en vivo. En Windows con Office de escritorio, define `COURSE_HEAVY_LOCK` con la ruta del candado compartido y ejecuta `scripts/office_export.ps1 -IncludeTypst`. `COURSE_TYPST_EXE` permite señalar Typst ya instalado. `-DryRun` verifica fuentes sin empezar la exportación. Luego ejecuta `check-office --demo D3`, `D4`, `D6` y `D7`, y `check-delivery` con el mismo prefijo de las demos. Se conservan las copias recalculadas y los PNG provenientes de Excel y PowerPoint.

Los umbrales y datos congelados constan en `cases/briarwell/FROZEN.md`. La proyección usa USD nominales. Plan cumple el criterio financiero, Low y Stress fallan. La decisión de hoy solo cubre la prueba documental en paralelo.

## Práctica

Las plantillas están en `templates/`. Los kits y sumarios están en `downloads/seccion-1/` a `downloads/seccion-7/`. Para el [ejercicio final](downloads/ejercicio/00-CONSIGNA.md), abre la consigna, el anexo y el modelo sin resolver. Entrega un pedido de decisión, una celda reproducible, una pregunta y un compromiso verificable. La pauta del instructor vive en una carpeta aparte.
