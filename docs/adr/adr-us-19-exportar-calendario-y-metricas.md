# Decisiones de US-19: Exportar calendario y métricas

Registro de decisiones (ADR) cuyas causas y repercusiones quedan dentro de US-19. El formato de las fichas, los estados, los tipos de decisión, el modo de cerrar un ADR y los números retirados están en `adr-general.md`.

| Campo | Valor |
| --- | --- |
| Documento de casos | `docs/tests/us-19-exportar-calendario-y-metricas.md` |
| Fecha | 2026-12-26 |
| Decisiones generales que también la afectan | ADR-G-14 (textos sin implementar), ADR-G-27 (en qué fase se leen los archivos), ADR-G-32 (cálculo de los indicadores), ADR-G-33 (lista de indicadores), ADR-G-34 (jornada de las fechas pasadas) |

| ADR | Decisión | Tipo | Estado |
| --- | --- | --- | --- |
| ADR-19-01 | Contenido del calendario exportado | Criterio abierto | Propuesto |
| ADR-19-02 | Qué es «en pantalla» y qué pasa con un filtro inválido | Interpretación | Propuesto |
| ADR-19-03 | Registro de las exportaciones | Criterio abierto | Propuesto |
| ADR-19-04 | Separación de la historia y formato Excel | Criterio abierto | Propuesto |

La exportación no existe todavía: todos los casos de US-19 están pendientes de implementación. Las cuatro decisiones vienen de la auditoría de US-19 en `4792cf3`.

---

## ADR-19-01. Contenido del calendario exportado

| Campo | Valor |
| --- | --- |
| Estado | Propuesto |
| Tipo | Criterio abierto |
| Propone | QA |
| Criterios | US-19 AC1 ("exportar el calendario de un periodo seleccionado"), AC5 (datos personales) |
| Casos afectados | US-19 AC1-001, AC1-003, AC1-004, AC1-008, AC1-009, AC2-005 y AC5-001 |

**Contexto.** El criterio no dice qué estados cuentan como reserva, qué columnas lleva el archivo ni qué periodo se usa si no se elige uno. La página del calendario del administrador (`/configuracion/bloques/`) muestra la jornada y los bloqueos, pero no las reservas ni sus áreas, así que no sirve de modelo. Los casos suponen una fila por bloque reservado o bloqueado, con su fecha, sus horas, su área y su estado.

**Opciones.**

1. **Una fila por bloque reservado o bloqueado**, con fecha, horas, área, estado y motivo del bloqueo. Incluye las reservas aprobadas que aún esperan confirmación. No incluye las solicitudes en revisión ni el motivo que escribió el solicitante. Sin periodo, el mes en curso.
2. **Lo mismo, con el motivo de la solicitud.** El informe dice para qué se usó la sala, pero publica un texto libre que puede tener datos personales.
3. **Solo las reservas confirmadas.** Cambia AC1-001 si se quiere distinguir las que esperan confirmación.

**Propuesta.** Opción 1. Si se acepta, AC5-001 suma la verificación «Ningún archivo incluye el motivo de la solicitud.»

**Decisión.** Pendiente.

**Historial.**

- **2026-12-28. Propuesto.**

---

## ADR-19-02. Qué es «en pantalla» y qué pasa con un filtro inválido

| Campo | Valor |
| --- | --- |
| Estado | Propuesto |
| Tipo | Interpretación |
| Propone | QA |
| Criterios | US-19 AC3 ("respetar los filtros aplicados en pantalla"), AC5 ("datos personales que el rol exportador no pueda ver en pantalla") |
| Casos afectados | US-19 AC3-001 a AC3-005, AC5-001, AC5-002, AC7-001 |

**Contexto.** «En pantalla» puede ser la página desde la que se exporta o cualquiera que el rol pueda abrir. Con la segunda lectura casi nada quedaría prohibido, porque el administrador ve los correos en Usuarios. Tampoco está dicho qué pasa con una fecha mal formada, un periodo invertido o un área que no existe: AC3-004 y AC3-005 solo exigen que no haya un error del servidor ni más datos que los pedidos.

Con un área elegida, la página de indicadores filtra las tasas, pero la tabla de Unidades sigue mostrando las demás áreas y destaca la elegida (ADR-18-12). AC3-001, AC3-002, AC3-003 y AC7-001 exigen que el archivo no nombre las otras áreas, aunque la pantalla sí las nombra (auditoría de US-19 en `485e6c5`).

**Opciones.**

*Para «en pantalla»:*

1. **La página desde la que se exporta.**
2. **Cualquier página que el rol pueda abrir**, y AC5-001 y AC5-002 cambian su oráculo.

*Para un filtro inválido:*

3. **Se rechaza** con un aviso y sin archivo.
4. **Se entrega un archivo vacío.**

*Para las demás unidades cuando hay un área elegida:*

5. **El archivo las lista**, como la página. AC3-001, AC3-002, AC3-003 y AC7-001 comprueban el filtro en las tasas y no en la ausencia del nombre.
6. **El archivo solo nombra el área elegida.** Los cuatro casos quedan como están, y el archivo muestra menos que la página.

**Propuesta.** Opciones 1 y 3: un archivo vacío se lee como «no hubo reservas». Si se acepta el rechazo, AC3-004 y AC3-005 cambian su última verificación por «Ninguna entrega un archivo adjunto.» Y opción 5: el criterio pide exportar lo que se ve.

**Decisión.** Pendiente.

**Historial.**

- **2026-12-28. Propuesto.**
- **2026-12-29. Actualización.** Se agrega la pregunta sobre las demás unidades (opciones 5 y 6) y sus cuatro casos.

---

## ADR-19-03. Registro de las exportaciones

| Campo | Valor |
| --- | --- |
| Estado | Propuesto |
| Tipo | Criterio abierto |
| Propone | QA |
| Criterios | US-19 AC6 ("Cada exportación debe quedar registrada con el usuario, la fecha y el contenido exportado") |
| Casos afectados | US-19 AC6-001, AC6-002, AC6-003 |

**Contexto.** El criterio no dice si «el contenido exportado» es una descripción o una copia del archivo, quién ve el registro ni dónde. Tampoco dice si se registran los intentos rechazados; AC6-003 supone que no.

**Opciones.**

1. **Solo la descripción**: usuario, fecha y hora, y qué se exportó, con su periodo, área y formato. Lo ven los administradores en una página propia. Los intentos rechazados no se registran.
2. **También una copia del archivo.** Permite revisar qué salió, pero ocupa espacio y guarda datos que después habría que borrar.

**Propuesta.** Opción 1.

**Decisión.** Pendiente.

**Historial.**

- **2026-12-28. Propuesto.**

---

## ADR-19-04. Separación de la historia y formato Excel

| Campo | Valor |
| --- | --- |
| Estado | Propuesto |
| Tipo | Criterio abierto |
| Propone | QA |
| Criterios | US-19 AC7 ("Considerar separar esta historia por formato"), AC2 (CSV, Excel y PDF) |
| Casos afectados | US-19 AC2-003, AC7-001 |

**Contexto.** AC7 pide considerar una división, que es una decisión y no un comportamiento. Los indicadores son de US-18 y todavía no existen, así que solo una parte de los casos se puede activar antes que esa historia:

| Necesita | Casos |
| --- | --- |
| Solo el calendario, que ya existe (13) | AC1-001 a AC1-004, AC1-006, AC1-008, AC1-009, AC2-002, AC2-006, AC3-005, AC4-002, AC5-001, AC6-001 |
| También los indicadores de US-18 (18) | AC1-005, AC1-007, AC2-001, AC2-003 a AC2-005, AC2-007, AC3-001 a AC3-004, AC4-001, AC4-003, AC4-004, AC5-002, AC6-002, AC6-003, AC7-001 |

Escribir un `.xlsx` pide además una dependencia nueva. `src/personas/carga.py` la evitó, pero allí el CSV bastaba y aquí el criterio pide Excel.

**Opciones.**

*Para la división:*

1. **Por contenido:** primero el calendario y después los indicadores, con una sola consulta para los tres formatos.
2. **Por formato**, como sugiere AC7: cada formato se construye por su cuenta y puede contradecir a otro.
3. **No dividir.**

*Para Excel:*

4. **Aceptar una dependencia** que escriba `.xlsx`.
5. **No ofrecer Excel**, reescribir AC2 y retirar AC2-003.

**Propuesta.** Opciones 1 y 4.

**Decisión.** Pendiente.

**Historial.**

- **2026-12-28. Propuesto.**
- **2026-12-29. Actualización.** La página de indicadores de US-18 ya existe (`3ab1b1c`) y sus reglas están decididas (ADR-G-32): los 18 casos que la necesitaban ya solo esperan la exportación.
