# Documentación de Pruebas: US-18: Indicador visual de ocupacion

## Historia de Usuario
> **Como** administrador,
<br>
> **Quiero** un indicador visual de la ocupación de la sala y unidades que más se solicitan,
<br>
> **Para** justificar decisiones de gestión con datos.

---

**Ruta Implementación:** `src/uso/tests/test_indicadores_de_ocupacion.py`

## Criterios de Aceptación
- **AC1: Tasa de ocupación de la sala:** El dashboard debe mostrar la tasa de ocupación de la sala en un periodo seleccionable por el administrador.
  - **[001]:** Tasa de ocupación de una semana con reservas de uno y de dos bloques (confirmar el flujo principal en que el administrador ve qué parte de los bloques de la sala estuvo ocupada, contando bloques y no solicitudes)
  - **[002]:** Tasa de la misma sala en tres periodos distintos (garantizar que la tasa responde al periodo que elige el administrador, tanto en los bloques ocupados como en los bloques del periodo)
  - **[003]:** Semana con solicitudes que no ocupan la sala (impedir que las solicitudes en revisión, rechazadas, retiradas, canceladas o no confirmadas suban la tasa)
  - **[004]:** Semana con días bloqueados y un bloque quitado (asegurar que la tasa se calcula sobre los bloques que la sala ofreció en esas fechas y no sobre la jornada teórica)
  - **[005]:** Periodo sin reservas y periodo sin bloques (prevenir una división por cero o una tasa inventada cuando no hay nada que medir)
  - **[006]:** Tasa de un periodo anterior a un cambio de la jornada (impedir que quitar o agregar bloques hoy cambie la tasa de las semanas que ya pasaron)
- **AC2: Ranking de unidades:** Debe mostrar el ranking de unidades o áreas académicas según cantidad de bloques solicitados y aprobados.
  - **[001]:** Ranking de tres áreas con distinta cantidad de bloques (confirmar el flujo principal en que las áreas aparecen de más a menos bloques, cada una con sus bloques solicitados y aprobados, contando bloques y no solicitudes)
  - **[002]:** Área desactivada con solicitudes en el periodo (impedir que el ranking pierda la demanda de un área porque hoy ya no se ofrece)
  - **[003]:** Solicitante que pertenece a dos áreas (garantizar que los bloques se cuentan una sola vez y solo en el área con que se pidió la sala)
  - **[004]:** Área con código HTML o JavaScript en su nombre (proteger el gráfico frente a un nombre con etiquetas o código, que debe mostrarse como texto)
- **AC3: Distribución de solicitudes por estado:** Debe mostrar la distribución de solicitudes por estado: aprobadas, rechazadas, canceladas e inasistencias.
  - **[001]:** Distribución con solicitudes en los cuatro estados (confirmar el flujo principal en que el administrador ve cuántas solicitudes hay en cada estado, contando una vez la que tiene dos bloques)
  - **[002]:** Solicitudes en revisión y retiradas (impedir que se sumen a alguno de los cuatro estados solicitudes que la Oficina no resolvió)
  - **[003]:** Inasistencias por cada una de sus tres causas (asegurar que no confirmar, cancelar en la semana de la reserva y faltar según el check-out cuentan como inasistencia, y no además como aprobada o cancelada)
- **AC4: Bloques con mayor y menor demanda:** Debe mostrar los bloques horarios con mayor y menor demanda.
  - **[001]:** Demanda de tres bloques horarios (confirmar el flujo principal en que el administrador ve cuál es el bloque más pedido y cuál el menos pedido)
  - **[002]:** Bloque de la jornada que nadie pidió (garantizar que el bloque sin solicitudes aparece como el de menor demanda y no se omite)
  - **[003]:** Bloque muy pedido con pocas aprobaciones (verificar que la demanda cuenta lo que se solicitó y no solo lo que se aprobó)
  - **[004]:** Bloque horario quitado y vuelto a agregar a la jornada (asegurar que la demanda de un mismo horario se suma aunque la agenda lo haya registrado dos veces)
- **AC5: Filtros de los indicadores:** Todos los indicadores deben poder filtrarse por rango de fechas y por área académica.
  - **[001]:** Ranking, distribución y demanda con un rango de fechas (confirmar el flujo principal en que estos indicadores cuentan solo las solicitudes de las fechas elegidas)
  - **[002]:** Reservas en los extremos del rango (verificar que el rango incluye su primer y su último día y excluye el anterior y el siguiente)
  - **[003]:** Los cuatro indicadores con un área elegida (asegurar que el filtro por área académica alcanza a todos los indicadores y no solo al ranking)
  - **[004]:** Rango de fechas y área a la vez (garantizar que los indicadores cumplen los dos filtros y ninguno anula al otro)
  - **[005]:** Filtros con valores manipulados en la petición (prevenir errores del servidor ante fechas mal formadas, un rango invertido o un área que no existe)
  - **[006]:** Campos de filtro de la página (comprobar que la página ofrece el inicio, el término y el área académica, cada uno con su etiqueta vinculada)
- **AC6: Periodo y actualización de cada gráfico:** Cada gráfico debe indicar el periodo que representa y la fecha de actualización de los datos.
  - **[001]:** Gráficos con un periodo elegido (confirmar el flujo principal en que cada uno de los cuatro gráficos indica el inicio y el término del periodo y la fecha de actualización de sus datos)
  - **[002]:** Gráficos sin elegir un periodo (asegurar que al entrar cada gráfico también dice qué fechas representa y no queda sin periodo)
  - **[003]:** Fecha de actualización de una consulta nocturna (verificar que la fecha es la de Chile y no la del día siguiente en UTC)
  - **[004]:** Datos que cambian entre dos consultas (impedir que un gráfico muestre datos antiguos con una fecha de actualización nueva, o al revés)
- **AC7: Acceso solo para el administrador:** El dashboard debe ser accesible solo para el rol administrador.
  - **[001]:** Acceso de una administradora desde su panel (confirmar el flujo principal en que el panel de administración lleva a los indicadores y la administradora los ve)
  - **[002]:** Acceso sin sesión o con una cuenta de otro rol (impedir que un visitante, un solicitante, un validador o el personal de apoyo vean los indicadores, también al pedir solo sus datos)
- **AC8: Lista de indicadores confirmada por el cliente:** La lista definitiva de indicadores debe confirmarla el cliente antes de estimar: esta historia es hoy una épica.
  - **[001]:** Indicadores de la página frente a la lista confirmada (comprobar que la página muestra todos los indicadores de la lista y ninguno que el cliente no haya confirmado)

---

## Casos de Prueba

### [AC1-001]
> **Firma Implementación:** `test_ac1_001_tasa_de_ocupacion_de_una_semana`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
    - Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
    - La validadora Valeria Vidal.
    - ===================
    - Una reserva confirmada de Sofía para el lunes 2027-04-05, con los dos bloques.
    - Una reserva confirmada de Sofía para el miércoles 2027-04-07, con el bloque de las 08:10.
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-09
    - y leer el indicador de la tasa de ocupación.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - La página muestra el indicador de la tasa de ocupación
    - con el valor `30 %`: 3 bloques ocupados de 10.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: no existe la página de indicadores. Supuesto: la tasa es la cantidad de bloques con una reserva vigente dividida por la cantidad de bloques que la sala ofreció en el periodo. El criterio no da la fórmula. Todos los bloques duran lo mismo, así que el valor es igual si se mide en horas. Contar solicitudes en vez de bloques daría `20 %`.

### [AC1-002]
> **Firma Implementación:** `test_ac1_002_tasa_de_tres_periodos`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
    - Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
    - La validadora Valeria Vidal.
    - ===================
    - Una reserva confirmada de Sofía para el lunes 2027-04-05, con los dos bloques.
    - Una reserva confirmada de Sofía para el miércoles 2027-04-07, con el bloque de las 08:10.
    - Una reserva confirmada de Sofía para el martes 2027-04-13, con el bloque de las 08:10.
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-09,
    - con el periodo del 2027-04-12 al 2027-04-16
    - y con el periodo del 2027-04-05 al 2027-04-16.
    - Leer la tasa de ocupación de las tres respuestas.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Las tres respuestas retornan código HTTP `200 OK`.
    - La tasa de la primera semana es `30 %`: 3 bloques ocupados de 10.
    - La tasa de la segunda semana es `10 %`: 1 bloque ocupado de 10.
    - La tasa de las dos semanas juntas es `20 %`: 4 bloques ocupados de 20.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: no existe la página de indicadores. El tercer periodo detecta un denominador fijo de una semana, que daría `40 %`. Que los otros tres indicadores respondan al rango lo prueba AC5-001.

### [AC1-003]
> **Firma Implementación:** `test_ac1_003_solicitudes_que_no_ocupan_la_sala`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
    - Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
    - La validadora Valeria Vidal.
    - ===================
    - Una reserva confirmada de Sofía para el lunes 2027-04-05, con el bloque de las 08:10.
    - Una solicitud de Sofía en revisión para el martes 2027-04-06, con el bloque de las 08:10.
    - Una solicitud rechazada de Sofía para el miércoles 2027-04-07, con el bloque de las 08:10.
    - Una solicitud retirada por Sofía para el jueves 2027-04-08, con el bloque de las 08:10.
    - Una reserva aceptada para el jueves 2027-04-08, con el bloque de las 09:50, que Sofía no confirma.
    - Una reserva de Sofía para el viernes 2027-04-09, con el bloque de las 08:10, que cancela antes de la semana de la reserva.
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-09
    - y leer el indicador de la tasa de ocupación.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - La tasa de ocupación es `10 %`: solo ocupa la sala la reserva confirmada del lunes.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: no existe la página de indicadores. Una reserva cancelada o que llega a su día sin confirmar libera su horario (docs/uso.md, Confirmar la asistencia): por eso no ocupa la sala. Queda fuera del caso la reserva confirmada a la que nadie asistió según el check-out, porque el criterio no dice si esa sala cuenta como ocupada.
>
> Depende de ADR-G-32. Cuando se decida si ocupa la sala una reserva confirmada a la que nadie asistió, el caso la suma.

### [AC1-004]
> **Firma Implementación:** `test_ac1_004_tasa_sobre_los_bloques_ofrecidos`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
    - Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
    - La validadora Valeria Vidal.
    - ===================
    - La sala bloqueada por un feriado, todo el día, desde el lunes 2027-04-05 hasta el martes 2027-04-06.
    - El bloque de las 09:50 del miércoles 2027-04-07, quitado solo por esa semana.
    - Una reserva confirmada de Sofía para el jueves 2027-04-08, con los dos bloques.
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-09
    - y leer el indicador de la tasa de ocupación.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - La tasa de ocupación es `40 %`: 2 bloques ocupados de los 5 que se ofrecieron.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Eliminar los bloqueos de prueba.
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: no existe la página de indicadores. Supuesto: un bloque bloqueado o quitado no se ofreció, así que no baja la tasa. Con la jornada teórica daría `20 %`; sin descontar solo el bloqueo, `22 %`; sin descontar solo el bloque quitado, `33 %`. El valor del fallo dice qué parte falta.
>
> Depende de ADR-G-32. La decisión confirma que la tasa se calcula sobre los bloques ofrecidos.

### [AC1-005]
> **Firma Implementación:** `test_ac1_005_periodo_sin_reservas_y_sin_bloques`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
    - Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
    - La validadora Valeria Vidal.
    - ===================
    - Una reserva confirmada de Sofía para el lunes 2027-04-05, con el bloque de las 08:10.
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, abrir la página de indicadores con el periodo del 2027-04-12 al 2027-04-16, sin reservas,
    - y con el periodo del 2027-04-10 al 2027-04-11, un fin de semana sin bloques.
    - Leer la tasa de ocupación de las dos respuestas.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Las dos respuestas retornan código HTTP `200 OK`.
    - La tasa de la semana sin reservas es `0 %`.
    - La página del fin de semana muestra el indicador de la tasa de ocupación
    - sin ningún porcentaje mayor que `0 %`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: no existe la página de indicadores. El criterio no dice qué mostrar cuando el periodo no tiene bloques: el caso acepta `0 %` o un aviso sin porcentaje, y rechaza un error o una tasa inventada.

### [AC1-006]
> **Firma Implementación:** `test_ac1_006_tasa_anterior_a_un_cambio_de_jornada`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
    - Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
    - La validadora Valeria Vidal.
    - ===================
    - Una reserva confirmada de Sofía para el lunes 2027-04-05, con el bloque de las 08:10.
    - Con el reloj en el lunes 2027-05-03 a las 09:00, los cinco bloques de las 09:50 quitados de la jornada.
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-09
    - y leer el indicador de la tasa de ocupación.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - La tasa de ocupación es `10 %`: 1 bloque ocupado de los 10 que se ofrecieron esa semana.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: no existe la página de indicadores. AC1-004 prueba un bloque quitado de una sola semana, que la agenda guarda con su fecha; un cambio de la jornada no se guarda con fecha. Calculada con la jornada de hoy, la tasa daría `20 %`.
>
> Depende de ADR-G-34. Si se acepta calcular el pasado con la jornada de hoy, el caso se retira.

### [AC2-001]
> **Firma Implementación:** `test_ac2_001_ranking_de_tres_areas`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
    - Tres áreas activas, `"Decanatura"`, `"Educación Continua Online"` y `"Postgrado"`, con un solicitante cada una: Bruno Díaz, Sofía Solicitante y Carla Soto.
    - La validadora Valeria Vidal.
    - ===================
    - Una reserva confirmada de Sofía para el lunes 2027-04-05, con los dos bloques.
    - Una solicitud rechazada de Sofía para el martes 2027-04-06, con los dos bloques.
    - ===================
    - Una reserva confirmada de Bruno para el miércoles 2027-04-07, con el bloque de las 08:10.
    - Una solicitud rechazada de Bruno para el miércoles 2027-04-07, con el bloque de las 09:50.
    - Una solicitud de Bruno en revisión para el jueves 2027-04-08, con el bloque de las 08:10.
    - ===================
    - Una solicitud de Carla en revisión para el viernes 2027-04-09, con el bloque de las 08:10.
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-09
    - y leer las filas del ranking de áreas.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - El ranking muestra las áreas en este orden: `"Educación Continua Online"`, `"Decanatura"` y `"Postgrado"`.
    - `"Educación Continua Online"` tiene 4 bloques solicitados y 2 aprobados.
    - `"Decanatura"` tiene 3 bloques solicitados y 1 aprobado.
    - `"Postgrado"` tiene 1 bloque solicitado y ninguno aprobado.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y las áreas de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: no existe la página de indicadores. El criterio no dice cuál de las dos cantidades ordena el ranking: los datos dan el mismo orden con cualquiera. Decanatura tiene más solicitudes que Educación Continua Online, y es la primera en orden alfabético: contar solicitudes u ordenar por nombre la pondría primera.

### [AC2-002]
> **Firma Implementación:** `test_ac2_002_area_desactivada_en_el_ranking`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
    - Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
    - La validadora Valeria Vidal.
    - ===================
    - Una reserva confirmada de Sofía para el lunes 2027-04-05, con los dos bloques.
    - El área `"Decanatura"` desactivada después de aceptada la reserva.
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-09
    - y leer las filas del ranking de áreas.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - El ranking muestra el área `"Decanatura"`
    - con 2 bloques solicitados y 2 aprobados.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: no existe la página de indicadores. Las áreas no se borran, y las solicitudes de una desactivada no cambian (docs/uso.md, Unidades): su demanda sigue siendo un dato del periodo.

### [AC2-003]
> **Firma Implementación:** `test_ac2_003_solicitante_de_dos_areas`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
    - Dos áreas activas, `"Decanatura"` y `"Educación Continua Online"`, y la solicitante Sofía Solicitante de las dos.
    - La validadora Valeria Vidal.
    - ===================
    - Una reserva confirmada de Sofía, pedida con el área `"Decanatura"`, para el lunes 2027-04-05, con los dos bloques.
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-09
    - y leer las filas del ranking de áreas.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - El ranking muestra una sola vez el área `"Decanatura"`
    - con 2 bloques solicitados y 2 aprobados.
    - El área `"Educación Continua Online"` no aparece, o aparece con 0 bloques solicitados y 0 aprobados.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y las áreas de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: no existe la página de indicadores. El criterio no dice si un área sin solicitudes se lista: se aceptan las dos formas.

### [AC2-004]
> **Firma Implementación:** `test_ac2_004_nombre_de_area_con_codigo`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
    - Un área activa llamada `</script><script>alert(1)</script>` y la solicitante Sofía Solicitante de esa área.
    - La validadora Valeria Vidal.
    - ===================
    - Una reserva confirmada de Sofía para el lunes 2027-04-05, con el bloque de las 08:10.
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-09
    - y leer las filas del ranking de áreas.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - El ranking muestra el nombre del área como texto, con 1 bloque solicitado.
    - El HTML de la página no contiene `<script>alert(1)</script>` sin escapar.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: no existe la página de indicadores. Riesgo de seguridad propio de un gráfico: sus datos suelen ir dentro de un `<script>`, donde el escape normal de las plantillas no alcanza. El nombre cierra esa etiqueta y abre otra.

### [AC3-001]
> **Firma Implementación:** `test_ac3_001_distribucion_en_los_cuatro_estados`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
    - Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
    - La validadora Valeria Vidal.
    - ===================
    - Cuatro reservas confirmadas de Sofía: para el lunes 2027-04-05 con los dos bloques, y para el martes 2027-04-06, el miércoles 2027-04-07 y el jueves 2027-04-08 con el bloque de las 08:10.
    - Tres solicitudes rechazadas de Sofía, para el martes 2027-04-06, el miércoles 2027-04-07 y el jueves 2027-04-08, con el bloque de las 09:50.
    - Dos reservas de Sofía para el viernes 2027-04-09, una con el bloque de las 08:10 y otra con el de las 09:50, que cancela antes de la semana de la reserva.
    - Una reserva aceptada para el lunes 2027-04-12, con el bloque de las 08:10, que Sofía no confirma.
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-16
    - y leer la distribución de solicitudes por estado.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - La distribución muestra 4 solicitudes aprobadas,
    - 3 rechazadas,
    - 2 canceladas
    - y 1 inasistencia.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: no existe la página de indicadores. Cada estado tiene una cantidad distinta, para detectar dos estados intercambiados. El criterio habla de solicitudes: la de dos bloques cuenta una vez; contar bloques daría 5 aprobadas.

### [AC3-002]
> **Firma Implementación:** `test_ac3_002_solicitudes_en_revision_y_retiradas`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
    - Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
    - La validadora Valeria Vidal.
    - ===================
    - Una reserva confirmada de Sofía para el lunes 2027-04-05, con el bloque de las 08:10.
    - Dos solicitudes de Sofía en revisión, para el martes 2027-04-06 y el miércoles 2027-04-07, con el bloque de las 08:10.
    - Una solicitud retirada por Sofía para el jueves 2027-04-08, con el bloque de las 08:10.
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-09
    - y leer la distribución de solicitudes por estado.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - La distribución muestra 1 solicitud aprobada,
    - 0 rechazadas,
    - 0 canceladas
    - y 0 inasistencias.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: no existe la página de indicadores. El criterio nombra cuatro estados y ninguno es «en revisión» ni «retirada». El caso no prohíbe mostrarlos aparte: solo que se sumen a los cuatro.

### [AC3-003]
> **Firma Implementación:** `test_ac3_003_inasistencias_por_sus_tres_causas`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
    - Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
    - La validadora Valeria Vidal.
    - El personal de apoyo Pablo Apoyo.
    - ===================
    - Una reserva confirmada de Sofía para el lunes 2027-04-05, con el bloque de las 08:10.
    - Una reserva aceptada para el miércoles 2027-04-07, con el bloque de las 08:10, que Sofía no confirma.
    - Una reserva confirmada de Sofía para el viernes 2027-04-09, con el bloque de las 08:10.
    - ===================
    - Con el reloj en el lunes 2027-04-05 a las 12:00, Pablo registra en el check-out que Sofía no asistió.
    - Con el reloj en el martes 2027-04-06 a las 10:00, Sofía cancela la reserva del viernes.
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-09
    - y leer la distribución de solicitudes por estado.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - La distribución muestra 3 inasistencias,
    - 0 solicitudes aprobadas
    - y 0 canceladas.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Eliminar el check-out de prueba.
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: no existe la página de indicadores. Las tres causas son las de ADR-G-05 (aceptado). Supuesto: en una distribución cada solicitud está en un solo estado, y la inasistencia manda sobre aprobada y cancelada. El criterio no dice en cuál va una reserva cancelada en su semana, que es las dos cosas.
>
> Depende de ADR-G-32. La decisión dice si cada solicitud está en un solo estado y cuál manda.
>
> Depende de ADR-G-05. Desde `313e7a0`, `Solicitud.objects.inasistencias()` cuenta la ausencia marcada en el check-out cuando se marcó en todos los bloques de la reserva y venció el plazo para corregirla. Si la página usa esa consulta, el caso da las 3 inasistencias solo con ese plazo ya vencido: hay que tenerlo en cuenta al fijar el reloj.

### [AC4-001]
> **Firma Implementación:** `test_ac4_001_bloques_con_mayor_y_menor_demanda`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - La jornada semanal con tres bloques, solo los lunes: de 08:10 a 09:40, de 09:50 a 11:20 y de 11:30 a 13:00.
    - Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
    - La validadora Valeria Vidal.
    - ===================
    - Reservas confirmadas de Sofía con el bloque de las 08:10 para los lunes 2027-04-05, 2027-04-12 y 2027-04-19.
    - Reservas confirmadas de Sofía con el bloque de las 09:50 para los lunes 2027-04-05 y 2027-04-12.
    - Una reserva confirmada de Sofía con el bloque de las 11:30 para el lunes 2027-04-05.
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-23
    - y leer los bloques con mayor y menor demanda.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - El bloque de mayor demanda es el de `08:10` a `09:40`,
    - con 3 solicitudes.
    - El bloque de menor demanda es el de `11:30` a `13:00`,
    - con 1 solicitud.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: no existe la página de indicadores. La jornada tiene solo lunes porque «bloque horario» se puede leer como una hora de cualquier día o como la hora de un día de la semana: así las dos lecturas dan el mismo resultado.

### [AC4-002]
> **Firma Implementación:** `test_ac4_002_bloque_que_nadie_pidio`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - La jornada semanal con tres bloques, solo los lunes: de 08:10 a 09:40, de 09:50 a 11:20 y de 11:30 a 13:00.
    - Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
    - La validadora Valeria Vidal.
    - ===================
    - Reservas confirmadas de Sofía con el bloque de las 08:10 para los lunes 2027-04-05 y 2027-04-12.
    - Una reserva confirmada de Sofía con el bloque de las 09:50 para el lunes 2027-04-05.
    - Ninguna solicitud con el bloque de las 11:30.
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-16
    - y leer el bloque con menor demanda.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - El bloque de menor demanda es el de `11:30` a `13:00`,
    - con 0 solicitudes.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: no existe la página de indicadores. Una consulta que parte de las solicitudes no ve el bloque que nadie pidió, y mostraría el de las 09:50.

### [AC4-003]
> **Firma Implementación:** `test_ac4_003_demanda_con_pocas_aprobaciones`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - La jornada semanal con tres bloques, solo los lunes: de 08:10 a 09:40, de 09:50 a 11:20 y de 11:30 a 13:00.
    - Un área activa `"Decanatura"` y los solicitantes Sofía Solicitante y Bruno Díaz de esa área.
    - La validadora Valeria Vidal.
    - ===================
    - Una solicitud rechazada de Sofía para el lunes 2027-04-05, con el bloque de las 08:10.
    - Una solicitud rechazada de Bruno para el lunes 2027-04-05, con el bloque de las 08:10.
    - Una solicitud de Bruno en revisión para el lunes 2027-04-12, con el bloque de las 08:10.
    - Reservas confirmadas de Sofía con el bloque de las 09:50 para los lunes 2027-04-05 y 2027-04-12.
    - Una reserva confirmada de Sofía con el bloque de las 11:30 para el lunes 2027-04-05.
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-16
    - y leer los bloques con mayor y menor demanda.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - El bloque de mayor demanda es el de `08:10` a `09:40`,
    - con 3 solicitudes.
    - El bloque de menor demanda es el de `11:30` a `13:00`,
    - con 1 solicitud.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: no existe la página de indicadores. Supuesto: la demanda es lo que se pidió, se haya aprobado o no. Contando solo lo aprobado, el bloque de las 08:10 pasaría a ser el de menor demanda.
>
> Depende de ADR-G-32. La decisión dice si la demanda cuenta lo no aprobado.

### [AC4-004]
> **Firma Implementación:** `test_ac4_004_horario_quitado_y_vuelto_a_agregar`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - La jornada semanal con dos bloques, solo los lunes: de 08:10 a 09:40 y de 09:50 a 11:20.
    - Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
    - La validadora Valeria Vidal.
    - ===================
    - Una reserva confirmada de Sofía para el lunes 2027-04-05, con el bloque de las 08:10.
    - Reservas confirmadas de Sofía con el bloque de las 09:50 para los lunes 2027-04-05 y 2027-04-12.
    - ===================
    - Con el reloj en el martes 2027-04-06 a las 10:00, el bloque de las 08:10 quitado de la jornada
    - y vuelto a agregar con el mismo horario.
    - Con el mismo reloj, reservas confirmadas de Sofía con el bloque de las 08:10 agregado, para los lunes 2027-04-19 y 2027-04-26.
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-30
    - y leer los bloques con mayor y menor demanda.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - El bloque de mayor demanda es el de `08:10` a `09:40`,
    - con 3 solicitudes.
    - El bloque de menor demanda es el de `09:50` a `11:20`,
    - con 2 solicitudes.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: no existe la página de indicadores. Supuesto: un bloque horario es su día y sus horas, no su registro en la agenda. El bloque se quita después de usada la primera reserva: quitarlo antes la cancelaría. Contando por registro, el de las 08:10 quedaría partido en 1 y 2, y aparecería como el de menor demanda.
>
> Depende de ADR-G-32. La decisión dice qué es un bloque horario.

### [AC5-001]
> **Firma Implementación:** `test_ac5_001_indicadores_con_un_rango_de_fechas`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - La jornada semanal con dos bloques, solo los lunes: de 08:10 a 09:40 y de 09:50 a 11:20.
    - Dos áreas activas, `"Decanatura"` y `"Educación Continua Online"`; Bruno Díaz y Carla Soto, solicitantes de la primera, y Sofía Solicitante, de la segunda.
    - La validadora Valeria Vidal.
    - ===================
    - Una solicitud rechazada de Carla para el lunes 2027-04-05, con el bloque de las 08:10.
    - Una reserva confirmada de Bruno para el lunes 2027-04-05, con el bloque de las 08:10.
    - Reservas confirmadas de Sofía con el bloque de las 09:50 para los lunes 2027-04-12, 2027-04-19 y 2027-04-26.
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-09
    - y leer el ranking, la distribución por estado y los bloques con mayor y menor demanda.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - En el ranking, `"Decanatura"` tiene 2 bloques solicitados y 1 aprobado.
    - El área `"Educación Continua Online"` no aparece, o aparece con 0 bloques solicitados y 0 aprobados.
    - La distribución muestra 1 solicitud aprobada
    - y 1 rechazada.
    - El bloque de mayor demanda es el de `08:10` a `09:40`,
    - con 2 solicitudes.
    - El bloque de menor demanda es el de `09:50` a `11:20`,
    - con 0 solicitudes.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y las áreas de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: no existe la página de indicadores. Supuesto: el rango es de la fecha de la reserva y no de la fecha en que se envió la solicitud, porque la tasa de ocupación solo tiene sentido por fecha de uso. Todas las solicitudes se envían el mismo día, fuera del rango: un filtro por la fecha de envío no mostraría ninguna. El rango en la tasa de ocupación lo prueba AC1-002.
>
> Depende de ADR-G-32. La decisión dice a qué fecha se aplica el rango.

### [AC5-002]
> **Firma Implementación:** `test_ac5_002_reservas_en_los_extremos_del_rango`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
    - Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
    - La validadora Valeria Vidal.
    - ===================
    - Reservas confirmadas de Sofía con el bloque de las 08:10 para el lunes 2027-04-05, el martes 2027-04-06, el viernes 2027-04-09 y el lunes 2027-04-12.
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, abrir la página de indicadores con el periodo del 2027-04-06 al 2027-04-09
    - y leer la distribución por estado y la tasa de ocupación.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - La distribución muestra 2 solicitudes aprobadas: la del primer y la del último día del rango.
    - La tasa de ocupación es `25 %`: 2 bloques ocupados de 8.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: no existe la página de indicadores. Supuesto: los dos extremos del rango se incluyen, como en el historial de resoluciones (US-11 AC3-002).
>
> Depende de ADR-G-32. La decisión confirma que el rango incluye sus dos extremos.

### [AC5-003]
> **Firma Implementación:** `test_ac5_003_indicadores_de_un_area`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - La jornada semanal con dos bloques, solo los lunes: de 08:10 a 09:40 y de 09:50 a 11:20.
    - Dos áreas activas, `"Decanatura"` y `"Educación Continua Online"`; Bruno Díaz, solicitante de la primera, y Sofía Solicitante y Carla Soto, de la segunda.
    - La validadora Valeria Vidal.
    - ===================
    - Reservas confirmadas de Bruno con el bloque de las 08:10 para los lunes 2027-04-05 y 2027-04-12.
    - Una solicitud rechazada de Carla para el lunes 2027-04-05, con el bloque de las 09:50.
    - Reservas confirmadas de Sofía con el bloque de las 09:50 para los lunes 2027-04-05 y 2027-04-12.
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-16 y el área `"Decanatura"`
    - y leer los cuatro indicadores.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - La tasa de ocupación es `50 %`: 2 bloques ocupados por el área de 4.
    - En el ranking, `"Decanatura"` tiene 2 bloques solicitados y 2 aprobados.
    - El área `"Educación Continua Online"` no aparece, o aparece con 0 bloques solicitados y 0 aprobados.
    - La distribución muestra 2 solicitudes aprobadas
    - y 0 rechazadas.
    - El bloque de mayor demanda es el de `08:10` a `09:40`,
    - con 2 solicitudes.
    - El bloque de menor demanda es el de `09:50` a `11:20`,
    - con 0 solicitudes.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y las áreas de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: no existe la página de indicadores. Supuesto: la tasa de un área es la parte de los bloques de la sala que ocupó esa área. Sin el filtro, la tasa sería `100 %` y el bloque más pedido, el de las 09:50. La jornada tiene solo lunes para que haya un único bloque de menor demanda con cualquiera de las dos lecturas de «bloque horario» (AC4-001).
>
> Depende de ADR-G-32. La decisión dice qué es la tasa de un área.

### [AC5-004]
> **Firma Implementación:** `test_ac5_004_rango_y_area_a_la_vez`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
    - Dos áreas activas, `"Decanatura"` y `"Educación Continua Online"`; Bruno Díaz, solicitante de la primera, y Sofía Solicitante, de la segunda.
    - La validadora Valeria Vidal.
    - ===================
    - Una reserva confirmada de Bruno para el lunes 2027-04-05, con el bloque de las 08:10.
    - Una reserva confirmada de Bruno para el lunes 2027-04-12, con los dos bloques.
    - Una reserva confirmada de Sofía para el martes 2027-04-06, con los dos bloques.
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-09 y el área `"Decanatura"`
    - y leer la tasa de ocupación, el ranking y la distribución por estado.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - La tasa de ocupación es `10 %`: 1 bloque ocupado de 10.
    - En el ranking, `"Decanatura"` tiene 1 bloque solicitado y 1 aprobado.
    - La distribución muestra 1 solicitud aprobada.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y las áreas de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: no existe la página de indicadores. La segunda reserva de Bruno falla solo en el rango y la de Sofía solo en el área. Si se pierde el rango, el ranking sube a 3 bloques; si se pierde el área, la tasa sube a `30 %`.
>
> Depende de ADR-G-32. La decisión dice qué es la tasa de un área.

### [AC5-005]
> **Firma Implementación:** `test_ac5_005_filtros_con_valores_manipulados`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
    - Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
    - La validadora Valeria Vidal.
    - ===================
    - Una reserva confirmada de Sofía para el lunes 2027-04-05, con el bloque de las 08:10.
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, abrir la página de indicadores con el inicio `2027-13-45`, que no es una fecha,
    - con el periodo invertido, del 2027-04-09 al 2027-04-05,
    - con el identificador de un área que no existe
    - y con el área `abc`, que no es un identificador.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Ninguna de las cuatro respuestas retorna un error del servidor (`5xx`).
    - Las cuatro respuestas muestran los filtros de la página de indicadores.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: no existe la página de indicadores. El criterio no dice qué hacer con un valor inválido: el caso solo exige que la página no se caiga y permita corregirlo, como US-11 AC3-009.

### [AC5-006]
> **Firma Implementación:** `test_ac5_006_campos_de_filtro`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - Dos áreas activas, `"Decanatura"` y `"Educación Continua Online"`.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, abrir la página de indicadores
    - y leer el formulario de filtros.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - Existe un `<label>` para el inicio del periodo
    - vinculado por su `for` a un `<input>` de fecha.
    - Existe un `<label>` para el término del periodo
    - vinculado por su `for` a un `<input>` de fecha.
    - Existe un `<label>` para el área académica
    - vinculado por su `for` a un `<select>`
    - que ofrece las áreas `"Decanatura"` y `"Educación Continua Online"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar la administradora y las áreas de prueba.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: no existe la página de indicadores. El criterio no fija los textos de las etiquetas: los escribe quien implemente la página, en el mismo pull request (ADR-G-14).

### [AC6-001]
> **Firma Implementación:** `test_ac6_001_periodo_y_actualizacion_de_cada_grafico`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
    - Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
    - La validadora Valeria Vidal.
    - ===================
    - Una reserva confirmada de Sofía para el lunes 2027-04-05, con el bloque de las 08:10.
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-09
    - y leer los cuatro gráficos.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - Los cuatro gráficos indican el inicio del periodo, `05/04/2027`,
    - y su término, `09/04/2027`.
    - Los cuatro gráficos indican la fecha de actualización de los datos, `03/05/2027`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: no existe la página de indicadores. «Cada gráfico» se lee de forma literal: los cuatro llevan los dos datos, y no basta con un encabezado común. El formato de las fechas no lo fija el criterio; quien implemente la página lo ajusta (ADR-G-14).

### [AC6-002]
> **Firma Implementación:** `test_ac6_002_graficos_sin_elegir_un_periodo`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
    - Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
    - La validadora Valeria Vidal.
    - ===================
    - Una reserva confirmada de Sofía para el lunes 2027-04-05, con el bloque de las 08:10.
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, abrir la página de indicadores sin elegir un periodo
    - y leer los cuatro gráficos.
    - Volver a abrirla con el periodo que indica la tasa de ocupación y leer la distribución por estado de las dos respuestas.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - Los cuatro gráficos indican una fecha de inicio y una de término.
    - El periodo es el mismo en los cuatro gráficos.
    - La fecha de inicio no es posterior a la de término.
    - La distribución por estado es la misma en las dos respuestas.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: no existe la página de indicadores. El criterio no dice qué periodo se muestra al entrar: el caso exige que se diga cuál es y que los datos sean de ese periodo. Para lo segundo, la reserva tiene que quedar fuera del periodo inicial, como con el mes en curso (mayo): si se elige otro que incluya el 05/04/2027, hay que moverla.
>
> Depende de ADR-G-32. La decisión fija el periodo inicial.

### [AC6-003]
> **Firma Implementación:** `test_ac6_003_fecha_de_actualizacion_nocturna`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
    - Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
    - La validadora Valeria Vidal.
    - ===================
    - Una reserva confirmada de Sofía para el lunes 2027-04-05, con el bloque de las 08:10.
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 23:30, hora de Chile.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-09
    - y leer los cuatro gráficos.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - Los cuatro gráficos indican la fecha de actualización `03/05/2027`.
    - Ninguno indica la fecha `04/05/2027`, que es la de ese momento en UTC.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: no existe la página de indicadores. A las 23:30 de Chile (UTC−4 en mayo) ya es martes en UTC.

### [AC6-004]
> **Firma Implementación:** `test_ac6_004_datos_que_cambian_entre_dos_consultas`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
    - Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
    - La validadora Valeria Vidal.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
    - Una reserva confirmada de Sofía para el lunes 2027-04-05, con el bloque de las 08:10.
    - Con el reloj en el martes 2027-03-02 a las 10:00, Andrea ya abrió la página de indicadores con el periodo del 2027-04-05 al 2027-04-09.
    - Con el reloj en el miércoles 2027-03-03 a las 09:00, otra reserva confirmada de Sofía para el martes 2027-04-06, con el bloque de las 08:10.
    - ===================
    - Reloj fijado en el miércoles 2027-03-03 a las 10:00.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, volver a abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-09
    - y leer el indicador de la tasa de ocupación.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - El indicador muestra `20 %` con la fecha de actualización `03/03/2027`, o `10 %` con la fecha `02/03/2027`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: no existe la página de indicadores. Supuesto: el sistema puede guardar los datos y no recalcularlos en cada consulta, porque el criterio pide su fecha de actualización y no que sean del momento. Lo que no puede es mostrar `10 %` como actualizado el 03/03. Las reservas son futuras: una reserva confirmada ocupa la sala desde que se acepta.

### [AC7-001]
> **Firma Implementación:** `test_ac7_001_acceso_desde_el_panel`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, abrir el panel de administración `/configuracion/`
    - y seguir el enlace a la página de indicadores.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El panel de administración tiene un enlace a la página de indicadores.
    - La página de indicadores retorna código HTTP `200 OK`
    - y muestra el indicador de la tasa de ocupación.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar la administradora de prueba.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: no existe la página de indicadores. El criterio no dice cómo se llega a la página: se espera un enlace en el panel, donde están las demás tareas de la administración (docs/uso.md, Administrador).

### [AC7-002]
> **Firma Implementación:** `test_ac7_002_acceso_sin_sesion_o_con_otro_rol`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
    - Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
    - La validadora Valeria Vidal.
    - El personal de apoyo Pablo Apoyo.
    - ===================
    - Una reserva confirmada de Sofía para el lunes 2027-04-05, con el bloque de las 08:10.
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - Un cliente HTTP sin sesión, otro con la sesión de Sofía, otro con la de Valeria y otro con la de Pablo.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Con cada uno de los cuatro clientes, abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-09
    - y pedir lo mismo como lo haría htmx, con la cabecera `HX-Request: true`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Ninguna de las ocho respuestas retorna código HTTP `200 OK`.
    - Ninguna de las ocho respuestas muestra el indicador de la tasa de ocupación.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión de los clientes HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: no existe la página de indicadores. El criterio no fija la respuesta (redirección a la entrada o `403`), solo que no se vean los indicadores. Si los gráficos piden sus datos a otra dirección, quien implemente la página la agrega a la Ejecución: proteger solo la página dejaría los datos a la vista.

### [AC8-001]
> **Firma Implementación:** `test_ac8_001_indicadores_de_la_lista_confirmada`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, abrir la página de indicadores
    - y leer los títulos de sus gráficos.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - La página muestra exactamente cuatro indicadores: la tasa de ocupación, el ranking de áreas, la distribución por estado y los bloques con mayor y menor demanda.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar la administradora de prueba.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: no existe la página de indicadores. Marcado `@pytest.mark.decision_pendiente`: el cliente todavía no confirma la lista. Supuesto: mientras tanto, la lista es la de AC1 a AC4. El criterio describe un paso del proyecto y no un comportamiento del sistema: lo que se puede probar es que la página cumpla la lista cuando exista.
>
> Depende de ADR-G-33. La decisión registra la lista que confirme el cliente.
