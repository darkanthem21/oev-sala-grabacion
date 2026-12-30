# Documentación de Pruebas: US-15: Checkout de constancia

## Historia de Usuario
> **Como** personal de apoyo,
<br>
> **Quiero** completar un checklist al finalizar cada bloque (asistencia, limpieza, sin daños, sin faltantes, puntualidad, observaciones y foto de evidencia),
<br>
> **Para** dejar constancia del estado en que quedó la sala.

---

**Ruta Implementación:** `src/uso/checkout/tests/test_checkout_de_constancia.py`

## Criterios de Aceptación
- **AC1: Checklist por bloque finalizado:** El sistema debe ofrecer un checklist de check-out por cada bloque finalizado, con los ítems: asistencia, limpieza, sin daños, sin faltantes y puntualidad. Esos son los ítems del listado inicial; el administrador puede cambiarlos después y el contenido del listado queda bajo su responsabilidad.
  - **[001]:** Checklist disponible al terminar el bloque (confirmar que el bloque de una reserva aprobada o confirmada ofrece su check-out en cuanto termina y presenta el checklist)
  - **[002]:** Ítems exigidos en el checklist (verificar que el listado inicial incluye asistencia, limpieza, ausencia de daños, ausencia de faltantes y puntualidad, cada uno identificable y accesible)
  - **[003]:** Bloque aún no terminado (asegurar que no se puede abrir ni enviar el check-out de un bloque antes de su hora de término, aunque se use la dirección directa)
  - **[004]:** Bloque que no corresponde revisar (impedir el check-out de bloques de reservas canceladas, no confirmadas o pendientes, y de un código de bloque inexistente)
  - **[005]:** Check-out restringido al personal de apoyo (impedir que usuarios sin sesión o sin el rol Personal de apoyo abran el checklist o lo envíen)
- **AC2: Ítems obligatorios marcados:** El formulario no debe poder enviarse con ítems obligatorios del checklist sin marcar.
  - **[001]:** Envío con todos los ítems respondidos (confirmar que el formulario se acepta cuando todos los ítems obligatorios están marcados)
  - **[002]:** Envío con ítems obligatorios sin marcar (asegurar que el servidor rechaza el formulario si falta cualquier ítem obligatorio, indicando cuáles, y no registra nada)
  - **[003]:** Asistencia sin indicar (asegurar que no se puede registrar el check-out sin indicar si el solicitante asistió)
  - **[004]:** Respuestas manipuladas (verificar que se rechazan respuestas con valores no válidos, para ítems que no existen en el checklist o armadas sobre una versión anterior del checklist)
  - **[005]:** Ítem incumplido sin antecedentes (comprobar que un ítem marcado como incumplido exige su observación, de al menos 10 caracteres, y su fotografía antes de aceptar el envío)
- **AC3: Observaciones e imagen de evidencia:** El formulario debe incluir un campo de observaciones y permitir adjuntar al menos una imagen como evidencia. Cada ítem incumplido exige una observación de al menos 10 caracteres y su propia foto. La foto final del cierre es obligatoria aunque se cumplan todos los ítems. Solo se aceptan imágenes JPEG, PNG o WebP de hasta 5 MB.
  - **[001]:** Observaciones y fotografía de evidencia (confirmar que el formulario incluye un campo de observaciones y permite adjuntar una imagen, y que ambas quedan guardadas con el registro)
  - **[002]:** Archivo que no es una imagen válida (asegurar que se rechazan archivos de un tipo no permitido o que solo aparentan ser imágenes, sin registrar el check-out)
  - **[003]:** Imagen que excede el tamaño máximo (verificar que una imagen mayor al límite permitido se rechaza con un mensaje claro)
  - **[004]:** Acceso restringido a la evidencia (comprobar que las imágenes adjuntas solo pueden verse con una sesión del personal de apoyo o de administración)
  - **[005]:** Robustez ante caracteres especiales o maliciosos (proteger la consulta del registro frente a observaciones con código HTML o JavaScript, mostrándolas como texto)
  - **[006]:** Doce check-outs con fotografías enviados a la vez (garantizar que, al registrar juntos los bloques de dos días, cada check-out guarda sus propias observaciones y fotografías, sin perderlas ni cruzarlas)
- **AC4: Registro asociado al bloque y no editable:** Una vez enviado, el registro debe quedar asociado al bloque y no debe ser editable por otras personas ni pasados 10 minutos desde su registro. Dentro de ese plazo, su autor puede corregirlo; editar no reinicia el plazo.
  - **[001]:** Registro asociado al bloque (confirmar que el check-out enviado queda vinculado al bloque y la fecha de la reserva y se consulta desde ese bloque)
  - **[002]:** Segundo envío para el mismo bloque (asegurar que un bloque con check-out registrado no admite otro envío, aunque se repita la petición o se envíe dos veces a la vez)
  - **[003]:** Edición de un check-out enviado (verificar que solo su autor puede corregir el check-out durante los 10 minutos siguientes a su registro, y que pasado ese plazo, o por otra persona, se rechaza sin cambios)
  - **[004]:** Conservación del checklist respondido (comprobar que el registro conserva las preguntas tal como se respondieron, aunque el administrador cambie después el listado)
  - **[005]:** Dos personas de apoyo envían el check-out del mismo bloque en el mismo instante (garantizar que el choque real deja un solo registro, completo y de una sola persona)
- **AC5: Autor y fecha registrados automáticamente:** El check-out debe registrar automáticamente quién lo completó y la fecha y hora de envío.
  - **[001]:** Autor, fecha y hora del envío (confirmar que el registro guarda automáticamente quién completó el check-out y cuándo lo envió)
  - **[002]:** Autor y hora no falsificables (asegurar que el autor y la hora se toman de la sesión y del servidor, ignorando valores enviados en la petición)
  - **[003]:** Autor y hora visibles en el registro (verificar que al consultar el check-out se muestran quién lo registró y cuándo)
- **AC6: Ausencia registrada como inasistencia:** Si el ítem de asistencia se marca como ausencia, la reserva debe quedar registrada como inasistencia en el historial del solicitante. Cuentan como inasistencia la ausencia marcada en el check-out, la reserva no confirmada a tiempo (US-03) y la cancelada en su misma semana. Una reserva de varios bloques es una sola inasistencia.
  - **[001]:** Ausencia registrada como inasistencia (confirmar que al marcar la ausencia la reserva queda como inasistencia en el historial del solicitante)
  - **[002]:** Asistencia sin inasistencia (verificar que marcar la asistencia no agrega una inasistencia al solicitante)
  - **[003]:** Inasistencia considerada para sancionar (comprobar que la inasistencia registrada por el check-out cuenta en el total que usa la administración para sancionar)
  - **[004]:** Reserva de varios bloques con ausencia (asegurar que una reserva de varios bloques con la ausencia marcada se registra como una sola inasistencia del solicitante)
- **AC7: Bloques sin check-out señalados como pendientes:** Un bloque sin check-out debe quedar señalado como pendiente para el personal técnico y el administrador.
  - **[001]:** Bloque pendiente para el personal de apoyo (confirmar que un bloque terminado sin check-out aparece señalado como pendiente en la vista del personal de apoyo)
  - **[002]:** Bloque pendiente para el administrador (verificar que el administrador puede ver los bloques terminados sin check-out señalados como pendientes)
  - **[003]:** Fin del señalamiento al completar (asegurar que en cuanto se registra el check-out el bloque deja de figurar como pendiente para ambos)
  - **[004]:** Bloques que no requieren check-out (comprobar que los bloques cancelados, no confirmados o aún no terminados no se señalan como pendientes)
- **AC8: Respaldo en el navegador ante cortes de conexión:** Que se registre en caché del navegador por si se corta el internet. Se puede enviar cuando vuelva el internet. Se guardan las respuestas y las observaciones, sin las fotos, hasta el fin del día; la copia se borra al registrarse el check-out, y el envío diferido de un bloque que otra persona ya registró se rechaza sin duplicarlo. Las fotos se eligen al volver la conexión, antes de enviar (ADR-G-31).
  - **[001]:** Respuestas conservadas ante un corte de conexión (verificar que las respuestas y observaciones del checklist, sin las fotos, se guardan en el navegador hasta el fin del día y se recuperan si se pierde la conexión, se recarga la página o se cierra la pestaña)
  - **[002]:** Envío al recuperar la conexión (confirmar que el check-out guardado sin conexión se puede enviar al volver la conexión y queda registrado una sola vez)
  - **[003]:** Limpieza de la copia local tras el envío (asegurar que al registrarse el check-out se borra la copia guardada en el navegador, para que no se reenvíe ni quede expuesta)
  - **[004]:** Envío diferido de un bloque ya registrado (comprobar que si otra persona registró el check-out mientras no había conexión, el envío diferido se rechaza sin duplicar el registro)

---

## Casos de Prueba

### [AC1-001]
> **Firma Implementación:** `test_ac1_001_checklist_al_terminar_el_bloque`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj del servidor fijado el día hábil anterior a las 09:40, el término exacto del bloque de las 08:10.
    - Cuenta de apoyo con sesión iniciada y una reserva confirmada de ese día a las 08:10 de `"Rosa Pérez"`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/apoyo/checkout/<código>/`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna `200 OK` con el título `"Check-out · <fecha>, 08:10–09:40"`.
    - Muestra el solicitante `"Rosa Pérez"` y el formulario de asistencia.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar la reserva, los usuarios y el área de prueba.
    - Restaurar el reloj.
    - ===================

#### Notas:
>

### [AC1-002]
> **Firma Implementación:** `test_ac1_002_items_exigidos_en_el_checklist`

1. **Setup (Precondiciones):**
    - ===================
    - Cuenta de apoyo con sesión iniciada y una reserva confirmada del día hábil anterior.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Leer la pregunta de asistencia del formulario inicial.
    - Enviar `asistencia=si` con `accion=asistencia` y leer las preguntas del listado.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La asistencia es la pregunta `"¿Asistió el solicitante a este bloque?"`.
    - El listado pregunta por limpieza, daños, faltantes y puntualidad.
    - Cada pregunta ofrece `"Sí"` y `"No"` como opciones con su etiqueta.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar la reserva, los usuarios y el área de prueba.
    - ===================

#### Notas:
> El checklist es configurable: estas preguntas son las del listado por defecto (`listado_inicial`). La asistencia se pregunta antes del listado, en su propio paso. Si el administrador cambia el listado, los ítems quedan bajo su responsabilidad (ADR-G-15).

### [AC1-003]
> **Firma Implementación:** `test_ac1_003_bloque_aun_no_terminado`

1. **Setup (Precondiciones):**
    - ===================
    - Archivos subidos en una carpeta temporal.
    - Reloj del servidor fijado el día hábil anterior a las 09:39:59, un segundo antes del término del bloque de las 08:10.
    - Cuenta de apoyo con sesión iniciada y una reserva confirmada de ese día a las 08:10.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Abrir y enviar el check-out del bloque antes de su término.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Ambas peticiones responden `404 Not Found`.
    - No se registra ningún check-out.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar la reserva, los usuarios, el área de prueba y los archivos temporales.
    - Restaurar el reloj.
    - ===================

#### Notas:
>

### [AC1-004]
> **Firma Implementación:** `test_ac1_004_bloque_que_no_corresponde_revisar`

1. **Setup (Precondiciones):**
    - ===================
    - Cuenta de apoyo con sesión iniciada.
    - Reservas del día hábil anterior: cancelada (08:10), no confirmada (09:40) y solicitud pendiente (11:10).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Abrir el check-out de cada una y de los códigos `"T-999999"` y `"X-01"`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Todas responden `404 Not Found`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - ===================

#### Notas:
>

### [AC1-005]
> **Firma Implementación:** `test_ac1_005_checkout_restringido_al_personal_de_apoyo`

1. **Setup (Precondiciones):**
    - ===================
    - Archivos subidos en una carpeta temporal.
    - Una reserva confirmada del día hábil anterior y clientes sin sesión, de solicitante y de validador.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Abrir y enviar el check-out con cada cliente.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Todas redirigen con `302` a `/apoyo/entrar/`.
    - No se registra ningún check-out.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de los clientes HTTP.
    - Eliminar la reserva, los usuarios, el área de prueba y los archivos temporales.
    - ===================

#### Notas:
>

### [AC2-001]
> **Firma Implementación:** `test_ac2_001_envio_con_todos_los_items`

1. **Setup (Precondiciones):**
    - ===================
    - Archivos subidos en una carpeta temporal.
    - Cuenta de apoyo con sesión iniciada y una reserva confirmada del día hábil anterior.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el check-out con todas las respuestas en `"si"`, la hora de salida, las observaciones y la foto final.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Vuelve a los bloques con el aviso `"Check-out registrado con sus respuestas y evidencias."`.
    - Queda un check-out con asistencia y una respuesta `"Sí"` (cumple) por cada pregunta del listado.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar el check-out, la reserva, los usuarios, el área de prueba y los archivos temporales.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Baja
7. **Observación QA (Comentario):**
    - Defecto real desde `72ac1e6` hasta hoy (`485e6c5`): cada envío completo del check-out hace un `INSERT` por pregunta, y este caso pasa de 19 a 29 consultas. El envío solo hace 22 con las 9 preguntas del listado inicial y 33 con 20.
    - Causa: `guardar_reporte` (`src/uso/checkout/services.py`) llama a `RespuestaCheckout.objects.create` por pregunta (línea 57) y está decorada con `@transaction.atomic` (línea 11) dentro de la transacción de la vista. Además, `src/uso/checkout/views.py` llama dos veces a `buscar` (líneas 28 y 47).
    - Corrección: crear las respuestas con `bulk_create`, que deja el envío en 14 consultas con cualquier cantidad de preguntas y este caso en 21, y quitar el `@transaction.atomic` interno. La comprobación dentro del bloqueo (línea 45) protege de los envíos simultáneos y se queda.
    - Impacto: solo de rendimiento, y crece con el listado que arme el administrador. Guardar una respuesta por pregunta es lo que pide AC4-004; lo evitable es la forma.

#### Notas:
> El envío sigue la redirección a la lista del día (US-14) para leer el aviso, que se muestra en la página siguiente.

### [AC2-002]
> **Firma Implementación:** `test_ac2_002_items_sin_marcar`

1. **Setup (Precondiciones):**
    - ===================
    - Archivos subidos en una carpeta temporal.
    - Cuenta de apoyo con sesión iniciada y una reserva confirmada del día hábil anterior.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el check-out sin responder `"¿La sala está sin basura ni objetos personales?"`.
    - Enviarlo de nuevo sin responder ninguna pregunta del listado.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Responde `200 OK` con el aviso `"Revisa los campos indicados. Si adjuntaste fotos, vuelve a seleccionarlas antes de enviar."`.
    - La pregunta sin responder muestra el error `"Este campo es obligatorio."`, y las demás no.
    - Sin ninguna respuesta, cada pregunta del listado muestra `"Este campo es obligatorio."`.
    - No se registra el check-out.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar la reserva, los usuarios, el área de prueba y los archivos temporales.
    - ===================

#### Notas:
>

### [AC2-003]
> **Firma Implementación:** `test_ac2_003_asistencia_sin_indicar`

1. **Setup (Precondiciones):**
    - ===================
    - Archivos subidos en una carpeta temporal.
    - Cuenta de apoyo con sesión iniciada y una reserva confirmada del día hábil anterior.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el check-out completo pero sin el campo `asistencia`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Responde `200 OK` con el formulario de asistencia y el error `"Este campo es obligatorio."`.
    - No se registra el check-out.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar la reserva, los usuarios, el área de prueba y los archivos temporales.
    - ===================

#### Notas:
>

### [AC2-004]
> **Firma Implementación:** `test_ac2_004_respuestas_manipuladas`

1. **Setup (Precondiciones):**
    - ===================
    - Archivos subidos en una carpeta temporal.
    - Cuenta de apoyo con sesión iniciada y una reserva confirmada del día hábil anterior.
    - Un envío armado con la revisión vigente del listado, que después el administrador reemplaza por una revisión nueva.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el check-out con `respuesta_paredes=quizas`.
    - Enviar el check-out armado con la revisión anterior del listado.
    - Enviar el check-out válido con una respuesta extra `respuesta_inventada=no`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El valor no válido responde `200 OK` con el aviso de revisión y no registra nada.
    - El envío con la revisión anterior responde `"El listado cambió mientras respondías. Recarga la página para revisar la versión vigente."` y no registra nada.
    - El envío con la respuesta extra se acepta (`302`) y esa respuesta no queda en el registro.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Restaurar la revisión del listado y eliminar el check-out, la reserva, los usuarios, el área de prueba y los archivos temporales.
    - ===================

#### Notas:
> Un campo de respuesta para una pregunta que no existe se ignora: no llega al registro, que solo guarda las preguntas del listado vigente. Un envío armado sobre una revisión anterior del listado se rechaza entero, para que las respuestas no queden asociadas a preguntas que cambiaron. Los dos primeros envíos no deben registrar nada, y el tercero sí: lo que dejó cada uno se lee en Ejecución, antes del envío siguiente.

### [AC2-005]
> **Firma Implementación:** `test_ac2_005_item_incumplido_sin_antecedentes`

1. **Setup (Precondiciones):**
    - ===================
    - Archivos subidos en una carpeta temporal.
    - Cuenta de apoyo con sesión iniciada y una reserva confirmada del día hábil anterior.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el check-out con `"No"` en `"¿La sala está sin basura ni objetos personales?"`, sin observación ni foto.
    - Enviarlo de nuevo con foto y con la observación `"Falta una"`, de 9 caracteres.
    - Enviarlo una tercera vez con la observación `"Quedó basura en el piso"` y sin foto.
    - Leer que no hay check-out y enviarlo una cuarta vez con la observación `"Mesa sucia"`, de 10 caracteres, y su foto.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Responde `200 OK` con `"Describe el incumplimiento con al menos 10 caracteres."`.
    - Y con `"Adjunta una foto de integridad para esta respuesta No."`.
    - El segundo envío también responde `"Describe el incumplimiento con al menos 10 caracteres."`.
    - El tercero responde solo `"Adjunta una foto de integridad para esta respuesta No."`.
    - Los tres primeros envíos no registran el check-out.
    - El cuarto se acepta (`302`) y la observación `"Mesa sucia"` queda guardada con su respuesta.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar el check-out, la reserva, los usuarios, el área de prueba y los archivos temporales.
    - ===================

#### Notas:
>

### [AC3-001]
> **Firma Implementación:** `test_ac3_001_observaciones_y_fotografia`

1. **Setup (Precondiciones):**
    - ===================
    - Archivos subidos en una carpeta temporal.
    - Cuenta de apoyo con sesión iniciada y tres reservas confirmadas del día hábil anterior: a las 08:10, 09:40 y 11:10.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Leer los campos del listado tras indicar la asistencia.
    - Enviar el check-out de las 08:10 sin foto final, y con las observaciones `"ok"`, de menos de 10 caracteres.
    - Enviar el check-out de las 08:10 con observaciones y la foto final `final.png`.
    - Enviar el de las 09:40 con una foto final JPEG y el de las 11:10 con una WebP.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El formulario incluye el campo `observaciones` y un campo de archivo `foto_final` que acepta imágenes.
    - Sin foto final, el envío responde el aviso de revisión y `"Este campo es obligatorio."` junto a la foto.
    - Con observaciones cortas, responde `"Asegúrese de que este valor tenga al menos 10 carácter(es) (tiene2)."` junto a ellas.
    - El registro guarda las observaciones y la fotografía.
    - Las fotos JPEG y WebP también se aceptan y quedan registradas.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar los check-outs, las reservas, los usuarios, el área de prueba y los archivos temporales.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Baja
7. **Observación QA (Comentario):**
    - Defecto real desde `72ac1e6` hasta hoy (`485e6c5`): dos errores del check-out muestran el mensaje por defecto de Django, que trata de usted mientras el resto tutea. Con observaciones finales de menos de 10 caracteres responde "Asegúrese de que este valor tenga al menos 10 carácter(es) (tiene2).", sin el espacio en "(tiene2)", y con un archivo que no es una imagen, "Envíe una imagen válida. El fichero que ha enviado no era una imagen o se trataba de una imagen corrupta.".
    - Causa: en `src/uso/checkout/forms.py`, `observaciones` (líneas 71 y 72) no define su mensaje `min_length` y `campo_foto` (línea 14) no define `invalid_image`.
    - Corrección: dar a los dos campos un mensaje propio, tuteando, y actualizar el literal de AC3-001 en el `.md` y en el `.py` en el mismo pull request (ADR-G-14). Para la foto sirve el que ya recibe un GIF: "Usa una imagen JPEG, PNG o WebP de hasta 5 MB.".
    - Impacto: solo de redacción, la validación es correcta.

#### Notas:
> Las fotos se guardan en una carpeta temporal (`settings.MEDIA_ROOT = tmp_path`) para no dejar archivos en el repositorio.

### [AC3-002]
> **Firma Implementación:** `test_ac3_002_archivo_que_no_es_imagen_valida`

1. **Setup (Precondiciones):**
    - ===================
    - Archivos subidos en una carpeta temporal.
    - Cuenta de apoyo con sesión iniciada y una reserva confirmada del día hábil anterior.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar como foto final un texto llamado `final.png`.
    - Enviar como foto final una imagen GIF real.
    - Enviar `"No"` en `"¿La sala está sin basura ni objetos personales?"` con su observación y, como foto de integridad, una imagen GIF real.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Los tres envíos responden `200 OK` con el aviso de revisión.
    - El GIF, como foto final o como foto de integridad, indica `"Usa una imagen JPEG, PNG o WebP de hasta 5 MB."` junto a su campo.
    - No se registra el check-out.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar la reserva, los usuarios, el área de prueba y los archivos temporales.
    - ===================

#### Notas:
>

### [AC3-003]
> **Firma Implementación:** `test_ac3_003_imagen_que_excede_el_tamano`

1. **Setup (Precondiciones):**
    - ===================
    - Archivos subidos en una carpeta temporal.
    - Cuenta de apoyo con sesión iniciada y dos reservas confirmadas del día hábil anterior: a las 08:10 y 09:40.
    - Imágenes PNG de 5 MB y 1 byte, y de 5 MB exactos.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el check-out de las 08:10 con la imagen de 5 MB y 1 byte, y el de las 09:40 con la de 5 MB exactos.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Responde `200 OK` con `"Usa una imagen JPEG, PNG o WebP de hasta 5 MB."`.
    - No se registra ese check-out.
    - La imagen de 5 MB exactos se acepta (`302`) y su check-out queda registrado.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar el check-out, las reservas, los usuarios, el área de prueba y los archivos temporales.
    - ===================

#### Notas:
>

### [AC3-004]
> **Firma Implementación:** `test_ac3_004_acceso_restringido_a_la_evidencia`

1. **Setup (Precondiciones):**
    - ===================
    - Archivos subidos en una carpeta temporal.
    - Cuenta de apoyo con sesión iniciada y un check-out registrado con foto final.
    - Otro check-out registrado con un `"No"` y su foto de integridad.
    - Clientes sin sesión, de solicitante, de validador y de administrador.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Pedir `/apoyo/cierre/<id>/foto/` con la cuenta de apoyo y con cada otro cliente.
    - Pedir `/apoyo/evidencia/<id>/` (la foto de integridad) con los mismos clientes.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El personal de apoyo y el administrador descargan las dos fotos (`200 OK`).
    - Sin sesión, como solicitante o como validador redirige con `302` al ingreso `/apoyo/entrar/`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de los clientes HTTP.
    - Eliminar los check-outs, las reservas, los usuarios, el área de prueba y los archivos temporales.
    - ===================

#### Notas:
>

### [AC3-005]
> **Firma Implementación:** `test_ac3_005_robustez_ante_caracteres_maliciosos`

1. **Setup (Precondiciones):**
    - ===================
    - Archivos subidos en una carpeta temporal.
    - Cuenta de apoyo con sesión iniciada y una reserva confirmada del día hábil anterior.
    - Un check-out registrado con observaciones `"<script>alert(1)</script> y sala ordenada"`.
    - El mismo registro tiene un `"No"` con la observación `"<script>alert(2)</script> en el piso"` y su foto, y las recomendaciones `"<script>alert(3)</script> y ventilar"`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Abrir el registro completado.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El registro muestra escapadas las observaciones, la observación del incumplimiento y las recomendaciones, y nunca la etiqueta `<script>`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar el check-out, la reserva, los usuarios, el área de prueba y los archivos temporales.
    - ===================

#### Notas:
>

### [AC3-006]
> **Firma Implementación:** `test_ac3_006_carga_doce_checkouts_con_fotos`

1. **Setup (Precondiciones):**
    - ===================
    - Archivos subidos en una carpeta temporal.
    - Área `"Decanatura"`, la solicitante `"Rosa Pérez"` y cuatro cuentas de apoyo.
    - 12 reservas confirmadas y sin check-out, una por cada bloque de los dos días hábiles anteriores.
    - 24 fotografías JPEG de 2000 × 1500 píxeles, dos por check-out, cada una con un color distinto en el centro.
    - 12 envíos completos, tres por cuenta de apoyo, cada uno con sus propias observaciones finales y foto final, y con un `"No"` en `"¿La sala está sin basura ni objetos personales?"` con su propia observación y foto.
    - Un cliente HTTP del servidor simulado por envío, con la sesión de su cuenta de apoyo.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar juntos los 12 check-outs.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Los 12 envíos redirigen con `302`; ninguno falla ni responde `500`.
    - Cada bloque queda con exactamente un check-out.
    - Cada check-out guarda las observaciones finales y la observación del incumplimiento que se enviaron para ese bloque.
    - La foto final guardada es la que se envió para ese bloque,
    - y la foto del incumplimiento también.
    - Cada envío termina en menos de `5` segundos, contando la espera.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de los 12 clientes HTTP.
    - Eliminar los check-outs, las reservas, los usuarios, el área de prueba y los archivos temporales.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Baja
7. **Observación QA (Comentario):**
    - Defecto real desde `f323eaa` hasta hoy (`485e6c5`): los envíos simultáneos esperan mientras otro reduce su foto, aunque sean de bloques distintos. Con 12 envíos juntos, la consulta más lenta pasa de 0,11 a 0,64 s y la Ejecución, de 0,41 a 2,63 s de CPU.
    - Causa: `checkout` (`src/uso/checkout/views.py`, línea 44) bloquea la única fila de `FormularioCheckout` y no la suelta hasta terminar. Dentro de ese bloqueo, `guardar_reporte` llama a `optimizar_foto_general` (`src/uso/checkout/services.py`, línea 50).
    - Corrección: leer el listado sin `select_for_update` en la línea 44. El bloqueo del bloque (línea 43) ya impide el doble registro, y el check-out guarda su propia copia del listado y su revisión. Reducir la foto sigue costando lo mismo.
    - Impacto: solo con varios envíos a la vez. Los 12 terminan en menos de los 5 segundos de ADR-G-40, pero en un equipo que puede ser más rápido que el servidor real.

#### Notas:
> Cada envío lleva dos fotos del tamaño de las de una cámara. Cada foto se reconoce por el color de su centro, que se conserva aunque el sistema la guarde con otro tamaño u otra calidad. El tiempo no incluye la subida por internet, que en la sala puede ser la parte más lenta.
>
> El máximo de `5` segundos lo fija ADR-G-40; ningún criterio lo pide.
>
> Usa el servidor simulado de `src/oev/tests/servidor_simulado.py`, que imita el servidor propio (una CPU y cuatro hilos) sin conectarse a él. Requiere PostgreSQL: con SQLite el caso se salta. Sirve para encontrar errores bajo carga, no para decir cuántas personas aguanta el servidor real.

### [AC4-001]
> **Firma Implementación:** `test_ac4_001_registro_asociado_al_bloque`

1. **Setup (Precondiciones):**
    - ===================
    - Archivos subidos en una carpeta temporal.
    - Cuenta de apoyo con sesión iniciada y una reserva confirmada del día hábil anterior con los bloques de las 08:10 y 09:40.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el check-out del bloque de las 08:10.
    - Abrir el registro desde ese bloque y la lista del día.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El registro queda ligado al bloque de las 08:10 de esa reserva y fecha, y el de las 09:40 no tiene check-out.
    - Al abrirlo desde el bloque se ve `"Check-out completado"`.
    - En la lista del día, el bloque de las 08:10 dice `"Completado"` y el de las 09:40 sigue pendiente.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar el check-out, la reserva, los usuarios, el área de prueba y los archivos temporales.
    - ===================

#### Notas:
> La lista del día es la vista de US-14: se abre en Ejecución porque el caso pide ver los dos bloques en ella.

### [AC4-002]
> **Firma Implementación:** `test_ac4_002_segundo_envio_para_el_mismo_bloque`

1. **Setup (Precondiciones):**
    - ===================
    - Archivos subidos en una carpeta temporal.
    - Dos cuentas de apoyo con sesión iniciada y una reserva confirmada del día hábil anterior.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - La primera cuenta envía el check-out.
    - Las dos cuentas lo vuelven a enviar: una con asistencia y otra con inasistencia.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Ambos reenvíos redirigen con `302` a la lista del día, sin cambios.
    - Queda un solo registro, el primero, con asistencia.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de ambos clientes HTTP.
    - Eliminar el check-out, la reserva, los usuarios, el área de prueba y los archivos temporales.
    - ===================

#### Notas:
>

### [AC4-003]
> **Firma Implementación:** `test_ac4_003_edicion_de_un_checkout_enviado`

1. **Setup (Precondiciones):**
    - ===================
    - Archivos subidos en una carpeta temporal.
    - Dos cuentas de apoyo con sesión iniciada y un check-out con asistencia recién registrado por la primera.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Abrir `/apoyo/checkout/<código>/editar/` como la otra cuenta y enviarle un cambio a inasistencia.
    - Abrir la edición como su autor y, con el reloj a los 10 minutos exactos del registro, enviar un cambio a inasistencia.
    - Con el reloj adelantado 10 minutos y 1 segundo desde el registro, enviar como su autor el check-out completo con asistencia.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La otra cuenta no puede abrir ni enviar la edición (`403 Forbidden`) y el registro no cambia.
    - El autor abre la edición (`200 OK`) y su cambio se acepta: el registro pasa a inasistencia y guarda quién y cuándo lo editó.
    - Pasados 10 minutos del registro, el envío del autor se rechaza (`403`) aunque lo editó a los 10 minutos, y el registro sigue como inasistencia.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de ambos clientes HTTP.
    - Eliminar el check-out, la reserva, los usuarios, el área de prueba y los archivos temporales.
    - ===================

#### Notas:
> Manda el sistema (ADR-G-30): el autor puede corregir el check-out durante los 10 minutos siguientes a su registro (ver docs/uso.md). El caso prueba los 10 minutos exactos, cuando todavía puede, y un segundo después. Que el registro no cambió con el intento de la otra cuenta se lee en Ejecución, antes de que su autor lo edite.

### [AC4-004]
> **Firma Implementación:** `test_ac4_004_conservacion_del_checklist_respondido`

1. **Setup (Precondiciones):**
    - ===================
    - Archivos subidos en una carpeta temporal.
    - Cuenta de apoyo con sesión iniciada y un check-out registrado con el listado vigente.
    - Un listado nuevo publicado después, con la pregunta `"¿Se apagó el aire acondicionado?"`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Abrir el registro completado.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El registro conserva el listado con que se respondió, sin la pregunta nueva.
    - Muestra las preguntas originales, como `"¿La sala está sin basura ni objetos personales?"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Restaurar el listado original y eliminar el check-out, la reserva, los usuarios, el área y los archivos temporales.
    - ===================

#### Notas:
>

### [AC4-005]
> **Firma Implementación:** `test_ac4_005_concurrencia_dos_envios_en_el_mismo_instante`

1. **Setup (Precondiciones):**
    - ===================
    - Archivos subidos en una carpeta temporal.
    - Área `"Decanatura"`, la solicitante `"Rosa Pérez"` y las cuentas de apoyo de Pedro y Paula, cada una con sesión iniciada en su propio cliente HTTP.
    - Cinco reservas confirmadas del día hábil anterior, una por ronda, cada una en un bloque distinto.
    - Para cada ronda, un envío de Pedro y otro de Paula, cada uno con sus propias observaciones finales y con un `"No"` en `"¿La sala está sin basura ni objetos personales?"` con su propia observación y una foto.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - En cada ronda, Pedro y Paula envían en el mismo instante el check-out del mismo bloque.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Ninguno de los envíos falla ni responde `500`.
    - Cada bloque queda con exactamente un check-out.
    - Las observaciones finales y la del incumplimiento son las de la persona que figura como autora, sin mezclarse con las de la otra.
    - Cada check-out tiene una sola foto del incumplimiento.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de ambos clientes HTTP.
    - Eliminar los check-outs, las reservas, los usuarios, el área de prueba y los archivos temporales.
    - ===================

#### Notas:
> AC4-002 reproduce el segundo envío en secuencia, cuando el primero ya terminó. Aquí los dos parten juntos, que es cuando ambos podrían ver el bloque sin check-out. El criterio no dice cuál de los dos queda: el caso acepta a cualquiera, siempre que el registro sea entero de esa persona.
>
> Son cinco rondas en bloques distintos, porque en una sola los envíos podrían no coincidir y el caso pasaría por azar. Un resultado que cambia entre repeticiones indica el defecto, no un error de la prueba.
>
> Usa el servidor simulado de `src/oev/tests/servidor_simulado.py`, que imita el servidor propio (una CPU y cuatro hilos) sin conectarse a él. Requiere PostgreSQL: con SQLite el caso se salta. Sirve para encontrar errores bajo carga, no para decir cuántas personas aguanta el servidor real.

### [AC5-001]
> **Firma Implementación:** `test_ac5_001_autor_y_fecha_del_envio`

1. **Setup (Precondiciones):**
    - ===================
    - Archivos subidos en una carpeta temporal.
    - Cuenta de apoyo con sesión iniciada y una reserva confirmada del día hábil anterior.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el check-out del bloque.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El registro queda a nombre de la cuenta de apoyo.
    - Con la fecha y hora del envío.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar el check-out, la reserva, los usuarios, el área de prueba y los archivos temporales.
    - ===================

#### Notas:
>

### [AC5-002]
> **Firma Implementación:** `test_ac5_002_autor_y_hora_no_falsificables`

1. **Setup (Precondiciones):**
    - ===================
    - Archivos subidos en una carpeta temporal.
    - Cuenta de apoyo con sesión iniciada, otra cuenta de apoyo y una reserva confirmada del día hábil anterior.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el check-out con `registrado_por=<otra cuenta>` y `registrado_en=2020-01-01T00:00`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El registro queda a nombre de la cuenta de la sesión.
    - Con la hora del servidor, no la enviada.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar el check-out, la reserva, los usuarios, el área de prueba y los archivos temporales.
    - ===================

#### Notas:
>

### [AC5-003]
> **Firma Implementación:** `test_ac5_003_autor_y_hora_visibles`

1. **Setup (Precondiciones):**
    - ===================
    - Archivos subidos en una carpeta temporal.
    - Dos cuentas de apoyo con sesión iniciada y un check-out registrado por `apoyo@uach.cl`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Abrir el registro como la otra cuenta de apoyo.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La ficha muestra `"Registrado"` = `"Por apoyo@uach.cl el <día> de <mes> a las <hh:mm>"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de ambos clientes HTTP.
    - Eliminar el check-out, la reserva, los usuarios, el área de prueba y los archivos temporales.
    - ===================

#### Notas:
>

### [AC6-001]
> **Firma Implementación:** `test_ac6_001_ausencia_registrada_como_inasistencia`

1. **Setup (Precondiciones):**
    - ===================
    - Cuenta de apoyo con sesión iniciada y una reserva confirmada del día hábil anterior de `"Rosa Pérez"`.
    - Rosa, con la sesión iniciada en otro cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el check-out con `asistencia=no`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Se muestra el aviso `"Inasistencia registrada. No se requiere revisión de la sala."`.
    - Con el plazo de 10 minutos para corregir el check-out ya vencido, leer las inasistencias de Rosa y su historial (`/solicitar/mis-solicitudes/?vista=anteriores`).
    - La reserva cuenta como inasistencia de Rosa.
    - En el historial de Rosa, la reserva dice `"Ausente (inasistencia)"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de los dos clientes HTTP.
    - Eliminar el check-out, la reserva, los usuarios y el área de prueba.
    - ===================

#### Notas:
> El envío sigue la redirección a la lista del día (US-14) para leer el aviso, que se muestra en la página siguiente. El texto del historial es el de ADR-G-21, que da uno a cada causa; los otros dos los prueba US-09 AC5-003.

### [AC6-002]
> **Firma Implementación:** `test_ac6_002_asistencia_sin_inasistencia`

1. **Setup (Precondiciones):**
    - ===================
    - Archivos subidos en una carpeta temporal.
    - Cuenta de apoyo con sesión iniciada y una reserva confirmada del día hábil anterior.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el check-out con asistencia y todo en orden.
    - Con el plazo de 10 minutos para corregirlo ya vencido, contar las inasistencias de Rosa.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El check-out queda con asistencia.
    - Rosa no tiene inasistencias.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar el check-out, la reserva, los usuarios, el área de prueba y los archivos temporales.
    - ===================

#### Notas:
> Las inasistencias se cuentan con el plazo de corrección vencido (ADR-G-05): apenas enviado el check-out, ninguna ausencia cuenta todavía y el caso no podría fallar.

### [AC6-003]
> **Firma Implementación:** `test_ac6_003_inasistencia_considerada_para_sancionar`

1. **Setup (Precondiciones):**
    - ===================
    - Cuenta de apoyo y administrador con sesión iniciada, y una reserva confirmada del día hábil anterior de `"Rosa Pérez"`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el check-out con `asistencia=no`.
    - Con el plazo de 10 minutos para corregirlo ya vencido, abrir la pestaña Sanciones `/configuracion/sanciones/` como administrador.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - En la fila de Rosa, la columna `"Inasistencias"` dice `1`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de ambos clientes HTTP.
    - Eliminar el check-out, la reserva, los usuarios y el área de prueba.
    - ===================

#### Notas:
> La pestaña Sanciones cuenta las inasistencias con `ArraySubquery`, que solo existe en PostgreSQL: con SQLite el test se detiene en el motor antes de su aserción.
>
> La pestaña Sanciones es de US-12 y se mide con el caso, porque el criterio es que la inasistencia cuente ahí: un cambio de esa pestaña cambia también las métricas de este caso. Si baja su salud sin cambios de US-15, corresponde un ajuste `sum` sobre la métrica afectada, con su motivo aquí.

### [AC6-004]
> **Firma Implementación:** `test_ac6_004_reserva_de_varios_bloques_con_ausencia`

1. **Setup (Precondiciones):**
    - ===================
    - Cuenta de apoyo con sesión iniciada y una reserva confirmada del día hábil anterior con los bloques de las 08:10 y 09:40.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Registrar la ausencia en el check-out de ambos bloques.
    - Con el plazo de 10 minutos para corregirlos ya vencido, contar las inasistencias de Rosa.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Se registran dos check-outs de inasistencia.
    - La reserva cuenta como una sola inasistencia.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar los check-outs, la reserva, los usuarios y el área de prueba.
    - ===================

#### Notas:
> La inasistencia se cuenta por reserva y no por bloque (ADR-G-05).

### [AC7-001]
> **Firma Implementación:** `test_ac7_001_pendiente_para_el_personal_de_apoyo`

1. **Setup (Precondiciones):**
    - ===================
    - Cuenta de apoyo con sesión iniciada y una reserva confirmada del día hábil anterior sin check-out.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/apoyo/?fecha=<día hábil anterior>`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El bloque aparece señalado con `"Hacer check-out"`, con el enlace a su check-out.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar la reserva, los usuarios y el área de prueba.
    - ===================

#### Notas:
> La vista de bloques del día es la de US-14 y se mide con el caso, porque el señalamiento del check-out pendiente se ve ahí: un cambio de esa vista cambia también las métricas de este caso. Si baja su salud sin cambios de US-15, corresponde un ajuste `sum` sobre la métrica afectada, con su motivo aquí.

### [AC7-002]
> **Firma Implementación:** `test_ac7_002_pendiente_para_el_administrador`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada y una reserva confirmada del día hábil anterior sin check-out.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a la vista de bloques del día hábil anterior y al historial de check-out.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El administrador ve el bloque de Rosa señalado como pendiente de check-out.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar la reserva, los usuarios y el área de prueba.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Alta
7. **Observación QA (Comentario):**
    - Defecto real desde `72ac1e6` hasta hoy (`485e6c5`): un bloque terminado sin check-out no queda señalado como pendiente para el administrador en ninguna de las 20 rutas probadas con una cuenta que solo tiene ese rol. `/apoyo/` lo lleva a `/apoyo/entrar/` y el historial de check-out solo lista los registrados. Desde `ed1621b`, Indicadores muestra la cobertura del check-out y las horas sin registro, pero no qué bloques son.
    - Causa: `bloques` (`src/uso/views.py`, línea 31) exige el rol de apoyo con `es_apoyo`, e `historial_checkout` (`src/uso/checkout/views.py`, línea 131) parte de los `Checkout` existentes.
    - Corrección: la que decida ADR-G-20: dar al administrador acceso a la vista de bloques de US-14, que ya muestra el pendiente (propuesta de QA), o mostrar los bloques terminados sin registro en una vista propia, por ejemplo el historial.
    - Impacto: quien administra no puede saber qué bloques quedaron sin constancia, salvo que tenga además el rol de apoyo.

#### Notas:
> La vista de bloques del día es la de US-14 y se mide con el caso, porque el señalamiento del check-out pendiente se ve ahí: un cambio de esa vista cambia también las métricas de este caso. Si baja su salud sin cambios de US-15, corresponde un ajuste `sum` sobre la métrica afectada, con su motivo aquí.
>
> Depende de ADR-G-20. Al cerrarlo, el caso busca el señalamiento en la vista elegida.
>
> Vigilar en producción (ADR-G-38): la aplicación todavía no cumple este caso. CI lo omite para no frenar la publicación; en local y en las mediciones se ejecuta y falla.

### [AC7-003]
> **Firma Implementación:** `test_ac7_003_fin_del_senalamiento_al_completar`

1. **Setup (Precondiciones):**
    - ===================
    - Archivos subidos en una carpeta temporal.
    - Cuenta de apoyo y administrador con sesión iniciada, y una reserva confirmada del día hábil anterior sin check-out.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el check-out del bloque.
    - Leer la vista del día como apoyo y el historial de check-out como administrador.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El personal de apoyo ya no ve `"Hacer check-out"`, sino `"Completado"`.
    - El administrador ve el check-out de Rosa en el historial.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de ambos clientes HTTP.
    - Eliminar el check-out, la reserva, los usuarios, el área de prueba y los archivos temporales.
    - ===================

#### Notas:
> La vista de bloques del día es la de US-14 y se mide con el caso, porque el señalamiento del check-out pendiente se ve ahí: un cambio de esa vista cambia también las métricas de este caso. Si baja su salud sin cambios de US-15, corresponde un ajuste `sum` sobre la métrica afectada, con su motivo aquí.

### [AC7-004]
> **Firma Implementación:** `test_ac7_004_bloques_que_no_requieren_checkout`

1. **Setup (Precondiciones):**
    - ===================
    - Cuenta de apoyo con sesión iniciada.
    - El día hábil anterior, una reserva cancelada (08:10) y otra no confirmada (09:40); y una confirmada en la primera fecha pedible.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Leer la vista del día hábil anterior y la de la primera fecha pedible.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Las tres filas aparecen y ninguna se señala con `"Hacer check-out"`: su check-out dice `"—"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las reservas, los usuarios y el área de prueba.
    - ===================

#### Notas:
> La vista de bloques del día es la de US-14 y se mide con el caso, porque el señalamiento del check-out pendiente se ve ahí: un cambio de esa vista cambia también las métricas de este caso. Si baja su salud sin cambios de US-15, corresponde un ajuste `sum` sobre la métrica afectada, con su motivo aquí.

### [AC8-001]
> **Firma Implementación:** `test_ac8_001_respuestas_conservadas_sin_conexion`

1. **Setup (Precondiciones):**
    - ===================
    - Cuenta de apoyo con sesión iniciada y una reserva confirmada del día hábil anterior.
    - El checklist de ese bloque abierto en el navegador.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Responder `"No"` en la primera pregunta, con su observación, y escribir las observaciones finales.
    - Cortar la conexión y, cuando vuelve, recargar la página.
    - Cerrar la pestaña y volver a abrir el checklist el mismo día.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Al recargar, la respuesta y las dos observaciones siguen en el formulario.
    - Al volver a abrir el checklist, también siguen.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar la reserva, los usuarios y el área de prueba.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Media
7. **Observación QA (Comentario):**
    - Defecto real desde `4712898` hasta hoy (`485e6c5`): lo escrito en el check-out se recupera al recargar la página, pero se pierde al cerrar la pestaña o el navegador. AC8 pide conservarlo hasta el fin del día.
    - Causa: `src/uso/static/uso/checkout/reporte.js` guarda la copia en `sessionStorage`, que dura lo mismo que la pestaña. La página lo anuncia así: «tus respuestas se conservan en esta pestaña» (`reporte.html`).
    - Corrección: guardar la copia en `localStorage` junto con el día, y descartar al abrir la página las de otro día. Cambiar también el texto de `reporte.html`. Hay que hacerlo junto con la corrección de AC8-003: en `localStorage`, una copia que no se borra queda en el equipo y no solo en la pestaña.
    - Impacto: si el celular cierra el navegador durante un corte, hay que llenar el checklist de nuevo. Es Media y no Alta porque el caso más común, recargar, funciona, y se puede enviar al volver la conexión (AC8-002).

#### Notas:
> La copia dura hasta el fin del día y no incluye las fotos (ADR-G-31): por eso el caso también cierra la pestaña. La prueba ejecuta el script de la página en un navegador mínimo (`navegador.py`, ADR-G-13), que distingue lo que se pierde al cerrar la pestaña de lo que queda en el equipo.
>
> Vigilar en producción (ADR-G-38): desde `1d16fb9`, `reporte.js` guarda lo escrito en `sessionStorage`: se recupera al recargar, pero se pierde al cerrar la pestaña. La página lo dice: «tus respuestas se conservan en esta pestaña».

### [AC8-002]
> **Firma Implementación:** `test_ac8_002_envio_al_recuperar_la_conexion`

1. **Setup (Precondiciones):**
    - ===================
    - Archivos subidos en una carpeta temporal.
    - Cuenta de apoyo con sesión iniciada y una reserva confirmada del día hábil anterior.
    - El checklist de ese bloque abierto en el navegador, y la conexión cortada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Completar el checklist sin conexión, con `"No"` y su observación en la primera pregunta.
    - Cuando vuelve la conexión, recargar la página, elegir las fotografías y enviarlo.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El check-out queda registrado una sola vez
    - con las respuestas
    - y las observaciones escritas sin conexión.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar el check-out, la reserva, los usuarios, el área de prueba y los archivos temporales.
    - ===================

#### Notas:
> Las fotos no se guardan en el navegador: se eligen al volver la conexión, antes de enviar (ADR-G-31). Que un segundo envío no duplique el registro lo prueba AC4-002 en el servidor.

### [AC8-003]
> **Firma Implementación:** `test_ac8_003_limpieza_de_la_copia_local`

1. **Setup (Precondiciones):**
    - ===================
    - Archivos subidos en una carpeta temporal.
    - Cuenta de apoyo con sesión iniciada y una reserva confirmada del día hábil anterior.
    - Una copia del checklist de ese bloque guardada en el navegador.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el check-out de ese bloque cuando vuelve la conexión.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El check-out queda registrado.
    - La copia ya no está en el navegador.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar el check-out, la reserva, los usuarios, el área de prueba y los archivos temporales.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Media
7. **Observación QA (Comentario):**
    - Defecto real desde `4712898` hasta hoy (`485e6c5`): lo escrito queda guardado en la pestaña después de registrar el check-out, hasta que se cierra. AC8 pide borrarlo al registrarse.
    - Causa: `reporte.js` no borra la copia al enviar, a propósito, porque sin señal el envío falla. Nada la borra después, cuando el servidor ya confirmó el registro.
    - Corrección: borrarla cuando una página muestre que el bloque ya tiene check-out. 1) Poner `data-checkout-hecho="<código>"` en la marca «Completado» de `uso/bloques.html` y en «Check-out completado» de `uso/checkout/reporte.html`. 2) Cargar `reporte.js` también en `uso/bloques.html`. 3) En `reporte.js`, quitar las claves `checkout:` de esos códigos. Es la misma corrección de US-16 AC8-004.
    - Impacto: en un equipo compartido, otra persona puede leer las observaciones con las herramientas del navegador si usa la misma pestaña. Es acotado: la página no las muestra y la copia no incluye fotos.

#### Notas:
> El navegador llega a la lista del día después de registrar el check-out. La prueba busca lo escrito en todo lo que quedó guardado, sin suponer dónde.
>
> Vigilar en producción (ADR-G-38): `reporte.js` no borra la copia al registrarse el check-out. Es a propósito, porque sin señal el envío falla, pero nada la borra después: queda en la pestaña hasta cerrarla.

### [AC8-004]
> **Firma Implementación:** `test_ac8_004_envio_diferido_de_un_bloque_registrado`

1. **Setup (Precondiciones):**
    - ===================
    - Archivos subidos en una carpeta temporal.
    - Cuenta de apoyo con sesión iniciada y una reserva confirmada del día hábil anterior.
    - Un check-out de ese bloque guardado en el navegador sin conexión, y otra cuenta de apoyo que registró el check-out del mismo bloque.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el check-out guardado al volver la conexión.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El navegador termina en la lista del día, sin el aviso de check-out registrado.
    - Queda un solo registro, el de la otra cuenta, sin las respuestas del envío diferido.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de ambos clientes HTTP.
    - Eliminar el check-out, la reserva, los usuarios, el área de prueba y los archivos temporales.
    - ===================

#### Notas:
> El servidor rechaza el segundo envío con la misma respuesta de siempre: vuelve a la lista del día, donde el bloque figura con su check-out hecho, y no dice que el envío se rechazó (ADR-G-31, opción 6). AC4-002 prueba la regla en el servidor con dos cuentas; este caso, el recorrido de quien completó el check-out sin conexión.
