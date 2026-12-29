# Decisiones de US-08: Gestión de roles y usuarios

Registro de decisiones (ADR) cuyas causas y repercusiones quedan dentro de US-08. Los estados, los tipos de decisión, el modo de cerrar un ADR y la nota sobre la herramienta QA están en `adr-general.md`.

| Campo | Valor |
| --- | --- |
| Documento de casos | `docs/tests/us-08-gestion-de-roles-y-usuarios.md` |
| Fecha | 2026-12-17 |
| Decisiones generales que también la afectan | ADR-G-01 (cuenta desactivada), ADR-G-10 (puerta frente a roles), ADR-G-12 (concurrencia), ADR-G-17 (intentos de una cuenta desactivada), ADR-G-38 (defectos que CI omite) |

| ADR | Decisión | Tipo | Estado |
| --- | --- | --- | --- |
| ADR-08-01 | Quién da y quita el rol de administrador | Interpretación | Aceptado |
| ADR-08-02 | Supuestos de creación de cuentas y de historiales | Interpretación | Aplicado |
| ADR-08-03 | Criterios citados en el código que no están en la historia | Criterio abierto | Propuesto |
| ADR-08-04 | Carga de cuentas en lote desde una planilla | Criterio abierto | Aceptado |

---

## ADR-08-01. Quién da y quita el rol de administrador

| Campo | Valor |
| --- | --- |
| Estado | Aceptado |
| Tipo | Interpretación |
| Criterios | US-08 AC6 ("Debe existir siempre al menos un administrador activo… POR DISCUTIR: superusuario, administrador, ¿se pueden crear nuevos administradores? ¿Se puede eliminar el rol administrador de un usuario?") |
| Casos afectados | US-08 AC1-005, AC6-001 a AC6-006 (AC6-002 hoy falla) y AC8-005 (la misma regla en la carga en lote) |

**Contexto.** El criterio deja la regla abierta. La regla vigente, que prueban los casos:

- solo el superusuario da o quita el rol de administrador y edita la cuenta de otro administrador (AC6-006, AC1-005);
- nadie puede desactivarse ni quitarse el rol de administrador a sí mismo (AC6-005);
- siempre queda al menos un administrador activo, también desde la administración de Django (AC6-001 a AC6-004).

**Opciones.**

1. **Confirmar la regla vigente** y escribirla en AC6, quitando el "POR DISCUTIR".
2. **Cualquier administrador da y quita el rol** a otros (sin superusuario). AC6-006 y AC1-005 se invierten; se mantienen las demás reglas.

**Propuesta de QA.** Opción 1: limita quién puede crear administradores y deja un responsable claro.

**Decisión.** Propuesta de QA - Aceptada.

**Falta para pasar a Aplicado (2026-12-29).** US-08 AC6 tiene la regla desde `a92d655`. Falta un camino por cerrar: en `/admin/` se puede renombrar o borrar el grupo Administrador, y el sistema queda sin administradores activos. US-08 AC6-002 falla por eso.

---

## ADR-08-02. Supuestos de creación de cuentas y de historiales

| Campo | Valor |
| --- | --- |
| Estado | Aplicado |
| Tipo | Interpretación |
| Criterios | US-08 AC1, AC4, AC5 |
| Casos afectados | US-08 AC1-002, AC4-004, AC5-002 |

**Contexto.** Tres puntos que los casos dan por hechos y el criterio no dice:

| Supuesto | Caso | Criterio |
| --- | --- | --- |
| Al crear la cuenta, la persona recibe un correo para crear su contraseña (el administrador no la define) | AC1-002 | AC1 solo pide nombre, correo y rol |
| El administrador también entra al historial de validación (decisión del 04/10: el administrador valida) | AC5-002 | AC5 dice "las pantallas que le corresponden" |
| Los "historiales y reportes" donde siguen apareciendo las reservas de una cuenta desactivada son el historial de validación y las sanciones | AC4-004 | AC4 no dice cuáles son los reportes |

**Opciones.** Confirmar cada supuesto o corregirlo; si hay otros reportes (por ejemplo, el historial de check-out), agregarlos a AC4-004.

**Propuesta de QA.** Confirmar los tres y escribirlos en el criterio que corresponde.

**Decisión.** Propuesta de QA - Aceptada.

**Aplicación (2026-12-29).** Pasa de Aceptado a Aplicado. Los tres supuestos están en sus criterios desde `a92d655`: el correo para crear la contraseña en US-08 AC1, los historiales en AC4 y el acceso del administrador al historial de validación en AC5. Los tres casos pasan.

---

## ADR-08-03. Criterios citados en el código que no están en la historia

| Campo | Valor |
| --- | --- |
| Estado | Propuesto |
| Tipo | Criterio abierto |
| Criterios | US-08 AC7, AC10 y AC11 (citados en el código, ausentes del documento de casos); AC8 y AC9 pasaron a ADR-08-04 |
| Casos afectados | Ninguno |

**Contexto.** El código de `personas` cita criterios de US-08 que el documento de casos no tiene:

| Criterio citado | Qué hace |
| --- | --- |
| AC7 | Ícono y color de cada rol |
| AC8 y AC9 | Carga de cuentas en lote desde una planilla, con el correo para crear la contraseña |
| AC10 | Registro de cambios de las cuentas (`CambioUsuario`) |
| AC11 | Cuenta técnica de soporte (`is_staff`, sin rol) |

La carga en lote solo la prueba US-05 AC5-003, por el área que asigna, y el reenvío del correo de la contraseña no tiene ningún caso. Viene de la auditoría de US-08 en `d9c19fc`.

**Opciones.**

1. **Forman parte de US-08.** Se agregan los criterios al backlog y al documento de casos, con sus casos.
2. **No forman parte.** Se corrigen las citas del código para que no nombren criterios que no existen, o se llevan a la historia que corresponda.

**Propuesta de QA.** Revisar el backlog: lo que pidió el cliente (la carga en lote, el registro de cambios) entra como criterio con sus casos; lo técnico (la cuenta de soporte) se queda fuera de los criterios y se corrige su cita.

**Decisión.** Pendiente.

> La carga en lote (AC8 y AC9) pasó a ADR-08-04, ya decidida. Este ADR sigue abierto para AC7, AC10 y AC11.

**Novedad (2026-12-29).** La carga en lote ya tiene sus criterios y ocho casos propios en US-08, desde `dc7224a`: el contexto es anterior a ese commit. El reenvío del correo de la contraseña sigue sin caso.

---

## ADR-08-04. Carga de cuentas en lote desde una planilla

| Campo | Valor |
| --- | --- |
| Estado | Aceptado |
| Tipo | Criterio abierto |
| Criterios | US-08 AC8 y AC9 (escritos en el documento de casos desde `dc7224a`; venían en ADR-08-03) |
| Casos afectados | US-08 AC8-001 a AC8-006, AC9-001 y AC9-002; US-05 AC5-003, por el área que asigna |

**Contexto.** El código de `personas` carga cuentas en lote desde una planilla y envía a cada persona el correo para crear su contraseña, y cita los criterios AC8 y AC9 de US-08. La historia no tiene esos criterios. ADR-08-03 los dejó abiertos junto con los demás criterios citados en el código (AC7, AC10 y AC11).

**Opciones.**

1. **Forma parte de US-08.** Se agregan los criterios al backlog y al documento de casos, con sus casos.
2. **No forma parte.** Se corrigen las citas del código para que no nombren criterios que no existen.

**Decisión.** Opción 1 - Aceptada (registrada el 2026-12-22). Es una decisión posterior al kickoff, que se añadió tras conversaciones con el cliente: por eso ningún criterio de US-08 la nombra. Queda pendiente escribir los criterios en el backlog y en el documento de casos de US-08, con sus casos. Hasta entonces, el diagrama de casos de uso de US-08a cita este ADR en el caso de uso «Cargar cuentas desde una planilla» (ADR-G-24).

**Falta para pasar a Aplicado (2026-12-29).** Los criterios AC8 y AC9 y sus ocho casos están en el documento de US-08 desde `dc7224a`, y los casos pasan. Conservan los números que ya citaban el código y este ADR. Falta copiarlos en el backlog. El diagrama de US-08a todavía cita este ADR: con el criterio escrito, le corresponde citar AC8 y AC9 (ADR-G-24).

**Novedad (2026-12-29).** El diagrama de casos de uso de US-08a ya cita AC8 y AC9. Solo falta el backlog.
