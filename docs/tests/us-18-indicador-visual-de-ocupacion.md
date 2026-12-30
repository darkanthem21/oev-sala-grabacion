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
- **AC1: Tasa de ocupación de la sala:** El dashboard debe mostrar la tasa de ocupación de la sala en un periodo seleccionable por el administrador. Se mide en horas sobre las que la sala ofreció, en tres tasas: asignada, confirmada y usada; la principal es la usada, la que tiene check-out de asistencia (ADR-G-32).
  - **[001]:** Tasa de ocupación de una semana con reservas de uno y de dos bloques (confirmar el flujo principal en que el administrador ve qué parte de las horas de la sala se usó, contando horas y no solicitudes)
  - **[002]:** Tasa de la misma sala en tres periodos distintos (garantizar que la tasa responde al periodo que elige el administrador, tanto en las horas de uso como en las ofrecidas)
  - **[003]:** Semana con solicitudes que no ocupan la sala (impedir que las solicitudes en revisión, rechazadas, retiradas o canceladas suban alguna tasa, y que la no confirmada y la reserva a la que nadie asistió cuenten como uso)
  - **[004]:** Semana con días bloqueados y un bloque quitado (asegurar que la tasa se calcula sobre las horas que la sala ofreció en esas fechas y no sobre la jornada teórica)
  - **[005]:** Periodo sin reservas y periodo sin bloques (prevenir una división por cero o una tasa inventada cuando no hay nada que medir)
  - **[006]:** Tasa de un periodo anterior a un cambio de la jornada (impedir que quitar o agregar bloques hoy cambie la tasa de las semanas que ya pasaron)
- **AC2: Ranking de unidades:** Debe mostrar el ranking de unidades o áreas académicas según cantidad de bloques solicitados y aprobados. Es una tabla en horas, ordenada por horas aprobadas (ADR-18-09, ADR-18-19).
  - **[001]:** Ranking de tres áreas con distinta cantidad de bloques (confirmar el flujo principal en que las áreas aparecen de más a menos horas aprobadas, cada una con sus horas solicitadas y aprobadas)
  - **[002]:** Área desactivada con solicitudes en el periodo (impedir que el ranking pierda la demanda de un área porque hoy ya no se ofrece)
  - **[003]:** Solicitante que pertenece a dos áreas (garantizar que las horas se cuentan una sola vez y solo en el área con que se pidió la sala)
  - **[004]:** Área con código HTML o JavaScript en su nombre (proteger el gráfico frente a un nombre con etiquetas o código, que debe mostrarse como texto)
- **AC3: Distribución de solicitudes por estado:** Debe mostrar la distribución de solicitudes por estado: aprobadas, rechazadas, canceladas e inasistencias. Se muestra como un flujo de tres etapas (solicitud, compromiso y uso), con cada solicitud en un solo estado (ADR-18-10).
  - **[001]:** Distribución con solicitudes en los cuatro estados (confirmar el flujo principal en que el administrador ve cuántas solicitudes avanzan y salen en cada etapa, contando una vez la que tiene dos bloques)
  - **[002]:** Solicitudes en revisión y retiradas (impedir que las solicitudes que la Oficina no resolvió se sumen a las aprobadas, rechazadas, canceladas o inasistencias)
  - **[003]:** Inasistencias por cada una de sus tres causas (asegurar que no confirmar, cancelar en la semana de la reserva y faltar según el check-out salen cada una en su estado, sin repetirse en otro)
- **AC4: Bloques con mayor y menor demanda:** Debe mostrar los bloques horarios con mayor y menor demanda. La demanda son las horas pedidas sobre las ofrecidas, por día de la semana y hora (ADR-18-04, ADR-18-11).
  - **[001]:** Demanda de tres bloques horarios (confirmar el flujo principal en que el administrador ve cuál es la franja más pedida y cuál la menos pedida)
  - **[002]:** Bloque de la jornada que nadie pidió (garantizar que la franja sin solicitudes aparece como la de menor demanda y no se omite)
  - **[003]:** Bloque muy pedido con pocas aprobaciones (verificar que la demanda cuenta lo que se solicitó y no solo lo que se aprobó)
  - **[004]:** Bloque horario quitado y vuelto a agregar a la jornada (asegurar que la demanda de un mismo horario se suma aunque la agenda lo haya registrado dos veces)
- **AC5: Filtros de los indicadores:** Todos los indicadores deben poder filtrarse por rango de fechas y por área académica. La tabla de unidades no se filtra por área: destaca la elegida (ADR-18-12).
  - **[001]:** Ranking, distribución y demanda con un rango de fechas (confirmar el flujo principal en que estos indicadores cuentan solo las solicitudes de las fechas elegidas)
  - **[002]:** Reservas en los extremos del rango (verificar que el rango incluye su primer y su último día y excluye el anterior y el siguiente)
  - **[003]:** Los cuatro indicadores con un área elegida (asegurar que el filtro por área académica alcanza a la ocupación, al flujo y a la demanda, y que la tabla de unidades sigue comparando todas)
  - **[004]:** Rango de fechas y área a la vez (garantizar que los indicadores cumplen los dos filtros y ninguno anula al otro)
  - **[005]:** Filtros con valores manipulados en la petición (prevenir errores del servidor ante fechas mal formadas, un rango invertido o un área que no existe)
  - **[006]:** Campos de filtro de la página (comprobar que la página ofrece el inicio, el término y el área académica, cada uno con su etiqueta vinculada)
  - **[007]:** Rango de fechas en el límite y fuera de él (verificar que se acepta un periodo de 366 días y que uno más largo, o con fechas fuera de 2000 a 2100, se rechaza con su aviso)
  - **[008]:** Otros indicadores con un rango y un área (asegurar que los dos filtros alcanzan también a la tasa de conflicto, a la capacidad desperdiciada y a los incidentes)
- **AC6: Periodo y actualización de cada gráfico:** Cada gráfico debe indicar el periodo que representa y la fecha de actualización de los datos. Los dos van una sola vez, en la cabecera, y valen para todos los gráficos: el periodo, la hora del cálculo y el último check-out (ADR-18-13).
  - **[001]:** Gráficos con un periodo elegido (confirmar el flujo principal en que la cabecera indica el inicio y el término del periodo, la hora del cálculo y el último check-out)
  - **[002]:** Gráficos sin elegir un periodo (asegurar que al entrar se muestra el mes en curso, que la cabecera lo dice y que los datos son de ese mes)
  - **[003]:** Fecha de actualización de una consulta nocturna (verificar que la hora del cálculo y el mes en curso son los de Chile y no los de UTC)
  - **[004]:** Datos que cambian entre dos consultas (impedir que un gráfico muestre datos antiguos con una hora de cálculo nueva)
- **AC7: Acceso solo para el administrador:** El dashboard debe ser accesible solo para el rol administrador.
  - **[001]:** Acceso de una administradora desde su panel (confirmar el flujo principal en que el panel de administración lleva a los indicadores y la administradora los ve)
  - **[002]:** Acceso sin sesión o con una cuenta de otro rol (impedir que un visitante, un solicitante, un validador o el personal de apoyo vean los indicadores, también al pedir solo sus datos)
- **AC8: Lista de indicadores confirmada por el cliente:** La lista de indicadores es la que aprobó el cliente el 2026-12-28 (`docs/indicadores-us-18.md`, ADR-G-33): flujo de solicitudes, ocupación, demanda y uso en el tiempo, presión de demanda por franja, tasa de conflicto, anticipación del envío, tiempo de respuesta, capacidad desperdiciada, anticipación de la cancelación, usos con incidente y tabla de unidades académicas. La página muestra todos y ninguno más.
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
    - Una reserva usada de Sofía (confirmada y con el check-out de que asistió) para el lunes 2027-04-05, con los dos bloques.
    - Una reserva usada de Sofía (confirmada y con el check-out de que asistió) para el miércoles 2027-04-07, con el bloque de las 08:10.
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-09
    - y leer el gráfico Ocupación.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - La cifra principal del gráfico es `30 %`: 4,5 horas de uso (3 bloques)
    - de `15 h` ofrecidas (10 bloques de 90 minutos).
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Baja
7. **Observación QA (Comentario):**
    - Defecto real desde `ed1621b` hasta hoy (`485e6c5`): al abrir los indicadores de un periodo ya terminado se repiten 3 consultas idénticas, las de tickets, bloques y bloqueos. Son 2 si no hay solicitudes en el periodo o si se filtra por área. Este caso pasa.
    - Causa: `comparacion` (`src/uso/indicadores/resumen.py`) vuelve a pedir las solicitudes y la oferta del periodo, que `calcular` (`src/uso/indicadores/pantalla.py`) ya había leído.
    - Corrección: pasar a `comparacion` las solicitudes ya filtradas y la oferta de `calcular`, y reutilizarlas cuando el corte es el último día del periodo. Con el periodo en curso se siguen leyendo como hoy.
    - Impacto: solo de rendimiento, unas 4 consultas de más por página, que no crecen con la cantidad de solicitudes. Ninguna cifra sale mal.

#### Notas:
> La cifra principal es la ocupación usada: horas con check-out de asistencia sobre horas ofrecidas (ADR-G-32, ADR-18-08). Contar solicitudes en vez de horas daría `20 %`. Las otras dos tasas, la asignada y la confirmada, las distingue AC1-003.

### [AC1-002]
> **Firma Implementación:** `test_ac1_002_tasa_de_tres_periodos`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
    - Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
    - La validadora Valeria Vidal.
    - ===================
    - Una reserva usada de Sofía (confirmada y con el check-out de que asistió) para el lunes 2027-04-05, con los dos bloques.
    - Una reserva usada de Sofía (confirmada y con el check-out de que asistió) para el miércoles 2027-04-07, con el bloque de las 08:10.
    - Una reserva usada de Sofía (confirmada y con el check-out de que asistió) para el martes 2027-04-13, con el bloque de las 08:10.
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
    - La tasa de la primera semana es `30 %`: 4,5 horas de uso de 15 ofrecidas.
    - La tasa de la segunda semana es `10 %`: 1,5 horas de uso de 15 ofrecidas.
    - La tasa de las dos semanas juntas es `20 %`: 6 horas de uso de 30 ofrecidas.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================

#### Notas:
> La tasa es la cifra principal del gráfico, la ocupación usada (ADR-18-08). El tercer periodo detecta un denominador fijo de una semana, que daría `40 %`. Que los otros indicadores respondan al rango lo prueba AC5-001.

### [AC1-003]
> **Firma Implementación:** `test_ac1_003_solicitudes_que_no_ocupan_la_sala`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
    - Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
    - La validadora Valeria Vidal.
    - ===================
    - Una reserva usada de Sofía (confirmada y con el check-out de que asistió) para el lunes 2027-04-05, con el bloque de las 08:10.
    - Una solicitud de Sofía en revisión para el martes 2027-04-06, con el bloque de las 08:10.
    - Una solicitud rechazada de Sofía para el miércoles 2027-04-07, con el bloque de las 08:10.
    - Una solicitud retirada por Sofía para el jueves 2027-04-08, con el bloque de las 08:10.
    - Una reserva aceptada para el jueves 2027-04-08, con el bloque de las 09:50, que Sofía no confirma.
    - Una reserva de Sofía para el viernes 2027-04-09, con el bloque de las 08:10, que cancela antes de la semana de la reserva.
    - Una reserva confirmada de Sofía para el viernes 2027-04-09, con el bloque de las 09:50, y el check-out de que no asistió.
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-09
    - y leer las tres tasas del gráfico Ocupación.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - La tasa usada es `10 %`: solo la reserva del lunes usó la sala.
    - La tasa confirmada es `20 %`: suma la reserva a la que nadie asistió.
    - La tasa asignada es `30 %`: suma además la reserva que Sofía no confirmó.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================

#### Notas:
> El gráfico separa la ocupación en tres tasas sobre las mismas horas ofrecidas (ADR-18-08): asignada (aceptada y sin cancelar), confirmada y usada (con check-out de asistencia). Una solicitud en revisión, rechazada, retirada o cancelada no suma en ninguna.
>
> La reserva a la que nadie asistió cuenta como confirmada y no como usada: es lo que decidió ADR-G-32 en su punto 2.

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
    - Una reserva usada de Sofía (confirmada y con el check-out de que asistió) para el jueves 2027-04-08, con los dos bloques.
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-09
    - y leer la tasa de ocupación, la cifra principal del gráfico Ocupación.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - La tasa de ocupación es `40 %`: 3 horas de uso de las 7,5 que se ofrecieron.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Eliminar los bloqueos de prueba.
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================

#### Notas:
> Un bloque bloqueado o quitado no se ofreció, así que no baja la tasa (ADR-18-08, ADR-G-32). Con la jornada teórica daría `20 %`; sin descontar solo el bloqueo, `22 %`; sin descontar solo el bloque quitado, `33 %`. El valor del fallo dice qué parte falta.

### [AC1-005]
> **Firma Implementación:** `test_ac1_005_periodo_sin_reservas_y_sin_bloques`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
    - Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
    - La validadora Valeria Vidal.
    - ===================
    - Una reserva usada de Sofía (confirmada y con el check-out de que asistió) para el lunes 2027-04-05, con el bloque de las 08:10.
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, abrir la página de indicadores con el periodo del 2027-04-12 al 2027-04-16, sin reservas,
    - y con el periodo del 2027-04-10 al 2027-04-11, un fin de semana sin bloques.
    - Leer el gráfico Ocupación de las dos respuestas.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Las dos respuestas retornan código HTTP `200 OK`.
    - La tasa de la semana sin reservas es `0 %`.
    - En el fin de semana, el gráfico Ocupación dice `"Sin horas ofrecidas en el período."`
    - y no muestra ningún porcentaje.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================

#### Notas:
> Sin horas ofrecidas no hay tasa que calcular: el gráfico muestra un aviso y no un porcentaje (ADR-G-32, punto 1). Con horas ofrecidas y sin reservas, la tasa sí existe y es `0 %`.

### [AC1-006]
> **Firma Implementación:** `test_ac1_006_tasa_anterior_a_un_cambio_de_jornada`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
    - Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
    - La validadora Valeria Vidal.
    - ===================
    - Una reserva usada de Sofía (confirmada y con el check-out de que asistió) para el lunes 2027-04-05, con el bloque de las 08:10.
    - Con el reloj en el lunes 2027-05-03 a las 09:00, los cinco bloques de las 09:50 quitados de la jornada.
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-09
    - y leer la tasa de ocupación, la cifra principal del gráfico Ocupación.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - La tasa de ocupación es `10 %`: 1,5 horas de uso de las 15 que se ofrecieron esa semana.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================

#### Notas:
> AC1-004 prueba un bloque quitado de una sola semana, que la agenda guarda con su fecha. Este prueba un cambio de la jornada: desde ADR-G-34, cada bloque guarda desde y hasta cuándo vale. Calculada con la jornada de hoy, la tasa daría `20 %`.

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
    - Una solicitud rechazada de Bruno para el viernes 2027-04-09, con los dos bloques.
    - ===================
    - Una solicitud de Carla en revisión para el viernes 2027-04-09, con el bloque de las 08:10.
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-09
    - y leer las filas de la tabla Unidades académicas.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - La tabla muestra las áreas en este orden: `"Educación Continua Online"`, `"Decanatura"` y `"Postgrado"`.
    - `"Educación Continua Online"` tiene `6 h` solicitadas y `3 h` aprobadas.
    - `"Decanatura"` tiene `7,5 h` solicitadas y `1,5 h` aprobadas.
    - `"Postgrado"` tiene `1,5 h` solicitadas y `0 h` aprobadas.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y las áreas de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================

#### Notas:
> El ranking es la tabla Unidades académicas: mide en horas y ordena por horas aprobadas, de mayor a menor (ADR-18-09, ADR-18-19). Decanatura pidió más horas que Educación Continua Online y es la primera en orden alfabético: ordenar por lo solicitado, por la cantidad de solicitudes o por el nombre la pondría primera. Cada bloque dura 90 minutos.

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
    - y leer las filas de la tabla Unidades académicas.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - La tabla muestra una vez el área `"Decanatura"`
    - con `3 h` solicitadas y `3 h` aprobadas.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================

#### Notas:
> Las áreas no se borran, y las solicitudes de una desactivada no cambian (docs/uso.md, Unidades): su demanda sigue siendo un dato del periodo.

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
    - y leer las filas de la tabla Unidades académicas.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - La tabla muestra una sola vez el área `"Decanatura"`
    - con `3 h` solicitadas y `3 h` aprobadas.
    - El área `"Educación Continua Online"` no aparece.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y las áreas de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================

#### Notas:
> Un área sin solicitudes en el periodo no se lista (ADR-G-32, punto 3).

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
    - y leer las filas de la tabla Unidades académicas.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - La tabla muestra el nombre del área como texto, con `1,5 h` solicitadas y aprobadas.
    - El HTML de la página no contiene `<script>alert(1)</script>` sin escapar.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================

#### Notas:
> Riesgo de seguridad propio de un gráfico: si sus datos van dentro de un `<script>`, el escape normal de las plantillas no alcanza. El nombre cierra esa etiqueta y abre otra.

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
    - y leer la tabla del gráfico Flujo de solicitudes.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - Entran 10 solicitudes creadas.
    - Avanzan 7 aprobadas,
    - salen 3 rechazadas,
    - salen 2 canceladas a tiempo
    - y sale 1 no confirmada.
    - Avanzan 4 confirmadas.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================

#### Notas:
> La distribución por estado es el Flujo de solicitudes, en tres etapas (ADR-18-10). «Aprobada» es toda solicitud aceptada, pase lo que pase después: por eso son 7, las 4 confirmadas, las 2 canceladas y la no confirmada. Cada salida tiene una cantidad distinta, para detectar dos estados intercambiados. La reserva de dos bloques cuenta una vez; contar bloques daría 11 creadas.
>
> La inasistencia según el check-out la prueba AC3-003, con las otras dos causas que cuentan como inasistencia en Sanciones.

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
    - y leer la tabla del gráfico Flujo de solicitudes.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - Avanza 1 aprobada.
    - Sale 1 retirada.
    - Salen 2 vencidas sin resolver: las dos en revisión, cuya fecha ya pasó.
    - Salen 0 rechazadas,
    - 0 canceladas, a tiempo o tarde,
    - y 0 que no asistieron o no confirmaron.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================

#### Notas:
> El flujo muestra aparte lo que la Oficina no resolvió: retirada, pendiente y vencida sin resolver (ADR-18-10). Una solicitud en revisión cuya fecha llegó ya no se puede aprobar: por eso sale como vencida y no sigue pendiente.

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
    - y leer la tabla del gráfico Flujo de solicitudes.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - Avanzan 3 aprobadas.
    - Sale 1 no confirmada,
    - sale 1 cancelada tarde
    - y sale 1 que no asistió.
    - Ninguna de las tres se repite en otro estado: 0 canceladas a tiempo, 0 usadas y 0 confirmadas sin check-out.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Eliminar el check-out de prueba.
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================

#### Notas:
> Las tres causas son las de ADR-G-05. El flujo las muestra separadas, cada una en su etapa, y cada solicitud está en un solo estado (ADR-18-10, ADR-G-32 punto 4). «Aprobadas» las incluye a las tres, porque fueron aceptadas.
>
> El flujo lee la ausencia directamente del check-out. El panel de Sanciones usa `Solicitud.objects.inasistencias()`, que además espera a que venza el plazo para corregirla: el reloj del caso está mucho después, así que los dos coinciden.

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
    - y leer las franjas de mayor y de menor demanda.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - La franja de mayor demanda es la del lunes a las `08:00`, con `1,00`.
    - La franja de las `09:00`, que comparten los dos primeros bloques, marca `0,93`.
    - La franja de menor demanda es la del lunes a las `12:00`, con `0,33`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================

#### Notas:
> La demanda se mide por franja: un día de la semana y una hora. Su valor son las horas pedidas sobre las ofrecidas, y cada bloque reparte sus minutos entre las horas que toca (ADR-18-04, ADR-18-11). De 09:00 a 10:00 hay 40 minutos del bloque de las 08:10, pedido 3 de 3 lunes, y 10 del de las 09:50, pedido 2 de 3: 140 de 150 minutos, `0,93`. A las 12:00 solo está el bloque de las 11:30, pedido 1 de 3.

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
    - y leer las franjas de menor demanda.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - La franja de menor demanda es la del lunes a las `12:00`, con `0,00`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================

#### Notas:
> A las 12:00 solo está el bloque de las 11:30 (ADR-18-04). Una consulta que parte de las solicitudes no ve el bloque que nadie pidió, y mostraría otra franja.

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
    - Una solicitud retirada por Sofía para el lunes 2027-04-12, con el bloque de las 08:10.
    - Reservas confirmadas de Sofía con el bloque de las 09:50 para los lunes 2027-04-05 y 2027-04-12.
    - Una reserva confirmada de Sofía con el bloque de las 11:30 para el lunes 2027-04-05.
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-16
    - y leer las franjas de mayor y de menor demanda.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - La franja de mayor demanda es la del lunes a las `08:00`, con `2,00`.
    - La franja de menor demanda es la del lunes a las `12:00`, con `0,50`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================

#### Notas:
> La demanda es todo lo que se pidió, aprobado o no, también lo retirado (ADR-18-11, ADR-G-32 punto 5): 4 solicitudes para 2 lunes ofrecidos dan `2,00`. Sin la retirada daría `1,50`. Contando solo lo aprobado, la franja de las 08:00 pasaría a ser la de menor demanda.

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
    - y leer las franjas de mayor y de menor demanda.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - La franja de mayor demanda es la del lunes a las `08:00`, con `0,75`.
    - La franja de menor demanda es la del lunes a las `10:00` o a las `11:00`, que solo ocupa el bloque de las 09:50, con `0,50`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================

#### Notas:
> Una franja es un día de la semana y una hora, no el registro del bloque en la agenda (ADR-18-04). El bloque se quita después de usada la primera reserva: quitarlo antes la cancelaría. El horario se ofreció los cuatro lunes y se pidió tres: `0,75`. Si solo se contara el bloque agregado después, daría `0,67`.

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
    - y leer la tabla de unidades, el flujo de solicitudes y las franjas de mayor y menor demanda.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - En la tabla de unidades, `"Decanatura"` tiene `3 h` solicitadas y `1,5 h` aprobadas.
    - El área `"Educación Continua Online"` no aparece.
    - En el flujo avanza 1 solicitud aprobada
    - y sale 1 rechazada.
    - La franja de mayor demanda es la del lunes a las `08:00`, con `2,00`.
    - La franja de menor demanda es la del lunes a las `10:00` o a las `11:00`, que solo ocupa el bloque de las 09:50, con `0,00`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y las áreas de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================

#### Notas:
> El rango es de la fecha de la reserva y no de la fecha en que se envió la solicitud (ADR-18-12; la excepción es el tiempo de respuesta). Todas las solicitudes se envían el mismo día, fuera del rango: un filtro por la fecha de envío no mostraría ninguna. El rango en la tasa de ocupación lo prueba AC1-002.

### [AC5-002]
> **Firma Implementación:** `test_ac5_002_reservas_en_los_extremos_del_rango`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
    - Un área activa `"Decanatura"` y la solicitante Sofía Solicitante de esa área.
    - La validadora Valeria Vidal.
    - ===================
    - Reservas usadas de Sofía (confirmadas y con el check-out de que asistió) con el bloque de las 08:10 para el lunes 2027-04-05, el martes 2027-04-06, el viernes 2027-04-09 y el lunes 2027-04-12.
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, abrir la página de indicadores con el periodo del 2027-04-06 al 2027-04-09
    - y leer el flujo de solicitudes y la tasa de ocupación.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - En el flujo avanzan 2 solicitudes aprobadas: la del primer y la del último día del rango.
    - La tasa de ocupación es `25 %`: 3 horas de uso de 12 ofrecidas.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================

#### Notas:
> Los dos extremos del rango se incluyen (ADR-G-32, punto 6), como en el historial de resoluciones (US-11 AC3-002).

### [AC5-003]
> **Firma Implementación:** `test_ac5_003_indicadores_de_un_area`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - La jornada semanal con dos bloques, solo los lunes: de 08:10 a 09:40 y de 09:50 a 11:20.
    - Dos áreas activas, `"Decanatura"` y `"Educación Continua Online"`; Bruno Díaz, solicitante de la primera, y Sofía Solicitante y Carla Soto, de la segunda.
    - La validadora Valeria Vidal.
    - ===================
    - Reservas usadas de Bruno (confirmadas y con el check-out de que asistió) con el bloque de las 08:10 para los lunes 2027-04-05 y 2027-04-12.
    - Una solicitud rechazada de Carla para el lunes 2027-04-05, con el bloque de las 09:50.
    - Reservas usadas de Sofía (confirmadas y con el check-out de que asistió) con el bloque de las 09:50 para los lunes 2027-04-05 y 2027-04-12.
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-16 y el área `"Decanatura"`
    - y leer la tasa de ocupación, la tabla de unidades, el flujo y las franjas de mayor y menor demanda.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - La tasa de ocupación es `50 %`: 3 horas de uso del área, de las 6 que ofreció la sala.
    - En el flujo avanzan 2 solicitudes aprobadas
    - y salen 0 rechazadas.
    - La franja de mayor demanda es la del lunes a las `08:00`, con `1,00`.
    - La franja de menor demanda es la del lunes a las `10:00` o a las `11:00`, que solo ocupa el bloque de las 09:50, con `0,00`.
    - La tabla de unidades sigue mostrando las dos áreas: `"Decanatura"` con `3 h` solicitadas y `3 h` aprobadas,
    - y `"Educación Continua Online"` con `4,5 h` y `3 h`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y las áreas de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================

#### Notas:
> La tasa de un área son sus horas de uso sobre todas las que ofreció la sala (ADR-18-12, ADR-G-32 punto 7). Sin el filtro, la tasa sería `100 %` y saldría la rechazada de Carla.
>
> La tabla de unidades no se filtra por área: compara las unidades entre sí y solo destaca la elegida (ADR-18-12). La jornada tiene solo lunes para que haya pocas franjas.

### [AC5-004]
> **Firma Implementación:** `test_ac5_004_rango_y_area_a_la_vez`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - La jornada semanal con dos bloques de lunes a viernes, de 08:10 a 09:40 y de 09:50 a 11:20 (10 bloques por semana).
    - Dos áreas activas, `"Decanatura"` y `"Educación Continua Online"`; Bruno Díaz, solicitante de la primera, y Sofía Solicitante, de la segunda.
    - La validadora Valeria Vidal.
    - ===================
    - Una reserva usada de Bruno (confirmada y con el check-out de que asistió) para el lunes 2027-04-05, con el bloque de las 08:10.
    - Una reserva usada de Bruno (confirmada y con el check-out de que asistió) para el lunes 2027-04-12, con los dos bloques.
    - Una reserva usada de Sofía (confirmada y con el check-out de que asistió) para el martes 2027-04-06, con los dos bloques.
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-09 y el área `"Decanatura"`
    - y leer la tasa de ocupación, la tabla de unidades y el flujo de solicitudes.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - La tasa de ocupación es `10 %`: 1,5 horas de uso de 15 ofrecidas.
    - En la tabla de unidades, `"Decanatura"` tiene `1,5 h` solicitadas y `1,5 h` aprobadas.
    - En el flujo avanza 1 solicitud aprobada.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y las áreas de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================

#### Notas:
> La segunda reserva de Bruno falla solo en el rango y la de Sofía solo en el área. Si se pierde el rango, `"Decanatura"` sube a `4,5 h`; si se pierde el área, la tasa sube a `30 %`.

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

#### Notas:
> El caso exige que la página no se caiga y permita corregir el filtro, como US-11 AC3-009. Hoy un valor inválido cae al mes en curso y el campo muestra su error.

### [AC5-006]
> **Firma Implementación:** `test_ac5_006_campos_de_filtro`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - Dos áreas activas, `"Decanatura"` y `"Educación Continua Online"`, y una desactivada, `"Postgrado"`.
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
    - que ofrece las áreas `"Decanatura"`, `"Educación Continua Online"` y `"Postgrado"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar la administradora y las áreas de prueba.
    - ===================

#### Notas:
> Los textos de las etiquetas son los de la página: el área se llama «Unidad», como en Sanciones. El filtro ofrece también las áreas desactivadas, porque su historial sigue siendo un dato (ADR-G-32, punto 8).

### [AC5-007]
> **Firma Implementación:** `test_ac5_007_rango_en_el_limite_y_fuera_de_el`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, abrir la página de indicadores con el periodo del 2027-01-01 al 2028-01-01, de 366 días,
    - con el periodo del 2027-01-01 al 2028-01-02, de 367 días,
    - y con el periodo del 1999-12-31 al 2000-01-31.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Las tres respuestas retornan código HTTP `200 OK`.
    - La primera no muestra ningún error y su cabecera indica `"Del 1 de enero de 2027 al 1 de enero de 2028"`.
    - La segunda muestra el error `"El período puede tener como máximo 366 días."`
    - y la tercera, `"Elige fechas entre 2000 y 2100."`.
    - La cabecera de las dos indica el mes en curso, `"Del 1 de mayo de 2027 al 31 de mayo de 2027"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar la administradora de prueba.
    - ===================

#### Notas:
> El límite es de `1c64180` y está en ADR-18-12. Un periodo rechazado cae al mes en curso y el campo muestra su error, como en AC5-005. En los commits anteriores a `1c64180` el caso falla, porque la página acepta cualquier rango.

### [AC5-008]
> **Firma Implementación:** `test_ac5_008_otros_indicadores_con_rango_y_area`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - La jornada semanal con dos bloques, solo los lunes: de 08:10 a 09:40 y de 09:50 a 11:20.
    - Dos áreas activas, `"Decanatura"` y `"Educación Continua Online"`; Bruno Díaz, solicitante de la primera, y Sofía Solicitante, de la segunda.
    - La validadora Valeria Vidal.
    - ===================
    - Una solicitud rechazada de Sofía para el lunes 2027-04-05, con el bloque de las 08:10.
    - Reservas usadas de Bruno (confirmadas y con el check-out de que asistió) con el bloque de las 08:10 para los lunes 2027-04-05 y 2027-04-19.
    - Una reserva aceptada de Bruno para el lunes 2027-04-12, con el bloque de las 08:10, que no confirma.
    - Una reserva usada de Sofía (confirmada y con el check-out de que asistió) para el lunes 2027-04-12, con el bloque de las 09:50.
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-16 y el área `"Decanatura"`
    - y leer la cifra de los gráficos Tasa de conflicto, Capacidad desperdiciada e Incidentes.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - La tasa de conflicto es `50 %`, 1 de 2 bloques pedidos por el área.
    - La capacidad desperdiciada es `50 %`, 1,5 h de 3 h aprobadas.
    - Los incidentes son `0 %`, de 1 uso.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y las áreas de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================

#### Notas:
> Cada cifra cambia si se pierde un filtro. Sin el área, la tasa de conflicto y la capacidad desperdiciada serían `33 %`, y los usos, 2. Sin el rango, la reserva del 2027-04-19 daría también `33 %`, `33 %` y 2 usos.
>
> AC5-001 a AC5-004 prueban los filtros en la ocupación, el flujo, la presión de demanda y la tabla de unidades. La demanda y uso por semana, la anticipación del envío, el tiempo de respuesta y la anticipación de la cancelación se comprueban solo por su título (AC8-001). El tiempo de respuesta se filtra por la fecha de envío y la anticipación de la cancelación necesita cancelaciones: piden otros datos.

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
    - Con el reloj en el lunes 2027-04-05 a las 09:45, el check-out de esa reserva: Sofía asistió.
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-09
    - y leer la línea de datos de la cabecera.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - La cabecera indica el periodo, `"Del 5 de abril de 2027 al 9 de abril de 2027"`,
    - la hora del cálculo, `"Calculado a las 10:00"`,
    - y hasta cuándo llegan los datos, `"Último check-out el 05/04 a las 09:45"`.
    - Es una sola línea, encima de todos los gráficos.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================

#### Notas:
> El periodo y la actualización se indican una sola vez, en la cabecera, y valen para todos los gráficos: comparten el mismo filtro y se calculan juntos (ADR-18-13). La página dice la hora del cálculo sin la fecha, porque se calcula al abrirla.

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
    - Una reserva confirmada de Sofía para el miércoles 2027-05-05, con el bloque de las 08:10.
    - ===================
    - Reloj fijado en el lunes 2027-05-03 a las 10:00.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, abrir la página de indicadores sin elegir un periodo
    - y leer la línea de datos de la cabecera y el flujo de solicitudes.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - La cabecera indica el mes en curso, `"Del 1 de mayo de 2027 al 31 de mayo de 2027"`.
    - El flujo cuenta solo la solicitud de ese mes: 1 creada.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================

#### Notas:
> Al entrar se muestra el mes en curso, completo (ADR-18-12, ADR-G-32 punto 6). La reserva de abril queda fuera: si los datos no fueran del periodo que dice la cabecera, el flujo contaría 2.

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
    - Reloj fijado en el lunes 2027-05-31 a las 23:30, hora de Chile.
    - La administradora Andrea Muñoz con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, abrir la página de indicadores sin elegir un periodo
    - y leer la línea de datos de la cabecera.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - La cabecera indica la hora de Chile, `"Calculado a las 23:30"`,
    - y el mes en curso en Chile, `"Del 1 de mayo de 2027 al 31 de mayo de 2027"`, y no junio, que es el mes de ese momento en UTC.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================

#### Notas:
> A las 23:30 de Chile (UTC−4 en mayo) ya es 1 de junio en UTC. La cabecera muestra la hora y no la fecha del cálculo (ADR-18-13), así que el día equivocado se vería en la hora o en el mes que se muestra al entrar.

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
    - Reloj fijado en el miércoles 2027-03-03 a las 11:00.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Como Andrea, volver a abrir la página de indicadores con el periodo del 2027-04-05 al 2027-04-09
    - y leer la tasa confirmada del gráfico Ocupación y la línea de datos de la cabecera.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - La tasa confirmada es `20 %`: incluye la reserva posterior a la primera consulta.
    - La cabecera indica la hora de la segunda consulta, `"Calculado a las 11:00"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================

#### Notas:
> Los datos se calculan cada vez que se abre la página (ADR-18-13, ADR-G-32 punto 9). Un resultado guardado mostraría `10 %`. Las reservas son futuras y todavía no tienen check-out: por eso se lee la tasa confirmada y no la usada.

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
    - y muestra el gráfico Ocupación.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar la administradora de prueba.
    - ===================

#### Notas:
> El criterio no dice cómo se llega a la página: la lleva un enlace del panel, donde están las demás tareas de la administración (docs/uso.md, Administrador).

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
    - Ninguna de las ocho respuestas muestra el gráfico Ocupación.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión de los clientes HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - Restaurar la jornada semanal que venía en la base.
    - ===================

#### Notas:
> El criterio no fija la respuesta (redirección a la entrada o `403`), solo que no se vean los indicadores. Los gráficos no piden sus datos a otra dirección: con htmx se vuelve a pedir la misma página, y por eso el caso la pide también así.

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
    - La página muestra exactamente estos once gráficos: `"Flujo de solicitudes"`, `"Ocupación"`, `"Demanda y uso por semana"`, `"Presión de demanda por franja"`, `"Tasa de conflicto"`, `"Anticipación del envío"`, `"Tiempo de respuesta"`, `"Capacidad desperdiciada"`, `"Anticipación de la cancelación"`, `"Incidentes"` y `"Unidades académicas"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar la administradora de prueba.
    - ===================

#### Notas:
> La lista es la de `docs/indicadores-us-18.md` (ADR-G-33). Los títulos son los de la página, que existe desde `3ab1b1c`. Sin solicitudes en el periodo, cada gráfico muestra igual su título. El periodo por defecto es el mes en curso, por eso la serie va por semana. La comparación con el período anterior, las tasas de paso y las franjas de mayor y menor demanda van dentro de otro gráfico y no tienen título propio de gráfico.
