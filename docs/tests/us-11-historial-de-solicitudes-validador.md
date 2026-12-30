# Documentación de Pruebas: US-11: Historial de Solicitudes (Validador)

## Historia de Usuario
> **Como** validador,
<br>
> **Quiero** ver el historial de las solicitudes que he aprobado o rechazado con fecha y hora,
<br>
> **Para** poder respaldar mis decisiones si alguien las cuestiona.

---

**Ruta Implementación:** `src/solicitudes/tests/test_historial_de_resoluciones.py`

## Criterios de Aceptación
- **AC1: Resoluciones de todos los validadores:** La vista debe listar todas las solicitudes resueltas por todos los validadores, no solo el que ha iniciado sesión.
  - **[001]:** Resoluciones del validador con sesión y de otro validador (confirmar el flujo principal en que el validador ve en el historial las solicitudes que aprobó o rechazó él y las que resolvió otro validador)
  - **[002]:** Solicitudes en revisión y retiradas (impedir que el historial liste solicitudes que nadie ha resuelto)
  - **[003]:** Resoluciones hechas por un administrador (garantizar que el historial incluye las solicitudes que resolvió un administrador, y no solo las de cuentas con el rol Validador)
  - **[004]:** Historial con más resoluciones de las que caben en una página (asegurar que al recorrer las páginas cada resolución aparece exactamente una vez, aunque varias tengan la misma hora)
  - **[005]:** Acceso sin sesión o con una cuenta que no valida (impedir que un visitante, un solicitante o el personal de apoyo vean el historial de resoluciones)
  - **[006]:** Historial de 150 resoluciones recorrido por tres validadores a la vez (asegurar que, con los meses acumulados, cada validador llega a todas las resoluciones, cada una una sola vez y sin demoras largas)
- **AC2: Datos de cada registro:** Cada registro debe mostrar la solicitud, el bloque, la decisión tomada, el motivo y la fecha y hora de la resolución.
  - **[001]:** Registro de una solicitud rechazada con dos bloques (confirmar el flujo principal en que el registro muestra la solicitud, todos sus bloques, la decisión, el motivo y la fecha y hora de la resolución)
  - **[002]:** Registros de una aprobación y de un rechazo (asegurar que cada registro muestra su propia decisión y su propio motivo, y que una aprobación sin motivo no muestra el de otra)
  - **[003]:** Fecha y hora de una resolución nocturna (verificar que se muestra el momento de la resolución en la hora de Chile, y no la fecha de la reserva, la del envío ni la hora UTC)
  - **[004]:** Solicitud aprobada que después se canceló (garantizar que el registro muestra la decisión que tomó el validador y no el estado que la solicitud tiene hoy)
  - **[005]:** Motivo con código HTML o JavaScript (proteger el historial frente a un motivo con etiquetas o código, que debe mostrarse como texto)
- **AC3: Filtros del historial:** El historial debe poder filtrarse por rango de fechas, por área académica y por tipo de decisión, además, por el validador.
  - **[001]:** Filtro por rango de fechas de resolución (confirmar el flujo principal en que el historial muestra solo las resoluciones hechas dentro del rango, sin importar la fecha de la reserva)
  - **[002]:** Resoluciones en los extremos del rango (verificar que el rango incluye el primer y el último día completos, en la hora de Chile, y excluye el día anterior y el siguiente)
  - **[003]:** Filtro por área académica (asegurar que el historial muestra solo las resoluciones de solicitudes del área elegida)
  - **[004]:** Filtro por tipo de decisión (asegurar que el historial muestra solo las aprobadas o solo las rechazadas, según la decisión elegida)
  - **[005]:** Filtro por validador (asegurar que el historial muestra solo las resoluciones del validador elegido, aunque no sea el de la sesión)
  - **[006]:** Filtros combinados (garantizar que al elegir varios filtros a la vez el historial muestra solo las resoluciones que cumplen todos)
  - **[007]:** Historial filtrado con más de una página (impedir que al cambiar de página se pierdan los filtros y aparezcan resoluciones que no los cumplen)
  - **[008]:** Campos de filtro del historial (verificar que la página ofrece los filtros de fecha, área, decisión y validador, cada uno con su etiqueta vinculada y sus opciones)
  - **[009]:** Filtros con valores manipulados en la dirección (prevenir errores del servidor ante fechas mal formadas, un rango invertido o un área, decisión o validador que no existen)
  - **[010]:** Filtros con htmx (confirmar que el formulario de filtros, que la interfaz envía con htmx, recibe solo la tabla filtrada y que el navegador no la guarda como la página entera)
- **AC4: Registros de solo lectura:** Los registros deben ser de solo lectura y no deben poder eliminarse.
  - **[001]:** Historial y detalle sin acciones de cambio (confirmar el flujo principal en que el historial y el detalle de una resolución no ofrecen formularios ni botones para editar o eliminar el registro)
  - **[002]:** Peticiones de escritura al historial y al detalle (impedir que un `POST`, `PUT` o `DELETE` a estas vistas cambie o elimine una resolución)
  - **[003]:** Edición de una solicitud resuelta en la administración de Django (impedir que desde `/admin/` se cambien la decisión, el motivo, el validador o la fecha de una resolución)
  - **[004]:** Borrado de una solicitud resuelta en la administración de Django (impedir que una resolución se elimine desde `/admin/`, una por una o en lote)
  - **[005]:** Bloques y acompañantes de una solicitud resuelta en la administración de Django (impedir que el registro cambie al editar o borrar por separado sus bloques o sus acompañantes)
- **AC5: Solicitud original desde el registro:** Cada registro debe permitir abrir la solicitud original completa tal como fue enviada.
  - **[001]:** Apertura de la solicitud desde su registro (confirmar el flujo principal en que el enlace del registro abre la solicitud con todo lo que se envió: solicitante, área, fecha, bloques, motivo, observaciones, personas, acompañantes y fecha de envío)
  - **[002]:** Enlaces de una solicitud aprobada y de la que perdió el bloque (verificar que el enlace de cada registro abre su propia solicitud y no la que obtuvo el bloque)
  - **[003]:** Detalle sin sesión o con una cuenta que no valida (impedir que un visitante, otro solicitante o el personal de apoyo abran la solicitud completa desde el historial)
  - **[004]:** Número de una solicitud que no existe (prevenir un error del servidor al abrir el detalle de una solicitud inexistente)
  - **[005]:** Datos enviados con código HTML o JavaScript (proteger el detalle frente a un motivo o unas observaciones con etiquetas o código, que deben mostrarse como texto)

---

## Casos de Prueba

### [AC1-001]
> **Firma Implementación:** `test_ac1_001_resoluciones_de_todos_los_validadores`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - Un área activa `"Decanatura"`, la solicitante Sofía Solicitante de esa área y el bloque de la jornada de 08:10 a 09:40.
    - Los validadores Valeria Vidal y Víctor Lagos; Valeria con la sesión iniciada en un cliente HTTP.
    - Las solicitudes A, B, C y D de Sofía, en revisión, para el lunes 2027-04-05, el martes 2027-04-06, el miércoles 2027-04-07 y el jueves 2027-04-08.
    - Valeria aprueba la solicitud A
    - y rechaza la solicitud B con el motivo `"La sala está ocupada por otra actividad."`.
    - Víctor aprueba la solicitud C
    - y rechaza la solicitud D con el motivo `"La sala está en mantenimiento ese día."`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Valeria, realizar `GET` a `/validacion/historial/`
    - y leer los registros del historial.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - El historial muestra los registros de las solicitudes que resolvió Valeria, `#A` y `#B`,
    - y los de las que resolvió Víctor, `#C` y `#D`.
    - No muestra otros registros.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Baja
7. **Observación QA (Comentario):**
    - Defecto real desde `fe9d8f1` hasta hoy (`485e6c5`): cada `GET` de quien valida al historial o al detalle de una resolución repite una consulta idéntica, la de su rol de administrador.
    - Causa: `puede_validar` (`src/solicitudes/views.py`) evalúa `es_administrador` para dar acceso, y `_envoltorio_validacion`, en el mismo archivo, lo vuelve a evaluar para elegir el encabezado. `Usuario.tiene_rol` (`src/personas/models.py`) consulta los grupos cada vez.
    - Corrección: evaluar `es_administrador` una sola vez por petición y pasar el resultado a `_envoltorio_validacion`. Va junto con la de US-07 AC3-001.
    - Impacto: solo de rendimiento. Este caso baja de 10 a 9 consultas, y lo que se muestra no cambia.
8. **Etiquetas:**
    - memoria_peak_mb:sum_70
    - memoria_final_mb:sum_80

#### Notas:
> Flujo principal del criterio. Cada validador aprueba una y rechaza otra, para que el caso falle tanto si la vista se limita al validador de la sesión como si se limita a una sola decisión. Las cuatro solicitudes son de fechas distintas para que ninguna aprobación choque con otra.
>
> Ajuste de salud: `8849f74` (US-15) hace que esta página lea también el check-out de cada bloque. No es código de US-11. De la subida sobre el objetivo en `485e6c5`, trae `memoria_peak_mb` +9,3 de los +13,1 KB y `memoria_final_mb` +13,5 de los +16,1 KB. Las etiquetas `memoria_peak_mb:sum_70` y `memoria_final_mb:sum_80` descuentan esa parte. Quitarlas cuando la métrica dé 100 sin ajuste.

### [AC1-002]
> **Firma Implementación:** `test_ac1_002_solicitudes_en_revision_y_retiradas`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - Un área activa `"Decanatura"`, la solicitante Sofía Solicitante de esa área y el bloque de la jornada de 08:10 a 09:40.
    - La validadora Valeria Vidal con la sesión iniciada en un cliente HTTP.
    - Las solicitudes A, B y C de Sofía, en revisión, para el lunes 2027-04-05, el martes 2027-04-06 y el miércoles 2027-04-07.
    - Valeria aprueba la solicitud A.
    - Sofía retira la solicitud C, que queda retirada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Valeria, realizar `GET` a `/validacion/historial/`
    - y leer los registros del historial.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - El historial muestra el registro `#A`.
    - No muestra el registro `#B`, que sigue en revisión,
    - ni el `#C`, que se retiró.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_90

#### Notas:
> «Resueltas» se lee como aprobadas o rechazadas por alguien que valida. Una retirada cambió de estado, pero no la resolvió nadie. El registro `#A` es el control: sin él, el caso pasaría también con un historial vacío.
>
> Ajuste de salud: `8849f74` (US-15) hace que esta página lea también el check-out de cada bloque. No es código de US-11. De la subida sobre el objetivo en `485e6c5`, trae `memoria_peak_mb` +10,5 de los +11,6 KB y `memoria_final_mb` +14,5 de los +15,4 KB. Las etiquetas `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90` descuentan esa parte. Quitarlas cuando la métrica dé 100 sin ajuste.

### [AC1-003]
> **Firma Implementación:** `test_ac1_003_resoluciones_de_un_administrador`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - Un área activa `"Decanatura"`, la solicitante Sofía Solicitante de esa área y el bloque de la jornada de 08:10 a 09:40.
    - La validadora Valeria Vidal con la sesión iniciada en un cliente HTTP.
    - El administrador Andrés Admin, sin el rol Validador.
    - Las solicitudes A y B de Sofía, en revisión, para el lunes 2027-04-05 y el martes 2027-04-06.
    - El administrador rechaza la solicitud A con el motivo `"La sala está reservada para la Decanatura."`.
    - Valeria aprueba la solicitud B.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Valeria, realizar `GET` a `/validacion/historial/`
    - y leer los registros del historial.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - El historial muestra el registro `#A`, que resolvió el administrador,
    - y el registro `#B`, que resolvió Valeria.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_90

#### Notas:
> Supuesto: «todos los validadores» incluye al administrador cuando resuelve, porque el administrador también aprueba y rechaza y la resolución queda a su nombre (docs/uso.md, Administración). ADR-G-22 lo confirma: US-11 se divide en US-11a Validador y US-11b Administrador, que consultan el mismo historial.
>
> Ajuste de salud: `8849f74` (US-15) hace que esta página lea también el check-out de cada bloque. No es código de US-11. De la subida sobre el objetivo en `485e6c5`, trae `memoria_peak_mb` +11,0 KB, más que los +9,7 que subió y `memoria_final_mb` +15,2 KB, más que los +13,4 que subió. Las etiquetas `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90` descuentan esa parte. Quitarlas cuando la métrica dé 100 sin ajuste.

### [AC1-004]
> **Firma Implementación:** `test_ac1_004_historial_de_varias_paginas`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - Un área activa `"Decanatura"`, la solicitante Sofía Solicitante de esa área y el bloque de la jornada de 08:10 a 09:40.
    - La validadora Valeria Vidal con la sesión iniciada en un cliente HTTP.
    - 25 solicitudes de Sofía, en revisión, una por día hábil desde el lunes 2027-04-05, con el bloque de 08:10 a 09:40.
    - Valeria rechaza las 25, sin mover el reloj, con el motivo `"La sala está ocupada por otra actividad."`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Valeria, realizar `GET` a `/validacion/historial/`
    - y seguir el enlace a la página siguiente hasta la última.
    - Juntar los números de solicitud de los registros de todas las páginas.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Todas las respuestas retornan código HTTP `200 OK`.
    - El historial ocupa más de una página.
    - Cada una de las 25 solicitudes aparece exactamente una vez.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_90

#### Notas:
> «Todas» se lee como que ninguna resolución se pierde ni se repite al paginar. Las 25 se resuelven con el reloj detenido, con la misma fecha y hora: si el orden del historial no desempata, una página puede repetir o saltarse filas. 25 supera la página de 20 filas que describe docs/diagramas/us-11.
>
> Ajuste de salud: `8849f74` (US-15) hace que esta página lea también el check-out de cada bloque. No es código de US-11. De la subida sobre el objetivo en `485e6c5`, trae `memoria_peak_mb` +18,4 de los +20,6 KB y `memoria_final_mb` +19,9 de los +21,1 KB. Las etiquetas `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90` descuentan esa parte. Quitarlas cuando la métrica dé 100 sin ajuste.

### [AC1-005]
> **Firma Implementación:** `test_ac1_005_acceso_sin_sesion_o_sin_rol`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - Un área activa `"Decanatura"`, la solicitante Sofía Solicitante de esa área y el bloque de la jornada de 08:10 a 09:40.
    - La validadora Valeria Vidal y el personal de apoyo Pablo Apoyo.
    - La solicitud A de Sofía, en revisión, para el lunes 2027-04-05.
    - Valeria rechaza la solicitud A con el motivo `"La sala está ocupada por otra actividad."`.
    - Un cliente HTTP sin sesión, otro con la sesión de Sofía y otro con la de Pablo.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/validacion/historial/` con cada uno de los tres clientes.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Ninguna de las tres respuestas retorna código HTTP `200 OK`.
    - Ninguna de las tres respuestas muestra el motivo `"La sala está ocupada por otra actividad."`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión de los clientes HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - ===================

#### Notas:
> Riesgo de seguridad del mismo flujo: el historial expone los motivos y los nombres de todas las resoluciones. El criterio no fija la respuesta (redirección a la entrada o `403`), solo que no se vea el historial.

### [AC1-006]
> **Firma Implementación:** `test_ac1_006_carga_historial_de_150_resoluciones`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - Un área activa `"Decanatura"`, la solicitante Sofía Solicitante de esa área y tres validadores.
    - 150 solicitudes de Sofía rechazadas, 50 por cada validador, una por minuto desde las 10:00, para los seis bloques de 25 días hábiles desde el lunes 2027-04-05.
    - Reloj movido al martes 2027-03-02 a las 10:00.
    - Las direcciones de todas las páginas del historial, siguiendo el enlace a la página siguiente.
    - Un cliente HTTP del servidor simulado por cada validador y cada página, con la sesión iniciada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar juntos los `GET` de los tres validadores a todas las páginas de `/validacion/historial/`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Todas las páginas retornan código HTTP `200 OK`; ninguna falla ni responde `500`.
    - Entre sus páginas, cada validador ve las 150 resoluciones, cada una exactamente una vez.
    - Cada página llega en menos de `5` segundos, contando la espera.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión de los clientes HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - ===================

#### Notas:
> AC1-004 prueba la paginación con 25 resoluciones y una sola persona. Aquí el historial tiene el tamaño de varios meses de uso y tres personas lo recorren a la vez. Con páginas de 20 filas (docs/diagramas/us-11) son 8 páginas y 24 peticiones.
>
> El máximo de `5` segundos lo fija ADR-G-40; ningún criterio lo pide.
>
> Usa el servidor simulado de `src/oev/tests/servidor_simulado.py`, que imita el servidor propio (una CPU y cuatro hilos) sin conectarse a él. Requiere PostgreSQL: con SQLite el caso se salta. Sirve para encontrar errores bajo carga, no para decir cuántas personas aguanta el servidor real.
>
> Costo explicado: la memoria final queda 69,7 KB sobre el objetivo en `485e6c5` (98 puntos), sin un salto que supere la tolerancia; el caso atiende 24 peticiones con hilos.

### [AC2-001]
> **Firma Implementación:** `test_ac2_001_registro_de_un_rechazo_con_dos_bloques`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - Un área activa `"Decanatura"`, la solicitante Sofía Solicitante de esa área y los bloques de la jornada de 08:10 a 09:40 y de 09:40 a 11:10.
    - La validadora Valeria Vidal con la sesión iniciada en un cliente HTTP.
    - La solicitud A de Sofía, en revisión, para el lunes 2027-04-05 con los dos bloques.
    - Valeria rechaza la solicitud A con el motivo `"La sala está ocupada por otra actividad."`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Valeria, realizar `GET` a `/validacion/historial/`
    - y leer el registro `#A`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - El registro `#A` muestra la fecha de la solicitud, `05/04/2027`.
    - Muestra los dos bloques, `08:10–09:40`
    - y `09:40–11:10`.
    - Muestra la decisión `"Rechazada"`.
    - Muestra el motivo `"La sala está ocupada por otra actividad."`.
    - Muestra la fecha y hora de la resolución, `01/03/2027 10:00`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_90

#### Notas:
> Flujo principal del criterio. «La solicitud» se lee como su número y su fecha; «el bloque», como todos los bloques que pidió: la solicitud tiene dos para detectar un registro que muestre solo el primero. El criterio no fija el formato de las fechas: es el de docs/uso.md (Historial).
>
> Ajuste de salud: `8849f74` (US-15) hace que esta página lea también el check-out de cada bloque. No es código de US-11. De la subida sobre el objetivo en `485e6c5`, trae `memoria_peak_mb` +10,3 KB, más que los +8,6 que subió y `memoria_final_mb` +14,4 KB, más que los +11,7 que subió. Las etiquetas `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90` descuentan esa parte. Quitarlas cuando la métrica dé 100 sin ajuste.

### [AC2-002]
> **Firma Implementación:** `test_ac2_002_registros_de_una_aprobacion_y_un_rechazo`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - Un área activa `"Decanatura"`, la solicitante Sofía Solicitante de esa área y el bloque de la jornada de 08:10 a 09:40.
    - La validadora Valeria Vidal con la sesión iniciada en un cliente HTTP.
    - Las solicitudes A y B de Sofía, en revisión, para el lunes 2027-04-05 y el martes 2027-04-06.
    - Valeria aprueba la solicitud A
    - y rechaza la solicitud B con el motivo `"La sala está en mantenimiento ese día."`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Valeria, realizar `GET` a `/validacion/historial/`
    - y leer los registros `#A` y `#B`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - El registro `#A` muestra la decisión `"Aprobada"`
    - y no muestra el motivo `"La sala está en mantenimiento ese día."`.
    - El registro `#B` muestra la decisión `"Rechazada"`
    - y el motivo `"La sala está en mantenimiento ese día."`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - memoria_peak_mb:sum_80
    - memoria_final_mb:sum_90

#### Notas:
> Aprobar una solicitud sin competencia no pide motivo (docs/uso.md, Sin tope).
>
> Ajuste de salud: `8849f74` (US-15) hace que esta página lea también el check-out de cada bloque. No es código de US-11. De la subida sobre el objetivo en `485e6c5`, trae `memoria_peak_mb` +10,4 de los +13,2 KB y `memoria_final_mb` +14,6 de los +16,3 KB. Las etiquetas `memoria_peak_mb:sum_80` y `memoria_final_mb:sum_90` descuentan esa parte. Quitarlas cuando la métrica dé 100 sin ajuste.

### [AC2-003]
> **Firma Implementación:** `test_ac2_003_fecha_y_hora_de_una_resolucion_nocturna`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - Un área activa `"Decanatura"`, la solicitante Sofía Solicitante de esa área y el bloque de la jornada de 08:10 a 09:40.
    - La validadora Valeria Vidal con la sesión iniciada en un cliente HTTP.
    - La solicitud A de Sofía, en revisión, enviada con ese reloj para el lunes 2027-04-05.
    - Con el reloj en el miércoles 2027-03-03 a las 22:30, hora de Chile, Valeria rechaza la solicitud A con el motivo `"La sala está ocupada por otra actividad."`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Valeria, realizar `GET` a `/validacion/historial/`
    - y leer el registro `#A`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - El registro `#A` muestra como fecha y hora de la resolución `03/03/2027 22:30`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_90

#### Notas:
> Las 22:30 del miércoles en Chile (UTC−3 en marzo) son la 01:30 del jueves en UTC. Las tres fechas del caso son distintas: envío el 01/03, resolución el 03/03 y reserva el 05/04, para que el registro no pueda acertar mostrando otra.
>
> Ajuste de salud: `8849f74` (US-15) hace que esta página lea también el check-out de cada bloque. No es código de US-11. De la subida sobre el objetivo en `485e6c5`, trae `memoria_peak_mb` +10,0 KB, más que los +9,2 que subió y `memoria_final_mb` +14,0 KB, más que los +12,2 que subió. Las etiquetas `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90` descuentan esa parte. Quitarlas cuando la métrica dé 100 sin ajuste.

### [AC2-004]
> **Firma Implementación:** `test_ac2_004_aprobada_y_despues_cancelada`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - Un área activa `"Decanatura"`, la solicitante Sofía Solicitante de esa área y el bloque de la jornada de 08:10 a 09:40.
    - La validadora Valeria Vidal con la sesión iniciada en un cliente HTTP.
    - La solicitud A de Sofía, en revisión, para el lunes 2027-04-05.
    - Valeria aprueba la solicitud A.
    - Sofía cancela la reserva A, que queda cancelada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Valeria, realizar `GET` a `/validacion/historial/`
    - y leer el registro `#A`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - El registro `#A` muestra la decisión `"Aprobada"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - ===================

#### Notas:
> «La decisión tomada» es la del validador, no el estado de hoy: una reserva aprobada que el solicitante cancela después (US-03) sigue siendo una aprobación que el validador debe poder respaldar.

### [AC2-005]
> **Firma Implementación:** `test_ac2_005_motivo_con_codigo_html`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - Un área activa `"Decanatura"`, la solicitante Sofía Solicitante de esa área y el bloque de la jornada de 08:10 a 09:40.
    - La validadora Valeria Vidal con la sesión iniciada en un cliente HTTP.
    - La solicitud A de Sofía, en revisión, para el lunes 2027-04-05.
    - Valeria rechaza la solicitud A con el motivo `"<script>alert('x')</script> Sala ocupada"`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Valeria, realizar `GET` a `/validacion/historial/`
    - y leer el registro `#A`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - El HTML no contiene la etiqueta `<script>alert('x')</script>`.
    - El registro `#A` muestra el motivo como texto: `<script>alert('x')</script> Sala ocupada`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_90

#### Notas:
> Riesgo de seguridad del mismo flujo: el motivo lo escribe una persona y el historial lo muestra a todos los que validan.
>
> Ajuste de salud: `8849f74` (US-15) hace que esta página lea también el check-out de cada bloque. No es código de US-11. De la subida sobre el objetivo en `485e6c5`, trae `memoria_peak_mb` +11,3 KB, más que los +9,0 que subió y `memoria_final_mb` +15,2 KB, más que los +12,0 que subió. Las etiquetas `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90` descuentan esa parte. Quitarlas cuando la métrica dé 100 sin ajuste.

### [AC3-001]
> **Firma Implementación:** `test_ac3_001_filtro_por_rango_de_fechas`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 08:00.
    - Un área activa `"Decanatura"`, la solicitante Sofía Solicitante de esa área y el bloque de la jornada de 08:10 a 09:40.
    - La validadora Valeria Vidal con la sesión iniciada en un cliente HTTP.
    - Las solicitudes A, B y C de Sofía, en revisión, para el lunes 2027-04-05, el martes 2027-04-06 y el miércoles 2027-04-07.
    - Con el reloj en el lunes 2027-03-01 a las 10:00, Valeria rechaza la solicitud A con el motivo `"La sala está ocupada por otra actividad."`.
    - Con el reloj en el miércoles 2027-03-03 a las 10:00, Valeria rechaza la solicitud B con el mismo motivo.
    - Con el reloj en el viernes 2027-03-05 a las 10:00, Valeria rechaza la solicitud C con el mismo motivo.
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Valeria, realizar `GET` a `/validacion/historial/?desde=2027-03-02&hasta=2027-03-04`
    - y leer los registros del historial.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - El historial muestra el registro `#B`.
    - No muestra los registros `#A` ni `#C`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_90

#### Notas:
> Flujo principal del criterio. Supuesto: el rango es de la fecha de la resolución, porque el historial es de decisiones «con fecha y hora». Las reservas son todas de abril, fuera del rango: un filtro por la fecha de la reserva no mostraría `#B`.
>
> Ajuste de salud: `8849f74` (US-15) hace que esta página lea también el check-out de cada bloque. No es código de US-11. De la subida sobre el objetivo en `485e6c5`, trae `memoria_peak_mb` +9,8 KB, más que los +9,5 que subió y `memoria_final_mb` +13,8 KB, más que los +12,7 que subió. Las etiquetas `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90` descuentan esa parte. Quitarlas cuando la métrica dé 100 sin ajuste.

### [AC3-002]
> **Firma Implementación:** `test_ac3_002_resoluciones_en_los_extremos_del_rango`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 08:00.
    - Un área activa `"Decanatura"`, la solicitante Sofía Solicitante de esa área y el bloque de la jornada de 08:10 a 09:40.
    - La validadora Valeria Vidal con la sesión iniciada en un cliente HTTP.
    - Las solicitudes A, B, C y D de Sofía, en revisión, para el lunes 2027-04-05, el martes 2027-04-06, el miércoles 2027-04-07 y el jueves 2027-04-08.
    - Con el reloj en el lunes 2027-03-01 a las 23:50, hora de Chile, Valeria rechaza la solicitud A con el motivo `"La sala está ocupada por otra actividad."`.
    - Con el reloj en el martes 2027-03-02 a las 00:10, Valeria rechaza la solicitud B con el mismo motivo.
    - Con el reloj en el miércoles 2027-03-03 a las 23:50, Valeria rechaza la solicitud C con el mismo motivo.
    - Con el reloj en el jueves 2027-03-04 a las 00:10, Valeria rechaza la solicitud D con el mismo motivo.
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Valeria, realizar `GET` a `/validacion/historial/?desde=2027-03-02&hasta=2027-03-03`
    - y leer los registros del historial.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - El historial muestra los registros `#B` y `#C`, resueltos el primer y el último día del rango.
    - No muestra el registro `#A`, resuelto el día anterior,
    - ni el `#D`, resuelto el día siguiente.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - memoria_final_mb:sum_90

#### Notas:
> Supuesto: los dos extremos del rango se incluyen completos, en la hora de Chile. En UTC (Chile es UTC−3 en marzo), `#A` cae el martes y `#C` el jueves: un filtro en UTC mostraría `#A` y perdería `#C`; uno que corte «hasta» a las 00:00 perdería `#C`.
>
> Ajuste de salud: `8849f74` (US-15) hace que esta página lea también el check-out de cada bloque. No es código de US-11. De la subida sobre el objetivo en `485e6c5`, trae `memoria_final_mb` +15,0 KB, más que los +11,5 que subió. La etiqueta `memoria_final_mb:sum_90` descuenta esa parte. Quitarla cuando la métrica dé 100 sin ajuste.

### [AC3-003]
> **Firma Implementación:** `test_ac3_003_filtro_por_area_academica`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - Dos áreas activas, `"Decanatura"` y `"Educación Continua Online"`, la solicitante Sofía Solicitante de las dos y el bloque de la jornada de 08:10 a 09:40.
    - La validadora Valeria Vidal con la sesión iniciada en un cliente HTTP.
    - La solicitud A de Sofía, del área `"Decanatura"`, en revisión, para el lunes 2027-04-05.
    - La solicitud B de Sofía, del área `"Educación Continua Online"`, en revisión, para el martes 2027-04-06.
    - Valeria rechaza las solicitudes A y B con el motivo `"La sala está ocupada por otra actividad."`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Valeria, realizar `GET` a `/validacion/historial/?area=<id>` con el área `"Decanatura"`
    - y leer los registros del historial.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - El historial muestra el registro `#A`.
    - No muestra el registro `#B`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y las áreas de prueba.
    - ===================
8. **Etiquetas:**
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_90

#### Notas:
> Las dos solicitudes son de la misma persona, que pertenece a las dos áreas: el filtro debe usar el área con que se pidió la sala, no las áreas del solicitante.
>
> Ajuste de salud: `8849f74` (US-15) hace que esta página lea también el check-out de cada bloque. No es código de US-11. De la subida sobre el objetivo en `485e6c5`, trae `memoria_peak_mb` +11,5 de los +12,0 KB y `memoria_final_mb` +15,6 KB, más que los +15,1 que subió. Las etiquetas `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90` descuentan esa parte. Quitarlas cuando la métrica dé 100 sin ajuste.

### [AC3-004]
> **Firma Implementación:** `test_ac3_004_filtro_por_tipo_de_decision`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - Un área activa `"Decanatura"`, la solicitante Sofía Solicitante de esa área y el bloque de la jornada de 08:10 a 09:40.
    - La validadora Valeria Vidal con la sesión iniciada en un cliente HTTP.
    - Las solicitudes A y B de Sofía, en revisión, para el lunes 2027-04-05 y el martes 2027-04-06.
    - Valeria aprueba la solicitud A
    - y rechaza la solicitud B con el motivo `"La sala está ocupada por otra actividad."`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Valeria, realizar `GET` a `/validacion/historial/?decision=rechazada`
    - y `GET` a `/validacion/historial/?decision=aprobada`.
    - Leer los registros de las dos respuestas.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Las dos respuestas retornan código HTTP `200 OK`.
    - Con la decisión rechazada, el historial muestra el registro `#B`
    - y no el `#A`.
    - Con la decisión aprobada, muestra el registro `#A`
    - y no el `#B`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_90

#### Notas:
> Se prueban los dos valores del filtro: un filtro que siempre devolviera las rechazadas pasaría con uno solo.
>
> Ajuste de salud: `8849f74` (US-15) hace que esta página lea también el check-out de cada bloque. No es código de US-11. De la subida sobre el objetivo en `485e6c5`, trae `memoria_peak_mb` +16,7 de los +17,1 KB y `memoria_final_mb` +16,1 de los +16,5 KB. Las etiquetas `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90` descuentan esa parte. Quitarlas cuando la métrica dé 100 sin ajuste.

### [AC3-005]
> **Firma Implementación:** `test_ac3_005_filtro_por_validador`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - Un área activa `"Decanatura"`, la solicitante Sofía Solicitante de esa área y el bloque de la jornada de 08:10 a 09:40.
    - Los validadores Valeria Vidal y Víctor Lagos; Valeria con la sesión iniciada en un cliente HTTP.
    - Las solicitudes A y B de Sofía, en revisión, para el lunes 2027-04-05 y el martes 2027-04-06.
    - Valeria rechaza la solicitud A con el motivo `"La sala está ocupada por otra actividad."`.
    - Víctor rechaza la solicitud B con el mismo motivo.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Valeria, realizar `GET` a `/validacion/historial/?validador=<id>` con el validador Víctor Lagos
    - y leer los registros del historial.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - El historial muestra el registro `#B`.
    - No muestra el registro `#A`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - memoria_peak_mb:sum_80
    - memoria_final_mb:sum_90

#### Notas:
> Se filtra por el validador que no tiene la sesión: así el caso falla si el filtro, o la vista, usa al usuario de la sesión en vez del elegido.
>
> Ajuste de salud: `8849f74` (US-15) hace que esta página lea también el check-out de cada bloque. No es código de US-11. De la subida sobre el objetivo en `485e6c5`, trae `memoria_peak_mb` +10,4 de los +13,1 KB y `memoria_final_mb` +14,3 de los +16,1 KB. Las etiquetas `memoria_peak_mb:sum_80` y `memoria_final_mb:sum_90` descuentan esa parte. Quitarlas cuando la métrica dé 100 sin ajuste.

### [AC3-006]
> **Firma Implementación:** `test_ac3_006_filtros_combinados`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 08:00.
    - Dos áreas activas, `"Decanatura"` y `"Educación Continua Online"`, la solicitante Sofía Solicitante de las dos y el bloque de la jornada de 08:10 a 09:40.
    - Los validadores Valeria Vidal y Víctor Lagos; Valeria con la sesión iniciada en un cliente HTTP.
    - Las solicitudes A, C y D de Sofía, del área `"Decanatura"`, en revisión, para el lunes 2027-04-05, el miércoles 2027-04-07 y el jueves 2027-04-08.
    - La solicitud B de Sofía, del área `"Educación Continua Online"`, en revisión, para el martes 2027-04-06.
    - La solicitud E de Sofía, del área `"Decanatura"`, en revisión, para el viernes 2027-04-09.
    - Con el reloj en el martes 2027-03-02 a las 10:00, Víctor rechaza las solicitudes A y B con el motivo `"La sala está ocupada por otra actividad."`
    - y aprueba la solicitud C.
    - Con el mismo reloj, Valeria rechaza la solicitud D con el mismo motivo.
    - Con el reloj en el jueves 2027-03-04 a las 10:00, Víctor rechaza la solicitud E con el mismo motivo.
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Valeria, realizar `GET` a `/validacion/historial/?desde=2027-03-01&hasta=2027-03-03&area=<id>&decision=rechazada&validador=<id>`, con el área `"Decanatura"` y el validador Víctor Lagos
    - y leer los registros del historial.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - El historial muestra el registro `#A`.
    - No muestra el registro `#B`, de otra área,
    - ni el `#C`, aprobado,
    - ni el `#D`, de otro validador,
    - ni el `#E`, resuelto fuera del rango.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y las áreas de prueba.
    - ===================
8. **Etiquetas:**
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_90

#### Notas:
> Supuesto: «además» se lee como que los filtros se pueden usar juntos y el historial muestra lo que cumple todos. Cada solicitud de B a E falla en un solo filtro, para que el caso detecte cuál se ignora al combinarlos.
>
> Ajuste de salud: `8849f74` (US-15) hace que esta página lea también el check-out de cada bloque. No es código de US-11. De la subida sobre el objetivo en `485e6c5`, trae `memoria_peak_mb` +11,0 KB, más que los +10,9 que subió y `memoria_final_mb` +15,0 KB, más que los +14,6 que subió. Las etiquetas `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90` descuentan esa parte. Quitarlas cuando la métrica dé 100 sin ajuste.

### [AC3-007]
> **Firma Implementación:** `test_ac3_007_historial_filtrado_de_varias_paginas`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 08:00.
    - Un área activa `"Decanatura"`, la solicitante Sofía Solicitante de esa área y el bloque de la jornada de 08:10 a 09:40.
    - La validadora Valeria Vidal con la sesión iniciada en un cliente HTTP.
    - Las solicitudes P1, P2 y P3 de Sofía, en revisión, para el lunes 2027-04-05, el martes 2027-04-06 y el miércoles 2027-04-07.
    - 25 solicitudes de Sofía, en revisión, una por día hábil desde el jueves 2027-04-08.
    - Con el reloj en el lunes 2027-03-01 a las 10:00, Valeria aprueba las solicitudes P1, P2 y P3.
    - Con el reloj en el martes 2027-03-02 a las 10:00, Valeria rechaza las 25 con el motivo `"La sala está ocupada por otra actividad."`.
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Valeria, realizar `GET` a `/validacion/historial/?decision=rechazada`
    - y seguir el enlace a la página siguiente hasta la última.
    - Juntar los números de solicitud de los registros de todas las páginas.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Todas las respuestas retornan código HTTP `200 OK`.
    - El historial filtrado ocupa más de una página.
    - Cada una de las 25 solicitudes rechazadas aparece exactamente una vez.
    - Ninguna página muestra las solicitudes aprobadas P1, P2 ni P3.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_90

#### Notas:
> Las aprobadas son las más antiguas: sin el filtro quedarían en la segunda página. Si el enlace a la página siguiente pierde la decisión, aparecen ahí.
>
> Ajuste de salud: `8849f74` (US-15) hace que esta página lea también el check-out de cada bloque. No es código de US-11. De la subida sobre el objetivo en `485e6c5`, trae `memoria_peak_mb` +18,8 de los +19,8 KB y `memoria_final_mb` +20,3 de los +20,9 KB. Las etiquetas `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90` descuentan esa parte. Quitarlas cuando la métrica dé 100 sin ajuste.

### [AC3-008]
> **Firma Implementación:** `test_ac3_008_campos_de_filtro`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - Dos áreas activas, `"Decanatura"` y `"Educación Continua Online"`, la solicitante Sofía Solicitante de las dos y el bloque de la jornada de 08:10 a 09:40.
    - Los validadores Valeria Vidal y Víctor Lagos; Valeria con la sesión iniciada en un cliente HTTP.
    - Las solicitudes A y B de Sofía, en revisión, para el lunes 2027-04-05 y el martes 2027-04-06.
    - Valeria rechaza la solicitud A con el motivo `"La sala está ocupada por otra actividad."`.
    - Víctor rechaza la solicitud B con el mismo motivo.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Valeria, realizar `GET` a `/validacion/historial/`
    - y leer el formulario de filtros.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - Existe un `<label>` con el texto `"Resuelta desde"`
    - vinculado por su `for` a un `<input>` de fecha.
    - Existe un `<label>` con el texto `"Hasta"`
    - vinculado por su `for` a un `<input>` de fecha.
    - Existe un `<label>` con el texto `"Unidad"`
    - vinculado por su `for` a un `<select>`
    - que ofrece las áreas `"Decanatura"` y `"Educación Continua Online"`.
    - Existe un `<label>` con el texto `"Decisión"`
    - vinculado por su `for` a un `<select>`
    - que ofrece las decisiones `"Aprobada"` y `"Rechazada"`.
    - Existe un `<label>` con el texto `"Validador"`
    - vinculado por su `for` a un `<select>`
    - que ofrece a Valeria Vidal y a Víctor Lagos.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y las áreas de prueba.
    - ===================

#### Notas:
> Los textos de las etiquetas no los fija el criterio: son los de docs/uso.md (Historial). Los dos validadores han resuelto algo, porque el manual dice que el filtro ofrece solo a quienes han resuelto; el criterio no pide más.

### [AC3-009]
> **Firma Implementación:** `test_ac3_009_filtros_con_valores_manipulados`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - Un área activa `"Decanatura"`, la solicitante Sofía Solicitante de esa área y el bloque de la jornada de 08:10 a 09:40.
    - La validadora Valeria Vidal con la sesión iniciada en un cliente HTTP.
    - La solicitud A de Sofía, en revisión, para el lunes 2027-04-05.
    - Valeria rechaza la solicitud A con el motivo `"La sala está ocupada por otra actividad."`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Valeria, realizar `GET` a `/validacion/historial/?desde=2027-13-45`,
    - a `/validacion/historial/?desde=2027-03-10&hasta=2027-03-01`, con el rango invertido,
    - a `/validacion/historial/?area=<id>` con un área que no existe,
    - a `/validacion/historial/?decision=borrada`, que no es una opción,
    - y a `/validacion/historial/?validador=abc`, que no es un número.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Ninguna de las cinco respuestas retorna un error del servidor (`5xx`).
    - Las cinco respuestas muestran el formulario de filtros del historial.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - memoria_peak_mb:sum_60
    - memoria_final_mb:sum_70

#### Notas:
> Los filtros llegan en la dirección (docs/diagramas.md, US-11), así que cualquiera puede escribirlos a mano. El criterio no dice qué hacer con un valor inválido: el caso solo exige que la página no se caiga.
>
> Ajuste de salud: `8849f74` (US-15) hace que esta página lea también el check-out de cada bloque. No es código de US-11. De la subida sobre el objetivo en `485e6c5`, trae `memoria_peak_mb` +15,0 de los +25,6 KB y `memoria_final_mb` +14,4 de los +20,2 KB. Las etiquetas `memoria_peak_mb:sum_60` y `memoria_final_mb:sum_70` descuentan esa parte. Quitarlas cuando la métrica dé 100 sin ajuste.

### [AC3-010]
> **Firma Implementación:** `test_ac3_010_filtros_con_htmx`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - Un área activa `"Decanatura"`, la solicitante Sofía Solicitante de esa área y el bloque de la jornada de 08:10 a 09:40.
    - La validadora Valeria Vidal con la sesión iniciada en un cliente HTTP.
    - Las solicitudes A y B de Sofía, en revisión, para el lunes 2027-04-05 y el martes 2027-04-06.
    - Valeria aprueba la solicitud A
    - y rechaza la solicitud B con el motivo `"La sala está ocupada por otra actividad."`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Valeria, realizar `GET` a `/validacion/historial/?decision=rechazada` con la cabecera `HX-Request: true`
    - y leer la respuesta.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`
    - con la tabla del historial y sin la página entera.
    - La tabla muestra el registro `#B`
    - y no el `#A`.
    - La cabecera `Vary` de la respuesta incluye `HX-Request` y `HX-History-Restore-Request`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_90

#### Notas:
> El formulario de filtros y los enlaces de página usan `hx-get` y reemplazan solo la tabla. `Vary` impide que el navegador muestre la tabla sola al volver atrás (`e6f50ac`).
>
> Ajuste de salud: `8849f74` (US-15) hace que esta página lea también el check-out de cada bloque. No es código de US-11. De la subida sobre el objetivo en `485e6c5`, trae `memoria_peak_mb` +9,9 de los +10,0 KB y `memoria_final_mb` +14,9 KB, más que los +14,4 que subió. Las etiquetas `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90` descuentan esa parte. Quitarlas cuando la métrica dé 100 sin ajuste.

### [AC4-001]
> **Firma Implementación:** `test_ac4_001_historial_y_detalle_sin_acciones_de_cambio`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - Un área activa `"Decanatura"`, la solicitante Sofía Solicitante de esa área y el bloque de la jornada de 08:10 a 09:40.
    - La validadora Valeria Vidal con la sesión iniciada en un cliente HTTP.
    - La solicitud A de Sofía, en revisión, para el lunes 2027-04-05.
    - Valeria rechaza la solicitud A con el motivo `"La sala está ocupada por otra actividad."`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Valeria, realizar `GET` a `/validacion/historial/`
    - y `GET` al detalle de la solicitud `#A`, `/validacion/historial/<A>/`.
    - Leer los formularios, los botones y los enlaces de las dos páginas.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Las dos respuestas retornan código HTTP `200 OK`.
    - Fuera del de cerrar sesión, ninguna de las dos páginas tiene un formulario con método `POST`.
    - Ningún elemento de las dos páginas tiene los atributos `hx-post`, `hx-put`, `hx-patch` ni `hx-delete`.
    - Ningún botón ni enlace de las dos páginas dice `"Editar"`, `"Eliminar"` ni `"Borrar"`, solo o dentro de un texto más largo.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - memoria_peak_mb:sum_70
    - memoria_final_mb:sum_80

#### Notas:
> Flujo principal del criterio: lo que el validador ve en el historial no le ofrece cambiar nada. Las plantillas usan htmx (README.md, Desarrollo), por eso se buscan también sus atributos de escritura. El formulario de filtros va por `GET` y el de cerrar sesión no toca los registros.
>
> Ajuste de salud: `8849f74` (US-15) hace que esta página lea también el check-out de cada bloque. No es código de US-11. De la subida sobre el objetivo en `485e6c5`, trae `memoria_peak_mb` +13,1 de los +18,0 KB y `memoria_final_mb` +13,3 de los +17,1 KB. Las etiquetas `memoria_peak_mb:sum_70` y `memoria_final_mb:sum_80` descuentan esa parte. Quitarlas cuando la métrica dé 100 sin ajuste.

### [AC4-002]
> **Firma Implementación:** `test_ac4_002_peticiones_de_escritura_al_historial`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - Un área activa `"Decanatura"`, la solicitante Sofía Solicitante de esa área y el bloque de la jornada de 08:10 a 09:40.
    - La validadora Valeria Vidal con la sesión iniciada en un cliente HTTP.
    - La solicitud A de Sofía, en revisión, para el lunes 2027-04-05.
    - Valeria rechaza la solicitud A con el motivo `"La sala está ocupada por otra actividad."`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Valeria, realizar `POST` a `/validacion/historial/` con la decisión aprobada y el motivo `"Cambiado"`.
    - Realizar `POST`, `PUT` y `DELETE` a `/validacion/historial/<A>/` con los mismos datos.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Las cuatro respuestas retornan código HTTP `405 Method Not Allowed`.
    - En la base de datos, la solicitud `#A` sigue existiendo
    - y sigue rechazada,
    - con el motivo `"La sala está ocupada por otra actividad."`,
    - resuelta por Valeria el 01/03/2027 a las 10:00.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - ===================

#### Notas:
> Las vistas del historial son de consulta: un método de escritura no tiene nada que hacer en ellas. `405` es la respuesta de HTTP para un método que la ruta no acepta.

### [AC4-003]
> **Firma Implementación:** `test_ac4_003_edicion_en_la_administracion`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - Un área activa `"Decanatura"`, la solicitante Sofía Solicitante de esa área y el bloque de la jornada de 08:10 a 09:40.
    - La validadora Valeria Vidal y el validador Víctor Lagos.
    - La solicitud A de Sofía, en revisión, para el lunes 2027-04-05.
    - Valeria rechaza la solicitud A con el motivo `"La sala está ocupada por otra actividad."`.
    - Un administrador con acceso a `/admin/` y la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/admin/solicitudes/solicitud/<A>/change/`.
    - Realizar `POST` a esa página con la decisión aprobada, el motivo `"Cambiado"`, el validador Víctor y la fecha de resolución 2027-03-02 a las 12:00.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El `GET` retorna código HTTP `200 OK`
    - y la página no tiene el botón `"Guardar"`.
    - El `POST` retorna código HTTP `403 Forbidden`.
    - En la base de datos, la solicitud `#A` sigue rechazada,
    - con el motivo `"La sala está ocupada por otra actividad."`,
    - resuelta por Valeria el 01/03/2027 a las 10:00.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_90

#### Notas:
> `/admin/` es la única vía que documenta el proyecto para cambiar una solicitud fuera del flujo de validación (docs/uso.md, Historial; docs/diagramas.md, US-11). El `GET` es el control: el administrador puede ver la resolución, pero no editarla. Se solapa con US-07 AC5-004, que prueba la misma inmutabilidad desde la resolución; aquí es el criterio de US-11.
>
> Ajuste de salud: `8849f74` (US-15) hace que esta página lea también el check-out de cada bloque. No es código de US-11. De la subida sobre el objetivo en `485e6c5`, trae `memoria_peak_mb` +31,9 KB, más que los +28,6 que subió y `memoria_final_mb` +21,9 KB, más que los +18,7 que subió. La baja de memoria de `ed1621b` ya está descontada. Las etiquetas `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90` descuentan esa parte. Quitarlas cuando la métrica dé 100 sin ajuste.

### [AC4-004]
> **Firma Implementación:** `test_ac4_004_borrado_en_la_administracion`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - Un área activa `"Decanatura"`, la solicitante Sofía Solicitante de esa área y el bloque de la jornada de 08:10 a 09:40.
    - La validadora Valeria Vidal.
    - Las solicitudes A y B de Sofía, en revisión, para el lunes 2027-04-05 y el martes 2027-04-06.
    - Valeria rechaza las solicitudes A y B con el motivo `"La sala está ocupada por otra actividad."`.
    - Un administrador con acceso a `/admin/` y la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `POST` a `/admin/solicitudes/solicitud/<A>/delete/`, confirmando el borrado.
    - Realizar `POST` a `/admin/solicitudes/solicitud/` con la acción `delete_selected` sobre las solicitudes `#A` y `#B`, confirmando el borrado.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El borrado de la solicitud `#A` retorna código HTTP `403 Forbidden`.
    - En la base de datos siguen las solicitudes `#A`
    - y `#B`, las dos rechazadas.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_90
    - consultas_lectura:sum_90
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_90

#### Notas:
> El borrado en lote se prueba aparte del individual: en la administración de Django son caminos distintos, y el de lote puede borrar sin preguntar por cada fila. Se solapa con US-07 AC5-004 (ver AC4-003).
>
> Ajuste de salud: `8849f74` (US-15) hace que esta página lea también el check-out de cada bloque. No es código de US-11. De la subida sobre el objetivo en `485e6c5`, trae `consultas_db` y `consultas_lectura` +3 de los +3, `memoria_peak_mb` +31,3 de los +31,6 KB y `memoria_final_mb` +24,1 de los +24,6 KB. La baja de memoria de `ed1621b` ya está descontada. Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90` descuentan esa parte. Quitarlas cuando la métrica dé 100 sin ajuste.

### [AC4-005]
> **Firma Implementación:** `test_ac4_005_bloques_y_acompanantes_en_la_administracion`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - Un área activa `"Decanatura"`, la solicitante Sofía Solicitante de esa área y los bloques de la jornada de 08:10 a 09:40 y de 09:40 a 11:10.
    - La validadora Valeria Vidal.
    - La solicitud A de Sofía, en revisión, para el lunes 2027-04-05 con los dos bloques y la acompañante Carla Díaz.
    - Valeria rechaza la solicitud A con el motivo `"La sala está ocupada por otra actividad."`.
    - Un administrador con acceso a `/admin/` y la sesión iniciada en un cliente HTTP.
    - La validadora Valeria Vidal con la sesión iniciada en un segundo cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `POST` a `/admin/solicitudes/solicitudbloque/<id>/delete/` con el bloque de 08:10 a 09:40 de la solicitud `#A`, confirmando el borrado.
    - Realizar `POST` a `/admin/solicitudes/acompanante/<id>/change/` con la acompañante Carla Díaz y el nombre `"Otra Persona"`.
    - Realizar `POST` a `/admin/solicitudes/acompanante/<id>/delete/` con la acompañante Carla Díaz, confirmando el borrado.
    - Realizar `POST` a `/admin/agenda/bloque/<id>/change/` con el bloque de 09:40 a 11:10 y el horario de 09:45 a 11:05.
    - Como Valeria, realizar `GET` a `/validacion/historial/`
    - y leer el registro `#A`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - En la base de datos, la solicitud `#A` sigue con sus dos bloques
    - y con la acompañante Carla Díaz, con su nombre.
    - El registro `#A` muestra los bloques `08:10–09:40`
    - y `09:40–11:10`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión de los dos clientes HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - ===================

#### Notas:
> El registro muestra los bloques (AC2) y la solicitud original muestra los acompañantes (AC5): cambiarlos por separado cambia el registro aunque la solicitud no se toque. El caso no exige un código de respuesta, porque esas páginas pueden no existir; exige que nada cambie.
>
> Depende de ADR-G-26. Con las opciones 1 y 2, el caso queda como está; con la opción 3, se quitan los pasos que editan el bloque de la agenda.
>
> Desde `ed1621b` la página de `/admin/` exige «vigente desde» (ADR-G-34) y el caso lo envía con su valor actual. Sin ese dato el formulario se rechazaría y el caso pasaría sin haber probado nada. El caso falló desde `b706282` hasta `f01cb60`; `abe5dcb` dejó esas horas de solo lectura.

### [AC5-001]
> **Firma Implementación:** `test_ac5_001_apertura_de_la_solicitud_desde_su_registro`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - Un área activa `"Decanatura"`, la solicitante Sofía Solicitante de esa área, con el correo `sofia@uach.cl`, y los bloques de la jornada de 08:10 a 09:40 y de 09:40 a 11:10.
    - La validadora Valeria Vidal con la sesión iniciada en un cliente HTTP.
    - La solicitud A de Sofía, enviada con ese reloj, del área `"Decanatura"`, para el lunes 2027-04-05 con los dos bloques,
    - con el motivo `"Grabación de cápsula para el curso"`,
    - las observaciones `"Necesitamos el micrófono de solapa"`,
    - `2` personas en sala
    - y la acompañante Carla Díaz, con el correo `carla@uach.cl`.
    - Con el reloj en el martes 2027-03-02 a las 10:00, Valeria rechaza la solicitud A con el motivo `"La sala está ocupada por otra actividad."`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Valeria, realizar `GET` a `/validacion/historial/`
    - y leer el enlace del registro `#A`.
    - Realizar `GET` a la dirección de ese enlace.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El registro `#A` tiene un enlace a su solicitud.
    - La página del enlace retorna código HTTP `200 OK`.
    - Muestra a la solicitante, Sofía Solicitante,
    - con su correo `sofia@uach.cl`.
    - Muestra el área `"Decanatura"`.
    - Muestra la fecha de la reserva, `05/04/2027`.
    - Muestra los dos bloques, `08:10–09:40`
    - y `09:40–11:10`.
    - Muestra el motivo `"Grabación de cápsula para el curso"`.
    - Muestra las observaciones `"Necesitamos el micrófono de solapa"`.
    - Muestra las `2` personas en sala.
    - Muestra a la acompañante Carla Díaz,
    - con su correo `carla@uach.cl`.
    - Muestra la fecha y hora de envío, `01/03/2027 10:00`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - ===================

#### Notas:
> Flujo principal del criterio. «Completa» se lee como todos los datos que el solicitante envía en la solicitud (docs/uso.md, Historial, lista lo que muestra el detalle). La fecha de envío es distinta de la de resolución para que no se confundan. Supuesto: «tal como fue enviada» se prueba como «con lo que se envió»; el caso no cambia después datos relacionados (un área renombrada, la jornada), que es una lectura más exigente del criterio.

### [AC5-002]
> **Firma Implementación:** `test_ac5_002_enlaces_de_la_aprobada_y_de_la_que_perdio_el_bloque`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - Un área activa `"Decanatura"`, los solicitantes Sofía Solicitante y Tomás Torres de esa área y el bloque de la jornada de 08:10 a 09:40.
    - La validadora Valeria Vidal con la sesión iniciada en un cliente HTTP.
    - La solicitud A de Sofía, con el motivo `"Grabación de cápsula para el curso"`, en revisión, para el lunes 2027-04-05.
    - La solicitud B de Tomás, con el motivo `"Entrevista para el podcast de la facultad"`, en revisión, para la misma fecha y el mismo bloque.
    - Valeria aprueba la solicitud A y rechaza la solicitud B, que pedía el mismo bloque, con el motivo `"La sala está ocupada por otra actividad."`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Valeria, realizar `GET` a `/validacion/historial/`
    - y leer el enlace de los registros `#A` y `#B`.
    - Realizar `GET` a la dirección de cada enlace.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Las dos páginas retornan código HTTP `200 OK`.
    - La página abierta desde el registro `#A` es la de la solicitud `#A`,
    - con el motivo `"Grabación de cápsula para el curso"`.
    - La página abierta desde el registro `#B` es la de la solicitud `#B`,
    - con el motivo `"Entrevista para el podcast de la facultad"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_90

#### Notas:
> La solicitud que pierde un bloque en competencia lleva en su registro también el número de la que lo obtuvo (docs/uso.md, Historial): el caso comprueba que el enlace del registro abre la suya. Los motivos del solicitante son distintos para saber qué solicitud se abrió.
>
> Ajuste de salud: `8849f74` (US-15) hace que esta página lea también el check-out de cada bloque. No es código de US-11. De la subida sobre el objetivo en `485e6c5`, trae `memoria_peak_mb` +17,3 de los +17,7 KB y `memoria_final_mb` +17,4 de los +17,6 KB. Las etiquetas `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90` descuentan esa parte. Quitarlas cuando la métrica dé 100 sin ajuste.

### [AC5-003]
> **Firma Implementación:** `test_ac5_003_detalle_sin_sesion_o_sin_rol`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - Un área activa `"Decanatura"`, los solicitantes Sofía Solicitante y Tomás Torres de esa área y el bloque de la jornada de 08:10 a 09:40.
    - La validadora Valeria Vidal y el personal de apoyo Pablo Apoyo.
    - La solicitud A de Sofía, con el motivo `"Grabación de cápsula para el curso"`, en revisión, para el lunes 2027-04-05.
    - Valeria rechaza la solicitud A con el motivo `"La sala está ocupada por otra actividad."`.
    - Un cliente HTTP sin sesión, otro con la sesión de Tomás y otro con la de Pablo.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/validacion/historial/<A>/` con cada uno de los tres clientes.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Ninguna de las tres respuestas retorna código HTTP `200 OK`.
    - Ninguna de las tres respuestas muestra el motivo `"Grabación de cápsula para el curso"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión de los clientes HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - ===================

#### Notas:
> Riesgo de seguridad del mismo flujo: el detalle muestra los datos y los correos del solicitante y sus acompañantes. Es otra vista que la del historial (AC1-005), con su propio control de acceso.

### [AC5-004]
> **Firma Implementación:** `test_ac5_004_numero_de_solicitud_inexistente`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - Un área activa `"Decanatura"`, la solicitante Sofía Solicitante de esa área y el bloque de la jornada de 08:10 a 09:40.
    - La validadora Valeria Vidal con la sesión iniciada en un cliente HTTP.
    - La solicitud A de Sofía, en revisión, para el lunes 2027-04-05.
    - Valeria rechaza la solicitud A con el motivo `"La sala está ocupada por otra actividad."`.
    - Un número de solicitud que no existe, mayor que el de `#A`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Valeria, realizar `GET` a `/validacion/historial/<número>/` con ese número.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `404 Not Found`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - ===================

#### Notas:
> El número va en la dirección (docs/uso.md, Historial), así que cualquiera puede cambiarlo.

### [AC5-005]
> **Firma Implementación:** `test_ac5_005_datos_enviados_con_codigo_html`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - Un área activa `"Decanatura"`, la solicitante Sofía Solicitante de esa área y el bloque de la jornada de 08:10 a 09:40.
    - La validadora Valeria Vidal con la sesión iniciada en un cliente HTTP.
    - La solicitud A de Sofía, en revisión, para el lunes 2027-04-05, con el motivo `"<b>Grabación</b> de cápsula"`
    - y las observaciones `"<script>alert('x')</script> micrófono"`.
    - Valeria rechaza la solicitud A con el motivo `"La sala está ocupada por otra actividad."`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Valeria, realizar `GET` a `/validacion/historial/<A>/`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - El HTML no contiene la etiqueta `<b>Grabación</b>`
    - ni la etiqueta `<script>alert('x')</script>`.
    - La página muestra como texto el motivo `<b>Grabación</b> de cápsula`
    - y las observaciones `<script>alert('x')</script> micrófono`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_90

#### Notas:
> Riesgo de seguridad del mismo flujo: el motivo y las observaciones los escribe el solicitante y el detalle los muestra a quienes validan. El motivo y las observaciones son texto libre al solicitar (docs/uso.md, Solicitar una reserva).
>
> Ajuste de salud: `8849f74` (US-15) hace que esta página lea también el check-out de cada bloque. No es código de US-11. De la subida sobre el objetivo en `485e6c5`, trae `memoria_peak_mb` +11,6 de los +11,7 KB y `memoria_final_mb` +14,6 KB, más que los +14,2 que subió. Las etiquetas `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90` descuentan esa parte. Quitarlas cuando la métrica dé 100 sin ajuste.
