# Documentación de Pruebas: US-07: Panel de validación de solicitudes

## Historia de Usuario
> **Como** validador,
<br>
> **Quiero** revisar las solicitudes pendientes y aprobarlas o rechazarlas dejando el motivo,
<br>
> **Para** que cada bloque quede asignado a una sola actividad y el solicitante sepa por qué.

---

**Ruta Implementación:** `src/solicitudes/tests/test_validacion_de_solicitudes.py`

## Criterios de Aceptación
- **AC1: Listado de solicitudes pendientes:** La vista debe listar las solicitudes pendientes con solicitante, área académica, bloques y fecha pedidos, motivo y cantidad de personas.
  - **[001]:** Datos de cada solicitud pendiente (garantizar que el panel muestra, por cada solicitud pendiente, el solicitante, el área académica, la fecha, los bloques pedidos, el motivo y la cantidad de personas)
  - **[002]:** Solo solicitudes pendientes por resolver (verificar que las solicitudes aceptadas, rechazadas o retiradas no aparecen entre las que hay que resolver)
  - **[003]:** Ninguna solicitud pendiente fuera de alcance (asegurar que el validador puede llegar a toda solicitud pendiente, aunque sea de otra semana o pida un bloque que ya se quitó de la jornada)
  - **[004]:** Acceso restringido al validador y al administrador (impedir que usuarios sin sesión o sin esos roles vean el panel o los datos de las solicitudes)
  - **[005]:** Robustez ante caracteres especiales o maliciosos (proteger el panel frente a motivos o nombres con código HTML o JavaScript, mostrándolos como texto)
- **AC2: Solicitudes en competencia mostradas juntas:** Cuando dos o más solicitudes pidan el mismo bloque en la misma fecha, la vista debe mostrarlas juntas para poder compararlas
  - **[001]:** Dos o más solicitudes por el mismo bloque y fecha (confirmar que se muestran juntas, con los datos de cada una para compararlas)
  - **[002]:** Mismo bloque en fechas distintas (verificar que las solicitudes de un mismo bloque en fechas diferentes no se agrupan)
  - **[003]:** Solicitudes de varios bloques que coinciden en uno (asegurar que dos solicitudes que comparten solo uno de sus bloques se muestran en competencia, indicando qué otros bloques pide cada una)
  - **[004]:** Orden por prioridad del área (comprobar que dentro del grupo las solicitudes se ordenan por la prioridad de su área y se sugiere la de mayor prioridad)
  - **[005]:** Solicitud sin competencia (verificar que una solicitud que nadie más disputa se presenta sola, sin agruparse con otras)
- **AC3: Una sola aprobación por bloque y fecha:** El validador debe poder aprobar a lo más una solicitud por bloque y fecha. Al aprobar una solicitud, las que piden alguno de sus bloques en esa fecha se rechazan enteras, aunque pidan también otros bloques; las que no compiten no cambian.
  - **[001]:** Aprobación de una solicitud en competencia (confirmar que aprobar una solicitud rechaza enteras las que piden alguno de sus bloques en esa fecha, y solo esas)
  - **[002]:** Segunda aprobación del mismo bloque y fecha (asegurar que no se puede aprobar una solicitud si cualquiera de sus bloques ya está aprobado para otra ese día)
  - **[003]:** Aprobaciones simultáneas de dos validadores (garantizar que si dos validadores aprueban a la vez solicitudes que compiten, solo una queda aceptada)
  - **[004]:** Solicitud ya resuelta o retirada (verificar que resolver una solicitud que otro validador ya resolvió, o que el solicitante retiró, se rechaza con un aviso y sin cambios)
  - **[005]:** Bloque liberado por una cancelación (comprobar que si la reserva aprobada se cancela, el bloque puede aprobarse de nuevo para otra solicitud de esa fecha)
- **AC4: Rechazo con motivo comunicado al solicitante:** Rechazar debe exigir un motivo (puede ser que la sala esta ocupada), de al menos 10 caracteres, y ese motivo debe llegarle al solicitante.
  - **[001]:** Rechazo con motivo (confirmar que al rechazar con un motivo válido la solicitud queda rechazada con ese motivo guardado)
  - **[002]:** Rechazo sin motivo o con un motivo insuficiente (asegurar que se rechaza la acción si el motivo está vacío, tiene solo espacios o no alcanza el largo mínimo, sin cambiar la solicitud)
  - **[003]:** Motivo comunicado al solicitante (verificar que el solicitante recibe un correo con el motivo y lo ve en el historial de sus solicitudes)
  - **[004]:** Motivo dirigido solo al solicitante correspondiente (comprobar que el correo y el motivo llegan únicamente a quien hizo la solicitud rechazada)
  - **[005]:** Motivo de las solicitudes rechazadas al aprobar otra (verificar que al aprobar una solicitud en competencia se exige el motivo para las demás y que a cada una le llega)
- **AC5: Registro de cada resolución:** Cada resolución debe quedar registrada con el validador, la hora y el motivo.
  - **[001]:** Registro de validador, hora y motivo (confirmar que cada aprobación o rechazo guarda quién resolvió, la fecha y hora y, si corresponde, el motivo)
  - **[002]:** Registro de los rechazos por competencia (verificar que las solicitudes rechazadas al aprobar otra registran al mismo validador, la misma hora y la solicitud que obtuvo el bloque)
  - **[003]:** Resolución hecha por un administrador (asegurar que si un administrador resuelve desde su panel, la resolución queda registrada a su nombre)
  - **[004]:** Inmutabilidad de la resolución (impedir que una solicitud resuelta se edite o se borre, desde el panel o desde la administración de Django)
  - **[005]:** Datos de resolución no falsificables (asegurar que el validador y la hora se toman de la sesión y del servidor, no de valores enviados en la petición)
  - **[006]:** Consulta del registro (comprobar que el historial de validación muestra cada resolución con su validador, su hora y su motivo)
- **AC6: Ninguna solicitud aprobada sin validador:** Ninguna solicitud debe aprobarse sola: toda reserva pasa por el validador. Una solicitud que nadie resolvió antes de su fecha vence sola: queda rechazada sin validador, con un motivo automático, sale de la bandeja del validador y se avisa al solicitante.
  - **[001]:** Solicitud nueva sin aprobación automática (confirmar que toda solicitud enviada queda pendiente, aunque no tenga competencia ni restricciones)
  - **[002]:** Aprobación forzada desde el envío (impedir que el solicitante registre una solicitud aprobada manipulando el formulario o enviando campos de estado)
  - **[003]:** Solicitud sin resolver al llegar su fecha (verificar que una solicitud que nadie resolvió no pasa a aprobada por el paso del tiempo, sino que vence: queda rechazada con un motivo automático y sale de la bandeja)
  - **[004]:** Aprobación por un rol no autorizado (asegurar que solo un validador o un administrador puede aprobar, y que la acción de un solicitante o del personal de apoyo se rechaza)
  - **[005]:** Aviso de la solicitud vencida (comprobar que, cuando una solicitud vence sin resolverse, el solicitante recibe un correo con el motivo, y nadie más)

---

## Casos de Prueba

### [AC1-001]
> **Firma Implementación:** `test_ac1_001_datos_de_cada_solicitud_pendiente`

1. **Setup (Precondiciones):**
    - ===================
    - Validador con sesión iniciada y área activa `"Decanatura"`.
    - Solicitud pendiente de `"Rosa Pérez"` para los bloques de las 08:10 y 09:40 de la primera fecha pedible, motivo `"Grabación de clase"` y 2 personas.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/validador/` y leer los datos del panel.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La solicitud está entre las pendientes con el solicitante `"Rosa Pérez"` y el área `"Decanatura"`.
    - Lleva la fecha pedida y los bloques `08:10 - 09:40` y `09:40 - 11:10`.
    - Lleva el motivo `"Grabación de clase"` y `2` personas.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar la solicitud, los usuarios y el área de prueba.
    - ===================

#### Notas:
> El panel del validador se dibuja en el navegador (Alpine) con los datos que el servidor entrega en `<script id="datos-panel">`. La prueba verifica ese contrato de datos; la presentación visual no la cubre pytest.

### [AC1-002]
> **Firma Implementación:** `test_ac1_002_solo_solicitudes_pendientes`

1. **Setup (Precondiciones):**
    - ===================
    - Validador con sesión iniciada y área activa `"Decanatura"`.
    - Solicitudes del mismo solicitante en la primera fecha pedible: pendiente, aceptada, rechazada y retirada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/validador/` y leer las solicitudes por resolver.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Solo aparece la solicitud pendiente.
    - Ni la aceptada, ni la rechazada, ni la retirada están por resolver.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - ===================

#### Notas:
>

### [AC1-003]
> **Firma Implementación:** `test_ac1_003_ninguna_pendiente_fuera_de_alcance`

1. **Setup (Precondiciones):**
    - ===================
    - Validador con sesión iniciada y área activa `"Decanatura"`.
    - Una solicitud pendiente tres semanas después de la primera fecha pedible.
    - Otra pendiente cuyo bloque de las 09:40 se desactivó después de pedirlo.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/validador/` y leer las solicitudes, las semanas y los bloques del panel.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Ambas solicitudes están por resolver.
    - La semana de la solicitud lejana está entre las semanas que recorre el panel.
    - El bloque desactivado sigue descrito con su horario `09:40 - 11:10`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Reactivar el bloque y eliminar las solicitudes, los usuarios y el área de prueba.
    - ===================

#### Notas:
>

### [AC1-004]
> **Firma Implementación:** `test_ac1_004_acceso_restringido`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Decanatura"` y cuentas de validador, administrador, solicitante y personal de apoyo con sesión iniciada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/validador/` con cada cliente y a `/configuracion/validacion/` como administrador.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El validador abre el panel (`200 OK`) y el administrador abre su pestaña Validación (`200 OK`).
    - El solicitante, el personal de apoyo y el cliente sin sesión son redirigidos con `302` a `/validacion/entrar/`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de los clientes HTTP.
    - Eliminar los usuarios y el área de prueba.
    - ===================

#### Notas:
>

### [AC1-005]
> **Firma Implementación:** `test_ac1_005_robustez_ante_caracteres_maliciosos`

1. **Setup (Precondiciones):**
    - ===================
    - Validador con sesión iniciada y área activa `"Decanatura"`.
    - Solicitud pendiente de un solicitante de nombre `"<b>Rosa</b>"` con motivo `"<script>alert(1)</script> & «ñ»"`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/validador/` y leer su HTML y sus datos.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El HTML no contiene el `<script>` ni el `<b>` del usuario sin escapar.
    - Los datos conservan el texto original, para mostrarlo como texto.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar la solicitud, los usuarios y el área de prueba.
    - ===================

#### Notas:
>

### [AC2-001]
> **Firma Implementación:** `test_ac2_001_competencia_por_el_mismo_bloque`

1. **Setup (Precondiciones):**
    - ===================
    - Validador con sesión iniciada y área activa `"Decanatura"`.
    - Tres solicitantes con una solicitud pendiente cada uno para el bloque de las 08:10 de la primera fecha pedible.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/validador/` y agrupar las pendientes por fecha y bloque.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Las tres quedan en el mismo grupo de fecha y bloque.
    - Cada una lleva su solicitante y su motivo para compararlas.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - ===================

#### Notas:
> Los topes los arma el navegador agrupando por fecha y bloque (por id, no por hora). La prueba arma los grupos con la misma regla sobre los datos del servidor; no verifica el dibujo.

### [AC2-002]
> **Firma Implementación:** `test_ac2_002_mismo_bloque_en_fechas_distintas`

1. **Setup (Precondiciones):**
    - ===================
    - Validador con sesión iniciada y área activa `"Decanatura"`.
    - Dos solicitudes pendientes del bloque de las 08:10 del lunes, en semanas distintas.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/validador/` y leer la fecha y el bloque de cada una.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Piden el mismo bloque, pero en fechas distintas, así que no forman un mismo grupo.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - ===================

#### Notas:
>

### [AC2-003]
> **Firma Implementación:** `test_ac2_003_coincidencia_en_uno_de_varios_bloques`

1. **Setup (Precondiciones):**
    - ===================
    - Validador con sesión iniciada y área activa `"Decanatura"`.
    - Solicitud A de los bloques de las 08:10 y 09:40, y solicitud B de los de las 09:40 y 11:10, misma fecha.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/validador/` y leer los bloques de cada una.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Comparten el bloque de las 09:40 en la misma fecha.
    - Cada una conserva sus otros bloques para mostrarlos.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - ===================

#### Notas:
>

### [AC2-004]
> **Firma Implementación:** `test_ac2_004_orden_por_prioridad_del_area`

1. **Setup (Precondiciones):**
    - ===================
    - Validador con sesión iniciada y áreas `"Decanatura"` (prioridad 1) y `"Educación Continua"` (prioridad 5).
    - Una solicitud pendiente de cada área por el bloque de las 08:10, la de prioridad baja enviada primero.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/validador/` y ordenar el grupo por la prioridad de su área.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Cada solicitud trae su área y la prioridad de esa área.
    - Ordenadas por prioridad, la de `"Decanatura"` queda primero aunque se envió después.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las solicitudes, los usuarios y las áreas de prueba.
    - ===================

#### Notas:
> El orden y la sugerencia los calcula el navegador con la prioridad de cada área, que el servidor entrega en `areas`. La prueba verifica que los datos permiten ese orden; no verifica la sugerencia dibujada.

### [AC2-005]
> **Firma Implementación:** `test_ac2_005_solicitud_sin_competencia`

1. **Setup (Precondiciones):**
    - ===================
    - Validador con sesión iniciada y área activa `"Decanatura"`.
    - Una sola solicitud pendiente para el bloque de las 08:10 de la primera fecha pedible.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/validador/` y contar las pendientes de esa fecha y bloque.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Es la única de su fecha y bloque: no forma grupo con otras.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar la solicitud, los usuarios y el área de prueba.
    - ===================

#### Notas:
>

### [AC3-001]
> **Firma Implementación:** `test_ac3_001_aprobacion_en_competencia`

1. **Setup (Precondiciones):**
    - ===================
    - Validador con sesión iniciada.
    - Dos solicitudes pendientes, A y B, por el bloque de las 08:10 de la primera fecha pedible.
    - Dos solicitudes que no compiten con A: C por el bloque de las 09:40 de esa fecha y D por el de las 08:10 una semana después.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Aprobar A con el motivo `"La sala está ocupada por otra actividad."` para la otra.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna `200 OK` con `{"ok": true}`.
    - A queda aceptada y B rechazada con ese motivo.
    - C y D siguen pendientes: aprobar A no toca las que no comparten su bloque y su fecha.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - ===================

#### Notas:
>

### [AC3-002]
> **Firma Implementación:** `test_ac3_002_segunda_aprobacion_del_mismo_bloque`

1. **Setup (Precondiciones):**
    - ===================
    - Validador con sesión iniciada.
    - B pendiente por los bloques de las 08:10 y las 09:40, y A aceptada solo por el de las 09:40: el choque está en el segundo bloque de B.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Intentar aprobar B.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna `400 Bad Request` con `"Uno de sus bloques ya está aprobado para otra solicitud ese día."`.
    - B sigue pendiente.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - ===================

#### Notas:
>

### [AC3-003]
> **Firma Implementación:** `test_ac3_003_aprobaciones_simultaneas`

1. **Setup (Precondiciones):**
    - ===================
    - Dos validadores con sesión iniciada, cada uno con el panel ya abierto.
    - Dos solicitudes pendientes, A y B, por el bloque de las 08:10.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - El primer validador aprueba A.
    - El segundo, con la pantalla de antes, aprueba B.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La primera aprobación responde `200 OK`.
    - La segunda responde `400 Bad Request` con `"Esta solicitud ya fue resuelta o retirada. Recarga la página para ver lo último."`.
    - Solo A queda aceptada.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de ambos clientes HTTP.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - ===================

#### Notas:
> La simultaneidad se reproduce en secuencia: el segundo validador resuelve con la pantalla de antes. En producción `services.resolver` bloquea las filas de la solicitud y sus rivales (`SELECT … FOR UPDATE`) para que dos resoluciones a la vez se esperen.

### [AC3-004]
> **Firma Implementación:** `test_ac3_004_solicitud_ya_resuelta_o_retirada`

1. **Setup (Precondiciones):**
    - ===================
    - Validador con sesión iniciada y área activa `"Decanatura"`.
    - Una solicitud ya rechazada y otra retirada por el solicitante.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Intentar aprobar ambas.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Ambas responden `400 Bad Request` con `"Esta solicitud ya fue resuelta o retirada. Recarga la página para ver lo último."`.
    - Ninguna cambia de estado.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - ===================

#### Notas:
>

### [AC3-005]
> **Firma Implementación:** `test_ac3_005_bloque_liberado_por_una_cancelacion`

1. **Setup (Precondiciones):**
    - ===================
    - Validador con sesión iniciada.
    - Dos solicitudes por el bloque de las 08:10: A aceptada y luego cancelada, B pendiente.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Aprobar B.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna `200 OK` y B queda aceptada para el mismo bloque y fecha.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - ===================

#### Notas:
>

### [AC4-001]
> **Firma Implementación:** `test_ac4_001_rechazo_con_motivo`

1. **Setup (Precondiciones):**
    - ===================
    - Validador con sesión iniciada y una solicitud pendiente por el bloque de las 08:10.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Rechazar la solicitud con el motivo `"La sala está ocupada por otra actividad."`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna `200 OK`.
    - La solicitud queda rechazada con ese motivo.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar la solicitud, los usuarios y el área de prueba.
    - ===================

#### Notas:
>

### [AC4-002]
> **Firma Implementación:** `test_ac4_002_rechazo_sin_motivo_suficiente`

1. **Setup (Precondiciones):**
    - ===================
    - Validador con sesión iniciada y una solicitud pendiente por el bloque de las 08:10.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Rechazar sin motivo, con solo espacios y con `"Ocupada"` (7 caracteres).
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Cada intento responde `400 Bad Request` con `"Escribe el motivo del rechazo (mínimo 10 caracteres)."`.
    - La solicitud sigue pendiente y sin motivo.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar la solicitud, los usuarios y el área de prueba.
    - ===================

#### Notas:
>

### [AC4-003]
> **Firma Implementación:** `test_ac4_003_motivo_comunicado_al_solicitante`

1. **Setup (Precondiciones):**
    - ===================
    - Validador con sesión iniciada, una solicitud pendiente de `uno@uach.cl` y bandeja de correo vacía.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Rechazar la solicitud con el motivo `"La sala está ocupada por otra actividad."`.
    - Como el solicitante, leer el motivo en `/solicitar/mis-solicitudes/`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Sale un correo a `uno@uach.cl` que incluye `"Motivo: La sala está ocupada por otra actividad."`.
    - Su historial muestra el motivo del rechazo.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de ambos clientes HTTP.
    - Eliminar la solicitud, los usuarios y el área de prueba.
    - ===================

#### Notas:
> Los correos salen al confirmar la transacción (`transaction.on_commit`); la prueba los ejecuta con `django_capture_on_commit_callbacks`.

### [AC4-004]
> **Firma Implementación:** `test_ac4_004_motivo_solo_al_solicitante_correspondiente`

1. **Setup (Precondiciones):**
    - ===================
    - Validador con sesión iniciada y bandeja de correo vacía.
    - Solicitudes pendientes de `uno@uach.cl` (08:10) y de `dos@uach.cl` (09:40).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Rechazar solo la de `uno@uach.cl` con el motivo `"La sala está ocupada por otra actividad."`.
    - Leer el historial de `dos@uach.cl`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El único correo es para `uno@uach.cl`.
    - La solicitud de `dos@uach.cl` sigue pendiente, sin motivo, y su historial no muestra el motivo.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de ambos clientes HTTP.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - ===================

#### Notas:
> Igual que AC4-003: los correos se ejecutan con `django_capture_on_commit_callbacks`.

### [AC4-005]
> **Firma Implementación:** `test_ac4_005_motivo_al_aprobar_otra`

1. **Setup (Precondiciones):**
    - ===================
    - Validador con sesión iniciada y bandeja de correo vacía.
    - Tres solicitudes pendientes por el bloque de las 08:10: A, B y C.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Aprobar A sin motivo.
    - Aprobar A con el motivo `"La sala está ocupada por otra actividad."`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Sin motivo responde `400 Bad Request` y no resuelve nada.
    - Con motivo responde `200 OK`.
    - A B y a C les llega un correo con `"Motivo: La sala está ocupada por otra actividad."`.
    - Al de A le llega la aprobación, sin motivo.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - ===================

#### Notas:
> Igual que AC4-003: los correos se ejecutan con `django_capture_on_commit_callbacks`.

### [AC5-001]
> **Firma Implementación:** `test_ac5_001_registro_de_validador_hora_y_motivo`

1. **Setup (Precondiciones):**
    - ===================
    - Validador con sesión iniciada y dos solicitudes pendientes de bloques distintos.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Aprobar la primera y rechazar la segunda con el motivo `"La sala está ocupada por otra actividad."`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Ambas registran al validador y la hora de la resolución.
    - La aprobada no lleva motivo y la rechazada lleva el suyo.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - ===================

#### Notas:
>

### [AC5-002]
> **Firma Implementación:** `test_ac5_002_registro_de_rechazos_por_competencia`

1. **Setup (Precondiciones):**
    - ===================
    - Validador con sesión iniciada y dos solicitudes pendientes, A y B, por el bloque de las 08:10.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Aprobar A con el motivo `"La sala está ocupada por otra actividad."` para B.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - B registra al mismo validador y la misma hora que A.
    - B registra que el bloque se asignó a A.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - ===================

#### Notas:
>

### [AC5-003]
> **Firma Implementación:** `test_ac5_003_resolucion_de_un_administrador`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada y una solicitud pendiente por el bloque de las 08:10.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Aprobar la solicitud desde el panel como administrador.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna `200 OK` y la resolución queda a nombre del administrador.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar la solicitud, los usuarios y el área de prueba.
    - ===================

#### Notas:
>

### [AC5-004]
> **Firma Implementación:** `test_ac5_004_inmutabilidad_de_la_resolucion`

1. **Setup (Precondiciones):**
    - ===================
    - Validador y superusuario con sesión iniciada, y una solicitud ya rechazada por el validador.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Intentar aprobarla desde el panel.
    - Enviar un cambio y un borrado en `/admin/solicitudes/solicitud/<id>/`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El panel responde `400 Bad Request` con `"Esta solicitud ya fue resuelta o retirada. Recarga la página para ver lo último."`.
    - La administración de Django responde `403 Forbidden` al cambio y al borrado.
    - La resolución sigue intacta.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de ambos clientes HTTP.
    - Eliminar la solicitud, los usuarios y el área de prueba.
    - ===================

#### Notas:
>

### [AC5-005]
> **Firma Implementación:** `test_ac5_005_datos_de_resolucion_no_falsificables`

1. **Setup (Precondiciones):**
    - ===================
    - Validador y otra cuenta validadora, con una solicitud pendiente por el bloque de las 08:10.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Aprobar enviando además `resuelta_por=<otra cuenta>` y `resuelta_en=2020-01-01T00:00`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La resolución queda a nombre del validador de la sesión.
    - Con la hora del servidor, no la enviada.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar la solicitud, los usuarios y el área de prueba.
    - ===================

#### Notas:
>

### [AC5-006]
> **Firma Implementación:** `test_ac5_006_consulta_del_registro`

1. **Setup (Precondiciones):**
    - ===================
    - Validador `"Vera Valida"` con sesión iniciada y una solicitud pendiente por el bloque de las 08:10.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Rechazar la solicitud con el motivo `"La sala está ocupada por otra actividad."`.
    - Realizar `GET` a `/validacion/historial/` y leer la fila de la solicitud.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La fila dice `"Rechazada"`, el motivo y el validador `"Vera Valida"`.
    - Y la fecha y hora de la resolución.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar la solicitud, los usuarios y el área de prueba.
    - ===================

#### Notas:
>

### [AC6-001]
> **Firma Implementación:** `test_ac6_001_solicitud_nueva_sin_aprobacion_automatica`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Decanatura"` y solicitante con sesión iniciada, sin otras solicitudes en la sala.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar una solicitud completa del bloque de las 08:10 de la primera fecha pedible.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El envío redirige con `302` a la confirmación.
    - La solicitud queda pendiente, sin validador ni hora de resolución.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar la solicitud, el usuario y el área de prueba.
    - ===================

#### Notas:
>

### [AC6-002]
> **Firma Implementación:** `test_ac6_002_aprobacion_forzada_desde_el_envio`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Decanatura"` y solicitante con el asistente en el paso 3.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el paso 3 con `estado_validacion=ACEPTADA` y `estado_confirmacion=CONFIRMADA`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El envío se registra (`302`).
    - La solicitud queda pendiente y sin confirmación habilitada.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar la solicitud, el usuario y el área de prueba.
    - ===================

#### Notas:
>

### [AC6-003]
> **Firma Implementación:** `test_ac6_003_solicitud_sin_resolver_al_llegar_su_fecha`

1. **Setup (Precondiciones):**
    - ===================
    - Validador con sesión iniciada y una solicitud pendiente cuya fecha ya pasó (ayer).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Correr la tarea de recordatorios y abrir el panel del validador.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La solicitud no pasa a aprobada: queda rechazada, sin validador y con un motivo automático.
    - La solicitud ya no aparece en el panel del validador.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar la solicitud, los usuarios y el área de prueba.
    - ===================

#### Notas:
> La solicitud que nadie resolvió vence sola al pasar su fecha (ADR-07-03).

### [AC6-004]
> **Firma Implementación:** `test_ac6_004_aprobacion_por_un_rol_no_autorizado`

1. **Setup (Precondiciones):**
    - ===================
    - Una solicitud pendiente de `uno@uach.cl` por el bloque de las 08:10.
    - El mismo solicitante y una cuenta de personal de apoyo, con sesión iniciada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar la aprobación de la solicitud con cada cliente.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Ambas peticiones redirigen con `302` a `/validacion/entrar/`.
    - La solicitud sigue pendiente.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de los clientes HTTP.
    - Eliminar la solicitud, los usuarios y el área de prueba.
    - ===================

#### Notas:
>

### [AC6-005]
> **Firma Implementación:** `test_ac6_005_aviso_de_la_solicitud_vencida`

1. **Setup (Precondiciones):**
    - ===================
    - Dos solicitudes pendientes por el bloque de las 08:10, de `uno@uach.cl` y `dos@uach.cl`.
    - La de `uno@uach.cl` con fecha de ayer; la de `dos@uach.cl` sigue en su fecha futura.
    - Bandeja de correo vacía.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Correr la tarea de recordatorios.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Sale un solo correo, dirigido a `uno@uach.cl`.
    - El correo incluye el motivo automático guardado en la solicitud vencida.
    - La solicitud de `dos@uach.cl` sigue pendiente.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - ===================

#### Notas:
> La solicitud vencida se rechaza sola con un motivo automático (ADR-07-03). Quien implemente el vencimiento escribe aquí el texto literal del motivo. El caso supone que lo hace la tarea que corre cada hora; si el vencimiento va en otra tarea, se cambia el paso de ejecución.
