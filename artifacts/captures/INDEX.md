# AI Assessments · evidencia de producción

Los rótulos forman parte de la evidencia. Pronunciación del caso en voz [Briarwell|bráieruel].

| Lección | Captura | Estado | SHA-256 del paquete |
|---|---|---|---|
| asm-1-1 · El trabajo de quien lidera un assessment | [asm-1-1](asm-1-1/run.json) | final | `0cc468bd9fece97ef517ca8fd7151497d2550dff1d64f03ee7e9df411604cf01` |
| asm-1-2 · Cinco sesiones con una decisión por sesión | [asm-1-2](asm-1-2/run.json) | final | `2c377a4adf0e71ef7b315efea4be8b4aa9e5d8e2172139c444311b5588a6b968` |
| asm-2-1 · La última excepción que de verdad ocurrió | [asm-2-1](asm-2-1/run.json) | final | `f18a27489b2f7404c46b149f5a98703b4303e2b330babbe8f2c6e65afa1ae691` |
| asm-2-2 · De conversación a catálogo con evidencia | [asm-2-2](asm-2-2/run.json) | final | `022a54aaf81d35105620eef24c37bb737a8403750fa141a03ff16a9983da8ba2` |
| asm-2-3 · Medir el volumen en los datos operativos | [asm-2-3](asm-2-3/run.json) | final | `d80e27537be527be4ed8ef082a2f7edce31f501e3d08fcb9aa467933fc6f9064` |
| asm-3-1 · Priorizar el problema y conservar el desacuerdo | [asm-3-1](asm-3-1/run.json) | final | `d0ff6180cc752df6a4fc050be64ef434a37aeedc8a3327a3124ab5f7671ead2f` |
| asm-3-2 · Elegir reglas, IA asistiva o un agente | [asm-3-2](asm-3-2/run.json) | final | `04fc13363f8a01aa5c070976af664cbfb25e336217e0b34a256ec59cfb43cb2c` |
| asm-4-1 · La preparación se demuestra con evidencia | [asm-4-1](asm-4-1/run.json) | final | `4c82bc20ad5ccb9e49569183f304a143af232b6b17ef98b376085ba0457853a3` |
| asm-4-2 · Convertir brechas en acciones con dueño | [asm-4-2](asm-4-2/run.json) | final | `16638e8950b238b8130316f26c94fac2418688213d20c85cb2a8d4e284988883` |
| asm-5-1 · Diseñar para el trabajo y sus límites | [asm-5-1](asm-5-1/run.json) | final | `7aaf074719c23efcf43845c6d2f2c49e896dea267519c7c591cc89161a63c247` |
| asm-5-2 · Firmar la prueba más pequeña que decide algo | [asm-5-2](asm-5-2/run.json) | final | `8dc3e11de4f6a5ca184ae3e664fa244b17249735475496e35edffd553e4b0fe7` |
| asm-6-1 · Reconstruir el costo de hoy | [asm-6-1](asm-6-1/run.json) | final | `cf7feb216e6d19665e23294b6785c46627a0d4aaa079b19bc8f44ef8e3b10b3f` |
| asm-6-2 · Modelar el retorno a tres años | [asm-6-2](asm-6-2/run.json) | final | `bfb1e190b441ea509e6208abf3e69c5c46baf87892993ef6f7db62edaf86dd97` |
| asm-6-3 · Llevar el escenario bajo a la decisión | [asm-6-3](asm-6-3/run.json) | final | `f75572051c0abd51c4bb76ef30922d296e202fd6f9b95d289f481cfcb8a0d7e2` |
| asm-7-1 · Entregar un informe que pide una decisión | [asm-7-1](asm-7-1/run.json) | final | `59d32d8ccaa64ccdd8a98a6c05159698323e756ddea5af905f29b00bea72d2b0` |
| asm-7-2 · Cerrar la sala y dirigir el paso a producción | [asm-7-2](asm-7-2/run.json) | final | `51a385e5852798131475fa79b7ee8dc515d88262c3e1afcf009b3a0f1501219a` |

## asm-1-1 · El trabajo de quien lidera un assessment

Demo D6 · UTC 2026-12-12T07:57:11Z · caso briarwell-2026.12-v2 · `26a16cab5b099b655b450678cfd5930176cc1bd93f4c8d28548d09b505552355`.

`uv run --offline --locked --no-python-downloads python -m assessment_toolkit lesson asm-1-1`

python 3.12.12 · sqlite 3.50.4 · assessment-toolkit 1.0.0 · openpyxl 3.1.5 · python-pptx 1.0.2 · lxml 6.2.1 · Pillow 13.0.0 · pytest 9.2.0

| Indicador | Pantalla | Voz aproximada | Unidad |
|---|---:|---:|---|
| monthly_hours | 200 | 200 | h/mes |
| rate | 40 | 40 | USD/h |
| monthly_value | 8.000 | 8.000 | USD/mes |
| annual_value | 96.000 | 96.000 | USD/año |

- [Comando registrado](asm-1-1/command.txt) · [Manifiesto](asm-1-1/manifest.json) · [Salida](asm-1-1/stdout.txt).

## asm-1-2 · Cinco sesiones con una decisión por sesión

Demo D8 · UTC 2026-12-12T07:57:12Z · caso briarwell-2026.12-v2 · `26a16cab5b099b655b450678cfd5930176cc1bd93f4c8d28548d09b505552355`.

`uv run --offline --locked --no-python-downloads python -m assessment_toolkit lesson asm-1-2`

python 3.12.12 · sqlite 3.50.4 · assessment-toolkit 1.0.0 · openpyxl 3.1.5 · python-pptx 1.0.2 · lxml 6.2.1 · Pillow 13.0.0 · pytest 9.2.0

| Indicador | Pantalla | Voz aproximada | Unidad |
|---|---:|---:|---|
| sesiones | 5 | 5 |  |
| invitar a S2 | Imani Celwick | Imani Celwick |  |
| primer circuito de reglas observado | Warranty intake | Warranty intake |  |

- [Comando registrado](asm-1-2/command.txt) · [Manifiesto](asm-1-2/manifest.json) · [Salida](asm-1-2/stdout.txt).

## asm-2-1 · La última excepción que de verdad ocurrió

Demo D1 · UTC 2026-12-12T07:57:12Z · caso briarwell-2026.12-v2 · `26a16cab5b099b655b450678cfd5930176cc1bd93f4c8d28548d09b505552355`.

`uv run --offline --locked --no-python-downloads python -m assessment_toolkit lesson asm-2-1`

python 3.12.12 · sqlite 3.50.4 · assessment-toolkit 1.0.0 · openpyxl 3.1.5 · python-pptx 1.0.2 · lxml 6.2.1 · Pillow 13.0.0 · pytest 9.2.0

Rótulos en escena «transcripción ficticia».

| Indicador | Pantalla | Voz aproximada | Unidad |
|---|---:|---:|---|
| orden | WO-FINCH | WO-FINCH |  |
| caja del portal | 0 | 0 | USD |
| evidencia pendiente | Channel schedule from the contract custodian, with removable hours. | Channel schedule from the contract custodian, with removable hours. |  |

- [Comando registrado](asm-2-1/command.txt) · [Manifiesto](asm-2-1/manifest.json) · [Salida](asm-2-1/stdout.txt).

## asm-2-2 · De conversación a catálogo con evidencia

Demo D1 · UTC 2026-12-12T07:57:13Z · caso briarwell-2026.12-v2 · `26a16cab5b099b655b450678cfd5930176cc1bd93f4c8d28548d09b505552355`.

`uv run --offline --locked --no-python-downloads python -m assessment_toolkit lesson asm-2-2`

python 3.12.12 · sqlite 3.50.4 · assessment-toolkit 1.0.0 · openpyxl 3.1.5 · python-pptx 1.0.2 · lxml 6.2.1 · Pillow 13.0.0 · pytest 9.2.0 · claude_cli 2.1.332 (Claude Code)

Claude Code, suscripción · `claude-haiku-5-5` · [respuesta guardada](asm-2-2/saved-response.json).

Rótulos en escena «transcripción ficticia», «Claude Code, suscripción», «reproducción guardada», «revisión del equipo del curso», «control didáctico».

| Indicador | Pantalla | Voz aproximada | Unidad |
|---|---:|---:|---|
| propuestas | 4 | 4 |  |
| disposiciones | 4 | 4 |  |
| correcciones | 1 | 1 |  |
| tiempo de campo como estimación | 16,75 | 16,75 | minutos por orden |

- [Comando registrado](asm-2-2/command.txt) · [Manifiesto](asm-2-2/manifest.json) · [Salida](asm-2-2/stdout.txt).

## asm-2-3 · Medir el volumen en los datos operativos

Demo D2 · UTC 2026-12-12T07:57:13Z · caso briarwell-2026.12-v2 · `26a16cab5b099b655b450678cfd5930176cc1bd93f4c8d28548d09b505552355`.

`uv run --offline --locked --no-python-downloads python -m assessment_toolkit lesson asm-2-3`

python 3.12.12 · sqlite 3.50.4 · assessment-toolkit 1.0.0 · openpyxl 3.1.5 · python-pptx 1.0.2 · lxml 6.2.1 · Pillow 13.0.0 · pytest 9.2.0

Rótulos en escena «simulación».

| Indicador | Pantalla | Voz aproximada | Unidad |
|---|---:|---:|---|
| cerradas | 31.836 | 31.836 | órdenes |
| eventos | 14.006 | 14.006 |  |
| intervenciones únicas | 14.005 | 14.005 |  |
| elegibles | 14.004 | 14.004 | órdenes |
| alcance potencial | 9.756 | 9.756 | órdenes |
| estimación | 16.764 | 16.764 | órdenes |

- [Comando registrado](asm-2-3/command.txt) · [Manifiesto](asm-2-3/manifest.json) · [Salida](asm-2-3/stdout.txt).

## asm-3-1 · Priorizar el problema y conservar el desacuerdo

Demo D3 · UTC 2026-12-12T07:57:14Z · caso briarwell-2026.12-v2 · `26a16cab5b099b655b450678cfd5930176cc1bd93f4c8d28548d09b505552355`.

`uv run --offline --locked --no-python-downloads python -m assessment_toolkit lesson asm-3-1`

python 3.12.12 · sqlite 3.50.4 · assessment-toolkit 1.0.0 · openpyxl 3.1.5 · python-pptx 1.0.2 · lxml 6.2.1 · Pillow 13.0.0 · pytest 9.2.0 · excel 16.0 · powerpoint 16.0 · typst typst 0.15.1 (9dfd3a08)

Rótulos en escena «simulación».

| Indicador | Pantalla | Voz aproximada | Unidad |
|---|---:|---:|---|
| document_capture | 17 | 17 | puntos de 24 |
| field_diagnosis | 17 | 17 | puntos de 24 |
| warranty_batches | 16 | 16 | puntos de 24 |
| order_status | 13 | 13 | puntos de 24 |

- Votos, decisión y prioridad ordenada. [prioridades-recalculated.xlsx](asm-3-1/prioridades-recalculated.xlsx)
- [Comando registrado](asm-3-1/command.txt) · [Manifiesto](asm-3-1/manifest.json) · [Salida](asm-3-1/stdout.txt).

## asm-3-2 · Elegir reglas, IA asistiva o un agente

Demo D3 · UTC 2026-12-12T07:57:15Z · caso briarwell-2026.12-v2 · `26a16cab5b099b655b450678cfd5930176cc1bd93f4c8d28548d09b505552355`.

`uv run --offline --locked --no-python-downloads python -m assessment_toolkit lesson asm-3-2`

python 3.12.12 · sqlite 3.50.4 · assessment-toolkit 1.0.0 · openpyxl 3.1.5 · python-pptx 1.0.2 · lxml 6.2.1 · Pillow 13.0.0 · pytest 9.2.0 · excel 16.0 · powerpoint 16.0 · typst typst 0.15.1 (9dfd3a08)

Rótulos en escena «simulación».

| Indicador | Pantalla | Voz aproximada | Unidad |
|---|---:|---:|---|
| invalid_items | 223 | 223 |  |
| unique_items | 2.843 | 2.843 |  |
| affected_batches | 177 | 177 |  |
| received_batches | 731 | 731 |  |
| ruta | Assistive AI | Assistive AI |  |
| ruta | Agent | Agent |  |

- Reglas, puntuación y traza de intentos. [prioridades-recalculated.xlsx](asm-3-2/prioridades-recalculated.xlsx)
- [Comando registrado](asm-3-2/command.txt) · [Manifiesto](asm-3-2/manifest.json) · [Salida](asm-3-2/stdout.txt).

## asm-4-1 · La preparación se demuestra con evidencia

Demo D4 · UTC 2026-12-12T07:57:15Z · caso briarwell-2026.12-v2 · `26a16cab5b099b655b450678cfd5930176cc1bd93f4c8d28548d09b505552355`.

`uv run --offline --locked --no-python-downloads python -m assessment_toolkit lesson asm-4-1`

python 3.12.12 · sqlite 3.50.4 · assessment-toolkit 1.0.0 · openpyxl 3.1.5 · python-pptx 1.0.2 · lxml 6.2.1 · Pillow 13.0.0 · pytest 9.2.0 · excel 16.0 · powerpoint 16.0 · typst typst 0.15.1 (9dfd3a08)

Rótulos en escena «simulación».

| Indicador | Pantalla | Voz aproximada | Unidad |
|---|---:|---:|---|
| madurez de la cola | 4 / 4 / 3 / 4 | 4 / 4 / 3 / 4 |  |
| permiso de lectura para segunda familia | no | no |  |
| permiso de la muestra | sí | sí |  |
| acciones con dueño | 3 | 3 |  |

- Madurez por dimensión y permiso separado. [mapa.png](asm-4-1/mapa.png)
- [Comando registrado](asm-4-1/command.txt) · [Manifiesto](asm-4-1/manifest.json) · [Salida](asm-4-1/stdout.txt).

## asm-4-2 · Convertir brechas en acciones con dueño

Demo D4 · UTC 2026-12-12T07:57:15Z · caso briarwell-2026.12-v2 · `26a16cab5b099b655b450678cfd5930176cc1bd93f4c8d28548d09b505552355`.

`uv run --offline --locked --no-python-downloads python -m assessment_toolkit lesson asm-4-2`

python 3.12.12 · sqlite 3.50.4 · assessment-toolkit 1.0.0 · openpyxl 3.1.5 · python-pptx 1.0.2 · lxml 6.2.1 · Pillow 13.0.0 · pytest 9.2.0 · excel 16.0 · powerpoint 16.0 · typst typst 0.15.1 (9dfd3a08)

Rótulos en escena «simulación».

| Indicador | Pantalla | Voz aproximada | Unidad |
|---|---:|---:|---|
| madurez de la cola | 4 / 4 / 3 / 4 | 4 / 4 / 3 / 4 |  |
| permiso de lectura para segunda familia | no | no |  |
| permiso de la muestra | sí | sí |  |
| acciones con dueño | 3 | 3 |  |

- [Comando registrado](asm-4-2/command.txt) · [Manifiesto](asm-4-2/manifest.json) · [Salida](asm-4-2/stdout.txt).

## asm-5-1 · Diseñar para el trabajo y sus límites

Demo D5 · UTC 2026-12-12T07:57:16Z · caso briarwell-2026.12-v2 · `26a16cab5b099b655b450678cfd5930176cc1bd93f4c8d28548d09b505552355`.

`uv run --offline --locked --no-python-downloads python -m assessment_toolkit lesson asm-5-1`

python 3.12.12 · sqlite 3.50.4 · assessment-toolkit 1.0.0 · openpyxl 3.1.5 · python-pptx 1.0.2 · lxml 6.2.1 · Pillow 13.0.0 · pytest 9.2.0 · excel 16.0 · powerpoint 16.0 · typst typst 0.15.1 (9dfd3a08)

Rótulos en escena «arquitectura propuesta», «simulación».

| Indicador | Pantalla | Voz aproximada | Unidad |
|---|---:|---:|---|
| recuperaciones con permiso | 1 | 1 |  |
| recuperaciones sin permiso | 0 | 0 |  |
| destino de la derivación | supervisor | supervisor |  |

- Orden, permiso previo y derivación al supervisor. [arquitectura.png](asm-5-1/arquitectura.png)
- [Comando registrado](asm-5-1/command.txt) · [Manifiesto](asm-5-1/manifest.json) · [Salida](asm-5-1/stdout.txt).

## asm-5-2 · Firmar la prueba más pequeña que decide algo

Demo D5 · UTC 2026-12-12T07:57:16Z · caso briarwell-2026.12-v2 · `26a16cab5b099b655b450678cfd5930176cc1bd93f4c8d28548d09b505552355`.

`uv run --offline --locked --no-python-downloads python -m assessment_toolkit lesson asm-5-2`

python 3.12.12 · sqlite 3.50.4 · assessment-toolkit 1.0.0 · openpyxl 3.1.5 · python-pptx 1.0.2 · lxml 6.2.1 · Pillow 13.0.0 · pytest 9.2.0

Rótulos en escena «simulación», «control didáctico».

| Indicador | Pantalla | Voz aproximada | Unidad |
|---|---:|---:|---|
| completos en frontera | 105 | 105 |  |
| completos en control de primera salida | 104 | 104 |  |
| escapes en control de liberación | 1 | 1 |  |
| mediana en frontera | 54 | 54 | % |
| mediana en control de tiempo | 42,5 | 42,5 | % |

- [Comando registrado](asm-5-2/command.txt) · [Manifiesto](asm-5-2/manifest.json) · [Salida](asm-5-2/stdout.txt).

## asm-6-1 · Reconstruir el costo de hoy

Demo D6 · UTC 2026-12-12T07:57:17Z · caso briarwell-2026.12-v2 · `26a16cab5b099b655b450678cfd5930176cc1bd93f4c8d28548d09b505552355`.

`uv run --offline --locked --no-python-downloads python -m assessment_toolkit lesson asm-6-1`

python 3.12.12 · sqlite 3.50.4 · assessment-toolkit 1.0.0 · openpyxl 3.1.5 · python-pptx 1.0.2 · lxml 6.2.1 · Pillow 13.0.0 · pytest 9.2.0 · excel 16.0 · powerpoint 16.0 · typst typst 0.15.1 (9dfd3a08)

Rótulos en escena «simulación», «supuesto».

| Indicador | Pantalla | Voz aproximada | Unidad |
|---|---:|---:|---|
| field_total | 246.295,35 | 246.295 | USD |
| field_addressable | 171.583,65 | 171.584 | USD |
| document_addressable | 120.047,4 | 120.047 | USD |
| portal_cash | 0 | 0 | USD |
| single_site_accounts | 36,40069889 | 36,4 | % |
| multi_site_accounts | 47,33298809 | 47,3 | % |

- [Comando registrado](asm-6-1/command.txt) · [Manifiesto](asm-6-1/manifest.json) · [Salida](asm-6-1/stdout.txt).

## asm-6-2 · Modelar el retorno a tres años

Demo D6 · UTC 2026-12-12T07:57:17Z · caso briarwell-2026.12-v2 · `26a16cab5b099b655b450678cfd5930176cc1bd93f4c8d28548d09b505552355`.

`uv run --offline --locked --no-python-downloads python -m assessment_toolkit lesson asm-6-2`

python 3.12.12 · sqlite 3.50.4 · assessment-toolkit 1.0.0 · openpyxl 3.1.5 · python-pptx 1.0.2 · lxml 6.2.1 · Pillow 13.0.0 · pytest 9.2.0 · excel 16.0 · powerpoint 16.0 · typst typst 0.15.1 (9dfd3a08)

Rótulos en escena «simulación», «supuesto de descuento».

| Indicador | Pantalla | Voz aproximada | Unidad |
|---|---:|---:|---|
| saldo mes 25 | -1.956,67289748 | -1.957 | USD |
| saldo mes 26 | 7.439,71967878 | 7.440 | USD |
| recuperación simple | 25,20823661 | 25,2 | meses |
| VAN plan | 59.629,69086862 | 59.630 | USD |
| tope de prueba | 26.291,65 | 26.291,65 | USD |

- Cruce del acumulado entre meses 25 y 26. [plan-cash.png](asm-6-2/plan-cash.png)
- [Comando registrado](asm-6-2/command.txt) · [Manifiesto](asm-6-2/manifest.json) · [Salida](asm-6-2/stdout.txt).

## asm-6-3 · Llevar el escenario bajo a la decisión

Demo D7 · UTC 2026-12-12T07:57:18Z · caso briarwell-2026.12-v2 · `26a16cab5b099b655b450678cfd5930176cc1bd93f4c8d28548d09b505552355`.

`uv run --offline --locked --no-python-downloads python -m assessment_toolkit lesson asm-6-3`

python 3.12.12 · sqlite 3.50.4 · assessment-toolkit 1.0.0 · openpyxl 3.1.5 · python-pptx 1.0.2 · lxml 6.2.1 · Pillow 13.0.0 · pytest 9.2.0 · excel 16.0 · powerpoint 16.0 · typst typst 0.15.1 (9dfd3a08)

Rótulos en escena «simulación».

| Indicador | Pantalla | Voz aproximada | Unidad |
|---|---:|---:|---|
| VAN Plan | 59.629,69086862 | 59.630 | USD |
| VAN Low | -26.093,44860512 | -26.093 | USD |
| VAN Stress | -110.813,13380967 | -110.813 | USD |
| recuperación de bajo | 35,64445919 | 35,6 | meses |
| efecto aislado de adopción | 7.433,24917345 | 7.433 | USD |

- Curvas Plan, Low y Stress. [scenario-cash.png](asm-6-3/scenario-cash.png)
- [Comando registrado](asm-6-3/command.txt) · [Manifiesto](asm-6-3/manifest.json) · [Salida](asm-6-3/stdout.txt).

## asm-7-1 · Entregar un informe que pide una decisión

Demo D8 · UTC 2026-12-12T07:57:18Z · caso briarwell-2026.12-v2 · `26a16cab5b099b655b450678cfd5930176cc1bd93f4c8d28548d09b505552355`.

`uv run --offline --locked --no-python-downloads python -m assessment_toolkit lesson asm-7-1`

python 3.12.12 · sqlite 3.50.4 · assessment-toolkit 1.0.0 · openpyxl 3.1.5 · python-pptx 1.0.2 · lxml 6.2.1 · Pillow 13.0.0 · pytest 9.2.0 · excel 16.0 · powerpoint 16.0 · typst typst 0.15.1 (9dfd3a08)

Rótulos en escena «simulación».

| Indicador | Pantalla | Voz aproximada | Unidad |
|---|---:|---:|---|
| VAN plan | 59.629,69086862 | 59.630 | USD |
| VAN mes 25 | -50.529,78485374 | -50.530 | USD |
| VAN bajo | -26.093,44860512 | -26.093 | USD |
| tope documental | 26.291,65 | 26.291,65 | USD |
| rampa inicial de campo | 54 | 54 | % |

- Pedido y alcance. [pagina-1.png](asm-7-1/pagina-1.png)
- Cola, madurez y autorización. [pagina-2.png](asm-7-1/pagina-2.png)
- Economía y sensibilidad. [pagina-3.png](asm-7-1/pagina-3.png)
- Compromisos y fuentes. [pagina-4.png](asm-7-1/pagina-4.png)
- Pedido ejecutivo. [Slide2.PNG](asm-7-1/laminas/Slide2.PNG)
- Economía con permiso de campo en mes 25. [pagina-3.png](asm-7-1/month25/pagina-3.png)
- VAN plan actualizado. [Slide7.PNG](asm-7-1/month25/laminas/Slide7.PNG)
- Informe ejecutivo de cuatro páginas. [informe.pdf](asm-7-1/informe.pdf)
- Presentación exportada desde PowerPoint. [decision.pdf](asm-7-1/decision.pdf)
- [Comando registrado](asm-7-1/command.txt) · [Manifiesto](asm-7-1/manifest.json) · [Salida](asm-7-1/stdout.txt).

## asm-7-2 · Cerrar la sala y dirigir el paso a producción

Demo D8 · UTC 2026-12-12T07:57:19Z · caso briarwell-2026.12-v2 · `26a16cab5b099b655b450678cfd5930176cc1bd93f4c8d28548d09b505552355`.

`uv run --offline --locked --no-python-downloads python -m assessment_toolkit lesson asm-7-2`

python 3.12.12 · sqlite 3.50.4 · assessment-toolkit 1.0.0 · openpyxl 3.1.5 · python-pptx 1.0.2 · lxml 6.2.1 · Pillow 13.0.0 · pytest 9.2.0 · excel 16.0 · powerpoint 16.0 · typst typst 0.15.1 (9dfd3a08)

Rótulos en escena «simulación».

| Indicador | Pantalla | Voz aproximada | Unidad |
|---|---:|---:|---|
| acta técnica | 2026-12-03 | 2026-12-03 |  |
| ratificación | 2026-12-04 | 2026-12-04 |  |
| tope autorizado | 26.291,65 | 26.291,65 | USD |
| recuperaciones tras reversión | 0 | 0 |  |

- Compromisos para el siguiente comité. [Slide9.PNG](asm-7-2/laminas/Slide9.PNG)
- Conformidad, ratificación y traspaso. [Slide10.PNG](asm-7-2/laminas/Slide10.PNG)
- [Comando registrado](asm-7-2/command.txt) · [Manifiesto](asm-7-2/manifest.json) · [Salida](asm-7-2/stdout.txt).
