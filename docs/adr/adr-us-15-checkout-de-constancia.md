# Decisiones de US-15: Checkout de constancia

Registro de decisiones (ADR) cuyas causas y repercusiones quedan dentro de US-15. El formato de las fichas, los estados, los tipos de decisión, el modo de cerrar un ADR y los números retirados están en `adr-general.md`.

| Campo | Valor |
| --- | --- |
| Documento de casos | `docs/tests/us-15-checkout-de-constancia.md` |
| Fecha | 2026-12-17 |
| Decisiones generales que también la afectan | ADR-G-05 (inasistencia), ADR-G-12 (concurrencia), ADR-G-13 (navegador), ADR-G-14 (textos sin implementar), ADR-G-15 (ítems mínimos del listado), ADR-G-20 (pendientes para el administrador), ADR-G-21 (inasistencia en el historial), ADR-G-28 (inasistencia y observaciones), ADR-G-30 (corrección del check-out ya enviado), ADR-G-31 (respaldo sin conexión), ADR-G-35 (consultas del check-out sin criterio), ADR-G-38 (defectos que CI omite), ADR-P-02 (check-out completado) |

| ADR | Decisión | Tipo | Estado |
| --- | --- | --- | --- |
| ADR-15-02 | Evidencia: observaciones y fotografías | Valor sin criterio | Aplicado |

---

## ADR-15-02. Evidencia: observaciones y fotografías

| Campo | Valor |
| --- | --- |
| Estado | Aplicado |
| Tipo | Valor sin criterio |
| Propone | QA |
| Criterios | US-15 AC3 ("incluir un campo de observaciones y permitir adjuntar al menos una imagen como evidencia") |
| Casos afectados | US-15 AC2-005, AC3-001 a AC3-003; US-16 AC2-003 (toma los mismos formatos y tamaño) |

**Contexto.** AC3 habla de "permitir" una imagen, lo que suena opcional. El sistema exige más, y los casos verifican lo que exige:

| Regla del sistema | Caso |
| --- | --- |
| Cada ítem incumplido pide una observación de al menos 10 caracteres y su propia foto | AC2-005 |
| La foto final del cierre es obligatoria aunque todo se cumpla | AC3-001 |
| Solo JPEG, PNG o WebP, de hasta 5 MB | AC3-002, AC3-003 |

La foto final obligatoria llegó con el listado configurable, pero solo cambia los casos de esta historia.

**Opciones.**

1. **Confirmar las reglas** y reescribir AC3 con ellas.
2. **Volver a la lectura del criterio** (foto opcional). AC3-001 y AC2-005 cambian su oráculo.

**Propuesta.** Opción 1: la foto obligatoria es la constancia que pide la historia ("dejar constancia del estado en que quedó la sala").

**Decisión.** Aceptada (2026-12-18): opción 1.

**Historial.**

- **2026-12-18. Propuesto.**
- **2026-12-18. Aceptado.** Se acepta la propuesta de QA.
- **2026-12-29. Aplicado.** US-15 AC3 tiene las tres reglas desde `c8f2537`. Los casos afectados pasan. Si la inasistencia también debe llevar foto sigue abierto en ADR-G-28.
