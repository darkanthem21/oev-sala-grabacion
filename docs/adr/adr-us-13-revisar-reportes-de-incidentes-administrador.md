# Decisiones de US-13: Revisar reportes de incidentes (administrador)

Registro de decisiones (ADR) cuyas causas y repercusiones quedan dentro de US-13. El formato de las fichas, los estados, los tipos de decisión, el modo de cerrar un ADR y los números retirados están en `adr-general.md`.

| Campo | Valor |
| --- | --- |
| Documento de casos | `docs/tests/us-13-revisar-reportes-de-incidentes-administrador.md` |
| Fecha | 2026-12-26 |
| Decisiones generales que también la afectan | ADR-G-13 (navegador), ADR-G-14 (textos sin implementar), ADR-G-29 (qué es un reporte y su tipo), ADR-G-30 (corrección del check-out ya enviado), ADR-G-35 (consultas del check-out sin criterio), ADR-G-38 (defectos que CI omite) |

| ADR | Decisión | Tipo | Estado |
| --- | --- | --- | --- |
| ADR-13-01 | Qué filtran la fecha y el área del listado | Interpretación | Propuesto |
| ADR-13-02 | Sanción aplicada desde el reporte y su vínculo | Interpretación | Propuesto |
| ADR-13-03 | Acceso del personal de apoyo a los reportes del administrador | Criterio abierto | Aceptado |
| ADR-13-04 | Ver la evidencia: en la página o por descarga | Interpretación | Propuesto |

---

## ADR-13-01. Qué filtran la fecha y el área del listado

| Campo | Valor |
| --- | --- |
| Estado | Propuesto |
| Tipo | Interpretación |
| Propone | QA |
| Criterios | US-13 AC4 ("El listado debe poder filtrarse por fecha, por área académica y por usuario responsable") |
| Casos afectados | US-13 AC4-001, AC4-005, AC4-006 y AC4-008 (pendientes de implementación) |

**Contexto.** El listado de incidencias del administrador no tiene filtros: con `?fecha=2027-03-02` la lista no cambia. Los casos ya fijan tres lecturas que el criterio deja abiertas, y dos partes del sistema usan la otra:

| Tema | Supuesto de los casos | La otra lectura |
| --- | --- | --- |
| Un día o un rango | Un solo día (AC4-001, AC4-008) | Un rango, que cambia los campos del filtro |
| Qué fecha | La del bloque (AC4-006) | La del registro: así agrupa el Historial del check-out (`docs/uso.md`) |
| Qué área | La de la reserva (AC4-005) | La de la persona: así filtra el listado de sanciones de US-12 |

Viene de la auditoría de US-13 en `4792cf3`.

**Opciones.**

*Para la fecha:*

1. **Fecha del bloque, con un día o un rango.**
2. **Fecha del bloque, solo un día.**
3. **Fecha del registro**, y AC4-006 cambia su oráculo.

*Para el área:*

4. **La de la reserva.**
5. **La de la persona**, y AC4-005 cambia su oráculo.

**Propuesta.** Opciones 1 y 4: son la fecha y el área que muestra cada reporte. Con el rango, AC4-008 espera un inicio y un término.

**Decisión.** Pendiente.

**Historial.**

- **2026-12-28. Propuesto.**

---

## ADR-13-02. Sanción aplicada desde el reporte y su vínculo

| Campo | Valor |
| --- | --- |
| Estado | Propuesto |
| Tipo | Interpretación |
| Propone | QA |
| Criterios | US-13 AC5 ("aplicar una sanción al usuario responsable sin salir de la vista"), AC7 ("Cada reporte debe indicar si ya derivó en una sanción y cuál") |
| Casos afectados | US-13 AC5-001, AC5-004, AC7-001 y AC7-002 (pendientes de implementación) |

**Contexto.** El reporte no permite sancionar, y una sanción no guarda de qué reporte viene: `Sancion` (`src/personas/models.py`) solo se relaciona con el usuario. Hoy se sanciona desde el detalle de la persona (US-12 AC3). El criterio no dice tres cosas: si «sin salir de la vista» admite recargar la página, si «derivó» exige que la sanción se aplique desde el reporte, y si un reporte puede derivar en más de una sanción. Viene de la auditoría de US-13 en `4792cf3`.

**Opciones.**

*¿Puede recargar la página?*

1. **Sí**, si vuelve al mismo reporte.
2. **No:** el envío se hace sin recargar, y probarlo pide un navegador (ADR-G-13).

*¿Qué es «derivó»?*

3. **La sanción se aplicó desde el reporte**, y `Sancion` guarda una relación opcional con el check-out.
4. **También se puede vincular a mano** una sanción aplicada desde la persona.

*¿Cuántas sanciones por reporte?*

5. **Una sola.**
6. **Varias**, y hay que definir cómo se distingue un envío repetido.

**Propuesta.** Opciones 1, 3 y 5: es lo que suponen los casos, y una sola sanción por reporte resuelve además el envío repetido (AC5-004). Desde cuándo se puede sancionar depende de ADR-G-30.

**Decisión.** Pendiente.

**Historial.**

- **2026-12-28. Propuesto.**

---

## ADR-13-03. Acceso del personal de apoyo a los reportes del administrador

| Campo | Valor |
| --- | --- |
| Estado | Aceptado |
| Tipo | Criterio abierto |
| Propone | QA |
| Criterios | US-13 AC1 y AC2 (el actor es el administrador; no dicen quién no puede entrar) |
| Casos afectados | US-13 AC1-005 y AC2-005 (pasan) |

**Contexto.** Hoy el personal de apoyo no puede abrir el listado ni el reporte del administrador: las dos páginas exigen el rol de administrador. Ningún caso lo prueba, y si alguien las abriera al personal de apoyo, AC1-005 y AC2-005 seguirían pasando. El riesgo es bajo, porque el personal de apoyo ya ve los mismos datos en `/apoyo/incidencias/` y en `/apoyo/checkout/<código>/integridad/`. Subirá cuando el reporte permita sancionar (AC5), aunque AC5-005 ya cubre ese envío. Viene de la auditoría de US-13 en `4792cf3`.

**Opciones.**

1. **Solo el administrador.** AC1-005 y AC2-005 agregan una cuenta con el rol de apoyo. No hay cambios de código.
2. **También el personal de apoyo**, solo para leer. Hay que ocultarle la sanción.

**Propuesta.** Opción 1: el administrador es el actor de la historia, y el personal de apoyo ya tiene sus propias páginas.

**Decisión.** Aceptada (registrada el 2026-12-29), a pedido de QA: opción 1. Solo el administrador abre el listado y el reporte.

**Historial.**

- **2026-12-28. Propuesto.**
- **2026-12-29. Aceptado.** La decisión es anterior: unas las tomó el equipo y otras las pidió el cliente, y no quedó anotado cuál fue el caso de esta ni su fecha. Se registra ahora porque el sistema ya funciona así.
- **2026-12-29. Falta para Aplicado.** Sumar una cuenta con el rol de apoyo a US-13 AC1-005 y AC2-005.
- **2026-12-29. Actualización.** US-13 AC1-005 y AC2-005 incluyen una cuenta con el rol de apoyo. Falta para Aplicado: el diagrama de US-13 y `docs/tests/casos-de-uso.md`, que todavía dan este acceso por abierto.

---

## ADR-13-04. Ver la evidencia: en la página o por descarga

| Campo | Valor |
| --- | --- |
| Estado | Propuesto |
| Tipo | Interpretación |
| Propone | QA |
| Criterios | US-13 AC3 ("El administrador debe poder ver la evidencia fotográfica adjunta en tamaño legible") |
| Casos afectados | US-13 AC3-003 (hoy falla), AC3-001 (pasa) |

**Contexto.** El reporte no muestra ninguna imagen: ofrece los botones «Descargar foto de integridad» y «Descargar fotografía final», y las dos vistas obligan al navegador a descargar (`Content-Disposition: attachment`). AC3-003 falla por eso (su Observación QA, Media). `docs/uso.md` describe esa descarga para el reporte del personal de apoyo. El criterio tampoco dice qué medida es «legible»: AC3-001 usa 1280 píxeles de ancho, un valor propio del caso. Viene de la auditoría de US-13 en `4792cf3`.

**Opciones.**

1. **La imagen se ve en la página**, y su enlace lleva a una foto de al menos 1280 píxeles de ancho, si el original los tiene.
2. **La descarga vale como forma de «ver».** Se reescribe AC3, se cierra la Observación QA y AC3-003 retira las aserciones que piden ver las fotos.

En las dos hay que confirmar los 1280 píxeles o fijar otra medida, que cambia AC3-001.

**Propuesta.** Opción 1, con 1280 píxeles: el administrador evalúa la gravedad sin salir del reporte.

**Decisión.** Pendiente.

**Historial.**

- **2026-12-28. Propuesto.**
