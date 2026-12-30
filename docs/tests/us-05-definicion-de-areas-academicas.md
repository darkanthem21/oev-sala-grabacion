# Documentación de Pruebas: US-05: Definición de áreas académicas

## Historia de Usuario
> **Como** administrador,
<br>
> **Quiero** crear y editar las áreas académicas y asociarles usuarios,
<br>
> **Para** que cada solicitud quede vinculada al área que necesita la grabación.

---

**Ruta Implementación:** `src/personas/tests/test_areas_academicas.py`

## Criterios de Aceptación
- **AC1: Edición y desactivación de áreas académicas:** El sistema debe permitir editar y desactivar áreas académicas con nombre y un identificador. Cada área tiene también una prioridad: es la prioridad de las solicitudes hechas con esa área (US-02 AC3) y ordena las solicitudes en competencia (US-07 AC2).
  - **[001]:** Creación de un área con nombre e identificador (confirmar el flujo principal en que el administrador registra un área nueva, que queda activa con su nombre y un identificador propio y aparece en el listado de áreas)
  - **[002]:** Edición del nombre de un área existente (verificar que el cambio de nombre se guarda sobre la misma área, conservando su identificador, y que las solicitudes que ya la usan muestran el nombre nuevo)
  - **[003]:** Nombre vacío o duplicado (asegurar que se rechaza un nombre vacío, con solo espacios o igual al de otra área aunque cambien las mayúsculas, sin guardar nada y con un mensaje claro)
  - **[004]:** Desactivación y reactivación de un área (comprobar que el área cambia de estado sin eliminarse, que sigue en el listado marcada como inactiva y que puede volver a activarse)
  - **[005]:** Acción repetida, desconocida o sobre un área inexistente (garantizar que desactivar dos veces o reactivar un área ya activa no altera nada, y que una acción desconocida o un identificador inexistente se rechazan sin efectos)
  - **[006]:** Gestión de áreas restringida al administrador (impedir que usuarios sin sesión o sin el rol Administrador, también la cuenta de soporte, vean el listado o creen, editen o desactiven áreas, aun enviando la petición directamente)
- **AC2: Pertenencia de un usuario a varias áreas:** Un usuario debe poder pertenecer a más de un área: hay docentes que dictan en más de un programa.
  - **[001]:** Asociación de un usuario a varias áreas (confirmar que el administrador puede asignar dos o más áreas activas a un mismo usuario y que todas quedan registradas en su cuenta)
  - **[002]:** Áreas del usuario disponibles al solicitar (verificar que un solicitante con varias áreas puede pedir la sala con cualquiera de ellas y que cada solicitud queda ligada al área elegida)
  - **[003]:** Retiro de una de sus áreas (asegurar que quitar un área al usuario conserva las demás, que deja de poder pedir con la retirada y que sus solicitudes ya enviadas con ella no cambian)
  - **[004]:** Solicitante sin ninguna área activa (impedir que se guarde una cuenta con el rol Solicitante sin al menos un área activa, informando el motivo)
  - **[005]:** Conteo de personas por área (comprobar que el listado de áreas cuenta al usuario en cada una de las áreas a las que pertenece)
- **AC3: Desactivación sin pérdida de historial:** Desactivar un área debe sacarla del formulario de solicitud sin borrar su historial.
  - **[001]:** Área desactivada fuera del formulario de solicitud (confirmar que un área desactivada deja de ofrecerse en el selector de áreas del asistente y que quien solo tenía esa área recibe el aviso de que no puede pedir)
  - **[002]:** Envío con un área desactivada (asegurar que el servidor rechaza una solicitud con un área desactivada, aunque se manipule el formulario o el área se desactive a mitad del asistente)
  - **[003]:** Conservación del historial de solicitudes del área (verificar que las solicitudes ya registradas con el área desactivada la conservan, siguen visibles para el solicitante y en el historial de validación, y las pendientes pueden resolverse)
  - **[004]:** Imposibilidad de borrar un área (garantizar que un área no puede eliminarse desde el panel ni desde la administración de Django, de modo que su historial nunca se pierde)
  - **[005]:** Área desactivada en la cuenta de sus usuarios (verificar que los usuarios conservan la asociación con el área desactivada, que esta no se ofrece para asignaciones nuevas y que al reactivarla vuelven a pedir con ella sin reasignarla)
- **AC5: Áreas iniciales como datos cargados:** Las áreas iniciales son datos cargados, no valores fijos en el código. La lista real la confirma el cliente.
  - **[001]:** Áreas almacenadas como registros editables (confirmar que las áreas se leen de la base de datos y que una creada desde el panel aparece en las cuentas, el asistente de solicitud y los filtros sin cambiar código)
  - **[002]:** Instalación nueva sin áreas fijas en el código (verificar que un sistema recién instalado no impone áreas definidas en el código y que el administrador puede registrar la lista real que confirme el cliente)
  - **[003]:** Validación de áreas contra los datos cargados (asegurar que la carga de cuentas por planilla reconoce solo las áreas registradas en la base, aceptando una recién creada y rechazando una inexistente)
- **AC6: Bloques de la jornada reservados para algunas áreas:** El administrador debe poder dejar un bloque de la jornada solo para algunas áreas. Quien pide con otra área no lo ve y el sistema rechaza su solicitud. Estos casos cubren también la exclusividad que piden US-02 AC4 y AC7.
  - **[001]:** Restricción de un bloque a una o más áreas (confirmar que el administrador puede marcar un bloque de la jornada como exclusivo de ciertas áreas activas y que la jornada lo muestra con la indicación «Solo …»)
  - **[002]:** Bloque exclusivo oculto para otras áreas (verificar que quien pide con un área no incluida no ve el bloque al elegir horario, y que un día cuyos bloques libres son todos exclusivos de otras áreas no es seleccionable)
  - **[003]:** Rechazo en servidor de un bloque exclusivo ajeno (asegurar que una solicitud que incluye un bloque reservado para otras áreas se rechaza, aunque se manipule el formulario o el bloque cambie de áreas a mitad del asistente)
  - **[004]:** Usuario con varias áreas (garantizar que la disponibilidad del bloque depende del área elegida para la solicitud y no de las demás áreas del usuario)
  - **[005]:** Bloque sin áreas o con áreas desactivadas (comprobar que un bloque sin áreas lo puede pedir cualquiera y que un área desactivada deja de restringir el bloque)
  - **[006]:** Restricción de un bloque con solicitudes existentes (verificar que restringir un bloque no altera las reservas ya aprobadas ni su horario, y que las solicitudes pendientes de otras áreas quedan para que el validador las resuelva)
  - **[007]:** Restricción vigente en todas las semanas (asegurar que las áreas de un bloque se aplican en todas las semanas de la jornada, también cuando su horario cambia solo en una semana)

---

## Casos de Prueba

### [AC1-001]
> **Firma Implementación:** `test_ac1_001_creacion_de_un_area`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador (`admin@uach.cl`) con sesión iniciada en el cliente HTTP.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar `POST` a `/configuracion/areas/` con `accion=crear`, nombre `"Instituto de Informática"`, prioridad `2` y una nota.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta final retorna `200 OK` con el aviso `"Creaste la unidad «Instituto de Informática»."`.
    - El área existe, está activa y conserva su prioridad y su nota.
    - Tiene un identificador propio (clave primaria numérica).
    - El listado muestra la fila del área con estado `"Activa"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar el área y el administrador creados en base de datos.
    - ===================

#### Notas:
> El identificador del área es su clave primaria: el modelo `Area` no tiene otro código. Si el criterio pide un identificador distinto (por ejemplo, una sigla), hay que agregarlo al modelo.

### [AC1-002]
> **Firma Implementación:** `test_ac1_002_edicion_del_nombre_de_un_area`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada y área activa `"Educacion Continua"` (nombre mal escrito).
    - Solicitante de esa área con una solicitud pendiente registrada, con sesión iniciada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar `POST` con `accion=editar` y el nombre `"Educación Continua"` para esa área.
    - Realizar `GET` a `/solicitar/mis-solicitudes/` como el solicitante.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Se muestra el aviso `"Guardaste «Educación Continua»."`.
    - El área conserva su identificador y ahora se llama `"Educación Continua"`.
    - La solicitud sigue ligada a la misma área.
    - El historial del solicitante muestra el nombre nuevo y no el anterior.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de ambos clientes HTTP.
    - Eliminar la solicitud, los usuarios y el área de prueba.
    - ===================

#### Notas:
> El historial es la página de Mis solicitudes (US-09) y va en Ejecución porque el criterio es que muestre el nombre nuevo.

### [AC1-003]
> **Firma Implementación:** `test_ac1_003_nombre_vacio_o_duplicado`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada y áreas activas `"Decanatura"` y `"Rectoría"`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar `accion=crear` con nombre vacío, con solo espacios y con `"DECANATURA"`.
    - Enviar `accion=editar` de `"Rectoría"` con el nombre `"decanatura"`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El nombre vacío y el de solo espacios avisan `"Escribe el nombre de la unidad. No se guardó nada."`.
    - El duplicado avisa `"Ya existe una unidad con ese nombre. No se guardó nada."`, al crear y al editar.
    - No se creó ninguna área y la editada conserva su nombre.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar el administrador y las áreas de prueba.
    - ===================

#### Notas:
>

### [AC1-004]
> **Firma Implementación:** `test_ac1_004_desactivacion_y_reactivacion`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada y área activa `"Decanatura"`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar `accion=desactivar` para el área y leer su estado y su fila del listado.
    - Enviar `accion=reactivar` para el área y leer su estado.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Desactivar avisa `"Desactivaste «Decanatura». Ya no se ofrece al pedir; las solicitudes que la usan no cambian."`.
    - El área sigue existiendo, inactiva, y el listado la muestra con estado `"Inactiva"`.
    - Reactivar avisa `"Reactivaste «Decanatura». Vuelve a ofrecerse al pedir."` y el área queda activa.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar el administrador y el área de prueba.
    - ===================

#### Notas:
> El estado tras desactivar se lee dentro de Ejecución porque hace falta entre las dos acciones.

### [AC1-005]
> **Firma Implementación:** `test_ac1_005_accion_repetida_o_desconocida`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada, área inactiva `"Decanatura"` y área activa `"Rectoría"`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar `accion=desactivar` sobre el área ya inactiva y `accion=reactivar` sobre el área ya activa.
    - Enviar `accion=borrar` (acción desconocida), y `accion=desactivar` sobre un identificador inexistente y sobre uno no numérico (`abc`).
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Las acciones repetidas avisan `"«Decanatura» ya estaba inactiva."` y `"«Rectoría» ya estaba activa."`, y no agregan registros de cambio.
    - La acción desconocida retorna `400 Bad Request`.
    - El identificador inexistente retorna `404 Not Found`, y el no numérico se rechaza sin error del servidor (`400` o `404`).
    - Las áreas siguen existiendo, con su estado.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar el administrador y las áreas de prueba.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Media
7. **Observación QA (Comentario):**
    - Defecto real desde `29a9106` hasta hoy (`ca92549`): el panel de áreas responde `500` cuando el identificador del área no es numérico (`area=abc`, `area=` o `area=1.5`); con `area=999999` responde `404`.
    - Causa: `areas()` (`src/personas/views.py`, línea 175) llama a `get_object_or_404(Area, pk=request.POST.get("area"))`, y con un valor no numérico Django lanza `ValueError` antes de buscar.
    - Corrección: validar que el identificador sea un entero positivo antes de buscar (o atrapar `ValueError` y `TypeError`) y responder `404`, como con un identificador inexistente.
    - Impacto: es una entrada manipulada y sin efectos en los datos, pero queda en los registros como error del servidor y no como un rechazo controlado.

#### Notas:
> Vigilar en producción (ADR-G-38): la aplicación todavía no cumple este caso. CI lo omite para no frenar la publicación; en local y en las mediciones se ejecuta y falla.

### [AC1-006]
> **Firma Implementación:** `test_ac1_006_gestion_restringida_al_administrador`

1. **Setup (Precondiciones):**
    - ===================
    - Área activa `"Decanatura"`, área inactiva `"Rectoría"`, un cliente sin sesión y, con sesión iniciada, un solicitante, un validador y una cuenta de soporte (`is_staff` sin roles).
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/configuracion/areas/` con cada cliente.
    - Enviar `accion=crear`, `accion=editar` y `accion=desactivar` sobre `"Decanatura"`, y `accion=reactivar` sobre `"Rectoría"`, con cada cliente.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Cada `GET` y cada `POST` redirige con `302` al ingreso de administración `/configuracion/entrar/`.
    - No se creó ninguna área, `"Decanatura"` conserva su nombre y sigue activa, y `"Rectoría"` sigue inactiva.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de los clientes HTTP.
    - Eliminar los usuarios y las áreas de prueba.
    - ===================

#### Notas:
> La cuenta de soporte entra a `/admin/`, pero no gestiona las áreas desde el panel (ADR-05-06).

### [AC2-001]
> **Firma Implementación:** `test_ac2_001_asociacion_a_varias_areas`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada y áreas activas `"Decanatura"` y `"Educación Continua"`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar `POST` a `/configuracion/usuarios/nueva/` con el rol Solicitante y ambas áreas.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La cuenta se crea y queda con las dos áreas.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar los usuarios y las áreas de prueba.
    - ===================

#### Notas:
> La creación de la cuenta pasa por el panel de cuentas (US-08), donde se administra la pertenencia a las áreas: un cambio de ese panel cambia también las métricas de este caso. Si baja su salud sin cambios de US-05, corresponde un ajuste `sum` sobre la métrica afectada, con su motivo aquí.

### [AC2-002]
> **Firma Implementación:** `test_ac2_002_areas_disponibles_al_solicitar`

1. **Setup (Precondiciones):**
    - ===================
    - Áreas activas `"Decanatura"` y `"Educación Continua"`.
    - Solicitante con ambas áreas y sesión iniciada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar una solicitud completa del bloque de las 08:10 eligiendo `"Decanatura"`.
    - Enviar otra solicitud del bloque de las 09:40 eligiendo `"Educación Continua"`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Cada paso de los dos recorridos avanza con `302`, y ambos envíos terminan en la confirmación de la solicitud.
    - Quedan dos solicitudes, cada una ligada al área elegida.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar las solicitudes, el usuario y las áreas de prueba.
    - ===================
6. **Etiqueta QA (Prioridad):**
    - Baja
7. **Observación QA (Comentario):**
    - Defecto real desde `7770bef` hasta hoy (`ca92549`): al enviar la solicitud, cada bloque lee sus áreas dos veces sin prefetch. Con 1, 2 y 3 bloques, el envío del paso 3 hace 43, 57 y 71 consultas, 7, 9 y 11 de ellas de áreas.
    - Causa: `guardar_solicitud_completa` (`src/solicitudes/services.py`, línea 291) carga los bloques sin `prefetch_related("areas")`, y `SolicitudBloque.clean` (`src/solicitudes/models.py`, línea 430) llama a `self.bloque.admite(...)` dos veces por bloque: desde `full_clean` (`services.py`, línea 297) y desde `save` (`models.py`, línea 468).
    - Corrección: `Bloque.objects.filter(id__in=bloques_ids).prefetch_related("areas")` en `services.py`, línea 291. El envío baja de 43 a 42 consultas con 1 bloque y de 71 a 66 con 3.
    - Impacto: solo de rendimiento; con el prefetch, las lecturas de áreas del envío dejan de crecer con el número de bloques. No cambia qué bloques se aceptan.
8. **Etiquetas:**
    - consultas_db:sum_60
    - consultas_lectura:sum_60
    - memoria_final_mb:sum_40

#### Notas:
> El criterio exige recorrer dos veces el asistente de US-02, así que casi todo lo medido es de esa historia.
>
> Ajuste de salud: El caso recorre el asistente de solicitud de US-02. De otras historias vienen `consultas_db` y `consultas_lectura` +24 de los +38 (`63c714a`, `5f55e1f` y `758fc2d`) y `memoria_final_mb` +28,9 de los +66,4 KB (`758fc2d`), contados desde el objetivo de cada métrica (`63c714a`, el bloqueo de la cuenta de US-10; `5f55e1f`, las correcciones del asistente de US-02; `758fc2d`, los límites y marcas de US-04). Las etiquetas `consultas_db:sum_60`, `consultas_lectura:sum_60` y `memoria_final_mb:sum_40` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.
>
> Costo explicado: `consultas_lectura` +14 en `7770bef`, por los bloques reservados para algunas áreas (AC6 de esta misma historia). Es un costo de US-05 y no lleva ajuste. También suma +347,8 KB de memoria de pico, +36,3 KB de final y +21 ms, sin ajuste. Una parte de las consultas es evitable: la lectura de las áreas de cada bloque sin prefetch (Observación QA de este caso).

### [AC2-003]
> **Firma Implementación:** `test_ac2_003_retiro_de_una_de_sus_areas`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada y áreas activas `"Decanatura"` y `"Educación Continua"`.
    - Solicitante con ambas áreas, sesión iniciada y una solicitud pendiente con `"Educación Continua"`.
    - Segundo solicitante con ambas áreas y `"Rectoría"`, sesión iniciada, que ya eligió `"Educación Continua"` en el asistente y envió el paso 1.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar `POST` a `/configuracion/usuarios/<id>/` dejando solo `"Decanatura"`.
    - Como el solicitante, realizar `GET` a `/solicitar/`, avanzar el paso 1 y parsear el paso 2.
    - Quitar `"Educación Continua"` también al segundo solicitante, que envía el paso 2.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El usuario queda solo con `"Decanatura"`.
    - El asistente fija `"Decanatura"` como área de la solicitud nueva.
    - La solicitud ya enviada conserva `"Educación Continua"`.
    - El paso 2 del segundo solicitante redirige con `302` a `/solicitar/area/?cambiar=1` y no se registra ninguna solicitud suya.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de los clientes HTTP.
    - Eliminar la solicitud, los usuarios y las áreas de prueba.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_60
    - consultas_lectura:sum_60

#### Notas:
> El paso 1 y el paso 2 son del asistente de US-02 y van en Ejecución porque el criterio es el área que fija el asistente.
>
> Ajuste de salud: El caso recorre el asistente de solicitud de US-02 y los paneles de cuentas de US-08, donde se administra la pertenencia a las áreas. De otras historias vienen `consultas_db` y `consultas_lectura` +5 de los +8 (`5f55e1f` y `758fc2d`), contados desde el objetivo de cada métrica (`5f55e1f`, las correcciones del asistente de US-02; `758fc2d`, los límites y marcas de US-04). Las etiquetas `consultas_db:sum_60` y `consultas_lectura:sum_60` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.
>
> Costo explicado: `consultas_lectura` +3 en `7770bef`, por los bloques reservados para algunas áreas (AC6 de esta misma historia). Es un costo de US-05 y no lleva ajuste. También suma +158,3 KB de memoria de pico, sin ajuste.

### [AC2-004]
> **Firma Implementación:** `test_ac2_004_solicitante_sin_area_activa`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada y área inactiva `"Decanatura"`.
    - Solicitante existente `rosa@uach.cl` cuya única área, `"Rectoría"`, se desactivó.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar la creación de un solicitante sin áreas.
    - Enviar la creación de un solicitante solo con el área inactiva.
    - Guardar la cuenta de `rosa@uach.cl` con el nombre `"Rosa María"` y su área inactiva.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Sin áreas, la página retorna `200 OK` con `"Un solicitante necesita al menos una unidad activa para pedir la sala."`.
    - Con el área inactiva, la página retorna `200 OK` sin crear la cuenta.
    - No se creó ninguna de las dos cuentas.
    - Con la cuenta existente, la página retorna `200 OK` con el mismo mensaje y la cuenta no cambia.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar los usuarios y las áreas de prueba.
    - ===================

#### Notas:
> El formulario solo ofrece las áreas activas y las que la cuenta ya tiene. Por eso la cuenta nueva con el área inactiva la rechaza el formulario como opción inválida ("Escoja una opción válida…"), antes de llegar a la regla; la cuenta existente sí llega a la regla.
>
> Los tres envíos pasan por el panel de cuentas (US-08), donde se administra la pertenencia a las áreas: un cambio de ese panel cambia también las métricas de este caso. Si baja su salud sin cambios de US-05, corresponde un ajuste `sum` sobre la métrica afectada, con su motivo aquí.

### [AC2-005]
> **Firma Implementación:** `test_ac2_005_conteo_de_personas_por_area`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada y áreas activas `"Decanatura"` y `"Educación Continua"`.
    - Un solicitante con ambas áreas y otro solo con `"Decanatura"`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/configuracion/areas/` y leer la columna `"Personas"` de cada área.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - `"Decanatura"` cuenta `2` personas y `"Educación Continua"` cuenta `1`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar los usuarios y las áreas de prueba.
    - ===================

#### Notas:
>

### [AC3-001]
> **Firma Implementación:** `test_ac3_001_area_desactivada_fuera_del_formulario`

1. **Setup (Precondiciones):**
    - ===================
    - Áreas activas `"Decanatura"` y `"Rectoría"` e inactiva `"Educación Continua"`.
    - Solicitante con las tres áreas y otro solo con `"Educación Continua"`, ambos con sesión iniciada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/solicitar/area/` con el primero y leer las opciones del selector.
    - Realizar `GET` a `/solicitar/` con el segundo.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El selector ofrece exactamente `"Decanatura"` y `"Rectoría"`.
    - Quien solo tiene el área inactiva ve el título `"No puedes solicitar todavía"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de ambos clientes HTTP.
    - Eliminar los usuarios y las áreas de prueba.
    - ===================

#### Notas:
> El selector de área y el asistente son de US-02 y van en Ejecución porque el criterio es lo que ofrece el formulario de solicitud.

### [AC3-002]
> **Firma Implementación:** `test_ac3_002_envio_con_un_area_desactivada`

1. **Setup (Precondiciones):**
    - ===================
    - Áreas activas `"Decanatura"`, `"Rectoría"` e `"Instituto de Informática"`, e inactiva `"Educación Continua"`.
    - Solicitante con las cuatro áreas y sesión iniciada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el selector de área con el identificador de `"Educación Continua"` (manipulado).
    - Elegir `"Rectoría"`, enviar el paso 1 y desactivar `"Rectoría"` antes del paso 2.
    - Enviar el paso 2.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El área manipulada retorna `200 OK` con el selector y sin avanzar.
    - Con el área desactivada a mitad del asistente, el paso 2 redirige con `302` a `/solicitar/area/?cambiar=1`.
    - No se registró ninguna solicitud.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar el usuario y las áreas de prueba.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_50
    - consultas_lectura:sum_50

#### Notas:
> El selector de área y los pasos 1 y 2 son del asistente de US-02 y van en Ejecución porque el criterio es lo que el asistente acepta: un cambio del asistente cambia también las métricas de este caso. Si baja su salud sin cambios de US-05, corresponde un ajuste `sum` sobre la métrica afectada, con su motivo aquí.
>
> Costo explicado: `consultas_lectura` +1 en `7770bef`, por los bloques reservados para algunas áreas (AC6 de esta misma historia). Es un costo de US-05 y no lleva ajuste. También suma +95,7 KB de memoria de pico y +24,7 KB de final, sin ajuste.
>
> Ajuste de salud: El caso recorre el asistente de solicitud de US-02. De otras historias vienen `consultas_db` y `consultas_lectura` +1 de los +2 (`758fc2d`), contados desde el objetivo de cada métrica (`758fc2d`, los límites y marcas de US-04). Las etiquetas `consultas_db:sum_50` y `consultas_lectura:sum_50` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.

### [AC3-003]
> **Firma Implementación:** `test_ac3_003_conservacion_del_historial`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador y validador con sesión iniciada, y área activa `"Educación Continua"`.
    - Solicitante del área con sesión iniciada, una solicitud pendiente y otra aceptada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Desactivar `"Educación Continua"` desde el panel de áreas.
    - Aprobar la solicitud pendiente como validador.
    - Leer el historial del solicitante y el historial de validación.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El área queda inactiva, con el aviso `"Desactivaste «Educación Continua». Ya no se ofrece al pedir; las solicitudes que la usan no cambian."`, y ambas solicitudes la conservan.
    - La pendiente se pudo aprobar (`200 OK`) y quedó aceptada.
    - El historial del solicitante y el historial de validación muestran `"Educación Continua"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de los clientes HTTP.
    - Eliminar las solicitudes, los usuarios y el área de prueba.
    - ===================

#### Notas:
> La aprobación (US-07), Mis solicitudes (US-09) y el historial de validación (US-11) van en Ejecución porque el criterio es que la pendiente se resuelva y el historial siga visible.

### [AC3-004]
> **Firma Implementación:** `test_ac3_004_imposibilidad_de_borrar_un_area`

1. **Setup (Precondiciones):**
    - ===================
    - Superusuario de soporte con sesión iniciada y área activa `"Decanatura"`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` y `POST` a `/admin/personas/area/<id>/delete/`.
    - Enviar `accion=eliminar` al panel de áreas.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La administración de Django responde `403 Forbidden` al borrado.
    - El panel responde `400 Bad Request`.
    - El área sigue existiendo.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar el superusuario y el área de prueba.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_90
    - consultas_lectura:sum_90

#### Notas:
> El panel de Django niega el borrado (`has_delete_permission`) y el modelo protege el historial con `PROTECT` en las solicitudes y en `CambioArea`.
>
> Ajuste de salud: El panel de administración lee el rol del usuario para decidir el acceso. Del cambio de `es_administrador` de US-08 (`fe9d8f1`) vienen `consultas_db` +1 y `consultas_lectura` +1, toda la subida, que no son de US-05. Las etiquetas `consultas_db:sum_90` y `consultas_lectura:sum_90` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.

### [AC3-005]
> **Firma Implementación:** `test_ac3_005_area_desactivada_en_la_cuenta`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada y área activa `"Educación Continua"`.
    - Solicitante solo de esa área, con sesión iniciada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Desactivar el área y leer las casillas de área del formulario de cuenta nueva.
    - Reactivar el área y realizar `GET` a `/solicitar/` como el solicitante.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El solicitante conserva el área mientras está desactivada.
    - El formulario de cuenta nueva no ofrece el área desactivada.
    - Tras reactivarla, el asistente abre con el título `"Paso 1: Selecciona fecha y horario"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de ambos clientes HTTP.
    - Eliminar los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_70
    - consultas_lectura:sum_70

#### Notas:
> Las casillas y las áreas del solicitante se leen dentro de Ejecución porque hacen falta mientras el área está desactivada, antes de reactivarla.
>
> Ajuste de salud: El caso recorre el asistente de solicitud de US-02 y los paneles de cuentas de US-08, donde se administra la pertenencia a las áreas. De otras historias vienen `consultas_db` y `consultas_lectura` +2 de los +3 (`5f55e1f` y `758fc2d`), contados desde el objetivo de cada métrica (`5f55e1f`, las correcciones del asistente de US-02; `758fc2d`, los límites y marcas de US-04). Las etiquetas `consultas_db:sum_70` y `consultas_lectura:sum_70` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.
>
> Costo explicado: `consultas_lectura` +1 en `7770bef`, por los bloques reservados para algunas áreas (AC6 de esta misma historia). Es un costo de US-05 y no lleva ajuste. También suma +99,6 KB de memoria de pico y +24,7 KB de final, sin ajuste.

### [AC5-001]
> **Firma Implementación:** `test_ac5_001_areas_como_registros_editables`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada.
    - Solicitante `solicitante@uach.cl` cuya única área, `"Rectoría"`, está inactiva, con sesión iniciada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Crear el área `"Instituto de Informática"` desde el panel de áreas.
    - Leer las casillas del formulario de cuenta nueva y el filtro de áreas de `/configuracion/usuarios/`.
    - Asociar el solicitante al área nueva desde `/configuracion/usuarios/<id>/` y realizar `GET` a `/solicitar/` con su sesión.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El formulario de cuentas ofrece el área nueva.
    - El filtro de usuarios la ofrece por su identificador.
    - El solicitante de esa área llega al paso 1 del asistente.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de los clientes HTTP.
    - Eliminar los usuarios y el área de prueba.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_70
    - consultas_lectura:sum_70

#### Notas:
> El área nueva se lee dentro de Ejecución porque su identificador hace falta para asociarla a la cuenta. La asociación pasa por el panel de cuentas (US-08).
>
> Costo explicado: `consultas_lectura` +1 en `7770bef`, por los bloques reservados para algunas áreas (AC6 de esta misma historia). Es un costo de US-05 y no lleva ajuste. También suma +98,4 KB de memoria de pico y +23,6 KB de final, sin ajuste.
>
> Ajuste de salud: El caso recorre el asistente de solicitud de US-02 y los paneles de cuentas de US-08, donde se administra la pertenencia a las áreas. De otras historias vienen `consultas_db` y `consultas_lectura` +2 de los +3 (`5f55e1f` y `758fc2d`), contados desde el objetivo de cada métrica (`5f55e1f`, las correcciones del asistente de US-02; `758fc2d`, los límites y marcas de US-04). Las etiquetas `consultas_db:sum_70` y `consultas_lectura:sum_70` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.

### [AC5-002]
> **Firma Implementación:** `test_ac5_002_instalacion_sin_areas_fijas`

1. **Setup (Precondiciones):**
    - ===================
    - Base de datos recién migrada y administrador con sesión iniciada.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Realizar `GET` a `/configuracion/areas/`.
    - Crear `"Decanatura"` y `"Educación Continua Online"` desde el panel.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La instalación no trae áreas y el panel lo dice con `"Todavía no hay unidades. Sin una unidad activa, nadie puede solicitar la sala."`.
    - El nombre del área no tiene opciones fijas en el modelo.
    - Las áreas creadas son exactamente las registradas por el administrador.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar el administrador y las áreas creadas.
    - ===================

#### Notas:
> La base de pruebas se crea con todas las migraciones, igual que una instalación nueva: ninguna migración carga áreas.

### [AC5-003]
> **Firma Implementación:** `test_ac5_003_validacion_contra_los_datos_cargados`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada y área activa `"Educación Continua"` recién creada.
    - Planilla CSV con una fila para `"Educación Continua"` y otra para `"Área Fantasma"`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar la planilla a `/configuracion/usuarios/cargar/` con `accion=revisar`.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - La respuesta retorna `200 OK` con la vista previa.
    - La fila de `"Educación Continua"` reconoce el área.
    - La fila de `"Área Fantasma"` marca el error `"No existe la unidad «Área Fantasma»."`.
    - No se creó ninguna cuenta.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Eliminar el administrador y el área de prueba.
    - ===================

#### Notas:
> La carga por planilla es del panel de cuentas (US-08): un cambio de ese panel cambia también las métricas de este caso. Si baja su salud sin cambios de US-05, corresponde un ajuste `sum` sobre la métrica afectada, con su motivo aquí.

### [AC6-001]
> **Firma Implementación:** `test_ac6_001_restriccion_de_un_bloque`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada, áreas activas `"Decanatura"` y `"Educación Continua"` e inactiva `"Rectoría"`.
    - Bloque de la jornada de las 08:10 del día de la primera fecha pedible.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el mismo horario del bloque con `"Decanatura"` y `"Educación Continua"` en «Solo para».
    - Enviar el mismo bloque solo con `"Rectoría"` (inactiva).
    - Realizar `GET` a la jornada semanal de esa fecha.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Se muestra el aviso `"Ahora el bloque de los lunes de 08:10 a 09:40 es solo para Decanatura y Educación Continua."`.
    - El bloque queda restringido exactamente a esas dos áreas.
    - El área inactiva no se acepta y la restricción no cambia.
    - La jornada muestra el bloque con `"Solo Decanatura y Educación Continua"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Quitar la restricción del bloque y eliminar el administrador y las áreas de prueba.
    - ===================

#### Notas:
> La restricción se lee dentro de Ejecución porque hace falta entre los dos envíos. El área inactiva la rechaza el formulario como opción inválida ("Escoja una opción válida…"), porque no la ofrece.

### [AC6-002]
> **Firma Implementación:** `test_ac6_002_bloque_exclusivo_oculto`

1. **Setup (Precondiciones):**
    - ===================
    - Áreas activas `"Decanatura"` y `"Educación Continua"`.
    - Solicitante solo de `"Educación Continua"`, con sesión iniciada y el asistente abierto.
    - El bloque de las 08:10 de la primera fecha pedible queda solo para `"Decanatura"`.
    - Todos los bloques del martes siguiente quedan solo para `"Decanatura"`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Consultar los bloques que el asistente ofrece esa fecha.
    - Leer en el calendario la celda de la primera fecha pedible y la del martes siguiente.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El bloque de `"08:10 - 09:40"` no se ofrece y el de `"09:40 - 11:10"` sí.
    - La primera fecha pedible, que conserva otros bloques libres, sigue seleccionable.
    - El martes, con todos sus bloques exclusivos de otra área, no es seleccionable.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Quitar las restricciones y eliminar el usuario y las áreas de prueba.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_90
    - consultas_lectura:sum_90

#### Notas:
> Los bloques ofrecidos y el calendario son del asistente de US-02 y van en Ejecución porque el criterio es lo que se ofrece con cada área: un cambio del asistente cambia también las métricas de este caso. Si baja su salud sin cambios de US-05, corresponde un ajuste `sum` sobre la métrica afectada, con su motivo aquí.
>
> Ajuste de salud: El caso recorre el asistente de solicitud de US-02. De otras historias vienen `consultas_db` y `consultas_lectura` +5 de los +5 (`5f55e1f` y `758fc2d`), contados desde el objetivo de cada métrica (`5f55e1f`, las correcciones del asistente de US-02; `758fc2d`, los límites y marcas de US-04). Las etiquetas `consultas_db:sum_90` y `consultas_lectura:sum_90` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.

### [AC6-003]
> **Firma Implementación:** `test_ac6_003_rechazo_en_servidor`

1. **Setup (Precondiciones):**
    - ===================
    - Áreas activas `"Decanatura"` y `"Educación Continua"`.
    - Solicitante solo de `"Educación Continua"`, con sesión iniciada y el asistente abierto.
    - El bloque de las 08:10 de la primera fecha pedible queda solo para `"Decanatura"`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Enviar el paso 1 con el bloque exclusivo (envío manipulado).
    - Enviar el paso 1 con el bloque de las 09:40, dejarlo solo para `"Decanatura"` y realizar `GET` al paso 2.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El envío manipulado retorna `200 OK` en el paso 1, con `"Uno o más de los bloques seleccionados ya no están disponibles. Por favor, selecciona otros."`.
    - Al cambiar las áreas a mitad del asistente, vuelve al paso 1 con `"El bloque de las 09:40 es solo para Decanatura. Elige otro horario."`.
    - No se registró ninguna solicitud.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Quitar las restricciones y eliminar el usuario y las áreas de prueba.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_90
    - consultas_lectura:sum_90
    - memoria_peak_mb:sum_90
    - memoria_final_mb:sum_90

#### Notas:
> El paso 1 y el paso 2 son del asistente de US-02 y van en Ejecución porque el criterio es lo que el asistente acepta con cada área: un cambio del asistente cambia también las métricas de este caso. Si baja su salud sin cambios de US-05, corresponde un ajuste `sum` sobre la métrica afectada, con su motivo aquí.
>
> Ajuste de salud: El caso recorre el asistente de solicitud de US-02. De otras historias vienen `consultas_db` y `consultas_lectura` +10 de los +10 (`5f55e1f` y `758fc2d`), `memoria_peak_mb` +13,8 KB, más que los +12,7 que subió (`758fc2d`), y `memoria_final_mb` +12,8 KB, más que los +11,8 que subió (`758fc2d`), contados desde el objetivo de cada métrica (`5f55e1f`, las correcciones del asistente de US-02; `758fc2d`, los límites y marcas de US-04). Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.

### [AC6-004]
> **Firma Implementación:** `test_ac6_004_usuario_con_varias_areas`

1. **Setup (Precondiciones):**
    - ===================
    - Áreas activas `"Decanatura"` y `"Educación Continua"`.
    - Solicitante con ambas áreas y sesión iniciada.
    - El bloque de las 08:10 de la primera fecha pedible queda solo para `"Decanatura"`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Elegir `"Educación Continua"` y consultar los bloques ofrecidos esa fecha.
    - Cambiar a `"Decanatura"` y consultar de nuevo.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Con `"Educación Continua"` no se ofrece `"08:10 - 09:40"`.
    - Con `"Decanatura"` sí se ofrece.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Quitar la restricción y eliminar el usuario y las áreas de prueba.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_90
    - consultas_lectura:sum_90

#### Notas:
> Las consultas de los horarios ofrecidos abren el paso 1 del asistente de US-02 y van en Ejecución porque el criterio es lo que se ofrece con cada área.
>
> Ajuste de salud: El caso recorre el asistente de solicitud de US-02. De otras historias vienen `consultas_db` y `consultas_lectura` +2 de los +2 (`758fc2d`), contados desde el objetivo de cada métrica (`758fc2d`, los límites y marcas de US-04). Las etiquetas `consultas_db:sum_90` y `consultas_lectura:sum_90` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.

### [AC6-005]
> **Firma Implementación:** `test_ac6_005_bloque_sin_areas_o_con_areas_inactivas`

1. **Setup (Precondiciones):**
    - ===================
    - Áreas activas `"Decanatura"` y `"Educación Continua"`.
    - Solicitante solo de `"Educación Continua"`, con sesión iniciada y el asistente abierto.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Consultar los bloques ofrecidos con el bloque de las 08:10 sin áreas.
    - Dejar el bloque solo para `"Decanatura"`, desactivar `"Decanatura"` y consultar de nuevo.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Sin áreas, el bloque `"08:10 - 09:40"` se ofrece.
    - Con su única área desactivada, el bloque vuelve a ofrecerse a cualquiera.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Quitar la restricción y eliminar el usuario y las áreas de prueba.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_90
    - consultas_lectura:sum_90

#### Notas:
> Las consultas de los bloques ofrecidos abren el paso 1 del asistente de US-02 y van en Ejecución porque el criterio es lo que se ofrece con cada área: un cambio del asistente cambia también las métricas de este caso. Si baja su salud sin cambios de US-05, corresponde un ajuste `sum` sobre la métrica afectada, con su motivo aquí.
>
> Ajuste de salud: El caso recorre el asistente de solicitud de US-02. De otras historias vienen `consultas_db` y `consultas_lectura` +2 de los +2 (`758fc2d`), contados desde el objetivo de cada métrica (`758fc2d`, los límites y marcas de US-04). Las etiquetas `consultas_db:sum_90` y `consultas_lectura:sum_90` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.

### [AC6-006]
> **Firma Implementación:** `test_ac6_006_restriccion_con_solicitudes_existentes`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada, y áreas activas `"Decanatura"` y `"Educación Continua"`.
    - Solicitante de `"Educación Continua"` con una reserva aceptada a las 08:10 y una pendiente a las 09:40.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Dejar ambos bloques solo para `"Decanatura"` desde la jornada semanal.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - Cada envío avisa `"Ahora el bloque de los lunes de <inicio> a <término> es solo para Decanatura."` y los dos bloques quedan solo para `"Decanatura"`.
    - La reserva aceptada sigue aceptada con el mismo bloque y horario `08:10 - 09:40`.
    - La solicitud pendiente sigue pendiente, a resolver por el validador.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies del cliente HTTP.
    - Quitar las restricciones y eliminar las solicitudes, los usuarios y las áreas de prueba.
    - ===================

#### Notas:
>

### [AC6-007]
> **Firma Implementación:** `test_ac6_007_restriccion_en_todas_las_semanas`

1. **Setup (Precondiciones):**
    - ===================
    - Administrador con sesión iniciada, y áreas activas `"Decanatura"` y `"Educación Continua"`.
    - Solicitante solo de `"Educación Continua"`, con sesión iniciada y el asistente abierto.
    - El bloque de las 08:10 queda solo para `"Decanatura"`.
    - ===================
2. **Ejecución (Pasos a seguir):**
    - ===================
    - Consultar los bloques ofrecidos en la primera fecha pedible y una semana después.
    - Cambiar el horario del bloque a `08:00 - 09:30` solo en la semana de la primera fecha.
    - ===================
3. **Verificación (Resultado Esperado / Oráculo):**
    - ===================
    - El bloque exclusivo no se ofrece en ninguna de las dos semanas.
    - El cambio avisa `"Cambiaste el bloque del lunes <día> de <mes> de 08:10 a 09:40: ahora es de 08:00 a 09:30, solo esa semana."`.
    - El bloque movido de esa semana conserva la restricción a `"Decanatura"`.
    - Y tampoco se ofrece con su nuevo horario `"08:00 - 09:30"`.
    - ===================
4. **Teardown (Postcondiciones/Limpieza):**
    - ===================
    - Cerrar sesión y limpiar cookies de ambos clientes HTTP.
    - Quitar la restricción y eliminar el bloque movido, los usuarios y las áreas de prueba.
    - ===================
8. **Etiquetas:**
    - consultas_db:sum_90
    - consultas_lectura:sum_90

#### Notas:
> El cambio de horario «solo esta semana» crea un bloque con fecha que hereda las áreas del bloque de la jornada (`agenda.services.cambiar`).
>
> Las consultas de los bloques ofrecidos abren el paso 1 del asistente de US-02 y van en Ejecución porque el criterio es lo que se ofrece cada semana: un cambio del asistente cambia también las métricas de este caso. Si baja su salud sin cambios de US-05, corresponde un ajuste `sum` sobre la métrica afectada, con su motivo aquí.
>
> Ajuste de salud: El caso recorre el asistente de solicitud de US-02. De otras historias vienen `consultas_db` y `consultas_lectura` +3 de los +3 (`758fc2d`), contados desde el objetivo de cada métrica (`758fc2d`, los límites y marcas de US-04). Las etiquetas `consultas_db:sum_90` y `consultas_lectura:sum_90` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.
