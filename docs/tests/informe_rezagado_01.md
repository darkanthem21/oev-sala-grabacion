# Informe rezagado 01

Lo que quedó sin aplicar ni mover al consumir el ciclo QA el 2026-12-24 (mediciones en `de79529`) y el 2026-12-26 (mediciones en `4792cf3`: el punto 01-4). Se revisó el 2026-12-29 en `ca92549`: el punto 01-1, los avisos por correo que respondían `500`, se resolvió en `1792977` y se borró. Los demás conservan su número.

### 01-2. Editar o reponer un bloque de la jornada con un identificador que no es un número

**Origen.** US-17 D-6.

**Qué pasa.** En el panel de bloques, la acción `reponer_semana` pasa el identificador del bloqueo sin revisar a `get_object_or_404`. Con un valor que no es un número responde `500` en vez de `404`. Lo mismo pasa en la misma vista con el identificador del bloque, al guardarlo o reponerlo.

**Evidencia.** En `ca92549`, `editar_bloque` (`src/agenda/views.py`). Hasta esta revisión se afirmaba por lectura; el 2026-12-29 se reprodujo en una copia, con SQLite, enviando peticiones a `/configuracion/bloques/editar/`: `reponer_semana` con `bloqueo=abc` o vacío da `500` (`ValueError`, línea 458), y `guardar` y `reponer` con `bloque=abc`, también (línea 469). Un número que no existe da `404`. Es la misma construcción que en `editar_bloqueo` (línea 613, Observación QA de US-17 AC6-003).

**Por qué no se pudo aplicar ni mover.** La corrección es del código del proyecto. La vista es del editor de la jornada, de US-04, que no tiene un caso con el identificador manipulado ni uno para reponer un bloque de la semana.

**Qué lo destrabaría.** Convertir los dos valores a entero y responder `404` si no se puede, junto con la corrección de US-17 AC6-003. Un caso de US-04 con el identificador manipulado lo dejaría probado.

### 01-3. Reloj simulado sin pasar a UTC en cinco archivos de pruebas

**Origen.** US-14 C-4.

**Qué pasa.** `timezone.now()` devuelve la hora en UTC, pero las ayudas que fijan el reloj en cinco historias devuelven la hora de Santiago. Con ese reloj, un código que tome la fecha con `now().date()`, sin pasarla a la hora local, da el día correcto por casualidad, y la prueba no lo nota de noche.

**Evidencia.** En `ca92549` sigue igual: ninguno de los cinco archivos pasa la hora a UTC. Son `test_confirmacion_de_reserva.py` (US-03), `test_panel_de_administrador.py` (US-04), `test_validacion_de_solicitudes.py` (US-07), `test_checkout_de_constancia.py` (US-15) y `test_formulario_de_checkout.py` (US-20). En US-14 el mismo reloj dejó pasar ese error, introducido a propósito, y ya está corregido. US-09, US-10, US-11, US-12 y US-17 ya usaban UTC, y las historias que se agregaron después (US-13, US-16, US-18 y US-19), también.

**Por qué no se pudo aplicar ni mover.** En esas cinco historias no se comprobó si el reloj deja pasar algún error, y no hay un hallazgo por caso que corregir.

**Qué lo destrabaría.** Terminar cada ayuda en `.astimezone(UTC)`, como en US-14, y revisar en cada historia qué casos corren cerca de la medianoche.

### 01-4. El manual no describe las incidencias del administrador

**Origen.** US-13 C-8.

**Qué pasa.** `docs/uso.md` explica el Historial de check-out del administrador y el reporte de faltas de integridad del personal de apoyo, pero no Configuración → Check-out → Incidencias, donde el administrador ve el listado de reportes de incidente y el detalle de cada uno.

**Evidencia.** En `4792cf3`, `grep -n -i incidenc docs/uso.md` no da resultados, y en `ca92549` tampoco. Las dos páginas existen desde `f323eaa` (PR #73). Solo las describe `src/uso/checkout/README.md`, que es para desarrolladores.

**Por qué no se pudo aplicar ni mover.** El manual está fuera de lo que el consumo puede cambiar y no le corresponde a QA modificarlo. Además, ningún caso falla por esto, así que no hay una Observación QA donde dejarlo.

**Qué lo destrabaría.** Agregar a `docs/uso.md` una sección corta con el listado, el reporte, el PDF que aparece al terminar el plazo de corrección y cómo se ven las fotos. Conviene escribirla cuando esté corregida la Observación QA de US-13 AC3-003 y decidido ADR-13-04, que cambian cómo se ven las fotos.
