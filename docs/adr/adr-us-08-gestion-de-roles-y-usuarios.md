# Decisiones de US-08: Gestión de roles y usuarios

Registro de decisiones (ADR) cuyas causas y repercusiones quedan dentro de US-08. Los estados, los tipos de decisión, el modo de cerrar un ADR y la nota sobre la herramienta QA están en `adr-general.md`.

| Campo | Valor |
| --- | --- |
| Documento de casos | `docs/tests/us-08-gestion-de-roles-y-usuarios.md` |
| Fecha | 2026-12-17 |
| Decisiones generales que también la afectan | ADR-G-01 (cuenta desactivada), ADR-G-10 (puerta frente a roles), ADR-G-12 (concurrencia) |

| ADR | Decisión | Tipo | Estado |
| --- | --- | --- | --- |
| ADR-08-01 | Quién da y quita el rol de administrador | Interpretación | Aceptado |
| ADR-08-02 | Supuestos de creación de cuentas y de historiales | Interpretación | Aceptado |

---

## ADR-08-01. Quién da y quita el rol de administrador

| Campo | Valor |
| --- | --- |
| Estado | Aceptado |
| Tipo | Interpretación |
| Criterios | US-08 AC6 ("Debe existir siempre al menos un administrador activo… POR DISCUTIR: superusuario, administrador, ¿se pueden crear nuevos administradores? ¿Se puede eliminar el rol administrador de un usuario?") |
| Casos afectados | US-08 AC1-005, AC6-001 a AC6-006 |

**Contexto.** El criterio deja la regla abierta. La regla vigente, que prueban los casos:

- solo el superusuario da o quita el rol de administrador y edita la cuenta de otro administrador (AC6-006, AC1-005);
- nadie puede desactivarse ni quitarse el rol de administrador a sí mismo (AC6-005);
- siempre queda al menos un administrador activo, también desde la administración de Django (AC6-001 a AC6-004).

**Opciones.**

1. **Confirmar la regla vigente** y escribirla en AC6, quitando el "POR DISCUTIR".
2. **Cualquier administrador da y quita el rol** a otros (sin superusuario). AC6-006 y AC1-005 se invierten; se mantienen las demás reglas.

**Propuesta de QA.** Opción 1: limita quién puede crear administradores y deja un responsable claro.

**Decisión.** Propuesta de QA - Aceptada.

---

## ADR-08-02. Supuestos de creación de cuentas y de historiales

| Campo | Valor |
| --- | --- |
| Estado | Aceptado |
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
