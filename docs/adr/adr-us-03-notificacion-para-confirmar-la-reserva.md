# Decisiones de US-03: Notificación para confirmar la reserva solicitada

Registro de decisiones (ADR) cuyas causas y repercusiones quedan dentro de US-03. Los estados, los tipos de decisión, el modo de cerrar un ADR y la nota sobre la herramienta QA están en `adr-general.md`.

| Campo | Valor |
| --- | --- |
| Documento de casos | `docs/tests/us-03-notificacion-para-confirmar-la-reserva.md` |
| Fecha | 2026-12-17 |
| Decisiones generales que también la afectan | ADR-G-05 (inasistencia), ADR-G-09 (plazo configurable), ADR-G-12 (concurrencia) |

| ADR | Decisión | Tipo | Estado |
| --- | --- | --- | --- |
| ADR-03-01 | Hora de la tarea y avisos que caen en fin de semana | Interpretación | Aceptado |
| ADR-03-02 | Botones del mensaje y confirmación en dos pasos | Interpretación | Aceptado |

---

## ADR-03-01. Hora de la tarea y avisos que caen en fin de semana

| Campo | Valor |
| --- | --- |
| Estado | Aceptado |
| Tipo | Interpretación |
| Criterios | US-03 AC1 ("identificar diariamente (a una cierta hora del día) todas las reservas aprobadas cuya fechas estén a dos días") |
| Casos afectados | US-03 AC1-001, AC1-002, AC1-004 |

**Contexto.** La tarea `recordar_confirmaciones` corre cada hora en el contenedor de tareas y una marca impide avisar dos veces la misma reserva (AC1-004). Los casos cuentan "a dos días" como días corridos. Con días corridos, el aviso de una reserva del lunes cae el sábado, y el de una del martes, el domingo.

**Decisiones necesarias.**

1. **Frecuencia:** si basta correr la tarea cada hora (el primer aviso sale en la primera hora del día) o debe correr a una hora fija, por ejemplo a las 08:00.
2. **Fin de semana:** si "a dos días" son días corridos (aviso en fin de semana) o hábiles (la reserva del lunes se avisa el jueves anterior).

**Propuesta de QA.** Correr cada hora pero enviar desde una hora fija (para no mandar correos de madrugada) y contar días hábiles, porque la sala solo funciona de lunes a viernes. Los dos cambios afectan los oráculos de AC1-001 y AC1-002. Al aplicarla, actualizar `docs/casos-de-uso.md` (CU-05): su "Estado" no menciona los fallos de AC1 y sus "Comentarios" dicen que correr la tarea cada hora cumple, sin la regla de la hora fija.

**Decisión.** Propuesta de QA - Aceptada.

---

## ADR-03-02. Botones del mensaje y confirmación en dos pasos

| Campo | Valor |
| --- | --- |
| Estado | Aceptado |
| Tipo | Interpretación |
| Criterios | US-03 AC3 ("Los botones deben ser funcionales, conducir a la plataforma y gatillar la acción"), US-03 AC4 ("redirigirlo a una página de éxito") |
| Casos afectados | US-03 AC3-002 (hoy falla), AC4-001, AC4-003 |

**Contexto.** Tres puntos abiertos:

- **Formato del correo:** el recordatorio es de texto plano, con las dos direcciones pero sin botones ni las etiquetas «Confirmar asistencia» y «Cancelar reserva». AC3-002 falla por eso.
- **Segundo clic:** el enlace abre la reserva y la acción se confirma con un segundo clic, para que un antivirus o la vista previa del correo no confirmen ni cancelen solos (AC4-003). El criterio dice que el botón "gatilla la acción", lo que se puede leer como un solo clic.
- **Página de éxito:** es Mis solicitudes con un aviso de confirmación (AC4-001).

**Opciones.**

1. **Correo HTML con botones y segundo clic.** Se agrega la versión HTML del correo (manteniendo el texto plano) y se acepta el segundo clic como cumplimiento de AC3. AC3-002 pasa sin cambiar su oráculo.
2. **Correo HTML con botones de un solo clic.** Se quita la confirmación en la página; AC4-003 se invierte. Riesgo: confirmaciones o cancelaciones hechas por programas que abren los enlaces.
3. **Texto plano.** Se reescribe AC3 para aceptar enlaces en lugar de botones y se cambia el oráculo de AC3-002.

**Propuesta de QA.** Opción 1, y confirmar que Mis solicitudes con el aviso es la "página de éxito". Al aplicarla, actualizar `docs/uso.md` («El recordatorio»), que habla de "dos enlaces" y no de botones.

**Decisión.** Propuesta de QA - Aceptada.
