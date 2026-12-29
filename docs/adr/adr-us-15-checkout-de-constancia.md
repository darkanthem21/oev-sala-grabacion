# Decisiones de US-15: Checkout de constancia

Registro de decisiones (ADR) cuyas causas y repercusiones quedan dentro de US-15. Los estados, los tipos de decisión, el modo de cerrar un ADR y la nota sobre la herramienta QA están en `adr-general.md`.

| Campo | Valor |
| --- | --- |
| Documento de casos | `docs/tests/us-15-checkout-de-constancia.md` |
| Fecha | 2026-12-17 |
| Decisiones generales que también la afectan | ADR-G-05 (inasistencia), ADR-G-12 (concurrencia), ADR-G-13 (navegador), ADR-G-14 (textos sin implementar), ADR-G-15 (ítems mínimos del listado), ADR-G-20 (pendientes para el administrador), ADR-G-21 (inasistencia en el historial), ADR-G-28 (inasistencia y observaciones), ADR-G-30 (corrección con un incidente ya enviado), ADR-G-31 (envío diferido), ADR-G-35 (consultas del check-out sin criterio), ADR-G-38 (defectos que CI omite), ADR-P-02 (check-out completado) |

| ADR | Decisión | Tipo | Estado |
| --- | --- | --- | --- |
| ADR-15-01 | Respaldo del check-out en el navegador | Criterio abierto | Aceptado |
| ADR-15-02 | Evidencia: observaciones y fotografías | Valor sin criterio | Aplicado |
| ADR-15-03 | Edición del check-out ya enviado | Conflicto | Aplicado |

ADR-15-04 (ítems mínimos del listado de check-out) volvió a `adr-general.md` como ADR-G-15, su número original, porque involucra a US-15 y a US-20. ADR-15-05 (envío diferido: la foto obligatoria y el aviso de rechazo) pasó a `adr-general.md` como ADR-G-31, porque US-16 AC8 pide el mismo respaldo sobre el mismo formulario. Los números ADR-15-04 y ADR-15-05 no se reutilizan.

---

## ADR-15-01. Respaldo del check-out en el navegador

| Campo | Valor |
| --- | --- |
| Estado | Aceptado |
| Tipo | Criterio abierto |
| Criterios | US-15 AC8 ("Que se registre en caché del navegador por si se corta el internet. Se puede enviar cuando vuelva el internet.") |
| Casos afectados | US-15 AC8-001 a AC8-004; US-16 AC8-001 y AC8-004, que toman la misma regla (todos pendientes de implementación) |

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

**Falta para pasar a Aplicado (2026-12-29).** US-15 AC8 tiene las reglas desde `a92d655`: qué se guarda, hasta cuándo y sin las fotos. Falta implementar el respaldo. Antes hay que decidir en ADR-G-31 cómo llega la foto obligatoria en un envío diferido. La forma de probarlo depende de ADR-G-13.

---

## ADR-15-02. Evidencia: observaciones y fotografías

| Campo | Valor |
| --- | --- |
| Estado | Aplicado |
| Tipo | Valor sin criterio |
| Criterios | US-15 AC3 ("incluir un campo de observaciones y permitir adjuntar al menos una imagen como evidencia") |
| Casos afectados | US-15 AC2-005, AC3-001 a AC3-003; US-16 AC2-003 (toma los mismos formatos y tamaño) |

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

**Aplicación (2026-12-29).** Pasa de Aceptado a Aplicado. US-15 AC3 tiene las tres reglas desde `a92d655`. Los casos afectados pasan. Si la inasistencia también debe llevar foto sigue abierto en ADR-G-28.

---

## ADR-15-03. Edición del check-out ya enviado

| Campo | Valor |
| --- | --- |
| Estado | Aplicado |
| Tipo | Conflicto |
| Criterios | US-15 AC4 |
| Casos afectados | US-15 AC4-003 (aplica la opción 2 y prueba además que editar no reinicia el plazo); repercute en US-16 AC6-003, AC6-004, AC6-006 y AC7-005 |

**Contexto.** US-15 AC4 dice que el registro "no debe ser editable". El sistema permite que su autor lo modifique durante los primeros 10 minutos (`editar_checkout`, solo el autor, plazo que no se reinicia al editar).

**Opciones.**

1. **Manda el criterio.** Se quita la edición del sistema. US-15 AC4-003 deja de estar pendiente y verifica que nadie edita. Se pierde la corrección de errores de tipeo justo después de enviar.
2. **Manda el sistema.** Se reescribe US-15 AC4 como "no editable por otras personas ni pasados 10 minutos del registro". US-15 AC4-003 verifica la edición del autor dentro del plazo y el rechazo fuera de él y por otra persona. No hay cambios de código.

**Propuesta de QA.** Opción 2: el sistema ya funciona así y la regla es verificable.

**Decisión.** Propuesta de QA - Aceptada.

**Nota.** Esta decisión solo consideró US-15 AC4. US-16 AC6 pide que el reporte de incidente, que es parte del check-out, no se pueda editar después del envío. ADR-G-30 trata ese conflicto.

**Aplicación (2026-12-29).** Pasa de Aceptado a Aplicado. Desde `a92d655`, US-15 AC4 permite que el autor corrija durante 10 minutos, y US-15 AC4-003 pasa. El conflicto con US-16 AC6 sigue abierto en ADR-G-30, que puede acotar esta decisión: US-16 AC6-003, AC6-004 y AC6-006 fallan por él.
