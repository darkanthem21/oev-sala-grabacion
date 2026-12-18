# Decisiones de US-14: Vista de bloques de horarios asignados al personal de apoyo

Registro de decisiones (ADR) cuyas causas y repercusiones quedan dentro de US-14. Los estados, los tipos de decisión, el modo de cerrar un ADR y la nota sobre la herramienta QA están en `adr-general.md`.

| Campo | Valor |
| --- | --- |
| Documento de casos | `docs/tests/us-14-bloques-del-personal-de-apoyo.md` |
| Fecha | 2026-12-17 |
| Decisiones generales que también la afectan | Ninguna |

| ADR | Decisión | Tipo | Estado |
| --- | --- | --- | --- |
| ADR-14-01 | Asignación de los bloques al personal de apoyo | Conflicto | Aceptado |
| ADR-14-02 | Días que se pueden consultar y estados que se muestran | Interpretación | Aceptado |

---

## ADR-14-01. Asignación de los bloques al personal de apoyo

| Campo | Valor |
| --- | --- |
| Estado | Aceptado |
| Tipo | Conflicto |
| Criterios | US-14 AC7 ("¿Los bloques se asignan a una persona de apoyo en específico o todos ven todos los bloques del día? Pendiente. NO ESTÁ EN EL MODELO DE DATOS"), US-14 AC1 ("los bloques asignados al personal de apoyo") |
| Casos afectados | US-14 AC7-001; AC1-001 a AC1-003 si se asigna |

**Contexto.** La historia dice "la lista de bloques que me corresponde", pero el modelo no tiene a quién asignar un bloque. AC7-001 prueba el supuesto vigente: todas las cuentas de apoyo ven todos los bloques del día.

**Opciones.**

1. **Todos ven todos.** Se cierra AC7 con esa regla y se reescribe AC1 sin "asignados".
2. **Asignación por persona.** Requiere un campo nuevo (quién atiende cada reserva o cada día) y una pantalla para asignar. Se rediseñan AC1 y AC7 y se agregan casos de asignación y de bloques sin asignar.

**Propuesta de QA.** Opción 1 mientras el personal de apoyo sea pequeño y comparta los turnos; revisar si el cliente reporta bloques sin atender.

**Decisión.** Propuesta de QA - Aceptada.

---

## ADR-14-02. Días que se pueden consultar y estados que se muestran

| Campo | Valor |
| --- | --- |
| Estado | Aceptado |
| Tipo | Interpretación |
| Criterios | US-14 AC3 ("al menos los próximos"), AC4, AC5 ("desaparecer de la lista o marcarse como cancelado") |
| Casos afectados | US-14 AC3-001 a AC3-004, AC4-001, AC5-001 |

**Contexto.** Tres interpretaciones de los casos:

| Interpretación | Caso |
| --- | --- |
| Se pueden consultar días futuros y también pasados (con su estado de check-out), sin límite | AC3-001, AC3-004 |
| La reserva cancelada se muestra tachada y marcada «Cancelada», en vez de desaparecer | AC5-001 |
| «Aprobada» agrupa la reserva aceptada con y sin confirmación pendiente | AC4-001 |

**Opciones.** Confirmar las tres, o fijar un límite de días hacia adelante y hacia atrás (AC3 sumaría un caso de valor límite), o hacer desaparecer las canceladas (cambia el oráculo de AC5-001).

**Propuesta de QA.** Confirmar las tres; si se quiere un límite, que sea el mismo período pedible de las solicitudes.

**Decisión.** Propuesta de QA - Aceptada.
