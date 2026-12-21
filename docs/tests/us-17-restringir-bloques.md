# Documentación de Pruebas: US-17: Restringir bloques

## Historia de Usuario
> **Como** administrador,
<br>
> **Quiero** bloquear bloques por mantención, feriados o eventos,
<br>
> **Para** impedir que se soliciten horarios en que la sala no está disponible.

---

**Ruta Implementación:** `src/agenda/tests/test_restringir_bloques.py`

## Criterios de Aceptación
- **AC1: Bloqueo de un bloque, un día o un rango con su motivo:** El administrador debe poder bloquear un bloque, un día completo o un rango de fechas, indicando el motivo: mantención, feriado o evento.
  - **[001]:** Bloqueo de un día completo con el motivo Evento (confirmar el flujo principal en que el administrador bloquea todos los bloques de una fecha indicando el motivo y el sistema lo confirma)
  - **[002]:** Recuadro para bloquear un día con sus opciones y sus motivos (verificar que el administrador puede elegir entre todo el día, un bloque o varios días, y entre Mantención, Feriado y Evento, con cada campo rotulado)
  - **[003]:** Bloqueo de un solo bloque con el motivo Mantención (garantizar que se bloquea solo el bloque elegido de esa fecha y no los demás bloques del día)
  - **[004]:** Bloqueo de un rango de fechas con el motivo Feriado (comprobar que el bloqueo cubre desde el primer hasta el último día del rango, ambos incluidos, y ningún día fuera de él)
  - **[005]:** Motivo vacío o distinto de mantención, feriado o evento (impedir que se registre un bloqueo sin uno de los tres motivos, aunque se eludan los controles del navegador)
  - **[006]:** Rango con el término anterior al inicio (impedir que se registre un bloqueo con un rango de fechas invertido)
  - **[007]:** Doble envío del mismo bloqueo (prevenir que un doble clic en «Bloquear» registre dos bloqueos iguales)
  - **[008]:** Bloqueo sin sesión o con una cuenta que no es administradora (impedir que alguien sin sesión, un solicitante o un validador bloquee la sala)
  - **[009]:** Bloqueo sin token CSRF (impedir que una página de terceros bloquee la sala en nombre del administrador)
- **AC2: Bloques bloqueados distinguidos en el calendario de cada rol:** Los bloques bloqueados deben aparecer distinguidos visualmente en el calendario de todos los roles.
  - **[001]:** Bloque bloqueado en la vista semanal del administrador (confirmar el flujo principal en que el bloque bloqueado se ve distinto del bloque libre del mismo día)
  - **[002]:** Bloque bloqueado en el panel del validador (verificar que el validador ve marcado el bloque bloqueado y sin marca el bloque libre)
  - **[003]:** Bloque bloqueado en los bloques del día del solicitante (verificar que el solicitante ve el bloque bloqueado, marcado y distinto del disponible)
  - **[004]:** Bloque bloqueado en los bloques del día del personal de apoyo (verificar que el personal de apoyo ve el bloqueo del día aunque ese día no tenga reservas)
  - **[005]:** Mismo bloque de la jornada en la semana siguiente (garantizar que el bloqueo de una fecha marca el bloque solo en esa fecha y no en las demás semanas)
- **AC3: Bloque bloqueado sin solicitud ni aprobación:** Un bloque bloqueado no debe poder solicitarse ni aprobarse.
  - **[001]:** Bloque bloqueado enviado en el paso 1 de la solicitud (confirmar el flujo principal en que el sistema rechaza un bloque bloqueado aunque se envíe eludiendo el calendario)
  - **[002]:** Bloqueo creado entre el paso 1 y el envío de la solicitud (impedir que se registre una solicitud por un bloque que se bloqueó mientras el solicitante completaba el formulario)
  - **[003]:** Aprobación de una solicitud pendiente cuyo bloque se bloqueó (impedir que el validador apruebe una solicitud en un bloque bloqueado y que la solicitud cambie de estado)
- **AC4: Advertencia y aviso a las reservas aprobadas afectadas:** Si el bloqueo afecta reservas ya aprobadas, el sistema debe advertirlo antes de confirmar y notificar a los solicitantes afectados.
  - **[001]:** Bloqueo sobre una reserva aprobada (confirmar el flujo principal en que el sistema no guarda el bloqueo a la primera y le muestra al administrador la reserva afectada antes de confirmar)
  - **[002]:** Confirmación del bloqueo con una reserva afectada (garantizar que al confirmar se guarda el bloqueo y se envía un correo al solicitante afectado con la fecha y el horario de su reserva)
  - **[003]:** Reservas aprobadas de varios solicitantes junto a solicitudes no afectadas (asegurar que se advierte y se avisa una sola vez a cada afectado, y a nadie con una reserva cancelada o fuera del bloqueo)
  - **[004]:** Reserva aprobada nueva entre la advertencia y la confirmación (impedir que se guarde el bloqueo sin advertir una reserva afectada que el administrador no vio)
- **AC5: Levantamiento de un bloqueo:** El administrador debe poder levantar un bloqueo, devolviendo el bloque a estado disponible.
  - **[001]:** Levantamiento de un bloqueo vigente (confirmar el flujo principal en que el bloque vuelve a estar disponible para solicitarse en esa fecha)
  - **[002]:** Levantamiento de un bloqueo ya levantado (impedir que un segundo levantamiento, por un doble clic o por otro administrador, cambie el registro del primero)
  - **[003]:** Levantamiento sin sesión o con una cuenta que no es administradora (impedir que alguien sin sesión, un solicitante o un validador levante un bloqueo)
- **AC6: Registro de bloqueos y levantamientos:** Cada bloqueo y cada levantamiento debe registrarse con el administrador, la fecha y el motivo.
  - **[001]:** Registro de un bloqueo con su administrador, su fecha y su motivo (confirmar el flujo principal en que el bloqueo queda guardado y listado en el registro con quién lo hizo, cuándo y por qué)
  - **[002]:** Registro de un levantamiento hecho por otro administrador (garantizar que el levantamiento queda con su propio administrador, fecha y motivo, y que el bloqueo conserva los suyos)
  - **[003]:** Levantamiento sin motivo (impedir que un bloqueo se levante sin que quede registrado el motivo)
  - **[004]:** Responsable enviado en el formulario del bloqueo (impedir que el registro atribuya el bloqueo a un administrador distinto del que tiene la sesión)
- **AC7: Motivo visible para el solicitante:** El motivo del bloqueo debe ser visible para el solicitante, para que entienda por qué no puede pedir ese horario.
  - **[001]:** Motivo y detalle del bloqueo de un bloque en el paso 1 de la solicitud (confirmar el flujo principal en que el solicitante lee por qué no puede pedir el bloque bloqueado)
  - **[002]:** Motivo de un día completo bloqueado en el paso 1 de la solicitud (verificar que el solicitante ve el motivo aunque el día bloqueado no se pueda seleccionar)
  - **[003]:** Detalle del bloqueo con código HTML o JavaScript (proteger la vista del solicitante frente a un detalle con etiquetas, que debe mostrarse como texto)

---

## Casos de Prueba

### [AC1-001]
> **Firma Implementación:** `test_ac1_001_bloqueo_de_un_dia_completo`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Un administrador con la sesión iniciada en un cliente HTTP.
    - La jornada por defecto, con los bloques del lunes de 08:10 a 09:40 y de 09:40 a 11:10.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `POST` a `/configuracion/bloqueos/` para bloquear todo el día lunes 2027-04-05 con el motivo Evento y el detalle `"Taller de profesores"`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - La respuesta confirma el bloqueo del lunes 5 de abril, todo el día, con el motivo Evento.
    - Queda registrado un único bloqueo vigente
    - con el motivo Evento y el detalle `"Taller de profesores"`.
    - El bloqueo cubre el bloque de 08:10 a 09:40 del lunes 2027-04-05
    - y el bloque de 09:40 a 11:10 del mismo día.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar el bloqueo y el usuario de prueba.
    - ===================

#### Notas:
> Flujo principal del criterio. El día tiene dos bloques para detectar un bloqueo de «todo el día» que cubra solo el primero. El reloj se fija para que la fecha sea siempre futura. El texto del aviso no lo fija el criterio: es el de docs/uso.md (Bloquear fechas de la sala).

### [AC1-002]
> **Firma Implementación:** `test_ac1_002_recuadro_con_opciones_y_motivos`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Un administrador con la sesión iniciada en un cliente HTTP.
    - La jornada por defecto, con los bloques del lunes de 08:10 a 09:40 y de 09:40 a 11:10.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a la vista mensual `/configuracion/bloques/?vista=mes&desde=2027-04-05`
    - y leer el formulario `"Bloquear la sala"`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - Existe el formulario del bloqueo.
    - Su grupo `"Qué bloquear"` ofrece las opciones `"Todo el día"`, `"Un bloque"` y `"Varios días"`,
    - cada una con un `<label>` asociado a su `<input>`.
    - Su grupo `"Motivo"` ofrece mantención, feriado y evento, sin distinguir mayúsculas, y ningún otro motivo,
    - cada uno con un `<label>` asociado a su `<input>`.
    - Existe un campo rotulado `"Bloque"` para elegir el bloque
    - y otro rotulado `"Hasta"` para la fecha de término.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar cualquier bloqueo registrado y el usuario de prueba.
    - ===================

#### Notas:
> Los motivos los fija el criterio, en minúsculas: se comparan sin distinguir mayúsculas. Los nombres de las tres opciones de «Qué bloquear» son los de docs/uso.md, porque el criterio dice qué se puede bloquear pero no cómo se rotula. Las opciones son grupos de botones de radio: el grupo se rotula con su `<legend>` y cada opción con un `<label>` asociado a su `<input>`, por `for` o envolviéndolo, que en HTML son equivalentes. Por eso no se exige `<label for>` como en un campo suelto (docs/pruebas.md, 2.3).

### [AC1-003]
> **Firma Implementación:** `test_ac1_003_bloqueo_de_un_solo_bloque`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Un administrador con la sesión iniciada en un cliente HTTP.
    - La jornada por defecto, con los bloques del lunes de 08:10 a 09:40 y de 09:40 a 11:10.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `POST` a `/configuracion/bloqueos/` para bloquear el bloque de 08:10 a 09:40 del lunes 2027-04-05 con el motivo Mantención.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - Queda registrado un único bloqueo vigente
    - con el motivo Mantención.
    - El bloqueo cubre el bloque de 08:10 a 09:40 del lunes 2027-04-05
    - y no cubre el bloque de 09:40 a 11:10 del mismo día.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar el bloqueo y el usuario de prueba.
    - ===================

#### Notas:
> El segundo bloque del día es el control: un bloqueo de un bloque que deje fuera el día entero haría fallar el último guion.

### [AC1-004]
> **Firma Implementación:** `test_ac1_004_bloqueo_de_un_rango_de_fechas`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Un administrador con la sesión iniciada en un cliente HTTP.
    - La jornada por defecto, con el bloque de 08:10 a 09:40 de lunes a viernes.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `POST` a `/configuracion/bloqueos/` para bloquear varios días, del martes 2027-04-06 al jueves 2027-04-08, con el motivo Feriado.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - Queda registrado un único bloqueo vigente
    - con el motivo Feriado.
    - El bloqueo cubre el bloque de 08:10 a 09:40 el martes 2027-04-06, el primer día del rango,
    - el miércoles 2027-04-07
    - y el jueves 2027-04-08, el último día del rango.
    - No cubre el lunes 2027-04-05, el día anterior al rango,
    - ni el viernes 2027-04-09, el día siguiente.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar el bloqueo y el usuario de prueba.
    - ===================

#### Notas:
> Valores límite del rango: el primer y el último día dentro, y los días hábiles justo antes y justo después fuera. El rango empieza un martes para que el día anterior también tenga jornada.

### [AC1-005]
> **Firma Implementación:** `test_ac1_005_motivo_vacio_o_fuera_de_la_lista`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Un administrador con la sesión iniciada en un cliente HTTP.
    - La jornada por defecto, con los bloques del lunes de 08:10 a 09:40 y de 09:40 a 11:10.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `POST` a `/configuracion/bloqueos/` para bloquear todo el día lunes 2027-04-05 sin motivo.
    - Realizar `POST` a `/configuracion/bloqueos/` para bloquear todo el día lunes 2027-04-05 con el motivo `"vacaciones"`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Ninguna de las dos respuestas confirma un bloqueo.
    - No queda ningún bloqueo registrado.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar cualquier bloqueo registrado y el usuario de prueba.
    - ===================

#### Notas:
> Las dos peticiones eluden el navegador: la primera sin el campo del motivo y la segunda con un valor que el formulario no ofrece. Fallan por la misma regla (el motivo es uno de los tres), por eso van en un solo caso.

### [AC1-006]
> **Firma Implementación:** `test_ac1_006_rango_con_termino_anterior_al_inicio`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Un administrador con la sesión iniciada en un cliente HTTP.
    - La jornada por defecto, con el bloque de 08:10 a 09:40 de lunes a viernes.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `POST` a `/configuracion/bloqueos/` para bloquear varios días desde el miércoles 2027-04-07 hasta el lunes 2027-04-05, con el motivo Mantención.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta no confirma un bloqueo.
    - No queda ningún bloqueo registrado.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar cualquier bloqueo registrado y el usuario de prueba.
    - ===================

#### Notas:
> Supuesto: un rango invertido se rechaza; el sistema no lo da vuelta por su cuenta. Ni el criterio ni docs/uso.md lo dicen.

### [AC1-007]
> **Firma Implementación:** `test_ac1_007_doble_envio_del_mismo_bloqueo`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Un administrador con la sesión iniciada en un cliente HTTP.
    - La jornada por defecto, con los bloques del lunes de 08:10 a 09:40 y de 09:40 a 11:10.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar dos veces seguidas el mismo `POST` a `/configuracion/bloqueos/` para bloquear todo el día lunes 2027-04-05 con el motivo Evento.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La primera respuesta confirma el bloqueo
    - y la segunda no.
    - Queda registrado un único bloqueo.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar el bloqueo y el usuario de prueba.
    - ===================

#### Notas:
> El doble clic se reproduce con dos peticiones en secuencia: la segunda usa la pantalla de antes del primer envío. docs/uso.md dice que no se puede bloquear algo que ya está bloqueado entero.

### [AC1-008]
> **Firma Implementación:** `test_ac1_008_bloqueo_sin_rol_de_administrador`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Un cliente HTTP sin sesión.
    - Un solicitante con la sesión iniciada en otro cliente HTTP.
    - Un validador con la sesión iniciada en un tercer cliente HTTP.
    - La jornada por defecto, con los bloques del lunes de 08:10 a 09:40 y de 09:40 a 11:10.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Desde cada cliente, realizar `POST` a `/configuracion/bloqueos/` para bloquear todo el día lunes 2027-04-05 con el motivo Evento.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Las tres respuestas rechazan la petición: redirigen (`302`) o la prohíben (`403`).
    - No queda ningún bloqueo registrado.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión de los tres clientes HTTP.
    - Restaurar el reloj.
    - Eliminar cualquier bloqueo registrado y los usuarios de prueba.
    - ===================

#### Notas:
> El validador también aprueba y rechaza, pero bloquear es del administrador según el criterio.

### [AC1-009]
> **Firma Implementación:** `test_ac1_009_bloqueo_sin_token_csrf`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Un administrador con la sesión iniciada en un cliente HTTP que exige el token CSRF.
    - La jornada por defecto, con los bloques del lunes de 08:10 a 09:40 y de 09:40 a 11:10.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `POST` a `/configuracion/bloqueos/` sin token CSRF para bloquear todo el día lunes 2027-04-05 con el motivo Evento.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `403 Forbidden`.
    - No queda ningún bloqueo registrado.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar cualquier bloqueo registrado y el usuario de prueba.
    - ===================
8. **Etiquetas:**
    - sin_db

#### Notas:
> El cliente de pruebas de Django no revisa el token salvo que se le pida: por eso el Setup lo exige.

### [AC2-001]
> **Firma Implementación:** `test_ac2_001_vista_semanal_del_administrador`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Un administrador con la sesión iniciada en un cliente HTTP.
    - La jornada por defecto, con los bloques del lunes de 08:10 a 09:40 y de 09:40 a 11:10.
    - Un bloqueo vigente del bloque de 08:10 a 09:40 del lunes 2027-04-05, con el motivo Mantención.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a la vista semanal de `/configuracion/bloques/` en la semana del lunes 2027-04-05
    - y leer los bloques de la columna del lunes.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - El bloque de 08:10 a 09:40 aparece marcado como bloqueado.
    - El bloque de 09:40 a 11:10 aparece sin la marca de bloqueado.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar el bloqueo y el usuario de prueba.
    - ===================

#### Notas:
> Flujo principal del criterio. «Distinguido visualmente» se lee como una marca en el HTML que solo tiene el bloque bloqueado; el bloque libre del mismo día es el control.

### [AC2-002]
> **Firma Implementación:** `test_ac2_002_panel_del_validador`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Un validador con la sesión iniciada en un cliente HTTP.
    - Un área activa y un solicitante de esa área.
    - La jornada por defecto, con los bloques del lunes de 08:10 a 09:40 y de 09:40 a 11:10.
    - Un bloqueo vigente del bloque de 08:10 a 09:40 del lunes 2027-04-05, con el motivo Mantención.
    - Una solicitud en revisión para el bloque de 09:40 a 11:10 del lunes 2027-04-05, para que el panel llegue a esa semana.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` al panel `/validador/`
    - y leer los datos que el panel dibuja para el lunes 2027-04-05.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - El bloque de 08:10 a 09:40 del lunes figura como bloqueado.
    - El bloque de 09:40 a 11:10 del lunes no figura como bloqueado.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar la solicitud, el bloqueo, los usuarios y el área de prueba.
    - ===================

#### Notas:
> docs/uso.md (Leer el panel) dice que un bloque bloqueado se ve rayado en el panel del validador. El panel abre en la semana actual y llega hasta la última con pendientes: la solicitud del otro bloque es la que trae la semana del 5 de abril. El panel se dibuja en el navegador con los datos que entrega la página (`datos-panel`): el caso lee esos datos.

### [AC2-003]
> **Firma Implementación:** `test_ac2_003_bloques_del_dia_del_solicitante`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Un área activa y un solicitante de esa área, con la sesión iniciada en un cliente HTTP.
    - La jornada por defecto, con los bloques del lunes de 08:10 a 09:40 y de 09:40 a 11:10.
    - Un bloqueo vigente del bloque de 08:10 a 09:40 del lunes 2027-04-05, con el motivo Mantención.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/solicitar/bloques/?fecha=2027-04-05`
    - y leer los bloques del día.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - El bloque de 09:40 a 11:10 aparece como disponible.
    - El bloque de 08:10 a 09:40 aparece en la lista
    - marcado como bloqueado.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar el bloqueo, el usuario y el área de prueba.
    - ===================

#### Notas:
> Supuesto: «aparecer distinguidos» se lee de forma literal, así que el bloque bloqueado tiene que aparecer, marcado. docs/uso.md (Solicitar una reserva) dice hoy que los bloques bloqueados no aparecen en el paso 1. Si el equipo decide que basta con ocultarlos, el caso cambia: conviene un ADR. Que no se pueda elegir lo prueba AC3.

### [AC2-004]
> **Firma Implementación:** `test_ac2_004_bloques_del_dia_del_personal_de_apoyo`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Un personal de apoyo con la sesión iniciada en un cliente HTTP.
    - La jornada por defecto, con los bloques del lunes de 08:10 a 09:40 y de 09:40 a 11:10.
    - Un bloqueo vigente del bloque de 08:10 a 09:40 del lunes 2027-04-05, con el motivo Mantención.
    - Ninguna reserva para ese día.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/apoyo/?fecha=2027-04-05`
    - y leer el contenido de la página.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - La página muestra el bloque de 08:10 a 09:40 marcado como bloqueado.
    - La página no marca como bloqueado el bloque de 09:40 a 11:10.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar el bloqueo y el usuario de prueba.
    - ===================

#### Notas:
> El calendario del personal de apoyo es la vista de bloques del día de US-14. Sin reservas ese día, el bloqueo es lo único que la página tiene que distinguir: así se prueba que no depende de que haya una reserva cancelada por él.

### [AC2-005]
> **Firma Implementación:** `test_ac2_005_mismo_bloque_en_la_semana_siguiente`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Un administrador con la sesión iniciada en un cliente HTTP.
    - La jornada por defecto, con los bloques del lunes de 08:10 a 09:40 y de 09:40 a 11:10.
    - Un bloqueo vigente del bloque de 08:10 a 09:40 del lunes 2027-04-05, con el motivo Mantención.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a la vista semanal de `/configuracion/bloques/` en la semana del lunes 2027-04-12
    - y leer los bloques de la columna del lunes.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - El bloque de 08:10 a 09:40 del lunes 2027-04-12 aparece sin la marca de bloqueado.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar el bloqueo y el usuario de prueba.
    - ===================

#### Notas:
> El bloque de la jornada se repite todas las semanas y el bloqueo vale para una fecha. Un bloqueo aplicado al día de la semana en vez de a la fecha marcaría también este lunes.

### [AC3-001]
> **Firma Implementación:** `test_ac3_001_bloque_bloqueado_en_el_paso_1`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Un área activa y un solicitante de esa área, con la sesión iniciada en un cliente HTTP.
    - La jornada por defecto, con los bloques del lunes de 08:10 a 09:40 y de 09:40 a 11:10.
    - Un bloqueo vigente del bloque de 08:10 a 09:40 del lunes 2027-04-05, con el motivo Mantención.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `POST` al paso 1 de `/solicitar/` con la fecha 2027-04-05 y el bloque de 08:10 a 09:40.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`
    - y vuelve a mostrar el paso 1 con el aviso `"Uno o más de los bloques seleccionados ya no están disponibles. Por favor, selecciona otros."`
    - La respuesta no avanza al paso 2.
    - No queda ninguna solicitud registrada.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar el bloqueo, el usuario y el área de prueba.
    - ===================

#### Notas:
> Flujo principal del criterio. La petición elude el calendario, que no ofrece el bloque para elegirlo: así se prueba la regla del servidor y no solo la pantalla.

### [AC3-002]
> **Firma Implementación:** `test_ac3_002_bloqueo_creado_antes_del_envio`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Un área activa y un solicitante de esa área, con la sesión iniciada en un cliente HTTP.
    - Los términos y condiciones publicados.
    - La jornada por defecto, con los bloques del lunes de 08:10 a 09:40 y de 09:40 a 11:10.
    - El solicitante completa el paso 1 con la fecha 2027-04-05 y el bloque de 08:10 a 09:40
    - y el paso 2 con un motivo y una persona en sala.
    - Un bloqueo vigente de varios días, del lunes 2027-04-05 al martes 2027-04-06, con el motivo Evento.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `POST` al paso 3 de `/solicitar/` aceptando los términos y condiciones.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta no muestra `"Solicitud completa"`.
    - No queda ninguna solicitud registrada.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar el bloqueo, el usuario y el área de prueba.
    - ===================

#### Notas:
> El bloqueo llega después de elegir el bloque y antes del envío: el envío final tiene que volver a revisar. Es un bloqueo de varios días que empieza en la fecha pedida, para cubrir también ese modo.

### [AC3-003]
> **Firma Implementación:** `test_ac3_003_aprobacion_de_una_solicitud_en_un_bloque_bloqueado`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Un validador con la sesión iniciada en un cliente HTTP.
    - Un área activa y un solicitante de esa área.
    - La jornada por defecto, con los bloques del lunes de 08:10 a 09:40 y de 09:40 a 11:10.
    - Una solicitud del solicitante, en revisión, para el bloque de 08:10 a 09:40 del lunes 2027-04-05.
    - Un bloqueo vigente del bloque de 08:10 a 09:40 del lunes 2027-04-05, con el motivo Mantención.
    - Bandeja de correo de prueba vacía.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `POST` a `/validador/resolver/` para aprobar la solicitud.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta rechaza la aprobación (`400 Bad Request`) con el aviso `"La sala está bloqueada a las 08:10 (Mantención). No se puede aprobar: recházala."`
    - La solicitud sigue en revisión
    - y sin validador que la resolviera.
    - No se envió ningún correo.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Vaciar la bandeja de correo de prueba.
    - Eliminar la solicitud, el bloqueo, los usuarios y el área de prueba.
    - ===================

#### Notas:
> La solicitud se envió antes del bloqueo, que es como llega al validador una solicitud en un bloque bloqueado. La petición va directo al servidor: la pantalla del validador también avisa, pero el criterio pide que no se pueda aprobar.

### [AC4-001]
> **Firma Implementación:** `test_ac4_001_advertencia_de_una_reserva_afectada`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Un administrador con la sesión iniciada en un cliente HTTP.
    - Un área activa y la solicitante Ana de esa área.
    - La jornada por defecto, con los bloques del lunes de 08:10 a 09:40 y de 09:40 a 11:10.
    - Una reserva aprobada de Ana para el bloque de 08:10 a 09:40 del lunes 2027-04-05.
    - Bandeja de correo de prueba vacía.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `POST` a `/configuracion/bloqueos/` para bloquear todo el día lunes 2027-04-05 con el motivo Evento.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - La respuesta no confirma el bloqueo
    - y lista la reserva de Ana del bloque de 08:10 a 09:40 como afectada.
    - Ofrece el botón `"Bloquear y avisar"`.
    - No queda ningún bloqueo registrado.
    - No se envió ningún correo.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Vaciar la bandeja de correo de prueba.
    - Eliminar cualquier bloqueo registrado, la reserva, los usuarios y el área de prueba.
    - ===================

#### Notas:
> Flujo principal del criterio: advertir antes de confirmar. El botón «Bloquear y avisar» es el de docs/uso.md.

### [AC4-002]
> **Firma Implementación:** `test_ac4_002_confirmacion_con_aviso_al_afectado`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Un administrador con la sesión iniciada en un cliente HTTP.
    - Un área activa y la solicitante Ana de esa área.
    - La jornada por defecto, con los bloques del lunes de 08:10 a 09:40 y de 09:40 a 11:10.
    - Una reserva aprobada de Ana para el bloque de 08:10 a 09:40 del lunes 2027-04-05.
    - El administrador ya pidió bloquear todo el día lunes 2027-04-05 con el motivo Evento y recibió la advertencia con la reserva de Ana.
    - Bandeja de correo de prueba vacía.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `POST` a `/configuracion/bloqueos/` con el mismo bloqueo, confirmando la reserva advertida.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - Queda registrado un único bloqueo vigente.
    - Se envió un solo correo,
    - dirigido a Ana,
    - que menciona la fecha de la reserva, `"lunes 5 de abril"`,
    - y su horario, `"08:10–09:40"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Vaciar la bandeja de correo de prueba.
    - Eliminar el bloqueo, la reserva, los usuarios y el área de prueba.
    - ===================

#### Notas:
> La advertencia es del Setup: aquí se mide la confirmación. El criterio pide notificar sin decir por qué medio; docs/uso.md dice que el aviso es por correo. El correo debe decir qué reserva pierde Ana para que la notificación sirva.

### [AC4-003]
> **Firma Implementación:** `test_ac4_003_aviso_solo_a_cada_afectado`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Un administrador con la sesión iniciada en un cliente HTTP.
    - Un área activa y los solicitantes Ana, Beto, Dani y Eva de esa área.
    - La jornada por defecto, con los bloques del lunes de 08:10 a 09:40, de 09:40 a 11:10 y de 11:10 a 12:40, y el del martes de 08:10 a 09:40.
    - Dos reservas aprobadas de Ana para el lunes 2027-04-05: de 08:10 a 09:40 y de 09:40 a 11:10.
    - Una reserva de Dani, aprobada y después cancelada, para el bloque de 11:10 a 12:40 del lunes 2027-04-05.
    - Una reserva aprobada de Beto para el bloque de 11:10 a 12:40 del lunes 2027-04-05.
    - Una reserva aprobada de Eva para el bloque de 08:10 a 09:40 del martes 2027-04-06.
    - Bandeja de correo de prueba vacía.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `POST` a `/configuracion/bloqueos/` para bloquear todo el día lunes 2027-04-05 con el motivo Evento
    - y leer las reservas afectadas que lista la respuesta.
    - Realizar `POST` a `/configuracion/bloqueos/` con el mismo bloqueo, confirmando las reservas advertidas.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La advertencia lista las dos reservas de Ana y la de Beto.
    - La advertencia no lista a Dani ni a Eva.
    - Queda registrado un único bloqueo vigente.
    - Se enviaron dos correos: uno a Ana y uno a Beto.
    - El correo de Ana menciona sus dos horarios, `"08:10–09:40"` y `"09:40–11:10"`.
    - Ningún correo va a Dani ni a Eva.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Vaciar la bandeja de correo de prueba.
    - Eliminar el bloqueo, las solicitudes, los usuarios y el área de prueba.
    - ===================

#### Notas:
> Dani (cancelada) y Eva (otra fecha) son los controles de «reservas ya aprobadas» y de «afectados». Una solicitud en revisión no es control: el criterio no dice si se advierte a quien todavía no tiene la reserva aprobada, y el sistema la advierte y la rechaza (docs/diagramas.md). Ana tiene dos reservas para detectar dos correos a la misma persona. Las dos peticiones van en Ejecución porque el caso mide que la advertencia y el aviso coincidan. Qué pasa con las reservas afectadas (si quedan canceladas) no lo dice el criterio y no se prueba.

### [AC4-004]
> **Firma Implementación:** `test_ac4_004_reserva_nueva_antes_de_confirmar`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Un administrador con la sesión iniciada en un cliente HTTP.
    - Un área activa y los solicitantes Ana y Beto de esa área.
    - La jornada por defecto, con los bloques del lunes de 08:10 a 09:40 y de 09:40 a 11:10.
    - Una reserva aprobada de Ana para el bloque de 08:10 a 09:40 del lunes 2027-04-05.
    - El administrador ya pidió bloquear todo el día lunes 2027-04-05 con el motivo Evento y recibió la advertencia con la reserva de Ana.
    - Después de la advertencia, se aprueba una reserva de Beto para el bloque de 09:40 a 11:10 del lunes 2027-04-05.
    - Bandeja de correo de prueba vacía.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `POST` a `/configuracion/bloqueos/` con el mismo bloqueo, confirmando solo la reserva de Ana.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - La respuesta no confirma el bloqueo
    - y lista como afectadas la reserva de Ana y la de Beto.
    - No queda ningún bloqueo registrado.
    - No se envió ningún correo.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Vaciar la bandeja de correo de prueba.
    - Eliminar cualquier bloqueo registrado, las reservas, los usuarios y el área de prueba.
    - ===================

#### Notas:
> «Advertirlo antes de confirmar» se lee como advertir todo lo que el bloqueo afecta en el momento de confirmar. docs/diagramas.md dice que si las reservas cambiaron entre medio se vuelven a mostrar.

### [AC5-001]
> **Firma Implementación:** `test_ac5_001_levantamiento_de_un_bloqueo_vigente`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Un administrador con la sesión iniciada en un cliente HTTP.
    - Un área activa y un solicitante de esa área, con la sesión iniciada en otro cliente HTTP.
    - La jornada por defecto, con los bloques del lunes de 08:10 a 09:40 y de 09:40 a 11:10.
    - Un bloqueo vigente del bloque de 08:10 a 09:40 del lunes 2027-04-05, con el motivo Mantención.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como administrador, realizar `POST` a `/configuracion/bloqueos/` para levantar el bloqueo con el motivo `"Se reprogramó la mantención"`.
    - Como solicitante, realizar `GET` a `/solicitar/bloques/?fecha=2027-04-05`
    - y leer los bloques del día.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta del levantamiento retorna código HTTP `200 OK`
    - y confirma que se levantó el bloqueo.
    - El bloqueo ya no está vigente.
    - El bloque de 08:10 a 09:40 aparece como disponible para el solicitante
    - y sin la marca de bloqueado.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión de los dos clientes HTTP.
    - Restaurar el reloj.
    - Eliminar el bloqueo, los usuarios y el área de prueba.
    - ===================

#### Notas:
> Flujo principal del criterio. «Estado disponible» se comprueba donde importa: el solicitante puede volver a elegir el bloque en esa fecha.

### [AC5-002]
> **Firma Implementación:** `test_ac5_002_levantamiento_de_un_bloqueo_ya_levantado`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Dos administradores, Ana y Beto; Beto con la sesión iniciada en un cliente HTTP.
    - La jornada por defecto, con los bloques del lunes de 08:10 a 09:40 y de 09:40 a 11:10.
    - Un bloqueo del bloque de 08:10 a 09:40 del lunes 2027-04-05, con el motivo Mantención,
    - que Ana levantó a las 14:00 con el motivo `"Primer levantamiento"`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Beto, realizar `POST` a `/configuracion/bloqueos/` para levantar el mismo bloqueo con el motivo `"Segundo levantamiento"`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta no confirma que se levantó el bloqueo.
    - El bloqueo sigue levantado por Ana
    - con el motivo `"Primer levantamiento"`
    - y la hora del primer levantamiento, las 14:00.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar el bloqueo y los usuarios de prueba.
    - ===================

#### Notas:
> Reproduce el doble clic y a dos administradores levantando el mismo bloqueo: el segundo usa la pantalla de antes. El primer levantamiento es del Setup y ocurre una hora antes que la Ejecución, para que su fecha se distinga.

### [AC5-003]
> **Firma Implementación:** `test_ac5_003_levantamiento_sin_rol_de_administrador`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Un cliente HTTP sin sesión.
    - Un solicitante con la sesión iniciada en otro cliente HTTP.
    - Un validador con la sesión iniciada en un tercer cliente HTTP.
    - La jornada por defecto, con los bloques del lunes de 08:10 a 09:40 y de 09:40 a 11:10.
    - Un bloqueo vigente del bloque de 08:10 a 09:40 del lunes 2027-04-05, con el motivo Mantención.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Desde cada cliente, realizar `POST` a `/configuracion/bloqueos/` para levantar el bloqueo con el motivo `"Ya no hace falta"`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Las tres respuestas rechazan la petición: redirigen (`302`) o la prohíben (`403`).
    - El bloqueo sigue vigente.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión de los tres clientes HTTP.
    - Restaurar el reloj.
    - Eliminar el bloqueo y los usuarios de prueba.
    - ===================

#### Notas:
>

### [AC6-001]
> **Firma Implementación:** `test_ac6_001_registro_de_un_bloqueo`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - La administradora Ana Rojas, `ana@uach.cl`, con la sesión iniciada en un cliente HTTP.
    - La jornada por defecto, con los bloques del lunes de 08:10 a 09:40 y de 09:40 a 11:10.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `POST` a `/configuracion/bloqueos/` para bloquear todo el día lunes 2027-04-05 con el motivo Evento y el detalle `"Taller de profesores"`.
    - Realizar `GET` a la vista mensual de `/configuracion/bloques/` de abril de 2027
    - y leer el registro de bloqueos.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El bloqueo queda registrado a nombre de Ana Rojas,
    - con la fecha y hora del registro, el miércoles 2027-03-10 a las 15:00,
    - y con el motivo Evento.
    - El registro de la vista mensual tiene una entrada del bloqueo del lunes 5 de abril
    - con el motivo Evento,
    - el correo de Ana, `ana@uach.cl`,
    - y la fecha del registro, `10/03/2027 15:00`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar el bloqueo y el usuario de prueba.
    - ===================

#### Notas:
> Flujo principal del criterio. Supuesto: «la fecha» es la del registro (cuándo se bloqueó), no la fecha bloqueada, que ya está en el bloqueo. Conviene confirmarlo en un ADR. El registro visible es el de «Registro (…)» de la vista mensual, según docs/uso.md. El administrador se identifica en el registro por su correo, como lo muestra el proyecto.

### [AC6-002]
> **Firma Implementación:** `test_ac6_002_registro_del_levantamiento_por_otro_administrador`

1. **Setup (Precondiciones):**
    - ===================
    - Dos administradores, Ana Rojas (`ana@uach.cl`) y Beto Soto (`beto@uach.cl`).
    - La jornada por defecto, con los bloques del lunes de 08:10 a 09:40 y de 09:40 a 11:10.
    - Un bloqueo vigente del bloque de 08:10 a 09:40 del lunes 2027-04-05, con el motivo Mantención, que Ana registró el lunes 2027-03-08 a las 10:00.
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Beto con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `POST` a `/configuracion/bloqueos/` para levantar el bloqueo con el motivo `"Se reprogramó la mantención"`.
    - Realizar `GET` a la vista mensual de `/configuracion/bloques/` de abril de 2027
    - y leer el registro de bloqueos.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El bloqueo sigue guardado, a nombre de Ana y con la fecha del lunes 2027-03-08 a las 10:00.
    - El levantamiento queda a nombre de Beto,
    - con la fecha y hora del miércoles 2027-03-10 a las 15:00
    - y con el motivo `"Se reprogramó la mantención"`.
    - El registro de la vista mensual tiene una entrada del levantamiento con el correo de Beto y el motivo `"Se reprogramó la mantención"`
    - y conserva la entrada del bloqueo con el correo de Ana.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar el bloqueo y los usuarios de prueba.
    - ===================

#### Notas:
> Dos administradores y dos fechas distintas para detectar un levantamiento que sobrescriba los datos del bloqueo o que borre la fila.

### [AC6-003]
> **Firma Implementación:** `test_ac6_003_levantamiento_sin_motivo`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Un administrador con la sesión iniciada en un cliente HTTP.
    - La jornada por defecto, con los bloques del lunes de 08:10 a 09:40 y de 09:40 a 11:10.
    - Un bloqueo vigente del bloque de 08:10 a 09:40 del lunes 2027-04-05, con el motivo Mantención.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `POST` a `/configuracion/bloqueos/` para levantar el bloqueo sin motivo.
    - Realizar `POST` a `/configuracion/bloqueos/` para levantar el bloqueo con un motivo de solo espacios.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Ninguna de las dos respuestas confirma que se levantó el bloqueo.
    - El bloqueo sigue vigente,
    - sin administrador ni fecha de levantamiento.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar el bloqueo y el usuario de prueba.
    - ===================

#### Notas:
> El criterio pide registrar el motivo de cada levantamiento: un levantamiento sin motivo no se podría registrar. Un motivo de solo espacios es un motivo vacío.

### [AC6-004]
> **Firma Implementación:** `test_ac6_004_responsable_enviado_en_el_formulario`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Dos administradores, Ana y Beto; Ana con la sesión iniciada en un cliente HTTP.
    - La jornada por defecto, con los bloques del lunes de 08:10 a 09:40 y de 09:40 a 11:10.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `POST` a `/configuracion/bloqueos/` para bloquear todo el día lunes 2027-04-05 con el motivo Evento, agregando a Beto como responsable del bloqueo.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Queda registrado un único bloqueo
    - a nombre de Ana.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar el bloqueo y los usuarios de prueba.
    - ===================

#### Notas:
> Identificador manipulado: el formulario no ofrece elegir el responsable, pero la petición lo agrega. El registro solo vale si el responsable es quien tiene la sesión.

### [AC7-001]
> **Firma Implementación:** `test_ac7_001_motivo_de_un_bloque_en_el_paso_1`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Un área activa y un solicitante de esa área, con la sesión iniciada en un cliente HTTP.
    - La jornada por defecto, con los bloques del lunes de 08:10 a 09:40 y de 09:40 a 11:10.
    - Un bloqueo vigente del bloque de 08:10 a 09:40 del lunes 2027-04-05, con el motivo Evento y el detalle `"Taller de profesores"`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` al paso 1 de `/solicitar/` en abril de 2027
    - y leer el texto de la página.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - La página dice que la sala no está disponible el lunes 5 de abril de 08:10 a 09:40,
    - con el motivo `"Evento"`
    - y el detalle `"Taller de profesores"`.
    - La página no da por bloqueado el bloque de 09:40 a 11:10 de ese día.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar el bloqueo, el usuario y el área de prueba.
    - ===================

#### Notas:
> Flujo principal del criterio. docs/uso.md dice que el detalle del bloqueo lo ve el solicitante, y el motivo es una de las tres razones de AC1. El criterio no dice dónde se ve: el caso lo busca en la página del paso 1, donde el solicitante elige el día y el bloque, sin exigir un elemento en particular.

### [AC7-002]
> **Firma Implementación:** `test_ac7_002_motivo_de_un_dia_completo_en_el_paso_1`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Un área activa y un solicitante de esa área, con la sesión iniciada en un cliente HTTP.
    - La jornada por defecto, de lunes a viernes.
    - Un bloqueo vigente de todo el día lunes 2027-04-05, con el motivo Feriado y el detalle `"Aniversario regional"`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` al paso 1 de `/solicitar/` en abril de 2027
    - y leer el texto de la página.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - La página dice que la sala no está disponible el lunes 5 de abril, todo el día,
    - con el motivo `"Feriado"`
    - y el detalle `"Aniversario regional"`.
    - La página no da por bloqueado el martes 6 de abril.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar el bloqueo, el usuario y el área de prueba.
    - ===================

#### Notas:
> Un día bloqueado entero no se puede seleccionar, así que sus bloques no se abren: el motivo tiene que verse en la página del paso 1. Dónde debe verse no lo dice el criterio, como en AC7-001.

### [AC7-003]
> **Firma Implementación:** `test_ac7_003_detalle_con_codigo_html`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Un área activa y un solicitante de esa área, con la sesión iniciada en un cliente HTTP.
    - La jornada por defecto, con los bloques del lunes de 08:10 a 09:40 y de 09:40 a 11:10.
    - Un bloqueo vigente del bloque de 08:10 a 09:40 del lunes 2027-04-05, con el motivo Evento y el detalle `<script>alert("x")</script><b>Taller</b>`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` al paso 1 de `/solicitar/` en abril de 2027
    - y leer el HTML de la respuesta.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - El detalle aparece como texto escapado, con `&lt;script&gt;`.
    - El HTML no contiene la etiqueta `<script>alert("x")</script>`
    - ni la etiqueta `<b>Taller</b>`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar el bloqueo, el usuario y el área de prueba.
    - ===================

#### Notas:
> El detalle lo escribe el administrador, pero lo leen todos los solicitantes: un detalle con código no debe ejecutarse en sus navegadores. El guion que verifica el texto escapado es el control: sin él, el caso pasaría también si el detalle no se mostrara.
