# Decisiones de US-12: Historial de sanciones (administrador)

Registro de decisiones (ADR) cuyas causas y repercusiones quedan dentro de US-12. El formato de las fichas, los estados, los tipos de decisión, el modo de cerrar un ADR y los números retirados están en `adr-general.md`.

| Campo | Valor |
| --- | --- |
| Documento de casos | `docs/tests/us-12-historial-de-sanciones-administrador.md` |
| Fecha | 2026-12-22 |
| Decisiones generales que también la afectan | ADR-G-05 (inasistencia), ADR-G-12 (concurrencia), ADR-G-22 (división de las historias), ADR-G-24 (lo abierto en los diagramas de casos de uso), ADR-G-29 (qué es un incidente), ADR-G-38 (defectos que CI omite) |

| ADR | Decisión | Tipo | Estado |
| --- | --- | --- | --- |
| ADR-12-01 | Incidentes y duración que gatillan una sanción | Criterio abierto | Propuesto |
| ADR-12-02 | Editar una sanción existente en `/admin/` | Conflicto | Propuesto |

---

## ADR-12-01. Incidentes y duración que gatillan una sanción

| Campo | Valor |
| --- | --- |
| Estado | Propuesto |
| Tipo | Criterio abierto |
| Propone | QA |
| Criterios | US-12 AC8 ("¿Cuántos incidentes gatillan una sanción y de qué duración? Pendiente de definir con el cliente.") |
| Casos afectados | US-12 AC8-001, AC8-002 |

**Contexto.** AC8 es una pregunta: no dice cuántos incidentes gatillan una sanción, ni de qué duración, ni si la sanción la aplica el sistema o el administrador. Los casos AC8-001 y AC8-002 suponen una sanción automática, sin el administrador, con un número de incidentes de ejemplo (`3`) y la duración de Reglas. Ese supuesto choca con el «Para» de la historia: el administrador quiere «decidir con antecedentes si aplico una nueva sanción y por cuánto tiempo». Tampoco está claro qué se cuenta: los casos de US-12 toman como incidente cada pregunta del check-out respondida «No» (`docs/diagramas.md`), y Reglas tiene «Inasistencias para sancionar», que cuenta inasistencias (ADR-G-05) y no incidentes.

Hoy no existe ninguna sanción automática. Ejecutados sin su `skip`, AC8-001 falla en el oráculo, porque no se crea ninguna sanción, y AC8-002 pasa sin que nadie haya programado la regla: solo tendrá valor cuando exista (auditoría de US-12 en `de79529`).

ADR-G-22 dibujó la sanción automática como US-12b, una extensión del check-out (US-15a) que inicia el Personal de apoyo. ADR-G-24 la retiró de los diagramas porque sale de un criterio abierto. Viene de la auditoría de los diagramas de casos de uso del 2026-12-22.

**Opciones.**

1. **Sanción automática.** Al llegar al umbral, el sistema sanciona por la duración definida, sin el administrador, y avisa al solicitante (AC7). AC8 se reescribe con el número, la duración y qué se cuenta. AC8-001 y AC8-002 quedan, con el número definido. US-12b vuelve al documento de casos de uso como extensión del check-out.
2. **El umbral señala y el administrador decide.** Al llegar al umbral, el solicitante queda señalado en el listado de AC1 y el administrador decide si lo sanciona. AC8 se reescribe en ese sentido. AC8-001 y AC8-002 se reescriben.
3. **Sin umbral.** AC8 se retira: el administrador decide siempre con los antecedentes de AC1 y AC4. AC8-001 y AC8-002 se retiran.

**Propuesta.** Definirlo con el cliente, junto con el número, la duración y si se cuentan incidentes o inasistencias. La opción 2 es la que sigue el «Para» de la historia.

**Decisión.** Pendiente. Mientras tanto, el diagrama de US-12 no dibuja la sanción automática: nombra AC8 en una nota que apunta a este ADR.

**Historial.**

- **2026-12-24. Propuesto.**
- **2026-12-29. Actualización.** Una parte de la opción 2 ya existe desde `460cc54`, y el contexto no la nombra: el panel de Sanciones marca «Llega al umbral de N» a quien alcanza las inasistencias de Reglas, y decide el administrador. Cuenta inasistencias y no incidentes. Sigue por definir qué se cuenta, cuántos y por cuánto tiempo se sanciona.

---

## ADR-12-02. Editar una sanción existente en `/admin/`

| Campo | Valor |
| --- | --- |
| Estado | Propuesto |
| Tipo | Conflicto |
| Propone | QA |
| Criterios | US-12 AC5 ("levantar una sanción antes de tiempo dejando registrado el motivo"), AC6 ("Toda aplicación o levantamiento de sanción debe registrarse con el administrador, la fecha y la hora") |
| Casos afectados | Ninguno hoy: es un escenario sin caso |

**Contexto.** En `/admin/`, el superusuario puede adelantar el término de una sanción vigente. El efecto es el mismo que levantarla, pero sin motivo, sin quién la levantó y sin aviso: el historial dice «Sanción terminada» y solo queda la entrada del registro interno de `/admin/`. También puede cambiarle la persona o el motivo. `docs/uso.md` documenta que puede acortarla, así que no está claro si es un incumplimiento de AC5 y AC6 o una excepción aceptada. Se comprobó adelantando un término del 31/03 al 09/03 (auditoría de US-12 en `de79529`).

**Opciones.**

1. **Una sanción guardada es de solo lectura en `/admin/`** y se levanta desde el panel. Se agrega un caso en AC5.
2. **Se puede editar, pero adelantar el término pide motivo** y queda registrado como levantamiento. Se agrega un caso en AC5 y otro en AC6.
3. **Se mantiene como está**, y AC5 y AC6 dicen que el superusuario queda fuera.

**Propuesta.** Opción 1: cumple los dos criterios con el menor cambio. Al aplicarla, actualizar `docs/uso.md`.

**Decisión.** Pendiente.

**Historial.**

- **2026-12-24. Propuesto.**
