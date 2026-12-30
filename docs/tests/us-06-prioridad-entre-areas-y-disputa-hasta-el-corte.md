# Documentación de Pruebas: US-06: Prioridad entre áreas y disputa hasta el corte

## Historia de Usuario
> **Como** validador,
<br>
> **Quiero** que las solicitudes que compiten por un bloque esperen al corte del viernes antes de resolverlas,
<br>
> **Para** que gane la prioridad del área y no el orden de llegada.

> **Como** solicitante,
<br>
> **Quiero** saber si mi solicitud está en disputa y con quién,
<br>
> **Para** anticipar el resultado o coordinarme con un colega.

---

**Ruta Implementación:** `src/solicitudes/tests/test_prioridad_y_disputa.py`

## Criterios de Aceptación
- **AC1: Prioridad de cada área:** El administrador define la prioridad de cada área en la pestaña Áreas; 1 es la más alta y dos áreas pueden tener la misma. El cambio se refleja de inmediato en el orden de las disputas abiertas.
  - **[001]:** Edición de la prioridad de un área desde la pestaña Áreas (confirmar el flujo principal en que el administrador cambia la prioridad, que queda guardada y visible en el listado de áreas)
  - **[002]:** Campo de la prioridad en el formulario del área (garantizar que el administrador encuentra el campo etiquetado, con el valor vigente del área y con 1 como mínimo)
  - **[003]:** Dos áreas con la misma prioridad (asegurar que se puede dar a un área la prioridad que ya tiene otra, sin rechazarla ni cambiar la otra)
  - **[004]:** Prioridad vacía, fuera de la escala o no numérica (impedir que se guarde un valor que no se puede ordenar o que quede por encima de 1, aunque se eludan los controles del navegador)
  - **[005]:** Cambio de prioridad con una disputa abierta (verificar que el orden de la disputa que ve el validador se invierte con la prioridad nueva, sin volver a enviar las solicitudes)
- **AC2: Cuándo una solicitud está en disputa:** Una solicitud está en disputa cuando otra solicitud pendiente pide alguno de sus mismos bloques en la misma fecha. Una solicitud retirada o ya resuelta deja de contar.
  - **[001]:** Dos solicitudes pendientes por el mismo bloque y fecha (confirmar el flujo principal en que ambos solicitantes ven su solicitud en disputa)
  - **[002]:** Solicitudes de varios bloques que coinciden solo en uno (garantizar que basta un bloque en común para que haya disputa)
  - **[003]:** Solicitudes que coinciden solo en el bloque o solo en la fecha (impedir que se avise de una disputa que no existe)
  - **[004]:** Rival retirada, rechazada o aceptada y luego cancelada (verificar que una solicitud que ya no está pendiente deja de contar y la otra sale de la disputa)
- **AC3: Corte de cada fecha:** Cada fecha tiene un corte: el momento después del cual ya nadie puede pedirla (hoy, un viernes a las 10:00). Se calcula con los mismos parámetros del plazo para pedir, así que si el administrador los cambia, el corte cambia con ellos.
  - **[001]:** Corte de una fecha con los parámetros por defecto (confirmar que toda fecha de una misma semana tiene su corte en el viernes a las 10:00 que corresponde)
  - **[002]:** Solicitud enviada en el corte y un minuto después (verificar el límite exacto: en el corte la fecha todavía se puede pedir y después ya nadie puede)
  - **[003]:** Cambio del día, la hora y el desfase del plazo para pedir (garantizar que el corte de una disputa ya abierta se recalcula con los parámetros nuevos y no queda fijo)
  - **[004]:** Cortes antes y después del cambio de hora (asegurar que el corte es a las 10:00 de Chile en horario de verano y en horario de invierno)
- **AC4: Disputa ordenada con su corte para el validador:** El validador ve cada disputa con las solicitudes ordenadas por prioridad del área y, si empatan, por hora de envío, junto con la fecha y hora del corte.
  - **[001]:** Disputa entre áreas de distinta prioridad (confirmar el flujo principal en que el validador recibe la disputa por prioridad, y no por orden de llegada, con la fecha y hora de su corte)
  - **[002]:** Disputa entre áreas con la misma prioridad (verificar que el empate se resuelve por la hora de envío y no por el área ni por el nombre)
  - **[003]:** Disputas en fechas de semanas distintas (asegurar que cada disputa lleva el corte de su propia fecha y no uno común)
- **AC5: Aprobación de una disputa antes del corte:** Si el validador aprueba una solicitud en disputa antes del corte, el sistema le advierte que todavía puede llegar una de mayor prioridad y le pide confirmar. No se lo impide: la decisión es suya.
  - **[001]:** Advertencia y confirmación antes del corte (confirmar que el panel tiene lo necesario para advertir que puede llegar una de mayor prioridad y pedir la confirmación)
  - **[002]:** Aprobación confirmada antes del corte de la solicitud de menor prioridad (garantizar que el sistema no impide la decisión del validador, ni por el corte ni por la prioridad)
  - **[003]:** Disputa cuyo corte ya pasó (verificar que el panel recibe un corte vencido, para que no advierta de solicitudes que ya no pueden llegar)
- **AC6: Resolución inmediata de las solicitudes sin disputa:** Las solicitudes sin disputa se resuelven apenas llegan, como hoy.
  - **[001]:** Aprobación y rechazo de solicitudes sin disputa antes del corte (confirmar que se resuelven en el momento, sin esperar al corte)
  - **[002]:** Solicitud cuya rival se retiró (verificar que al terminar la disputa se aprueba como cualquier otra, sin exigir el motivo para una rival que ya no cuenta)
- **AC7: Rechazo de las demás solicitudes en disputa:** Al aprobar una solicitud en disputa, las demás se rechazan con un motivo que explica que el bloque se asignó a otra solicitud.
  - **[001]:** Aprobación en una disputa de tres solicitudes (confirmar que todas las demás quedan rechazadas y registran la solicitud que obtuvo el bloque)
  - **[002]:** Explicación que recibe el solicitante rechazado (garantizar que lee, en el correo y en Mis solicitudes, que el bloque se asignó a otra solicitud, aunque el validador no lo haya escrito)
- **AC8: Detalle de la disputa en Mis solicitudes:** En Mis solicitudes, cada bloque en disputa muestra quién más lo pidió (nombre y área), en qué orden quedan según la prioridad y desde cuándo se puede resolver.
  - **[001]:** Rivales de un bloque en disputa con su orden (confirmar el flujo principal en que el solicitante ve el nombre y el área de quienes pidieron el bloque, ordenados por prioridad)
  - **[002]:** Solicitud con varios bloques y rivales distintos en cada uno (garantizar que cada bloque muestra solo a quienes lo pidieron y que el bloque sin disputa no muestra a nadie)
  - **[003]:** Rivales con la misma prioridad (verificar que el solicitante ve el mismo desempate por hora de envío que ve el validador)
  - **[004]:** Momento desde el que se puede resolver la disputa (comprobar que el solicitante ve la fecha y la hora del corte como el momento desde el que se resuelve)
  - **[005]:** Otros datos personales de los rivales (impedir que se expongan el correo, el motivo o los acompañantes de otra solicitud, y que quien no compite vea la disputa)
- **AC9: Orden de referencia, sin intercambios:** El texto deja claro que ese orden es una referencia y que decide el validador. El sistema no ofrece intercambios entre solicitantes.
  - **[001]:** Texto que acompaña a la disputa (confirmar que el solicitante lee que el orden es una referencia y que la decisión no es automática)
  - **[002]:** Acciones disponibles en una solicitud en disputa (asegurar que solo se ofrece retirar la solicitud propia, y nada para intercambiar el bloque con otro solicitante)

---

## Casos de Prueba

### [AC1-001]
> **Firma Implementación:** `test_ac1_001_edicion_de_la_prioridad_de_un_area`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada en su cliente HTTP.
    - Área activa `"Educación Continua"` con prioridad 5.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar `POST` a `/configuracion/areas/` con `accion=editar`, el mismo nombre y prioridad `2`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta final retorna `200 OK` con el aviso `"Guardaste «Educación Continua»."`.
    - El área queda guardada con prioridad `2`.
    - El listado muestra `2` en la columna `"Prioridad"` de esa área.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de los clientes HTTP.
    - Eliminar el administrador y las áreas de prueba.
    - ===================

#### Notas:
> La pestaña Áreas se llama `"Unidades"` en la interfaz (ADR-P-01). Que solo el administrador pueda editar áreas lo prueba US-05 AC1-006.

### [AC1-002]
> **Firma Implementación:** `test_ac1_002_campo_de_la_prioridad_en_el_formulario`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada en su cliente HTTP.
    - Área activa `"Educación Continua"` con prioridad 5.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/configuracion/areas/` y leer el formulario de edición del área.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Existe un `<label>` con el texto `"Prioridad (1 es la más alta)"`
    - que contiene el `<input name="prioridad">`
    - el cual es numérico (`type="number"`), obligatorio y con `1` como mínimo
    - y trae el valor vigente del área, `5`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de los clientes HTTP.
    - Eliminar el administrador y las áreas de prueba.
    - ===================

#### Notas:
> La etiqueta envuelve al control, así que no necesita `for`. El criterio no fija su texto: el caso exige que diga en qué sentido va la escala.

### [AC1-003]
> **Firma Implementación:** `test_ac1_003_dos_areas_con_la_misma_prioridad`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada en su cliente HTTP.
    - Áreas activas `"Decanatura"` (prioridad 1) y `"Educación Continua"` (prioridad 5).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar `POST` a `/configuracion/areas/` con `accion=editar` y prioridad `1` para `"Educación Continua"`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta final muestra el aviso `"Guardaste «Educación Continua»."`.
    - `"Educación Continua"` queda con prioridad `1`.
    - `"Decanatura"` conserva su prioridad `1`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de los clientes HTTP.
    - Eliminar el administrador y las áreas de prueba.
    - ===================

#### Notas:
>

### [AC1-004]
> **Firma Implementación:** `test_ac1_004_prioridad_invalida`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada en su cliente HTTP.
    - Área activa `"Educación Continua"` con prioridad 5.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar `POST` con `accion=editar` y la prioridad vacía, `0`, `-1`, `100`, `1.5` y `"alta"`, una vez cada una.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Ninguna respuesta muestra el aviso `"Guardaste «Educación Continua»."`.
    - Todas terminan el aviso con `"No se guardó nada."`.
    - El área conserva la prioridad `5`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de los clientes HTTP.
    - Eliminar el administrador y las áreas de prueba.
    - ===================

#### Notas:
> El criterio solo fija que 1 es la más alta. El máximo de 99 lo decidió ADR-05-05.

### [AC1-005]
> **Firma Implementación:** `test_ac1_005_cambio_de_prioridad_con_una_disputa_abierta`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Áreas activas `"Decanatura"` (prioridad 1) y `"Educación Continua"` (prioridad 5).
    - Una solicitud pendiente de cada área por el bloque de las 08:10 del miércoles 2027-04-07.
    - Administrador y validador, cada uno con sesión iniciada en su cliente HTTP.
    - Orden de la disputa en el panel antes del cambio: primero la de `"Decanatura"`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar `POST` a `/configuracion/areas/` con `accion=editar` y prioridad `9` para `"Decanatura"`.
    - Realizar `GET` a `/validador/` y leer los datos del panel.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Las dos solicitudes siguen pendientes por el mismo bloque y fecha.
    - Ordenadas por prioridad, la de `"Educación Continua"` queda primero.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Restaurar el reloj.
    - Cerrar sesión y limpiar cookies de los clientes HTTP.
    - Eliminar las solicitudes, los usuarios y las áreas de prueba.
    - ===================

#### Notas:
> «De inmediato» se interpreta como la siguiente carga del panel, sin reenviar solicitudes ni reiniciar nada. La lectura del panel va en Ejecución porque el criterio es lo que ve el validador. El orden y el dibujo de la disputa los hace el componente en el navegador (ADR-G-13): el test ordena con los datos que entrega el servidor.
>
> Costo explicado: `ca92549` (#86) suma 2 consultas (28 a 30) y 0,084 MB de memoria pico, porque el panel entrega el corte de cada fecha y las áreas que pueden pedir cada bloque (AC3 a AC5).

### [AC2-001]
> **Firma Implementación:** `test_ac2_001_mismo_bloque_y_misma_fecha`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Área activa `"Decanatura"`.
    - Solicitud pendiente de `"Rosa Pérez"` por el bloque de las 08:10 del miércoles 2027-04-07.
    - Solicitud pendiente de `"Luis Soto"`, enviada después, por el mismo bloque y fecha.
    - Un cliente HTTP con sesión iniciada por cada solicitante.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/solicitar/mis-solicitudes/` como cada solicitante y leer la fila de su solicitud.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La fila de `"Rosa Pérez"` avisa `"Hay más de una solicitud para este horario."`.
    - La fila de `"Luis Soto"` muestra el mismo aviso.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Restaurar el reloj.
    - Cerrar sesión y limpiar cookies de los clientes HTTP.
    - Eliminar las solicitudes, los usuarios y las áreas de prueba.
    - ===================

#### Notas:
> La disputa se observa en Mis solicitudes, donde la calcula el servidor. El agrupamiento en el panel del validador lo prueba US-07 AC2.

### [AC2-002]
> **Firma Implementación:** `test_ac2_002_coincidencia_en_uno_de_varios_bloques`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Área activa `"Decanatura"`.
    - Solicitud pendiente de `"Rosa Pérez"` por los bloques de las 08:10 y 09:40 del miércoles 2027-04-07.
    - Solicitud pendiente de `"Luis Soto"` por los bloques de las 09:40 y 11:10 de la misma fecha.
    - `"Rosa Pérez"` con sesión iniciada en su cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/solicitar/mis-solicitudes/` como `"Rosa Pérez"` y leer la fila de su solicitud.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La fila muestra los bloques `08:10 – 09:40` y `09:40 – 11:10`.
    - La fila avisa `"Hay más de una solicitud para este horario."`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Restaurar el reloj.
    - Cerrar sesión y limpiar cookies de los clientes HTTP.
    - Eliminar las solicitudes, los usuarios y las áreas de prueba.
    - ===================

#### Notas:
>

### [AC2-003]
> **Firma Implementación:** `test_ac2_003_coincidencia_solo_en_el_bloque_o_en_la_fecha`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Área activa `"Decanatura"`.
    - Solicitud pendiente de `"Rosa Pérez"` por el bloque de las 08:10 del miércoles 2027-04-07.
    - Solicitud pendiente de `"Luis Soto"` por el mismo bloque, una semana después.
    - Solicitud pendiente de `"Ana Díaz"` por el bloque de las 09:40 del miércoles 2027-04-07.
    - `"Rosa Pérez"` con sesión iniciada en su cliente HTTP.
    - Parámetros del sistema con valores por defecto (`Parametros.cargar()`).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/solicitar/mis-solicitudes/` como `"Rosa Pérez"` y leer la fila de su solicitud.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La fila dice `"En revisión por la Oficina"`.
    - La fila no avisa de ninguna disputa.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Restaurar el reloj.
    - Cerrar sesión y limpiar cookies de los clientes HTTP.
    - Eliminar las solicitudes, los usuarios y las áreas de prueba.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Baja
7. **Observación QA (Comentario):**
    - Defecto real desde `ca92549` hasta hoy (`485e6c5`): la pestaña Próximas de Mis solicitudes lee `Parametros` para calcular el corte de cada solicitud, aunque ninguna esté en disputa. El corte solo se muestra en las que lo están.
    - Causa: en `src/solicitudes/views.py`, `_contexto_historial` llama a `Parametros.cargar()` siempre que la vista es `proximas`.
    - Corrección: leer los parámetros y calcular el corte solo si alguna solicitud de la página tiene `en_disputa`.
    - Impacto: solo de rendimiento, una consulta de más en cada carga sin disputas. No cambia lo que se ve.
8. **Etiquetas:**
    - consultas_db:sum_60
    - consultas_lectura:sum_80
    - memoria_peak_mb:sum_50
    - memoria_final_mb:sum_80

#### Notas:
> Ajuste de salud: Mis solicitudes suma 3 lecturas por el aviso de confirmación (`2205b5c`, #74, y `e3aaafc`, #82, US-03) y memoria por el check-out de cada bloque (`8849f74`, #83, US-15). Los ajustes descuentan esa parte. Quitarlos cuando la métrica dé 100 sin ellos. El `INSERT` de la fila de `Parametros` ya no se mide, porque el Setup la crea: hay que recalcular los ajustes en el ciclo siguiente. La lectura restante es la del plazo de la disputa, evitable aquí (Observación QA de este caso).

### [AC2-004]
> **Firma Implementación:** `test_ac2_004_rival_retirada_o_resuelta`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Área activa `"Decanatura"`.
    - `"Rosa Pérez"` con sesión iniciada y tres solicitudes pendientes por el bloque de las 08:10: miércoles 2027-04-07, jueves 2027-04-08 y viernes 2027-04-09.
    - Una solicitud rival de `"Luis Soto"` en cada una de esas fechas, por el mismo bloque.
    - La del viernes la aceptó el validador antes de que `"Rosa Pérez"` enviara la suya, y `"Luis Soto"` la canceló.
    - Las tres filas de `"Rosa Pérez"` antes del cambio: en disputa la del miércoles y la del jueves, y no la del viernes.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Retirar como `"Luis Soto"` la solicitud del miércoles.
    - Rechazar como validador la solicitud de `"Luis Soto"` del jueves.
    - Realizar `GET` a `/solicitar/mis-solicitudes/` como `"Rosa Pérez"` y leer las filas de sus solicitudes.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Las tres filas dicen `"En revisión por la Oficina"`.
    - Ninguna de las tres filas avisa de una disputa.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Restaurar el reloj.
    - Cerrar sesión y limpiar cookies de los clientes HTTP.
    - Eliminar las solicitudes, los usuarios y las áreas de prueba.
    - ===================

#### Notas:
> Una rival aceptada solo convive con una pendiente si después se canceló: al aceptarla, las demás se rechazan (AC7).

### [AC3-001]
> **Firma Implementación:** `test_ac3_001_corte_con_los_parametros_por_defecto`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00 y parámetros por defecto: viernes a las 10:00, con 1 semana de desfase.
    - Área activa `"Decanatura"`.
    - Solicitudes pendientes por el bloque de las 08:10 del lunes 2027-04-05, el miércoles 2027-04-07 y el viernes 2027-04-09.
    - Validador con sesión iniciada en su cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/validador/` y leer los datos del panel.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El corte del lunes 2027-04-05 es el viernes 2027-03-26 a las 10:00.
    - El corte del miércoles 2027-04-07 es el mismo.
    - El corte del viernes 2027-04-09 es el mismo.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Restaurar el reloj.
    - Cerrar sesión y limpiar cookies de los clientes HTTP.
    - Eliminar las solicitudes, los usuarios y las áreas de prueba.
    - ===================

#### Notas:
> Con 1 semana de desfase, entre la semana del corte y la semana pedida queda una semana completa.

### [AC3-002]
> **Firma Implementación:** `test_ac3_002_solicitud_en_el_corte_y_un_minuto_despues`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el viernes 2027-03-26 a las 09:50, diez minutos antes del corte del miércoles 2027-04-07.
    - Área activa `"Decanatura"`.
    - Dos solicitantes, `"Rosa Pérez"` y `"Luis Soto"`, con el asistente en el último paso para el bloque de las 08:10 de esa fecha.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Mover el reloj a las 10:00 y enviar la solicitud de `"Rosa Pérez"`.
    - Mover el reloj a las 10:01 y enviar la solicitud de `"Luis Soto"`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La solicitud de `"Rosa Pérez"` queda registrada y pendiente.
    - La de `"Luis Soto"` no se registra: la fecha ya no se puede pedir.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Restaurar el reloj.
    - Cerrar sesión y limpiar cookies de los clientes HTTP.
    - Eliminar las solicitudes, los usuarios y las áreas de prueba.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_90
    - consultas_lectura:sum_90
    - memoria_peak_mb:sum_60
    - memoria_final_mb:sum_70

#### Notas:
> «El momento después del cual ya nadie puede pedirla»: el corte mismo todavía sirve para pedir.
>
> Ajuste de salud: el envío del asistente suma 23 lecturas de otras historias: `63c714a` (#60) +2, `7770bef` (#65, US-05) +6, `758fc2d` (#69, US-04) +14 y `e3aaafc` (#82, US-03) +1. `758fc2d` trae además 0,013 MB de memoria pico y 0,019 MB de memoria final. Los ajustes descuentan esa parte. `duracion_ejecucion` sube por las mismas consultas y no se ajusta, porque su serie oscila. Quitarlos cuando la métrica dé 100 sin ellos.

### [AC3-003]
> **Firma Implementación:** `test_ac3_003_cambio_de_los_parametros_del_plazo`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Área activa `"Decanatura"`.
    - Dos solicitudes pendientes por el bloque de las 08:10 del miércoles 2027-04-07, con su corte el viernes 2027-03-26 a las 10:00.
    - Administrador y validador, cada uno con sesión iniciada en su cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Guardar en Reglas el jueves como día límite, las `15:30` como hora y un desfase mínimo de `2` semanas.
    - Realizar `GET` a `/validador/` y leer los datos del panel.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Los tres parámetros quedaron guardados.
    - El corte de la fecha en disputa pasó al jueves 2027-03-18 a las 15:30.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Restaurar los parámetros originales.
    - Restaurar el reloj.
    - Cerrar sesión y limpiar cookies de los clientes HTTP.
    - Eliminar las solicitudes, los usuarios y las áreas de prueba.
    - ===================

#### Notas:
> Los tres parámetros se cambian juntos: si el corte dejara de seguir a uno, el resultado sería otro.

### [AC3-004]
> **Firma Implementación:** `test_ac3_004_corte_antes_y_despues_del_cambio_de_hora`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Área activa `"Decanatura"`.
    - Solicitudes pendientes por el bloque de las 08:10 del lunes 2027-04-12 y del lunes 2027-04-19.
    - Validador con sesión iniciada en su cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/validador/` y leer los datos del panel.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El corte del lunes 2027-04-12 es el viernes 2027-04-02 a las 10:00 en horario de verano (`-03:00`).
    - El corte del lunes 2027-04-19 es el viernes 2027-04-09 a las 10:00 en horario de invierno (`-04:00`).
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Restaurar el reloj.
    - Cerrar sesión y limpiar cookies de los clientes HTTP.
    - Eliminar las solicitudes, los usuarios y las áreas de prueba.
    - ===================

#### Notas:
> En 2027 el horario de verano de Chile termina el sábado 3 de abril a medianoche.

### [AC4-001]
> **Firma Implementación:** `test_ac4_001_disputa_entre_areas_de_distinta_prioridad`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Áreas activas `"Decanatura"` (prioridad 1), `"Posgrado"` (prioridad 3) y `"Educación Continua"` (prioridad 5).
    - Una solicitud pendiente de cada área por el bloque de las 08:10 del miércoles 2027-04-07, enviadas de la prioridad más baja a la más alta.
    - Validador con sesión iniciada en su cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/validador/` y leer los datos del panel.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Las tres solicitudes están en el mismo bloque y fecha.
    - Ordenadas por la prioridad de su área quedan `"Decanatura"`, `"Posgrado"` y `"Educación Continua"`.
    - El panel trae el corte de esa fecha: viernes 2027-03-26 a las 10:00.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Restaurar el reloj.
    - Cerrar sesión y limpiar cookies de los clientes HTTP.
    - Eliminar las solicitudes, los usuarios y las áreas de prueba.
    - ===================

#### Notas:
> El orden y el dibujo de la disputa los hace el componente en el navegador (ADR-G-13): el test ordena con los datos que entrega el servidor.

### [AC4-002]
> **Firma Implementación:** `test_ac4_002_empate_de_prioridad`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Áreas activas `"Decanatura"` y `"Posgrado"`, las dos con prioridad 2.
    - Solicitud pendiente de `"Posgrado"` por el bloque de las 08:10 del miércoles 2027-04-07, enviada a las 15:00.
    - Solicitud pendiente de `"Decanatura"` por el mismo bloque y fecha, enviada a las 15:20.
    - Validador con sesión iniciada en su cliente HTTP.
    - Parámetros del sistema con valores por defecto (`Parametros.cargar()`).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/validador/` y leer los datos del panel.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Las dos solicitudes traen la misma prioridad.
    - La de `"Posgrado"`, enviada antes, queda primero.
    - Cada una muestra su hora de envío: `15:00` y `15:20`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Restaurar el reloj.
    - Cerrar sesión y limpiar cookies de los clientes HTTP.
    - Eliminar las solicitudes, los usuarios y las áreas de prueba.
    - ===================
8. **Etiquetas:**
    - memoria_peak_mb:sum_20
    - memoria_final_mb:sum_20

#### Notas:
> `"Decanatura"` se crea primero y va antes en el alfabeto: si el desempate usara el área, quedaría primera. El orden y el dibujo de la disputa los hace el componente en el navegador (ADR-G-13): el test ordena con los datos que entrega el servidor.
>
> Costo explicado: `ca92549` (#86) suma 2 lecturas y 0,105 MB de memoria pico, porque el panel entrega el corte de cada fecha y las áreas que pueden pedir cada bloque.
>
> Ajuste de salud: `2205b5c` (#74), `8849f74` (#83, US-15) y `ed1621b` (#87, US-18) traen el 22 % de la subida de la memoria pico, y `8849f74` el 24 % de la final. Los ajustes `sum_20` descuentan esa parte. Quitarlos cuando la métrica dé 100 sin ellos.

### [AC4-003]
> **Firma Implementación:** `test_ac4_003_disputas_en_semanas_distintas`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Áreas activas `"Decanatura"` (prioridad 1) y `"Educación Continua"` (prioridad 5).
    - Una solicitud pendiente de cada área por el bloque de las 08:10 del miércoles 2027-03-24.
    - Una solicitud pendiente de cada área por el mismo bloque del miércoles 2027-04-07.
    - Validador con sesión iniciada en su cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/validador/` y leer los datos del panel.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El corte de la disputa del 2027-03-24 es el viernes 2027-03-12 a las 10:00.
    - El corte de la disputa del 2027-04-07 es el viernes 2027-03-26 a las 10:00.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Restaurar el reloj.
    - Cerrar sesión y limpiar cookies de los clientes HTTP.
    - Eliminar las solicitudes, los usuarios y las áreas de prueba.
    - ===================

#### Notas:
>

### [AC5-001]
> **Firma Implementación:** `test_ac5_001_advertencia_y_confirmacion_antes_del_corte`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Áreas activas `"Decanatura"` (prioridad 1) y `"Educación Continua"` (prioridad 5).
    - Una solicitud pendiente de cada área por el bloque de las 08:10 del miércoles 2027-04-07.
    - Validador con sesión iniciada en su cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/validador/` y leer los datos y el HTML del panel.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El corte de la fecha en disputa es posterior a la hora actual.
    - El panel trae la advertencia `"todavía puede llegar otra solicitud"`
    - y la completa con `"con más prioridad."` cuando un área con más prioridad puede pedir el bloque.
    - El panel trae el botón `"Confirmar"`, que aprueba, y el botón `"Volver"`, que no resuelve.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Restaurar el reloj.
    - Cerrar sesión y limpiar cookies de los clientes HTTP.
    - Eliminar las solicitudes, los usuarios y las áreas de prueba.
    - ===================

#### Notas:
> La advertencia y la confirmación las muestra el navegador (ADR-G-13): el test comprueba que el panel recibe el corte y trae el texto y los botones, no que aparezcan al pulsar «Aprobar a …». Si ninguna área activa con más prioridad puede pedir el bloque, la advertencia sale sin «con más prioridad»: el criterio no distingue ese caso.

### [AC5-002]
> **Firma Implementación:** `test_ac5_002_aprobacion_antes_del_corte_de_la_menor_prioridad`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Áreas activas `"Decanatura"` (prioridad 1) y `"Educación Continua"` (prioridad 5).
    - Una solicitud pendiente de cada área por el bloque de las 08:10 del miércoles 2027-04-07.
    - Validador con sesión iniciada en su cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Aprobar la solicitud de `"Educación Continua"` con el motivo `"El bloque se asignó a otra solicitud."`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna `200 OK` con `{"ok": true}`.
    - La solicitud de `"Educación Continua"` queda aceptada.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Restaurar el reloj.
    - Cerrar sesión y limpiar cookies de los clientes HTTP.
    - Eliminar las solicitudes, los usuarios y las áreas de prueba.
    - ===================

#### Notas:
> Las demás solicitudes de la disputa se comprueban en AC7-001.

### [AC5-003]
> **Firma Implementación:** `test_ac5_003_disputa_con_el_corte_vencido`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Áreas activas `"Decanatura"` (prioridad 1) y `"Educación Continua"` (prioridad 5).
    - Una solicitud pendiente de cada área por el bloque de las 08:10 del miércoles 2027-04-07.
    - Reloj movido al viernes 2027-03-26 a las 10:01, un minuto después del corte.
    - Validador con sesión iniciada en su cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/validador/` y leer los datos del panel.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Las dos solicitudes siguen en disputa.
    - El corte de la fecha es el viernes 2027-03-26 a las 10:00, anterior a la hora actual.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Restaurar el reloj.
    - Cerrar sesión y limpiar cookies de los clientes HTTP.
    - Eliminar las solicitudes, los usuarios y las áreas de prueba.
    - ===================

#### Notas:
> Con el corte vencido, el navegador no muestra la advertencia (ADR-G-13): el test comprueba el dato con que lo decide.

### [AC6-001]
> **Firma Implementación:** `test_ac6_001_resolucion_sin_disputa_antes_del_corte`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Área activa `"Decanatura"`.
    - Dos solicitudes pendientes sin disputa del miércoles 2027-04-07: una por el bloque de las 08:10 y otra por el de las 09:40.
    - Validador con sesión iniciada en su cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Aprobar la primera sin escribir un motivo.
    - Rechazar la segunda con el motivo `"La sala estará en mantención."`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Las dos respuestas retornan `200 OK` con `{"ok": true}`.
    - La primera queda aceptada y la segunda rechazada, con la hora de resolución de ese momento: 2027-03-10 a las 15:00.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Restaurar el reloj.
    - Cerrar sesión y limpiar cookies de los clientes HTTP.
    - Eliminar las solicitudes, los usuarios y las áreas de prueba.
    - ===================

#### Notas:
> El corte de esa fecha es el viernes 2027-03-26: las dos se resuelven 16 días antes.

### [AC6-002]
> **Firma Implementación:** `test_ac6_002_solicitud_cuya_rival_se_retiro`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Área activa `"Decanatura"`.
    - Dos solicitudes pendientes, de `"Rosa Pérez"` y `"Luis Soto"`, por el bloque de las 08:10 del miércoles 2027-04-07.
    - `"Luis Soto"` retiró la suya desde Mis solicitudes.
    - Validador con sesión iniciada en su cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Aprobar la solicitud de `"Rosa Pérez"` sin escribir un motivo.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna `200 OK` con `{"ok": true}`.
    - La solicitud de `"Rosa Pérez"` queda aceptada.
    - La de `"Luis Soto"` sigue retirada.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Restaurar el reloj.
    - Cerrar sesión y limpiar cookies de los clientes HTTP.
    - Eliminar las solicitudes, los usuarios y las áreas de prueba.
    - ===================

#### Notas:
>

### [AC7-001]
> **Firma Implementación:** `test_ac7_001_aprobacion_en_una_disputa_de_tres`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Áreas activas `"Decanatura"` (prioridad 1) y `"Educación Continua"` (prioridad 5).
    - Tres solicitudes pendientes por el bloque de las 08:10 del miércoles 2027-04-07: una de `"Decanatura"` y dos de `"Educación Continua"`.
    - Validador con sesión iniciada en su cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Aprobar la solicitud de `"Decanatura"` con el motivo `"El bloque se asignó a otra solicitud."`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La solicitud de `"Decanatura"` queda aceptada.
    - Las otras dos quedan rechazadas con ese motivo.
    - Las dos registran que el bloque se asignó a la solicitud de `"Decanatura"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Restaurar el reloj.
    - Cerrar sesión y limpiar cookies de los clientes HTTP.
    - Eliminar las solicitudes, los usuarios y las áreas de prueba.
    - ===================

#### Notas:
> Qué pasa con las solicitudes que no compiten lo prueba US-07 AC3-001.

### [AC7-002]
> **Firma Implementación:** `test_ac7_002_explicacion_que_recibe_el_solicitante_rechazado`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Áreas activas `"Decanatura"` (prioridad 1) y `"Educación Continua"` (prioridad 5).
    - Solicitud pendiente de `"Rosa Pérez"`, de `"Educación Continua"`, por el bloque de las 08:10 del miércoles 2027-04-07.
    - Solicitud pendiente de `"Luis Soto"`, de `"Decanatura"`, por el mismo bloque y fecha.
    - Validador y `"Rosa Pérez"`, cada uno con sesión iniciada en su cliente HTTP, y bandeja de correo vacía.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Aprobar la solicitud de `"Luis Soto"` con un motivo que no explica la asignación: `"Decisión de la jefatura."`.
    - Realizar `GET` a `/solicitar/mis-solicitudes/` como `"Rosa Pérez"` y leer la fila de su solicitud.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La solicitud de `"Rosa Pérez"` queda rechazada.
    - El correo que recibe `"Rosa Pérez"` dice `"Uno o más de esos bloques se asignaron a otra solicitud."`.
    - La fila de su solicitud también dice que el bloque se asignó a otra solicitud.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Restaurar el reloj.
    - Cerrar sesión y limpiar cookies de los clientes HTTP.
    - Eliminar las solicitudes, los usuarios y las áreas de prueba.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Media
7. **Observación QA (Comentario):**
    - Defecto real desde `124ae67` hasta hoy (`485e6c5`): al rechazar una solicitud porque otra obtuvo el bloque, Mis solicitudes muestra solo el motivo que escribió el validador. Si ese motivo no lo explica, la fila no dice que el bloque se asignó a otra solicitud. El correo sí lo dice.
    - Causa: `src/solicitudes/templates/solicitudes/_tabla_historial.html` muestra `motivo_resolucion` y no usa `asignada_a`, que ya guarda la solicitud que obtuvo el bloque.
    - Corrección: en la fila de una rechazada con `asignada_a`, agregar la frase del correo (`"Uno o más de esos bloques se asignaron a otra solicitud."`), sin nombrar a la otra persona.
    - Impacto: quien no lee el correo no sabe que perdió el bloque frente a otra solicitud y puede creer que la suya tenía un problema.

#### Notas:
> Supuesto: la explicación no puede depender de lo que escriba el validador, porque el criterio dice que el motivo explica que el bloque se asignó a otra solicitud. US-07 AC4 pide que el validador escriba el motivo y no dice qué debe contener.
>
> Depende de ADR-06-01. La decisión dice si la explicación la agrega el sistema también en Mis solicitudes, si basta con el correo o si la escribe el validador.
>
> Vigilar en producción (ADR-G-38): la aplicación todavía no cumple este caso. CI lo omite para no frenar la publicación; en local y en las mediciones se ejecuta y falla.

### [AC8-001]
> **Firma Implementación:** `test_ac8_001_rivales_de_un_bloque_con_su_orden`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Áreas activas `"Decanatura"` (prioridad 1), `"Posgrado"` (prioridad 3) y `"Educación Continua"` (prioridad 5).
    - Solicitudes pendientes por el bloque de las 08:10 del miércoles 2027-04-07, enviadas en este orden: `"Luis Soto"` (`"Educación Continua"`), `"Rosa Pérez"` (`"Posgrado"`) y `"Ana Díaz"` (`"Decanatura"`).
    - `"Rosa Pérez"` con sesión iniciada en su cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/solicitar/mis-solicitudes/` como `"Rosa Pérez"` y leer la fila de su solicitud.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La fila nombra a `"Ana Díaz"` con su área `"Decanatura"`.
    - La fila nombra a `"Luis Soto"` con su área `"Educación Continua"`.
    - El orden es `"Ana Díaz"`, `"Rosa Pérez"` y `"Luis Soto"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Restaurar el reloj.
    - Cerrar sesión y limpiar cookies de los clientes HTTP.
    - Eliminar las solicitudes, los usuarios y las áreas de prueba.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: Mis solicitudes avisa que hay disputa, pero no nombra a los rivales. El código lo hace a propósito (lo dicen un comentario de `_tabla_historial.html` y `docs/diagramas.md`), y el criterio pide lo contrario. Supuesto: la solicitante aparece en la lista con su nombre.
>
> Depende de ADR-06-02. La decisión dice si la fila nombra a los rivales, si muestra solo su área o si no dice nada de ellos.

### [AC8-002]
> **Firma Implementación:** `test_ac8_002_varios_bloques_con_rivales_distintos`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Áreas activas `"Decanatura"` (prioridad 1) y `"Educación Continua"` (prioridad 5).
    - Solicitud pendiente de `"Rosa Pérez"` por los bloques de las 08:10, 09:40 y 11:10 del miércoles 2027-04-07.
    - Solicitud pendiente de `"Luis Soto"` por el bloque de las 08:10 y otra de `"Ana Díaz"` por el de las 09:40, en la misma fecha.
    - `"Rosa Pérez"` con sesión iniciada en su cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/solicitar/mis-solicitudes/` como `"Rosa Pérez"` y leer la fila de su solicitud.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El bloque de las 08:10 nombra a `"Luis Soto"` y no a `"Ana Díaz"`.
    - El bloque de las 09:40 nombra a `"Ana Díaz"` y no a `"Luis Soto"`.
    - El bloque de las 11:10 no nombra a ninguno de los dos.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Restaurar el reloj.
    - Cerrar sesión y limpiar cookies de los clientes HTTP.
    - Eliminar las solicitudes, los usuarios y las áreas de prueba.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: Mis solicitudes avisa que hay disputa, pero no nombra a los rivales. El test busca a los rivales dentro del elemento `<li>` de cada bloque; si la interfaz los pone en otro lugar, se ajusta la lectura.
>
> Depende de ADR-06-02. La decisión dice si la fila nombra a los rivales, si muestra solo su área o si no dice nada de ellos.

### [AC8-003]
> **Firma Implementación:** `test_ac8_003_rivales_con_la_misma_prioridad`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Áreas activas `"Decanatura"` y `"Posgrado"`, las dos con prioridad 2.
    - Solicitud pendiente de `"Luis Soto"` (`"Posgrado"`) por el bloque de las 08:10 del miércoles 2027-04-07, enviada a las 15:00.
    - Solicitud pendiente de `"Rosa Pérez"` (`"Decanatura"`) por el mismo bloque y fecha, enviada a las 15:20.
    - `"Rosa Pérez"` con sesión iniciada en su cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/solicitar/mis-solicitudes/` como `"Rosa Pérez"` y leer la fila de su solicitud.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - `"Luis Soto"`, que envió antes, queda primero y `"Rosa Pérez"` después.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Restaurar el reloj.
    - Cerrar sesión y limpiar cookies de los clientes HTTP.
    - Eliminar las solicitudes, los usuarios y las áreas de prueba.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: Mis solicitudes avisa que hay disputa, pero no nombra a los rivales. El criterio dice «según la prioridad» y no nombra el empate. Supuesto: se desempata como en AC4, por hora de envío.
>
> Depende de ADR-06-02. La decisión dice si la fila nombra a los rivales, si muestra solo su área o si no dice nada de ellos.

### [AC8-004]
> **Firma Implementación:** `test_ac8_004_desde_cuando_se_puede_resolver`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Áreas activas `"Decanatura"` (prioridad 1) y `"Educación Continua"` (prioridad 5).
    - Solicitudes pendientes de `"Rosa Pérez"` y `"Luis Soto"` por el bloque de las 08:10 del miércoles 2027-04-07.
    - `"Rosa Pérez"` con sesión iniciada en su cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/solicitar/mis-solicitudes/` como `"Rosa Pérez"` y leer la fila de su solicitud.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La fila muestra la fecha y la hora del corte: `viernes 26/03` a las `10:00`
    - y dice que desde ese momento se puede resolver.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Restaurar el reloj.
    - Cerrar sesión y limpiar cookies de los clientes HTTP.
    - Eliminar las solicitudes, los usuarios y las áreas de prueba.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Media
7. **Observación QA (Comentario):**
    - Defecto real desde `9cf198f` hasta hoy (`485e6c5`): la fila de una solicitud en disputa muestra la fecha y la hora del corte solo como `"Plazo para pedirlo"`. No dice que desde ese momento se puede resolver.
    - Causa: el texto de la disputa en `src/solicitudes/templates/solicitudes/_tabla_historial.html` presenta el corte solo como el límite para pedir el bloque.
    - Corrección: agregar a ese texto que la disputa se puede resolver desde esa fecha y hora.
    - Impacto: el solicitante ve la fecha, pero no sabe que es también desde cuándo puede esperar una respuesta.

#### Notas:
> Supuesto: «desde cuándo se puede resolver» es el corte, como la espera que pide la historia. AC5 deja que el validador resuelva antes, así que no es un bloqueo. Hoy la fila presenta el corte solo como `"Plazo para pedirlo"`.
>
> Vigilar en producción (ADR-G-38): la aplicación todavía no cumple este caso. CI lo omite para no frenar la publicación; en local y en las mediciones se ejecuta y falla.

### [AC8-005]
> **Firma Implementación:** `test_ac8_005_otros_datos_de_los_rivales`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Áreas activas `"Decanatura"` (prioridad 1) y `"Educación Continua"` (prioridad 5).
    - Solicitud pendiente de `"Rosa Pérez"` por el bloque de las 08:10 del miércoles 2027-04-07.
    - Solicitud pendiente de `"Luis Soto"` por el mismo bloque y fecha, con el motivo `"Entrevista confidencial"` y la acompañante `"Eva Mora"`.
    - Solicitud pendiente de `"Ana Díaz"` por el bloque de las 09:40 de esa fecha, que nadie más pide.
    - `"Rosa Pérez"` y `"Ana Díaz"`, cada una con sesión iniciada en su cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/solicitar/mis-solicitudes/` como `"Rosa Pérez"` y como `"Ana Díaz"`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La página de `"Rosa Pérez"` nombra a `"Luis Soto"`
    - pero no muestra su correo, su motivo ni su acompañante.
    - La página de `"Ana Díaz"` no nombra a `"Rosa Pérez"` ni a `"Luis Soto"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Restaurar el reloj.
    - Cerrar sesión y limpiar cookies de los clientes HTTP.
    - Eliminar las solicitudes, los usuarios y las áreas de prueba.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: Mis solicitudes avisa que hay disputa, pero no nombra a los rivales. El criterio limita lo que se muestra a nombre y área.
>
> Depende de ADR-06-02. La decisión dice si la fila nombra a los rivales, si muestra solo su área o si no dice nada de ellos.

### [AC9-001]
> **Firma Implementación:** `test_ac9_001_texto_que_acompana_a_la_disputa`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Áreas activas `"Decanatura"` (prioridad 1) y `"Educación Continua"` (prioridad 5).
    - Solicitudes pendientes de `"Rosa Pérez"` y `"Luis Soto"` por el bloque de las 08:10 del miércoles 2027-04-07.
    - `"Rosa Pérez"` con sesión iniciada en su cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/solicitar/mis-solicitudes/` como `"Rosa Pérez"` y leer la fila de su solicitud.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La fila dice `"La prioridad de la unidad y la hora de envío son una referencia"`
    - y `"decide la Oficina"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Restaurar el reloj.
    - Cerrar sesión y limpiar cookies de los clientes HTTP.
    - Eliminar las solicitudes, los usuarios y las áreas de prueba.
    - ===================

#### Notas:
> Ante el solicitante, la interfaz llama «la Oficina» a quien valida.

### [AC9-002]
> **Firma Implementación:** `test_ac9_002_acciones_disponibles_en_una_disputa`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00.
    - Áreas activas `"Decanatura"` (prioridad 1) y `"Educación Continua"` (prioridad 5).
    - Solicitudes pendientes de `"Rosa Pérez"` y `"Luis Soto"` por el bloque de las 08:10 del miércoles 2027-04-07.
    - `"Rosa Pérez"` con sesión iniciada en su cliente HTTP.
    - Parámetros del sistema con valores por defecto (`Parametros.cargar()`).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/solicitar/mis-solicitudes/` como `"Rosa Pérez"` y leer las acciones de la fila de su solicitud.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La única acción de la fila es `"Retirar"`, que envía a `/solicitar/mis-solicitudes/<id>/retirar/` de su propia solicitud.
    - La página no ofrece intercambiar, permutar ni ceder el bloque.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Restaurar el reloj.
    - Cerrar sesión y limpiar cookies de los clientes HTTP.
    - Eliminar las solicitudes, los usuarios y las áreas de prueba.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_60
    - consultas_lectura:sum_80
    - memoria_peak_mb:sum_50
    - memoria_final_mb:sum_80

#### Notas:
> La historia menciona coordinarse con un colega: eso ocurre fuera del sistema.
>
> Ajuste de salud: Mis solicitudes suma 3 lecturas por el aviso de confirmación (`2205b5c`, #74, y `e3aaafc`, #82, US-03) y memoria por el check-out de cada bloque (`8849f74`, #83, US-15). Los ajustes descuentan esa parte. Quitarlos cuando la métrica dé 100 sin ellos. El `INSERT` de la fila de `Parametros` ya no se mide, porque el Setup la crea: hay que recalcular los ajustes en el ciclo siguiente. La lectura restante es el plazo de la disputa (`ca92549`, #86), un costo de US-06.
