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
  - **[002]:** Alerta dentro de la plataforma (verificar que, cuando una reserva entra al plazo de confirmación, el solicitante ve al ingresar una alerta con las que tiene por confirmar, aunque el correo todavía no haya salido)
  - **[003]:** Alerta que desaparece al resolverse (asegurar que la alerta deja de mostrarse cuando la reserva se confirma, se cancela o llega su fecha)
  - **[004]:** Alerta visible solo para su dueño (comprobar que la alerta de una reserva no se muestra a otros usuarios)
  - **[005]:** Alerta con un fin de semana entre medio (verificar que la alerta cuenta el plazo en días hábiles: el jueves ya se ve la reserva del lunes siguiente)
- **AC3: Contenido y acciones del mensaje:** El mensaje debe incluir: un resumen de la reserva, un botón "Confirmar asistencia" y otro botón "Cancelar reserva". Los botones deben ser funcionales, conducir a la plataforma y gatillar la acción. El correo va en HTML con los dos botones y conserva una versión de texto plano. Cada botón abre la reserva en la plataforma y la acción se completa con un segundo clic, para que un antivirus o la vista previa del correo no la gatillen solos.
  - **[001]:** Resumen de la reserva en el mensaje (garantizar que el mensaje incluye la fecha, el horario, el área y el motivo de la reserva)
  - **[002]:** Botones «Confirmar asistencia» y «Cancelar reserva» (verificar que el mensaje incluye ambos botones, con direcciones completas de la plataforma que llevan a la acción de esa reserva)
  - **[003]:** Botones abiertos sin sesión iniciada (asegurar que al abrir un botón sin sesión se pide ingresar y después se vuelve a la acción de esa reserva)
  - **[004]:** Botones usados sobre una reserva ajena (impedir que un usuario confirme o cancele una reserva que no es suya usando el enlace de otra persona)
  - **[005]:** Robustez ante caracteres especiales o maliciosos (proteger el mensaje y las páginas de la acción frente a datos de la reserva con código HTML o JavaScript)
- **AC4: Resultado de confirmar o cancelar:** Si el usuario hace clic en "Confirmar", el sistema debe redirigirlo a una página de éxito y cambiar el estado de la reserva a "Confirmado". Flujo análogo si se da clic en "Cancelar reserva". La página de éxito es Mis solicitudes con un aviso del resultado. Al cancelar, quien aprobó la reserva recibe un aviso por correo (ADR-03-03).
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
6. **Etiqueta QA (Prioridad):**
    - Alta
7. **Observación QA (Comentario):**
    - Defecto real desde `da01bef` hasta hoy (`485e6c5`): el plazo de confirmación se cuenta en días corridos y no en hábiles. Con el plazo por defecto de 2 días, la tarea avisa la reserva del lunes el sábado y la del martes el domingo, y el jueves no avisa nada. Desde `e3aaafc`, la alerta de Mis solicitudes hace la misma cuenta y tampoco muestra el jueves la reserva del lunes. AC1 pide avisar la del lunes el jueves anterior (ADR-G-25).
    - Causa: `recordar_confirmaciones` (`src/solicitudes/services.py`, línea 621) filtra con `fecha__lte=hoy + timedelta(days=plazo)`, y `por_confirmar` (`src/solicitudes/models.py`, línea 47) calcula su límite igual.
    - Corrección: calcular la fecha límite sumando `plazo` días hábiles a hoy (saltando sábados y domingos; los feriados, según ADR-G-25), en una sola función que usen los dos lugares.
    - Impacto: para la reserva del lunes, el aviso y el plazo para confirmar caen en el fin de semana. Si el solicitante no confirma, la reserva cuenta como inasistencia (ADR-G-05) y alimenta las sanciones. La misma corrección resuelve AC1-006, AC2-005 y US-04 AC1-005.

#### Notas:
> La tarea programada es el comando `recordar_confirmaciones`; en producción la corre el contenedor de tareas cada hora (docs/despliegue.md) y debe enviar solo desde las 08:00 (ADR-G-25); hoy no lo hace (AC1-002). La marca del recordatorio impide repetirlo. Con días corridos, la reserva del lunes se avisaría el sábado; con días hábiles se avisa el jueves.
>
> Depende de ADR-G-25. La decisión dice si un feriado cuenta como día hábil en el plazo.
>
> Vigilar en producción (ADR-G-38): la aplicación todavía no cumple este caso. CI lo omite para no frenar la publicación; en local y en las mediciones se ejecuta y falla.

### [AC1-002]
> **Firma Implementación:** `test_ac1_002_reservas_fuera_del_plazo`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el jueves siguiente a las 10:00.
    - Plazo por defecto y reservas aceptadas sin confirmar para el martes siguiente (a tres días hábiles), para hoy y de ayer.
    - Una reserva aceptada sin confirmar para el lunes siguiente (a dos días hábiles).
    - Una reserva aceptada sin confirmar para el viernes (a un día hábil y uno corrido), que a las 07:59 ya está dentro del plazo con cualquier forma de contar.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Correr la tarea de recordatorios con el reloj fijado a las 07:59 del jueves.
    - Correr la tarea de recordatorios con el reloj fijado a las 10:00 del jueves.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - A las 07:59 no se avisa ninguna reserva ni sale ningún correo.
    - A las 10:00 se avisan solo las reservas del viernes y del lunes.
    - Las del martes, de hoy y de ayer siguen sin confirmación habilitada.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Eliminar las reservas, el usuario y el área de prueba.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Baja
7. **Observación QA (Comentario):**
    - Defecto real desde `da01bef` hasta hoy (`485e6c5`): la tarea envía avisos a cualquier hora; a las 00:05, 03:00 y 07:59 avisa igual que a las 10:00. En producción, la primera vuelta del contenedor `tareas` después de medianoche ya envía los avisos del día. AC1 dice que solo envía desde las 08:00.
    - Causa: ni `recordar_confirmaciones` ni el comando revisan la hora, y el contenedor `tareas` corre la tarea en un bucle que duerme 3600 s (`docker-compose.yml`, líneas 49 a 51).
    - Corrección: que `recordar_confirmaciones` no envíe ni marque nada si `timezone.localtime()` es anterior a las 08:00; la vuelta de las 08:00 o la siguiente envía lo pendiente.
    - Impacto: correos de madrugada; no cambia el plazo para confirmar ni pone datos en riesgo. Cuando se corrija, el caso seguirá fallando en la aserción de las 10:00 hasta que se corrija el conteo en días hábiles de AC1-001.

#### Notas:
> Las reservas se crean a una distancia exacta de hoy con `bulk_create`, sin las reglas del modelo, porque la tarea solo mira la fecha. Con días corridos, el martes estaría a cinco días y el lunes a cuatro: ninguna se avisaría. La reserva del viernes está a un día con cualquier forma de contar: si se avisa a las 07:59, falta la regla de las 08:00.
>
> Vigilar en producción (ADR-G-38): la aplicación todavía no cumple este caso. CI lo omite para no frenar la publicación; en local y en las mediciones se ejecuta y falla.

### [AC1-003]
> **Firma Implementación:** `test_ac1_003_solicitudes_que_no_corresponde_notificar`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes siguiente a las 10:00 durante todo el caso: "hoy" es ese lunes y "a dos días", el miércoles.
    - Plazo por defecto y, a dos días de hoy, solicitudes pendiente, rechazada y retirada, y reservas confirmada y cancelada.
    - Una reserva aceptada sin confirmar a dos días de hoy, que sí corresponde avisar (control).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Correr la tarea de recordatorios.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Solo se avisa la reserva de control, con un único correo.
    - Ninguna de las otras queda marcada como recordada.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Restaurar el reloj.
    - Eliminar las solicitudes, el usuario y el área de prueba.
    - ===================
8. **Etiquetas:**
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_90

#### Notas:
> La reserva de control prueba que la tarea corrió: sin ella, el caso pasaría también si la tarea no avisara nada.
>
> Ajuste de salud: `8849f74` (US-15) hace que `con_detalle()` lea también el check-out, que US-03 no usa. Trae +17,3 de los +19,7 KB de `memoria_peak_mb` y +14,0 de los +15,8 KB de `memoria_final_mb`. Las etiquetas `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90` descuentan esa parte. Quitar cada ajuste cuando la métrica dé 100 sin él.

### [AC1-004]
> **Firma Implementación:** `test_ac1_004_ejecuciones_repetidas`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes siguiente a las 10:00 durante todo el caso: "hoy" es ese lunes y "a dos días", el miércoles.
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
    - Restaurar el reloj.
    - Eliminar la reserva, el usuario y el área de prueba.
    - ===================
8. **Etiquetas:**
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_90

#### Notas:
> Ajuste de salud: `8849f74` (US-15) hace que `con_detalle()` lea también el check-out, que US-03 no usa. Trae +17,7 de los +19,1 KB de `memoria_peak_mb` y +13,5 de los +15,7 KB de `memoria_final_mb`. Las etiquetas `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90` descuentan esa parte. Quitar cada ajuste cuando la métrica dé 100 sin él.

### [AC1-005]
> **Firma Implementación:** `test_ac1_005_recuperacion_tras_tarea_detenida`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes siguiente a las 10:00 durante todo el caso: "hoy" es ese lunes y "a dos días", el miércoles.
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
    - Restaurar el reloj.
    - Eliminar las reservas, el usuario y el área de prueba.
    - ===================
8. **Etiquetas:**
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_90

#### Notas:
> La marca de la reserva tras el envío fallido se lee en Ejecución porque la corrida siguiente la cambia.
>
> Ajuste de salud: `8849f74` (US-15) hace que `con_detalle()` lea también el check-out, que US-03 no usa. Trae +15,7 de los +18,1 KB de `memoria_peak_mb` y +14,4 de los +16,9 KB de `memoria_final_mb`. Las etiquetas `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90` descuentan esa parte. Quitar cada ajuste cuando la métrica dé 100 sin él.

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
6. **Etiqueta QA (Prioridad):**
    - Alta
7. **Observación QA (Comentario):**
    - Defecto real desde `da01bef` hasta hoy (`485e6c5`): el plazo se lee de la configuración, pero se cuenta en días corridos. Un jueves, con el plazo en 4 días hábiles, la reserva del miércoles siguiente (4 hábiles, 6 corridos) no se avisa; solo se avisa con el plazo en 6.
    - Causa: la de AC1-001, `recordar_confirmaciones` (`src/solicitudes/services.py`, línea 621) suma `timedelta(days=plazo)`.
    - Corrección: la de AC1-001, contar el plazo configurado en días hábiles.
    - Impacto: cambiar el plazo en el panel (US-04) no produce el efecto que espera el administrador cuando entre medio hay un fin de semana. Comparte causa y corrección con AC1-001.

#### Notas:
> «A dos días» es el valor por defecto del plazo de confirmación previa (US-04), no una constante (ADR-G-09), y se cuenta en días hábiles (ADR-G-25): con días corridos el miércoles estaría a seis días y no se avisaría con 4.
>
> Vigilar en producción (ADR-G-38): la aplicación todavía no cumple este caso. CI lo omite para no frenar la publicación; en local y en las mediciones se ejecuta y falla.

### [AC2-001]
> **Firma Implementación:** `test_ac2_001_notificacion_por_correo`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes siguiente a las 10:00 durante todo el caso: "hoy" es ese lunes y "a dos días", el miércoles.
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
    - Restaurar el reloj.
    - Eliminar la reserva, los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_90

#### Notas:
> Ajuste de salud: `8849f74` (US-15) hace que `con_detalle()` lea también el check-out, que US-03 no usa. Trae +17,4 de los +20,2 KB de `memoria_peak_mb` y +14,0 de los +16,3 KB de `memoria_final_mb`. Las etiquetas `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90` descuentan esa parte. Quitar cada ajuste cuando la métrica dé 100 sin él.

### [AC2-002]
> **Firma Implementación:** `test_ac2_002_alerta_dentro_de_la_plataforma`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes siguiente a las 10:00 durante todo el caso: "hoy" es ese lunes y "a dos días", el miércoles.
    - Reserva aceptada sin confirmar de `rosa@uach.cl` a dos días de hoy, con su sesión iniciada.
    - Reserva aceptada sin confirmar de `luis@uach.cl` a nueve días de hoy, fuera del plazo de confirmación, con su sesión iniciada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Leer la franja de reservas por confirmar de `luis@uach.cl`.
    - Leer la franja de `rosa@uach.cl` antes y después de correr la tarea.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - A `luis@uach.cl`, con su reserva fuera del plazo, no se le muestra ninguna franja.
    - A `rosa@uach.cl` le aparece desde antes del recordatorio, con `role="status"` y el texto `"Tienes 1 reserva por confirmar, el miércoles <dd/mm>."`.
    - Después del recordatorio sigue con el mismo texto.
    - Con el enlace `"Confirmar asistencia"` a la página para confirmar esa reserva.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Restaurar el reloj.
    - Cerrar sesión y limpiar cookies de ambos clientes HTTP.
    - Eliminar las reservas, los usuarios y el área de prueba.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Baja
7. **Observación QA (Comentario):**
    - Defecto real desde `da01bef` hasta hoy (`485e6c5`): cada carga de «Próximas» en Mis solicitudes consulta dos veces las reservas por confirmar del usuario, una para la franja de aviso y otra para el texto de la tabla. La carga hace 15 consultas. Desde `06f7858` cada una de las dos cuesta 2, porque también lee el plazo de `Parametros`.
    - Causa: `_aviso_confirmar.html` (línea 6, incluida en `_base.html`, línea 40) y `_tabla_historial.html` (línea 31) evalúan por separado `user.solicitudes.por_confirmar`, que es un `QuerySet` nuevo en cada acceso. La tabla lo evalúa solo si la página tiene filas.
    - Corrección: calcular `por_confirmar` una vez por petición (en la vista de Mis solicitudes o en un procesador de contexto) y usar ese valor en las dos plantillas. Ahorra 2 consultas por carga.
    - Impacto: solo de rendimiento; aparece como consulta duplicada también en AC2-003, AC2-004, AC4-001, AC4-002 y AC4-004.

#### Notas:
> La página Mis solicitudes (US-09) se mide con el caso, porque allí se muestran la franja y los avisos; un cambio de esa página cambia también las métricas de este caso.

### [AC2-003]
> **Firma Implementación:** `test_ac2_003_alerta_que_desaparece`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes siguiente a las 10:00 durante todo el caso: "hoy" es ese lunes y "a dos días", el miércoles.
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
    - Tras confirmar una y cancelar otra dice `"Tienes 1 reserva por confirmar, el miércoles <dd/mm>."`.
    - El día de la reserva ya no se muestra.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Restaurar el reloj.
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las reservas, el usuario y el área de prueba.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_90
    - consultas_lectura:sum_90
    - memoria_peak_mb:sum_90

#### Notas:
> La página Mis solicitudes (US-09) se mide con el caso, porque allí se muestran la franja y los avisos; un cambio de esa página cambia también las métricas de este caso.
>
> Ajuste de salud: Mis solicitudes marca desde `ca92549` (US-06) las solicitudes en disputa y lee `Parametros` para calcular el corte. En tres cargas de la página, trae las +3 consultas de `consultas_db` y `consultas_lectura`, y +92,1 de los +95,7 KB de `memoria_peak_mb`. Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90` y `memoria_peak_mb:sum_90` descuentan esa parte. Quitar cada ajuste cuando la métrica dé 100 sin él.

### [AC2-004]
> **Firma Implementación:** `test_ac2_004_alerta_solo_para_su_dueno`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes siguiente a las 10:00 durante todo el caso: "hoy" es ese lunes y "a dos días", el miércoles.
    - Reserva recordada de `rosa@uach.cl` y otro solicitante `luis@uach.cl` con sesión iniciada.
    - `rosa@uach.cl` con sesión iniciada en otro cliente HTTP (control).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Leer la franja de reservas por confirmar como `luis@uach.cl`.
    - Leer la franja como `rosa@uach.cl`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - No se le muestra ninguna franja.
    - A `rosa@uach.cl` sí: `"Tienes 1 reserva por confirmar, el miércoles <dd/mm>."`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Restaurar el reloj.
    - Cerrar sesión y limpiar cookies de ambos clientes HTTP.
    - Eliminar la reserva, los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_90
    - consultas_lectura:sum_90
    - memoria_peak_mb:sum_90

#### Notas:
> La página Mis solicitudes (US-09) se mide con el caso, porque allí se muestran la franja y los avisos; un cambio de esa página cambia también las métricas de este caso.
>
> Ajuste de salud: Mis solicitudes marca desde `ca92549` (US-06) las solicitudes en disputa y lee `Parametros` para calcular el corte. En dos cargas de la página, trae las +2 consultas de `consultas_db` y `consultas_lectura`, y +56,8 de los +57,5 KB de `memoria_peak_mb`. Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90` y `memoria_peak_mb:sum_90` descuentan esa parte. Quitar cada ajuste cuando la métrica dé 100 sin él.

### [AC2-005]
> **Firma Implementación:** `test_ac2_005_alerta_con_un_fin_de_semana_entre_medio`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el jueves siguiente a las 10:00.
    - Plazo de confirmación previa por defecto (`2` días hábiles).
    - Reserva aceptada sin confirmar de `rosa@uach.cl` para el lunes siguiente (a dos días hábiles), con su sesión iniciada.
    - Reserva aceptada sin confirmar de `luis@uach.cl` para el martes siguiente (a tres días hábiles), con su sesión iniciada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Leer la franja de reservas por confirmar de `rosa@uach.cl`.
    - Leer la franja de `luis@uach.cl`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - A `rosa@uach.cl` le aparece `"Tienes 1 reserva por confirmar, el lunes <dd/mm>."`.
    - A `luis@uach.cl`, con su reserva fuera del plazo, no se le muestra ninguna franja.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Restaurar el reloj.
    - Cerrar sesión y limpiar cookies de ambos clientes HTTP.
    - Eliminar las reservas, los usuarios y el área de prueba.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Alta
7. **Observación QA (Comentario):**
    - Defecto real desde `e3aaafc` hasta hoy (`485e6c5`): la alerta de Mis solicitudes cuenta el plazo en días corridos y no en hábiles. Un jueves, la reserva del lunes no aparece en la alerta: aparece el sábado. Es el mismo defecto de AC1-001.
    - Causa: `por_confirmar` (`src/solicitudes/models.py`, línea 47) calcula su límite con `timedelta(days=plazo)`.
    - Corrección: la de AC1-001, una sola función que sume días hábiles y que usen la tarea y la alerta.
    - Impacto: quien entra al sistema el jueves o el viernes no ve que tiene que confirmar la reserva del lunes. Comparte causa y corrección con AC1-001.

#### Notas:
> Los demás casos de AC2 van de lunes a miércoles: son dos días corridos y también dos hábiles, así que pasan aunque el plazo se cuente mal.
>
> La página Mis solicitudes (US-09) se mide con el caso, porque allí se muestran la franja y los avisos; un cambio de esa página cambia también las métricas de este caso.
>
> Depende de ADR-G-25. La decisión dice si un feriado cuenta como día hábil en el plazo.
>
> Vigilar en producción (ADR-G-38): la aplicación todavía no cumple este caso. CI lo omite para no frenar la publicación; en local y en las mediciones se ejecuta y falla.

### [AC3-001]
> **Firma Implementación:** `test_ac3_001_resumen_de_la_reserva`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes siguiente a las 10:00 durante todo el caso: "hoy" es ese lunes y "a dos días", el miércoles.
    - Reserva aceptada a dos días de hoy, con motivo `"Grabación de clase"`, y bandeja vacía.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Correr la tarea de recordatorios y leer el cuerpo del correo.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El correo menciona la reserva y su área `"Decanatura"`.
    - Incluye la fecha en palabras (`"miércoles <día> de <mes>"`) y el horario `"de 08:10 a 09:40"`.
    - Incluye el motivo `"Grabación de clase"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Restaurar el reloj.
    - Eliminar la reserva, el usuario y el área de prueba.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Baja
7. **Observación QA (Comentario):**
    - Defecto real desde `da01bef` hasta hoy (`485e6c5`): el resumen del recordatorio trae el número, la fecha, el área, el horario y el plazo para confirmar, pero no el motivo de la reserva.
    - Causa: `src/notificaciones/templates/notificaciones/recordatorio.txt` no usa `solicitud.motivo`.
    - Corrección: agregar el motivo a la plantilla. Al agregar la versión HTML (AC3-002), escapar el motivo en ella, porque la plantilla de texto usa `{% autoescape off %}` (AC3-005).
    - Impacto: el resumen es menos útil para reconocer la reserva; no cambia el flujo de confirmar o cancelar.

#### Notas:
> Vigilar en producción (ADR-G-38): la aplicación todavía no cumple este caso. CI lo omite para no frenar la publicación; en local y en las mediciones se ejecuta y falla.

### [AC3-002]
> **Firma Implementación:** `test_ac3_002_botones_de_confirmar_y_cancelar`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes siguiente a las 10:00 durante todo el caso: "hoy" es ese lunes y "a dos días", el miércoles.
    - Reserva aceptada a dos días de hoy y bandeja vacía.
    - Dirección base del sitio fijada en `https://oev.example` (`URL_BASE`).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Correr la tarea programada y leer el correo.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El mensaje ofrece la acción `"Confirmar asistencia"` con la dirección completa `https://oev.example/solicitar/mis-solicitudes/<id>/confirmar/`.
    - Y la acción `"Cancelar reserva"` con la dirección completa `https://oev.example/solicitar/mis-solicitudes/<id>/cancelar/`.
    - El mensaje tiene una versión HTML además del texto plano (ADR-03-02).
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Restaurar la dirección base.
    - Restaurar el reloj.
    - Eliminar la reserva, el usuario y el área de prueba.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Media
7. **Observación QA (Comentario):**
    - Defecto real desde `da01bef` hasta hoy (`485e6c5`): el recordatorio es de texto plano, sin versión HTML y sin los botones «Confirmar asistencia» y «Cancelar reserva»; solo trae las dos direcciones completas. Desde `4792cf3` (#76), la primera va con el texto «Confirmar asistencia:», pero la segunda dice «Cancelar la reserva:», y ninguna es un botón. AC3 y ADR-03-02 piden un correo HTML con los dos botones que conserve la versión de texto plano.
    - Causa: `avisar` (`src/notificaciones/services.py`, línea 13) envía con `send_mail` solo el texto, y no hay una plantilla HTML.
    - Corrección: enviar el recordatorio con `EmailMultiAlternatives` y una plantilla HTML con los dos botones, conservando la versión de texto plano. Quien lo implemente escribe en el caso cómo se reconoce cada botón (ADR-G-14).
    - Impacto: las dos acciones se pueden hacer desde los enlaces del texto; lo que no se cumple es el formato que exige AC3.

#### Notas:
> Vigilar en producción (ADR-G-38): la aplicación todavía no cumple este caso. CI lo omite para no frenar la publicación; en local y en las mediciones se ejecuta y falla.

### [AC3-003]
> **Firma Implementación:** `test_ac3_003_botones_sin_sesion_iniciada`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes siguiente a las 10:00 durante todo el caso: "hoy" es ese lunes y "a dos días", el miércoles.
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
    - Restaurar el reloj.
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar la reserva, el usuario y el área de prueba.
    - ===================

#### Notas:
>

### [AC3-004]
> **Firma Implementación:** `test_ac3_004_botones_sobre_una_reserva_ajena`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes siguiente a las 10:00 durante todo el caso: "hoy" es ese lunes y "a dos días", el miércoles.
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
    - Restaurar el reloj.
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar la reserva, los usuarios y el área de prueba.
    - ===================

#### Notas:
>

### [AC3-005]
> **Firma Implementación:** `test_ac3_005_robustez_ante_caracteres_maliciosos`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes siguiente a las 10:00 durante todo el caso: "hoy" es ese lunes y "a dos días", el miércoles.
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
    - Restaurar el reloj.
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar la reserva, el usuario y el área de prueba.
    - ===================
8. **Etiquetas:**
    - memoria_peak_mb:sum_60
    - memoria_final_mb:sum_90

#### Notas:
> Cuando el correo tenga versión HTML (AC3-002) y el motivo (AC3-001), este caso debe cubrir también el correo: la plantilla de texto usa `autoescape off`.
>
> Ajuste de salud: `8849f74` (US-15) hace que `con_detalle()` lea también el check-out, que US-03 no usa. Trae +17,0 de los +30,2 KB de `memoria_peak_mb` y +14,9 de los +17,5 KB de `memoria_final_mb`. Las etiquetas `memoria_peak_mb:sum_60` y `memoria_final_mb:sum_90` descuentan esa parte. Quitar cada ajuste cuando la métrica dé 100 sin él.
>
> Costo explicado: desde `e3aaafc`, la alerta de US-03 lee el plazo de confirmación en cada página (ADR-03-04): +2 consultas en las dos páginas del caso. Es un costo de la historia y no se descuenta.

### [AC4-001]
> **Firma Implementación:** `test_ac4_001_confirmacion_de_la_asistencia`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes siguiente a las 10:00 durante todo el caso: "hoy" es ese lunes y "a dos días", el miércoles.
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
    - Restaurar el reloj.
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar la reserva, el usuario y el área de prueba.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_50
    - consultas_lectura:sum_50
    - memoria_final_mb:sum_90

#### Notas:
> La «página de éxito» es Mis solicitudes con el aviso de confirmación, como describe docs/uso.md. La página Mis solicitudes (US-09) se mide con el caso, porque allí se muestran la franja y los avisos; un cambio de esa página cambia también las métricas de este caso.
>
> Ajuste de salud: Mis solicitudes oculta desde `2205b5c` (#74) el botón de nueva solicitud a quien tiene una sanción, y marca desde `ca92549` (US-06) las solicitudes en disputa: +1 consulta cada uno, 2 de las +4 de `consultas_db` y `consultas_lectura`. La otra mitad la trae `e3aaafc`, que es de US-03 (la alerta y su lectura repetida, Observación QA de AC2-002), y no se descuenta. `ca92549` trae además los +31,3 KB de `memoria_final_mb`. Las etiquetas `consultas_db:sum_50`, `consultas_lectura:sum_50` y `memoria_final_mb:sum_90` descuentan esa parte. Quitar cada ajuste cuando la métrica dé 100 sin él.

### [AC4-002]
> **Firma Implementación:** `test_ac4_002_cancelacion_de_la_reserva`

1. **Setup (Precondiciones):**
    - ===================
    - Validador que aprobó la reserva y bandeja de correo vacía.
    - Reserva aceptada del bloque de las 08:10 de la primera fecha pedible y su solicitante con sesión iniciada.
    - Otro solicitante con el asistente abierto.
    - Horarios que el asistente le ofrece esa fecha antes de cancelar.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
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
6. **Etiqueta QA (Prioridad):**
    - Baja
7. **Observación QA (Comentario):**
    - Defecto real desde `da01bef` hasta hoy (`485e6c5`): el `POST` de cancelar hace 13 consultas con una reserva de 1 bloque y suma una por cada bloque más (14 y 15 con 2 y 3 bloques). Lee dos veces la reserva y una vez cada bloque.
    - Causa: `cancelar_solicitud` (`src/solicitudes/services.py`, línea 593) bloquea la fila con `select_for_update().filter(...).first()`, sin `select_related` ni `prefetch_related`, y `Solicitud.inicio` (`src/solicitudes/models.py`, línea 294) accede a `sb.bloque` de cada bloque.
    - Corrección: leer la fila bloqueada con `select_for_update(of=("self",))` (como en la línea 374), `select_related("solicitante", "resuelta_por", "area")` y `prefetch_related("solicitudes_bloques__bloque")`, y pasar esa instancia a `puede_cancelarse` y a `_avisar_cancelacion`. Ahorro estimado: 4 consultas con 1 bloque y 6 con 3.
    - Impacto: consultas de más en una acción poco frecuente; no cambia el resultado de la cancelación.
8. **Etiquetas:**
    - consultas_db:sum_50
    - consultas_lectura:sum_50
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_90

#### Notas:
> Ver de nuevo los horarios ofrecidos abre el asistente de US-02, así que también mide ese código (y el de US-04 y US-05). Va en Ejecución porque es una petición y el criterio pide ver el horario ofrecido de nuevo.
>
> Ajuste de salud: Mis solicitudes oculta desde `2205b5c` (#74) el botón de nueva solicitud a quien tiene una sanción, y marca desde `ca92549` (US-06) las solicitudes en disputa: +1 consulta cada uno, 2 de las +4 de `consultas_db` y `consultas_lectura`. La otra mitad la trae `e3aaafc`, que es de US-03 (la alerta y su lectura repetida, Observación QA de AC2-002), y no se descuenta. `8849f74` (US-15, el check-out que lee `con_detalle()`) y `ca92549` traen toda la subida de la memoria: +19,2 y +33,6 KB de `memoria_peak_mb`, y +18,5 y +33,1 KB de `memoria_final_mb`. Las etiquetas `consultas_db:sum_50`, `consultas_lectura:sum_50`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90` descuentan esa parte. Quitar cada ajuste cuando la métrica dé 100 sin él.

### [AC4-003]
> **Firma Implementación:** `test_ac4_003_apertura_del_enlace_sin_accion`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes siguiente a las 10:00 durante todo el caso: "hoy" es ese lunes y "a dos días", el miércoles.
    - Reserva aceptada a dos días de hoy y su solicitante con sesión iniciada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Abrir con `GET` los enlaces de confirmar y de cancelar.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Ambas páginas responden `200 OK` con el formulario `POST` de la acción (botón `"Confirmar asistencia"` o `"Sí, cancelar la reserva"`), que envía a la misma dirección.
    - La reserva sigue sin confirmar ni cancelar.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Restaurar el reloj.
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar la reserva, el usuario y el área de prueba.
    - ===================
8. **Etiquetas:**
    - memoria_peak_mb:sum_80
    - memoria_final_mb:sum_90

#### Notas:
> Abrir el enlace muestra la reserva y la acción se confirma con un envío `POST`, para que un lector de correo o un antivirus que abre los enlaces no confirme ni cancele solo. El AC3 pide que el botón «gatille la acción»: con esta decisión la gatilla en un segundo clic.
>
> Ajuste de salud: `8849f74` (US-15) hace que `con_detalle()` lea también el check-out, que US-03 no usa. Trae +16,8 de los +19,8 KB de `memoria_peak_mb` y +15,1 de los +17,2 KB de `memoria_final_mb`. Las etiquetas `memoria_peak_mb:sum_80` y `memoria_final_mb:sum_90` descuentan esa parte. Quitar cada ajuste cuando la métrica dé 100 sin él.
>
> Costo explicado: desde `e3aaafc`, la alerta de US-03 lee el plazo de confirmación en cada página (ADR-03-04): +2 consultas en las dos páginas del caso. Es un costo de la historia y no se descuenta.

### [AC4-004]
> **Firma Implementación:** `test_ac4_004_accion_repetida_o_fuera_de_plazo`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes siguiente a las 10:00 durante todo el caso: "hoy" es ese lunes y "a dos días", el miércoles.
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
    - Restaurar el reloj.
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las reservas, el usuario y el área de prueba.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_50
    - consultas_lectura:sum_50
    - memoria_peak_mb:sum_80
    - memoria_final_mb:sum_90

#### Notas:
> La página Mis solicitudes (US-09) se mide con el caso, porque allí se muestran la franja y los avisos; un cambio de esa página cambia también las métricas de este caso.
>
> Ajuste de salud: Mis solicitudes oculta desde `2205b5c` (#74) el botón de nueva solicitud a quien tiene una sanción, y marca desde `ca92549` (US-06) las solicitudes en disputa: +3 consultas cada uno en tres cargas de la página, 6 de las +12 de `consultas_db` y `consultas_lectura`. La otra mitad la trae `e3aaafc`, que es de US-03 (la alerta y su lectura repetida, Observación QA de AC2-002), y no se descuenta. `8849f74` (US-15, el check-out que lee `con_detalle()`) y `ca92549` traen +86,2 de los +101,5 KB de `memoria_peak_mb` y +109,3 de los +127,4 KB de `memoria_final_mb`. Las etiquetas `consultas_db:sum_50`, `consultas_lectura:sum_50`, `memoria_peak_mb:sum_80` y `memoria_final_mb:sum_90` descuentan esa parte. Quitar cada ajuste cuando la métrica dé 100 sin él.

### [AC4-005]
> **Firma Implementación:** `test_ac4_005_confirmar_y_cancelar_a_la_vez`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes siguiente a las 10:00 durante todo el caso: "hoy" es ese lunes y "a dos días", el miércoles.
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
    - Restaurar el reloj.
    - Cerrar sesión y limpiar cookies de ambos clientes HTTP.
    - Eliminar las reservas, el usuario y el área de prueba.
    - ===================
8. **Etiquetas:**
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_90

#### Notas:
> La simultaneidad se reproduce en secuencia entre dos pestañas. `cancelar_solicitud` bloquea la fila y `confirmar_solicitud` es un UPDATE condicionado, así que en producción una espera a la otra.
>
> Ajuste de salud: `8849f74` (US-15) hace que `con_detalle()` lea también el check-out, que US-03 no usa. Trae +17,5 de los +19,2 KB de `memoria_peak_mb` y +14,8 de los +15,7 KB de `memoria_final_mb`. Las etiquetas `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90` descuentan esa parte. Quitar cada ajuste cuando la métrica dé 100 sin él.
