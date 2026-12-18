# Decisiones de US-01: Inicio de sesión

Registro de decisiones (ADR) cuyas causas y repercusiones quedan dentro de US-01. Los estados, los tipos de decisión, el modo de cerrar un ADR y la nota sobre la herramienta QA están en `adr-general.md`.

| Campo | Valor |
| --- | --- |
| Documento de casos | `docs/tests/us-01-inicio-de-sesion.md` |
| Fecha | 2026-12-17 |
| Decisiones generales que también la afectan | ADR-G-01 (cuenta desactivada), ADR-G-10 (puerta frente a roles), ADR-G-13 (navegador), ADR-G-14 (textos de AC7), ADR-G-16 (duración del bloqueo) |

| ADR | Decisión | Tipo | Estado |
| --- | --- | --- | --- |
| ADR-01-01 | El código de 6 dígitos frente al enlace de recuperación | Conflicto | Aceptado |
| ADR-01-02 | Reglas del código de 6 dígitos | Criterio abierto | Aceptado |

---

## ADR-01-01. El código de 6 dígitos frente al enlace de recuperación

| Campo | Valor |
| --- | --- |
| Estado | Aceptado |
| Tipo | Conflicto |
| Criterios | US-01 AC6, AC7 |
| Casos afectados | US-01 AC6-003, AC6-006, AC6-007, AC6-008, AC7-001 a AC7-008 |

**Contexto.** AC6 pide ofrecer el cambio de contraseña y hoy se hace con un enlace firmado por correo (Django). AC7 se agregó después: "El código tiene 6 dígitos, vence en 10 minutos y sirve una sola vez. Pedir uno nuevo anula el anterior." No dice si el código reemplaza al enlace, si convive con él o si es de otro flujo. Los casos de AC7 suponen que es el código de recuperación y quedan pendientes de implementación.

**Opciones.**

1. **El código reemplaza al enlace.** AC6-003, AC6-006, AC6-007 y AC6-008 se reescriben para usar el código; AC6-007 (vigencia y un solo uso del enlace) se funde con AC7-003 y AC7-004.
2. **Conviven.** Hay que escribir en AC6 o AC7 cuándo se usa cada uno. Se mantienen los casos de los dos y se agrega uno que pruebe que usar uno anula el otro.
3. **Es otro flujo** (por ejemplo, un segundo factor al iniciar sesión). Se reescriben AC7-001 a AC7-008 y AC6 queda como está.

**Propuesta de QA.** Opción 1: un solo mecanismo de recuperación es más fácil de probar y de explicar. Un código corto es más cómodo en el celular que un enlace largo.

**Decisión.** Propuesta de QA - Aceptada.

---

## ADR-01-02. Reglas del código de 6 dígitos

| Campo | Valor |
| --- | --- |
| Estado | Aceptado |
| Tipo | Criterio abierto |
| Criterios | US-01 AC7 |
| Casos afectados | US-01 AC7-001, AC7-003, AC7-007, AC7-008 |

**Contexto.** El criterio llegó sin nombre (se le puso "Código de 6 dígitos de un solo uso") y deja abiertos detalles que los casos tuvieron que suponer.

**Decisiones necesarias.**

| Tema | Supuesto de los casos | Caso |
| --- | --- | --- |
| Cómo llega el código | Por correo, al pedir el cambio de contraseña | AC7-001 |
| Límite de los 10 minutos | Sirve a los 9 min 59 s y no a los 10 min 1 s; falta decir qué pasa justo a los 10:00 | AC7-003 |
| Cuenta del código | El código sirve solo para la cuenta que lo pidió | AC7-007 |
| Intentos fallidos | Tras 5 códigos incorrectos seguidos el código queda anulado (umbral de AC5, `intentos_maximos`) | AC7-008 |
| Nombre del criterio | "Código de 6 dígitos de un solo uso" | — |

**Por qué importa el límite de intentos.** El criterio no lo pide, pero sin él un código de 6 dígitos con 10 minutos de vigencia se puede adivinar probando combinaciones. Es un riesgo de seguridad del mismo flujo (protocolo QA, 3.3).

**Propuesta de QA.** Confirmar los cinco supuestos; para el límite de los 10 minutos, que a los 10:00 exactos ya no sirva. Agregar al criterio el límite de intentos.

**Decisión.** Propuesta de QA - Aceptada.

