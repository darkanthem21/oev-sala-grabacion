# Informe rezagado 01

Lo que quedó sin aplicar ni mover al consumir el ciclo QA el 2026-12-24 (mediciones en `de79529`) y el 2026-12-26 (mediciones en `4792cf3`: el punto 01-4).

### 01-1. Dos avisos por correo que terminan en un error del servidor si el envío falla

**Origen.** US-12 C-9.

**Qué pasa.** El aviso de una solicitud aceptada o rechazada y el de una reserva cancelada se registran con `transaction.on_commit(partial(...), robust=True)`. Si el correo falla, Django intenta anotar el nombre de la función, y un `partial` no lo tiene (`AttributeError`). La petición responde `500` aunque el cambio ya quedó guardado, y los avisos que venían después no salen.

**Evidencia.** En `de79529`, `src/solicitudes/services.py`: `_avisar_resolucion` (línea 427), donde el error se reprodujo al resolver una solicitud con `send_mail` fallando, y `_avisar_cancelacion` (línea 579), que se afirma por lectura porque la construcción es la misma. Los otros dos avisos con la misma causa ya tienen su Observación QA: `liberar` en US-17 AC4-003 y `aplicar` en US-12 AC7-001.

**Por qué no se pudo aplicar ni mover.** La corrección es del código del proyecto, y ningún caso de US-07 ni de US-02 prueba el correo caído, así que no hay una Observación QA donde dejarlo.

**Qué lo destrabaría.** Corregir los cuatro avisos en el mismo cambio, por ejemplo con una función en `src/notificaciones/services.py` que registre el aviso tras el commit con una función con nombre y no con un `partial`.

### 01-2. Reponer un bloque de la semana con un identificador que no es un número

**Origen.** US-17 D-6.

**Qué pasa.** En el panel de bloques, la acción «reponer» pasa el identificador del bloqueo sin revisar a `get_object_or_404`. Con un valor que no es un número respondería `500` en vez de `404`.

**Evidencia.** En `de79529`, `editar_bloque` (`src/agenda/views.py`, línea 458). Se afirma por lectura: es la misma construcción que en `editar_bloqueo` (línea 613), donde `abc` y vacío dan `500` (Observación QA de US-17 AC6-003).

**Por qué no se pudo aplicar ni mover.** La corrección es del código del proyecto. La acción es del editor de la jornada, de US-04, que no tiene un caso para reponer un bloque de la semana, y el error no se reprodujo.

**Qué lo destrabaría.** Convertir el valor a entero y responder `404` si no se puede, junto con la corrección de US-17 AC6-003. Un caso de US-04 con el identificador manipulado lo dejaría probado.

### 01-3. Reloj simulado sin pasar a UTC en cinco archivos de pruebas

**Origen.** US-14 C-4.

**Qué pasa.** `timezone.now()` devuelve la hora en UTC, pero las ayudas que fijan el reloj en cinco historias devuelven la hora de Santiago. Con ese reloj, un código que tome la fecha con `now().date()`, sin pasarla a la hora local, da el día correcto por casualidad, y la prueba no lo nota de noche.

**Evidencia.** `test_confirmacion_de_reserva.py` (US-03), `test_panel_de_administrador.py` (US-04), `test_validacion_de_solicitudes.py` (US-07), `test_checkout_de_constancia.py` (US-15) y `test_formulario_de_checkout.py` (US-20). En US-14 el mismo reloj dejó pasar ese error, introducido a propósito, y ya está corregido. US-09, US-10, US-11, US-12 y US-17 ya usaban UTC.

**Por qué no se pudo aplicar ni mover.** En esas cinco historias no se comprobó si el reloj deja pasar algún error, y no hay un hallazgo por caso que corregir.

**Qué lo destrabaría.** Terminar cada ayuda en `.astimezone(UTC)`, como en US-14, y revisar en cada historia qué casos corren cerca de la medianoche.

### 01-4. El manual no describe las incidencias del administrador

**Origen.** US-13 C-8.

**Qué pasa.** `docs/uso.md` explica el Historial de check-out del administrador y el reporte de faltas de integridad del personal de apoyo, pero no Configuración → Check-out → Incidencias, donde el administrador ve el listado de reportes de incidente y el detalle de cada uno.

**Evidencia.** En `4792cf3`, `grep -n -i incidenc docs/uso.md` no da resultados. Las dos páginas existen desde `f323eaa` (PR #73). Solo las describe `src/uso/checkout/README.md`, que es para desarrolladores.

**Por qué no se pudo aplicar ni mover.** El manual está fuera de lo que el consumo puede cambiar, y ningún caso falla por esto, así que no hay una Observación QA donde dejarlo.

**Qué lo destrabaría.** Agregar a `docs/uso.md` una sección corta con el listado, el reporte, el PDF que aparece al terminar el plazo de corrección y cómo se ven las fotos. Conviene escribirla cuando esté corregida la Observación QA de US-13 AC3-003 y decidido ADR-13-04, que cambian cómo se ven las fotos.
