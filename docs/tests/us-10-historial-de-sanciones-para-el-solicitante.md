# Documentación de Pruebas: US-10: Historial de Sanciones (para el solicitante)

## Historia de Usuario
> **Como** usuario solicitante,
<br>
> **Quiero** ver si tengo una sanción activa, desde cuándo, hasta cuándo y por qué motivo,
<br>
> **Para** entender por qué no puedo reservar y saber cuándo se me habilita de nuevo.

---

**Ruta Implementación:** `src/solicitudes/tests/test_historial_de_sanciones.py`

## Criterios de Aceptación
- **AC1: Sanción vigente con motivo, inicio y término:** Si el usuario tiene una sanción vigente, el sistema debe mostrarla con motivo, fecha de inicio y fecha de término.
  - **[001]:** Sanción vigente en Mis sanciones con su motivo, su fecha de inicio y su fecha de término (confirmar el flujo principal en que el solicitante sancionado ve su sanción vigente con los tres datos que pide el criterio)
  - **[002]:** Sanción que empieza el mismo día de la consulta (verificar que la sanción se muestra como vigente desde su primer día y no desde el siguiente)
  - **[003]:** Sanción levantada por la Oficina antes de su término (impedir que se muestre como vigente una sanción que ya no rige)
  - **[004]:** Motivo con código HTML o JavaScript (proteger la página frente a un motivo con etiquetas o código, que debe mostrarse como texto)
- **AC2: Formulario bloqueado con mensaje y fecha de habilitación:** Con sanción vigente, el formulario de solicitud debe mostrarse bloqueado, con el mensaje y la fecha en que se habilita nuevamente.
  - **[001]:** Formulario de solicitud con una sanción vigente (confirmar el flujo principal en que el solicitante sancionado ve el formulario bloqueado, el mensaje y el día en que puede volver a pedir, que es el siguiente al término)
  - **[002]:** Sanción aplicada con el formulario ya recorrido hasta el último paso (impedir que el envío final guarde una solicitud cuando la sanción llegó a mitad del formulario o cuando se elude la pantalla bloqueada)
  - **[003]:** Entrada al formulario por el área del solicitante (asegurar que el bloqueo alcanza también a la entrada directa por área y no solo a la página general del formulario)
  - **[004]:** Formulario de solicitud después de que la Oficina levanta la sanción (asegurar que una sanción levantada deja de bloquear el formulario y quita el aviso)
- **AC3: Aviso de sanción visible al iniciar sesión:** El aviso de sanción debe ser visible al iniciar sesión, no solo dentro del formulario.
  - **[001]:** Aviso de sanción en la página de llegada al iniciar sesión (confirmar el flujo principal en que el solicitante sancionado ve el aviso, con el día en que puede volver a pedir, apenas ingresa)
  - **[002]:** Aviso de sanción en las páginas del solicitante distintas del formulario (garantizar que el aviso no queda solo dentro del formulario de solicitud)
  - **[003]:** Solicitante sin sanción mientras otro solicitante está sancionado (impedir que el aviso aparezca a quien no tiene una sanción vigente propia)
- **AC4: Consulta de las sanciones pasadas:** El usuario debe poder consultar sus sanciones pasadas con su motivo y periodo.
  - **[001]:** Consulta de las sanciones pasadas en Mis sanciones con su motivo y su periodo (confirmar el flujo principal en que el solicitante ve cada una de sus sanciones terminadas con su motivo y su periodo)
  - **[002]:** Sanción levantada por la Oficina antes de su término (garantizar que la sanción levantada sigue en el historial con su motivo y su periodo)
  - **[003]:** Sanción vigente junto a sanciones pasadas (asegurar que la vigente no aparece entre las pasadas ni una pasada como vigente)
  - **[004]:** Sanciones de otro solicitante (impedir que Mis sanciones muestre sanciones, vigentes o pasadas, que no son del usuario)
  - **[005]:** Consulta de Mis sanciones sin sesión (impedir que alguien sin sesión vea sanciones)
- **AC5: Rehabilitación automática al vencer el término:** Al vencer la fecha de término, el sistema debe rehabilitar automáticamente al usuario sin intervención del administrador.
  - **[001]:** Formulario de solicitud el día siguiente al término (confirmar el flujo principal en que el solicitante vuelve a ver el formulario y deja de ver el aviso sin que el administrador haga nada)
  - **[002]:** Formulario de solicitud en el último minuto del día de término, en hora de Chile (verificar que la sanción sigue rigiendo todo su último día y que el cambio de día no se calcula en UTC)
  - **[003]:** Envío completo de una solicitud el día siguiente al término (garantizar que la rehabilitación alcanza al guardado de la solicitud y no solo a la pantalla)
- **AC6: Estado de las reservas aprobadas antes de la sanción:** Las reservas ya aprobadas antes de la sanción se mantienen: siguen ocupando su bloque y se confirman como siempre. La sanción solo impide enviar solicitudes nuevas (ADR-10-02).
  - **[001]:** Reserva aprobada antes de que la Oficina aplique la sanción (garantizar que la reserva se mantiene: sigue aceptada y su bloque no vuelve a ofrecerse)
  - **[002]:** Confirmación de una reserva aprobada antes de la sanción (verificar que la reserva se puede confirmar como siempre, aunque la sanción esté vigente)

---

## Casos de Prueba

### [AC1-001]
> **Firma Implementación:** `test_ac1_001_sancion_vigente_con_motivo_inicio_y_termino`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y un solicitante de esa área, con la sesión iniciada en un cliente HTTP.
    - La Oficina aplica al solicitante una sanción desde el 2027-03-01 hasta el 2027-03-31, con motivo `"Tres inasistencias en febrero"`.
    - Parámetros del sistema con valores por defecto (`Parametros.cargar()`).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/solicitar/mis-sanciones/`
    - y leer la sección de la sanción vigente.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - La sección de la sanción vigente muestra una sola sanción
    - con el motivo `"Tres inasistencias en febrero"`,
    - la fecha de inicio `01/03/2027`
    - y la fecha de término `31/03/2027`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar la sanción, el usuario y el área de prueba.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_50
    - consultas_lectura:sum_90

#### Notas:
> Flujo principal del criterio. El criterio no dice dónde se muestra la sanción: docs/uso.md (Mis sanciones) dice que la pestaña Mis sanciones muestra primero la vigente, y se toma esa página. El formato de las fechas no lo fija el criterio. El reloj se fija para que el caso no dependa del día de ejecución.
>
> Ajuste de salud: La página dibuja la franja «por confirmar» de US-03, que desde `e3aaafc` lee `Parametros`. De ahí vienen `consultas_lectura` +1 y una de las 2 consultas que sube `consultas_db`, que no son de US-10. La otra es la creación de la fila de `Parametros`, que ahora va en el Setup y no se descuenta; tampoco la memoria de ese commit (pico +20,8 y final +19,0 KB), porque no se separó cuánto es de crear la fila. Las etiquetas `consultas_db:sum_50` y `consultas_lectura:sum_90` descuentan lo ajeno. Revisar N en el ciclo siguiente: con la fila en el Setup, toda la subida de `consultas_db` es ajena. Quitarlas cuando la métrica dé 100 sin ajuste. Auditoría de US-10 en `485e6c5`.

### [AC1-002]
> **Firma Implementación:** `test_ac1_002_sancion_que_empieza_hoy_es_vigente`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y un solicitante de esa área, con la sesión iniciada en un cliente HTTP.
    - La Oficina aplica al solicitante una sanción desde el 2027-03-10 hasta el 2027-04-08, con motivo `"Inasistencia del 2027-03-09"`.
    - Parámetros del sistema con valores por defecto (`Parametros.cargar()`).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/solicitar/mis-sanciones/`
    - y leer la sección de la sanción vigente.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - La sección de la sanción vigente muestra la sanción con el motivo `"Inasistencia del 2027-03-09"`
    - y la fecha de inicio `10/03/2027`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar la sanción, el usuario y el área de prueba.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_50
    - consultas_lectura:sum_90

#### Notas:
> Límite inferior de la vigencia: docs/uso.md dice que la sanción rige desde su primer día. No se prueba una sanción que empiece mañana porque el sistema no permite aplicarla con inicio futuro (docs/uso.md, Aplicar una sanción).
>
> Ajuste de salud: La página dibuja la franja «por confirmar» de US-03, que desde `e3aaafc` lee `Parametros`. De ahí vienen `consultas_lectura` +1 y una de las 2 consultas que sube `consultas_db`, que no son de US-10. La otra es la creación de la fila de `Parametros`, que ahora va en el Setup y no se descuenta; tampoco la memoria de ese commit (pico +20,8 y final +19,1 KB), porque no se separó cuánto es de crear la fila. Las etiquetas `consultas_db:sum_50` y `consultas_lectura:sum_90` descuentan lo ajeno. Revisar N en el ciclo siguiente: con la fila en el Setup, toda la subida de `consultas_db` es ajena. Quitarlas cuando la métrica dé 100 sin ajuste. Auditoría de US-10 en `485e6c5`.

### [AC1-003]
> **Firma Implementación:** `test_ac1_003_sancion_levantada_no_se_muestra_vigente`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el viernes 2027-03-05 a las 10:00, hora de Chile.
    - Un área activa y un solicitante de esa área.
    - La Oficina aplica al solicitante una sanción desde el 2027-03-01 hasta el 2027-03-31, con motivo `"Tres inasistencias en febrero"`.
    - La Oficina levanta la sanción ese día, con motivo `"Error en el registro de asistencia"`.
    - Reloj avanzado al miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Sesión del solicitante iniciada en un cliente HTTP.
    - Parámetros del sistema con valores por defecto (`Parametros.cargar()`).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/solicitar/mis-sanciones/`
    - y leer la sección de la sanción vigente.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - Ninguna sanción aparece como vigente.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar la sanción, el usuario y el área de prueba.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_50
    - consultas_lectura:sum_90

#### Notas:
> El término (2027-03-31) todavía no llega: el caso falla si la vigencia se calcula solo con las fechas y no con el levantamiento. Que la levantada siga en el historial lo prueba AC4-002.
>
> Ajuste de salud: La página dibuja la franja «por confirmar» de US-03, que desde `e3aaafc` lee `Parametros`. De ahí vienen `consultas_lectura` +1 y una de las 2 consultas que sube `consultas_db`, que no son de US-10. La otra es la creación de la fila de `Parametros`, que ahora va en el Setup y no se descuenta; tampoco la memoria de ese commit (pico +21,2 y final +19,5 KB), porque no se separó cuánto es de crear la fila. Las etiquetas `consultas_db:sum_50` y `consultas_lectura:sum_90` descuentan lo ajeno. Revisar N en el ciclo siguiente: con la fila en el Setup, toda la subida de `consultas_db` es ajena. Quitarlas cuando la métrica dé 100 sin ajuste. Auditoría de US-10 en `485e6c5`.

### [AC1-004]
> **Firma Implementación:** `test_ac1_004_motivo_con_html_se_muestra_como_texto`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y un solicitante de esa área, con la sesión iniciada en un cliente HTTP.
    - La Oficina aplica al solicitante una sanción desde el 2027-03-01 hasta el 2027-03-31, con motivo `"<script>alert('sancion')</script> Inasistencias"`.
    - Parámetros del sistema con valores por defecto (`Parametros.cargar()`).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/solicitar/mis-sanciones/`
    - y leer el HTML de la página.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - La página no contiene el elemento `<script>alert('sancion')</script>`.
    - El motivo se muestra como texto: `<script>alert('sancion')</script> Inasistencias`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar la sanción, el usuario y el área de prueba.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_50
    - consultas_lectura:sum_90

#### Notas:
> Riesgo de seguridad del mismo flujo: el motivo lo escribe la Oficina como texto libre y se muestra al solicitante.
>
> Ajuste de salud: La página dibuja la franja «por confirmar» de US-03, que desde `e3aaafc` lee `Parametros`. De ahí vienen `consultas_lectura` +1 y una de las 2 consultas que sube `consultas_db`, que no son de US-10. La otra es la creación de la fila de `Parametros`, que ahora va en el Setup y no se descuenta; tampoco la memoria de ese commit (pico +21,3 y final +20,0 KB), porque no se separó cuánto es de crear la fila. Las etiquetas `consultas_db:sum_50` y `consultas_lectura:sum_90` descuentan lo ajeno. Revisar N en el ciclo siguiente: con la fila en el Setup, toda la subida de `consultas_db` es ajena. Quitarlas cuando la métrica dé 100 sin ajuste. Auditoría de US-10 en `485e6c5`.

### [AC2-001]
> **Firma Implementación:** `test_ac2_001_formulario_bloqueado_con_mensaje_y_fecha`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y un solicitante de esa área, con la sesión iniciada en un cliente HTTP.
    - Los bloques de la jornada inicial de 08:10 a 09:40 y de 09:40 a 11:10.
    - La Oficina aplica al solicitante una sanción desde el 2027-03-01 hasta el 2027-03-31, con motivo `"Tres inasistencias en febrero"`.
    - Parámetros del sistema con valores por defecto (`Parametros.cargar()`).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/solicitar/`
    - y leer la página.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - La página no ofrece campos para elegir la fecha o los bloques.
    - La página no ofrece un botón para avanzar o enviar la solicitud.
    - La página muestra el mensaje `"No puedes solicitar por ahora"`
    - y la fecha en que se habilita nuevamente: `"Desde el jueves 1 de abril de 2027"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar la sanción, el usuario y el área de prueba.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_50
    - consultas_lectura:sum_90

#### Notas:
> Flujo principal del criterio. El texto del mensaje es el de docs/uso.md (Mis sanciones); el criterio no lo fija. La fecha en que se habilita es el día siguiente al término, porque la sanción rige hasta las 23:59 de su último día (docs/uso.md). El término es fin de mes para que un cálculo del día siguiente que no cambie de mes falle. Los bloques existen para que el formulario tenga algo que ofrecer si no está bloqueado.
>
> Ajuste de salud: La página dibuja la franja «por confirmar» de US-03, que desde `e3aaafc` lee `Parametros`. De ahí vienen `consultas_lectura` +1 y una de las 2 consultas que sube `consultas_db`, que no son de US-10. La otra es la creación de la fila de `Parametros`, que ahora va en el Setup y no se descuenta; tampoco la memoria de ese commit (pico +23,8 y final +20,3 KB), porque no se separó cuánto es de crear la fila. Las etiquetas `consultas_db:sum_50` y `consultas_lectura:sum_90` descuentan lo ajeno. Revisar N en el ciclo siguiente: con la fila en el Setup, toda la subida de `consultas_db` es ajena. Quitarlas cuando la métrica dé 100 sin ajuste. Auditoría de US-10 en `485e6c5`.

### [AC2-002]
> **Firma Implementación:** `test_ac2_002_sancion_aplicada_a_mitad_del_formulario`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y un solicitante de esa área, con la sesión iniciada en un cliente HTTP.
    - Los bloques de la jornada inicial de 08:10 a 09:40 y de 09:40 a 11:10.
    - El solicitante recorre los pasos del formulario hasta el último, sin sanción, con el lunes 2027-03-22 y el bloque de 08:10 a 09:40.
    - La Oficina aplica al solicitante una sanción desde el 2027-03-10 hasta el 2027-03-31, con motivo `"Tres inasistencias en febrero"`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el último paso del formulario con `POST` a `/solicitar/?paso=3`
    - y leer la página.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El solicitante no tiene ninguna solicitud guardada.
    - La página muestra el mensaje `"No puedes solicitar por ahora"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, la sanción, el usuario y el área de prueba.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_90
    - consultas_lectura:sum_90

#### Notas:
> El bloqueo tiene que valer en el servidor y no solo en la pantalla: el envío final llega con el formulario ya recorrido, como pasaría si la Oficina sanciona mientras el solicitante pide la sala, o si alguien envía el último paso sin pasar por la pantalla bloqueada.
>
> Ajuste de salud: La página dibuja la franja «por confirmar» de US-03, que desde `e3aaafc` lee `Parametros`: `consultas_db` +1 y `consultas_lectura` +1, que no son de US-10. Las etiquetas `consultas_db:sum_90` y `consultas_lectura:sum_90` descuentan esa parte. Quitarlas cuando la métrica dé 100 sin ajuste. Auditoría de US-10 en `485e6c5`.

### [AC2-003]
> **Firma Implementación:** `test_ac2_003_entrada_por_area_bloqueada`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Dos áreas activas y un solicitante de ambas, con la sesión iniciada en un cliente HTTP.
    - Los bloques de la jornada inicial de 08:10 a 09:40 y de 09:40 a 11:10.
    - La Oficina aplica al solicitante una sanción desde el 2027-03-01 hasta el 2027-03-31, con motivo `"Tres inasistencias en febrero"`.
    - Parámetros del sistema con valores por defecto (`Parametros.cargar()`).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/solicitar/area/`, la entrada del formulario por el área
    - y leer la página.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - La página no ofrece campos para elegir el área, la fecha o los bloques.
    - La página no ofrece un botón para avanzar o enviar la solicitud.
    - La página muestra el mensaje `"No puedes solicitar por ahora"`
    - y la fecha en que se habilita nuevamente: `"Desde el jueves 1 de abril de 2027"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar la sanción, el usuario y las áreas de prueba.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_50
    - consultas_lectura:sum_90

#### Notas:
> docs/diagramas.md (Pedir la sala con una sanción vigente) nombra dos entradas al formulario, la general y la del área: este caso prueba la segunda, con el mismo oráculo que AC2-001. La elección del área solo aparece a quien tiene más de un área (con una sola, `/solicitar/area/` la fija y redirige al formulario), por eso el solicitante tiene dos.
>
> Ajuste de salud: La página dibuja la franja «por confirmar» de US-03, que desde `e3aaafc` lee `Parametros`. De ahí vienen `consultas_lectura` +1 y una de las 2 consultas que sube `consultas_db`, que no son de US-10. La otra es la creación de la fila de `Parametros`, que ahora va en el Setup y no se descuenta; tampoco la memoria de ese commit (pico +22,9 y final +19,5 KB), porque no se separó cuánto es de crear la fila. Las etiquetas `consultas_db:sum_50` y `consultas_lectura:sum_90` descuentan lo ajeno. Revisar N en el ciclo siguiente: con la fila en el Setup, toda la subida de `consultas_db` es ajena. Quitarlas cuando la métrica dé 100 sin ajuste. Auditoría de US-10 en `485e6c5`.

### [AC2-004]
> **Firma Implementación:** `test_ac2_004_formulario_tras_levantar_la_sancion`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el viernes 2027-03-05 a las 10:00, hora de Chile.
    - Un área activa y un solicitante de esa área.
    - Los bloques de la jornada inicial de 08:10 a 09:40 y de 09:40 a 11:10.
    - La Oficina aplica al solicitante una sanción desde el 2027-03-01 hasta el 2027-03-31, con motivo `"Tres inasistencias en febrero"`.
    - La Oficina levanta la sanción ese día, con motivo `"Error en el registro de asistencia"`.
    - Reloj avanzado al miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Sesión del solicitante iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/solicitar/`
    - y leer la página.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - La página ofrece el formulario de solicitud: el lunes 2027-03-22 se puede elegir en el calendario.
    - La página no muestra el mensaje `"No puedes solicitar por ahora"`.
    - La página no muestra el aviso `"Tienes una sanción vigente"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar la sanción, el usuario y el área de prueba.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_90
    - consultas_lectura:sum_90

#### Notas:
> AC1-003 prueba que la sanción levantada deja de mostrarse como vigente; este caso prueba que también deja de bloquear (AC2) y de avisar (AC3). El término no llegó: lo único que la termina es que la Oficina la levante.
>
> Ajuste de salud: La página dibuja la franja «por confirmar» de US-03, que desde `e3aaafc` lee `Parametros`: `consultas_db` +1 y `consultas_lectura` +1, que no son de US-10. Las etiquetas `consultas_db:sum_90` y `consultas_lectura:sum_90` descuentan esa parte. Quitarlas cuando la métrica dé 100 sin ajuste. Auditoría de US-10 en `485e6c5`.

### [AC3-001]
> **Firma Implementación:** `test_ac3_001_aviso_visible_al_iniciar_sesion`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y un solicitante de esa área, con contraseña conocida.
    - Un cliente HTTP sin sesión.
    - La Oficina aplica al solicitante una sanción desde el 2027-03-01 hasta el 2027-03-31, con motivo `"Tres inasistencias en febrero"`.
    - Parámetros del sistema con valores por defecto (`Parametros.cargar()`).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el correo y la contraseña del solicitante con `POST` a `/solicitante/entrar/`
    - siguiendo la redirección (`HX-Redirect`)
    - y leer la página de llegada.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La página de llegada responde `200 OK`.
    - La página de llegada muestra el aviso `"Tienes una sanción vigente"`
    - con el día en que puede volver a solicitar: `jueves 1 de abril de 2027`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar la sanción, el usuario y el área de prueba.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_50
    - consultas_lectura:sum_90

#### Notas:
> Flujo principal del criterio. Se interpreta «al iniciar sesión» como la página a la que llega el solicitante después de ingresar. El contenido del aviso no lo fija el criterio: se verifica que diga que hay una sanción vigente y la fecha en que se habilita, que es lo que la historia quiere que sepa el solicitante.
>
> El ingreso del solicitante lleva al formulario de solicitud (US-01 AC3), que con una sanción vigente es la pantalla bloqueada de AC2. Esa pantalla no dibuja la franja de las demás páginas porque dice lo mismo en grande; el caso acepta cualquiera de las dos, porque el criterio pide que el aviso se vea al ingresar, no dónde. Que se vea también fuera del formulario lo prueba AC3-002. docs/uso.md dice que la franja sale en todas las pantallas del solicitante.
>
> Ajuste de salud: La página dibuja la franja «por confirmar» de US-03, que desde `e3aaafc` lee `Parametros`. De ahí vienen `consultas_lectura` +1 y una de las 2 consultas que sube `consultas_db`, que no son de US-10. La otra es la creación de la fila de `Parametros`, que ahora va en el Setup y no se descuenta; tampoco la memoria de ese commit (final +20,9 KB), porque no se separó cuánto es de crear la fila. Las etiquetas `consultas_db:sum_50` y `consultas_lectura:sum_90` descuentan lo ajeno. Revisar N en el ciclo siguiente: con la fila en el Setup, toda la subida de `consultas_db` es ajena. Quitarlas cuando la métrica dé 100 sin ajuste. Auditoría de US-10 en `485e6c5`.

### [AC3-002]
> **Firma Implementación:** `test_ac3_002_aviso_visible_fuera_del_formulario`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y un solicitante de esa área, con la sesión iniciada en un cliente HTTP.
    - La Oficina aplica al solicitante una sanción desde el 2027-03-01 hasta el 2027-03-31, con motivo `"Tres inasistencias en febrero"`.
    - Parámetros del sistema con valores por defecto (`Parametros.cargar()`).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/solicitar/mis-solicitudes/`
    - y leer su página.
    - Realizar `GET` a `/solicitar/mis-sanciones/`
    - y leer su página.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Mis solicitudes muestra la franja de aviso de sanción
    - con el día en que puede volver a solicitar: `jueves 1 de abril de 2027`.
    - Mis sanciones muestra la franja de aviso de sanción
    - con el día en que puede volver a solicitar: `jueves 1 de abril de 2027`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar la sanción, el usuario y el área de prueba.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_80
    - consultas_lectura:sum_90
    - memoria_peak_mb:sum_70
    - memoria_final_mb:sum_60

#### Notas:
> «No solo dentro del formulario»: se eligen las dos páginas del solicitante que no son el formulario y que docs/uso.md nombra junto a él (Mis solicitudes y Mis sanciones). Fuera del formulario el aviso es la franja que docs/uso.md (Mis sanciones) describe bajo el encabezado.
>
> Ajuste de salud: El caso abre páginas que crecen con otras historias. De la franja «por confirmar» de US-03 (`e3aaafc`, +2) y del corte de la disputa de US-06 (`ca92549`, +1) vienen 3 de las 4 consultas de más y las 3 lecturas; de `ca92549` vienen `memoria_peak_mb` +28,5 KB y `memoria_final_mb` +28,1 KB. Nada de eso es de US-10. La cuarta consulta es la creación de la fila de `Parametros`, que ahora va en el Setup y no se descuenta; tampoco la memoria de `e3aaafc` (+22,9 y +21,0 KB), porque no se separó cuánto es de crear la fila. Las etiquetas `consultas_db:sum_80`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_70` y `memoria_final_mb:sum_60` descuentan lo ajeno. Quitarlas cuando la métrica dé 100 sin ajuste. Auditoría de US-10 en `485e6c5`.

### [AC3-003]
> **Firma Implementación:** `test_ac3_003_sin_sancion_propia_no_hay_aviso`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y dos solicitantes de esa área, A y B.
    - La Oficina aplica a B una sanción desde el 2027-03-01 hasta el 2027-03-31, con motivo `"Tres inasistencias en febrero"`.
    - Sesión de A, sin sanciones, iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/solicitar/`
    - y leer su página.
    - Realizar `GET` a `/solicitar/mis-solicitudes/`
    - y leer su página.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El formulario de solicitud no muestra el aviso `"Tienes una sanción vigente"`.
    - Mis solicitudes no muestra el aviso `"Tienes una sanción vigente"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar la sanción, los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_90
    - consultas_lectura:sum_90
    - memoria_peak_mb:sum_70
    - memoria_final_mb:sum_70

#### Notas:
> El aviso es de la sanción propia: B está sancionado para que el caso falle si el aviso se decide con las sanciones de cualquiera y no con las del usuario de la sesión.
>
> Ajuste de salud: El caso abre en Ejecución el formulario de US-02 y Mis solicitudes de US-09, que crecen con otras historias. Desde el objetivo, de la franja «por confirmar» de US-03 (`e3aaafc`, +2) y del corte de la disputa de US-06 (`ca92549`, +1) vienen `consultas_db` +3 y `consultas_lectura` +3; de la vigencia de los bloques de US-18 (`ed1621b`), `memoria_peak_mb` +11,1 KB; y de `ca92549`, `memoria_final_mb` +28,2 KB. Nada de eso es de US-10. Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_70` y `memoria_final_mb:sum_70` descuentan esa parte. La mediana ya absorbió los saltos anteriores a `de79529`. Quitarlas cuando la métrica dé 100 sin ajuste. Auditoría de US-10 en `485e6c5`.

### [AC4-001]
> **Firma Implementación:** `test_ac4_001_sanciones_pasadas_con_motivo_y_periodo`

1. **Setup (Precondiciones):**
    - ===================
    - Un área activa y un solicitante de esa área.
    - Reloj fijado en el lunes 2027-01-04 a las 10:00, hora de Chile.
    - La Oficina aplica al solicitante la sanción A desde el 2027-01-04 hasta el 2027-01-15, con motivo `"Dos inasistencias en diciembre"`.
    - Reloj avanzado al lunes 2027-02-01 a las 10:00, hora de Chile.
    - La Oficina aplica al solicitante la sanción B desde el 2027-02-01 hasta el 2027-02-10, con motivo `"Cancelación en la semana de la reserva"`.
    - Reloj avanzado al miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Sesión del solicitante iniciada en un cliente HTTP.
    - Parámetros del sistema con valores por defecto (`Parametros.cargar()`).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/solicitar/mis-sanciones/`
    - y leer la sección de las sanciones anteriores.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - La sección de las sanciones anteriores muestra dos sanciones.
    - La sanción A muestra el motivo `"Dos inasistencias en diciembre"`
    - y el periodo del `04/01/2027` al `15/01/2027`.
    - La sanción B muestra el motivo `"Cancelación en la semana de la reserva"`
    - y el periodo del `01/02/2027` al `10/02/2027`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las sanciones, el usuario y el área de prueba.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_50
    - consultas_lectura:sum_90

#### Notas:
> Flujo principal del criterio. Las sanciones se aplican con el reloj en su fecha de inicio, como lo haría la Oficina, y el reloj avanza después: así terminan solas, sin crearlas ya vencidas. Son dos para que falle una página que muestre solo la última. El criterio no fija el orden de las pasadas y el caso no lo verifica.
>
> Ajuste de salud: La página dibuja la franja «por confirmar» de US-03, que desde `e3aaafc` lee `Parametros`. De ahí vienen `consultas_lectura` +1 y una de las 2 consultas que sube `consultas_db`, que no son de US-10. La otra es la creación de la fila de `Parametros`, que ahora va en el Setup y no se descuenta; tampoco la memoria de ese commit (pico +22,5 y final +20,9 KB), porque no se separó cuánto es de crear la fila. Las etiquetas `consultas_db:sum_50` y `consultas_lectura:sum_90` descuentan lo ajeno. Revisar N en el ciclo siguiente: con la fila en el Setup, toda la subida de `consultas_db` es ajena. Quitarlas cuando la métrica dé 100 sin ajuste. Auditoría de US-10 en `485e6c5`.

### [AC4-002]
> **Firma Implementación:** `test_ac4_002_sancion_levantada_entre_las_pasadas`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el viernes 2027-03-05 a las 10:00, hora de Chile.
    - Un área activa y un solicitante de esa área.
    - La Oficina aplica al solicitante una sanción desde el 2027-03-01 hasta el 2027-03-31, con motivo `"Tres inasistencias en febrero"`.
    - La Oficina levanta la sanción ese día, con motivo `"Error en el registro de asistencia"`.
    - Reloj avanzado al miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Sesión del solicitante iniciada en un cliente HTTP.
    - Parámetros del sistema con valores por defecto (`Parametros.cargar()`).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/solicitar/mis-sanciones/`
    - y leer la sección de las sanciones anteriores.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - La sección de las sanciones anteriores muestra la sanción levantada
    - con el motivo `"Tres inasistencias en febrero"`
    - y el periodo del `01/03/2027` al `31/03/2027`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar la sanción, el usuario y el área de prueba.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_50
    - consultas_lectura:sum_90

#### Notas:
> Supuesto: el periodo de una sanción levantada es el que se registró al aplicarla (inicio y término), no el que alcanzó a regir. El criterio no lo dice; docs/uso.md dice que Mis sanciones agrega cuándo y por qué se levantó, pero el criterio pide solo motivo y periodo, y el caso no verifica el levantamiento.
>
> Ajuste de salud: La página dibuja la franja «por confirmar» de US-03, que desde `e3aaafc` lee `Parametros`. De ahí vienen `consultas_lectura` +1 y una de las 2 consultas que sube `consultas_db`, que no son de US-10. La otra es la creación de la fila de `Parametros`, que ahora va en el Setup y no se descuenta; tampoco la memoria de ese commit (pico +21,0 y final +19,2 KB), porque no se separó cuánto es de crear la fila. Las etiquetas `consultas_db:sum_50` y `consultas_lectura:sum_90` descuentan lo ajeno. Revisar N en el ciclo siguiente: con la fila en el Setup, toda la subida de `consultas_db` es ajena. Quitarlas cuando la métrica dé 100 sin ajuste. Auditoría de US-10 en `485e6c5`.

### [AC4-003]
> **Firma Implementación:** `test_ac4_003_vigente_y_pasadas_en_su_seccion`

1. **Setup (Precondiciones):**
    - ===================
    - Un área activa y un solicitante de esa área.
    - Reloj fijado en el lunes 2027-01-04 a las 10:00, hora de Chile.
    - La Oficina aplica al solicitante la sanción A desde el 2027-01-04 hasta el 2027-01-15, con motivo `"Dos inasistencias en diciembre"`.
    - Reloj avanzado al miércoles 2027-03-10 a las 15:00, hora de Chile.
    - La Oficina aplica al solicitante la sanción B desde el 2027-03-01 hasta el 2027-03-31, con motivo `"Tres inasistencias en febrero"`.
    - Sesión del solicitante iniciada en un cliente HTTP.
    - Parámetros del sistema con valores por defecto (`Parametros.cargar()`).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/solicitar/mis-sanciones/`
    - y leer la sección de la sanción vigente
    - y la sección de las sanciones anteriores.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - La sección de la sanción vigente muestra solo la sanción B, con motivo `"Tres inasistencias en febrero"`.
    - La sección de las sanciones anteriores muestra solo la sanción A, con motivo `"Dos inasistencias en diciembre"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las sanciones, el usuario y el área de prueba.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_50
    - consultas_lectura:sum_90

#### Notas:
> Separa lo que pide AC1 (la vigente) de lo que pide AC4 (las pasadas): falla si la consulta de las pasadas también trae la vigente, o al revés.
>
> Ajuste de salud: La página dibuja la franja «por confirmar» de US-03, que desde `e3aaafc` lee `Parametros`. De ahí vienen `consultas_lectura` +1 y una de las 2 consultas que sube `consultas_db`, que no son de US-10. La otra es la creación de la fila de `Parametros`, que ahora va en el Setup y no se descuenta; tampoco la memoria de ese commit (pico +21,6 y final +20,6 KB), porque no se separó cuánto es de crear la fila. Las etiquetas `consultas_db:sum_50` y `consultas_lectura:sum_90` descuentan lo ajeno. Revisar N en el ciclo siguiente: con la fila en el Setup, toda la subida de `consultas_db` es ajena. Quitarlas cuando la métrica dé 100 sin ajuste. Auditoría de US-10 en `485e6c5`.

### [AC4-004]
> **Firma Implementación:** `test_ac4_004_sanciones_de_otro_solicitante`

1. **Setup (Precondiciones):**
    - ===================
    - Un área activa y dos solicitantes de esa área, A y B.
    - Reloj fijado en el lunes 2027-01-04 a las 10:00, hora de Chile.
    - La Oficina aplica a A una sanción desde el 2027-01-04 hasta el 2027-01-15, con motivo `"Dos inasistencias en diciembre"`.
    - Reloj avanzado al lunes 2027-01-18 a las 10:00, hora de Chile.
    - La Oficina aplica a B una sanción desde el 2027-01-18 hasta el 2027-01-29, con motivo `"Inasistencias de otra cuenta"`.
    - Reloj avanzado al miércoles 2027-03-10 a las 15:00, hora de Chile.
    - La Oficina aplica a B una sanción desde el 2027-03-01 hasta el 2027-03-31, con motivo `"Sanción vigente de otra cuenta"`.
    - Sesión de A iniciada en un cliente HTTP.
    - Parámetros del sistema con valores por defecto (`Parametros.cargar()`).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/solicitar/mis-sanciones/`
    - y leer la página.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - La página muestra la sanción propia, con motivo `"Dos inasistencias en diciembre"`.
    - La página no muestra el motivo `"Inasistencias de otra cuenta"`.
    - La página no muestra el motivo `"Sanción vigente de otra cuenta"`.
    - Ninguna sanción aparece como vigente.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las sanciones, los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_50
    - consultas_lectura:sum_90

#### Notas:
> «Sus sanciones»: B tiene una pasada y una vigente para que falle tanto la sección de las pasadas como la de la vigente si no filtran por el usuario de la sesión. A y B son de la misma área para que tampoco baste filtrar por área.
>
> Ajuste de salud: La página dibuja la franja «por confirmar» de US-03, que desde `e3aaafc` lee `Parametros`. De ahí vienen `consultas_lectura` +1 y una de las 2 consultas que sube `consultas_db`, que no son de US-10. La otra es la creación de la fila de `Parametros`, que ahora va en el Setup y no se descuenta; tampoco la memoria de ese commit (pico +21,3 y final +19,7 KB), porque no se separó cuánto es de crear la fila. Las etiquetas `consultas_db:sum_50` y `consultas_lectura:sum_90` descuentan lo ajeno. Revisar N en el ciclo siguiente: con la fila en el Setup, toda la subida de `consultas_db` es ajena. Quitarlas cuando la métrica dé 100 sin ajuste. Auditoría de US-10 en `485e6c5`.

### [AC4-005]
> **Firma Implementación:** `test_ac4_005_mis_sanciones_sin_sesion`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y un solicitante de esa área.
    - La Oficina aplica al solicitante una sanción desde el 2027-03-01 hasta el 2027-03-31, con motivo `"Tres inasistencias en febrero"`.
    - Un cliente HTTP sin sesión.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/solicitar/mis-sanciones/` sin seguir redirecciones.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta redirige (`302 Found`) a `/solicitante/entrar/`.
    - La respuesta no contiene el motivo `"Tres inasistencias en febrero"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Limpiar las cookies del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar la sanción, el usuario y el área de prueba.
    - ===================
8. **Etiquetas:**
    - sin_db

#### Notas:
> El criterio habla del usuario: la consulta exige su sesión. La redirección a la puerta del solicitante es la de las demás páginas del solicitante (docs/uso.md, Puertas de acceso).

### [AC5-001]
> **Firma Implementación:** `test_ac5_001_rehabilitacion_al_dia_siguiente_del_termino`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y un solicitante de esa área.
    - Los bloques de la jornada inicial de 08:10 a 09:40 y de 09:40 a 11:10.
    - La Oficina aplica al solicitante una sanción desde el 2027-03-01 hasta el 2027-03-31, con motivo `"Tres inasistencias en febrero"`.
    - Reloj avanzado al jueves 2027-04-01 a las 00:01, hora de Chile.
    - Sesión del solicitante iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/solicitar/`
    - y leer la página.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - La página ofrece el formulario de solicitud: el lunes 2027-04-12 se puede elegir en el calendario.
    - La página no muestra el mensaje `"No puedes solicitar por ahora"`.
    - La página no muestra el aviso `"Tienes una sanción vigente"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar la sanción, el usuario y el área de prueba.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Baja
7. **Observación QA (Comentario):**
    - Defecto real desde `2865189` hasta hoy (`485e6c5`): cada `GET` a `/solicitar/` y a `/solicitar/area/` de un solicitante sin sanción vigente lee dos veces la misma sanción vigente. En este caso, la petición hace 22 consultas y una de las repetidas es esa lectura.
    - Causa: `solicitar` y `solicitar_area` (`src/solicitudes/views.py`) llaman a `_sancionado`, que consulta `request.user.sancion_vigente`, y después la página incluye `_aviso_sancion.html`, que la vuelve a evaluar. `Usuario.sancion_vigente` (`src/personas/models.py`) no guarda el resultado, a propósito.
    - Corrección: consultar la sanción una vez por petición: que `_sancionado` la deje en la petición y que el aviso la tome de ahí con un procesador de contexto que solo consulte si la vista no lo hizo. No guardarla en el modelo, porque `guardar_solicitud_completa` necesita volver a leerla después de bloquear la cuenta.
    - Impacto: solo de rendimiento, una consulta de más en cada página del formulario (este caso pasa de 22 a 21). No cambia lo que se muestra ni la revalidación del envío.
8. **Etiquetas:**
    - consultas_db:sum_90
    - consultas_lectura:sum_90
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_90

#### Notas:
> Flujo principal del criterio, justo después del límite. Entre la sanción y la consulta solo avanza el reloj: no interviene el administrador ni corre ninguna tarea. Supuesto: «al vencer la fecha de término» es al terminar ese día, porque docs/uso.md dice que la sanción rige hasta las 23:59 de su último día.
>
> Ajuste de salud: El caso abre en Ejecución el formulario de US-02, que crece con otras historias. Desde el objetivo, de la franja «por confirmar» de US-03 (`e3aaafc`) vienen `consultas_db` +1 y `consultas_lectura` +1, y de la vigencia de los bloques de US-18 (`ed1621b`), `memoria_peak_mb` +10,3 KB. `memoria_final_mb` está 10,6 KB sobre el objetivo por saltos menores que la tolerancia. Nada de eso es de US-10. Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90` descuentan esa parte. La mediana ya absorbió los saltos anteriores a `de79529`. Quitarlas cuando la métrica dé 100 sin ajuste. Auditoría de US-10 en `485e6c5`.

### [AC5-002]
> **Firma Implementación:** `test_ac5_002_ultimo_minuto_del_termino_sigue_bloqueado`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y un solicitante de esa área.
    - Los bloques de la jornada inicial de 08:10 a 09:40 y de 09:40 a 11:10.
    - La Oficina aplica al solicitante una sanción desde el 2027-03-01 hasta el 2027-03-31, con motivo `"Tres inasistencias en febrero"`.
    - Reloj avanzado al miércoles 2027-03-31 a las 23:59, hora de Chile.
    - Sesión del solicitante iniciada en un cliente HTTP.
    - Parámetros del sistema con valores por defecto (`Parametros.cargar()`).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/solicitar/`
    - y leer la página.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - La página no ofrece campos para elegir la fecha o los bloques.
    - La página muestra el mensaje `"No puedes solicitar por ahora"`
    - y la fecha en que se habilita nuevamente: `"Desde el jueves 1 de abril de 2027"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar la sanción, el usuario y el área de prueba.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_50
    - consultas_lectura:sum_90

#### Notas:
> Justo antes del límite. A las 23:59 del 2027-03-31 en Chile (UTC−3) ya es 2027-04-01 en UTC: el caso falla si la sanción se da por terminada al empezar su último día o si el día se calcula en UTC.
>
> Ajuste de salud: La página dibuja la franja «por confirmar» de US-03, que desde `e3aaafc` lee `Parametros`. De ahí vienen `consultas_lectura` +1 y una de las 2 consultas que sube `consultas_db`, que no son de US-10. La otra es la creación de la fila de `Parametros`, que ahora va en el Setup y no se descuenta; tampoco la memoria de ese commit (pico +23,8 y final +20,4 KB), porque no se separó cuánto es de crear la fila. Las etiquetas `consultas_db:sum_50` y `consultas_lectura:sum_90` descuentan lo ajeno. Revisar N en el ciclo siguiente: con la fila en el Setup, toda la subida de `consultas_db` es ajena. Quitarlas cuando la métrica dé 100 sin ajuste. Auditoría de US-10 en `485e6c5`.

### [AC5-003]
> **Firma Implementación:** `test_ac5_003_envio_completo_tras_el_termino`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y un solicitante de esa área.
    - Los bloques de la jornada inicial de 08:10 a 09:40 y de 09:40 a 11:10.
    - La Oficina aplica al solicitante una sanción desde el 2027-03-01 hasta el 2027-03-31, con motivo `"Tres inasistencias en febrero"`.
    - Reloj avanzado al jueves 2027-04-01 a las 09:00, hora de Chile.
    - Sesión del solicitante iniciada en un cliente HTTP.
    - El solicitante recorre los pasos del formulario hasta el último, con el lunes 2027-04-12 y el bloque de 08:10 a 09:40.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el último paso del formulario con `POST` a `/solicitar/?paso=3`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El solicitante tiene una solicitud guardada
    - para el lunes 2027-04-12 con el bloque de 08:10 a 09:40.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, la sanción, el usuario y el área de prueba.
    - ===================

#### Notas:
> Rehabilitar es volver a poder pedir: el caso falla si la pantalla se desbloquea pero el guardado todavía rechaza la solicitud por la sanción terminada.

### [AC6-001]
> **Firma Implementación:** `test_ac6_001_reserva_aprobada_queda_en_estado_definido`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y un solicitante de esa área, con la sesión iniciada en un cliente HTTP.
    - Un administrador, con la sesión iniciada en otro cliente HTTP.
    - Los bloques de la jornada inicial de 08:10 a 09:40 y de 09:40 a 11:10.
    - Una reserva del solicitante para el lunes 2027-03-22 con el bloque de 08:10 a 09:40, aprobada por la Oficina.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - El administrador aplica al solicitante, desde el panel de Sanciones, una sanción desde el 2027-03-10 hasta el 2027-04-08, con motivo `"Tres inasistencias en febrero"`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El panel de Sanciones aplica la sanción: responde `302 Found`.
    - Leer el estado de la reserva en `/solicitar/mis-solicitudes/` con la sesión del solicitante.
    - Leer si el calendario (`/solicitar/bloques/`) ofrece el bloque de 08:10 a 09:40 del lunes 2027-03-22.
    - La reserva sigue diciendo `"Aceptada"`.
    - El calendario no ofrece su bloque.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión de los dos clientes HTTP.
    - Restaurar el reloj.
    - Eliminar la reserva, la sanción, los usuarios y el área de prueba.
    - ===================

#### Notas:
> Hasta el 2026-12-29 el caso aceptaba también la reserva cancelada; ADR-10-02 decidió que se mantiene. Se comprueba además el calendario, porque una reserva aceptada cuyo bloque vuelve a ofrecerse también sería un error. La primera aserción comprueba que la sanción quedó aplicada: sin ella, el caso pasaría aunque el panel no hubiera sancionado a nadie.

### [AC6-002]
> **Firma Implementación:** `test_ac6_002_reserva_aprobada_se_mantiene_y_se_confirma`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y un solicitante de esa área, con la sesión iniciada en un cliente HTTP.
    - Los bloques de la jornada inicial de 08:10 a 09:40 y de 09:40 a 11:10.
    - Una reserva del solicitante para el lunes 2027-03-22 con el bloque de 08:10 a 09:40, aprobada por la Oficina.
    - La Oficina aplica al solicitante una sanción desde el 2027-03-10 hasta el 2027-04-08, con motivo `"Tres inasistencias en febrero"`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - El solicitante confirma su asistencia a la reserva con `POST` a `/solicitar/mis-solicitudes/<id>/confirmar/`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La reserva sigue aceptada
    - y queda confirmada.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar la reserva, la sanción, el usuario y el área de prueba.
    - ===================
8. **Etiquetas:**
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_90

#### Notas:
> Completa AC6-001: la reserva que se mantiene también se puede usar (ADR-10-02). El caso se saltaba por `decision_pendiente`, que se quitó el 2026-12-29 con la decisión; medido desde entonces, pasa en todos los commits desde `2865189`.
>
> Ajuste de salud: De la ausencia en el check-out de US-15 (`8849f74`) vienen `memoria_peak_mb` +18,3 KB y `memoria_final_mb` +14,7 KB, que no son de US-10. Las etiquetas `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90` descuentan esa parte. Quitarlas cuando la métrica dé 100 sin ajuste. Auditoría de US-10 en `485e6c5`.
