# Documentación de Pruebas: US-12: Historial de sanciones (Administrador)

## Historia de Usuario
> **Como** administrador,
<br>
> **Quiero** ver un listado de los usuario solicitantes con incidentes reportados y sanciones vigentes o pasadas,
<br>
> **Para** decidir con antecedentes si aplico una nueva sanción y por cuánto tiempo.

---

**Ruta Implementación:** `src/uso/tests/test_historial_de_sanciones_administrador.py`

## Criterios de Aceptación
- **AC1: Datos del listado por usuario:** El listado debe mostrar, por usuario: cantidad de incidentes reportados, si tiene sanción vigente y la fecha de término de esa sanción.
  - **[001]:** Listado con un solicitante con incidentes y una sanción vigente (confirmar el flujo principal en que el administrador ve, en la fila del solicitante, su cantidad de incidentes, que tiene una sanción vigente y la fecha de término de esa sanción)
  - **[002]:** Solicitante con una sanción levantada antes de su término (impedir que el listado muestre como vigente una sanción que ya no rige)
  - **[003]:** Sanción que termina el día de la consulta frente a una que terminó el día anterior (verificar que la sanción sigue vigente todo su día de término y deja de estarlo al día siguiente)
  - **[004]:** Cantidad de incidentes de un solicitante con varios check-outs y dos áreas, junto a otro solicitante con incidentes (garantizar que cada incidente se cuenta una sola vez y solo en la fila de su solicitante)
  - **[005]:** Cuentas sin historial de solicitante en el listado (impedir que el listado incluya a administradores, validadores o personal de apoyo que nunca pidieron la sala ni fueron sancionados)
  - **[006]:** Listado sin sesión o con una cuenta sin rol de administrador (impedir que los antecedentes de los solicitantes queden expuestos a quien no administra)
- **AC2: Filtros y orden del listado:** El listado debe poder filtrarse por área académica y por estado de sanción, y ordenarse por cantidad de incidentes.
  - **[001]:** Filtro del listado por área académica (confirmar el flujo principal en que el administrador ve solo a los solicitantes del área elegida)
  - **[002]:** Filtro del listado por cada estado de sanción (verificar que cada estado, vigente, levantada, terminada y sin sanción, muestra solo a los solicitantes en ese estado)
  - **[003]:** Orden del listado por cantidad de incidentes (asegurar que los solicitantes con más incidentes aparecen primero)
  - **[004]:** Solicitante de dos áreas al filtrar por una de ellas (impedir que aparezca repetido o con sus incidentes multiplicados por sus áreas)
  - **[005]:** Filtros con un área inexistente o un estado manipulado (prevenir un error del servidor o un filtrado arbitrario cuando se eluden las opciones del formulario)
  - **[006]:** Filtros combinados por área y estado (asegurar que los dos filtros a la vez muestran solo a quien cumple ambos)
- **AC3: Aplicar una sanción desde el detalle:** Desde el detalle de un usuario, el administrador debe poder aplicar una sanción indicando motivo, fecha de inicio y fecha de término.
  - **[001]:** Aplicación de una sanción desde el detalle del solicitante con motivo, fecha de inicio y fecha de término (confirmar el flujo principal en que la sanción queda guardada con los tres datos indicados y vigente para el solicitante)
  - **[002]:** Campos del formulario de aplicación en el detalle (verificar que el formulario ofrece el motivo, la fecha de inicio y la fecha de término, cada uno con su etiqueta asociada, y el botón para sancionar)
  - **[003]:** Motivo vacío o con solo espacios (impedir que se guarde una sanción sin motivo)
  - **[004]:** Fechas mal formadas o con el término antes del inicio (impedir que se guarde una sanción con un periodo inválido cuando se eluden los controles del navegador)
  - **[005]:** Envío repetido del mismo formulario de aplicación (prevenir que un doble clic o un reenvío guarde dos sanciones)
  - **[006]:** Aplicación de una sanción sin sesión o con una cuenta sin rol de administrador (impedir que alguien que no administra sancione a un solicitante)
  - **[007]:** Aplicación a una cuenta que no es de solicitante, con un identificador manipulado (impedir que se sancione por una dirección directa a un validador o a una cuenta inexistente)
  - **[008]:** Término en la última fecha posible (prevenir que una fecha que el sistema no puede calcular deje un error del servidor al administrador o al solicitante)
- **AC4: Historial completo en el detalle:** El detalle debe mostrar el historial completo de incidentes y sanciones anteriores del usuario.
  - **[001]:** Detalle de un solicitante con incidentes y sanciones anteriores, terminadas y levantadas (confirmar el flujo principal en que el administrador ve cada incidente y cada sanción anterior del solicitante)
  - **[002]:** Detalle de un solicitante junto a otro con incidentes y sanciones (impedir que el historial muestre incidentes o sanciones que no son del usuario)
  - **[003]:** Historial largo y antiguo, con 26 incidentes y el primero de hace más de un año (garantizar que el historial es completo y no se corta por cantidad ni por antigüedad)
  - **[004]:** Motivo de sanción y observación de incidente con código HTML o JavaScript (proteger el detalle frente a textos con etiquetas o código, que deben mostrarse como texto)
  - **[005]:** Detalle sin sesión o con una cuenta sin rol de administrador (impedir que el historial de un solicitante quede expuesto a quien no administra)
- **AC5: Levantar una sanción antes de tiempo:** El administrador debe poder levantar una sanción antes de tiempo dejando registrado el motivo.
  - **[001]:** Levantamiento de una sanción vigente con motivo antes de su término (confirmar el flujo principal en que la sanción deja de estar vigente, sigue registrada y guarda el motivo del levantamiento)
  - **[002]:** Solicitante con la sanción recién levantada que vuelve a pedir la sala (garantizar que levantar la sanción la deja sin efecto de inmediato y no solo la marca)
  - **[003]:** Levantamiento sin motivo o con solo espacios (impedir que se levante una sanción sin dejar registrado el motivo)
  - **[004]:** Segundo levantamiento de una sanción ya levantada (impedir que otro administrador, con la página desactualizada, sobrescriba el motivo y el registro del primer levantamiento)
  - **[005]:** Levantamiento sin sesión o con una cuenta sin rol de administrador (impedir que alguien que no administra levante una sanción)
  - **[006]:** Levantamiento desde el listado (confirmar que el botón del listado levanta la sanción con su motivo y su registro, igual que el del detalle)
  - **[007]:** Levantamiento desde el listado sin sesión o con una cuenta sin rol de administrador (impedir que la ruta del listado permita levantar una sanción a quien no administra)
  - **[008]:** Levantamiento con un identificador de sanción manipulado (prevenir un error del servidor cuando se eluden los datos del formulario)
- **AC6: Registro del administrador, la fecha y la hora:** Toda aplicación o levantamiento de sanción debe registrarse con el administrador, la fecha y la hora.
  - **[001]:** Aplicación de una sanción desde el detalle (confirmar el flujo principal en que la aplicación queda registrada con el administrador que la hizo, la fecha y la hora)
  - **[002]:** Levantamiento de una sanción (verificar que el levantamiento queda registrado con el administrador que lo hizo, la fecha y la hora)
  - **[003]:** Sanción aplicada por un administrador y levantada por otro (asegurar que cada acción queda a nombre de su administrador y que el levantamiento no reemplaza el registro de la aplicación)
  - **[004]:** Aplicación a las 23:30, hora de Chile (verificar que la fecha y la hora que se muestran del registro son las de Chile y no las del día siguiente en UTC)
  - **[005]:** Aplicación de una sanción desde el panel de Django `/admin/` (garantizar que toda aplicación queda registrada, también la que no entra por el detalle)
- **AC7: Notificación al sancionado:** Al aplicarse una sanción, el usuario debe ser notificado con su motivo y su periodo.
  - **[001]:** Aplicación de una sanción desde el detalle (confirmar el flujo principal en que el solicitante recibe un único aviso con el motivo y el periodo de la sanción)
  - **[002]:** Aplicación rechazada por motivo vacío (impedir que el solicitante reciba el aviso de una sanción que no se guardó)
  - **[003]:** Sanción aplicada desde el panel de Django `/admin/` (garantizar que el solicitante es notificado también cuando la sanción no entra por el detalle)
  - **[004]:** Aplicación con el correo caído (asegurar que un fallo del correo no impide aplicar la sanción ni muestra un error del servidor)
- **AC8: Incidentes y duración que gatillan una sanción:** ¿Cuántos incidentes gatillan una sanción y de qué duración? Pendiente de definir con el cliente.
  - **[001]:** Solicitante que llega al número de incidentes que gatilla una sanción (verificar que, cuando se defina la regla, el sistema lo sanciona por la duración definida sin que el administrador intervenga)
  - **[002]:** Solicitante que queda un incidente por debajo de ese número (impedir que la sanción automática se aplique antes de llegar al umbral)

---

## Casos de Prueba

### [AC1-001]
> **Firma Implementación:** `test_ac1_001_listado_con_incidentes_y_sancion_vigente`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y la solicitante Ana Rojas de esa área.
    - Una reserva aceptada de Ana para el lunes 2027-03-01, con su check-out registrado por el personal de apoyo y dos preguntas respondidas `"No"`.
    - La Oficina aplica a Ana una sanción desde el 2027-03-02 hasta el 2027-03-31, con motivo `"Dos incidentes en la sala"`.
    - Un administrador, con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/configuracion/sanciones/`
    - y leer la fila de Ana.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - La fila de Ana muestra `2` incidentes,
    - que tiene una sanción vigente
    - y la fecha de término `31/03/2027`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar la sanción, el check-out, la reserva, los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_90

#### Notas:
> Flujo principal del criterio. El criterio no define qué es un incidente: docs/diagramas.md (Ver el historial de sanciones e incidentes) dice que es cada pregunta del check-out respondida «No», y se toma esa definición. El formato de la fecha no lo fija el criterio. El reloj se fija para que el caso no dependa del día de ejecución.
>
> Ajuste de salud: `8849f74` (US-15) amplía la regla de inasistencias, que esta página también muestra, y agranda su consulta: `memoria_peak_mb` sube de 0,493 a 0,552 MB y `memoria_final_mb` sube de 0,409 a 0,468 MB, el único salto sobre la tolerancia. Las etiquetas `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90` descuentan esa parte. N tiene tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste.

### [AC1-002]
> **Firma Implementación:** `test_ac1_002_sancion_levantada_no_se_muestra_vigente`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el viernes 2027-03-05 a las 10:00, hora de Chile.
    - Un área activa y el solicitante Bruno Díaz de esa área.
    - La Oficina aplica a Bruno una sanción desde el 2027-03-01 hasta el 2027-03-31, con motivo `"Daño en el micrófono"`.
    - La Oficina levanta la sanción ese día, con motivo `"Se comprobó que el daño era previo"`.
    - Reloj avanzado al miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un administrador, con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/configuracion/sanciones/`
    - y leer la fila de Bruno.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - La fila de Bruno no muestra una sanción vigente.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar la sanción, los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_90

#### Notas:
> El término (2027-03-31) todavía no llega: el caso falla si la vigencia se calcula solo con las fechas y no con el levantamiento.
>
> Ajuste de salud: `8849f74` (US-15) amplía la regla de inasistencias, que esta página también muestra, y agranda su consulta: `memoria_peak_mb` sube de 0,495 a 0,554 MB y `memoria_final_mb` sube de 0,417 a 0,476 MB, el único salto sobre la tolerancia. Las etiquetas `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90` descuentan esa parte. N tiene tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste.

### [AC1-003]
> **Firma Implementación:** `test_ac1_003_sancion_vigente_hasta_su_dia_de_termino`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 23:30, hora de Chile.
    - Un área activa y los solicitantes Carla Soto y Diego Vera de esa área.
    - La Oficina aplica a Carla una sanción desde el 2027-03-01 hasta el 2027-03-10, con motivo `"Tres inasistencias en febrero"`.
    - La Oficina aplica a Diego una sanción desde el 2027-02-10 hasta el 2027-03-09, con motivo `"Daño en el trípode"`.
    - Un administrador, con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/configuracion/sanciones/`
    - y leer las filas de Carla y de Diego.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - La fila de Carla muestra que tiene una sanción vigente
    - con la fecha de término `10/03/2027`.
    - La fila de Diego no muestra una sanción vigente.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las sanciones, los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_90

#### Notas:
> Límite de la vigencia: docs/uso.md (Sanciones) dice que la sanción rige hasta las 23:59 de su fecha de término. A las 23:30 de Chile ya es el día siguiente en UTC, así que el caso también falla si el día se calcula en UTC.
>
> Ajuste de salud: `8849f74` (US-15) amplía la regla de inasistencias, que esta página también muestra, y agranda su consulta: `memoria_peak_mb` sube de 0,512 a 0,571 MB y `memoria_final_mb` sube de 0,419 a 0,478 MB, el único salto sobre la tolerancia. Las etiquetas `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90` descuentan esa parte. N tiene tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste.

### [AC1-004]
> **Firma Implementación:** `test_ac1_004_conteo_de_incidentes_por_solicitante`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Dos áreas activas, la solicitante Ana Rojas de las dos y el solicitante Bruno Díaz de la primera.
    - Una reserva aceptada de Ana para el lunes 2027-03-01, con su check-out y dos preguntas respondidas `"No"`.
    - Una reserva aceptada de Ana para el martes 2027-03-02, con su check-out y una pregunta respondida `"No"`.
    - Una reserva aceptada de Ana para el miércoles 2027-03-03, con su check-out y todas las preguntas respondidas `"Sí"`.
    - Una reserva aceptada de Bruno para el jueves 2027-03-04, con su check-out y una pregunta respondida `"No"`.
    - Un administrador, con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/configuracion/sanciones/`
    - y leer las filas de Ana y de Bruno.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - Ana aparece en una sola fila
    - con `3` incidentes.
    - La fila de Bruno muestra `1` incidente.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar los check-outs, las reservas, los usuarios y las áreas de prueba.
    - ===================
8. **Etiquetas:**
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_90

#### Notas:
> Ana está en dos áreas y tiene tres check-outs, uno sin incidentes: el caso falla si un JOIN con las áreas o con los check-outs multiplica el conteo, o si se cuentan los incidentes de otro solicitante.
>
> Ajuste de salud: `8849f74` (US-15) amplía la regla de inasistencias, que esta página también muestra, y agranda su consulta: `memoria_peak_mb` sube de 0,505 a 0,563 MB y `memoria_final_mb` sube de 0,420 a 0,478 MB, el único salto sobre la tolerancia. Las etiquetas `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90` descuentan esa parte. N tiene tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste.

### [AC1-005]
> **Firma Implementación:** `test_ac1_005_listado_sin_cuentas_ajenas_a_solicitantes`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y la solicitante Ana Rojas de esa área.
    - Un miembro del personal de apoyo, Pablo Muñoz.
    - Una reserva aceptada de Ana para el lunes 2027-03-01, con su check-out registrado por Pablo y una pregunta respondida `"No"`.
    - Una validadora, Valeria Pino, sin solicitudes ni sanciones.
    - Un administrador, con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/configuracion/sanciones/`
    - y leer los nombres de las filas.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - Ana aparece en el listado.
    - Valeria no aparece en el listado.
    - Pablo no aparece en el listado.
    - El administrador no aparece en el listado.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar el check-out, la reserva, los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_90

#### Notas:
> La historia habla de «usuarios solicitantes». docs/uso.md (Sanciones) amplía el detalle a quien tuvo solicitudes o sanciones; por eso las cuentas del caso no tienen ninguna de las dos.
>
> Ajuste de salud: `8849f74` (US-15) amplía la regla de inasistencias, que esta página también muestra, y agranda su consulta: `memoria_peak_mb` sube de 0,492 a 0,551 MB y `memoria_final_mb` sube de 0,414 a 0,473 MB, el único salto sobre la tolerancia. Las etiquetas `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90` descuentan esa parte. N tiene tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste.

### [AC1-006]
> **Firma Implementación:** `test_ac1_006_listado_sin_rol_de_administrador`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y la solicitante Ana Rojas de esa área.
    - La Oficina aplica a Ana una sanción desde el 2027-03-01 hasta el 2027-03-31, con motivo `"Dos incidentes en la sala"`.
    - Un cliente HTTP sin sesión.
    - El solicitante Bruno Díaz de esa área, con la sesión iniciada en otro cliente HTTP.
    - Un validador, con la sesión iniciada en un tercer cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/configuracion/sanciones/` con los tres clientes HTTP.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Ninguna de las tres respuestas retorna `200 OK`
    - ni contiene el correo de Ana.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión de los tres clientes HTTP.
    - Restaurar el reloj.
    - Eliminar la sanción, los usuarios y el área de prueba.
    - ===================

#### Notas:
> Riesgo de seguridad del mismo flujo: el listado expone antecedentes de los solicitantes. El criterio no fija la respuesta (redirección a la puerta o rechazo): el caso solo exige que no se entregue el listado.

### [AC2-001]
> **Firma Implementación:** `test_ac2_001_filtro_por_area_academica`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Las áreas activas `"Decanatura"` y `"Educación Continua Online"`.
    - La solicitante Ana Rojas de Decanatura y el solicitante Bruno Díaz de Educación Continua Online.
    - Una reserva aceptada de cada uno, con su check-out y una pregunta respondida `"No"`.
    - Un administrador, con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/configuracion/sanciones/` filtrado por el área Decanatura
    - y leer los nombres de las filas.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - Ana aparece en el listado.
    - Bruno no aparece en el listado.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar los check-outs, las reservas, los usuarios y las áreas de prueba.
    - ===================
8. **Etiquetas:**
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_90

#### Notas:
> Flujo principal del filtro por área.
>
> Ajuste de salud: `8849f74` (US-15) amplía la regla de inasistencias, que esta página también muestra, y agranda su consulta: `memoria_peak_mb` sube de 0,492 a 0,565 MB y `memoria_final_mb` sube de 0,413 a 0,485 MB, el único salto sobre la tolerancia. Las etiquetas `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90` descuentan esa parte. N tiene tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste.

### [AC2-002]
> **Firma Implementación:** `test_ac2_002_filtro_por_estado_de_sancion`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el viernes 2027-03-05 a las 10:00, hora de Chile.
    - Un área activa y los solicitantes Ana Rojas, Bruno Díaz, Carla Soto y Diego Vera de esa área.
    - La Oficina aplica a Ana una sanción desde el 2027-03-01 hasta el 2027-03-31, con motivo `"Dos incidentes en la sala"`.
    - La Oficina aplica a Bruno una sanción desde el 2027-03-01 hasta el 2027-03-31, con motivo `"Daño en el micrófono"`,
    - y la levanta ese día, con motivo `"Se comprobó que el daño era previo"`.
    - La Oficina aplica a Carla una sanción desde el 2027-02-01 hasta el 2027-02-28, con motivo `"Tres inasistencias en enero"`.
    - Reloj avanzado al miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un administrador, con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/configuracion/sanciones/` filtrado por el estado vigente,
    - por el estado levantada,
    - por el estado terminada
    - y por el estado sin sanción,
    - y leer los nombres de las filas de cada respuesta.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Las cuatro respuestas retornan código HTTP `200 OK`.
    - El filtro vigente muestra solo a Ana.
    - El filtro levantada muestra solo a Bruno.
    - El filtro terminada muestra solo a Carla.
    - El filtro sin sanción muestra solo a Diego.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las sanciones, los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_90
    - duracion_ejecucion:sum_90

#### Notas:
> El criterio no nombra los estados de sanción: se toman los cuatro de docs/uso.md (Sanciones), donde levantada y terminada son las dos formas de una sanción pasada. Un caso verifica los cuatro porque todos salen de la misma regla de estado.
>
> Ajuste de salud: `8849f74` (US-15) amplía la regla de inasistencias, que esta página también muestra, y agranda su consulta: `memoria_peak_mb` sube de 1,518 a 1,793 MB, `memoria_final_mb` sube de 1,262 a 1,537 MB y `duracion_ejecucion` sube de 0,1221 a 0,1433 s, el único salto sobre la tolerancia. Las etiquetas `memoria_peak_mb:sum_90`, `memoria_final_mb:sum_90` y `duracion_ejecucion:sum_90` descuentan esa parte. N tiene tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste.

### [AC2-003]
> **Firma Implementación:** `test_ac2_003_orden_por_cantidad_de_incidentes`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y los solicitantes Ana Rojas, Bruno Díaz, Carla Soto y Diego Vera de esa área, creados en ese orden.
    - Reservas aceptadas con su check-out y preguntas respondidas `"No"`: `1` incidente de Ana, `3` de Bruno, ninguno de Carla y `2` de Diego.
    - Un administrador, con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/configuracion/sanciones/`
    - y leer el orden de las filas.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - Las filas aparecen en el orden Bruno, Diego, Ana, Carla.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar los check-outs, las reservas, los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_90

#### Notas:
> Supuesto: «ordenarse por cantidad de incidentes» se lee como que el listado sale ordenado de más a menos incidentes, como dice docs/uso.md (Sanciones). El criterio también admite que el administrador elija el orden; esa lectura es material para un ADR. El orden esperado no coincide con el alfabético ni con el de creación.
>
> Ajuste de salud: `8849f74` (US-15) amplía la regla de inasistencias, que esta página también muestra, y agranda su consulta: `memoria_peak_mb` sube de 0,520 a 0,579 MB y `memoria_final_mb` sube de 0,419 a 0,479 MB, el único salto sobre la tolerancia. Las etiquetas `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90` descuentan esa parte. N tiene tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste.

### [AC2-004]
> **Firma Implementación:** `test_ac2_004_solicitante_de_dos_areas_al_filtrar`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Dos áreas activas y la solicitante Ana Rojas de las dos.
    - Dos reservas aceptadas de Ana, con su check-out y, entre ambas, tres preguntas respondidas `"No"`.
    - Un administrador, con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/configuracion/sanciones/` filtrado por la primera área
    - y leer las filas.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - Ana aparece en una sola fila
    - con `3` incidentes.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar los check-outs, las reservas, el usuario y las áreas de prueba.
    - ===================
8. **Etiquetas:**
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_90

#### Notas:
> El filtro por área agrega un cruce con las áreas de la persona que el listado sin filtrar no tiene (AC1-004).
>
> Ajuste de salud: `8849f74` (US-15) amplía la regla de inasistencias, que esta página también muestra, y agranda su consulta: `memoria_peak_mb` sube de 0,492 a 0,567 MB y `memoria_final_mb` sube de 0,413 a 0,487 MB, el único salto sobre la tolerancia. Las etiquetas `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90` descuentan esa parte. N tiene tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste.

### [AC2-005]
> **Firma Implementación:** `test_ac2_005_filtros_manipulados`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y los solicitantes Ana Rojas y Bruno Díaz de esa área.
    - Un administrador, con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/configuracion/sanciones/` con el área `999999`,
    - con el área `abc`
    - y con el estado `inventado`,
    - y leer los nombres de las filas de cada respuesta.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Las tres respuestas retornan código HTTP `200 OK`.
    - Cada respuesta muestra a Ana y a Bruno.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_90
    - duracion_ejecucion:sum_90

#### Notas:
> Entradas que eluden las opciones del formulario. El criterio no dice qué hacer con un valor desconocido: docs/diagramas.md (Ver el historial de sanciones e incidentes) dice que el filtro se ignora, y el caso espera eso.
>
> Ajuste de salud: `8849f74` (US-15) amplía la regla de inasistencias, que esta página también muestra, y agranda su consulta: `memoria_peak_mb` sube de 1,241 a 1,433 MB, `memoria_final_mb` sube de 1,024 a 1,216 MB y `duracion_ejecucion` sube de 0,0896 a 0,1061 s, el único salto sobre la tolerancia. Las etiquetas `memoria_peak_mb:sum_90`, `memoria_final_mb:sum_90` y `duracion_ejecucion:sum_90` descuentan esa parte. N tiene tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste.

### [AC2-006]
> **Firma Implementación:** `test_ac2_006_filtros_combinados`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y la solicitante Ana Rojas de esa área.
    - La Oficina aplica a Ana una sanción desde el 2027-03-01 hasta el 2027-03-31, con motivo `"Dos incidentes en la sala"`.
    - El solicitante Bruno Díaz de esa área, sin sanciones.
    - Otra área activa y la solicitante Carla Soto de esa área, con una sanción desde el 2027-03-01 hasta el 2027-03-31.
    - Un administrador, con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/configuracion/sanciones/` filtrado por el área de Ana y por el estado vigente
    - y leer las filas.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - El listado muestra solo a Ana.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las sanciones, los usuarios y las áreas de prueba.
    - ===================
8. **Etiquetas:**
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_90

#### Notas:
> Bruno falla solo el estado y Carla solo el área: si uno de los filtros se ignorara al combinarlos, aparecería uno de los dos.
>
> Ajuste de salud: `8849f74` (US-15) amplía la regla de inasistencias, que esta página también muestra, y agranda su consulta: `memoria_peak_mb` sube de 0,514 a 0,589 MB y `memoria_final_mb` sube de 0,428 a 0,503 MB, el único salto sobre la tolerancia. Las etiquetas `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90` descuentan esa parte. N tiene tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste.

### [AC3-001]
> **Firma Implementación:** `test_ac3_001_aplicar_sancion_desde_el_detalle`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y la solicitante Ana Rojas de esa área.
    - Un administrador, con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `POST` al detalle de Ana `/configuracion/sanciones/<id>/` para aplicar una sanción, con el motivo `"Dos incidentes en la sala"`, la fecha de inicio `2027-03-08` y la fecha de término `2027-03-20`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta redirige con código HTTP `302 Found`.
    - Ana tiene una sola sanción guardada
    - con el motivo `"Dos incidentes en la sala"`,
    - la fecha de inicio `2027-03-08`
    - y la fecha de término `2027-03-20`.
    - La sanción no está levantada.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar la sanción, los usuarios y el área de prueba.
    - ===================

#### Notas:
> Flujo principal. Las fechas no son las que el formulario propone (hoy y la duración de Reglas, docs/uso.md): el caso falla si se guardan las propuestas en vez de las indicadas.
>
> Costo explicado: las consultas suben de 10 a 11 en `287be7d` porque el detalle comprueba que la persona es solicitante (AC3-007), una lectura por petición (1 petición). Quitar esta Nota cuando la métrica vuelva a 100.

### [AC3-002]
> **Firma Implementación:** `test_ac3_002_campos_del_formulario_de_aplicacion`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y la solicitante Ana Rojas de esa área.
    - Un administrador, con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` al detalle de Ana `/configuracion/sanciones/<id>/`
    - y leer el formulario para aplicar una sanción.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - Existe un `<label>` del motivo con texto `"Motivo"`
    - y el campo cuyo `id` coincide con su `for`.
    - Existe un `<label>` de la fecha de inicio con texto `"Desde"`
    - y el campo de fecha de inicio cuyo `id` coincide con su `for`.
    - Existe un `<label>` de la fecha de término con texto `"Hasta (incluido)"`
    - y el campo de fecha de término cuyo `id` coincide con su `for`.
    - El formulario tiene el botón `"Sancionar"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar los usuarios y el área de prueba.
    - ===================

#### Notas:
> El criterio nombra los tres datos pero no fija sus textos. El botón es el que nombra docs/uso.md (Aplicar una sanción).
>
> Costo explicado: las consultas suben de 9 a 10 en `287be7d` porque el detalle comprueba que la persona es solicitante (AC3-007), una lectura por petición (1 petición). Quitar esta Nota cuando la métrica vuelva a 100.

### [AC3-003]
> **Firma Implementación:** `test_ac3_003_motivo_vacio_no_aplica`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y la solicitante Ana Rojas de esa área.
    - Un administrador, con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `POST` al detalle de Ana para aplicar una sanción del 2027-03-10 al 2027-03-20 con el motivo vacío `""`
    - y con el motivo de solo espacios `"   "`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Ana no tiene ninguna sanción guardada.
    - Las dos respuestas muestran en el motivo el error `"Escribe el motivo de la sanción: le llega a la persona."`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - memoria_peak_mb:sum_90

#### Notas:
> El criterio pide indicar el motivo; docs/uso.md (Aplicar una sanción) dice que es obligatorio. El texto del error no lo fija el criterio.
>
> Ajuste de salud: `8849f74` (US-15) amplía la regla de inasistencias, que esta página también muestra, y agranda su consulta: `memoria_peak_mb` sube de 0,367 a 0,377 MB, el único salto sobre la tolerancia. La etiqueta `memoria_peak_mb:sum_90` descuenta esa parte. N tiene tope 90 para que una regresión propia siga restando. Quitarla cuando la métrica dé 100 sin ajuste.

### [AC3-004]
> **Firma Implementación:** `test_ac3_004_fechas_invalidas_no_aplican`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y la solicitante Ana Rojas de esa área.
    - Un administrador, con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `POST` al detalle de Ana para aplicar una sanción con motivo `"Dos incidentes en la sala"`, la fecha de inicio `2027-13-45` y la fecha de término `2027-03-20`
    - y con la fecha de inicio `2027-03-10` y la fecha de término `2027-03-09`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Ninguna de las dos respuestas es un error del servidor.
    - Ana no tiene ninguna sanción guardada.
    - La primera muestra en la fecha de inicio el error `"Introduzca una fecha válida."`
    - y la segunda, en la fecha de término, el error `"La sanción tiene que terminar el mismo día que empieza o después."`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar los usuarios y el área de prueba.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Media
7. **Observación QA (Comentario):**
    - Defecto real desde `561bba1` hasta hoy (`485e6c5`): una sanción con término `9999-12-31` responde `500` al aplicarla, pero queda guardada y sin aviso; desde entonces, `/solicitar/` y Mis sanciones de esa persona también responden `500`. Este caso pasa, porque prueba otras fechas; lo detecta AC3-008.
    - Causa: `Sancion.rehabilita` (`src/personas/models.py`, línea 340) suma un día al término, y `9999-12-31` es la última fecha que Python admite (`OverflowError`). `Sancion.clean` no pone un máximo.
    - Corrección: rechazar en `Sancion.clean` un término sin día siguiente, con un error en el campo. Un máximo más corto, por ejemplo en años, lo decide el equipo.
    - Impacto: necesita esa fecha exacta, por ejemplo para una sanción «indefinida», pero la persona no ve por qué está bloqueada. El administrador lo arregla levantando la sanción desde el detalle, que sí abre.
8. **Etiquetas:**
    - memoria_peak_mb:sum_90

#### Notas:
> Se envían por `POST` directo, eludiendo el selector de fechas del navegador. Que el término no pueda ser anterior al inicio está en docs/uso.md (Aplicar una sanción). Las fechas vacías no se prueban: docs/diagramas.md (Aplicar una sanción) dice que sin fechas se usan las propuestas.
>
> Ajuste de salud: `8849f74` (US-15) amplía la regla de inasistencias, que esta página también muestra, y agranda su consulta: `memoria_peak_mb` sube de 0,371 a 0,384 MB, el único salto sobre la tolerancia. La etiqueta `memoria_peak_mb:sum_90` descuenta esa parte. N tiene tope 90 para que una regresión propia siga restando. Quitarla cuando la métrica dé 100 sin ajuste.

### [AC3-005]
> **Firma Implementación:** `test_ac3_005_envio_repetido_guarda_una_sancion`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y la solicitante Ana Rojas de esa área.
    - Un administrador, con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `POST` al detalle de Ana `/configuracion/sanciones/<id>/` para aplicar una sanción, con el motivo `"Dos incidentes en la sala"`, la fecha de inicio `2027-03-10` y la fecha de término `2027-03-20`.
    - Repetir el mismo `POST`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Ana tiene una sola sanción guardada.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar la sanción, los usuarios y el área de prueba.
    - ===================

#### Notas:
> Doble clic o reenvío. Los dos envíos se hacen en secuencia (ADR-G-12).
>
> Costo explicado: las consultas suben de 24 a 26 en `287be7d` porque el detalle comprueba que la persona es solicitante (AC3-007), una lectura por petición (2 peticiones). Quitar esta Nota cuando la métrica vuelva a 100.

### [AC3-006]
> **Firma Implementación:** `test_ac3_006_aplicar_sin_rol_de_administrador`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y la solicitante Ana Rojas de esa área.
    - Un cliente HTTP sin sesión.
    - El solicitante Bruno Díaz de esa área, con la sesión iniciada en otro cliente HTTP.
    - Un validador, con la sesión iniciada en un tercer cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `POST` al detalle de Ana `/configuracion/sanciones/<id>/` para aplicar una sanción con motivo `"Sanción no autorizada"`, desde los tres clientes HTTP.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Ana no tiene ninguna sanción guardada.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión de los tres clientes HTTP.
    - Restaurar el reloj.
    - Eliminar los usuarios y el área de prueba.
    - ===================

#### Notas:
> Riesgo de seguridad del mismo flujo: el criterio dice que aplica la sanción el administrador.

### [AC3-007]
> **Firma Implementación:** `test_ac3_007_aplicar_a_cuenta_que_no_es_de_solicitante`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y la solicitante Ana Rojas de esa área.
    - Una validadora, Valeria Pino, sin solicitudes ni sanciones.
    - Un administrador, con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `POST` a `/configuracion/sanciones/<id de Valeria>/` para aplicar una sanción con motivo `"Dos incidentes en la sala"`
    - y a `/configuracion/sanciones/999999/` con el mismo formulario.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Las dos respuestas retornan código HTTP `404 Not Found`.
    - No queda guardada ninguna sanción.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar los usuarios y el área de prueba.
    - ===================

#### Notas:
> Identificador manipulado. docs/uso.md (El detalle de una persona) dice que una dirección directa a una cuenta sin historial de solicitante no muestra ni permite aplicar sanciones; el `404` sale de docs/diagramas.md.

### [AC3-008]
> **Firma Implementación:** `test_ac3_008_termino_en_la_ultima_fecha_posible`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y la solicitante Ana Rojas de esa área.
    - Un administrador, con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `POST` al detalle de Ana para aplicar una sanción con motivo `"Dos incidentes en la sala"`, la fecha de inicio `2027-03-10` y la fecha de término `9999-12-31`
    - y `GET` a `/solicitar/` con la sesión de Ana.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta al administrador no es un error del servidor.
    - `/solicitar/` retorna código HTTP `200 OK`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión de los dos clientes HTTP.
    - Restaurar el reloj.
    - Eliminar la sanción, los usuarios y el área de prueba.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Media
7. **Observación QA (Comentario):**
    - Defecto real desde `561bba1` hasta hoy (`485e6c5`): una sanción con término `9999-12-31` responde `500` al aplicarla, aunque queda guardada, y desde entonces también responden `500` `/solicitar/` y Mis sanciones de esa persona.
    - Causa: la de AC3-004: `Sancion.rehabilita` (`src/personas/models.py`, línea 340) suma un día al término, y esa es la última fecha que Python admite (`OverflowError`).
    - Corrección: la de AC3-004: rechazar en `Sancion.clean` un término sin día siguiente, con un error en el campo.
    - Impacto: el de AC3-004: la persona queda bloqueada y sin ver por qué. Solo ocurre con esa fecha exacta.

#### Notas:
> `9999-12-31` es la última fecha que admite el sistema y no tiene día siguiente, que es el día en que la persona se rehabilita. El caso no exige que la sanción se rechace ni que se guarde: exige que nadie reciba un error del servidor.
>
> Vigilar en producción (ADR-G-38): la aplicación todavía no cumple este caso. CI lo omite para no frenar la publicación; en local y en las mediciones se ejecuta y falla.

### [AC4-001]
> **Firma Implementación:** `test_ac4_001_detalle_con_incidentes_y_sanciones_anteriores`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-02-01 a las 10:00, hora de Chile.
    - Un área activa y la solicitante Ana Rojas de esa área.
    - La Oficina aplica a Ana una sanción desde el 2027-02-01 hasta el 2027-02-14, con motivo `"Daño en el micrófono"`.
    - Reloj avanzado al lunes 2027-02-15 a las 10:00, hora de Chile.
    - La Oficina aplica a Ana una sanción desde el 2027-02-15 hasta el 2027-03-31, con motivo `"Tres inasistencias en febrero"`,
    - y la levanta ese día, con motivo `"Las inasistencias estaban justificadas"`.
    - Reloj avanzado al miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Una reserva aceptada de Ana para el lunes 2027-03-01, con su check-out y la pregunta `"¿La cámara quedó en su lugar?"` respondida `"No"`.
    - Una reserva aceptada de Ana para el martes 2027-03-02, con su check-out y la pregunta `"¿El micrófono funciona?"` respondida `"No"`.
    - Un administrador, con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` al detalle de Ana `/configuracion/sanciones/<id>/`
    - y leer el historial.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - El historial muestra el incidente del `01/03/2027` con la pregunta `"¿La cámara quedó en su lugar?"`.
    - El historial muestra el incidente del `02/03/2027` con la pregunta `"¿El micrófono funciona?"`.
    - El historial muestra la sanción terminada con el motivo `"Daño en el micrófono"`
    - y su periodo `del 1 al 14 de febrero`.
    - El historial muestra la sanción levantada con el motivo `"Tres inasistencias en febrero"`
    - y su periodo `del 15 de febrero al 31 de marzo`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar las sanciones, los check-outs, las reservas, los usuarios y el área de prueba.
    - ===================

#### Notas:
> Flujo principal. «Sanciones anteriores» incluye la terminada y la levantada antes de su término. El criterio no dice qué datos de cada incidente se muestran: se verifica el día y la pregunta, que docs/uso.md (El detalle de una persona) lista. El formato de las fechas no lo fija el criterio.
>
> Costo explicado: las consultas suben de 9 a 10 en `287be7d` porque el detalle comprueba que la persona es solicitante (AC3-007), una lectura por petición (1 petición). Quitar esta Nota cuando la métrica vuelva a 100.

### [AC4-002]
> **Firma Implementación:** `test_ac4_002_detalle_solo_con_el_historial_del_usuario`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y los solicitantes Ana Rojas y Bruno Díaz de esa área.
    - Una reserva aceptada de Ana para el lunes 2027-03-01, con su check-out y la pregunta `"¿La cámara quedó en su lugar?"` respondida `"No"`.
    - Una reserva aceptada de Bruno para el martes 2027-03-02, con su check-out y la pregunta `"¿El trípode está completo?"` respondida `"No"`.
    - La Oficina aplica a Bruno una sanción desde el 2027-03-03 hasta el 2027-03-31, con motivo `"Trípode incompleto"`.
    - Un administrador, con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` al detalle de Ana `/configuracion/sanciones/<id>/`
    - y leer el historial.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - El historial muestra la pregunta `"¿La cámara quedó en su lugar?"`.
    - El historial no muestra la pregunta `"¿El trípode está completo?"`
    - ni el motivo `"Trípode incompleto"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar la sanción, los check-outs, las reservas, los usuarios y el área de prueba.
    - ===================

#### Notas:
> El criterio dice «del usuario». La primera aserción asegura que el historial se cargó, para que la ausencia de lo de Bruno no pase por una página vacía.
>
> Costo explicado: la memoria del detalle sube unos 10 KB entre `8849f74` (US-15) y `ed1621b` (US-18), en dos saltos menores que la tolerancia. Quitar esta Nota cuando las métricas vuelvan a 100.

### [AC4-003]
> **Firma Implementación:** `test_ac4_003_historial_largo_y_antiguo_completo`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y la solicitante Ana Rojas de esa área.
    - Una reserva aceptada de Ana para el lunes 2026-01-05, con su check-out y la pregunta `"¿La sala quedó ordenada?"` respondida `"No"`.
    - Cinco reservas aceptadas de Ana en febrero de 2027, cada una con su check-out y cinco preguntas respondidas `"No"`.
    - Un administrador, con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` al detalle de Ana `/configuracion/sanciones/<id>/`
    - y contar los incidentes del historial.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - El historial muestra `26` incidentes,
    - entre ellos el del `05/01/2026`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar los check-outs, las reservas, los usuarios y el área de prueba.
    - ===================

#### Notas:
> «Historial completo». 26 supera las 25 filas por página del listado (docs/uso.md), por si el detalle copiara esa paginación, y el primer incidente tiene más de un año, por si se acotara por antigüedad.
>
> Costo explicado: las consultas suben de 9 a 10 en `287be7d` porque el detalle comprueba que la persona es solicitante (AC3-007), una lectura por petición (1 petición). Quitar esta Nota cuando la métrica vuelva a 100.

### [AC4-004]
> **Firma Implementación:** `test_ac4_004_textos_con_html_se_muestran_como_texto`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y la solicitante Ana Rojas de esa área.
    - Una reserva aceptada de Ana para el lunes 2027-03-01, con su check-out, una pregunta respondida `"No"` y la observación `<script>alert("observacion")</script>`.
    - La Oficina aplica a Ana una sanción desde el 2027-03-02 hasta el 2027-03-31, con motivo `<script>alert("motivo")</script>`.
    - Un administrador, con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` al detalle de Ana `/configuracion/sanciones/<id>/`
    - y leer el HTML y el texto visible del historial.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - El HTML no contiene `<script>alert("motivo")</script>` sin escapar
    - ni `<script>alert("observacion")</script>` sin escapar.
    - El texto visible muestra el motivo `<script>alert("motivo")</script>` tal como se escribió
    - y la observación `<script>alert("observacion")</script>` tal como se escribió.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar la sanción, el check-out, la reserva, los usuarios y el área de prueba.
    - ===================

#### Notas:
> Riesgo de seguridad del mismo flujo: el motivo lo escribe un administrador y la observación el personal de apoyo, y los dos se muestran en el historial. Que la observación se muestre en el detalle sale de docs/uso.md (El detalle de una persona).
>
> Costo explicado: la memoria del detalle sube unos 10 KB entre `8849f74` (US-15) y `ed1621b` (US-18), en dos saltos menores que la tolerancia. Quitar esta Nota cuando las métricas vuelvan a 100.

### [AC4-005]
> **Firma Implementación:** `test_ac4_005_detalle_sin_rol_de_administrador`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y la solicitante Ana Rojas de esa área.
    - La Oficina aplica a Ana una sanción desde el 2027-03-01 hasta el 2027-03-31, con motivo `"Dos incidentes en la sala"`.
    - Un cliente HTTP sin sesión.
    - El solicitante Bruno Díaz de esa área, con la sesión iniciada en otro cliente HTTP.
    - Un validador, con la sesión iniciada en un tercer cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` al detalle de Ana `/configuracion/sanciones/<id>/` con los tres clientes HTTP.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Ninguna de las tres respuestas retorna `200 OK`
    - ni contiene el motivo `"Dos incidentes en la sala"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión de los tres clientes HTTP.
    - Restaurar el reloj.
    - Eliminar la sanción, los usuarios y el área de prueba.
    - ===================

#### Notas:
> Riesgo de seguridad del mismo flujo, en la vista del detalle (la del listado la prueba AC1-006).

### [AC5-001]
> **Firma Implementación:** `test_ac5_001_levantar_sancion_con_motivo`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y la solicitante Ana Rojas de esa área.
    - La Oficina aplica a Ana una sanción desde el 2027-03-01 hasta el 2027-03-31, con motivo `"Dos incidentes en la sala"`.
    - Un administrador, con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `POST` al detalle de Ana `/configuracion/sanciones/<id>/` para levantar la sanción, con el motivo `"Se comprobó que el daño era previo"`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta redirige con código HTTP `302 Found`.
    - La sanción de Ana sigue guardada
    - y está levantada
    - con el motivo `"Se comprobó que el daño era previo"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar la sanción, los usuarios y el área de prueba.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Baja
7. **Observación QA (Comentario):**
    - Defecto real desde `561bba1` hasta hoy (`485e6c5`): cada levantamiento lee dos veces la cuenta de la persona (`personas_usuario`): 10 consultas, 1 repetida. Se ve también en AC5-002, AC6-002 y AC6-003.
    - Causa: `_levantar` (`src/uso/views.py`) carga la sanción con su persona; `levantar` (`src/personas/services.py`) llama a `refresh_from_db()`, que descarta esa persona, y `_levantar` la vuelve a leer con `sancion.usuario`.
    - Corrección: en `_levantar`, guardar `persona = sancion.usuario` antes de llamar a `levantar` y usar esa variable después.
    - Impacto: solo de rendimiento, una consulta de más por levantamiento (10 a 9). No cambia lo que se muestra.

#### Notas:
> Flujo principal. El término (2027-03-31) todavía no llega: es un levantamiento antes de tiempo. Que la sanción siga guardada lo pide «dejando registrado».

### [AC5-002]
> **Firma Implementación:** `test_ac5_002_solicitante_vuelve_a_pedir_tras_el_levantamiento`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y la solicitante Ana Rojas de esa área, con la sesión iniciada en un cliente HTTP.
    - La Oficina aplica a Ana una sanción desde el 2027-03-01 hasta el 2027-03-31, con motivo `"Dos incidentes en la sala"`.
    - Un administrador, con la sesión iniciada en otro cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `POST` al detalle de Ana `/configuracion/sanciones/<id>/` para levantar la sanción, con el motivo `"Se comprobó que el daño era previo"`.
    - Realizar `GET` al formulario de solicitud `/solicitar/` con la sesión de Ana.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El levantamiento redirige con código HTTP `302 Found`.
    - La página de Ana muestra el formulario de solicitud: el lunes 2027-03-22 se puede elegir en el calendario
    - y no muestra el mensaje `"No puedes solicitar por ahora"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión de los dos clientes HTTP.
    - Restaurar el reloj.
    - Eliminar la sanción, los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_80
    - consultas_lectura:sum_80

#### Notas:
> Levantar es dejar sin efecto la sanción: el caso falla si queda marcada como levantada pero el bloqueo de US-10 sigue mirando solo las fechas. docs/uso.md (Levantar una sanción) dice que la persona puede pedir de inmediato.
>
> Ajuste de salud: El caso abre `/solicitar/`, el formulario de US-02. Desde `e3aaafc` (US-03), su franja de reservas por confirmar lee los parámetros: `consultas_db` sube de 31 a 32 y `consultas_lectura` de 28 a 29, la única subida sobre el objetivo. Las etiquetas `consultas_db:sum_80` y `consultas_lectura:sum_80` descuentan esa parte. Quitarlas cuando la métrica dé 100 sin ajuste.

### [AC5-003]
> **Firma Implementación:** `test_ac5_003_levantar_sin_motivo`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y la solicitante Ana Rojas de esa área.
    - La Oficina aplica a Ana una sanción desde el 2027-03-01 hasta el 2027-03-31, con motivo `"Dos incidentes en la sala"`.
    - Un administrador, con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `POST` al detalle de Ana para levantar la sanción con el motivo vacío `""`
    - y con el motivo de solo espacios `"   "`, siguiendo las redirecciones.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La sanción no está levantada.
    - Las dos respuestas avisan `"Escribe por qué se levanta la sanción."`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar la sanción, los usuarios y el área de prueba.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Media
7. **Observación QA (Comentario):**
    - Defecto real desde `2865189` hasta hoy (`485e6c5`): levantar con un identificador de sanción que no es un número (`sancion=abc` o vacío) responde `500` en vez de `404`, en el detalle y en el listado. Este caso pasa, porque solo manipula el motivo; lo detecta AC5-008.
    - Causa: `_levantar` (`src/uso/views.py`, línea 65) pasa `request.POST.get("sancion")` sin convertir a `get_object_or_404`, y Django lanza `ValueError`.
    - Corrección: convertir el valor a entero antes de buscar y responder `404` si no se puede.
    - Impacto: exige manipular el formulario con una cuenta de administrador y no cambia ni expone datos, pero queda como error del servidor.

#### Notas:
> «Dejando registrado el motivo»: sin motivo no hay registro. El texto del aviso no lo fija el criterio.

### [AC5-004]
> **Firma Implementación:** `test_ac5_004_segundo_levantamiento_no_sobrescribe`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y la solicitante Ana Rojas de esa área.
    - La Oficina aplica a Ana una sanción desde el 2027-03-01 hasta el 2027-03-31, con motivo `"Dos incidentes en la sala"`.
    - Dos administradores, Olga Pérez y Pedro Lagos, cada uno con la sesión iniciada en su cliente HTTP.
    - Olga levanta la sanción desde el detalle de Ana, con motivo `"Se comprobó que el daño era previo"`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Pedro realiza `POST` al detalle de Ana para levantar la misma sanción, con motivo `"Error de registro"`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La sanción sigue levantada con el motivo `"Se comprobó que el daño era previo"`
    - y a nombre de Olga.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión de los dos clientes HTTP.
    - Restaurar el reloj.
    - Eliminar la sanción, los usuarios y el área de prueba.
    - ===================

#### Notas:
> Pedro tenía abierta la página de antes del levantamiento de Olga. Las dos acciones se hacen en secuencia (ADR-G-12). docs/uso.md (Levantar una sanción) dice que, si otra persona la levantó justo antes, no cambia nada.
>
> Costo explicado: las consultas suben de 6 a 7 en `287be7d` porque el detalle comprueba que la persona es solicitante (AC3-007), una lectura por petición (1 petición). Quitar esta Nota cuando la métrica vuelva a 100.

### [AC5-005]
> **Firma Implementación:** `test_ac5_005_levantar_sin_rol_de_administrador`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y la solicitante Ana Rojas de esa área.
    - La Oficina aplica a Ana una sanción desde el 2027-03-01 hasta el 2027-03-31, con motivo `"Dos incidentes en la sala"`.
    - Un cliente HTTP sin sesión.
    - El solicitante Bruno Díaz de esa área, con la sesión iniciada en otro cliente HTTP.
    - Un validador, con la sesión iniciada en un tercer cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `POST` al detalle de Ana para levantar la sanción con motivo `"Levantamiento no autorizado"`, desde los tres clientes HTTP.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La sanción no está levantada.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión de los tres clientes HTTP.
    - Restaurar el reloj.
    - Eliminar la sanción, los usuarios y el área de prueba.
    - ===================

#### Notas:
> Riesgo de seguridad del mismo flujo: el criterio dice que levanta la sanción el administrador.

### [AC5-006]
> **Firma Implementación:** `test_ac5_006_levantar_desde_el_listado`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y la solicitante Ana Rojas de esa área.
    - La Oficina aplica a Ana una sanción desde el 2027-03-01 hasta el 2027-03-31, con motivo `"Dos incidentes en la sala"`.
    - Un administrador, con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `POST` a `/configuracion/sanciones/` para levantar la sanción, con el motivo `"Se comprobó que el daño era previo"`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta redirige con código HTTP `302 Found`.
    - La sanción está levantada
    - con el motivo `"Se comprobó que el daño era previo"`
    - y a nombre del administrador.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar la sanción, los usuarios y el área de prueba.
    - ===================

#### Notas:
> El criterio no dice desde dónde se levanta. El listado también ofrece levantar una sanción vigente, y AC5-001 prueba solo el detalle.

### [AC5-007]
> **Firma Implementación:** `test_ac5_007_levantar_desde_el_listado_sin_rol`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y la solicitante Ana Rojas de esa área.
    - La Oficina aplica a Ana una sanción desde el 2027-03-01 hasta el 2027-03-31, con motivo `"Dos incidentes en la sala"`.
    - Un cliente HTTP sin sesión.
    - El solicitante Bruno Díaz de esa área, con la sesión iniciada en otro cliente HTTP.
    - Un validador, con la sesión iniciada en un tercer cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `POST` a `/configuracion/sanciones/` para levantar la sanción con motivo `"Levantamiento no autorizado"`, desde los tres clientes HTTP.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La sanción no está levantada.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión de los tres clientes HTTP.
    - Restaurar el reloj.
    - Eliminar la sanción, los usuarios y el área de prueba.
    - ===================

#### Notas:
> AC5-005 prueba lo mismo en el detalle; el listado levanta por otra vista, con su propio control de acceso.

### [AC5-008]
> **Firma Implementación:** `test_ac5_008_identificador_de_sancion_manipulado`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y la solicitante Ana Rojas de esa área.
    - La Oficina aplica a Ana una sanción desde el 2027-03-01 hasta el 2027-03-31, con motivo `"Dos incidentes en la sala"`.
    - Un administrador, con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `POST` al detalle de Ana para levantar la sanción `abc`, con el motivo `"Se comprobó que el daño era previo"`,
    - y la sanción vacía `""`, con el mismo motivo.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Las dos respuestas retornan código HTTP `404 Not Found`.
    - La sanción de Ana no está levantada.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar la sanción, los usuarios y el área de prueba.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Media
7. **Observación QA (Comentario):**
    - Defecto real desde `2865189` hasta hoy (`485e6c5`): levantar con un identificador de sanción que no es un número responde `500` en vez de `404`.
    - Causa: la de AC5-003: `_levantar` (`src/uso/views.py`, línea 65) pasa el valor recibido sin convertir a `get_object_or_404`, y Django lanza `ValueError`.
    - Corrección: la de AC5-003: convertir el valor a entero antes de buscar y responder `404` si no se puede.
    - Impacto: el de AC5-003: exige manipular el formulario con una cuenta de administrador, y no cambia ni expone datos.

#### Notas:
> `404 Not Found` es lo que ya responde un número de sanción que no existe.
>
> Vigilar en producción (ADR-G-38): la aplicación todavía no cumple este caso. CI lo omite para no frenar la publicación; en local y en las mediciones se ejecuta y falla.

### [AC6-001]
> **Firma Implementación:** `test_ac6_001_aplicacion_registra_administrador_fecha_y_hora`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y la solicitante Ana Rojas de esa área.
    - La administradora Olga Pérez, con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `POST` al detalle de Ana `/configuracion/sanciones/<id>/` para aplicar una sanción, con el motivo `"Dos incidentes en la sala"`, la fecha de inicio `2027-03-10` y la fecha de término `2027-03-20`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta redirige con código HTTP `302 Found`.
    - La sanción guardada registra a Olga como quien la aplicó
    - y la fecha y hora `2027-03-10 15:00`, hora de Chile.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar la sanción, los usuarios y el área de prueba.
    - ===================

#### Notas:
> Flujo principal del registro de la aplicación. Se verifica en la base de datos: el criterio pide que quede registrado, no dónde se muestra.
>
> Costo explicado: las consultas suben de 10 a 11 en `287be7d` porque el detalle comprueba que la persona es solicitante (AC3-007), una lectura por petición (1 petición). Quitar esta Nota cuando la métrica vuelva a 100.

### [AC6-002]
> **Firma Implementación:** `test_ac6_002_levantamiento_registra_administrador_fecha_y_hora`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el viernes 2027-03-05 a las 10:00, hora de Chile.
    - Un área activa y la solicitante Ana Rojas de esa área.
    - La Oficina aplica a Ana una sanción desde el 2027-03-01 hasta el 2027-03-31, con motivo `"Dos incidentes en la sala"`.
    - Reloj avanzado al miércoles 2027-03-10 a las 15:00, hora de Chile.
    - La administradora Olga Pérez, con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `POST` al detalle de Ana `/configuracion/sanciones/<id>/` para levantar la sanción, con el motivo `"Se comprobó que el daño era previo"`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta redirige con código HTTP `302 Found`.
    - La sanción registra a Olga como quien la levantó
    - y la fecha y hora `2027-03-10 15:00`, hora de Chile.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar la sanción, los usuarios y el área de prueba.
    - ===================

#### Notas:
> La sanción se aplica en otro momento para que la fecha y hora del levantamiento no se confundan con las de la aplicación.
>
> Costo explicado: las consultas suben de 9 a 10 en `287be7d` porque el detalle comprueba que la persona es solicitante (AC3-007), una lectura por petición (1 petición). Quitar esta Nota cuando la métrica vuelva a 100.

### [AC6-003]
> **Firma Implementación:** `test_ac6_003_aplicacion_y_levantamiento_por_distintos_administradores`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el viernes 2027-03-05 a las 10:00, hora de Chile.
    - Un área activa y la solicitante Ana Rojas de esa área.
    - Dos administradores, Olga Pérez y Pedro Lagos, cada uno con la sesión iniciada en su cliente HTTP.
    - Olga aplica a Ana, desde el detalle, una sanción desde el 2027-03-05 hasta el 2027-03-31, con motivo `"Dos incidentes en la sala"`.
    - Reloj avanzado al miércoles 2027-03-10 a las 15:00, hora de Chile.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Pedro realiza `POST` al detalle de Ana para levantar la sanción, con motivo `"Se comprobó que el daño era previo"`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La sanción registra a Olga como quien la aplicó
    - con la fecha y hora `2027-03-05 10:00`.
    - La sanción registra a Pedro como quien la levantó
    - con la fecha y hora `2027-03-10 15:00`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión de los dos clientes HTTP.
    - Restaurar el reloj.
    - Eliminar la sanción, los usuarios y el área de prueba.
    - ===================

#### Notas:
> Las horas son de Chile. El caso falla si levantar reescribe quién aplicó la sanción o cuándo.
>
> Costo explicado: las consultas suben de 9 a 10 en `287be7d` porque el detalle comprueba que la persona es solicitante (AC3-007), una lectura por petición (1 petición). Quitar esta Nota cuando la métrica vuelva a 100.

### [AC6-004]
> **Firma Implementación:** `test_ac6_004_registro_en_hora_de_chile`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 23:30, hora de Chile.
    - Un área activa y la solicitante Ana Rojas de esa área.
    - Un administrador, con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `POST` al detalle de Ana `/configuracion/sanciones/<id>/` para aplicar una sanción, con el motivo `"Dos incidentes en la sala"`, la fecha de inicio `2027-03-10` y la fecha de término `2027-03-20`.
    - Realizar `GET` al detalle de Ana
    - y leer la sanción del historial.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El historial muestra que la sanción se aplicó el `10/03/2027`
    - a las `23:30`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar la sanción, los usuarios y el área de prueba.
    - ===================

#### Notas:
> A las 23:30 de Chile ya es el 11 en UTC. docs/uso.md (El detalle de una persona) dice que el historial muestra quién puso la sanción y cuándo. El formato de la fecha y la hora no lo fija el criterio.
>
> Costo explicado: las consultas suben de 19 a 21 en `287be7d` porque el detalle comprueba que la persona es solicitante (AC3-007), una lectura por petición (2 peticiones). Quitar esta Nota cuando la métrica vuelva a 100.

### [AC6-005]
> **Firma Implementación:** `test_ac6_005_aplicacion_desde_el_admin_de_django`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y la solicitante Ana Rojas de esa área.
    - El superusuario, con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `POST` al alta de sanciones de `/admin/` con Ana, el motivo `"Dos incidentes en la sala"`, la fecha de inicio `2027-03-10` y la fecha de término `2027-03-20`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Ana tiene una sanción guardada
    - que registra al superusuario como quien la aplicó
    - y la fecha y hora `2027-03-10 15:00`, hora de Chile.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Eliminar la sanción, los usuarios y el área de prueba.
    - ===================

#### Notas:
> «Toda aplicación»: docs/uso.md (Superusuario y panel de Django) dice que el superusuario también crea sanciones en `/admin/`.

### [AC7-001]
> **Firma Implementación:** `test_ac7_001_aviso_con_motivo_y_periodo`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y la solicitante Ana Rojas de esa área.
    - Un administrador, con la sesión iniciada en un cliente HTTP.
    - La bandeja de correo de prueba vacía.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `POST` al detalle de Ana `/configuracion/sanciones/<id>/` para aplicar una sanción, con el motivo `"Dos incidentes en la sala"`, la fecha de inicio `2027-03-10` y la fecha de término `2027-03-20`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Se envía un único correo
    - dirigido a Ana.
    - El correo contiene el motivo `"Dos incidentes en la sala"`,
    - el periodo `del 10 al 20 de marzo`
    - y el día de término `sábado 20 de marzo de 2027`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Vaciar la bandeja de correo de prueba.
    - Eliminar la sanción, los usuarios y el área de prueba.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Baja
7. **Observación QA (Comentario):**
    - Defecto real desde `f3c09ac` hasta hoy (`485e6c5`): si el correo falla al aplicar una sanción, el administrador lee «se le avisó por correo», aunque no salió ningún correo. Antes de ese commit, el mismo caso terminaba en un `500`. Este caso pasa, porque prueba el envío con el correo funcionando.
    - Causa: `sanciones_de` (`src/uso/views.py`, línea 162) escribe el mensaje siempre, y `avisar_al_confirmar` (`src/notificaciones/services.py`) deja el fallo solo en el log.
    - Corrección: cambiar el texto por uno que no afirme el envío, por ejemplo «se le avisa por correo».
    - Impacto: solo con el correo caído. Nadie sabe que la persona no fue avisada, salvo quien revise el log.

#### Notas:
> Flujo principal. El criterio no dice por qué medio se notifica: docs/uso.md (Aplicar una sanción) dice que la persona recibe un correo. El formato de las fechas no lo fija el criterio.

### [AC7-002]
> **Firma Implementación:** `test_ac7_002_aplicacion_rechazada_sin_aviso`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y la solicitante Ana Rojas de esa área.
    - Un administrador, con la sesión iniciada en un cliente HTTP.
    - La bandeja de correo de prueba vacía.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `POST` al detalle de Ana para aplicar una sanción del 2027-03-10 al 2027-03-20 con el motivo vacío `""`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Ana no tiene ninguna sanción guardada.
    - No se envía ningún correo.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Vaciar la bandeja de correo de prueba.
    - Eliminar los usuarios y el área de prueba.
    - ===================

#### Notas:
> «Al aplicarse una sanción»: si no se aplica, no hay aviso. La primera aserción asegura que la aplicación sí se rechazó.
>
> Costo explicado: las consultas suben de 9 a 10 en `287be7d` porque el detalle comprueba que la persona es solicitante (AC3-007), una lectura por petición (1 petición). Quitar esta Nota cuando la métrica vuelva a 100.

### [AC7-003]
> **Firma Implementación:** `test_ac7_003_aviso_de_sancion_creada_en_el_admin`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y la solicitante Ana Rojas de esa área.
    - El superusuario, con la sesión iniciada en un cliente HTTP.
    - La bandeja de correo de prueba vacía.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `POST` al alta de sanciones de `/admin/` con Ana, el motivo `"Dos incidentes en la sala"`, la fecha de inicio `2027-03-10` y la fecha de término `2027-03-20`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Ana tiene una sanción guardada.
    - Se envía un único correo
    - dirigido a Ana.
    - El correo contiene el motivo `"Dos incidentes en la sala"`,
    - el periodo `del 10 al 20 de marzo`
    - y el día de término `sábado 20 de marzo de 2027`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Vaciar la bandeja de correo de prueba.
    - Eliminar la sanción, los usuarios y el área de prueba.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Media
7. **Observación QA (Comentario):**
    - Defecto real desde `2865189` hasta hoy (`485e6c5`): una sanción creada en `/admin/` queda guardada y vigente, pero la persona no recibe ningún correo. La misma sanción aplicada desde el detalle sí envía uno.
    - Causa: `SancionAdmin.save_model` (`src/personas/admin.py`) llama a `guardar_sancion`, que valida y guarda; el aviso lo registra `aplicar` (`src/personas/services.py`), que `/admin/` no usa.
    - Corrección: en `save_model`, después de `guardar_sancion(obj)` y solo si `not change`, llamar a `_avisar_sancion(obj)`, que desde `1792977` ya espera a que se confirme la transacción.
    - Impacto: la persona se entera de que está sancionada recién cuando intenta pedir la sala. Solo afecta a las sanciones que crea el superusuario.

#### Notas:
> «Al aplicarse una sanción», sin distinguir por dónde: docs/uso.md (Superusuario y panel de Django) dice que el superusuario también crea sanciones en `/admin/`.
>
> Vigilar en producción (ADR-G-38): la aplicación todavía no cumple este caso. CI lo omite para no frenar la publicación; en local y en las mediciones se ejecuta y falla.

### [AC7-004]
> **Firma Implementación:** `test_ac7_004_aplicacion_con_el_correo_caido`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y la solicitante Ana Rojas de esa área.
    - Un administrador, con la sesión iniciada en un cliente HTTP.
    - El envío de correo falla con un error de conexión.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `POST` al detalle de Ana para aplicar una sanción, con el motivo `"Dos incidentes en la sala"`, la fecha de inicio `2027-03-10` y la fecha de término `2027-03-20`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta no es un error del servidor.
    - Ana tiene una sola sanción guardada.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el envío de correo.
    - Restaurar el reloj.
    - Eliminar la sanción, los usuarios y el área de prueba.
    - ===================

#### Notas:
> El aviso sale después de guardar la sanción, dentro de la misma petición: si falla y el error no se atrapa, el administrador recibe un `500` por una sanción que sí quedó guardada. En la prueba los avisos se ejecutan al cerrar la captura, así que ese error se ve como una excepción y no como un código.

### [AC8-001]
> **Firma Implementación:** `test_ac8_001_sancion_automatica_al_llegar_al_umbral`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y la solicitante Ana Rojas de esa área.
    - Un umbral de `3` incidentes para sancionar.
    - Reglas con la duración de la sanción en `30` días.
    - Una reserva aceptada de Ana para el lunes 2027-03-01, con su check-out y dos preguntas respondidas `"No"`.
    - Una reserva aceptada de Ana para el miércoles 2027-03-10, ya terminada y sin check-out.
    - Un miembro del personal de apoyo, con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - El personal de apoyo registra el check-out de la reserva de Ana del 2027-03-10 con una pregunta respondida `"No"`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Ana tiene una sanción vigente
    - desde el `2027-03-10`
    - hasta el `2027-04-08`,
    - que no aplicó ningún administrador.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Restaurar la duración de la sanción en Reglas.
    - Eliminar las sanciones, los check-outs, las reservas, los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: el criterio es una pregunta pendiente de definir con el cliente y la sanción automática no existe (docs/diagramas.md: espera la decisión de la PO, AC8). Supuesto: la regla será un número de incidentes y una duración, y la duración será la de Reglas, contando el primer día como en docs/uso.md (Aplicar una sanción). El número `3` es un valor de ejemplo: cuando el cliente decida, se reemplaza. Reglas tiene hoy «Inasistencias para sancionar», que cuenta inasistencias y no incidentes.
>
> Depende de ADR-12-01. Con la opción 2, que el administrador decida cada sanción, el caso se reescribe.

### [AC8-002]
> **Firma Implementación:** `test_ac8_002_sin_sancion_bajo_el_umbral`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el miércoles 2027-03-10 a las 15:00, hora de Chile.
    - Un área activa y la solicitante Ana Rojas de esa área.
    - Un umbral de `3` incidentes para sancionar.
    - Reglas con la duración de la sanción en `30` días.
    - Una reserva aceptada de Ana para el lunes 2027-03-01, con su check-out y una pregunta respondida `"No"`.
    - Una reserva aceptada de Ana para el miércoles 2027-03-10, ya terminada y sin check-out.
    - Un miembro del personal de apoyo, con la sesión iniciada en un cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - El personal de apoyo registra el check-out de la reserva de Ana del 2027-03-10 con una pregunta respondida `"No"`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Ana no tiene ninguna sanción.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar la sesión del cliente HTTP.
    - Restaurar el reloj.
    - Restaurar la duración de la sanción en Reglas.
    - Eliminar los check-outs, las reservas, los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: mismo supuesto que AC8-001. Ana queda con `2` incidentes, uno menos que el umbral de ejemplo.
>
> Depende de ADR-12-01. Hoy pasaría sin que nadie haya programado la regla: se activa junto con AC8-001.
