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
  - **[010]:** Bloqueo de una fecha pasada (impedir que se registre un bloqueo de un día que ya pasó, aunque se eludan los controles del navegador)
  - **[011]:** Motivo interno enviado en el formulario (impedir que se registre un bloqueo con el motivo `jornada`, que el sistema usa para sacar un bloque de una semana y que no es ninguno de los tres del criterio)
  - **[012]:** Rango con un término extremo (asegurar que un término muy lejano se rechaza con un error en vez de dejar la petición sin respuesta o terminar en un error del servidor)
- **AC2: Bloques bloqueados distinguidos en el calendario de cada rol:** Los bloques bloqueados deben aparecer distinguidos visualmente en el calendario de todos los roles.
  - **[001]:** Bloque bloqueado en la vista semanal del administrador (confirmar el flujo principal en que el bloque bloqueado se ve distinto del bloque libre del mismo día)
  - **[002]:** Bloque bloqueado en el panel del validador (verificar que el validador ve marcado el bloque bloqueado y sin marca el bloque libre)
  - **[003]:** Bloque bloqueado en los bloques del día del solicitante (verificar que el solicitante ve el bloque bloqueado, marcado y distinto del disponible)
  - **[004]:** Bloque bloqueado en los bloques del día del personal de apoyo (verificar que el personal de apoyo ve el bloqueo del día aunque ese día no tenga reservas)
  - **[005]:** Mismo bloque de la jornada en la semana siguiente (garantizar que el bloqueo de una fecha marca el bloque solo en esa fecha y no en las demás semanas)
  - **[006]:** Bloqueos en la vista mensual del administrador (verificar que la vista mensual, la que se abre por defecto, distingue un bloque bloqueado de un día bloqueado completo y de un día libre)
- **AC3: Bloque bloqueado sin solicitud ni aprobación:** Un bloque bloqueado no debe poder solicitarse ni aprobarse.
  - **[001]:** Bloque bloqueado enviado en el paso 1 de la solicitud (confirmar el flujo principal en que el sistema rechaza un bloque bloqueado aunque se envíe eludiendo el calendario)
  - **[002]:** Bloqueo creado entre el paso 1 y el envío de la solicitud (impedir que se registre una solicitud por un bloque que se bloqueó mientras el solicitante completaba el formulario)
  - **[003]:** Aprobación de una solicitud pendiente cuyo bloque se bloqueó (impedir que el validador apruebe una solicitud en un bloque bloqueado y que la solicitud cambie de estado)
- **AC4: Advertencia y aviso a las reservas aprobadas afectadas:** Si el bloqueo afecta reservas ya aprobadas, el sistema debe advertirlo antes de confirmar y, al confirmar, cancelarlas y notificar a los solicitantes afectados (ADR-G-18).
  - **[001]:** Bloqueo sobre una reserva aprobada (confirmar el flujo principal en que el sistema no guarda el bloqueo a la primera y le muestra al administrador la reserva afectada antes de confirmar)
  - **[002]:** Confirmación del bloqueo con una reserva afectada (garantizar que al confirmar se guarda el bloqueo, se cancela la reserva y se envía un correo al solicitante afectado con la fecha, el horario y el motivo)
  - **[003]:** Reservas aprobadas de varios solicitantes junto a solicitudes no afectadas (asegurar que se advierte y se avisa una sola vez a cada afectado, y a nadie con una reserva cancelada o fuera del bloqueo)
  - **[004]:** Reserva aprobada nueva entre la advertencia y la confirmación (impedir que se guarde el bloqueo sin advertir una reserva afectada que el administrador no vio)
  - **[005]:** Fallo del correo al confirmar un bloqueo (asegurar que, si el correo de un afectado no sale, los demás igual reciben el suyo y el administrador ve que el bloqueo quedó guardado)
- **AC5: Levantamiento de un bloqueo:** El administrador debe poder levantar un bloqueo, devolviendo el bloque a estado disponible.
  - **[001]:** Levantamiento de un bloqueo vigente (confirmar el flujo principal en que el bloque vuelve a estar disponible para solicitarse en esa fecha)
  - **[002]:** Levantamiento de un bloqueo ya levantado (impedir que un segundo levantamiento, por un doble clic o por otro administrador, cambie el registro del primero)
  - **[003]:** Levantamiento sin sesión o con una cuenta que no es administradora (impedir que alguien sin sesión, un solicitante o un validador levante un bloqueo)
  - **[004]:** Identificador de bloqueo manipulado (impedir que un identificador que no es un número o que no existe termine en un error del servidor al levantar)
- **AC6: Registro de bloqueos y levantamientos:** Cada bloqueo y cada levantamiento debe registrarse con el administrador, la fecha y el motivo. La fecha es la del registro: cuándo se hizo el bloqueo o el levantamiento (ADR-17-02).
  - **[001]:** Registro de un bloqueo con su administrador, su fecha y su motivo (confirmar el flujo principal en que el bloqueo queda guardado y listado en el registro con quién lo hizo, cuándo y por qué)
  - **[002]:** Registro de un levantamiento hecho por otro administrador (garantizar que el levantamiento queda con su propio administrador, fecha y motivo, y que el bloqueo conserva los suyos)
  - **[003]:** Levantamiento sin motivo (impedir que un bloqueo se levante sin que quede registrado el motivo)
  - **[004]:** Responsable enviado en el formulario del bloqueo (impedir que el registro atribuya el bloqueo a un administrador distinto del que tiene la sesión)
- **AC7: Motivo visible para el solicitante:** El motivo del bloqueo debe ser visible para el solicitante, para que entienda por qué no puede pedir ese horario.
  - **[001]:** Motivo y detalle del bloqueo de un bloque en el paso 1 de la solicitud (confirmar el flujo principal en que el solicitante lee por qué no puede pedir el bloque bloqueado)
  - **[002]:** Motivo de un día completo bloqueado en el paso 1 de la solicitud (verificar que el solicitante ve el motivo aunque el día bloqueado no se pueda seleccionar)
  - **[003]:** Detalle del bloqueo con código HTML o JavaScript (proteger la vista del solicitante frente a un detalle con etiquetas, que debe mostrarse como texto)
  - **[004]:** Motivo de un bloqueo con más de ocho vigentes (asegurar que el solicitante lee el motivo del día que mira aunque haya muchos bloqueos antes)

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
6. **Etiqueta QA (Prioridad):**
    - Baja
7. **Observación QA (Comentario):**
    - Defecto real desde `dc057b4` hasta hoy (`ca92549`): bloquear lee dos veces la jornada y valida dos veces el bloqueo: 4 de las 19 consultas de este caso repiten otra (la jornada, sus áreas y las dos restricciones de la tabla). Desde `7770bef` cuesta el doble, porque cada lectura de la jornada trae también las áreas. Se ve también en AC1-003, AC1-004, AC1-007, AC4-001 a AC4-004, AC6-001 y AC6-004.
    - Causa: `BloqueoForm.clean` (`src/agenda/forms.py`) lee la jornada para saber si queda algo que bloquear, y `_contexto` (`src/agenda/views.py`) la vuelve a leer para dibujar la respuesta. `full_clean` corre en el formulario y otra vez en `services.bloquear`.
    - Corrección: que `BloqueoForm.clean` consulte solo si existe un bloque libre en el rango, sin traer las áreas. La segunda validación protege a los otros llamadores de `bloquear` y puede quedarse.
    - Impacto: solo de rendimiento, 1 o 2 consultas de más por bloqueo. Lo nota solo el administrador al bloquear.
8. **Etiquetas:**
    - consultas_db:sum_50
    - consultas_lectura:sum_50
    - memoria_peak_mb:sum_60
    - memoria_final_mb:sum_90

#### Notas:
> Flujo principal del criterio. El día tiene dos bloques para detectar un bloqueo de «todo el día» que cubra solo el primero. El reloj se fija para que la fecha sea siempre futura. El texto del aviso no lo fija el criterio: es el de docs/uso.md (Bloquear fechas de la sala).
>
> Ajuste de salud: El caso bloquea una vez, y la respuesta dibuja la vista mensual. De las áreas de US-05 que se leen con la jornada (`7770bef`) vienen `consultas_db` y `consultas_lectura` +1 de las +2 de ese commit, `memoria_peak_mb` cerca de +109 de los +171 KB y `memoria_final_mb` +97 KB. La otra consulta y unos 62 KB del pico son de la lectura repetida de la jornada, que es de US-17 (Observación QA de AC1-001), y no se descuentan. Las etiquetas `consultas_db:sum_50`, `consultas_lectura:sum_50`, `memoria_peak_mb:sum_60` y `memoria_final_mb:sum_90` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.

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
8. **Etiquetas:**
    - consultas_db:sum_90
    - consultas_lectura:sum_90
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_90

#### Notas:
> Los motivos los fija el criterio, en minúsculas: se comparan sin distinguir mayúsculas. Los nombres de las tres opciones de «Qué bloquear» son los de docs/uso.md, porque el criterio dice qué se puede bloquear pero no cómo se rotula. Las opciones son grupos de botones de radio: el grupo se rotula con su `<legend>` y cada opción con un `<label>` asociado a su `<input>`, por `for` o envolviéndolo, que en HTML son equivalentes. Por eso no se exige `<label for>` como en un campo suelto (docs/pruebas.md, 2.3).
>
> Ajuste de salud: El caso abre la vista mensual, sin bloqueos. De las áreas de US-05 que se leen con la jornada (`7770bef`) viene toda la subida: `consultas_db` y `consultas_lectura` +1, `memoria_peak_mb` +97 KB y `memoria_final_mb` +96 KB, sin contar pasos menores que la tolerancia. Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.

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
8. **Etiquetas:**
    - consultas_db:sum_50
    - consultas_lectura:sum_50
    - memoria_peak_mb:sum_60
    - memoria_final_mb:sum_90

#### Notas:
> El segundo bloque del día es el control: un bloqueo de un bloque que deje fuera el día entero haría fallar el último guion.
>
> Ajuste de salud: El caso bloquea una vez, y la respuesta dibuja la vista mensual. De las áreas de US-05 que se leen con la jornada (`7770bef`) vienen `consultas_db` y `consultas_lectura` +1 de las +2 de ese commit, `memoria_peak_mb` cerca de +99 de los +170 KB y `memoria_final_mb` +95 KB. La otra consulta y unos 71 KB del pico son de la lectura repetida de la jornada, que es de US-17 (Observación QA de AC1-001), y no se descuentan. Las etiquetas `consultas_db:sum_50`, `consultas_lectura:sum_50`, `memoria_peak_mb:sum_60` y `memoria_final_mb:sum_90` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.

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
6. **Etiqueta QA (Prioridad):**
    - Baja
7. **Observación QA (Comentario):**
    - Defecto real desde `dc057b4` hasta hoy (`ca92549`): un rango de más de un año se describe sin el año: un bloqueo del 5 de abril de 2027 al 5 de abril de 2037 se anuncia como "del 5 al 5 de abril". Lo leen así el administrador, el registro y el solicitante.
    - Causa: `Bloqueo.periodo` (`src/agenda/models.py`, línea 245) compara el mes de los extremos y no el año.
    - Corrección: escribir el año cuando los extremos son de años distintos. Con el límite de un año de AC1-006, el caso queda casi eliminado.
    - Impacto: confunde, pero no cambia qué fechas se bloquean.
8. **Etiquetas:**
    - consultas_db:sum_50
    - consultas_lectura:sum_50
    - memoria_peak_mb:sum_60
    - memoria_final_mb:sum_90

#### Notas:
> Valores límite del rango: el primer y el último día dentro, y los días hábiles justo antes y justo después fuera. El rango empieza un martes para que el día anterior también tenga jornada.
>
> Ajuste de salud: El caso bloquea una vez, y la respuesta dibuja la vista mensual. De las áreas de US-05 que se leen con la jornada (`7770bef`) vienen `consultas_db` y `consultas_lectura` +1 de las +2 de ese commit, `memoria_peak_mb` cerca de +97 de los +171 KB y `memoria_final_mb` +96 KB. La otra consulta y unos 74 KB del pico son de la lectura repetida de la jornada, que es de US-17 (Observación QA de AC1-001), y no se descuentan. Las etiquetas `consultas_db:sum_50`, `consultas_lectura:sum_50`, `memoria_peak_mb:sum_60` y `memoria_final_mb:sum_90` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.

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
    - Las dos respuestas retornan código HTTP `200 OK`.
    - La primera muestra el error `"Elige el motivo: mantención, feriado o evento."`
    - y la segunda muestra un error del formulario.
    - Ninguna de las dos respuestas confirma un bloqueo.
    - No queda ningún bloqueo registrado.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar cualquier bloqueo registrado y el usuario de prueba.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Media
7. **Observación QA (Comentario):**
    - Defecto real desde `8d11c4c` hasta hoy (`ca92549`): un `POST` con el motivo `jornada` registra el bloqueo, y AC1 admite tres motivos. El solicitante lee "Fuera de jornada" como razón de un día completo. Este caso pasa, porque prueba otros valores; lo detecta AC1-011.
    - Causa: `8d11c4c` agregó `FUERA_DE_JORNADA` a `Motivo` para sacar un bloque de una semana. La vista lo quita de las opciones que dibuja, pero `BloqueoForm` (`src/agenda/forms.py`) valida contra la lista completa.
    - Corrección: limitar las opciones del campo en `BloqueoForm.__init__` a los tres motivos. En el mismo cambio, darle un mensaje propio a la opción inválida: hoy sale el de Django, "Escoja una opción válida", que trata de usted.
    - Impacto: solo ocurre con una petición manipulada de un administrador. Ensucia el registro de AC6 con un motivo que no existe para el panel.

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
    - La respuesta retorna código HTTP `200 OK`
    - y muestra el error `"El bloqueo tiene que terminar el mismo día o después."`.
    - La respuesta no confirma un bloqueo.
    - No queda ningún bloqueo registrado.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar cualquier bloqueo registrado y el usuario de prueba.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Media
7. **Observación QA (Comentario):**
    - Defecto real desde `dc057b4` hasta hoy (`ca92549`): bloquear hasta `9999-12-31`, o solo ese día, responde `500`. Con `9999-12-30` se guarda, pero la petición tarda 15 segundos. Este caso pasa, porque prueba el otro borde del rango; lo detecta AC1-012.
    - Causa: `BloqueoForm.clean` (`src/agenda/forms.py`, línea 91) calcula `disponibilidad(desde, hasta)` para todo el rango. `jornada` lo recorre día por día y, en el último día posible, la suma de un día produce `OverflowError`. Nada limita el rango: el campo "Hasta" no tiene `max`.
    - Corrección: rechazar en `BloqueoForm.clean`, antes de calcular la disponibilidad, un término a más de un año, y poner `max` en el campo. El plazo de un año es una propuesta de QA.
    - Impacto: un año mal escrito ocupa un proceso del servidor varios segundos. No se guarda nada cuando responde `500`.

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
8. **Etiquetas:**
    - consultas_db:sum_50
    - consultas_lectura:sum_50
    - memoria_peak_mb:sum_50
    - memoria_final_mb:sum_90

#### Notas:
> El doble clic se reproduce con dos peticiones en secuencia: la segunda usa la pantalla de antes del primer envío. docs/uso.md dice que no se puede bloquear algo que ya está bloqueado entero.
>
> Ajuste de salud: El caso hace dos peticiones de bloqueo, y cada respuesta dibuja la vista mensual. De las áreas de US-05 que se leen con la jornada (`7770bef`) vienen `consultas_db` y `consultas_lectura` +2 de las +4 de ese commit, `memoria_peak_mb` cerca de +171 de los +312 KB y `memoria_final_mb` +162 KB. Las otras 2 consultas y unos 141 KB del pico son de la lectura repetida de la jornada, que es de US-17 (Observación QA de AC1-001), y no se descuentan. Las etiquetas `consultas_db:sum_50`, `consultas_lectura:sum_50`, `memoria_peak_mb:sum_50` y `memoria_final_mb:sum_90` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.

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
8. **Etiquetas:**
    - consultas_db:sum_90
    - consultas_lectura:sum_90

#### Notas:
> El validador también aprueba y rechaza, pero bloquear es del administrador según el criterio.
>
> Ajuste de salud: Las tres peticiones se rechazan antes de llegar a la vista de US-17. De la lectura del rol de US-08 (`2aa7fc9`) vienen `consultas_db` y `consultas_lectura` +2, toda la subida: una por el solicitante y otra por el validador. Las etiquetas `consultas_db:sum_90` y `consultas_lectura:sum_90` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.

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

### [AC1-010]
> **Firma Implementación:** `test_ac1_010_bloqueo_de_una_fecha_pasada`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Un administrador con la sesión iniciada en un cliente HTTP.
    - La jornada por defecto, con el bloque de 08:10 a 09:40 de lunes a viernes.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `POST` a `/configuracion/bloqueos/` para bloquear todo el día martes 2027-03-09 con el motivo Evento.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK` y muestra el error `"No se puede bloquear un día que ya pasó."`.
    - No queda ningún bloqueo registrado.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar cualquier bloqueo registrado y el usuario de prueba.
    - ===================

#### Notas:
> Supuesto: el criterio no dice si se puede bloquear un día pasado; el sistema lo impide. El navegador no ofrece los días pasados: la petición va directo al servidor.

### [AC1-011]
> **Firma Implementación:** `test_ac1_011_motivo_interno_en_el_formulario`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Un administrador con la sesión iniciada en un cliente HTTP.
    - La jornada por defecto, con los bloques del lunes de 08:10 a 09:40 y de 09:40 a 11:10.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `POST` a `/configuracion/bloqueos/` para bloquear todo el día lunes 2027-04-05 con el motivo `"jornada"`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK` y no confirma un bloqueo.
    - No queda ningún bloqueo registrado.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar cualquier bloqueo registrado y el usuario de prueba.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Media
7. **Observación QA (Comentario):**
    - Defecto real desde `8d11c4c` hasta hoy (`ca92549`): un `POST` con el motivo `jornada` registra el bloqueo, y AC1 admite tres motivos.
    - Causa: la de AC1-005: `BloqueoForm` (`src/agenda/forms.py`) valida contra la lista completa de `Motivo`, que incluye el valor interno `FUERA_DE_JORNADA`.
    - Corrección: la de AC1-005: limitar las opciones del campo en `BloqueoForm.__init__` a los tres motivos.
    - Impacto: el de AC1-005: solo ocurre con una petición manipulada de un administrador, y ensucia el registro de AC6.

#### Notas:
> Falla hasta que se corrija el defecto de la Observación QA de AC1-005. Va aparte de AC1-005 porque `jornada` es un valor que el sistema conoce, no uno inventado.
>
> Vigilar en producción (ADR-G-38): la aplicación todavía no cumple este caso. CI lo omite para no frenar la publicación; en local y en las mediciones se ejecuta y falla.

### [AC1-012]
> **Firma Implementación:** `test_ac1_012_rango_con_termino_extremo`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Un administrador con la sesión iniciada en un cliente HTTP.
    - La jornada por defecto, con el bloque de 08:10 a 09:40 de lunes a viernes.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `POST` a `/configuracion/bloqueos/` desde el mes de abril de 2027 para bloquear varios días, del `9999-12-30` al `9999-12-31`, con el motivo Mantención.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK` y muestra un error en el término.
    - No queda ningún bloqueo registrado.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar cualquier bloqueo registrado y el usuario de prueba.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Media
7. **Observación QA (Comentario):**
    - Defecto real desde `dc057b4` hasta hoy (`ca92549`): un bloqueo con término `9999-12-31` responde `500` y no se guarda.
    - Causa: la de AC1-006: `BloqueoForm.clean` (`src/agenda/forms.py`, línea 91) recorre el rango día por día y, en el último día posible, la suma de un día produce `OverflowError`.
    - Corrección: la de AC1-006: rechazar en `BloqueoForm.clean`, antes de calcular la disponibilidad, un término demasiado lejano.
    - Impacto: el de AC1-006: un año mal escrito termina en un error del servidor en vez de un aviso en el formulario.

#### Notas:
> Falla hasta que se corrija el defecto de la Observación QA de AC1-006. El rango empieza el día anterior porque desde 2027 el sistema recorre casi ocho mil años antes de llegar al mismo error, y la prueba tardaría más de medio minuto. Supuesto: un término tan lejano se rechaza; el criterio no pone un máximo, y el que se elija no cambia el caso.
>
> Vigilar en producción (ADR-G-38): la aplicación todavía no cumple este caso. CI lo omite para no frenar la publicación; en local y en las mediciones se ejecuta y falla.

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
8. **Etiquetas:**
    - consultas_db:sum_90
    - consultas_lectura:sum_90
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_90

#### Notas:
> Flujo principal del criterio. «Distinguido visualmente» se lee como una marca en el HTML que solo tiene el bloque bloqueado; el bloque libre del mismo día es el control.
>
> Ajuste de salud: El caso abre la vista semanal. De las áreas de US-05 que se leen con la jornada (`7770bef`) viene toda la subida: `consultas_db` y `consultas_lectura` +3, `memoria_peak_mb` +170 KB y `memoria_final_mb` +166 KB, sin contar pasos menores que la tolerancia. Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.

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
6. **Etiqueta QA (Prioridad):**
    - Media
7. **Observación QA (Comentario):**
    - Defecto real desde `8d11c4c` hasta hoy (`ca92549`): un bloque bloqueado desaparece del panel del validador, igual que si no existiera en la jornada. Entre `9e699cd` y ese commit el panel lo nombraba con su razón. Un día bloqueado completo sí muestra la razón en su cabecera.
    - Causa: `cargar` (`src/solicitudes/validacion.py`) arma `dias` con `disponibilidad`, que quita lo bloqueado, y `_dias_bloqueados` (línea 27) solo informa los bloqueos sin bloque.
    - Corrección: armar `dias` con `jornada`, dejando fuera los días completos y lo que está «fuera de jornada», y agregar `bloqueados`, con la razón por fecha y bloque (`{fecha: {id del bloque: razón}}`), que es el formato que lee `_en_panel` en esta prueba. En `_validacion.html`, una clase para el bloque, su entrada en la leyenda y la razón en `describir`.
    - Impacto: el validador no distingue un horario bloqueado de uno que no existe. No puede aprobar en él: AC3-003 lo impide.

#### Notas:
> docs/uso.md (Leer el panel) dice que un bloque bloqueado se ve rayado en el panel del validador. El panel abre en la semana actual y llega hasta la última con pendientes: la solicitud del otro bloque es la que trae la semana del 5 de abril. El panel se dibuja en el navegador con los datos que entrega la página (`datos-panel`): el caso lee esos datos.
>
> Vigilar en producción (ADR-G-38): la aplicación todavía no cumple este caso. CI lo omite para no frenar la publicación; en local y en las mediciones se ejecuta y falla.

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
6. **Etiqueta QA (Prioridad):**
    - Media
7. **Observación QA (Comentario):**
    - Defecto real desde `dc057b4` hasta hoy (`ca92549`): los bloques del día del solicitante omiten el bloqueado, y AC2 pide que aparezca distinguido en el calendario de todos los roles. El motivo se lee aparte, en la lista «La sala no estará disponible» del paso 1.
    - Causa: `obtener_bloques_dia_para_usuario` (`src/solicitudes/services.py`) parte de `disponibilidad`, que excluye lo bloqueado. Es a propósito: lo dicen el comentario de `BLOQUEOS_VISIBLES` y `docs/uso.md` (línea 142).
    - Corrección: depende de ADR-17-01. Si se mantiene la letra de AC2, agregar la tarjeta deshabilitada con la razón, como la de un bloque que la persona ya pidió. Si se acepta ocultarlo, reescribir AC2 y el caso.
    - Impacto: quien abre el día no sabe por qué falta el horario si no lee la lista lateral, que tampoco lo muestra siempre (Observación QA de AC7-001).

#### Notas:
> Supuesto: «aparecer distinguidos» se lee de forma literal, así que el bloque bloqueado tiene que aparecer, marcado. docs/uso.md (Solicitar una reserva) dice hoy que los bloques bloqueados no aparecen en el paso 1. Si el equipo decide que basta con ocultarlos, el caso cambia. Que no se pueda elegir lo prueba AC3.
>
> Depende de ADR-17-01.
>
> Vigilar en producción (ADR-G-38): la aplicación todavía no cumple este caso. CI lo omite para no frenar la publicación; en local y en las mediciones se ejecuta y falla.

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
8. **Etiquetas:**
    - memoria_peak_mb:sum_80
    - memoria_final_mb:sum_70

#### Notas:
> El calendario del personal de apoyo es la vista de bloques del día de US-14. Sin reservas ese día, el bloqueo es lo único que la página tiene que distinguir: así se prueba que no depende de que haya una reserva cancelada por él.
>
> Ajuste de salud: El caso abre la vista de bloques del día de US-14, que hereda la página base. De la identidad visual (`e61af05`) vienen `memoria_peak_mb` +10,5 de los +12,6 KB y `memoria_final_mb` +11,1 de los +15,9 KB sobre el objetivo, un mínimo que dejó `8d11c4c`. Las etiquetas `memoria_peak_mb:sum_80` y `memoria_final_mb:sum_70` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.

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
8. **Etiquetas:**
    - consultas_db:sum_90
    - consultas_lectura:sum_90
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_90

#### Notas:
> El bloque de la jornada se repite todas las semanas y el bloqueo vale para una fecha. Un bloqueo aplicado al día de la semana en vez de a la fecha marcaría también este lunes.
>
> Ajuste de salud: El caso abre la vista semanal. De las áreas de US-05 que se leen con la jornada (`7770bef`) viene toda la subida: `consultas_db` y `consultas_lectura` +3, `memoria_peak_mb` +168 KB y `memoria_final_mb` +164 KB, sin contar pasos menores que la tolerancia. Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.

### [AC2-006]
> **Firma Implementación:** `test_ac2_006_vista_mensual_del_administrador`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Un administrador con la sesión iniciada en un cliente HTTP.
    - La jornada por defecto, con el bloque de 08:10 a 09:40 de lunes a viernes.
    - Un bloqueo vigente del bloque de 08:10 a 09:40 del lunes 2027-04-05, con el motivo Mantención.
    - Un bloqueo vigente de todo el martes 2027-04-06, con el motivo Feriado.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a la vista mensual de `/configuracion/bloques/` en abril de 2027
    - y leer las celdas del lunes 5, el martes 6 y el miércoles 7.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - La celda del lunes 5 muestra `"08:10 Mantención"` y no está marcada como día bloqueado.
    - La celda del martes 6 está marcada como bloqueada y muestra `"Feriado"`.
    - La celda del miércoles 7 no muestra ningún bloqueo.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar los bloqueos y el usuario de prueba.
    - ===================

#### Notas:
> AC2-001 prueba la vista semanal. En la mensual, un bloqueo de un solo bloque no marca el día completo: el miércoles sin bloqueos es el control.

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
8. **Etiquetas:**
    - consultas_db:sum_90
    - consultas_lectura:sum_90
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_60

#### Notas:
> Flujo principal del criterio. La petición elude el calendario, que no ofrece el bloque para elegirlo: así se prueba la regla del servidor y no solo la pantalla.
>
> Ajuste de salud: El caso envía el paso 1 de US-02. De US-02 (`d7a12ff` y `5f55e1f`), de las áreas de US-05 (`7770bef`) y de los límites y marcas de US-04 (`758fc2d`) vienen `consultas_db` y `consultas_lectura` +8, toda la subida (+1, +1, +3 y +3), `memoria_peak_mb` +247 KB por `7770bef` y `memoria_final_mb` +26 KB por `7770bef` y +7 KB por `758fc2d`. Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_60` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.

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
8. **Etiquetas:**
    - consultas_db:sum_90
    - consultas_lectura:sum_90

#### Notas:
> El bloqueo llega después de elegir el bloque y antes del envío: el envío final tiene que volver a revisar. Es un bloqueo de varios días que empieza en la fecha pedida, para cubrir también ese modo.
>
> Ajuste de salud: El caso mide el envío final de US-02, cuyo objetivo es el mínimo que dejó `d7a12ff` (de 18 a 8 consultas). De las áreas de US-05 (`7770bef`) y de los límites y marcas de US-04 (`758fc2d`) vienen `consultas_db` y `consultas_lectura` +3, toda la subida (+1 y +2). Las etiquetas `consultas_db:sum_90` y `consultas_lectura:sum_90` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.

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
8. **Etiquetas:**
    - consultas_db:sum_90
    - consultas_lectura:sum_90

#### Notas:
> La solicitud se envió antes del bloqueo, que es como llega al validador una solicitud en un bloque bloqueado. La petición va directo al servidor: la pantalla del validador también avisa, pero el criterio pide que no se pueda aprobar.
>
> Ajuste de salud: El caso resuelve una solicitud en el panel de US-07. De la lectura del rol del validador de US-08 (`fe9d8f1`) vienen `consultas_db` y `consultas_lectura` +1, toda la subida. Las etiquetas `consultas_db:sum_90` y `consultas_lectura:sum_90` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.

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
8. **Etiquetas:**
    - consultas_db:sum_50
    - consultas_lectura:sum_50
    - memoria_peak_mb:sum_50
    - memoria_final_mb:sum_90

#### Notas:
> Flujo principal del criterio: advertir antes de confirmar. El botón «Bloquear y avisar» es el de docs/uso.md.
>
> Ajuste de salud: El caso bloquea una vez, y la respuesta dibuja la vista mensual. De las áreas de US-05 que se leen con la jornada (`7770bef`) vienen `consultas_db` y `consultas_lectura` +1 de las +2 de ese commit, `memoria_peak_mb` cerca de +86 de los +156 KB y `memoria_final_mb` +79 KB. La otra consulta y unos 70 KB del pico son de la lectura repetida de la jornada, que es de US-17 (Observación QA de AC1-001), y no se descuentan. Las etiquetas `consultas_db:sum_50`, `consultas_lectura:sum_50`, `memoria_peak_mb:sum_50` y `memoria_final_mb:sum_90` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.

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
    - y su horario, `"08:10–09:40"`,
    - y el motivo del bloqueo, `"Evento"`.
    - La reserva de Ana queda cancelada.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Vaciar la bandeja de correo de prueba.
    - Eliminar el bloqueo, la reserva, los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_50
    - consultas_lectura:sum_50
    - memoria_peak_mb:sum_50
    - memoria_final_mb:sum_90

#### Notas:
> La advertencia es del Setup: aquí se mide la confirmación. El criterio pide notificar sin decir por qué medio; docs/uso.md dice que el aviso es por correo. El correo debe decir qué reserva pierde Ana para que la notificación sirva.
>
> Ajuste de salud: El caso bloquea una vez, y la respuesta dibuja la vista mensual. De las áreas de US-05 que se leen con la jornada (`7770bef`) vienen `consultas_db` y `consultas_lectura` +1 de las +2 de ese commit, `memoria_peak_mb` cerca de +69 de los +139 KB y `memoria_final_mb` +66 KB. La otra consulta y unos 70 KB del pico son de la lectura repetida de la jornada, que es de US-17 (Observación QA de AC1-001), y no se descuentan. Las etiquetas `consultas_db:sum_50`, `consultas_lectura:sum_50`, `memoria_peak_mb:sum_50` y `memoria_final_mb:sum_90` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.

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
6. **Etiqueta QA (Prioridad):**
    - Media
7. **Observación QA (Comentario):**
    - Defecto real desde `dc057b4` hasta `de79529`, corregido en `1792977`: al confirmar un bloqueo con reservas afectadas, si el envío de un correo falla, el administrador recibe un `500`, y los avisos que venían después no salen. El bloqueo ya quedó guardado y las reservas, canceladas. Este caso pasa, porque prueba el envío con el correo funcionando; lo detecta AC4-005.
    - Causa: `liberar` (`src/solicitudes/services.py`, línea 394 en `de79529`) registra cada aviso con `transaction.on_commit(partial(...), robust=True)`. Al fallar, Django busca el nombre de la función para anotarlo; un `partial` no lo tiene y ese segundo error corta los avisos restantes.
    - Corrección: registrar una función con nombre o una `lambda` que fije `persona` y `solicitudes`. Conviene corregir juntos los cuatro avisos que se registran así (`_avisar_resolucion`, `_avisar_cancelacion`, `liberar` y `aplicar`, Observación QA de US-12 AC7-001).
    - Impacto: solo ocurre con el correo caído, pero deja personas con la reserva cancelada que no se enteran, y un administrador que cree que el bloqueo no se guardó.
8. **Etiquetas:**
    - consultas_db:sum_50
    - consultas_lectura:sum_50
    - memoria_peak_mb:sum_50
    - memoria_final_mb:sum_90

#### Notas:
> Dani (cancelada) y Eva (otra fecha) son los controles de «reservas ya aprobadas» y de «afectados». Una solicitud en revisión no es control: el criterio no dice si se advierte a quien todavía no tiene la reserva aprobada, y el sistema la advierte y la rechaza (docs/diagramas.md). Ana tiene dos reservas para detectar dos correos a la misma persona. Las dos peticiones van en Ejecución porque el caso mide que la advertencia y el aviso coincidan. Que las reservas afectadas quedan canceladas (ADR-G-18) lo prueba AC4-002.
>
> Ajuste de salud: El caso hace dos peticiones de bloqueo, y cada respuesta dibuja la vista mensual. De las áreas de US-05 que se leen con la jornada (`7770bef`) vienen `consultas_db` y `consultas_lectura` +2 de las +4 de ese commit, `memoria_peak_mb` cerca de +152 de los +292 KB y `memoria_final_mb` +143 KB. Las otras 2 consultas y unos 140 KB del pico son de la lectura repetida de la jornada, que es de US-17 (Observación QA de AC1-001), y no se descuentan. Las etiquetas `consultas_db:sum_50`, `consultas_lectura:sum_50`, `memoria_peak_mb:sum_50` y `memoria_final_mb:sum_90` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.
>
> `1792977` registra cada aviso con una `lambda`, en `avisar_al_confirmar` (`src/notificaciones/services.py`): un correo que falla ya no produce un `500` ni corta los siguientes. Los campos 6 y 7 describen el defecto anterior a ese commit: los quita el ciclo siguiente.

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
8. **Etiquetas:**
    - consultas_db:sum_50
    - consultas_lectura:sum_50
    - memoria_peak_mb:sum_50
    - memoria_final_mb:sum_90

#### Notas:
> «Advertirlo antes de confirmar» se lee como advertir todo lo que el bloqueo afecta en el momento de confirmar. docs/diagramas.md dice que si las reservas cambiaron entre medio se vuelven a mostrar.
>
> Ajuste de salud: El caso bloquea una vez, y la respuesta dibuja la vista mensual. De las áreas de US-05 que se leen con la jornada (`7770bef`) vienen `consultas_db` y `consultas_lectura` +1 de las +2 de ese commit, `memoria_peak_mb` cerca de +72 de los +145 KB y `memoria_final_mb` +70 KB. La otra consulta y unos 73 KB del pico son de la lectura repetida de la jornada, que es de US-17 (Observación QA de AC1-001), y no se descuentan. Las etiquetas `consultas_db:sum_50`, `consultas_lectura:sum_50`, `memoria_peak_mb:sum_50` y `memoria_final_mb:sum_90` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.

### [AC4-005]
> **Firma Implementación:** `test_ac4_005_fallo_del_correo_al_confirmar`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Un administrador con la sesión iniciada en un cliente HTTP.
    - Un área activa y los solicitantes Ana y Beto de esa área.
    - La jornada por defecto, con los bloques del lunes de 08:10 a 09:40 y de 09:40 a 11:10.
    - Una reserva aprobada de Ana para el bloque de 08:10 a 09:40 del lunes 2027-04-05 y otra de Beto para el de 09:40 a 11:10.
    - El administrador ya pidió bloquear todo el día lunes 2027-04-05 con el motivo Evento y recibió la advertencia con las dos reservas.
    - Bandeja de correo de prueba vacía.
    - El primer envío de correo falla con un error de conexión; los siguientes funcionan.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `POST` a `/configuracion/bloqueos/` con el mismo bloqueo, confirmando las reservas advertidas.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK` y confirma el bloqueo.
    - El segundo afectado recibe su correo.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Restaurar el envío de correo y vaciar la bandeja de prueba.
    - Eliminar el bloqueo, las reservas, los usuarios y el área de prueba.
    - ===================

#### Notas:
> Falla hasta que se corrija el defecto de la Observación QA de AC4-003. El criterio no dice qué pasa si un correo falla; el comentario de `liberar` promete que «los demás igual salen». Los avisos se ejecutan con la captura de Django, que ante un aviso fallido hace lo mismo que un commit real: por eso el caso no necesita `transaction=True`.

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
6. **Etiqueta QA (Prioridad):**
    - Baja
7. **Observación QA (Comentario):**
    - Defecto real desde `dc057b4` hasta hoy (`ca92549`): con un bloqueo de 08:10 a 09:40 y otro de todo el mismo día, al levantar el del día el aviso dice "La sala vuelve a estar disponible el lunes 5 de abril, todo el día", aunque el bloque de las 08:10 sigue bloqueado, como corresponde.
    - Causa: `editar_bloqueo` (`src/agenda/views.py`, línea 622) arma el aviso solo con el bloqueo levantado.
    - Corrección: si otro bloqueo vigente alcanza las mismas fechas, agregarlo al aviso.
    - Impacto: el administrador puede creer que liberó un horario que sigue bloqueado. El solicitante ve los horarios correctos.
8. **Etiquetas:**
    - consultas_db:sum_90
    - consultas_lectura:sum_90
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_90

#### Notas:
> Flujo principal del criterio. «Estado disponible» se comprueba donde importa: el solicitante puede volver a elegir el bloque en esa fecha.
>
> Ajuste de salud: El caso levanta un bloqueo y abre el paso 1 de US-02. De las áreas de US-05 que se leen con la jornada (`7770bef`) vienen `consultas_db` y `consultas_lectura` +2 de las +3, `memoria_peak_mb` +168 KB y `memoria_final_mb` +96 KB, y de los límites y marcas de US-04 (`758fc2d`), la otra consulta. Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.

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
    - La respuesta retorna código HTTP `200 OK`
    - y muestra el aviso `"Ese bloqueo ya estaba levantado."`.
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
8. **Etiquetas:**
    - consultas_db:sum_90
    - consultas_lectura:sum_90

#### Notas:
> Ajuste de salud: Las tres peticiones se rechazan antes de llegar a la vista de US-17. De la lectura del rol de US-08 (`2aa7fc9`) vienen `consultas_db` y `consultas_lectura` +2, toda la subida: una por el solicitante y otra por el validador. Las etiquetas `consultas_db:sum_90` y `consultas_lectura:sum_90` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.

### [AC5-004]
> **Firma Implementación:** `test_ac5_004_identificador_de_bloqueo_manipulado`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Un administrador con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `POST` a `/configuracion/bloqueos/` para levantar con `bloqueo` igual a `"abc"`, vacío y `"999999"`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Las tres respuestas retornan código HTTP `404 Not Found`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar el usuario de prueba.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Media
7. **Observación QA (Comentario):**
    - Defecto real desde `dc057b4` hasta hoy (`ca92549`): levantar con un identificador de bloqueo que no es un número responde `500` en vez de `404`.
    - Causa: la de AC6-003: `editar_bloqueo` (`src/agenda/views.py`, línea 613) pasa el valor sin revisar a `get_object_or_404`, que lanza `ValueError`.
    - Corrección: la de AC6-003: responder `404` si el valor no es un número.
    - Impacto: el de AC6-003: solo ocurre con una petición manipulada de un administrador y no cambia ningún dato.

#### Notas:
> Falla hasta que se corrija el defecto de la Observación QA de AC6-003.
>
> Vigilar en producción (ADR-G-38): la aplicación todavía no cumple este caso. CI lo omite para no frenar la publicación; en local y en las mediciones se ejecuta y falla.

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
6. **Etiqueta QA (Prioridad):**
    - Baja
7. **Observación QA (Comentario):**
    - Defecto real desde `dc057b4` hasta hoy (`ca92549`): la vista mensual hace una consulta más por cada bloqueo del mes: 7, 8, 10 y 12 con 0, 1, 3 y 5 bloqueos. La respuesta de cada `POST` de bloqueo dibuja la misma vista.
    - Causa: `_calendario.html` escribe "Lo bloqueó …" con `b.bloqueado_por.email` (línea 274), y `bloqueos_por_fecha` (`src/agenda/models.py`) solo trae el bloque.
    - Corrección: `select_related("bloque", "bloqueado_por")` en `bloqueos_por_fecha`. La vista queda en 7 consultas con cualquier cantidad, y este caso baja de 27 a 25.
    - Impacto: solo de rendimiento, y crece con los bloqueos del mes. Es la vista por defecto del administrador.
8. **Etiquetas:**
    - consultas_db:sum_70
    - consultas_lectura:sum_70
    - memoria_peak_mb:sum_70
    - memoria_final_mb:sum_90

#### Notas:
> Flujo principal del criterio. «La fecha» es la del registro (cuándo se bloqueó), no la fecha bloqueada, que ya está en el bloqueo (ADR-17-02). El registro visible es el de «Registro (…)» de la vista mensual, según docs/uso.md. El administrador se identifica en el registro por su correo, como lo muestra el proyecto.
>
> Ajuste de salud: El caso bloquea una vez y abre la vista mensual. De las áreas de US-05 que se leen con la jornada (`7770bef`) vienen `consultas_db` y `consultas_lectura` +2 de las +3 de ese commit, `memoria_peak_mb` cerca de +170 de los +242 KB y `memoria_final_mb` +98 KB. La otra consulta y unos 72 KB del pico son de la lectura repetida de la jornada, que es de US-17 (Observación QA de AC1-001), y no se descuentan. Las etiquetas `consultas_db:sum_70`, `consultas_lectura:sum_70`, `memoria_peak_mb:sum_70` y `memoria_final_mb:sum_90` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.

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
8. **Etiquetas:**
    - consultas_db:sum_90
    - consultas_lectura:sum_90
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_90

#### Notas:
> Dos administradores y dos fechas distintas para detectar un levantamiento que sobrescriba los datos del bloqueo o que borre la fila.
>
> Ajuste de salud: El caso dibuja dos veces la vista mensual y no usa el formulario de bloqueo. De las áreas de US-05 que se leen con la jornada (`7770bef`) viene toda la subida: `consultas_db` y `consultas_lectura` +2, `memoria_peak_mb` +163 KB y `memoria_final_mb` +94 KB, sin contar pasos menores que la tolerancia. Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.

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
    - Las dos respuestas retornan código HTTP `200 OK`
    - y muestran el error `"Escribe por qué se levanta el bloqueo."`.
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
6. **Etiqueta QA (Prioridad):**
    - Media
7. **Observación QA (Comentario):**
    - Defecto real desde `dc057b4` hasta hoy (`ca92549`): levantar con un identificador de bloqueo que no es un número (`bloqueo=abc` o vacío) responde `500`; un número que no existe responde `404`. Este caso pasa, porque solo manipula el motivo; lo detecta AC5-004.
    - Causa: `editar_bloqueo` (`src/agenda/views.py`, línea 613) pasa el valor sin revisar a `get_object_or_404`, que lanza `ValueError`.
    - Corrección: responder `404` si el valor no es un número, igual que cuando no existe.
    - Impacto: solo ocurre con una petición manipulada de un administrador y no cambia ningún dato. Es el mismo defecto de US-12 AC5-003.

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
8. **Etiquetas:**
    - consultas_db:sum_50
    - consultas_lectura:sum_50
    - memoria_peak_mb:sum_60
    - memoria_final_mb:sum_90

#### Notas:
> Identificador manipulado: el formulario no ofrece elegir el responsable, pero la petición lo agrega. El registro solo vale si el responsable es quien tiene la sesión.
>
> Ajuste de salud: El caso bloquea una vez, y la respuesta dibuja la vista mensual. De las áreas de US-05 que se leen con la jornada (`7770bef`) vienen `consultas_db` y `consultas_lectura` +1 de las +2 de ese commit, `memoria_peak_mb` cerca de +100 de los +171 KB y `memoria_final_mb` +31 KB. La otra consulta y unos 71 KB del pico son de la lectura repetida de la jornada, que es de US-17 (Observación QA de AC1-001), y no se descuentan. Las etiquetas `consultas_db:sum_50`, `consultas_lectura:sum_50`, `memoria_peak_mb:sum_60` y `memoria_final_mb:sum_90` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.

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
6. **Etiqueta QA (Prioridad):**
    - Media
7. **Observación QA (Comentario):**
    - Defecto real desde `dc057b4` hasta hoy (`ca92549`): el paso 1 muestra los 8 primeros bloqueos por fecha, sin mirar el mes abierto. Del noveno en adelante el día no se puede elegir y la página no dice por qué. Este caso pasa, porque tiene un solo bloqueo; lo detecta AC7-004.
    - Causa: `BLOQUEOS_VISIBLES = 8` corta la consulta del paso 1 (`src/solicitudes/views.py`, línea 493). Los bloques sacados de una semana («fuera de jornada») también ocupan lugar en esa lista.
    - Corrección: filtrar por el mes que se mira con `.entre(primer día, último día)` y quitar el corte.
    - Impacto: ocho bloqueos se alcanzan con unos feriados y una mantención semanal. El calendario sigue impidiendo pedir esos días.
8. **Etiquetas:**
    - consultas_db:sum_90
    - consultas_lectura:sum_90
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_80

#### Notas:
> Flujo principal del criterio. docs/uso.md dice que el detalle del bloqueo lo ve el solicitante, y el motivo es una de las tres razones de AC1. El criterio no dice dónde se ve: el caso lo busca en la página del paso 1, donde el solicitante elige el día y el bloque, sin exigir un elemento en particular.
>
> Ajuste de salud: El caso abre el paso 1 de US-02. De US-02 (`d7a12ff` y `5f55e1f`), de las áreas de US-05 (`7770bef`) y de los límites y marcas de US-04 (`758fc2d`) vienen `consultas_db` y `consultas_lectura` +4, toda la subida (una cada uno), y de `7770bef`, `memoria_peak_mb` +100 KB y `memoria_final_mb` +25 KB. La memoria final suma +11 KB de la identidad visual (`e61af05`). Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_80` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.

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
8. **Etiquetas:**
    - consultas_db:sum_90
    - consultas_lectura:sum_90
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_80

#### Notas:
> Un día bloqueado entero no se puede seleccionar, así que sus bloques no se abren: el motivo tiene que verse en la página del paso 1. Dónde debe verse no lo dice el criterio, como en AC7-001.
>
> Ajuste de salud: El caso abre el paso 1 de US-02. De US-02 (`d7a12ff` y `5f55e1f`), de las áreas de US-05 (`7770bef`) y de los límites y marcas de US-04 (`758fc2d`) vienen `consultas_db` y `consultas_lectura` +4, toda la subida (una cada uno), y de `7770bef`, `memoria_peak_mb` +101 KB y `memoria_final_mb` +26 KB. La memoria final suma +11 KB de la identidad visual (`e61af05`). Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_80` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.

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
8. **Etiquetas:**
    - consultas_db:sum_90
    - consultas_lectura:sum_90
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_60

#### Notas:
> El detalle lo escribe el administrador, pero lo leen todos los solicitantes: un detalle con código no debe ejecutarse en sus navegadores. El guion que verifica el texto escapado es el control: sin él, el caso pasaría también si el detalle no se mostrara.
>
> Ajuste de salud: El caso abre el paso 1 de US-02. De US-02 (`d7a12ff` y `5f55e1f`), de las áreas de US-05 (`7770bef`) y de los límites y marcas de US-04 (`758fc2d`) vienen `consultas_db` y `consultas_lectura` +4, toda la subida (una cada uno), y de `7770bef`, `memoria_peak_mb` +99 KB y `memoria_final_mb` +25 KB. Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_60` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.
### [AC7-004]
> **Firma Implementación:** `test_ac7_004_motivo_con_mas_de_ocho_bloqueos`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Un área activa y un solicitante de esa área, con la sesión iniciada en un cliente HTTP.
    - Ocho bloqueos vigentes del bloque de 08:10 a 09:40, uno por día hábil desde el lunes 2027-04-05, con el motivo Mantención.
    - Un bloqueo vigente de todo el lunes 2027-05-03, con el motivo Evento y el detalle `"Claustro"`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` al paso 1 de `/solicitar/` en mayo de 2027
    - y leer el texto de la página.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - La página dice que la sala no está disponible el lunes 3 de mayo, con el detalle `"Claustro"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar los bloqueos, el usuario y el área de prueba.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Media
7. **Observación QA (Comentario):**
    - Defecto real desde `dc057b4` hasta hoy (`ca92549`): con más de ocho bloqueos vigentes, el solicitante no puede elegir el día del noveno y la página no dice por qué.
    - Causa: la de AC7-001: `BLOQUEOS_VISIBLES = 8` corta la consulta del paso 1 (`src/solicitudes/views.py`, línea 493), sin mirar el mes abierto.
    - Corrección: la de AC7-001: filtrar por el mes que se mira y quitar el corte.
    - Impacto: el de AC7-001: ocho bloqueos se alcanzan con unos feriados y una mantención semanal.

#### Notas:
> Falla hasta que se corrija el defecto de la Observación QA de AC7-001.
>
> Vigilar en producción (ADR-G-38): la aplicación todavía no cumple este caso. CI lo omite para no frenar la publicación; en local y en las mediciones se ejecuta y falla.

