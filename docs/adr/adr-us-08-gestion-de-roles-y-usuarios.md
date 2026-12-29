# Decisiones de US-08: Gestión de roles y usuarios

Registro de decisiones (ADR) cuyas causas y repercusiones quedan dentro de US-08. El formato de las fichas, los estados, los tipos de decisión, el modo de cerrar un ADR y los números retirados están en `adr-general.md`.

| Campo | Valor |
| --- | --- |
| Documento de casos | `docs/tests/us-08-gestion-de-roles-y-usuarios.md` |
| Fecha | 2026-12-17 |
| Decisiones generales que también la afectan | ADR-G-01 (cuenta desactivada), ADR-G-10 (puerta frente a roles), ADR-G-12 (concurrencia), ADR-G-17 (intentos de una cuenta desactivada), ADR-G-38 (defectos que CI omite) |

| ADR | Decisión | Tipo | Estado |
| --- | --- | --- | --- |
| ADR-08-01 | Quién da y quita el rol de administrador | Interpretación | Aceptado |
| ADR-08-02 | Supuestos de creación de cuentas y de historiales | Interpretación | Aplicado |
| ADR-08-03 | Criterios citados en el código que no están en la historia | Criterio abierto | Aplicado |

---

## ADR-08-01. Quién da y quita el rol de administrador

| Campo | Valor |
| --- | --- |
| Estado | Aceptado |
| Tipo | Interpretación |
| Propone | QA |
| Criterios | US-08 AC6 ("Debe existir siempre al menos un administrador activo… POR DISCUTIR: superusuario, administrador, ¿se pueden crear nuevos administradores? ¿Se puede eliminar el rol administrador de un usuario?") |
| Casos afectados | US-08 AC1-005, AC6-001 a AC6-006 (AC6-002 hoy falla) y AC8-005 (la misma regla en la carga en lote) |

**Contexto.** El criterio deja la regla abierta. La regla vigente, que prueban los casos:

- solo el superusuario da o quita el rol de administrador y edita la cuenta de otro administrador (AC6-006, AC1-005);
- nadie puede desactivarse ni quitarse el rol de administrador a sí mismo (AC6-005);
- siempre queda al menos un administrador activo, también desde la administración de Django (AC6-001 a AC6-004).

**Opciones.**

1. **Confirmar la regla vigente** y escribirla en AC6, quitando el "POR DISCUTIR".
2. **Cualquier administrador da y quita el rol** a otros (sin superusuario). AC6-006 y AC1-005 se invierten; se mantienen las demás reglas.

**Propuesta.** Opción 1: limita quién puede crear administradores y deja un responsable claro.

**Decisión.** Aceptada (2026-12-18): opción 1. Se confirma la regla vigente.

**Historial.**

- **2026-12-18. Propuesto.**
- **2026-12-18. Aceptado.** Se acepta la propuesta de QA.
- **2026-12-29. Falta para Aplicado.** US-08 AC6 tiene la regla desde `c8f2537`. Falta un camino por cerrar: en `/admin/` se puede renombrar o borrar el grupo Administrador, y el sistema queda sin administradores activos. US-08 AC6-002 falla por eso.

---

## ADR-08-02. Supuestos de creación de cuentas y de historiales

| Campo | Valor |
| --- | --- |
| Estado | Aplicado |
| Tipo | Interpretación |
| Propone | QA |
| Criterios | US-08 AC1, AC4, AC5 |
| Casos afectados | US-08 AC1-002, AC4-004, AC5-002 |

**Contexto.** Tres puntos que los casos dan por hechos y el criterio no dice:

| Supuesto | Caso | Criterio |
| --- | --- | --- |
| Al crear la cuenta, la persona recibe un correo para crear su contraseña (el administrador no la define) | AC1-002 | AC1 solo pide nombre, correo y rol |
| El administrador también entra al historial de validación (decisión del 04/10: el administrador valida) | AC5-002 | AC5 dice "las pantallas que le corresponden" |
| Los "historiales y reportes" donde siguen apareciendo las reservas de una cuenta desactivada son el historial de validación y las sanciones | AC4-004 | AC4 no dice cuáles son los reportes |

**Opciones.** Se elige una para cada supuesto:

1. **Confirmarlo.**
2. **Corregirlo.** Si hay otros reportes (por ejemplo, el historial de check-out), se agregan a AC4-004.

**Propuesta.** Opción 1 para los tres, y escribirlos en el criterio que corresponde.

**Decisión.** Aceptada (2026-12-18): opción 1 para los tres supuestos.

**Historial.**

- **2026-12-18. Propuesto.**
- **2026-12-18. Aceptado.** Se acepta la propuesta de QA.
- **2026-12-29. Aplicado.** Los tres supuestos están en sus criterios desde `c8f2537`: el correo para crear la contraseña en US-08 AC1, los historiales en AC4 y el acceso del administrador al historial de validación en AC5. Los tres casos pasan.

---

## ADR-08-03. Criterios citados en el código que no están en la historia

| Campo | Valor |
| --- | --- |
| Estado | Aplicado |
| Tipo | Criterio abierto |
| Propone | QA |
| Criterios | US-08 AC7, AC10 y AC11 (citados en el código, ausentes del documento de casos); AC8 y AC9 (escritos en el documento de casos desde `b654ddc`) |
| Casos afectados | US-08 AC8-001 a AC8-006, AC9-001 y AC9-002; US-05 AC5-003, por el área que asigna la carga |

**Contexto.** El código de `personas` cita criterios de US-08 que el documento de casos no tenía:

| Criterio citado | Qué hace |
| --- | --- |
| AC7 | Ícono y color de cada rol |
| AC8 y AC9 | Carga de cuentas en lote desde una planilla, con el correo para crear la contraseña |
| AC10 | Registro de cambios de las cuentas (`CambioUsuario`) |
| AC11 | Cuenta técnica de soporte (`is_staff`, sin rol) |

La carga en lote solo la probaba US-05 AC5-003, por el área que asigna, y el reenvío del correo de la contraseña no tiene ningún caso. Viene de la auditoría de US-08 en `d9c19fc`.

**Opciones.** Se elige una para cada criterio:

1. **Forma parte de US-08.** Se agrega el criterio al backlog y al documento de casos, con sus casos.
2. **No forma parte.** Se corrigen las citas del código para que no nombren criterios que no existen, o se llevan a la historia que corresponda.

**Propuesta.** Revisar el backlog: lo que pidió el cliente (la carga en lote, el registro de cambios) entra como criterio con sus casos, opción 1; lo técnico (la cuenta de soporte) se queda fuera de los criterios y se corrige su cita, opción 2.

**Decisión.** Aceptada (2026-12-22 y 2026-12-29):

- *AC8 y AC9 (2026-12-22): opción 1.* La carga de cuentas en lote forma parte de US-08. Es una decisión posterior al kickoff, que se añadió tras conversaciones con el cliente.
- *AC7, AC10 y AC11 (2026-12-29), a pedido de QA: opción 2.* El ícono y el color de cada rol, el registro de cambios de las cuentas y la cuenta técnica no son criterios de US-08. El sistema los conserva y ningún caso los prueba como criterio. El código los cita con este ADR.

**Historial.**

- **2026-12-20. Propuesto.** Sobre los cinco criterios juntos.
- **2026-12-22. Aceptado.** Solo AC8 y AC9, que pasaron a ADR-08-04. Quedaba pendiente escribirlos en el backlog y en el documento de casos, con sus casos. Hasta entonces, el diagrama de casos de uso de US-08a citaba el ADR en «Cargar cuentas desde una planilla» (ADR-G-24).
- **2026-12-29. Falta para Aplicado.** Los criterios AC8 y AC9 y sus ocho casos están en el documento de US-08 desde `b654ddc`, y los casos pasan. Conservan los números que ya citaba el código. El diagrama de US-08a ya cita AC8 y AC9. Falta copiarlos en el backlog y decidir AC7, AC10 y AC11. El reenvío del correo de la contraseña sigue sin caso.
- **2026-12-29. Fusionado.** ADR-08-04, «Carga de cuentas en lote desde una planilla», resolvía una parte de este ADR y se reúne aquí.
- **2026-12-29. Aplicado.** Se decide lo que faltaba. Para el registro de cambios se elige la opción 2 y no la 1 de la propuesta: no consta en el repositorio que el cliente lo haya pedido, y un criterio nuevo tendría que pasar por todo el ciclo QA cuando ya se está en la última entrega. Si el cliente lo pide, se reabre con un número nuevo. AC7, AC10 y AC11 quedan sin usar en la numeración. El código, los diagramas y los documentos ya no los citan (ADR-G-39). Siguen sin comprobarse la copia de AC8 y AC9 en el backlog y sin caso el reenvío del correo de la contraseña.
