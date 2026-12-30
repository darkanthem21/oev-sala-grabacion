# Documentación de Pruebas: US-16: Generar reporte de incidentes (PA)

## Historia de Usuario
> **Como** personal de apoyo
<br>
> **Quiero** que se abra automáticamente un formulario de reporte de incidente cuando marco un problema en el check-out
<br>
> **Para** describir lo ocurrido en el momento y no depender de que me acuerde después.

---

**Ruta Implementación:** `src/uso/checkout/tests/test_reporte_de_incidentes.py`

## Criterios de Aceptación
- **AC1: Apertura automática del reporte:** El formulario de reporte de incidente debe abrirse automáticamente solo cuando algún ítem del checklist de check-out se marque como problema.
  - **[001]:** Pregunta del listado marcada como problema (confirmar el flujo principal en que el formulario de reporte de incidente se abre solo, en cuanto el personal de apoyo marca el problema)
  - **[002]:** Checklist sin ningún problema (asegurar que el reporte no se exige cuando todos los ítems cumplen, y que el check-out se cierra sin crear un incidente)
  - **[003]:** Dos preguntas con problema y una sin problema (garantizar que cada problema tiene su propio reporte y que ninguno se pierde ni se mezcla con otro)
  - **[004]:** Problema corregido antes de enviar el check-out (impedir que los datos de un reporte ya descartado generen un incidente de un ítem que cumple)
  - **[005]:** Inasistencia del solicitante (comprobar que marcar que no asistió no genera un reporte de incidente ni lo exige)
- **AC2: Datos del reporte:** El formulario debe pedir tipo de incidente, descripción y evidencia fotográfica.
  - **[001]:** Reporte enviado con tipo, descripción y fotografía (confirmar el flujo principal en que los tres datos quedan guardados tal como se ingresaron)
  - **[002]:** Campos del formulario de reporte (verificar que pide tipo de incidente, descripción y evidencia fotográfica, cada uno con su etiqueta vinculada)
  - **[003]:** Evidencia que no es una fotografía válida (impedir que se acepte como evidencia un archivo que no es una imagen, de otro formato o demasiado grande)
- **AC3: Tipo de incidente predefinido:** El tipo de incidente debe elegirse desde una lista predefinida, no como texto libre.
  - **[001]:** Tipo elegido de la lista (confirmar el flujo principal en que el formulario ofrece los tipos predefinidos y guarda el elegido)
  - **[002]:** Tipo que no está en la lista (impedir que una petición manipulada guarde un tipo de texto libre)
- **AC4: Check-out sujeto al reporte completo:** El check-out no debe poder cerrarse si el reporte de incidente quedó incompleto.
  - **[001]:** Reporte al que le falta un dato (confirmar el flujo principal en que el check-out no se cierra si falta la descripción, la evidencia o el tipo, y el sistema dice cuál falta)
  - **[002]:** Reporte completado después de un rechazo (garantizar que el check-out se cierra al completar lo que faltaba, con un solo incidente)
  - **[003]:** Dos problemas, uno con su reporte completo y otro incompleto (impedir que se guarde una parte del check-out o el incidente que sí estaba completo)
- **AC5: Reporte visible para el administrador:** Al enviarse, el reporte debe quedar visible para el administrador y asociado al bloque y al solicitante responsable.
  - **[001]:** Reporte recién enviado, visto por la administradora (confirmar el flujo principal en que ve el incidente con sus datos, su bloque y su solicitante)
  - **[002]:** Incidentes en el segundo bloque de una reserva de dos y en el de otro solicitante (impedir que un reporte quede asociado a otro bloque o a otra persona)
  - **[003]:** Consulta sin sesión, como el solicitante responsable o como validador (impedir que alguien sin permiso vea el reporte o su fotografía)
  - **[004]:** Descripción con código HTML o JavaScript (proteger la vista de la administradora, que debe mostrar el código como texto)
- **AC6: Autor, fecha y reporte no editable:** El reporte debe registrar quién lo generó, con fecha y hora, y no debe ser editable después del envío.
  - **[001]:** Autor, fecha y hora del reporte (confirmar el flujo principal en que el sistema registra solo quién lo generó y cuándo, y lo muestra en la hora de Chile)
  - **[002]:** Autor y hora enviados en la petición (impedir que alguien genere un reporte a nombre de otra persona o con otra fecha)
  - **[003]:** Intento del autor de cambiar el reporte recién enviado (asegurar que el envío lo cierra, también en los minutos en que el check-out todavía se puede corregir)
  - **[004]:** Check-out corregido a «Sí» después de enviar el reporte (impedir que un incidente ya enviado desaparezca al corregir la respuesta que lo originó)
  - **[005]:** Intento de otra cuenta de apoyo y de la administradora de cambiar el reporte (verificar que verlo no da permiso para reescribirlo)
  - **[006]:** Check-out corregido a inasistencia después de enviar el reporte (impedir que un incidente ya enviado desaparezca al cambiar la asistencia, que borra todas las respuestas)
- **AC7: Aviso al administrador:** El sistema debe notificar al administrador cuando se genere un incidente.
  - **[001]:** Aviso de un incidente recién generado (confirmar el flujo principal en que la administradora recibe un correo que identifica el bloque y al solicitante)
  - **[002]:** Varias cuentas de administración y de otros roles (garantizar que el aviso llega a cada administrador activo y a nadie más)
  - **[003]:** Check-out rechazado, check-out sin problemas y check-out con un incidente (impedir avisos de incidentes que no se generaron)
  - **[004]:** Falla del servidor de correo al avisar (asegurar que el incidente y el check-out no se pierden porque el aviso no salió)
  - **[005]:** Incidente generado al corregir una respuesta (garantizar que el aviso sale también cuando el problema se marca al corregir el check-out, y no solo al registrarlo)
- **AC8: Respaldo en el navegador ante cortes de internet:** Que se registre en caché del navegador por si se corta el internet. Se puede enviar cuando vuelva el internet. Valen las reglas de US-15 AC8: se guarda lo escrito, sin la fotografía, que se elige antes de enviar (ADR-G-31).
  - **[001]:** Reporte a medio escribir cuando se corta internet (confirmar el flujo principal en que lo escrito queda en el navegador y se recupera al recargar la página)
  - **[002]:** Envío del reporte guardado cuando vuelve internet (garantizar que el incidente llega completo, con su bloque y su solicitante)
  - **[003]:** Reintento de un envío que sí había llegado (impedir que el incidente y su aviso se dupliquen cuando internet se corta antes de la respuesta)
  - **[004]:** Copia del navegador después de registrar el reporte (asegurar que se borra, para que no se reenvíe ni la vea otra persona en el mismo equipo)

---

## Casos de Prueba

### [AC1-001]
> **Firma Implementación:** `test_ac1_001_problema_abre_el_reporte`

1. **Setup (Precondiciones):**
    - ===================
    - Archivos subidos en una carpeta temporal.
    - Reloj fijado en el lunes 2027-04-05 a las 10:00.
    - El listado de check-out vigente con las preguntas `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
    - ===================
    - Una reserva confirmada de Sofía Solicitante para el lunes 2027-04-05, con el bloque de 08:10 a 09:40, terminado y sin check-out.
    - El personal de apoyo Pablo Apoyo (`pablo@uach.cl`) con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Pablo, abrir el check-out del bloque, indicar que Sofía asistió y continuar al listado
    - y leer el recuadro de `"¿Los micrófonos quedaron guardados?"`.
    - Abrir la página en el navegador de Pablo, responder `"No"` en `"¿Los micrófonos quedaron guardados?"` y después `"Sí"`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - El recuadro de la pregunta ofrece las respuestas `"Sí"` y `"No"`
    - e incluye los campos de su reporte de incidente,
    - sin un botón ni un enlace que haya que pulsar para abrirlo.
    - La descripción y la evidencia no se ven sin responder, se ven con `"No"` y se vuelven a ocultar con `"Sí"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Restaurar el listado de check-out que venía en la base.
    - Eliminar los check-outs con sus reportes, la reserva, los usuarios y el área de prueba.
    - Borrar los archivos subidos.
    - ===================

#### Notas:
> Supuesto: un ítem «marcado como problema» es una pregunta del listado respondida «No», como lo define docs/uso.md (Hacer el check-out).
>
> La apertura ocurre en el navegador: la prueba ejecuta `reporte.js` en un navegador mínimo (`navegador.py`, ADR-G-13), que dice qué campos quedan a la vista. Hasta el 2026-12-29 solo comprobaba que la página cargara el script, y un defecto dentro de él no la hacía fallar. El tiempo de Ejecución incluye arrancar Node.

### [AC1-002]
> **Firma Implementación:** `test_ac1_002_checklist_sin_problemas`

1. **Setup (Precondiciones):**
    - ===================
    - Archivos subidos en una carpeta temporal.
    - Reloj fijado en el lunes 2027-04-05 a las 10:00.
    - El listado de check-out vigente con las preguntas `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
    - ===================
    - Una reserva confirmada de Sofía Solicitante para el lunes 2027-04-05, con el bloque de 08:10 a 09:40, terminado y sin check-out.
    - El personal de apoyo Pablo Apoyo (`pablo@uach.cl`) con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Pablo, enviar el check-out con `"Sí"` en las dos preguntas y sin ningún dato de incidente.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El check-out del bloque queda registrado.
    - No existe ningún reporte de incidente del bloque.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Restaurar el listado de check-out que venía en la base.
    - Eliminar los check-outs con sus reportes, la reserva, los usuarios y el área de prueba.
    - Borrar los archivos subidos.
    - ===================

#### Notas:
> Es la palabra «solo» del criterio.

### [AC1-003]
> **Firma Implementación:** `test_ac1_003_dos_preguntas_con_problema`

1. **Setup (Precondiciones):**
    - ===================
    - Archivos subidos en una carpeta temporal.
    - Reloj fijado en el lunes 2027-04-05 a las 10:00.
    - El listado de check-out vigente con las preguntas `"¿La sala está sin basura ni objetos personales?"`, `"¿Los micrófonos quedaron guardados?"` y `"¿La consola quedó apagada?"`.
    - ===================
    - Una reserva confirmada de Sofía Solicitante para el lunes 2027-04-05, con el bloque de 08:10 a 09:40, terminado y sin check-out.
    - El personal de apoyo Pablo Apoyo (`pablo@uach.cl`) con la sesión iniciada en un cliente HTTP.
    - Un reporte de incidente completo de `"¿Los micrófonos quedaron guardados?"`: el primer tipo de la lista, la descripción `"Falta un micrófono de solapa"` y la fotografía `microfono.png`.
    - Un reporte de incidente completo de `"¿La sala está sin basura ni objetos personales?"`: el primer tipo de la lista, la descripción `"Quedó basura en el piso"` y la fotografía `piso.png`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Pablo, enviar el check-out con `"No"` en `"¿La sala está sin basura ni objetos personales?"` y en `"¿Los micrófonos quedaron guardados?"`, `"Sí"` en `"¿La consola quedó apagada?"` y los dos reportes.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El bloque tiene exactamente dos reportes de incidente.
    - El de `"¿La sala está sin basura ni objetos personales?"` tiene la descripción `"Quedó basura en el piso"`
    - y una fotografía de contenido idéntico al de `piso.png`.
    - El de `"¿Los micrófonos quedaron guardados?"` tiene la descripción `"Falta un micrófono de solapa"`
    - y una fotografía de contenido idéntico al de `microfono.png`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Restaurar el listado de check-out que venía en la base.
    - Eliminar los check-outs con sus reportes, la reserva, los usuarios y el área de prueba.
    - Borrar los archivos subidos.
    - ===================

#### Notas:
> Supuesto: hay un reporte por cada pregunta con problema. La historia dice «cuando marco un problema», en singular, y calza con ADR-15-02 (cada ítem incumplido con su observación y su foto) y con US-12 (cada «No» es un incidente). El criterio también admite un solo reporte por check-out.
>
> Depende de ADR-G-29. La decisión dice si hay un reporte por cada problema o uno por check-out.

### [AC1-004]
> **Firma Implementación:** `test_ac1_004_problema_corregido_antes_de_enviar`

1. **Setup (Precondiciones):**
    - ===================
    - Archivos subidos en una carpeta temporal.
    - Reloj fijado en el lunes 2027-04-05 a las 10:00.
    - El listado de check-out vigente con las preguntas `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
    - ===================
    - Una reserva confirmada de Sofía Solicitante para el lunes 2027-04-05, con el bloque de 08:10 a 09:40, terminado y sin check-out.
    - El personal de apoyo Pablo Apoyo (`pablo@uach.cl`) con la sesión iniciada en un cliente HTTP.
    - Un reporte de incidente completo de `"¿Los micrófonos quedaron guardados?"`: el primer tipo de la lista, la descripción `"Falta un micrófono de solapa"` y la fotografía `microfono.png`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Pablo, enviar el check-out con `"Sí"` en `"¿Los micrófonos quedaron guardados?"` y con los datos de ese reporte todavía escritos.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El check-out del bloque queda registrado.
    - No existe ningún reporte de incidente del bloque.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Restaurar el listado de check-out que venía en la base.
    - Eliminar los check-outs con sus reportes, la reserva, los usuarios y el área de prueba.
    - Borrar los archivos subidos.
    - ===================

#### Notas:
> Es el envío de quien marcó «No», completó el reporte y cambió la respuesta a «Sí». El script de la página no envía esos campos, pero el servidor no puede depender de eso.

### [AC1-005]
> **Firma Implementación:** `test_ac1_005_inasistencia_sin_reporte`

1. **Setup (Precondiciones):**
    - ===================
    - Archivos subidos en una carpeta temporal.
    - Reloj fijado en el lunes 2027-04-05 a las 10:00.
    - El listado de check-out vigente con las preguntas `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
    - ===================
    - Una reserva confirmada de Sofía Solicitante para el lunes 2027-04-05, con el bloque de 08:10 a 09:40, terminado y sin check-out.
    - El personal de apoyo Pablo Apoyo (`pablo@uach.cl`) con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Pablo, registrar en el check-out del bloque que Sofía no asistió.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El check-out del bloque queda registrado como inasistencia.
    - No existe ningún reporte de incidente del bloque.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Restaurar el listado de check-out que venía en la base.
    - Eliminar los check-outs con sus reportes, la reserva, los usuarios y el área de prueba.
    - Borrar los archivos subidos.
    - ===================

#### Notas:
> Supuesto: la ausencia no es un problema de la sala. US-15 AC1 cuenta la asistencia entre los ítems del checklist, pero US-15 AC6 le da su propio destino, la inasistencia, y docs/uso.md no revisa la sala en ese caso.

### [AC2-001]
> **Firma Implementación:** `test_ac2_001_reporte_con_tipo_descripcion_y_foto`

1. **Setup (Precondiciones):**
    - ===================
    - Archivos subidos en una carpeta temporal.
    - Reloj fijado en el lunes 2027-04-05 a las 10:00.
    - El listado de check-out vigente con las preguntas `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
    - ===================
    - Una reserva confirmada de Sofía Solicitante para el lunes 2027-04-05, con el bloque de 08:10 a 09:40, terminado y sin check-out.
    - El personal de apoyo Pablo Apoyo (`pablo@uach.cl`) con la sesión iniciada en un cliente HTTP.
    - Un reporte de incidente completo de `"¿Los micrófonos quedaron guardados?"`: el primer tipo de la lista, la descripción `"Falta un micrófono de solapa"` y la fotografía `microfono.png`.
    - ===================
    - El tipo que ofrece el formulario en primer lugar.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Pablo, enviar el check-out con `"No"` en `"¿Los micrófonos quedaron guardados?"` y ese reporte.
    - Abrir el reporte de incidentes del bloque en `/apoyo/checkout/<código>/integridad/`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - Existe un reporte de incidente del bloque con la descripción `"Falta un micrófono de solapa"`,
    - con una fotografía de contenido idéntico al de `microfono.png`
    - y con el tipo elegido.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Restaurar el listado de check-out que venía en la base.
    - Eliminar los check-outs con sus reportes, la reserva, los usuarios y el área de prueba.
    - Borrar los archivos subidos.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Alta
7. **Observación QA (Comentario):**
    - Defecto real desde `0036d3b` hasta hoy (`485e6c5`): el reporte guarda la descripción y la fotografía, pero no el tipo de incidente, porque el formulario no lo ofrece.
    - Causa: no existe el campo; ver la Observación QA de AC3-001.
    - Corrección: la de AC3-001. El tipo se tiene que mostrar en dos plantillas: la del personal de apoyo (`incidencias.html`), que es la que lee este caso, y la del administrador (`detalle_incidencias_admin.html`).
    - Impacto: el reporte queda sin uno de los tres datos que pide AC2.

#### Notas:
> La fotografía se compara por su contenido y no por su nombre: el check-out también guarda la foto final, y podrían quedar intercambiadas. Hoy el reporte no tiene tipo de incidente: el caso falla en ese punto.
>
> Depende de ADR-G-29. La decisión dice si el tipo es un dato propio, como supone este caso, o la pregunta con su sección.
>
> Vigilar en producción (ADR-G-38): la aplicación todavía no cumple este caso. CI lo omite para no frenar la publicación; en local y en las mediciones se ejecuta y falla.

### [AC2-002]
> **Firma Implementación:** `test_ac2_002_campos_del_reporte`

1. **Setup (Precondiciones):**
    - ===================
    - Archivos subidos en una carpeta temporal.
    - Reloj fijado en el lunes 2027-04-05 a las 10:00.
    - El listado de check-out vigente con las preguntas `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
    - ===================
    - Una reserva confirmada de Sofía Solicitante para el lunes 2027-04-05, con el bloque de 08:10 a 09:40, terminado y sin check-out.
    - El personal de apoyo Pablo Apoyo (`pablo@uach.cl`) con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Pablo, abrir el listado del check-out del bloque
    - y leer el recuadro de `"¿Los micrófonos quedaron guardados?"`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - El `<label>` `"Observación del incumplimiento"` está vinculado por su `for` a un campo de texto largo, la descripción.
    - El `<label>` `"Foto de integridad"` está vinculado por su `for` a un campo de archivo que acepta imágenes, la evidencia fotográfica.
    - El `<label>` `"Tipo de incidente"` está vinculado por su `for` a un campo.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Restaurar el listado de check-out que venía en la base.
    - Eliminar los check-outs con sus reportes, la reserva, los usuarios y el área de prueba.
    - Borrar los archivos subidos.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Alta
7. **Observación QA (Comentario):**
    - Defecto real desde `0036d3b` hasta hoy (`485e6c5`): el recuadro del reporte pide la descripción y la evidencia, cada una con su etiqueta vinculada, pero no el tipo de incidente.
    - Causa: no existe el campo; ver la Observación QA de AC3-001.
    - Corrección: la de AC3-001, con la etiqueta «Tipo de incidente» vinculada al control. Con botones de opción, el texto va en la `<legend>` del grupo y se ajusta el caso.
    - Impacto: el personal de apoyo no puede indicar qué clase de problema encontró.

#### Notas:
> El criterio nombra los tres datos, pero no fija sus etiquetas: para la descripción y la evidencia valen las del sistema. Hoy el reporte no tiene tipo de incidente: el caso falla en ese punto. Que el tipo sea una lista lo prueba AC3-001. Si el tipo se implementa con botones de opción, su etiqueta será la `<legend>` del grupo y se ajusta el guion.
>
> Depende de ADR-G-29. La decisión dice si el tipo es un dato propio, como supone este caso, o la pregunta con su sección.
>
> Vigilar en producción (ADR-G-38): la aplicación todavía no cumple este caso. CI lo omite para no frenar la publicación; en local y en las mediciones se ejecuta y falla.

### [AC2-003]
> **Firma Implementación:** `test_ac2_003_evidencia_que_no_es_una_fotografia`

1. **Setup (Precondiciones):**
    - ===================
    - Archivos subidos en una carpeta temporal.
    - Reloj fijado en el lunes 2027-04-05 a las 10:00.
    - El listado de check-out vigente con las preguntas `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
    - ===================
    - Una reserva confirmada de Sofía Solicitante para el lunes 2027-04-05, con el bloque de 08:10 a 09:40, terminado y sin check-out.
    - El personal de apoyo Pablo Apoyo (`pablo@uach.cl`) con la sesión iniciada en un cliente HTTP.
    - Un reporte de incidente completo de `"¿Los micrófonos quedaron guardados?"`: el primer tipo de la lista, la descripción `"Falta un micrófono de solapa"` y la fotografía `microfono.png`.
    - ===================
    - Tres evidencias no válidas: un texto llamado `microfono.png`, una imagen GIF y una imagen PNG de más de 5 MB.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Pablo, enviar el check-out con `"No"` en `"¿Los micrófonos quedaron guardados?"` y ese reporte, con el texto como evidencia.
    - Enviarlo de nuevo con la imagen GIF como evidencia.
    - Enviarlo una tercera vez con la imagen de más de 5 MB como evidencia.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La primera respuesta señala un error solo en la evidencia.
    - La segunda y la tercera señalan en la evidencia `"Usa una imagen JPEG, PNG o WebP de hasta 5 MB."`.
    - No se registra el check-out del bloque.
    - No existe ningún reporte de incidente del bloque.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Restaurar el listado de check-out que venía en la base.
    - Eliminar los check-outs con sus reportes, la reserva, los usuarios y el área de prueba.
    - Borrar los archivos subidos.
    - ===================

#### Notas:
> El criterio no fija formatos ni tamaño: se toman los de la evidencia del check-out (JPEG, PNG o WebP de hasta 5 MB, ADR-15-02). El texto del primer error no se compara porque es el mensaje por defecto de Django que la Observación QA de US-15 AC3-001 pide cambiar.

### [AC3-001]
> **Firma Implementación:** `test_ac3_001_tipo_elegido_de_la_lista`

1. **Setup (Precondiciones):**
    - ===================
    - Archivos subidos en una carpeta temporal.
    - Reloj fijado en el lunes 2027-04-05 a las 10:00.
    - El listado de check-out vigente con las preguntas `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
    - ===================
    - Una reserva confirmada de Sofía Solicitante para el lunes 2027-04-05, con el bloque de 08:10 a 09:40, terminado y sin check-out.
    - El personal de apoyo Pablo Apoyo (`pablo@uach.cl`) con la sesión iniciada en un cliente HTTP.
    - Un reporte de incidente completo de `"¿Los micrófonos quedaron guardados?"`: el primer tipo de la lista, la descripción `"Falta un micrófono de solapa"` y la fotografía `microfono.png`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Pablo, abrir el listado del check-out del bloque y leer el tipo de incidente del reporte de `"¿Los micrófonos quedaron guardados?"`.
    - Enviar el check-out con ese reporte y el último tipo de la lista
    - y abrir el reporte de incidentes del bloque en `/apoyo/checkout/<código>/integridad/`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El tipo de incidente es una lista de opciones y no un campo de texto.
    - La lista ofrece al menos dos tipos distintos.
    - El reporte de incidente muestra el último tipo de la lista.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Restaurar el listado de check-out que venía en la base.
    - Eliminar los check-outs con sus reportes, la reserva, los usuarios y el área de prueba.
    - Borrar los archivos subidos.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Alta
7. **Observación QA (Comentario):**
    - Defecto real desde `0036d3b` hasta hoy (`485e6c5`): el reporte de incidente no tiene un tipo. Pide solo la descripción y la foto, y el check-out se cierra sin clasificar el problema. AC3 pide que el tipo se elija de una lista predefinida.
    - Causa: `CheckoutForm` (`src/uso/checkout/forms.py`, líneas 90 a 92) crea por cada pregunta los campos `respuesta_`, `observacion_` y `foto_`, pero ningún `tipo_`, y `RespuestaCheckout` (`src/uso/checkout/models.py`) no tiene dónde guardarlo.
    - Corrección: 1) agregar la lista de tipos y un `ChoiceField` `tipo_<pregunta>` con la etiqueta «Tipo de incidente», que `clean` exija cuando la respuesta es «No», como la observación. 2) Agregar el campo `tipo` a `RespuestaCheckout`, con su migración y admitiendo vacío para los registros anteriores, y llenarlo en `guardar_reporte`. 3) Mostrar el control en `_listado.html` y el tipo en `incidencias.html` y `detalle_incidencias_admin.html`. 4) En `reporte.js`, línea 8, sumar `select` a `"textarea, input"`: sin eso el navegador no lo hace obligatorio con «No» ni lo deshabilita con «Sí». 5) Enviar el tipo en las pruebas de US-15 AC2-005, AC3-004 y AC3-005, que si no fallarían.
    - Impacto: el administrador no puede clasificar ni contar los incidentes por tipo y tiene que leer cada descripción. Falta un dato que exigen AC2 y AC3.

#### Notas:
> El criterio no dice cuáles son los tipos: quien los defina los escribe como literales en la Verificación (ADR-G-14). Se elige el último porque un valor por defecto sería el primero. Hoy el reporte no tiene tipo de incidente: el caso falla en ese punto.
>
> Depende de ADR-G-29. La decisión dice si el tipo es un dato propio y cuáles son los tipos.
>
> Vigilar en producción (ADR-G-38): la aplicación todavía no cumple este caso. CI lo omite para no frenar la publicación; en local y en las mediciones se ejecuta y falla.

### [AC3-002]
> **Firma Implementación:** `test_ac3_002_tipo_fuera_de_la_lista`

1. **Setup (Precondiciones):**
    - ===================
    - Archivos subidos en una carpeta temporal.
    - Reloj fijado en el lunes 2027-04-05 a las 10:00.
    - El listado de check-out vigente con las preguntas `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
    - ===================
    - Una reserva confirmada de Sofía Solicitante para el lunes 2027-04-05, con el bloque de 08:10 a 09:40, terminado y sin check-out.
    - El personal de apoyo Pablo Apoyo (`pablo@uach.cl`) con la sesión iniciada en un cliente HTTP.
    - Un reporte de incidente completo de `"¿Los micrófonos quedaron guardados?"`: el primer tipo de la lista, la descripción `"Falta un micrófono de solapa"` y la fotografía `microfono.png`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Pablo, enviar el check-out con `"No"` en `"¿Los micrófonos quedaron guardados?"` y ese reporte, pero con el tipo `"Cualquier cosa"`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta señala un error solo en el tipo de incidente.
    - No se registra el check-out del bloque.
    - No existe ningún reporte de incidente del bloque.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Restaurar el listado de check-out que venía en la base.
    - Eliminar los check-outs con sus reportes, la reserva, los usuarios y el área de prueba.
    - Borrar los archivos subidos.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Alta
7. **Observación QA (Comentario):**
    - Defecto real desde `0036d3b` hasta hoy (`485e6c5`): un envío manipulado con el tipo «Cualquier cosa» se acepta: el servidor ignora el campo y cierra el check-out, cuando debería rechazarlo.
    - Causa: `CheckoutForm` no define ningún campo de tipo, así que no hay nada que validar; ver la Observación QA de AC3-001.
    - Corrección: la de AC3-001. La lista se tiene que comprobar en el servidor: un `ChoiceField` lo hace, y con la lista puesta solo en la página este caso sigue fallando.
    - Impacto: el día que exista el tipo, sin esa comprobación cualquier texto podría guardarse como tipo.

#### Notas:
> La lista del navegador se elude con una petición directa: la comprobación tiene que estar en el servidor. Hoy el reporte no tiene tipo de incidente: el caso falla en ese punto. El servidor ignora el campo y cierra el check-out.
>
> Depende de ADR-G-29. La decisión dice si el tipo es un dato propio, como supone este caso, o la pregunta con su sección.
>
> Vigilar en producción (ADR-G-38): la aplicación todavía no cumple este caso. CI lo omite para no frenar la publicación; en local y en las mediciones se ejecuta y falla.

### [AC4-001]
> **Firma Implementación:** `test_ac4_001_reporte_incompleto`

1. **Setup (Precondiciones):**
    - ===================
    - Archivos subidos en una carpeta temporal.
    - Reloj fijado en el lunes 2027-04-05 a las 10:00.
    - El listado de check-out vigente con las preguntas `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
    - ===================
    - Una reserva confirmada de Sofía Solicitante para el lunes 2027-04-05, con el bloque de 08:10 a 09:40, terminado y sin check-out.
    - El personal de apoyo Pablo Apoyo (`pablo@uach.cl`) con la sesión iniciada en un cliente HTTP.
    - Un reporte de incidente completo de `"¿Los micrófonos quedaron guardados?"`: el primer tipo de la lista, la descripción `"Falta un micrófono de solapa"` y la fotografía `microfono.png`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Pablo, enviar el check-out con `"No"` en `"¿Los micrófonos quedaron guardados?"` y ese reporte sin la descripción.
    - Enviarlo de nuevo con una descripción de solo espacios.
    - Enviarlo una tercera vez con la descripción y sin la evidencia fotográfica.
    - Enviarlo una cuarta vez con la descripción y la evidencia, y sin el tipo de incidente.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La primera y la segunda respuesta señalan solo en la descripción `"Describe el incumplimiento con al menos 10 caracteres."`.
    - La tercera señala solo en la evidencia `"Adjunta una foto de integridad para esta respuesta No."`.
    - La cuarta señala un error solo en el tipo de incidente.
    - No se registra el check-out del bloque.
    - No existe ningún reporte de incidente del bloque.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Restaurar el listado de check-out que venía en la base.
    - Eliminar los check-outs con sus reportes, la reserva, los usuarios y el área de prueba.
    - Borrar los archivos subidos.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Alta
7. **Observación QA (Comentario):**
    - Defecto real desde `0036d3b` hasta hoy (`485e6c5`): un check-out con un problema se cierra sin el tipo de incidente. La descripción y la foto sí se exigen, cada una con su mensaje; falta solo el tercer dato.
    - Causa: no existe el campo; ver la Observación QA de AC3-001.
    - Corrección: la de AC3-001. El tipo tiene que ser obligatorio cuando la respuesta es «No», con su mensaje junto al control: si es opcional, este caso sigue fallando.
    - Impacto: el check-out se cierra con un reporte incompleto, que es lo que AC4 impide.

#### Notas:
> El tipo va al final porque hoy no existe: ese envío cierra el check-out y el caso falla ahí, después de probar los otros dos datos. El criterio no fija el texto de los errores; el del tipo lo escribe quien lo implemente (ADR-G-14).
>
> Depende de ADR-G-29. La decisión dice si el tipo es un dato propio, como supone este caso, o la pregunta con su sección.
>
> Vigilar en producción (ADR-G-38): la aplicación todavía no cumple este caso. CI lo omite para no frenar la publicación; en local y en las mediciones se ejecuta y falla.

### [AC4-002]
> **Firma Implementación:** `test_ac4_002_reporte_completado_tras_el_rechazo`

1. **Setup (Precondiciones):**
    - ===================
    - Archivos subidos en una carpeta temporal.
    - Reloj fijado en el lunes 2027-04-05 a las 10:00.
    - El listado de check-out vigente con las preguntas `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
    - ===================
    - Una reserva confirmada de Sofía Solicitante para el lunes 2027-04-05, con el bloque de 08:10 a 09:40, terminado y sin check-out.
    - El personal de apoyo Pablo Apoyo (`pablo@uach.cl`) con la sesión iniciada en un cliente HTTP.
    - Un reporte de incidente completo de `"¿Los micrófonos quedaron guardados?"`: el primer tipo de la lista, la descripción `"Falta un micrófono de solapa"` y la fotografía `microfono.png`.
    - ===================
    - Un envío anterior de Pablo, rechazado porque ese reporte no tenía descripción.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Pablo, enviar de nuevo el check-out con ese reporte completo.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El check-out del bloque queda registrado.
    - El bloque tiene exactamente un reporte de incidente.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Restaurar el listado de check-out que venía en la base.
    - Eliminar los check-outs con sus reportes, la reserva, los usuarios y el área de prueba.
    - Borrar los archivos subidos.
    - ===================

#### Notas:
> El rechazo no debe dejar el bloque bloqueado ni un incidente a medias que después se duplique.

### [AC4-003]
> **Firma Implementación:** `test_ac4_003_un_reporte_completo_y_otro_incompleto`

1. **Setup (Precondiciones):**
    - ===================
    - Archivos subidos en una carpeta temporal.
    - Reloj fijado en el lunes 2027-04-05 a las 10:00.
    - El listado de check-out vigente con las preguntas `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
    - ===================
    - Una reserva confirmada de Sofía Solicitante para el lunes 2027-04-05, con el bloque de 08:10 a 09:40, terminado y sin check-out.
    - El personal de apoyo Pablo Apoyo (`pablo@uach.cl`) con la sesión iniciada en un cliente HTTP.
    - Un reporte de incidente completo de `"¿Los micrófonos quedaron guardados?"`: el primer tipo de la lista, la descripción `"Falta un micrófono de solapa"` y la fotografía `microfono.png`.
    - ===================
    - Un reporte de incidente completo de `"¿La sala está sin basura ni objetos personales?"`: el primer tipo de la lista, la descripción `"Quedó basura en el piso"` y la fotografía `piso.png`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Pablo, enviar el check-out con `"No"` en las dos preguntas, el reporte de `"¿La sala está sin basura ni objetos personales?"` completo y el de `"¿Los micrófonos quedaron guardados?"` sin descripción.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta señala un error solo en la descripción del reporte de `"¿Los micrófonos quedaron guardados?"`.
    - No se registra el check-out del bloque.
    - No existe ningún reporte de incidente del bloque.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Restaurar el listado de check-out que venía en la base.
    - Eliminar los check-outs con sus reportes, la reserva, los usuarios y el área de prueba.
    - Borrar los archivos subidos.
    - ===================

#### Notas:
> El reporte completo es el de la primera pregunta: guardarlo antes de revisar el segundo dejaría un incidente sin su check-out.
>
> Depende de ADR-G-29. Con un solo reporte por check-out, el caso se reescribe.

### [AC5-001]
> **Firma Implementación:** `test_ac5_001_reporte_visible_para_el_administrador`

1. **Setup (Precondiciones):**
    - ===================
    - Archivos subidos en una carpeta temporal.
    - Reloj fijado en el lunes 2027-04-05 a las 10:00.
    - El listado de check-out vigente con las preguntas `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
    - ===================
    - Una reserva confirmada de Sofía Solicitante para el lunes 2027-04-05, con el bloque de 08:10 a 09:40, terminado y sin check-out.
    - El personal de apoyo Pablo Apoyo (`pablo@uach.cl`) con la sesión iniciada en un cliente HTTP.
    - La administradora Andrea Muñoz con la sesión iniciada en otro cliente HTTP.
    - Un reporte de incidente completo de `"¿Los micrófonos quedaron guardados?"`: el primer tipo de la lista, la descripción `"Falta un micrófono de solapa"` y la fotografía `microfono.png`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Pablo, enviar el check-out con `"No"` en `"¿Los micrófonos quedaron guardados?"` y ese reporte.
    - Como Andrea, abrir `/configuracion/checkout/incidencias/`, entrar a la incidencia
    - y descargar su foto de integridad.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Andrea ve exactamente una incidencia.
    - La incidencia muestra la pregunta `"¿Los micrófonos quedaron guardados?"`
    - y la descripción `"Falta un micrófono de solapa"`,
    - con una fotografía de contenido idéntico al de `microfono.png`,
    - asociada al bloque `"05/04/2027 · 08:10–09:40"`
    - y a la solicitante `"Sofía Solicitante"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión de los clientes HTTP.
    - Restaurar el reloj.
    - Restaurar el listado de check-out que venía en la base.
    - Eliminar los check-outs con sus reportes, la reserva, los usuarios y el área de prueba.
    - Borrar los archivos subidos.
    - ===================

#### Notas:
> El criterio no dice en qué vista: es Configuración, Check-out, Incidencias. El tipo de incidente no se comprueba aquí: que se guarde y se muestre lo prueban AC2-001 y AC3-001.

### [AC5-002]
> **Firma Implementación:** `test_ac5_002_bloque_y_solicitante_exactos`

1. **Setup (Precondiciones):**
    - ===================
    - Archivos subidos en una carpeta temporal.
    - Reloj fijado en el lunes 2027-04-05 a las 14:00.
    - El listado de check-out vigente con las preguntas `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
    - ===================
    - Una reserva confirmada de Sofía Solicitante para el lunes 2027-04-05, con los bloques de 08:10 a 09:40 y de 09:40 a 11:10, terminados y sin check-out.
    - Una reserva confirmada de Bruno Díaz para el lunes 2027-04-05, con el bloque de 11:10 a 12:40, terminado y sin check-out.
    - El personal de apoyo Pablo Apoyo (`pablo@uach.cl`) con la sesión iniciada en un cliente HTTP.
    - La administradora Andrea Muñoz con la sesión iniciada en otro cliente HTTP.
    - Un reporte de incidente completo de `"¿Los micrófonos quedaron guardados?"`: el primer tipo de la lista, la descripción `"Falta un micrófono de solapa"` y la fotografía `microfono.png`.
    - Un reporte de incidente completo de `"¿La sala está sin basura ni objetos personales?"`: el primer tipo de la lista, la descripción `"Quedó basura en el piso"` y la fotografía `piso.png`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Pablo, enviar sin problemas el check-out del bloque de las 08:10.
    - Enviar el del bloque de las 09:40 con `"No"` en `"¿Los micrófonos quedaron guardados?"` y su reporte.
    - Enviar el del bloque de las 11:10 con `"No"` en `"¿La sala está sin basura ni objetos personales?"` y su reporte.
    - Como Andrea, abrir `/configuracion/checkout/incidencias/` y entrar a cada incidencia.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Andrea ve exactamente dos incidencias: el bloque de las 08:10 no tiene ninguna.
    - La que dice `"Falta un micrófono de solapa"` es de `"Sofía Solicitante"` y del bloque `"05/04/2027 · 09:40–11:10"`.
    - La que dice `"Quedó basura en el piso"` es de `"Bruno Díaz"` y del bloque `"05/04/2027 · 11:10–12:40"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión de los clientes HTTP.
    - Restaurar el reloj.
    - Restaurar el listado de check-out que venía en la base.
    - Eliminar los check-outs con sus reportes, las reservas, los usuarios y el área de prueba.
    - Borrar los archivos subidos.
    - ===================

#### Notas:
> El bloque de las 08:10 detecta un reporte asociado a la reserva completa en vez de a su bloque.

### [AC5-003]
> **Firma Implementación:** `test_ac5_003_acceso_sin_permiso_al_reporte`

1. **Setup (Precondiciones):**
    - ===================
    - Archivos subidos en una carpeta temporal.
    - Reloj fijado en el lunes 2027-04-05 a las 10:00.
    - El listado de check-out vigente con las preguntas `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
    - ===================
    - Una reserva confirmada de Sofía Solicitante para el lunes 2027-04-05, con el bloque de 08:10 a 09:40, terminado y sin check-out.
    - El personal de apoyo Pablo Apoyo (`pablo@uach.cl`) con la sesión iniciada en un cliente HTTP.
    - Un reporte de incidente completo de `"¿Los micrófonos quedaron guardados?"`: el primer tipo de la lista, la descripción `"Falta un micrófono de solapa"` y la fotografía `microfono.png`.
    - ===================
    - Pablo envió el check-out del bloque con `"No"` en `"¿Los micrófonos quedaron guardados?"` y ese reporte.
    - Las direcciones del reporte: la lista de incidencias, su detalle, el reporte del personal de apoyo y la fotografía.
    - Un cliente HTTP sin sesión, otro con la sesión de Sofía y otro con la de la validadora Valeria Vidal.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Con cada uno de los tres clientes, pedir cada una de esas direcciones.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Ninguna de las respuestas retorna código HTTP `200 OK`.
    - Ninguna de las respuestas contiene la descripción `"Falta un micrófono de solapa"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión de los clientes HTTP.
    - Restaurar el reloj.
    - Restaurar el listado de check-out que venía en la base.
    - Eliminar los check-outs con sus reportes, la reserva, los usuarios y el área de prueba.
    - Borrar los archivos subidos.
    - ===================

#### Notas:
> El criterio nombra solo al administrador. El personal de apoyo también ve los reportes (docs/uso.md, Consultar las faltas de integridad); no está prohibido y el caso no lo prueba. Tampoco fija la respuesta: redirección a la entrada, `403` o `404`.

### [AC5-004]
> **Firma Implementación:** `test_ac5_004_descripcion_con_codigo`

1. **Setup (Precondiciones):**
    - ===================
    - Archivos subidos en una carpeta temporal.
    - Reloj fijado en el lunes 2027-04-05 a las 10:00.
    - El listado de check-out vigente con las preguntas `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
    - ===================
    - Una reserva confirmada de Sofía Solicitante para el lunes 2027-04-05, con el bloque de 08:10 a 09:40, terminado y sin check-out.
    - El personal de apoyo Pablo Apoyo (`pablo@uach.cl`) con la sesión iniciada en un cliente HTTP.
    - La administradora Andrea Muñoz con la sesión iniciada en otro cliente HTTP.
    - Un reporte de incidente completo de `"¿Los micrófonos quedaron guardados?"`: el primer tipo de la lista, la descripción `"<script>alert(1)</script> Falta un micrófono"` y la fotografía `microfono.png`.
    - Pablo envió el check-out del bloque con `"No"` en `"¿Los micrófonos quedaron guardados?"` y ese reporte.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, abrir `/configuracion/checkout/incidencias/` y entrar a la incidencia.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - La página no contiene `<script>alert(1)</script>`.
    - La descripción aparece escapada, como `&lt;script&gt;alert(1)&lt;/script&gt; Falta un micrófono`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión de los clientes HTTP.
    - Restaurar el reloj.
    - Restaurar el listado de check-out que venía en la base.
    - Eliminar los check-outs con sus reportes, la reserva, los usuarios y el área de prueba.
    - Borrar los archivos subidos.
    - ===================

#### Notas:
> La descripción la escribe una cuenta y la lee otra con más permisos.

### [AC6-001]
> **Firma Implementación:** `test_ac6_001_autor_fecha_y_hora_del_reporte`

1. **Setup (Precondiciones):**
    - ===================
    - Archivos subidos en una carpeta temporal.
    - Reloj fijado en el lunes 2027-04-05 a las 21:30.
    - El listado de check-out vigente con las preguntas `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
    - ===================
    - Una reserva confirmada de Sofía Solicitante para el lunes 2027-04-05, con el bloque de 08:10 a 09:40, terminado y sin check-out.
    - El personal de apoyo Pablo Apoyo (`pablo@uach.cl`) con la sesión iniciada en un cliente HTTP.
    - La administradora Andrea Muñoz con la sesión iniciada en otro cliente HTTP.
    - Un reporte de incidente completo de `"¿Los micrófonos quedaron guardados?"`: el primer tipo de la lista, la descripción `"Falta un micrófono de solapa"` y la fotografía `microfono.png`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Pablo, enviar el check-out con `"No"` en `"¿Los micrófonos quedaron guardados?"` y ese reporte.
    - Como Andrea, abrir `/configuracion/checkout/incidencias/` y entrar a la incidencia.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El reporte guardado tiene a Pablo como autor
    - y la fecha y hora del lunes 2027-04-05 a las 21:30.
    - La incidencia muestra `"Por pablo@uach.cl el 05/04/2027 21:30"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión de los clientes HTTP.
    - Restaurar el reloj.
    - Restaurar el listado de check-out que venía en la base.
    - Eliminar los check-outs con sus reportes, la reserva, los usuarios y el área de prueba.
    - Borrar los archivos subidos.
    - ===================

#### Notas:
> A las 21:30 de Chile ya es martes 6 en UTC: una fecha sin convertir mostraría el día siguiente. El reporte se genera al enviar el check-out, así que comparte su autor y su hora.

### [AC6-002]
> **Firma Implementación:** `test_ac6_002_autor_y_hora_no_falsificables`

1. **Setup (Precondiciones):**
    - ===================
    - Archivos subidos en una carpeta temporal.
    - Reloj fijado en el lunes 2027-04-05 a las 10:00.
    - El listado de check-out vigente con las preguntas `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
    - ===================
    - Una reserva confirmada de Sofía Solicitante para el lunes 2027-04-05, con el bloque de 08:10 a 09:40, terminado y sin check-out.
    - El personal de apoyo Pablo Apoyo (`pablo@uach.cl`) con la sesión iniciada en un cliente HTTP.
    - Un reporte de incidente completo de `"¿Los micrófonos quedaron guardados?"`: el primer tipo de la lista, la descripción `"Falta un micrófono de solapa"` y la fotografía `microfono.png`.
    - ===================
    - Otra cuenta de personal de apoyo, Paula Rivas.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Pablo, enviar el check-out con `"No"` en `"¿Los micrófonos quedaron guardados?"` y ese reporte, agregando a la petición a Paula en `registrado_por` y `2027-01-01 08:00` en `registrado_en`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El reporte guardado tiene a Pablo como autor
    - y la fecha y hora del lunes 2027-04-05 a las 10:00.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Restaurar el listado de check-out que venía en la base.
    - Eliminar los check-outs con sus reportes, la reserva, los usuarios y el área de prueba.
    - Borrar los archivos subidos.
    - ===================

#### Notas:
> Los nombres de los campos agregados son los que usa el registro del check-out.

### [AC6-003]
> **Firma Implementación:** `test_ac6_003_reporte_no_editable_por_su_autor`

1. **Setup (Precondiciones):**
    - ===================
    - Archivos subidos en una carpeta temporal.
    - Reloj fijado en el lunes 2027-04-05 a las 10:00.
    - El listado de check-out vigente con las preguntas `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
    - ===================
    - Una reserva confirmada de Sofía Solicitante para el lunes 2027-04-05, con el bloque de 08:10 a 09:40, terminado y sin check-out.
    - El personal de apoyo Pablo Apoyo (`pablo@uach.cl`) con la sesión iniciada en un cliente HTTP.
    - Un reporte de incidente completo de `"¿Los micrófonos quedaron guardados?"`: el primer tipo de la lista, la descripción `"Falta un micrófono de solapa"` y la fotografía `microfono.png`.
    - ===================
    - Pablo envió el check-out del bloque con `"No"` en `"¿Los micrófonos quedaron guardados?"` y ese reporte.
    - Reloj fijado en el lunes 2027-04-05 a las 10:05.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Pablo, modificar el check-out en `/apoyo/checkout/<código>/editar/` con la descripción `"No faltaba ningún micrófono"` y otra fotografía en el reporte.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El reporte conserva la descripción `"Falta un micrófono de solapa"`
    - y la fotografía `microfono.png`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Restaurar el listado de check-out que venía en la base.
    - Eliminar los check-outs con sus reportes, la reserva, los usuarios y el área de prueba.
    - Borrar los archivos subidos.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Media
7. **Observación QA (Comentario):**
    - Defecto real desde `72ac1e6` hasta hoy (`485e6c5`): durante 10 minutos el autor puede cambiar la descripción y la foto de un reporte ya enviado. AC6 dice que no debe ser editable después del envío.
    - Causa: `Checkout.puede_editar` (`src/uso/checkout/models.py`, línea 70) solo mira el autor y el plazo, y `guardar_reporte` (`src/uso/checkout/services.py`, líneas 31 y 32) borra las fotos y las respuestas y las vuelve a crear.
    - Corrección: si el equipo confirma que el reporte se cierra al enviarlo, agregar a `puede_editar` la condición `and not self.respuestas_detalladas.filter(cumple=False).exists()`. Cubre también AC6-004 y AC6-006. Hay que ajustar dos textos que quedarían falsos: el de `reporte.html` que dice que el plazo de 10 minutos ha finalizado y la sección «Modificar un check-out» de `docs/uso.md`.
    - Impacto: el administrador puede actuar sobre un reporte que después cambia, y su página no dice que se editó. Solo puede hacerlo el autor, y `EdicionCheckout` conserva la descripción y la foto anteriores, aunque ninguna página las muestra.

#### Notas:
> Conflicto entre historias: ADR-G-30 deja que el autor corrija el check-out durante 10 minutos, incluidas la observación y la foto de cada «No», y este criterio dice que el reporte no es editable después del envío. El caso sigue el criterio de US-16 al pie de la letra y hoy falla.
>
> Depende de ADR-G-30. Si se mantienen los 10 minutos de corrección, el caso pasa a probar que el reporte no cambia una vez pasado el plazo.
>
> Vigilar en producción (ADR-G-38): la aplicación todavía no cumple este caso. CI lo omite para no frenar la publicación; en local y en las mediciones se ejecuta y falla.

### [AC6-004]
> **Firma Implementación:** `test_ac6_004_respuesta_corregida_tras_el_envio`

1. **Setup (Precondiciones):**
    - ===================
    - Archivos subidos en una carpeta temporal.
    - Reloj fijado en el lunes 2027-04-05 a las 10:00.
    - El listado de check-out vigente con las preguntas `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
    - ===================
    - Una reserva confirmada de Sofía Solicitante para el lunes 2027-04-05, con el bloque de 08:10 a 09:40, terminado y sin check-out.
    - El personal de apoyo Pablo Apoyo (`pablo@uach.cl`) con la sesión iniciada en un cliente HTTP.
    - Un reporte de incidente completo de `"¿Los micrófonos quedaron guardados?"`: el primer tipo de la lista, la descripción `"Falta un micrófono de solapa"` y la fotografía `microfono.png`.
    - ===================
    - Pablo envió el check-out del bloque con `"No"` en `"¿Los micrófonos quedaron guardados?"` y ese reporte.
    - Reloj fijado en el lunes 2027-04-05 a las 10:05.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Pablo, modificar el check-out en `/apoyo/checkout/<código>/editar/` con `"Sí"` en `"¿Los micrófonos quedaron guardados?"`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El bloque tiene exactamente un reporte de incidente, con la descripción `"Falta un micrófono de solapa"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Restaurar el listado de check-out que venía en la base.
    - Eliminar los check-outs con sus reportes, la reserva, los usuarios y el área de prueba.
    - Borrar los archivos subidos.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Media
7. **Observación QA (Comentario):**
    - Defecto real desde `72ac1e6` hasta hoy (`485e6c5`): al corregir la respuesta a «Sí», el incidente ya enviado desaparece: sale del listado del administrador y su dirección responde `404`. Pasa lo mismo al corregir el check-out a inasistencia (AC6-006).
    - Causa: la misma de AC6-003: `puede_editar` no mira si hay un incidente, y `guardar_reporte` borra las respuestas anteriores.
    - Corrección: la de AC6-003. Congelar solo la descripción y la foto no basta: hay que cerrar también el cambio de respuesta y el de asistencia.
    - Impacto: el administrador que ya había visto el reporte deja de encontrarlo. El estado anterior queda en `EdicionCheckout`, que ninguna página muestra.

#### Notas:
> Mismo conflicto con ADR-G-30 que AC6-003, por otra vía: congelar los campos del reporte no basta si corregir la respuesta lo borra. Supuesto: un reporte que no se puede editar tampoco se puede borrar así.
>
> Depende de ADR-G-30, igual que AC6-003.
>
> Vigilar en producción (ADR-G-38): la aplicación todavía no cumple este caso. CI lo omite para no frenar la publicación; en local y en las mediciones se ejecuta y falla.

### [AC6-005]
> **Firma Implementación:** `test_ac6_005_reporte_no_editable_por_otras_cuentas`

1. **Setup (Precondiciones):**
    - ===================
    - Archivos subidos en una carpeta temporal.
    - Reloj fijado en el lunes 2027-04-05 a las 10:00.
    - El listado de check-out vigente con las preguntas `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
    - ===================
    - Una reserva confirmada de Sofía Solicitante para el lunes 2027-04-05, con el bloque de 08:10 a 09:40, terminado y sin check-out.
    - El personal de apoyo Pablo Apoyo (`pablo@uach.cl`) con la sesión iniciada en un cliente HTTP.
    - Un reporte de incidente completo de `"¿Los micrófonos quedaron guardados?"`: el primer tipo de la lista, la descripción `"Falta un micrófono de solapa"` y la fotografía `microfono.png`.
    - ===================
    - Pablo envió el check-out del bloque con `"No"` en `"¿Los micrófonos quedaron guardados?"` y ese reporte.
    - Reloj fijado en el lunes 2027-04-05 a las 10:05.
    - Otra cuenta de personal de apoyo, Paula Rivas, y la administradora Andrea Muñoz, cada una con la sesión iniciada en su cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Paula, enviar a `/apoyo/checkout/<código>/editar/` el check-out con la descripción `"No faltaba ningún micrófono"`
    - y enviar lo mismo como Andrea.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La petición de Paula retorna código HTTP `403 Forbidden`.
    - La de Andrea la redirige a `/apoyo/entrar/`.
    - El reporte conserva la descripción `"Falta un micrófono de solapa"`
    - y a Pablo como autor, sin edición.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión de los clientes HTTP.
    - Restaurar el reloj.
    - Restaurar el listado de check-out que venía en la base.
    - Eliminar los check-outs con sus reportes, la reserva, los usuarios y el área de prueba.
    - Borrar los archivos subidos.
    - ===================

#### Notas:
> El criterio no fija la respuesta del rechazo: se escribe la que da el sistema. El intento ocurre dentro de los 10 minutos en que el autor sí puede corregir el check-out.

### [AC6-006]
> **Firma Implementación:** `test_ac6_006_inasistencia_tras_el_envio`

1. **Setup (Precondiciones):**
    - ===================
    - Archivos subidos en una carpeta temporal.
    - Reloj fijado en el lunes 2027-04-05 a las 10:00.
    - El listado de check-out vigente con las preguntas `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
    - ===================
    - Una reserva confirmada de Sofía Solicitante para el lunes 2027-04-05, con el bloque de 08:10 a 09:40, terminado y sin check-out.
    - El personal de apoyo Pablo Apoyo (`pablo@uach.cl`) con la sesión iniciada en un cliente HTTP.
    - Un reporte de incidente completo de `"¿Los micrófonos quedaron guardados?"`: el primer tipo de la lista, la descripción `"Falta un micrófono de solapa"` y la fotografía `microfono.png`.
    - ===================
    - Pablo envió el check-out del bloque con `"No"` en `"¿Los micrófonos quedaron guardados?"` y ese reporte.
    - Reloj fijado en el lunes 2027-04-05 a las 10:05.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Pablo, abrir la edición del check-out y cambiar la asistencia a `"No, no asistió"`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El bloque conserva el incidente de `"¿Los micrófonos quedaron guardados?"` con la descripción `"Falta un micrófono de solapa"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Restaurar el listado de check-out que venía en la base.
    - Eliminar los check-outs con sus reportes, la reserva, los usuarios y el área de prueba.
    - Borrar los archivos subidos.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Media
7. **Observación QA (Comentario):**
    - Defecto real desde `72ac1e6` hasta hoy (`485e6c5`): al corregir el check-out a inasistencia, el incidente ya enviado desaparece del listado del administrador.
    - Causa: la de AC6-003: `puede_editar` no mira si hay un incidente, y `guardar_reporte` borra las respuestas anteriores.
    - Corrección: la de AC6-003, que cierra también el cambio de asistencia.
    - Impacto: el de AC6-004: el administrador que ya había visto el reporte deja de encontrarlo. El estado anterior queda en `EdicionCheckout`, que ninguna página muestra.

#### Notas:
> Es la tercera vía por la que un reporte enviado cambia o desaparece, después de AC6-003 y AC6-004: corregir el check-out a inasistencia borra sus respuestas. Un cierre que solo mire las respuestas dejaría pasar esta. Hoy falla por el mismo defecto: ver la Observación QA de AC6-003.
>
> Depende de ADR-G-30, igual que AC6-004.
>
> Vigilar en producción (ADR-G-38): la aplicación todavía no cumple este caso. CI lo omite para no frenar la publicación; en local y en las mediciones se ejecuta y falla.

### [AC7-001]
> **Firma Implementación:** `test_ac7_001_aviso_al_administrador`

1. **Setup (Precondiciones):**
    - ===================
    - Archivos subidos en una carpeta temporal.
    - Reloj fijado en el lunes 2027-04-05 a las 10:00.
    - El listado de check-out vigente con las preguntas `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
    - ===================
    - Una reserva confirmada de Sofía Solicitante para el lunes 2027-04-05, con el bloque de 08:10 a 09:40, terminado y sin check-out.
    - El personal de apoyo Pablo Apoyo (`pablo@uach.cl`) con la sesión iniciada en un cliente HTTP.
    - La administradora Andrea Muñoz (`andrea@uach.cl`).
    - Un reporte de incidente completo de `"¿Los micrófonos quedaron guardados?"`: el primer tipo de la lista, la descripción `"Falta un micrófono de solapa"` y la fotografía `microfono.png`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Pablo, enviar el check-out con `"No"` en `"¿Los micrófonos quedaron guardados?"` y ese reporte.
    - Leer los correos enviados a `andrea@uach.cl`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Andrea recibe exactamente un correo.
    - El correo nombra el bloque de las `08:10`
    - y a la solicitante `"Sofía Solicitante"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Restaurar el listado de check-out que venía en la base.
    - Eliminar los check-outs con sus reportes, la reserva, los usuarios y el área de prueba.
    - Borrar los archivos subidos.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Alta
7. **Observación QA (Comentario):**
    - Defecto real desde `0036d3b` hasta hoy (`485e6c5`): no sale ningún aviso cuando se genera un incidente. El administrador solo se entera si abre Configuración → Check-out → Incidencias.
    - Causa: `guardar_reporte` (`src/uso/checkout/services.py`) guarda el incidente y termina, y no existe una plantilla de correo para incidentes. La vista `checkout` solo muestra un mensaje a quien envió.
    - Corrección: al final de `guardar_reporte`, si quedó alguna respuesta «No» y antes no había ninguna, llamar a `avisar_al_confirmar` (`src/notificaciones/services.py`) por cada usuario activo con el rol de administrador, con una plantilla nueva que diga el bloque, el solicitante y los incidentes. No conviene ponerlo en la vista `checkout`: no avisaría del incidente que nace al corregir un check-out (AC7-005).
    - Impacto: un daño en la sala puede pasar inadvertido hasta que alguien abra el listado, incluso con otra reserva el mismo día. El reporte no se pierde.

#### Notas:
> Supuesto: el aviso es un correo, el único canal de avisos del sistema. El criterio no dice qué contiene: se pide lo mínimo para saber de qué incidente se trata, y quien lo implemente agrega sus literales (ADR-G-14). Hoy no se envía ningún aviso: el caso falla.
>
> Depende de ADR-16-01. La decisión confirma el canal y el contenido del aviso.
>
> Vigilar en producción (ADR-G-38): la aplicación todavía no cumple este caso. CI lo omite para no frenar la publicación; en local y en las mediciones se ejecuta y falla.

### [AC7-002]
> **Firma Implementación:** `test_ac7_002_destinatarios_del_aviso`

1. **Setup (Precondiciones):**
    - ===================
    - Archivos subidos en una carpeta temporal.
    - Reloj fijado en el lunes 2027-04-05 a las 10:00.
    - El listado de check-out vigente con las preguntas `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
    - ===================
    - Una reserva confirmada de Sofía Solicitante para el lunes 2027-04-05, con el bloque de 08:10 a 09:40, terminado y sin check-out.
    - El personal de apoyo Pablo Apoyo (`pablo@uach.cl`) con la sesión iniciada en un cliente HTTP.
    - Las administradoras activas Andrea Muñoz (`andrea@uach.cl`) y Olga Paz (`olga@uach.cl`).
    - El administrador Beto Soto (`beto@uach.cl`), con la cuenta desactivada.
    - La validadora Valeria Vidal (`valeria@uach.cl`).
    - Un reporte de incidente completo de `"¿Los micrófonos quedaron guardados?"`: el primer tipo de la lista, la descripción `"Falta un micrófono de solapa"` y la fotografía `microfono.png`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Pablo, enviar el check-out con `"No"` en `"¿Los micrófonos quedaron guardados?"` y ese reporte
    - y leer los destinatarios de los correos enviados.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Los destinatarios son exactamente `andrea@uach.cl` y `olga@uach.cl`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Restaurar el listado de check-out que venía en la base.
    - Eliminar los check-outs con sus reportes, la reserva, los usuarios y el área de prueba.
    - Borrar los archivos subidos.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Alta
7. **Observación QA (Comentario):**
    - Defecto real desde `0036d3b` hasta hoy (`485e6c5`): ningún administrador recibe el aviso; se esperaban las dos cuentas activas con ese rol.
    - Causa: no existe el aviso; ver la Observación QA de AC7-001.
    - Corrección: la de AC7-001. Los destinatarios son solo las cuentas activas con el rol de administrador: el aviso no debe llegar a una cuenta inactiva, ni a un validador, un solicitante o el personal de apoyo, porque nombra al solicitante responsable.
    - Impacto: el mismo de AC7-001.

#### Notas:
> Supuesto: «el administrador» son todas las cuentas activas con ese rol. El aviso nombra al solicitante responsable, así que no debe llegar a quien no puede ver el reporte. Hoy no se envía ningún aviso: el caso falla.
>
> Depende de ADR-16-01. La decisión confirma los destinatarios.
>
> Vigilar en producción (ADR-G-38): la aplicación todavía no cumple este caso. CI lo omite para no frenar la publicación; en local y en las mediciones se ejecuta y falla.

### [AC7-003]
> **Firma Implementación:** `test_ac7_003_aviso_solo_cuando_hay_incidente`

1. **Setup (Precondiciones):**
    - ===================
    - Archivos subidos en una carpeta temporal.
    - Reloj fijado en el lunes 2027-04-05 a las 12:00.
    - El listado de check-out vigente con las preguntas `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
    - ===================
    - Una reserva confirmada de Sofía Solicitante para el lunes 2027-04-05, con los bloques de 08:10 a 09:40 y de 09:40 a 11:10, terminados y sin check-out.
    - El personal de apoyo Pablo Apoyo (`pablo@uach.cl`) con la sesión iniciada en un cliente HTTP.
    - La administradora Andrea Muñoz (`andrea@uach.cl`).
    - Un reporte de incidente completo de `"¿Los micrófonos quedaron guardados?"`: el primer tipo de la lista, la descripción `"Falta un micrófono de solapa"` y la fotografía `microfono.png`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Pablo, enviar el check-out del bloque de las 08:10 con `"No"` en `"¿Los micrófonos quedaron guardados?"` y ese reporte sin descripción.
    - Enviarlo de nuevo con `"Sí"` en las dos preguntas
    - y contar los correos a `andrea@uach.cl`.
    - Enviar el check-out del bloque de las 09:40 con `"No"` en `"¿Los micrófonos quedaron guardados?"` y ese reporte
    - y volver a contarlos.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El bloque de las 08:10 queda registrado sin incidentes y el de las 09:40 con uno.
    - Los dos envíos del bloque de las 08:10 no avisan a Andrea.
    - El del bloque de las 09:40 le envía un correo.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Restaurar el listado de check-out que venía en la base.
    - Eliminar los check-outs con sus reportes, la reserva, los usuarios y el área de prueba.
    - Borrar los archivos subidos.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Alta
7. **Observación QA (Comentario):**
    - Defecto real desde `0036d3b` hasta hoy (`485e6c5`): el check-out con un incidente no genera un aviso. El envío rechazado y el check-out sin problemas tampoco avisan, y eso es correcto.
    - Causa: no existe el aviso; ver la Observación QA de AC7-001.
    - Corrección: la de AC7-001. El aviso va después de guardar y solo si quedó algún «No».
    - Impacto: el mismo de AC7-001.

#### Notas:
> El tercer envío evita que el caso pase solo porque nadie avisa nunca. El primero detecta un aviso que sale antes de validar. Hoy no se envía ningún aviso: el caso falla en su última comprobación.
>
> Vigilar en producción (ADR-G-38): la aplicación todavía no cumple este caso. CI lo omite para no frenar la publicación; en local y en las mediciones se ejecuta y falla.

### [AC7-004]
> **Firma Implementación:** `test_ac7_004_falla_del_correo`

1. **Setup (Precondiciones):**
    - ===================
    - Archivos subidos en una carpeta temporal.
    - Reloj fijado en el lunes 2027-04-05 a las 10:00.
    - El listado de check-out vigente con las preguntas `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
    - ===================
    - Una reserva confirmada de Sofía Solicitante para el lunes 2027-04-05, con el bloque de 08:10 a 09:40, terminado y sin check-out.
    - El personal de apoyo Pablo Apoyo (`pablo@uach.cl`) con la sesión iniciada en un cliente HTTP.
    - La administradora Andrea Muñoz (`andrea@uach.cl`).
    - Un reporte de incidente completo de `"¿Los micrófonos quedaron guardados?"`: el primer tipo de la lista, la descripción `"Falta un micrófono de solapa"` y la fotografía `microfono.png`.
    - El servidor de correo falla en cada envío.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Pablo, enviar el check-out con `"No"` en `"¿Los micrófonos quedaron guardados?"` y ese reporte.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta redirige a los bloques del día, como en un envío normal.
    - El check-out del bloque queda registrado.
    - El bloque tiene exactamente un reporte de incidente.
    - El sistema intentó avisar a `andrea@uach.cl`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Restaurar el servidor de correo de las pruebas.
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Restaurar el listado de check-out que venía en la base.
    - Eliminar los check-outs con sus reportes, la reserva, los usuarios y el área de prueba.
    - Borrar los archivos subidos.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Alta
7. **Observación QA (Comentario):**
    - Defecto real desde `0036d3b` hasta hoy (`485e6c5`): con el correo caído, el check-out y el incidente se guardan, pero solo porque no se intenta avisar.
    - Causa: no existe el aviso; ver la Observación QA de AC7-001.
    - Corrección: la de AC7-001, con `avisar_al_confirmar`, que envía después de confirmar la transacción y deja el error en el log. Un envío directo haría fallar el registro del check-out.
    - Impacto: el mismo de AC7-001.

#### Notas:
> El criterio no dice qué hacer si el aviso falla; el caso pide que no arrastre al reporte. El intento de aviso se comprueba para que el caso no pase solo porque nadie avisa nunca: hoy falla ahí.
>
> Vigilar en producción (ADR-G-38): la aplicación todavía no cumple este caso. CI lo omite para no frenar la publicación; en local y en las mediciones se ejecuta y falla.

### [AC7-005]
> **Firma Implementación:** `test_ac7_005_incidente_generado_por_una_correccion`

1. **Setup (Precondiciones):**
    - ===================
    - Archivos subidos en una carpeta temporal.
    - Reloj fijado en el lunes 2027-04-05 a las 10:00.
    - El listado de check-out vigente con las preguntas `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
    - ===================
    - Una reserva confirmada de Sofía Solicitante para el lunes 2027-04-05, con el bloque de 08:10 a 09:40, terminado y sin check-out.
    - El personal de apoyo Pablo Apoyo (`pablo@uach.cl`) con la sesión iniciada en un cliente HTTP.
    - La administradora Andrea Muñoz (`andrea@uach.cl`).
    - Un reporte de incidente completo de `"¿Los micrófonos quedaron guardados?"`: el primer tipo de la lista, la descripción `"Falta un micrófono de solapa"` y la fotografía `microfono.png`.
    - ===================
    - El check-out del bloque, enviado por Pablo a las 10:00 con las dos preguntas en `"Sí"`.
    - Reloj adelantado a las 10:05.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Pablo, corregir la respuesta de `"¿Los micrófonos quedaron guardados?"` a `"No"`, con su reporte completo, y leer los correos de Andrea.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El bloque tiene un incidente.
    - Andrea recibió un solo aviso.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Restaurar el listado de check-out que venía en la base.
    - Eliminar los check-outs con sus reportes, la reserva, los usuarios y el área de prueba.
    - Borrar los archivos subidos.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Alta
7. **Observación QA (Comentario):**
    - Defecto real desde `72ac1e6` hasta hoy (`485e6c5`): un incidente que nace al corregir el check-out no genera ningún aviso al administrador.
    - Causa: la de AC7-001: `guardar_reporte` (`src/uso/checkout/services.py`) guarda el incidente y termina, sin avisar.
    - Corrección: la de AC7-001, puesta en `guardar_reporte` y no en la vista `checkout`: por ahí pasan el primer envío y las correcciones.
    - Impacto: el de AC7-001: el daño puede pasar inadvertido hasta que alguien abra el listado.

#### Notas:
> El incidente no nace en el primer envío, sino al corregirlo dentro de los 10 minutos (ADR-G-30). Un aviso puesto solo en el registro inicial cumple AC7-001 a AC7-004 y no avisa de este. Hoy falla porque no se envía ningún aviso: ver la Observación QA de AC7-001.
>
> Depende de ADR-16-01. La decisión confirma que este incidente también se avisa.
>
> Vigilar en producción (ADR-G-38): la aplicación todavía no cumple este caso. CI lo omite para no frenar la publicación; en local y en las mediciones se ejecuta y falla.

### [AC8-001]
> **Firma Implementación:** `test_ac8_001_reporte_conservado_sin_internet`

1. **Setup (Precondiciones):**
    - ===================
    - Archivos subidos en una carpeta temporal.
    - Reloj fijado en el lunes 2027-04-05 a las 10:00.
    - El listado de check-out vigente con las preguntas `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
    - ===================
    - Una reserva confirmada de Sofía Solicitante para el lunes 2027-04-05, con el bloque de 08:10 a 09:40, terminado y sin check-out.
    - El personal de apoyo Pablo Apoyo (`pablo@uach.cl`) con la sesión iniciada en un cliente HTTP.
    - El listado del check-out del bloque abierto en el navegador de Pablo.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Pablo, responder `"No"` en `"¿Los micrófonos quedaron guardados?"` y escribir en su reporte la descripción `"Falta un micrófono de solapa"` y, si el listado lo pide, el tipo;
    - cortar la conexión y, cuando vuelve, recargar la página.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El reporte de incidente vuelve a aparecer abierto,
    - con la respuesta `"No"`, la descripción `"Falta un micrófono de solapa"` y el tipo, si lo tenía.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Restaurar el listado de check-out que venía en la base.
    - Eliminar los check-outs con sus reportes, la reserva, los usuarios y el área de prueba.
    - Borrar los archivos subidos.
    - ===================

#### Notas:
> La fotografía no se guarda en el navegador y hay que volver a elegirla (ADR-G-31). La prueba ejecuta el script de la página en un navegador mínimo (`navegador.py`, ADR-G-13).
>
> El listado todavía no pide el tipo de incidente: que falte lo miden AC2-001 y AC2-002, y este caso lo comprueba cuando exista. Que la copia también se pierda al cerrar la pestaña lo mide US-15 AC8-001, sobre el mismo formulario.

### [AC8-002]
> **Firma Implementación:** `test_ac8_002_envio_al_volver_internet`

1. **Setup (Precondiciones):**
    - ===================
    - Archivos subidos en una carpeta temporal.
    - Reloj fijado en el lunes 2027-04-05 a las 10:00.
    - El listado de check-out vigente con las preguntas `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
    - ===================
    - Una reserva confirmada de Sofía Solicitante para el lunes 2027-04-05, con el bloque de 08:10 a 09:40, terminado y sin check-out.
    - El personal de apoyo Pablo Apoyo (`pablo@uach.cl`) con la sesión iniciada en un cliente HTTP.
    - El listado completo guardado en el navegador de Pablo sin conexión, con `"No"` en `"¿Los micrófonos quedaron guardados?"` y su reporte: la descripción `"Falta un micrófono de solapa"` y, si el listado lo pide, el primer tipo.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Recuperar la conexión y recargar la página, volver a elegir las fotografías y enviar el check-out guardado.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El check-out del bloque queda registrado.
    - El bloque tiene exactamente un reporte de incidente, con la descripción `"Falta un micrófono de solapa"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Restaurar el listado de check-out que venía en la base.
    - Eliminar los check-outs con sus reportes, la reserva, los usuarios y el área de prueba.
    - Borrar los archivos subidos.
    - ===================

#### Notas:
> Las fotografías se vuelven a pedir antes de enviar (ADR-G-31). La fecha y la hora son las del envío y no las del momento sin conexión: el criterio no lo dice. Que otra persona haya registrado el bloque mientras tanto lo prueba US-15 AC8-004.

### [AC8-003]
> **Firma Implementación:** `test_ac8_003_reintento_de_un_envio_que_llego`

1. **Setup (Precondiciones):**
    - ===================
    - Archivos subidos en una carpeta temporal.
    - Reloj fijado en el lunes 2027-04-05 a las 10:00.
    - El listado de check-out vigente con las preguntas `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
    - ===================
    - Una reserva confirmada de Sofía Solicitante para el lunes 2027-04-05, con el bloque de 08:10 a 09:40, terminado y sin check-out.
    - El personal de apoyo Pablo Apoyo (`pablo@uach.cl`) con la sesión iniciada en un cliente HTTP.
    - La administradora Andrea Muñoz (`andrea@uach.cl`).
    - Un reporte de incidente completo de `"¿Los micrófonos quedaron guardados?"`: el primer tipo de la lista, la descripción `"Falta un micrófono de solapa"` y la fotografía `microfono.png`.
    - Pablo envió el check-out del bloque con `"No"` en `"¿Los micrófonos quedaron guardados?"` y ese reporte.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Pablo, repetir el mismo envío, como lo haría un navegador que no alcanzó a recibir la respuesta.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El bloque tiene exactamente un reporte de incidente.
    - El reintento no envía otro correo a `andrea@uach.cl`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Restaurar el listado de check-out que venía en la base.
    - Eliminar los check-outs con sus reportes, la reserva, los usuarios y el área de prueba.
    - Borrar los archivos subidos.
    - ===================

#### Notas:
> Es la parte del criterio que se comprueba en el servidor, y por eso no está pendiente como las demás. Que el check-out no se duplique lo prueba US-15 AC4-002. La comprobación del correo solo tendrá valor cuando exista el aviso (AC7-001).

### [AC8-004]
> **Firma Implementación:** `test_ac8_004_copia_borrada_tras_el_envio`

1. **Setup (Precondiciones):**
    - ===================
    - Archivos subidos en una carpeta temporal.
    - Reloj fijado en el lunes 2027-04-05 a las 10:00.
    - El listado de check-out vigente con las preguntas `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
    - ===================
    - Una reserva confirmada de Sofía Solicitante para el lunes 2027-04-05, con el bloque de 08:10 a 09:40, terminado y sin check-out.
    - El personal de apoyo Pablo Apoyo (`pablo@uach.cl`) con la sesión iniciada en un cliente HTTP.
    - El listado completo guardado en el navegador de Pablo sin conexión, con `"No"` en `"¿Los micrófonos quedaron guardados?"` y su reporte: la descripción `"Falta un micrófono de solapa"` y, si el listado lo pide, el primer tipo.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Recuperar la conexión, enviar el check-out guardado y volver a abrir su página.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El check-out del bloque queda registrado.
    - El navegador ya no guarda la copia del reporte.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Restaurar el listado de check-out que venía en la base.
    - Eliminar los check-outs con sus reportes, la reserva, los usuarios y el área de prueba.
    - Borrar los archivos subidos.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Media
7. **Observación QA (Comentario):**
    - Defecto real desde `4712898` hasta hoy (`485e6c5`): lo escrito en el reporte queda guardado en la pestaña después de registrar el check-out, hasta que se cierra. Se ve en la lista del día, al reabrir la página del bloque y con otra cuenta en la misma pestaña. ADR-G-31 decidió que la copia se borre al registrarse.
    - Causa: `src/uso/static/uso/checkout/reporte.js` guarda la copia en `sessionStorage` y a propósito no la borra al enviar, porque sin señal el envío falla. Nada la borra después, cuando el servidor ya confirmó el registro.
    - Corrección: borrarla cuando una página muestre que el bloque ya tiene check-out. 1) Poner `data-checkout-hecho="<código>"` en la marca «Completado» de `uso/bloques.html` y en «Check-out completado» de `uso/checkout/reporte.html`. 2) Cargar `reporte.js` también en `uso/bloques.html`. 3) En `reporte.js`, quitar de `sessionStorage` las claves `checkout:` de esos códigos. Si el envío falla, la copia se conserva. Es la misma corrección de US-15 AC8-003.
    - Impacto: en un equipo compartido, otra persona puede leer el texto del incidente con las herramientas del navegador si usa la misma pestaña. Es acotado: la página no lo muestra (la clave lleva la cuenta), no se puede reenviar y no incluye fotos ni los datos del solicitante.

#### Notas:
> La copia guarda lo escrito del incidente y el código del bloque, no los datos del solicitante. Es la misma regla de US-15 AC8-003, que mira el navegador justo después de enviar; este caso además vuelve a abrir la página del bloque.
>
> Vigilar en producción (ADR-G-38): `reporte.js` no borra la copia al registrarse el check-out, y tampoco al volver a abrir su página: queda en la pestaña hasta cerrarla.
