# Documentación de Pruebas: US-14: Vista de bloques de horarios asignados al personal de apoyo

## Historia de Usuario
> **Como** personal de apoyo,
<br>
> **Quiero** ver la lista de bloques que me corresponde,
<br>
> **Para** saber quiénes van a asistir y a quiénes tengo que registrar después del check-out.

---

**Ruta Implementación:** `src/uso/tests/test_bloques_personal_apoyo.py`

## Criterios de Aceptación
- **AC1: Listado de bloques del día ordenado por hora:** La vista debe listar los bloques reservados para el día en curso, ordenados por hora de inicio. Todo el personal de apoyo ve los mismos bloques (AC7).
  - **[001]:** Bloques del día en curso por defecto (confirmar que al entrar sin indicar fecha la vista muestra solo las reservas de hoy, según la hora de Santiago)
  - **[002]:** Orden por hora de inicio (verificar que los bloques se listan de menor a mayor hora de inicio, aunque se hayan pedido o aprobado en otro orden y pertenezcan a solicitudes distintas)
  - **[003]:** Solicitud con varios bloques (asegurar que cada bloque de una misma solicitud aparece como una fila propia, en su posición horaria)
  - **[004]:** Día sin reservas (comprobar que un día sin bloques reservados muestra un aviso claro en lugar de una lista vacía)
  - **[005]:** Acceso restringido al personal de apoyo (impedir que usuarios sin sesión o sin el rol Personal de apoyo accedan a la vista, redirigiéndolos al ingreso del personal de apoyo)
- **AC2: Datos de cada bloque:** Cada bloque debe mostrar: solicitante, área académica y cantidad de personas declaradas.
  - **[001]:** Presencia y semántica de los datos del bloque (garantizar que cada fila muestra el horario, el solicitante, el área académica y la cantidad de personas declaradas, en columnas con encabezados identificables)
  - **[002]:** Coherencia con la solicitud registrada (verificar que los datos de cada fila corresponden exactamente a la solicitud de ese bloque, sin mezclar datos entre reservas del mismo día)
  - **[003]:** Solicitante sin nombre registrado (asegurar que si la cuenta del solicitante no tiene nombre se muestra su correo, de modo que ninguna fila quede sin solicitante)
  - **[004]:** Robustez ante caracteres especiales o maliciosos (proteger la vista frente a nombres o áreas con código HTML o JavaScript, mostrándolos como texto)
- **AC3: Consulta de otros días:** La vista debe permitir consultar días distintos al actual, al menos los próximos. Se pueden consultar días futuros y pasados sin límite; los pasados muestran el estado de check-out de cada bloque.
  - **[001]:** Consulta de un día próximo (confirmar que al elegir una fecha futura la vista lista las reservas de ese día y no las de hoy)
  - **[002]:** Navegación al día anterior, al siguiente y a hoy (verificar que los controles de navegación llevan a la fecha correcta, también al cruzar fines de semana, meses y años)
  - **[003]:** Fecha inválida en la dirección (asegurar que una fecha mal formada o inexistente no provoca un error interno y muestra el día actual)
  - **[004]:** Consulta de un día pasado (comprobar que también se pueden revisar días anteriores, con el estado de check-out de cada bloque)
- **AC4: Solo reservas aprobadas o confirmadas:** Solo deben aparecer los bloques con reserva aprobada o confirmada; los pendientes no deben listarse. «Aprobada» incluye la reserva aceptada con o sin la confirmación pendiente.
  - **[001]:** Reservas aprobadas y confirmadas listadas (confirmar que aparecen los bloques de reservas aprobadas, con o sin la confirmación pendiente, y de reservas confirmadas, cada una con su estado)
  - **[002]:** Solicitudes pendientes excluidas (verificar que los bloques de solicitudes pendientes de validación no se listan, aunque compartan fecha y bloque con una reserva aprobada)
  - **[003]:** Solicitudes rechazadas o retiradas excluidas (asegurar que las solicitudes rechazadas o retiradas por el solicitante nunca aparecen en la vista)
  - **[004]:** Aparición al aprobarse (comprobar que el bloque de una solicitud aparece en la vista en cuanto el validador la aprueba, y no antes)
- **AC5: Reservas canceladas:** Si una reserva se cancela, el bloque debe desaparecer de la lista o marcarse como cancelado. Se usa la marca: la reserva cancelada se muestra tachada y con el estado «Cancelada», sin ofrecer check-out.
  - **[001]:** Reserva cancelada por el solicitante (confirmar que el bloque de una reserva cancelada desaparece o se muestra marcado como cancelado, distinguible de las vigentes y sin ofrecer check-out)
  - **[002]:** Reserva no confirmada a tiempo (verificar que una reserva aprobada que llegó a su día sin confirmar se muestra como no confirmada y no ofrece check-out)
  - **[003]:** Reserva cancelada por un bloqueo de la sala (asegurar que si la Oficina bloquea la sala y con ello se cancela la reserva, su bloque deja de esperarse en la vista)
  - **[004]:** Bloque cancelado y vuelto a aprobar (comprobar que si el bloque cancelado se aprueba después para otra solicitud, la vista muestra la reserva vigente sin confundirla con la cancelada)
- **AC6: Estado del check-out de cada bloque:** Cada bloque debe indicar si ya tiene su check-out completado.
  - **[001]:** Bloque con check-out completado (confirmar que un bloque cuyo check-out ya se registró se indica como completado y permite consultar el registro)
  - **[002]:** Bloque terminado sin check-out (verificar que un bloque cuya hora de término ya pasó y que aún no tiene check-out se indica como pendiente, con la acción para hacerlo)
  - **[003]:** Bloque aún no terminado (asegurar que un bloque que no ha terminado no se indica como pendiente ni permite iniciar su check-out)
  - **[004]:** Estado compartido entre el personal de apoyo (comprobar que el check-out registrado por una persona de apoyo se ve como completado para todas las demás)
- **AC7: Asignación de los bloques al personal de apoyo:** Los bloques no se asignan a una persona de apoyo en específico: todo el personal de apoyo ve todos los bloques del día.
  - **[001]:** Todo el personal de apoyo ve todos los bloques del día (verificar que dos cuentas de apoyo distintas ven exactamente los mismos bloques del día)

---

## Casos de Prueba

### [AC1-001]
> **Firma Implementación:** `test_ac1_001_bloques_del_dia_en_curso`

1. **Setup (Precondiciones):**
    - ===================
    - Cuenta de apoyo con sesión iniciada, área `"Decanatura"` y solicitante `rosa@uach.cl`.
    - Una reserva aprobada para hoy y otra para mañana, según la hora de Santiago.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/apoyo/` sin fecha y leer el título y las filas.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El título del día empieza con `"Hoy,"`.
    - Solo se lista la reserva de hoy, con el horario `08:10–09:40`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las reservas, los usuarios y el área de prueba.
    - ===================

#### Notas:
> Las reservas de hoy, de ayer o de días pasados se crean con `bulk_create`, sin las reglas del modelo, como las que ya existen cuando el personal de apoyo abre su vista. Si hoy cae en fin de semana se usan los bloques del lunes.

### [AC1-002]
> **Firma Implementación:** `test_ac1_002_orden_por_hora_de_inicio`

1. **Setup (Precondiciones):**
    - ===================
    - Cuenta de apoyo con sesión iniciada y dos solicitantes del área `"Decanatura"`.
    - Reservas de hoy registradas en este orden: 15:40 (Rosa), 08:10 (Luis) y 11:10 (Rosa).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/apoyo/` y leer las horas de las filas.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Las filas van de menor a mayor hora de inicio.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las reservas, los usuarios y el área de prueba.
    - ===================

#### Notas:
>

### [AC1-003]
> **Firma Implementación:** `test_ac1_003_solicitud_con_varios_bloques`

1. **Setup (Precondiciones):**
    - ===================
    - Cuenta de apoyo con sesión iniciada y dos solicitantes del área `"Decanatura"`.
    - Una reserva de hoy de Rosa con los bloques de las 08:10 y 14:10, y otra de Luis a las 09:40.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/apoyo/` y leer la hora y el solicitante de cada fila.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Cada bloque de la reserva de Rosa es una fila propia, en su posición horaria.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las reservas, los usuarios y el área de prueba.
    - ===================

#### Notas:
>

### [AC1-004]
> **Firma Implementación:** `test_ac1_004_dia_sin_reservas`

1. **Setup (Precondiciones):**
    - ===================
    - Cuenta de apoyo con sesión iniciada y ninguna reserva para la primera fecha pedible.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/apoyo/?fecha=<primera fecha pedible>`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - No hay tabla de bloques.
    - Se muestra el aviso `"No hay bloques reservados para este día."`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar la cuenta de apoyo y el área de prueba.
    - ===================

#### Notas:
>

### [AC1-005]
> **Firma Implementación:** `test_ac1_005_acceso_restringido`

1. **Setup (Precondiciones):**
    - ===================
    - Área `"Decanatura"`, un cliente sin sesión y un solicitante y un validador con sesión iniciada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/apoyo/` con cada cliente.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Cada uno es redirigido con `302` a `/apoyo/entrar/`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de los clientes HTTP.
    - Eliminar los usuarios y el área de prueba.
    - ===================

#### Notas:
>

### [AC2-001]
> **Firma Implementación:** `test_ac2_001_presencia_y_semantica_de_los_datos`

1. **Setup (Precondiciones):**
    - ===================
    - Cuenta de apoyo con sesión iniciada y solicitante `"Rosa Pérez"` del área `"Decanatura"`.
    - Reserva de hoy a las 08:10 con 3 personas declaradas.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/apoyo/` y leer los encabezados y la fila.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Los encabezados son `"Hora"`, `"Solicitante"`, `"Área"`, `"Personas"`, `"Estado"` y `"Check-out"`.
    - La fila muestra `08:10–09:40`, `"Rosa Pérez"`, `"Decanatura"` y `3` personas.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar la reserva, los usuarios y el área de prueba.
    - ===================

#### Notas:
>

### [AC2-002]
> **Firma Implementación:** `test_ac2_002_coherencia_con_la_solicitud`

1. **Setup (Precondiciones):**
    - ===================
    - Cuenta de apoyo con sesión iniciada y áreas `"Decanatura"` y `"Educación Continua"`.
    - Reservas de hoy: Rosa (`"Decanatura"`, 2 personas) a las 08:10 y Luis (`"Educación Continua"`, 4 personas) a las 09:40.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/apoyo/` y leer las filas.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Cada fila trae exactamente los datos de su propia solicitud.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las reservas, los usuarios y las áreas de prueba.
    - ===================

#### Notas:
>

### [AC2-003]
> **Firma Implementación:** `test_ac2_003_solicitante_sin_nombre`

1. **Setup (Precondiciones):**
    - ===================
    - Cuenta de apoyo con sesión iniciada y un solicitante sin nombre (`anonima@uach.cl`).
    - Reserva de hoy a las 08:10.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/apoyo/` y leer el solicitante de la fila.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La fila muestra el correo `anonima@uach.cl`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar la reserva, los usuarios y el área de prueba.
    - ===================

#### Notas:
>

### [AC2-004]
> **Firma Implementación:** `test_ac2_004_robustez_ante_caracteres_maliciosos`

1. **Setup (Precondiciones):**
    - ===================
    - Cuenta de apoyo con sesión iniciada y área `"<b>Área</b>"`.
    - Solicitante de nombre `"<script>alert(1)</script>"` con una reserva de hoy.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/apoyo/` y leer el HTML.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El HTML no contiene el `<script>` ni el `<b>` sin escapar.
    - La fila los muestra como texto.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar la reserva, los usuarios y el área de prueba.
    - ===================

#### Notas:
>

### [AC3-001]
> **Firma Implementación:** `test_ac3_001_consulta_de_un_dia_proximo`

1. **Setup (Precondiciones):**
    - ===================
    - Cuenta de apoyo con sesión iniciada y solicitante del área `"Decanatura"`.
    - Una reserva para hoy a las 08:10 y otra para la primera fecha pedible a las 09:40.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/apoyo/?fecha=<primera fecha pedible>`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El título no dice `"Hoy"`.
    - Solo se lista la reserva de esa fecha (`09:40–11:10`).
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las reservas, los usuarios y el área de prueba.
    - ===================

#### Notas:
>

### [AC3-002]
> **Firma Implementación:** `test_ac3_002_navegacion_entre_dias`

1. **Setup (Precondiciones):**
    - ===================
    - Cuenta de apoyo con sesión iniciada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/apoyo/` con el viernes `2027-01-01`, el `2027-12-31` y el `2028-03-01`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Desde el viernes `2027-01-01`, el siguiente es el sábado `2027-01-02` y el anterior el `2026-12-31`.
    - Desde el `2027-12-31`, el siguiente cruza el año: `2028-01-01`.
    - Desde el `2028-03-01`, el anterior es el 29 de febrero del año bisiesto.
    - El enlace `"Hoy"` vuelve a `/apoyo/` sin fecha.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar la cuenta de apoyo y el área de prueba.
    - ===================

#### Notas:
>

### [AC3-003]
> **Firma Implementación:** `test_ac3_003_fecha_invalida`

1. **Setup (Precondiciones):**
    - ===================
    - Cuenta de apoyo con sesión iniciada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/apoyo/` con `fecha=2027-13-45`, `fecha=abc` y `fecha=` vacía.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Cada una responde `200 OK` con el día actual (`"Hoy,"`).
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar la cuenta de apoyo y el área de prueba.
    - ===================

#### Notas:
>

### [AC3-004]
> **Firma Implementación:** `test_ac3_004_consulta_de_un_dia_pasado`

1. **Setup (Precondiciones):**
    - ===================
    - Cuenta de apoyo con sesión iniciada y solicitante del área `"Decanatura"`.
    - Dos reservas confirmadas de hace una semana: la de las 08:10 con check-out registrado y la de las 09:40 sin él.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/apoyo/?fecha=<hace una semana>`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La de las 08:10 dice `"Completado"` y la de las 09:40 `"Hacer check-out"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar el check-out, las reservas, los usuarios y el área de prueba.
    - ===================

#### Notas:
>

### [AC4-001]
> **Firma Implementación:** `test_ac4_001_reservas_aprobadas_y_confirmadas`

1. **Setup (Precondiciones):**
    - ===================
    - Cuenta de apoyo con sesión iniciada y solicitante del área `"Decanatura"`.
    - En la primera fecha pedible: aprobada sin confirmación habilitada (08:10), pendiente de confirmar (09:40) y confirmada (11:10).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/apoyo/?fecha=<primera fecha pedible>` y leer el estado de cada fila.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Se listan las tres con su estado: `"Aprobada"`, `"Aprobada"` y `"Confirmada"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las reservas, los usuarios y el área de prueba.
    - ===================

#### Notas:
> La vista llama «Aprobada» tanto a la reserva aceptada sin confirmación habilitada como a la que espera confirmación (US-03).

### [AC4-002]
> **Firma Implementación:** `test_ac4_002_pendientes_excluidas`

1. **Setup (Precondiciones):**
    - ===================
    - Cuenta de apoyo con sesión iniciada y dos solicitantes del área `"Decanatura"`.
    - En la primera fecha pedible, una pendiente de Luis a las 08:10 y una aprobada de Rosa en el mismo bloque.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/apoyo/?fecha=<primera fecha pedible>`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Solo se lista la aprobada de Rosa.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - ===================

#### Notas:
>

### [AC4-003]
> **Firma Implementación:** `test_ac4_003_rechazadas_o_retiradas_excluidas`

1. **Setup (Precondiciones):**
    - ===================
    - Cuenta de apoyo con sesión iniciada y solicitante del área `"Decanatura"`.
    - En la primera fecha pedible, una solicitud rechazada (08:10) y otra retirada (09:40).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/apoyo/?fecha=<primera fecha pedible>`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - No se lista ninguna y se muestra el aviso de día sin reservas.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - ===================

#### Notas:
>

### [AC4-004]
> **Firma Implementación:** `test_ac4_004_aparicion_al_aprobarse`

1. **Setup (Precondiciones):**
    - ===================
    - Cuenta de apoyo con sesión iniciada, validador y solicitante del área `"Decanatura"`.
    - Solicitud pendiente de Rosa para la primera fecha pedible a las 08:10.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Leer la vista de esa fecha, aprobar la solicitud como validador y leerla de nuevo.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Antes de aprobarse no aparece.
    - Después aparece como `"Aprobada"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar la solicitud, los usuarios y el área de prueba.
    - ===================

#### Notas:
>

### [AC5-001]
> **Firma Implementación:** `test_ac5_001_reserva_cancelada`

1. **Setup (Precondiciones):**
    - ===================
    - Cuenta de apoyo con sesión iniciada y solicitante del área `"Decanatura"`.
    - Ayer: una reserva cancelada (08:10) y otra confirmada (09:40), ambas ya terminadas.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/apoyo/?fecha=<ayer>`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La cancelada se marca como `"Cancelada"`, con la clase `cancelada` en su fila.
    - No ofrece check-out (`"—"`), aunque el bloque ya terminó.
    - La vigente no lleva esa marca y sí ofrece `"Hacer check-out"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las reservas, los usuarios y el área de prueba.
    - ===================

#### Notas:
> El criterio admite que el bloque desaparezca o se marque: la vista lo deja tachado (clase `cancelada`) para que nadie espere a quien ya avisó.

### [AC5-002]
> **Firma Implementación:** `test_ac5_002_reserva_no_confirmada`

1. **Setup (Precondiciones):**
    - ===================
    - Cuenta de apoyo con sesión iniciada y solicitante del área `"Decanatura"`.
    - Una reserva aprobada de ayer que nunca se confirmó.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/apoyo/?fecha=<ayer>`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Se muestra como `"No confirmada"`, marcada como cancelada y sin check-out.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar la reserva, los usuarios y el área de prueba.
    - ===================

#### Notas:
>

### [AC5-003]
> **Firma Implementación:** `test_ac5_003_reserva_cancelada_por_bloqueo`

1. **Setup (Precondiciones):**
    - ===================
    - Cuenta de apoyo con sesión iniciada, administrador y solicitante del área `"Decanatura"`.
    - Reserva aprobada de Rosa en la primera fecha pedible a las 08:10.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Bloquear la sala todo ese día por mantención, con las reservas afectadas confirmadas.
    - Realizar `GET` a `/apoyo/?fecha=<primera fecha pedible>`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La reserva queda cancelada.
    - Su bloque ya no se espera: o no aparece, o aparece marcado como cancelado y sin check-out.
    - La vista avisa `"La sala está bloqueada"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar el bloqueo, la reserva, los usuarios y el área de prueba.
    - ===================

#### Notas:
>

### [AC5-004]
> **Firma Implementación:** `test_ac5_004_bloque_cancelado_y_vuelto_a_aprobar`

1. **Setup (Precondiciones):**
    - ===================
    - Cuenta de apoyo con sesión iniciada y dos solicitantes del área `"Decanatura"`.
    - En la primera fecha pedible a las 08:10: la reserva de Rosa cancelada y la de Luis aprobada después.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/apoyo/?fecha=<primera fecha pedible>`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La de Rosa aparece `"Cancelada"` y la de Luis `"Aprobada"`, sin confundirse.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las reservas, los usuarios y el área de prueba.
    - ===================

#### Notas:
>

### [AC6-001]
> **Firma Implementación:** `test_ac6_001_bloque_con_checkout_completado`

1. **Setup (Precondiciones):**
    - ===================
    - Cuenta de apoyo con sesión iniciada y una reserva confirmada de ayer con su check-out registrado.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/apoyo/?fecha=<ayer>` y seguir el enlace del check-out.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La fila indica `"Completado"` con un enlace al registro.
    - El registro se puede consultar (`200 OK`) y dice `"Check-out completado"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar el check-out, la reserva, los usuarios y el área de prueba.
    - ===================

#### Notas:
>

### [AC6-002]
> **Firma Implementación:** `test_ac6_002_bloque_terminado_sin_checkout`

1. **Setup (Precondiciones):**
    - ===================
    - Cuenta de apoyo con sesión iniciada y una reserva confirmada de ayer sin check-out.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/apoyo/?fecha=<ayer>`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La fila ofrece `"Hacer check-out"` con el enlace a su formulario.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar la reserva, los usuarios y el área de prueba.
    - ===================

#### Notas:
>

### [AC6-003]
> **Firma Implementación:** `test_ac6_003_bloque_aun_no_terminado`

1. **Setup (Precondiciones):**
    - ===================
    - Cuenta de apoyo con sesión iniciada y una reserva confirmada en la primera fecha pedible.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/apoyo/?fecha=<primera fecha pedible>`.
    - Abrir directamente `/apoyo/checkout/<código>/`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La fila no ofrece check-out (`"—"`).
    - La dirección directa responde `404 Not Found`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar la reserva, los usuarios y el área de prueba.
    - ===================

#### Notas:
>

### [AC6-004]
> **Firma Implementación:** `test_ac6_004_estado_compartido_entre_el_personal`

1. **Setup (Precondiciones):**
    - ===================
    - Dos cuentas de apoyo con sesión iniciada y una reserva confirmada de ayer.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - La primera cuenta registra el check-out del bloque.
    - La segunda realiza `GET` a `/apoyo/?fecha=<ayer>`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La segunda cuenta ve el bloque como `"Completado"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de ambos clientes HTTP.
    - Eliminar el check-out, la reserva, los usuarios y el área de prueba.
    - ===================

#### Notas:
>

### [AC7-001]
> **Firma Implementación:** `test_ac7_001_todo_el_personal_ve_todos_los_bloques`

1. **Setup (Precondiciones):**
    - ===================
    - Dos cuentas de apoyo con sesión iniciada y dos solicitantes del área `"Decanatura"`.
    - Tres reservas de hoy.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/apoyo/` con cada cuenta.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Ambas ven exactamente los mismos tres bloques.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de ambos clientes HTTP.
    - Eliminar las reservas, los usuarios y el área de prueba.
    - ===================

#### Notas:
> Todo el personal de apoyo ve todos los bloques del día (ADR-14-01); el modelo de datos no tiene a quién asignarlos (ver `uso/services.py`). Revisar la regla si el cliente reporta bloques sin atender.
