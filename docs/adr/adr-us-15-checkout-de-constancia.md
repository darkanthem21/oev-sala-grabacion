# Decisiones de US-15: Checkout de constancia

Registro de decisiones (ADR) cuyas causas y repercusiones quedan dentro de US-15. Los estados, los tipos de decisión, el modo de cerrar un ADR y la nota sobre la herramienta QA están en `adr-general.md`.

| Campo | Valor |
| --- | --- |
| Documento de casos | `docs/tests/us-15-checkout-de-constancia.md` |
| Fecha | 2026-12-17 |
| Decisiones generales que también la afectan | ADR-G-05 (inasistencia), ADR-G-13 (navegador) |

| ADR | Decisión | Tipo | Estado |
| --- | --- | --- | --- |
| ADR-15-01 | Respaldo del check-out en el navegador | Criterio abierto | Aceptado |
| ADR-15-02 | Evidencia: observaciones y fotografías | Valor sin criterio | Aceptado |
| ADR-15-03 | Edición del check-out ya enviado | Conflicto | Aceptado |
| ADR-15-04 | Ítems mínimos del listado de check-out | Alcance de las pruebas | Aceptado |

---

## ADR-15-01. Respaldo del check-out en el navegador

| Campo | Valor |
| --- | --- |
| Estado | Aceptado |
| Tipo | Criterio abierto |
| Criterios | US-15 AC8 ("Que se registre en caché del navegador por si se corta el internet. Se puede enviar cuando vuelva el internet.") |
| Casos afectados | US-15 AC8-001 a AC8-004 (pendientes de implementación) |

**Contexto.** AC8 no está implementado. Faltan reglas para diseñarlo y probarlo:

| Tema | Supuesto de los casos | Caso |
| --- | --- | --- |
| Qué se guarda | Lo ingresado en el checklist, que se recupera si se pierde la conexión o se recarga la página | AC8-001 |
| Envío diferido | Se puede enviar al volver la conexión y queda registrado una vez | AC8-002 |
| Limpieza | La copia local se borra al registrarse | AC8-003 |
| Otro registró mientras tanto | El envío diferido se rechaza sin duplicar | AC8-004 |
| Cuánto dura la copia | Sin definir | — |
| Protección de la copia | Sin definir (puede tener fotos y observaciones de otras personas) | — |

**Opciones.** Confirmar los cuatro supuestos y fijar la duración (por ejemplo, hasta el fin del día) y si la copia se cifra o se limita a texto sin fotos.

**Propuesta de QA.** Confirmar los supuestos, guardar hasta el fin del día y no guardar fotos en el navegador si no se pueden proteger. La forma de probarlo depende de ADR-G-13.

**Decisión.** Propuesta de QA - Aceptada.

---

## ADR-15-02. Evidencia: observaciones y fotografías

| Campo | Valor |
| --- | --- |
| Estado | Aceptado |
| Tipo | Valor sin criterio |
| Criterios | US-15 AC3 ("incluir un campo de observaciones y permitir adjuntar al menos una imagen como evidencia") |
| Casos afectados | US-15 AC2-005, AC3-001 a AC3-003 |

**Contexto.** AC3 habla de "permitir" una imagen, lo que suena opcional. El sistema exige más, y los casos verifican lo que exige:

| Regla del sistema | Caso |
| --- | --- |
| Cada ítem incumplido pide una observación de al menos 10 caracteres y su propia foto | AC2-005 |
| La foto final del cierre es obligatoria aunque todo se cumpla | AC3-001 |
| Solo JPEG, PNG o WebP, de hasta 5 MB | AC3-002, AC3-003 |

La foto final obligatoria llegó con el listado configurable, pero solo cambia los casos de esta historia.

**Opciones.** Confirmar las reglas y reescribir AC3 con ellas, o volver a la lectura del criterio (foto opcional): AC3-001 y AC2-005 cambian su oráculo.

**Propuesta de QA.** Confirmar las reglas y escribirlas en AC3: la foto obligatoria es la constancia que pide la historia ("dejar constancia del estado en que quedó la sala").

**Decisión.** Propuesta de QA - Aceptada.

---

## ADR-15-03. Edición del check-out ya enviado

| Campo | Valor |
| --- | --- |
| Estado | Aceptado |
| Tipo | Conflicto |
| Criterios | US-15 AC4 |
| Casos afectados | US-15 AC4-003 (marcado `decision_pendiente`) |

**Contexto.** US-15 AC4 dice que el registro "no debe ser editable". El sistema permite que su autor lo modifique durante los primeros 10 minutos (`editar_checkout`, solo el autor, plazo que no se reinicia al editar).

**Opciones.**

1. **Manda el criterio.** Se quita la edición del sistema. US-15 AC4-003 deja de estar pendiente y verifica que nadie edita. Se pierde la corrección de errores de tipeo justo después de enviar.
2. **Manda el sistema.** Se reescribe US-15 AC4 como "no editable por otras personas ni pasados 10 minutos del registro". US-15 AC4-003 verifica la edición del autor dentro del plazo y el rechazo fuera de él y por otra persona. No hay cambios de código.

**Propuesta de QA.** Opción 2: el sistema ya funciona así y la regla es verificable.

**Decisión.** Propuesta de QA - Aceptada.

---

## ADR-15-04. Ítems mínimos del listado de check-out

| Campo | Valor |
| --- | --- |
| Estado | Aceptado |
| Tipo | Alcance de las pruebas |
| Criterios | US-15 AC1 (ítems: asistencia, limpieza, sin daños, sin faltantes y puntualidad) |
| Casos afectados | US-15 AC1-002 |

**Contexto.** US-15 AC1 fija los ítems del checklist. El sistema deja que el administrador configure el listado, y US-15 AC1-002 prueba solo el listado por defecto. Hoy nada impide publicar un listado sin esos ítems.

**Opciones.**

1. **El sistema exige los ítems mínimos** al publicar un listado. Se agrega un caso en US-15 AC1.
2. **Basta con el listado por defecto.** Se reescribe US-15 AC1: los ítems son los del listado inicial y el administrador puede cambiarlos.

**Propuesta de QA.** Opción 2, si el cliente acepta que el listado es responsabilidad del administrador; si no, opción 1.

**Decisión.** Propuesta de QA - Aceptada.
