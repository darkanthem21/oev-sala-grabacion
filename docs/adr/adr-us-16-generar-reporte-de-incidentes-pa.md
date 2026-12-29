# Decisiones de US-16: Generar reporte de incidentes (personal de apoyo)

Registro de decisiones (ADR) cuyas causas y repercusiones quedan dentro de US-16. El formato de las fichas, los estados, los tipos de decisión, el modo de cerrar un ADR y los números retirados están en `adr-general.md`.

| Campo | Valor |
| --- | --- |
| Documento de casos | `docs/tests/us-16-generar-reporte-de-incidentes-pa.md` |
| Fecha | 2026-12-26 |
| Decisiones generales que también la afectan | ADR-G-13 (navegador), ADR-G-14 (textos sin implementar), ADR-G-29 (qué es un reporte y su tipo), ADR-G-30 (corrección del check-out ya enviado), ADR-G-31 (respaldo sin conexión), ADR-G-35 (consultas del check-out sin criterio), ADR-G-38 (defectos que CI omite) |

| ADR | Decisión | Tipo | Estado |
| --- | --- | --- | --- |
| ADR-16-01 | Cómo es el aviso de un incidente al administrador | Criterio abierto | Propuesto |

---

## ADR-16-01. Cómo es el aviso de un incidente al administrador

| Campo | Valor |
| --- | --- |
| Estado | Propuesto |
| Tipo | Criterio abierto |
| Propone | QA |
| Criterios | US-16 AC7 ("El sistema debe notificar al administrador cuando se genere un incidente") |
| Casos afectados | US-16 AC7-001, AC7-002 y AC7-005 (hoy fallan). Con otro canal cambian además AC7-003 y AC7-004 (hoy fallan) y la comprobación del correo de AC8-003 (pasa) |

**Contexto.** AC7 no dice por qué canal se avisa, a quién ni con qué datos. Hoy no sale ningún aviso (Observación QA de US-16 AC7-001, Alta). El correo es el único canal del sistema (`src/notificaciones/services.py`). Los casos suponen:

| Tema | Supuesto de los casos | Caso |
| --- | --- | --- |
| Canal y contenido | Un correo que identifica el bloque y al solicitante | AC7-001 |
| Destinatarios | Cada administrador activo, y nadie más | AC7-002 |
| Correo caído | El incidente y el check-out se guardan igual | AC7-004 |
| Incidente generado al corregir una respuesta | También avisa, una sola vez | AC7-005 |
| Varios incidentes en un check-out | Sin definir | — |

Viene de la auditoría de US-16 en `4792cf3`.

**Opciones.**

*Para el canal y los destinatarios:*

1. **Confirmar los supuestos.**
2. **Elegir otro canal, o un solo destinatario.** Cambia AC7-001 y AC7-002.

*Para varios incidentes de un mismo check-out:*

3. **Un solo correo** con todos.
4. **Un correo por incidente.**

**Propuesta.** Opciones 1 y 3: un solo correo por check-out, con todos sus incidentes. La corrección no tiene que esperar esta decisión: hoy falta cualquier canal que se elija.

**Decisión.** Pendiente.

**Historial.**

- **2026-12-28. Propuesto.**
