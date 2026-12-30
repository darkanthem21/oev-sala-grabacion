# Documentación de Pruebas: US-02: Solicitud de reserva

## Historia de Usuario
> **Como** usuario solicitante autenticado,
<br>
> **Quiero** solicitar la reserva de uno o más bloques horarios habilitados para mi área o programa, dentro de una fecha seleccionada,
<br>
> **Para** asegurar un espacio para mis actividades, respetando las franjas horarias dispuestas según mi área académica.

---

**Ruta Implementación:** `src/solicitudes/tests/test_solicitud_reserva.py`

## Criterios de Aceptación
- **AC1: Identificación de áreas o programas del solicitante:** El sistema debe identificar las áreas o programas académicos a los que pertenece el usuario solicitante.
  - **[001]:** Solicitante con una sola área activa (confirmar que el sistema reconoce su única área, la fija sin pedir selección y la muestra como área de la solicitud desde el primer paso)
  - **[002]:** Solicitante con múltiples áreas activas (garantizar que el selector ofrece exactamente las áreas activas del usuario, sin omitir ninguna ni incluir áreas ajenas o desactivadas)
  - **[003]:** Solicitante sin áreas activas (asegurar que quien no tiene áreas, o solo tiene áreas desactivadas, recibe un aviso claro en lugar del formulario y no puede registrar solicitudes ni mediante envíos directos)
  - **[004]:** Cambio en las áreas del usuario durante el flujo (verificar que si el área elegida se desactiva o se le retira al usuario a mitad del asistente, el sistema vuelve a identificar sus áreas vigentes y no permite enviar con un área que ya no le corresponde)
  - **[005]:** Acceso restringido a solicitantes autenticados (impedir que usuarios sin sesión o sin el rol Solicitante accedan al asistente o consulten las áreas, redirigiéndolos al ingreso correspondiente)
- **AC3: Contenido de la solicitud de reserva:** La solicitud de reserva debe considerar: bloques solicitados, motivo, requerimientos, área académica, cantidad de personas y prioridad de la solicitud. El motivo es obligatorio, de hasta 300 caracteres; los requerimientos son opcionales, de hasta 500. La prioridad de la solicitud es la de su área académica (US-05): el solicitante no la elige.
  - **[001]:** Presencia, semántica y accesibilidad de los campos exigidos (garantizar que el asistente presenta los bloques elegidos, el motivo, los requerimientos, el área académica y la cantidad de personas, correctamente etiquetados y accesibles)
  - **[002]:** Registro íntegro de una solicitud completa (confirmar el flujo principal en que todos los datos ingresados quedan guardados fielmente en la solicitud registrada)
  - **[003]:** Solicitud de varios bloques en una misma fecha (verificar que una sola solicitud agrupa todos los bloques elegidos del día, sin duplicados ni bloques de otras fechas)
  - **[004]:** Envío sin bloques seleccionados (asegurar que el servidor rechaza avanzar sin al menos un bloque aunque se eludan los controles del navegador)
  - **[005]:** Validación del motivo de la solicitud (garantizar que el motivo es obligatorio, que no se acepta vacío o con solo espacios y que se respeta su largo máximo)
  - **[006]:** Validación de los requerimientos (comprobar que los requerimientos son opcionales, que su ausencia no impide registrar y que se respeta su largo máximo)
  - **[007]:** Cantidad de personas fuera de rango o mal formada (asegurar que valores menores a uno, mayores al máximo, vacíos o no numéricos se rechazan sin provocar fallos internos)
  - **[008]:** Bloques inválidos o manipulados en el envío (impedir que se registren bloques inexistentes, desactivados, de otro día de la semana, bloqueados o ya reservados mediante identificadores alterados)
  - **[009]:** Prioridad de la solicitud (verificar que cada solicitud queda asociada a la prioridad que le corresponde según su área académica y que esa prioridad llega al validador para ordenar las solicitudes en competencia)
  - **[010]:** Resumen previo al envío coherente con lo registrado (asegurar que la revisión final muestra exactamente los datos que luego quedan guardados, sin omitir ni alterar ninguno)
  - **[011]:** Vigencia del horario elegido al momento de enviar (garantizar que si el bloque se reserva, se bloquea o sale de la jornada mientras se completa el asistente, el envío se rechaza y se devuelve al usuario a elegir horario)
  - **[012]:** Secuencia obligatoria de los pasos del asistente (impedir que se salte a pasos posteriores o se envíe la solicitud sin haber completado los anteriores, aun manipulando la dirección o el formulario)
- **AC4: Selección de área para usuarios con múltiples áreas:** Si un usuario pertenece a múltiples áreas académicas, debe dársele la oportunidad de seleccionar cuál área académica requiere el espacio de grabación. Esta selección debe ser consistente con la disponibilidad-exclusividad de los bloques horarios. La exclusividad de bloques por área se prueba en US-05 AC6.
  - **[001]:** Selección obligatoria del área antes del calendario (confirmar que un usuario con varias áreas es dirigido a elegir una antes de ver horarios y que no puede saltarse esa elección)
  - **[002]:** Selección válida y persistencia del área elegida (verificar que el área seleccionada se mantiene durante todo el asistente y queda registrada en la solicitud, y no otra de sus áreas)
  - **[003]:** Envío del selector sin elegir un área (asegurar que el servidor rechaza continuar sin una selección y lo informa de forma clara)
  - **[004]:** Selección de un área ajena o desactivada (impedir que mediante un envío manipulado se asigne la solicitud a un área a la que el usuario no pertenece o que no está activa)
  - **[005]:** Cambio de área durante el flujo (garantizar que al cambiar de área se descartan el día y los bloques elegidos para la anterior, para que el horario siempre corresponda al área vigente)
  - **[006]:** Ausencia del selector para usuarios con una sola área (verificar que quien tiene una única área no ve el paso de selección ni la opción de cambiar área, ni puede forzarlos)
  - **[008]:** Información de la unidad acotada al área elegida (comprobar que los compañeros que piden el mismo bloque se informan solo para el área seleccionada, sin exponer los de otras áreas)
- **AC5: Registro con estado de validación pendiente:** Una vez enviada la solicitud, debe quedar registrada en sistema con estado de validación pendiente.
  - **[001]:** Registro de la solicitud con estado de validación pendiente (confirmar que la solicitud enviada queda guardada como pendiente de validación, sin confirmación habilitada y sin datos de resolución)
  - **[002]:** Confirmación del envío al solicitante (verificar que tras enviar se muestra el número de la solicitud y su estado en revisión, y que esa confirmación solo es accesible para su dueño)
  - **[003]:** Visibilidad del estado pendiente para el solicitante y el validador (asegurar que la solicitud aparece en revisión en el historial del solicitante y como pendiente en la bandeja de validación)
  - **[004]:** Atomicidad del registro ante un error (garantizar que si el envío falla en cualquier punto no quedan solicitudes, bloques ni acompañantes registrados a medias)
  - **[005]:** Prevención de registros duplicados por reenvío (evitar que un doble clic, una recarga o un reenvío del formulario generen más de una solicitud)
  - **[006]:** Solicitud pendiente propia repetida para el mismo bloque (impedir que el mismo usuario registre otra solicitud pendiente para un bloque y fecha que ya tiene pedidos)
  - **[007]:** Doble envío simultáneo (garantizar que dos envíos del paso 3 que llegan al mismo tiempo, desde la misma sesión, registran una sola solicitud)
  - **[008]:** Envío de veinte solicitudes a la vez (garantizar que, cuando muchos solicitantes envían juntos, cada solicitud queda registrada una sola vez, pendiente y con los datos de su dueño)
- **AC6: Identificación de las personas en sala:** Identificación de las personas en sala.
  - **[001]:** Identificación completa de las personas en sala (confirmar que al declarar varias personas se registran el nombre y el correo de cada acompañante junto con el solicitante)
  - **[002]:** Solicitante como única persona en sala (verificar que con una sola persona no se exigen acompañantes y la solicitud se registra correctamente)
  - **[003]:** Discrepancia entre la cantidad declarada y las personas identificadas (asegurar que se rechaza declarar más o menos personas que acompañantes identificados, informando cuántos faltan o sobran)
  - **[004]:** Datos de acompañante incompletos o inválidos (garantizar que se exigen nombre y correo válidos para cada acompañante, indicando qué dato falta en cada caso)
  - **[005]:** Acompañantes duplicados o coincidentes con el solicitante (impedir identificar dos veces a la misma persona, ya sea repitiendo un correo, con distinta capitalización, o incluyendo el correo del propio solicitante)
  - **[006]:** Límite máximo de personas y acompañantes (asegurar que no se pueden registrar más personas que el máximo permitido, aun manipulando la cantidad de filas del formulario)
  - **[007]:** Identificación disponible para el validador (verificar que el validador puede ver quiénes estarán en sala al revisar la solicitud)
  - **[008]:** Robustez ante caracteres especiales o maliciosos en los datos de personas (proteger el resumen, la confirmación y la bandeja de validación frente a intentos básicos de inyección de código)
- **AC7: Calendario de lunes a viernes con vista mensual:** El sistema debe permitir al usuario visualizar un calendario de lunes a viernes, con los bloques disponibles según el área académica seleccionada. La exclusividad de bloques por área se prueba en US-05 AC6. La vista por defecto debe ser mensual; el cliente la pidió explícitamente como herramienta visual principal.
  - **[001]:** Vista mensual por defecto al iniciar la solicitud (confirmar que el primer paso abre un calendario mensual completo, ubicado en el mes de la primera fecha que se puede pedir)
  - **[002]:** Calendario restringido a días hábiles (garantizar que el calendario presenta solo los días de lunes a viernes y que sábados y domingos nunca pueden elegirse)
  - **[004]:** Navegación entre meses dentro de los límites permitidos (asegurar que se puede avanzar y retroceder de mes manteniendo la vista mensual, sin salir del período pedible ni fallar ante parámetros inválidos)
  - **[005]:** Bloques del día seleccionado y su estado (comprobar que al elegir un día se listan sus bloques con su horario y estado, mostrando como no elegibles los ya pedidos por el usuario y omitiendo los reservados o bloqueados)
  - **[006]:** Semántica y accesibilidad del calendario (garantizar que el calendario es navegable y comprensible con teclado y lectores de pantalla, con encabezados de días y fechas identificables)
- **AC8: Solicitud de un mismo horario en un rango de tiempo:** Poder solicitar un mismo horario en un determinado rango de tiempo. Se registra una solicitud por cada fecha, solo de fechas hábiles y dentro del período pedible, con el mismo área, motivo, requerimientos y personas en todas. Si en alguna fecha el horario no está disponible, el sistema muestra qué fechas están libres y cuáles no, con el motivo, y registra las libres solo si el solicitante lo confirma. Un fallo en una fecha no deja solicitudes a medias.
  - **[001]:** Solicitud de un mismo horario en un rango válido (confirmar el flujo principal en que un mismo horario se solicita para todas las fechas correspondientes dentro del rango indicado)
  - **[002]:** Rango con fecha de término anterior a la de inicio (asegurar que el sistema rechaza un rango invertido sin registrar ninguna solicitud)
  - **[003]:** Rango fuera del período permitido (verificar que se rechazan rangos que comienzan antes de la primera fecha pedible o terminan después del máximo de anticipación)
  - **[004]:** Rango con fechas en que el horario no está disponible (comprobar que, si en alguna fecha el horario está reservado, bloqueado o fuera de jornada, el sistema muestra el detalle de cada fecha y registra las libres solo cuando el solicitante lo confirma)
  - **[005]:** Rango de un solo día (verificar que un rango cuyo inicio y término coinciden equivale a una solicitud simple de esa fecha)
  - **[006]:** Rango que abarca varias semanas o meses (garantizar que el rango genera solo fechas hábiles correctas al cruzar fines de semana y cambios de mes)
  - **[007]:** Atomicidad y no duplicidad de la solicitud por rango (asegurar que un fallo en una de las fechas no deja solicitudes parciales y que reenviar el rango no las duplica)
  - **[008]:** Datos de la actividad comunes a todo el rango (verificar que el área, el motivo, los requerimientos y las personas en sala quedan iguales en todas las fechas solicitadas)
- **AC9: Selección restringida a días con bloques disponibles:** Dentro de la vista de calendario (mensual), solamente los días que tengan bloques disponibles sean seleccionables para el solicitante. Un bloque deja de estar disponible cuando tiene una solicitud aceptada; con solo solicitudes pendientes de otros sigue disponible, para que el validador elija (US-07 AC2). Un día cuyos bloques libres ya pidió el mismo usuario no es seleccionable para él.
  - **[001]:** Día con bloques disponibles seleccionable (confirmar que un día hábil con al menos un bloque libre aparece destacado y permite consultar sus bloques)
  - **[002]:** Día sin jornada configurada (asegurar que un día sin bloques definidos no puede seleccionarse)
  - **[003]:** Día con todos sus bloques reservados (verificar que un día cuyos bloques ya están aceptados deja de ser seleccionable, mientras que uno con solo solicitudes pendientes de otros sigue disponible)
  - **[004]:** Día bloqueado por la Oficina (comprobar que un día bloqueado completo por feriado, mantención o evento no es seleccionable y que un bloqueo parcial mantiene seleccionable el día si le queda algún bloque libre)
  - **[005]:** Días fuera del período permitido (garantizar que los días anteriores a la primera fecha pedible, según el desfase y el corte semanal, y los posteriores al máximo de anticipación no son seleccionables)
  - **[006]:** Día cuyos bloques libres ya fueron pedidos por el mismo usuario (verificar que no se ofrece como seleccionable un día en el que el usuario no tiene ningún bloque nuevo que pueda pedir)
  - **[007]:** Cambios de jornada reflejados en la selección (asegurar que los bloques agregados solo para una fecha y los bloques desactivados se reflejan correctamente en los días seleccionables)
  - **[008]:** Rechazo en servidor de fechas no seleccionables (impedir que mediante una dirección o un envío manipulado se consulten o soliciten bloques de un fin de semana, una fecha pasada, fuera de período, sin bloques o con formato inválido)
  - **[009]:** Calendario consultado por muchas personas a la vez con muchas solicitudes registradas (asegurar que cada solicitante ve seleccionables los días que le corresponden a él, sin mezclar los pedidos de otra persona)
- **AC10: Términos y condiciones de uso:** El sistema debe mostrar, en el formulario de solicitud, los términos y condiciones de uso del servicio. La solicitud solo puede ingresarse si los términos y condiciones han sido aceptados. Cada solicitud guarda cuándo se aceptaron y qué versión de los términos. El texto de los términos no puede quedar vacío (US-04 AC5).
  - **[001]:** Visualización de los términos y condiciones (confirmar que antes de enviar se muestran los términos vigentes completos, con la casilla de aceptación desmarcada y el envío deshabilitado)
  - **[002]:** Envío sin aceptar los términos (asegurar que el servidor rechaza la solicitud y no registra nada si no se aceptaron los términos, aunque se eluda el bloqueo del botón)
  - **[003]:** Envío con los términos aceptados (verificar que al aceptar los términos la solicitud se registra correctamente)
  - **[004]:** Interpretación estricta de la aceptación (garantizar que solo una aceptación explícita habilita el envío y que valores manipulados de la casilla, como vacío, «0» o «false», se tratan como no aceptados)
  - **[005]:** Términos actualizados por administración (comprobar que un cambio en el texto de los términos se refleja de inmediato en el formulario sin intervenir el código)
  - **[007]:** Evidencia de la aceptación de los términos (asegurar que la solicitud registrada guarda cuándo aceptó el solicitante los términos y cuál versión aceptó)

---

## Casos de Prueba

### [AC1-001]
> **Firma Implementación:** `test_ac1_001_solicitante_con_una_sola_area`

1. **Setup (Precondiciones):**
    - ===================
    - Área académica activa `"Comunicación Audiovisual"`.
    - Solicitante (`solicitante@uach.cl`) asociado solo a esa área
    - con sesión iniciada en el cliente HTTP (`client`).
    - Fecha pedible (lunes de la primera semana permitida) y su bloque de las 08:10.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/solicitar/`.
    - Enviar el paso 1 con la fecha pedible y el bloque de las 08:10.
    - Realizar `GET` a `/solicitar/?paso=2` y parsear su HTML.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El `GET` inicial retorna código HTTP `200 OK` sin redirigir a la selección de área.
    - Muestra directamente el título `"Paso 1: Selecciona fecha y horario"`.
    - No ofrece el enlace para cambiar de área (`/solicitar/area/?cambiar=1`).
    - El paso 1 avanza con redirección `302` a `/solicitar/?paso=2`.
    - La ficha del solicitante muestra `"Unidad académica"` = `"Comunicación Audiovisual"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar el usuario y el área de prueba creados en base de datos.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_20
    - consultas_lectura:sum_20
    - memoria_peak_mb:sum_80
    - memoria_final_mb:sum_50

#### Notas:
> Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De otras historias vienen `consultas_db` y `consultas_lectura` +3 de los +13 (`7770bef`), `memoria_peak_mb` +200 de los +243 KB (`7770bef` y `e61af05`) y `memoria_final_mb` +48 de los +88 KB (`7770bef` y `e61af05`), contados desde el objetivo de cada métrica (`7770bef`, los bloques por área de US-05; `e61af05`, la identidad visual). Las etiquetas `consultas_db:sum_20`, `consultas_lectura:sum_20`, `memoria_peak_mb:sum_80` y `memoria_final_mb:sum_50` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.
>
> Costo explicado: `consultas_lectura` +5 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011) y +1 en `5f55e1f` (el calendario descuenta los bloques que el usuario ya pidió, AC9-006). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001.

### [AC1-002]
> **Firma Implementación:** `test_ac1_002_solicitante_con_multiples_areas`

1. **Setup (Precondiciones):**
    - ===================
    - Áreas activas `"Comunicación Audiovisual"` y `"Magíster en Educación"` asociadas al solicitante.
    - Área desactivada `"Programa de Música"` también asociada al solicitante.
    - Área activa `"Ingeniería Civil"` que no pertenece al solicitante.
    - Solicitante (`multiarea@uach.cl`) con sesión iniciada en el cliente HTTP (`client`).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/solicitar/area/` y parsear su HTML.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK`.
    - Existe `<label>` con texto `"Unidad académica"` vinculado a un `<select name="area">`.
    - La opción vacía dice `"Selecciona una unidad académica"`.
    - Las opciones elegibles son exactamente `"Comunicación Audiovisual"` y `"Magíster en Educación"`.
    - No se ofrecen `"Programa de Música"` (desactivada) ni `"Ingeniería Civil"` (ajena).
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar el usuario y las áreas de prueba creados en base de datos.
    - ===================
8. **Etiquetas:**
    - memoria_peak_mb:sum_70
    - memoria_final_mb:sum_70

#### Notas:
> Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De otras historias vienen `memoria_peak_mb` +11 de los +16 KB (`e61af05`) y `memoria_final_mb` +12 de los +16 KB (`e61af05`), contados desde el objetivo de cada métrica (`e61af05`, la identidad visual). Las etiquetas `memoria_peak_mb:sum_70` y `memoria_final_mb:sum_70` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.

### [AC1-003]
> **Firma Implementación:** `test_ac1_003_solicitante_sin_areas_activas`

1. **Setup (Precondiciones):**
    - ===================
    - Solicitante sin áreas (`sin.area@uach.cl`) con sesión iniciada (`client_sin_area`).
    - Área desactivada `"Programa de Música"`.
    - Solicitante solo con esa área desactivada (`area.inactiva@uach.cl`) con sesión iniciada (`client_inactiva`).
    - Fecha pedible y su bloque de las 08:10.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Con cada cliente, realizar `GET` a `/solicitar/` y a `/solicitar/area/`.
    - Con cada cliente, enviar el paso 1 con una fecha y bloque válidos
    - y luego el paso 3 con `acepta_terminos=1`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Todas las respuestas retornan `200 OK` con el título `"No puedes solicitar todavía"`.
    - Ninguna muestra el formulario del paso 1 (`<form id="form-paso1">`).
    - No se registra ninguna solicitud de ninguno de los dos usuarios.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de ambos clientes HTTP.
    - Eliminar los usuarios y el área de prueba creados en base de datos.
    - ===================
8. **Etiquetas:**
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_90

#### Notas:
> Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De otras historias vienen `memoria_peak_mb` +41 de los +44 KB (`e61af05`) y `memoria_final_mb` +42 de los +44 KB (`e61af05`), contados desde el objetivo de cada métrica (`e61af05`, la identidad visual). Las etiquetas `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.

### [AC1-004]
> **Firma Implementación:** `test_ac1_004_cambio_en_areas_durante_el_flujo`

1. **Setup (Precondiciones):**
    - ===================
    - Áreas activas `"Comunicación Audiovisual"`, `"Magíster en Educación"` y `"Programa de Música"`.
    - Solicitante 1 (`uno@uach.cl`) con las tres áreas, que eligió `"Comunicación Audiovisual"`
    - y dejó el asistente en el paso 3 con el bloque de las 08:10.
    - Solicitante 2 (`dos@uach.cl`) con `"Magíster en Educación"` y `"Programa de Música"`, que eligió `"Magíster en Educación"`
    - y dejó el asistente en el paso 3 con el bloque de las 09:40.
    - La administración desactiva `"Comunicación Audiovisual"`
    - y le retira `"Magíster en Educación"` al solicitante 2.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Cada solicitante envía el paso 3 con `acepta_terminos=1`
    - y luego realiza `GET` a `/solicitar/?paso=3`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - No se registra ninguna solicitud con el área desactivada `"Comunicación Audiovisual"`.
    - No se registra ninguna solicitud con el área retirada `"Magíster en Educación"`.
    - Ninguno de los envíos registra una solicitud.
    - Al solicitante 1 se le pide volver a elegir área (`302` a `/solicitar/area/?cambiar=1`).
    - Al solicitante 2 se le fija su única área vigente y vuelve al paso 1 (`302` a `/solicitar/?paso=1`).
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de ambos clientes HTTP.
    - Eliminar los usuarios y las áreas de prueba creados en base de datos.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_80
    - consultas_lectura:sum_80
    - memoria_peak_mb:sum_80

#### Notas:
> Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De otras historias vienen `consultas_db` y `consultas_lectura` +9 de los +12 (`2865189`, `8d11c4c`, `da01bef`, `29a9106` y `7770bef`) y `memoria_peak_mb` +74 de los +94 KB (`7770bef`), contados desde el objetivo de cada métrica (`2865189`, los avisos de sanción de US-10; `8d11c4c`, la jornada por semana; `da01bef`, los avisos de US-03; `29a9106`, las áreas de US-05; `7770bef`, los bloques por área de US-05). El objetivo de las consultas es el mínimo que fijó la bajada de `78208b6` (US-09). Las etiquetas `consultas_db:sum_80`, `consultas_lectura:sum_80` y `memoria_peak_mb:sum_80` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.
>
> Costo explicado: `consultas_lectura` +1 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011) y +1 en `5f55e1f` (el calendario descuenta los bloques que el usuario ya pidió, AC9-006). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001.

### [AC1-005]
> **Firma Implementación:** `test_ac1_005_acceso_restringido_a_solicitantes`

1. **Setup (Precondiciones):**
    - ===================
    - Cliente HTTP sin sesión autenticada (`anonimo`).
    - Área activa `"Comunicación Audiovisual"`.
    - Usuario con rol `Validador` y sin rol `Solicitante` (`validador@uach.cl`), asociado al área, con sesión iniciada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Sin sesión, realizar `GET` a `/solicitar/` y a `/solicitar/area/`
    - y enviar el paso 3 con `acepta_terminos=1`.
    - Con el usuario validador, realizar `GET` a `/solicitar/` y a `/solicitar/area/`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Sin sesión, `/solicitar/` redirige con `302` a `/solicitante/entrar/?next=/solicitar/`.
    - Sin sesión, `/solicitar/area/` redirige con `302` a `/solicitante/entrar/?next=/solicitar/area/`.
    - El envío sin sesión redirige con `302` al ingreso de solicitantes.
    - El validador sin rol `Solicitante` es redirigido con `302` al ingreso de solicitantes en ambas rutas.
    - No se registra ninguna solicitud.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de ambos clientes HTTP.
    - Eliminar el usuario y el área de prueba creados en base de datos.
    - ===================

#### Notas:
>

### [AC3-001]
> **Firma Implementación:** `test_ac3_001_presencia_y_semantica_de_los_campos`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
    - Paso 1 ya enviado con la fecha pedible y el bloque de las 08:10.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/solicitar/?paso=2` y parsear su HTML.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna código HTTP `200 OK` con el título `"Paso 2: Datos de la actividad"`.
    - Bloques solicitados: el resumen del horario muestra `"Bloques: 08:10 - 09:40"`.
    - Área académica: la ficha muestra `"Unidad académica"` = `"Comunicación Audiovisual"`.
    - Motivo: existe `<label>` con texto `"Motivo de la solicitud"`
    - vinculado a un `<textarea name="motivo">` con atributo `required`.
    - Requerimientos: existe un `<label>` cuyo texto incluye `"requerimientos"`
    - vinculado a un `<textarea name="observaciones">`.
    - Cantidad de personas: existe `<label>` con texto `"Cantidad de personas en sala (máximo 5)"`
    - vinculado a un `<input name="personas" type="number">` con `min="1"` y `max="5"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar el usuario y el área de prueba creados en base de datos.
    - ===================

#### Notas:
>

### [AC3-002]
> **Firma Implementación:** `test_ac3_002_registro_integro_de_solicitud_completa`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
    - Asistente en el paso 3 con la fecha pedible, los bloques de las 08:10 y 09:40,
    - motivo `"Grabación de cápsula para el módulo de Bases de Datos"`, requerimientos `"Micrófono de solapa"`, 2 personas y el acompañante `"Camila Rojas"` (`camila.rojas@uach.cl`).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el paso 3 con `acepta_terminos=1`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Se registra exactamente una solicitud del usuario.
    - La respuesta redirige con `302` a `/solicitar/enviada/<id>/`.
    - Bloques: la solicitud tiene la fecha pedible y los bloques de las 08:10 y 09:40.
    - Motivo: `"Grabación de cápsula para el módulo de Bases de Datos"`.
    - Requerimientos: `"Micrófono de solapa"`.
    - Área académica: `"Comunicación Audiovisual"`.
    - Cantidad de personas: `2`, con el acompañante `"Camila Rojas"` (`camila.rojas@uach.cl`).
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar la solicitud, el usuario y el área de prueba creados en base de datos.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_30
    - consultas_lectura:sum_30
    - memoria_peak_mb:sum_40

#### Notas:
> Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De otras historias vienen `consultas_db` y `consultas_lectura` +6 de los +23 (`7770bef`) y `memoria_peak_mb` +17 de los +46 KB (`7770bef`), contados desde el objetivo de cada métrica (`7770bef`, los bloques por área de US-05). Las etiquetas `consultas_db:sum_30`, `consultas_lectura:sum_30` y `memoria_peak_mb:sum_40` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.
>
> Costo explicado: `consultas_lectura` +10 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011) y +1 en `63c714a` (el bloqueo de la cuenta al enviar, que impide que una sanción y un envío se crucen). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001.

### [AC3-003]
> **Firma Implementación:** `test_ac3_003_varios_bloques_en_una_misma_fecha`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
    - Fecha pedible y sus bloques de las 08:10, 09:40 y 11:10.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el paso 1 con los tres bloques, repitiendo el de las 08:10.
    - Enviar el paso 2 con un motivo válido y 1 persona.
    - Enviar el paso 3 con `acepta_terminos=1`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Los tres pasos avanzan con redirección `302`.
    - Se registra una sola solicitud del usuario
    - con exactamente tres bloques (`SolicitudBloque`), sin duplicar el de las 08:10,
    - que son los de las 08:10, 09:40 y 11:10 de la fecha pedible.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar la solicitud, el usuario y el área de prueba creados en base de datos.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_30
    - consultas_lectura:sum_30
    - memoria_peak_mb:sum_70
    - memoria_final_mb:sum_40

#### Notas:
> Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De otras historias vienen `consultas_db` y `consultas_lectura` +10 de los +38 (`7770bef`), `memoria_peak_mb` +131 de los +181 KB (`7770bef`) y `memoria_final_mb` +33 de los +75 KB (`7770bef`), contados desde el objetivo de cada métrica (`7770bef`, los bloques por área de US-05). `duracion_ejecucion` subió 40 ms, 11 de ellos en `7770bef`; el tiempo queda sin ajuste. Las etiquetas `consultas_db:sum_30`, `consultas_lectura:sum_30`, `memoria_peak_mb:sum_70` y `memoria_final_mb:sum_40` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.
>
> Costo explicado: `consultas_lectura` +18 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011) y +1 en `63c714a` (el bloqueo de la cuenta al enviar, que impide que una sanción y un envío se crucen). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001.

### [AC3-004]
> **Firma Implementación:** `test_ac3_004_envio_sin_bloques_seleccionados`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
    - Fecha pedible.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el paso 1 con la fecha pedible y sin ningún bloque.
    - Realizar `GET` a `/solicitar/?paso=2`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna `200 OK` sin avanzar.
    - Muestra el error `"Por favor, selecciona al menos un bloque de horario para continuar."`.
    - El paso 2 no es accesible: redirige con `302` a `/solicitar/?paso=1`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar el usuario y el área de prueba creados en base de datos.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_30
    - consultas_lectura:sum_30
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_50

#### Notas:
> Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De otras historias vienen `consultas_db` y `consultas_lectura` +2 de los +7 (`7770bef`), `memoria_peak_mb` +173 de los +195 KB (`7770bef`) y `memoria_final_mb` +24 de los +47 KB (`7770bef`), contados desde el objetivo de cada métrica (`7770bef`, los bloques por área de US-05). Las etiquetas `consultas_db:sum_30`, `consultas_lectura:sum_30`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_50` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.
>
> Costo explicado: `consultas_lectura` +1 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011) y +1 en `5f55e1f` (el calendario descuenta los bloques que el usuario ya pidió, AC9-006). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001.

### [AC3-005]
> **Firma Implementación:** `test_ac3_005_validacion_del_motivo`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
    - Paso 1 ya enviado con la fecha pedible y el bloque de las 08:10.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el paso 2 con motivo vacío,
    - con motivo de solo espacios,
    - con motivo de 301 caracteres
    - y con motivo de 300 caracteres.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El motivo vacío retorna `200 OK` con el error `"El motivo es obligatorio."`.
    - El motivo de solo espacios retorna `200 OK` con el error `"El motivo es obligatorio."`.
    - El de 301 caracteres retorna `200 OK` con el error `"Asegúrese de que este valor tenga menos de 300 caracteres (tiene 301)."`.
    - El de 300 caracteres se acepta y redirige con `302` a `/solicitar/?paso=3`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar el usuario y el área de prueba creados en base de datos.
    - ===================
8. **Etiquetas:**
    - memoria_peak_mb:sum_40
    - memoria_final_mb:sum_20

#### Notas:
> Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De otras historias vienen `memoria_peak_mb` +32 de los +88 KB (`e61af05` y `7770bef`) y `memoria_final_mb` +15 de los +71 KB (`e61af05`), contados desde el objetivo de cada métrica (`e61af05`, la identidad visual; `7770bef`, los bloques por área de US-05). Las etiquetas `memoria_peak_mb:sum_40` y `memoria_final_mb:sum_20` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.
>
> Costo explicado: `consultas_lectura` +16 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011) y +13 KB de memoria en `5f55e1f` (el campo de requerimientos del paso 2, AC3-001). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001. De la subida de `consultas_lectura` (+28), solo +4 es de otra historia (`7770bef`, los bloques por área de US-05): es menos del 20 % y tampoco lleva ajuste.

### [AC3-006]
> **Firma Implementación:** `test_ac3_006_validacion_de_los_requerimientos`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
    - Paso 1 ya enviado con la fecha pedible y el bloque de las 08:10.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el paso 2 con requerimientos de 501 caracteres,
    - con requerimientos de 500 caracteres
    - y sin requerimientos.
    - Enviar el paso 3 con `acepta_terminos=1`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Los requerimientos de 501 caracteres retornan `200 OK` sin avanzar
    - con el error `"Asegúrese de que este valor tenga menos de 500 caracteres (tiene 501)."` visible.
    - Los de 500 caracteres y los vacíos se aceptan con `302` a `/solicitar/?paso=3`.
    - Sin requerimientos, la solicitud se registra con requerimientos vacíos.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar la solicitud, el usuario y el área de prueba creados en base de datos.
    - ===================

#### Notas:
>

### [AC3-007]
> **Firma Implementación:** `test_ac3_007_cantidad_de_personas_fuera_de_rango`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
    - Paso 1 ya enviado con la fecha pedible y el bloque de las 08:10.
    - Valores y error esperado: `"0"` y `"-1"` → `"Al menos tienes que entrar tú."`, `"6"` → `"Como máximo 5 personas en sala."`, `""` → `"Este campo es obligatorio."`, `"abc"` y `"2.5"` → `"Introduzca un número entero."`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el paso 2 con cada valor de cantidad de personas.
    - Realizar `GET` a `/solicitar/?paso=3`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Cada valor retorna `200 OK` sin avanzar
    - y muestra su error esperado junto al campo.
    - El paso 3 no es accesible: redirige con `302` a `/solicitar/?paso=2`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar el usuario y el área de prueba creados en base de datos.
    - ===================
8. **Etiquetas:**
    - memoria_peak_mb:sum_40
    - memoria_final_mb:sum_30

#### Notas:
> Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De otras historias vienen `memoria_peak_mb` +52 de los +135 KB (`e61af05` y `7770bef`) y `memoria_final_mb` +30 de los +112 KB (`e61af05`), contados desde el objetivo de cada métrica (`e61af05`, la identidad visual; `7770bef`, los bloques por área de US-05). Las etiquetas `memoria_peak_mb:sum_40` y `memoria_final_mb:sum_30` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.
>
> Costo explicado: `consultas_lectura` +24 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011) y +29 KB de memoria en `5f55e1f` (el campo de requerimientos del paso 2, AC3-001). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001. De la subida de `consultas_lectura` (+42), solo +6 es de otra historia (`7770bef`, los bloques por área de US-05): es menos del 20 % y tampoco lleva ajuste.

### [AC3-008]
> **Firma Implementación:** `test_ac3_008_bloques_invalidos_o_manipulados`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
    - Bloque de las 17:10 de la fecha pedible desactivado.
    - Bloque de las 08:10 del día siguiente (otro día de la semana).
    - Bloque de las 11:10 bloqueado por mantención en la fecha pedible.
    - Bloque de las 14:10 ya reservado (solicitud aceptada) por otro solicitante.
    - Envíos manipulados y error esperado: id inexistente, desactivado, de otro día, bloqueado, reservado y uno válido junto a uno reservado → `"Uno o más de los bloques seleccionados ya no están disponibles. Por favor, selecciona otros."`; id no numérico → `"Los bloques seleccionados no son válidos."`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el paso 1 con la fecha pedible y cada selección manipulada.
    - Realizar `GET` a `/solicitar/?paso=2`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Cada envío retorna `200 OK` sin avanzar
    - y muestra su error esperado.
    - El paso 2 no es accesible: redirige con `302` a `/solicitar/?paso=1`.
    - El solicitante no tiene ninguna solicitud registrada.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Reactivar el bloque de las 17:10.
    - Eliminar el bloqueo, las solicitudes, los usuarios y las áreas de prueba creados en base de datos.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_40
    - consultas_lectura:sum_40
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_60

#### Notas:
> Con la selección manipulada, el paso 1 responde con un solo mensaje para cualquier bloque que no se puede pedir; el id no numérico tiene su propio mensaje.
>
> Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De otras historias vienen `consultas_db` y `consultas_lectura` +20 de los +55 (`7770bef`), `memoria_peak_mb` +1467 de los +1517 KB (`7770bef` y `e61af05`) y `memoria_final_mb` +50 de los +90 KB (`e61af05` y `7770bef`), contados desde el objetivo de cada métrica (`7770bef`, los bloques por área de US-05; `e61af05`, la identidad visual). El tiempo que suma `7770bef` (+49 ms en la Ejecución y +25 ms en base de datos) queda sin ajuste. Las etiquetas `consultas_db:sum_40`, `consultas_lectura:sum_40`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_60` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.
>
> Costo explicado: `consultas_lectura` +7 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011) y +7 en `5f55e1f` (el calendario descuenta los bloques que el usuario ya pidió, AC9-006). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001.

### [AC3-009]
> **Firma Implementación:** `test_ac3_009_prioridad_de_la_solicitud`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Educación Continua"` con prioridad `1`.
    - Solicitante asociado solo a esa área, con sesión iniciada, y el asistente en el paso 3 con el bloque de las 08:10.
    - Validador (`validador@uach.cl`) con sesión iniciada en otro cliente HTTP.
    - Paso 3 enviado por el solicitante con `acepta_terminos=1`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Con el validador, realizar `GET` a `/validador/` y leer los datos del panel (`datos-panel`).
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La solicitud se registra asociada al área `"Educación Continua"`.
    - El panel del validador responde `200 OK` e incluye la solicitud con esa área.
    - El panel informa la prioridad `1` del área de la solicitud.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de ambos clientes HTTP.
    - Eliminar la solicitud, los usuarios y el área de prueba creados en base de datos.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_90
    - consultas_lectura:sum_90
    - memoria_peak_mb:sum_90

#### Notas:
> El envío va en el Setup porque el criterio es lo que ve la otra pantalla: la Ejecución mide solo esa consulta, y el registro de la solicitud lo miden AC5-001 y AC10-003.
>
> Ajuste de salud: La Ejecución mide el panel del validador (US-07), así que toda su subida es de otras historias. De otras historias vienen `consultas_db` y `consultas_lectura` +1 de los +1 (`7770bef`) y `memoria_peak_mb` +84 de los +95 KB (`7770bef` y `0190b2b`), contados desde el objetivo de cada métrica (`7770bef`, los bloques por área de US-05; `0190b2b`, la revisión de la interfaz). Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90` y `memoria_peak_mb:sum_90` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.
>
> La otra pantalla es el panel del validador (US-07): un cambio de ese panel cambia también las métricas de este caso. Si baja su salud sin cambios de US-02, corresponde un ajuste `sum` sobre la métrica afectada, con su motivo aquí.

### [AC3-010]
> **Firma Implementación:** `test_ac3_010_resumen_previo_coherente_con_lo_registrado`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
    - Asistente en el paso 3 con los bloques de las 08:10 y 09:40, motivo `"Grabación de cápsula"`, requerimientos `"Micrófono de solapa"`, 2 personas y el acompañante `"Camila Rojas"` (`camila.rojas@uach.cl`).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/solicitar/?paso=3` y parsear el resumen.
    - Enviar el paso 3 con `acepta_terminos=1`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El resumen muestra la fecha larga de la fecha pedible (`"<Día> DD de <mes> de AAAA"`).
    - Muestra el horario `"08:10 - 09:40, 09:40 - 11:10"`.
    - Muestra el área `"Comunicación Audiovisual"`, el motivo `"Grabación de cápsula"` y `"2 personas"`.
    - Muestra el acompañante `"Camila Rojas · camila.rojas@uach.cl"`.
    - Muestra los requerimientos `"Micrófono de solapa"`.
    - La solicitud registrada coincide con cada dato del resumen.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar la solicitud, el usuario y el área de prueba creados en base de datos.
    - ===================

#### Notas:
>

### [AC3-011]
> **Firma Implementación:** `test_ac3_011_vigencia_del_horario_al_enviar`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Comunicación Audiovisual"`.
    - Solicitante 1 con el asistente en el paso 3 para el bloque de las 08:10.
    - Solicitante 2 con el asistente en el paso 3 para el bloque de las 09:40.
    - Mientras tanto, otro solicitante obtiene aceptada una reserva del bloque de las 08:10
    - y la Oficina bloquea por mantención el bloque de las 09:40.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Cada solicitante envía el paso 3 con `acepta_terminos=1`
    - y sigue la redirección recibida.
    - Cada solicitante realiza `GET` a `/solicitar/?paso=2`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Ninguno de los dos solicitantes registra una solicitud.
    - Ambos envíos redirigen con `302` al paso 1 (`/solicitar/?year=...`).
    - El solicitante 1 ve el error `"El bloque de las 08:10 ya está reservado. Elige otro horario."`.
    - El solicitante 2 ve el error `"La sala está bloqueada a las 09:40 (Mantención). Elige otro horario."`.
    - El horario descartado ya no está en el asistente: `/solicitar/?paso=2` redirige al paso 1.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de ambos clientes HTTP.
    - Eliminar el bloqueo, las solicitudes, los usuarios y el área de prueba creados en base de datos.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_40
    - consultas_lectura:sum_40
    - memoria_peak_mb:sum_90

#### Notas:
> El cambio de vigencia (reserva aceptada de otro y bloqueo de la Oficina) se simula en base de datos entre el paso 2 y el envío.
>
> Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De otras historias vienen `consultas_db` y `consultas_lectura` +6 de los +16 (`7770bef`) y `memoria_peak_mb` +302 de los +317 KB (`7770bef`), contados desde el objetivo de cada métrica (`7770bef`, los bloques por área de US-05). Las etiquetas `consultas_db:sum_40`, `consultas_lectura:sum_40` y `memoria_peak_mb:sum_90` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.
>
> Costo explicado: `consultas_lectura` +2 en `5f55e1f` (el calendario descuenta los bloques que el usuario ya pidió, AC9-006). Es un costo de US-02 y no lleva ajuste.

### [AC3-012]
> **Firma Implementación:** `test_ac3_012_secuencia_obligatoria_de_los_pasos`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada y sin datos en el asistente.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/solicitar/?paso=3` y a `/solicitar/?paso=2`.
    - Enviar el paso 3 con `acepta_terminos=1` sin haber completado los anteriores.
    - Realizar `GET` con pasos inexistentes (`?paso=99` y `?paso=abc`).
    - Enviar el paso 1 válido y realizar `GET` a `/solicitar/?paso=3`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Sin datos, `?paso=3` y `?paso=2` redirigen con `302` a `/solicitar/?paso=1`.
    - El envío del paso 3 sin datos no registra ninguna solicitud.
    - Los pasos inexistentes muestran el paso 1 (`200 OK`, título `"Paso 1: Selecciona fecha y horario"`).
    - Con solo el paso 1 completo, `?paso=3` redirige con `302` a `/solicitar/?paso=2`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar el usuario y el área de prueba creados en base de datos.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_30
    - consultas_lectura:sum_30
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_70

#### Notas:
> Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De otras historias vienen `consultas_db` y `consultas_lectura` +4 de los +14 (`7770bef`), `memoria_peak_mb` +335 de los +359 KB (`7770bef` y `e61af05`) y `memoria_final_mb` +42 de los +62 KB (`7770bef` y `e61af05`), contados desde el objetivo de cada métrica (`7770bef`, los bloques por área de US-05; `e61af05`, la identidad visual). Las etiquetas `consultas_db:sum_30`, `consultas_lectura:sum_30`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_70` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.
>
> Costo explicado: `consultas_lectura` +3 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011) y +3 en `5f55e1f` (el calendario descuenta los bloques que el usuario ya pidió, AC9-006). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001.

### [AC4-001]
> **Firma Implementación:** `test_ac4_001_seleccion_obligatoria_antes_del_calendario`

1. **Setup (Precondiciones):**
    - ===================
    - Áreas activas `"Comunicación Audiovisual"` y `"Magíster en Educación"`.
    - Solicitante con ambas áreas (`multiarea@uach.cl`), con sesión iniciada y sin área elegida.
    - Fecha pedible y su bloque de las 08:10.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/solicitar/` y a `/solicitar/?paso=1`.
    - Enviar el paso 1 con una fecha y un bloque válidos sin haber elegido área.
    - Realizar `GET` a `/solicitar/?paso=2`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Todas las respuestas redirigen con `302` a `/solicitar/area/`.
    - No se registra ninguna solicitud del usuario.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar el usuario y las áreas de prueba creados en base de datos.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_90
    - consultas_lectura:sum_90

#### Notas:
> Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De otras historias vienen `consultas_db` y `consultas_lectura` +4 de los +4 (`2865189`), contados desde el objetivo de cada métrica (`2865189`, los avisos de sanción de US-10). `78208b6` (US-09) bajó las consultas de 20 a 16 y fijó el objetivo; `2865189` las devolvió a 20, y ninguno de los dos es de US-02. Las etiquetas `consultas_db:sum_90` y `consultas_lectura:sum_90` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.

### [AC4-002]
> **Firma Implementación:** `test_ac4_002_seleccion_valida_y_persistencia_del_area`

1. **Setup (Precondiciones):**
    - ===================
    - Áreas activas `"Comunicación Audiovisual"` y `"Magíster en Educación"`.
    - Solicitante con ambas áreas (`multiarea@uach.cl`), con sesión iniciada.
    - Fecha pedible y su bloque de las 08:10.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el selector con el área `"Magíster en Educación"`.
    - Enviar el paso 1 con la fecha pedible y el bloque de las 08:10, y leer el paso 2.
    - Enviar el paso 2 con un motivo válido y leer el resumen del paso 3.
    - Enviar el paso 3 con `acepta_terminos=1`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La elección redirige con `302` a `/solicitar/`.
    - El paso 2 muestra `"Unidad académica"` = `"Magíster en Educación"`.
    - El resumen del paso 3 muestra `"Unidad académica"` = `"Magíster en Educación"`.
    - La solicitud se registra con el área `"Magíster en Educación"` y no con `"Comunicación Audiovisual"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar la solicitud, el usuario y las áreas de prueba creados en base de datos.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_20
    - consultas_lectura:sum_20
    - memoria_peak_mb:sum_60
    - memoria_final_mb:sum_40

#### Notas:
> Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De otras historias vienen `consultas_db` y `consultas_lectura` +8 de los +44 (`7770bef`), `memoria_peak_mb` +119 de los +202 KB (`7770bef`) y `memoria_final_mb` +31 de los +86 KB (`7770bef`), contados desde el objetivo de cada métrica (`7770bef`, los bloques por área de US-05). Las etiquetas `consultas_db:sum_20`, `consultas_lectura:sum_20`, `memoria_peak_mb:sum_60` y `memoria_final_mb:sum_40` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.
>
> Costo explicado: `consultas_lectura` +20 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011) y +1 en `63c714a` (el bloqueo de la cuenta al enviar, que impide que una sanción y un envío se crucen). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001.

### [AC4-003]
> **Firma Implementación:** `test_ac4_003_envio_del_selector_sin_elegir_area`

1. **Setup (Precondiciones):**
    - ===================
    - Áreas activas `"Comunicación Audiovisual"` y `"Magíster en Educación"`.
    - Solicitante con ambas áreas (`multiarea@uach.cl`), con sesión iniciada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el selector con el área vacía (`area=""`).
    - Realizar `GET` a `/solicitar/`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna `200 OK` con el título `"Selecciona la unidad académica"`.
    - Muestra el error `"Por favor, selecciona una unidad académica para continuar."`.
    - El asistente sigue sin área: `/solicitar/` redirige con `302` a `/solicitar/area/`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar el usuario y las áreas de prueba creados en base de datos.
    - ===================

#### Notas:
>

### [AC4-004]
> **Firma Implementación:** `test_ac4_004_seleccion_de_area_ajena_o_desactivada`

1. **Setup (Precondiciones):**
    - ===================
    - Áreas activas `"Comunicación Audiovisual"` y `"Magíster en Educación"` del solicitante.
    - Área desactivada `"Programa de Música"` también asociada al solicitante.
    - Área activa `"Ingeniería Civil"` que no pertenece al solicitante.
    - Solicitante (`multiarea@uach.cl`) con sesión iniciada.
    - Valores manipulados: id del área ajena, id del área desactivada, id inexistente y texto no numérico.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el selector con cada valor manipulado.
    - Realizar `GET` a `/solicitar/`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Cada envío retorna `200 OK` sin avanzar
    - con el error `"Escoja una opción válida. Esa opción no está entre las disponibles."`.
    - El asistente sigue sin área: `/solicitar/` redirige con `302` a `/solicitar/area/`.
    - No se registra ninguna solicitud con el área ajena ni con la desactivada.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar el usuario y las áreas de prueba creados en base de datos.
    - ===================
8. **Etiquetas:**
    - memoria_peak_mb:sum_70
    - memoria_final_mb:sum_70

#### Notas:
> Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De otras historias vienen `memoria_peak_mb` +19 de los +26 KB (`e61af05`) y `memoria_final_mb` +19 de los +27 KB (`e61af05`), contados desde el objetivo de cada métrica (`e61af05`, la identidad visual). Las etiquetas `memoria_peak_mb:sum_70` y `memoria_final_mb:sum_70` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.

### [AC4-005]
> **Firma Implementación:** `test_ac4_005_cambio_de_area_durante_el_flujo`

1. **Setup (Precondiciones):**
    - ===================
    - Áreas activas `"Comunicación Audiovisual"` y `"Magíster en Educación"`.
    - Solicitante con ambas áreas (`multiarea@uach.cl`), con sesión iniciada,
    - que eligió `"Comunicación Audiovisual"` y envió el paso 1 con el bloque de las 08:10 de la fecha pedible.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/solicitar/area/?cambiar=1`.
    - Enviar el selector a `/solicitar/area/?cambiar=1` con `"Magíster en Educación"`.
    - Realizar `GET` a `/solicitar/?paso=2` y a `/solicitar/`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El selector de cambio responde `200 OK` con el título `"Selecciona la unidad académica"`.
    - El cambio redirige con `302` a `/solicitar/`.
    - El horario elegido se descartó: `/solicitar/?paso=2` redirige con `302` a `/solicitar/?paso=1`.
    - El paso 1 no trae ninguna fecha elegida (`input#input-fecha-seleccionada` vacío) ni bloques marcados.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar el usuario y las áreas de prueba creados en base de datos.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_30
    - consultas_lectura:sum_30
    - memoria_final_mb:sum_50

#### Notas:
> Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De otras historias vienen `consultas_db` y `consultas_lectura` +1 de los +4 (`7770bef`) y `memoria_final_mb` +13 de los +26 KB (`e61af05`), contados desde el objetivo de cada métrica (`7770bef`, los bloques por área de US-05; `e61af05`, la identidad visual). Las etiquetas `consultas_db:sum_30`, `consultas_lectura:sum_30` y `memoria_final_mb:sum_50` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.
>
> Costo explicado: `consultas_lectura` +1 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011) y +1 en `5f55e1f` (el calendario descuenta los bloques que el usuario ya pidió, AC9-006). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001.

### [AC4-006]
> **Firma Implementación:** `test_ac4_006_sin_selector_para_usuarios_de_una_sola_area`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
    - Área activa `"Ingeniería Civil"` que no pertenece al solicitante.
    - Fecha pedible y su bloque de las 08:10.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/solicitar/area/` y a `/solicitar/area/?cambiar=1`.
    - Realizar `GET` a `/solicitar/?cambiar=1`.
    - Enviar el selector con el área ajena `"Ingeniería Civil"`.
    - Enviar el paso 1 válido y leer el paso 2.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Los `GET` al selector redirigen con `302` a `/solicitar/`.
    - `/solicitar/?cambiar=1` muestra el paso 1 (`200 OK`) sin el enlace `"Cambiar unidad"`.
    - El envío forzado del selector redirige con `302` a `/solicitar/` sin aplicar el área ajena.
    - El paso 2 sigue mostrando `"Unidad académica"` = `"Comunicación Audiovisual"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar el usuario y las áreas de prueba creados en base de datos.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_60
    - consultas_lectura:sum_60
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_50

#### Notas:
> Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De otras historias vienen `consultas_db` y `consultas_lectura` +16 de los +26 (`2865189`, `8d11c4c`, `da01bef`, `29a9106` y `7770bef`), `memoria_peak_mb` +170 de los +197 KB (`7770bef`) y `memoria_final_mb` +37 de los +71 KB (`7770bef` y `e61af05`), contados desde el objetivo de cada métrica (`2865189`, los avisos de sanción de US-10; `8d11c4c`, la jornada por semana; `da01bef`, los avisos de US-03; `29a9106`, las áreas de US-05; `7770bef`, los bloques por área de US-05; `e61af05`, la identidad visual). El objetivo de las consultas es el mínimo que fijó la bajada de `78208b6` (US-09). Las etiquetas `consultas_db:sum_60`, `consultas_lectura:sum_60`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_50` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.
>
> Costo explicado: `consultas_lectura` +5 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011) y +1 en `5f55e1f` (el calendario descuenta los bloques que el usuario ya pidió, AC9-006). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001.

### [AC4-008]
> **Firma Implementación:** `test_ac4_008_informacion_de_la_unidad_acotada_al_area`

1. **Setup (Precondiciones):**
    - ===================
    - Áreas activas `"Comunicación Audiovisual"` y `"Magíster en Educación"`.
    - Colega `"Ximena Araya"` con solicitud pendiente del bloque de las 08:10 para `"Comunicación Audiovisual"`.
    - Colega `"Yolanda Bravo"` con solicitud pendiente del mismo bloque para `"Magíster en Educación"`.
    - Solicitante con ambas áreas (`multiarea@uach.cl`), con sesión iniciada, que eligió `"Comunicación Audiovisual"`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/solicitar/bloques/?fecha=<fecha>&paso=1` con `"Comunicación Audiovisual"`.
    - Cambiar a `"Magíster en Educación"` y repetir la consulta.
    - Consultar los bloques fuera del asistente (`/solicitar/bloques/?fecha=<fecha>`).
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Con `"Comunicación Audiovisual"`, el aviso dice `"De Comunicación Audiovisual, también solicitan el bloque:"`
    - y nombra solo a `"Ximena Araya"`.
    - Con `"Magíster en Educación"`, el aviso dice `"De Magíster en Educación, también solicitan el bloque:"`
    - y nombra solo a `"Yolanda Bravo"`.
    - Fuera del asistente no se nombra a nadie.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las solicitudes, los usuarios y las áreas de prueba creados en base de datos.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_50
    - consultas_lectura:sum_50
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_70

#### Notas:
> Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De otras historias vienen `consultas_db` y `consultas_lectura` +3 de los +6 (`7770bef`), `memoria_peak_mb` +207 de los +211 KB (`7770bef`) y `memoria_final_mb` +10 de los +15 KB (`7770bef`), contados desde el objetivo de cada métrica (`7770bef`, los bloques por área de US-05). Las etiquetas `consultas_db:sum_50`, `consultas_lectura:sum_50`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_70` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.

### [AC5-001]
> **Firma Implementación:** `test_ac5_001_registro_con_estado_pendiente`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
    - Asistente en el paso 3 con el bloque de las 08:10 de la fecha pedible.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el paso 3 con `acepta_terminos=1`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El envío redirige con `302` a la confirmación.
    - Se registra exactamente una solicitud del usuario
    - con estado de validación `PENDIENTE`
    - y estado de confirmación `NO_HABILITADA`.
    - No tiene datos de resolución: sin validador, sin fecha, sin motivo y sin asignación.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar la solicitud, el usuario y el área de prueba creados en base de datos.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Baja
7. **Observación QA (Comentario):**
    - Defecto real desde `d7a12ff` hasta hoy (`ca92549`): el envío del paso 3 revisa el mismo horario cuatro veces. Un envío con 1 bloque hace 43 consultas, 18 de ellas duplicadas.
    - Causa: `solicitar` (`src/solicitudes/views.py`, líneas 427 a 431) llama a `motivo_horario_invalido` en toda petición del paso 2 o 3; `guardar_solicitud_completa` (`src/solicitudes/services.py`, línea 266) la vuelve a llamar, y cada `SolicitudBloque` pasa por `full_clean()` (`services.py`, línea 297) y luego por `save()`, que llama otra vez a `clean()` (`src/solicitudes/models.py`, líneas 417 y 467).
    - Corrección: dejar una sola revisión del horario dentro de la transacción del envío (la de `guardar_solicitud_completa`) y no repetir `clean()` en `save()` cuando el objeto ya pasó por `full_clean()`.
    - Impacto: la primera revisión es la que exige AC3-011 y se mantiene; las otras tres son costo de cada envío. No cambia lo que se acepta o se rechaza.
8. **Etiquetas:**
    - consultas_db:sum_20
    - consultas_lectura:sum_20
    - memoria_peak_mb:sum_30

#### Notas:
> Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De otras historias vienen `consultas_db` y `consultas_lectura` +4 de los +19 (`7770bef`) y `memoria_peak_mb` +11 de los +39 KB (`7770bef`), contados desde el objetivo de cada métrica (`7770bef`, los bloques por área de US-05). Las etiquetas `consultas_db:sum_20`, `consultas_lectura:sum_20` y `memoria_peak_mb:sum_30` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.
>
> Costo explicado: `consultas_lectura` +8 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011) y +1 en `63c714a` (el bloqueo de la cuenta al enviar, que impide que una sanción y un envío se crucen). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001.

### [AC5-002]
> **Firma Implementación:** `test_ac5_002_confirmacion_del_envio_al_solicitante`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
    - Asistente en el paso 3 con el bloque de las 08:10 de la fecha pedible.
    - Otro solicitante (`otro@uach.cl`) con sesión iniciada en otro cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el paso 3 con `acepta_terminos=1` y seguir la redirección.
    - Con el otro solicitante, realizar `GET` a la misma dirección de confirmación.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El envío redirige con `302` a `/solicitar/enviada/<id>/`.
    - La confirmación responde `200 OK` con el título `"Solicitud completa"`
    - y el aviso `"Tu solicitud #<id> ha sido registrada con éxito y se encuentra en revisión."`.
    - Para el otro solicitante la confirmación responde `404 Not Found`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de ambos clientes HTTP.
    - Eliminar la solicitud, los usuarios y el área de prueba creados en base de datos.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_20
    - consultas_lectura:sum_20
    - memoria_peak_mb:sum_30

#### Notas:
> Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De otras historias vienen `consultas_db` y `consultas_lectura` +4 de los +19 (`7770bef`) y `memoria_peak_mb` +11 de los +39 KB (`7770bef`), contados desde el objetivo de cada métrica (`7770bef`, los bloques por área de US-05). Las etiquetas `consultas_db:sum_20`, `consultas_lectura:sum_20` y `memoria_peak_mb:sum_30` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.
>
> Costo explicado: `consultas_lectura` +8 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011) y +1 en `63c714a` (el bloqueo de la cuenta al enviar, que impide que una sanción y un envío se crucen). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001.

### [AC5-003]
> **Firma Implementación:** `test_ac5_003_estado_pendiente_visible_para_solicitante_y_validador`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
    - Asistente en el paso 3 con el bloque de las 08:10 de la fecha pedible.
    - Validador (`validador@uach.cl`) con sesión iniciada en otro cliente HTTP.
    - Paso 3 enviado por el solicitante con `acepta_terminos=1`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/solicitar/mis-solicitudes/`.
    - Con el validador, realizar `GET` a `/validador/` y leer los datos del panel.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - En Mis solicitudes hay una fila con `"#<id>"`
    - cuyo estado es `"En revisión por la Oficina"` (`span.estado.estado-revision`).
    - La bandeja del validador incluye la solicitud entre las pendientes, con su fecha y su bloque.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de ambos clientes HTTP.
    - Eliminar la solicitud, los usuarios y el área de prueba creados en base de datos.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_90
    - consultas_lectura:sum_90
    - memoria_peak_mb:sum_90

#### Notas:
> El envío va en el Setup porque el criterio es lo que ve la otra pantalla: la Ejecución mide solo esa consulta, y el registro de la solicitud lo miden AC5-001 y AC10-003.
>
> Ajuste de salud: La Ejecución mide Mis solicitudes (US-09) y el panel del validador (US-07), así que toda su subida es de otras historias. De otras historias vienen `consultas_db` y `consultas_lectura` +1 de los +1 (`7770bef`) y `memoria_peak_mb` +86 de los +96 KB (`7770bef` y `0190b2b`), contados desde el objetivo de cada métrica (`7770bef`, los bloques por área de US-05; `0190b2b`, la revisión de la interfaz). Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90` y `memoria_peak_mb:sum_90` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.
>
> Las otras pantallas son Mis solicitudes (US-09) y el panel del validador (US-07): un cambio de esas páginas cambia también las métricas de este caso. Si baja su salud sin cambios de US-02, corresponde un ajuste `sum` sobre la métrica afectada, con su motivo aquí.

### [AC5-004]
> **Firma Implementación:** `test_ac5_004_atomicidad_del_registro_ante_un_error`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella,
    - con sesión iniciada en un cliente HTTP que devuelve los errores internos como respuesta.
    - Asistente en el paso 3 con los bloques de las 08:10 y 09:40, 2 personas y el acompañante `"Camila Rojas"`.
    - La base de datos falla al guardar el acompañante (último paso del registro).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el paso 3 con `acepta_terminos=1` mientras la base de datos falla.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta no confirma el envío (sin redirección a `/solicitar/enviada/`).
    - No queda ninguna solicitud del usuario,
    - ningún bloque solicitado
    - ni ningún acompañante.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar el usuario y el área de prueba creados en base de datos.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_30
    - consultas_lectura:sum_30
    - memoria_peak_mb:sum_30

#### Notas:
> El fallo se inyecta con `mock.patch.object(Acompanante.objects, "create", side_effect=DatabaseError)`, el último paso del registro; el cliente HTTP devuelve el error interno como respuesta (`raise_request_exception = False`).
>
> Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De otras historias vienen `consultas_db` y `consultas_lectura` +6 de los +23 (`7770bef`) y `memoria_peak_mb` +18 de los +66 KB (`7770bef`), contados desde el objetivo de cada métrica (`7770bef`, los bloques por área de US-05). Las etiquetas `consultas_db:sum_30`, `consultas_lectura:sum_30` y `memoria_peak_mb:sum_30` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.
>
> Costo explicado: `consultas_lectura` +10 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011) y +1 en `63c714a` (el bloqueo de la cuenta al enviar, que impide que una sanción y un envío se crucen). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001.

### [AC5-005]
> **Firma Implementación:** `test_ac5_005_sin_duplicados_por_reenvio`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
    - Asistente en el paso 3 con el bloque de las 08:10 de la fecha pedible.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el paso 3 con `acepta_terminos=1` dos veces seguidas (doble clic).
    - Recargar la página de confirmación.
    - Reenviar una vez más el paso 3.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Solo el primer envío redirige a la confirmación.
    - La recarga responde `200 OK`.
    - Existe exactamente una solicitud del usuario, con un solo bloque.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar la solicitud, el usuario y el área de prueba creados en base de datos.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_20
    - consultas_lectura:sum_20
    - memoria_peak_mb:sum_70

#### Notas:
> Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De otras historias vienen `consultas_db` y `consultas_lectura` +6 de los +27 (`7770bef`) y `memoria_peak_mb` +103 de los +147 KB (`7770bef`), contados desde el objetivo de cada métrica (`7770bef`, los bloques por área de US-05). Las etiquetas `consultas_db:sum_20`, `consultas_lectura:sum_20` y `memoria_peak_mb:sum_70` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.
>
> Costo explicado: `consultas_lectura` +10 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011), +1 en `63c714a` (el bloqueo de la cuenta al enviar, que impide que una sanción y un envío se crucen) y +2 en `5f55e1f` (el calendario descuenta los bloques que el usuario ya pidió, AC9-006). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001.

### [AC5-006]
> **Firma Implementación:** `test_ac5_006_solicitud_pendiente_propia_repetida`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
    - Asistente en el paso 3 con el bloque de las 09:40 de la fecha pedible.
    - El usuario ya tiene solicitudes pendientes para los bloques de las 08:10 y de las 09:40 de esa fecha.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el paso 3 con `acepta_terminos=1` y seguir la redirección.
    - Enviar el paso 1 con la fecha pedible y el bloque de las 08:10.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El envío redirige con `302` al paso 1 (`/solicitar/?year=...`)
    - con el error `"Ya tienes una solicitud pendiente para el bloque de las 09:40. Elige otro horario."`.
    - El paso 1 con el bloque de las 08:10 retorna `200 OK`
    - con el error `"Uno o más de los bloques seleccionados ya no están disponibles. Por favor, selecciona otros."`.
    - El usuario sigue teniendo solo sus dos solicitudes previas.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las solicitudes, el usuario y el área de prueba creados en base de datos.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_40
    - consultas_lectura:sum_40
    - memoria_peak_mb:sum_90

#### Notas:
> Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De otras historias vienen `consultas_db` y `consultas_lectura` +6 de los +15 (`7770bef`) y `memoria_peak_mb` +376 de los +386 KB (`7770bef`), contados desde el objetivo de cada métrica (`7770bef`, los bloques por área de US-05). Las etiquetas `consultas_db:sum_40`, `consultas_lectura:sum_40` y `memoria_peak_mb:sum_90` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.
>
> Costo explicado: `consultas_lectura` +2 en `5f55e1f` (el calendario descuenta los bloques que el usuario ya pidió, AC9-006). Es un costo de US-02 y no lleva ajuste.

### [AC5-007]
> **Firma Implementación:** `test_ac5_007_doble_envio_simultaneo`

1. **Setup (Precondiciones):**
    - ===================
    - Base de datos con transacciones reales, sin la transacción envolvente de cada test, para que los dos envíos se vean entre sí.
    - Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
    - Asistente en el paso 3 con el bloque de las 08:10 de la fecha pedible.
    - Un segundo cliente HTTP con la misma sesión y una barrera para que los dos envíos partan a la vez.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el paso 3 con `acepta_terminos=1` desde los dos clientes al mismo tiempo, cada uno en su propio hilo.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Ningún envío responde con error interno (`500`).
    - Existe exactamente una solicitud del usuario, con un solo bloque.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de los dos clientes HTTP.
    - Eliminar la solicitud, el usuario y el área de prueba creados en base de datos.
    - ===================
8. **Etiquetas:**
    - sin_db
    - memoria_peak_mb:sum_50

#### Notas:
> Usa hilos, igual que los casos de carga y de concurrencia agregados después (ADR-G-12); los demás simulan la simultaneidad en secuencia. Requiere PostgreSQL, porque SQLite serializa las escrituras y el choque no ocurre; con SQLite el caso se salta. Las consultas de los hilos no entran en las métricas de la fase de ejecución, que solo mide la conexión del hilo principal.
>
> La protección contra el doble envío viene del bloqueo de la cuenta que `63c714a` agregó en `guardar_solicitud_completa` para US-10: de `8d11c4c` a `50acfac` el caso fallaba de forma intermitente y desde `63c714a` pasa siempre. Si ese bloqueo se quita, la carrera vuelve y este caso es el único que la detecta, solo en PostgreSQL (ADR-G-12).
>
> Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De otras historias vienen `memoria_peak_mb` +11 de los +25 KB (`7770bef`), contados desde el objetivo de cada métrica (`7770bef`, los bloques por área de US-05). La etiqueta `memoria_peak_mb:sum_50` descuenta esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarla cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.

### [AC5-008]
> **Firma Implementación:** `test_ac5_008_carga_veinte_envios_a_la_vez`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Comunicación Audiovisual"` y 20 solicitantes (`solicitante01@uach.cl` a `solicitante20@uach.cl`) asociados a ella.
    - Un cliente HTTP del servidor simulado por solicitante, con sesión iniciada.
    - Los 12 horarios de los dos primeros días pedibles, repartidos entre los 20 solicitantes: ocho horarios los piden dos personas.
    - Cada asistente en el paso 3 con su horario, su propio motivo (`"Grabación de la clase 01"` a `"Grabación de la clase 20"`) y su propio acompañante.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar juntos los 20 pasos 3 con `acepta_terminos=1`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Los 20 envíos redirigen con `302`; ninguno falla ni responde `500`.
    - Cada solicitante tiene exactamente una solicitud registrada.
    - Cada envío redirige a la confirmación de su propia solicitud (`/solicitar/enviada/<id>/`).
    - Todas quedan con estado de validación `PENDIENTE`.
    - Cada solicitud guarda la fecha, el bloque, el motivo y el acompañante de su dueño.
    - Cada envío termina en menos de `5` segundos, contando la espera.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de los 20 clientes HTTP.
    - Eliminar las solicitudes, los usuarios y el área de prueba creados en base de datos.
    - ===================

#### Notas:
> Es el criterio de AC5-001 en la hora de mayor uso, antes del corte semanal. Que dos personas pidan el mismo horario es normal: ambas solicitudes quedan pendientes y decide el validador (AC9). AC5-007 prueba otra situación, dos envíos de la misma persona.
>
> El máximo de `5` segundos lo fija ADR-G-40; ningún criterio lo pide.
>
> Usa el servidor simulado de `src/oev/tests/servidor_simulado.py`, que imita el servidor propio (una CPU y cuatro hilos) sin conectarse a él. Requiere PostgreSQL: con SQLite el caso se salta. Sirve para encontrar errores bajo carga, no para decir cuántas personas aguanta el servidor real.

### [AC6-001]
> **Firma Implementación:** `test_ac6_001_identificacion_completa_de_las_personas`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
    - Paso 1 ya enviado con el bloque de las 08:10 de la fecha pedible.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el paso 2 con 3 personas y los acompañantes `"Camila Rojas"` (`camila.rojas@uach.cl`) y `"Pedro Soto"` (`pedro.soto@uach.cl`).
    - Enviar el paso 3 con `acepta_terminos=1`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Ambos pasos avanzan con `302`.
    - La solicitud se registra con 3 personas, a nombre del solicitante
    - y con los dos acompañantes con su nombre y correo.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar la solicitud, el usuario y el área de prueba creados en base de datos.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_20
    - consultas_lectura:sum_20
    - memoria_peak_mb:sum_30

#### Notas:
> Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De otras historias vienen `consultas_db` y `consultas_lectura` +5 de los +26 (`7770bef`) y `memoria_peak_mb` +17 de los +60 KB (`7770bef`), contados desde el objetivo de cada métrica (`7770bef`, los bloques por área de US-05). Las etiquetas `consultas_db:sum_20`, `consultas_lectura:sum_20` y `memoria_peak_mb:sum_30` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.
>
> Costo explicado: `consultas_lectura` +12 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011) y +1 en `63c714a` (el bloqueo de la cuenta al enviar, que impide que una sanción y un envío se crucen). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001.

### [AC6-002]
> **Firma Implementación:** `test_ac6_002_solicitante_como_unica_persona`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
    - Paso 1 ya enviado con el bloque de las 08:10 de la fecha pedible.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el paso 2 con 1 persona y las filas de acompañantes vacías.
    - Enviar el paso 3 con `acepta_terminos=1`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Ambos pasos avanzan con `302`.
    - La solicitud se registra con 1 persona y sin acompañantes.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar la solicitud, el usuario y el área de prueba creados en base de datos.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_20
    - consultas_lectura:sum_20
    - memoria_peak_mb:sum_30
    - memoria_final_mb:sum_20

#### Notas:
> Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De otras historias vienen `consultas_db` y `consultas_lectura` +5 de los +26 (`7770bef`), `memoria_peak_mb` +17 de los +61 KB (`7770bef`) y `memoria_final_mb` +9 de los +46 KB (`7770bef`), contados desde el objetivo de cada métrica (`7770bef`, los bloques por área de US-05). Las etiquetas `consultas_db:sum_20`, `consultas_lectura:sum_20`, `memoria_peak_mb:sum_30` y `memoria_final_mb:sum_20` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.
>
> Costo explicado: `consultas_lectura` +12 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011) y +1 en `63c714a` (el bloqueo de la cuenta al enviar, que impide que una sanción y un envío se crucen). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001.

### [AC6-003]
> **Firma Implementación:** `test_ac6_003_discrepancia_entre_cantidad_e_identificados`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
    - Paso 1 ya enviado con el bloque de las 08:10 de la fecha pedible.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el paso 2 con 3 personas y un solo acompañante (faltan).
    - Enviar el paso 2 con 1 persona y un acompañante (sobra).
    - Realizar `GET` a `/solicitar/?paso=3`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Con faltantes, retorna `200 OK` sin avanzar
    - con un error que informa que falta 1 acompañante por identificar.
    - Con un acompañante de más, retorna `200 OK` sin avanzar
    - con un error que informa que sobran acompañantes.
    - El paso 3 no es accesible: redirige con `302` a `/solicitar/?paso=2`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar el usuario y el área de prueba creados en base de datos.
    - ===================

#### Notas:
>

### [AC6-004]
> **Firma Implementación:** `test_ac6_004_datos_de_acompanante_incompletos_o_invalidos`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
    - Paso 1 ya enviado con el bloque de las 08:10 de la fecha pedible.
    - Acompañante y error esperado: sin nombre → `"Falta el nombre de esta persona."`, sin correo → `"Falta el correo de esta persona."`, correo `"camila.rojas"` → `"Introduzca una dirección de correo electrónico válida."`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el paso 2 con 2 personas y cada acompañante incompleto o inválido.
    - Realizar `GET` a `/solicitar/?paso=3`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Cada envío retorna `200 OK` sin avanzar
    - y muestra su error esperado junto a la fila del acompañante.
    - El paso 3 no es accesible: redirige con `302` a `/solicitar/?paso=2`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar el usuario y el área de prueba creados en base de datos.
    - ===================
8. **Etiquetas:**
    - memoria_peak_mb:sum_40
    - memoria_final_mb:sum_20

#### Notas:
> Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De otras historias vienen `memoria_peak_mb` +27 de los +75 KB (`e61af05` y `7770bef`) y `memoria_final_mb` +15 de los +63 KB (`e61af05`), contados desde el objetivo de cada métrica (`e61af05`, la identidad visual; `7770bef`, los bloques por área de US-05). Las etiquetas `memoria_peak_mb:sum_40` y `memoria_final_mb:sum_20` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.
>
> Costo explicado: `consultas_lectura` +12 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011) y +13 KB de memoria en `5f55e1f` (el campo de requerimientos del paso 2, AC3-001). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001. De la subida de `consultas_lectura` (+21), solo +3 es de otra historia (`7770bef`, los bloques por área de US-05): es menos del 20 % y tampoco lleva ajuste.

### [AC6-005]
> **Firma Implementación:** `test_ac6_005_acompanantes_duplicados_o_coincidentes`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Comunicación Audiovisual"` y solicitante (`solicitante@uach.cl`) asociado solo a ella, con sesión iniciada.
    - Paso 1 ya enviado con el bloque de las 08:10 de la fecha pedible.
    - Acompañantes y error esperado: el mismo correo dos veces y el mismo correo con distinta capitalización → `"Hay un correo repetido entre los acompañantes."`; el correo del solicitante con otra capitalización → `"Tu propio correo ya está incluido: eres parte de la cuenta de personas."`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el paso 2 con 3 personas y cada par de acompañantes.
    - Realizar `GET` a `/solicitar/?paso=3`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Cada envío retorna `200 OK` sin avanzar
    - y muestra su error esperado.
    - El paso 3 no es accesible: redirige con `302` a `/solicitar/?paso=2`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar el usuario y el área de prueba creados en base de datos.
    - ===================
8. **Etiquetas:**
    - memoria_peak_mb:sum_40
    - memoria_final_mb:sum_30

#### Notas:
> Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De otras historias vienen `memoria_peak_mb` +29 de los +79 KB (`e61af05` y `7770bef`) y `memoria_final_mb` +15 de los +62 KB (`e61af05`), contados desde el objetivo de cada métrica (`e61af05`, la identidad visual; `7770bef`, los bloques por área de US-05). Las etiquetas `memoria_peak_mb:sum_40` y `memoria_final_mb:sum_30` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.
>
> Costo explicado: `consultas_lectura` +12 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011) y +16 KB de pico y +13 KB de final en `5f55e1f` (el campo de requerimientos del paso 2, AC3-001). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001. De la subida de `consultas_lectura` (+21), solo +3 es de otra historia (`7770bef`, los bloques por área de US-05): es menos del 20 % y tampoco lleva ajuste.

### [AC6-006]
> **Firma Implementación:** `test_ac6_006_limite_maximo_de_personas_y_acompanantes`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
    - Paso 1 ya enviado con el bloque de las 08:10 de la fecha pedible.
    - Cinco acompañantes distintos (`persona1@uach.cl` … `persona5@uach.cl`).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el paso 2 con 6 personas y 5 acompañantes en 5 filas.
    - Enviar el paso 2 con 5 personas y 5 acompañantes en 5 filas (formulario manipulado).
    - Enviar el paso 2 con 5 personas y 4 acompañantes (el máximo).
    - Enviar el paso 3 con `acepta_terminos=1`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Con 6 personas retorna `200 OK` con el error `"Como máximo 5 personas en sala."`.
    - Con 5 filas de acompañantes retorna `200 OK` con el error `"Por favor, envíe 4 formularios como máximo."`.
    - Con 5 personas y 4 acompañantes avanza con `302`.
    - La solicitud registrada tiene 5 personas y 4 acompañantes.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar la solicitud, el usuario y el área de prueba creados en base de datos.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_20
    - consultas_lectura:sum_20
    - memoria_peak_mb:sum_40
    - memoria_final_mb:sum_30

#### Notas:
> Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De otras historias vienen `consultas_db` y `consultas_lectura` +7 de los +40 (`7770bef`), `memoria_peak_mb` +36 de los +103 KB (`e61af05` y `7770bef`) y `memoria_final_mb` +22 de los +82 KB (`e61af05` y `7770bef`), contados desde el objetivo de cada métrica (`7770bef`, los bloques por área de US-05; `e61af05`, la identidad visual). Las etiquetas `consultas_db:sum_20`, `consultas_lectura:sum_20`, `memoria_peak_mb:sum_40` y `memoria_final_mb:sum_30` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.
>
> Costo explicado: `consultas_lectura` +20 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011) y +1 en `63c714a` (el bloqueo de la cuenta al enviar, que impide que una sanción y un envío se crucen). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001.

### [AC6-007]
> **Firma Implementación:** `test_ac6_007_identificacion_disponible_para_el_validador`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Comunicación Audiovisual"` y solicitante `"Ana Pérez"` asociado solo a ella, con sesión iniciada.
    - Asistente en el paso 3 con 3 personas y los acompañantes `"Camila Rojas"` y `"Pedro Soto"`.
    - Validador (`validador@uach.cl`) con sesión iniciada en otro cliente HTTP.
    - Paso 3 enviado por el solicitante con `acepta_terminos=1`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Con el validador, realizar `GET` a `/validador/` y leer los datos del panel.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El validador ve al encargado `"Ana Pérez"`,
    - la cantidad de personas `3`
    - y a los acompañantes `"Camila Rojas"` y `"Pedro Soto"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de ambos clientes HTTP.
    - Eliminar la solicitud, los usuarios y el área de prueba creados en base de datos.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_90
    - consultas_lectura:sum_90
    - memoria_peak_mb:sum_90

#### Notas:
> El envío va en el Setup porque el criterio es lo que ve la otra pantalla: la Ejecución mide solo esa consulta, y el registro de la solicitud lo miden AC5-001 y AC10-003.
>
> Ajuste de salud: La Ejecución mide el panel del validador (US-07), así que toda su subida es de otras historias. De otras historias vienen `consultas_db` y `consultas_lectura` +1 de los +1 (`7770bef`) y `memoria_peak_mb` +84 de los +94 KB (`7770bef` y `0190b2b`), contados desde el objetivo de cada métrica (`7770bef`, los bloques por área de US-05; `0190b2b`, la revisión de la interfaz). Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90` y `memoria_peak_mb:sum_90` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.
>
> La otra pantalla es el panel del validador (US-07): un cambio de ese panel cambia también las métricas de este caso. Si baja su salud sin cambios de US-02, corresponde un ajuste `sum` sobre la métrica afectada, con su motivo aquí.

### [AC6-008]
> **Firma Implementación:** `test_ac6_008_robustez_ante_caracteres_maliciosos`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
    - Validador (`validador@uach.cl`) con sesión iniciada en otro cliente HTTP.
    - Cargas maliciosas: nombre `"<script>alert('x')</script>"` y motivo `"<img src=x onerror=alert(1)>"`.
    - Paso 1 y paso 2 enviados con esas cargas, 2 personas y el correo `camila.rojas@uach.cl`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/solicitar/?paso=3`.
    - Enviar el paso 3 con `acepta_terminos=1` y leer la confirmación.
    - Con el validador, realizar `GET` a `/validador/`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Ninguna página contiene las cargas sin escapar.
    - El resumen y la confirmación muestran las cargas escapadas como texto.
    - Los datos se guardan tal como se escribieron.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de ambos clientes HTTP.
    - Eliminar la solicitud, los usuarios y el área de prueba creados en base de datos.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_20
    - consultas_lectura:sum_20
    - memoria_peak_mb:sum_60

#### Notas:
> El panel del validador es uno de los tres lugares que nombra el caso, así que su costo se mide con él.
>
> Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De otras historias vienen `consultas_db` y `consultas_lectura` +6 de los +29 (`7770bef`) y `memoria_peak_mb` +89 de los +144 KB (`7770bef`), contados desde el objetivo de cada métrica (`7770bef`, los bloques por área de US-05). Las etiquetas `consultas_db:sum_20`, `consultas_lectura:sum_20` y `memoria_peak_mb:sum_60` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.
>
> Costo explicado: `consultas_lectura` +12 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011) y +1 en `63c714a` (el bloqueo de la cuenta al enviar, que impide que una sanción y un envío se crucen). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001.

### [AC7-001]
> **Firma Implementación:** `test_ac7_001_vista_mensual_por_defecto`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
    - Primera fecha pedible (`fecha_minima`).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/solicitar/` y parsear el calendario.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna `200 OK`.
    - El encabezado del calendario muestra `"<Mes> <año>"` de la primera fecha pedible.
    - La grilla contiene todos los días hábiles de ese mes y ningún día de otro mes.
    - La primera fecha pedible es seleccionable.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar el usuario y el área de prueba creados en base de datos.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_30
    - consultas_lectura:sum_30
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_80

#### Notas:
> Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De otras historias vienen `consultas_db` y `consultas_lectura` +1 de los +4 (`7770bef`), `memoria_peak_mb` +101 de los +117 KB (`7770bef`) y `memoria_final_mb` +37 de los +49 KB (`7770bef` y `e61af05`), contados desde el objetivo de cada métrica (`7770bef`, los bloques por área de US-05; `e61af05`, la identidad visual). Las etiquetas `consultas_db:sum_30`, `consultas_lectura:sum_30`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_80` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.
>
> Costo explicado: `consultas_lectura` +1 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011) y +1 en `5f55e1f` (el calendario descuenta los bloques que el usuario ya pidió, AC9-006). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001.

### [AC7-002]
> **Firma Implementación:** `test_ac7_002_calendario_restringido_a_dias_habiles`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
    - Primera fecha pedible.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` al calendario del mes de la primera fecha pedible y al del mes siguiente.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Ninguna celda de sábado o domingo es seleccionable.
    - Validar con las reglas del modelo un bloque de sábado (10:00 - 11:30):
    - el modelo lo rechaza porque el día no admite ese valor.
    - Los encabezados de columna son exactamente `"Lun"`, `"Mar"`, `"Mié"`, `"Jue"` y `"Vie"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar el usuario y el área de prueba creados en base de datos.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Baja
7. **Observación QA (Comentario):**
    - Defecto real desde `dc057b4` hasta hoy (`ca92549`): el calendario dibuja 7 columnas, con los encabezados `Sáb` y `Dom`, aunque AC7 pide un calendario de lunes a viernes. Ninguna celda de fin de semana es seleccionable y el modelo rechaza un bloque de sábado.
    - Causa: `AgendaCalendar` (`src/solicitudes/calendar.py`, línea 10) hereda de `calendar.HTMLCalendar` y dibuja la semana completa (`['Lun', 'Mar', 'Mié', 'Jue', 'Vie', 'Sáb', 'Dom']`).
    - Corrección: dibujar solo las columnas de lunes a viernes en `AgendaCalendar` (encabezados y celdas).
    - Impacto: solo de presentación; el fin de semana ya no se puede elegir. Si el equipo decide que lunes a viernes es un requisito visual del cliente (ADR-02-06), sube a Media.

#### Notas:
> Los encabezados se comprueban al final para que, si fallan, el resultado muestre antes si el fin de semana se puede elegir. El caso usa el mes de la primera fecha pedible y el siguiente, sea cual sea el día en que corre.
>
> Vigilar en producción (ADR-G-38): la aplicación todavía no cumple este caso. CI lo omite para no frenar la publicación; en local y en las mediciones se ejecuta y falla.

### [AC7-004]
> **Firma Implementación:** `test_ac7_004_navegacion_entre_meses_dentro_de_limites`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella,
    - con sesión iniciada en un cliente HTTP que devuelve los errores internos como respuesta.
    - Límites de reserva: primera fecha pedible (`minima`) y último día pedible (`maxima`).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` al paso 1 con el mes siguiente al de la primera fecha pedible.
    - Realizar `GET` con el mes anterior al de la primera fecha pedible y con el posterior al del máximo.
    - Realizar `GET` con parámetros inválidos: `month=13`, `month=0`, `month=abc` y `year=abc`.
    - Realizar `GET` al calendario en el mes de la primera fecha pedible y en el del máximo.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El mes siguiente se muestra en vista mensual (`"<Mes> <año>"`).
    - Un mes anterior al período muestra el mes de la primera fecha pedible.
    - Un mes posterior al máximo muestra el mes del máximo.
    - Ningún parámetro inválido provoca un error interno: todos responden `200 OK` con el calendario.
    - En el mes de la primera fecha pedible, `"Anterior"` está deshabilitado (`aria-disabled="true"`)
    - y `"Siguiente"` es un enlace con `aria-label="Ir al mes siguiente"`.
    - En el mes del máximo, `"Siguiente"` está deshabilitado.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar el usuario y el área de prueba creados en base de datos.
    - ===================

#### Notas:
> Los meses se calculan desde los límites de reserva del día en que corre, así que el caso no depende de la fecha. Si varios parámetros inválidos fallan, el mensaje los nombra a todos.

### [AC7-005]
> **Firma Implementación:** `test_ac7_005_bloques_del_dia_y_su_estado`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
    - El solicitante ya tiene una solicitud pendiente para el bloque de las 08:10 de la fecha pedible.
    - Otro solicitante tiene aceptada una reserva del bloque de las 09:40.
    - La Oficina bloqueó por mantención el bloque de las 11:10.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/solicitar/bloques/?fecha=<fecha>&paso=1` y parsear las tarjetas de bloques.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Se listan exactamente los bloques `"08:10 - 09:40"`, `"14:10 - 15:40"`, `"15:40 - 17:10"` y `"17:10 - 18:40"`.
    - El conteo dice `"4 bloques encontrados"`.
    - El bloque propio de las 08:10 no se puede elegir (casilla `disabled`) y dice `"Respuesta pendiente"`.
    - Los demás se pueden elegir y dicen `"Disponible"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar el bloqueo, las solicitudes, los usuarios y el área de prueba creados en base de datos.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_50
    - consultas_lectura:sum_50
    - memoria_peak_mb:sum_90

#### Notas:
> Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De otras historias vienen `consultas_db` y `consultas_lectura` +1 de los +2 (`7770bef`) y `memoria_peak_mb` +78 de los +83 KB (`7770bef`), contados desde el objetivo de cada métrica (`7770bef`, los bloques por área de US-05). Las etiquetas `consultas_db:sum_50`, `consultas_lectura:sum_50` y `memoria_peak_mb:sum_90` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.

### [AC7-006]
> **Firma Implementación:** `test_ac7_006_semantica_y_accesibilidad_del_calendario`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/solicitar/` y parsear su HTML.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El calendario es una región con `aria-label="Calendario del mes"`
    - que contiene una tabla con encabezados de columna (`<th>`) para los días,
    - uno por cada columna de las semanas: cada fila tiene tantas celdas como encabezados.
    - El mes mostrado es un encabezado (`<h2 class="mes-actual">`).
    - Los controles de mes y año tienen `<label>` vinculado: `"Seleccionar mes"` y `"Seleccionar año"`.
    - Cada día seleccionable tiene su fecha (`data-date`) y un enlace enfocable con el número del día.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar el usuario y el área de prueba creados en base de datos.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_30
    - consultas_lectura:sum_30
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_60

#### Notas:
> Comprueba la estructura que entrega el servidor; el uso con teclado y lector de pantalla queda fuera de pytest (ADR-G-13).
>
> Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De otras historias vienen `consultas_db` y `consultas_lectura` +1 de los +4 (`7770bef`), `memoria_peak_mb` +102 de los +117 KB (`7770bef`) y `memoria_final_mb` +26 de los +42 KB (`7770bef`), contados desde el objetivo de cada métrica (`7770bef`, los bloques por área de US-05). Las etiquetas `consultas_db:sum_30`, `consultas_lectura:sum_30`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_60` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.
>
> Costo explicado: `consultas_lectura` +1 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011) y +1 en `5f55e1f` (el calendario descuenta los bloques que el usuario ya pidió, AC9-006). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001.

### [AC8-001]
> **Firma Implementación:** `test_ac8_001_mismo_horario_en_rango_valido`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Solicitar el bloque de las 08:10 en un rango de lunes a viernes de la primera semana pedible.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Se registran 5 solicitudes, una por cada día del rango, con el bloque de las 08:10.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las solicitudes, el usuario y el área de prueba creados en base de datos.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: el asistente no permite solicitar un mismo horario en un rango de fechas. El rango no cruza fines de semana ni cambios de mes: eso lo prueba AC8-006.

### [AC8-002]
> **Firma Implementación:** `test_ac8_002_rango_invertido`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Solicitar el bloque de las 08:10 en un rango cuya fecha de término es anterior a la de inicio.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El rango se rechaza con un error claro y no se registra ninguna solicitud.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar el usuario y el área de prueba creados en base de datos.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: el asistente no permite solicitar un mismo horario en un rango de fechas.

### [AC8-003]
> **Firma Implementación:** `test_ac8_003_rango_fuera_del_periodo`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Solicitar rangos que comienzan antes de la primera fecha pedible o terminan después del máximo.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Cada rango se rechaza con un error claro y no se registra ninguna solicitud.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar el usuario y el área de prueba creados en base de datos.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: el asistente no permite solicitar un mismo horario en un rango de fechas. Al implementarlo, los bordes se toman de los límites de reserva del día en que corre (como AC7-004), no de fechas fijas.

### [AC8-004]
> **Firma Implementación:** `test_ac8_004_rango_con_fechas_no_disponibles`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
    - En el rango, una fecha con el bloque de las 08:10 aceptado para otra persona, otra con la sala bloqueada y otra sin ese bloque en su jornada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Solicitar el bloque de las 08:10 en ese rango.
    - Confirmar el registro de las fechas libres.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Antes de confirmar, el sistema muestra las fechas libres y las tres que no se pueden pedir, cada una con su motivo, y no registra ninguna solicitud.
    - Al confirmar, se registra una solicitud por cada fecha libre y ninguna para las otras tres.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las solicitudes, el usuario y el área de prueba creados en base de datos.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: el asistente no permite solicitar un mismo horario en un rango de fechas. Al implementarlo, cada motivo (reservado, bloqueado, fuera de jornada) lleva su propia aserción con mensaje, para saber cuál falla.

### [AC8-005]
> **Firma Implementación:** `test_ac8_005_rango_de_un_solo_dia`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Solicitar el bloque de las 08:10 en un rango cuyo inicio y término son la primera fecha pedible.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Se registra una sola solicitud, igual a una solicitud simple de esa fecha.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar la solicitud, el usuario y el área de prueba creados en base de datos.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: el asistente no permite solicitar un mismo horario en un rango de fechas.

### [AC8-006]
> **Firma Implementación:** `test_ac8_006_rango_de_varias_semanas_o_meses`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Solicitar el bloque de las 08:10 en un rango que cruza fines de semana y un cambio de mes.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Se registran solo las fechas hábiles del rango, sin sábados, domingos ni fechas repetidas.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las solicitudes, el usuario y el área de prueba creados en base de datos.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: el asistente no permite solicitar un mismo horario en un rango de fechas. Al implementarlo, el rango empieza en el último lunes pedible de un mes, para que cruce el cambio de mes sea cual sea el día en que corre.

### [AC8-007]
> **Firma Implementación:** `test_ac8_007_atomicidad_y_no_duplicidad_del_rango`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Solicitar un rango mientras falla el registro de una de sus fechas, y luego reenviar el rango dos veces.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El fallo no deja solicitudes parciales y el reenvío no duplica las solicitudes del rango.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las solicitudes, el usuario y el área de prueba creados en base de datos.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: el asistente no permite solicitar un mismo horario en un rango de fechas.

### [AC8-008]
> **Firma Implementación:** `test_ac8_008_datos_comunes_a_todo_el_rango`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Solicitar un rango con motivo, requerimientos, 2 personas y un acompañante.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Todas las solicitudes del rango tienen la misma área, motivo, requerimientos, personas y acompañante.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las solicitudes, el usuario y el área de prueba creados en base de datos.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: el asistente no permite solicitar un mismo horario en un rango de fechas.

### [AC9-001]
> **Firma Implementación:** `test_ac9_001_dia_con_bloques_disponibles_seleccionable`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
    - Primera fecha pedible, con su jornada completa libre.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` al calendario del mes de la fecha y leer su celda.
    - Realizar `GET` a la consulta de bloques que indica el enlace de la celda (`hx-get`).
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La celda es seleccionable y destacada (clases `dia-seleccionable` y `available`).
    - Su enlace consulta `/solicitar/bloques/?fecha=<fecha>&paso=1`.
    - La consulta lista los seis bloques de la jornada.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar el usuario y el área de prueba creados en base de datos.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_40
    - consultas_lectura:sum_40
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_70

#### Notas:
> Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De otras historias vienen `consultas_db` y `consultas_lectura` +2 de los +5 (`7770bef`), `memoria_peak_mb` +171 de los +182 KB (`7770bef`) y `memoria_final_mb` +23 de los +33 KB (`7770bef`), contados desde el objetivo de cada métrica (`7770bef`, los bloques por área de US-05). Las etiquetas `consultas_db:sum_40`, `consultas_lectura:sum_40`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_70` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.
>
> Costo explicado: `consultas_lectura` +1 en `5f55e1f` (el calendario descuenta los bloques que el usuario ya pidió, AC9-006). Es un costo de US-02 y no lleva ajuste.

### [AC9-002]
> **Firma Implementación:** `test_ac9_002_dia_sin_jornada_configurada`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
    - Los martes quedan sin jornada (bloques de plantilla del martes desactivados).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` al calendario del mes del primer martes pedible y al del mes del lunes anterior.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Ningún martes del mes es seleccionable.
    - El primer martes pedible no es seleccionable, y el lunes anterior sí lo es.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Reactivar los bloques del martes.
    - Eliminar el usuario y el área de prueba creados en base de datos.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_30
    - consultas_lectura:sum_30
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_70

#### Notas:
> Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De otras historias vienen `consultas_db` y `consultas_lectura` +2 de los +8 (`7770bef`), `memoria_peak_mb` +164 de los +188 KB (`7770bef` y `e61af05`) y `memoria_final_mb` +36 de los +55 KB (`7770bef` y `e61af05`), contados desde el objetivo de cada métrica (`7770bef`, los bloques por área de US-05; `e61af05`, la identidad visual). Las etiquetas `consultas_db:sum_30`, `consultas_lectura:sum_30`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_70` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.
>
> Costo explicado: `consultas_lectura` +2 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011) y +2 en `5f55e1f` (el calendario descuenta los bloques que el usuario ya pidió, AC9-006). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001.

### [AC9-003]
> **Firma Implementación:** `test_ac9_003_dia_con_todos_sus_bloques_reservados`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
    - Otro solicitante tiene aceptados los seis bloques del miércoles de la primera semana pedible
    - y tiene solo pendientes los seis bloques del jueves.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` al calendario del mes de cada uno de esos días.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El miércoles, con todo reservado, no es seleccionable.
    - El jueves, con solo solicitudes pendientes de otro, sigue seleccionable.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las solicitudes, los usuarios y el área de prueba creados en base de datos.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_30
    - consultas_lectura:sum_30
    - memoria_peak_mb:sum_90

#### Notas:
> Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De otras historias vienen `consultas_db` y `consultas_lectura` +2 de los +8 (`7770bef`) y `memoria_peak_mb` +174 de los +184 KB (`7770bef` y `e61af05`), contados desde el objetivo de cada métrica (`7770bef`, los bloques por área de US-05; `e61af05`, la identidad visual). Las etiquetas `consultas_db:sum_30`, `consultas_lectura:sum_30` y `memoria_peak_mb:sum_90` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.
>
> Costo explicado: `consultas_lectura` +2 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011) y +2 en `5f55e1f` (el calendario descuenta los bloques que el usuario ya pidió, AC9-006). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001.

### [AC9-004]
> **Firma Implementación:** `test_ac9_004_dia_bloqueado_por_la_oficina`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
    - El martes de la primera semana pedible está bloqueado completo por feriado.
    - El miércoles solo tiene bloqueado por mantención el bloque de las 08:10.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` al calendario del mes de cada uno de esos días.
    - Consultar los bloques del miércoles.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El martes bloqueado completo no es seleccionable.
    - El miércoles con bloqueo parcial sigue seleccionable
    - y ofrece sus bloques sin el de las 08:10.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar los bloqueos, el usuario y el área de prueba creados en base de datos.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_30
    - consultas_lectura:sum_30
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_50

#### Notas:
> Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De otras historias vienen `consultas_db` y `consultas_lectura` +3 de los +11 (`7770bef`), `memoria_peak_mb` +271 de los +313 KB (`7770bef` y `e61af05`) y `memoria_final_mb` +40 de los +83 KB (`7770bef` y `e61af05`), contados desde el objetivo de cada métrica (`7770bef`, los bloques por área de US-05; `e61af05`, la identidad visual). Las etiquetas `consultas_db:sum_30`, `consultas_lectura:sum_30`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_50` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.
>
> Costo explicado: `consultas_lectura` +3 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011) y +2 en `5f55e1f` (el calendario descuenta los bloques que el usuario ya pidió, AC9-006). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001.

### [AC9-005]
> **Firma Implementación:** `test_ac9_005_dias_fuera_del_periodo_permitido`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
    - Parámetros con el corte semanal el domingo a las 23:59 (aún no pasado), guardando los originales.
    - Primera fecha pedible antes del corte (`antes_del_corte`) y último día pedible (`maxima`).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` al calendario del mes de la primera fecha pedible y del mes del máximo.
    - Mover el corte semanal al lunes a las 00:00 (ya pasado) y repetir la consulta del primer mes y la del mes del lunes siguiente.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Antes del corte, la primera fecha pedible es seleccionable
    - y el lunes de la semana anterior no lo es.
    - Pasado el corte, esa misma fecha deja de ser seleccionable y lo es la del lunes siguiente.
    - Ninguna fecha posterior al máximo de anticipación es seleccionable.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Restaurar el corte semanal original de los parámetros.
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar el usuario y el área de prueba creados en base de datos.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_30
    - consultas_lectura:sum_30
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_80

#### Notas:
> El corte semanal se fuerza con `Parametros` (`pedir_dia`/`pedir_hora`): domingo 23:59 nunca está pasado y lunes 00:00 siempre lo está. Los parámetros originales se restauran en el teardown. El corte semanal se cambia en Ejecución porque el caso compara el mismo calendario antes y después del corte; suma una escritura constante. Las fechas salen de `primera_fecha_pedible()`, así que el caso no depende del día en que corre, salvo el domingo entre las 23:59 y las 24:00, cuando el corte "aún no pasado" ya pasó.
>
> Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De otras historias vienen `consultas_db` y `consultas_lectura` +4 de los +16 (`7770bef`), `memoria_peak_mb` +376 de los +396 KB (`7770bef`, `e61af05` y `0190b2b`) y `memoria_final_mb` +61 de los +73 KB (`7770bef`, `e61af05` y `0190b2b`), contados desde el objetivo de cada métrica (`7770bef`, los bloques por área de US-05; `e61af05`, la identidad visual; `0190b2b`, la revisión de la interfaz). Las etiquetas `consultas_db:sum_30`, `consultas_lectura:sum_30`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_80` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.
>
> Costo explicado: `consultas_lectura` +4 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011) y +4 en `5f55e1f` (el calendario descuenta los bloques que el usuario ya pidió, AC9-006). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001.

### [AC9-006]
> **Firma Implementación:** `test_ac9_006_dia_con_bloques_libres_ya_pedidos_por_el_usuario`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
    - El solicitante ya tiene pendientes los seis bloques de la primera fecha pedible.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` al calendario del mes de la fecha y leer su celda.
    - Consultar los bloques de esa fecha.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Todos los bloques del día aparecen sin poder elegirse (casillas `disabled`).
    - La celda del día no es seleccionable.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar la solicitud, el usuario y el área de prueba creados en base de datos.
    - ===================

#### Notas:
>

### [AC9-007]
> **Firma Implementación:** `test_ac9_007_cambios_de_jornada_reflejados`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
    - Bloques de plantilla del miércoles desactivados.
    - Bloque agregado solo para el miércoles de la primera semana pedible (10:00 - 11:30).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` al calendario del mes de ese miércoles y al del miércoles siguiente.
    - Consultar los bloques del primer miércoles.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El miércoles con su bloque agregado es seleccionable
    - y ofrece solo el bloque `"10:00 - 11:30"`.
    - El miércoles siguiente, con la plantilla desactivada y sin bloque agregado, no es seleccionable.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar el bloque agregado y reactivar los del miércoles.
    - Eliminar el usuario y el área de prueba creados en base de datos.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_50
    - consultas_lectura:sum_50
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_70

#### Notas:
> Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De otras historias vienen `consultas_db` y `consultas_lectura` +6 de los +11 (`7770bef`), `memoria_peak_mb` +211 de los +223 KB (`7770bef`) y `memoria_final_mb` +27 de los +37 KB (`7770bef`), contados desde el objetivo de cada métrica (`7770bef`, los bloques por área de US-05). Las etiquetas `consultas_db:sum_50`, `consultas_lectura:sum_50`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_70` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.
>
> Costo explicado: `consultas_lectura` +3 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011) y +2 en `5f55e1f` (el calendario descuenta los bloques que el usuario ya pidió, AC9-006). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001.

### [AC9-008]
> **Firma Implementación:** `test_ac9_008_rechazo_en_servidor_de_fechas_no_seleccionables`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
    - Los martes quedan sin jornada (bloques de plantilla del martes desactivados).
    - Fechas manipuladas y error esperado al enviarlas con el bloque de las 08:10 del lunes: sábado → bloques no disponibles; fecha pasada y posterior al máximo → `"La fecha seleccionada no está dentro del período permitido."`; martes sin jornada → bloques no disponibles; `"2026-13-45"` → `"Por favor, selecciona un día disponible en el calendario."`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Consultar `/solicitar/bloques/?fecha=<fecha>&paso=1` con cada fecha manipulada.
    - Enviar el paso 1 con cada fecha manipulada y el bloque de las 08:10 del lunes.
    - Realizar `GET` a `/solicitar/?paso=2`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Cada consulta no ofrece bloques y dice `"No hay bloques disponibles para esta fecha."`.
    - Cada envío retorna `200 OK` con su error esperado.
    - El paso 2 no es accesible: redirige con `302` a `/solicitar/?paso=1`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Reactivar los bloques del martes.
    - Eliminar el usuario y el área de prueba creados en base de datos.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_20
    - consultas_lectura:sum_20
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_60

#### Notas:
> Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De otras historias vienen `consultas_db` y `consultas_lectura` +11 de los +48 (`7770bef`), `memoria_peak_mb` +699 de los +753 KB (`7770bef` y `e61af05`) y `memoria_final_mb` +55 de los +95 KB (`7770bef` y `e61af05`), contados desde el objetivo de cada métrica (`7770bef`, los bloques por área de US-05; `e61af05`, la identidad visual). El tiempo que suma `7770bef` (+26 ms) queda sin ajuste. Las etiquetas `consultas_db:sum_20`, `consultas_lectura:sum_20`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_60` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.
>
> Costo explicado: `consultas_lectura` +15 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011) y +5 en `5f55e1f` (el calendario descuenta los bloques que el usuario ya pidió, AC9-006). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001.

### [AC9-009]
> **Firma Implementación:** `test_ac9_009_carga_calendario_con_muchas_solicitudes`

1. **Setup (Precondiciones):**
    - ===================
    - Reloj fijado en el lunes 2027-03-01 a las 10:00.
    - Área activa `"Comunicación Audiovisual"` y 16 solicitantes (`solicitante01@uach.cl` a `solicitante16@uach.cl`) asociados a ella.
    - Cada solicitante ya tiene pendientes los seis bloques de un día propio, uno por solicitud: 96 solicitudes entre el lunes 2027-04-05 y el lunes 2027-04-26.
    - Otro solicitante tiene aceptados los seis bloques del martes 2027-04-27, uno por solicitud.
    - Un cliente HTTP del servidor simulado por cada uno de los 16 solicitantes, con sesión iniciada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar juntos los 16 `GET` al calendario de abril de 2027 (`/solicitar/?year=2027&month=4`).
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Los 16 calendarios retornan `200 OK`; ninguno falla ni responde `500`.
    - En el calendario de cada solicitante, el día cuyos bloques ya pidió él no es seleccionable.
    - Los 15 días pedidos por los demás, con solo solicitudes pendientes, sí son seleccionables.
    - El martes 2027-04-27, con todo reservado, no es seleccionable para nadie.
    - Cada calendario llega en menos de `5` segundos, contando la espera.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de los 16 clientes HTTP.
    - Restaurar el reloj.
    - Eliminar las solicitudes, los usuarios y el área de prueba creados en base de datos.
    - ===================

#### Notas:
> Une AC9-003 y AC9-006 bajo carga. Los 16 miran el mismo mes y a cada uno le corresponde un calendario distinto: si el sistema entregara a uno la respuesta de otro, el día no seleccionable sería el equivocado. El reloj está fijo para que todos los días caigan en el mismo mes.
>
> El máximo de `5` segundos lo fija ADR-G-40; ningún criterio lo pide.
>
> Usa el servidor simulado de `src/oev/tests/servidor_simulado.py`, que imita el servidor propio (una CPU y cuatro hilos) sin conectarse a él. Requiere PostgreSQL: con SQLite el caso se salta. Sirve para encontrar errores bajo carga, no para decir cuántas personas aguanta el servidor real.

### [AC10-001]
> **Firma Implementación:** `test_ac10_001_visualizacion_de_los_terminos`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
    - Asistente en el paso 3 con el bloque de las 08:10 de la fecha pedible.
    - Términos vigentes configurados por la administración.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/solicitar/?paso=3` y parsear su HTML.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La región `"Términos y condiciones"` muestra el texto completo de los términos vigentes.
    - La casilla `acepta_terminos` está vinculada a su `<label>`
    - y está desmarcada.
    - El botón `"Confirmar y enviar solicitud"` queda deshabilitado mientras no se acepte (`:disabled="!acepta"`, `acepta: false`).
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar el usuario y el área de prueba creados en base de datos.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Baja
7. **Observación QA (Comentario):**
    - Defecto real desde `758fc2d` hasta hoy (`ca92549`): cada petición del asistente lee la fila de `Parametros` de 2 a 8 veces con la misma consulta. El GET del paso 3 hace 18 consultas y 5 son esa lectura; el envío del paso 3 la hace 7 veces de 43. En `5f55e1f` esas peticiones la leían 1 y 2 veces.
    - Causa: `Parametros.cargar()` (`src/configuracion/models.py`, línea 113) consulta la base en cada llamada. `obtener_limites_reserva` (`src/solicitudes/wizard.py`, línea 9) lee `meses_anticipacion` desde `758fc2d` y ya leía `Parametros` dentro de `primera_fecha_pedible` (`src/agenda/models.py`, línea 413); la llaman `construir_calendario_contexto`, el formulario del paso 1 y `motivo_horario_invalido`. `marcas` (`src/solicitudes/services.py`, línea 217) y los términos (`src/solicitudes/views.py`, línea 573) la leen otra vez. Desde `06f7858` la lee también `por_confirmar` (`src/solicitudes/models.py`, línea 48), por la franja de reservas por confirmar.
    - Corrección: leer `Parametros` una vez por petición y pasarlo: que `obtener_limites_reserva` y `primera_fecha_pedible` acepten los parámetros ya leídos, y que la vista los entregue a `motivo_horario_invalido`, a `marcas` y a la plantilla. Ahorra de 1 a 7 consultas por petición.
    - Impacto: solo de rendimiento; sube las consultas de 46 tests de US-02 (hasta +21 en AC3-008) y no cambia lo que se acepta o se rechaza. La parte necesaria de `758fc2d` (leer `meses_anticipacion` y contar los bloques del mes en `marcas`) se mantiene.

#### Notas:
> Costo explicado: `consultas_lectura` +4 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001. De la subida de `consultas_lectura` (+9), solo +1 es de otra historia (`7770bef`, los bloques por área de US-05): es menos del 20 % y tampoco lleva ajuste. Otras +4 vienen de `758fc2d`: son las lecturas repetidas de `Parametros` que describe la Observación QA de AC10-001.

### [AC10-002]
> **Firma Implementación:** `test_ac10_002_envio_sin_aceptar_los_terminos`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
    - Asistente en el paso 3 con el bloque de las 08:10 de la fecha pedible.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el paso 3 sin el campo `acepta_terminos`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna `200 OK` con el título `"Paso 3: Revisión y confirmación"`
    - y el error `"Tienes que aceptar los términos y condiciones para enviar la solicitud."`.
    - No se registra ninguna solicitud del usuario.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar el usuario y el área de prueba creados en base de datos.
    - ===================

#### Notas:
> Costo explicado: `consultas_lectura` +4 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001. De la subida de `consultas_lectura` (+9), solo +1 es de otra historia (`7770bef`, los bloques por área de US-05): es menos del 20 % y tampoco lleva ajuste. Otras +4 vienen de `758fc2d`: son las lecturas repetidas de `Parametros` que describe la Observación QA de AC10-001.

### [AC10-003]
> **Firma Implementación:** `test_ac10_003_envio_con_los_terminos_aceptados`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
    - Asistente en el paso 3 con el bloque de las 08:10 de la fecha pedible.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el paso 3 con `acepta_terminos=1` (el valor de la casilla).
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Se registra exactamente una solicitud del usuario
    - y la respuesta redirige con `302` a `/solicitar/enviada/<id>/`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar la solicitud, el usuario y el área de prueba creados en base de datos.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_20
    - consultas_lectura:sum_20
    - memoria_peak_mb:sum_30

#### Notas:
> Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De otras historias vienen `consultas_db` y `consultas_lectura` +4 de los +19 (`7770bef`) y `memoria_peak_mb` +11 de los +39 KB (`7770bef`), contados desde el objetivo de cada métrica (`7770bef`, los bloques por área de US-05). Las etiquetas `consultas_db:sum_20`, `consultas_lectura:sum_20` y `memoria_peak_mb:sum_30` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.
>
> Costo explicado: `consultas_lectura` +8 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011) y +1 en `63c714a` (el bloqueo de la cuenta al enviar, que impide que una sanción y un envío se crucen). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001.

### [AC10-004]
> **Firma Implementación:** `test_ac10_004_interpretacion_estricta_de_la_aceptacion`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella.
    - Valores manipulados de la casilla, cada uno con un bloque distinto de la fecha pedible: `""` (08:10), `"0"` (09:40) y `"false"` (11:10).
    - Por cada valor, un cliente HTTP con la sesión del solicitante y el asistente en el paso 3 con el bloque del caso.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Con el cliente de cada valor, enviar el paso 3 con `acepta_terminos=<valor>`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Ningún valor redirige a la confirmación
    - y todos muestran `"Tienes que aceptar los términos y condiciones para enviar la solicitud."`.
    - No se registra ninguna solicitud del usuario.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de los clientes HTTP.
    - Eliminar las solicitudes, el usuario y el área de prueba creados en base de datos.
    - ===================

#### Notas:
> Cada valor usa su propio cliente, preparado en el Setup, para que la Ejecución mida solo los tres envíos y un valor aceptado por error no cambie el asistente de los otros.

### [AC10-005]
> **Firma Implementación:** `test_ac10_005_terminos_actualizados_por_administracion`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
    - Asistente en el paso 3 con el bloque de las 08:10 de la fecha pedible.
    - Términos originales guardados para restaurarlos.
    - La administración cambia los términos a `"Términos de prueba, versión 2: la sala se entrega ordenada."`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/solicitar/?paso=3`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La región de términos muestra exactamente el texto nuevo.
    - El texto anterior ya no aparece.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Restaurar los términos originales.
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar el usuario y el área de prueba creados en base de datos.
    - ===================

#### Notas:
> El cambio de los términos se guarda directo en `Parametros`, no por la pantalla de US-04 AC5, y va en el Setup para que la Ejecución mida solo el paso 3.
>
> Costo explicado: `consultas_lectura` +4 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001. De la subida de `consultas_lectura` (+9), solo +1 es de otra historia (`7770bef`, los bloques por área de US-05): es menos del 20 % y tampoco lleva ajuste. Otras +4 vienen de `758fc2d`: son las lecturas repetidas de `Parametros` que describe la Observación QA de AC10-001.

### [AC10-007]
> **Firma Implementación:** `test_ac10_007_evidencia_de_la_aceptacion`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
    - Asistente en el paso 3 con el bloque de las 08:10 de la fecha pedible.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el paso 3 con `acepta_terminos=1`, aceptando los términos vigentes.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La solicitud registrada guarda que el solicitante aceptó los términos, cuándo y qué versión.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las solicitudes, el usuario y el área de prueba creados en base de datos.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: la solicitud no guarda la evidencia de la aceptación de los términos (ADR-G-08). Que un valor manipulado como `"false"` no cuente como aceptación lo prueba AC10-004.
