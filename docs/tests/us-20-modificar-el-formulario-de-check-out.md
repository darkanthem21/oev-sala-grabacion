# Documentación de Pruebas: US-20: Modificar el formulario de check-out

## Historia de Usuario
> **Como** administrador,
<br>
> **Quiero** poder establecer y modificar el formulario de examinación de sala en check-out del personal de apoyo
<br>
> **Para** que se garantice que el personal de apoyo comprenda los requisitos (checklist) a revisar cuando finalice una sesión de grabación; y para que este checklist pueda actualizarse según se vaya adquiriendo nuevo material o nuevos equipos de grabación para la sala.

---

**Ruta Implementación:** `src/uso/tests/test_formulario_de_checkout.py`

## Criterios de Aceptación
- **AC1: Sección de gestión del formulario de check-out:** En el panel de configuración o administración (navegable), que exista una sección de gestión de check-out. Dentro de esa sección, el administrador debe poder crear un formulario (si no está establecido) o modificar el existente, añadiendo, editando o eliminando ítems de revisión; y guardar los cambios para que se reflejen.
  - **[001]:** Modificación del formulario vigente añadiendo, editando y eliminando ítems (confirmar el flujo principal en que el administrador guarda desde la sección de gestión de check-out un formulario con un ítem nuevo, un ítem con su texto cambiado y un ítem quitado, y el formulario vigente refleja exactamente esos cambios)
  - **[002]:** Sección de gestión de check-out en la navegación del panel de administración (verificar que el panel lleva a la sección por su navegación y que la sección muestra los ítems del formulario vigente para editarlos)
  - **[003]:** Creación del formulario cuando no hay uno establecido (asegurar que, sin un formulario guardado, el administrador puede abrir la sección, crear uno y guardarlo como formulario vigente)
  - **[004]:** Formulario sin ítems, con un ítem sin texto o con identificadores repetidos (impedir que se guarde un formulario incompleto o ambiguo aunque se eludan los controles del navegador, y que el formulario vigente cambie)
  - **[005]:** Gestión sin sesión o con una cuenta que no es administradora (impedir que alguien sin sesión, un personal de apoyo, un solicitante o un validador abra la sección o guarde cambios en el formulario)
  - **[006]:** Guardado sobre una versión del formulario que ya cambió (impedir que la edición de un administrador, abierta antes de que otro guardara, sobrescriba sin aviso los cambios del otro)
  - **[007]:** Guardado sin token CSRF (impedir que una página de terceros cambie el formulario en nombre del administrador)
- **AC2: Confirmación antes de guardar:** Al finalizar la edición del formulario, el sistema debe mostrar al administrador un pop-up que le pregunte si está seguro de querer guardar y realizar los cambios.
  - **[001]:** Pop-up de confirmación en la sección de gestión (confirmar el flujo principal en que la sección entrega un pop-up, oculto hasta guardar, que pregunta al administrador si está seguro de guardar y realizar los cambios, con una acción para confirmar y otra para seguir editando)
  - **[002]:** Botón de guardar sujeto a la confirmación (asegurar que el botón que guarda el formulario abre el pop-up en lugar de enviar los cambios directamente)
- **AC3: Versión vigente y campos obligatorios en el check-out:** Al momento en que un personal de apoyo inicie el proceso de check-out de la sala, el sistema debe exhibir la versión más actualizada del formulario; exigir que todos los campos obligatorios sean completados antes de permitir el envío del check-out.
  - **[001]:** Check-out con la versión recién guardada del formulario (confirmar el flujo principal en que el personal de apoyo, al iniciar el check-out, ve el ítem añadido y el texto editado por el administrador, y no ve el ítem eliminado)
  - **[002]:** Envío completo con el formulario modificado (garantizar que el check-out se acepta cuando se responden todos los ítems de la versión vigente, sin exigir el ítem eliminado)
  - **[003]:** Envío sin la respuesta del ítem añadido o sin la hora de salida (asegurar que el servidor rechaza el check-out si falta un campo obligatorio del formulario vigente, indicando cuál, y no registra nada)
  - **[004]:** Respuesta «No» en el ítem añadido sin observación ni foto (asegurar que los ítems que agrega el administrador exigen, como los demás, la observación y la foto de un incumplimiento antes de permitir el envío)
  - **[005]:** Envío armado con una versión anterior del formulario (impedir que se registre un check-out abierto antes de que el administrador guardara una versión nueva, que no responde a la versión vigente)
  - **[006]:** Ítem con código HTML (proteger el listado del check-out y su registro frente a un título de sección o un texto de ítem con código HTML o JavaScript, mostrándolos como texto)
- **AC4: Observaciones e imagen de integridad no modificables:** Como opciones no-modificables, el formulario incluirá una sección de observaciones, obligatoria y de al menos 10 caracteres; también deberá subirse una imagen que asegure la integridad de la sala. La inasistencia se registra sin imagen ni observaciones (ADR-G-28).
  - **[001]:** Observaciones e imagen guardadas con un formulario reducido (confirmar el flujo principal en que, aunque el administrador deje el formulario con un solo ítem, el check-out registra las observaciones y la imagen de la sala)
  - **[002]:** Sección de observaciones y campo de imagen en un formulario reducido (verificar que el check-out ofrece, rotulados, el campo de observaciones y el de la imagen de la sala, aunque no sean ítems del formulario del administrador)
  - **[003]:** Envío sin la imagen de la sala (asegurar que el check-out no se registra sin la imagen que asegura la integridad de la sala, aunque el formulario del administrador no la incluya)
  - **[004]:** Ítem con el identificador de la foto final (impedir que un ítem publicado por el administrador reemplace el campo de la imagen de la sala y permita registrar el check-out sin ella)
- **AC5: Asistencia en todo check-out:** Independientemente de los cambios realizados por el administrador al formulario, cada check-out integrará también la asistencia/ausencia de los solicitantes.
  - **[001]:** Asistencia registrada con un formulario sin ítems de asistencia (confirmar el flujo principal en que el check-out guarda que el solicitante asistió aunque el administrador haya dejado el formulario sin ningún ítem de asistencia)
  - **[002]:** Ausencia registrada con un formulario sin ítems de asistencia (verificar que la ausencia del solicitante queda registrada en el check-out aunque el formulario haya cambiado)
  - **[003]:** Envío sin indicar la asistencia (asegurar que, con un formulario sin ítems de asistencia, el servidor no registra un check-out que no indica si el solicitante asistió)

---

## Casos de Prueba

### [AC1-001]
> **Firma Implementación:** `test_ac1_001_modificar_formulario_vigente`

1. **Setup (Precondiciones):**
    - ===================
    - Un administrador con la sesión iniciada en un cliente HTTP.
    - Un formulario vigente con la sección `"Revisión de la sala"` y los ítems `"¿La sala está sin basura ni objetos personales?"`, `"¿Los micrófonos quedaron guardados?"` y `"¿La consola quedó apagada?"`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Guardar desde `/configuracion/checkout/` el formulario con `"¿La sala está sin basura ni objetos personales?"` sin cambios, `"¿Los micrófonos quedaron guardados?"` cambiado a `"¿Los micrófonos y sus cables quedaron guardados?"`, sin `"¿La consola quedó apagada?"` y con el ítem nuevo `"¿La cámara nueva quedó en su estuche?"`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta redirige a la sección de gestión de check-out.
    - El formulario vigente tiene exactamente los ítems `"¿La sala está sin basura ni objetos personales?"`, `"¿Los micrófonos y sus cables quedaron guardados?"` y `"¿La cámara nueva quedó en su estuche?"`, en ese orden.
    - Ya no tiene `"¿Los micrófonos quedaron guardados?"` ni `"¿La consola quedó apagada?"`.
    - El formulario vigente registra al administrador que lo guardó.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Restaurar el formulario original y eliminar el usuario de prueba.
    - ===================

#### Notas:
> Añadir, editar y eliminar se prueban en un solo guardado porque el criterio los nombra como una sola modificación que se guarda; cada cambio tiene su propia aserción para que el fallo diga cuál no se reflejó.

### [AC1-002]
> **Firma Implementación:** `test_ac1_002_seccion_en_la_navegacion_del_panel`

1. **Setup (Precondiciones):**
    - ===================
    - Un administrador con la sesión iniciada en un cliente HTTP.
    - Un formulario vigente con la sección `"Revisión de la sala"` y los ítems `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
    - El administrador abrió el panel de administración en `/configuracion/` y localizó el enlace `"Check-out"` de su navegación.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Seguir el enlace `"Check-out"` de la navegación del panel.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La navegación del panel tiene un enlace `"Check-out"` a `/configuracion/checkout/`.
    - La sección responde `200 OK`.
    - La sección entrega en el campo `secciones` del editor la sección `"Revisión de la sala"`
    - con los ítems `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Restaurar el formulario original y eliminar el usuario de prueba.
    - ===================

#### Notas:
> El criterio pide una sección «navegable»: el caso llega a ella por el enlace del panel y no por la dirección escrita a mano. El editor lo dibuja el navegador (ADR-G-13): el caso comprueba los datos del formulario vigente que entrega el servidor.

### [AC1-003]
> **Firma Implementación:** `test_ac1_003_crear_formulario_sin_uno_establecido`

1. **Setup (Precondiciones):**
    - ===================
    - Un administrador con la sesión iniciada en un cliente HTTP.
    - Ningún formulario de check-out guardado.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Abrir `/configuracion/checkout/`.
    - Guardar un formulario con la sección `"Revisión de la sala"` y el único ítem `"¿La cámara nueva quedó en su estuche?"`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La sección responde `200 OK`.
    - El guardado redirige a la sección de gestión de check-out.
    - Hay un formulario vigente guardado, con la sección `"Revisión de la sala"` y el único ítem `"¿La cámara nueva quedó en su estuche?"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Restaurar el formulario original y eliminar el usuario de prueba.
    - ===================

#### Notas:
> «Si no está establecido» se lee como un sistema sin formulario guardado. Según `docs/uso.md`, el sistema trae un listado por defecto; el caso comprueba que, sin nada guardado, la sección se abre y el primer guardado deja un formulario vigente.

### [AC1-004]
> **Firma Implementación:** `test_ac1_004_formulario_incompleto`

1. **Setup (Precondiciones):**
    - ===================
    - Un administrador con la sesión iniciada en un cliente HTTP.
    - Un formulario vigente con la sección `"Revisión de la sala"` y los ítems `"¿La sala está sin basura ni objetos personales?"`, `"¿Los micrófonos quedaron guardados?"` y `"¿La consola quedó apagada?"`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Guardar desde `/configuracion/checkout/` un formulario con la sección `"Revisión de la sala"` sin ningún ítem.
    - Guardar un formulario con la sección `"Revisión de la sala"` y un único ítem con el texto vacío.
    - Guardar un formulario con la sección `"Revisión de la sala"` y un único ítem con el texto `"   "`, solo espacios.
    - Guardar un formulario con dos ítems que comparten el mismo identificador.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El primer guardado no redirige: responde `200 OK` con el error `"Cada sección debe tener entre 1 y 30 preguntas."`.
    - El segundo guardado no redirige: responde `200 OK` con el error `"Completa los títulos y preguntas (máximo 500 caracteres)."`.
    - El tercer guardado no redirige: responde `200 OK` con el error `"Completa los títulos y preguntas (máximo 500 caracteres)."`.
    - El cuarto guardado no redirige: responde `200 OK` con el error `"Las secciones y preguntas deben tener identificadores únicos válidos."`.
    - El formulario vigente sigue con los ítems `"¿La sala está sin basura ni objetos personales?"`, `"¿Los micrófonos quedaron guardados?"` y `"¿La consola quedó apagada?"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Restaurar el formulario original y eliminar el usuario de prueba.
    - ===================

#### Notas:
> El caso no exige ítems mínimos de contenido: el listado es responsabilidad del administrador (ADR-G-15). Solo rechaza un formulario que el personal de apoyo no podría responder.

### [AC1-005]
> **Firma Implementación:** `test_ac1_005_gestion_sin_rol_administrador`

1. **Setup (Precondiciones):**
    - ===================
    - Un cliente HTTP sin sesión.
    - Un personal de apoyo con la sesión iniciada en otro cliente HTTP.
    - Un solicitante con la sesión iniciada en un tercer cliente HTTP.
    - Un validador con la sesión iniciada en un cuarto cliente HTTP.
    - Un formulario vigente con la sección `"Revisión de la sala"` y los ítems `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Abrir `/configuracion/checkout/` con cada uno de los cuatro clientes.
    - Guardar desde cada uno de los cuatro clientes un formulario con el único ítem `"¿La cámara nueva quedó en su estuche?"`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Sin sesión, las dos peticiones redirigen al ingreso de la administración `/configuracion/entrar/`.
    - Con el personal de apoyo, el solicitante y el validador, ninguna de las peticiones muestra la sección ni guarda el formulario.
    - El formulario vigente sigue con los ítems `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de los cuatro clientes HTTP.
    - Restaurar el formulario original y eliminar los usuarios de prueba.
    - ===================

#### Notas:
> El personal de apoyo es quien responde el formulario: es la cuenta con más motivo para intentar cambiarlo.

### [AC1-006]
> **Firma Implementación:** `test_ac1_006_guardado_sobre_version_que_cambio`

1. **Setup (Precondiciones):**
    - ===================
    - Dos administradores con la sesión iniciada, cada uno en su cliente HTTP.
    - Un formulario vigente con la sección `"Revisión de la sala"` y los ítems `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
    - Los dos administradores abrieron `/configuracion/checkout/` con esa versión.
    - El primer administrador guardó después el formulario con el ítem nuevo `"¿La cámara nueva quedó en su estuche?"`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - El segundo administrador guarda, con la versión que abrió, el formulario con el ítem nuevo `"¿Se apagó el aire acondicionado?"`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El guardado del segundo administrador no redirige: responde `200 OK` con el aviso `"Otro administrador modificó el listado. Recarga antes de publicar tus cambios."`.
    - El formulario vigente conserva `"¿La cámara nueva quedó en su estuche?"`
    - y no tiene `"¿Se apagó el aire acondicionado?"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de los dos clientes HTTP.
    - Restaurar el formulario original y eliminar los usuarios de prueba.
    - ===================

#### Notas:
> «Guardar los cambios para que se reflejen» se lee también para el otro administrador: sus cambios no se pierden sin aviso. Las dos ediciones son secuenciales, no simultáneas (ADR-G-12).

### [AC1-007]
> **Firma Implementación:** `test_ac1_007_guardado_sin_token_csrf`

1. **Setup (Precondiciones):**
    - ===================
    - Un administrador con la sesión iniciada en un cliente HTTP que exige el token CSRF.
    - Un formulario vigente con la sección `"Revisión de la sala"` y los ítems `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Guardar sin token CSRF, desde `/configuracion/checkout/`, un formulario con el único ítem `"¿La cámara nueva quedó en su estuche?"`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `403 Forbidden`.
    - El formulario vigente sigue con los ítems `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Restaurar el formulario original y eliminar el usuario de prueba.
    - ===================
8. **Etiquetas:**
    - sin_db

#### Notas:
> El cliente de pruebas de Django no revisa el token salvo que se le pida: por eso el Setup lo exige.

### [AC2-001]
> **Firma Implementación:** `test_ac2_001_popup_de_confirmacion`

1. **Setup (Precondiciones):**
    - ===================
    - Un administrador con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Abrir `/configuracion/checkout/` y leer su HTML.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La página tiene un pop-up con rol `alertdialog`
    - que está oculto al abrir la página (sin el atributo `open`).
    - El pop-up pregunta `"¿Estás seguro de que deseas guardar y publicar los cambios del formulario de check-out?"`.
    - Tiene un botón `"Guardar y publicar"` para confirmar
    - y un botón `"Seguir editando"` para volver sin guardar.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar el usuario de prueba.
    - ===================

#### Notas:
> Mostrar y cerrar el pop-up lo hace el navegador (ADR-G-13): el caso comprueba el pop-up que entrega el servidor. Los textos de los botones salen de `docs/uso.md`; el criterio no los fija.

### [AC2-002]
> **Firma Implementación:** `test_ac2_002_guardar_sujeto_a_la_confirmacion`

1. **Setup (Precondiciones):**
    - ===================
    - Un administrador con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Abrir `/configuracion/checkout/` y leer su HTML.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Existe el botón `"Publicar listado"` (`id="publicar-listado"`) en el formulario de guardado `editor-checkout`.
    - La página carga el script `uso/checkout/editor.js`.
    - El script detiene el envío del formulario (`preventDefault`) y abre el pop-up `confirmar-publicacion` (`showModal`).
    - El botón `"Guardar y publicar"` del pop-up envía el formulario con `"Publicar listado"` (`requestSubmit`).
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar el usuario de prueba.
    - ===================

#### Notas:
> Que el envío espere la confirmación lo hace el navegador (ADR-G-13): el caso comprueba el vínculo entre el botón, el pop-up y el script que entrega el servidor, no el clic.

### [AC3-001]
> **Firma Implementación:** `test_ac3_001_checkout_con_version_recien_guardada`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Un personal de apoyo con la sesión iniciada en un cliente HTTP.
    - Una reserva confirmada del martes 2027-03-09, de 08:10 a 09:40, sin check-out.
    - Un formulario anterior con los ítems `"¿La sala está sin basura ni objetos personales?"`, `"¿Los micrófonos quedaron guardados?"` y `"¿La consola quedó apagada?"`.
    - Un formulario vigente guardado después por el administrador con `"¿La sala está sin basura ni objetos personales?"`, `"¿Los micrófonos y sus cables quedaron guardados?"` y `"¿La cámara nueva quedó en su estuche?"`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Abrir el check-out del bloque en `/apoyo/checkout/{codigo}/`.
    - Indicar que el solicitante asistió y continuar al listado (`asistencia=si`, `accion=asistencia`).
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El listado responde `200 OK`.
    - Muestra los ítems `"¿La sala está sin basura ni objetos personales?"`, `"¿Los micrófonos y sus cables quedaron guardados?"` y `"¿La cámara nueva quedó en su estuche?"`.
    - No muestra `"¿Los micrófonos quedaron guardados?"` ni `"¿La consola quedó apagada?"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Restaurar el reloj.
    - Restaurar el formulario original y eliminar la reserva, los usuarios y el área de prueba.
    - ===================

#### Notas:
> El formulario vigente se guarda en el Setup, antes de abrir el check-out: el criterio habla de la versión que se exhibe al iniciar el proceso. El cambio de versión con el check-out ya abierto es AC3-005.

### [AC3-002]
> **Firma Implementación:** `test_ac3_002_envio_completo_con_formulario_modificado`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Archivos subidos en una carpeta temporal.
    - Un personal de apoyo con la sesión iniciada en un cliente HTTP.
    - Una reserva confirmada del martes 2027-03-09, de 08:10 a 09:40, sin check-out.
    - Un formulario anterior con los ítems `"¿La sala está sin basura ni objetos personales?"`, `"¿Los micrófonos quedaron guardados?"` y `"¿La consola quedó apagada?"`.
    - Un formulario vigente guardado después por el administrador con `"¿La sala está sin basura ni objetos personales?"`, `"¿Los micrófonos y sus cables quedaron guardados?"` y `"¿La cámara nueva quedó en su estuche?"`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el check-out con asistencia, `"si"` en los tres ítems vigentes, la hora de salida, las observaciones finales y la foto final, sin respuesta para `"¿La consola quedó apagada?"`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Vuelve a los bloques con el aviso `"Check-out registrado con sus respuestas y evidencias."`.
    - Queda un check-out del bloque con una respuesta por cada ítem vigente
    - y ninguna para `"¿La consola quedó apagada?"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Restaurar el reloj.
    - Restaurar el formulario original y eliminar el check-out, la reserva, los usuarios, el área y los archivos temporales.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Baja
7. **Observación QA (Comentario):**
    - Defecto real desde `72ac1e6` hasta hoy (`485e6c5`): un envío completo hace una consulta más por cada ítem: 14 con 1 ítem, 16 con 3, 22 con 9 y 33 con 20. Este caso pasó de 19 a 23 consultas.
    - Causa: `guardar_reporte` (`src/uso/checkout/services.py`, línea 57) hace un `RespuestaCheckout.objects.create` por pregunta.
    - Corrección: la de la Observación QA de US-15 AC2-001, `bulk_create`. Se corrige una sola vez.
    - Impacto: solo de rendimiento, y bajo: el listado tiene pocas preguntas y cada bloque se envía una vez.

#### Notas:
> El aviso de éxito es el que verifica US-15 AC2-001. Aquí el envío responde a la versión modificada.

### [AC3-003]
> **Firma Implementación:** `test_ac3_003_envio_sin_campo_obligatorio`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Archivos subidos en una carpeta temporal.
    - Un personal de apoyo con la sesión iniciada en un cliente HTTP.
    - Una reserva confirmada del martes 2027-03-09, de 08:10 a 09:40, sin check-out.
    - Un formulario vigente guardado por el administrador con `"¿La sala está sin basura ni objetos personales?"` y el ítem añadido `"¿La cámara nueva quedó en su estuche?"`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el check-out completo salvo la respuesta de `"¿La cámara nueva quedó en su estuche?"`.
    - Enviarlo de nuevo completo salvo la hora de salida.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Los dos envíos responden `200 OK` con el aviso `"Revisa los campos indicados. Si adjuntaste fotos, vuelve a seleccionarlas antes de enviar."`.
    - En el primero, `"¿La cámara nueva quedó en su estuche?"` muestra el error `"Este campo es obligatorio."`.
    - En el segundo, la hora de salida (`hora_salida`) muestra el error `"Este campo es obligatorio."`.
    - No se registra el check-out.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Restaurar el reloj.
    - Restaurar el formulario original y eliminar la reserva, los usuarios, el área y los archivos temporales.
    - ===================

#### Notas:
> Los ítems del listado inicial sin responder los prueba US-15 AC2-002. Aquí falta el ítem que añadió el administrador. El aviso y el error son los de US-15 AC2-002.

### [AC3-004]
> **Firma Implementación:** `test_ac3_004_no_en_item_anadido_sin_evidencia`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Archivos subidos en una carpeta temporal.
    - Un personal de apoyo con la sesión iniciada en un cliente HTTP.
    - Una reserva confirmada del martes 2027-03-09, de 08:10 a 09:40, sin check-out.
    - Un formulario vigente guardado por el administrador con `"¿La sala está sin basura ni objetos personales?"` y el ítem añadido `"¿La cámara nueva quedó en su estuche?"`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el check-out completo con `"no"` en `"¿La cámara nueva quedó en su estuche?"`, sin su observación ni su foto.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Responde `200 OK` con el aviso `"Revisa los campos indicados. Si adjuntaste fotos, vuelve a seleccionarlas antes de enviar."`.
    - El ítem añadido muestra en su observación el error `"Describe el incumplimiento con al menos 10 caracteres."`
    - y en su foto el error `"Adjunta una foto de integridad para esta respuesta No."`.
    - No se registra el check-out.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Restaurar el reloj.
    - Restaurar el formulario original y eliminar la reserva, los usuarios, el área y los archivos temporales.
    - ===================

#### Notas:
> La observación y la foto de un «No» son campos obligatorios que dependen de la respuesta. `docs/uso.md` dice que la regla «también se aplica a las preguntas nuevas»; US-15 AC2-005 la prueba con el listado inicial.

### [AC3-005]
> **Firma Implementación:** `test_ac3_005_envio_con_version_anterior`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Archivos subidos en una carpeta temporal.
    - Un personal de apoyo con la sesión iniciada en un cliente HTTP.
    - Una reserva confirmada del martes 2027-03-09, de 08:10 a 09:40, sin check-out.
    - Un formulario vigente con los ítems `"¿La sala está sin basura ni objetos personales?"` y `"¿Los micrófonos quedaron guardados?"`.
    - El personal de apoyo abrió el check-out del bloque con esa versión.
    - El administrador guardó después una versión con el ítem añadido `"¿La cámara nueva quedó en su estuche?"`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el check-out completo con las respuestas y la versión del formulario que se abrió.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta no redirige a los bloques: responde `200 OK` con el aviso `"El listado cambió mientras respondías. Recarga la página para revisar la versión vigente."`.
    - No se registra el check-out.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Restaurar el reloj.
    - Restaurar el formulario original y eliminar la reserva, los usuarios, el área y los archivos temporales.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Baja
7. **Observación QA (Comentario):**
    - Defecto real hasta hoy (`485e6c5`): después del aviso de cambio de listado, la página ya muestra el ítem nuevo como si se pudiera completar ahí, pero cada reenvío, aunque esté completo, recibe el mismo rechazo. El rechazo de la versión anterior, que es lo que prueba este caso, es correcto y existe desde `0036d3b`; el reenvío se probó en `de79529`.
    - Causa: `checkout` (`src/uso/checkout/views.py`) arma la página del error con los ítems de la versión vigente, pero el campo oculto `revision` conserva el valor enviado, y `CheckoutForm.clean` (`src/uso/checkout/forms.py`, línea 109) lo vuelve a comparar con la vigente.
    - Corrección: junto al aviso, agregar en `reporte.html` un enlace que abra de nuevo el check-out con la versión vigente, y en este caso, una comprobación de que se puede continuar. No conviene actualizar la revisión en silencio: el personal de apoyo podría enviar sin notar qué cambió.
    - Impacto: no se pierde ni se registra nada incorrecto, pero quien no sigue el texto del aviso puede reenviar varias veces sin resultado y tiene que volver a subir las fotos. Desde `4712898`, lo escrito después del aviso se recupera al abrir de nuevo el check-out. Solo ocurre si el listado cambia con un check-out abierto.

#### Notas:
> US-15 AC2-004 prueba respuestas manipuladas. Aquí el envío es legítimo, pero el formulario cambió entre abrirlo y enviarlo: registrarlo dejaría sin responder el ítem que el administrador acaba de añadir.

### [AC3-006]
> **Firma Implementación:** `test_ac3_006_item_con_codigo_html`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Archivos subidos en una carpeta temporal.
    - Un personal de apoyo con la sesión iniciada en un cliente HTTP.
    - Una reserva confirmada del martes 2027-03-09, de 08:10 a 09:40, sin check-out.
    - Un formulario vigente guardado por el administrador con la sección `"<script>alert('x')</script>Sala"` y el único ítem `"<script>alert('x')</script>¿Se apagó la luz?"`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Abrir el check-out del bloque e indicar que el solicitante asistió para ver el listado.
    - Enviar el check-out completo con `"si"` en el ítem y abrir su registro.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Ni el listado ni el registro contienen la etiqueta `<script>alert('x')</script>` sin escapar.
    - Los dos muestran escapados el título de la sección y el texto del ítem.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Restaurar el reloj.
    - Restaurar el formulario original y eliminar el check-out, la reserva, los usuarios, el área y los archivos temporales.
    - ===================

#### Notas:
> El texto lo escribe el administrador, pero lo lee todo el personal de apoyo: un ítem con código no debe ejecutarse en su navegador.

### [AC4-001]
> **Firma Implementación:** `test_ac4_001_observaciones_e_imagen_con_formulario_reducido`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Archivos subidos en una carpeta temporal.
    - Un personal de apoyo con la sesión iniciada en un cliente HTTP.
    - Una reserva confirmada del martes 2027-03-09, de 08:10 a 09:40, sin check-out.
    - Un formulario vigente guardado por el administrador con el único ítem `"¿La cámara nueva quedó en su estuche?"`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el check-out con asistencia, `"si"` en el ítem, la hora de salida, las observaciones `"La sala quedó ordenada y sin novedades."` y una foto de la sala.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Queda un check-out del bloque.
    - El check-out guarda las observaciones `"La sala quedó ordenada y sin novedades."`.
    - El check-out guarda la foto de la sala.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Restaurar el reloj.
    - Restaurar el formulario original y eliminar el check-out, la reserva, los usuarios, el área y los archivos temporales.
    - ===================

#### Notas:
> «No modificables» se prueba con el formulario más pequeño que el administrador puede guardar: un solo ítem, sin observaciones ni imagen entre sus ítems.

### [AC4-002]
> **Firma Implementación:** `test_ac4_002_campos_fijos_con_formulario_reducido`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Un personal de apoyo con la sesión iniciada en un cliente HTTP.
    - Una reserva confirmada del martes 2027-03-09, de 08:10 a 09:40, sin check-out.
    - Un formulario vigente guardado por el administrador con el único ítem `"¿La cámara nueva quedó en su estuche?"`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Abrir el check-out del bloque e indicar que el solicitante asistió para ver el listado.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Existe un `<label for>` con el texto `"Observaciones finales:"`
    - vinculado a un `<textarea>` cuyo `id` coincide.
    - Existe un `<label for>` con el texto `"Fotografía final del estado de la sala:"`
    - vinculado a un `<input type="file">` cuyo `id` coincide
    - que acepta `image/jpeg,image/png,image/webp`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Restaurar el reloj.
    - Restaurar el formulario original y eliminar la reserva, los usuarios y el área de prueba.
    - ===================

#### Notas:
> El criterio no fija los rótulos de los campos.

### [AC4-003]
> **Firma Implementación:** `test_ac4_003_envio_sin_imagen_de_la_sala`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Un personal de apoyo con la sesión iniciada en un cliente HTTP.
    - Una reserva confirmada del martes 2027-03-09, de 08:10 a 09:40, sin check-out.
    - Un formulario vigente guardado por el administrador con el único ítem `"¿La cámara nueva quedó en su estuche?"`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el check-out con asistencia, `"si"` en el ítem, la hora de salida y las observaciones, sin la foto de la sala.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Responde `200 OK` con el aviso `"Revisa los campos indicados. Si adjuntaste fotos, vuelve a seleccionarlas antes de enviar."`.
    - La foto de la sala (`foto_final`) muestra el error `"Este campo es obligatorio."`.
    - No se registra el check-out.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Restaurar el reloj.
    - Restaurar el formulario original y eliminar la reserva, los usuarios y el área de prueba.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Media
7. **Observación QA (Comentario):**
    - Defecto real desde `72ac1e6` hasta hoy (`485e6c5`): si el listado publicado tiene un ítem con el identificador `final`, el check-out se registra sin la imagen de la sala, que AC4 define como no modificable por el administrador. La página muestra dos campos de foto con el mismo nombre y ninguno es obligatorio. Este caso pasa, porque usa otro identificador; lo detecta AC4-004.
    - Causa: en `src/uso/checkout/forms.py`, `CheckoutForm` define `foto_final` como obligatorio (línea 76) y después crea un campo `foto_<id>` por ítem (línea 92). Con el identificador `final`, el segundo reemplaza al primero, e `identificador` (líneas 32 a 36) lo acepta.
    - Corrección: rechazar `final` en `identificador`, con el mismo error de los identificadores no válidos. Como alternativa, dar a las fotos de los ítems un prefijo que no pueda coincidir con un campo fijo. Si ya hubiera un listado publicado con ese identificador, habría que cambiarlo.
    - Impacto: el editor visual genera identificadores `id_…`, así que no ocurre en el uso normal: hace falta escribirlo a mano en el editor JSON o en un envío manipulado por un administrador. Cuando ocurre, todos los check-outs de ese listado se pueden registrar sin la imagen y nadie recibe un aviso.

#### Notas:
> «Deberá subirse una imagen» se aplica al formulario, que se presenta cuando el solicitante asistió. Una inasistencia se registra sin formulario ni foto (ADR-G-28), como prueba AC5-002. El mínimo de 10 caracteres de las observaciones lo prueba US-15 AC3-001.

### [AC4-004]
> **Firma Implementación:** `test_ac4_004_item_con_identificador_de_la_foto_final`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Archivos subidos en una carpeta temporal.
    - Un personal de apoyo con la sesión iniciada en un cliente HTTP.
    - Una reserva confirmada del martes 2027-03-09, de 08:10 a 09:40, sin check-out.
    - Un formulario vigente con el ítem `"¿La cámara nueva quedó en su estuche?"` (identificador `camara`).
    - El administrador envió después desde `/configuracion/checkout/` un formulario con el ítem `"¿Se apagó la luz?"` e identificador `final`.
    - El personal de apoyo abrió el check-out del bloque.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el check-out con asistencia, `"si"` en los ítems, la hora de salida y las observaciones, sin la foto de la sala.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Responde `200 OK`.
    - La foto de la sala (`foto_final`) muestra el error `"Este campo es obligatorio."`.
    - No se registra el check-out.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de los dos clientes HTTP.
    - Restaurar el reloj.
    - Restaurar el formulario original y eliminar el check-out, si se registró, la reserva, los usuarios, el área y los archivos temporales.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Media
7. **Observación QA (Comentario):**
    - Defecto real desde `72ac1e6` hasta hoy (`485e6c5`): con un ítem de identificador `final` en el listado publicado, el check-out se registra sin la imagen de la sala.
    - Causa: la de AC4-003: en `src/uso/checkout/forms.py`, el campo del ítem `final` (línea 92) reemplaza al campo obligatorio `foto_final` (línea 76).
    - Corrección: la de AC4-003: rechazar `final` como identificador de un ítem, o dar a sus fotos un prefijo que no coincida con un campo fijo.
    - Impacto: el de AC4-003: hace falta escribir el identificador a mano en el editor JSON, pero después todos los check-outs de ese listado se pueden registrar sin la imagen.

#### Notas:
> Falla hasta que se corrija el defecto de la Observación QA de AC4-003. El caso no comprueba si el editor aceptó el ítem `final`: así no depende de cuál de las dos correcciones se elija.
>
> Vigilar en producción (ADR-G-38): la aplicación todavía no cumple este caso. CI lo omite para no frenar la publicación; en local y en las mediciones se ejecuta y falla.

### [AC5-001]
> **Firma Implementación:** `test_ac5_001_asistencia_con_formulario_sin_items_de_asistencia`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Archivos subidos en una carpeta temporal.
    - Un personal de apoyo con la sesión iniciada en un cliente HTTP.
    - Una reserva confirmada del martes 2027-03-09, de 08:10 a 09:40, sin check-out.
    - Un formulario vigente guardado por el administrador con el único ítem `"¿La cámara nueva quedó en su estuche?"`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el check-out con `"Sí, asistió"`, `"si"` en el ítem, la hora de salida, las observaciones finales y la foto final.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Queda un check-out del bloque
    - que registra que el solicitante asistió.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Restaurar el reloj.
    - Restaurar el formulario original y eliminar el check-out, la reserva, los usuarios, el área y los archivos temporales.
    - ===================

#### Notas:
> El formulario del administrador no tiene ningún ítem sobre asistencia: así se prueba «independientemente de los cambios».

### [AC5-002]
> **Firma Implementación:** `test_ac5_002_ausencia_con_formulario_sin_items_de_asistencia`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Un personal de apoyo con la sesión iniciada en un cliente HTTP.
    - Una reserva confirmada del martes 2027-03-09, de 08:10 a 09:40, sin check-out.
    - Un formulario vigente guardado por el administrador con el único ítem `"¿La cámara nueva quedó en su estuche?"`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Registrar la inasistencia del bloque con `"No, no asistió"` (`asistencia=no`).
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Vuelve a los bloques.
    - Queda un check-out del bloque
    - que registra que el solicitante no asistió.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Restaurar el reloj.
    - Restaurar el formulario original y eliminar el check-out, la reserva, los usuarios y el área de prueba.
    - ===================

#### Notas:
> La inasistencia se registra sin responder el formulario (`docs/uso.md`). Si cuenta o no para las sanciones es ADR-G-05, fuera de este criterio.

### [AC5-003]
> **Firma Implementación:** `test_ac5_003_envio_sin_indicar_asistencia`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Archivos subidos en una carpeta temporal.
    - Un personal de apoyo con la sesión iniciada en un cliente HTTP.
    - Una reserva confirmada del martes 2027-03-09, de 08:10 a 09:40, sin check-out.
    - Un formulario vigente guardado por el administrador con el único ítem `"¿La cámara nueva quedó en su estuche?"`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el check-out con `"si"` en el ítem, la hora de salida, las observaciones finales y la foto final, sin indicar la asistencia.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta no redirige a los bloques.
    - No se registra el check-out.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Restaurar el reloj.
    - Restaurar el formulario original y eliminar la reserva, los usuarios, el área y los archivos temporales.
    - ===================

#### Notas:
> US-15 AC2-003 prueba lo mismo con el listado inicial. Aquí el formulario del administrador no tiene ningún ítem de asistencia que la pida.
