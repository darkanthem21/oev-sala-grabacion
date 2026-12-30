# Documentación de Pruebas: US-13: Revisar reportes de incidentes (Administrador)

## Historia de Usuario
> **Como** administrador
<br>
> **Quiero** abrir los reportes de incidente generados en los check-out, con su descripción y evidencia fotográfica
<br>
> **Para** evaluar la gravedad antes de sancionar.

---

**Ruta Implementación:** `src/uso/tests/test_reportes_de_incidentes.py`

## Criterios de Aceptación
- **AC1: Listado de reportes de incidente:** El administrador debe poder listar todos los reportes de incidente generados en los check-out.
  - **[001]:** Listado con los reportes de dos solicitantes (confirmar el flujo principal en que el administrador ve cada check-out con incidentes como un reporte del listado)
  - **[002]:** Check-out sin incumplimientos y check-out de una inasistencia (impedir que el listado presente como reporte de incidente un check-out que no tiene ninguno)
  - **[003]:** Reporte generado hace más de tres meses (garantizar que el listado llega a todos los reportes y no los recorta por antigüedad)
  - **[004]:** Listado con 31 reportes (asegurar que la paginación no pierde ni repite reportes)
  - **[005]:** Listado sin sesión o con una cuenta sin rol de administrador (impedir que los incidentes de los solicitantes queden expuestos a quien no administra, tampoco al personal de apoyo)
- **AC2: Datos de cada reporte:** Cada reporte debe mostrar: fecha y bloque, solicitante responsable, personal de apoyo que lo generó, tipo de incidente y descripción.
  - **[001]:** Reporte de un check-out con un incidente (confirmar el flujo principal en que el administrador abre el reporte y ve los cinco datos del criterio)
  - **[002]:** Reporte con dos incidentes y una pregunta cumplida (garantizar que cada tipo de incidente va con su propia descripción y que lo cumplido no se informa como incidente)
  - **[003]:** Reporte anterior a un cambio del formulario de check-out (asegurar que el tipo de incidente es el que se preguntó ese día y no el del formulario vigente)
  - **[004]:** Descripción con código HTML o JavaScript (proteger el reporte frente a un texto con etiquetas o código, que debe mostrarse como texto)
  - **[005]:** Reporte abierto sin sesión, por el solicitante responsable, por un validador o por el personal de apoyo (impedir que la dirección directa del reporte exponga sus datos)
- **AC3: Evidencia fotográfica legible:** El administrador debe poder ver la evidencia fotográfica adjunta en tamaño legible.
  - **[001]:** Reporte con una fotografía de 4000 × 3000 píxeles y la foto final de la sala (confirmar el flujo principal en que el administrador llega desde el reporte a las dos fotos en un tamaño legible y no en una miniatura)
  - **[002]:** Reporte con dos incidentes y una fotografía distinta en cada uno (garantizar que cada foto acompaña al incidente que respalda)
  - **[003]:** Evidencia en cada formato admitido (verificar que las fotos JPEG, PNG y WebP se ven desde el reporte, sin tener que descargarlas)
- **AC4: Filtros del listado:** El listado debe poder filtrarse por fecha, por área académica y por usuario responsable.
  - **[001]:** Filtro por una fecha (confirmar el flujo principal en que el administrador ve solo los reportes de los bloques de ese día)
  - **[002]:** Filtro por un área académica (verificar que el listado muestra solo los reportes de las reservas de esa área)
  - **[003]:** Filtro por un usuario responsable (verificar que el listado muestra todos los reportes de ese solicitante y ninguno de otro)
  - **[004]:** Filtros de fecha, área y usuario a la vez (asegurar que el listado muestra solo los reportes que cumplen los tres y que ningún filtro anula a otro)
  - **[005]:** Solicitante de dos áreas con un reporte en cada una (impedir que un reporte aparezca en el área con que no se pidió la sala)
  - **[006]:** Check-out registrado el día siguiente al del bloque (garantizar que la fecha del filtro es la del bloque que muestra el reporte y no la del registro)
  - **[007]:** Filtros con valores manipulados en la petición (prevenir errores del servidor ante una fecha mal formada, o un área o un usuario que no existen)
  - **[008]:** Campos de filtro del listado (comprobar que el listado ofrece la fecha, el área académica y el usuario responsable, cada uno con su etiqueta vinculada)
- **AC5: Sanción desde el reporte:** Desde el reporte, el administrador debe poder aplicar una sanción al usuario responsable sin salir de la vista.
  - **[001]:** Aplicación de una sanción desde el reporte (confirmar el flujo principal en que la sanción queda guardada para el solicitante responsable y el administrador sigue en el reporte)
  - **[002]:** Formulario de sanción del reporte (verificar que el reporte ofrece el motivo, la fecha de inicio y la fecha de término, cada uno con su etiqueta vinculada, y el botón para sancionar)
  - **[003]:** Sanción sin motivo o cruzada con otra vigente (asegurar que el rechazo se informa en el mismo reporte y no guarda nada)
  - **[004]:** Envío repetido de la misma sanción (prevenir que un doble clic o un reenvío guarde dos sanciones por el mismo reporte)
  - **[005]:** Sanción enviada sin sesión o con una cuenta sin rol de administrador (impedir que sancione quien no administra, incluido el personal de apoyo que sí puede abrir el reporte)
- **AC6: Reportes de solo lectura:** Los reportes deben ser de solo lectura para el administrador; no deben poder editarse ni eliminarse.
  - **[001]:** Listado y reporte abiertos por el administrador (confirmar el flujo principal en que ninguna de las dos páginas ofrece modificar ni eliminar el reporte)
  - **[002]:** Peticiones directas para editar y para eliminar un reporte recién generado (impedir que un administrador lo altere eludiendo la interfaz, aunque también tenga el rol de apoyo)
  - **[003]:** Eliminación de la reserva desde el panel de Django `/admin/` (impedir que un superusuario haga desaparecer el reporte al borrar la reserva de la que depende)
- **AC7: Sanción derivada del reporte:** Cada reporte debe indicar si ya derivó en una sanción y cuál.
  - **[001]:** Reporte desde el que se aplicó una sanción (confirmar el flujo principal en que el reporte indica que derivó en una sanción y muestra su motivo y su periodo)
  - **[002]:** Dos reportes de un solicitante con una sanción anterior, y otra derivada solo del primero (impedir que un reporte se atribuya una sanción del mismo solicitante que no viene de él)
  - **[003]:** Reporte cuya sanción se levantó antes de tiempo (garantizar que el reporte sigue indicando en qué sanción derivó y que ya no rige)

---

## Casos de Prueba

### [AC1-001]
> **Firma Implementación:** `test_ac1_001_listado_con_reportes_de_dos_solicitantes`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y los solicitantes Ana Rojas y Bruno Díaz de esa área.
    - Una reserva aceptada de Ana para el lunes 2027-03-08, con su check-out y una pregunta respondida `"No"`.
    - Una reserva aceptada de Bruno para el martes 2027-03-09, con su check-out y una pregunta respondida `"No"`.
    - Un administrador, con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/configuracion/checkout/incidencias/`
    - y leer los reportes del listado.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - El listado muestra el reporte de Ana.
    - El listado muestra el reporte de Bruno.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar los check-outs, las reservas, los usuarios y el área de prueba.
    - ===================

#### Notas:
> Flujo principal. Supuesto: un reporte de incidente es el de un check-out con al menos una pregunta respondida «No», que docs/uso.md llama reporte de faltas de integridad. El listado es Configuración → Check-out → Incidencias, y cada reporte es su detalle. El manual del administrador los describe en «Consultar incidencias» (docs/manuales/Manual-Administrador.md); el Historial es otra página, con todos los check-outs.

### [AC1-002]
> **Firma Implementación:** `test_ac1_002_checkouts_sin_incidentes_no_son_reportes`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y los solicitantes Ana Rojas, Bruno Díaz y Carla Soto de esa área.
    - Una reserva aceptada de Ana para el lunes 2027-03-08, con su check-out y una pregunta respondida `"No"`.
    - Una reserva aceptada de Bruno para el lunes 2027-03-08, con su check-out y todas las preguntas respondidas `"Sí"`.
    - Una reserva aceptada de Carla para el martes 2027-03-09, con su check-out marcado como inasistencia.
    - Un administrador, con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/configuracion/checkout/incidencias/`
    - y leer los reportes del listado.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - El listado muestra el reporte de Ana.
    - El listado no muestra el check-out de Bruno
    - ni el de Carla.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar los check-outs, las reservas, los usuarios y el área de prueba.
    - ===================

#### Notas:
> El de Ana asegura que la ausencia de los otros dos no viene de una página vacía. Una inasistencia no es un incidente: no hubo revisión de la sala (docs/uso.md, Hacer el check-out).

### [AC1-003]
> **Firma Implementación:** `test_ac1_003_reporte_antiguo_en_el_listado`

1. **Setup (Precondiciones):**
    - ===================
    - Un área activa y la solicitante Ana Rojas de esa área.
    - Reloj fijado en el martes 2026-12-01 a las 15:00, hora de Chile.
    - Una reserva aceptada de Ana para el martes 2026-12-01, con su check-out registrado ese día y una pregunta respondida `"No"`.
    - Reloj avanzado al lunes 2027-02-15 a las 15:00, hora de Chile.
    - Una reserva aceptada de Ana para el lunes 2027-02-15, con su check-out registrado ese día y una pregunta respondida `"No"`.
    - Reloj avanzado al miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un administrador, con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/configuracion/checkout/incidencias/`
    - y a cada página siguiente que ofrece el listado,
    - y leer los reportes de todas las páginas.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Todas las respuestas retornan código HTTP `200 OK`.
    - El listado muestra el reporte del 2027-02-15.
    - El listado muestra el reporte del 2026-12-01.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar los check-outs, las reservas, los usuarios y el área de prueba.
    - ===================

#### Notas:
> El criterio dice «todos los reportes». El Historial de check-out se limita a los últimos dos meses calendario (docs/uso.md): el caso falla si el listado de incidentes hereda ese recorte. El reporte de febrero está dentro de los dos meses y el de diciembre, fuera.

### [AC1-004]
> **Firma Implementación:** `test_ac1_004_listado_con_31_reportes`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y la solicitante Ana Rojas de esa área.
    - Treinta y un bloques reservados y aceptados de Ana antes del 2027-03-10, cada uno con su check-out y una pregunta respondida `"No"`.
    - Un administrador, con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/configuracion/checkout/incidencias/`
    - y a cada página siguiente que ofrece el listado,
    - y leer los reportes de todas las páginas.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Todas las respuestas retornan código HTTP `200 OK`.
    - Las páginas suman `31` reportes
    - y ninguno está repetido.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar los check-outs, las reservas, los usuarios y el área de prueba.
    - ===================

#### Notas:
> 31 supera por uno los 30 reportes por página del listado. Todos los check-outs se registran a la misma hora: el caso falla también si el orden de la paginación no desempata y un reporte se repite en dos páginas mientras otro se pierde.

### [AC1-005]
> **Firma Implementación:** `test_ac1_005_listado_sin_rol_de_administrador`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y la solicitante Ana Rojas de esa área.
    - Una reserva aceptada de Ana para el lunes 2027-03-08, con su check-out y una pregunta respondida `"No"`.
    - Un cliente HTTP sin sesión.
    - El solicitante Bruno Díaz de esa área, con la sesión iniciada en otro cliente HTTP.
    - Un validador, con la sesión iniciada en un tercer cliente HTTP.
    - Una cuenta de personal de apoyo, con la sesión iniciada en un cuarto cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/configuracion/checkout/incidencias/` con los cuatro clientes HTTP.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Ninguna de las cuatro respuestas retorna `200 OK`
    - ni contiene el nombre `"Ana Rojas"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión de los cuatro clientes HTTP.
    - Restaurar el reloj.
    - Eliminar el check-out, la reserva, los usuarios y el área de prueba.
    - ===================

#### Notas:
> Riesgo de seguridad del mismo flujo. El criterio no fija la respuesta (redirección a la puerta o rechazo): el caso solo exige que no se entregue el listado. El personal de apoyo tampoco entra: ve los mismos datos en sus propias páginas (ADR-13-03).

### [AC2-001]
> **Firma Implementación:** `test_ac2_001_reporte_con_sus_cinco_datos`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y la solicitante Ana Rojas de esa área.
    - Un miembro del personal de apoyo, Pablo Muñoz.
    - Una reserva aceptada de Ana para el lunes 2027-03-08, de 08:10 a 09:40.
    - El check-out de esa reserva, registrado por Pablo, con la pregunta `"¿El micrófono funciona?"` de la sección `"Equipamiento"` respondida `"No"` y la observación `"El micrófono no enciende"`.
    - Un administrador, con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` al reporte `/configuracion/checkout/incidencias/<id>/`
    - y leer el texto visible del reporte.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - El reporte muestra la fecha del bloque, `08/03/2027`,
    - y su horario, `08:10–09:40`.
    - El reporte muestra a la solicitante `"Ana Rojas"`.
    - El reporte muestra al personal de apoyo que lo generó, Pablo, por su nombre o por su correo.
    - El reporte muestra el tipo de incidente: la sección `"Equipamiento"` y la pregunta `"¿El micrófono funciona?"`.
    - El reporte muestra la descripción `"El micrófono no enciende"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar el check-out, la reserva, los usuarios y el área de prueba.
    - ===================

#### Notas:
> Flujo principal. Supuesto: el «tipo de incidente» es la pregunta respondida «No», con su sección, y la «descripción» es la observación del incumplimiento. El criterio también admite una clasificación propia, que el sistema no pide al registrar el check-out. El formato de la fecha no lo fija el criterio, ni si al personal de apoyo se le identifica por su nombre o por su correo: hoy es por su correo.
>
> Depende de ADR-G-29. La decisión dice si el tipo es la pregunta con su sección, como supone este caso, o un dato propio elegido de una lista, que el reporte tendría que mostrar.

### [AC2-002]
> **Firma Implementación:** `test_ac2_002_cada_incidente_con_su_descripcion`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y la solicitante Ana Rojas de esa área.
    - Una reserva aceptada de Ana para el lunes 2027-03-08.
    - Su check-out, con la pregunta `"¿El micrófono funciona?"` respondida `"No"` y la observación `"El micrófono no enciende"`,
    - la pregunta `"¿El trípode está completo?"` respondida `"No"` y la observación `"Falta una pata del trípode"`,
    - y la pregunta `"¿La sala quedó ordenada?"` respondida `"Sí"`.
    - Un administrador, con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` al reporte `/configuracion/checkout/incidencias/<id>/`
    - y leer cada incidente del reporte.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - El reporte muestra `2` incidentes.
    - El incidente `"¿El micrófono funciona?"` lleva la descripción `"El micrófono no enciende"`.
    - El incidente `"¿El trípode está completo?"` lleva la descripción `"Falta una pata del trípode"`.
    - El reporte no muestra la pregunta `"¿La sala quedó ordenada?"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar el check-out, la reserva, los usuarios y el área de prueba.
    - ===================

#### Notas:
> Un check-out genera un solo reporte aunque tenga varias preguntas respondidas «No» (docs/uso.md, Consultar las faltas de integridad).

### [AC2-003]
> **Firma Implementación:** `test_ac2_003_tipo_de_incidente_tras_cambiar_el_formulario`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y la solicitante Ana Rojas de esa área.
    - Una reserva aceptada de Ana para el lunes 2027-03-08, con su check-out y la pregunta `"¿El micrófono funciona?"` respondida `"No"`.
    - Un administrador, con la sesión iniciada en un cliente HTTP.
    - El administrador publica el formulario de check-out con esa pregunta cambiada a `"¿La consola quedó apagada?"`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` al reporte `/configuracion/checkout/incidencias/<id>/`
    - y leer el texto visible del reporte.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - El reporte muestra la pregunta `"¿El micrófono funciona?"`.
    - El reporte no muestra la pregunta `"¿La consola quedó apagada?"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Restaurar el formulario de check-out.
    - Eliminar el check-out, la reserva, los usuarios y el área de prueba.
    - ===================

#### Notas:
> La pregunta cambia de texto y conserva su identificador: el caso falla si el reporte busca el texto en el formulario vigente. US-15 AC4-004 prueba lo mismo en el registro completo del check-out, que es otra página.

### [AC2-004]
> **Firma Implementación:** `test_ac2_004_descripcion_con_html_se_muestra_como_texto`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y la solicitante Ana Rojas de esa área.
    - Una reserva aceptada de Ana para el lunes 2027-03-08, con su check-out, una pregunta respondida `"No"` y la observación `<script>alert("descripcion")</script>`.
    - Un administrador, con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` al reporte `/configuracion/checkout/incidencias/<id>/`
    - y leer el HTML y el texto visible del reporte.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - El HTML no contiene `<script>alert("descripcion")</script>` sin escapar.
    - El texto visible del reporte contiene `<script>alert("descripcion")</script>`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar el check-out, la reserva, los usuarios y el área de prueba.
    - ===================

#### Notas:
> Riesgo de seguridad del mismo flujo: la descripción la escribe el personal de apoyo y la abre una cuenta con más permisos.

### [AC2-005]
> **Firma Implementación:** `test_ac2_005_reporte_sin_permiso_para_abrirlo`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y la solicitante Ana Rojas de esa área.
    - Una reserva aceptada de Ana para el lunes 2027-03-08, con su check-out, una pregunta respondida `"No"` y la observación `"El micrófono no enciende"`.
    - Un cliente HTTP sin sesión.
    - Ana, con la sesión iniciada en otro cliente HTTP.
    - Un validador, con la sesión iniciada en un tercer cliente HTTP.
    - Una cuenta de personal de apoyo, con la sesión iniciada en un cuarto cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` al reporte `/configuracion/checkout/incidencias/<id>/` con los cuatro clientes HTTP.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Ninguna de las cuatro respuestas retorna `200 OK`
    - ni contiene la descripción `"El micrófono no enciende"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión de los cuatro clientes HTTP.
    - Restaurar el reloj.
    - Eliminar el check-out, la reserva, los usuarios y el área de prueba.
    - ===================

#### Notas:
> Es una dirección distinta de la del listado (AC1-005), con su propio permiso. El personal de apoyo tiene otra página con los mismos datos (`/apoyo/checkout/<código>/integridad/`, de US-20). El acceso a las fotos lo prueba US-15 AC3-004.
>
> Solo el administrador abre este reporte (ADR-13-03).

### [AC3-001]
> **Firma Implementación:** `test_ac3_001_fotos_del_reporte_en_tamano_legible`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Archivos subidos en una carpeta temporal.
    - Un área activa y la solicitante Ana Rojas de esa área.
    - Una reserva aceptada de Ana para el lunes 2027-03-08.
    - Su check-out, con una pregunta respondida `"No"` y una foto JPEG de 4000 × 3000 píxeles,
    - y una foto final de la sala JPEG de 3000 × 2000 píxeles.
    - Un administrador, con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` al reporte `/configuracion/checkout/incidencias/<id>/`
    - y a la dirección de cada foto que ofrece el reporte.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Todas las respuestas retornan código HTTP `200 OK`.
    - La foto del incidente que ofrece el reporte mide al menos `1280` píxeles de ancho.
    - La foto final que ofrece el reporte mide al menos `1280` píxeles de ancho.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar el check-out, la reserva, los usuarios, el área de prueba y los archivos temporales.
    - ===================

#### Notas:
> Flujo principal. Supuesto: «en tamaño legible» se lee como que desde el reporte se llega a una foto que no es una miniatura. El criterio no da una medida: `1280` píxeles de ancho es un valor de este caso. El sistema puede reducir la foto final (hoy, a 1920 píxeles de lado mayor) mientras siga siendo legible. El tamaño con que el navegador la dibuja no lo puede comprobar pytest (ADR-G-13). La foto final también es evidencia del reporte: docs/uso.md dice que incluye los antecedentes generales del cierre cuando hay incumplimientos.
>
> Depende de ADR-13-04. La decisión confirma los `1280` píxeles o fija otra medida.

### [AC3-002]
> **Firma Implementación:** `test_ac3_002_cada_incidente_con_su_foto`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Archivos subidos en una carpeta temporal.
    - Un área activa y la solicitante Ana Rojas de esa área.
    - Una reserva aceptada de Ana para el lunes 2027-03-08.
    - Su check-out, con la pregunta `"¿El micrófono funciona?"` respondida `"No"` y una foto de 40 × 30 píxeles,
    - y la pregunta `"¿El trípode está completo?"` respondida `"No"` y una foto de 50 × 20 píxeles.
    - Un administrador, con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` al reporte `/configuracion/checkout/incidencias/<id>/`
    - y a la dirección de la foto de cada incidente.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Todas las respuestas retornan código HTTP `200 OK`.
    - La foto del incidente `"¿El micrófono funciona?"` es la de 40 × 30 píxeles.
    - La foto del incidente `"¿El trípode está completo?"` es la de 50 × 20 píxeles.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar el check-out, la reserva, los usuarios, el área de prueba y los archivos temporales.
    - ===================

#### Notas:
> Las medidas distintas identifican cada foto. Una foto cruzada haría evaluar la gravedad de un incidente con la evidencia de otro.

### [AC3-003]
> **Firma Implementación:** `test_ac3_003_evidencia_en_cada_formato_admitido`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Archivos subidos en una carpeta temporal.
    - Un área activa y la solicitante Ana Rojas de esa área.
    - Una reserva aceptada de Ana para el lunes 2027-03-08.
    - Su check-out, con tres preguntas respondidas `"No"`, la primera con una foto JPEG, la segunda con una PNG y la tercera con una WebP,
    - y una foto final de la sala.
    - Un administrador, con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` al reporte `/configuracion/checkout/incidencias/<id>/`
    - y a la dirección de la foto de cada incidente
    - y a la de la foto final de la sala.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Todas las respuestas retornan código HTTP `200 OK`.
    - Las fotos se entregan con los tipos de contenido `image/jpeg`, `image/png` e `image/webp`.
    - El reporte muestra cada foto en la página, o su enlace la abre en el navegador sin descargarla.
    - El reporte muestra también la foto final de la sala en la página, o su enlace la abre en el navegador sin descargarla.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar el check-out, la reserva, los usuarios, el área de prueba y los archivos temporales.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Media
7. **Observación QA (Comentario):**
    - Defecto real desde `f323eaa` hasta hoy (`485e6c5`): el reporte no muestra ninguna foto, solo los botones «Descargar foto de integridad» y «Descargar fotografía final». AC3 pide «ver la evidencia fotográfica adjunta en tamaño legible».
    - Causa: `src/uso/templates/uso/checkout/detalle_incidencias_admin.html` solo pone enlaces, y las vistas `foto_integridad` y `foto_cierre` (`src/uso/checkout/views.py`, líneas 219 y 227) responden con `as_attachment=True`, que obliga al navegador a descargar.
    - Corrección: en la plantilla, poner sobre cada enlace un `<img>` con la misma dirección (`foto_integridad` con `caso.foto.pk` y `foto_cierre` con `registro.pk`), un `alt` que diga qué muestra y `loading="lazy"`. Para el tamaño sirve de modelo `.checkout-preview img` de `checkout.css`. Las vistas no cambian: también las usan las páginas del personal de apoyo. Si se corrigen solo las fotos de los incidentes y no la final, el caso sigue fallando.
    - Impacto: para evaluar la gravedad hay que bajar cada foto y abrirla con otro programa. La evidencia no se pierde: se baja en su tamaño original y, pasados los 10 minutos de corrección, el PDF la muestra.

#### Notas:
> Los tres formatos son los que admite el check-out (US-15 AC3). El criterio dice «ver»: con un enlace que descarga el archivo, el administrador tiene que salir del sistema y abrirlo con otro programa.
>
> Depende de ADR-13-04. Si el equipo acepta la descarga como forma de ver la evidencia, las dos últimas aserciones se retiran.
>
> Vigilar en producción (ADR-G-38): la aplicación todavía no cumple este caso. CI lo omite para no frenar la publicación; en local y en las mediciones se ejecuta y falla.

### [AC4-001]
> **Firma Implementación:** `test_ac4_001_filtro_por_fecha`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y los solicitantes Ana Rojas, Bruno Díaz y Carla Soto de esa área.
    - Una reserva aceptada de Ana para el lunes 2027-03-01, otra de Bruno para el martes 2027-03-02 y otra de Carla para el miércoles 2027-03-03.
    - El check-out de cada reserva, registrado el mismo día del bloque, con una pregunta respondida `"No"`.
    - Un administrador, con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Abrir el listado de reportes de incidente filtrado por la fecha 2027-03-02
    - y leer los reportes del listado.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - El listado muestra el reporte de Bruno.
    - El listado no muestra el reporte de Ana
    - ni el de Carla.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar los check-outs, las reservas, los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: el listado no tiene un filtro por fecha. Supuesto: el criterio no dice si el filtro es un día o un rango. El caso vale para las dos lecturas: con un rango, el inicio y el término son el 2027-03-02, y los reportes del día anterior y del siguiente comprueban los dos extremos.
>
> Depende de ADR-13-01. La decisión dice si el filtro es un día o un rango, y si la fecha es la del bloque.

### [AC4-002]
> **Firma Implementación:** `test_ac4_002_filtro_por_area_academica`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Las áreas activas `"Decanatura"` y `"Educación Continua Online"`.
    - La solicitante Ana Rojas de Decanatura y el solicitante Bruno Díaz de Educación Continua Online.
    - Una reserva aceptada de cada uno para el lunes 2027-03-08, con su check-out y una pregunta respondida `"No"`.
    - Un administrador, con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Abrir el listado de reportes de incidente filtrado por el área Decanatura
    - y leer los reportes del listado.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - El listado muestra el reporte de Ana.
    - El listado no muestra el reporte de Bruno.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar los check-outs, las reservas, los usuarios y las áreas de prueba.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: el listado no tiene un filtro por área académica.

### [AC4-003]
> **Firma Implementación:** `test_ac4_003_filtro_por_usuario_responsable`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y los solicitantes Ana Rojas y Bruno Díaz de esa área.
    - Dos reservas aceptadas de Ana, para el lunes 2027-03-01 y el lunes 2027-03-08, y una de Bruno para el martes 2027-03-02.
    - El check-out de cada reserva, con una pregunta respondida `"No"`.
    - Un administrador, con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Abrir el listado de reportes de incidente filtrado por la usuaria responsable Ana
    - y leer los reportes del listado.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - El listado muestra el reporte de Ana del 2027-03-01
    - y el del 2027-03-08.
    - El listado no muestra el reporte de Bruno.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar los check-outs, las reservas, los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: el listado no tiene un filtro por usuario responsable. Los dos reportes de Ana, con el de Bruno entre medio, aseguran que el filtro reúne todos los de una persona.

### [AC4-004]
> **Firma Implementación:** `test_ac4_004_filtros_combinados`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Las áreas activas `"Decanatura"` y `"Educación Continua Online"`.
    - La solicitante Ana Rojas de las dos áreas y el solicitante Bruno Díaz de Decanatura.
    - Una reserva aceptada de Ana para el lunes 2027-03-08 a las 08:10, por Decanatura, que cumple los tres filtros.
    - Una reserva aceptada de Ana para el martes 2027-03-09, por Decanatura, que no cumple la fecha.
    - Una reserva aceptada de Ana para el lunes 2027-03-08 a las 09:40, por Educación Continua Online, que no cumple el área.
    - Una reserva aceptada de Bruno para el lunes 2027-03-08 a las 11:10, por Decanatura, que no cumple el usuario.
    - El check-out de cada reserva, con una pregunta respondida `"No"`.
    - Un administrador, con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Abrir el listado de reportes de incidente filtrado por la fecha 2027-03-08, el área Decanatura y la usuaria responsable Ana
    - y leer los reportes del listado.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - El listado muestra un solo reporte,
    - el de Ana del 2027-03-08 a las 08:10.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar los check-outs, las reservas, los usuarios y las áreas de prueba.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: el listado no tiene estos filtros. Cada una de las otras tres reservas incumple un solo filtro, así que el reporte de más dice cuál se ignoró.

### [AC4-005]
> **Firma Implementación:** `test_ac4_005_area_de_la_reserva_y_no_del_solicitante`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Las áreas activas `"Decanatura"` y `"Educación Continua Online"`, y la solicitante Ana Rojas de las dos.
    - Una reserva aceptada de Ana para el lunes 2027-03-08, por Decanatura.
    - Una reserva aceptada de Ana para el martes 2027-03-09, por Educación Continua Online.
    - El check-out de cada reserva, con una pregunta respondida `"No"`.
    - Un administrador, con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Abrir el listado de reportes de incidente filtrado por el área Decanatura
    - y leer los reportes del listado.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - El listado muestra una sola vez el reporte del 2027-03-08.
    - El listado no muestra el reporte del 2027-03-09.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar los check-outs, las reservas, los usuarios y las áreas de prueba.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: el listado no tiene un filtro por área académica. Supuesto: el área de un reporte es la de su reserva. En el listado de sanciones de US-12 el área es la de la persona, y copiar ese filtro haría fallar este caso.
>
> Depende de ADR-13-01. La decisión dice si el área es la de la reserva o la de la persona.

### [AC4-006]
> **Firma Implementación:** `test_ac4_006_fecha_del_bloque_y_no_del_registro`

1. **Setup (Precondiciones):**
    - ===================
    - Un área activa y la solicitante Ana Rojas de esa área.
    - Reloj fijado en el martes 2027-03-09 a las 10:00, hora de Chile.
    - Una reserva aceptada de Ana para el lunes 2027-03-08, con su check-out registrado el martes 2027-03-09 y una pregunta respondida `"No"`.
    - Reloj avanzado al miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un administrador, con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Abrir el listado de reportes de incidente filtrado por la fecha 2027-03-08
    - y por la fecha 2027-03-09,
    - y leer los reportes de las dos respuestas.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Las dos respuestas retornan código HTTP `200 OK`.
    - El filtro del 2027-03-08 muestra el reporte de Ana.
    - El filtro del 2027-03-09 no lo muestra.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar el check-out, la reserva, los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: el listado no tiene un filtro por fecha. Supuesto: la fecha del filtro es la que AC2 pide mostrar en cada reporte, «fecha y bloque». El criterio también admite la fecha de registro, que es la que usan las semanas del Historial (docs/uso.md).
>
> Depende de ADR-13-01. Si se elige la fecha de registro, el resultado esperado se invierte.

### [AC4-007]
> **Firma Implementación:** `test_ac4_007_filtros_con_valores_manipulados`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y la solicitante Ana Rojas de esa área.
    - Una reserva aceptada de Ana para el lunes 2027-03-08, con su check-out y una pregunta respondida `"No"`.
    - Un administrador, con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Abrir el listado de reportes de incidente con la fecha `2027-13-45`,
    - con el área `999999`,
    - con el área `abc`,
    - con el usuario `999999`
    - y con el usuario `abc`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Ninguna de las cinco respuestas es un error del servidor.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar el check-out, la reserva, los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: el listado no tiene estos filtros. El criterio no dice qué hacer con un valor desconocido: ignorar el filtro, no mostrar reportes o avisar valen igual. El caso solo exige que no haya un `500`. Hoy pasaría porque el listado ignora los filtros: se activa junto con AC4-001 a AC4-003.

### [AC4-008]
> **Firma Implementación:** `test_ac4_008_campos_de_filtro_con_su_etiqueta`

1. **Setup (Precondiciones):**
    - ===================
    - Las áreas activas `"Decanatura"` y `"Educación Continua Online"`.
    - Un administrador, con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Abrir el listado de reportes de incidente
    - y leer su formulario de filtros.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - Existe un `<label for>` con texto `"Fecha"`, vinculado a un campo de tipo `date`.
    - Existe un `<label for>` con texto `"Área académica"`, vinculado a una lista de opciones
    - que incluye `"Decanatura"` y `"Educación Continua Online"`.
    - Existe un `<label for>` con texto `"Usuario responsable"`, vinculado a su campo.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Eliminar los usuarios y las áreas de prueba.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: el listado no tiene estos filtros. El criterio no fija los textos de las etiquetas ni si el usuario se elige de una lista o se escribe: los tres textos son los del criterio y quien implemente los filtros los confirma o los cambia en el caso (ADR-G-14).
>
> Depende de ADR-13-01. Con un rango de fechas, el caso espera un inicio y un término.

### [AC5-001]
> **Firma Implementación:** `test_ac5_001_aplicar_sancion_desde_el_reporte`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y la solicitante Ana Rojas de esa área.
    - Una reserva aceptada de Ana para el lunes 2027-03-08, con su check-out y una pregunta respondida `"No"`.
    - Un administrador, con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el formulario de sanción del reporte de Ana, con el motivo `"Daño en el micrófono"`, la fecha de inicio `2027-03-10` y la fecha de término `2027-03-20`
    - y seguir la redirección, si la hay.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Ana tiene una sola sanción,
    - con el motivo `"Daño en el micrófono"`,
    - desde el `2027-03-10` hasta el `2027-03-20`.
    - La respuesta final es el mismo reporte de Ana, con código HTTP `200 OK`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar la sanción, el check-out, la reserva, los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: el reporte no permite sancionar; hoy se hace en el detalle de la persona de la pestaña Sanciones (US-12 AC3). Supuesto: «sin salir de la vista» se lee como que el administrador sigue en el reporte después de sancionar, con o sin recarga de la página.
>
> Depende de ADR-13-02. La decisión dice si se admite recargar la página.
>
> Depende de ADR-G-30. La decisión dice desde cuándo se puede sancionar: al enviarse el reporte o al terminar el plazo de corrección.

### [AC5-002]
> **Firma Implementación:** `test_ac5_002_formulario_de_sancion_del_reporte`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y la solicitante Ana Rojas de esa área.
    - Una reserva aceptada de Ana para el lunes 2027-03-08, con su check-out y una pregunta respondida `"No"`.
    - Un administrador, con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Abrir el reporte de Ana
    - y leer su formulario de sanción.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - Existe un `<label for>` con texto `"Motivo"`, vinculado a un campo de texto obligatorio.
    - Existe un `<label for>` con texto `"Desde"`, vinculado a un campo de tipo `date`.
    - Existe un `<label for>` con texto `"Hasta (incluido)"`, vinculado a un campo de tipo `date`.
    - El formulario tiene el botón `"Sancionar"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar el check-out, la reserva, los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: el reporte no tiene un formulario de sanción. Los tres datos son los que US-12 AC3 pide para aplicar una sanción, con los textos del formulario que ya existe en el detalle de la persona. El criterio no fija los textos: quien lo implemente los confirma o los cambia en el caso (ADR-G-14).

### [AC5-003]
> **Firma Implementación:** `test_ac5_003_sancion_rechazada_en_el_mismo_reporte`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y los solicitantes Ana Rojas y Bruno Díaz de esa área.
    - Una reserva aceptada de cada uno para el lunes 2027-03-08, con su check-out y una pregunta respondida `"No"`.
    - La Oficina aplica a Bruno una sanción desde el 2027-03-09 hasta el 2027-03-31, con motivo `"Tres inasistencias en febrero"`.
    - Un administrador, con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el formulario de sanción del reporte de Ana con el motivo vacío, la fecha de inicio `2027-03-10` y la fecha de término `2027-03-20`.
    - Enviar el formulario de sanción del reporte de Bruno con el motivo `"Daño en el trípode"` y las mismas fechas.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Las dos respuestas son el mismo reporte desde el que se envió, con código HTTP `200 OK`.
    - La primera informa que falta el motivo.
    - La segunda informa que el periodo se cruza con otra sanción.
    - Ana no tiene ninguna sanción.
    - Bruno tiene solo la sanción que ya tenía.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar la sanción, los check-outs, las reservas, los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: el reporte no permite sancionar. Las reglas de la sanción las prueba US-12 AC3; aquí se prueba que el rechazo tampoco saca al administrador de la vista. Que dos sanciones no se cruzan lo dice docs/uso.md (Aplicar una sanción).

### [AC5-004]
> **Firma Implementación:** `test_ac5_004_envio_repetido_de_la_sancion`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y la solicitante Ana Rojas de esa área.
    - Una reserva aceptada de Ana para el lunes 2027-03-08, con su check-out y una pregunta respondida `"No"`.
    - Un administrador, con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar dos veces seguidas el formulario de sanción del reporte de Ana, con el motivo `"Daño en el micrófono"`, la fecha de inicio `2027-03-10` y la fecha de término `2027-03-20`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Ninguna de las dos respuestas es un error del servidor.
    - Ana tiene una sola sanción.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar la sanción, el check-out, la reserva, los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: el reporte no permite sancionar. US-12 AC3-005 prueba el envío repetido desde el detalle de la persona, que es otra entrada.
>
> Depende de ADR-13-02. La decisión dice si un reporte puede derivar en más de una sanción.

### [AC5-005]
> **Firma Implementación:** `test_ac5_005_sancion_sin_rol_de_administrador`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y la solicitante Ana Rojas de esa área.
    - Un miembro del personal de apoyo, Pablo Muñoz.
    - Una reserva aceptada de Ana para el lunes 2027-03-08, con su check-out registrado por Pablo y una pregunta respondida `"No"`.
    - Un cliente HTTP sin sesión.
    - Pablo, con la sesión iniciada en otro cliente HTTP.
    - Un validador, con la sesión iniciada en un tercer cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el formulario de sanción del reporte de Ana con los tres clientes HTTP, con el motivo `"Daño en el micrófono"`, la fecha de inicio `2027-03-10` y la fecha de término `2027-03-20`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Ana no tiene ninguna sanción.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión de los tres clientes HTTP.
    - Restaurar el reloj.
    - Eliminar el check-out, la reserva, los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: el reporte no permite sancionar. El personal de apoyo es el riesgo propio de esta entrada: ya puede leer el reporte en su propia página (docs/uso.md, Consultar las faltas de integridad), y un permiso compartido con la lectura le permitiría sancionar. Hoy pasaría porque nadie puede sancionar desde el reporte: se activa junto con AC5-001.

### [AC6-001]
> **Firma Implementación:** `test_ac6_001_sin_acciones_para_modificar_ni_eliminar`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y la solicitante Ana Rojas de esa área.
    - Una reserva aceptada de Ana para el lunes 2027-03-08, con su check-out recién registrado y una pregunta respondida `"No"`.
    - Un administrador, con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` al listado `/configuracion/checkout/incidencias/`
    - y al reporte `/configuracion/checkout/incidencias/<id>/`,
    - y leer los enlaces, los botones y los formularios de las dos páginas.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Las dos respuestas retornan código HTTP `200 OK`.
    - El listado muestra el check-out de Ana y el reporte muestra su incidente.
    - Ningún enlace, botón ni formulario de las dos páginas lleva a `/apoyo/checkout/<código>/editar/`.
    - Ningún enlace ni botón de las dos páginas dice `"Modificar"`, `"Editar"`, `"Eliminar"` ni `"Borrar"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar el check-out, la reserva, los usuarios y el área de prueba.
    - ===================

#### Notas:
> Flujo principal. El check-out está recién registrado porque durante sus primeros 10 minutos existe la acción de modificarlo para su autor (US-15 AC4): es el momento en que podría ofrecerse por error al administrador.

### [AC6-002]
> **Firma Implementación:** `test_ac6_002_peticiones_directas_no_alteran_el_reporte`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y la solicitante Ana Rojas de esa área.
    - Un miembro del personal de apoyo, Pablo Muñoz.
    - Una reserva aceptada de Ana para el lunes 2027-03-08, con su check-out recién registrado por Pablo, una pregunta respondida `"No"` y la observación `"El micrófono no enciende"`.
    - Un administrador, con la sesión iniciada en un cliente HTTP.
    - Otro administrador, que también tiene el rol de apoyo, con la sesión iniciada en un segundo cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `POST` a `/apoyo/checkout/<código>/editar/` con los dos clientes HTTP, para dejar el check-out como inasistencia.
    - Realizar `POST` y `DELETE` al reporte del administrador `/configuracion/checkout/incidencias/<id>/` con los dos clientes HTTP.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El check-out sigue registrado con la asistencia de Ana.
    - Sigue teniendo una sola pregunta respondida `"No"`,
    - con la observación `"El micrófono no enciende"`
    - y sin marca de edición.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión de los dos clientes HTTP.
    - Restaurar el reloj.
    - Eliminar el check-out, la reserva, los usuarios y el área de prueba.
    - ===================

#### Notas:
> Corregir el check-out a inasistencia retira sus respuestas y sus fotos (docs/uso.md, Modificar un check-out), así que es la edición que haría desaparecer el reporte. Un administrador que además sea el autor del check-out puede corregirlo durante 10 minutos como personal de apoyo (US-15 AC4): ese cruce de roles no lo resuelve el criterio y el caso no lo prueba.

### [AC6-003]
> **Firma Implementación:** `test_ac6_003_reserva_con_reporte_no_se_borra_en_admin`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y la solicitante Ana Rojas de esa área.
    - Una reserva aceptada de Ana para el lunes 2027-03-08, con su check-out, una pregunta respondida `"No"` y la observación `"El micrófono no enciende"`.
    - Un superusuario, con el rol de administrador y la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `POST` a la eliminación de la reserva en `/admin/`, con la confirmación.
    - Realizar `POST` a la acción de eliminar las reservas seleccionadas del listado de `/admin/`, con la confirmación.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La reserva de Ana sigue registrada.
    - Su check-out sigue registrado, con la observación `"El micrófono no enciende"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar el check-out, la reserva, los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_90
    - consultas_lectura:sum_90
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_90

#### Notas:
> `/admin/` no lista los check-outs, pero sí las solicitudes (docs/uso.md, Superusuario y panel de Django), y el reporte depende de la reserva. docs/uso.md dice que una solicitud resuelta no se borra. La eliminación individual y la acción del listado son dos caminos distintos de `/admin/`.
>
> Ajuste de salud: Desde `8849f74` (US-15), el panel de solicitudes de `/admin/` lee también el check-out de cada bloque, y eso no es de US-13. Trae toda la subida de cada métrica: `consultas_db` y `consultas_lectura` +3 (`consultas_db` pasa de 16 a 19), `memoria_peak_mb` de 0,996 a 1,046 MB y `memoria_final_mb` de 0,812 a 0,843 MB. Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90` descuentan esa parte. N tiene tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste.

### [AC7-001]
> **Firma Implementación:** `test_ac7_001_reporte_con_su_sancion_derivada`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y la solicitante Ana Rojas de esa área.
    - Una reserva aceptada de Ana para el lunes 2027-03-08, con su check-out y una pregunta respondida `"No"`.
    - Un administrador, con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el formulario de sanción del reporte de Ana, con el motivo `"Daño en el micrófono"`, la fecha de inicio `2027-03-10` y la fecha de término `2027-03-20`.
    - Abrir el reporte de Ana
    - y leer lo que indica sobre su sanción.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - El reporte indica que derivó en una sanción,
    - con el motivo `"Daño en el micrófono"`
    - y el periodo `del 10 al 20 de marzo`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar la sanción, el check-out, la reserva, los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: el reporte no indica si derivó en una sanción y una sanción no guarda de qué reporte viene. Supuesto: un reporte «derivó en una sanción» cuando la sanción se aplicó desde él (AC5). El envío va en Ejecución porque hoy no se puede hacer en Setup; cuando exista AC5, pasa a Setup. El criterio no dice qué identifica a la sanción: se toman el motivo y el periodo.
>
> Depende de ADR-13-02. La decisión dice cuándo una sanción deriva de un reporte y cómo se guarda ese vínculo.

### [AC7-002]
> **Firma Implementación:** `test_ac7_002_sancion_solo_en_el_reporte_del_que_deriva`

1. **Setup (Precondiciones):**
    - ===================
    - Un área activa y la solicitante Ana Rojas de esa área.
    - Reloj fijado en el lunes 2027-02-01 a las 10:00, hora de Chile.
    - La Oficina aplica a Ana una sanción desde el 2027-02-01 hasta el 2027-02-14, con motivo `"Tres inasistencias en enero"`.
    - Reloj avanzado al miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Dos reservas aceptadas de Ana, para el lunes 2027-03-08 y el martes 2027-03-09, cada una con su check-out y una pregunta respondida `"No"`.
    - Un administrador, con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el formulario de sanción del reporte del 2027-03-08, con el motivo `"Daño en el micrófono"`, la fecha de inicio `2027-03-10` y la fecha de término `2027-03-20`.
    - Abrir los dos reportes
    - y leer lo que indica cada uno sobre su sanción.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Las dos respuestas retornan código HTTP `200 OK`.
    - El reporte del 2027-03-08 indica la sanción con el motivo `"Daño en el micrófono"`.
    - El reporte del 2027-03-09 indica que no derivó en una sanción.
    - Ninguno de los dos indica la sanción con el motivo `"Tres inasistencias en enero"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las sanciones, los check-outs, las reservas, los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: mismo supuesto que AC7-001. El caso falla si el reporte muestra las sanciones del solicitante en vez de la que derivó de él.
>
> Depende de ADR-13-02, igual que AC7-001.

### [AC7-003]
> **Firma Implementación:** `test_ac7_003_reporte_con_su_sancion_levantada`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y la solicitante Ana Rojas de esa área.
    - Una reserva aceptada de Ana para el lunes 2027-03-08, con su check-out y una pregunta respondida `"No"`.
    - Un administrador, con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el formulario de sanción del reporte de Ana, con el motivo `"Daño en el micrófono"`, la fecha de inicio `2027-03-10` y la fecha de término `2027-03-20`.
    - Levantar esa sanción, con el motivo `"Se comprobó que el daño era previo"`.
    - Abrir el reporte de Ana
    - y leer lo que indica sobre su sanción.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - El reporte indica que derivó en la sanción con el motivo `"Daño en el micrófono"`
    - y que esa sanción está levantada.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar la sanción, el check-out, la reserva, los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: mismo supuesto que AC7-001. El criterio dice «si ya derivó»: haberla levantado no cambia que derivó. Sin el estado, el administrador creería que la sanción sigue vigente. Levantar no borra la sanción (docs/uso.md, Levantar una sanción).
