# Documentación de Pruebas: US-03: Notificación para confirmar la reserva solicitada

## Historia de Usuario
> **Como** usuario solicitante con una reserva aprobada,
<br>
> **Quiero** recibir una notificación dos días antes de la fecha programada con la opción de confirmar mi asistencia o cancelar la reserva,
<br>
> **Para** tener un recordatorio de mi compromiso y poder liberar el espacio si ya no voy a utilizar la sala.

---

**Ruta Implementación:** `src/solicitudes/tests/test_confirmacion_de_reserva.py`

## Criterios de Aceptación
- **AC1: Identificación diaria de las reservas por confirmar:** El sistema debe identificar diariamente (a una cierta hora del día) todas las reservas aprobadas cuya fechas estén a dos días. Sería una scheduled task. La distancia se cuenta en días hábiles y es el plazo de confirmación previa configurado (2 días hábiles por defecto, US-04 AC1): la reserva del lunes se avisa el jueves anterior. La tarea corre cada hora, pero solo envía avisos desde las 08:00.
  - **[001]:** Reservas aprobadas a dos días de su fecha (confirmar que la tarea programada identifica todas las reservas aprobadas y sin confirmar cuya fecha está a dos días hábiles, también cuando entre medio hay un fin de semana)
  - **[002]:** Reservas fuera del plazo (verificar que no se identifican reservas cuya fecha está a más de dos días hábiles, ni las de hoy o ya pasadas, y que antes de las 08:00 no se envía ningún aviso)
  - **[003]:** Solicitudes que no corresponde notificar (asegurar que se excluyen las solicitudes pendientes, rechazadas o retiradas y las reservas ya confirmadas o canceladas)
  - **[004]:** Ejecuciones repetidas de la tarea (garantizar que correr la tarea más de una vez, el mismo día o en días siguientes, no notifica dos veces la misma reserva)
  - **[005]:** Recuperación tras una tarea detenida o un envío fallido (comprobar que si la tarea no corrió o un envío falló, la ejecución siguiente notifica las reservas que siguen a tiempo y no las que ya pasaron)
  - **[006]:** Plazo tomado de la configuración (verificar que los dos días hábiles se leen del plazo de confirmación previa configurado y que cambiarlo cambia las reservas identificadas)
- **AC2: Notificación por correo y en la plataforma:** El sistema debe enviar la notificación por correo electrónico (según la dirección de correo del usuario) y también como una alerta dentro de la plataforma web.
  - **[001]:** Notificación por correo electrónico (confirmar que el recordatorio se envía al correo registrado del solicitante de cada reserva, y solo a él)
  - **[002]:** Alerta dentro de la plataforma (verificar que, tras el recordatorio, el solicitante ve al ingresar una alerta con las reservas que tiene por confirmar)
  - **[003]:** Alerta que desaparece al resolverse (asegurar que la alerta deja de mostrarse cuando la reserva se confirma, se cancela o llega su fecha)
  - **[004]:** Alerta visible solo para su dueño (comprobar que la alerta de una reserva no se muestra a otros usuarios)
- **AC3: Contenido y acciones del mensaje:** El mensaje debe incluir: un resumen de la reserva, un botón "Confirmar asistencia" y otro botón "Cancelar reserva". Los botones deben ser funcionales, conducir a la plataforma y gatillar la acción. El correo va en HTML con los dos botones y conserva una versión de texto plano. Cada botón abre la reserva en la plataforma y la acción se completa con un segundo clic, para que un antivirus o la vista previa del correo no la gatillen solos.
  - **[001]:** Resumen de la reserva en el mensaje (garantizar que el mensaje incluye la fecha, el horario, el área y el motivo de la reserva)
  - **[002]:** Botones «Confirmar asistencia» y «Cancelar reserva» (verificar que el mensaje incluye ambos botones, con direcciones completas de la plataforma que llevan a la acción de esa reserva)
  - **[003]:** Botones abiertos sin sesión iniciada (asegurar que al abrir un botón sin sesión se pide ingresar y después se vuelve a la acción de esa reserva)
  - **[004]:** Botones usados sobre una reserva ajena (impedir que un usuario confirme o cancele una reserva que no es suya usando el enlace de otra persona)
  - **[005]:** Robustez ante caracteres especiales o maliciosos (proteger el mensaje y las páginas de la acción frente a datos de la reserva con código HTML o JavaScript)
- **AC4: Resultado de confirmar o cancelar:** Si el usuario hace clic en "Confirmar", el sistema debe redirigirlo a una página de éxito y cambiar el estado de la reserva a "Confirmado". Flujo análogo si se da clic en "Cancelar reserva". La página de éxito es Mis solicitudes con un aviso del resultado.
  - **[001]:** Confirmación de la asistencia (confirmar que al confirmar la reserva queda en estado «Confirmada» y el usuario llega a una página de éxito)
  - **[002]:** Cancelación de la reserva (verificar que al cancelar la reserva queda cancelada, su horario vuelve a ofrecerse y el usuario llega a una página de éxito)
  - **[003]:** Protección frente a aperturas automáticas del enlace (asegurar que una simple apertura del enlace, como la que hacen los antivirus o las vistas previas del correo, no confirma ni cancela la reserva por sí sola)
  - **[004]:** Acción repetida o fuera de plazo (comprobar que confirmar una reserva ya confirmada o cancelada, o hacerlo en el plazo en que ya no corresponde, no cambia nada e informa por qué)
  - **[005]:** Confirmar y cancelar a la vez (garantizar que si se confirma y se cancela la misma reserva al mismo tiempo, queda en un solo estado coherente)

---

## Casos de Prueba

### [AC1-001]
> **Firma Implementación:** `test_ac1_001_reservas_a_dos_dias`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el jueves siguiente a las 10:00.
    - Plazo de confirmación previa por defecto (`2` días hábiles) y bandeja de correo vacía.
    - Dos solicitantes con una reserva aceptada sin confirmar para el lunes siguiente cada uno: a dos días hábiles y cuatro corridos.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Correr la tarea programada `recordar_confirmaciones` con el reloj fijado.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La tarea informa `recordatorios enviados: 2`.
    - Ambas reservas quedan pendientes de confirmación con la marca del recordatorio.
    - Sale un correo a cada solicitante.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Eliminar las reservas, los usuarios y el área de prueba.
    - ===================

#### Notas:
> La tarea programada es el comando `recordar_confirmaciones`; en producción la corre el contenedor de tareas cada hora (docs/despliegue.md) y solo envía desde las 08:00 (ADR-03-01). La marca del recordatorio impide repetirlo. Con días corridos, la reserva del lunes se avisaría el sábado; con días hábiles se avisa el jueves.

### [AC1-002]
> **Firma Implementación:** `test_ac1_002_reservas_fuera_del_plazo`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el jueves siguiente a las 10:00.
    - Plazo por defecto y reservas aceptadas sin confirmar para el martes siguiente (a tres días hábiles), para hoy y de ayer.
    - Una reserva aceptada sin confirmar para el lunes siguiente (a dos días hábiles).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Correr la tarea de recordatorios con el reloj fijado a las 07:59 del jueves.
    - Correr la tarea de recordatorios con el reloj fijado a las 10:00 del jueves.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - A las 07:59 no se avisa ninguna reserva ni sale ningún correo.
    - A las 10:00 se avisa solo la reserva del lunes.
    - Las del martes, de hoy y de ayer siguen sin confirmación habilitada.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Eliminar las reservas, el usuario y el área de prueba.
    - ===================

#### Notas:
> Las reservas se crean a una distancia exacta de hoy con `bulk_create`, sin las reglas del modelo, porque la tarea solo mira la fecha. Con días corridos, el martes estaría a cinco días y el lunes a cuatro: ninguna se avisaría.

### [AC1-003]
> **Firma Implementación:** `test_ac1_003_solicitudes_que_no_corresponde_notificar`

1. **Setup (Precondiciones):**
    - ===================
    - Plazo por defecto y, a dos días de hoy, solicitudes pendiente, rechazada y retirada, y reservas confirmada y cancelada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Correr la tarea de recordatorios.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - No se avisa ninguna ni sale ningún correo.
    - Ninguna queda marcada como recordada.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Eliminar las solicitudes, el usuario y el área de prueba.
    - ===================

#### Notas:
>

### [AC1-004]
> **Firma Implementación:** `test_ac1_004_ejecuciones_repetidas`

1. **Setup (Precondiciones):**
    - ===================
    - Plazo por defecto y una reserva aceptada sin confirmar a dos días de hoy.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Correr la tarea dos veces seguidas.
    - Correrla de nuevo con la fecha del día siguiente.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Solo la primera ejecución avisa la reserva.
    - Sale un solo correo.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Eliminar la reserva, el usuario y el área de prueba.
    - ===================

#### Notas:
>

### [AC1-005]
> **Firma Implementación:** `test_ac1_005_recuperacion_tras_tarea_detenida`

1. **Setup (Precondiciones):**
    - ===================
    - Plazo por defecto, una reserva a un día de hoy que nunca se avisó y otra para hoy.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Correr la tarea con el envío de correo fallando.
    - Correr la tarea de nuevo con el correo funcionando.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Con el envío fallido no se avisa ninguna y la reserva queda sin marca.
    - La ejecución siguiente avisa la reserva que sigue a tiempo.
    - La reserva de hoy ya no se avisa.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Eliminar las reservas, el usuario y el área de prueba.
    - ===================

#### Notas:
>

### [AC1-006]
> **Firma Implementación:** `test_ac1_006_plazo_tomado_de_la_configuracion`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el jueves siguiente a las 10:00.
    - Una reserva aceptada sin confirmar para el miércoles siguiente: a cuatro días hábiles.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Correr la tarea con el plazo por defecto de `2` días hábiles.
    - Cambiar el plazo de confirmación previa a `4` días hábiles y correrla de nuevo.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Con 2 días no se avisa y con 4 días sí.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Restaurar el plazo por defecto y eliminar la reserva, el usuario y el área de prueba.
    - ===================

#### Notas:
> «A dos días» es el valor por defecto del plazo de confirmación previa (US-04), no una constante (ADR-G-09), y se cuenta en días hábiles (ADR-03-01): con días corridos el miércoles estaría a seis días y no se avisaría con 4.

### [AC2-001]
> **Firma Implementación:** `test_ac2_001_notificacion_por_correo`

1. **Setup (Precondiciones):**
    - ===================
    - Reserva aceptada sin confirmar a dos días de hoy de `rosa@uach.cl`, otro solicitante sin reservas y bandeja vacía.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Correr la tarea de recordatorios.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Sale un solo correo, dirigido a `rosa@uach.cl`.
    - Su asunto es `"Confirma tu reserva de la sala de grabación del dd/mm"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Eliminar la reserva, los usuarios y el área de prueba.
    - ===================

#### Notas:
>

### [AC2-002]
> **Firma Implementación:** `test_ac2_002_alerta_dentro_de_la_plataforma`

1. **Setup (Precondiciones):**
    - ===================
    - Reserva aceptada sin confirmar a dos días de hoy y su solicitante con sesión iniciada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Leer la franja de reservas por confirmar antes y después de correr la tarea.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Antes del recordatorio no hay franja.
    - Después aparece con `role="status"` y el texto `"Tienes 1 reserva por confirmar."`.
    - Con un enlace a `/solicitar/mis-solicitudes/?vista=proximas`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar la reserva, el usuario y el área de prueba.
    - ===================

#### Notas:
>

### [AC2-003]
> **Firma Implementación:** `test_ac2_003_alerta_que_desaparece`

1. **Setup (Precondiciones):**
    - ===================
    - Tres reservas aceptadas sin confirmar a dos días de hoy, ya recordadas, con su solicitante con sesión iniciada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Leer la franja; confirmar una reserva, cancelar otra y leerla de nuevo.
    - Leerla con la fecha del día de la última reserva.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Primero dice `"Tienes 3 reservas por confirmar."`.
    - Tras confirmar una y cancelar otra dice `"Tienes 1 reserva por confirmar."`.
    - El día de la reserva ya no se muestra.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las reservas, el usuario y el área de prueba.
    - ===================

#### Notas:
>

### [AC2-004]
> **Firma Implementación:** `test_ac2_004_alerta_solo_para_su_dueno`

1. **Setup (Precondiciones):**
    - ===================
    - Reserva recordada de `rosa@uach.cl` y otro solicitante `luis@uach.cl` con sesión iniciada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Leer la franja de reservas por confirmar como `luis@uach.cl`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - No se le muestra ninguna franja.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar la reserva, los usuarios y el área de prueba.
    - ===================

#### Notas:
>

### [AC3-001]
> **Firma Implementación:** `test_ac3_001_resumen_de_la_reserva`

1. **Setup (Precondiciones):**
    - ===================
    - Reserva aceptada a dos días de hoy, con motivo `"Grabación de clase"`, y bandeja vacía.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Correr la tarea de recordatorios y leer el cuerpo del correo.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El correo menciona la reserva y su área `"Decanatura"`.
    - Incluye la fecha en palabras y el horario `"de 08:10 a 09:40"`.
    - Incluye el motivo `"Grabación de clase"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Eliminar la reserva, el usuario y el área de prueba.
    - ===================

#### Notas:
>

### [AC3-002]
> **Firma Implementación:** `test_ac3_002_botones_de_confirmar_y_cancelar`

1. **Setup (Precondiciones):**
    - ===================
    - Reserva aceptada a dos días de hoy y bandeja vacía.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Correr la tarea programada y leer el correo.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El mensaje ofrece la acción `"Confirmar asistencia"` con la dirección completa de su confirmación.
    - Y la acción `"Cancelar reserva"` con la dirección completa de su cancelación.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Eliminar la reserva, el usuario y el área de prueba.
    - ===================

#### Notas:
>

### [AC3-003]
> **Firma Implementación:** `test_ac3_003_botones_sin_sesion_iniciada`

1. **Setup (Precondiciones):**
    - ===================
    - Reserva aceptada a dos días de hoy de `rosa@uach.cl` y un cliente sin sesión.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Abrir el enlace de confirmación sin sesión.
    - Ingresar por `/solicitante/entrar/` con `next` igual a ese enlace.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El enlace redirige con `302` a `/solicitante/entrar/?next=` con la dirección de la acción.
    - Tras ingresar, vuelve a esa misma acción (`HX-Redirect`).
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar la reserva, el usuario y el área de prueba.
    - ===================

#### Notas:
>

### [AC3-004]
> **Firma Implementación:** `test_ac3_004_botones_sobre_una_reserva_ajena`

1. **Setup (Precondiciones):**
    - ===================
    - Reserva aceptada de `rosa@uach.cl` y otro solicitante `luis@uach.cl` con sesión iniciada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Abrir y enviar los enlaces de confirmar y de cancelar de la reserva de Rosa.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Todas responden `404 Not Found`.
    - La reserva no cambia.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar la reserva, los usuarios y el área de prueba.
    - ===================

#### Notas:
>

### [AC3-005]
> **Firma Implementación:** `test_ac3_005_robustez_ante_caracteres_maliciosos`

1. **Setup (Precondiciones):**
    - ===================
    - Reserva aceptada de `rosa@uach.cl` con motivo `"<script>alert(1)</script>"` y su solicitante con sesión iniciada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Abrir las páginas de confirmar y de cancelar.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El motivo se muestra escapado (`&lt;script&gt;`) y nunca como etiqueta.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar la reserva, el usuario y el área de prueba.
    - ===================

#### Notas:
>

### [AC4-001]
> **Firma Implementación:** `test_ac4_001_confirmacion_de_la_asistencia`

1. **Setup (Precondiciones):**
    - ===================
    - Reserva aceptada a dos días de hoy, ya recordada, con su solicitante con sesión iniciada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar `POST` a `/solicitar/mis-solicitudes/<id>/confirmar/` siguiendo la redirección.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Llega a `/solicitar/mis-solicitudes/?vista=proximas` con el aviso `"Confirmaste tu asistencia a la reserva #N."`.
    - La reserva queda `"Confirmada"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar la reserva, el usuario y el área de prueba.
    - ===================

#### Notas:
> La «página de éxito» es Mis solicitudes con el aviso de confirmación, como describe docs/uso.md.

### [AC4-002]
> **Firma Implementación:** `test_ac4_002_cancelacion_de_la_reserva`

1. **Setup (Precondiciones):**
    - ===================
    - Validador que aprobó la reserva y bandeja de correo vacía.
    - Reserva aceptada del bloque de las 08:10 de la primera fecha pedible y su solicitante con sesión iniciada.
    - Otro solicitante con el asistente abierto.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Consultar como el otro solicitante los horarios ofrecidos esa fecha.
    - Enviar `POST` a `/solicitar/mis-solicitudes/<id>/cancelar/` siguiendo la redirección.
    - Consultar de nuevo los horarios ofrecidos.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Llega a Mis solicitudes con el aviso `"Cancelaste la reserva #N. Su horario queda libre y la Oficina ya está avisada."`.
    - La reserva queda cancelada.
    - El horario `"08:10 - 09:40"` vuelve a ofrecerse.
    - El validador que la aprobó recibe un correo.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de ambos clientes HTTP.
    - Eliminar la reserva, los usuarios y el área de prueba.
    - ===================

#### Notas:
>

### [AC4-003]
> **Firma Implementación:** `test_ac4_003_apertura_del_enlace_sin_accion`

1. **Setup (Precondiciones):**
    - ===================
    - Reserva aceptada a dos días de hoy y su solicitante con sesión iniciada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Abrir con `GET` los enlaces de confirmar y de cancelar.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Ambas páginas responden `200 OK` con un formulario `POST` para la acción.
    - La reserva sigue sin confirmar ni cancelar.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar la reserva, el usuario y el área de prueba.
    - ===================

#### Notas:
> Abrir el enlace muestra la reserva y la acción se confirma con un envío `POST`, para que un lector de correo o un antivirus que abre los enlaces no confirme ni cancele solo. El AC3 pide que el botón «gatille la acción»: con esta decisión la gatilla en un segundo clic.

### [AC4-004]
> **Firma Implementación:** `test_ac4_004_accion_repetida_o_fuera_de_plazo`

1. **Setup (Precondiciones):**
    - ===================
    - Reservas de `rosa@uach.cl`: confirmada, cancelada y una aceptada para hoy, con su sesión iniciada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Confirmar la confirmada y la de hoy, y cancelar la cancelada.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Las confirmaciones avisan `"La reserva #N ya no se puede confirmar."`.
    - La cancelación avisa `"La reserva #N ya no se puede cancelar."`.
    - Ninguna cambia de estado.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las reservas, el usuario y el área de prueba.
    - ===================

#### Notas:
>

### [AC4-005]
> **Firma Implementación:** `test_ac4_005_confirmar_y_cancelar_a_la_vez`

1. **Setup (Precondiciones):**
    - ===================
    - Dos reservas aceptadas de `rosa@uach.cl` a dos días de hoy y dos pestañas con su sesión.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - En la primera reserva, confirmar en una pestaña y luego cancelar en la otra.
    - En la segunda, cancelar en una pestaña y luego confirmar en la otra.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Ambas quedan en un solo estado coherente: canceladas, con su fecha de cancelación.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de ambos clientes HTTP.
    - Eliminar las reservas, el usuario y el área de prueba.
    - ===================

#### Notas:
> La simultaneidad se reproduce en secuencia entre dos pestañas. `cancelar_solicitud` bloquea la fila y `confirmar_solicitud` es un UPDATE condicionado, así que en producción una espera a la otra.
