# Decisiones de US-15: Checkout de constancia

Registro de decisiones (ADR) cuyas causas y repercusiones quedan dentro de US-15. Los estados, los tipos de decisión, el modo de cerrar un ADR y la nota sobre la herramienta QA están en `adr-general.md`.

| Campo | Valor |
| --- | --- |
| Documento de casos | `docs/tests/us-15-checkout-de-constancia.md` |
| Fecha | 2026-12-17 |
| Decisiones generales que también la afectan | ADR-G-02 (edición del check-out), ADR-G-05 (inasistencia), ADR-G-13 (navegador), ADR-G-15 (ítems mínimos del listado) |

| ADR | Decisión | Tipo | Estado |
| --- | --- | --- | --- |
| ADR-15-01 | Respaldo del check-out en el navegador | Criterio abierto | Aceptado |
| ADR-15-02 | Evidencia: observaciones y fotografías | Valor sin criterio | Aceptado |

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

La foto final obligatoria llegó con el listado configurable (US-20), pero solo cambia los casos de esta historia.

**Opciones.** Confirmar las reglas y reescribir AC3 con ellas, o volver a la lectura del criterio (foto opcional): AC3-001 y AC2-005 cambian su oráculo.

**Propuesta de QA.** Confirmar las reglas y escribirlas en AC3: la foto obligatoria es la constancia que pide la historia ("dejar constancia del estado en que quedó la sala").

**Decisión.** Propuesta de QA - Aceptada.
