# Decisiones sobre cambios en las pruebas

Registro de decisiones (ADR) sobre casos que dejaron de pasar, o de poder ejecutarse, porque cambió el sistema y no su criterio: un texto, la forma de mostrar un dato, un campo nuevo o una regla de la base. Es algo habitual en el desarrollo, y por eso estas decisiones van juntas, afecten a una historia o a varias.

El formato de las fichas, los estados, los tipos de decisión, el modo de cerrar un ADR y los números retirados están en `adr-general.md`.

| Campo | Valor |
| --- | --- |
| Fecha | 2026-12-29 |

Qué va aquí y qué no:

| Situación | Dónde va |
| --- | --- |
| El sistema cambió, el criterio se sigue cumpliendo y hay que ajustar el caso | Aquí |
| El sistema dejó de cumplir el criterio | No se ajusta el caso: documenta un defecto (qa-1, 8.6). Si CI lo omite, va en la tabla de ADR-G-38 |
| Hay dudas sobre lo que pide el criterio | `adr-general.md` o el archivo de la historia |
| Cómo se prueba o se mide algo, sin que un cambio del sistema lo obligue (ADR-G-12, ADR-G-13, ADR-G-14 y ADR-G-27) | `adr-general.md` |

| ADR | Decisión | Historias | Tipo | Estado |
| --- | --- | --- | --- | --- |
| ADR-P-01 | La interfaz dice «unidad» donde los criterios dicen «área» | US-02, US-05, US-11, US-14 | Interpretación | Aplicado |
| ADR-P-02 | Cómo se muestra un check-out completado | US-14, US-15 | Interpretación | Aplicado |
| ADR-P-03 | Qué se compara de los bloques que recibe el panel | US-07 | Alcance de las pruebas | Aplicado |
| ADR-P-04 | Desactivar un bloque exige su fin de vigencia | US-02, US-04, US-07 | Alcance de las pruebas | Aplicado |

Los tres primeros estaban en otros archivos y se movieron aquí el 2026-12-29, sin cambiar su contenido. Su número anterior está en el Historial de cada uno.

---

## ADR-P-01. La interfaz dice «unidad» donde los criterios dicen «área»

| Campo | Valor |
| --- | --- |
| Estado | Aplicado |
| Tipo | Interpretación |
| Propone | QA |
| Criterios | US-02 AC1, AC3 y AC4; US-05 AC1, AC2 y AC5; US-11 AC3 y AC5; US-14 AC2. Todos dicen «área» o «área académica» |
| Casos afectados | US-02 AC1-001, AC1-002, AC3-001, AC3-010, AC4-002, AC4-003, AC4-005 y AC4-006; US-05 AC1-001, AC1-003, AC2-003, AC2-004, AC5-002 y AC5-003; US-11 AC3-008 y AC5-001; US-14 AC2-001, AC2-002 y AC2-004 |

**Contexto.** El PR #71 (2026-12-21) cambió «área académica» por «unidad académica» en todos los textos que ve el usuario: etiquetas, columnas, avisos y mensajes de error. El modelo sigue siendo `Area` y las reglas no cambiaron. Los casos citaban los textos anteriores y fallaban sin que hubiera un defecto.

**Opciones.**

1. **Los casos citan los textos nuevos.** Los criterios conservan «área académica», que es el concepto; «unidad académica» es cómo la llama la interfaz.
2. **La interfaz vuelve a decir «área».** Los casos quedan como estaban.
3. **Se reescriben también los criterios**, con «unidad académica» en todas las historias.

**Propuesta.** Opción 1: ningún criterio fija el texto que se muestra, y el equipo ya usa «unidad» en la interfaz y en los manuales.

**Decisión.** Aceptada (2026-12-29), a pedido de QA: opción 1. Los guiones siguen diciendo «área» cuando hablan del dato y «unidad» solo cuando citan un texto de la pantalla.

*Consecuencia.* Al medir commits anteriores al PR #71, estos casos fallan por anacronismo. No es una regresión.

**Historial.**

- **2026-12-29. Aplicado.** Se decidió y se aplicó el mismo día.
- **2026-12-29. Renumerado.** Era ADR-G-36, en `adr-general.md`.

---

## ADR-P-02. Cómo se muestra un check-out completado

| Campo | Valor |
| --- | --- |
| Estado | Aplicado |
| Tipo | Interpretación |
| Propone | QA |
| Criterios | US-14 AC6 («Cada bloque debe indicar si ya tiene su check-out completado») y AC3; US-15 AC4 (registro asociado al bloque) y AC5 (autor y fecha de envío) |
| Casos afectados | US-14 AC3-004, AC6-001 y AC6-004; US-15 AC4-001 y AC5-003 |

**Contexto.** `1683119` (PR #74, 2026-12-21) cambió dos páginas del personal de apoyo:

| Página | Antes | Ahora |
| --- | --- | --- |
| Lista del día | «Completado» era el enlace al registro | «Completado» es una marca y al lado está el enlace «Ver check-out» |
| Registro del check-out | Un párrafo: «Lo registró apoyo@uach.cl el 29 de diciembre a las 11:20.» | Una fila de la ficha: «Registrado», «Por apoyo@uach.cl el 29 de diciembre a las 11:20» |

La información que piden los criterios sigue en la página. Solo cambian el texto y el elemento que la contiene.

**Opciones.**

1. **Los casos siguen la presentación nueva.**
2. **Se recupera la anterior.**

**Propuesta.** Opción 1: los criterios piden el dato, no su forma, y el enlace con nombre propio es más claro.

**Decisión.** Aceptada (2026-12-29), a pedido de QA: opción 1. «Check-out completado» se busca por su clase y no por su etiqueta HTML, para que otro cambio de presentación no rompa los casos.

**Historial.**

- **2026-12-29. Aplicado.** Se decidió y se aplicó el mismo día.
- **2026-12-29. Renumerado.** Era ADR-G-37, en `adr-general.md`.

---

## ADR-P-03. Qué se compara de los bloques que recibe el panel

| Campo | Valor |
| --- | --- |
| Estado | Aplicado |
| Tipo | Alcance de las pruebas |
| Propone | QA |
| Criterios | US-07 AC1 (solicitudes pendientes con sus bloques) |
| Casos afectados | US-07 AC1-003 |

**Contexto.** El panel recibe los bloques como datos JSON. AC1-003 comparaba la descripción completa del bloque desactivado con `id`, `inicio` y `termino`. `9cf198f` (PR #86, US-06) le agregó `areas`, y el caso empezó a fallar aunque el horario seguía bien.

**Opciones.**

1. **Comparar solo lo que dice el guion**: que el bloque está y que su horario es `09:40 - 11:10`.
2. **Agregar `areas` a la comparación.** Fallaría de nuevo con el próximo dato que se sume.

**Propuesta.** Opción 1.

**Decisión.** Aceptada (2026-12-29), a pedido de QA: opción 1. El guion no cambia.

**Historial.**

- **2026-12-29. Aplicado.** Se decidió y se aplicó el mismo día.
- **2026-12-29. Renumerado.** Era ADR-07-05, en el archivo de US-07.

---

## ADR-P-04. Desactivar un bloque exige su fin de vigencia

| Campo | Valor |
| --- | --- |
| Estado | Aplicado |
| Tipo | Alcance de las pruebas |
| Propone | QA |
| Criterios | Ninguno cambia. Los casos son de US-02 AC3 y AC9, US-04 AC1 y AC3, y US-07 AC1 |
| Casos afectados | US-02 AC3-008, AC9-002, AC9-007 y AC9-008; US-04 AC1-002, AC3-002 y AC3-005; US-07 AC1-003 |

**Contexto.** `37d0a86` (PR #87, US-18) agregó a `Bloque` el campo `vigente_hasta` y la restricción `bloque_vigencia_coherente`: un bloque inactivo debe tener esa fecha y uno activo no puede tenerla (ADR-G-34). El sistema la escribe al quitar o cambiar un bloque.

Estos ocho casos activan o desactivan bloques directamente en la base, en el Setup o en el Teardown, y solo cambiaban `activo`. PostgreSQL rechazaba el cambio con un `IntegrityError`. Lo que verifica cada caso se sigue cumpliendo.

**Opciones.**

1. **Escribir `vigente_hasta` en cada caso.** Es lo que hizo el PR #87 en `test_solicitud_reserva.py`. En los commits anteriores a `37d0a86` el campo no existe, y los casos fallarían por anacronismo en todo ese historial (qa-1, 8.5).
2. **Una ayuda compartida que escribe la fecha solo si el campo existe.** La regla queda en un solo lugar y los casos sirven también para los commits anteriores.
3. **Desactivar con `agenda.services.quitar`.** El Setup dependería del código que otros casos prueban, y no resuelve el Teardown: el sistema no reactiva un bloque, crea otro.

**Propuesta.** Opción 2.

**Decisión.** Aceptada (2026-12-29), a pedido de QA: opción 2. La ayuda es `marcar_bloques`, en `src/utiles_pruebas.py`. Los guiones y los oráculos no cambian.

*Consecuencia.* Un caso nuevo que necesite un bloque inactivo usa `marcar_bloques`. Reactivar un bloque borrándole la fecha es solo limpieza de la prueba: no representa algo que haga el sistema.

**Historial.**

- **2026-12-29. Aplicado.** Se decidió y se aplicó el mismo día.
