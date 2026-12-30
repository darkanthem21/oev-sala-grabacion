# Documentación de Pruebas: US-09: Historial de Solicitudes (para el solicitante)

## Historia de Usuario
> **Como** usuario solicitante,
<br>
> **Quiero** ver el estado de cada una de mis solicitudes,
<br>
> **Para** saber con qué espacio cuento.

---

**Ruta Implementación:** `src/solicitudes/tests/test_historial_de_solicitudes.py`

## Criterios de Aceptación
- **AC1: Listado de mis solicitudes con bloque, fecha y estado:** La vista debe listar mis solicitudes con bloque, fecha y estado actual
  - **[001]:** Listado de las solicitudes propias con su fecha, sus bloques y su estado (confirmar el flujo principal en que el solicitante ve cada una de sus solicitudes con la fecha, todos los bloques pedidos y su estado)
  - **[002]:** Solicitudes de otros solicitantes (impedir que el historial muestre, en Próximas o en Anteriores, solicitudes que no son del usuario)
  - **[003]:** Solicitudes de distintas áreas del mismo solicitante (garantizar que el historial reúne las solicitudes de todas las áreas del usuario y no solo las del área que eligió al solicitar)
  - **[004]:** Estado actual de cada solicitud próxima (verificar que cada estado posible de una solicitud se muestra con su nombre, sin confundirlo con otro)
  - **[005]:** Historial con más solicitudes de las que caben en una página (asegurar que al paginar cada solicitud propia aparece exactamente una vez)
  - **[006]:** Pestaña o página manipuladas en la dirección (prevenir errores del servidor cuando la pestaña o el número de página no son válidos)
  - **[007]:** Historial consultado por doce solicitantes mientras otros cuatro ingresan (garantizar que cada persona ve completas sus solicitudes, y solo las suyas, aunque el servidor esté ocupado con los ingresos)
- **AC2: Motivo de una solicitud rechazada:** Una solicitud rechazada debe mostrar el motivo que dejó el validador.
  - **[001]:** Motivo de una solicitud rechazada por el validador (confirmar el flujo principal en que el solicitante ve, en la fila de la solicitud rechazada, el motivo exacto que escribió el validador)
  - **[002]:** Motivos de varias solicitudes con distinto resultado (asegurar que cada motivo aparece solo en la fila de su solicitud y que las no rechazadas no muestran ninguno)
  - **[003]:** Motivo con código HTML o JavaScript (proteger el historial frente a un motivo con etiquetas o código, que debe mostrarse como texto)
- **AC3: Cancelación de una solicitud propia antes de su aceptación:** Debo poder cancelar una solicitud propia hasta que esté aceptada por el validador.
  - **[001]:** Retiro de una solicitud propia en revisión (confirmar el flujo principal en que el solicitante cancela una solicitud en revisión, que queda retirada en su historial sin afectar sus otras solicitudes)
  - **[002]:** Solicitud ya aceptada por el validador (impedir que se retire una solicitud aceptada, confirmada o no, también si la aceptación llega con el historial ya abierto)
  - **[003]:** Solicitud ya rechazada o ya retirada (verificar que retirar una solicitud rechazada o ya retirada no cambia su estado ni oculta el motivo del rechazo)
  - **[004]:** Solicitud ajena, inexistente o sin sesión (impedir que alguien distinto del dueño retire una solicitud, y que la respuesta revele si el número de solicitud existe)
  - **[005]:** Retiro por `GET` o sin token CSRF (impedir que un enlace o una página de terceros retire una solicitud en nombre del solicitante)
  - **[006]:** Bloque de la solicitud retirada (garantizar que, al retirarla, el solicitante puede volver a pedir el mismo bloque en esa fecha)
  - **[007]:** Retiro desde la tabla con htmx (confirmar que el botón de la interfaz, que envía el retiro con htmx, recibe solo la tabla actualizada con su aviso)
- **AC5: Consulta de mis solicitudes pasadas:** Debo poder consultar mis solicitudes pasadas.
  - **[001]:** Consulta de las solicitudes pasadas en la pestaña Anteriores (confirmar el flujo principal en que el solicitante llega desde su historial a sus solicitudes de días anteriores, con su fecha, sus bloques y su estado)
  - **[002]:** Solicitudes de ayer, de hoy y de mañana (verificar el límite entre pasadas y próximas en la hora de Chile: cada solicitud aparece en una sola pestaña y ninguna se pierde)
  - **[003]:** Solicitudes pasadas en cualquier estado (garantizar que el historial conserva las pasadas rechazadas, retiradas, canceladas, confirmadas y no confirmadas, con su estado y la marca de inasistencia cuando corresponde)

---

## Casos de Prueba

### [AC1-001]
> **Firma Implementación:** `test_ac1_001_listado_con_fecha_bloques_y_estado`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Un área activa y un solicitante de esa área, con la sesión iniciada en un cliente HTTP.
    - Los bloques de la jornada de 08:10 a 09:40 y de 09:40 a 11:10.
    - La solicitud A, en revisión, para el lunes 2027-04-05 con los dos bloques.
    - La solicitud B, en revisión, para el martes 2027-04-06 con el bloque de 08:10 a 09:40.
    - Parámetros del sistema con valores por defecto (`Parametros.cargar()`).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/solicitar/mis-solicitudes/`
    - y leer las filas del historial.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - El historial tiene una fila por cada solicitud: `#A` y `#B`.
    - La fila `#A` muestra la fecha `"Lunes 05/04/2027"`
    - y los dos bloques, `08:10 – 09:40` y `09:40 – 11:10`.
    - La fila `#B` muestra la fecha `"Martes 06/04/2027"`
    - y solo el bloque `08:10 – 09:40`.
    - Las dos filas dicen `"En revisión por la Oficina"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, el usuario y el área de prueba.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Baja
7. **Observación QA (Comentario):**
    - Defecto real desde `da01bef` hasta hoy (`485e6c5`): una carga de Próximas hace 15 consultas y repite cuatro, además del `COUNT` de AC1-005: la sanción vigente, las reservas por confirmar y dos veces `Parametros`. En Anteriores solo se repite la sanción. La primera repetición es de `da01bef`; las otras llegaron con `2205b5c`, `e3aaafc` y `ca92549`.
    - Causa: cada parte de la página consulta por su cuenta. `user.sancion_vigente` se lee en `_aviso_sancion.html` (línea 6) y en `mis_solicitudes.html` (línea 13); `user.solicitudes.por_confirmar`, en `_aviso_confirmar.html` (línea 6) y en `_tabla_historial.html` (línea 31), y cada llamada lee `Parametros` (`src/solicitudes/models.py`); y `_contexto_historial` (`src/solicitudes/views.py`, línea 193) vuelve a llamar a `Parametros.cargar()`.
    - Corrección: leer la sanción, las reservas por confirmar y `Parametros` una vez por petición y pasarlos a las plantillas. No hace falta guardarlos entre peticiones: `sancion_vigente` evita la caché a propósito, para que una sanción levantada deje de contar en la página siguiente.
    - Impacto: solo de rendimiento. Próximas baja de 15 a 11 consultas, y a 10 con la corrección de AC1-005. Lo que se muestra no cambia.
8. **Etiquetas:**
    - consultas_db:sum_20
    - consultas_lectura:sum_30
    - memoria_peak_mb:sum_80
    - memoria_final_mb:sum_80

#### Notas:
> Flujo principal del criterio. La solicitud A tiene dos bloques para detectar una fila que muestre solo el primero. El reloj se fija para que las fechas sean siempre futuras y de lunes a viernes. Los nombres de los estados son los de docs/uso.md (Mis solicitudes): el criterio pide el estado, no su texto.
>
> Ajuste de salud: La acción bajo prueba es cargar Mis solicitudes, una página que incluye código de otras historias. Desde el objetivo de cada métrica, vienen `consultas_db` +1 de los +5 (`e3aaafc`), `consultas_lectura` +1 de los +4 (`e3aaafc`), `memoria_peak_mb` +55,6 de los +71,3 KB (`e3aaafc`, `8849f74` y `ca92549`) y `memoria_final_mb` +54,3 de los +68,6 KB (`e3aaafc`, `8849f74` y `ca92549`), que no son de US-09 (`e3aaafc`, el aviso por confirmar de US-03, que lee `Parametros`; `8849f74`, el check-out de US-15; `ca92549`, la disputa y el corte de US-06). Las lecturas repetidas no se descuentan, porque son evitables (Observación QA de AC1-001). Tampoco los 13 KB y la escritura que costaba crear la fila de `Parametros`, que ahora va en el Setup. Las etiquetas `consultas_db:sum_20`, `consultas_lectura:sum_30`, `memoria_peak_mb:sum_80` y `memoria_final_mb:sum_80` descuentan esa parte, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste.

### [AC1-002]
> **Firma Implementación:** `test_ac1_002_solicitudes_de_otros_solicitantes`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Un área activa y dos solicitantes de esa área, Ana y Beto; Ana con la sesión iniciada en un cliente HTTP.
    - El bloque de la jornada de 08:10 a 09:40.
    - La solicitud A de Ana, en revisión, para el lunes 2027-04-05.
    - La solicitud E de Ana, aceptada y confirmada, del martes 2027-03-02.
    - La solicitud C de Beto, en revisión, para el martes 2027-04-06.
    - La solicitud D de Beto, aceptada y confirmada, del lunes 2027-03-01.
    - Parámetros del sistema con valores por defecto (`Parametros.cargar()`).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Ana, realizar `GET` a `/solicitar/mis-solicitudes/?vista=proximas`
    - y `GET` a `/solicitar/mis-solicitudes/?vista=anteriores`.
    - Leer las filas de las dos pestañas.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Las dos respuestas retornan código HTTP `200 OK`.
    - Próximas muestra la fila `#A`
    - y Anteriores, la fila `#E`.
    - Ninguna de las dos pestañas muestra las filas `#C` ni `#D`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - memoria_peak_mb:sum_70
    - memoria_final_mb:sum_70
    - consultas_db:sum_30
    - consultas_lectura:sum_30

#### Notas:
> «Mis solicitudes» se lee como «solo las mías». Las filas de Ana en cada pestaña son el control: sin ellas, el caso pasaría también con un historial vacío.
>
> Ajuste de salud: La acción bajo prueba es cargar Mis solicitudes, una página que incluye código de otras historias. Desde el objetivo de cada métrica, vienen `consultas_db` +2 de los +7 (`e3aaafc`), `consultas_lectura` +2 de los +6 (`e3aaafc`), `memoria_peak_mb` +57,8 de los +81,5 KB (`e3aaafc`, `8849f74` y `ca92549`) y `memoria_final_mb` +55,6 de los +78 KB (`e3aaafc`, `8849f74` y `ca92549`), que no son de US-09 (`e3aaafc`, el aviso por confirmar de US-03, que lee `Parametros`; `8849f74`, el check-out de US-15; `ca92549`, la disputa y el corte de US-06). Las lecturas repetidas no se descuentan, porque son evitables (Observación QA de AC1-001). Tampoco los 13 KB y la escritura que costaba crear la fila de `Parametros`, que ahora va en el Setup. Las etiquetas `memoria_peak_mb:sum_70`, `memoria_final_mb:sum_70`, `consultas_db:sum_30` y `consultas_lectura:sum_30` descuentan esa parte, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste.

### [AC1-003]
> **Firma Implementación:** `test_ac1_003_solicitudes_de_todas_las_areas`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Dos áreas activas, X e Y, y un solicitante de las dos, con la sesión iniciada en un cliente HTTP.
    - El bloque de la jornada de 08:10 a 09:40.
    - La solicitud A, en revisión, del área X para el lunes 2027-04-05.
    - La solicitud B, en revisión, del área Y para el martes 2027-04-06.
    - El solicitante elige el área X al empezar una solicitud nueva.
    - Parámetros del sistema con valores por defecto (`Parametros.cargar()`).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/solicitar/mis-solicitudes/`
    - y leer las filas del historial.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - El historial muestra la fila `#A`
    - y la fila `#B`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, el usuario y las áreas de prueba.
    - ===================
8. **Etiquetas:**
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_90
    - consultas_db:sum_20
    - consultas_lectura:sum_30

#### Notas:
> El criterio dice «mis solicitudes», sin restringirlas a un área. Elegir el área X antes de abrir el historial deja en la sesión un área elegida: si el historial filtrara por ella, se perdería la fila `#B`.
>
> Ajuste de salud: La acción bajo prueba es cargar Mis solicitudes, una página que incluye código de otras historias. Desde el objetivo de cada métrica, vienen `consultas_db` +1 de los +5 (`e3aaafc`), `consultas_lectura` +1 de los +4 (`e3aaafc`), `memoria_peak_mb` +57,8 de los +74,1 KB (`e3aaafc`, `8849f74` y `ca92549`) y `memoria_final_mb` +55,8 de los +70,8 KB (`e3aaafc`, `8849f74` y `ca92549`), que no son de US-09 (`e3aaafc`, el aviso por confirmar de US-03, que lee `Parametros`; `8849f74`, el check-out de US-15; `ca92549`, la disputa y el corte de US-06). Las lecturas repetidas no se descuentan, porque son evitables (Observación QA de AC1-001). Tampoco los 13 KB y la escritura que costaba crear la fila de `Parametros`, que ahora va en el Setup. Las etiquetas `memoria_peak_mb:sum_90`, `memoria_final_mb:sum_90`, `consultas_db:sum_20` y `consultas_lectura:sum_30` descuentan esa parte, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste.

### [AC1-004]
> **Firma Implementación:** `test_ac1_004_estado_actual_de_cada_solicitud`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Un área activa y un solicitante de esa área, con la sesión iniciada en un cliente HTTP.
    - El bloque de la jornada de 08:10 a 09:40.
    - Solicitudes próximas del solicitante, una por estado:
    - `A` en revisión, para el lunes 2027-04-05;
    - `B` aceptada sin confirmar, para el martes 2027-04-06;
    - `C` aceptada con el recordatorio de confirmación enviado, para el viernes 2027-03-12;
    - `D` aceptada y confirmada, para el miércoles 2027-04-07;
    - `E` rechazada, para el jueves 2027-04-08;
    - `F` aceptada y cancelada por el solicitante el 2027-03-10, para el viernes 2027-04-09;
    - `G` retirada por el solicitante, para el lunes 2027-04-12.
    - Parámetros del sistema con valores por defecto (`Parametros.cargar()`).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/solicitar/mis-solicitudes/`
    - y leer las filas del historial.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - La fila `#A` dice `"En revisión por la Oficina"`.
    - La fila `#B` dice `"Aceptada"`.
    - La fila `#C` dice `"Pendiente de confirmación"`.
    - La fila `#D` dice `"Confirmada"`.
    - La fila `#E` dice `"Rechazada"`.
    - La fila `#F` dice `"Cancelada"`.
    - La fila `#G` dice `"Retirada"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, el usuario y el área de prueba.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_20
    - consultas_lectura:sum_30
    - memoria_peak_mb:sum_80
    - memoria_final_mb:sum_80

#### Notas:
> «Estado actual» se lee como el estado vigente de cada solicitud, con el nombre de docs/uso.md (Mis solicitudes). `C` está dentro del plazo de confirmación (dos días hábiles), porque el recordatorio solo se envía en ese plazo. `F` se cancela antes de la semana de la reserva, para que no cuente como inasistencia; las pasadas y la inasistencia se prueban en AC5-003.
>
> Ajuste de salud: La acción bajo prueba es cargar Mis solicitudes, una página que incluye código de otras historias. Desde el objetivo de cada métrica, vienen `consultas_db` +1 de los +5 (`e3aaafc`), `consultas_lectura` +1 de los +4 (`e3aaafc`), `memoria_peak_mb` +66,2 de los +83,9 KB (`e3aaafc`, `8849f74` y `ca92549`) y `memoria_final_mb` +65,1 de los +82,1 KB (`e3aaafc`, `8849f74` y `ca92549`), que no son de US-09 (`e3aaafc`, el aviso por confirmar de US-03, que lee `Parametros`; `8849f74`, el check-out de US-15; `ca92549`, la disputa y el corte de US-06). Las lecturas repetidas no se descuentan, porque son evitables (Observación QA de AC1-001). Tampoco los 13 KB y la escritura que costaba crear la fila de `Parametros`, que ahora va en el Setup. Las etiquetas `consultas_db:sum_20`, `consultas_lectura:sum_30`, `memoria_peak_mb:sum_80` y `memoria_final_mb:sum_80` descuentan esa parte, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste.

### [AC1-005]
> **Firma Implementación:** `test_ac1_005_historial_de_varias_paginas`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Un área activa y un solicitante de esa área, con la sesión iniciada en un cliente HTTP.
    - El bloque de la jornada de 08:10 a 09:40.
    - 21 solicitudes en revisión del solicitante, una por día hábil desde el lunes 2027-04-05.
    - Parámetros del sistema con valores por defecto (`Parametros.cargar()`).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a la primera página del historial
    - y `GET` a la segunda página.
    - Leer los números de solicitud de las filas de las dos páginas.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Las dos respuestas retornan código HTTP `200 OK`.
    - La primera página ofrece el enlace `"Siguiente"`.
    - Entre las dos páginas aparecen las 21 solicitudes.
    - Ninguna solicitud aparece en las dos páginas.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, el usuario y el área de prueba.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Baja
7. **Observación QA (Comentario):**
    - Defecto real desde `78208b6` hasta hoy (`485e6c5`): cada carga de Mis solicitudes, con htmx o sin él, ejecuta dos veces el mismo `SELECT COUNT(*)` de la pestaña abierta. Este caso, que carga dos páginas, hace 31 consultas, y 2 de las repetidas son ese `COUNT`.
    - Causa: `_contexto_historial` (`src/solicitudes/views.py`) arma un `Paginator` que cuenta la pestaña abierta para validar la página, y `proximas.count()` y `anteriores.count()` la vuelven a contar con el mismo filtro para el número de cada pestaña.
    - Corrección: tomar el total de la pestaña abierta de `pagina.paginator.count` y contar solo la otra. Próximas baja de 15 a 14 consultas, Anteriores de 12 a 11 (de 10 a 9 con la pestaña vacía) y este caso de 31 a 29.
    - Impacto: solo de rendimiento, una consulta de más en cada carga del historial, incluidas la que sigue a un retiro y las de htmx. Lo que se muestra no cambia.
8. **Etiquetas:**
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_90
    - consultas_db:sum_20
    - consultas_lectura:sum_30

#### Notas:
> docs/uso.md dice que el historial muestra 20 solicitudes por página. El oráculo no depende de ese número: pide que entre las páginas estén todas, una vez cada una. 21 es el menor número que obliga a una segunda página.
>
> Ajuste de salud: La acción bajo prueba es cargar Mis solicitudes, una página que incluye código de otras historias. Desde el objetivo de cada métrica, vienen `consultas_db` +2 de los +9 (`e3aaafc`), `consultas_lectura` +2 de los +8 (`e3aaafc`), `memoria_peak_mb` +103 de los +121,1 KB (`e3aaafc`, `8849f74` y `ca92549`) y `memoria_final_mb` +100,6 de los +115,7 KB (`e3aaafc`, `8849f74` y `ca92549`), que no son de US-09 (`e3aaafc`, el aviso por confirmar de US-03, que lee `Parametros`; `8849f74`, el check-out de US-15; `ca92549`, la disputa y el corte de US-06). Las lecturas repetidas no se descuentan, porque son evitables (Observación QA de AC1-001). Tampoco los 13 KB y la escritura que costaba crear la fila de `Parametros`, que ahora va en el Setup. Las etiquetas `memoria_peak_mb:sum_90`, `memoria_final_mb:sum_90`, `consultas_db:sum_20` y `consultas_lectura:sum_30` descuentan esa parte, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste.

### [AC1-006]
> **Firma Implementación:** `test_ac1_006_pestana_o_pagina_manipuladas`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Un área activa y un solicitante de esa área, con la sesión iniciada en un cliente HTTP.
    - El bloque de la jornada de 08:10 a 09:40.
    - La solicitud A, en revisión, para el lunes 2027-04-05.
    - Parámetros del sistema con valores por defecto (`Parametros.cargar()`).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` al historial con `vista=xyz`,
    - con `pagina=abc`,
    - con `pagina=9999`
    - y con `pagina=-1`.
    - Leer las filas de cada respuesta.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Las cuatro respuestas retornan código HTTP `200 OK`.
    - Las cuatro muestran la fila `#A`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar la solicitud, el usuario y el área de prueba.
    - ===================
8. **Etiquetas:**
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_90
    - consultas_db:sum_20
    - consultas_lectura:sum_30

#### Notas:
> La pestaña y la página van en la dirección y se pueden editar a mano. docs/diagramas.md dice que una pestaña desconocida cae en Próximas y una página inválida o fuera de rango, en la primera o la última: con una sola solicitud, todas muestran `#A`.
>
> Ajuste de salud: La acción bajo prueba es cargar Mis solicitudes, una página que incluye código de otras historias. Desde el objetivo de cada métrica, vienen `consultas_db` +4 de los +17 (`e3aaafc`), `consultas_lectura` +4 de los +16 (`e3aaafc`), `memoria_peak_mb` +142,8 de los +165,1 KB (`e3aaafc`, `8849f74` y `ca92549`) y `memoria_final_mb` +137,9 de los +159,2 KB (`e3aaafc`, `8849f74` y `ca92549`), que no son de US-09 (`e3aaafc`, el aviso por confirmar de US-03, que lee `Parametros`; `8849f74`, el check-out de US-15; `ca92549`, la disputa y el corte de US-06). Las lecturas repetidas no se descuentan, porque son evitables (Observación QA de AC1-001). Tampoco los 13 KB y la escritura que costaba crear la fila de `Parametros`, que ahora va en el Setup. Las etiquetas `memoria_peak_mb:sum_90`, `memoria_final_mb:sum_90`, `consultas_db:sum_20` y `consultas_lectura:sum_30` descuentan esa parte, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste.

### [AC1-007]
> **Firma Implementación:** `test_ac1_007_carga_historiales_mientras_otros_ingresan`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Parámetros del sistema con valores por defecto (`Parametros.cargar()`).
    - Un área activa y 12 solicitantes de esa área, cada uno con la sesión iniciada en un cliente HTTP del servidor simulado.
    - 10 solicitudes por solicitante, 120 en total, una por día hábil desde el lunes 2027-04-05: cinco en revisión y cinco rechazadas.
    - Otros 4 solicitantes (`ingreso1@uach.cl` a `ingreso4@uach.cl`, clave `"ClaveValida123"`), cuya contraseña se calcula como en producción (`clave_de_produccion`).
    - Un cliente HTTP del servidor simulado, sin sesión, para cada uno de los 4.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar juntos los 4 `POST` a `/solicitante/entrar/` y, detrás de ellos, los 12 `GET` a `/solicitar/mis-solicitudes/`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Los 12 historiales retornan `200 OK`; ninguno falla ni responde `500`.
    - Cada historial tiene exactamente las 10 solicitudes de su dueño.
    - Cada fila muestra la fecha, el bloque y el estado de esa solicitud.
    - Los 4 ingresos retornan `204 No Content` y cada uno abre la sesión de su propia persona.
    - Cada petición termina en menos de `5` segundos, contando la espera.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de los 16 clientes HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_30
    - consultas_lectura:sum_30
    - memoria_peak_mb:sum_80
    - memoria_final_mb:sum_90

#### Notas:
> Es el caso de carga mixta: personas que hacen cosas distintas a la vez. En producción cada ingreso ocupa el procesador cerca de medio segundo por el cálculo de la contraseña. Cuatro ingresos ocupan los cuatro hilos del servidor, y quienes consultan su historial esperan detrás. Son solo 4 porque ese cálculo también alarga la prueba.
>
> El máximo de `5` segundos lo fija ADR-G-40; ningún criterio lo pide.
>
> Usa el servidor simulado de `src/oev/tests/servidor_simulado.py`, que imita el servidor propio (una CPU y cuatro hilos) sin conectarse a él. Requiere PostgreSQL: con SQLite el caso se salta. Sirve para encontrar errores bajo carga, no para decir cuántas personas aguanta el servidor real.
>
> Ajuste de salud: La acción bajo prueba es cargar Mis solicitudes, una página que incluye código de otras historias. Desde el objetivo de cada métrica, vienen `consultas_db` y `consultas_lectura` +12 de los +44 (`e3aaafc`), `memoria_peak_mb` +488,6 de los +597,6 KB (`ca92549`) y `memoria_final_mb` +471,9 de los +531,3 KB (`ca92549`), que no son de US-09 (`e3aaafc`, el aviso por confirmar de US-03, que lee `Parametros`; `ca92549`, la disputa y el corte de US-06). Las lecturas repetidas no se descuentan, porque son evitables (Observación QA de AC1-001). Las etiquetas `consultas_db:sum_30`, `consultas_lectura:sum_30`, `memoria_peak_mb:sum_80` y `memoria_final_mb:sum_90` descuentan esa parte, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste.

### [AC2-001]
> **Firma Implementación:** `test_ac2_001_motivo_de_la_solicitud_rechazada`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Un área activa, un solicitante de esa área y un validador, cada uno con la sesión iniciada en su cliente HTTP.
    - El bloque de la jornada de 08:10 a 09:40.
    - La solicitud A del solicitante, en revisión, para el lunes 2027-04-05.
    - El validador rechaza la solicitud A desde su panel con el motivo `"La sala estará en mantención ese día."`
    - Parámetros del sistema con valores por defecto (`Parametros.cargar()`).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como el solicitante, realizar `GET` a `/solicitar/mis-solicitudes/`
    - y leer la fila `#A`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - La fila `#A` dice `"Rechazada"`
    - y muestra el motivo `"La sala estará en mantención ese día."`
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión de los dos clientes HTTP.
    - Restaurar el reloj.
    - Eliminar la solicitud, los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_20
    - consultas_lectura:sum_30
    - memoria_peak_mb:sum_70
    - memoria_final_mb:sum_70

#### Notas:
> El rechazo se hace por el panel del validador, la vía del sistema, para que el motivo sea «el que dejó el validador» y no uno escrito directo en la base. Que el rechazo exija el motivo es de US-07 AC4; aquí se prueba solo que el historial lo muestra.
>
> Ajuste de salud: La acción bajo prueba es cargar Mis solicitudes, una página que incluye código de otras historias. Desde el objetivo de cada métrica, vienen `consultas_db` +1 de los +5 (`e3aaafc`), `consultas_lectura` +1 de los +4 (`e3aaafc`), `memoria_peak_mb` +59,1 de los +80 KB (`e3aaafc`, `8849f74` y `ca92549`) y `memoria_final_mb` +57,6 de los +77,3 KB (`e3aaafc`, `8849f74` y `ca92549`), que no son de US-09 (`e3aaafc`, el aviso por confirmar de US-03, que lee `Parametros`; `8849f74`, el check-out de US-15; `ca92549`, la disputa y el corte de US-06). Las lecturas repetidas no se descuentan, porque son evitables (Observación QA de AC1-001). Tampoco los 13 KB y la escritura que costaba crear la fila de `Parametros`, que ahora va en el Setup. Las etiquetas `consultas_db:sum_20`, `consultas_lectura:sum_30`, `memoria_peak_mb:sum_70` y `memoria_final_mb:sum_70` descuentan esa parte, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste.

### [AC2-002]
> **Firma Implementación:** `test_ac2_002_motivo_solo_en_su_solicitud`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Un área activa y un solicitante de esa área, con la sesión iniciada en un cliente HTTP.
    - El bloque de la jornada de 08:10 a 09:40.
    - La solicitud A, rechazada con el motivo `"Motivo de A: la sala está ocupada."`, para el lunes 2027-04-05.
    - La solicitud B, rechazada con el motivo `"Motivo de B: falta equipamiento."`, para el martes 2027-04-06.
    - La solicitud C, aceptada, para el miércoles 2027-04-07.
    - La solicitud D, en revisión, para el jueves 2027-04-08.
    - Parámetros del sistema con valores por defecto (`Parametros.cargar()`).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/solicitar/mis-solicitudes/`
    - y leer las filas del historial.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - La fila `#A` muestra el motivo de A
    - y no el de B.
    - La fila `#B` muestra el motivo de B
    - y no el de A.
    - Las filas `#C` y `#D` no muestran ninguno de los dos motivos.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, el usuario y el área de prueba.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_20
    - consultas_lectura:sum_30
    - memoria_peak_mb:sum_80
    - memoria_final_mb:sum_80

#### Notas:
> Dos rechazadas con motivos distintos detectan un motivo repetido en todas las filas o tomado de otra solicitud.
>
> Ajuste de salud: La acción bajo prueba es cargar Mis solicitudes, una página que incluye código de otras historias. Desde el objetivo de cada métrica, vienen `consultas_db` +1 de los +5 (`e3aaafc`), `consultas_lectura` +1 de los +4 (`e3aaafc`), `memoria_peak_mb` +61,1 de los +76,9 KB (`e3aaafc`, `8849f74` y `ca92549`) y `memoria_final_mb` +59,8 de los +74,6 KB (`e3aaafc`, `8849f74` y `ca92549`), que no son de US-09 (`e3aaafc`, el aviso por confirmar de US-03, que lee `Parametros`; `8849f74`, el check-out de US-15; `ca92549`, la disputa y el corte de US-06). Las lecturas repetidas no se descuentan, porque son evitables (Observación QA de AC1-001). Tampoco los 13 KB y la escritura que costaba crear la fila de `Parametros`, que ahora va en el Setup. Las etiquetas `consultas_db:sum_20`, `consultas_lectura:sum_30`, `memoria_peak_mb:sum_80` y `memoria_final_mb:sum_80` descuentan esa parte, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste.

### [AC2-003]
> **Firma Implementación:** `test_ac2_003_motivo_con_html_o_javascript`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Un área activa y un solicitante de esa área, con la sesión iniciada en un cliente HTTP.
    - El bloque de la jornada de 08:10 a 09:40.
    - La solicitud A, rechazada con el motivo `<script>alert("x")</script> <b>Sala ocupada</b> & cerrada`, para el lunes 2027-04-05.
    - Parámetros del sistema con valores por defecto (`Parametros.cargar()`).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/solicitar/mis-solicitudes/`
    - y leer la fila `#A`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - El HTML de la respuesta no contiene la etiqueta `<script>alert("x")</script>` sin escapar
    - ni la etiqueta `<b>Sala ocupada</b>`.
    - El texto visible de la fila `#A` contiene el motivo tal como se escribió.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar la solicitud, el usuario y el área de prueba.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_20
    - consultas_lectura:sum_30
    - memoria_peak_mb:sum_80
    - memoria_final_mb:sum_80

#### Notas:
> El motivo lo escribe otra persona y se muestra en la página del solicitante: es texto libre de un tercero. La última aserción confirma que el motivo se muestra; sin ella, el caso pasaría también si el motivo no apareciera.
>
> Ajuste de salud: La acción bajo prueba es cargar Mis solicitudes, una página que incluye código de otras historias. Desde el objetivo de cada métrica, vienen `consultas_db` +1 de los +5 (`e3aaafc`), `consultas_lectura` +1 de los +4 (`e3aaafc`), `memoria_peak_mb` +59,9 de los +73,3 KB (`e3aaafc`, `8849f74` y `ca92549`) y `memoria_final_mb` +58,4 de los +69,8 KB (`e3aaafc`, `8849f74` y `ca92549`), que no son de US-09 (`e3aaafc`, el aviso por confirmar de US-03, que lee `Parametros`; `8849f74`, el check-out de US-15; `ca92549`, la disputa y el corte de US-06). Las lecturas repetidas no se descuentan, porque son evitables (Observación QA de AC1-001). Tampoco los 13 KB y la escritura que costaba crear la fila de `Parametros`, que ahora va en el Setup. Las etiquetas `consultas_db:sum_20`, `consultas_lectura:sum_30`, `memoria_peak_mb:sum_80` y `memoria_final_mb:sum_80` descuentan esa parte, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste.

### [AC3-001]
> **Firma Implementación:** `test_ac3_001_retiro_de_solicitud_en_revision`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Un área activa y un solicitante de esa área, con la sesión iniciada en un cliente HTTP.
    - El bloque de la jornada de 08:10 a 09:40.
    - La solicitud A, en revisión, para el lunes 2027-04-05.
    - La solicitud B, en revisión, para el martes 2027-04-06.
    - Abrir `/solicitar/mis-solicitudes/` y tomar la dirección del botón `"Retirar"` de la fila `#A`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar `POST` a la dirección del botón `"Retirar"` de `#A` siguiendo la redirección
    - y leer las filas del historial al que vuelve.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Antes del retiro, la fila `#A` ofrecía el botón `"Retirar"`.
    - La respuesta final retorna código HTTP `200 OK`
    - con el aviso `"Retiraste la solicitud #A. Su horario queda libre."`.
    - La fila `#A` dice `"Retirada"`.
    - La fila `#B` sigue diciendo `"En revisión por la Oficina"`.
    - En la base de datos, la solicitud A sigue existiendo, con estado retirada,
    - y la solicitud B sigue en revisión.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, el usuario y el área de prueba.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_30
    - consultas_lectura:sum_30
    - memoria_final_mb:sum_80

#### Notas:
> «Cancelar» una solicitud en revisión es, en el sistema, **Retirar** (docs/uso.md); «Cancelar reserva» es otra acción, la de US-03, para las ya aceptadas. El recuadro de confirmación lo dibuja el navegador (ADR-G-13): el caso envía la petición que sale al confirmarlo. La solicitud B detecta un retiro que alcance a otras solicitudes del usuario.
>
> Ajuste de salud: La acción bajo prueba es cargar Mis solicitudes, una página que incluye código de otras historias. Desde el objetivo de cada métrica, vienen `consultas_db` y `consultas_lectura` +1 de los +4 (`e3aaafc`) y `memoria_final_mb` +26 de los +32,3 KB (`ca92549`), que no son de US-09 (`e3aaafc`, el aviso por confirmar de US-03, que lee `Parametros`; `ca92549`, la disputa y el corte de US-06). Las lecturas repetidas no se descuentan, porque son evitables (Observación QA de AC1-001). Las etiquetas `consultas_db:sum_30`, `consultas_lectura:sum_30` y `memoria_final_mb:sum_80` descuentan esa parte, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste.

### [AC3-002]
> **Firma Implementación:** `test_ac3_002_solicitud_ya_aceptada`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Un área activa, un solicitante de esa área y un validador, cada uno con la sesión iniciada en su cliente HTTP.
    - El bloque de la jornada de 08:10 a 09:40.
    - Las solicitudes A y B del solicitante, en revisión, para el lunes 2027-04-05 y el martes 2027-04-06.
    - Abrir `/solicitar/mis-solicitudes/` y tomar las direcciones de los botones `"Retirar"` de las filas `#A` y `#B`.
    - El validador acepta las solicitudes A y B desde su panel.
    - El solicitante confirma la asistencia a la reserva B.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar `POST` a la dirección de retiro de `#A` siguiendo la redirección
    - y `POST` a la de `#B`.
    - Leer las filas del historial de la última respuesta.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Las dos respuestas retornan código HTTP `200 OK`.
    - Cada respuesta trae el aviso `"No se pudo retirar la solicitud #N: ya no está en revisión."`, con su número.
    - La fila `#A` sigue diciendo `"Aceptada"`
    - y la fila `#B`, `"Confirmada"`.
    - Ninguna de las dos filas ofrece el botón `"Retirar"`.
    - En la base de datos, A sigue aceptada
    - y B sigue confirmada.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión de los dos clientes HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_30
    - consultas_lectura:sum_30
    - memoria_peak_mb:sum_70
    - memoria_final_mb:sum_80

#### Notas:
> Supuesto: «hasta que esté aceptada» se lee como el límite del retiro. Una aceptada, confirmada o no, ya no se retira; se cancela con «Cancelar reserva» (US-03), que tiene sus propias reglas. Las direcciones se toman con las solicitudes en revisión y se usan después de la aceptación: así se reproduce, en secuencia, el historial abierto antes de que decida el validador (ADR-G-12).
>
> Ajuste de salud: La acción bajo prueba es cargar Mis solicitudes, una página que incluye código de otras historias. Desde el objetivo de cada métrica, vienen `consultas_db` y `consultas_lectura` +2 de los +8 (`e3aaafc`), `memoria_peak_mb` +27,3 de los +36,7 KB (`ca92549`) y `memoria_final_mb` +48,5 de los +59,6 KB (`ca92549`), que no son de US-09 (`e3aaafc`, el aviso por confirmar de US-03, que lee `Parametros`; `ca92549`, la disputa y el corte de US-06). Las lecturas repetidas no se descuentan, porque son evitables (Observación QA de AC1-001). Las etiquetas `consultas_db:sum_30`, `consultas_lectura:sum_30`, `memoria_peak_mb:sum_70` y `memoria_final_mb:sum_80` descuentan esa parte, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste.

### [AC3-003]
> **Firma Implementación:** `test_ac3_003_solicitud_ya_rechazada_o_retirada`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Un área activa, un solicitante de esa área y un validador, cada uno con la sesión iniciada en su cliente HTTP.
    - El bloque de la jornada de 08:10 a 09:40.
    - Las solicitudes A y B del solicitante, en revisión, para el lunes 2027-04-05 y el martes 2027-04-06.
    - Abrir `/solicitar/mis-solicitudes/` y tomar las direcciones de los botones `"Retirar"` de las filas `#A` y `#B`.
    - El validador rechaza la solicitud A desde su panel con el motivo `"La sala está reservada para una actividad oficial."`
    - El solicitante retira la solicitud B.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar `POST` a la dirección de retiro de `#A` siguiendo la redirección
    - y otra vez `POST` a la de `#B`.
    - Leer las filas del historial de la última respuesta.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Las dos respuestas retornan código HTTP `200 OK`.
    - Cada respuesta trae el aviso `"No se pudo retirar la solicitud #N: ya no está en revisión."`, con su número.
    - La fila `#A` sigue diciendo `"Rechazada"`
    - con el motivo `"La sala está reservada para una actividad oficial."`.
    - La fila `#B` sigue diciendo `"Retirada"`.
    - En la base de datos, A sigue rechazada
    - y B sigue retirada.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión de los dos clientes HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_30
    - consultas_lectura:sum_30
    - memoria_peak_mb:sum_70
    - memoria_final_mb:sum_80

#### Notas:
> Supuesto: el criterio no dice qué pasa con una rechazada, que nunca llega a estar aceptada. Leído al pie de la letra, se podría retirar, pero entonces dejaría de decir «Rechazada» y de mostrar su motivo, contra AC2. Se elige la lectura que no contradice AC2: el retiro vale solo mientras la solicitud está en revisión, como dice docs/uso.md.
>
> Ajuste de salud: La acción bajo prueba es cargar Mis solicitudes, una página que incluye código de otras historias. Desde el objetivo de cada métrica, vienen `consultas_db` y `consultas_lectura` +2 de los +8 (`e3aaafc`), `memoria_peak_mb` +29,6 de los +40,9 KB (`ca92549`) y `memoria_final_mb` +50,4 de los +61,6 KB (`ca92549`), que no son de US-09 (`e3aaafc`, el aviso por confirmar de US-03, que lee `Parametros`; `ca92549`, la disputa y el corte de US-06). Las lecturas repetidas no se descuentan, porque son evitables (Observación QA de AC1-001). Las etiquetas `consultas_db:sum_30`, `consultas_lectura:sum_30`, `memoria_peak_mb:sum_70` y `memoria_final_mb:sum_80` descuentan esa parte, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste.

### [AC3-004]
> **Firma Implementación:** `test_ac3_004_solicitud_ajena_inexistente_o_sin_sesion`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Un área activa y dos solicitantes de esa área, Ana y Beto; Beto con la sesión iniciada en un cliente HTTP.
    - Un segundo cliente HTTP sin sesión.
    - El bloque de la jornada de 08:10 a 09:40.
    - La solicitud A de Ana, en revisión, para el lunes 2027-04-05.
    - Un número de solicitud que no existe.
    - Parámetros del sistema con valores por defecto (`Parametros.cargar()`).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Beto, enviar `POST` al retiro de la solicitud A siguiendo la redirección.
    - Como Beto, enviar `POST` al retiro de la solicitud inexistente siguiendo la redirección.
    - Sin sesión, enviar `POST` al retiro de la solicitud A.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Las dos respuestas de Beto retornan el mismo código HTTP,
    - que no es un error del servidor.
    - Las dos traen el mismo aviso, salvo el número de la solicitud.
    - La respuesta sin sesión redirige (`302 Found`) a `/solicitante/entrar/`.
    - En la base de datos, la solicitud A sigue en revisión.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión de los dos clientes HTTP.
    - Restaurar el reloj.
    - Eliminar la solicitud, los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_40
    - consultas_lectura:sum_50
    - memoria_peak_mb:sum_70
    - memoria_final_mb:sum_80

#### Notas:
> «Propia» es la condición del criterio. El número de una solicitud se puede adivinar: si la respuesta a una ajena fuera distinta de la de una inexistente, se sabría qué números existen.
>
> Ajuste de salud: La acción bajo prueba es cargar Mis solicitudes, una página que incluye código de otras historias. Desde el objetivo de cada métrica, vienen `consultas_db` +2 de los +5 (`e3aaafc`), `consultas_lectura` +2 de los +4 (`e3aaafc`), `memoria_peak_mb` +34,6 de los +47,1 KB (`e3aaafc` y `ca92549`) y `memoria_final_mb` +58,5 de los +70,6 KB (`e3aaafc` y `ca92549`), que no son de US-09 (`e3aaafc`, el aviso por confirmar de US-03, que lee `Parametros`; `ca92549`, la disputa y el corte de US-06). Las lecturas repetidas no se descuentan, porque son evitables (Observación QA de AC1-001). Tampoco los 13 KB y la escritura que costaba crear la fila de `Parametros`, que ahora va en el Setup. Las etiquetas `consultas_db:sum_40`, `consultas_lectura:sum_50`, `memoria_peak_mb:sum_70` y `memoria_final_mb:sum_80` descuentan esa parte, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste.

### [AC3-005]
> **Firma Implementación:** `test_ac3_005_retiro_por_get_o_sin_csrf`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Un área activa y un solicitante de esa área.
    - Un cliente HTTP que exige el token CSRF, con la sesión del solicitante iniciada.
    - El bloque de la jornada de 08:10 a 09:40.
    - La solicitud A, en revisión, para el lunes 2027-04-05.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a la dirección de retiro de la solicitud A.
    - Enviar `POST` a la dirección de retiro de la solicitud A sin el token CSRF.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta al `POST` sin token retorna código HTTP `403 Forbidden`.
    - En la base de datos, la solicitud A sigue en revisión.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar la solicitud, el usuario y el área de prueba.
    - ===================

#### Notas:
> Retirar cambia datos: no debe bastar con abrir un enlace (`GET`) ni con un formulario de otro sitio sin el token. El código de la respuesta al `GET` no se fija, porque el criterio no lo dice; basta con que no retire.

### [AC3-006]
> **Firma Implementación:** `test_ac3_006_bloque_de_la_solicitud_retirada`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Un área activa y un solicitante de esa área, con la sesión iniciada en un cliente HTTP.
    - Los bloques de la jornada de 08:10 a 09:40 y de 09:40 a 11:10.
    - La solicitud A, en revisión, para el lunes 2027-04-05 con el bloque de 08:10 a 09:40.
    - Abrir los bloques del lunes 2027-04-05 en el paso 1 (`/solicitar/bloques/?fecha=2027-04-05&paso=1`).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar `POST` al retiro de la solicitud A.
    - Abrir otra vez los bloques del lunes 2027-04-05 en el paso 1 (`/solicitar/bloques/?fecha=2027-04-05&paso=1`).
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Antes del retiro, el bloque de 08:10 a 09:40 no aparecía como `"Disponible"`
    - y no se podía marcar.
    - Después del retiro, el bloque de 08:10 a 09:40 aparece como `"Disponible"`
    - y se puede marcar.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar la solicitud, el usuario y el área de prueba.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_90
    - consultas_lectura:sum_90

#### Notas:
> Cancelar una solicitud es dejar de pedir su horario: docs/uso.md dice que al retirarla «su horario queda libre». La primera lectura del paso 1 es el control: prueba que el bloque estaba retenido por la solicitud. El segundo bloque de la jornada mantiene el día seleccionable aunque el de 08:10 esté pedido.
>
> Ajuste de salud: El caso abre los bloques del día de US-02 para comprobar que el bloque quedó libre. Desde el objetivo de cada métrica, de los bloques por área de US-05 (`7770bef`) y de las marcas de tope de US-04 (`758fc2d`) vienen `consultas_db` y `consultas_lectura` +2 de los +2 (`7770bef` y `758fc2d`), que no son de US-09. Las etiquetas `consultas_db:sum_90` y `consultas_lectura:sum_90` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.

### [AC3-007]
> **Firma Implementación:** `test_ac3_007_retiro_desde_la_tabla_con_htmx`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Un área activa y un solicitante de esa área, con la sesión iniciada en un cliente HTTP.
    - El bloque de la jornada de 08:10 a 09:40.
    - La solicitud A, en revisión, para el lunes 2027-04-05.
    - La solicitud B, en revisión, para el martes 2027-04-06.
    - Abrir `/solicitar/mis-solicitudes/` y tomar la dirección del botón `"Retirar"` de la fila `#A`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar `POST` a la dirección del botón `"Retirar"` de `#A` con la cabecera `HX-Request: true`
    - y leer las filas de la tabla que responde.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`
    - con la tabla del historial y sin la página entera.
    - Trae el aviso `"Retiraste la solicitud #A. Su horario queda libre."`.
    - La fila `#A` dice `"Retirada"`
    - y la fila `#B` sigue diciendo `"En revisión por la Oficina"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, el usuario y el área de prueba.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_50
    - consultas_lectura:sum_50
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_90

#### Notas:
> AC3-001 prueba el mismo retiro sin htmx, que redirige al historial. El botón de la interfaz lo envía con htmx, que recibe la tabla con el aviso y la reemplaza en la página.
>
> Ajuste de salud: La acción bajo prueba es cargar Mis solicitudes, una página que incluye código de otras historias. Desde el objetivo de cada métrica, vienen `consultas_db` y `consultas_lectura` +1 de los +2 (`e3aaafc`), `memoria_peak_mb` +28,5 de los +32,4 KB (`ca92549`) y `memoria_final_mb` +26,4 de los +27,1 KB (`ca92549`), que no son de US-09 (`e3aaafc`, el aviso por confirmar de US-03, que lee `Parametros`; `ca92549`, la disputa y el corte de US-06). Las lecturas repetidas no se descuentan, porque son evitables (Observación QA de AC1-001). Las etiquetas `consultas_db:sum_50`, `consultas_lectura:sum_50`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90` descuentan esa parte, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste.

### [AC5-001]
> **Firma Implementación:** `test_ac5_001_solicitudes_pasadas_en_anteriores`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Un área activa y un solicitante de esa área, con la sesión iniciada en un cliente HTTP.
    - Los bloques de la jornada de 08:10 a 09:40 y de 09:40 a 11:10.
    - La solicitud A, aceptada y confirmada, del lunes 2027-03-01 con los dos bloques.
    - La solicitud B, rechazada, del lunes 2027-02-15 con el bloque de 08:10 a 09:40.
    - La solicitud C, en revisión, para el lunes 2027-04-05.
    - Parámetros del sistema con valores por defecto (`Parametros.cargar()`).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/solicitar/mis-solicitudes/`
    - y tomar el enlace de la pestaña `"Anteriores"`.
    - Realizar `GET` a la dirección de ese enlace
    - y leer las filas.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El historial ofrece la pestaña `"Anteriores"`.
    - La respuesta de Anteriores retorna código HTTP `200 OK`.
    - Muestra las filas `#A` y `#B`
    - y no la fila `#C`.
    - La fila `#A` muestra la fecha `"Lunes 01/03/2027"`,
    - los dos bloques, `08:10 – 09:40` y `09:40 – 11:10`,
    - y el estado `"Confirmada"`.
    - La fila `#B` muestra la fecha `"Lunes 15/02/2027"`,
    - el bloque `08:10 – 09:40`
    - y el estado `"Rechazada"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, el usuario y el área de prueba.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_30
    - consultas_lectura:sum_30
    - memoria_peak_mb:sum_80
    - memoria_final_mb:sum_80

#### Notas:
> «Poder consultar» se prueba llegando desde el historial, por el enlace de la pestaña, y no escribiendo la dirección. Una reserva confirmada sin check-out se muestra como «Confirmada»: cómo se muestra la inasistencia es ADR-G-21 y se prueba en AC5-003.
>
> Ajuste de salud: La acción bajo prueba es cargar Mis solicitudes, una página que incluye código de otras historias. Desde el objetivo de cada métrica, vienen `consultas_db` +2 de los +7 (`e3aaafc`), `consultas_lectura` +2 de los +6 (`e3aaafc`), `memoria_peak_mb` +62,8 de los +82,9 KB (`e3aaafc`, `8849f74` y `ca92549`) y `memoria_final_mb` +60,6 de los +79,8 KB (`e3aaafc`, `8849f74` y `ca92549`), que no son de US-09 (`e3aaafc`, el aviso por confirmar de US-03, que lee `Parametros`; `8849f74`, el check-out de US-15; `ca92549`, la disputa y el corte de US-06). Las lecturas repetidas no se descuentan, porque son evitables (Observación QA de AC1-001). Tampoco los 13 KB y la escritura que costaba crear la fila de `Parametros`, que ahora va en el Setup. Las etiquetas `consultas_db:sum_30`, `consultas_lectura:sum_30`, `memoria_peak_mb:sum_80` y `memoria_final_mb:sum_80` descuentan esa parte, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste.

### [AC5-002]
> **Firma Implementación:** `test_ac5_002_limite_entre_pasadas_y_proximas`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 22:30 de Chile, que en UTC ya es el jueves 2027-03-11.
    - Un área activa y un solicitante de esa área, con la sesión iniciada en un cliente HTTP.
    - El bloque de la jornada de 08:10 a 09:40.
    - La solicitud A, aceptada y confirmada, del martes 2027-03-09 (ayer).
    - La solicitud B, aceptada y confirmada, del miércoles 2027-03-10 (hoy), cuyo bloque ya terminó.
    - La solicitud C, aceptada y confirmada, del jueves 2027-03-11 (mañana).
    - Parámetros del sistema con valores por defecto (`Parametros.cargar()`).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/solicitar/mis-solicitudes/?vista=proximas`
    - y `GET` a `/solicitar/mis-solicitudes/?vista=anteriores`.
    - Leer las filas de las dos pestañas.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Anteriores muestra la fila `#A`
    - y Próximas no.
    - Próximas muestra la fila `#B`
    - y Anteriores no.
    - Próximas muestra la fila `#C`
    - y Anteriores no.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, el usuario y el área de prueba.
    - ===================
8. **Etiquetas:**
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_90
    - consultas_db:sum_30
    - consultas_lectura:sum_30

#### Notas:
> Supuesto: «pasada» es la de un día anterior a hoy en la hora de Chile; una de hoy sigue en Próximas aunque su bloque ya terminó (docs/uso.md, Mis solicitudes). El criterio no lo define. A las 22:30 de Chile ya es el día siguiente en UTC: si el historial tomara la fecha en UTC, `#B` pasaría a Anteriores y `#C` dejaría de ser próxima.
>
> Ajuste de salud: La acción bajo prueba es cargar Mis solicitudes, una página que incluye código de otras historias. Desde el objetivo de cada métrica, vienen `consultas_db` +2 de los +7 (`e3aaafc`), `consultas_lectura` +2 de los +6 (`e3aaafc`), `memoria_peak_mb` +62,2 de los +82 KB (`e3aaafc`, `8849f74` y `ca92549`) y `memoria_final_mb` +60,1 de los +78,9 KB (`e3aaafc`, `8849f74` y `ca92549`), que no son de US-09 (`e3aaafc`, el aviso por confirmar de US-03, que lee `Parametros`; `8849f74`, el check-out de US-15; `ca92549`, la disputa y el corte de US-06). Las lecturas repetidas no se descuentan, porque son evitables (Observación QA de AC1-001). Tampoco los 13 KB y la escritura que costaba crear la fila de `Parametros`, que ahora va en el Setup. Las etiquetas `memoria_peak_mb:sum_90`, `memoria_final_mb:sum_90`, `consultas_db:sum_30` y `consultas_lectura:sum_30` descuentan esa parte, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste.

### [AC5-003]
> **Firma Implementación:** `test_ac5_003_solicitudes_pasadas_en_cualquier_estado`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Un área activa y un solicitante de esa área, con la sesión iniciada en un cliente HTTP.
    - El bloque de la jornada de 08:10 a 09:40.
    - Solicitudes pasadas del solicitante, una por estado:
    - `A` rechazada, del viernes 2027-02-26;
    - `B` retirada por el solicitante, del jueves 2027-02-25;
    - `C` aceptada y cancelada por el solicitante el viernes 2027-02-19, antes de su semana, del jueves 2027-03-04;
    - `D` aceptada y cancelada por el solicitante el lunes 2027-03-01, en su semana, del viernes 2027-03-05;
    - `E` aceptada sin confirmar, del martes 2027-03-02;
    - `F` aceptada y confirmada, del miércoles 2027-03-03.
    - Parámetros del sistema con valores por defecto (`Parametros.cargar()`).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/solicitar/mis-solicitudes/?vista=anteriores`
    - y leer las filas.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - La fila `#A` dice `"Rechazada"`.
    - La fila `#B` dice `"Retirada"`.
    - La fila `#C` dice `"Cancelada"`
    - y no menciona la inasistencia.
    - La fila `#D` dice `"Cancelada"`
    - y su nota dice `"Cuenta como inasistencia: se canceló en la semana de la reserva."`.
    - La fila `#E` dice `"No confirmada (inasistencia)"`.
    - La fila `#F` dice `"Confirmada"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, el usuario y el área de prueba.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_30
    - consultas_lectura:sum_50
    - memoria_peak_mb:sum_50
    - memoria_final_mb:sum_50

#### Notas:
> Las pasadas se conservan en cualquier estado, no solo las reservas usadas. Qué cuenta como inasistencia es ADR-G-05 (no confirmar a tiempo y cancelar en la semana de la reserva) y cómo se muestra es ADR-G-21: cada causa tiene su texto, `#D` el de la cancelada en su semana y `#E` el de la no confirmada. La ausencia marcada en el check-out es de US-15 AC6.
>
> Ajuste de salud: La acción bajo prueba es cargar Mis solicitudes, una página que incluye código de otras historias. Desde el objetivo de cada métrica, vienen `consultas_db` +1 de los +3 (`e3aaafc`), `consultas_lectura` +1 de los +2 (`e3aaafc`), `memoria_peak_mb` +23,8 de los +44,8 KB (`e3aaafc` y `8849f74`) y `memoria_final_mb` +21,9 de los +41,9 KB (`e3aaafc` y `8849f74`), que no son de US-09 (`e3aaafc`, el aviso por confirmar de US-03, que lee `Parametros`; `8849f74`, el check-out de US-15). Las lecturas repetidas no se descuentan, porque son evitables (Observación QA de AC1-001). Tampoco los 13 KB y la escritura que costaba crear la fila de `Parametros`, que ahora va en el Setup. Las etiquetas `consultas_db:sum_30`, `consultas_lectura:sum_50`, `memoria_peak_mb:sum_50` y `memoria_final_mb:sum_50` descuentan esa parte, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste.
