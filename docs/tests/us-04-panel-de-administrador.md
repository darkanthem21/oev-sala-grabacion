# Documentación de Pruebas: US-04: Panel de administrador

## Historia de Usuario
> **Como** administrador,
<br>
> **Quiero** gestionar desde el panel los parametros con los que opera el sistema,
<br>
> **Para** ajustar las reglas de reserva y uso de la sala.

---

**Ruta Implementación:** `src/configuracion/tests/test_panel_de_administrador.py`

## Criterios de Aceptación
- **AC1: Parámetros mínimos configurables:** El panel debe permitir configurar, como mínimo: los bloques horarios en que se divide la jornada (día, hora de inicio y hora de término), la anticipación mínima para solicitar y el plazo de confirmación previa.
  - **[001]:** Configuración de un bloque de la jornada (confirmar que el administrador puede agregar un bloque indicando día, hora de inicio y hora de término, y que pasa a ofrecerse al solicitar)
  - **[002]:** Cambio de horario y retiro de un bloque (verificar que se puede cambiar el horario de un bloque o quitarlo de la jornada y que el calendario de solicitud lo refleja)
  - **[003]:** Bloque con horario inválido (asegurar que se rechaza un bloque cuyo término no es posterior a su inicio o que se cruza con otro del mismo día, sin guardar cambios)
  - **[004]:** Configuración de la anticipación mínima (verificar que el administrador puede ajustar la anticipación mínima para solicitar y que la primera fecha pedible se recalcula con el valor nuevo)
  - **[005]:** Configuración del plazo de confirmación previa (comprobar que se puede cambiar el plazo de confirmación y que el recordatorio de confirmación usa el valor nuevo)
  - **[006]:** Valores fuera de rango o mal formados (asegurar que valores negativos, fuera de su rango permitido o no numéricos se rechazan sin guardar ningún parámetro)
  - **[007]:** Panel restringido al administrador (impedir que usuarios sin sesión o sin el rol Administrador vean o modifiquen los parámetros y la jornada, aun enviando la petición directamente)
- **AC2: Valores por defecto editables:** Cada parámetro debe tener un valor por defecto cargado y ser editable.
  - **[001]:** Valores por defecto en un sistema nuevo (confirmar que, sin configuración previa, cada parámetro tiene su valor por defecto y la jornada semanal viene cargada)
  - **[002]:** Edición de cada parámetro (verificar que cada parámetro del panel puede editarse y guardarse por separado)
  - **[003]:** Guardado sin cambios (asegurar que guardar sin modificar valores informa que no había nada que cambiar y no altera la configuración)
  - **[004]:** Configuración única (comprobar que el sistema mantiene una sola configuración vigente, aunque se intente crear otra)
- **AC3: Efecto de los cambios sobre las solicitudes enviadas:** Los cambios deben aplicarse a las solicitudes nuevas y no deben invalidar las ya enviadas, salvo cuando dejan sin sala a una: cambiar el horario de un bloque o quitarlo de la jornada, con solicitudes encima, muestra primero al administrador las solicitudes afectadas y, al confirmar, las pendientes se rechazan, las aprobadas se cancelan y cada solicitante recibe un aviso por correo (ADR-G-18).
  - **[001]:** Cambio de anticipación con solicitudes ya enviadas (verificar que endurecer la anticipación mínima no invalida ni rechaza solicitudes ya enviadas para fechas que dejan de ser pedibles)
  - **[002]:** Cambio de horario o retiro de un bloque con solicitudes existentes (asegurar que el administrador ve las solicitudes afectadas antes de confirmar y que, al confirmar, la pendiente se rechaza con aviso y conserva el horario con que se pidió)
  - **[003]:** Cambio en el límite de bloques por solicitud (comprobar que bajar el límite no altera las solicitudes ya enviadas con más bloques)
  - **[004]:** Aplicación a solicitudes nuevas (confirmar que una solicitud enviada después del cambio se valida con los valores vigentes)
  - **[005]:** Retiro de un bloque con una reserva aprobada (asegurar que el administrador ve la reserva afectada antes de confirmar y que, al confirmar, se cancela, conserva el horario con que se pidió y el solicitante recibe un aviso)
- **AC4: Registro de quién y cuándo cambió cada parámetro:** El sistema debe registrar quién cambió cada parámetro y cuándo.
  - **[001]:** Registro de un cambio de parámetro (confirmar que cada parámetro modificado queda registrado con quién lo cambió, cuándo y sus valores anterior y nuevo)
  - **[002]:** Registro de cambios en la jornada de bloques (verificar que agregar, cambiar o quitar un bloque también registra quién lo hizo y cuándo)
  - **[003]:** Varios parámetros en un mismo guardado (comprobar que cada parámetro cambiado genera su propio registro, también el texto de los términos)
  - **[004]:** Guardado inválido o sin cambios (asegurar que un guardado rechazado o que no modifica valores no agrega registros)
  - **[005]:** Inmutabilidad del registro (impedir que los registros de cambios se editen o se borren, incluso desde la administración de Django)
  - **[006]:** Consulta del registro en el panel (verificar que el panel muestra los últimos cambios con su autor, su fecha y sus valores)
- **AC5: Términos y condiciones editables:** El panel debe permitir editar el texto de los términos y condiciones sin recompilar. Requisito explícito del cliente (06/08, 31:41). El texto no puede quedar vacío: el panel rechaza guardarlo vacío o con solo espacios.
  - **[001]:** Edición del texto de los términos (confirmar que el administrador puede cambiar el texto desde el panel y que queda guardado)
  - **[002]:** Texto actualizado visible al solicitar (verificar que el paso de confirmación de la solicitud muestra el texto nuevo de inmediato, sin reiniciar ni recompilar)
  - **[003]:** Formato y caracteres especiales del texto (asegurar que los saltos de línea y caracteres especiales se conservan y que el código HTML o JavaScript se muestra como texto)
  - **[004]:** Términos vacíos (impedir que se guarden los términos vacíos o con solo espacios, para que el solicitante nunca tenga que aceptar un texto que no se muestra)
- **AC6: Otros parámetros configurables:** ¿Qué más debe ser configurable? Candidatos sin definir: tope de reservas por usuario, duración mínima de una reserva, periodicidad con que se resuelven las solicitudes.
  - **[001]:** Tope de reservas por usuario (verificar que el tope de reservas por usuario tiene un valor por defecto, se puede editar y se aplica a las solicitudes nuevas)
  - **[002]:** Duración mínima de una reserva (comprobar que se puede definir una duración mínima de reserva y que se aplica al solicitar)
  - **[003]:** Periodicidad de resolución de las solicitudes (verificar que se puede ajustar cada cuánto se resuelven las solicitudes y que el sistema la respeta)
- **AC7: Límite de bloques por oficina y por persona:** limite de bloques por oficina y persona. La oficina es el área académica (US-05). Los límites por persona y por área se cuentan por mes calendario, sumando las solicitudes pendientes y las aceptadas; la solicitud que los supera se registra y llega marcada al validador. La solicitud con más bloques que el máximo por solicitud se rechaza en el servidor.
  - **[001]:** Límite de bloques por persona (confirmar que se puede configurar cuántos bloques puede pedir una persona en el mes calendario y que la solicitud que lo excede se registra y llega marcada al validador)
  - **[002]:** Límite de bloques por oficina (verificar que se puede configurar un límite mensual de bloques por área académica que suma las solicitudes pendientes y aceptadas de todas sus personas, y que la que lo excede llega marcada al validador)
  - **[003]:** Límite de bloques por solicitud (asegurar que una solicitud con más bloques que el máximo configurado se rechaza en el servidor, aunque se manipule el formulario)

---

## Casos de Prueba

### [AC1-001]
> **Firma Implementación:** `test_ac1_001_configuracion_de_un_bloque`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada y área activa `"Decanatura"` con un solicitante con sesión iniciada.
    - Primera fecha pedible (lunes) y su jornada, que termina a las 18:40.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar a `/configuracion/bloques/editar/` un bloque nuevo del lunes de `18:40` a `19:30`.
    - Consultar como solicitante los horarios que el asistente ofrece en la primera fecha pedible.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Se muestra un aviso que empieza con `"Agregaste"` y dice `"Vale para las siguientes semanas."`.
    - El bloque queda en la jornada del lunes con término `19:30`.
    - El asistente ofrece `"18:40 - 19:30"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de ambos clientes HTTP.
    - Eliminar el bloque nuevo, los usuarios y el área de prueba.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Baja
7. **Observación QA (Comentario):**
    - Defecto real desde `eed76db` hasta hoy (`ca92549`): un `GET` de la vista semanal del panel, a la que vuelve cada guardado de un bloque, lee dos veces la plantilla semanal. Hace 11 consultas en `de79529` (8 en `eed76db`); la vista mensual hace 7, sin duplicadas.
    - Causa: `_contexto` (`src/agenda/views.py`, línea 303) llama a `plantilla_semanal()` y después a `jornada()` (`src/agenda/models.py`, línea 314), que la vuelve a llamar. Desde `7770bef` cada lectura arrastra el prefetch de áreas.
    - Corrección: que `jornada()` reciba la plantilla ya leída, o leerla una sola vez en `_contexto` y derivar de ella la jornada. Ahorra 2 consultas y unos 95 KB por render.
    - Impacto: lo pagan todos los guardados de bloques (también AC1-002 y AC1-003). No cambia lo que muestra el panel.
8. **Etiquetas:**
    - consultas_db:sum_70
    - consultas_lectura:sum_70
    - memoria_peak_mb:sum_60

#### Notas:
> La consulta de los horarios ofrecidos va en Ejecución porque el criterio es lo que el asistente ofrece: mide también la página del paso 1 de US-02 y los bloques por área de US-05.
>
> Ajuste de salud: El caso guarda bloques en el panel, que desde US-05 también lee y revisa las áreas de cada bloque. De los bloques por área de US-05 (`7770bef`) vienen `consultas_db` y `consultas_lectura` +5 de los +7 (`7770bef`) y `memoria_peak_mb` +98 de los +169 KB (`7770bef`), contados desde el objetivo de cada métrica, que no son de US-04. La parte de ese commit que es la lectura repetida de la plantilla semanal (Observación QA de AC1-001) es de US-04 y no se descuenta. Las etiquetas `consultas_db:sum_70`, `consultas_lectura:sum_70` y `memoria_peak_mb:sum_60` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.
>
> Costo explicado: `memoria_final_mb` +151 KB en `7770bef` (los bloques por área de US-05). No lleva ajuste porque la herramienta mide la memoria retenida con PostgreSQL y no se pudo separar qué parte es la lectura repetida de la plantilla semanal, que es de US-04.

### [AC1-002]
> **Firma Implementación:** `test_ac1_002_cambio_y_retiro_de_un_bloque`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada y área activa `"Decanatura"` con un solicitante con sesión iniciada.
    - Bloques de las 17:10 y de las 15:40 del día de la primera fecha pedible, sin solicitudes.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Cambiar el bloque de las 17:10 a `17:10 - 18:30` en todas las semanas.
    - Quitar de la jornada el bloque de las 15:40.
    - Consultar como solicitante los horarios ofrecidos en la primera fecha pedible.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El asistente ofrece `"17:10 - 18:30"` y ya no `"17:10 - 18:40"`.
    - Ya no ofrece `"15:40 - 17:10"`.
    - Los bloques originales no se borran: quedan inactivos.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de ambos clientes HTTP.
    - Restaurar los bloques originales y eliminar el bloque nuevo, los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_80
    - consultas_lectura:sum_80
    - memoria_peak_mb:sum_50

#### Notas:
> La consulta de los horarios ofrecidos va en Ejecución porque el criterio es lo que el asistente ofrece: mide también la página del paso 1 de US-02 y los bloques por área de US-05.
>
> Ajuste de salud: El caso guarda bloques en el panel, que desde US-05 también lee y revisa las áreas de cada bloque. De los bloques por área de US-05 (`7770bef`) vienen `consultas_db` y `consultas_lectura` +9 de los +12 (`7770bef`) y `memoria_peak_mb` +154 de los +290 KB (`7770bef`), contados desde el objetivo de cada métrica, que no son de US-04. La parte de ese commit que es la lectura repetida de la plantilla semanal (Observación QA de AC1-001) es de US-04 y no se descuenta. Las etiquetas `consultas_db:sum_80`, `consultas_lectura:sum_80` y `memoria_peak_mb:sum_50` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.
>
> Costo explicado: `memoria_final_mb` +15 KB en `7770bef` (los bloques por área de US-05). No lleva ajuste porque la herramienta mide la memoria retenida con PostgreSQL y no se pudo separar qué parte es la lectura repetida de la plantilla semanal, que es de US-04.

### [AC1-003]
> **Firma Implementación:** `test_ac1_003_bloque_con_horario_invalido`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada y la jornada por defecto del lunes.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar un bloque del lunes de `19:30` a `19:00` (término anterior al inicio).
    - Enviar un bloque del lunes de `09:00` a `10:00`, que se cruza con el de las 08:10.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El horario invertido muestra el aviso `"El bloque tiene que terminar después de empezar."`.
    - El cruce muestra el aviso `"Se cruza con el bloque de 08:10 a 09:40."`.
    - La jornada del lunes no cambia.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar el administrador creado en base de datos.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_70
    - consultas_lectura:sum_70
    - memoria_peak_mb:sum_60

#### Notas:
> Costo explicado: `memoria_final_mb` +294 KB en `7770bef` (los bloques por área de US-05). No lleva ajuste porque la herramienta mide la memoria retenida con PostgreSQL y no se pudo separar qué parte es la lectura repetida de la plantilla semanal, que es de US-04.
>
> Ajuste de salud: El caso guarda bloques en el panel, que desde US-05 también lee y revisa las áreas de cada bloque. De los bloques por área de US-05 (`7770bef`) vienen `consultas_db` y `consultas_lectura` +4 de los +6 (`7770bef`) y `memoria_peak_mb` +174 de los +313 KB (`7770bef`), contados desde el objetivo de cada métrica, que no son de US-04. La parte de ese commit que es la lectura repetida de la plantilla semanal (Observación QA de AC1-001) es de US-04 y no se descuenta. Las etiquetas `consultas_db:sum_70`, `consultas_lectura:sum_70` y `memoria_peak_mb:sum_60` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.

### [AC1-004]
> **Firma Implementación:** `test_ac1_004_configuracion_de_la_anticipacion`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada y área activa `"Decanatura"` con un solicitante con sesión iniciada.
    - Primera fecha pedible con el desfase por defecto de 1 semana.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Guardar en Reglas un desfase mínimo de `2` semanas.
    - Leer como solicitante la celda de la antigua primera fecha en el calendario.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Se muestra el aviso `"1 cambio guardado. Rigen para las solicitudes nuevas; las ya enviadas no cambian."`.
    - La primera fecha pedible se corre una semana.
    - La antigua primera fecha deja de ser seleccionable.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de ambos clientes HTTP.
    - Eliminar los registros de cambio, los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_70
    - consultas_lectura:sum_70
    - memoria_peak_mb:sum_80
    - memoria_final_mb:sum_60

#### Notas:
> La anticipación mínima se configura con el día y la hora límite para pedir y con el desfase en semanas; la prueba cambia el desfase. La lectura del calendario va en Ejecución porque el criterio es lo que ve el solicitante: mide también el calendario de US-02.
>
> Ajuste de salud: El caso abre páginas del solicitante (US-02), porque el criterio es lo que ve el solicitante. De los bloques por área de US-05 (`7770bef`) y del calendario que descuenta los bloques propios de US-02 (`5f55e1f`) vienen `consultas_db` y `consultas_lectura` +2 de los +3 (`7770bef` y `5f55e1f`), `memoria_peak_mb` +98 de los +119 KB (`7770bef`) y `memoria_final_mb` +23 de los +39 KB (`7770bef`), contados desde el objetivo de cada métrica, que no son de US-04. La subida de `758fc2d` es de US-04 y no se descuenta. Las etiquetas `consultas_db:sum_70`, `consultas_lectura:sum_70`, `memoria_peak_mb:sum_80` y `memoria_final_mb:sum_60` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.

### [AC1-005]
> **Firma Implementación:** `test_ac1_005_configuracion_del_plazo_de_confirmacion`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada y área activa `"Decanatura"`.
    - Reserva aceptada sin confirmar para la primera fecha pedible (un lunes).
    - Reloj fijado a las 10:00 del lunes anterior, dentro del horario de envío de los avisos: la reserva queda a 5 días hábiles (7 corridos).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Correr la tarea de recordatorios con el plazo por defecto de 2 días hábiles.
    - Guardar en Reglas un plazo de `5` días, los hábiles que faltan para la reserva, y volver a correr la tarea.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Con 2 días no se avisa ninguna reserva.
    - Con el plazo de 5 días se avisa la reserva y queda pendiente de confirmación.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar la reserva, los usuarios y el área de prueba.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Media
7. **Observación QA (Comentario):**
    - Defecto real desde `da01bef` hasta hoy (`ca92549`): el recordatorio cuenta el plazo en días corridos. Con el plazo en 5 días hábiles no se avisa la reserva del lunes siguiente, a 5 hábiles y 7 corridos; con 7 sí.
    - Causa: `recordar_confirmaciones` (`src/solicitudes/services.py`, línea 621, código de US-03) filtra con `fecha__lte=hoy + timedelta(days=plazo)`.
    - Corrección: la de US-03 AC1-001, contar el plazo en días hábiles (ADR-03-01).
    - Impacto: en US-04 se ve en un flujo secundario, que el recordatorio use el valor nuevo del panel. Es el mismo defecto de US-03 AC1-001 y se corrige una sola vez.

#### Notas:
> El plazo se cuenta en días hábiles y los avisos salen desde las 08:00 (US-03 AC1, ADR-03-01 y ADR-G-09).
>
> Depende de ADR-G-25. La decisión dice si un feriado cuenta como día hábil en el plazo.
>
> Vigilar en producción (ADR-G-38): la aplicación todavía no cumple este caso. CI lo omite para no frenar la publicación; en local y en las mediciones se ejecuta y falla.

### [AC1-006]
> **Firma Implementación:** `test_ac1_006_valores_fuera_de_rango`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada y parámetros por defecto.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar Reglas con desfase `-1`, con plazo `31`, con intentos `"muchos"` y con anticipación máxima `13`, cada vez cambiando además el tope a `5`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Cada envío muestra el aviso `"Corrige lo marcado en rojo. No se guardó nada."`.
    - Ningún parámetro cambió, tampoco el tope.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar el administrador creado en base de datos.
    - ===================

#### Notas:
> Costo explicado: la memoria sube +29 KB en `758fc2d`: el formulario de Reglas tiene un parámetro nuevo, la «Anticipación máxima» (`meses_anticipacion`). Es un costo de US-04 y no lleva ajuste.

### [AC1-007]
> **Firma Implementación:** `test_ac1_007_panel_restringido_al_administrador`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Decanatura"`, un cliente sin sesión y un solicitante y un validador con sesión iniciada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/configuracion/reglas/` y a `/configuracion/bloques/` con cada cliente.
    - Enviar un cambio de Reglas y un bloque nuevo con cada cliente.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Cada petición redirige con `302` a `/configuracion/entrar/`.
    - Los parámetros y la jornada no cambian.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de los clientes HTTP.
    - Eliminar los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_90
    - consultas_lectura:sum_90
    - memoria_peak_mb:sum_60
    - memoria_final_mb:sum_50

#### Notas:
> Ajuste de salud: Cada petición rechazada de un usuario con sesión pregunta por su rol. Del cambio de `staff_member_required` a `solo_administradores` de US-08 (`2aa7fc9`) vienen `consultas_db` +8 de 8, `consultas_lectura` +8 de 8, `memoria_peak_mb` +10,3 de 18,6 KB y `memoria_final_mb` +9,1 de 17,4 KB, que no son de US-04. Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_60` y `memoria_final_mb:sum_50` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.

### [AC2-001]
> **Firma Implementación:** `test_ac2_001_valores_por_defecto`

1. **Setup (Precondiciones):**
    - ===================
    - Base de datos recién migrada, sin configuración guardada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Cargar los parámetros vigentes y contar los bloques de la jornada semanal.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Recepción: hasta el viernes (`4`) a las `10:00`, con desfase de `1` semana y anticipación máxima de `4` meses.
    - Reserva: confirmación `2` días antes, tope de `8` bloques al mes y `3` bloques por solicitud.
    - Sanciones: `2` inasistencias y `30` días; acceso: `5` intentos y `15` minutos de bloqueo.
    - Los términos traen un texto por defecto.
    - La jornada trae `6` bloques en cada día de lunes a viernes.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Restaurar la fila de parámetros con sus valores por defecto.
    - ===================

#### Notas:
>

### [AC2-002]
> **Firma Implementación:** `test_ac2_002_edicion_de_cada_parametro`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada y parámetros por defecto.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Guardar Reglas cambiando un solo parámetro cada vez.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Cada guardado muestra el aviso `"1 cambio guardado. Rigen para las solicitudes nuevas; las ya enviadas no cambian."`.
    - Todos los parámetros quedan con su valor nuevo.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar los registros de cambio y el administrador.
    - ===================

#### Notas:
> Costo explicado: `memoria_peak_mb` +167 KB, unos 15 KB por cada uno de los 11 guardados, en `758fc2d`: el formulario de Reglas tiene un parámetro nuevo, la «Anticipación máxima» (`meses_anticipacion`). Es un costo de US-04 y no lleva ajuste.

### [AC2-003]
> **Firma Implementación:** `test_ac2_003_guardado_sin_cambios`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada y parámetros por defecto.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Guardar Reglas sin modificar ningún valor.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Se muestra el aviso `"No había nada que cambiar."`.
    - La configuración queda igual.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar el administrador creado en base de datos.
    - ===================

#### Notas:
>

### [AC2-004]
> **Firma Implementación:** `test_ac2_004_configuracion_unica`

1. **Setup (Precondiciones):**
    - ===================
    - Parámetros vigentes y superusuario de soporte con sesión iniciada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Guardar un `Parametros()` nuevo con intentos `7`.
    - Realizar `GET` a `/admin/configuracion/parametros/add/`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Sigue habiendo una sola fila de parámetros y es la vigente.
    - La administración de Django no permite agregar otra (`403 Forbidden`).
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Restaurar los parámetros por defecto y eliminar el superusuario.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Baja
7. **Observación QA (Comentario):**
    - Defecto real desde `dc057b4` hasta hoy (`ca92549`): `Parametros(...).save()` pisa la configuración vigente. Con el tope en 12 y términos propios, `Parametros(intentos_maximos=7).save()` no crea otra fila, pero deja el tope en 8 y los términos en el texto por defecto, sin aviso ni registro de cambio.
    - Causa: `Parametros.save` (`src/configuracion/models.py`) fuerza `pk = 1` y guarda el objeto nuevo completo, con los valores por defecto de los campos que no se indicaron.
    - Corrección: que guardar un `Parametros` nuevo cuando ya existe la fila vigente falle, o que solo se pueda modificar la vigente con `Parametros.cargar()`. En el mismo cambio, este caso deja de afirmar `Parametros.cargar().intentos_maximos == 7`, que certifica la sobrescritura.
    - Impacto: la interfaz no expone este camino (la administración de Django responde `403` al agregar); solo lo alcanzan código propio o una migración de datos. AC2-004 pide una sola configuración vigente, y la hay.

#### Notas:
> `Parametros(...).save()` no crea otra fila, pero reemplaza la vigente: los campos que no se indican vuelven a su valor por defecto (los términos, por ejemplo). El criterio solo pide una configuración vigente, así que el oráculo no lo exige.

### [AC3-001]
> **Firma Implementación:** `test_ac3_001_anticipacion_con_solicitudes_enviadas`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador y validador con sesión iniciada, y área activa `"Decanatura"`.
    - Solicitud pendiente para la primera fecha pedible.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Guardar en Reglas un desfase mínimo de `3` semanas.
    - Aprobar la solicitud como validador.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La fecha de la solicitud ya no es pedible con el desfase nuevo.
    - La solicitud sigue pendiente después del cambio.
    - Y se puede aprobar (`200 OK`).
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de ambos clientes HTTP.
    - Eliminar la solicitud, los usuarios y el área de prueba.
    - ===================

#### Notas:
> El estado tras el cambio se lee dentro de Ejecución porque hace falta entre el guardado y la aprobación. La aprobación es del panel del validador (US-07) y va en Ejecución porque el criterio es que la solicitud se pueda aprobar.

### [AC3-002]
> **Firma Implementación:** `test_ac3_002_bloque_cambiado_con_solicitudes`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada y área activa `"Decanatura"`.
    - Solicitud pendiente del bloque de las 17:10 en la primera fecha pedible, con su código en la lista de afectadas que envía la confirmación, y bandeja de correo vacía.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el cambio del bloque a `17:10 - 18:30` sin confirmar.
    - Confirmar el cambio con la lista de solicitudes afectadas.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El primer envío responde `200 OK` con la lista de afectadas y no cambia nada.
    - La solicitud conserva el horario con que se pidió (`17:10 - 18:40`).
    - Queda rechazada con un motivo y al solicitante le llega un correo.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Restaurar el bloque original, eliminar el nuevo, la solicitud, los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_90
    - consultas_lectura:sum_90
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_90

#### Notas:
> Cambiar el horario de un bloque con pedidos encima va en dos tiempos (US-17 AC4): primero la lista de afectadas sin guardar nada; al confirmar, las pendientes se rechazan con aviso por correo y el pedido conserva el bloque original (inactivo) con su horario. El estado del bloque se lee dentro de Ejecución porque hace falta entre los dos envíos.
>
> Ajuste de salud: El caso guarda bloques en el panel, que desde US-05 también lee y revisa las áreas de cada bloque. De los bloques por área de US-05 (`7770bef`) vienen `consultas_db` y `consultas_lectura` +8 de los +8 (`7770bef`), `memoria_peak_mb` +93 de los +95 KB (`7770bef`) y `memoria_final_mb` +79 de los +81 KB (`7770bef`), contados desde el objetivo de cada métrica, que no son de US-04. Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.
>
> Regla de ADR-G-18 (Aceptado): un cambio de la jornada que deja sin sala a una solicitud enviada la rechaza o la cancela, con aviso. El caso prueba la pendiente que se rechaza; la aprobada que se cancela la prueba AC3-005.

### [AC3-003]
> **Firma Implementación:** `test_ac3_003_cambio_del_limite_de_bloques`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada y área activa `"Decanatura"`.
    - Solicitud pendiente con dos bloques en la primera fecha pedible.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Guardar en Reglas un máximo de `1` bloque por solicitud.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Se muestra el aviso `"1 cambio guardado. Rigen para las solicitudes nuevas; las ya enviadas no cambian."` y el máximo queda en `1`.
    - La solicitud sigue pendiente y con sus dos bloques.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar la solicitud, los usuarios y el área de prueba.
    - ===================

#### Notas:
>

### [AC3-004]
> **Firma Implementación:** `test_ac3_004_aplicacion_a_solicitudes_nuevas`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada y área activa `"Decanatura"` con un solicitante con sesión iniciada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Guardar en Reglas un desfase mínimo de `2` semanas.
    - Enviar el paso 1 con la antigua primera fecha pedible.
    - Enviar el paso 1 con la misma fecha una semana después.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La fecha que ya no es pedible retorna `200 OK` sin avanzar, con el error `"La fecha seleccionada no está dentro del período permitido."`.
    - La fecha pedible con el valor nuevo avanza con `302` a `/solicitar/?paso=2`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de ambos clientes HTTP.
    - Eliminar los usuarios y el área de prueba.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Baja
7. **Observación QA (Comentario):**
    - Defecto real desde `758fc2d` hasta hoy (`ca92549`): el asistente lee `Parametros` varias veces por petición. Un paso 1 válido la lee 2 veces y uno con la fecha fuera de período, 8. El caso pasó de 46 a 50 consultas y de 4 a 8 duplicadas en `758fc2d`; hoy hace 51, con 9 duplicadas.
    - Causa: `obtener_limites_reserva` (`src/solicitudes/wizard.py`) llama a `primera_fecha_pedible()`, que ya carga `Parametros`, y la carga otra vez para leer `meses_anticipacion`; `motivo_horario_invalido` y `marcas` (`src/solicitudes/services.py`) la repiten. `Parametros.cargar()` consulta la base en cada llamada.
    - Corrección: leer `Parametros` una vez por petición y pasarlo como argumento opcional a `primera_fecha_pedible`, `obtener_limites_reserva` y `marcas`. El paso 1 rechazado baja de 24 a 17 consultas.
    - Impacto: solo de rendimiento, en páginas que usan todos los solicitantes; no cambia ninguna regla. Es la misma causa de US-02 AC10-001 y se corrige una sola vez.
8. **Etiquetas:**
    - consultas_db:sum_40
    - consultas_lectura:sum_40
    - memoria_peak_mb:sum_90

#### Notas:
> Los dos envíos del paso 1 son del asistente de US-02 y van en Ejecución porque son el comportamiento bajo prueba.
>
> Ajuste de salud: El caso abre páginas del solicitante (US-02), porque el criterio es lo que ve el solicitante. De los bloques por área de US-05 (`7770bef`) y del calendario que descuenta los bloques propios de US-02 (`5f55e1f`) vienen `consultas_db` y `consultas_lectura` +3 de los +7 (`7770bef` y `5f55e1f`) y `memoria_peak_mb` +146 de los +165 KB (`7770bef`), contados desde el objetivo de cada métrica, que no son de US-04. La subida de `758fc2d` es de US-04 y no se descuenta. Las etiquetas `consultas_db:sum_40`, `consultas_lectura:sum_40` y `memoria_peak_mb:sum_90` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.

### [AC3-005]
> **Firma Implementación:** `test_ac3_005_bloque_quitado_con_reserva_aprobada`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada y área activa `"Decanatura"`.
    - Reserva aprobada del bloque de las 17:10 en la primera fecha pedible, con su código en la lista de afectadas que envía la confirmación, y bandeja de correo vacía.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Quitar el bloque de la jornada sin confirmar.
    - Confirmar el retiro con la lista de solicitudes afectadas.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El primer envío responde `200 OK`, muestra el código de la reserva afectada y no la cancela.
    - Al confirmar, la reserva queda cancelada.
    - Conserva el horario con que se pidió (`17:10 - 18:40`).
    - Al solicitante le llega un correo.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Reponer el bloque y eliminar la reserva, los usuarios y el área de prueba.
    - ===================

#### Notas:
> Regla de ADR-G-18 (Aceptado). Complementa a AC3-002: allí el bloque cambia de horario y la solicitud está pendiente; aquí el bloque se quita y la reserva ya está aprobada. El estado de la reserva se lee dentro de Ejecución porque hace falta entre los dos envíos.

### [AC4-001]
> **Firma Implementación:** `test_ac4_001_registro_de_un_cambio`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada e intentos antes de bloquear en `5`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Guardar en Reglas `7` intentos antes de bloquear.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Queda un registro del cambio de `"5"` a `"7"` a nombre del administrador.
    - Con la fecha y hora del guardado.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar los registros de cambio y el administrador.
    - ===================

#### Notas:
>

### [AC4-002]
> **Firma Implementación:** `test_ac4_002_registro_de_cambios_en_la_jornada`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador (`admin@uach.cl`) con sesión iniciada y la jornada por defecto.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Agregar un bloque del lunes de `18:40` a `19:30`.
    - Leer el registro de últimos cambios de la pestaña Bloques.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El registro muestra el bloque agregado (`18:40`) a nombre de `admin@uach.cl`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar el bloque nuevo y el administrador.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Media
7. **Observación QA (Comentario):**
    - Defecto real desde `2aa7fc9` hasta hoy (`ca92549`): agregar, cambiar o quitar un bloque de la jornada no deja registro de quién lo hizo ni cuándo; agregar un bloque desde el panel solo escribe en `agenda_bloque`.
    - Causa: `editar_bloque` (`src/agenda/views.py`) guarda el `Bloque` sin autor ni fecha de cambio, y no existe un registro de la jornada; los únicos son `CambioParametro`, `CambioArea` y `CambioUsuario`.
    - Corrección: registrar cada alta, cambio y baja de un bloque con el autor y la fecha, como `CambioParametro`, y mostrarlo en la pestaña Bloques.
    - Impacto: no hay trazabilidad de los cambios de la jornada, que afectan a las solicitudes ya enviadas (ADR-G-18). Si el equipo decide que el registro de AC4 no cubre los bloques (ADR-04-01), el caso se retira o pasa a otra historia.

#### Notas:
> El AC1 cuenta los bloques entre los parámetros del panel, así que el AC4 también les aplica. Los bloqueos y levantamientos de la sala se registran aparte (US-17 AC6). Quien implemente el registro acota el oráculo a su contenedor: hoy busca en todas las tablas de la página, incluidas las del calendario.
>
> Vigilar en producción (ADR-G-38): la aplicación todavía no cumple este caso. CI lo omite para no frenar la publicación; en local y en las mediciones se ejecuta y falla.

### [AC4-003]
> **Firma Implementación:** `test_ac4_003_varios_parametros_en_un_guardado`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada y parámetros por defecto.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Guardar en Reglas `7` intentos, `30` minutos de bloqueo y los términos `"Términos nuevos."` a la vez.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Se muestra el aviso `"3 cambios guardados. Rigen para las solicitudes nuevas; las ya enviadas no cambian."`.
    - Queda un registro por cada parámetro cambiado, también para los términos.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar los registros de cambio y el administrador.
    - ===================

#### Notas:
>

### [AC4-004]
> **Firma Implementación:** `test_ac4_004_guardado_invalido_o_sin_cambios`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada y ningún registro de cambios.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Guardar Reglas con `99` intentos (fuera de rango) junto a otro cambio válido.
    - Guardar Reglas sin cambios.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El inválido avisa `"Corrige lo marcado en rojo. No se guardó nada."` y el otro `"No había nada que cambiar."`.
    - No se agregó ningún registro de cambios.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar el administrador creado en base de datos.
    - ===================

#### Notas:
> Costo explicado: la memoria sube +14 KB de pico y +19 KB de final en `758fc2d`: el formulario de Reglas tiene un parámetro nuevo, la «Anticipación máxima» (`meses_anticipacion`). Es un costo de US-04 y no lleva ajuste.

### [AC4-005]
> **Firma Implementación:** `test_ac4_005_inmutabilidad_del_registro`

1. **Setup (Precondiciones):**
    - ===================
    - Superusuario con sesión iniciada y un registro de cambio de intentos de `"5"` a `"7"`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar `POST` a `/admin/configuracion/cambioparametro/<id>/change/` con otro valor.
    - Realizar `GET` y `POST` a `/admin/configuracion/cambioparametro/<id>/delete/`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La edición y el borrado responden `403 Forbidden`.
    - El registro sigue intacto.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar el registro de cambio y el superusuario.
    - ===================

#### Notas:
>

### [AC4-006]
> **Firma Implementación:** `test_ac4_006_consulta_del_registro`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador (`admin@uach.cl`) con sesión iniciada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Guardar en Reglas `7` intentos antes de bloquear.
    - Realizar `GET` a `/configuracion/reglas/` y leer el diálogo `"Últimos cambios"`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La primera fila dice `"Intentos antes de bloquear"`, `"5 → 7"` y `admin@uach.cl`.
    - Y la fecha del cambio en formato `dd/mm/aaaa hh:mm`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar los registros de cambio y el administrador.
    - ===================

#### Notas:
> Costo explicado: `memoria_peak_mb` +23 KB en `758fc2d`: el formulario de Reglas tiene un parámetro nuevo, la «Anticipación máxima» (`meses_anticipacion`). Es un costo de US-04 y no lleva ajuste.

### [AC5-001]
> **Firma Implementación:** `test_ac5_001_edicion_de_los_terminos`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Guardar en Reglas los términos `"Respetar el horario y dejar la sala ordenada."`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Se muestra el aviso `"1 cambio guardado. Rigen para las solicitudes nuevas; las ya enviadas no cambian."`.
    - Los términos quedan guardados con ese texto.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar los registros de cambio y el administrador.
    - ===================

#### Notas:
>

### [AC5-002]
> **Firma Implementación:** `test_ac5_002_texto_visible_al_solicitar`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada y área activa `"Decanatura"`.
    - Solicitante con el asistente en el paso 3, con el bloque de las 08:10 de la primera fecha pedible.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Guardar en Reglas los términos `"Respetar el horario y dejar la sala ordenada."`.
    - Realizar `GET` a `/solicitar/?paso=3` y leer la región `"Términos y condiciones"`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La región muestra exactamente el texto nuevo.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de ambos clientes HTTP.
    - Eliminar los usuarios y el área de prueba.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Baja
7. **Observación QA (Comentario):**
    - Defecto real desde `758fc2d` hasta hoy (`ca92549`): el asistente lee `Parametros` varias veces por petición. El paso 3 la lee 5 veces. El caso pasó de 25 a 29 consultas y de 1 a 4 duplicadas en `758fc2d`; hoy hace 30, con 5 duplicadas.
    - Causa: `obtener_limites_reserva` (`src/solicitudes/wizard.py`) llama a `primera_fecha_pedible()`, que ya carga `Parametros`, y la carga otra vez para leer `meses_anticipacion`; `motivo_horario_invalido` y `marcas` (`src/solicitudes/services.py`) la repiten. `Parametros.cargar()` consulta la base en cada llamada.
    - Corrección: leer `Parametros` una vez por petición y pasarlo como argumento opcional a `primera_fecha_pedible`, `obtener_limites_reserva` y `marcas`. El paso 3 baja de 18 a 14 consultas.
    - Impacto: solo de rendimiento, en páginas que usan todos los solicitantes; no cambia ninguna regla. Es la misma causa de US-02 AC10-001 y se corrige una sola vez.
8. **Etiquetas:**
    - consultas_db:sum_20
    - consultas_lectura:sum_20

#### Notas:
> La lectura del paso 3 va en Ejecución porque el criterio es lo que ve el solicitante: mide también la página del asistente de US-02.
>
> Ajuste de salud: El caso abre páginas del solicitante (US-02), porque el criterio es lo que ve el solicitante. De los bloques por área de US-05 (`7770bef`) vienen `consultas_db` y `consultas_lectura` +1 de los +5 (`7770bef`), contados desde el objetivo de cada métrica, que no son de US-04. La subida de `758fc2d` es de US-04 y no se descuenta. Las etiquetas `consultas_db:sum_20` y `consultas_lectura:sum_20` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.

### [AC5-003]
> **Firma Implementación:** `test_ac5_003_formato_y_caracteres_especiales`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada y área activa `"Decanatura"`.
    - Solicitante con el asistente en el paso 3.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Guardar términos con dos líneas, comillas angulares, `<script>` y caracteres especiales.
    - Realizar `GET` a `/solicitar/?paso=3` y leer la región de términos y su HTML.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El texto se guarda tal cual.
    - Las dos líneas quedan separadas por un solo salto de línea (`<br>`), en su orden.
    - El `<script>` se muestra como texto escapado y no como etiqueta.
    - Los caracteres especiales se conservan.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de ambos clientes HTTP.
    - Eliminar los usuarios y el área de prueba.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Baja
7. **Observación QA (Comentario):**
    - Defecto real desde `758fc2d` hasta hoy (`ca92549`): el asistente lee `Parametros` varias veces por petición. El paso 3 la lee 5 veces. El caso pasó de 25 a 29 consultas y de 1 a 4 duplicadas en `758fc2d`; hoy hace 30, con 5 duplicadas.
    - Causa: `obtener_limites_reserva` (`src/solicitudes/wizard.py`) llama a `primera_fecha_pedible()`, que ya carga `Parametros`, y la carga otra vez para leer `meses_anticipacion`; `motivo_horario_invalido` y `marcas` (`src/solicitudes/services.py`) la repiten. `Parametros.cargar()` consulta la base en cada llamada.
    - Corrección: leer `Parametros` una vez por petición y pasarlo como argumento opcional a `primera_fecha_pedible`, `obtener_limites_reserva` y `marcas`. El paso 3 baja de 18 a 14 consultas.
    - Impacto: solo de rendimiento, en páginas que usan todos los solicitantes; no cambia ninguna regla. Es la misma causa de US-02 AC10-001 y se corrige una sola vez.
8. **Etiquetas:**
    - consultas_db:sum_20
    - consultas_lectura:sum_20

#### Notas:
> La lectura del paso 3 va en Ejecución porque el criterio es lo que ve el solicitante: mide también la página del asistente de US-02.
>
> Ajuste de salud: El caso abre páginas del solicitante (US-02), porque el criterio es lo que ve el solicitante. De los bloques por área de US-05 (`7770bef`) vienen `consultas_db` y `consultas_lectura` +1 de los +5 (`7770bef`), contados desde el objetivo de cada métrica, que no son de US-04. La subida de `758fc2d` es de US-04 y no se descuenta. Las etiquetas `consultas_db:sum_20` y `consultas_lectura:sum_20` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.

### [AC5-004]
> **Firma Implementación:** `test_ac5_004_terminos_vacios`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada.
    - Términos vigentes `"Respetar el horario y dejar la sala ordenada."`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Guardar en Reglas los términos vacíos y después con solo espacios.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Ninguno de los dos guardados muestra el aviso de cambios guardados.
    - Cada uno muestra el aviso `"Corrige lo marcado en rojo. No se guardó nada."` y un error en el campo de los términos.
    - El error dice `"Escribe los términos y condiciones. Sin ellos nadie puede enviar una solicitud."`.
    - Los términos siguen siendo `"Respetar el horario y dejar la sala ordenada."`.
    - No se agrega ningún registro de cambio.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar los registros de cambio y el administrador.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Alta
7. **Observación QA (Comentario):**
    - Defecto real desde `2aa7fc9` hasta `de79529`, corregido en `2b633d7`: el panel guarda los términos vacíos o con solo espacios, deja un registro de cambio y avisa «1 cambio guardado». Desde `5f55e1f`, el paso 3 del asistente muestra entonces «No puedes enviar la solicitud porque la OEV aún no ha publicado los términos y condiciones.» y nadie puede enviar una solicitud hasta que el administrador vuelva a escribir el texto.
    - Causa: `Parametros.terminos` (`src/configuracion/models.py`) es `TextField(blank=True)`, y `ParametrosForm` (`src/configuracion/forms.py`) no tiene `clean_terminos`.
    - Corrección: agregar `clean_terminos` que rechace el texto vacío tras quitar los espacios, con el aviso «Corrige lo marcado en rojo. No se guardó nada.» y un error en el campo. Quien lo implemente escribe en el caso el texto literal del error.
    - Impacto: un descuido del administrador deja el sistema sin recibir solicitudes, sin aviso en el panel. AC5 lo prohíbe y ADR-G-08 eligió impedirlo en el panel. El bloqueo del asistente es la red de seguridad de US-02 y no cambia.

#### Notas:
> Impide en su origen el caso de los términos vacíos (ADR-G-08), que antes probaba US-02 AC10-006 desde el asistente.
>
> `2b633d7` rechaza los términos vacíos en `Parametros.clean`, y por eso también desde `/admin/`. Los campos 6 y 7 describen el defecto anterior a ese commit: los quita el ciclo siguiente.

### [AC6-001]
> **Firma Implementación:** `test_ac6_001_tope_de_reservas_por_usuario`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Guardar en Reglas un tope de reservas por usuario, distinto del tope mensual de bloques.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El tope de reservas queda guardado y se aplica a las solicitudes nuevas.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar el administrador creado en base de datos.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: no existe el parámetro. Marcado `@pytest.mark.decision_pendiente`: candidato del AC6 sin definir (ADR-G-06). Se prueba como un tope de solicitudes, distinto del tope mensual de bloques, porque ese ya lo prueban AC2-001 (valor por defecto), AC2-002 (edición) y AC7-001 (cómo se aplica, ADR-G-04). Si el equipo decide que es el mismo tope (ADR-04-02), este caso no mide nada propio y se retira.

### [AC6-002]
> **Firma Implementación:** `test_ac6_002_duracion_minima_de_una_reserva`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Guardar en Reglas una duración mínima de reserva.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La duración mínima queda guardada y se aplica al solicitar.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar el administrador creado en base de datos.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: no existe el parámetro. Marcado `@pytest.mark.decision_pendiente`: candidato del AC6 sin definir.

### [AC6-003]
> **Firma Implementación:** `test_ac6_003_periodicidad_de_resolucion`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Guardar en Reglas cada cuánto se resuelven las solicitudes.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La periodicidad queda guardada y el sistema la respeta.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar el administrador creado en base de datos.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: no existe el parámetro. Marcado `@pytest.mark.decision_pendiente`: candidato del AC6 sin definir.

### [AC7-001]
> **Firma Implementación:** `test_ac7_001_limite_de_bloques_por_persona`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada y tope mensual por persona de `1` bloque.
    - Área activa `"Decanatura"` y solicitante con sesión iniciada, con una solicitud aceptada de un bloque en la primera fecha pedible.
    - Validador con sesión iniciada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar como solicitante otra solicitud de un bloque del mismo mes y revisar cómo llega al validador.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La segunda solicitud se registra y llega marcada al validador por superar el tope mensual, que cuenta las pendientes y las aceptadas.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de los clientes HTTP.
    - Eliminar las solicitudes, los registros de cambio, los usuarios y el área de prueba.
    - ===================

#### Notas:
> La segunda solicitud usa otro bloque de la misma fecha, para que caiga siempre en el mismo mes. El tope mensual marca la solicitud y no la rechaza (ADR-G-04). El panel del validador (US-07) va en Ejecución porque el criterio es cómo le llega la solicitud.

### [AC7-002]
> **Firma Implementación:** `test_ac7_002_limite_de_bloques_por_oficina`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada y área activa `"Decanatura"`.
    - Dos solicitantes de `"Decanatura"` con sesión iniciada.
    - Límite mensual de `1` bloque configurado para `"Decanatura"`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar en el mismo mes una solicitud de un bloque de cada solicitante y revisar cómo llega al validador.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La segunda solicitud se registra y llega marcada al validador: el límite suma los bloques pendientes y aceptados de todas las personas del área en el mes calendario.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de los clientes HTTP.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - sin_implementacion

#### Notas:
> Pendiente de implementación: no existe un límite de bloques por área.

### [AC7-003]
> **Firma Implementación:** `test_ac7_003_limite_de_bloques_por_solicitud`

1. **Setup (Precondiciones):**
    - ===================
    - Máximo de `2` bloques por solicitud en la configuración vigente.
    - Área activa `"Decanatura"` y solicitante con sesión iniciada y el asistente abierto.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el paso 1 con los tres primeros bloques de la primera fecha pedible.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El servidor rechaza el paso 1: retorna `200 OK` sin avanzar al paso 2.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar los usuarios y el área de prueba.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Alta
7. **Observación QA (Comentario):**
    - Defecto real desde `dc057b4` hasta hoy (`ca92549`): el máximo de bloques por solicitud se marca en vez de rechazarse. Con el máximo en 2, el paso 1 acepta 3 bloques y la solicitud se registra completa y pendiente. Desde `758fc2d` el paso 3 avisa «Pides 3 bloques y el máximo por solicitud es 2. Puedes enviar la solicitud.» y la solicitud queda con `sobre_bloques_por_solicitud=True`.
    - Causa: `marcas` (`src/solicitudes/services.py`, línea 217) calcula `sobre_bloques_por_solicitud` y `guardar_solicitud_completa` lo guarda como marca; ni el paso 1 (`src/solicitudes/views.py`) ni `guardar_solicitud_completa` rechazan la selección. `SECCIONES` (`src/configuracion/forms.py`) dice «Por encima de este número también llega marcada».
    - Corrección: rechazar en el servidor el paso 1 y `guardar_solicitud_completa` cuando la cantidad supere `max_bloques_solicitud`, con el mensaje que hoy es aviso. Quitar la marca `sobre_bloques_por_solicitud` y su texto en el panel del validador, y corregir el texto de Reglas. La marca del tope mensual queda como está (ADR-G-04).
    - Impacto: AC7 no se cumple y el validador recibe solicitudes que el criterio no admite. Si el equipo reabre ADR-G-04 y elige marcar, AC7 y este caso se reescriben y el defecto desaparece.

#### Notas:
> Vigilar en producción (ADR-G-38): la aplicación todavía no cumple este caso. CI lo omite para no frenar la publicación; en local y en las mediciones se ejecuta y falla.
> El máximo por solicitud se rechaza en el servidor y los topes mensuales se marcan (ADR-G-04). El texto del panel de Reglas todavía dice que la solicitud sobre el máximo «llega marcada». Quien implemente el rechazo agrega aquí el texto literal del error.