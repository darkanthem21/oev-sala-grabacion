# Decisiones de US-04: Panel de administrador

Registro de decisiones (ADR) cuyas causas y repercusiones quedan dentro de US-04. Los estados, los tipos de decisión, el modo de cerrar un ADR y la nota sobre la herramienta QA están en `adr-general.md`.

| Campo | Valor |
| --- | --- |
| Documento de casos | `docs/tests/us-04-panel-de-administrador.md` |
| Fecha | 2026-12-17 |

US-04 no tiene decisiones propias: todo lo que está por decidir en sus criterios se aplica en otras historias (los límites y parámetros, al solicitar o al resolver; los términos, en el asistente; el plazo, en el recordatorio). Esas decisiones están en `adr-general.md`:

| ADR | Decisión | Criterio de US-04 | Otras historias |
| --- | --- | --- | --- |
| ADR-G-04 | Solicitud que supera un límite: rechazo o marca | AC6, AC7 | US-02, US-07 |
| ADR-G-06 | Otros parámetros configurables | AC6 | US-02, US-07 |
| ADR-G-07 | Límite de bloques por oficina y por persona | AC7 | US-02, US-05 |
| ADR-G-08 | Términos vacíos y evidencia de la aceptación | AC5 | US-02 |
| ADR-G-09 | Plazo de confirmación: fijo o configurable | AC1 | US-03 |
| ADR-G-16 | Duración y configuración del bloqueo temporal | AC1, AC2 | US-01 |
