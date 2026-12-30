# Informe rezagado 01

Lo que quedó sin aplicar ni mover al consumir el ciclo QA el 2026-12-24 (mediciones en `de79529`) y el 2026-12-26 (mediciones en `4792cf3`: el punto 01-4), y el 2026-12-29 (mediciones en `485e6c5`: los puntos 01-5 a 01-7). El punto 01-1, los avisos por correo que respondían `500`, se resolvió en `1792977` y se borró. Los demás conservan su número y siguen vigentes en `485e6c5`.

### 01-2. Editar o reponer un bloque de la jornada con un identificador que no es un número

**Origen.** US-17 D-6.

**Qué pasa.** En el panel de bloques, la acción `reponer_semana` pasa el identificador del bloqueo sin revisar a `get_object_or_404`. Con un valor que no es un número responde `500` en vez de `404`. Lo mismo pasa en la misma vista con el identificador del bloque, al guardarlo o reponerlo.

**Evidencia.** En `ca92549`, `editar_bloque` (`src/agenda/views.py`). Hasta esta revisión se afirmaba por lectura; el 2026-12-29 se reprodujo en una copia, con SQLite, enviando peticiones a `/configuracion/bloques/editar/`: `reponer_semana` con `bloqueo=abc` o vacío da `500` (`ValueError`, línea 458), y `guardar` y `reponer` con `bloque=abc`, también (línea 469). Un número que no existe da `404`. Es la misma construcción que en `editar_bloqueo` (línea 613, Observación QA de US-17 AC6-003). En `485e6c5` las tres llamadas siguen igual, en las líneas 459, 470 y 618.

**Por qué no se pudo aplicar ni mover.** La corrección es del código del proyecto. La vista es del editor de la jornada, de US-04, que no tiene un caso con el identificador manipulado ni uno para reponer un bloque de la semana.

**Qué lo destrabaría.** Convertir los dos valores a entero y responder `404` si no se puede, junto con la corrección de US-17 AC6-003. Un caso de US-04 con el identificador manipulado lo dejaría probado.

### 01-3. Reloj simulado sin pasar a UTC en cinco archivos de pruebas

**Origen.** US-14 C-4.

**Qué pasa.** `timezone.now()` devuelve la hora en UTC, pero las ayudas que fijan el reloj en cinco historias devuelven la hora de Santiago. Con ese reloj, un código que tome la fecha con `now().date()`, sin pasarla a la hora local, da el día correcto por casualidad, y la prueba no lo nota de noche.

**Evidencia.** En `485e6c5` sigue igual: ninguno de los cinco archivos pasa la hora a UTC. Son `test_confirmacion_de_reserva.py` (US-03), `test_panel_de_administrador.py` (US-04), `test_validacion_de_solicitudes.py` (US-07), `test_checkout_de_constancia.py` (US-15) y `test_formulario_de_checkout.py` (US-20). En US-14 el mismo reloj dejó pasar ese error, introducido a propósito, y ya está corregido. US-09, US-10, US-11, US-12 y US-17 ya usaban UTC, y las historias que se agregaron después (US-13, US-16, US-18 y US-19), también.

**Por qué no se pudo aplicar ni mover.** En esas cinco historias no se comprobó si el reloj deja pasar algún error, y no hay un hallazgo por caso que corregir.

**Qué lo destrabaría.** Terminar cada ayuda en `.astimezone(UTC)`, como en US-14, y revisar en cada historia qué casos corren cerca de la medianoche.

### 01-4. El manual no dice qué trae el reporte de una incidencia

**Origen.** US-13 C-8 y, en `485e6c5`, US-13 C-2.

**Qué pasa.** El manual del administrador ya describe Configuración → Check-out → Incidencias, pero solo cómo abrir el listado y un registro. Faltan el PDF del reporte, que aparece al terminar el plazo de corrección, y cómo se ven las fotos.

**Evidencia.** `docs/manuales/Manual-Administrador.md` en `485e6c5`, sección 17, «Consultar incidencias». Hasta `4792cf3` el manual no mencionaba estas páginas, que existen desde `f323eaa` (PR #73).

**Por qué no se pudo aplicar ni mover.** El manual está fuera de lo que el consumo puede cambiar y no le corresponde a QA modificarlo. Además, ningún caso falla por esto, así que no hay una Observación QA donde dejarlo.

**Qué lo destrabaría.** Completar la sección 17 con el PDF y las fotos. Conviene hacerlo cuando esté corregida la Observación QA de US-13 AC3-003 y decidido ADR-13-04, que cambian cómo se ven las fotos.

### 01-5. La configuración se lee de la base varias veces en una misma petición

**Origen.** US-06 C-2. Afecta también a US-02, US-03 y US-04.

**Qué pasa.** `Parametros.cargar()` consulta la base cada vez que se llama, y cada regla que necesita un parámetro la llama por su cuenta.

**Evidencia.** Un envío del asistente de solicitud la lee 7 veces si se acepta y 9 si se rechaza, de 43 y 33 consultas (medido en `485e6c5` con US-06 AC3-002). Mis solicitudes la lee 3 veces por carga. Las llamadas están en `src/agenda/models.py`, `src/solicitudes/` (`models.py`, `services.py`, `validacion.py`, `views.py` y `wizard.py`), `src/personas/` y `src/uso/views.py`.

**Por qué no se pudo aplicar ni mover.** La corrección es del código del proyecto y cruza cuatro historias. Las Observaciones QA de US-02 AC10-001 y US-09 AC1-001 cubren solo su página.

**Qué lo destrabaría.** Leer la fila una vez por petición y pasarla a las reglas que la usan. Al corregirlo, revisar los ajustes de salud de esas historias, que descuentan parte de estas lecturas.

### 01-6. El panel del validador lee dos veces las áreas de los bloques

**Origen.** US-07 C-1.

**Qué pasa.** Con todos los bloques activos, cada apertura del panel repite la consulta de las áreas de los bloques.

**Evidencia.** Desde `ca92549` (PR #86, US-06), `cargar` (`src/solicitudes/validacion.py`, línea 94 en `485e6c5`) lee las áreas de todos los bloques, y `disponibilidad` (`src/agenda/models.py`) ya las había leído. En US-07 AC1-001, `consultas_duplicadas` pasa de 1 a 2 en ese commit. El costo no crece con la cantidad de solicitudes.

**Por qué no se pudo aplicar ni mover.** La corrección es del código del proyecto. La página es de US-07 y la lectura la agregó US-06: ningún caso de las dos historias falla ni pierde salud por ella.

**Qué lo destrabaría.** Que `cargar` reutilice los bloques con sus áreas que ya leyó `disponibilidad`, o que los dos reciban la misma lista.

### 01-7. Las historias y los ADR citan secciones de `docs/uso.md` que se movieron a los manuales

**Origen.** US-13 C-2 y US-17 C-5.

**Qué pasa.** `docs/uso.md` quedó como un índice de 38 líneas y su contenido se repartió en los manuales por rol, `docs/manuales/Manual-*.md`. Las citas a sus secciones ya no llevan al texto.

**Evidencia.** El cambio es de `96ef782`; el texto completo está en `docs/uso.md` hasta `c6f6058`. En US-13 AC1-001, en US-17 y en ADR-17-01 las citas ya se actualizaron. Quedan en los `.md` de US-03, US-09 a US-13, US-15, US-16 y US-18 a US-20, y en los ADR generales y de US-03, US-06, US-10, US-12 y US-13.

**Por qué no se pudo aplicar ni mover.** Cada cita hay que compararla con el manual que la reemplaza, que no siempre dice lo mismo: ninguno explica, por ejemplo, cómo ven los bloqueos el solicitante y el validador. Ningún informe trae esa comparación, y lo que prueban los casos no cambia.

**Qué lo destrabaría.** Revisar las citas historia por historia: citar el manual si dice lo mismo o anotar «hasta `c6f6058`» si el texto desapareció.
