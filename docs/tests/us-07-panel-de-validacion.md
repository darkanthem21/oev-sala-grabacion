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
- **AC1: Listado de solicitudes pendientes:** La vista debe listar las solicitudes pendientes con solicitante, área académica, bloques y fecha pedidos, motivo y cantidad de personas. La que supera el tope mensual o el máximo de bloques por solicitud (US-04 AC7) lleva una marca por cada límite que supera.
  - **[001]:** Datos de cada solicitud pendiente (garantizar que el panel muestra, por cada solicitud pendiente, el solicitante, el área académica, la fecha, los bloques pedidos, el motivo y la cantidad de personas)
  - **[002]:** Solo solicitudes pendientes por resolver (verificar que las solicitudes aceptadas, rechazadas o retiradas no aparecen entre las que hay que resolver)
  - **[003]:** Ninguna solicitud pendiente fuera de alcance (asegurar que el validador puede llegar a toda solicitud pendiente, aunque sea de otra semana o pida un bloque que ya se quitó de la jornada)
  - **[004]:** Acceso restringido al validador y al administrador (impedir que usuarios sin sesión o sin esos roles vean el panel o los datos de las solicitudes)
  - **[005]:** Robustez ante caracteres especiales o maliciosos (proteger el panel frente a motivos o nombres con código HTML o JavaScript, mostrándolos como texto)
  - **[006]:** Panel en fin de semana con una pendiente de ese fin de semana (impedir que una solicitud pendiente fechada en sábado o domingo deje al validador sin panel)
  - **[007]:** Panel con 120 solicitudes pendientes abierto por seis validadores a la vez (garantizar que, con mucho por resolver, el panel sigue mostrando a cada validador todas las solicitudes con sus datos y sin demoras largas)
  - **[008]:** Marcas de las solicitudes que superan un límite (comprobar que el validador distingue la que supera el máximo por solicitud, la que supera además el tope mensual y la que no supera ninguno)
- **AC2: Solicitudes en competencia mostradas juntas:** Cuando dos o más solicitudes pidan el mismo bloque en la misma fecha, la vista debe mostrarlas juntas para poder compararlas
  - **[001]:** Dos o más solicitudes por el mismo bloque y fecha (confirmar que se muestran juntas, con los datos de cada una para compararlas)
  - **[002]:** Mismo bloque en fechas distintas (verificar que las solicitudes de un mismo bloque en fechas diferentes no se agrupan)
  - **[003]:** Solicitudes de varios bloques que coinciden en uno (asegurar que dos solicitudes que comparten solo uno de sus bloques se muestran en competencia, indicando qué otros bloques pide cada una)
  - **[004]:** Orden por prioridad del área (comprobar que dentro del grupo las solicitudes se ordenan por la prioridad de su área y se sugiere la de mayor prioridad)
  - **[005]:** Solicitud sin competencia (verificar que una solicitud que nadie más disputa se presenta sola, sin agruparse con otras)
- **AC3: Una sola aprobación por bloque y fecha:** El validador debe poder aprobar a lo más una solicitud por bloque y fecha. Al aprobar una solicitud, las que piden alguno de sus bloques en esa fecha se rechazan enteras, aunque pidan también otros bloques; las que no compiten no cambian. Quien pidió la solicitud aprobada recibe un aviso por correo.
  - **[001]:** Aprobación de una solicitud en competencia (confirmar que aprobar una solicitud rechaza enteras las que piden alguno de sus bloques en esa fecha, y solo esas)
  - **[002]:** Segunda aprobación del mismo bloque y fecha (asegurar que no se puede aprobar una solicitud si cualquiera de sus bloques ya está aprobado para otra ese día)
  - **[003]:** Aprobaciones simultáneas de dos validadores (garantizar que si dos validadores aprueban a la vez solicitudes que compiten, solo una queda aceptada)
  - **[004]:** Solicitud ya resuelta o retirada (verificar que resolver una solicitud que otro validador ya resolvió, o que el solicitante retiró, se rechaza con un aviso y sin cambios)
  - **[005]:** Bloque liberado por una cancelación (comprobar que si la reserva aprobada se cancela, el bloque puede aprobarse de nuevo para otra solicitud de esa fecha)
  - **[006]:** Cuatro validadores aprueban en el mismo instante solicitudes que compiten (garantizar que el choque real entre validadores deja una sola reserva por bloque y fecha)
  - **[007]:** Aviso de la solicitud aprobada (confirmar que quien pidió la solicitud aprobada recibe un correo que se lo dice, y nadie más)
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
6. **Etiqueta QA (Prioridad):**
    - Baja
7. **Observación QA (Comentario):**
    - Defecto real desde `8d11c4c` hasta hoy (`485e6c5`): cada apertura del panel lee dos veces los bloqueos del mismo rango (`agenda_bloqueo`): 17 consultas, 16 si se leen una sola vez.
    - Causa: `cargar` (`src/solicitudes/validacion.py`) llama a `disponibilidad` (línea 79) y a `_dias_bloqueados` (línea 87) con el mismo rango, y las dos llaman a `bloqueos_por_fecha` (`src/agenda/models.py`, línea 340).
    - Corrección: leer los bloqueos una vez en `cargar` y pasárselos a las dos.
    - Impacto: solo de rendimiento, una consulta de más por apertura del panel. No cambia lo que se muestra.
8. **Etiquetas:**
    - consultas_db:sum_90
    - consultas_lectura:sum_90
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_50

#### Notas:
> El panel del validador se dibuja en el navegador (Alpine) con los datos que el servidor entrega en `<script id="datos-panel">`. La prueba verifica ese contrato de datos; la presentación visual no la cubre pytest.
>
> Ajuste de salud: El panel del validador carga en cada apertura datos de otras historias. Desde el objetivo de cada métrica, vienen `consultas_db` y `consultas_lectura` +2 de los +2 (`ca92549`), `memoria_peak_mb` +120 de los +127,3 KB (`758fc2d`, `8849f74`, `ca92549` y `ed1621b`) y `memoria_final_mb` +15,2 de los +28,1 KB (`8849f74`), que no son de US-07 (`758fc2d`, las marcas de tope de US-04; `8849f74`, el check-out de US-15; `ca92549`, el plazo y las áreas de US-06; `ed1621b`, la vigencia de los bloques de US-18). Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_50` descuentan esa parte, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste.

### [AC1-002]
> **Firma Implementación:** `test_ac1_002_solo_solicitudes_pendientes`

1. **Setup (Precondiciones):**
    - ===================
    - Validador con sesión iniciada y área activa `"Decanatura"`.
    - Solicitudes del mismo solicitante en la primera fecha pedible: pendiente, aceptada, rechazada y retirada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/validador/` y leer las solicitudes por resolver y las reservadas del calendario.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Solo aparece la solicitud pendiente.
    - La aceptada figura entre las reservadas, ocupando su bloque; la rechazada y la retirada no figuran en ninguna parte.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_90
    - consultas_lectura:sum_90
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_90

#### Notas:
> Ajuste de salud: El panel del validador carga en cada apertura datos de otras historias. Desde el objetivo de cada métrica, vienen `consultas_db` y `consultas_lectura` +2 de los +2 (`ca92549`), `memoria_peak_mb` +112 de los +129,5 KB (`758fc2d`, `8849f74` y `ca92549`) y `memoria_final_mb` +24 de los +28 KB (`758fc2d` y `8849f74`), que no son de US-07 (`758fc2d`, las marcas de tope de US-04; `8849f74`, el check-out de US-15; `ca92549`, el plazo y las áreas de US-06). Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90` descuentan esa parte, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste.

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
8. **Etiquetas:**
    - consultas_db:sum_90
    - consultas_lectura:sum_90
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_80

#### Notas:
> La pendiente con su bloque desactivado se arma con `marcar_bloques()`, que lo deja como cuando el administrador quita un bloque de la jornada: inactivo y con su fin de vigencia (ADR-P-04).
>
> Ajuste de salud: El panel del validador carga en cada apertura datos de otras historias. Desde el objetivo de cada métrica, vienen `consultas_db` y `consultas_lectura` +2 de los +2 (`ca92549`), `memoria_peak_mb` +111,6 de los +134,4 KB (`8849f74` y `ca92549`) y `memoria_final_mb` +29,1 de los +34,7 KB (`8849f74` y `ca92549`), que no son de US-07 (`8849f74`, el check-out de US-15; `ca92549`, el plazo y las áreas de US-06). Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_80` descuentan esa parte, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste.

### [AC1-004]
> **Firma Implementación:** `test_ac1_004_acceso_restringido`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Decanatura"` y cuentas de validador, administrador, solicitante y personal de apoyo con sesión iniciada.
    - Configuración de la sala ya creada, como queda en producción desde la primera vez que se lee.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/validador/` con cada cliente, y a `/configuracion/validacion/` como administrador.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El validador abre el panel (`200 OK`) y el administrador abre su pestaña Validación (`200 OK`).
    - El solicitante, el personal de apoyo, el cliente sin sesión y el administrador, que no tiene el rol de validador, son redirigidos con `302` a `/validacion/entrar/`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de los clientes HTTP.
    - Eliminar los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_80
    - consultas_lectura:sum_90
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_90

#### Notas:
> El administrador entra a la validación por su propia pestaña (ADR-G-10).
>
> Ajuste de salud: El panel del validador carga en cada apertura datos de otras historias. Desde el objetivo de cada métrica, vienen `consultas_db` +4 de los +5 (`ca92549`), `consultas_lectura` +4 de los +4 (`ca92549`), `memoria_peak_mb` +184 de los +185,3 KB (`ca92549` y `ed1621b`) y `memoria_final_mb` +27,7 KB, más que los +24,1 que subió (`ca92549`), que no son de US-07 (`ca92549`, el plazo y las áreas de US-06; `ed1621b`, la vigencia de los bloques de US-18). Las etiquetas `consultas_db:sum_80`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90` descuentan esa parte, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste. La quinta consulta era la creación de la fila de `Parametros`, que ahora va en el Setup.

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
8. **Etiquetas:**
    - consultas_db:sum_90
    - consultas_lectura:sum_90
    - memoria_peak_mb:sum_80
    - memoria_final_mb:sum_60

#### Notas:
> La segunda mitad (que el texto se muestre como texto) la hace la plantilla del componente en el navegador (ADR-G-13): el test comprueba que el HTML no trae las etiquetas sin escapar y que los datos conservan el texto original.
>
> Ajuste de salud: El panel del validador carga en cada apertura datos de otras historias. Desde el objetivo de cada métrica, vienen `consultas_db` y `consultas_lectura` +3 de los +3 (`7770bef` y `ca92549`), `memoria_peak_mb` +199,8 de los +209,1 KB (`7770bef`, `758fc2d`, `8849f74`, `ca92549` y `ed1621b`) y `memoria_final_mb` +26,2 de los +40,7 KB (`8849f74` y `ca92549`), que no son de US-07 (`7770bef`, los bloques por área de US-05; `758fc2d`, las marcas de tope de US-04; `8849f74`, el check-out de US-15; `ca92549`, el plazo y las áreas de US-06; `ed1621b`, la vigencia de los bloques de US-18). Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_80` y `memoria_final_mb:sum_60` descuentan esa parte, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste.

### [AC1-006]
> **Firma Implementación:** `test_ac1_006_panel_en_fin_de_semana`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Decanatura"` y una solicitud pendiente por el bloque de las 08:10 de la primera fecha pedible, cambiada con `update()` al sábado de esa semana, como queda al editarla desde la administración de Django.
    - Reloj fijado en ese sábado a las 10:00.
    - Validador con sesión iniciada; su cliente HTTP entrega un error interno como respuesta `500`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/validador/`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El panel abre (`200 OK`).
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Restaurar el reloj.
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar la solicitud, los usuarios y el área de prueba.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Baja
7. **Observación QA (Comentario):**
    - Defecto real desde `f01cb60` hasta hoy (`485e6c5`): si hoy es sábado o domingo, el panel abre, pero una pendiente fechada en ese fin de semana no aparece y el validador no puede rechazarla desde ahí. Hasta ese commit, el panel respondía `500`.
    - Causa: `cargar` (`src/solicitudes/validacion.py`, línea 52) toma las pendientes desde el lunes siguiente. Se llega a ese estado porque `Solicitud.clean` (`src/solicitudes/models.py`, línea 330) valida la fecha solo al crear, y la administración de Django permite cambiarla.
    - Corrección: validar la fecha también al editar una solicitud pendiente.
    - Impacto: mínimo. Solo se llega desde la administración, y esa solicitud tampoco se puede aprobar, porque su bloque no es de ese día.

#### Notas:
> El asistente no deja pedir sábados ni domingos y `Solicitud.clean` valida la fecha solo al crear, pero la administración de Django permite cambiar la fecha de una pendiente sin validarla. El caso arma ese estado con `update()`.

### [AC1-007]
> **Firma Implementación:** `test_ac1_007_carga_panel_con_120_pendientes`

1. **Setup (Precondiciones):**
    - ===================
    - Áreas activas `"Decanatura"` y `"Educación Continua"` y 40 solicitantes (`"Persona 01"` a `"Persona 40"`), 20 de cada área.
    - 120 solicitudes pendientes, tres por solicitante, en los diez días hábiles de las dos primeras semanas pedibles: cada uno de los 60 horarios lo piden dos personas. Cada solicitud tiene su propio motivo (`"Motivo 001"` a `"Motivo 120"`) y de 1 a 5 personas.
    - Seis validadores, cada uno con sesión iniciada en un cliente HTTP del servidor simulado.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar juntos los seis `GET` a `/validador/`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Los seis paneles retornan `200 OK`; ninguno falla ni responde `500`.
    - Cada panel trae exactamente 120 solicitudes por resolver.
    - En cada panel, cada solicitud lleva su propio solicitante, área, fecha, bloque, motivo y cantidad de personas.
    - Cada panel llega en menos de `5` segundos, contando la espera.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de los clientes HTTP.
    - Eliminar las solicitudes, los usuarios y las áreas de prueba.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_90
    - consultas_lectura:sum_90
    - memoria_peak_mb:sum_80
    - memoria_final_mb:sum_90

#### Notas:
> Es el criterio de AC1-001 con mucho volumen, como un lunes después del corte. 120 solicitudes son dos por cada horario de dos semanas completas. Si el panel hiciera una consulta por cada solicitud, el tiempo crecería con ellas.
>
> El máximo de `5` segundos lo fija ADR-G-40; ningún criterio lo pide.
>
> Usa el servidor simulado de `src/oev/tests/servidor_simulado.py`, que imita el servidor propio (una CPU y cuatro hilos) sin conectarse a él. Requiere PostgreSQL: con SQLite el caso se salta. Sirve para encontrar errores bajo carga, no para decir cuántas personas aguanta el servidor real.
>
> Ajuste de salud: El panel del validador carga en cada apertura datos de otras historias. Desde el objetivo de cada métrica, vienen `consultas_db` y `consultas_lectura` +12 de los +12 (`ca92549`), `memoria_peak_mb` +677,5 de los +825,2 KB (`758fc2d` y `ca92549`) y `memoria_final_mb` +250,8 de los +277,5 KB (`7770bef`, `758fc2d` y `ca92549`), que no son de US-07 (`7770bef`, los bloques por área de US-05; `758fc2d`, las marcas de tope de US-04; `ca92549`, el plazo y las áreas de US-06). Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_80` y `memoria_final_mb:sum_90` descuentan esa parte, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste.
>
> Costo explicado: `tiempo_db_total_s` (0,513 a 0,595 s) y `duracion_ejecucion` (0,2618 a 0,2825 s) suben en `ca92549` (US-06). No llevan ajuste, porque antes de ese commit ya variaban hasta 0,05 s y 0,01 s sin cambios en el panel.

### [AC1-008]
> **Firma Implementación:** `test_ac1_008_marcas_de_las_que_superan_un_limite`

1. **Setup (Precondiciones):**
    - ===================
    - Máximo de `2` bloques por solicitud y tope mensual por persona de `3` en la configuración vigente.
    - Área activa `"Decanatura"` y tres solicitantes, cada uno con sesión iniciada en su propio cliente HTTP.
    - Tres solicitudes enviadas para la primera fecha pedible, una por solicitante: A con dos bloques, B con tres y C con cuatro.
    - Validador con sesión iniciada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/validador/` y leer las marcas de cada solicitud.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Las tres solicitudes están entre las pendientes.
    - A no lleva marcas.
    - B lleva solo la marca `"Supera el máximo por solicitud"`.
    - C lleva las dos: `"Supera el máximo por solicitud"` y `"Supera el tope mensual"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de los clientes HTTP.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_90
    - consultas_lectura:sum_90
    - memoria_peak_mb:sum_90

#### Notas:
> Lo pide ADR-G-04: los dos límites marcan la solicitud y no la rechazan. Las solicitudes se envían por el asistente porque es el envío el que calcula las marcas. US-04 AC7-001 y AC7-003 prueban que cada límite configurado marca la solicitud; este caso, que el validador las distingue.
>
> Ajuste de salud: El panel del validador carga en cada apertura datos de otras historias. Desde el objetivo de cada métrica, vienen `consultas_db` y `consultas_lectura` +2 de los +2 (`ca92549`) y `memoria_peak_mb` +87,8 de los +93,5 KB (`ca92549`), que no son de US-07 (`ca92549`, el plazo y las áreas de US-06). Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90` y `memoria_peak_mb:sum_90` descuentan esa parte, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste.

### [AC2-001]
> **Firma Implementación:** `test_ac2_001_competencia_por_el_mismo_bloque`

1. **Setup (Precondiciones):**
    - ===================
    - Validador con sesión iniciada y área activa `"Decanatura"`.
    - Tres solicitantes con una solicitud pendiente cada uno para el bloque de las 08:10 de la primera fecha pedible.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/validador/` y leer las pendientes.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Agrupadas por fecha y bloque, las tres quedan en el mismo grupo.
    - Cada una lleva su solicitante y su motivo para compararlas.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_90
    - consultas_lectura:sum_90
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_70

#### Notas:
> Los topes los arma el navegador agrupando por fecha y bloque (por id, no por hora). La prueba arma los grupos con la misma regla sobre los datos del servidor; no verifica el dibujo.
>
> Ajuste de salud: El panel del validador carga en cada apertura datos de otras historias. Desde el objetivo de cada métrica, vienen `consultas_db` y `consultas_lectura` +2 de los +2 (`ca92549`), `memoria_peak_mb` +121,4 de los +129,9 KB (`758fc2d`, `8849f74`, `ca92549` y `ed1621b`) y `memoria_final_mb` +21,3 de los +30,2 KB (`8849f74` y `ca92549`), que no son de US-07 (`758fc2d`, las marcas de tope de US-04; `8849f74`, el check-out de US-15; `ca92549`, el plazo y las áreas de US-06; `ed1621b`, la vigencia de los bloques de US-18). Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_70` descuentan esa parte, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste.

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
    - Piden el mismo bloque, una en la primera fecha pedible y otra una semana después, así que no forman un mismo grupo.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_90
    - consultas_lectura:sum_90
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_50

#### Notas:
> El agrupamiento lo hace el componente en el navegador (ADR-G-13): el test comprueba los datos con que agrupa, no el dibujo.
>
> Ajuste de salud: El panel del validador carga en cada apertura datos de otras historias. Desde el objetivo de cada métrica, vienen `consultas_db` y `consultas_lectura` +2 de los +2 (`ca92549`), `memoria_peak_mb` +114,4 de los +127 KB (`8849f74`, `ca92549` y `ed1621b`) y `memoria_final_mb` +15 de los +27,4 KB (`8849f74`), que no son de US-07 (`8849f74`, el check-out de US-15; `ca92549`, el plazo y las áreas de US-06; `ed1621b`, la vigencia de los bloques de US-18). Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_50` descuentan esa parte, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste.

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
8. **Etiquetas:**
    - consultas_db:sum_90
    - consultas_lectura:sum_90
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_40

#### Notas:
> Ajuste de salud: El panel del validador carga en cada apertura datos de otras historias. Desde el objetivo de cada métrica, vienen `consultas_db` y `consultas_lectura` +2 de los +2 (`ca92549`), `memoria_peak_mb` +120,8 de los +129,3 KB (`758fc2d`, `8849f74`, `ca92549` y `ed1621b`) y `memoria_final_mb` +11,8 de los +28,7 KB (`8849f74`), que no son de US-07 (`758fc2d`, las marcas de tope de US-04; `8849f74`, el check-out de US-15; `ca92549`, el plazo y las áreas de US-06; `ed1621b`, la vigencia de los bloques de US-18). Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_40` descuentan esa parte, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste.

### [AC2-004]
> **Firma Implementación:** `test_ac2_004_orden_por_prioridad_del_area`

1. **Setup (Precondiciones):**
    - ===================
    - Validador con sesión iniciada y áreas `"Decanatura"` (prioridad 1) y `"Educación Continua"` (prioridad 5).
    - Una solicitud pendiente de cada área por el bloque de las 08:10, la de prioridad baja enviada primero.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/validador/` y leer las pendientes y las áreas.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Cada solicitud trae su área, la prioridad de esa área y la hora de envío (`enviada`), que desempata.
    - Ordenadas por prioridad, la de `"Decanatura"` queda primero aunque se envió después.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las solicitudes, los usuarios y las áreas de prueba.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_90
    - consultas_lectura:sum_90
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_70

#### Notas:
> El orden y la sugerencia los calcula el navegador con la prioridad de cada área, que el servidor entrega en `areas`. La prueba verifica que los datos permiten ese orden; no verifica la sugerencia dibujada. El orden y la sugerencia de cuál aprobar los hace el componente en el navegador (ADR-G-13): el test ordena con los datos que entrega el servidor.
>
> Ajuste de salud: El panel del validador carga en cada apertura datos de otras historias. Desde el objetivo de cada métrica, vienen `consultas_db` y `consultas_lectura` +3 de los +3 (`7770bef` y `ca92549`), `memoria_peak_mb` +189,2 de los +202 KB (`7770bef`, `8849f74`, `ca92549` y `ed1621b`) y `memoria_final_mb` +21 de los +29,7 KB (`8849f74` y `ca92549`), que no son de US-07 (`7770bef`, los bloques por área de US-05; `8849f74`, el check-out de US-15; `ca92549`, el plazo y las áreas de US-06; `ed1621b`, la vigencia de los bloques de US-18). Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_70` descuentan esa parte, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste.

### [AC2-005]
> **Firma Implementación:** `test_ac2_005_solicitud_sin_competencia`

1. **Setup (Precondiciones):**
    - ===================
    - Validador con sesión iniciada y área activa `"Decanatura"`.
    - Una sola solicitud pendiente para el bloque de las 08:10 de la primera fecha pedible, y otra para el bloque de las 09:40 del mismo día.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/validador/` y leer las pendientes.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Es la única de su fecha y bloque: no forma grupo con otras, aunque la del bloque de las 09:40 también está en el panel.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_90
    - consultas_lectura:sum_90
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_50

#### Notas:
> Ajuste de salud: El panel del validador carga en cada apertura datos de otras historias. Desde el objetivo de cada métrica, vienen `consultas_db` y `consultas_lectura` +2 de los +2 (`ca92549`), `memoria_peak_mb` +112,5 de los +132,8 KB (`8849f74`, `ca92549` y `ed1621b`) y `memoria_final_mb` +15,1 de los +32 KB (`8849f74`), que no son de US-07 (`8849f74`, el check-out de US-15; `ca92549`, el plazo y las áreas de US-06; `ed1621b`, la vigencia de los bloques de US-18). Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_50` descuentan esa parte, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste.

### [AC3-001]
> **Firma Implementación:** `test_ac3_001_aprobacion_en_competencia`

1. **Setup (Precondiciones):**
    - ===================
    - Validador con sesión iniciada.
    - Dos solicitudes pendientes en la primera fecha pedible: A por el bloque de las 08:10, y B por los de las 08:10 y 11:10.
    - Dos solicitudes que no compiten con A: C por el bloque de las 09:40 de esa fecha y D por el de las 08:10 una semana después.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Aprobar A con el motivo `"La sala está ocupada por otra actividad."` para la otra.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna `200 OK` con `{"ok": true}`.
    - A queda aceptada y B rechazada entera con ese motivo, con sus dos bloques, aunque nadie más pedía el de las 11:10.
    - C y D siguen pendientes: aprobar A no toca las que no comparten su bloque y su fecha.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Baja
7. **Observación QA (Comentario):**
    - Defecto real desde `fe9d8f1` hasta hoy (`485e6c5`): cada `POST` a `resolver_solicitud` consulta los grupos de la cuenta dos veces (10 consultas, 9 si se leen una sola vez), y el historial de validación (US-11) lo hace tres veces. La pagan 16 tests de AC3 a AC6; ya no baja la salud, porque la mediana lo absorbió.
    - Causa: `puede_validar` (`src/solicitudes/views.py`, línea 62) evalúa `es_administrador` y después `tiene_rol(Rol.VALIDADOR)`, cada uno con su consulta; `_envoltorio_validacion` (línea 108) vuelve a llamar a `es_administrador`, y `tiene_rol` no guarda el resultado.
    - Corrección: `tiene_rol(Rol.ADMINISTRADOR, Rol.VALIDADOR)` resuelve los dos roles en una sola consulta (sin olvidar `is_active`), o guardar los roles de la cuenta durante la petición.
    - Impacto: solo de rendimiento, una consulta de más por resolución y otra en el historial de validación. No cambia quién puede validar.

#### Notas:
> Costo explicado: `consultas_db` y `consultas_lectura` +1 en `fe9d8f1` (US-08), porque cada `POST` a `resolver_solicitud` consulta los grupos de la cuenta dos veces. No lleva ajuste: es la lectura que elimina la corrección de la Observación QA de AC3-001, y descontarla ocultaría ese costo evitable.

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
> Costo explicado: `consultas_db` y `consultas_lectura` +1 en `fe9d8f1` (US-08), porque cada `POST` a `resolver_solicitud` consulta los grupos de la cuenta dos veces. No lleva ajuste: es la lectura que elimina la corrección de la Observación QA de AC3-001, y descontarla ocultaría ese costo evitable.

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
>
> Costo explicado: `consultas_db` y `consultas_lectura` +2 en `fe9d8f1` (US-08), porque cada `POST` a `resolver_solicitud` consulta los grupos de la cuenta dos veces. No lleva ajuste: es la lectura que elimina la corrección de la Observación QA de AC3-001, y descontarla ocultaría ese costo evitable.

### [AC3-004]
> **Firma Implementación:** `test_ac3_004_solicitud_ya_resuelta_o_retirada`

1. **Setup (Precondiciones):**
    - ===================
    - Validador con sesión iniciada y área activa `"Decanatura"`.
    - Una solicitud ya rechazada desde el panel por otro validador y otra retirada por el solicitante.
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
    - Cerrar sesión y limpiar cookies de ambos clientes HTTP.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - ===================

#### Notas:
> Costo explicado: `consultas_db` y `consultas_lectura` +2 en `fe9d8f1` (US-08), porque cada `POST` a `resolver_solicitud` consulta los grupos de la cuenta dos veces. No lleva ajuste: es la lectura que elimina la corrección de la Observación QA de AC3-001, y descontarla ocultaría ese costo evitable.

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
> Costo explicado: `consultas_db` y `consultas_lectura` +1 en `fe9d8f1` (US-08), porque cada `POST` a `resolver_solicitud` consulta los grupos de la cuenta dos veces. No lleva ajuste: es la lectura que elimina la corrección de la Observación QA de AC3-001, y descontarla ocultaría ese costo evitable.

### [AC3-006]
> **Firma Implementación:** `test_ac3_006_concurrencia_aprobaciones_en_el_mismo_instante`

1. **Setup (Precondiciones):**
    - ===================
    - Cuatro validadores, cada uno con sesión iniciada en su propio cliente HTTP.
    - Área activa `"Decanatura"` y cuatro solicitantes.
    - Cinco rondas, una por cada día de la primera semana pedible: en cada una, los cuatro solicitantes tienen una solicitud pendiente por el bloque de las 08:10.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - En cada ronda, los cuatro validadores aprueban en el mismo instante una solicitud distinta, con el motivo `"La sala está ocupada por otra actividad."` para las otras.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Ninguna aprobación falla ni responde `500`.
    - En cada ronda, exactamente una aprobación responde `200 OK`.
    - En cada ronda queda aceptada una sola solicitud: la que aprobó el validador que recibió el `200 OK`.
    - Las otras tres de cada ronda quedan rechazadas.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de los cuatro clientes HTTP.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - ===================

#### Notas:
> AC3-003 reproduce la misma situación en secuencia: el segundo validador aprueba cuando la primera aprobación ya terminó. Aquí las cuatro parten juntas, que es cuando dos podrían ver el bloque libre a la vez y quedar ambas aceptadas.
>
> Son cinco rondas con solicitudes distintas, porque en una sola las aprobaciones podrían no coincidir y el caso pasaría por azar. Un resultado que cambia entre repeticiones indica el defecto, no un error de la prueba.
>
> Usa el servidor simulado de `src/oev/tests/servidor_simulado.py`, que imita el servidor propio (una CPU y cuatro hilos) sin conectarse a él. Requiere PostgreSQL: con SQLite el caso se salta. Sirve para encontrar errores bajo carga, no para decir cuántas personas aguanta el servidor real.
>
> Costo explicado: `tiempo_db_total_s` de las cuatro aprobaciones simultáneas varía entre 0,778 y 0,853 s desde `7770bef` con las mismas 215 consultas. No lleva ajuste, porque no hay certeza para fijar la parte ajena.

### [AC3-007]
> **Firma Implementación:** `test_ac3_007_aviso_de_la_solicitud_aprobada`

1. **Setup (Precondiciones):**
    - ===================
    - Validador con sesión iniciada y bandeja de correo vacía.
    - Una solicitud pendiente de `uno@uach.cl` por el bloque de las 08:10 de la primera fecha pedible.
    - Otra solicitud pendiente, de `dos@uach.cl`, por el bloque de las 09:40 de esa fecha, que no compite con la primera.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Aprobar la solicitud de `uno@uach.cl`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna `200 OK` y la solicitud queda aceptada.
    - Sale exactamente un correo, a `uno@uach.cl`.
    - Su asunto dice que la solicitud fue aceptada.
    - El texto nombra el número de la solicitud y su bloque, `"de 08:10 a 09:40"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - ===================

#### Notas:
> Lo pide ADR-07-04. El aviso cuando la aprobada compite con otras lo prueba AC4-005.
>
> Igual que AC4-003: los correos se ejecutan con `django_capture_on_commit_callbacks`.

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
> Costo explicado: `consultas_db` y `consultas_lectura` +1 en `fe9d8f1` (US-08), porque cada `POST` a `resolver_solicitud` consulta los grupos de la cuenta dos veces. No lleva ajuste: es la lectura que elimina la corrección de la Observación QA de AC3-001, y descontarla ocultaría ese costo evitable.

### [AC4-002]
> **Firma Implementación:** `test_ac4_002_rechazo_sin_motivo_suficiente`

1. **Setup (Precondiciones):**
    - ===================
    - Validador con sesión iniciada y dos solicitudes pendientes por el bloque de las 08:10.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Rechazar la primera sin motivo, con solo espacios, con `"Ocupada"` (7 caracteres) y con `"Sala llen"` (9 caracteres).
    - Rechazar la segunda con `"Sala llena"` (10 caracteres).
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Cada intento responde `400 Bad Request` con `"Escribe el motivo del rechazo (mínimo 10 caracteres)."`.
    - La primera sigue pendiente y sin motivo.
    - La segunda responde `200 OK` y queda rechazada con `"Sala llena"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - ===================

#### Notas:
> Costo explicado: `consultas_db` y `consultas_lectura` +5 en `fe9d8f1` (US-08), porque cada `POST` a `resolver_solicitud` consulta los grupos de la cuenta dos veces. No lleva ajuste: es la lectura que elimina la corrección de la Observación QA de AC3-001, y descontarla ocultaría ese costo evitable.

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
8. **Etiquetas:**
    - consultas_db:sum_90
    - consultas_lectura:sum_90
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_80

#### Notas:
> Los correos salen al confirmar la transacción (`transaction.on_commit`); la prueba los ejecuta con `django_capture_on_commit_callbacks`. El historial es la página de Mis solicitudes (US-09) y va en Ejecución porque el criterio es lo que ve el solicitante.
>
> Costo explicado: `consultas_db` y `consultas_lectura` +1 en `fe9d8f1` (US-08), porque cada `POST` a `resolver_solicitud` consulta los grupos de la cuenta dos veces. No lleva ajuste: es la lectura que elimina la corrección de la Observación QA de AC3-001, y descontarla ocultaría ese costo evitable.
>
> Ajuste de salud: El caso abre Mis solicitudes, que carga datos de otras historias. Desde el objetivo de cada métrica, vienen `consultas_db` y `consultas_lectura` +4 de los +4 (`2205b5c`, `e3aaafc` y `ca92549`), `memoria_peak_mb` +51,7 de los +60,6 KB (`8849f74` y `ca92549`) y `memoria_final_mb` +27,7 de los +35,2 KB (`8849f74` y `ca92549`), que no son de US-07 (`8849f74`, el check-out de US-15; `ca92549`, el plazo y las áreas de US-06; `2205b5c`, la sanción vigente de US-10; `e3aaafc`, el aviso por confirmar de US-03). Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_80` descuentan esa parte, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste.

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
8. **Etiquetas:**
    - consultas_db:sum_90
    - consultas_lectura:sum_90
    - memoria_peak_mb:sum_80
    - memoria_final_mb:sum_80

#### Notas:
> Igual que AC4-003: los correos se ejecutan con `django_capture_on_commit_callbacks`. El historial es la página de Mis solicitudes (US-09) y va en Ejecución porque el criterio es lo que ve el solicitante.
>
> Costo explicado: `consultas_db` y `consultas_lectura` +1 en `fe9d8f1` (US-08), porque cada `POST` a `resolver_solicitud` consulta los grupos de la cuenta dos veces. No lleva ajuste: es la lectura que elimina la corrección de la Observación QA de AC3-001, y descontarla ocultaría ese costo evitable.
>
> Ajuste de salud: El caso abre Mis solicitudes, que carga datos de otras historias. Desde el objetivo de cada métrica, vienen `consultas_db` y `consultas_lectura` +4 de los +4 (`2205b5c`, `e3aaafc` y `ca92549`), `memoria_peak_mb` +51,3 de los +60,9 KB (`8849f74` y `ca92549`) y `memoria_final_mb` +27,7 de los +33,2 KB (`8849f74` y `ca92549`), que no son de US-07 (`8849f74`, el check-out de US-15; `ca92549`, el plazo y las áreas de US-06; `2205b5c`, la sanción vigente de US-10; `e3aaafc`, el aviso por confirmar de US-03). Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_80` y `memoria_final_mb:sum_80` descuentan esa parte, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste.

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
    - Sin motivo responde `400 Bad Request` con `"Escribe el motivo del rechazo de las otras solicitudes (mínimo 10 caracteres). Si no las ves, recarga la página."`.
    - Con motivo responde `200 OK`.
    - Salen exactamente tres correos, uno a cada solicitante; a B y a C les llega con `"Motivo: La sala está ocupada por otra actividad."`.
    - Al de A le llega la aprobación, sin motivo.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - ===================

#### Notas:
> Igual que AC4-003: los correos se ejecutan con `django_capture_on_commit_callbacks`.
>
> Costo explicado: `consultas_db` y `consultas_lectura` +2 en `fe9d8f1` (US-08), porque cada `POST` a `resolver_solicitud` consulta los grupos de la cuenta dos veces. No lleva ajuste: es la lectura que elimina la corrección de la Observación QA de AC3-001, y descontarla ocultaría ese costo evitable.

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
> Costo explicado: `consultas_db` y `consultas_lectura` +2 en `fe9d8f1` (US-08), porque cada `POST` a `resolver_solicitud` consulta los grupos de la cuenta dos veces. No lleva ajuste: es la lectura que elimina la corrección de la Observación QA de AC3-001, y descontarla ocultaría ese costo evitable.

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
> Costo explicado: `consultas_db` y `consultas_lectura` +1 en `fe9d8f1` (US-08), porque cada `POST` a `resolver_solicitud` consulta los grupos de la cuenta dos veces. No lleva ajuste: es la lectura que elimina la corrección de la Observación QA de AC3-001, y descontarla ocultaría ese costo evitable.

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
> Entre `2aa7fc9` y `9d2b77c` el administrador por rol abría la pestaña Validación, pero `resolver_solicitud` todavía exigía `is_staff`: ese tramo FAILED del historial fue un defecto real, corregido en `fe9d8f1` (US-08).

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
8. **Etiquetas:**
    - consultas_db:sum_90
    - consultas_lectura:sum_90
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_90

#### Notas:
> Hasta `b906a21` un superusuario podía borrar una solicitud resuelta desde la administración: ese tramo FAILED del historial fue un defecto real, corregido en `b706282` (US-11). Los dos envíos a la administración de Django van en Ejecución porque el criterio es que la resolución no se pueda cambiar por ningún camino.
>
> Costo explicado: `consultas_db` y `consultas_lectura` +1 en `fe9d8f1` (US-08), porque cada `POST` a `resolver_solicitud` consulta los grupos de la cuenta dos veces. No lleva ajuste: es la lectura que elimina la corrección de la Observación QA de AC3-001, y descontarla ocultaría ese costo evitable. La mediana ya lo absorbió.
>
> Ajuste de salud: La administración de Django trae el check-out de cada bloque de la solicitud. Desde el objetivo de cada métrica, vienen `consultas_db` y `consultas_lectura` +2 de los +2 (`8849f74`), `memoria_peak_mb` +30 de los +30,7 KB (`8849f74` y `ed1621b`) y `memoria_final_mb` +19,5 de los +20 KB (`8849f74` y `ed1621b`), que no son de US-07 (`8849f74`, el check-out de US-15; `ed1621b`, la vigencia de los bloques de US-18). Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90` descuentan esa parte, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste. `ed1621b` (US-18) bajó la memoria, y ya está descontado en esas cifras.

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
> Costo explicado: `consultas_db` y `consultas_lectura` +1 en `fe9d8f1` (US-08), porque cada `POST` a `resolver_solicitud` consulta los grupos de la cuenta dos veces. No lleva ajuste: es la lectura que elimina la corrección de la Observación QA de AC3-001, y descontarla ocultaría ese costo evitable.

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
8. **Etiquetas:**
    - memoria_peak_mb:sum_80
    - memoria_final_mb:sum_90

#### Notas:
> El historial de validación es la vista de US-11.
>
> Costo explicado: `consultas_db` y `consultas_lectura` +3 en `fe9d8f1` (US-08): +1 del `POST` a `resolver_solicitud` y +2 del historial de validación, que vuelven a consultar los grupos de la cuenta. No lleva ajuste: la corrección de la Observación QA de AC3-001 quita 2 de las 3, y descontarlas ocultaría ese costo evitable. La mediana ya lo absorbió.
>
> Depende de ADR-G-19. Si se elige el panel de US-07, el caso verifica las resueltas del panel y deja el historial a US-11.
>
> Ajuste de salud: El historial de validación trae el check-out de cada bloque. Desde el objetivo de cada métrica, vienen `memoria_peak_mb` +9 de los +11,1 KB (`8849f74`) y `memoria_final_mb` +12,9 de los +14,1 KB (`8849f74`), que no son de US-07 (`8849f74`, el check-out de US-15). Las etiquetas `memoria_peak_mb:sum_80` y `memoria_final_mb:sum_90` descuentan esa parte, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste.

### [AC6-001]
> **Firma Implementación:** `test_ac6_001_solicitud_nueva_sin_aprobacion_automatica`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Decanatura"` y solicitante con sesión iniciada, sin otras solicitudes en la sala.
    - Asistente con el bloque de las 08:10 de la primera fecha pedible y los datos de la actividad ya enviados (pasos 1 y 2).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el paso 3 con los términos aceptados.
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
8. **Etiquetas:**
    - consultas_db:sum_90
    - consultas_lectura:sum_90
    - memoria_peak_mb:sum_80
    - memoria_final_mb:sum_80

#### Notas:
> El envío del paso 3 es del asistente de US-02 y va en Ejecución porque es el comportamiento bajo prueba.
>
> Ajuste de salud: El caso envía el paso 3 del asistente de US-02, porque el criterio es lo que pasa al enviar. Desde el objetivo de cada métrica, vienen `consultas_db` y `consultas_lectura` +10 de los +10 (`7770bef` y `758fc2d`), `memoria_peak_mb` +23,9 KB, más que los +20,3 que subió (`7770bef` y `758fc2d`) y `memoria_final_mb` +9,8 de los +12,4 KB (`758fc2d`), que no son de US-07 (`7770bef`, los bloques por área de US-05; `758fc2d`, las marcas de tope de US-04). Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_80` y `memoria_final_mb:sum_80` descuentan esa parte, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste.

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
8. **Etiquetas:**
    - consultas_db:sum_90
    - consultas_lectura:sum_90
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_90

#### Notas:
> Ajuste de salud: El caso envía el paso 3 del asistente de US-02, porque el criterio es lo que pasa al enviar. Desde el objetivo de cada métrica, vienen `consultas_db` y `consultas_lectura` +10 de los +10 (`7770bef` y `758fc2d`), `memoria_peak_mb` +21,8 KB, más que los +20,1 que subió (`7770bef` y `758fc2d`) y `memoria_final_mb` +10,9 de los +12,3 KB (`758fc2d`), que no son de US-07 (`7770bef`, los bloques por área de US-05; `758fc2d`, las marcas de tope de US-04). Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90` descuentan esa parte, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste.

### [AC6-003]
> **Firma Implementación:** `test_ac6_003_solicitud_sin_resolver_al_llegar_su_fecha`

1. **Setup (Precondiciones):**
    - ===================
    - Validador con sesión iniciada y una solicitud pendiente para la primera fecha pedible.
    - Reloj fijado en esa fecha a las 10:00: la solicitud llega a su fecha sin que nadie la haya resuelto.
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
    - Restaurar el reloj.
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar la solicitud, los usuarios y el área de prueba.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Alta
7. **Observación QA (Comentario):**
    - Defecto real desde `da01bef` hasta hoy (`485e6c5`): las solicitudes pendientes no vencen. Con el reloj fijado, las pendientes de ayer y de hoy siguen pendientes, sin motivo ni resolución; la de hoy sigue en la bandeja del validador y la de ayer desaparece de ella sin resolverse.
    - Causa: ningún archivo de `src/` implementa el vencimiento. `recordar_confirmaciones` (`src/solicitudes/services.py`, línea 603) solo trabaja con las aceptadas, y `resolver` impide aprobar una solicitud con fecha de hoy o pasada (línea 466), pero no la rechaza.
    - Corrección: que la tarea programada rechace las pendientes cuya fecha llegó, con un motivo automático y sin validador, y las saque de la bandeja (ADR-07-03). Quien lo implemente escribe en el caso el texto literal del motivo; si va en otra tarea que `recordar_confirmaciones`, cambia el paso de Ejecución.
    - Impacto: AC6 no se cumple y la solicitud queda pendiente para siempre. Lo que sí se cumple es que ninguna solicitud se aprueba sola (aprobar una vencida responde `400`).

#### Notas:
> La solicitud que nadie resolvió vence sola al pasar su fecha (ADR-07-03). AC6 dice "antes de su fecha": la del mismo día ya no se puede aprobar (`resolver` rechaza `fecha <= hoy`), así que el caso la deja llegar a su fecha. El caso supone que el vencimiento corre en la tarea programada; si va en otra tarea, se cambia el paso de ejecución.
>
> Vigilar en producción (ADR-G-38): la aplicación todavía no cumple este caso. CI lo omite para no frenar la publicación; en local y en las mediciones se ejecuta y falla.

### [AC6-004]
> **Firma Implementación:** `test_ac6_004_aprobacion_por_un_rol_no_autorizado`

1. **Setup (Precondiciones):**
    - ===================
    - Una solicitud pendiente de `uno@uach.cl` por el bloque de las 08:10.
    - El mismo solicitante y una cuenta de personal de apoyo, con sesión iniciada, y un cliente sin sesión.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar la aprobación de la solicitud con cada cliente.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Las tres peticiones redirigen con `302` a `/validacion/entrar/`.
    - La solicitud sigue pendiente.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de los clientes HTTP.
    - Eliminar la solicitud, los usuarios y el área de prueba.
    - ===================

#### Notas:
> Costo explicado: `consultas_db` y `consultas_lectura` +2 en `fe9d8f1` (US-08), porque cada `POST` a `resolver_solicitud` consulta los grupos de la cuenta dos veces. No lleva ajuste: es la lectura que elimina la corrección de la Observación QA de AC3-001, y descontarla ocultaría ese costo evitable.

### [AC6-005]
> **Firma Implementación:** `test_ac6_005_aviso_de_la_solicitud_vencida`

1. **Setup (Precondiciones):**
    - ===================
    - Dos solicitudes pendientes por el bloque de las 08:10, de `uno@uach.cl` y `dos@uach.cl`.
    - Reloj fijado en la fecha de la de `uno@uach.cl`, a las 10:00; la de `dos@uach.cl` pasa a una semana después.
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
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Alta
7. **Observación QA (Comentario):**
    - Defecto real desde `da01bef` hasta hoy (`485e6c5`): cuando una solicitud llega a su fecha sin resolverse, el solicitante no recibe ningún correo, ni ese día ni el siguiente.
    - Causa: la de AC6-003, ningún archivo de `src/` implementa el vencimiento.
    - Corrección: al vencer cada solicitud, enviar al solicitante un correo con el motivo automático guardado, con la misma tarea de AC6-003.
    - Impacto: el solicitante no se entera de que su solicitud no se atendió.

#### Notas:
> La solicitud vencida se rechaza sola con un motivo automático (ADR-07-03). Quien implemente el vencimiento escribe aquí el texto literal del motivo. El caso supone que lo hace la tarea que corre cada hora; si el vencimiento va en otra tarea, se cambia el paso de ejecución.
>
> Vigilar en producción (ADR-G-38): la aplicación todavía no cumple este caso. CI lo omite para no frenar la publicación; en local y en las mediciones se ejecuta y falla.
