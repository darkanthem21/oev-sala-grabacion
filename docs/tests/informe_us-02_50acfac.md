# Informe de salud de métricas

| Campo | Valor |
| --- | --- |
| Historia de usuario | US-02: Solicitud de reserva |
| Último commit | 50acfac |
| Criterios de aceptación | 9 |
| Fecha del último commit | 2026-12-15 00:09:10 |
| Tests incluidos | 48 |
| Commits analizados | 55 |
| Referencia de puntuación | Mediana |
| Informe generado | 15-12-2026, 12:49:46 a. m. |

## Historia de usuario

**US-02: Solicitud de reserva**

> **Como:** usuario solicitante autenticado,
>
> **Quiero:** solicitar la reserva de uno o más bloques horarios habilitados para mi área o programa, dentro de una fecha seleccionada,
>
> **Para:** asegurar un espacio para mis actividades, respetando las franjas horarias dispuestas según mi área académica.

## Criterios de aceptación

| Criterio | Nombre | Descripción | Casos de prueba |
| --- | --- | --- | --- |
| AC1 | Identificación de áreas o programas del solicitante | El sistema debe identificar las áreas o programas académicos a los que pertenece el usuario solicitante. | [001] Solicitante con una sola área activa (confirmar que el sistema reconoce su única área, la fija sin pedir selección y la muestra como área de la solicitud desde el primer paso)<br>[002] Solicitante con múltiples áreas activas (garantizar que el selector ofrece exactamente las áreas activas del usuario, sin omitir ninguna ni incluir áreas ajenas o desactivadas)<br>[003] Solicitante sin áreas activas (asegurar que quien no tiene áreas, o solo tiene áreas desactivadas, recibe un aviso claro en lugar del formulario y no puede registrar solicitudes ni mediante envíos directos)<br>[004] Cambio en las áreas del usuario durante el flujo (verificar que si el área elegida se desactiva o se le retira al usuario a mitad del asistente, el sistema vuelve a identificar sus áreas vigentes y no permite enviar con un área que ya no le corresponde)<br>[005] Acceso restringido a solicitantes autenticados (impedir que usuarios sin sesión o sin el rol Solicitante accedan al asistente o consulten las áreas, redirigiéndolos al ingreso correspondiente) |
| AC3 | Contenido de la solicitud de reserva | La solicitud de reserva debe considerar: bloques solicitados, motivo, requerimientos, área académica, cantidad de personas y prioridad de la solicitud. | [001] Presencia, semántica y accesibilidad de los campos exigidos (garantizar que el asistente presenta los bloques elegidos, el motivo, los requerimientos, el área académica y la cantidad de personas, correctamente etiquetados y accesibles)<br>[002] Registro íntegro de una solicitud completa (confirmar el flujo principal en que todos los datos ingresados quedan guardados fielmente en la solicitud registrada)<br>[003] Solicitud de varios bloques en una misma fecha (verificar que una sola solicitud agrupa todos los bloques elegidos del día, sin duplicados ni bloques de otras fechas)<br>[004] Envío sin bloques seleccionados (asegurar que el servidor rechaza avanzar sin al menos un bloque aunque se eludan los controles del navegador)<br>[005] Validación del motivo de la solicitud (garantizar que el motivo es obligatorio, que no se acepta vacío o con solo espacios y que se respeta su largo máximo)<br>[006] Validación de los requerimientos (comprobar que los requerimientos son opcionales, que su ausencia no impide registrar y que se respeta su largo máximo)<br>[007] Cantidad de personas fuera de rango o mal formada (asegurar que valores menores a uno, mayores al máximo, vacíos o no numéricos se rechazan sin provocar fallos internos)<br>[008] Bloques inválidos o manipulados en el envío (impedir que se registren bloques inexistentes, desactivados, de otro día de la semana, bloqueados o ya reservados mediante identificadores alterados)<br>[009] Prioridad de la solicitud (verificar que cada solicitud queda asociada a la prioridad que le corresponde según su área académica y que esa prioridad llega al validador para ordenar las solicitudes en competencia)<br>[010] Resumen previo al envío coherente con lo registrado (asegurar que la revisión final muestra exactamente los datos que luego quedan guardados, sin omitir ni alterar ninguno)<br>[011] Vigencia del horario elegido al momento de enviar (garantizar que si el bloque se reserva, se bloquea o sale de la jornada mientras se completa el asistente, el envío se rechaza y se devuelve al usuario a elegir horario)<br>[012] Secuencia obligatoria de los pasos del asistente (impedir que se salte a pasos posteriores o se envíe la solicitud sin haber completado los anteriores, aun manipulando la dirección o el formulario) |
| AC4 | Selección de área para usuarios con múltiples áreas | Si un usuario pertenece a múltiples áreas académicas, debe dársele la oportunidad de seleccionar cuál área académica requiere el espacio de grabación. Esta selección debe ser consistente con la disponibilidad-exclusividad de los bloques horarios. | [001] Selección obligatoria del área antes del calendario (confirmar que un usuario con varias áreas es dirigido a elegir una antes de ver horarios y que no puede saltarse esa elección)<br>[002] Selección válida y persistencia del área elegida (verificar que el área seleccionada se mantiene durante todo el asistente y queda registrada en la solicitud, y no otra de sus áreas)<br>[003] Envío del selector sin elegir un área (asegurar que el servidor rechaza continuar sin una selección y lo informa de forma clara)<br>[004] Selección de un área ajena o desactivada (impedir que mediante un envío manipulado se asigne la solicitud a un área a la que el usuario no pertenece o que no está activa)<br>[005] Cambio de área durante el flujo (garantizar que al cambiar de área se descartan el día y los bloques elegidos para la anterior, para que el horario siempre corresponda al área vigente)<br>[006] Ausencia del selector para usuarios con una sola área (verificar que quien tiene una única área no ve el paso de selección ni la opción de cambiar área, ni puede forzarlos)<br>[007] Exclusividad de bloques por área (asegurar que un bloque reservado de forma exclusiva para un área no se ofrece ni se acepta cuando la solicitud es para otra área, aunque el usuario pertenezca a ambas)<br>[008] Información de la unidad acotada al área elegida (comprobar que los compañeros que piden el mismo bloque se informan solo para el área seleccionada, sin exponer los de otras áreas) |
| AC5 | Registro con estado de validación pendiente | Una vez enviada la solicitud, debe quedar registrada en sistema con estado de validación pendiente. | [001] Registro de la solicitud con estado de validación pendiente (confirmar que la solicitud enviada queda guardada como pendiente de validación, sin confirmación habilitada y sin datos de resolución)<br>[002] Confirmación del envío al solicitante (verificar que tras enviar se muestra el número de la solicitud y su estado en revisión, y que esa confirmación solo es accesible para su dueño)<br>[003] Visibilidad del estado pendiente para el solicitante y el validador (asegurar que la solicitud aparece en revisión en el historial del solicitante y como pendiente en la bandeja de validación)<br>[004] Atomicidad del registro ante un error (garantizar que si el envío falla en cualquier punto no quedan solicitudes, bloques ni acompañantes registrados a medias)<br>[005] Prevención de registros duplicados por reenvío (evitar que un doble clic, una recarga o un reenvío del formulario generen más de una solicitud)<br>[006] Solicitud pendiente propia repetida para el mismo bloque (impedir que el mismo usuario registre otra solicitud pendiente para un bloque y fecha que ya tiene pedidos) |
| AC6 | Identificación de las personas en sala | Identificación de las personas en sala. | [001] Identificación completa de las personas en sala (confirmar que al declarar varias personas se registran el nombre y el correo de cada acompañante junto con el solicitante)<br>[002] Solicitante como única persona en sala (verificar que con una sola persona no se exigen acompañantes y la solicitud se registra correctamente)<br>[003] Discrepancia entre la cantidad declarada y las personas identificadas (asegurar que se rechaza declarar más o menos personas que acompañantes identificados, informando cuántos faltan o sobran)<br>[004] Datos de acompañante incompletos o inválidos (garantizar que se exigen nombre y correo válidos para cada acompañante, indicando qué dato falta en cada caso)<br>[005] Acompañantes duplicados o coincidentes con el solicitante (impedir identificar dos veces a la misma persona, ya sea repitiendo un correo, con distinta capitalización, o incluyendo el correo del propio solicitante)<br>[006] Límite máximo de personas y acompañantes (asegurar que no se pueden registrar más personas que el máximo permitido, aun manipulando la cantidad de filas del formulario)<br>[007] Identificación disponible para el validador (verificar que el validador puede ver quiénes estarán en sala al revisar la solicitud)<br>[008] Robustez ante caracteres especiales o maliciosos en los datos de personas (proteger el resumen, la confirmación y la bandeja de validación frente a intentos básicos de inyección de código) |
| AC7 | Calendario de lunes a viernes con vista mensual | El sistema debe permitir al usuario visualizar un calendario de lunes a viernes, con los bloques disponibles según su rol seleccionado. La vista por defecto debe ser mensual; el cliente la pidió explícitamente como herramienta visual principal. | [001] Vista mensual por defecto al iniciar la solicitud (confirmar que el primer paso abre un calendario mensual completo, ubicado en el mes de la primera fecha que se puede pedir)<br>[002] Calendario restringido a días hábiles (garantizar que el calendario presenta solo los días de lunes a viernes y que sábados y domingos nunca pueden elegirse)<br>[003] Bloques disponibles según el área o rol seleccionado (verificar que los bloques ofrecidos corresponden a los habilitados para el área elegida y cambian al cambiar de área)<br>[004] Navegación entre meses dentro de los límites permitidos (asegurar que se puede avanzar y retroceder de mes manteniendo la vista mensual, sin salir del período pedible ni fallar ante parámetros inválidos)<br>[005] Bloques del día seleccionado y su estado (comprobar que al elegir un día se listan sus bloques con su horario y estado, mostrando como no elegibles los ya pedidos por el usuario y omitiendo los reservados o bloqueados)<br>[006] Semántica y accesibilidad del calendario (garantizar que el calendario es navegable y comprensible con teclado y lectores de pantalla, con encabezados de días y fechas identificables) |
| AC8 | Solicitud de un mismo horario en un rango de tiempo | Poder solicitar un mismo horario en un determinado rango de tiempo. | [001] Solicitud de un mismo horario en un rango válido (confirmar el flujo principal en que un mismo horario se solicita para todas las fechas correspondientes dentro del rango indicado)<br>[002] Rango con fecha de término anterior a la de inicio (asegurar que el sistema rechaza un rango invertido sin registrar ninguna solicitud)<br>[003] Rango fuera del período permitido (verificar que se rechazan rangos que comienzan antes de la primera fecha pedible o terminan después del máximo de anticipación)<br>[004] Rango con fechas en que el horario no está disponible (comprobar que, si en alguna fecha el horario está reservado, bloqueado o fuera de jornada, el sistema actúa de forma definida y lo informa con claridad)<br>[005] Rango de un solo día (verificar que un rango cuyo inicio y término coinciden equivale a una solicitud simple de esa fecha)<br>[006] Rango que abarca varias semanas o meses (garantizar que el rango genera solo fechas hábiles correctas al cruzar fines de semana y cambios de mes)<br>[007] Atomicidad y no duplicidad de la solicitud por rango (asegurar que un fallo en una de las fechas no deja solicitudes parciales y que reenviar el rango no las duplica)<br>[008] Datos de la actividad comunes a todo el rango (verificar que el área, el motivo, los requerimientos y las personas en sala quedan iguales en todas las fechas solicitadas) |
| AC9 | Selección restringida a días con bloques disponibles | Dentro de la vista de calendario (mensual), solamente los días que tengan bloques disponibles sean seleccionables para el solicitante. | [001] Día con bloques disponibles seleccionable (confirmar que un día hábil con al menos un bloque libre aparece destacado y permite consultar sus bloques)<br>[002] Día sin jornada configurada (asegurar que un día sin bloques definidos no puede seleccionarse)<br>[003] Día con todos sus bloques reservados (verificar que un día cuyos bloques ya están aceptados deja de ser seleccionable, mientras que uno con solo solicitudes pendientes de otros sigue disponible)<br>[004] Día bloqueado por la Oficina (comprobar que un día bloqueado completo por feriado, mantención o evento no es seleccionable y que un bloqueo parcial mantiene seleccionable el día si le queda algún bloque libre)<br>[005] Días fuera del período permitido (garantizar que los días anteriores a la primera fecha pedible, según el desfase y el corte semanal, y los posteriores al máximo de anticipación no son seleccionables)<br>[006] Día cuyos bloques libres ya fueron pedidos por el mismo usuario (verificar que no se ofrece como seleccionable un día en el que el usuario no tiene ningún bloque nuevo que pueda pedir)<br>[007] Cambios de jornada reflejados en la selección (asegurar que los bloques agregados solo para una fecha y los bloques desactivados se reflejan correctamente en los días seleccionables)<br>[008] Rechazo en servidor de fechas no seleccionables (impedir que mediante una dirección o un envío manipulado se consulten o soliciten bloques de un fin de semana, una fecha pasada, fuera de período, sin bloques o con formato inválido) |
| AC10 | Términos y condiciones de uso | El sistema debe mostrar, en el formulario de solicitud, los términos y condiciones de uso del servicio. La solicitud solo puede ingresarse si los términos y condiciones han sido aceptados. | [001] Visualización de los términos y condiciones (confirmar que antes de enviar se muestran los términos vigentes completos, con la casilla de aceptación desmarcada y el envío deshabilitado)<br>[002] Envío sin aceptar los términos (asegurar que el servidor rechaza la solicitud y no registra nada si no se aceptaron los términos, aunque se eluda el bloqueo del botón)<br>[003] Envío con los términos aceptados (verificar que al aceptar los términos la solicitud se registra correctamente)<br>[004] Interpretación estricta de la aceptación (garantizar que solo una aceptación explícita habilita el envío y que valores manipulados de la casilla, como vacío, «0» o «false», se tratan como no aceptados)<br>[005] Términos actualizados por administración (comprobar que un cambio en el texto de los términos se refleja de inmediato en el formulario sin intervenir el código)<br>[006] Términos sin contenido configurado (verificar un comportamiento definido cuando la administración deja vacío el texto de los términos, sin permitir aceptar algo que no se muestra)<br>[007] Evidencia de la aceptación de los términos (asegurar que queda constancia de que el solicitante aceptó los términos y de cuál versión aceptó al registrar la solicitud) |

---

## Resumen general de los tests

| Campo | Valor |
| --- | --- |
| Salud global | 72/100 |
| Omitidos | 0 |
| Sin ejecuciones | 0 |

### Mapa de calor

| Test | Salud | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ac1_001_solicitante_con_una_sola_area | 80 | 100 | 100 | 0 | 0 | 100 | 100 | 100 | 100 | 15 | 100 | 100 |
| ac1_002_solicitante_con_multiples_areas | 71 | 100 | 100 | 0 | 0 | 100 | 100 | 100 | 100 | 2 | 58 | 56 |
| ac1_003_solicitante_sin_areas_activas | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 38 | 100 | 100 |
| ac1_004_cambio_en_areas_durante_el_flujo | 80 | 100 | 100 | 0 | 0 | 100 | 100 | 100 | 100 | 10 | 100 | 100 |
| ac1_005_acceso_restringido_a_solicitantes | 82 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 2 | 9 | 10 |
| ac10_001_visualizacion_de_los_terminos | 80 | 100 | 100 | 0 | 0 | 100 | 100 | 100 | 100 | 1 | 100 | 100 |
| ac10_002_envio_sin_aceptar_los_terminos | 79 | 100 | 100 | 0 | 0 | 100 | 100 | 100 | 100 | 1 | 100 | 88 |
| ac10_003_envio_con_los_terminos_aceptados | 52 | 100 | 100 | 0 | 0 | 100 | 0 | 100 | 100 | 10 | 8 | 9 |
| ac10_005_terminos_actualizados_por_administracion | 79 | 100 | 100 | 0 | 0 | 100 | 100 | 100 | 100 | 1 | 87 | 100 |
| ac3_002_registro_integro_de_solicitud_completa | 51 | 7 | 100 | 0 | 0 | 100 | 100 | 100 | 100 | 17 | 0 | 4 |
| ac3_003_varios_bloques_en_una_misma_fecha | 42 | 0 | 100 | 0 | 0 | 100 | 15 | 100 | 100 | 40 | 0 | 0 |
| ac3_004_envio_sin_bloques_seleccionados | 68 | 100 | 100 | 0 | 0 | 100 | 100 | 100 | 100 | 9 | 40 | 41 |
| ac3_005_validacion_del_motivo | 66 | 14 | 100 | 0 | 0 | 100 | 45 | 100 | 100 | 29 | 100 | 100 |
| ac3_007_cantidad_de_personas_fuera_de_rango | 63 | 10 | 100 | 0 | 0 | 100 | 24 | 100 | 100 | 55 | 100 | 100 |
| ac3_008_bloques_invalidos_o_manipulados | 78 | 100 | 100 | 0 | 0 | 100 | 100 | 100 | 100 | 159 | 82 | 100 |
| ac3_009_prioridad_de_la_solicitud | 80 | 100 | 100 | 0 | 0 | 100 | 100 | 100 | 100 | 11 | 100 | 100 |
| ac3_011_vigencia_del_horario_al_enviar | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 28 | 100 | 100 |
| ac3_012_secuencia_obligatoria_de_los_pasos | 80 | 100 | 100 | 0 | 0 | 100 | 100 | 100 | 100 | 50 | 100 | 100 |
| ac4_001_seleccion_obligatoria_antes_del_calendario | 83 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 12 | 8 | 17 |
| ac4_002_seleccion_valida_y_persistencia_del_area | 63 | 5 | 100 | 0 | 0 | 100 | 29 | 100 | 100 | 49 | 100 | 100 |
| ac4_003_envio_del_selector_sin_elegir_area | 72 | 100 | 100 | 0 | 0 | 100 | 100 | 100 | 100 | 6 | 61 | 59 |
| ac4_004_seleccion_de_area_ajena_o_desactivada | 49 | 1 | 100 | 0 | 0 | 100 | 0 | 100 | 100 | 27 | 43 | 44 |
| ac4_005_cambio_de_area_durante_el_flujo | 80 | 100 | 100 | 0 | 0 | 100 | 100 | 100 | 100 | 18 | 100 | 100 |
| ac4_006_sin_selector_para_usuarios_de_una_sola_area | 79 | 100 | 100 | 0 | 0 | 100 | 100 | 100 | 100 | 27 | 87 | 100 |
| ac4_008_informacion_de_la_unidad_acotada_al_area | 81 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 14 | 0 | 10 |
| ac5_001_registro_con_estado_pendiente | 52 | 100 | 100 | 0 | 0 | 100 | 0 | 100 | 100 | 10 | 8 | 9 |
| ac5_002_confirmacion_del_envio_al_solicitante | 63 | 4 | 100 | 0 | 0 | 100 | 38 | 100 | 100 | 13 | 100 | 87 |
| ac5_003_estado_pendiente_visible_para_solicitante_y_validador | 80 | 100 | 100 | 0 | 0 | 100 | 100 | 100 | 100 | 17 | 100 | 100 |
| ac5_004_atomicidad_del_registro_ante_un_error | 42 | 4 | 100 | 0 | 0 | 100 | 11 | 100 | 100 | 17 | 2 | 5 |
| ac5_005_sin_duplicados_por_reenvio | 80 | 100 | 100 | 0 | 0 | 100 | 100 | 100 | 100 | 36 | 100 | 100 |
| ac5_006_solicitud_pendiente_propia_repetida | 98 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 34 | 89 | 89 |
| ac6_001_identificacion_completa_de_las_personas | 42 | 4 | 100 | 0 | 0 | 100 | 0 | 100 | 100 | 18 | 7 | 4 |
| ac6_002_solicitante_como_unica_persona | 42 | 3 | 100 | 0 | 0 | 100 | 10 | 100 | 100 | 18 | 2 | 2 |
| ac6_004_datos_de_acompanante_incompletos_o_invalidos | 65 | 16 | 100 | 0 | 0 | 100 | 30 | 100 | 100 | 25 | 100 | 100 |
| ac6_005_acompanantes_duplicados_o_coincidentes | 65 | 17 | 100 | 0 | 0 | 100 | 36 | 100 | 100 | 25 | 100 | 100 |
| ac6_006_limite_maximo_de_personas_y_acompanantes | 72 | 17 | 100 | 0 | 0 | 100 | 100 | 100 | 100 | 37 | 100 | 100 |
| ac6_007_identificacion_disponible_para_el_validador | 80 | 100 | 100 | 0 | 0 | 100 | 100 | 100 | 100 | 11 | 100 | 100 |
| ac6_008_robustez_ante_caracteres_maliciosos | 72 | 18 | 100 | 0 | 0 | 100 | 100 | 100 | 100 | 27 | 100 | 100 |
| ac7_001_vista_mensual_por_defecto | 70 | 100 | 100 | 0 | 0 | 100 | 100 | 100 | 100 | 2 | 50 | 47 |
| ac7_005_bloques_del_dia_y_su_estado | 84 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 0 | 27 | 10 |
| ac7_006_semantica_y_accesibilidad_del_calendario | 70 | 100 | 100 | 0 | 0 | 100 | 100 | 100 | 100 | 2 | 49 | 52 |
| ac9_001_dia_con_bloques_disponibles_seleccionable | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 6 | 100 | 100 |
| ac9_002_dia_sin_jornada_configurada | 80 | 100 | 100 | 0 | 0 | 100 | 100 | 100 | 100 | 2 | 100 | 100 |
| ac9_003_dia_con_todos_sus_bloques_reservados | 80 | 100 | 100 | 0 | 0 | 100 | 100 | 100 | 100 | 17 | 100 | 100 |
| ac9_004_dia_bloqueado_por_la_oficina | 74 | 100 | 100 | 0 | 0 | 100 | 100 | 100 | 100 | 21 | 74 | 70 |
| ac9_005_dias_fuera_del_periodo_permitido | 52 | 17 | 100 | 0 | 0 | 100 | 33 | 100 | 100 | 25 | 31 | 40 |
| ac9_007_cambios_de_jornada_reflejados | 80 | 100 | 100 | 0 | 0 | 100 | 100 | 100 | 100 | 18 | 100 | 100 |
| ac9_008_rechazo_en_servidor_de_fechas_no_seleccionables | 80 | 100 | 100 | 0 | 0 | 100 | 100 | 100 | 100 | 97 | 100 | 100 |

### Top 10 métricas más débiles

| Test | Métrica | Último | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- |
| test_ac1_001_solicitante_con_una_sola_area | Consultas DB | 43 | 38 | Mediana | 43 | 0 |
| test_ac1_001_solicitante_con_una_sola_area | Lectura | 37 | 32 | Mediana | 37 | 0 |
| test_ac1_002_solicitante_con_multiples_areas | Consultas DB | 9 | 8 | Mediana | 9 | 0 |
| test_ac1_002_solicitante_con_multiples_areas | Lectura | 8 | 7 | Mediana | 8 | 0 |
| test_ac1_004_cambio_en_areas_durante_el_flujo | Consultas DB | 34 | 33 | Mediana | 34 | 0 |
| test_ac1_004_cambio_en_areas_durante_el_flujo | Lectura | 31 | 30 | Mediana | 31 | 0 |
| test_ac10_001_visualizacion_de_los_terminos | Consultas DB | 12 | 8 | Mediana | 12 | 0 |
| test_ac10_001_visualizacion_de_los_terminos | Lectura | 12 | 8 | Mediana | 12 | 0 |
| test_ac10_002_envio_sin_aceptar_los_terminos | Consultas DB | 12 | 8 | Mediana | 12 | 0 |
| test_ac10_002_envio_sin_aceptar_los_terminos | Lectura | 12 | 8 | Mediana | 12 | 0 |

### Consultas duplicadas (top 10)

| # | Test | Duplicadas | Score | Máx. hist. |
| --- | --- | --- | --- | --- |
| 1 | test_ac3_008_bloques_invalidos_o_manipulados | 159 | 0 | 159 |
| 2 | test_ac9_008_rechazo_en_servidor_de_fechas_no_seleccionables | 97 | 0 | 97 |
| 3 | test_ac3_007_cantidad_de_personas_fuera_de_rango | 55 | 0 | 55 |
| 4 | test_ac3_012_secuencia_obligatoria_de_los_pasos | 50 | 0 | 50 |
| 5 | test_ac4_002_seleccion_valida_y_persistencia_del_area | 49 | 0 | 49 |
| 6 | test_ac3_003_varios_bloques_en_una_misma_fecha | 40 | 0 | 40 |
| 7 | test_ac1_003_solicitante_sin_areas_activas | 38 | 0 | 38 |
| 8 | test_ac6_006_limite_maximo_de_personas_y_acompanantes | 37 | 0 | 37 |
| 9 | test_ac5_005_sin_duplicados_por_reenvio | 36 | 0 | 36 |
| 10 | test_ac5_006_solicitud_pendiente_propia_repetida | 34 | 0 | 34 |

### Evolución de ejecuciones por commit

| Commit | Fecha | Ejecutados |
| --- | --- | --- |
| `e940d8f` | 2026-08-31 | 48 |
| `53e9928` | 2026-09-08 | 48 |
| `f357707` | 2026-09-08 | 48 |
| `02652a7` | 2026-09-08 | 48 |
| `52134d7` | 2026-09-08 | 48 |
| `236d796` | 2026-09-08 | 48 |
| `812240f` | 2026-09-22 | 48 |
| `ee7f036` | 2026-09-22 | 48 |
| `47e7649` | 2026-09-22 | 48 |
| `435667d` | 2026-09-26 | 48 |
| `ca284f5` | 2026-09-26 | 48 |
| `7bb0010` | 2026-09-28 | 48 |
| `945a7bd` | 2026-09-28 | 48 |
| `283a6c6` | 2026-09-29 | 48 |
| `56b1819` | 2026-10-02 | 48 |
| `aacc396` | 2026-10-02 | 48 |
| `f6ba198` | 2026-10-03 | 48 |
| `c439918` | 2026-10-04 | 48 |
| `fb76168` | 2026-10-04 | 48 |
| `dc057b4` | 2026-12-14 | 48 |
| `23d383d` | 2026-12-14 | 48 |
| `b7b9a84` | 2026-12-14 | 48 |
| `78208b6` | 2026-12-14 | 48 |
| `124ae67` | 2026-12-14 | 48 |
| `73fdaab` | 2026-12-14 | 48 |
| `4ce86c7` | 2026-12-14 | 48 |
| `c199a04` | 2026-12-14 | 48 |
| `9e699cd` | 2026-12-14 | 48 |
| `09db5d1` | 2026-12-14 | 48 |
| `528b490` | 2026-12-14 | 48 |
| `45106e9` | 2026-12-14 | 48 |
| `27d62e3` | 2026-12-14 | 48 |
| `f8fdf0a` | 2026-12-14 | 48 |
| `5f0ab22` | 2026-12-14 | 48 |
| `5980ffd` | 2026-12-14 | 48 |
| `94b675a` | 2026-12-14 | 48 |
| `2865189` | 2026-12-14 | 48 |
| `0036d3b` | 2026-12-14 | 48 |
| `8d11c4c` | 2026-12-14 | 48 |
| `da01bef` | 2026-12-14 | 48 |
| `29a9106` | 2026-12-14 | 48 |
| `48375c8` | 2026-12-14 | 48 |
| `b906a21` | 2026-12-14 | 48 |
| `b706282` | 2026-12-14 | 48 |
| `e61af05` | 2026-12-14 | 48 |
| `2aa7fc9` | 2026-12-14 | 48 |
| `be6edc7` | 2026-12-14 | 48 |
| `561bba1` | 2026-12-14 | 48 |
| `d7a12ff` | 2026-12-15 | 48 |
| `72ac1e6` | 2026-12-15 | 48 |
| `0190b2b` | 2026-12-15 | 48 |
| `725d165` | 2026-12-15 | 48 |
| `9d2b77c` | 2026-12-15 | 48 |
| `fe9d8f1` | 2026-12-15 | 48 |
| `50acfac` | 2026-12-15 | 48 |

### Metodología

#### 1. Datos y alcance

- Entrada: CSV de ejecución y .md de la Historia de Usuario (pares x-us-yy), cuya portada y documentación de cada test se anexan al informe.
- Los commits conservan el orden cronológico registrado en el CSV (orden de la rama git). Cada test se analiza por separado: no se promedian métricas entre tests.
- Valor de una métrica en un commit = mínimo de las repeticiones PASSED para métricas de tiempo (filtrando picos externos del sistema) y mediana para métricas de conteo y memoria. Un commit sin ninguna repetición PASSED no aporta a los puntos de referencia de la salud.
- Métricas no aplicables: se definen con las etiquetas del sistema escritas en la sección "8. Etiquetas" de cada caso del .md: con la etiqueta sin_db se marcan como no aplicables las métricas de BD. Al cargar o generar un .csv, la herramienta verifica solo las etiquetas que no están escritas (ni afirmadas ni negadas con "!") y añade sin_db si consultas_db y tiempo_db_total_s valen 0 en todas las repeticiones PASSED. La aplicación solo lee la etiqueta, y escribir "!sin_db" evita tanto la verificación como la aplicación. Las métricas no aplicables se muestran en gris como "—", no generan gráfico y no entran en ningún cálculo de salud, duplicadas ni ranking.
- Tests sin ninguna ejecución exitosa: la etiqueta sin_passed se añade cuando el test no tiene ninguna repetición PASSED en todo su historial, y lo excluye de la salud global, los rankings y el informe. Escribir "!sin_passed" evita tanto la verificación como la aplicación.
- Todas las métricas numéricas del CSV se analizan; menor valor se asume como mejor (tiempos, consultas, memoria).

#### 2. Salud de las métricas evaluadas por evolución (0-100)

- Los puntos de referencia se calculan únicamente sobre las repeticiones PASSED de cada commit; un commit sin ninguna repetición PASSED no aporta a esos puntos.
- Tres puntos determinan la puntuación: el mínimo histórico exitoso, el máximo histórico exitoso y la referencia seleccionada por el usuario (mediana por defecto, o promedio).
- Objetivo de 100 puntos: por defecto es la referencia (mediana o promedio). Sin embargo, si en algún momento posterior a haber alcanzado o superado esa referencia la métrica logró disminuir por debajo de ella sin fallar (superando el piso de ruido), ese mínimo especial pasa a ser el objetivo de 100 puntos.
- La puntuación se calcula de forma lineal entre el objetivo (100 puntos) y el máximo histórico exitoso (0 puntos): cuanto más cerca del objetivo, más cerca de 100; cuanto más cerca del máximo, más cerca de 0.
- Tolerancia de ruido: se estima por métrica desde su propio historial (2σ, con σ obtenida de la mediana de los saltos entre commits exitosos consecutivos), de modo que las subidas escalonadas y sostenidas sí penalizan. Las variaciones menores a la tolerancia no penalizan respecto al objetivo ni activan un mínimo especial. La constante PISO es solo el tope máximo de esa tolerancia (con menos de 3 commits exitosos se usa el PISO). Las métricas de tiempo, más volátiles, no usan esta estimación: conservan el PISO fijo como tolerancia y su objetivo de 100 puntos es siempre la referencia (mediana o promedio), sin mínimo especial. Las métricas de conteo no tienen tolerancia.

#### 3. Consultas duplicadas: métrica absoluta

- No se compara contra su evolución, no entra en la salud del test ni en el puntaje global, y se evalúa igual aunque el test esté omitido.
- Puntuación sobre el último commit: 100 puntos con DUP_OK (2) o menos, 0 puntos con DUP_RISK (10) o más y lineal entre ambos límites.
- En el informe se muestra un top 10 con las mayores cantidades.

#### 4. Salud del test, global y colores

- Salud del test = promedio de la salud de sus métricas evaluadas por evolución, sin contar las marcadas como no aplicables.
- Salud global = promedio de la salud de todos los tests, excluyendo los tests etiquetados como Omitido por el QA.
- Colores: 100 se marca con un verde especial y 0 con un rojo especial para identificarlos de inmediato; de 99 a 1 la salud se pinta con un degradado continuo de verde a rojo pasando por amarillo en 50, sin etiquetas por intervalos; tests omitidos, sin ejecuciones y métricas no aplicables en gris. La única etiqueta de riesgo es la que el QA asigna a cada test (Crítica, Alta, Media, Baja, Sano u Omitido) en el campo Etiqueta QA del .md, junto con su Observación QA; Sano indica que el test está bien y no requiere acción por ahora (no altera su salud), y Omitido además añade @pytest.mark.skip al código del test.

#### 5. Contenido del informe y gráficos

- El informe tiene tres tipos de hoja: (1) hoja introductoria con el título, los datos del informe y la Historia de Usuario; (2) hoja general con salud global, top 10 métricas débiles, duplicadas, evolución por commit, observaciones QA, mapa de calor y esta metodología; (3) una hoja por cada test con métricas, documentación, histórico de métricas por commit y gráficos.
- En PDF, la altura de cada hoja se ajusta al alto de su contenido para evitar cortes de texto en saltos de página.
- Las opciones de contenido del último informe descargado se recuerdan en config.json (REPORT_PREFS) y se aplican en la siguiente descarga.
- Ajustes de gráficos (parámetros manuales): si el usuario modifica por teclado el objetivo, máximo, mínimo o los umbrales de una métrica, los cambios se guardan individualmente por test en la sección "5. Ajustes de gráficos (Parámetros manuales)" del .md junto con su motivo opcional. Al restablecer los valores por defecto, la entrada y la sección se eliminan automáticamente del .md.

#### 6. Limitaciones

- Pesos, tolerancias y umbrales son heurísticos y ajustables desde config.json.
- La salud mide comportamiento frente a la propia evolución del test, no frente a un estándar externo (salvo métricas absolutas).
- Tests con solo commits omitidos tienen métricas en 0 que no deben interpretarse como óptimas.

---

## Detalle por test

### `test_ac1_001_solicitante_con_una_sola_area`

| Campo | Valor |
| --- | --- |
| Salud | 80/100 |
| Última ejecución | 50acfac (2026-12-15 00:09:10) |
| Commits ejecutados | 55 |
| Primer commit PASSED | 8d11c4c (2026-12-14 23:20:41) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC1-001] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC1: Identificación de áreas o programas del solicitante |
| Descripción del criterio | El sistema debe identificar las áreas o programas académicos a los que pertenece el usuario solicitante. |
| Descripción del caso de prueba | Solicitante con una sola área activa (confirmar que el sistema reconoce su única área, la fija sin pedir selección y la muestra como área de la solicitud desde el primer paso) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0921 | 0.0762 | 0.0854 | 0.087 | 0.0854 | Mediana | 0.0928 | 100 |
| Verificación | 0.0007 | 0.0006 | 0.0007 | 0.000665 | 0.0007 | Mediana | 0.0007 | 100 |
| Consultas DB | 43 | 35 | 38 | 39.8 | 38 | Mediana | 43 | 0 |
| Lectura | 37 | 29 | 32 | 33.8 | 32 | Mediana | 37 | 0 |
| Escritura | 2 | 2 | 2 | 2 | 2 | Mediana | 2 | 100 |
| T. DB total | 0.021 | 0.014 | 0.02 | 0.02 | 0.02 | Mediana | 0.023 | 100 |
| T. DB prom. | 0.0005 | 0.0004 | 0.0005 | 0.000482 | 0.0005 | Mediana | 0.0005 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 15 | 13 | 14 | 14.4 | ≤2 | Absoluta | 15 | 0 |
| Mem. peak | 1.26 | 1.19 | 1.26 | 1.26 | 1.26 | Mediana | 1.3 | 100 |
| Mem. final | 1.22 | 1.15 | 1.22 | 1.22 | 1.22 | Mediana | 1.27 | 100 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Área académica activa `"Comunicación Audiovisual"`.<br>✓ Solicitante (`solicitante@uach.cl`) asociado solo a esa área<br>✓ con sesión iniciada en el cliente HTTP (`client`).<br>✓ Fecha pedible (lunes de la primera semana permitida) y su bloque de las 08:10.<br>=================== | ===================<br>✓ Cerrar sesión y limpiar cookies del cliente HTTP.<br>✓ Eliminar el usuario y el área de prueba creados en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Realizar `GET` a `/solicitar/`.<br>✓ Enviar el paso 1 con la fecha pedible y el bloque de las 08:10.<br>✓ Realizar `GET` a `/solicitar/?paso=2` y parsear su HTML.<br>=================== | ===================<br>✓ El `GET` inicial retorna código HTTP `200 OK` sin redirigir a la selección de área.<br>✓ Muestra directamente el título `"Paso 1: Selecciona fecha y horario"`.<br>✓ No ofrece el enlace para cambiar de área (`/solicitar/area/?cambiar=1`).<br>✓ El paso 1 avanza con redirección `302` a `/solicitar/?paso=2`.<br>✓ La ficha del solicitante muestra `"Área académica"` = `"Comunicación Audiovisual"`.<br>=================== |

#### Código del test

_Archivo: `src/solicitudes/tests/test_solicitud_reserva.py` (líneas 321–362)_

```python
def test_ac1_001_solicitante_con_una_sola_area(fases):
    """[AC1-001] Solicitante con una sola área activa (Happy Path)."""
    with fases.setup():
        # Área académica activa `"Comunicación Audiovisual"`.
        area = _crear_area("Comunicación Audiovisual")
        # Solicitante (`solicitante@uach.cl`) asociado solo a esa área
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        # con sesión iniciada en el cliente HTTP (`client`).
        client = _cliente(usuario)
        # Fecha pedible (lunes de la primera semana permitida) y su bloque de las 08:10.
        fecha = _fecha_base()
        bloque = _bloque(fecha, "08:10")

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/solicitar/`.
            inicio = client.get(reverse("solicitar"))
            # Enviar el paso 1 con la fecha pedible y el bloque de las 08:10.
            paso1 = _post_horario(client, fecha, [bloque])
            # Realizar `GET` a `/solicitar/?paso=2` y parsear su HTML.
            paso2 = client.get(_url("solicitar", paso=2))
            raiz_inicio, raiz_paso2 = _dom(inicio), _dom(paso2)

        with fases.verificacion():
            # El `GET` inicial retorna código HTTP `200 OK` sin redirigir a la selección de área.
            assert inicio.status_code == 200
            # Muestra directamente el título `"Paso 1: Selecciona fecha y horario"`.
            assert _titulo(raiz_inicio) == "Paso 1: Selecciona fecha y horario"
            # No ofrece el enlace para cambiar de área (`/solicitar/area/?cambiar=1`).
            assert raiz_inicio.primero("a", href="/solicitar/area/?cambiar=1") is None
            # El paso 1 avanza con redirección `302` a `/solicitar/?paso=2`.
            assert paso1.status_code == 302
            assert paso1["Location"] == "/solicitar/?paso=2"
            # La ficha del solicitante muestra `"Área académica"` = `"Comunicación Audiovisual"`.
            assert _ficha(raiz_paso2).get("Área académica") == "Comunicación Audiovisual"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.0762 | 0.0006 | 35 | 29 | 2 | 0.018 | 0.0005 | 0.001 | 13 | 1.19 | 1.15 |
| `da01bef` | 2026-12-14 | 5/5 | 0.0818 | 0.0006 | 37 | 31 | 2 | 0.014 | 0.0004 | 0.001 | 14 | 1.23 | 1.19 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0832 | 0.0006 | 38 | 32 | 2 | 0.02 | 0.0005 | 0.001 | 14 | 1.24 | 1.2 |
| `48375c8` | 2026-12-14 | 3/3 | 0.0832 | 0.0006 | 38 | 32 | 2 | 0.02 | 0.0005 | 0.001 | 14 | 1.24 | 1.2 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0827 | 0.0006 | 38 | 32 | 2 | 0.017 | 0.0004 | 0.001 | 14 | 1.24 | 1.2 |
| `b706282` | 2026-12-14 | 5/5 | 0.0838 | 0.0006 | 38 | 32 | 2 | 0.02 | 0.0005 | 0.001 | 14 | 1.24 | 1.2 |
| `e61af05` | 2026-12-14 | 5/5 | 0.0847 | 0.0007 | 38 | 32 | 2 | 0.017 | 0.0004 | 0.001 | 14 | 1.27 | 1.23 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0853 | 0.0007 | 38 | 32 | 2 | 0.02 | 0.0005 | 0.001 | 14 | 1.27 | 1.23 |
| `be6edc7` | 2026-12-14 | 5/5 | 0.0854 | 0.0007 | 38 | 32 | 2 | 0.02 | 0.0005 | 0.001 | 14 | 1.27 | 1.23 |
| `561bba1` | 2026-12-14 | 5/5 | 0.0855 | 0.0007 | 38 | 32 | 2 | 0.02 | 0.0005 | 0.001 | 14 | 1.28 | 1.24 |
| `d7a12ff` | 2026-12-15 | 5/5 | 0.0917 | 0.0007 | 43 | 37 | 2 | 0.023 | 0.0005 | 0.001 | 15 | 1.3 | 1.26 |
| `72ac1e6` | 2026-12-15 | 5/5 | 0.0925 | 0.0007 | 43 | 37 | 2 | 0.021 | 0.0005 | 0.001 | 15 | 1.3 | 1.26 |
| `0190b2b` | 2026-12-15 | 5/5 | 0.0928 | 0.0007 | 43 | 37 | 2 | 0.023 | 0.0005 | 0.001 | 15 | 1.3 | 1.27 |
| `725d165` | 2026-12-15 | 3/3 | 0.0928 | 0.0007 | 43 | 37 | 2 | 0.023 | 0.0005 | 0.001 | 15 | 1.3 | 1.27 |
| `9d2b77c` | 2026-12-15 | 5/5 | 0.0925 | 0.0007 | 43 | 37 | 2 | 0.022 | 0.0005 | 0.001 | 15 | 1.25 | 1.22 |
| `fe9d8f1` | 2026-12-15 | 5/5 | 0.0921 | 0.0007 | 43 | 37 | 2 | 0.021 | 0.0005 | 0.001 | 15 | 1.26 | 1.22 |
| `50acfac` | 2026-12-15 | 3/3 | 0.0921 | 0.0007 | 43 | 37 | 2 | 0.021 | 0.0005 | 0.001 | 15 | 1.26 | 1.22 |

### `test_ac1_002_solicitante_con_multiples_areas`

| Campo | Valor |
| --- | --- |
| Salud | 71/100 |
| Última ejecución | 50acfac (2026-12-15 00:09:10) |
| Commits ejecutados | 55 |
| Primer commit PASSED | dc057b4 (2026-12-14 22:50:11) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC1-002] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC1: Identificación de áreas o programas del solicitante |
| Descripción del criterio | El sistema debe identificar las áreas o programas académicos a los que pertenece el usuario solicitante. |
| Descripción del caso de prueba | Solicitante con múltiples áreas activas (garantizar que el selector ofrece exactamente las áreas activas del usuario, sin omitir ninguna ni incluir áreas ajenas o desactivadas) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0335 | 0.0222 | 0.0275 | 0.0278 | 0.0275 | Mediana | 0.0335 | 100 |
| Verificación | 0.0002 | 0.0002 | 0.0002 | 0.0002 | 0.0002 | Mediana | 0.0002 | 100 |
| Consultas DB | 9 | 6 | 8 | 7.58 | 8 | Mediana | 9 | 0 |
| Lectura | 8 | 5 | 7 | 6.58 | 7 | Mediana | 8 | 0 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.006 | 0.004 | 0.006 | 0.00564 | 0.006 | Mediana | 0.008 | 100 |
| T. DB prom. | 0.0007 | 0.0006 | 0.00075 | 0.000758 | 0.00075 | Mediana | 0.0009 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 2 | 0 | 2 | 1.44 | ≤2 | Absoluta | 2 | 100 |
| Mem. peak | 0.522 | 0.419 | 0.488 | 0.488 | 0.488 | Mediana | 0.569 | 58 |
| Mem. final | 0.502 | 0.395 | 0.465 | 0.466 | 0.465 | Mediana | 0.55 | 56 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Áreas activas `"Comunicación Audiovisual"` y `"Magíster en Educación"` asociadas al solicitante.<br>✓ Área desactivada `"Programa de Música"` también asociada al solicitante.<br>✓ Área activa `"Ingeniería Civil"` que no pertenece al solicitante.<br>✓ Solicitante (`multiarea@uach.cl`) con sesión iniciada en el cliente HTTP (`client`).<br>=================== | ===================<br>✓ Cerrar sesión y limpiar cookies del cliente HTTP.<br>✓ Eliminar el usuario y las áreas de prueba creados en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Realizar `GET` a `/solicitar/area/` y parsear su HTML.<br>=================== | ===================<br>✓ La respuesta retorna código HTTP `200 OK`.<br>✓ Existe `<label>` con texto `"Área académica"` vinculado a un `<select name="area">`.<br>✓ La opción vacía dice `"Selecciona un área académica"`.<br>✓ Las opciones elegibles son exactamente `"Comunicación Audiovisual"` y `"Magíster en Educación"`.<br>✓ No se ofrecen `"Programa de Música"` (desactivada) ni `"Ingeniería Civil"` (ajena).<br>=================== |

#### Código del test

_Archivo: `src/solicitudes/tests/test_solicitud_reserva.py` (líneas 365–408)_

```python
def test_ac1_002_solicitante_con_multiples_areas(fases):
    """[AC1-002] Solicitante con múltiples áreas activas."""
    with fases.setup():
        # Áreas activas `"Comunicación Audiovisual"` y `"Magíster en Educación"` asociadas al solicitante.
        area_a = _crear_area("Comunicación Audiovisual")
        area_b = _crear_area("Magíster en Educación")
        # Área desactivada `"Programa de Música"` también asociada al solicitante.
        area_inactiva = _crear_area("Programa de Música", activa=False)
        # Área activa `"Ingeniería Civil"` que no pertenece al solicitante.
        area_ajena = _crear_area("Ingeniería Civil")
        # Solicitante (`multiarea@uach.cl`) con sesión iniciada en el cliente HTTP (`client`).
        usuario = _crear_usuario("multiarea@uach.cl", areas=[area_a, area_b, area_inactiva])
        client = _cliente(usuario)

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/solicitar/area/` y parsear su HTML.
            response = client.get(reverse("solicitar_area"))
            raiz = _dom(response)

        with fases.verificacion():
            # La respuesta retorna código HTTP `200 OK`.
            assert response.status_code == 200
            # Existe `<label>` con texto `"Área académica"` vinculado a un `<select name="area">`.
            label, selector = _control_de(raiz, "Área académica")
            assert label is not None and selector is not None
            assert selector.tag == "select" and selector.attrs.get("name") == "area"
            opciones = selector.buscar("option")
            # La opción vacía dice `"Selecciona un área académica"`.
            assert [o.texto for o in opciones if not o.attrs.get("value")] == ["Selecciona un área académica"]
            # Las opciones elegibles son exactamente `"Comunicación Audiovisual"` y `"Magíster en Educación"`.
            elegibles = {o.attrs["value"]: o.texto for o in opciones if o.attrs.get("value")}
            assert sorted(elegibles.values()) == ["Comunicación Audiovisual", "Magíster en Educación"]
            assert set(elegibles) == {str(area_a.id), str(area_b.id)}
            # No se ofrecen `"Programa de Música"` (desactivada) ni `"Ingeniería Civil"` (ajena).
            assert "Programa de Música" not in elegibles.values()
            assert "Ingeniería Civil" not in elegibles.values()
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar el usuario y las áreas de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area_a, area_b, area_inactiva, area_ajena])
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-12-14 | 5/5 | 0.0222 | 0.0002 | 7 | 6 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.425 | 0.401 |
| `23d383d` | 2026-12-14 | 5/5 | 0.0226 | 0.0002 | 7 | 6 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.426 | 0.401 |
| `b7b9a84` | 2026-12-14 | 5/5 | 0.0227 | 0.0002 | 7 | 6 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.426 | 0.402 |
| `78208b6` | 2026-12-14 | 5/5 | 0.0229 | 0.0002 | 6 | 5 | 0 | 0.004 | 0.0007 | 0.001 | 1 | 0.419 | 0.396 |
| `124ae67` | 2026-12-14 | 5/5 | 0.0229 | 0.0002 | 6 | 5 | 0 | 0.005 | 0.0008 | 0.001 | 1 | 0.419 | 0.395 |
| `73fdaab` | 2026-12-14 | 5/5 | 0.0231 | 0.0002 | 6 | 5 | 0 | 0.004 | 0.0007 | 0.001 | 1 | 0.426 | 0.402 |
| `4ce86c7` | 2026-12-14 | 5/5 | 0.0233 | 0.0002 | 6 | 5 | 0 | 0.005 | 0.0008 | 0.001 | 1 | 0.425 | 0.402 |
| `c199a04` | 2026-12-14 | 3/3 | 0.0233 | 0.0002 | 6 | 5 | 0 | 0.004 | 0.0007 | 0.001 | 1 | 0.425 | 0.402 |
| `9e699cd` | 2026-12-14 | 3/3 | 0.0233 | 0.0002 | 6 | 5 | 0 | 0.004 | 0.0007 | 0.001 | 1 | 0.425 | 0.402 |
| `09db5d1` | 2026-12-14 | 5/5 | 0.0238 | 0.0002 | 6 | 5 | 0 | 0.004 | 0.0007 | 0.001 | 1 | 0.442 | 0.419 |
| `528b490` | 2026-12-14 | 3/3 | 0.0238 | 0.0002 | 6 | 5 | 0 | 0.004 | 0.0007 | 0.001 | 1 | 0.441 | 0.418 |
| `45106e9` | 2026-12-14 | 3/3 | 0.0238 | 0.0002 | 6 | 5 | 0 | 0.004 | 0.0007 | 0.001 | 1 | 0.441 | 0.418 |
| `27d62e3` | 2026-12-14 | 3/3 | 0.0238 | 0.0002 | 6 | 5 | 0 | 0.004 | 0.0007 | 0.001 | 1 | 0.441 | 0.419 |
| `f8fdf0a` | 2026-12-14 | 3/3 | 0.0237 | 0.0002 | 6 | 5 | 0 | 0.004 | 0.0007 | 0.001 | 1 | 0.44 | 0.418 |
| `5f0ab22` | 2026-12-14 | 3/3 | 0.0237 | 0.0002 | 6 | 5 | 0 | 0.004 | 0.0007 | 0.001 | 1 | 0.441 | 0.419 |
| `5980ffd` | 2026-12-14 | 3/3 | 0.0237 | 0.0002 | 6 | 5 | 0 | 0.004 | 0.0007 | 0.001 | 1 | 0.441 | 0.419 |
| `94b675a` | 2026-12-14 | 5/5 | 0.0236 | 0.0002 | 6 | 5 | 0 | 0.005 | 0.0008 | 0.001 | 1 | 0.442 | 0.419 |
| `2865189` | 2026-12-14 | 5/5 | 0.0275 | 0.0002 | 8 | 7 | 0 | 0.006 | 0.0008 | 0.001 | 2 | 0.489 | 0.466 |
| `0036d3b` | 2026-12-14 | 5/5 | 0.028 | 0.0002 | 8 | 7 | 0 | 0.006 | 0.0008 | 0.001 | 2 | 0.488 | 0.465 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.0276 | 0.0002 | 8 | 7 | 0 | 0.007 | 0.0009 | 0.001 | 2 | 0.488 | 0.465 |
| `da01bef` | 2026-12-14 | 5/5 | 0.0314 | 0.0002 | 9 | 8 | 0 | 0.007 | 0.0008 | 0.001 | 2 | 0.532 | 0.512 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0315 | 0.0002 | 9 | 8 | 0 | 0.008 | 0.0009 | 0.001 | 2 | 0.534 | 0.514 |
| `48375c8` | 2026-12-14 | 3/3 | 0.0315 | 0.0002 | 9 | 8 | 0 | 0.008 | 0.0009 | 0.001 | 2 | 0.534 | 0.514 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0315 | 0.0002 | 9 | 8 | 0 | 0.008 | 0.0009 | 0.001 | 2 | 0.534 | 0.514 |
| `b706282` | 2026-12-14 | 5/5 | 0.0316 | 0.0002 | 9 | 8 | 0 | 0.007 | 0.0008 | 0.001 | 2 | 0.533 | 0.513 |
| `e61af05` | 2026-12-14 | 5/5 | 0.0325 | 0.0002 | 9 | 8 | 0 | 0.008 | 0.0009 | 0.001 | 2 | 0.559 | 0.54 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0327 | 0.0002 | 9 | 8 | 0 | 0.008 | 0.0009 | 0.001 | 2 | 0.559 | 0.539 |
| `be6edc7` | 2026-12-14 | 5/5 | 0.0331 | 0.0002 | 9 | 8 | 0 | 0.007 | 0.0008 | 0.001 | 2 | 0.562 | 0.543 |
| `561bba1` | 2026-12-14 | 5/5 | 0.0328 | 0.0002 | 9 | 8 | 0 | 0.007 | 0.0008 | 0.001 | 2 | 0.563 | 0.543 |
| `d7a12ff` | 2026-12-15 | 5/5 | 0.0331 | 0.0002 | 9 | 8 | 0 | 0.007 | 0.0008 | 0.001 | 2 | 0.563 | 0.543 |
| `72ac1e6` | 2026-12-15 | 5/5 | 0.0328 | 0.0002 | 9 | 8 | 0 | 0.007 | 0.0008 | 0.001 | 2 | 0.564 | 0.544 |
| `0190b2b` | 2026-12-15 | 5/5 | 0.0333 | 0.0002 | 9 | 8 | 0 | 0.006 | 0.0007 | 0.001 | 2 | 0.567 | 0.548 |
| `725d165` | 2026-12-15 | 3/3 | 0.0333 | 0.0002 | 9 | 8 | 0 | 0.006 | 0.0007 | 0.001 | 2 | 0.569 | 0.55 |
| `9d2b77c` | 2026-12-15 | 5/5 | 0.0335 | 0.0002 | 9 | 8 | 0 | 0.006 | 0.0007 | 0.001 | 2 | 0.523 | 0.503 |
| `fe9d8f1` | 2026-12-15 | 5/5 | 0.0335 | 0.0002 | 9 | 8 | 0 | 0.007 | 0.0008 | 0.001 | 2 | 0.523 | 0.503 |
| `50acfac` | 2026-12-15 | 3/3 | 0.0335 | 0.0002 | 9 | 8 | 0 | 0.006 | 0.0007 | 0.001 | 2 | 0.522 | 0.502 |

### `test_ac1_003_solicitante_sin_areas_activas`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | 50acfac (2026-12-15 00:09:10) |
| Commits ejecutados | 55 |
| Primer commit PASSED | 8d11c4c (2026-12-14 23:20:41) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC1-003] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC1: Identificación de áreas o programas del solicitante |
| Descripción del criterio | El sistema debe identificar las áreas o programas académicos a los que pertenece el usuario solicitante. |
| Descripción del caso de prueba | Solicitante sin áreas activas (asegurar que quien no tiene áreas, o solo tiene áreas desactivadas, recibe un aviso claro en lugar del formulario y no puede registrar solicitudes ni mediante envíos directos) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0949 | 0.0707 | 0.0943 | 0.093 | 0.0943 | Mediana | 0.0967 | 100 |
| Verificación | 0.0073 | 0.0058 | 0.0067 | 0.00661 | 0.0067 | Mediana | 0.0074 | 100 |
| Consultas DB | 56 | 48 | 56 | 55.5 | 56 | Mediana | 56 | 100 |
| Lectura | 56 | 48 | 56 | 55.5 | 56 | Mediana | 56 | 100 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.03 | 0.003 | 0.027 | 0.0255 | 0.027 | Mediana | 0.036 | 100 |
| T. DB prom. | 0.0005 | 0.0001 | 0.0005 | 0.000447 | 0.0005 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 38 | 32 | 38 | 37.6 | ≤2 | Absoluta | 38 | 0 |
| Mem. peak | 0.71 | 0.616 | 0.71 | 0.715 | 0.71 | Mediana | 0.753 | 100 |
| Mem. final | 0.661 | 0.568 | 0.661 | 0.666 | 0.661 | Mediana | 0.704 | 100 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Solicitante sin áreas (`sin.area@uach.cl`) con sesión iniciada (`client_sin_area`).<br>✓ Área desactivada `"Programa de Música"`.<br>✓ Solicitante solo con esa área desactivada (`area.inactiva@uach.cl`) con sesión iniciada (`client_inactiva`).<br>✓ Fecha pedible y su bloque de las 08:10.<br>=================== | ===================<br>✓ Cerrar sesión y limpiar cookies de ambos clientes HTTP.<br>✓ Eliminar los usuarios y el área de prueba creados en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Con cada cliente, realizar `GET` a `/solicitar/` y a `/solicitar/area/`.<br>✓ Con cada cliente, enviar el paso 1 con una fecha y bloque válidos<br>✓ y luego el paso 3 con `acepta_terminos=1`.<br>=================== | ===================<br>✓ Todas las respuestas retornan `200 OK` con el título `"No puedes solicitar todavía"`.<br>✓ Ninguna muestra el formulario del paso 1 (`<form id="form-paso1">`).<br>✓ No se registra ninguna solicitud de ninguno de los dos usuarios.<br>=================== |

#### Código del test

_Archivo: `src/solicitudes/tests/test_solicitud_reserva.py` (líneas 411–458)_

```python
def test_ac1_003_solicitante_sin_areas_activas(fases):
    """[AC1-003] Solicitante sin áreas activas."""
    with fases.setup():
        # Solicitante sin áreas (`sin.area@uach.cl`) con sesión iniciada (`client_sin_area`).
        sin_area = _crear_usuario("sin.area@uach.cl")
        client_sin_area = _cliente(sin_area)
        # Área desactivada `"Programa de Música"`.
        area_inactiva = _crear_area("Programa de Música", activa=False)
        # Solicitante solo con esa área desactivada (`area.inactiva@uach.cl`) con sesión iniciada (`client_inactiva`).
        con_inactiva = _crear_usuario("area.inactiva@uach.cl", areas=[area_inactiva])
        client_inactiva = _cliente(con_inactiva)
        # Fecha pedible y su bloque de las 08:10.
        fecha = _fecha_base()
        bloque = _bloque(fecha, "08:10")

    try:
        with fases.ejecucion():
            respuestas = {}
            for nombre, client in (("sin_area", client_sin_area), ("inactiva", client_inactiva)):
                # Con cada cliente, realizar `GET` a `/solicitar/` y a `/solicitar/area/`.
                respuestas[nombre] = {
                    "solicitar": client.get(reverse("solicitar")),
                    "area": client.get(reverse("solicitar_area")),
                    # Con cada cliente, enviar el paso 1 con una fecha y bloque válidos
                    "paso1": _post_horario(client, fecha, [bloque]),
                    # y luego el paso 3 con `acepta_terminos=1`.
                    "paso3": _post_confirmacion(client),
                }

        with fases.verificacion():
            for nombre, r in respuestas.items():
                for clave in ("solicitar", "area", "paso1", "paso3"):
                    # Todas las respuestas retornan `200 OK` con el título `"No puedes solicitar todavía"`.
                    assert r[clave].status_code == 200, f"{nombre}/{clave}"
                    raiz = _dom(r[clave])
                    assert _titulo(raiz) == "No puedes solicitar todavía", f"{nombre}/{clave}"
                    # Ninguna muestra el formulario del paso 1 (`<form id="form-paso1">`).
                    assert raiz.primero("form", id="form-paso1") is None, f"{nombre}/{clave}"
            # No se registra ninguna solicitud de ninguno de los dos usuarios.
            assert not Solicitud.objects.filter(solicitante__in=[sin_area, con_inactiva]).exists()
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de ambos clientes HTTP.
            for client in (client_sin_area, client_inactiva):
                client.logout()
                client.cookies.clear()
            # Eliminar los usuarios y el área de prueba creados en base de datos.
            _eliminar(usuarios=[sin_area, con_inactiva], areas=[area_inactiva])
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.0707 | 0.0058 | 48 | 48 | 0 | 0.003 | 0.0001 | 0.001 | 32 | 0.616 | 0.568 |
| `da01bef` | 2026-12-14 | 5/5 | 0.0934 | 0.0059 | 56 | 56 | 0 | 0.036 | 0.0006 | 0.001 | 38 | 0.689 | 0.638 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0926 | 0.0059 | 56 | 56 | 0 | 0.023 | 0.0004 | 0.001 | 38 | 0.687 | 0.636 |
| `48375c8` | 2026-12-14 | 3/3 | 0.0926 | 0.0059 | 56 | 56 | 0 | 0.023 | 0.0004 | 0.001 | 38 | 0.688 | 0.637 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0926 | 0.0059 | 56 | 56 | 0 | 0.023 | 0.0004 | 0.001 | 38 | 0.688 | 0.638 |
| `b706282` | 2026-12-14 | 5/5 | 0.0933 | 0.0059 | 56 | 56 | 0 | 0.028 | 0.0005 | 0.001 | 38 | 0.689 | 0.638 |
| `e61af05` | 2026-12-14 | 5/5 | 0.0957 | 0.0067 | 56 | 56 | 0 | 0.03 | 0.0005 | 0.001 | 38 | 0.74 | 0.691 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0943 | 0.0066 | 56 | 56 | 0 | 0.024 | 0.0004 | 0.001 | 38 | 0.741 | 0.691 |
| `be6edc7` | 2026-12-14 | 5/5 | 0.0967 | 0.0067 | 56 | 56 | 0 | 0.028 | 0.0005 | 0.001 | 38 | 0.745 | 0.695 |
| `561bba1` | 2026-12-14 | 5/5 | 0.0959 | 0.0068 | 56 | 56 | 0 | 0.016 | 0.0003 | 0.001 | 38 | 0.749 | 0.699 |
| `d7a12ff` | 2026-12-15 | 5/5 | 0.0945 | 0.0068 | 56 | 56 | 0 | 0.03 | 0.0005 | 0.001 | 38 | 0.746 | 0.696 |
| `72ac1e6` | 2026-12-15 | 5/5 | 0.0954 | 0.0068 | 56 | 56 | 0 | 0.034 | 0.0006 | 0.001 | 38 | 0.748 | 0.698 |
| `0190b2b` | 2026-12-15 | 5/5 | 0.0945 | 0.0074 | 56 | 56 | 0 | 0.027 | 0.0005 | 0.001 | 38 | 0.753 | 0.704 |
| `725d165` | 2026-12-15 | 3/3 | 0.0943 | 0.0074 | 56 | 56 | 0 | 0.022 | 0.0004 | 0.001 | 38 | 0.753 | 0.704 |
| `9d2b77c` | 2026-12-15 | 5/5 | 0.0943 | 0.0072 | 56 | 56 | 0 | 0.026 | 0.0005 | 0.001 | 38 | 0.71 | 0.661 |
| `fe9d8f1` | 2026-12-15 | 5/5 | 0.095 | 0.0074 | 56 | 56 | 0 | 0.03 | 0.0005 | 0.001 | 38 | 0.71 | 0.66 |
| `50acfac` | 2026-12-15 | 3/3 | 0.0949 | 0.0073 | 56 | 56 | 0 | 0.03 | 0.0005 | 0.001 | 38 | 0.71 | 0.661 |

### `test_ac1_004_cambio_en_areas_durante_el_flujo`

| Campo | Valor |
| --- | --- |
| Salud | 80/100 |
| Última ejecución | 50acfac (2026-12-15 00:09:10) |
| Commits ejecutados | 55 |
| Primer commit PASSED | 8d11c4c (2026-12-14 23:20:41) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC1-004] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC1: Identificación de áreas o programas del solicitante |
| Descripción del criterio | El sistema debe identificar las áreas o programas académicos a los que pertenece el usuario solicitante. |
| Descripción del caso de prueba | Cambio en las áreas del usuario durante el flujo (verificar que si el área elegida se desactiva o se le retira al usuario a mitad del asistente, el sistema vuelve a identificar sus áreas vigentes y no permite enviar con un área que ya no le corresponde) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0575 | 0.0542 | 0.0589 | 0.0588 | 0.0589 | Mediana | 0.0608 | 100 |
| Verificación | 0.0023 | 0.0022 | 0.0024 | 0.00234 | 0.0024 | Mediana | 0.0025 | 100 |
| Consultas DB | 34 | 31 | 33 | 33.2 | 33 | Mediana | 34 | 0 |
| Lectura | 31 | 28 | 30 | 30.2 | 30 | Mediana | 31 | 0 |
| Escritura | 1 | 1 | 1 | 1 | 1 | Mediana | 1 | 100 |
| T. DB total | 0.016 | 0.012 | 0.016 | 0.0152 | 0.016 | Mediana | 0.017 | 100 |
| T. DB prom. | 0.0005 | 0.0004 | 0.0005 | 0.000465 | 0.0005 | Mediana | 0.0005 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 10 | 10 | 10 | 10 | ≤2 | Absoluta | 10 | 0 |
| Mem. peak | 0.893 | 0.86 | 0.903 | 0.913 | 0.887 | Mín. especial | 0.943 | 100 |
| Mem. final | 0.607 | 0.574 | 0.617 | 0.627 | 0.601 | Mín. especial | 0.657 | 100 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Áreas activas `"Comunicación Audiovisual"`, `"Magíster en Educación"` y `"Programa de Música"`.<br>✓ Solicitante 1 (`uno@uach.cl`) con las tres áreas, que eligió `"Comunicación Audiovisual"`<br>✓ y dejó el asistente en el paso 3 con el bloque de las 08:10.<br>✓ Solicitante 2 (`dos@uach.cl`) con `"Magíster en Educación"` y `"Programa de Música"`, que eligió `"Magíster en Educación"`<br>✓ y dejó el asistente en el paso 3 con el bloque de las 09:40.<br>✓ La administración desactiva `"Comunicación Audiovisual"`<br>✓ y le retira `"Magíster en Educación"` al solicitante 2.<br>=================== | ===================<br>✓ Cerrar sesión y limpiar cookies de ambos clientes HTTP.<br>✓ Eliminar los usuarios y las áreas de prueba creados en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Cada solicitante envía el paso 3 con `acepta_terminos=1`<br>✓ y luego realiza `GET` a `/solicitar/?paso=3`.<br>=================== | ===================<br>✓ No se registra ninguna solicitud con el área desactivada `"Comunicación Audiovisual"`.<br>✓ No se registra ninguna solicitud con el área retirada `"Magíster en Educación"`.<br>✓ Ninguno de los envíos registra una solicitud.<br>✓ Al solicitante 1 se le pide volver a elegir área (`302` a `/solicitar/area/?cambiar=1`).<br>✓ Al solicitante 2 se le fija su única área vigente y vuelve al paso 1 (`302` a `/solicitar/?paso=1`).<br>=================== |

#### Código del test

_Archivo: `src/solicitudes/tests/test_solicitud_reserva.py` (líneas 461–518)_

```python
def test_ac1_004_cambio_en_areas_durante_el_flujo(fases):
    """[AC1-004] Cambio en las áreas del usuario durante el flujo."""
    with fases.setup():
        # Áreas activas `"Comunicación Audiovisual"`, `"Magíster en Educación"` y `"Programa de Música"`.
        area_a = _crear_area("Comunicación Audiovisual")
        area_b = _crear_area("Magíster en Educación")
        area_c = _crear_area("Programa de Música")
        fecha = _fecha_base()
        # Solicitante 1 (`uno@uach.cl`) con las tres áreas, que eligió `"Comunicación Audiovisual"`
        uno = _crear_usuario("uno@uach.cl", areas=[area_a, area_b, area_c])
        client_uno = _cliente(uno)
        _elegir_area(client_uno, area_a)
        # y dejó el asistente en el paso 3 con el bloque de las 08:10.
        _preparar_confirmacion(client_uno, fecha, [_bloque(fecha, "08:10")])
        # Solicitante 2 (`dos@uach.cl`) con `"Magíster en Educación"` y `"Programa de Música"`, que eligió `"Magíster en Educación"`
        dos = _crear_usuario("dos@uach.cl", areas=[area_b, area_c])
        client_dos = _cliente(dos)
        _elegir_area(client_dos, area_b)
        # y dejó el asistente en el paso 3 con el bloque de las 09:40.
        _preparar_confirmacion(client_dos, fecha, [_bloque(fecha, "09:40")])
        # La administración desactiva `"Comunicación Audiovisual"`
        area_a.activa = False
        area_a.save()
        # y le retira `"Magíster en Educación"` al solicitante 2.
        dos.areas.remove(area_b)

    try:
        with fases.ejecucion():
            # Cada solicitante envía el paso 3 con `acepta_terminos=1`
            envio_uno = _post_confirmacion(client_uno)
            envio_dos = _post_confirmacion(client_dos)
            # y luego realiza `GET` a `/solicitar/?paso=3`.
            retorno_uno = client_uno.get(_url("solicitar", paso=3))
            retorno_dos = client_dos.get(_url("solicitar", paso=3))

        with fases.verificacion():
            # No se registra ninguna solicitud con el área desactivada `"Comunicación Audiovisual"`.
            assert not Solicitud.objects.filter(area=area_a).exists()
            # No se registra ninguna solicitud con el área retirada `"Magíster en Educación"`.
            assert not Solicitud.objects.filter(area=area_b).exists()
            # Ninguno de los envíos registra una solicitud.
            assert envio_uno.status_code != 302 or "/solicitar/enviada/" not in envio_uno["Location"]
            assert envio_dos.status_code != 302 or "/solicitar/enviada/" not in envio_dos["Location"]
            assert not Solicitud.objects.filter(solicitante__in=[uno, dos]).exists()
            # Al solicitante 1 se le pide volver a elegir área (`302` a `/solicitar/area/?cambiar=1`).
            assert retorno_uno.status_code == 302
            assert retorno_uno["Location"] == "/solicitar/area/?cambiar=1"
            # Al solicitante 2 se le fija su única área vigente y vuelve al paso 1 (`302` a `/solicitar/?paso=1`).
            assert retorno_dos.status_code == 302
            assert retorno_dos["Location"] == "/solicitar/?paso=1"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de ambos clientes HTTP.
            for client in (client_uno, client_dos):
                client.logout()
                client.cookies.clear()
            # Eliminar los usuarios y las áreas de prueba creados en base de datos.
            _eliminar(usuarios=[uno, dos], areas=[area_a, area_b, area_c])
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.0542 | 0.0024 | 31 | 28 | 1 | 0.014 | 0.0005 | 0.001 | 10 | 0.86 | 0.574 |
| `da01bef` | 2026-12-14 | 5/5 | 0.0581 | 0.0024 | 32 | 29 | 1 | 0.017 | 0.0005 | 0.001 | 10 | 0.898 | 0.612 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0585 | 0.0024 | 33 | 30 | 1 | 0.016 | 0.0005 | 0.001 | 10 | 0.9 | 0.616 |
| `48375c8` | 2026-12-14 | 3/3 | 0.0585 | 0.0024 | 33 | 30 | 1 | 0.016 | 0.0005 | 0.001 | 10 | 0.901 | 0.617 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0581 | 0.0024 | 33 | 30 | 1 | 0.015 | 0.0005 | 0.001 | 10 | 0.903 | 0.617 |
| `b706282` | 2026-12-14 | 5/5 | 0.0589 | 0.0024 | 33 | 30 | 1 | 0.014 | 0.0004 | 0.001 | 10 | 0.903 | 0.617 |
| `e61af05` | 2026-12-14 | 5/5 | 0.0594 | 0.0022 | 33 | 30 | 1 | 0.017 | 0.0005 | 0.001 | 10 | 0.925 | 0.638 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0597 | 0.0024 | 33 | 30 | 1 | 0.012 | 0.0004 | 0.001 | 10 | 0.927 | 0.64 |
| `be6edc7` | 2026-12-14 | 5/5 | 0.0593 | 0.0024 | 33 | 30 | 1 | 0.014 | 0.0004 | 0.001 | 10 | 0.93 | 0.644 |
| `561bba1` | 2026-12-14 | 5/5 | 0.0596 | 0.0022 | 33 | 30 | 1 | 0.014 | 0.0004 | 0.001 | 10 | 0.936 | 0.651 |
| `d7a12ff` | 2026-12-15 | 5/5 | 0.0608 | 0.0025 | 34 | 31 | 1 | 0.014 | 0.0004 | 0.001 | 10 | 0.936 | 0.652 |
| `72ac1e6` | 2026-12-15 | 5/5 | 0.0606 | 0.0025 | 34 | 31 | 1 | 0.017 | 0.0005 | 0.001 | 10 | 0.94 | 0.655 |
| `0190b2b` | 2026-12-15 | 5/5 | 0.0606 | 0.0022 | 34 | 31 | 1 | 0.016 | 0.0005 | 0.001 | 10 | 0.943 | 0.657 |
| `725d165` | 2026-12-15 | 3/3 | 0.0606 | 0.0022 | 34 | 31 | 1 | 0.016 | 0.0005 | 0.001 | 10 | 0.939 | 0.653 |
| `9d2b77c` | 2026-12-15 | 5/5 | 0.0581 | 0.0022 | 34 | 31 | 1 | 0.014 | 0.0004 | 0.001 | 10 | 0.887 | 0.601 |
| `fe9d8f1` | 2026-12-15 | 5/5 | 0.0575 | 0.0023 | 34 | 31 | 1 | 0.016 | 0.0005 | 0.001 | 10 | 0.893 | 0.607 |
| `50acfac` | 2026-12-15 | 3/3 | 0.0575 | 0.0023 | 34 | 31 | 1 | 0.016 | 0.0005 | 0.001 | 10 | 0.893 | 0.607 |

### `test_ac1_005_acceso_restringido_a_solicitantes`

| Campo | Valor |
| --- | --- |
| Salud | 82/100 |
| Última ejecución | 50acfac (2026-12-15 00:09:10) |
| Commits ejecutados | 55 |
| Primer commit PASSED | dc057b4 (2026-12-14 22:50:11) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC1-005] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC1: Identificación de áreas o programas del solicitante |
| Descripción del criterio | El sistema debe identificar las áreas o programas académicos a los que pertenece el usuario solicitante. |
| Descripción del caso de prueba | Acceso restringido a solicitantes autenticados (impedir que usuarios sin sesión o sin el rol Solicitante accedan al asistente o consulten las áreas, redirigiéndolos al ingreso correspondiente) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0111 | 0.0109 | 0.0111 | 0.0112 | 0.0111 | Mediana | 0.0115 | 100 |
| Verificación | 0.0009 | 0.0008 | 0.0009 | 0.000878 | 0.0009 | Mediana | 0.0009 | 100 |
| Consultas DB | 6 | 6 | 6 | 6 | 6 | Mediana | 6 | 100 |
| Lectura | 6 | 6 | 6 | 6 | 6 | Mediana | 6 | 100 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.002 | 0.002 | 0.003 | 0.00325 | 0.003 | Mediana | 0.005 | 100 |
| T. DB prom. | 0.0003 | 0.0003 | 0.0005 | 0.000547 | 0.0005 | Mediana | 0.0008 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 2 | 2 | 2 | 2 | ≤2 | Absoluta | 2 | 100 |
| Mem. peak | 0.194 | 0.184 | 0.186 | 0.187 | 0.184 | Mín. especial | 0.195 | 9 |
| Mem. final | 0.155 | 0.146 | 0.148 | 0.148 | 0.146 | Mín. especial | 0.156 | 10 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Cliente HTTP sin sesión autenticada (`anonimo`).<br>✓ Área activa `"Comunicación Audiovisual"`.<br>✓ Usuario con rol `Validador` y sin rol `Solicitante` (`validador@uach.cl`), asociado al área, con sesión iniciada.<br>=================== | ===================<br>✓ Cerrar sesión y limpiar cookies de ambos clientes HTTP.<br>✓ Eliminar el usuario y el área de prueba creados en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Sin sesión, realizar `GET` a `/solicitar/` y a `/solicitar/area/`<br>✓ y enviar el paso 3 con `acepta_terminos=1`.<br>✓ Con el usuario validador, realizar `GET` a `/solicitar/` y a `/solicitar/area/`.<br>=================== | ===================<br>✓ Sin sesión, `/solicitar/` redirige con `302` a `/solicitante/entrar/?next=/solicitar/`.<br>✓ Sin sesión, `/solicitar/area/` redirige con `302` a `/solicitante/entrar/?next=/solicitar/area/`.<br>✓ El envío sin sesión redirige con `302` al ingreso de solicitantes.<br>✓ El validador sin rol `Solicitante` es redirigido con `302` al ingreso de solicitantes en ambas rutas.<br>✓ No se registra ninguna solicitud.<br>=================== |

#### Código del test

_Archivo: `src/solicitudes/tests/test_solicitud_reserva.py` (líneas 521–566)_

```python
def test_ac1_005_acceso_restringido_a_solicitantes(fases):
    """[AC1-005] Acceso restringido a solicitantes autenticados."""
    with fases.setup():
        # Cliente HTTP sin sesión autenticada (`anonimo`).
        anonimo = _cliente()
        # Área activa `"Comunicación Audiovisual"`.
        area = _crear_area("Comunicación Audiovisual")
        # Usuario con rol `Validador` y sin rol `Solicitante` (`validador@uach.cl`), asociado al área, con sesión iniciada.
        validador = _crear_usuario("validador@uach.cl", roles=[Rol.VALIDADOR], areas=[area])
        client_validador = _cliente(validador)

    try:
        with fases.ejecucion():
            # Sin sesión, realizar `GET` a `/solicitar/` y a `/solicitar/area/`
            anon_solicitar = anonimo.get(reverse("solicitar"))
            anon_area = anonimo.get(reverse("solicitar_area"))
            # y enviar el paso 3 con `acepta_terminos=1`.
            anon_envio = _post_confirmacion(anonimo)
            # Con el usuario validador, realizar `GET` a `/solicitar/` y a `/solicitar/area/`.
            val_solicitar = client_validador.get(reverse("solicitar"))
            val_area = client_validador.get(reverse("solicitar_area"))

        with fases.verificacion():
            # Sin sesión, `/solicitar/` redirige con `302` a `/solicitante/entrar/?next=/solicitar/`.
            assert anon_solicitar.status_code == 302
            assert anon_solicitar["Location"] == "/solicitante/entrar/?next=/solicitar/"
            # Sin sesión, `/solicitar/area/` redirige con `302` a `/solicitante/entrar/?next=/solicitar/area/`.
            assert anon_area.status_code == 302
            assert anon_area["Location"] == "/solicitante/entrar/?next=/solicitar/area/"
            # El envío sin sesión redirige con `302` al ingreso de solicitantes.
            assert anon_envio.status_code == 302
            assert anon_envio["Location"].startswith("/solicitante/entrar/")
            # El validador sin rol `Solicitante` es redirigido con `302` al ingreso de solicitantes en ambas rutas.
            for respuesta in (val_solicitar, val_area):
                assert respuesta.status_code == 302
                assert respuesta["Location"].startswith("/solicitante/entrar/")
            # No se registra ninguna solicitud.
            assert Solicitud.objects.count() == 0
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de ambos clientes HTTP.
            client_validador.logout()
            for client in (anonimo, client_validador):
                client.cookies.clear()
            # Eliminar el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[validador], areas=[area])
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-12-14 | 5/5 | 0.0113 | 0.0009 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 2 | 0.186 | 0.147 |
| `23d383d` | 2026-12-14 | 5/5 | 0.0115 | 0.0009 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 2 | 0.186 | 0.148 |
| `b7b9a84` | 2026-12-14 | 5/5 | 0.0111 | 0.0009 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 2 | 0.187 | 0.148 |
| `78208b6` | 2026-12-14 | 5/5 | 0.011 | 0.0009 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 2 | 0.186 | 0.148 |
| `124ae67` | 2026-12-14 | 5/5 | 0.0114 | 0.0009 | 6 | 6 | 0 | 0.002 | 0.0003 | 0.001 | 2 | 0.186 | 0.148 |
| `73fdaab` | 2026-12-14 | 5/5 | 0.0111 | 0.0009 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 2 | 0.186 | 0.148 |
| `4ce86c7` | 2026-12-14 | 5/5 | 0.011 | 0.0009 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 2 | 0.186 | 0.147 |
| `c199a04` | 2026-12-14 | 3/3 | 0.011 | 0.0009 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 2 | 0.186 | 0.147 |
| `9e699cd` | 2026-12-14 | 3/3 | 0.011 | 0.0009 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 2 | 0.185 | 0.147 |
| `09db5d1` | 2026-12-14 | 5/5 | 0.0111 | 0.0008 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 2 | 0.186 | 0.148 |
| `528b490` | 2026-12-14 | 3/3 | 0.0111 | 0.0008 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 2 | 0.186 | 0.148 |
| `45106e9` | 2026-12-14 | 3/3 | 0.0111 | 0.0008 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 2 | 0.185 | 0.147 |
| `27d62e3` | 2026-12-14 | 3/3 | 0.0111 | 0.0008 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 2 | 0.186 | 0.148 |
| `f8fdf0a` | 2026-12-14 | 3/3 | 0.0111 | 0.0008 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 2 | 0.186 | 0.148 |
| `5f0ab22` | 2026-12-14 | 3/3 | 0.0111 | 0.0008 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 2 | 0.186 | 0.147 |
| `5980ffd` | 2026-12-14 | 3/3 | 0.0111 | 0.0008 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 2 | 0.186 | 0.148 |
| `94b675a` | 2026-12-14 | 5/5 | 0.0114 | 0.0009 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 2 | 0.186 | 0.148 |
| `2865189` | 2026-12-14 | 5/5 | 0.0113 | 0.0009 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 2 | 0.186 | 0.148 |
| `0036d3b` | 2026-12-14 | 5/5 | 0.0111 | 0.0009 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 2 | 0.186 | 0.148 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.011 | 0.0009 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 2 | 0.186 | 0.148 |
| `da01bef` | 2026-12-14 | 5/5 | 0.0111 | 0.0009 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 2 | 0.186 | 0.148 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0112 | 0.0009 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 2 | 0.187 | 0.148 |
| `48375c8` | 2026-12-14 | 3/3 | 0.0112 | 0.0009 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 2 | 0.186 | 0.148 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0112 | 0.0009 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 2 | 0.187 | 0.148 |
| `b706282` | 2026-12-14 | 5/5 | 0.0112 | 0.0009 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.001 | 2 | 0.186 | 0.148 |
| `e61af05` | 2026-12-14 | 3/3 | 0.0112 | 0.0009 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 2 | 0.186 | 0.148 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0111 | 0.0009 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 2 | 0.185 | 0.146 |
| `be6edc7` | 2026-12-14 | 3/3 | 0.0111 | 0.0009 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 2 | 0.185 | 0.146 |
| `561bba1` | 2026-12-14 | 5/5 | 0.0111 | 0.0009 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 2 | 0.185 | 0.147 |
| `d7a12ff` | 2026-12-15 | 5/5 | 0.0112 | 0.0009 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 2 | 0.184 | 0.146 |
| `72ac1e6` | 2026-12-15 | 5/5 | 0.0109 | 0.0009 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 2 | 0.185 | 0.147 |
| `0190b2b` | 2026-12-15 | 5/5 | 0.0113 | 0.0009 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 2 | 0.185 | 0.146 |
| `725d165` | 2026-12-15 | 3/3 | 0.0113 | 0.0009 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 2 | 0.185 | 0.146 |
| `9d2b77c` | 2026-12-15 | 5/5 | 0.0113 | 0.0008 | 6 | 6 | 0 | 0.002 | 0.0003 | 0.001 | 2 | 0.195 | 0.156 |
| `fe9d8f1` | 2026-12-15 | 5/5 | 0.0111 | 0.0009 | 6 | 6 | 0 | 0.002 | 0.0003 | 0.001 | 2 | 0.194 | 0.155 |
| `50acfac` | 2026-12-15 | 3/3 | 0.0111 | 0.0009 | 6 | 6 | 0 | 0.002 | 0.0003 | 0.001 | 2 | 0.194 | 0.155 |

### `test_ac10_001_visualizacion_de_los_terminos`

| Campo | Valor |
| --- | --- |
| Salud | 80/100 |
| Última ejecución | 50acfac (2026-12-15 00:09:10) |
| Commits ejecutados | 55 |
| Primer commit PASSED | 8d11c4c (2026-12-14 23:20:41) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC10-001] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC10: Términos y condiciones de uso |
| Descripción del criterio | El sistema debe mostrar, en el formulario de solicitud, los términos y condiciones de uso del servicio. La solicitud solo puede ingresarse si los términos y condiciones han sido aceptados. |
| Descripción del caso de prueba | Visualización de los términos y condiciones (confirmar que antes de enviar se muestran los términos vigentes completos, con la casilla de aceptación desmarcada y el envío deshabilitado) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0356 | 0.0259 | 0.0312 | 0.0326 | 0.0312 | Mediana | 0.0372 | 100 |
| Verificación | 0.0007 | 0.0006 | 0.0006 | 0.000641 | 0.0006 | Mediana | 0.0007 | 100 |
| Consultas DB | 12 | 7 | 8 | 9.59 | 8 | Mediana | 12 | 0 |
| Lectura | 12 | 7 | 8 | 9.59 | 8 | Mediana | 12 | 0 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.009 | 0.003 | 0.005 | 0.00612 | 0.005 | Mediana | 0.009 | 100 |
| T. DB prom. | 0.0008 | 0.0004 | 0.0006 | 0.000635 | 0.0006 | Mediana | 0.0008 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 1 | 1 | 1 | 1 | ≤2 | Absoluta | 1 | 100 |
| Mem. peak | 0.536 | 0.5 | 0.544 | 0.555 | 0.53 | Mín. especial | 0.585 | 100 |
| Mem. final | 0.478 | 0.446 | 0.488 | 0.497 | 0.472 | Mín. especial | 0.528 | 100 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.<br>✓ Asistente en el paso 3 con el bloque de las 08:10 de la fecha pedible.<br>✓ Términos vigentes configurados por la administración.<br>=================== | ===================<br>✓ Cerrar sesión y limpiar cookies del cliente HTTP.<br>✓ Eliminar el usuario y el área de prueba creados en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Realizar `GET` a `/solicitar/?paso=3` y parsear su HTML.<br>=================== | ===================<br>✓ La región `"Términos y condiciones"` muestra el texto completo de los términos vigentes.<br>✓ La casilla `acepta_terminos` está vinculada a su `<label>`<br>✓ y está desmarcada.<br>✓ El botón `"Confirmar y enviar solicitud"` queda deshabilitado mientras no se acepte (`:disabled="!acepta"`, `acepta: false`).<br>=================== |

#### Código del test

_Archivo: `src/solicitudes/tests/test_solicitud_reserva.py` (líneas 2940–2979)_

```python
def test_ac10_001_visualizacion_de_los_terminos(fases):
    """[AC10-001] Visualización de los términos y condiciones."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        # Asistente en el paso 3 con el bloque de las 08:10 de la fecha pedible.
        fecha = _fecha_base()
        _preparar_confirmacion(client, fecha, [_bloque(fecha, "08:10")])
        # Términos vigentes configurados por la administración.
        terminos = Parametros.cargar().terminos

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/solicitar/?paso=3` y parsear su HTML.
            raiz = _dom(client.get(_url("solicitar", paso=3)))

        with fases.verificacion():
            # La región `"Términos y condiciones"` muestra el texto completo de los términos vigentes.
            region = _region_terminos(raiz)
            assert region is not None
            assert region.texto == " ".join(terminos.split())
            # La casilla `acepta_terminos` está vinculada a su `<label>`
            label, casilla = _control_de(raiz, "He leído y acepto los términos y condiciones de uso de la sala")
            assert label is not None and casilla is not None
            assert casilla.attrs.get("type") == "checkbox" and casilla.attrs.get("name") == "acepta_terminos"
            # y está desmarcada.
            assert "checked" not in casilla.attrs
            # El botón `"Confirmar y enviar solicitud"` queda deshabilitado mientras no se acepte (`:disabled="!acepta"`, `acepta: false`).
            boton = next(b for b in raiz.buscar("button") if b.texto == "Confirmar y enviar solicitud")
            assert boton.attrs.get(":disabled") == "!acepta"
            assert "acepta: false" in raiz.primero("main").attrs.get("x-data", "")
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.0259 | 0.0006 | 7 | 7 | 0 | 0.003 | 0.0004 | 0.001 | 1 | 0.5 | 0.446 |
| `da01bef` | 2026-12-14 | 5/5 | 0.0302 | 0.0006 | 8 | 8 | 0 | 0.005 | 0.0006 | 0.001 | 1 | 0.537 | 0.481 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0297 | 0.0006 | 8 | 8 | 0 | 0.005 | 0.0006 | 0.001 | 1 | 0.544 | 0.488 |
| `48375c8` | 2026-12-14 | 3/3 | 0.0297 | 0.0006 | 8 | 8 | 0 | 0.005 | 0.0006 | 0.001 | 1 | 0.544 | 0.487 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0297 | 0.0006 | 8 | 8 | 0 | 0.005 | 0.0006 | 0.001 | 1 | 0.544 | 0.487 |
| `b706282` | 2026-12-14 | 5/5 | 0.0299 | 0.0006 | 8 | 8 | 0 | 0.005 | 0.0006 | 0.001 | 1 | 0.543 | 0.486 |
| `e61af05` | 2026-12-14 | 5/5 | 0.0311 | 0.0006 | 8 | 8 | 0 | 0.005 | 0.0006 | 0.001 | 1 | 0.569 | 0.507 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0312 | 0.0007 | 8 | 8 | 0 | 0.005 | 0.0006 | 0.001 | 1 | 0.568 | 0.507 |
| `be6edc7` | 2026-12-14 | 5/5 | 0.0317 | 0.0006 | 8 | 8 | 0 | 0.006 | 0.0008 | 0.001 | 1 | 0.573 | 0.512 |
| `561bba1` | 2026-12-14 | 5/5 | 0.0312 | 0.0006 | 8 | 8 | 0 | 0.005 | 0.0006 | 0.001 | 1 | 0.58 | 0.519 |
| `d7a12ff` | 2026-12-15 | 5/5 | 0.0363 | 0.0007 | 12 | 12 | 0 | 0.007 | 0.0006 | 0.001 | 1 | 0.581 | 0.524 |
| `72ac1e6` | 2026-12-15 | 5/5 | 0.0372 | 0.0006 | 12 | 12 | 0 | 0.008 | 0.0007 | 0.001 | 1 | 0.58 | 0.523 |
| `0190b2b` | 2026-12-15 | 5/5 | 0.0369 | 0.0007 | 12 | 12 | 0 | 0.007 | 0.0006 | 0.001 | 1 | 0.585 | 0.528 |
| `725d165` | 2026-12-15 | 3/3 | 0.0369 | 0.0007 | 12 | 12 | 0 | 0.007 | 0.0006 | 0.001 | 1 | 0.583 | 0.526 |
| `9d2b77c` | 2026-12-15 | 5/5 | 0.0353 | 0.0007 | 12 | 12 | 0 | 0.008 | 0.0007 | 0.001 | 1 | 0.53 | 0.472 |
| `fe9d8f1` | 2026-12-15 | 5/5 | 0.0356 | 0.0007 | 12 | 12 | 0 | 0.009 | 0.0008 | 0.001 | 1 | 0.536 | 0.479 |
| `50acfac` | 2026-12-15 | 3/3 | 0.0356 | 0.0007 | 12 | 12 | 0 | 0.009 | 0.0008 | 0.001 | 1 | 0.536 | 0.478 |

### `test_ac10_002_envio_sin_aceptar_los_terminos`

| Campo | Valor |
| --- | --- |
| Salud | 79/100 |
| Última ejecución | 50acfac (2026-12-15 00:09:10) |
| Commits ejecutados | 55 |
| Primer commit PASSED | 8d11c4c (2026-12-14 23:20:41) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC10-002] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC10: Términos y condiciones de uso |
| Descripción del criterio | El sistema debe mostrar, en el formulario de solicitud, los términos y condiciones de uso del servicio. La solicitud solo puede ingresarse si los términos y condiciones han sido aceptados. |
| Descripción del caso de prueba | Envío sin aceptar los términos (asegurar que el servidor rechaza la solicitud y no registra nada si no se aceptaron los términos, aunque se eluda el bloqueo del botón) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.035 | 0.0245 | 0.0303 | 0.0315 | 0.0303 | Mediana | 0.0353 | 100 |
| Verificación | 0.0042 | 0.0039 | 0.0041 | 0.00409 | 0.0041 | Mediana | 0.0043 | 100 |
| Consultas DB | 12 | 7 | 8 | 9.59 | 8 | Mediana | 12 | 0 |
| Lectura | 12 | 7 | 8 | 9.59 | 8 | Mediana | 12 | 0 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.008 | 0.004 | 0.006 | 0.00624 | 0.006 | Mediana | 0.009 | 100 |
| T. DB prom. | 0.0007 | 0.0004 | 0.0007 | 0.000671 | 0.0007 | Mediana | 0.0008 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 1 | 1 | 1 | 1 | ≤2 | Absoluta | 1 | 100 |
| Mem. peak | 0.503 | 0.477 | 0.518 | 0.525 | 0.503 | Mín. especial | 0.551 | 100 |
| Mem. final | 0.464 | 0.428 | 0.473 | 0.483 | 0.457 | Mín. especial | 0.512 | 88 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.<br>✓ Asistente en el paso 3 con el bloque de las 08:10 de la fecha pedible.<br>=================== | ===================<br>✓ Cerrar sesión y limpiar cookies del cliente HTTP.<br>✓ Eliminar el usuario y el área de prueba creados en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Enviar el paso 3 sin el campo `acepta_terminos`.<br>=================== | ===================<br>✓ La respuesta retorna `200 OK` con el título `"Paso 3: Revisión y confirmación"`<br>✓ y el error `"Tienes que aceptar los términos y condiciones para enviar la solicitud."`.<br>✓ No se registra ninguna solicitud del usuario.<br>=================== |

#### Código del test

_Archivo: `src/solicitudes/tests/test_solicitud_reserva.py` (líneas 2982–3012)_

```python
def test_ac10_002_envio_sin_aceptar_los_terminos(fases):
    """[AC10-002] Envío sin aceptar los términos."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        # Asistente en el paso 3 con el bloque de las 08:10 de la fecha pedible.
        fecha = _fecha_base()
        _preparar_confirmacion(client, fecha, [_bloque(fecha, "08:10")])

    try:
        with fases.ejecucion():
            # Enviar el paso 3 sin el campo `acepta_terminos`.
            response = _post_confirmacion(client, acepta=None)

        with fases.verificacion():
            # La respuesta retorna `200 OK` con el título `"Paso 3: Revisión y confirmación"`
            assert response.status_code == 200
            assert _titulo(_dom(response)) == "Paso 3: Revisión y confirmación"
            # y el error `"Tienes que aceptar los términos y condiciones para enviar la solicitud."`.
            assert "Tienes que aceptar los términos y condiciones para enviar la solicitud." in _errores(_dom(response))
            # No se registra ninguna solicitud del usuario.
            assert not Solicitud.objects.filter(solicitante=usuario).exists()
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.0245 | 0.0039 | 7 | 7 | 0 | 0.005 | 0.0007 | 0.001 | 1 | 0.477 | 0.428 |
| `da01bef` | 2026-12-14 | 5/5 | 0.0289 | 0.0039 | 8 | 8 | 0 | 0.006 | 0.0008 | 0.001 | 1 | 0.513 | 0.469 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0289 | 0.0039 | 8 | 8 | 0 | 0.006 | 0.0008 | 0.001 | 1 | 0.517 | 0.473 |
| `48375c8` | 2026-12-14 | 3/3 | 0.0289 | 0.0039 | 8 | 8 | 0 | 0.006 | 0.0008 | 0.001 | 1 | 0.518 | 0.473 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0288 | 0.0039 | 8 | 8 | 0 | 0.005 | 0.0006 | 0.001 | 1 | 0.517 | 0.472 |
| `b706282` | 2026-12-14 | 5/5 | 0.0286 | 0.0039 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 1 | 0.518 | 0.473 |
| `e61af05` | 2026-12-14 | 5/5 | 0.0299 | 0.0041 | 8 | 8 | 0 | 0.006 | 0.0008 | 0.001 | 1 | 0.54 | 0.495 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0303 | 0.0042 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 1 | 0.54 | 0.494 |
| `be6edc7` | 2026-12-14 | 5/5 | 0.03 | 0.0042 | 8 | 8 | 0 | 0.005 | 0.0006 | 0.001 | 1 | 0.544 | 0.498 |
| `561bba1` | 2026-12-14 | 5/5 | 0.0305 | 0.0042 | 8 | 8 | 0 | 0.005 | 0.0006 | 0.001 | 1 | 0.551 | 0.505 |
| `d7a12ff` | 2026-12-15 | 5/5 | 0.0349 | 0.0041 | 12 | 12 | 0 | 0.008 | 0.0007 | 0.001 | 1 | 0.546 | 0.51 |
| `72ac1e6` | 2026-12-15 | 5/5 | 0.0352 | 0.0041 | 12 | 12 | 0 | 0.008 | 0.0007 | 0.001 | 1 | 0.546 | 0.51 |
| `0190b2b` | 2026-12-15 | 5/5 | 0.0353 | 0.0043 | 12 | 12 | 0 | 0.009 | 0.0008 | 0.001 | 1 | 0.549 | 0.512 |
| `725d165` | 2026-12-15 | 3/3 | 0.0349 | 0.0043 | 12 | 12 | 0 | 0.008 | 0.0007 | 0.001 | 1 | 0.546 | 0.51 |
| `9d2b77c` | 2026-12-15 | 5/5 | 0.0352 | 0.0042 | 12 | 12 | 0 | 0.005 | 0.0004 | 0.001 | 1 | 0.504 | 0.457 |
| `fe9d8f1` | 2026-12-15 | 5/5 | 0.035 | 0.0042 | 12 | 12 | 0 | 0.008 | 0.0007 | 0.001 | 1 | 0.503 | 0.464 |
| `50acfac` | 2026-12-15 | 3/3 | 0.035 | 0.0042 | 12 | 12 | 0 | 0.008 | 0.0007 | 0.001 | 1 | 0.503 | 0.464 |

### `test_ac10_003_envio_con_los_terminos_aceptados`

| Campo | Valor |
| --- | --- |
| Salud | 52/100 |
| Última ejecución | 50acfac (2026-12-15 00:09:10) |
| Commits ejecutados | 55 |
| Primer commit PASSED | 8d11c4c (2026-12-14 23:20:41) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC10-003] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC10: Términos y condiciones de uso |
| Descripción del criterio | El sistema debe mostrar, en el formulario de solicitud, los términos y condiciones de uso del servicio. La solicitud solo puede ingresarse si los términos y condiciones han sido aceptados. |
| Descripción del caso de prueba | Envío con los términos aceptados (verificar que al aceptar los términos la solicitud se registra correctamente) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.034 | 0.0233 | 0.0243 | 0.0281 | 0.0243 | Mediana | 0.0345 | 100 |
| Verificación | 0.0011 | 0.0011 | 0.0011 | 0.00113 | 0.0011 | Mediana | 0.0012 | 100 |
| Consultas DB | 36 | 28 | 28 | 31.3 | 28 | Mediana | 36 | 0 |
| Lectura | 29 | 21 | 21 | 24.3 | 21 | Mediana | 29 | 0 |
| Escritura | 3 | 3 | 3 | 3 | 3 | Mediana | 3 | 100 |
| T. DB total | 0.017 | 0.008 | 0.01 | 0.0119 | 0.01 | Mediana | 0.017 | 0 |
| T. DB prom. | 0.0005 | 0.0003 | 0.0004 | 0.000394 | 0.0004 | Mediana | 0.0005 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 10 | 5 | 5 | 7.06 | ≤2 | Absoluta | 10 | 0 |
| Mem. peak | 0.397 | 0.384 | 0.386 | 0.39 | 0.386 | Mediana | 0.398 | 8 |
| Mem. final | 0.074 | 0.064 | 0.066 | 0.0691 | 0.064 | Mín. especial | 0.075 | 9 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.<br>✓ Asistente en el paso 3 con el bloque de las 08:10 de la fecha pedible.<br>=================== | ===================<br>✓ Cerrar sesión y limpiar cookies del cliente HTTP.<br>✓ Eliminar la solicitud, el usuario y el área de prueba creados en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Enviar el paso 3 con `acepta_terminos=1` (el valor de la casilla).<br>=================== | ===================<br>✓ Se registra exactamente una solicitud del usuario<br>✓ y la respuesta redirige con `302` a `/solicitar/enviada/<id>/`.<br>=================== |

#### Código del test

_Archivo: `src/solicitudes/tests/test_solicitud_reserva.py` (líneas 3015–3043)_

```python
def test_ac10_003_envio_con_los_terminos_aceptados(fases):
    """[AC10-003] Envío con los términos aceptados."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        # Asistente en el paso 3 con el bloque de las 08:10 de la fecha pedible.
        fecha = _fecha_base()
        _preparar_confirmacion(client, fecha, [_bloque(fecha, "08:10")])

    try:
        with fases.ejecucion():
            # Enviar el paso 3 con `acepta_terminos=1` (el valor de la casilla).
            response = _post_confirmacion(client, acepta="1")

        with fases.verificacion():
            # Se registra exactamente una solicitud del usuario
            solicitud = Solicitud.objects.get(solicitante=usuario)
            # y la respuesta redirige con `302` a `/solicitar/enviada/<id>/`.
            assert response.status_code == 302
            assert response["Location"] == f"/solicitar/enviada/{solicitud.id}/"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar la solicitud, el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.0233 | 0.0011 | 28 | 21 | 3 | 0.008 | 0.0003 | 0.001 | 5 | 0.385 | 0.066 |
| `da01bef` | 2026-12-14 | 5/5 | 0.0237 | 0.0011 | 28 | 21 | 3 | 0.01 | 0.0004 | 0.001 | 5 | 0.385 | 0.066 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0242 | 0.0011 | 28 | 21 | 3 | 0.01 | 0.0004 | 0.001 | 5 | 0.384 | 0.064 |
| `48375c8` | 2026-12-14 | 3/3 | 0.0242 | 0.0011 | 28 | 21 | 3 | 0.01 | 0.0004 | 0.001 | 5 | 0.385 | 0.065 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0242 | 0.0011 | 28 | 21 | 3 | 0.01 | 0.0004 | 0.001 | 5 | 0.385 | 0.0655 |
| `b706282` | 2026-12-14 | 5/5 | 0.0238 | 0.0012 | 28 | 21 | 3 | 0.008 | 0.0003 | 0.001 | 5 | 0.385 | 0.066 |
| `e61af05` | 2026-12-14 | 3/3 | 0.0237 | 0.0012 | 28 | 21 | 3 | 0.008 | 0.0003 | 0.001 | 5 | 0.385 | 0.0655 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0243 | 0.0011 | 28 | 21 | 3 | 0.009 | 0.0003 | 0.001 | 5 | 0.386 | 0.066 |
| `be6edc7` | 2026-12-14 | 3/3 | 0.0243 | 0.0011 | 28 | 21 | 3 | 0.009 | 0.0003 | 0.001 | 5 | 0.386 | 0.066 |
| `561bba1` | 2026-12-14 | 5/5 | 0.024 | 0.0012 | 28 | 21 | 3 | 0.008 | 0.0003 | 0.001 | 5 | 0.385 | 0.066 |
| `d7a12ff` | 2026-12-15 | 5/5 | 0.0334 | 0.0011 | 36 | 29 | 3 | 0.013 | 0.0004 | 0.001 | 10 | 0.396 | 0.074 |
| `72ac1e6` | 2026-12-15 | 5/5 | 0.034 | 0.0011 | 36 | 29 | 3 | 0.017 | 0.0005 | 0.001 | 10 | 0.398 | 0.075 |
| `0190b2b` | 2026-12-15 | 5/5 | 0.0345 | 0.0012 | 36 | 29 | 3 | 0.017 | 0.0005 | 0.001 | 10 | 0.396 | 0.074 |
| `725d165` | 2026-12-15 | 3/3 | 0.0345 | 0.0012 | 36 | 29 | 3 | 0.017 | 0.0005 | 0.001 | 10 | 0.397 | 0.074 |
| `9d2b77c` | 2026-12-15 | 5/5 | 0.0331 | 0.0011 | 36 | 29 | 3 | 0.014 | 0.0004 | 0.001 | 10 | 0.397 | 0.074 |
| `fe9d8f1` | 2026-12-15 | 5/5 | 0.034 | 0.0011 | 36 | 29 | 3 | 0.017 | 0.0005 | 0.001 | 10 | 0.396 | 0.073 |
| `50acfac` | 2026-12-15 | 3/3 | 0.034 | 0.0011 | 36 | 29 | 3 | 0.017 | 0.0005 | 0.001 | 10 | 0.397 | 0.074 |

### `test_ac10_005_terminos_actualizados_por_administracion`

| Campo | Valor |
| --- | --- |
| Salud | 79/100 |
| Última ejecución | 50acfac (2026-12-15 00:09:10) |
| Commits ejecutados | 55 |
| Primer commit PASSED | 8d11c4c (2026-12-14 23:20:41) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC10-005] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC10: Términos y condiciones de uso |
| Descripción del criterio | El sistema debe mostrar, en el formulario de solicitud, los términos y condiciones de uso del servicio. La solicitud solo puede ingresarse si los términos y condiciones han sido aceptados. |
| Descripción del caso de prueba | Términos actualizados por administración (comprobar que un cambio en el texto de los términos se refleja de inmediato en el formulario sin intervenir el código) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0381 | 0.026 | 0.0309 | 0.0327 | 0.0309 | Mediana | 0.0382 | 100 |
| Verificación | 0.0001 | 0.0001 | 0.0001 | 0.0001 | 0.0001 | Mediana | 0.0001 | 100 |
| Consultas DB | 13 | 8 | 9 | 10.6 | 9 | Mediana | 13 | 0 |
| Lectura | 12 | 7 | 8 | 9.59 | 8 | Mediana | 12 | 0 |
| Escritura | 1 | 1 | 1 | 1 | 1 | Mediana | 1 | 100 |
| T. DB total | 0.009 | 0.003 | 0.006 | 0.00671 | 0.006 | Mediana | 0.009 | 100 |
| T. DB prom. | 0.0007 | 0.0003 | 0.0007 | 0.000641 | 0.0007 | Mediana | 0.0008 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 1 | 1 | 1 | 1 | ≤2 | Absoluta | 1 | 100 |
| Mem. peak | 0.544 | 0.501 | 0.546 | 0.559 | 0.536 | Mín. especial | 0.593 | 87 |
| Mem. final | 0.481 | 0.448 | 0.49 | 0.5 | 0.474 | Mín. especial | 0.531 | 100 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.<br>✓ Asistente en el paso 3 con el bloque de las 08:10 de la fecha pedible.<br>✓ Términos originales guardados para restaurarlos.<br>=================== | ===================<br>✓ Restaurar los términos originales.<br>✓ Cerrar sesión y limpiar cookies del cliente HTTP.<br>✓ Eliminar el usuario y el área de prueba creados en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ La administración cambia los términos a `"Términos de prueba, versión 2: la sala se entrega ordenada."`.<br>✓ Realizar `GET` a `/solicitar/?paso=3`.<br>=================== | ===================<br>✓ La región de términos muestra exactamente el texto nuevo.<br>✓ El texto anterior ya no aparece.<br>=================== |

#### Código del test

_Archivo: `src/solicitudes/tests/test_solicitud_reserva.py` (líneas 3083–3120)_

```python
def test_ac10_005_terminos_actualizados_por_administracion(fases):
    """[AC10-005] Términos actualizados por administración."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        # Asistente en el paso 3 con el bloque de las 08:10 de la fecha pedible.
        fecha = _fecha_base()
        _preparar_confirmacion(client, fecha, [_bloque(fecha, "08:10")])
        # Términos originales guardados para restaurarlos.
        parametros = Parametros.cargar()
        originales = parametros.terminos

    try:
        with fases.ejecucion():
            # La administración cambia los términos a `"Términos de prueba, versión 2: la sala se entrega ordenada."`.
            parametros.terminos = "Términos de prueba, versión 2: la sala se entrega ordenada."
            parametros.save()
            # Realizar `GET` a `/solicitar/?paso=3`.
            region = _region_terminos(_dom(client.get(_url("solicitar", paso=3))))

        with fases.verificacion():
            # La región de términos muestra exactamente el texto nuevo.
            assert region is not None
            assert region.texto == "Términos de prueba, versión 2: la sala se entrega ordenada."
            # El texto anterior ya no aparece.
            assert " ".join(originales.split()) not in region.texto
    finally:
        with fases.teardown():
            # Restaurar los términos originales.
            parametros.terminos = originales
            parametros.save()
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.026 | 0.0001 | 8 | 7 | 1 | 0.006 | 0.0008 | 0.001 | 1 | 0.501 | 0.448 |
| `da01bef` | 2026-12-14 | 5/5 | 0.0293 | 0.0001 | 9 | 8 | 1 | 0.006 | 0.0007 | 0.001 | 1 | 0.54 | 0.485 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0295 | 0.0001 | 9 | 8 | 1 | 0.006 | 0.0007 | 0.001 | 1 | 0.546 | 0.49 |
| `48375c8` | 2026-12-14 | 3/3 | 0.0295 | 0.0001 | 9 | 8 | 1 | 0.006 | 0.0007 | 0.001 | 1 | 0.545 | 0.489 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0295 | 0.0001 | 9 | 8 | 1 | 0.006 | 0.0007 | 0.001 | 1 | 0.544 | 0.488 |
| `b706282` | 2026-12-14 | 5/5 | 0.0294 | 0.0001 | 9 | 8 | 1 | 0.006 | 0.0007 | 0.001 | 1 | 0.545 | 0.489 |
| `e61af05` | 2026-12-14 | 5/5 | 0.0308 | 0.0001 | 9 | 8 | 1 | 0.005 | 0.0006 | 0.001 | 1 | 0.57 | 0.51 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0307 | 0.0001 | 9 | 8 | 1 | 0.007 | 0.0008 | 0.001 | 1 | 0.572 | 0.511 |
| `be6edc7` | 2026-12-14 | 5/5 | 0.0309 | 0.0001 | 9 | 8 | 1 | 0.003 | 0.0003 | 0.001 | 1 | 0.575 | 0.514 |
| `561bba1` | 2026-12-14 | 5/5 | 0.0312 | 0.0001 | 9 | 8 | 1 | 0.003 | 0.0003 | 0.001 | 1 | 0.582 | 0.521 |
| `d7a12ff` | 2026-12-15 | 5/5 | 0.0363 | 0.0001 | 13 | 12 | 1 | 0.008 | 0.0006 | 0.001 | 1 | 0.586 | 0.525 |
| `72ac1e6` | 2026-12-15 | 5/5 | 0.0358 | 0.0001 | 13 | 12 | 1 | 0.008 | 0.0006 | 0.001 | 1 | 0.588 | 0.527 |
| `0190b2b` | 2026-12-15 | 5/5 | 0.0366 | 0.0001 | 13 | 12 | 1 | 0.009 | 0.0007 | 0.001 | 1 | 0.593 | 0.531 |
| `725d165` | 2026-12-15 | 3/3 | 0.0366 | 0.0001 | 13 | 12 | 1 | 0.009 | 0.0007 | 0.001 | 1 | 0.591 | 0.528 |
| `9d2b77c` | 2026-12-15 | 5/5 | 0.0377 | 0.0001 | 13 | 12 | 1 | 0.008 | 0.0006 | 0.001 | 1 | 0.536 | 0.474 |
| `fe9d8f1` | 2026-12-15 | 5/5 | 0.0382 | 0.0001 | 13 | 12 | 1 | 0.009 | 0.0007 | 0.001 | 1 | 0.543 | 0.481 |
| `50acfac` | 2026-12-15 | 3/3 | 0.0381 | 0.0001 | 13 | 12 | 1 | 0.009 | 0.0007 | 0.001 | 1 | 0.544 | 0.481 |

### `test_ac3_002_registro_integro_de_solicitud_completa`

| Campo | Valor |
| --- | --- |
| Salud | 51/100 |
| Última ejecución | 50acfac (2026-12-15 00:09:10) |
| Commits ejecutados | 55 |
| Primer commit PASSED | 8d11c4c (2026-12-14 23:20:41) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC3-002] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC3: Contenido de la solicitud de reserva |
| Descripción del criterio | La solicitud de reserva debe considerar: bloques solicitados, motivo, requerimientos, área académica, cantidad de personas y prioridad de la solicitud. |
| Descripción del caso de prueba | Registro íntegro de una solicitud completa (confirmar el flujo principal en que todos los datos ingresados quedan guardados fielmente en la solicitud registrada) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.046 | 0.0335 | 0.0344 | 0.0391 | 0.0344 | Mediana | 0.0469 | 7 |
| Verificación | 0.004 | 0.0039 | 0.004 | 0.00404 | 0.004 | Mediana | 0.0042 | 100 |
| Consultas DB | 49 | 39 | 39 | 43.1 | 39 | Mediana | 49 | 0 |
| Lectura | 40 | 30 | 30 | 34.1 | 30 | Mediana | 40 | 0 |
| Escritura | 5 | 5 | 5 | 5 | 5 | Mediana | 5 | 100 |
| T. DB total | 0.015 | 0.011 | 0.015 | 0.0162 | 0.015 | Mediana | 0.022 | 100 |
| T. DB prom. | 0.0003 | 0.0003 | 0.0004 | 0.000376 | 0.0004 | Mediana | 0.0004 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 17 | 10 | 10 | 12.9 | ≤2 | Absoluta | 17 | 0 |
| Mem. peak | 0.42 | 0.403 | 0.406 | 0.411 | 0.404 | Mín. especial | 0.42 | 0 |
| Mem. final | 0.0935 | 0.081 | 0.083 | 0.0864 | 0.081 | Mín. especial | 0.094 | 4 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.<br>✓ Asistente en el paso 3 con la fecha pedible, los bloques de las 08:10 y 09:40,<br>✓ motivo `"Grabación de cápsula para el módulo de Bases de Datos"`, requerimientos `"Micrófono de solapa"`, 2 personas y el acompañante `"Camila Rojas"` (`camila.rojas@uach.cl`).<br>=================== | ===================<br>✓ Cerrar sesión y limpiar cookies del cliente HTTP.<br>✓ Eliminar la solicitud, el usuario y el área de prueba creados en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Enviar el paso 3 con `acepta_terminos=1`.<br>=================== | ===================<br>✓ Se registra exactamente una solicitud del usuario.<br>✓ La respuesta redirige con `302` a `/solicitar/enviada/<id>/`.<br>✓ Bloques: la solicitud tiene la fecha pedible y los bloques de las 08:10 y 09:40.<br>✓ Motivo: `"Grabación de cápsula para el módulo de Bases de Datos"`.<br>✓ Requerimientos: `"Micrófono de solapa"`.<br>✓ Área académica: `"Comunicación Audiovisual"`.<br>✓ Cantidad de personas: `2`, con el acompañante `"Camila Rojas"` (`camila.rojas@uach.cl`).<br>=================== |

#### Código del test

_Archivo: `src/solicitudes/tests/test_solicitud_reserva.py` (líneas 627–676)_

```python
def test_ac3_002_registro_integro_de_solicitud_completa(fases):
    """[AC3-002] Registro íntegro de una solicitud completa (Happy Path)."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        # Asistente en el paso 3 con la fecha pedible, los bloques de las 08:10 y 09:40,
        fecha = _fecha_base()
        bloques = [_bloque(fecha, "08:10"), _bloque(fecha, "09:40")]
        # motivo `"Grabación de cápsula para el módulo de Bases de Datos"`, requerimientos `"Micrófono de solapa"`, 2 personas y el acompañante `"Camila Rojas"` (`camila.rojas@uach.cl`).
        _preparar_confirmacion(
            client, fecha, bloques,
            motivo="Grabación de cápsula para el módulo de Bases de Datos",
            observaciones="Micrófono de solapa", personas=2,
            acompanantes=[("Camila Rojas", "camila.rojas@uach.cl")],
        )

    try:
        with fases.ejecucion():
            # Enviar el paso 3 con `acepta_terminos=1`.
            response = _post_confirmacion(client)

        with fases.verificacion():
            # Se registra exactamente una solicitud del usuario.
            solicitudes = list(Solicitud.objects.filter(solicitante=usuario))
            assert len(solicitudes) == 1
            solicitud = solicitudes[0]
            # La respuesta redirige con `302` a `/solicitar/enviada/<id>/`.
            assert response.status_code == 302
            assert response["Location"] == f"/solicitar/enviada/{solicitud.id}/"
            # Bloques: la solicitud tiene la fecha pedible y los bloques de las 08:10 y 09:40.
            assert solicitud.fecha == fecha
            assert set(solicitud.bloques.all()) == set(bloques)
            # Motivo: `"Grabación de cápsula para el módulo de Bases de Datos"`.
            assert solicitud.motivo == "Grabación de cápsula para el módulo de Bases de Datos"
            # Requerimientos: `"Micrófono de solapa"`.
            assert solicitud.observaciones == "Micrófono de solapa"
            # Área académica: `"Comunicación Audiovisual"`.
            assert solicitud.area == area
            # Cantidad de personas: `2`, con el acompañante `"Camila Rojas"` (`camila.rojas@uach.cl`).
            assert solicitud.personas == 2
            assert list(solicitud.acompanantes.values_list("nombre", "correo")) == [("Camila Rojas", "camila.rojas@uach.cl")]
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar la solicitud, el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.0349 | 0.004 | 39 | 30 | 5 | 0.011 | 0.0003 | 0.001 | 10 | 0.403 | 0.081 |
| `da01bef` | 2026-12-14 | 5/5 | 0.0341 | 0.0042 | 39 | 30 | 5 | 0.013 | 0.0003 | 0.001 | 10 | 0.404 | 0.081 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0344 | 0.004 | 39 | 30 | 5 | 0.014 | 0.0004 | 0.001 | 10 | 0.404 | 0.081 |
| `48375c8` | 2026-12-14 | 3/3 | 0.0344 | 0.004 | 39 | 30 | 5 | 0.014 | 0.0004 | 0.001 | 10 | 0.405 | 0.0815 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0341 | 0.004 | 39 | 30 | 5 | 0.014 | 0.0004 | 0.001 | 10 | 0.405 | 0.0823 |
| `b706282` | 2026-12-14 | 5/5 | 0.034 | 0.0039 | 39 | 30 | 5 | 0.014 | 0.0004 | 0.001 | 10 | 0.405 | 0.082 |
| `e61af05` | 2026-12-14 | 3/3 | 0.034 | 0.0039 | 39 | 30 | 5 | 0.014 | 0.0004 | 0.001 | 10 | 0.405 | 0.0815 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0335 | 0.0042 | 39 | 30 | 5 | 0.015 | 0.0004 | 0.001 | 10 | 0.406 | 0.083 |
| `be6edc7` | 2026-12-14 | 3/3 | 0.0335 | 0.0042 | 39 | 30 | 5 | 0.015 | 0.0004 | 0.001 | 10 | 0.406 | 0.083 |
| `561bba1` | 2026-12-14 | 5/5 | 0.0341 | 0.004 | 39 | 30 | 5 | 0.015 | 0.0004 | 0.001 | 10 | 0.404 | 0.081 |
| `d7a12ff` | 2026-12-15 | 5/5 | 0.0458 | 0.0041 | 49 | 40 | 5 | 0.022 | 0.0004 | 0.001 | 17 | 0.42 | 0.094 |
| `72ac1e6` | 2026-12-15 | 5/5 | 0.0469 | 0.004 | 49 | 40 | 5 | 0.021 | 0.0004 | 0.001 | 17 | 0.419 | 0.092 |
| `0190b2b` | 2026-12-15 | 5/5 | 0.0461 | 0.0041 | 49 | 40 | 5 | 0.022 | 0.0004 | 0.001 | 17 | 0.418 | 0.092 |
| `725d165` | 2026-12-15 | 3/3 | 0.0461 | 0.0041 | 49 | 40 | 5 | 0.022 | 0.0004 | 0.001 | 17 | 0.419 | 0.093 |
| `9d2b77c` | 2026-12-15 | 5/5 | 0.0468 | 0.004 | 49 | 40 | 5 | 0.019 | 0.0004 | 0.001 | 17 | 0.419 | 0.093 |
| `fe9d8f1` | 2026-12-15 | 5/5 | 0.046 | 0.004 | 49 | 40 | 5 | 0.015 | 0.0003 | 0.001 | 17 | 0.42 | 0.094 |
| `50acfac` | 2026-12-15 | 3/3 | 0.046 | 0.004 | 49 | 40 | 5 | 0.015 | 0.0003 | 0.001 | 17 | 0.42 | 0.0935 |

### `test_ac3_003_varios_bloques_en_una_misma_fecha`

| Campo | Valor |
| --- | --- |
| Salud | 42/100 |
| Última ejecución | 50acfac (2026-12-15 00:09:10) |
| Commits ejecutados | 55 |
| Primer commit PASSED | 8d11c4c (2026-12-14 23:20:41) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC3-003] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC3: Contenido de la solicitud de reserva |
| Descripción del criterio | La solicitud de reserva debe considerar: bloques solicitados, motivo, requerimientos, área académica, cantidad de personas y prioridad de la solicitud. |
| Descripción del caso de prueba | Solicitud de varios bloques en una misma fecha (verificar que una sola solicitud agrupa todos los bloques elegidos del día, sin duplicados ni bloques de otras fechas) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0921 | 0.0691 | 0.0701 | 0.0787 | 0.0701 | Mediana | 0.0921 | 0 |
| Verificación | 0.0035 | 0.0033 | 0.0034 | 0.00342 | 0.0034 | Mediana | 0.0035 | 100 |
| Consultas DB | 87 | 69 | 69 | 76.4 | 69 | Mediana | 87 | 0 |
| Lectura | 72 | 54 | 54 | 61.4 | 54 | Mediana | 72 | 0 |
| Escritura | 7 | 7 | 7 | 7 | 7 | Mediana | 7 | 100 |
| T. DB total | 0.048 | 0.013 | 0.031 | 0.0341 | 0.031 | Mediana | 0.051 | 15 |
| T. DB prom. | 0.0006 | 0.0002 | 0.0004 | 0.000435 | 0.0004 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 40 | 25 | 25 | 31.2 | ≤2 | Absoluta | 40 | 0 |
| Mem. peak | 0.724 | 0.684 | 0.688 | 0.7 | 0.685 | Mín. especial | 0.724 | 0 |
| Mem. final | 0.35 | 0.318 | 0.32 | 0.331 | 0.32 | Mediana | 0.35 | 0 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.<br>✓ Fecha pedible y sus bloques de las 08:10, 09:40 y 11:10.<br>=================== | ===================<br>✓ Cerrar sesión y limpiar cookies del cliente HTTP.<br>✓ Eliminar la solicitud, el usuario y el área de prueba creados en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Enviar el paso 1 con los tres bloques, repitiendo el de las 08:10.<br>✓ Enviar el paso 2 con un motivo válido y 1 persona.<br>✓ Enviar el paso 3 con `acepta_terminos=1`.<br>=================== | ===================<br>✓ Los tres pasos avanzan con redirección `302`.<br>✓ Se registra una sola solicitud del usuario<br>✓ con exactamente tres bloques (`SolicitudBloque`), sin duplicar el de las 08:10,<br>✓ que son los de las 08:10, 09:40 y 11:10 de la fecha pedible.<br>=================== |

#### Código del test

_Archivo: `src/solicitudes/tests/test_solicitud_reserva.py` (líneas 679–716)_

```python
def test_ac3_003_varios_bloques_en_una_misma_fecha(fases):
    """[AC3-003] Solicitud de varios bloques en una misma fecha."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        # Fecha pedible y sus bloques de las 08:10, 09:40 y 11:10.
        fecha = _fecha_base()
        bloques = [_bloque(fecha, "08:10"), _bloque(fecha, "09:40"), _bloque(fecha, "11:10")]

    try:
        with fases.ejecucion():
            # Enviar el paso 1 con los tres bloques, repitiendo el de las 08:10.
            paso1 = _post_horario(client, fecha, bloques + [bloques[0]])
            # Enviar el paso 2 con un motivo válido y 1 persona.
            paso2 = _post_datos(client)
            # Enviar el paso 3 con `acepta_terminos=1`.
            paso3 = _post_confirmacion(client)

        with fases.verificacion():
            # Los tres pasos avanzan con redirección `302`.
            assert [paso1.status_code, paso2.status_code, paso3.status_code] == [302, 302, 302]
            # Se registra una sola solicitud del usuario
            solicitudes = list(Solicitud.objects.filter(solicitante=usuario))
            assert len(solicitudes) == 1
            # con exactamente tres bloques (`SolicitudBloque`), sin duplicar el de las 08:10,
            assert SolicitudBloque.objects.filter(solicitud=solicitudes[0]).count() == 3
            # que son los de las 08:10, 09:40 y 11:10 de la fecha pedible.
            assert set(solicitudes[0].bloques.all()) == set(bloques)
            assert solicitudes[0].fecha == fecha
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar la solicitud, el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.0695 | 0.0033 | 69 | 54 | 7 | 0.013 | 0.0002 | 0.001 | 25 | 0.684 | 0.318 |
| `da01bef` | 2026-12-14 | 5/5 | 0.0701 | 0.0035 | 69 | 54 | 7 | 0.032 | 0.0005 | 0.001 | 25 | 0.686 | 0.319 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0695 | 0.0035 | 69 | 54 | 7 | 0.03 | 0.0004 | 0.001 | 25 | 0.687 | 0.32 |
| `48375c8` | 2026-12-14 | 3/3 | 0.0695 | 0.0035 | 69 | 54 | 7 | 0.03 | 0.0004 | 0.001 | 25 | 0.689 | 0.321 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0695 | 0.0035 | 69 | 54 | 7 | 0.029 | 0.0004 | 0.001 | 25 | 0.688 | 0.32 |
| `b706282` | 2026-12-14 | 5/5 | 0.0701 | 0.0033 | 69 | 54 | 7 | 0.029 | 0.0004 | 0.001 | 25 | 0.685 | 0.318 |
| `e61af05` | 2026-12-14 | 3/3 | 0.0701 | 0.0033 | 69 | 54 | 7 | 0.029 | 0.0004 | 0.001 | 25 | 0.686 | 0.319 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0691 | 0.0034 | 69 | 54 | 7 | 0.031 | 0.0004 | 0.001 | 25 | 0.685 | 0.318 |
| `be6edc7` | 2026-12-14 | 3/3 | 0.0691 | 0.0034 | 69 | 54 | 7 | 0.031 | 0.0004 | 0.001 | 25 | 0.685 | 0.319 |
| `561bba1` | 2026-12-14 | 5/5 | 0.0703 | 0.0034 | 69 | 54 | 7 | 0.034 | 0.0005 | 0.001 | 25 | 0.687 | 0.32 |
| `d7a12ff` | 2026-12-15 | 5/5 | 0.0918 | 0.0034 | 87 | 72 | 7 | 0.045 | 0.0005 | 0.001 | 40 | 0.719 | 0.345 |
| `72ac1e6` | 2026-12-15 | 5/5 | 0.0914 | 0.0034 | 87 | 72 | 7 | 0.015 | 0.0002 | 0.001 | 40 | 0.717 | 0.344 |
| `0190b2b` | 2026-12-15 | 5/5 | 0.0918 | 0.0035 | 87 | 72 | 7 | 0.045 | 0.0005 | 0.001 | 40 | 0.72 | 0.346 |
| `725d165` | 2026-12-15 | 3/3 | 0.0918 | 0.0035 | 87 | 72 | 7 | 0.045 | 0.0005 | 0.001 | 40 | 0.72 | 0.346 |
| `9d2b77c` | 2026-12-15 | 5/5 | 0.0907 | 0.0033 | 87 | 72 | 7 | 0.043 | 0.0005 | 0.001 | 40 | 0.723 | 0.349 |
| `fe9d8f1` | 2026-12-15 | 5/5 | 0.0921 | 0.0035 | 87 | 72 | 7 | 0.051 | 0.0006 | 0.001 | 40 | 0.723 | 0.349 |
| `50acfac` | 2026-12-15 | 3/3 | 0.0921 | 0.0035 | 87 | 72 | 7 | 0.048 | 0.0006 | 0.001 | 40 | 0.724 | 0.35 |

### `test_ac3_004_envio_sin_bloques_seleccionados`

| Campo | Valor |
| --- | --- |
| Salud | 68/100 |
| Última ejecución | 50acfac (2026-12-15 00:09:10) |
| Commits ejecutados | 55 |
| Primer commit PASSED | dc057b4 (2026-12-14 22:50:11) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC3-004] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC3: Contenido de la solicitud de reserva |
| Descripción del criterio | La solicitud de reserva debe considerar: bloques solicitados, motivo, requerimientos, área académica, cantidad de personas y prioridad de la solicitud. |
| Descripción del caso de prueba | Envío sin bloques seleccionados (asegurar que el servidor rechaza avanzar sin al menos un bloque aunque se eludan los controles del navegador) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0624 | 0.0489 | 0.054 | 0.0559 | 0.054 | Mediana | 0.0654 | 100 |
| Verificación | 0.0057 | 0.0046 | 0.0047 | 0.00489 | 0.0047 | Mediana | 0.0057 | 100 |
| Consultas DB | 30 | 22 | 25 | 25.8 | 22 | Mín. especial | 30 | 0 |
| Lectura | 27 | 19 | 22 | 22.8 | 19 | Mín. especial | 27 | 0 |
| Escritura | 1 | 1 | 1 | 1 | 1 | Mediana | 1 | 100 |
| T. DB total | 0.014 | 0.008 | 0.012 | 0.0119 | 0.012 | Mediana | 0.015 | 100 |
| T. DB prom. | 0.0005 | 0.0004 | 0.0005 | 0.000456 | 0.0005 | Mediana | 0.0005 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 9 | 7 | 9 | 8.06 | ≤2 | Absoluta | 9 | 13 |
| Mem. peak | 1.15 | 1.02 | 1.08 | 1.1 | 1.08 | Mediana | 1.2 | 40 |
| Mem. final | 0.843 | 0.722 | 0.778 | 0.791 | 0.778 | Mediana | 0.889 | 41 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.<br>✓ Fecha pedible.<br>=================== | ===================<br>✓ Cerrar sesión y limpiar cookies del cliente HTTP.<br>✓ Eliminar el usuario y el área de prueba creados en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Enviar el paso 1 con la fecha pedible y sin ningún bloque.<br>✓ Realizar `GET` a `/solicitar/?paso=2`.<br>=================== | ===================<br>✓ La respuesta retorna `200 OK` sin avanzar.<br>✓ Muestra el error `"Por favor, selecciona al menos un bloque de horario para continuar."`.<br>✓ El paso 2 no es accesible: redirige con `302` a `/solicitar/?paso=1`.<br>=================== |

#### Código del test

_Archivo: `src/solicitudes/tests/test_solicitud_reserva.py` (líneas 719–750)_

```python
def test_ac3_004_envio_sin_bloques_seleccionados(fases):
    """[AC3-004] Envío sin bloques seleccionados."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        # Fecha pedible.
        fecha = _fecha_base()

    try:
        with fases.ejecucion():
            # Enviar el paso 1 con la fecha pedible y sin ningún bloque.
            response = _post_horario(client, fecha, [])
            # Realizar `GET` a `/solicitar/?paso=2`.
            avance = client.get(_url("solicitar", paso=2))

        with fases.verificacion():
            # La respuesta retorna `200 OK` sin avanzar.
            assert response.status_code == 200
            # Muestra el error `"Por favor, selecciona al menos un bloque de horario para continuar."`.
            assert "Por favor, selecciona al menos un bloque de horario para continuar." in _errores(_dom(response))
            # El paso 2 no es accesible: redirige con `302` a `/solicitar/?paso=1`.
            assert avance.status_code == 302
            assert avance["Location"] == "/solicitar/?paso=1"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-12-14 | 5/5 | 0.0512 | 0.0047 | 25 | 22 | 1 | 0.013 | 0.0005 | 0.001 | 7 | 1.03 | 0.734 |
| `23d383d` | 2026-12-14 | 5/5 | 0.051 | 0.0048 | 25 | 22 | 1 | 0.011 | 0.0004 | 0.001 | 7 | 1.02 | 0.732 |
| `b7b9a84` | 2026-12-14 | 5/5 | 0.0514 | 0.0047 | 25 | 22 | 1 | 0.011 | 0.0004 | 0.001 | 7 | 1.03 | 0.734 |
| `78208b6` | 2026-12-14 | 5/5 | 0.0489 | 0.0046 | 22 | 19 | 1 | 0.009 | 0.0004 | 0.001 | 7 | 1.03 | 0.722 |
| `124ae67` | 2026-12-14 | 5/5 | 0.0491 | 0.0046 | 22 | 19 | 1 | 0.008 | 0.0004 | 0.001 | 7 | 1.03 | 0.722 |
| `73fdaab` | 2026-12-14 | 5/5 | 0.0492 | 0.0047 | 22 | 19 | 1 | 0.011 | 0.0005 | 0.001 | 7 | 1.04 | 0.729 |
| `4ce86c7` | 2026-12-14 | 5/5 | 0.0497 | 0.0046 | 22 | 19 | 1 | 0.012 | 0.0005 | 0.001 | 7 | 1.03 | 0.729 |
| `c199a04` | 2026-12-14 | 3/3 | 0.0496 | 0.0046 | 22 | 19 | 1 | 0.011 | 0.0005 | 0.001 | 7 | 1.04 | 0.728 |
| `9e699cd` | 2026-12-14 | 3/3 | 0.0496 | 0.0046 | 22 | 19 | 1 | 0.011 | 0.0005 | 0.001 | 7 | 1.04 | 0.728 |
| `09db5d1` | 2026-12-14 | 5/5 | 0.0498 | 0.0047 | 22 | 19 | 1 | 0.008 | 0.0004 | 0.001 | 7 | 1.05 | 0.744 |
| `528b490` | 2026-12-14 | 3/3 | 0.0498 | 0.0047 | 22 | 19 | 1 | 0.008 | 0.0004 | 0.001 | 7 | 1.05 | 0.744 |
| `45106e9` | 2026-12-14 | 3/3 | 0.0498 | 0.0047 | 22 | 19 | 1 | 0.008 | 0.0004 | 0.001 | 7 | 1.05 | 0.744 |
| `27d62e3` | 2026-12-14 | 3/3 | 0.0498 | 0.0047 | 22 | 19 | 1 | 0.008 | 0.0004 | 0.001 | 7 | 1.05 | 0.745 |
| `f8fdf0a` | 2026-12-14 | 3/3 | 0.0498 | 0.0047 | 22 | 19 | 1 | 0.008 | 0.0004 | 0.001 | 7 | 1.05 | 0.744 |
| `5f0ab22` | 2026-12-14 | 3/3 | 0.0496 | 0.0047 | 22 | 19 | 1 | 0.008 | 0.0004 | 0.001 | 7 | 1.05 | 0.744 |
| `5980ffd` | 2026-12-14 | 3/3 | 0.0496 | 0.0047 | 22 | 19 | 1 | 0.008 | 0.0004 | 0.001 | 7 | 1.05 | 0.744 |
| `94b675a` | 2026-12-14 | 5/5 | 0.0492 | 0.0047 | 22 | 19 | 1 | 0.011 | 0.0005 | 0.001 | 7 | 1.05 | 0.743 |
| `2865189` | 2026-12-14 | 5/5 | 0.0539 | 0.0047 | 25 | 22 | 1 | 0.012 | 0.0005 | 0.001 | 9 | 1.08 | 0.777 |
| `0036d3b` | 2026-12-14 | 5/5 | 0.0541 | 0.0047 | 25 | 22 | 1 | 0.011 | 0.0004 | 0.001 | 9 | 1.09 | 0.778 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.0563 | 0.0047 | 27 | 24 | 1 | 0.014 | 0.0005 | 0.001 | 9 | 1.09 | 0.784 |
| `da01bef` | 2026-12-14 | 5/5 | 0.0605 | 0.0046 | 28 | 25 | 1 | 0.015 | 0.0005 | 0.001 | 9 | 1.13 | 0.822 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0606 | 0.0047 | 29 | 26 | 1 | 0.015 | 0.0005 | 0.001 | 9 | 1.14 | 0.83 |
| `48375c8` | 2026-12-14 | 3/3 | 0.0606 | 0.0047 | 29 | 26 | 1 | 0.015 | 0.0005 | 0.001 | 9 | 1.14 | 0.831 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0606 | 0.0047 | 29 | 26 | 1 | 0.015 | 0.0005 | 0.001 | 9 | 1.14 | 0.83 |
| `b706282` | 2026-12-14 | 5/5 | 0.0614 | 0.0048 | 29 | 26 | 1 | 0.013 | 0.0004 | 0.001 | 9 | 1.14 | 0.829 |
| `e61af05` | 2026-12-14 | 5/5 | 0.0617 | 0.0048 | 29 | 26 | 1 | 0.012 | 0.0004 | 0.001 | 9 | 1.16 | 0.851 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0621 | 0.0048 | 29 | 26 | 1 | 0.014 | 0.0005 | 0.001 | 9 | 1.16 | 0.849 |
| `be6edc7` | 2026-12-14 | 5/5 | 0.0629 | 0.0049 | 29 | 26 | 1 | 0.014 | 0.0005 | 0.001 | 9 | 1.16 | 0.854 |
| `561bba1` | 2026-12-14 | 5/5 | 0.0624 | 0.0049 | 29 | 26 | 1 | 0.015 | 0.0005 | 0.001 | 9 | 1.17 | 0.86 |
| `d7a12ff` | 2026-12-15 | 5/5 | 0.0654 | 0.0056 | 30 | 27 | 1 | 0.013 | 0.0004 | 0.001 | 9 | 1.19 | 0.886 |
| `72ac1e6` | 2026-12-15 | 5/5 | 0.065 | 0.0056 | 30 | 27 | 1 | 0.014 | 0.0005 | 0.001 | 9 | 1.19 | 0.887 |
| `0190b2b` | 2026-12-15 | 5/5 | 0.0654 | 0.0057 | 30 | 27 | 1 | 0.015 | 0.0005 | 0.001 | 9 | 1.2 | 0.889 |
| `725d165` | 2026-12-15 | 3/3 | 0.0654 | 0.0057 | 30 | 27 | 1 | 0.015 | 0.0005 | 0.001 | 9 | 1.19 | 0.888 |
| `9d2b77c` | 2026-12-15 | 5/5 | 0.0626 | 0.0056 | 30 | 27 | 1 | 0.013 | 0.0004 | 0.001 | 9 | 1.15 | 0.839 |
| `fe9d8f1` | 2026-12-15 | 5/5 | 0.0624 | 0.0057 | 30 | 27 | 1 | 0.014 | 0.0005 | 0.001 | 9 | 1.15 | 0.844 |
| `50acfac` | 2026-12-15 | 3/3 | 0.0624 | 0.0057 | 30 | 27 | 1 | 0.014 | 0.0005 | 0.001 | 9 | 1.15 | 0.843 |

### `test_ac3_005_validacion_del_motivo`

| Campo | Valor |
| --- | --- |
| Salud | 66/100 |
| Última ejecución | 50acfac (2026-12-15 00:09:10) |
| Commits ejecutados | 55 |
| Primer commit PASSED | 8d11c4c (2026-12-14 23:20:41) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC3-005] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC3: Contenido de la solicitud de reserva |
| Descripción del criterio | La solicitud de reserva debe considerar: bloques solicitados, motivo, requerimientos, área académica, cantidad de personas y prioridad de la solicitud. |
| Descripción del caso de prueba | Validación del motivo de la solicitud (garantizar que el motivo es obligatorio, que no se acepta vacío o con solo espacios y que se respeta su largo máximo) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0997 | 0.073 | 0.0834 | 0.0894 | 0.0834 | Mediana | 0.102 | 14 |
| Verificación | 0.0076 | 0.0068 | 0.0074 | 0.0073 | 0.0074 | Mediana | 0.0076 | 100 |
| Consultas DB | 45 | 26 | 29 | 35.4 | 29 | Mediana | 45 | 0 |
| Lectura | 42 | 23 | 26 | 32.4 | 26 | Mediana | 42 | 0 |
| Escritura | 1 | 1 | 1 | 1 | 1 | Mediana | 1 | 100 |
| T. DB total | 0.025 | 0.014 | 0.019 | 0.0209 | 0.019 | Mediana | 0.03 | 45 |
| T. DB prom. | 0.0006 | 0.0005 | 0.0006 | 0.0006 | 0.0006 | Mediana | 0.0007 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 29 | 15 | 17 | 21.8 | ≤2 | Absoluta | 29 | 0 |
| Mem. peak | 1.42 | 1.35 | 1.42 | 1.42 | 1.42 | Mediana | 1.47 | 100 |
| Mem. final | 1.08 | 1.01 | 1.08 | 1.08 | 1.08 | Mediana | 1.13 | 100 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.<br>✓ Paso 1 ya enviado con la fecha pedible y el bloque de las 08:10.<br>=================== | ===================<br>✓ Cerrar sesión y limpiar cookies del cliente HTTP.<br>✓ Eliminar el usuario y el área de prueba creados en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Enviar el paso 2 con motivo vacío,<br>✓ con motivo de solo espacios,<br>✓ con motivo de 301 caracteres<br>✓ y con motivo de 300 caracteres.<br>=================== | ===================<br>✓ El motivo vacío retorna `200 OK` con el error `"El motivo es obligatorio."`.<br>✓ El motivo de solo espacios retorna `200 OK` con el error `"El motivo es obligatorio."`.<br>✓ El de 301 caracteres retorna `200 OK` con el error `"Asegúrese de que este valor tenga menos de 300 caracteres (tiene 301)."`.<br>✓ El de 300 caracteres se acepta y redirige con `302` a `/solicitar/?paso=3`.<br>=================== |

#### Código del test

_Archivo: `src/solicitudes/tests/test_solicitud_reserva.py` (líneas 753–794)_

```python
def test_ac3_005_validacion_del_motivo(fases):
    """[AC3-005] Validación del motivo de la solicitud."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        # Paso 1 ya enviado con la fecha pedible y el bloque de las 08:10.
        fecha = _fecha_base()
        _post_horario(client, fecha, [_bloque(fecha, "08:10")])

    try:
        with fases.ejecucion():
            # Enviar el paso 2 con motivo vacío,
            vacio = _post_datos(client, motivo="")
            # con motivo de solo espacios,
            espacios = _post_datos(client, motivo="     ")
            # con motivo de 301 caracteres
            largo = _post_datos(client, motivo="m" * 301)
            # y con motivo de 300 caracteres.
            limite = _post_datos(client, motivo="m" * 300)

        with fases.verificacion():
            # El motivo vacío retorna `200 OK` con el error `"El motivo es obligatorio."`.
            assert vacio.status_code == 200
            assert "El motivo es obligatorio." in _errores(_dom(vacio))
            # El motivo de solo espacios retorna `200 OK` con el error `"El motivo es obligatorio."`.
            assert espacios.status_code == 200
            assert "El motivo es obligatorio." in _errores(_dom(espacios))
            # El de 301 caracteres retorna `200 OK` con el error `"Asegúrese de que este valor tenga menos de 300 caracteres (tiene 301)."`.
            assert largo.status_code == 200
            assert "Asegúrese de que este valor tenga menos de 300 caracteres (tiene 301)." in _errores(_dom(largo))
            # El de 300 caracteres se acepta y redirige con `302` a `/solicitar/?paso=3`.
            assert limite.status_code == 302
            assert limite["Location"] == "/solicitar/?paso=3"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.073 | 0.007 | 26 | 23 | 1 | 0.014 | 0.0005 | 0.001 | 15 | 1.35 | 1.01 |
| `da01bef` | 2026-12-14 | 5/5 | 0.0816 | 0.007 | 29 | 26 | 1 | 0.016 | 0.0006 | 0.001 | 17 | 1.39 | 1.06 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0802 | 0.007 | 29 | 26 | 1 | 0.015 | 0.0005 | 0.001 | 17 | 1.4 | 1.06 |
| `48375c8` | 2026-12-14 | 3/3 | 0.0802 | 0.007 | 29 | 26 | 1 | 0.015 | 0.0005 | 0.001 | 17 | 1.4 | 1.06 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0802 | 0.007 | 29 | 26 | 1 | 0.015 | 0.0005 | 0.001 | 17 | 1.4 | 1.06 |
| `b706282` | 2026-12-14 | 5/5 | 0.0822 | 0.0068 | 29 | 26 | 1 | 0.019 | 0.0007 | 0.001 | 17 | 1.4 | 1.06 |
| `e61af05` | 2026-12-14 | 5/5 | 0.0834 | 0.0073 | 29 | 26 | 1 | 0.018 | 0.0006 | 0.001 | 17 | 1.43 | 1.09 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0825 | 0.0074 | 29 | 26 | 1 | 0.019 | 0.0007 | 0.001 | 17 | 1.43 | 1.09 |
| `be6edc7` | 2026-12-14 | 5/5 | 0.0842 | 0.0074 | 29 | 26 | 1 | 0.017 | 0.0006 | 0.001 | 17 | 1.43 | 1.1 |
| `561bba1` | 2026-12-14 | 5/5 | 0.0833 | 0.0074 | 29 | 26 | 1 | 0.017 | 0.0006 | 0.001 | 17 | 1.44 | 1.1 |
| `d7a12ff` | 2026-12-15 | 5/5 | 0.102 | 0.0074 | 45 | 42 | 1 | 0.026 | 0.0006 | 0.001 | 29 | 1.47 | 1.13 |
| `72ac1e6` | 2026-12-15 | 5/5 | 0.102 | 0.0074 | 45 | 42 | 1 | 0.029 | 0.0006 | 0.001 | 29 | 1.47 | 1.13 |
| `0190b2b` | 2026-12-15 | 5/5 | 0.102 | 0.0076 | 45 | 42 | 1 | 0.03 | 0.0007 | 0.001 | 29 | 1.47 | 1.13 |
| `725d165` | 2026-12-15 | 3/3 | 0.102 | 0.0076 | 45 | 42 | 1 | 0.03 | 0.0007 | 0.001 | 29 | 1.47 | 1.13 |
| `9d2b77c` | 2026-12-15 | 5/5 | 0.1 | 0.0076 | 45 | 42 | 1 | 0.025 | 0.0006 | 0.001 | 29 | 1.42 | 1.07 |
| `fe9d8f1` | 2026-12-15 | 5/5 | 0.0997 | 0.0076 | 45 | 42 | 1 | 0.025 | 0.0006 | 0.001 | 29 | 1.42 | 1.08 |
| `50acfac` | 2026-12-15 | 3/3 | 0.0997 | 0.0076 | 45 | 42 | 1 | 0.025 | 0.0006 | 0.001 | 29 | 1.42 | 1.08 |

### `test_ac3_007_cantidad_de_personas_fuera_de_rango`

| Campo | Valor |
| --- | --- |
| Salud | 63/100 |
| Última ejecución | 50acfac (2026-12-15 00:09:10) |
| Commits ejecutados | 55 |
| Primer commit PASSED | 8d11c4c (2026-12-14 23:20:41) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC3-007] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC3: Contenido de la solicitud de reserva |
| Descripción del criterio | La solicitud de reserva debe considerar: bloques solicitados, motivo, requerimientos, área académica, cantidad de personas y prioridad de la solicitud. |
| Descripción del caso de prueba | Cantidad de personas fuera de rango o mal formada (asegurar que valores menores a uno, mayores al máximo, vacíos o no numéricos se rechazan sin provocar fallos internos) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.156 | 0.113 | 0.13 | 0.139 | 0.13 | Mediana | 0.159 | 10 |
| Verificación | 0.0144 | 0.0132 | 0.0141 | 0.0139 | 0.0141 | Mediana | 0.0145 | 100 |
| Consultas DB | 71 | 41 | 47 | 56.5 | 47 | Mediana | 71 | 0 |
| Lectura | 71 | 41 | 47 | 56.5 | 47 | Mediana | 71 | 0 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.045 | 0.027 | 0.032 | 0.036 | 0.032 | Mediana | 0.049 | 24 |
| T. DB prom. | 0.0006 | 0.0006 | 0.0006 | 0.000641 | 0.0006 | Mediana | 0.0007 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 55 | 30 | 35 | 42.9 | ≤2 | Absoluta | 55 | 0 |
| Mem. peak | 1.65 | 1.55 | 1.65 | 1.65 | 1.65 | Mediana | 1.7 | 100 |
| Mem. final | 1.61 | 1.51 | 1.61 | 1.6 | 1.61 | Mediana | 1.66 | 100 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.<br>✓ Paso 1 ya enviado con la fecha pedible y el bloque de las 08:10.<br>✓ Valores y error esperado: `"0"` y `"-1"` → `"Al menos tienes que entrar tú."`, `"6"` → `"Como máximo 5 personas en sala."`, `""` → `"Este campo es obligatorio."`, `"abc"` y `"2.5"` → `"Introduzca un número entero."`.<br>=================== | ===================<br>✓ Cerrar sesión y limpiar cookies del cliente HTTP.<br>✓ Eliminar el usuario y el área de prueba creados en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Enviar el paso 2 con cada valor de cantidad de personas.<br>✓ Realizar `GET` a `/solicitar/?paso=3`.<br>=================== | ===================<br>✓ Cada valor retorna `200 OK` sin avanzar<br>✓ y muestra su error esperado junto al campo.<br>✓ El paso 3 no es accesible: redirige con `302` a `/solicitar/?paso=2`.<br>=================== |

#### Código del test

_Archivo: `src/solicitudes/tests/test_solicitud_reserva.py` (líneas 840–882)_

```python
def test_ac3_007_cantidad_de_personas_fuera_de_rango(fases):
    """[AC3-007] Cantidad de personas fuera de rango o mal formada."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        # Paso 1 ya enviado con la fecha pedible y el bloque de las 08:10.
        fecha = _fecha_base()
        _post_horario(client, fecha, [_bloque(fecha, "08:10")])
        # Valores y error esperado: `"0"` y `"-1"` → `"Al menos tienes que entrar tú."`, `"6"` → `"Como máximo 5 personas en sala."`, `""` → `"Este campo es obligatorio."`, `"abc"` y `"2.5"` → `"Introduzca un número entero."`.
        casos = {
            "0": "Al menos tienes que entrar tú.",
            "-1": "Al menos tienes que entrar tú.",
            "6": "Como máximo 5 personas en sala.",
            "": "Este campo es obligatorio.",
            "abc": "Introduzca un número entero.",
            "2.5": "Introduzca un número entero.",
        }

    try:
        with fases.ejecucion():
            # Enviar el paso 2 con cada valor de cantidad de personas.
            respuestas = {valor: _post_datos(client, personas=valor) for valor in casos}
            # Realizar `GET` a `/solicitar/?paso=3`.
            avance = client.get(_url("solicitar", paso=3))

        with fases.verificacion():
            for valor, mensaje in casos.items():
                # Cada valor retorna `200 OK` sin avanzar
                assert respuestas[valor].status_code == 200, valor
                # y muestra su error esperado junto al campo.
                assert mensaje in _errores(_dom(respuestas[valor])), valor
            # El paso 3 no es accesible: redirige con `302` a `/solicitar/?paso=2`.
            assert avance.status_code == 302
            assert avance["Location"] == "/solicitar/?paso=2"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.113 | 0.0133 | 41 | 41 | 0 | 0.027 | 0.0007 | 0.001 | 30 | 1.55 | 1.51 |
| `da01bef` | 2026-12-14 | 5/5 | 0.126 | 0.0133 | 47 | 47 | 0 | 0.029 | 0.0006 | 0.001 | 35 | 1.6 | 1.56 |
| `29a9106` | 2026-12-14 | 5/5 | 0.127 | 0.0134 | 47 | 47 | 0 | 0.028 | 0.0006 | 0.001 | 35 | 1.61 | 1.57 |
| `48375c8` | 2026-12-14 | 3/3 | 0.127 | 0.0134 | 47 | 47 | 0 | 0.028 | 0.0006 | 0.001 | 35 | 1.61 | 1.57 |
| `b906a21` | 2026-12-14 | 3/3 | 0.127 | 0.0134 | 47 | 47 | 0 | 0.028 | 0.0006 | 0.001 | 35 | 1.61 | 1.57 |
| `b706282` | 2026-12-14 | 5/5 | 0.127 | 0.0132 | 47 | 47 | 0 | 0.033 | 0.0007 | 0.001 | 35 | 1.61 | 1.57 |
| `e61af05` | 2026-12-14 | 5/5 | 0.128 | 0.014 | 47 | 47 | 0 | 0.027 | 0.0006 | 0.001 | 35 | 1.65 | 1.61 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.13 | 0.014 | 47 | 47 | 0 | 0.029 | 0.0006 | 0.001 | 35 | 1.65 | 1.61 |
| `be6edc7` | 2026-12-14 | 5/5 | 0.131 | 0.0141 | 47 | 47 | 0 | 0.032 | 0.0007 | 0.001 | 35 | 1.66 | 1.62 |
| `561bba1` | 2026-12-14 | 5/5 | 0.13 | 0.0141 | 47 | 47 | 0 | 0.028 | 0.0006 | 0.001 | 35 | 1.66 | 1.62 |
| `d7a12ff` | 2026-12-15 | 5/5 | 0.159 | 0.0141 | 71 | 71 | 0 | 0.048 | 0.0007 | 0.001 | 55 | 1.7 | 1.65 |
| `72ac1e6` | 2026-12-15 | 5/5 | 0.157 | 0.0141 | 71 | 71 | 0 | 0.04 | 0.0006 | 0.001 | 55 | 1.7 | 1.65 |
| `0190b2b` | 2026-12-15 | 5/5 | 0.158 | 0.0145 | 71 | 71 | 0 | 0.049 | 0.0007 | 0.001 | 55 | 1.7 | 1.66 |
| `725d165` | 2026-12-15 | 3/3 | 0.158 | 0.0145 | 71 | 71 | 0 | 0.049 | 0.0007 | 0.001 | 55 | 1.7 | 1.65 |
| `9d2b77c` | 2026-12-15 | 5/5 | 0.155 | 0.0144 | 71 | 71 | 0 | 0.047 | 0.0007 | 0.001 | 55 | 1.65 | 1.6 |
| `fe9d8f1` | 2026-12-15 | 5/5 | 0.157 | 0.0145 | 71 | 71 | 0 | 0.045 | 0.0006 | 0.001 | 55 | 1.66 | 1.61 |
| `50acfac` | 2026-12-15 | 3/3 | 0.156 | 0.0144 | 71 | 71 | 0 | 0.045 | 0.0006 | 0.001 | 55 | 1.65 | 1.61 |

### `test_ac3_008_bloques_invalidos_o_manipulados`

| Campo | Valor |
| --- | --- |
| Salud | 78/100 |
| Última ejecución | 50acfac (2026-12-15 00:09:10) |
| Commits ejecutados | 55 |
| Primer commit PASSED | 8d11c4c (2026-12-14 23:20:41) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC3-008] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC3: Contenido de la solicitud de reserva |
| Descripción del criterio | La solicitud de reserva debe considerar: bloques solicitados, motivo, requerimientos, área académica, cantidad de personas y prioridad de la solicitud. |
| Descripción del caso de prueba | Bloques inválidos o manipulados en el envío (impedir que se registren bloques inexistentes, desactivados, de otro día de la semana, bloqueados o ya reservados mediante identificadores alterados) |
| Nota | Con la selección manipulada, el paso 1 responde con un solo mensaje para cualquier bloque que no se puede pedir; el id no numérico tiene su propio mensaje. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.261 | 0.235 | 0.259 | 0.259 | 0.259 | Mediana | 0.271 | 100 |
| Verificación | 0.03 | 0.0257 | 0.0269 | 0.0277 | 0.0269 | Mediana | 0.03 | 100 |
| Consultas DB | 186 | 165 | 179 | 181 | 179 | Mediana | 186 | 0 |
| Lectura | 183 | 162 | 176 | 178 | 176 | Mediana | 183 | 0 |
| Escritura | 1 | 1 | 1 | 1 | 1 | Mediana | 1 | 100 |
| T. DB total | 0.022 | 0.022 | 0.096 | 0.0894 | 0.096 | Mediana | 0.102 | 100 |
| T. DB prom. | 0.0001 | 0.0001 | 0.0005 | 0.000476 | 0.0005 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 159 | 141 | 153 | 154 | ≤2 | Absoluta | 159 | 0 |
| Mem. peak | 1.58 | 1.44 | 1.57 | 1.56 | 1.57 | Mediana | 1.62 | 82 |
| Mem. final | 1.37 | 1.24 | 1.37 | 1.36 | 1.37 | Mediana | 1.42 | 100 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.<br>✓ Bloque de las 17:10 de la fecha pedible desactivado.<br>✓ Bloque de las 08:10 del día siguiente (otro día de la semana).<br>✓ Bloque de las 11:10 bloqueado por mantención en la fecha pedible.<br>✓ Bloque de las 14:10 ya reservado (solicitud aceptada) por otro solicitante.<br>✓ Envíos manipulados y error esperado: id inexistente, desactivado, de otro día, bloqueado, reservado y uno válido junto a uno reservado → `"Uno o más de los bloques seleccionados ya no están disponibles. Por favor, selecciona otros."`; id no numérico → `"Los bloques seleccionados no son válidos."`.<br>=================== | ===================<br>✓ Cerrar sesión y limpiar cookies del cliente HTTP.<br>✓ Reactivar el bloque de las 17:10.<br>✓ Eliminar el bloqueo, las solicitudes, los usuarios y las áreas de prueba creados en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Enviar el paso 1 con la fecha pedible y cada selección manipulada.<br>✓ Realizar `GET` a `/solicitar/?paso=2`.<br>=================== | ===================<br>✓ Cada envío retorna `200 OK` sin avanzar<br>✓ y muestra su error esperado.<br>✓ El paso 2 no es accesible: redirige con `302` a `/solicitar/?paso=1`.<br>✓ El solicitante no tiene ninguna solicitud registrada.<br>=================== |

#### Código del test

_Archivo: `src/solicitudes/tests/test_solicitud_reserva.py` (líneas 885–947)_

```python
def test_ac3_008_bloques_invalidos_o_manipulados(fases):
    """[AC3-008] Bloques inválidos o manipulados en el envío."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        fecha = _fecha_base()
        valido = _bloque(fecha, "08:10")
        # Bloque de las 17:10 de la fecha pedible desactivado.
        desactivado = _bloque(fecha, "17:10")
        desactivado.activo = False
        desactivado.save()
        # Bloque de las 08:10 del día siguiente (otro día de la semana).
        otro_dia = _bloque(fecha + timedelta(days=1), "08:10")
        # Bloque de las 11:10 bloqueado por mantención en la fecha pedible.
        bloqueado = _bloque(fecha, "11:10")
        bloqueo = Bloqueo.objects.create(desde=fecha, hasta=fecha, bloque=bloqueado, motivo=Motivo.MANTENCION)
        # Bloque de las 14:10 ya reservado (solicitud aceptada) por otro solicitante.
        otra_area = _crear_area("Magíster en Educación")
        otro = _crear_usuario("otro@uach.cl", areas=[otra_area])
        reservado = _bloque(fecha, "14:10")
        _solicitud_directa(otro, otra_area, fecha, [reservado], estado=Solicitud.EstadoValidacion.ACEPTADA)
        # Envíos manipulados y error esperado: id inexistente, desactivado, de otro día, bloqueado, reservado y uno válido junto a uno reservado → `"Uno o más de los bloques seleccionados ya no están disponibles. Por favor, selecciona otros."`; id no numérico → `"Los bloques seleccionados no son válidos."`.
        ninguno = "Uno o más de los bloques seleccionados ya no están disponibles. Por favor, selecciona otros."
        casos = [
            ([999999], ninguno),
            ([desactivado.id], ninguno),
            ([otro_dia.id], ninguno),
            ([bloqueado.id], ninguno),
            ([reservado.id], ninguno),
            (["abc"], "Los bloques seleccionados no son válidos."),
            ([valido.id, reservado.id], ninguno),
        ]

    try:
        with fases.ejecucion():
            # Enviar el paso 1 con la fecha pedible y cada selección manipulada.
            respuestas = [(_post_horario(client, fecha, ids), mensaje) for ids, mensaje in casos]
            # Realizar `GET` a `/solicitar/?paso=2`.
            avance = client.get(_url("solicitar", paso=2))

        with fases.verificacion():
            for response, mensaje in respuestas:
                # Cada envío retorna `200 OK` sin avanzar
                assert response.status_code == 200, mensaje
                # y muestra su error esperado.
                assert mensaje in _errores(_dom(response)), mensaje
            # El paso 2 no es accesible: redirige con `302` a `/solicitar/?paso=1`.
            assert avance.status_code == 302
            assert avance["Location"] == "/solicitar/?paso=1"
            # El solicitante no tiene ninguna solicitud registrada.
            assert not Solicitud.objects.filter(solicitante=usuario).exists()
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Reactivar el bloque de las 17:10.
            desactivado.activo = True
            desactivado.save()
            # Eliminar el bloqueo, las solicitudes, los usuarios y las áreas de prueba creados en base de datos.
            _eliminar(usuarios=[usuario, otro], areas=[area, otra_area], bloqueos=[bloqueo])
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.235 | 0.026 | 165 | 162 | 1 | 0.08 | 0.0005 | 0.001 | 141 | 1.44 | 1.24 |
| `da01bef` | 2026-12-14 | 5/5 | 0.252 | 0.0259 | 172 | 169 | 1 | 0.096 | 0.0006 | 0.001 | 147 | 1.5 | 1.3 |
| `29a9106` | 2026-12-14 | 5/5 | 0.256 | 0.0262 | 179 | 176 | 1 | 0.096 | 0.0005 | 0.001 | 153 | 1.51 | 1.31 |
| `48375c8` | 2026-12-14 | 3/3 | 0.256 | 0.0257 | 179 | 176 | 1 | 0.096 | 0.0005 | 0.001 | 153 | 1.51 | 1.31 |
| `b906a21` | 2026-12-14 | 3/3 | 0.256 | 0.0257 | 179 | 176 | 1 | 0.096 | 0.0005 | 0.001 | 153 | 1.51 | 1.31 |
| `b706282` | 2026-12-14 | 5/5 | 0.256 | 0.0258 | 179 | 176 | 1 | 0.091 | 0.0005 | 0.001 | 153 | 1.51 | 1.31 |
| `e61af05` | 2026-12-14 | 5/5 | 0.259 | 0.0269 | 179 | 176 | 1 | 0.093 | 0.0005 | 0.001 | 153 | 1.56 | 1.36 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.256 | 0.0265 | 179 | 176 | 1 | 0.074 | 0.0004 | 0.001 | 153 | 1.56 | 1.36 |
| `be6edc7` | 2026-12-14 | 5/5 | 0.259 | 0.0268 | 179 | 176 | 1 | 0.092 | 0.0005 | 0.001 | 153 | 1.57 | 1.37 |
| `561bba1` | 2026-12-14 | 5/5 | 0.259 | 0.0271 | 179 | 176 | 1 | 0.096 | 0.0005 | 0.001 | 153 | 1.57 | 1.38 |
| `d7a12ff` | 2026-12-15 | 5/5 | 0.268 | 0.0296 | 186 | 183 | 1 | 0.102 | 0.0005 | 0.001 | 159 | 1.61 | 1.41 |
| `72ac1e6` | 2026-12-15 | 5/5 | 0.267 | 0.0295 | 186 | 183 | 1 | 0.097 | 0.0005 | 0.001 | 159 | 1.62 | 1.42 |
| `0190b2b` | 2026-12-15 | 5/5 | 0.271 | 0.0296 | 186 | 183 | 1 | 0.1 | 0.0005 | 0.001 | 159 | 1.62 | 1.42 |
| `725d165` | 2026-12-15 | 3/3 | 0.271 | 0.0296 | 186 | 183 | 1 | 0.1 | 0.0005 | 0.001 | 159 | 1.62 | 1.42 |
| `9d2b77c` | 2026-12-15 | 5/5 | 0.265 | 0.0299 | 186 | 183 | 1 | 0.099 | 0.0005 | 0.001 | 159 | 1.57 | 1.37 |
| `fe9d8f1` | 2026-12-15 | 5/5 | 0.264 | 0.03 | 186 | 183 | 1 | 0.089 | 0.0005 | 0.001 | 159 | 1.58 | 1.37 |
| `50acfac` | 2026-12-15 | 3/3 | 0.261 | 0.03 | 186 | 183 | 1 | 0.022 | 0.0001 | 0.001 | 159 | 1.58 | 1.37 |

### `test_ac3_009_prioridad_de_la_solicitud`

| Campo | Valor |
| --- | --- |
| Salud | 80/100 |
| Última ejecución | 50acfac (2026-12-15 00:09:10) |
| Commits ejecutados | 55 |
| Primer commit PASSED | 8d11c4c (2026-12-14 23:20:41) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC3-009] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC3: Contenido de la solicitud de reserva |
| Descripción del criterio | La solicitud de reserva debe considerar: bloques solicitados, motivo, requerimientos, área académica, cantidad de personas y prioridad de la solicitud. |
| Descripción del caso de prueba | Prioridad de la solicitud (verificar que cada solicitud queda asociada a la prioridad que le corresponde según su área académica y que esa prioridad llega al validador para ordenar las solicitudes en competencia) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0656 | 0.0539 | 0.0569 | 0.0601 | 0.0569 | Mediana | 0.0686 | 100 |
| Verificación | 0.0018 | 0.0018 | 0.0019 | 0.00185 | 0.0019 | Mediana | 0.0019 | 100 |
| Consultas DB | 50 | 42 | 42 | 45.3 | 42 | Mediana | 50 | 0 |
| Lectura | 43 | 35 | 35 | 38.3 | 35 | Mediana | 43 | 0 |
| Escritura | 3 | 3 | 3 | 3 | 3 | Mediana | 3 | 100 |
| T. DB total | 0.019 | 0.012 | 0.019 | 0.0191 | 0.019 | Mediana | 0.025 | 100 |
| T. DB prom. | 0.0004 | 0.0003 | 0.0004 | 0.000424 | 0.0004 | Mediana | 0.0005 | 100 |
| Consulta lenta | 0.002 | 0.002 | 0.002 | 0.002 | 0.002 | Mediana | 0.002 | 100 |
| Duplicadas (abs.) | 11 | 6 | 6 | 8.06 | ≤2 | Absoluta | 11 | 0 |
| Mem. peak | 0.77 | 0.723 | 0.77 | 0.764 | 0.77 | Mediana | 0.811 | 100 |
| Mem. final | 0.517 | 0.495 | 0.519 | 0.524 | 0.519 | Mediana | 0.563 | 100 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Área activa `"Educación Continua"` con prioridad `1`.<br>✓ Solicitante asociado solo a esa área, con sesión iniciada, y el asistente en el paso 3 con el bloque de las 08:10.<br>✓ Validador (`validador@uach.cl`) con sesión iniciada en otro cliente HTTP.<br>=================== | ===================<br>✓ Cerrar sesión y limpiar cookies de ambos clientes HTTP.<br>✓ Eliminar la solicitud, los usuarios y el área de prueba creados en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Enviar el paso 3 con `acepta_terminos=1`.<br>✓ Con el validador, realizar `GET` a `/validador/` y leer los datos del panel (`datos-panel`).<br>=================== | ===================<br>✓ La solicitud se registra asociada al área `"Educación Continua"`.<br>✓ El panel del validador responde `200 OK` e incluye la solicitud con esa área.<br>✓ El panel informa la prioridad `1` del área de la solicitud.<br>=================== |

#### Código del test

_Archivo: `src/solicitudes/tests/test_solicitud_reserva.py` (líneas 950–991)_

```python
def test_ac3_009_prioridad_de_la_solicitud(fases):
    """[AC3-009] Prioridad de la solicitud."""
    with fases.setup():
        # Área activa `"Educación Continua"` con prioridad `1`.
        area = _crear_area("Educación Continua", prioridad=1)
        # Solicitante asociado solo a esa área, con sesión iniciada, y el asistente en el paso 3 con el bloque de las 08:10.
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        fecha = _fecha_base()
        _preparar_confirmacion(client, fecha, [_bloque(fecha, "08:10")])
        # Validador (`validador@uach.cl`) con sesión iniciada en otro cliente HTTP.
        validador = _crear_usuario("validador@uach.cl", roles=[Rol.VALIDADOR])
        client_validador = _cliente(validador)

    try:
        with fases.ejecucion():
            # Enviar el paso 3 con `acepta_terminos=1`.
            envio = _post_confirmacion(client)
            # Con el validador, realizar `GET` a `/validador/` y leer los datos del panel (`datos-panel`).
            panel = client_validador.get(reverse("panel_validador"))
            datos = _datos_panel(panel)

        with fases.verificacion():
            # La solicitud se registra asociada al área `"Educación Continua"`.
            assert envio.status_code == 302
            solicitud = Solicitud.objects.get(solicitante=usuario)
            assert solicitud.area == area
            # El panel del validador responde `200 OK` e incluye la solicitud con esa área.
            assert panel.status_code == 200 and datos is not None
            entrada = next((s for s in datos["solicitudes"] if s["id"] == solicitud.id), None)
            assert entrada is not None and entrada["area"] == area.id
            # El panel informa la prioridad `1` del área de la solicitud.
            area_panel = next((a for a in datos["areas"] if a["id"] == area.id), None)
            assert area_panel is not None and area_panel["prioridad"] == 1
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de ambos clientes HTTP.
            for c in (client, client_validador):
                c.logout()
                c.cookies.clear()
            # Eliminar la solicitud, los usuarios y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario, validador], areas=[area])
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.0544 | 0.0018 | 42 | 35 | 3 | 0.016 | 0.0004 | 0.002 | 6 | 0.723 | 0.495 |
| `da01bef` | 2026-12-14 | 5/5 | 0.0539 | 0.0019 | 42 | 35 | 3 | 0.019 | 0.0005 | 0.002 | 6 | 0.728 | 0.498 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0548 | 0.0018 | 42 | 35 | 3 | 0.02 | 0.0005 | 0.002 | 6 | 0.732 | 0.499 |
| `48375c8` | 2026-12-14 | 3/3 | 0.0548 | 0.0018 | 42 | 35 | 3 | 0.018 | 0.0004 | 0.002 | 6 | 0.732 | 0.499 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0542 | 0.0018 | 42 | 35 | 3 | 0.012 | 0.0003 | 0.002 | 6 | 0.732 | 0.499 |
| `b706282` | 2026-12-14 | 5/5 | 0.0553 | 0.0019 | 42 | 35 | 3 | 0.018 | 0.0004 | 0.002 | 6 | 0.744 | 0.51 |
| `e61af05` | 2026-12-14 | 5/5 | 0.0568 | 0.0018 | 42 | 35 | 3 | 0.021 | 0.0005 | 0.002 | 6 | 0.77 | 0.532 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0563 | 0.0019 | 42 | 35 | 3 | 0.014 | 0.0003 | 0.002 | 6 | 0.77 | 0.532 |
| `be6edc7` | 2026-12-14 | 5/5 | 0.057 | 0.0019 | 42 | 35 | 3 | 0.017 | 0.0004 | 0.002 | 6 | 0.776 | 0.538 |
| `561bba1` | 2026-12-14 | 5/5 | 0.0569 | 0.0019 | 42 | 35 | 3 | 0.017 | 0.0004 | 0.002 | 6 | 0.774 | 0.535 |
| `d7a12ff` | 2026-12-15 | 5/5 | 0.0673 | 0.0018 | 50 | 43 | 3 | 0.022 | 0.0004 | 0.002 | 11 | 0.785 | 0.544 |
| `72ac1e6` | 2026-12-15 | 5/5 | 0.0658 | 0.0019 | 50 | 43 | 3 | 0.02 | 0.0004 | 0.002 | 11 | 0.784 | 0.543 |
| `0190b2b` | 2026-12-15 | 5/5 | 0.0686 | 0.0019 | 50 | 43 | 3 | 0.025 | 0.0005 | 0.002 | 11 | 0.809 | 0.561 |
| `725d165` | 2026-12-15 | 3/3 | 0.0684 | 0.0019 | 50 | 43 | 3 | 0.025 | 0.0005 | 0.002 | 11 | 0.811 | 0.563 |
| `9d2b77c` | 2026-12-15 | 5/5 | 0.0664 | 0.0019 | 50 | 43 | 3 | 0.023 | 0.0005 | 0.002 | 11 | 0.772 | 0.519 |
| `fe9d8f1` | 2026-12-15 | 5/5 | 0.0656 | 0.0018 | 50 | 43 | 3 | 0.019 | 0.0004 | 0.002 | 11 | 0.77 | 0.517 |
| `50acfac` | 2026-12-15 | 3/3 | 0.0656 | 0.0018 | 50 | 43 | 3 | 0.019 | 0.0004 | 0.002 | 11 | 0.77 | 0.517 |

### `test_ac3_011_vigencia_del_horario_al_enviar`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | 50acfac (2026-12-15 00:09:10) |
| Commits ejecutados | 55 |
| Primer commit PASSED | d7a12ff (2026-12-15 00:02:13) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC3-011] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC3: Contenido de la solicitud de reserva |
| Descripción del criterio | La solicitud de reserva debe considerar: bloques solicitados, motivo, requerimientos, área académica, cantidad de personas y prioridad de la solicitud. |
| Descripción del caso de prueba | Vigencia del horario elegido al momento de enviar (garantizar que si el bloque se reserva, se bloquea o sale de la jornada mientras se completa el asistente, el envío se rechaza y se devuelve al usuario a elegir horario) |
| Nota | El cambio de vigencia (reserva aceptada de otro y bloqueo de la Oficina) se simula en base de datos entre el paso 2 y el envío. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.099 | 0.099 | 0.0995 | 0.0996 | 0.0995 | Mediana | 0.101 | 100 |
| Verificación | 0.0218 | 0.0213 | 0.0218 | 0.0218 | 0.0218 | Mediana | 0.022 | 100 |
| Consultas DB | 63 | 63 | 63 | 63 | 63 | Mediana | 63 | 100 |
| Lectura | 57 | 57 | 57 | 57 | 57 | Mediana | 57 | 100 |
| Escritura | 2 | 2 | 2 | 2 | 2 | Mediana | 2 | 100 |
| T. DB total | 0.023 | 0.019 | 0.027 | 0.026 | 0.027 | Mediana | 0.032 | 100 |
| T. DB prom. | 0.0004 | 0.0003 | 0.0004 | 0.000414 | 0.0004 | Mediana | 0.0005 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 28 | 28 | 28 | 28 | ≤2 | Absoluta | 28 | 0 |
| Mem. peak | 0.861 | 0.856 | 0.909 | 0.889 | 0.856 | Mín. especial | 0.914 | 100 |
| Mem. final | 0.773 | 0.768 | 0.821 | 0.801 | 0.768 | Mín. especial | 0.826 | 100 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Área activa `"Comunicación Audiovisual"`.<br>✓ Solicitante 1 con el asistente en el paso 3 para el bloque de las 08:10.<br>✓ Solicitante 2 con el asistente en el paso 3 para el bloque de las 09:40.<br>✓ Mientras tanto, otro solicitante obtiene aceptada una reserva del bloque de las 08:10<br>✓ y la Oficina bloquea por mantención el bloque de las 09:40.<br>=================== | ===================<br>✓ Cerrar sesión y limpiar cookies de ambos clientes HTTP.<br>✓ Eliminar el bloqueo, las solicitudes, los usuarios y el área de prueba creados en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Cada solicitante envía el paso 3 con `acepta_terminos=1`<br>✓ y sigue la redirección recibida.<br>=================== | ===================<br>✓ Ninguno de los dos solicitantes registra una solicitud.<br>✓ Ambos envíos redirigen con `302` al paso 1 (`/solicitar/?year=...`).<br>✓ El solicitante 1 ve el error `"El bloque de las 08:10 ya está reservado. Elige otro horario."`.<br>✓ El solicitante 2 ve el error `"La sala está bloqueada a las 09:40 (Mantención). Elige otro horario."`.<br>✓ El horario descartado ya no está en el asistente: `/solicitar/?paso=2` redirige al paso 1.<br>=================== |

#### Código del test

_Archivo: `src/solicitudes/tests/test_solicitud_reserva.py` (líneas 1048–1100)_

```python
def test_ac3_011_vigencia_del_horario_al_enviar(fases):
    """[AC3-011] Vigencia del horario elegido al momento de enviar."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"`.
        area = _crear_area("Comunicación Audiovisual")
        fecha = _fecha_base()
        bloque_reservado, bloque_bloqueado = _bloque(fecha, "08:10"), _bloque(fecha, "09:40")
        # Solicitante 1 con el asistente en el paso 3 para el bloque de las 08:10.
        uno = _crear_usuario("uno@uach.cl", areas=[area])
        client_uno = _cliente(uno)
        _preparar_confirmacion(client_uno, fecha, [bloque_reservado])
        # Solicitante 2 con el asistente en el paso 3 para el bloque de las 09:40.
        dos = _crear_usuario("dos@uach.cl", areas=[area])
        client_dos = _cliente(dos)
        _preparar_confirmacion(client_dos, fecha, [bloque_bloqueado])
        # Mientras tanto, otro solicitante obtiene aceptada una reserva del bloque de las 08:10
        otro = _crear_usuario("otro@uach.cl", areas=[area])
        _solicitud_directa(otro, area, fecha, [bloque_reservado], estado=Solicitud.EstadoValidacion.ACEPTADA)
        # y la Oficina bloquea por mantención el bloque de las 09:40.
        bloqueo = Bloqueo.objects.create(desde=fecha, hasta=fecha, bloque=bloque_bloqueado, motivo=Motivo.MANTENCION)

    try:
        with fases.ejecucion():
            # Cada solicitante envía el paso 3 con `acepta_terminos=1`
            envio_uno = _post_confirmacion(client_uno)
            envio_dos = _post_confirmacion(client_dos)
            # y sigue la redirección recibida.
            pagina_uno = client_uno.get(envio_uno["Location"]) if envio_uno.status_code == 302 else envio_uno
            pagina_dos = client_dos.get(envio_dos["Location"]) if envio_dos.status_code == 302 else envio_dos

        with fases.verificacion():
            # Ninguno de los dos solicitantes registra una solicitud.
            assert not Solicitud.objects.filter(solicitante__in=[uno, dos]).exists()
            # Ambos envíos redirigen con `302` al paso 1 (`/solicitar/?year=...`).
            for envio in (envio_uno, envio_dos):
                assert envio.status_code == 302
                assert envio["Location"].startswith("/solicitar/?year=")
            # El solicitante 1 ve el error `"El bloque de las 08:10 ya está reservado. Elige otro horario."`.
            assert "El bloque de las 08:10 ya está reservado. Elige otro horario." in _errores(_dom(pagina_uno))
            # El solicitante 2 ve el error `"La sala está bloqueada a las 09:40 (Mantención). Elige otro horario."`.
            assert "La sala está bloqueada a las 09:40 (Mantención). Elige otro horario." in _errores(_dom(pagina_dos))
            # El horario descartado ya no está en el asistente: `/solicitar/?paso=2` redirige al paso 1.
            for client in (client_uno, client_dos):
                avance = client.get(_url("solicitar", paso=2))
                assert avance.status_code == 302 and avance["Location"] == "/solicitar/?paso=1"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de ambos clientes HTTP.
            for client in (client_uno, client_dos):
                client.logout()
                client.cookies.clear()
            # Eliminar el bloqueo, las solicitudes, los usuarios y el área de prueba creados en base de datos.
            _eliminar(usuarios=[uno, dos, otro], areas=[area], bloqueos=[bloqueo])
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-12-14 | 0/5 | 0.0546 | 0.0013 | 41 | 33 | 2 | 0.01 | 0.0002 | 0.001 | 10 | 0.547 | 0.493 |
| `da01bef` | 2026-12-14 | 0/5 | 0.0592 | 0.0013 | 43 | 35 | 2 | 0.012 | 0.0003 | 0.001 | 10 | 0.59 | 0.536 |
| `29a9106` | 2026-12-14 | 0/5 | 0.0592 | 0.0013 | 43 | 35 | 2 | 0.014 | 0.0003 | 0.001 | 10 | 0.594 | 0.54 |
| `48375c8` | 2026-12-14 | 0/5 | 0.0591 | 0.0013 | 43 | 35 | 2 | 0.011 | 0.0003 | 0.001 | 10 | 0.594 | 0.54 |
| `b906a21` | 2026-12-14 | 0/2 | 0.0611 | 0.0013 | 43 | 35 | 2 | 0.018 | 0.0004 | 0.001 | 10 | 0.594 | 0.54 |
| `b706282` | 2026-12-14 | 0/5 | 0.0584 | 0.0012 | 43 | 35 | 2 | 0 | 0 | 0 | 10 | 0.594 | 0.54 |
| `e61af05` | 2026-12-14 | 0/5 | 0.0609 | 0.0012 | 43 | 35 | 2 | 0.014 | 0.0003 | 0.001 | 10 | 0.62 | 0.565 |
| `2aa7fc9` | 2026-12-14 | 0/5 | 0.0583 | 0.0013 | 43 | 35 | 2 | 0.001 | 0 | 0.001 | 10 | 0.622 | 0.567 |
| `be6edc7` | 2026-12-14 | 0/5 | 0.0613 | 0.0013 | 43 | 35 | 2 | 0.002 | 0 | 0.001 | 10 | 0.627 | 0.571 |
| `561bba1` | 2026-12-14 | 0/5 | 0.0617 | 0.0013 | 43 | 35 | 2 | 0.014 | 0.0003 | 0.001 | 10 | 0.631 | 0.576 |
| `d7a12ff` | 2026-12-15 | 5/5 | 0.0998 | 0.0213 | 63 | 57 | 2 | 0.027 | 0.0004 | 0.001 | 28 | 0.909 | 0.822 |
| `72ac1e6` | 2026-12-15 | 5/5 | 0.101 | 0.0217 | 63 | 57 | 2 | 0.03 | 0.0005 | 0.001 | 28 | 0.909 | 0.821 |
| `0190b2b` | 2026-12-15 | 5/5 | 0.0995 | 0.022 | 63 | 57 | 2 | 0.032 | 0.0005 | 0.001 | 28 | 0.914 | 0.826 |
| `725d165` | 2026-12-15 | 3/3 | 0.0995 | 0.022 | 63 | 57 | 2 | 0.019 | 0.0003 | 0.001 | 28 | 0.911 | 0.823 |
| `9d2b77c` | 2026-12-15 | 5/5 | 0.0998 | 0.0217 | 63 | 57 | 2 | 0.028 | 0.0004 | 0.001 | 28 | 0.856 | 0.768 |
| `fe9d8f1` | 2026-12-15 | 5/5 | 0.099 | 0.0218 | 63 | 57 | 2 | 0.023 | 0.0004 | 0.001 | 28 | 0.861 | 0.773 |
| `50acfac` | 2026-12-15 | 3/3 | 0.099 | 0.0218 | 63 | 57 | 2 | 0.023 | 0.0004 | 0.001 | 28 | 0.861 | 0.773 |

### `test_ac3_012_secuencia_obligatoria_de_los_pasos`

| Campo | Valor |
| --- | --- |
| Salud | 80/100 |
| Última ejecución | 50acfac (2026-12-15 00:09:10) |
| Commits ejecutados | 55 |
| Primer commit PASSED | 8d11c4c (2026-12-14 23:20:41) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC3-012] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC3: Contenido de la solicitud de reserva |
| Descripción del criterio | La solicitud de reserva debe considerar: bloques solicitados, motivo, requerimientos, área académica, cantidad de personas y prioridad de la solicitud. |
| Descripción del caso de prueba | Secuencia obligatoria de los pasos del asistente (impedir que se salte a pasos posteriores o se envíe la solicitud sin haber completado los anteriores, aun manipulando la dirección o el formulario) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.119 | 0.107 | 0.119 | 0.119 | 0.119 | Mediana | 0.123 | 100 |
| Verificación | 0.0074 | 0.0069 | 0.0072 | 0.00716 | 0.0072 | Mediana | 0.0074 | 100 |
| Consultas DB | 80 | 71 | 77 | 77.7 | 77 | Mediana | 80 | 0 |
| Lectura | 74 | 65 | 71 | 71.7 | 71 | Mediana | 74 | 0 |
| Escritura | 2 | 2 | 2 | 2 | 2 | Mediana | 2 | 100 |
| T. DB total | 0.04 | 0.031 | 0.039 | 0.0386 | 0.039 | Mediana | 0.045 | 100 |
| T. DB prom. | 0.0005 | 0.0004 | 0.0005 | 0.000512 | 0.0005 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 50 | 44 | 48 | 48.5 | ≤2 | Absoluta | 50 | 0 |
| Mem. peak | 1.3 | 1.24 | 1.3 | 1.31 | 1.3 | Mediana | 1.35 | 100 |
| Mem. final | 0.954 | 0.897 | 0.954 | 0.968 | 0.954 | Mediana | 1 | 100 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada y sin datos en el asistente.<br>=================== | ===================<br>✓ Cerrar sesión y limpiar cookies del cliente HTTP.<br>✓ Eliminar el usuario y el área de prueba creados en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Realizar `GET` a `/solicitar/?paso=3` y a `/solicitar/?paso=2`.<br>✓ Enviar el paso 3 con `acepta_terminos=1` sin haber completado los anteriores.<br>✓ Realizar `GET` con pasos inexistentes (`?paso=99` y `?paso=abc`).<br>✓ Enviar el paso 1 válido y realizar `GET` a `/solicitar/?paso=3`.<br>=================== | ===================<br>✓ Sin datos, `?paso=3` y `?paso=2` redirigen con `302` a `/solicitar/?paso=1`.<br>✓ El envío del paso 3 sin datos no registra ninguna solicitud.<br>✓ Los pasos inexistentes muestran el paso 1 (`200 OK`, título `"Paso 1: Selecciona fecha y horario"`).<br>✓ Con solo el paso 1 completo, `?paso=3` redirige con `302` a `/solicitar/?paso=2`.<br>=================== |

#### Código del test

_Archivo: `src/solicitudes/tests/test_solicitud_reserva.py` (líneas 1103–1146)_

```python
def test_ac3_012_secuencia_obligatoria_de_los_pasos(fases):
    """[AC3-012] Secuencia obligatoria de los pasos del asistente."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada y sin datos en el asistente.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        fecha = _fecha_base()

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/solicitar/?paso=3` y a `/solicitar/?paso=2`.
            salto_3 = client.get(_url("solicitar", paso=3))
            salto_2 = client.get(_url("solicitar", paso=2))
            # Enviar el paso 3 con `acepta_terminos=1` sin haber completado los anteriores.
            envio = _post_confirmacion(client)
            # Realizar `GET` con pasos inexistentes (`?paso=99` y `?paso=abc`).
            paso_99 = client.get(_url("solicitar", paso=99))
            paso_abc = client.get(_url("solicitar", paso="abc"))
            # Enviar el paso 1 válido y realizar `GET` a `/solicitar/?paso=3`.
            _post_horario(client, fecha, [_bloque(fecha, "08:10")])
            salto_tras_paso1 = client.get(_url("solicitar", paso=3))

        with fases.verificacion():
            # Sin datos, `?paso=3` y `?paso=2` redirigen con `302` a `/solicitar/?paso=1`.
            for salto in (salto_3, salto_2):
                assert salto.status_code == 302 and salto["Location"] == "/solicitar/?paso=1"
            # El envío del paso 3 sin datos no registra ninguna solicitud.
            assert envio.status_code != 302 or "/solicitar/enviada/" not in envio["Location"]
            assert not Solicitud.objects.filter(solicitante=usuario).exists()
            # Los pasos inexistentes muestran el paso 1 (`200 OK`, título `"Paso 1: Selecciona fecha y horario"`).
            for response in (paso_99, paso_abc):
                assert response.status_code == 200
                assert _titulo(_dom(response)) == "Paso 1: Selecciona fecha y horario"
            # Con solo el paso 1 completo, `?paso=3` redirige con `302` a `/solicitar/?paso=2`.
            assert salto_tras_paso1.status_code == 302
            assert salto_tras_paso1["Location"] == "/solicitar/?paso=2"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-12-14 | 0/5 | 0.0726 | 0 | 54 | 51 | 1 | 0.02 | 0.0004 | 0.001 | 35 | 0.795 | 0.742 |
| `23d383d` | 2026-12-14 | 0/5 | 0.0736 | 0 | 54 | 51 | 1 | 0.022 | 0.0004 | 0.001 | 35 | 0.796 | 0.744 |
| `b7b9a84` | 2026-12-14 | 0/5 | 0.0732 | 0 | 54 | 51 | 1 | 0.022 | 0.0004 | 0.001 | 35 | 0.796 | 0.743 |
| `78208b6` | 2026-12-14 | 0/5 | 0.0719 | 0 | 41 | 38 | 1 | 0.02 | 0.0005 | 0.001 | 25 | 0.799 | 0.734 |
| `124ae67` | 2026-12-14 | 0/5 | 0.0736 | 0 | 41 | 38 | 1 | 0.02 | 0.0005 | 0.001 | 25 | 0.801 | 0.735 |
| `73fdaab` | 2026-12-14 | 0/5 | 0.0729 | 0 | 41 | 38 | 1 | 0.023 | 0.0006 | 0.001 | 25 | 0.806 | 0.741 |
| `4ce86c7` | 2026-12-14 | 0/5 | 0.0702 | 0 | 41 | 38 | 1 | 0.012 | 0.0003 | 0.001 | 25 | 0.806 | 0.741 |
| `c199a04` | 2026-12-14 | 0/2 | 0.0727 | 0 | 41 | 38 | 1 | 0.018 | 0.0004 | 0.001 | 25 | 0.807 | 0.742 |
| `9e699cd` | 2026-12-14 | 0/2 | 0.0726 | 0 | 41 | 38 | 1 | 0.017 | 0.0004 | 0.001 | 25 | 0.805 | 0.74 |
| `09db5d1` | 2026-12-14 | 0/5 | 0.0726 | 0 | 41 | 38 | 1 | 0.018 | 0.0004 | 0.001 | 25 | 0.824 | 0.759 |
| `528b490` | 2026-12-14 | 0/2 | 0.0749 | 0 | 41 | 38 | 1 | 0.027 | 0.0007 | 0.001 | 25 | 0.822 | 0.757 |
| `45106e9` | 2026-12-14 | 0/5 | 0.0728 | 0 | 41 | 38 | 1 | 0.02 | 0.0005 | 0.001 | 25 | 0.823 | 0.758 |
| `27d62e3` | 2026-12-14 | 0/2 | 0.0739 | 0 | 41 | 38 | 1 | 0.019 | 0.0005 | 0.001 | 25 | 0.823 | 0.758 |
| `f8fdf0a` | 2026-12-14 | 0/2 | 0.0733 | 0 | 41 | 38 | 1 | 0.023 | 0.0006 | 0.001 | 25 | 0.824 | 0.759 |
| `5f0ab22` | 2026-12-14 | 0/2 | 0.0721 | 0 | 41 | 38 | 1 | 0.022 | 0.0005 | 0.001 | 25 | 0.823 | 0.757 |
| `5980ffd` | 2026-12-14 | 0/2 | 0.0734 | 0 | 41 | 38 | 1 | 0.024 | 0.0006 | 0.001 | 25 | 0.822 | 0.756 |
| `94b675a` | 2026-12-14 | 0/5 | 0.0726 | 0 | 41 | 38 | 1 | 0.017 | 0.0004 | 0.001 | 25 | 0.823 | 0.758 |
| `2865189` | 2026-12-14 | 0/5 | 0.0836 | 0 | 49 | 46 | 1 | 0.026 | 0.0005 | 0.001 | 32 | 0.868 | 0.802 |
| `0036d3b` | 2026-12-14 | 0/5 | 0.0837 | 0 | 49 | 46 | 1 | 0.023 | 0.0005 | 0.001 | 32 | 0.872 | 0.805 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.107 | 0.0069 | 71 | 65 | 2 | 0.037 | 0.0005 | 0.001 | 44 | 1.24 | 0.897 |
| `da01bef` | 2026-12-14 | 5/5 | 0.115 | 0.0069 | 74 | 68 | 2 | 0.036 | 0.0005 | 0.001 | 46 | 1.29 | 0.942 |
| `29a9106` | 2026-12-14 | 5/5 | 0.118 | 0.007 | 77 | 71 | 2 | 0.036 | 0.0005 | 0.001 | 48 | 1.3 | 0.952 |
| `48375c8` | 2026-12-14 | 3/3 | 0.118 | 0.007 | 77 | 71 | 2 | 0.036 | 0.0005 | 0.001 | 48 | 1.3 | 0.952 |
| `b906a21` | 2026-12-14 | 3/3 | 0.118 | 0.007 | 77 | 71 | 2 | 0.036 | 0.0005 | 0.001 | 48 | 1.3 | 0.953 |
| `b706282` | 2026-12-14 | 5/5 | 0.118 | 0.0069 | 77 | 71 | 2 | 0.039 | 0.0005 | 0.001 | 48 | 1.29 | 0.95 |
| `e61af05` | 2026-12-14 | 5/5 | 0.12 | 0.0071 | 77 | 71 | 2 | 0.043 | 0.0006 | 0.001 | 48 | 1.33 | 0.982 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.119 | 0.0071 | 77 | 71 | 2 | 0.039 | 0.0005 | 0.001 | 48 | 1.33 | 0.983 |
| `be6edc7` | 2026-12-14 | 5/5 | 0.121 | 0.0072 | 77 | 71 | 2 | 0.041 | 0.0005 | 0.001 | 48 | 1.33 | 0.988 |
| `561bba1` | 2026-12-14 | 5/5 | 0.12 | 0.0072 | 77 | 71 | 2 | 0.044 | 0.0006 | 0.001 | 48 | 1.34 | 0.993 |
| `d7a12ff` | 2026-12-15 | 5/5 | 0.121 | 0.0073 | 80 | 74 | 2 | 0.04 | 0.0005 | 0.001 | 50 | 1.34 | 0.998 |
| `72ac1e6` | 2026-12-15 | 5/5 | 0.123 | 0.0073 | 80 | 74 | 2 | 0.045 | 0.0006 | 0.001 | 50 | 1.34 | 0.999 |
| `0190b2b` | 2026-12-15 | 5/5 | 0.121 | 0.0074 | 80 | 74 | 2 | 0.037 | 0.0005 | 0.001 | 50 | 1.35 | 1 |
| `725d165` | 2026-12-15 | 3/3 | 0.121 | 0.0074 | 80 | 74 | 2 | 0.037 | 0.0005 | 0.001 | 50 | 1.35 | 0.999 |
| `9d2b77c` | 2026-12-15 | 5/5 | 0.119 | 0.0073 | 80 | 74 | 2 | 0.031 | 0.0004 | 0.001 | 50 | 1.3 | 0.951 |
| `fe9d8f1` | 2026-12-15 | 5/5 | 0.119 | 0.0074 | 80 | 74 | 2 | 0.04 | 0.0005 | 0.001 | 50 | 1.3 | 0.954 |
| `50acfac` | 2026-12-15 | 3/3 | 0.119 | 0.0074 | 80 | 74 | 2 | 0.04 | 0.0005 | 0.001 | 50 | 1.3 | 0.954 |

### `test_ac4_001_seleccion_obligatoria_antes_del_calendario`

| Campo | Valor |
| --- | --- |
| Salud | 83/100 |
| Última ejecución | 50acfac (2026-12-15 00:09:10) |
| Commits ejecutados | 55 |
| Primer commit PASSED | 8d11c4c (2026-12-14 23:20:41) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC4-001] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC4: Selección de área para usuarios con múltiples áreas |
| Descripción del criterio | Si un usuario pertenece a múltiples áreas académicas, debe dársele la oportunidad de seleccionar cuál área académica requiere el espacio de grabación. Esta selección debe ser consistente con la disponibilidad-exclusividad de los bloques horarios. |
| Descripción del caso de prueba | Selección obligatoria del área antes del calendario (confirmar que un usuario con varias áreas es dirigido a elegir una antes de ver horarios y que no puede saltarse esa elección) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0241 | 0.0237 | 0.0243 | 0.0243 | 0.0243 | Mediana | 0.0249 | 100 |
| Verificación | 0.001 | 0.0009 | 0.001 | 0.000976 | 0.001 | Mediana | 0.001 | 100 |
| Consultas DB | 20 | 20 | 20 | 20 | 20 | Mediana | 20 | 100 |
| Lectura | 20 | 20 | 20 | 20 | 20 | Mediana | 20 | 100 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.01 | 0.004 | 0.01 | 0.00865 | 0.01 | Mediana | 0.014 | 100 |
| T. DB prom. | 0.0005 | 0.0002 | 0.0005 | 0.000441 | 0.0005 | Mediana | 0.0007 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 12 | 12 | 12 | 12 | ≤2 | Absoluta | 12 | 0 |
| Mem. peak | 0.206 | 0.201 | 0.203 | 0.203 | 0.201 | Mín. especial | 0.207 | 8 |
| Mem. final | 0.161 | 0.156 | 0.158 | 0.158 | 0.156 | Mín. especial | 0.162 | 17 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Áreas activas `"Comunicación Audiovisual"` y `"Magíster en Educación"`.<br>✓ Solicitante con ambas áreas (`multiarea@uach.cl`), con sesión iniciada y sin área elegida.<br>✓ Fecha pedible y su bloque de las 08:10.<br>=================== | ===================<br>✓ Cerrar sesión y limpiar cookies del cliente HTTP.<br>✓ Eliminar el usuario y las áreas de prueba creados en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Realizar `GET` a `/solicitar/` y a `/solicitar/?paso=1`.<br>✓ Enviar el paso 1 con una fecha y un bloque válidos sin haber elegido área.<br>✓ Realizar `GET` a `/solicitar/?paso=2`.<br>=================== | ===================<br>✓ Todas las respuestas redirigen con `302` a `/solicitar/area/`.<br>✓ No se registra ninguna solicitud del usuario.<br>=================== |

#### Código del test

_Archivo: `src/solicitudes/tests/test_solicitud_reserva.py` (líneas 1153–1189)_

```python
def test_ac4_001_seleccion_obligatoria_antes_del_calendario(fases):
    """[AC4-001] Selección obligatoria del área antes del calendario."""
    with fases.setup():
        # Áreas activas `"Comunicación Audiovisual"` y `"Magíster en Educación"`.
        area_a = _crear_area("Comunicación Audiovisual")
        area_b = _crear_area("Magíster en Educación")
        # Solicitante con ambas áreas (`multiarea@uach.cl`), con sesión iniciada y sin área elegida.
        usuario = _crear_usuario("multiarea@uach.cl", areas=[area_a, area_b])
        client = _cliente(usuario)
        # Fecha pedible y su bloque de las 08:10.
        fecha = _fecha_base()
        bloque = _bloque(fecha, "08:10")

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/solicitar/` y a `/solicitar/?paso=1`.
            inicio = client.get(reverse("solicitar"))
            paso1 = client.get(_url("solicitar", paso=1))
            # Enviar el paso 1 con una fecha y un bloque válidos sin haber elegido área.
            envio = _post_horario(client, fecha, [bloque])
            # Realizar `GET` a `/solicitar/?paso=2`.
            paso2 = client.get(_url("solicitar", paso=2))

        with fases.verificacion():
            # Todas las respuestas redirigen con `302` a `/solicitar/area/`.
            for response in (inicio, paso1, envio, paso2):
                assert response.status_code == 302
                assert response["Location"] == "/solicitar/area/"
            # No se registra ninguna solicitud del usuario.
            assert not Solicitud.objects.filter(solicitante=usuario).exists()
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar el usuario y las áreas de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area_a, area_b])
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.0246 | 0.0009 | 20 | 20 | 0 | 0.01 | 0.0005 | 0.001 | 12 | 0.203 | 0.157 |
| `da01bef` | 2026-12-14 | 5/5 | 0.0244 | 0.001 | 20 | 20 | 0 | 0.01 | 0.0005 | 0.001 | 12 | 0.203 | 0.158 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0241 | 0.001 | 20 | 20 | 0 | 0.011 | 0.0005 | 0.001 | 12 | 0.203 | 0.158 |
| `48375c8` | 2026-12-14 | 3/3 | 0.0241 | 0.001 | 20 | 20 | 0 | 0.005 | 0.0003 | 0.001 | 12 | 0.204 | 0.159 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0241 | 0.001 | 20 | 20 | 0 | 0.005 | 0.0003 | 0.001 | 12 | 0.204 | 0.159 |
| `b706282` | 2026-12-14 | 5/5 | 0.0246 | 0.001 | 20 | 20 | 0 | 0.011 | 0.0005 | 0.001 | 12 | 0.203 | 0.158 |
| `e61af05` | 2026-12-14 | 3/3 | 0.0246 | 0.001 | 20 | 20 | 0 | 0.011 | 0.0005 | 0.001 | 12 | 0.203 | 0.158 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0237 | 0.0009 | 20 | 20 | 0 | 0.004 | 0.0002 | 0.001 | 12 | 0.201 | 0.157 |
| `be6edc7` | 2026-12-14 | 3/3 | 0.0237 | 0.0009 | 20 | 20 | 0 | 0.004 | 0.0002 | 0.001 | 12 | 0.202 | 0.157 |
| `561bba1` | 2026-12-14 | 5/5 | 0.0242 | 0.0009 | 20 | 20 | 0 | 0.005 | 0.0003 | 0.001 | 12 | 0.202 | 0.157 |
| `d7a12ff` | 2026-12-15 | 5/5 | 0.0243 | 0.001 | 20 | 20 | 0 | 0.009 | 0.0005 | 0.001 | 12 | 0.202 | 0.157 |
| `72ac1e6` | 2026-12-15 | 5/5 | 0.0249 | 0.001 | 20 | 20 | 0 | 0.014 | 0.0007 | 0.001 | 12 | 0.202 | 0.157 |
| `0190b2b` | 2026-12-15 | 5/5 | 0.0243 | 0.001 | 20 | 20 | 0 | 0.009 | 0.0005 | 0.001 | 12 | 0.201 | 0.156 |
| `725d165` | 2026-12-15 | 3/3 | 0.0243 | 0.001 | 20 | 20 | 0 | 0.009 | 0.0005 | 0.001 | 12 | 0.202 | 0.157 |
| `9d2b77c` | 2026-12-15 | 5/5 | 0.0244 | 0.001 | 20 | 20 | 0 | 0.01 | 0.0005 | 0.001 | 12 | 0.207 | 0.162 |
| `fe9d8f1` | 2026-12-15 | 5/5 | 0.0241 | 0.001 | 20 | 20 | 0 | 0.01 | 0.0005 | 0.001 | 12 | 0.206 | 0.161 |
| `50acfac` | 2026-12-15 | 3/3 | 0.0241 | 0.001 | 20 | 20 | 0 | 0.01 | 0.0005 | 0.001 | 12 | 0.206 | 0.161 |

### `test_ac4_002_seleccion_valida_y_persistencia_del_area`

| Campo | Valor |
| --- | --- |
| Salud | 63/100 |
| Última ejecución | 50acfac (2026-12-15 00:09:10) |
| Commits ejecutados | 55 |
| Primer commit PASSED | 8d11c4c (2026-12-14 23:20:41) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC4-002] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC4: Selección de área para usuarios con múltiples áreas |
| Descripción del criterio | Si un usuario pertenece a múltiples áreas académicas, debe dársele la oportunidad de seleccionar cuál área académica requiere el espacio de grabación. Esta selección debe ser consistente con la disponibilidad-exclusividad de los bloques horarios. |
| Descripción del caso de prueba | Selección válida y persistencia del área elegida (verificar que el área seleccionada se mantiene durante todo el asistente y queda registrada en la solicitud, y no otra de sus áreas) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.138 | 0.106 | 0.114 | 0.123 | 0.114 | Mediana | 0.14 | 5 |
| Verificación | 0.0018 | 0.0017 | 0.0018 | 0.00182 | 0.0018 | Mediana | 0.0019 | 100 |
| Consultas DB | 94 | 72 | 74 | 82.1 | 74 | Mediana | 94 | 0 |
| Lectura | 78 | 56 | 58 | 66.1 | 58 | Mediana | 78 | 0 |
| Escritura | 6 | 6 | 6 | 6 | 6 | Mediana | 6 | 100 |
| T. DB total | 0.046 | 0.031 | 0.034 | 0.0386 | 0.034 | Mediana | 0.051 | 29 |
| T. DB prom. | 0.0005 | 0.0004 | 0.0005 | 0.000453 | 0.0005 | Mediana | 0.0005 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 49 | 31 | 32 | 38.9 | ≤2 | Absoluta | 49 | 0 |
| Mem. peak | 1.57 | 1.48 | 1.56 | 1.56 | 1.56 | Mediana | 1.61 | 100 |
| Mem. final | 0.867 | 0.807 | 0.868 | 0.87 | 0.868 | Mediana | 0.914 | 100 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Áreas activas `"Comunicación Audiovisual"` y `"Magíster en Educación"`.<br>✓ Solicitante con ambas áreas (`multiarea@uach.cl`), con sesión iniciada.<br>✓ Fecha pedible y su bloque de las 08:10.<br>=================== | ===================<br>✓ Cerrar sesión y limpiar cookies del cliente HTTP.<br>✓ Eliminar la solicitud, el usuario y las áreas de prueba creados en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Enviar el selector con el área `"Magíster en Educación"`.<br>✓ Enviar el paso 1 con la fecha pedible y el bloque de las 08:10, y leer el paso 2.<br>✓ Enviar el paso 2 con un motivo válido y leer el resumen del paso 3.<br>✓ Enviar el paso 3 con `acepta_terminos=1`.<br>=================== | ===================<br>✓ La elección redirige con `302` a `/solicitar/`.<br>✓ El paso 2 muestra `"Área académica"` = `"Magíster en Educación"`.<br>✓ El resumen del paso 3 muestra `"Área académica"` = `"Magíster en Educación"`.<br>✓ La solicitud se registra con el área `"Magíster en Educación"` y no con `"Comunicación Audiovisual"`.<br>=================== |

#### Código del test

_Archivo: `src/solicitudes/tests/test_solicitud_reserva.py` (líneas 1192–1237)_

```python
def test_ac4_002_seleccion_valida_y_persistencia_del_area(fases):
    """[AC4-002] Selección válida y persistencia del área elegida."""
    with fases.setup():
        # Áreas activas `"Comunicación Audiovisual"` y `"Magíster en Educación"`.
        area_a = _crear_area("Comunicación Audiovisual")
        area_b = _crear_area("Magíster en Educación")
        # Solicitante con ambas áreas (`multiarea@uach.cl`), con sesión iniciada.
        usuario = _crear_usuario("multiarea@uach.cl", areas=[area_a, area_b])
        client = _cliente(usuario)
        # Fecha pedible y su bloque de las 08:10.
        fecha = _fecha_base()
        bloque = _bloque(fecha, "08:10")

    try:
        with fases.ejecucion():
            # Enviar el selector con el área `"Magíster en Educación"`.
            eleccion = _elegir_area(client, area_b)
            # Enviar el paso 1 con la fecha pedible y el bloque de las 08:10, y leer el paso 2.
            _post_horario(client, fecha, [bloque])
            ficha_paso2 = _ficha(_dom(client.get(_url("solicitar", paso=2))))
            # Enviar el paso 2 con un motivo válido y leer el resumen del paso 3.
            _post_datos(client)
            raiz_paso3 = _dom(client.get(_url("solicitar", paso=3)))
            ficha_paso3 = _ficha(raiz_paso3, raiz_paso3.primero("section", clase="resumen-confirmacion"))
            # Enviar el paso 3 con `acepta_terminos=1`.
            envio = _post_confirmacion(client)

        with fases.verificacion():
            # La elección redirige con `302` a `/solicitar/`.
            assert eleccion.status_code == 302
            assert eleccion["Location"] == "/solicitar/"
            # El paso 2 muestra `"Área académica"` = `"Magíster en Educación"`.
            assert ficha_paso2.get("Área académica") == "Magíster en Educación"
            # El resumen del paso 3 muestra `"Área académica"` = `"Magíster en Educación"`.
            assert ficha_paso3.get("Área académica") == "Magíster en Educación"
            # La solicitud se registra con el área `"Magíster en Educación"` y no con `"Comunicación Audiovisual"`.
            assert envio.status_code == 302
            solicitud = Solicitud.objects.get(solicitante=usuario)
            assert solicitud.area == area_b
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar la solicitud, el usuario y las áreas de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area_a, area_b])
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.106 | 0.0017 | 72 | 56 | 6 | 0.031 | 0.0004 | 0.001 | 31 | 1.48 | 0.807 |
| `da01bef` | 2026-12-14 | 5/5 | 0.112 | 0.0019 | 74 | 58 | 6 | 0.033 | 0.0004 | 0.001 | 32 | 1.52 | 0.844 |
| `29a9106` | 2026-12-14 | 5/5 | 0.112 | 0.0018 | 74 | 58 | 6 | 0.035 | 0.0005 | 0.001 | 32 | 1.53 | 0.852 |
| `48375c8` | 2026-12-14 | 3/3 | 0.112 | 0.0018 | 74 | 58 | 6 | 0.034 | 0.0005 | 0.001 | 32 | 1.53 | 0.851 |
| `b906a21` | 2026-12-14 | 3/3 | 0.112 | 0.0018 | 74 | 58 | 6 | 0.033 | 0.0004 | 0.001 | 32 | 1.53 | 0.852 |
| `b706282` | 2026-12-14 | 5/5 | 0.113 | 0.0019 | 74 | 58 | 6 | 0.033 | 0.0004 | 0.001 | 32 | 1.52 | 0.851 |
| `e61af05` | 2026-12-14 | 5/5 | 0.113 | 0.0018 | 74 | 58 | 6 | 0.033 | 0.0004 | 0.001 | 32 | 1.56 | 0.87 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.114 | 0.0019 | 74 | 58 | 6 | 0.031 | 0.0004 | 0.001 | 32 | 1.56 | 0.871 |
| `be6edc7` | 2026-12-14 | 5/5 | 0.114 | 0.0018 | 74 | 58 | 6 | 0.032 | 0.0004 | 0.001 | 32 | 1.56 | 0.874 |
| `561bba1` | 2026-12-14 | 5/5 | 0.114 | 0.0018 | 74 | 58 | 6 | 0.032 | 0.0004 | 0.001 | 32 | 1.57 | 0.882 |
| `d7a12ff` | 2026-12-15 | 5/5 | 0.14 | 0.0018 | 94 | 78 | 6 | 0.051 | 0.0005 | 0.001 | 49 | 1.6 | 0.904 |
| `72ac1e6` | 2026-12-15 | 5/5 | 0.138 | 0.0019 | 94 | 78 | 6 | 0.045 | 0.0005 | 0.001 | 49 | 1.6 | 0.907 |
| `0190b2b` | 2026-12-15 | 5/5 | 0.139 | 0.0018 | 94 | 78 | 6 | 0.048 | 0.0005 | 0.001 | 49 | 1.61 | 0.914 |
| `725d165` | 2026-12-15 | 3/3 | 0.139 | 0.0018 | 94 | 78 | 6 | 0.048 | 0.0005 | 0.001 | 49 | 1.61 | 0.911 |
| `9d2b77c` | 2026-12-15 | 5/5 | 0.138 | 0.0019 | 94 | 78 | 6 | 0.045 | 0.0005 | 0.001 | 49 | 1.56 | 0.861 |
| `fe9d8f1` | 2026-12-15 | 5/5 | 0.138 | 0.0018 | 94 | 78 | 6 | 0.046 | 0.0005 | 0.001 | 49 | 1.57 | 0.868 |
| `50acfac` | 2026-12-15 | 3/3 | 0.138 | 0.0018 | 94 | 78 | 6 | 0.046 | 0.0005 | 0.001 | 49 | 1.57 | 0.867 |

### `test_ac4_003_envio_del_selector_sin_elegir_area`

| Campo | Valor |
| --- | --- |
| Salud | 72/100 |
| Última ejecución | 50acfac (2026-12-15 00:09:10) |
| Commits ejecutados | 55 |
| Primer commit PASSED | dc057b4 (2026-12-14 22:50:11) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC4-003] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC4: Selección de área para usuarios con múltiples áreas |
| Descripción del criterio | Si un usuario pertenece a múltiples áreas académicas, debe dársele la oportunidad de seleccionar cuál área académica requiere el espacio de grabación. Esta selección debe ser consistente con la disponibilidad-exclusividad de los bloques horarios. |
| Descripción del caso de prueba | Envío del selector sin elegir un área (asegurar que el servidor rechaza continuar sin una selección y lo informa de forma clara) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0381 | 0.0269 | 0.0338 | 0.0339 | 0.0338 | Mediana | 0.0409 | 100 |
| Verificación | 0.0025 | 0.0019 | 0.0021 | 0.00217 | 0.0021 | Mediana | 0.0025 | 100 |
| Consultas DB | 14 | 10 | 13 | 12.2 | 13 | Mediana | 14 | 0 |
| Lectura | 13 | 9 | 12 | 11.2 | 12 | Mediana | 13 | 0 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.009 | 0.004 | 0.008 | 0.00786 | 0.008 | Mediana | 0.011 | 100 |
| T. DB prom. | 0.0006 | 0.0004 | 0.0006 | 0.000639 | 0.0006 | Mediana | 0.0008 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 6 | 4 | 6 | 5.06 | ≤2 | Absoluta | 6 | 50 |
| Mem. peak | 0.535 | 0.439 | 0.506 | 0.504 | 0.506 | Mediana | 0.58 | 61 |
| Mem. final | 0.494 | 0.395 | 0.462 | 0.462 | 0.462 | Mediana | 0.54 | 59 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Áreas activas `"Comunicación Audiovisual"` y `"Magíster en Educación"`.<br>✓ Solicitante con ambas áreas (`multiarea@uach.cl`), con sesión iniciada.<br>=================== | ===================<br>✓ Cerrar sesión y limpiar cookies del cliente HTTP.<br>✓ Eliminar el usuario y las áreas de prueba creados en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Enviar el selector con el área vacía (`area=""`).<br>✓ Realizar `GET` a `/solicitar/`.<br>=================== | ===================<br>✓ La respuesta retorna `200 OK` con el título `"Selecciona el área académica"`.<br>✓ Muestra el error `"Por favor, selecciona un área académica para continuar."`.<br>✓ El asistente sigue sin área: `/solicitar/` redirige con `302` a `/solicitar/area/`.<br>=================== |

#### Código del test

_Archivo: `src/solicitudes/tests/test_solicitud_reserva.py` (líneas 1240–1272)_

```python
def test_ac4_003_envio_del_selector_sin_elegir_area(fases):
    """[AC4-003] Envío del selector sin elegir un área."""
    with fases.setup():
        # Áreas activas `"Comunicación Audiovisual"` y `"Magíster en Educación"`.
        area_a = _crear_area("Comunicación Audiovisual")
        area_b = _crear_area("Magíster en Educación")
        # Solicitante con ambas áreas (`multiarea@uach.cl`), con sesión iniciada.
        usuario = _crear_usuario("multiarea@uach.cl", areas=[area_a, area_b])
        client = _cliente(usuario)

    try:
        with fases.ejecucion():
            # Enviar el selector con el área vacía (`area=""`).
            response = client.post(reverse("solicitar_area"), {"area": ""})
            # Realizar `GET` a `/solicitar/`.
            inicio = client.get(reverse("solicitar"))

        with fases.verificacion():
            # La respuesta retorna `200 OK` con el título `"Selecciona el área académica"`.
            assert response.status_code == 200
            assert _titulo(_dom(response)) == "Selecciona el área académica"
            # Muestra el error `"Por favor, selecciona un área académica para continuar."`.
            assert "Por favor, selecciona un área académica para continuar." in _errores(_dom(response))
            # El asistente sigue sin área: `/solicitar/` redirige con `302` a `/solicitar/area/`.
            assert inicio.status_code == 302
            assert inicio["Location"] == "/solicitar/area/"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar el usuario y las áreas de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area_a, area_b])
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-12-14 | 5/5 | 0.0275 | 0.0022 | 12 | 11 | 0 | 0.008 | 0.0007 | 0.001 | 4 | 0.44 | 0.397 |
| `23d383d` | 2026-12-14 | 5/5 | 0.0269 | 0.0022 | 12 | 11 | 0 | 0.008 | 0.0007 | 0.001 | 4 | 0.44 | 0.397 |
| `b7b9a84` | 2026-12-14 | 5/5 | 0.0271 | 0.0022 | 12 | 11 | 0 | 0.007 | 0.0006 | 0.001 | 4 | 0.441 | 0.397 |
| `78208b6` | 2026-12-14 | 5/5 | 0.0283 | 0.0019 | 10 | 9 | 0 | 0.006 | 0.0006 | 0.001 | 4 | 0.44 | 0.396 |
| `124ae67` | 2026-12-14 | 5/5 | 0.0282 | 0.002 | 10 | 9 | 0 | 0.006 | 0.0006 | 0.001 | 4 | 0.439 | 0.395 |
| `73fdaab` | 2026-12-14 | 5/5 | 0.0284 | 0.002 | 10 | 9 | 0 | 0.005 | 0.0005 | 0.001 | 4 | 0.444 | 0.401 |
| `4ce86c7` | 2026-12-14 | 5/5 | 0.0288 | 0.0019 | 10 | 9 | 0 | 0.007 | 0.0007 | 0.001 | 4 | 0.446 | 0.401 |
| `c199a04` | 2026-12-14 | 3/3 | 0.0288 | 0.0019 | 10 | 9 | 0 | 0.007 | 0.0007 | 0.001 | 4 | 0.446 | 0.402 |
| `9e699cd` | 2026-12-14 | 3/3 | 0.0288 | 0.0019 | 10 | 9 | 0 | 0.007 | 0.0007 | 0.001 | 4 | 0.445 | 0.401 |
| `09db5d1` | 2026-12-14 | 5/5 | 0.0294 | 0.0021 | 10 | 9 | 0 | 0.008 | 0.0008 | 0.001 | 4 | 0.461 | 0.417 |
| `528b490` | 2026-12-14 | 3/3 | 0.0294 | 0.0021 | 10 | 9 | 0 | 0.007 | 0.0007 | 0.001 | 4 | 0.461 | 0.417 |
| `45106e9` | 2026-12-14 | 3/3 | 0.0294 | 0.0021 | 10 | 9 | 0 | 0.007 | 0.0007 | 0.001 | 4 | 0.461 | 0.417 |
| `27d62e3` | 2026-12-14 | 3/3 | 0.0288 | 0.0021 | 10 | 9 | 0 | 0.004 | 0.0004 | 0.001 | 4 | 0.461 | 0.417 |
| `f8fdf0a` | 2026-12-14 | 3/3 | 0.0288 | 0.0021 | 10 | 9 | 0 | 0.004 | 0.0004 | 0.001 | 4 | 0.46 | 0.417 |
| `5f0ab22` | 2026-12-14 | 3/3 | 0.0285 | 0.0021 | 10 | 9 | 0 | 0.004 | 0.0004 | 0.001 | 4 | 0.46 | 0.417 |
| `5980ffd` | 2026-12-14 | 3/3 | 0.0285 | 0.0021 | 10 | 9 | 0 | 0.004 | 0.0004 | 0.001 | 4 | 0.461 | 0.417 |
| `94b675a` | 2026-12-14 | 5/5 | 0.0288 | 0.002 | 10 | 9 | 0 | 0.007 | 0.0007 | 0.001 | 4 | 0.46 | 0.417 |
| `2865189` | 2026-12-14 | 5/5 | 0.0338 | 0.0021 | 13 | 12 | 0 | 0.009 | 0.0007 | 0.001 | 6 | 0.506 | 0.462 |
| `0036d3b` | 2026-12-14 | 5/5 | 0.0337 | 0.0021 | 13 | 12 | 0 | 0.008 | 0.0006 | 0.001 | 6 | 0.507 | 0.465 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.0342 | 0.0021 | 13 | 12 | 0 | 0.008 | 0.0006 | 0.001 | 6 | 0.506 | 0.462 |
| `da01bef` | 2026-12-14 | 5/5 | 0.0393 | 0.0021 | 14 | 13 | 0 | 0.008 | 0.0006 | 0.001 | 6 | 0.551 | 0.51 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0389 | 0.0021 | 14 | 13 | 0 | 0.011 | 0.0008 | 0.001 | 6 | 0.551 | 0.511 |
| `48375c8` | 2026-12-14 | 3/3 | 0.0389 | 0.0021 | 14 | 13 | 0 | 0.011 | 0.0008 | 0.001 | 6 | 0.551 | 0.511 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0389 | 0.0021 | 14 | 13 | 0 | 0.011 | 0.0008 | 0.001 | 6 | 0.552 | 0.512 |
| `b706282` | 2026-12-14 | 5/5 | 0.0387 | 0.0021 | 14 | 13 | 0 | 0.009 | 0.0006 | 0.001 | 6 | 0.55 | 0.511 |
| `e61af05` | 2026-12-14 | 5/5 | 0.0403 | 0.0023 | 14 | 13 | 0 | 0.011 | 0.0008 | 0.001 | 6 | 0.573 | 0.532 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0401 | 0.0023 | 14 | 13 | 0 | 0.009 | 0.0006 | 0.001 | 6 | 0.572 | 0.532 |
| `be6edc7` | 2026-12-14 | 5/5 | 0.0404 | 0.0023 | 14 | 13 | 0 | 0.01 | 0.0007 | 0.001 | 6 | 0.577 | 0.537 |
| `561bba1` | 2026-12-14 | 5/5 | 0.0405 | 0.0023 | 14 | 13 | 0 | 0.009 | 0.0006 | 0.001 | 6 | 0.577 | 0.537 |
| `d7a12ff` | 2026-12-15 | 5/5 | 0.0409 | 0.0023 | 14 | 13 | 0 | 0.011 | 0.0008 | 0.001 | 6 | 0.577 | 0.536 |
| `72ac1e6` | 2026-12-15 | 5/5 | 0.0407 | 0.0023 | 14 | 13 | 0 | 0.008 | 0.0006 | 0.001 | 6 | 0.578 | 0.538 |
| `0190b2b` | 2026-12-15 | 5/5 | 0.0408 | 0.0025 | 14 | 13 | 0 | 0.008 | 0.0006 | 0.001 | 6 | 0.58 | 0.54 |
| `725d165` | 2026-12-15 | 3/3 | 0.0404 | 0.0025 | 14 | 13 | 0 | 0.008 | 0.0006 | 0.001 | 6 | 0.58 | 0.54 |
| `9d2b77c` | 2026-12-15 | 5/5 | 0.0382 | 0.0025 | 14 | 13 | 0 | 0.01 | 0.0007 | 0.001 | 6 | 0.536 | 0.494 |
| `fe9d8f1` | 2026-12-15 | 5/5 | 0.0381 | 0.0025 | 14 | 13 | 0 | 0.009 | 0.0006 | 0.001 | 6 | 0.535 | 0.494 |
| `50acfac` | 2026-12-15 | 3/3 | 0.0381 | 0.0025 | 14 | 13 | 0 | 0.009 | 0.0006 | 0.001 | 6 | 0.535 | 0.494 |

### `test_ac4_004_seleccion_de_area_ajena_o_desactivada`

| Campo | Valor |
| --- | --- |
| Salud | 49/100 |
| Última ejecución | 50acfac (2026-12-15 00:09:10) |
| Commits ejecutados | 55 |
| Primer commit PASSED | dc057b4 (2026-12-14 22:50:11) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC4-004] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC4: Selección de área para usuarios con múltiples áreas |
| Descripción del criterio | Si un usuario pertenece a múltiples áreas académicas, debe dársele la oportunidad de seleccionar cuál área académica requiere el espacio de grabación. Esta selección debe ser consistente con la disponibilidad-exclusividad de los bloques horarios. |
| Descripción del caso de prueba | Selección de un área ajena o desactivada (impedir que mediante un envío manipulado se asigne la solicitud a un área a la que el usuario no pertenece o que no está activa) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0842 | 0.0562 | 0.0715 | 0.0698 | 0.0715 | Mediana | 0.0843 | 1 |
| Verificación | 0.0055 | 0.0043 | 0.0047 | 0.00482 | 0.0047 | Mediana | 0.0055 | 100 |
| Consultas DB | 44 | 31 | 40 | 37.9 | 40 | Mediana | 44 | 0 |
| Lectura | 40 | 27 | 36 | 33.9 | 36 | Mediana | 40 | 0 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.032 | 0.007 | 0.0215 | 0.0214 | 0.0215 | Mediana | 0.032 | 0 |
| T. DB prom. | 0.0007 | 0.0002 | 0.0006 | 0.000542 | 0.0006 | Mediana | 0.0008 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 27 | 16 | 24 | 21.8 | ≤2 | Absoluta | 27 | 0 |
| Mem. peak | 0.836 | 0.687 | 0.778 | 0.778 | 0.778 | Mediana | 0.881 | 43 |
| Mem. final | 0.79 | 0.643 | 0.732 | 0.734 | 0.732 | Mediana | 0.835 | 44 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Áreas activas `"Comunicación Audiovisual"` y `"Magíster en Educación"` del solicitante.<br>✓ Área desactivada `"Programa de Música"` también asociada al solicitante.<br>✓ Área activa `"Ingeniería Civil"` que no pertenece al solicitante.<br>✓ Solicitante (`multiarea@uach.cl`) con sesión iniciada.<br>✓ Valores manipulados: id del área ajena, id del área desactivada, id inexistente y texto no numérico.<br>=================== | ===================<br>✓ Cerrar sesión y limpiar cookies del cliente HTTP.<br>✓ Eliminar el usuario y las áreas de prueba creados en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Enviar el selector con cada valor manipulado.<br>✓ Realizar `GET` a `/solicitar/`.<br>=================== | ===================<br>✓ Cada envío retorna `200 OK` sin avanzar<br>✓ con el error `"Escoja una opción válida. Esa opción no está entre las disponibles."`.<br>✓ El asistente sigue sin área: `/solicitar/` redirige con `302` a `/solicitar/area/`.<br>✓ No se registra ninguna solicitud con el área ajena ni con la desactivada.<br>=================== |

#### Código del test

_Archivo: `src/solicitudes/tests/test_solicitud_reserva.py` (líneas 1275–1315)_

```python
def test_ac4_004_seleccion_de_area_ajena_o_desactivada(fases):
    """[AC4-004] Selección de un área ajena o desactivada."""
    with fases.setup():
        # Áreas activas `"Comunicación Audiovisual"` y `"Magíster en Educación"` del solicitante.
        area_a = _crear_area("Comunicación Audiovisual")
        area_b = _crear_area("Magíster en Educación")
        # Área desactivada `"Programa de Música"` también asociada al solicitante.
        inactiva = _crear_area("Programa de Música", activa=False)
        # Área activa `"Ingeniería Civil"` que no pertenece al solicitante.
        ajena = _crear_area("Ingeniería Civil")
        # Solicitante (`multiarea@uach.cl`) con sesión iniciada.
        usuario = _crear_usuario("multiarea@uach.cl", areas=[area_a, area_b, inactiva])
        client = _cliente(usuario)
        # Valores manipulados: id del área ajena, id del área desactivada, id inexistente y texto no numérico.
        valores = [ajena.id, inactiva.id, 999999, "abc"]

    try:
        with fases.ejecucion():
            # Enviar el selector con cada valor manipulado.
            respuestas = {str(v): client.post(reverse("solicitar_area"), {"area": v}) for v in valores}
            # Realizar `GET` a `/solicitar/`.
            inicio = client.get(reverse("solicitar"))

        with fases.verificacion():
            for valor, response in respuestas.items():
                # Cada envío retorna `200 OK` sin avanzar
                assert response.status_code == 200, valor
                # con el error `"Escoja una opción válida. Esa opción no está entre las disponibles."`.
                assert "Escoja una opción válida. Esa opción no está entre las disponibles." in _errores(_dom(response)), valor
            # El asistente sigue sin área: `/solicitar/` redirige con `302` a `/solicitar/area/`.
            assert inicio.status_code == 302
            assert inicio["Location"] == "/solicitar/area/"
            # No se registra ninguna solicitud con el área ajena ni con la desactivada.
            assert not Solicitud.objects.filter(area__in=[ajena, inactiva]).exists()
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar el usuario y las áreas de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area_a, area_b, inactiva, ajena])
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-12-14 | 5/5 | 0.0562 | 0.0049 | 36 | 32 | 0 | 0.014 | 0.0004 | 0.001 | 19 | 0.705 | 0.664 |
| `23d383d` | 2026-12-14 | 5/5 | 0.0577 | 0.0048 | 36 | 32 | 0 | 0.025 | 0.0007 | 0.001 | 19 | 0.705 | 0.663 |
| `b7b9a84` | 2026-12-14 | 5/5 | 0.057 | 0.0049 | 36 | 32 | 0 | 0.021 | 0.0006 | 0.001 | 19 | 0.705 | 0.663 |
| `78208b6` | 2026-12-14 | 5/5 | 0.057 | 0.0043 | 31 | 27 | 0 | 0.019 | 0.0006 | 0.001 | 16 | 0.688 | 0.644 |
| `124ae67` | 2026-12-14 | 5/5 | 0.0568 | 0.0043 | 31 | 27 | 0 | 0.016 | 0.0005 | 0.001 | 16 | 0.687 | 0.643 |
| `73fdaab` | 2026-12-14 | 5/5 | 0.0577 | 0.0044 | 31 | 27 | 0 | 0.016 | 0.0005 | 0.001 | 16 | 0.694 | 0.649 |
| `4ce86c7` | 2026-12-14 | 5/5 | 0.0568 | 0.0044 | 31 | 27 | 0 | 0.018 | 0.0006 | 0.001 | 16 | 0.695 | 0.65 |
| `c199a04` | 2026-12-14 | 3/3 | 0.0568 | 0.0044 | 31 | 27 | 0 | 0.018 | 0.0006 | 0.001 | 16 | 0.694 | 0.649 |
| `9e699cd` | 2026-12-14 | 3/3 | 0.0568 | 0.0044 | 31 | 27 | 0 | 0.018 | 0.0006 | 0.001 | 16 | 0.694 | 0.649 |
| `09db5d1` | 2026-12-14 | 5/5 | 0.0574 | 0.0047 | 31 | 27 | 0 | 0.01 | 0.0003 | 0.001 | 16 | 0.715 | 0.671 |
| `528b490` | 2026-12-14 | 3/3 | 0.0574 | 0.0047 | 31 | 27 | 0 | 0.01 | 0.0003 | 0.001 | 16 | 0.714 | 0.671 |
| `45106e9` | 2026-12-14 | 3/3 | 0.0574 | 0.0047 | 31 | 27 | 0 | 0.01 | 0.0003 | 0.001 | 16 | 0.715 | 0.671 |
| `27d62e3` | 2026-12-14 | 3/3 | 0.0574 | 0.0047 | 31 | 27 | 0 | 0.007 | 0.0002 | 0.001 | 16 | 0.715 | 0.672 |
| `f8fdf0a` | 2026-12-14 | 3/3 | 0.0567 | 0.0046 | 31 | 27 | 0 | 0.007 | 0.0002 | 0.001 | 16 | 0.715 | 0.672 |
| `5f0ab22` | 2026-12-14 | 3/3 | 0.0567 | 0.0046 | 31 | 27 | 0 | 0.007 | 0.0002 | 0.001 | 16 | 0.715 | 0.672 |
| `5980ffd` | 2026-12-14 | 3/3 | 0.0567 | 0.0046 | 31 | 27 | 0 | 0.007 | 0.0002 | 0.001 | 16 | 0.715 | 0.672 |
| `94b675a` | 2026-12-14 | 5/5 | 0.058 | 0.0047 | 31 | 27 | 0 | 0.022 | 0.0007 | 0.001 | 16 | 0.715 | 0.671 |
| `2865189` | 2026-12-14 | 5/5 | 0.072 | 0.0047 | 40 | 36 | 0 | 0.03 | 0.0008 | 0.001 | 24 | 0.777 | 0.732 |
| `0036d3b` | 2026-12-14 | 5/5 | 0.0713 | 0.0047 | 40 | 36 | 0 | 0.025 | 0.0006 | 0.001 | 24 | 0.779 | 0.734 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.0717 | 0.0047 | 40 | 36 | 0 | 0.025 | 0.0006 | 0.001 | 24 | 0.779 | 0.733 |
| `da01bef` | 2026-12-14 | 5/5 | 0.0813 | 0.0047 | 44 | 40 | 0 | 0.03 | 0.0007 | 0.001 | 27 | 0.836 | 0.79 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0812 | 0.0047 | 44 | 40 | 0 | 0.031 | 0.0007 | 0.001 | 27 | 0.839 | 0.793 |
| `48375c8` | 2026-12-14 | 3/3 | 0.0812 | 0.0047 | 44 | 40 | 0 | 0.031 | 0.0007 | 0.001 | 27 | 0.838 | 0.792 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0812 | 0.0046 | 44 | 40 | 0 | 0.031 | 0.0007 | 0.001 | 27 | 0.839 | 0.792 |
| `b706282` | 2026-12-14 | 5/5 | 0.0825 | 0.0047 | 44 | 40 | 0 | 0.026 | 0.0006 | 0.001 | 27 | 0.837 | 0.79 |
| `e61af05` | 2026-12-14 | 5/5 | 0.083 | 0.0051 | 44 | 40 | 0 | 0.026 | 0.0006 | 0.001 | 27 | 0.87 | 0.824 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0816 | 0.005 | 44 | 40 | 0 | 0.028 | 0.0006 | 0.001 | 27 | 0.87 | 0.825 |
| `be6edc7` | 2026-12-14 | 5/5 | 0.0838 | 0.0052 | 44 | 40 | 0 | 0.028 | 0.0006 | 0.001 | 27 | 0.875 | 0.83 |
| `561bba1` | 2026-12-14 | 5/5 | 0.0843 | 0.0051 | 44 | 40 | 0 | 0.031 | 0.0007 | 0.001 | 27 | 0.877 | 0.832 |
| `d7a12ff` | 2026-12-15 | 5/5 | 0.0835 | 0.0051 | 44 | 40 | 0 | 0.02 | 0.0005 | 0.001 | 27 | 0.876 | 0.831 |
| `72ac1e6` | 2026-12-15 | 5/5 | 0.0835 | 0.0051 | 44 | 40 | 0 | 0.03 | 0.0007 | 0.001 | 27 | 0.876 | 0.829 |
| `0190b2b` | 2026-12-15 | 5/5 | 0.0836 | 0.0054 | 44 | 40 | 0 | 0.019 | 0.0004 | 0.001 | 27 | 0.879 | 0.833 |
| `725d165` | 2026-12-15 | 3/3 | 0.0836 | 0.0054 | 44 | 40 | 0 | 0.019 | 0.0004 | 0.001 | 27 | 0.881 | 0.835 |
| `9d2b77c` | 2026-12-15 | 5/5 | 0.0843 | 0.0055 | 44 | 40 | 0 | 0.031 | 0.0007 | 0.001 | 27 | 0.837 | 0.791 |
| `fe9d8f1` | 2026-12-15 | 5/5 | 0.0842 | 0.0055 | 44 | 40 | 0 | 0.032 | 0.0007 | 0.001 | 27 | 0.837 | 0.79 |
| `50acfac` | 2026-12-15 | 3/3 | 0.0842 | 0.0055 | 44 | 40 | 0 | 0.032 | 0.0007 | 0.001 | 27 | 0.836 | 0.79 |

### `test_ac4_005_cambio_de_area_durante_el_flujo`

| Campo | Valor |
| --- | --- |
| Salud | 80/100 |
| Última ejecución | 50acfac (2026-12-15 00:09:10) |
| Commits ejecutados | 55 |
| Primer commit PASSED | 8d11c4c (2026-12-14 23:20:41) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC4-005] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC4: Selección de área para usuarios con múltiples áreas |
| Descripción del criterio | Si un usuario pertenece a múltiples áreas académicas, debe dársele la oportunidad de seleccionar cuál área académica requiere el espacio de grabación. Esta selección debe ser consistente con la disponibilidad-exclusividad de los bloques horarios. |
| Descripción del caso de prueba | Cambio de área durante el flujo (garantizar que al cambiar de área se descartan el día y los bloques elegidos para la anterior, para que el horario siempre corresponda al área vigente) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0741 | 0.0647 | 0.072 | 0.0718 | 0.072 | Mediana | 0.0746 | 100 |
| Verificación | 0.0047 | 0.0043 | 0.0045 | 0.00452 | 0.0045 | Mediana | 0.0048 | 100 |
| Consultas DB | 40 | 36 | 39 | 39.2 | 39 | Mediana | 40 | 0 |
| Lectura | 36 | 32 | 35 | 35.2 | 35 | Mediana | 36 | 0 |
| Escritura | 1 | 1 | 1 | 1 | 1 | Mediana | 1 | 100 |
| T. DB total | 0.023 | 0.003 | 0.022 | 0.0189 | 0.022 | Mediana | 0.025 | 100 |
| T. DB prom. | 0.0006 | 0.0001 | 0.0006 | 0.000488 | 0.0006 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 18 | 17 | 18 | 17.9 | ≤2 | Absoluta | 18 | 0 |
| Mem. peak | 0.776 | 0.731 | 0.782 | 0.792 | 0.769 | Mín. especial | 0.827 | 100 |
| Mem. final | 0.712 | 0.668 | 0.719 | 0.73 | 0.706 | Mín. especial | 0.763 | 100 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Áreas activas `"Comunicación Audiovisual"` y `"Magíster en Educación"`.<br>✓ Solicitante con ambas áreas (`multiarea@uach.cl`), con sesión iniciada,<br>✓ que eligió `"Comunicación Audiovisual"` y envió el paso 1 con el bloque de las 08:10 de la fecha pedible.<br>=================== | ===================<br>✓ Cerrar sesión y limpiar cookies del cliente HTTP.<br>✓ Eliminar el usuario y las áreas de prueba creados en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Realizar `GET` a `/solicitar/area/?cambiar=1`.<br>✓ Enviar el selector a `/solicitar/area/?cambiar=1` con `"Magíster en Educación"`.<br>✓ Realizar `GET` a `/solicitar/?paso=2` y a `/solicitar/`.<br>=================== | ===================<br>✓ El selector de cambio responde `200 OK` con el título `"Selecciona el área académica"`.<br>✓ El cambio redirige con `302` a `/solicitar/`.<br>✓ El horario elegido se descartó: `/solicitar/?paso=2` redirige con `302` a `/solicitar/?paso=1`.<br>✓ El paso 1 no trae ninguna fecha elegida (`input#input-fecha-seleccionada` vacío) ni bloques marcados.<br>=================== |

#### Código del test

_Archivo: `src/solicitudes/tests/test_solicitud_reserva.py` (líneas 1318–1362)_

```python
def test_ac4_005_cambio_de_area_durante_el_flujo(fases):
    """[AC4-005] Cambio de área durante el flujo."""
    with fases.setup():
        # Áreas activas `"Comunicación Audiovisual"` y `"Magíster en Educación"`.
        area_a = _crear_area("Comunicación Audiovisual")
        area_b = _crear_area("Magíster en Educación")
        # Solicitante con ambas áreas (`multiarea@uach.cl`), con sesión iniciada,
        usuario = _crear_usuario("multiarea@uach.cl", areas=[area_a, area_b])
        client = _cliente(usuario)
        # que eligió `"Comunicación Audiovisual"` y envió el paso 1 con el bloque de las 08:10 de la fecha pedible.
        fecha = _fecha_base()
        _elegir_area(client, area_a)
        _post_horario(client, fecha, [_bloque(fecha, "08:10")])

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/solicitar/area/?cambiar=1`.
            selector = client.get(_url("solicitar_area", cambiar=1))
            # Enviar el selector a `/solicitar/area/?cambiar=1` con `"Magíster en Educación"`.
            cambio = client.post(_url("solicitar_area", cambiar=1), {"area": area_b.id})
            # Realizar `GET` a `/solicitar/?paso=2` y a `/solicitar/`.
            paso2 = client.get(_url("solicitar", paso=2))
            paso1 = client.get(reverse("solicitar"))

        with fases.verificacion():
            # El selector de cambio responde `200 OK` con el título `"Selecciona el área académica"`.
            assert selector.status_code == 200
            assert _titulo(_dom(selector)) == "Selecciona el área académica"
            # El cambio redirige con `302` a `/solicitar/`.
            assert cambio.status_code == 302
            assert cambio["Location"] == "/solicitar/"
            # El horario elegido se descartó: `/solicitar/?paso=2` redirige con `302` a `/solicitar/?paso=1`.
            assert paso2.status_code == 302
            assert paso2["Location"] == "/solicitar/?paso=1"
            # El paso 1 no trae ninguna fecha elegida (`input#input-fecha-seleccionada` vacío) ni bloques marcados.
            raiz = _dom(paso1)
            assert raiz.primero("input", id="input-fecha-seleccionada").attrs.get("value") == ""
            assert not [c for c in raiz.buscar("input", name="bloques") if "checked" in c.attrs]
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar el usuario y las áreas de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area_a, area_b])
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.0647 | 0.0043 | 36 | 32 | 1 | 0.003 | 0.0001 | 0.001 | 17 | 0.731 | 0.668 |
| `da01bef` | 2026-12-14 | 5/5 | 0.0703 | 0.0043 | 38 | 34 | 1 | 0.022 | 0.0006 | 0.001 | 18 | 0.772 | 0.71 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0707 | 0.0043 | 39 | 35 | 1 | 0.023 | 0.0006 | 0.001 | 18 | 0.781 | 0.719 |
| `48375c8` | 2026-12-14 | 3/3 | 0.0707 | 0.0043 | 39 | 35 | 1 | 0.023 | 0.0006 | 0.001 | 18 | 0.782 | 0.719 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0707 | 0.0043 | 39 | 35 | 1 | 0.023 | 0.0006 | 0.001 | 18 | 0.781 | 0.719 |
| `b706282` | 2026-12-14 | 5/5 | 0.0703 | 0.0043 | 39 | 35 | 1 | 0.007 | 0.0002 | 0.001 | 18 | 0.778 | 0.716 |
| `e61af05` | 2026-12-14 | 5/5 | 0.071 | 0.0045 | 39 | 35 | 1 | 0.01 | 0.0003 | 0.001 | 18 | 0.802 | 0.74 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.072 | 0.0045 | 39 | 35 | 1 | 0.022 | 0.0006 | 0.001 | 18 | 0.807 | 0.745 |
| `be6edc7` | 2026-12-14 | 5/5 | 0.0729 | 0.0046 | 39 | 35 | 1 | 0.025 | 0.0006 | 0.001 | 18 | 0.808 | 0.746 |
| `561bba1` | 2026-12-14 | 5/5 | 0.072 | 0.0045 | 39 | 35 | 1 | 0.007 | 0.0002 | 0.001 | 18 | 0.815 | 0.752 |
| `d7a12ff` | 2026-12-15 | 5/5 | 0.0729 | 0.0046 | 40 | 36 | 1 | 0.021 | 0.0005 | 0.001 | 18 | 0.822 | 0.759 |
| `72ac1e6` | 2026-12-15 | 5/5 | 0.0723 | 0.0046 | 40 | 36 | 1 | 0.022 | 0.0005 | 0.001 | 18 | 0.821 | 0.758 |
| `0190b2b` | 2026-12-15 | 5/5 | 0.0736 | 0.0047 | 40 | 36 | 1 | 0.023 | 0.0006 | 0.001 | 18 | 0.827 | 0.763 |
| `725d165` | 2026-12-15 | 3/3 | 0.0736 | 0.0047 | 40 | 36 | 1 | 0.023 | 0.0006 | 0.001 | 18 | 0.824 | 0.76 |
| `9d2b77c` | 2026-12-15 | 5/5 | 0.0746 | 0.0048 | 40 | 36 | 1 | 0.021 | 0.0005 | 0.001 | 18 | 0.769 | 0.706 |
| `fe9d8f1` | 2026-12-15 | 5/5 | 0.0741 | 0.0048 | 40 | 36 | 1 | 0.023 | 0.0006 | 0.001 | 18 | 0.775 | 0.712 |
| `50acfac` | 2026-12-15 | 3/3 | 0.0741 | 0.0047 | 40 | 36 | 1 | 0.023 | 0.0006 | 0.001 | 18 | 0.776 | 0.712 |

### `test_ac4_006_sin_selector_para_usuarios_de_una_sola_area`

| Campo | Valor |
| --- | --- |
| Salud | 79/100 |
| Última ejecución | 50acfac (2026-12-15 00:09:10) |
| Commits ejecutados | 55 |
| Primer commit PASSED | 8d11c4c (2026-12-14 23:20:41) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC4-006] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC4: Selección de área para usuarios con múltiples áreas |
| Descripción del criterio | Si un usuario pertenece a múltiples áreas académicas, debe dársele la oportunidad de seleccionar cuál área académica requiere el espacio de grabación. Esta selección debe ser consistente con la disponibilidad-exclusividad de los bloques horarios. |
| Descripción del caso de prueba | Ausencia del selector para usuarios con una sola área (verificar que quien tiene una única área no ve el paso de selección ni la opción de cambiar área, ni puede forzarlos) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.103 | 0.0885 | 0.0972 | 0.0988 | 0.0972 | Mediana | 0.104 | 100 |
| Verificación | 0.0088 | 0.0082 | 0.0086 | 0.00852 | 0.0086 | Mediana | 0.0088 | 100 |
| Consultas DB | 58 | 50 | 53 | 54.8 | 53 | Mediana | 58 | 0 |
| Lectura | 52 | 44 | 47 | 48.8 | 47 | Mediana | 52 | 0 |
| Escritura | 2 | 2 | 2 | 2 | 2 | Mediana | 2 | 100 |
| T. DB total | 0.024 | 0.01 | 0.024 | 0.0233 | 0.024 | Mediana | 0.033 | 100 |
| T. DB prom. | 0.0004 | 0.0002 | 0.0004 | 0.000429 | 0.0004 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 27 | 25 | 26 | 26.4 | ≤2 | Absoluta | 27 | 0 |
| Mem. peak | 1.15 | 1.11 | 1.16 | 1.17 | 1.14 | Mín. especial | 1.19 | 87 |
| Mem. final | 1.06 | 1 | 1.06 | 1.07 | 1.06 | Mediana | 1.11 | 100 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.<br>✓ Área activa `"Ingeniería Civil"` que no pertenece al solicitante.<br>✓ Fecha pedible y su bloque de las 08:10.<br>=================== | ===================<br>✓ Cerrar sesión y limpiar cookies del cliente HTTP.<br>✓ Eliminar el usuario y las áreas de prueba creados en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Realizar `GET` a `/solicitar/area/` y a `/solicitar/area/?cambiar=1`.<br>✓ Realizar `GET` a `/solicitar/?cambiar=1`.<br>✓ Enviar el selector con el área ajena `"Ingeniería Civil"`.<br>✓ Enviar el paso 1 válido y leer el paso 2.<br>=================== | ===================<br>✓ Los `GET` al selector redirigen con `302` a `/solicitar/`.<br>✓ `/solicitar/?cambiar=1` muestra el paso 1 (`200 OK`) sin el enlace `"Cambiar área"`.<br>✓ El envío forzado del selector redirige con `302` a `/solicitar/` sin aplicar el área ajena.<br>✓ El paso 2 sigue mostrando `"Área académica"` = `"Comunicación Audiovisual"`.<br>=================== |

#### Código del test

_Archivo: `src/solicitudes/tests/test_solicitud_reserva.py` (líneas 1365–1411)_

```python
def test_ac4_006_sin_selector_para_usuarios_de_una_sola_area(fases):
    """[AC4-006] Ausencia del selector para usuarios con una sola área."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        # Área activa `"Ingeniería Civil"` que no pertenece al solicitante.
        ajena = _crear_area("Ingeniería Civil")
        # Fecha pedible y su bloque de las 08:10.
        fecha = _fecha_base()
        bloque = _bloque(fecha, "08:10")

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/solicitar/area/` y a `/solicitar/area/?cambiar=1`.
            selector = client.get(reverse("solicitar_area"))
            selector_cambio = client.get(_url("solicitar_area", cambiar=1))
            # Realizar `GET` a `/solicitar/?cambiar=1`.
            cambiar = client.get(_url("solicitar", cambiar=1))
            # Enviar el selector con el área ajena `"Ingeniería Civil"`.
            forzado = client.post(reverse("solicitar_area"), {"area": ajena.id})
            # Enviar el paso 1 válido y leer el paso 2.
            _post_horario(client, fecha, [bloque])
            paso2 = client.get(_url("solicitar", paso=2))

        with fases.verificacion():
            # Los `GET` al selector redirigen con `302` a `/solicitar/`.
            for response in (selector, selector_cambio):
                assert response.status_code == 302
                assert response["Location"] == "/solicitar/"
            # `/solicitar/?cambiar=1` muestra el paso 1 (`200 OK`) sin el enlace `"Cambiar área"`.
            assert cambiar.status_code == 200
            assert _titulo(_dom(cambiar)) == "Paso 1: Selecciona fecha y horario"
            assert _dom(cambiar).primero("a", href="/solicitar/area/?cambiar=1") is None
            # El envío forzado del selector redirige con `302` a `/solicitar/` sin aplicar el área ajena.
            assert forzado.status_code == 302
            assert forzado["Location"] == "/solicitar/"
            # El paso 2 sigue mostrando `"Área académica"` = `"Comunicación Audiovisual"`.
            assert _ficha(_dom(paso2)).get("Área académica") == "Comunicación Audiovisual"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar el usuario y las áreas de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area, ajena])
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.0885 | 0.0082 | 50 | 44 | 2 | 0.024 | 0.0005 | 0.001 | 25 | 1.11 | 1 |
| `da01bef` | 2026-12-14 | 5/5 | 0.0957 | 0.0083 | 52 | 46 | 2 | 0.03 | 0.0006 | 0.001 | 26 | 1.15 | 1.05 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0966 | 0.0082 | 53 | 47 | 2 | 0.023 | 0.0004 | 0.001 | 26 | 1.16 | 1.05 |
| `48375c8` | 2026-12-14 | 3/3 | 0.0966 | 0.0082 | 53 | 47 | 2 | 0.023 | 0.0004 | 0.001 | 26 | 1.16 | 1.05 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0966 | 0.0082 | 53 | 47 | 2 | 0.023 | 0.0004 | 0.001 | 26 | 1.16 | 1.05 |
| `b706282` | 2026-12-14 | 5/5 | 0.0951 | 0.0082 | 53 | 47 | 2 | 0.023 | 0.0004 | 0.001 | 26 | 1.16 | 1.05 |
| `e61af05` | 2026-12-14 | 5/5 | 0.0972 | 0.0085 | 53 | 47 | 2 | 0.025 | 0.0005 | 0.001 | 26 | 1.18 | 1.08 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0972 | 0.0086 | 53 | 47 | 2 | 0.018 | 0.0003 | 0.001 | 26 | 1.18 | 1.08 |
| `be6edc7` | 2026-12-14 | 5/5 | 0.0968 | 0.0087 | 53 | 47 | 2 | 0.026 | 0.0005 | 0.001 | 26 | 1.18 | 1.08 |
| `561bba1` | 2026-12-14 | 5/5 | 0.0966 | 0.0087 | 53 | 47 | 2 | 0.021 | 0.0004 | 0.001 | 26 | 1.19 | 1.09 |
| `d7a12ff` | 2026-12-15 | 5/5 | 0.104 | 0.0086 | 58 | 52 | 2 | 0.032 | 0.0006 | 0.001 | 27 | 1.19 | 1.1 |
| `72ac1e6` | 2026-12-15 | 5/5 | 0.103 | 0.0086 | 58 | 52 | 2 | 0.027 | 0.0005 | 0.001 | 27 | 1.19 | 1.1 |
| `0190b2b` | 2026-12-15 | 5/5 | 0.103 | 0.0088 | 58 | 52 | 2 | 0.01 | 0.0002 | 0.001 | 27 | 1.19 | 1.11 |
| `725d165` | 2026-12-15 | 3/3 | 0.102 | 0.0088 | 58 | 52 | 2 | 0.01 | 0.0002 | 0.001 | 27 | 1.19 | 1.11 |
| `9d2b77c` | 2026-12-15 | 5/5 | 0.104 | 0.0087 | 58 | 52 | 2 | 0.033 | 0.0006 | 0.001 | 27 | 1.14 | 1.06 |
| `fe9d8f1` | 2026-12-15 | 5/5 | 0.103 | 0.0088 | 58 | 52 | 2 | 0.024 | 0.0004 | 0.001 | 27 | 1.15 | 1.06 |
| `50acfac` | 2026-12-15 | 3/3 | 0.103 | 0.0088 | 58 | 52 | 2 | 0.024 | 0.0004 | 0.001 | 27 | 1.15 | 1.06 |

### `test_ac4_008_informacion_de_la_unidad_acotada_al_area`

| Campo | Valor |
| --- | --- |
| Salud | 81/100 |
| Última ejecución | 50acfac (2026-12-15 00:09:10) |
| Commits ejecutados | 55 |
| Primer commit PASSED | d7a12ff (2026-12-15 00:02:13) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC4-008] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC4: Selección de área para usuarios con múltiples áreas |
| Descripción del criterio | Si un usuario pertenece a múltiples áreas académicas, debe dársele la oportunidad de seleccionar cuál área académica requiere el espacio de grabación. Esta selección debe ser consistente con la disponibilidad-exclusividad de los bloques horarios. |
| Descripción del caso de prueba | Información de la unidad acotada al área elegida (comprobar que los compañeros que piden el mismo bloque se informan solo para el área seleccionada, sin exponer los de otras áreas) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0544 | 0.0544 | 0.0577 | 0.0565 | 0.0577 | Mediana | 0.0577 | 100 |
| Verificación | 0.0008 | 0.0008 | 0.0008 | 0.000814 | 0.0008 | Mediana | 0.0009 | 100 |
| Consultas DB | 33 | 33 | 33 | 33 | 33 | Mediana | 33 | 100 |
| Lectura | 30 | 30 | 30 | 30 | 30 | Mediana | 30 | 100 |
| Escritura | 1 | 1 | 1 | 1 | 1 | Mediana | 1 | 100 |
| T. DB total | 0.012 | 0.012 | 0.014 | 0.0154 | 0.014 | Mediana | 0.02 | 100 |
| T. DB prom. | 0.0004 | 0.0004 | 0.0004 | 0.000486 | 0.0004 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 14 | 14 | 14 | 14 | ≤2 | Absoluta | 14 | 0 |
| Mem. peak | 0.735 | 0.728 | 0.734 | 0.733 | 0.728 | Mín. especial | 0.735 | 0 |
| Mem. final | 0.556 | 0.551 | 0.555 | 0.554 | 0.551 | Mín. especial | 0.556 | 10 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Áreas activas `"Comunicación Audiovisual"` y `"Magíster en Educación"`.<br>✓ Colega `"Ximena Araya"` con solicitud pendiente del bloque de las 08:10 para `"Comunicación Audiovisual"`.<br>✓ Colega `"Yolanda Bravo"` con solicitud pendiente del mismo bloque para `"Magíster en Educación"`.<br>✓ Solicitante con ambas áreas (`multiarea@uach.cl`), con sesión iniciada, que eligió `"Comunicación Audiovisual"`.<br>=================== | ===================<br>✓ Cerrar sesión y limpiar cookies del cliente HTTP.<br>✓ Eliminar las solicitudes, los usuarios y las áreas de prueba creados en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Realizar `GET` a `/solicitar/bloques/?fecha=<fecha>&paso=1` con `"Comunicación Audiovisual"`.<br>✓ Cambiar a `"Magíster en Educación"` y repetir la consulta.<br>✓ Consultar los bloques fuera del asistente (`/solicitar/bloques/?fecha=<fecha>`).<br>=================== | ===================<br>✓ Con `"Comunicación Audiovisual"`, el aviso dice `"De Comunicación Audiovisual, también solicitan el bloque:"`<br>✓ y nombra solo a `"Ximena Araya"`.<br>✓ Con `"Magíster en Educación"`, el aviso dice `"De Magíster en Educación, también solicitan el bloque:"`<br>✓ y nombra solo a `"Yolanda Bravo"`.<br>✓ Fuera del asistente no se nombra a nadie.<br>=================== |

#### Código del test

_Archivo: `src/solicitudes/tests/test_solicitud_reserva.py` (líneas 1441–1493)_

```python
def test_ac4_008_informacion_de_la_unidad_acotada_al_area(fases):
    """[AC4-008] Información de la unidad acotada al área elegida."""
    with fases.setup():
        # Áreas activas `"Comunicación Audiovisual"` y `"Magíster en Educación"`.
        area_a = _crear_area("Comunicación Audiovisual")
        area_b = _crear_area("Magíster en Educación")
        fecha = _fecha_base()
        bloque = _bloque(fecha, "08:10")
        # Colega `"Ximena Araya"` con solicitud pendiente del bloque de las 08:10 para `"Comunicación Audiovisual"`.
        ximena = _crear_usuario("ximena@uach.cl", areas=[area_a], nombre="Ximena", apellido="Araya")
        _solicitud_directa(ximena, area_a, fecha, [bloque])
        # Colega `"Yolanda Bravo"` con solicitud pendiente del mismo bloque para `"Magíster en Educación"`.
        yolanda = _crear_usuario("yolanda@uach.cl", areas=[area_b], nombre="Yolanda", apellido="Bravo")
        _solicitud_directa(yolanda, area_b, fecha, [bloque])
        # Solicitante con ambas áreas (`multiarea@uach.cl`), con sesión iniciada, que eligió `"Comunicación Audiovisual"`.
        usuario = _crear_usuario("multiarea@uach.cl", areas=[area_a, area_b])
        client = _cliente(usuario)
        _elegir_area(client, area_a)

    try:
        with fases.ejecucion():
            consulta = _url("bloques_dia", fecha=fecha.isoformat(), paso=1)
            # Realizar `GET` a `/solicitar/bloques/?fecha=<fecha>&paso=1` con `"Comunicación Audiovisual"`.
            con_a = _dom(client.get(consulta))
            # Cambiar a `"Magíster en Educación"` y repetir la consulta.
            client.post(_url("solicitar_area", cambiar=1), {"area": area_b.id})
            con_b = _dom(client.get(consulta))
            # Consultar los bloques fuera del asistente (`/solicitar/bloques/?fecha=<fecha>`).
            publico = _dom(client.get(_url("bloques_dia", fecha=fecha.isoformat())))

        with fases.verificacion():
            # Con `"Comunicación Audiovisual"`, el aviso dice `"De Comunicación Audiovisual, también solicitan el bloque:"`
            aviso_a = con_a.primero("div", id=f"unidad-{bloque.id}")
            assert aviso_a is not None
            assert aviso_a.primero("p").texto == "De Comunicación Audiovisual, también solicitan el bloque:"
            # y nombra solo a `"Ximena Araya"`.
            assert [li.texto for li in aviso_a.buscar("li")] == ["Ximena Araya"]
            # Con `"Magíster en Educación"`, el aviso dice `"De Magíster en Educación, también solicitan el bloque:"`
            aviso_b = con_b.primero("div", id=f"unidad-{bloque.id}")
            assert aviso_b is not None
            assert aviso_b.primero("p").texto == "De Magíster en Educación, también solicitan el bloque:"
            # y nombra solo a `"Yolanda Bravo"`.
            assert [li.texto for li in aviso_b.buscar("li")] == ["Yolanda Bravo"]
            # Fuera del asistente no se nombra a nadie.
            assert publico.primero("div", id=f"unidad-{bloque.id}") is None
            assert "Ximena Araya" not in publico.texto and "Yolanda Bravo" not in publico.texto
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar las solicitudes, los usuarios y las áreas de prueba creados en base de datos.
            _eliminar(usuarios=[usuario, ximena, yolanda], areas=[area_a, area_b])
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-12-14 | 0/5 | 0.0516 | 0.0003 | 31 | 28 | 1 | 0.014 | 0.0005 | 0.001 | 14 | 0.665 | 0.426 |
| `da01bef` | 2026-12-14 | 0/5 | 0.0512 | 0.0003 | 31 | 28 | 1 | 0.008 | 0.0003 | 0.001 | 14 | 0.666 | 0.426 |
| `29a9106` | 2026-12-14 | 0/5 | 0.052 | 0.0003 | 31 | 28 | 1 | 0.018 | 0.0006 | 0.001 | 14 | 0.666 | 0.426 |
| `48375c8` | 2026-12-14 | 0/5 | 0.0519 | 0.0003 | 31 | 28 | 1 | 0.013 | 0.0004 | 0.001 | 14 | 0.667 | 0.426 |
| `b906a21` | 2026-12-14 | 0/2 | 0.0532 | 0.0004 | 31 | 28 | 1 | 0.02 | 0.0006 | 0.001 | 14 | 0.666 | 0.427 |
| `b706282` | 2026-12-14 | 0/5 | 0.0513 | 0.0003 | 31 | 28 | 1 | 0.011 | 0.0004 | 0.001 | 14 | 0.666 | 0.425 |
| `e61af05` | 2026-12-14 | 0/5 | 0.0506 | 0.0003 | 31 | 28 | 1 | 0.016 | 0.0005 | 0.001 | 14 | 0.666 | 0.427 |
| `2aa7fc9` | 2026-12-14 | 0/5 | 0.0504 | 0.0003 | 31 | 28 | 1 | 0.012 | 0.0004 | 0.001 | 14 | 0.664 | 0.426 |
| `be6edc7` | 2026-12-14 | 0/5 | 0.0516 | 0.0003 | 31 | 28 | 1 | 0.012 | 0.0004 | 0.001 | 14 | 0.664 | 0.426 |
| `561bba1` | 2026-12-14 | 0/5 | 0.0526 | 0.0003 | 31 | 28 | 1 | 0.016 | 0.0005 | 0.001 | 14 | 0.671 | 0.432 |
| `d7a12ff` | 2026-12-15 | 5/5 | 0.0577 | 0.0009 | 33 | 30 | 1 | 0.014 | 0.0004 | 0.001 | 14 | 0.735 | 0.556 |
| `72ac1e6` | 2026-12-15 | 5/5 | 0.0577 | 0.0008 | 33 | 30 | 1 | 0.012 | 0.0004 | 0.001 | 14 | 0.733 | 0.554 |
| `0190b2b` | 2026-12-15 | 5/5 | 0.0577 | 0.0008 | 33 | 30 | 1 | 0.02 | 0.0006 | 0.001 | 14 | 0.734 | 0.555 |
| `725d165` | 2026-12-15 | 3/3 | 0.0577 | 0.0008 | 33 | 30 | 1 | 0.019 | 0.0006 | 0.001 | 14 | 0.731 | 0.552 |
| `9d2b77c` | 2026-12-15 | 5/5 | 0.056 | 0.0008 | 33 | 30 | 1 | 0.019 | 0.0006 | 0.001 | 14 | 0.728 | 0.551 |
| `fe9d8f1` | 2026-12-15 | 5/5 | 0.0544 | 0.0008 | 33 | 30 | 1 | 0.012 | 0.0004 | 0.001 | 14 | 0.735 | 0.556 |
| `50acfac` | 2026-12-15 | 3/3 | 0.0544 | 0.0008 | 33 | 30 | 1 | 0.012 | 0.0004 | 0.001 | 14 | 0.735 | 0.556 |

### `test_ac5_001_registro_con_estado_pendiente`

| Campo | Valor |
| --- | --- |
| Salud | 52/100 |
| Última ejecución | 50acfac (2026-12-15 00:09:10) |
| Commits ejecutados | 55 |
| Primer commit PASSED | 8d11c4c (2026-12-14 23:20:41) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC5-001] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC5: Registro con estado de validación pendiente |
| Descripción del criterio | Una vez enviada la solicitud, debe quedar registrada en sistema con estado de validación pendiente. |
| Descripción del caso de prueba | Registro de la solicitud con estado de validación pendiente (confirmar que la solicitud enviada queda guardada como pendiente de validación, sin confirmación habilitada y sin datos de resolución) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0337 | 0.0235 | 0.0241 | 0.028 | 0.0241 | Mediana | 0.0342 | 100 |
| Verificación | 0.0011 | 0.0011 | 0.0012 | 0.00115 | 0.0012 | Mediana | 0.0012 | 100 |
| Consultas DB | 36 | 28 | 28 | 31.3 | 28 | Mediana | 36 | 0 |
| Lectura | 29 | 21 | 21 | 24.3 | 21 | Mediana | 29 | 0 |
| Escritura | 3 | 3 | 3 | 3 | 3 | Mediana | 3 | 100 |
| T. DB total | 0.017 | 0.004 | 0.01 | 0.012 | 0.01 | Mediana | 0.017 | 0 |
| T. DB prom. | 0.0005 | 0.0001 | 0.0004 | 0.000388 | 0.0004 | Mediana | 0.0005 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 10 | 5 | 5 | 7.06 | ≤2 | Absoluta | 10 | 0 |
| Mem. peak | 0.397 | 0.384 | 0.386 | 0.39 | 0.386 | Mediana | 0.398 | 8 |
| Mem. final | 0.074 | 0.064 | 0.066 | 0.0691 | 0.064 | Mín. especial | 0.075 | 9 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.<br>✓ Asistente en el paso 3 con el bloque de las 08:10 de la fecha pedible.<br>=================== | ===================<br>✓ Cerrar sesión y limpiar cookies del cliente HTTP.<br>✓ Eliminar la solicitud, el usuario y el área de prueba creados en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Enviar el paso 3 con `acepta_terminos=1`.<br>=================== | ===================<br>✓ El envío redirige con `302` a la confirmación.<br>✓ Se registra exactamente una solicitud del usuario<br>✓ con estado de validación `PENDIENTE`<br>✓ y estado de confirmación `NO_HABILITADA`.<br>✓ No tiene datos de resolución: sin validador, sin fecha, sin motivo y sin asignación.<br>=================== |

#### Código del test

_Archivo: `src/solicitudes/tests/test_solicitud_reserva.py` (líneas 1500–1536)_

```python
def test_ac5_001_registro_con_estado_pendiente(fases):
    """[AC5-001] Registro de la solicitud con estado de validación pendiente."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        # Asistente en el paso 3 con el bloque de las 08:10 de la fecha pedible.
        fecha = _fecha_base()
        _preparar_confirmacion(client, fecha, [_bloque(fecha, "08:10")])

    try:
        with fases.ejecucion():
            # Enviar el paso 3 con `acepta_terminos=1`.
            response = _post_confirmacion(client)

        with fases.verificacion():
            # El envío redirige con `302` a la confirmación.
            assert response.status_code == 302
            # Se registra exactamente una solicitud del usuario
            solicitud = Solicitud.objects.get(solicitante=usuario)
            # con estado de validación `PENDIENTE`
            assert solicitud.estado_validacion == Solicitud.EstadoValidacion.PENDIENTE
            # y estado de confirmación `NO_HABILITADA`.
            assert solicitud.estado_confirmacion == Solicitud.EstadoConfirmacion.NO_HABILITADA
            # No tiene datos de resolución: sin validador, sin fecha, sin motivo y sin asignación.
            assert solicitud.resuelta_por is None
            assert solicitud.resuelta_en is None
            assert solicitud.motivo_resolucion == ""
            assert solicitud.asignada_a is None
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar la solicitud, el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.024 | 0.0012 | 28 | 21 | 3 | 0.008 | 0.0003 | 0.001 | 5 | 0.385 | 0.066 |
| `da01bef` | 2026-12-14 | 5/5 | 0.0239 | 0.0012 | 28 | 21 | 3 | 0.004 | 0.0001 | 0.001 | 5 | 0.385 | 0.066 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0241 | 0.0012 | 28 | 21 | 3 | 0.01 | 0.0004 | 0.001 | 5 | 0.384 | 0.064 |
| `48375c8` | 2026-12-14 | 3/3 | 0.0241 | 0.0012 | 28 | 21 | 3 | 0.01 | 0.0004 | 0.001 | 5 | 0.385 | 0.065 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0241 | 0.0011 | 28 | 21 | 3 | 0.01 | 0.0004 | 0.001 | 5 | 0.385 | 0.0655 |
| `b706282` | 2026-12-14 | 5/5 | 0.0235 | 0.0012 | 28 | 21 | 3 | 0.01 | 0.0004 | 0.001 | 5 | 0.385 | 0.066 |
| `e61af05` | 2026-12-14 | 3/3 | 0.0235 | 0.0012 | 28 | 21 | 3 | 0.01 | 0.0004 | 0.001 | 5 | 0.385 | 0.0655 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0237 | 0.0011 | 28 | 21 | 3 | 0.01 | 0.0004 | 0.001 | 5 | 0.386 | 0.066 |
| `be6edc7` | 2026-12-14 | 3/3 | 0.0237 | 0.0011 | 28 | 21 | 3 | 0.01 | 0.0004 | 0.001 | 5 | 0.386 | 0.066 |
| `561bba1` | 2026-12-14 | 5/5 | 0.0243 | 0.0012 | 28 | 21 | 3 | 0.009 | 0.0003 | 0.001 | 5 | 0.385 | 0.066 |
| `d7a12ff` | 2026-12-15 | 5/5 | 0.034 | 0.0011 | 36 | 29 | 3 | 0.016 | 0.0004 | 0.001 | 10 | 0.396 | 0.074 |
| `72ac1e6` | 2026-12-15 | 5/5 | 0.034 | 0.0012 | 36 | 29 | 3 | 0.017 | 0.0005 | 0.001 | 10 | 0.398 | 0.075 |
| `0190b2b` | 2026-12-15 | 5/5 | 0.0339 | 0.0011 | 36 | 29 | 3 | 0.015 | 0.0004 | 0.001 | 10 | 0.396 | 0.074 |
| `725d165` | 2026-12-15 | 3/3 | 0.0339 | 0.0011 | 36 | 29 | 3 | 0.015 | 0.0004 | 0.001 | 10 | 0.397 | 0.074 |
| `9d2b77c` | 2026-12-15 | 5/5 | 0.0342 | 0.0012 | 36 | 29 | 3 | 0.016 | 0.0004 | 0.001 | 10 | 0.397 | 0.074 |
| `fe9d8f1` | 2026-12-15 | 5/5 | 0.0337 | 0.0011 | 36 | 29 | 3 | 0.017 | 0.0005 | 0.001 | 10 | 0.396 | 0.073 |
| `50acfac` | 2026-12-15 | 3/3 | 0.0337 | 0.0011 | 36 | 29 | 3 | 0.017 | 0.0005 | 0.001 | 10 | 0.397 | 0.074 |

### `test_ac5_002_confirmacion_del_envio_al_solicitante`

| Campo | Valor |
| --- | --- |
| Salud | 63/100 |
| Última ejecución | 50acfac (2026-12-15 00:09:10) |
| Commits ejecutados | 55 |
| Primer commit PASSED | 8d11c4c (2026-12-14 23:20:41) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC5-002] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC5: Registro con estado de validación pendiente |
| Descripción del criterio | Una vez enviada la solicitud, debe quedar registrada en sistema con estado de validación pendiente. |
| Descripción del caso de prueba | Confirmación del envío al solicitante (verificar que tras enviar se muestra el número de la solicitud y su estado en revisión, y que esa confirmación solo es accesible para su dueño) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.066 | 0.0513 | 0.0555 | 0.0589 | 0.0555 | Mediana | 0.0664 | 4 |
| Verificación | 0.0029 | 0.0026 | 0.0028 | 0.00278 | 0.0028 | Mediana | 0.0029 | 100 |
| Consultas DB | 48 | 39 | 40 | 43.2 | 40 | Mediana | 48 | 0 |
| Lectura | 41 | 32 | 33 | 36.2 | 33 | Mediana | 41 | 0 |
| Escritura | 3 | 3 | 3 | 3 | 3 | Mediana | 3 | 100 |
| T. DB total | 0.019 | 0.006 | 0.011 | 0.0132 | 0.011 | Mediana | 0.024 | 38 |
| T. DB prom. | 0.0004 | 0.0001 | 0.0003 | 0.000312 | 0.0003 | Mediana | 0.0005 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 13 | 8 | 8 | 10.1 | ≤2 | Absoluta | 13 | 0 |
| Mem. peak | 0.57 | 0.541 | 0.579 | 0.589 | 0.569 | Mín. especial | 0.617 | 100 |
| Mem. final | 0.505 | 0.469 | 0.51 | 0.521 | 0.498 | Mín. especial | 0.551 | 87 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.<br>✓ Asistente en el paso 3 con el bloque de las 08:10 de la fecha pedible.<br>✓ Otro solicitante (`otro@uach.cl`) con sesión iniciada en otro cliente HTTP.<br>=================== | ===================<br>✓ Cerrar sesión y limpiar cookies de ambos clientes HTTP.<br>✓ Eliminar la solicitud, los usuarios y el área de prueba creados en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Enviar el paso 3 con `acepta_terminos=1` y seguir la redirección.<br>✓ Con el otro solicitante, realizar `GET` a la misma dirección de confirmación.<br>=================== | ===================<br>✓ El envío redirige con `302` a `/solicitar/enviada/<id>/`.<br>✓ La confirmación responde `200 OK` con el título `"Solicitud completa"`<br>✓ y el aviso `"Tu solicitud #<id> ha sido registrada con éxito y se encuentra en revisión."`.<br>✓ Para el otro solicitante la confirmación responde `404 Not Found`.<br>=================== |

#### Código del test

_Archivo: `src/solicitudes/tests/test_solicitud_reserva.py` (líneas 1539–1583)_

```python
def test_ac5_002_confirmacion_del_envio_al_solicitante(fases):
    """[AC5-002] Confirmación del envío al solicitante."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        # Asistente en el paso 3 con el bloque de las 08:10 de la fecha pedible.
        fecha = _fecha_base()
        _preparar_confirmacion(client, fecha, [_bloque(fecha, "08:10")])
        # Otro solicitante (`otro@uach.cl`) con sesión iniciada en otro cliente HTTP.
        otro = _crear_usuario("otro@uach.cl", areas=[area])
        client_otro = _cliente(otro)

    try:
        with fases.ejecucion():
            # Enviar el paso 3 con `acepta_terminos=1` y seguir la redirección.
            envio = _post_confirmacion(client)
            confirmacion = client.get(envio["Location"])
            # Con el otro solicitante, realizar `GET` a la misma dirección de confirmación.
            ajena = client_otro.get(envio["Location"])

        with fases.verificacion():
            solicitud = Solicitud.objects.get(solicitante=usuario)
            # El envío redirige con `302` a `/solicitar/enviada/<id>/`.
            assert envio.status_code == 302
            assert envio["Location"] == f"/solicitar/enviada/{solicitud.id}/"
            # La confirmación responde `200 OK` con el título `"Solicitud completa"`
            assert confirmacion.status_code == 200
            raiz = _dom(confirmacion)
            assert _titulo(raiz) == "Solicitud completa"
            # y el aviso `"Tu solicitud #<id> ha sido registrada con éxito y se encuentra en revisión."`.
            aviso = raiz.primero("div", clase="aviso", role="status")
            assert aviso is not None
            assert aviso.texto == f"Tu solicitud #{solicitud.id} ha sido registrada con éxito y se encuentra en revisión."
            # Para el otro solicitante la confirmación responde `404 Not Found`.
            assert ajena.status_code == 404
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de ambos clientes HTTP.
            for c in (client, client_otro):
                c.logout()
                c.cookies.clear()
            # Eliminar la solicitud, los usuarios y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario, otro], areas=[area])
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.0513 | 0.0026 | 39 | 32 | 3 | 0.014 | 0.0004 | 0.001 | 8 | 0.541 | 0.469 |
| `da01bef` | 2026-12-14 | 5/5 | 0.0538 | 0.0027 | 40 | 33 | 3 | 0.016 | 0.0004 | 0.001 | 8 | 0.577 | 0.507 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0539 | 0.0026 | 40 | 33 | 3 | 0.01 | 0.0003 | 0.001 | 8 | 0.579 | 0.51 |
| `48375c8` | 2026-12-14 | 3/3 | 0.0539 | 0.0026 | 40 | 33 | 3 | 0.01 | 0.0003 | 0.001 | 8 | 0.579 | 0.51 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0539 | 0.0026 | 40 | 33 | 3 | 0.01 | 0.0003 | 0.001 | 8 | 0.579 | 0.51 |
| `b706282` | 2026-12-14 | 5/5 | 0.0538 | 0.0027 | 40 | 33 | 3 | 0.011 | 0.0003 | 0.001 | 8 | 0.578 | 0.51 |
| `e61af05` | 2026-12-14 | 5/5 | 0.0547 | 0.0028 | 40 | 33 | 3 | 0.009 | 0.0002 | 0.001 | 8 | 0.601 | 0.532 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0554 | 0.0028 | 40 | 33 | 3 | 0.011 | 0.0003 | 0.001 | 8 | 0.602 | 0.532 |
| `be6edc7` | 2026-12-14 | 5/5 | 0.0561 | 0.0029 | 40 | 33 | 3 | 0.007 | 0.0002 | 0.001 | 8 | 0.605 | 0.536 |
| `561bba1` | 2026-12-14 | 5/5 | 0.0555 | 0.0028 | 40 | 33 | 3 | 0.014 | 0.0003 | 0.001 | 8 | 0.605 | 0.542 |
| `d7a12ff` | 2026-12-15 | 5/5 | 0.0664 | 0.0029 | 48 | 41 | 3 | 0.024 | 0.0005 | 0.001 | 13 | 0.613 | 0.546 |
| `72ac1e6` | 2026-12-15 | 5/5 | 0.0646 | 0.0028 | 48 | 41 | 3 | 0.018 | 0.0004 | 0.001 | 13 | 0.615 | 0.548 |
| `0190b2b` | 2026-12-15 | 5/5 | 0.0648 | 0.0029 | 48 | 41 | 3 | 0.006 | 0.0001 | 0.001 | 13 | 0.617 | 0.551 |
| `725d165` | 2026-12-15 | 3/3 | 0.0648 | 0.0029 | 48 | 41 | 3 | 0.006 | 0.0001 | 0.001 | 13 | 0.617 | 0.548 |
| `9d2b77c` | 2026-12-15 | 5/5 | 0.0656 | 0.0029 | 48 | 41 | 3 | 0.019 | 0.0004 | 0.001 | 13 | 0.569 | 0.498 |
| `fe9d8f1` | 2026-12-15 | 5/5 | 0.066 | 0.0029 | 48 | 41 | 3 | 0.021 | 0.0004 | 0.001 | 13 | 0.57 | 0.505 |
| `50acfac` | 2026-12-15 | 3/3 | 0.066 | 0.0029 | 48 | 41 | 3 | 0.019 | 0.0004 | 0.001 | 13 | 0.57 | 0.505 |

### `test_ac5_003_estado_pendiente_visible_para_solicitante_y_validador`

| Campo | Valor |
| --- | --- |
| Salud | 80/100 |
| Última ejecución | 50acfac (2026-12-15 00:09:10) |
| Commits ejecutados | 55 |
| Primer commit PASSED | 8d11c4c (2026-12-14 23:20:41) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC5-003] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC5: Registro con estado de validación pendiente |
| Descripción del criterio | Una vez enviada la solicitud, debe quedar registrada en sistema con estado de validación pendiente. |
| Descripción del caso de prueba | Visibilidad del estado pendiente para el solicitante y el validador (asegurar que la solicitud aparece en revisión en el historial del solicitante y como pendiente en la bandeja de validación) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0945 | 0.0764 | 0.086 | 0.0879 | 0.086 | Mediana | 0.0955 | 100 |
| Verificación | 0.0028 | 0.0025 | 0.0027 | 0.00271 | 0.0027 | Mediana | 0.0028 | 100 |
| Consultas DB | 61 | 51 | 53 | 56.2 | 53 | Mediana | 61 | 0 |
| Lectura | 54 | 44 | 46 | 49.2 | 46 | Mediana | 54 | 0 |
| Escritura | 3 | 3 | 3 | 3 | 3 | Mediana | 3 | 100 |
| T. DB total | 0.029 | 0.017 | 0.025 | 0.0255 | 0.025 | Mediana | 0.033 | 100 |
| T. DB prom. | 0.0005 | 0.0003 | 0.0005 | 0.000453 | 0.0005 | Mediana | 0.0005 | 100 |
| Consulta lenta | 0.002 | 0.002 | 0.002 | 0.002 | 0.002 | Mediana | 0.002 | 100 |
| Duplicadas (abs.) | 17 | 11 | 12 | 14 | ≤2 | Absoluta | 17 | 0 |
| Mem. peak | 1.08 | 0.991 | 1.08 | 1.07 | 1.08 | Mediana | 1.13 | 100 |
| Mem. final | 0.742 | 0.678 | 0.742 | 0.746 | 0.742 | Mediana | 0.787 | 100 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.<br>✓ Asistente en el paso 3 con el bloque de las 08:10 de la fecha pedible.<br>✓ Validador (`validador@uach.cl`) con sesión iniciada en otro cliente HTTP.<br>=================== | ===================<br>✓ Cerrar sesión y limpiar cookies de ambos clientes HTTP.<br>✓ Eliminar la solicitud, los usuarios y el área de prueba creados en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Enviar el paso 3 con `acepta_terminos=1`.<br>✓ Realizar `GET` a `/solicitar/mis-solicitudes/`.<br>✓ Con el validador, realizar `GET` a `/validador/` y leer los datos del panel.<br>=================== | ===================<br>✓ En Mis solicitudes hay una fila con `"#<id>"`<br>✓ cuyo estado es `"En revisión por la Oficina"` (`span.estado.estado-revision`).<br>✓ La bandeja del validador incluye la solicitud entre las pendientes, con su fecha y su bloque.<br>=================== |

#### Código del test

_Archivo: `src/solicitudes/tests/test_solicitud_reserva.py` (líneas 1586–1633)_

```python
def test_ac5_003_estado_pendiente_visible_para_solicitante_y_validador(fases):
    """[AC5-003] Visibilidad del estado pendiente para el solicitante y el validador."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        # Asistente en el paso 3 con el bloque de las 08:10 de la fecha pedible.
        fecha = _fecha_base()
        bloque = _bloque(fecha, "08:10")
        _preparar_confirmacion(client, fecha, [bloque])
        # Validador (`validador@uach.cl`) con sesión iniciada en otro cliente HTTP.
        validador = _crear_usuario("validador@uach.cl", roles=[Rol.VALIDADOR])
        client_validador = _cliente(validador)

    try:
        with fases.ejecucion():
            # Enviar el paso 3 con `acepta_terminos=1`.
            _post_confirmacion(client)
            # Realizar `GET` a `/solicitar/mis-solicitudes/`.
            historial = client.get(reverse("mis_solicitudes"))
            # Con el validador, realizar `GET` a `/validador/` y leer los datos del panel.
            datos = _datos_panel(client_validador.get(reverse("panel_validador")))

        with fases.verificacion():
            solicitud = Solicitud.objects.get(solicitante=usuario)
            # En Mis solicitudes hay una fila con `"#<id>"`
            filas = [tr for tr in _dom(historial).buscar("tr") if tr.primero("td") is not None
                     and tr.primero("td").texto == f"#{solicitud.id}"]
            assert len(filas) == 1
            # cuyo estado es `"En revisión por la Oficina"` (`span.estado.estado-revision`).
            estado = filas[0].primero("span", clase="estado")
            assert estado is not None and "estado-revision" in estado.clases
            assert estado.texto == "En revisión por la Oficina"
            # La bandeja del validador incluye la solicitud entre las pendientes, con su fecha y su bloque.
            assert datos is not None
            entrada = next((s for s in datos["solicitudes"] if s["id"] == solicitud.id), None)
            assert entrada is not None
            assert entrada["fecha"] == fecha.isoformat()
            assert [b["bloque"] for b in entrada["bloques"]] == [bloque.id]
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de ambos clientes HTTP.
            for c in (client, client_validador):
                c.logout()
                c.cookies.clear()
            # Eliminar la solicitud, los usuarios y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario, validador], areas=[area])
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.0764 | 0.0026 | 51 | 44 | 3 | 0.017 | 0.0003 | 0.002 | 11 | 0.991 | 0.678 |
| `da01bef` | 2026-12-14 | 5/5 | 0.0824 | 0.0025 | 53 | 46 | 3 | 0.025 | 0.0005 | 0.002 | 12 | 1.04 | 0.723 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0821 | 0.0027 | 53 | 46 | 3 | 0.021 | 0.0004 | 0.002 | 12 | 1.04 | 0.726 |
| `48375c8` | 2026-12-14 | 3/3 | 0.0821 | 0.0026 | 53 | 46 | 3 | 0.021 | 0.0004 | 0.002 | 12 | 1.04 | 0.724 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0821 | 0.0026 | 53 | 46 | 3 | 0.021 | 0.0004 | 0.002 | 12 | 1.04 | 0.726 |
| `b706282` | 2026-12-14 | 5/5 | 0.0825 | 0.0026 | 53 | 46 | 3 | 0.023 | 0.0004 | 0.002 | 12 | 1.05 | 0.734 |
| `e61af05` | 2026-12-14 | 5/5 | 0.0849 | 0.0027 | 53 | 46 | 3 | 0.024 | 0.0005 | 0.002 | 12 | 1.08 | 0.754 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0855 | 0.0028 | 53 | 46 | 3 | 0.028 | 0.0005 | 0.002 | 12 | 1.08 | 0.753 |
| `be6edc7` | 2026-12-14 | 5/5 | 0.086 | 0.0028 | 53 | 46 | 3 | 0.022 | 0.0004 | 0.002 | 12 | 1.09 | 0.76 |
| `561bba1` | 2026-12-14 | 5/5 | 0.0861 | 0.0027 | 53 | 46 | 3 | 0.025 | 0.0005 | 0.002 | 12 | 1.09 | 0.764 |
| `d7a12ff` | 2026-12-15 | 5/5 | 0.0954 | 0.0027 | 61 | 54 | 3 | 0.03 | 0.0005 | 0.002 | 17 | 1.1 | 0.77 |
| `72ac1e6` | 2026-12-15 | 5/5 | 0.0955 | 0.0028 | 61 | 54 | 3 | 0.028 | 0.0005 | 0.002 | 17 | 1.1 | 0.771 |
| `0190b2b` | 2026-12-15 | 5/5 | 0.0955 | 0.0028 | 61 | 54 | 3 | 0.033 | 0.0005 | 0.002 | 17 | 1.13 | 0.787 |
| `725d165` | 2026-12-15 | 3/3 | 0.0955 | 0.0028 | 61 | 54 | 3 | 0.033 | 0.0005 | 0.002 | 17 | 1.13 | 0.784 |
| `9d2b77c` | 2026-12-15 | 5/5 | 0.0939 | 0.0028 | 61 | 54 | 3 | 0.025 | 0.0004 | 0.002 | 17 | 1.08 | 0.736 |
| `fe9d8f1` | 2026-12-15 | 5/5 | 0.0945 | 0.0028 | 61 | 54 | 3 | 0.029 | 0.0005 | 0.002 | 17 | 1.08 | 0.742 |
| `50acfac` | 2026-12-15 | 3/3 | 0.0945 | 0.0028 | 61 | 54 | 3 | 0.029 | 0.0005 | 0.002 | 17 | 1.08 | 0.742 |

### `test_ac5_004_atomicidad_del_registro_ante_un_error`

| Campo | Valor |
| --- | --- |
| Salud | 42/100 |
| Última ejecución | 50acfac (2026-12-15 00:09:10) |
| Commits ejecutados | 55 |
| Primer commit PASSED | 8d11c4c (2026-12-14 23:20:41) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC5-004] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC5: Registro con estado de validación pendiente |
| Descripción del criterio | Una vez enviada la solicitud, debe quedar registrada en sistema con estado de validación pendiente. |
| Descripción del caso de prueba | Atomicidad del registro ante un error (garantizar que si el envío falla en cualquier punto no quedan solicitudes, bloques ni acompañantes registrados a medias) |
| Nota | El fallo se inyecta con `mock.patch.object(Acompanante.objects, "create", side_effect=DatabaseError)`, el último paso del registro; el cliente HTTP devuelve el error interno como respuesta (`raise_request_exception = False`). |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0501 | 0.0367 | 0.0383 | 0.0426 | 0.0383 | Mediana | 0.0506 | 4 |
| Verificación | 0.0022 | 0.0021 | 0.0023 | 0.00225 | 0.0023 | Mediana | 0.0024 | 100 |
| Consultas DB | 46 | 36 | 36 | 40.1 | 36 | Mediana | 46 | 0 |
| Lectura | 40 | 30 | 30 | 34.1 | 30 | Mediana | 40 | 0 |
| Escritura | 3 | 3 | 3 | 3 | 3 | Mediana | 3 | 100 |
| T. DB total | 0.024 | 0.013 | 0.016 | 0.0173 | 0.016 | Mediana | 0.025 | 11 |
| T. DB prom. | 0.0005 | 0.0003 | 0.0004 | 0.000435 | 0.0004 | Mediana | 0.0005 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 17 | 10 | 10 | 12.9 | ≤2 | Absoluta | 17 | 0 |
| Mem. peak | 0.629 | 0.587 | 0.606 | 0.612 | 0.606 | Mediana | 0.629 | 2 |
| Mem. final | 0.572 | 0.534 | 0.553 | 0.558 | 0.553 | Mediana | 0.573 | 5 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella,<br>✓ con sesión iniciada en un cliente HTTP que devuelve los errores internos como respuesta.<br>✓ Asistente en el paso 3 con los bloques de las 08:10 y 09:40, 2 personas y el acompañante `"Camila Rojas"`.<br>✓ La base de datos falla al guardar el acompañante (último paso del registro).<br>=================== | ===================<br>✓ Cerrar sesión y limpiar cookies del cliente HTTP.<br>✓ Eliminar el usuario y el área de prueba creados en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Enviar el paso 3 con `acepta_terminos=1` mientras la base de datos falla.<br>=================== | ===================<br>✓ La respuesta no confirma el envío (sin redirección a `/solicitar/enviada/`).<br>✓ No queda ninguna solicitud del usuario,<br>✓ ningún bloque solicitado<br>✓ ni ningún acompañante.<br>=================== |

#### Código del test

_Archivo: `src/solicitudes/tests/test_solicitud_reserva.py` (líneas 1636–1675)_

```python
def test_ac5_004_atomicidad_del_registro_ante_un_error(fases):
    """[AC5-004] Atomicidad del registro ante un error."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella,
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        # con sesión iniciada en un cliente HTTP que devuelve los errores internos como respuesta.
        client = _cliente(usuario)
        client.raise_request_exception = False
        # Asistente en el paso 3 con los bloques de las 08:10 y 09:40, 2 personas y el acompañante `"Camila Rojas"`.
        fecha = _fecha_base()
        _preparar_confirmacion(
            client, fecha, [_bloque(fecha, "08:10"), _bloque(fecha, "09:40")], personas=2,
            acompanantes=[("Camila Rojas", "camila.rojas@uach.cl")],
        )
        # La base de datos falla al guardar el acompañante (último paso del registro).
        falla = mock.patch.object(Acompanante.objects, "create", side_effect=DatabaseError("Falla simulada"))

    try:
        with fases.ejecucion():
            # Enviar el paso 3 con `acepta_terminos=1` mientras la base de datos falla.
            with falla:
                response = _post_confirmacion(client)

        with fases.verificacion():
            # La respuesta no confirma el envío (sin redirección a `/solicitar/enviada/`).
            assert response.status_code != 302 or "/solicitar/enviada/" not in response["Location"]
            # No queda ninguna solicitud del usuario,
            assert not Solicitud.objects.filter(solicitante=usuario).exists()
            # ningún bloque solicitado
            assert not SolicitudBloque.objects.filter(solicitud__solicitante=usuario).exists()
            # ni ningún acompañante.
            assert not Acompanante.objects.filter(correo="camila.rojas@uach.cl").exists()
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.0376 | 0.0021 | 36 | 30 | 3 | 0.013 | 0.0004 | 0.001 | 10 | 0.587 | 0.534 |
| `da01bef` | 2026-12-14 | 5/5 | 0.0381 | 0.0021 | 36 | 30 | 3 | 0.017 | 0.0005 | 0.001 | 10 | 0.599 | 0.545 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0367 | 0.0023 | 36 | 30 | 3 | 0.013 | 0.0004 | 0.001 | 10 | 0.599 | 0.545 |
| `48375c8` | 2026-12-14 | 3/3 | 0.0367 | 0.0023 | 36 | 30 | 3 | 0.013 | 0.0004 | 0.001 | 10 | 0.599 | 0.546 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0367 | 0.0023 | 36 | 30 | 3 | 0.013 | 0.0004 | 0.001 | 10 | 0.6 | 0.546 |
| `b706282` | 2026-12-14 | 5/5 | 0.0383 | 0.0022 | 36 | 30 | 3 | 0.016 | 0.0004 | 0.001 | 10 | 0.606 | 0.553 |
| `e61af05` | 2026-12-14 | 3/3 | 0.0383 | 0.0022 | 36 | 30 | 3 | 0.016 | 0.0004 | 0.001 | 10 | 0.606 | 0.553 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0378 | 0.0023 | 36 | 30 | 3 | 0.014 | 0.0004 | 0.001 | 10 | 0.606 | 0.552 |
| `be6edc7` | 2026-12-14 | 3/3 | 0.0378 | 0.0023 | 36 | 30 | 3 | 0.014 | 0.0004 | 0.001 | 10 | 0.606 | 0.552 |
| `561bba1` | 2026-12-14 | 5/5 | 0.0377 | 0.0022 | 36 | 30 | 3 | 0.013 | 0.0004 | 0.001 | 10 | 0.607 | 0.553 |
| `d7a12ff` | 2026-12-15 | 5/5 | 0.0497 | 0.0023 | 46 | 40 | 3 | 0.025 | 0.0005 | 0.001 | 17 | 0.629 | 0.573 |
| `72ac1e6` | 2026-12-15 | 5/5 | 0.0506 | 0.0022 | 46 | 40 | 3 | 0.022 | 0.0005 | 0.001 | 17 | 0.628 | 0.572 |
| `0190b2b` | 2026-12-15 | 5/5 | 0.0498 | 0.0024 | 46 | 40 | 3 | 0.021 | 0.0005 | 0.001 | 17 | 0.626 | 0.569 |
| `725d165` | 2026-12-15 | 3/3 | 0.0498 | 0.0022 | 46 | 40 | 3 | 0.021 | 0.0005 | 0.001 | 17 | 0.627 | 0.571 |
| `9d2b77c` | 2026-12-15 | 5/5 | 0.0488 | 0.0023 | 46 | 40 | 3 | 0.015 | 0.0003 | 0.001 | 17 | 0.629 | 0.573 |
| `fe9d8f1` | 2026-12-15 | 5/5 | 0.0501 | 0.0023 | 46 | 40 | 3 | 0.024 | 0.0005 | 0.001 | 17 | 0.628 | 0.572 |
| `50acfac` | 2026-12-15 | 3/3 | 0.0501 | 0.0022 | 46 | 40 | 3 | 0.024 | 0.0005 | 0.001 | 17 | 0.629 | 0.572 |

### `test_ac5_005_sin_duplicados_por_reenvio`

| Campo | Valor |
| --- | --- |
| Salud | 80/100 |
| Última ejecución | 50acfac (2026-12-15 00:09:10) |
| Commits ejecutados | 55 |
| Primer commit PASSED | 8d11c4c (2026-12-14 23:20:41) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC5-005] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC5: Registro con estado de validación pendiente |
| Descripción del criterio | Una vez enviada la solicitud, debe quedar registrada en sistema con estado de validación pendiente. |
| Descripción del caso de prueba | Prevención de registros duplicados por reenvío (evitar que un doble clic, una recarga o un reenvío del formulario generen más de una solicitud) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.11 | 0.0884 | 0.101 | 0.104 | 0.101 | Mediana | 0.114 | 100 |
| Verificación | 0.002 | 0.0019 | 0.002 | 0.00197 | 0.002 | Mediana | 0.0021 | 100 |
| Consultas DB | 79 | 64 | 69 | 72.7 | 69 | Mediana | 79 | 0 |
| Lectura | 69 | 54 | 59 | 62.7 | 59 | Mediana | 69 | 0 |
| Escritura | 4 | 4 | 4 | 4 | 4 | Mediana | 4 | 100 |
| T. DB total | 0.029 | 0.014 | 0.028 | 0.0271 | 0.028 | Mediana | 0.034 | 100 |
| T. DB prom. | 0.0004 | 0.0002 | 0.0004 | 0.000365 | 0.0004 | Mediana | 0.0004 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 36 | 27 | 30 | 32.2 | ≤2 | Absoluta | 36 | 0 |
| Mem. peak | 0.944 | 0.902 | 0.946 | 0.958 | 0.939 | Mín. especial | 0.991 | 100 |
| Mem. final | 0.808 | 0.75 | 0.808 | 0.821 | 0.808 | Mediana | 0.859 | 100 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.<br>✓ Asistente en el paso 3 con el bloque de las 08:10 de la fecha pedible.<br>=================== | ===================<br>✓ Cerrar sesión y limpiar cookies del cliente HTTP.<br>✓ Eliminar la solicitud, el usuario y el área de prueba creados en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Enviar el paso 3 con `acepta_terminos=1` dos veces seguidas (doble clic).<br>✓ Recargar la página de confirmación.<br>✓ Reenviar una vez más el paso 3.<br>=================== | ===================<br>✓ Solo el primer envío redirige a la confirmación.<br>✓ La recarga responde `200 OK`.<br>✓ Existe exactamente una solicitud del usuario, con un solo bloque.<br>=================== |

#### Código del test

_Archivo: `src/solicitudes/tests/test_solicitud_reserva.py` (líneas 1678–1715)_

```python
def test_ac5_005_sin_duplicados_por_reenvio(fases):
    """[AC5-005] Prevención de registros duplicados por reenvío."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        # Asistente en el paso 3 con el bloque de las 08:10 de la fecha pedible.
        fecha = _fecha_base()
        _preparar_confirmacion(client, fecha, [_bloque(fecha, "08:10")])

    try:
        with fases.ejecucion():
            # Enviar el paso 3 con `acepta_terminos=1` dos veces seguidas (doble clic).
            primero = _post_confirmacion(client)
            segundo = _post_confirmacion(client)
            # Recargar la página de confirmación.
            recarga = client.get(primero["Location"])
            # Reenviar una vez más el paso 3.
            tercero = _post_confirmacion(client)

        with fases.verificacion():
            # Solo el primer envío redirige a la confirmación.
            assert primero.status_code == 302 and "/solicitar/enviada/" in primero["Location"]
            for response in (segundo, tercero):
                assert response.status_code != 302 or "/solicitar/enviada/" not in response["Location"]
            # La recarga responde `200 OK`.
            assert recarga.status_code == 200
            # Existe exactamente una solicitud del usuario, con un solo bloque.
            assert Solicitud.objects.filter(solicitante=usuario).count() == 1
            assert SolicitudBloque.objects.filter(solicitud__solicitante=usuario).count() == 1
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar la solicitud, el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.0884 | 0.0019 | 64 | 54 | 4 | 0.023 | 0.0004 | 0.001 | 27 | 0.902 | 0.75 |
| `da01bef` | 2026-12-14 | 5/5 | 0.0959 | 0.0019 | 67 | 57 | 4 | 0.024 | 0.0004 | 0.001 | 29 | 0.94 | 0.796 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0982 | 0.0019 | 69 | 59 | 4 | 0.024 | 0.0003 | 0.001 | 30 | 0.944 | 0.803 |
| `48375c8` | 2026-12-14 | 3/3 | 0.0982 | 0.0019 | 69 | 59 | 4 | 0.024 | 0.0003 | 0.001 | 30 | 0.945 | 0.803 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0982 | 0.0019 | 69 | 59 | 4 | 0.024 | 0.0003 | 0.001 | 30 | 0.946 | 0.804 |
| `b706282` | 2026-12-14 | 5/5 | 0.0988 | 0.0019 | 69 | 59 | 4 | 0.014 | 0.0002 | 0.001 | 30 | 0.945 | 0.804 |
| `e61af05` | 2026-12-14 | 5/5 | 0.0993 | 0.0019 | 69 | 59 | 4 | 0.024 | 0.0003 | 0.001 | 30 | 0.966 | 0.833 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.101 | 0.002 | 69 | 59 | 4 | 0.029 | 0.0004 | 0.001 | 30 | 0.969 | 0.835 |
| `be6edc7` | 2026-12-14 | 5/5 | 0.102 | 0.0021 | 69 | 59 | 4 | 0.027 | 0.0004 | 0.001 | 30 | 0.972 | 0.838 |
| `561bba1` | 2026-12-14 | 5/5 | 0.101 | 0.0021 | 69 | 59 | 4 | 0.028 | 0.0004 | 0.001 | 30 | 0.976 | 0.846 |
| `d7a12ff` | 2026-12-15 | 5/5 | 0.114 | 0.002 | 79 | 69 | 4 | 0.032 | 0.0004 | 0.001 | 36 | 0.988 | 0.853 |
| `72ac1e6` | 2026-12-15 | 5/5 | 0.114 | 0.002 | 79 | 69 | 4 | 0.034 | 0.0004 | 0.001 | 36 | 0.991 | 0.855 |
| `0190b2b` | 2026-12-15 | 5/5 | 0.114 | 0.002 | 79 | 69 | 4 | 0.032 | 0.0004 | 0.001 | 36 | 0.991 | 0.859 |
| `725d165` | 2026-12-15 | 3/3 | 0.114 | 0.002 | 79 | 69 | 4 | 0.032 | 0.0004 | 0.001 | 36 | 0.99 | 0.857 |
| `9d2b77c` | 2026-12-15 | 5/5 | 0.111 | 0.002 | 79 | 69 | 4 | 0.032 | 0.0004 | 0.001 | 36 | 0.939 | 0.804 |
| `fe9d8f1` | 2026-12-15 | 5/5 | 0.11 | 0.002 | 79 | 69 | 4 | 0.029 | 0.0004 | 0.001 | 36 | 0.943 | 0.807 |
| `50acfac` | 2026-12-15 | 3/3 | 0.11 | 0.002 | 79 | 69 | 4 | 0.029 | 0.0004 | 0.001 | 36 | 0.944 | 0.808 |

### `test_ac5_006_solicitud_pendiente_propia_repetida`

| Campo | Valor |
| --- | --- |
| Salud | 98/100 |
| Última ejecución | 50acfac (2026-12-15 00:09:10) |
| Commits ejecutados | 55 |
| Primer commit PASSED | d7a12ff (2026-12-15 00:02:13) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC5-006] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC5: Registro con estado de validación pendiente |
| Descripción del criterio | Una vez enviada la solicitud, debe quedar registrada en sistema con estado de validación pendiente. |
| Descripción del caso de prueba | Solicitud pendiente propia repetida para el mismo bloque (impedir que el mismo usuario registre otra solicitud pendiente para un bloque y fecha que ya tiene pedidos) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0982 | 0.0966 | 0.0976 | 0.0976 | 0.0976 | Mediana | 0.0995 | 100 |
| Verificación | 0.0118 | 0.0117 | 0.0118 | 0.0118 | 0.0118 | Mediana | 0.012 | 100 |
| Consultas DB | 59 | 59 | 59 | 59 | 59 | Mediana | 59 | 100 |
| Lectura | 56 | 56 | 56 | 56 | 56 | Mediana | 56 | 100 |
| Escritura | 1 | 1 | 1 | 1 | 1 | Mediana | 1 | 100 |
| T. DB total | 0.028 | 0.024 | 0.027 | 0.027 | 0.027 | Mediana | 0.03 | 100 |
| T. DB prom. | 0.0005 | 0.0004 | 0.0005 | 0.000457 | 0.0005 | Mediana | 0.0005 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 34 | 34 | 34 | 34 | ≤2 | Absoluta | 34 | 0 |
| Mem. peak | 0.864 | 0.858 | 0.908 | 0.889 | 0.858 | Mín. especial | 0.912 | 89 |
| Mem. final | 0.761 | 0.755 | 0.806 | 0.787 | 0.755 | Mín. especial | 0.809 | 89 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.<br>✓ Asistente en el paso 3 con el bloque de las 09:40 de la fecha pedible.<br>✓ El usuario ya tiene solicitudes pendientes para los bloques de las 08:10 y de las 09:40 de esa fecha.<br>=================== | ===================<br>✓ Cerrar sesión y limpiar cookies del cliente HTTP.<br>✓ Eliminar las solicitudes, el usuario y el área de prueba creados en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Enviar el paso 3 con `acepta_terminos=1` y seguir la redirección.<br>✓ Enviar el paso 1 con la fecha pedible y el bloque de las 08:10.<br>=================== | ===================<br>✓ El envío redirige con `302` al paso 1 (`/solicitar/?year=...`)<br>✓ con el error `"Ya tienes una solicitud pendiente para el bloque de las 09:40. Elige otro horario."`.<br>✓ El paso 1 con el bloque de las 08:10 retorna `200 OK`<br>✓ con el error `"Uno o más de los bloques seleccionados ya no están disponibles. Por favor, selecciona otros."`.<br>✓ El usuario sigue teniendo solo sus dos solicitudes previas.<br>=================== |

#### Código del test

_Archivo: `src/solicitudes/tests/test_solicitud_reserva.py` (líneas 1718–1759)_

```python
def test_ac5_006_solicitud_pendiente_propia_repetida(fases):
    """[AC5-006] Solicitud pendiente propia repetida para el mismo bloque."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        fecha = _fecha_base()
        bloque_a, bloque_b = _bloque(fecha, "08:10"), _bloque(fecha, "09:40")
        # Asistente en el paso 3 con el bloque de las 09:40 de la fecha pedible.
        _preparar_confirmacion(client, fecha, [bloque_b])
        # El usuario ya tiene solicitudes pendientes para los bloques de las 08:10 y de las 09:40 de esa fecha.
        _solicitud_directa(usuario, area, fecha, [bloque_a])
        _solicitud_directa(usuario, area, fecha, [bloque_b])

    try:
        with fases.ejecucion():
            # Enviar el paso 3 con `acepta_terminos=1` y seguir la redirección.
            envio = _post_confirmacion(client)
            pagina = client.get(envio["Location"]) if envio.status_code == 302 else envio
            # Enviar el paso 1 con la fecha pedible y el bloque de las 08:10.
            paso1 = _post_horario(client, fecha, [bloque_a])

        with fases.verificacion():
            # El envío redirige con `302` al paso 1 (`/solicitar/?year=...`)
            assert envio.status_code == 302
            assert envio["Location"].startswith("/solicitar/?year=")
            # con el error `"Ya tienes una solicitud pendiente para el bloque de las 09:40. Elige otro horario."`.
            assert "Ya tienes una solicitud pendiente para el bloque de las 09:40. Elige otro horario." in _errores(_dom(pagina))
            # El paso 1 con el bloque de las 08:10 retorna `200 OK`
            assert paso1.status_code == 200
            # con el error `"Uno o más de los bloques seleccionados ya no están disponibles. Por favor, selecciona otros."`.
            assert "Uno o más de los bloques seleccionados ya no están disponibles. Por favor, selecciona otros." in _errores(_dom(paso1))
            # El usuario sigue teniendo solo sus dos solicitudes previas.
            assert Solicitud.objects.filter(solicitante=usuario).count() == 2
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar las solicitudes, el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-12-14 | 0/5 | 0.0697 | 0.0003 | 45 | 41 | 1 | 0.014 | 0.0003 | 0.001 | 18 | 0.725 | 0.642 |
| `da01bef` | 2026-12-14 | 0/5 | 0.076 | 0.0003 | 47 | 43 | 1 | 0.017 | 0.0004 | 0.001 | 19 | 0.766 | 0.682 |
| `29a9106` | 2026-12-14 | 0/5 | 0.0756 | 0.0003 | 48 | 44 | 1 | 0.018 | 0.0004 | 0.001 | 19 | 0.774 | 0.689 |
| `48375c8` | 2026-12-14 | 0/5 | 0.0777 | 0.0003 | 48 | 44 | 1 | 0.022 | 0.0005 | 0.001 | 19 | 0.774 | 0.69 |
| `b906a21` | 2026-12-14 | 0/2 | 0.0778 | 0.0003 | 48 | 44 | 1 | 0.022 | 0.0005 | 0.001 | 19 | 0.772 | 0.688 |
| `b706282` | 2026-12-14 | 0/5 | 0.076 | 0.0003 | 48 | 44 | 1 | 0.016 | 0.0003 | 0.001 | 19 | 0.773 | 0.689 |
| `e61af05` | 2026-12-14 | 0/5 | 0.0777 | 0.0003 | 48 | 44 | 1 | 0.019 | 0.0004 | 0.001 | 19 | 0.8 | 0.716 |
| `2aa7fc9` | 2026-12-14 | 0/5 | 0.0776 | 0.0003 | 48 | 44 | 1 | 0.016 | 0.0003 | 0.001 | 19 | 0.799 | 0.715 |
| `be6edc7` | 2026-12-14 | 0/5 | 0.0789 | 0.0003 | 48 | 44 | 1 | 0.017 | 0.0004 | 0.001 | 19 | 0.802 | 0.718 |
| `561bba1` | 2026-12-14 | 0/5 | 0.0776 | 0.0003 | 48 | 44 | 1 | 0.018 | 0.0004 | 0.001 | 19 | 0.81 | 0.726 |
| `d7a12ff` | 2026-12-15 | 5/5 | 0.0976 | 0.0117 | 59 | 56 | 1 | 0.027 | 0.0005 | 0.001 | 34 | 0.908 | 0.806 |
| `72ac1e6` | 2026-12-15 | 5/5 | 0.0967 | 0.0118 | 59 | 56 | 1 | 0.024 | 0.0004 | 0.001 | 34 | 0.909 | 0.807 |
| `0190b2b` | 2026-12-15 | 5/5 | 0.0966 | 0.012 | 59 | 56 | 1 | 0.026 | 0.0004 | 0.001 | 34 | 0.912 | 0.809 |
| `725d165` | 2026-12-15 | 3/3 | 0.0966 | 0.0119 | 59 | 56 | 1 | 0.026 | 0.0004 | 0.001 | 34 | 0.91 | 0.807 |
| `9d2b77c` | 2026-12-15 | 5/5 | 0.0995 | 0.0119 | 59 | 56 | 1 | 0.03 | 0.0005 | 0.001 | 34 | 0.858 | 0.755 |
| `fe9d8f1` | 2026-12-15 | 5/5 | 0.0982 | 0.0118 | 59 | 56 | 1 | 0.028 | 0.0005 | 0.001 | 34 | 0.864 | 0.761 |
| `50acfac` | 2026-12-15 | 3/3 | 0.0982 | 0.0118 | 59 | 56 | 1 | 0.028 | 0.0005 | 0.001 | 34 | 0.864 | 0.761 |

### `test_ac6_001_identificacion_completa_de_las_personas`

| Campo | Valor |
| --- | --- |
| Salud | 42/100 |
| Última ejecución | 50acfac (2026-12-15 00:09:10) |
| Commits ejecutados | 55 |
| Primer commit PASSED | 8d11c4c (2026-12-14 23:20:41) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC6-001] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC6: Identificación de las personas en sala |
| Descripción del criterio | Identificación de las personas en sala. |
| Descripción del caso de prueba | Identificación completa de las personas en sala (confirmar que al declarar varias personas se registran el nombre y el correo de cada acompañante junto con el solicitante) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0899 | 0.0732 | 0.0755 | 0.0812 | 0.0755 | Mediana | 0.0905 | 4 |
| Verificación | 0.0019 | 0.0019 | 0.002 | 0.00196 | 0.002 | Mediana | 0.0021 | 100 |
| Consultas DB | 50 | 38 | 38 | 42.9 | 38 | Mediana | 50 | 0 |
| Lectura | 38 | 26 | 26 | 30.9 | 26 | Mediana | 38 | 0 |
| Escritura | 6 | 6 | 6 | 6 | 6 | Mediana | 6 | 100 |
| T. DB total | 0.025 | 0.008 | 0.016 | 0.0182 | 0.016 | Mediana | 0.025 | 0 |
| T. DB prom. | 0.0005 | 0.0002 | 0.0004 | 0.0004 | 0.0004 | Mediana | 0.0005 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 18 | 9 | 9 | 12.7 | ≤2 | Absoluta | 18 | 0 |
| Mem. peak | 0.485 | 0.458 | 0.461 | 0.47 | 0.458 | Mín. especial | 0.487 | 7 |
| Mem. final | 0.129 | 0.107 | 0.109 | 0.117 | 0.107 | Mín. especial | 0.13 | 4 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.<br>✓ Paso 1 ya enviado con el bloque de las 08:10 de la fecha pedible.<br>=================== | ===================<br>✓ Cerrar sesión y limpiar cookies del cliente HTTP.<br>✓ Eliminar la solicitud, el usuario y el área de prueba creados en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Enviar el paso 2 con 3 personas y los acompañantes `"Camila Rojas"` (`camila.rojas@uach.cl`) y `"Pedro Soto"` (`pedro.soto@uach.cl`).<br>✓ Enviar el paso 3 con `acepta_terminos=1`.<br>=================== | ===================<br>✓ Ambos pasos avanzan con `302`.<br>✓ La solicitud se registra con 3 personas, a nombre del solicitante<br>✓ y con los dos acompañantes con su nombre y correo.<br>=================== |

#### Código del test

_Archivo: `src/solicitudes/tests/test_solicitud_reserva.py` (líneas 1766–1802)_

```python
def test_ac6_001_identificacion_completa_de_las_personas(fases):
    """[AC6-001] Identificación completa de las personas en sala."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        # Paso 1 ya enviado con el bloque de las 08:10 de la fecha pedible.
        fecha = _fecha_base()
        _post_horario(client, fecha, [_bloque(fecha, "08:10")])

    try:
        with fases.ejecucion():
            # Enviar el paso 2 con 3 personas y los acompañantes `"Camila Rojas"` (`camila.rojas@uach.cl`) y `"Pedro Soto"` (`pedro.soto@uach.cl`).
            paso2 = _post_datos(client, personas=3, acompanantes=[
                ("Camila Rojas", "camila.rojas@uach.cl"), ("Pedro Soto", "pedro.soto@uach.cl"),
            ])
            # Enviar el paso 3 con `acepta_terminos=1`.
            paso3 = _post_confirmacion(client)

        with fases.verificacion():
            # Ambos pasos avanzan con `302`.
            assert paso2.status_code == 302 and paso3.status_code == 302
            # La solicitud se registra con 3 personas, a nombre del solicitante
            solicitud = Solicitud.objects.get(solicitante=usuario)
            assert solicitud.personas == 3
            # y con los dos acompañantes con su nombre y correo.
            assert sorted(solicitud.acompanantes.values_list("nombre", "correo")) == [
                ("Camila Rojas", "camila.rojas@uach.cl"), ("Pedro Soto", "pedro.soto@uach.cl"),
            ]
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar la solicitud, el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.0732 | 0.0019 | 38 | 26 | 6 | 0.008 | 0.0002 | 0.001 | 9 | 0.458 | 0.107 |
| `da01bef` | 2026-12-14 | 5/5 | 0.0751 | 0.0019 | 38 | 26 | 6 | 0.013 | 0.0003 | 0.001 | 9 | 0.46 | 0.109 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0755 | 0.002 | 38 | 26 | 6 | 0.013 | 0.0003 | 0.001 | 9 | 0.461 | 0.109 |
| `48375c8` | 2026-12-14 | 3/3 | 0.0755 | 0.002 | 38 | 26 | 6 | 0.013 | 0.0003 | 0.001 | 9 | 0.461 | 0.109 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0755 | 0.002 | 38 | 26 | 6 | 0.013 | 0.0003 | 0.001 | 9 | 0.46 | 0.109 |
| `b706282` | 2026-12-14 | 5/5 | 0.075 | 0.002 | 38 | 26 | 6 | 0.015 | 0.0004 | 0.001 | 9 | 0.459 | 0.107 |
| `e61af05` | 2026-12-14 | 3/3 | 0.075 | 0.002 | 38 | 26 | 6 | 0.015 | 0.0004 | 0.001 | 9 | 0.459 | 0.107 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0751 | 0.0019 | 38 | 26 | 6 | 0.016 | 0.0004 | 0.001 | 9 | 0.46 | 0.109 |
| `be6edc7` | 2026-12-14 | 3/3 | 0.0751 | 0.0019 | 38 | 26 | 6 | 0.013 | 0.0003 | 0.001 | 9 | 0.46 | 0.108 |
| `561bba1` | 2026-12-14 | 5/5 | 0.076 | 0.0021 | 38 | 26 | 6 | 0.017 | 0.0004 | 0.001 | 9 | 0.458 | 0.107 |
| `d7a12ff` | 2026-12-15 | 5/5 | 0.0898 | 0.0019 | 50 | 38 | 6 | 0.025 | 0.0005 | 0.001 | 18 | 0.486 | 0.13 |
| `72ac1e6` | 2026-12-15 | 5/5 | 0.0905 | 0.002 | 50 | 38 | 6 | 0.025 | 0.0005 | 0.001 | 18 | 0.487 | 0.13 |
| `0190b2b` | 2026-12-15 | 5/5 | 0.09 | 0.0019 | 50 | 38 | 6 | 0.024 | 0.0005 | 0.001 | 18 | 0.485 | 0.129 |
| `725d165` | 2026-12-15 | 3/3 | 0.09 | 0.0019 | 50 | 38 | 6 | 0.024 | 0.0005 | 0.001 | 18 | 0.486 | 0.13 |
| `9d2b77c` | 2026-12-15 | 5/5 | 0.0898 | 0.002 | 50 | 38 | 6 | 0.025 | 0.0005 | 0.001 | 18 | 0.486 | 0.13 |
| `fe9d8f1` | 2026-12-15 | 5/5 | 0.0899 | 0.002 | 50 | 38 | 6 | 0.025 | 0.0005 | 0.001 | 18 | 0.485 | 0.129 |
| `50acfac` | 2026-12-15 | 3/3 | 0.0899 | 0.0019 | 50 | 38 | 6 | 0.025 | 0.0005 | 0.001 | 18 | 0.485 | 0.129 |

### `test_ac6_002_solicitante_como_unica_persona`

| Campo | Valor |
| --- | --- |
| Salud | 42/100 |
| Última ejecución | 50acfac (2026-12-15 00:09:10) |
| Commits ejecutados | 55 |
| Primer commit PASSED | 8d11c4c (2026-12-14 23:20:41) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC6-002] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC6: Identificación de las personas en sala |
| Descripción del criterio | Identificación de las personas en sala. |
| Descripción del caso de prueba | Solicitante como única persona en sala (verificar que con una sola persona no se exigen acompañantes y la solicitud se registra correctamente) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0479 | 0.0315 | 0.0333 | 0.0389 | 0.0333 | Mediana | 0.0484 | 3 |
| Verificación | 0.0022 | 0.0021 | 0.0022 | 0.00216 | 0.0022 | Mediana | 0.0022 | 100 |
| Consultas DB | 48 | 36 | 36 | 40.9 | 36 | Mediana | 48 | 0 |
| Lectura | 38 | 26 | 26 | 30.9 | 26 | Mediana | 38 | 0 |
| Escritura | 4 | 4 | 4 | 4 | 4 | Mediana | 4 | 100 |
| T. DB total | 0.025 | 0.008 | 0.016 | 0.0177 | 0.016 | Mediana | 0.026 | 10 |
| T. DB prom. | 0.0005 | 0.0002 | 0.0004 | 0.000412 | 0.0004 | Mediana | 0.0005 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 18 | 9 | 9 | 12.7 | ≤2 | Absoluta | 18 | 0 |
| Mem. peak | 0.469 | 0.442 | 0.443 | 0.453 | 0.442 | Mín. especial | 0.469 | 2 |
| Mem. final | 0.114 | 0.091 | 0.093 | 0.101 | 0.091 | Mín. especial | 0.114 | 2 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.<br>✓ Paso 1 ya enviado con el bloque de las 08:10 de la fecha pedible.<br>=================== | ===================<br>✓ Cerrar sesión y limpiar cookies del cliente HTTP.<br>✓ Eliminar la solicitud, el usuario y el área de prueba creados en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Enviar el paso 2 con 1 persona y las filas de acompañantes vacías.<br>✓ Enviar el paso 3 con `acepta_terminos=1`.<br>=================== | ===================<br>✓ Ambos pasos avanzan con `302`.<br>✓ La solicitud se registra con 1 persona y sin acompañantes.<br>=================== |

#### Código del test

_Archivo: `src/solicitudes/tests/test_solicitud_reserva.py` (líneas 1805–1836)_

```python
def test_ac6_002_solicitante_como_unica_persona(fases):
    """[AC6-002] Solicitante como única persona en sala."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        # Paso 1 ya enviado con el bloque de las 08:10 de la fecha pedible.
        fecha = _fecha_base()
        _post_horario(client, fecha, [_bloque(fecha, "08:10")])

    try:
        with fases.ejecucion():
            # Enviar el paso 2 con 1 persona y las filas de acompañantes vacías.
            paso2 = _post_datos(client, personas=1)
            # Enviar el paso 3 con `acepta_terminos=1`.
            paso3 = _post_confirmacion(client)

        with fases.verificacion():
            # Ambos pasos avanzan con `302`.
            assert paso2.status_code == 302 and paso3.status_code == 302
            # La solicitud se registra con 1 persona y sin acompañantes.
            solicitud = Solicitud.objects.get(solicitante=usuario)
            assert solicitud.personas == 1
            assert solicitud.acompanantes.count() == 0
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar la solicitud, el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.0315 | 0.0022 | 36 | 26 | 4 | 0.008 | 0.0002 | 0.001 | 9 | 0.443 | 0.093 |
| `da01bef` | 2026-12-14 | 5/5 | 0.0326 | 0.0021 | 36 | 26 | 4 | 0.013 | 0.0004 | 0.001 | 9 | 0.443 | 0.093 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0333 | 0.0021 | 36 | 26 | 4 | 0.015 | 0.0004 | 0.001 | 9 | 0.443 | 0.093 |
| `48375c8` | 2026-12-14 | 3/3 | 0.0333 | 0.0021 | 36 | 26 | 4 | 0.014 | 0.0004 | 0.001 | 9 | 0.444 | 0.093 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0329 | 0.0021 | 36 | 26 | 4 | 0.014 | 0.0004 | 0.001 | 9 | 0.443 | 0.0925 |
| `b706282` | 2026-12-14 | 5/5 | 0.0327 | 0.0021 | 36 | 26 | 4 | 0.012 | 0.0003 | 0.001 | 9 | 0.442 | 0.092 |
| `e61af05` | 2026-12-14 | 3/3 | 0.0327 | 0.0021 | 36 | 26 | 4 | 0.012 | 0.0003 | 0.001 | 9 | 0.442 | 0.091 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0328 | 0.0022 | 36 | 26 | 4 | 0.016 | 0.0004 | 0.001 | 9 | 0.443 | 0.093 |
| `be6edc7` | 2026-12-14 | 3/3 | 0.0328 | 0.0022 | 36 | 26 | 4 | 0.016 | 0.0004 | 0.001 | 9 | 0.443 | 0.0925 |
| `561bba1` | 2026-12-14 | 5/5 | 0.0332 | 0.0022 | 36 | 26 | 4 | 0.014 | 0.0004 | 0.001 | 9 | 0.442 | 0.092 |
| `d7a12ff` | 2026-12-15 | 5/5 | 0.0484 | 0.0021 | 48 | 38 | 4 | 0.026 | 0.0005 | 0.001 | 18 | 0.467 | 0.113 |
| `72ac1e6` | 2026-12-15 | 5/5 | 0.0471 | 0.0022 | 48 | 38 | 4 | 0.02 | 0.0004 | 0.001 | 18 | 0.467 | 0.112 |
| `0190b2b` | 2026-12-15 | 5/5 | 0.0475 | 0.0022 | 48 | 38 | 4 | 0.023 | 0.0005 | 0.001 | 18 | 0.467 | 0.112 |
| `725d165` | 2026-12-15 | 3/3 | 0.0475 | 0.0022 | 48 | 38 | 4 | 0.023 | 0.0005 | 0.001 | 18 | 0.469 | 0.114 |
| `9d2b77c` | 2026-12-15 | 5/5 | 0.0475 | 0.0022 | 48 | 38 | 4 | 0.024 | 0.0005 | 0.001 | 18 | 0.469 | 0.114 |
| `fe9d8f1` | 2026-12-15 | 5/5 | 0.0479 | 0.0022 | 48 | 38 | 4 | 0.026 | 0.0005 | 0.001 | 18 | 0.469 | 0.114 |
| `50acfac` | 2026-12-15 | 3/3 | 0.0479 | 0.0022 | 48 | 38 | 4 | 0.025 | 0.0005 | 0.001 | 18 | 0.469 | 0.114 |

### `test_ac6_004_datos_de_acompanante_incompletos_o_invalidos`

| Campo | Valor |
| --- | --- |
| Salud | 65/100 |
| Última ejecución | 50acfac (2026-12-15 00:09:10) |
| Commits ejecutados | 55 |
| Primer commit PASSED | 8d11c4c (2026-12-14 23:20:41) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC6-004] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC6: Identificación de las personas en sala |
| Descripción del criterio | Identificación de las personas en sala. |
| Descripción del caso de prueba | Datos de acompañante incompletos o inválidos (garantizar que se exigen nombre y correo válidos para cada acompañante, indicando qué dato falta en cada caso) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.134 | 0.11 | 0.121 | 0.125 | 0.121 | Mediana | 0.136 | 16 |
| Verificación | 0.0076 | 0.007 | 0.0074 | 0.00732 | 0.0074 | Mediana | 0.0076 | 100 |
| Consultas DB | 38 | 23 | 26 | 30.8 | 26 | Mediana | 38 | 0 |
| Lectura | 38 | 23 | 26 | 30.8 | 26 | Mediana | 38 | 0 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.025 | 0.013 | 0.018 | 0.0196 | 0.018 | Mediana | 0.028 | 30 |
| T. DB prom. | 0.0007 | 0.0005 | 0.0006 | 0.000635 | 0.0006 | Mediana | 0.0007 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 25 | 15 | 17 | 20.2 | ≤2 | Absoluta | 25 | 0 |
| Mem. peak | 1.09 | 1.03 | 1.09 | 1.1 | 1.09 | Mediana | 1.15 | 100 |
| Mem. final | 1.05 | 0.99 | 1.05 | 1.06 | 1.05 | Mediana | 1.1 | 100 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.<br>✓ Paso 1 ya enviado con el bloque de las 08:10 de la fecha pedible.<br>✓ Acompañante y error esperado: sin nombre → `"Falta el nombre de esta persona."`, sin correo → `"Falta el correo de esta persona."`, correo `"camila.rojas"` → `"Introduzca una dirección de correo electrónico válida."`.<br>=================== | ===================<br>✓ Cerrar sesión y limpiar cookies del cliente HTTP.<br>✓ Eliminar el usuario y el área de prueba creados en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Enviar el paso 2 con 2 personas y cada acompañante incompleto o inválido.<br>✓ Realizar `GET` a `/solicitar/?paso=3`.<br>=================== | ===================<br>✓ Cada envío retorna `200 OK` sin avanzar<br>✓ y muestra su error esperado junto a la fila del acompañante.<br>✓ El paso 3 no es accesible: redirige con `302` a `/solicitar/?paso=2`.<br>=================== |

#### Código del test

_Archivo: `src/solicitudes/tests/test_solicitud_reserva.py` (líneas 1881–1920)_

```python
def test_ac6_004_datos_de_acompanante_incompletos_o_invalidos(fases):
    """[AC6-004] Datos de acompañante incompletos o inválidos."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        # Paso 1 ya enviado con el bloque de las 08:10 de la fecha pedible.
        fecha = _fecha_base()
        _post_horario(client, fecha, [_bloque(fecha, "08:10")])
        # Acompañante y error esperado: sin nombre → `"Falta el nombre de esta persona."`, sin correo → `"Falta el correo de esta persona."`, correo `"camila.rojas"` → `"Introduzca una dirección de correo electrónico válida."`.
        casos = [
            (("", "camila.rojas@uach.cl"), "Falta el nombre de esta persona."),
            (("Camila Rojas", ""), "Falta el correo de esta persona."),
            (("Camila Rojas", "camila.rojas"), "Introduzca una dirección de correo electrónico válida."),
        ]

    try:
        with fases.ejecucion():
            # Enviar el paso 2 con 2 personas y cada acompañante incompleto o inválido.
            respuestas = [(_post_datos(client, personas=2, acompanantes=[fila]), mensaje) for fila, mensaje in casos]
            # Realizar `GET` a `/solicitar/?paso=3`.
            avance = client.get(_url("solicitar", paso=3))

        with fases.verificacion():
            for response, mensaje in respuestas:
                # Cada envío retorna `200 OK` sin avanzar
                assert response.status_code == 200, mensaje
                # y muestra su error esperado junto a la fila del acompañante.
                assert mensaje in _errores(_dom(response)), mensaje
            # El paso 3 no es accesible: redirige con `302` a `/solicitar/?paso=2`.
            assert avance.status_code == 302
            assert avance["Location"] == "/solicitar/?paso=2"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.11 | 0.007 | 23 | 23 | 0 | 0.013 | 0.0006 | 0.001 | 15 | 1.03 | 0.99 |
| `da01bef` | 2026-12-14 | 5/5 | 0.118 | 0.007 | 26 | 26 | 0 | 0.015 | 0.0006 | 0.001 | 17 | 1.08 | 1.03 |
| `29a9106` | 2026-12-14 | 5/5 | 0.119 | 0.007 | 26 | 26 | 0 | 0.016 | 0.0006 | 0.001 | 17 | 1.08 | 1.04 |
| `48375c8` | 2026-12-14 | 3/3 | 0.119 | 0.007 | 26 | 26 | 0 | 0.016 | 0.0006 | 0.001 | 17 | 1.08 | 1.04 |
| `b906a21` | 2026-12-14 | 3/3 | 0.119 | 0.007 | 26 | 26 | 0 | 0.016 | 0.0006 | 0.001 | 17 | 1.08 | 1.04 |
| `b706282` | 2026-12-14 | 5/5 | 0.119 | 0.007 | 26 | 26 | 0 | 0.013 | 0.0005 | 0.001 | 17 | 1.08 | 1.04 |
| `e61af05` | 2026-12-14 | 5/5 | 0.12 | 0.0074 | 26 | 26 | 0 | 0.016 | 0.0006 | 0.001 | 17 | 1.11 | 1.07 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.12 | 0.0074 | 26 | 26 | 0 | 0.015 | 0.0006 | 0.001 | 17 | 1.11 | 1.07 |
| `be6edc7` | 2026-12-14 | 5/5 | 0.121 | 0.0074 | 26 | 26 | 0 | 0.018 | 0.0007 | 0.001 | 17 | 1.11 | 1.07 |
| `561bba1` | 2026-12-14 | 5/5 | 0.121 | 0.0075 | 26 | 26 | 0 | 0.018 | 0.0007 | 0.001 | 17 | 1.12 | 1.08 |
| `d7a12ff` | 2026-12-15 | 5/5 | 0.136 | 0.0073 | 38 | 38 | 0 | 0.025 | 0.0007 | 0.001 | 25 | 1.14 | 1.1 |
| `72ac1e6` | 2026-12-15 | 5/5 | 0.135 | 0.0074 | 38 | 38 | 0 | 0.026 | 0.0007 | 0.001 | 25 | 1.14 | 1.1 |
| `0190b2b` | 2026-12-15 | 5/5 | 0.136 | 0.0076 | 38 | 38 | 0 | 0.024 | 0.0006 | 0.001 | 25 | 1.15 | 1.1 |
| `725d165` | 2026-12-15 | 3/3 | 0.136 | 0.0076 | 38 | 38 | 0 | 0.024 | 0.0006 | 0.001 | 25 | 1.14 | 1.1 |
| `9d2b77c` | 2026-12-15 | 5/5 | 0.133 | 0.0076 | 38 | 38 | 0 | 0.028 | 0.0007 | 0.001 | 25 | 1.09 | 1.04 |
| `fe9d8f1` | 2026-12-15 | 5/5 | 0.134 | 0.0076 | 38 | 38 | 0 | 0.025 | 0.0007 | 0.001 | 25 | 1.09 | 1.05 |
| `50acfac` | 2026-12-15 | 3/3 | 0.134 | 0.0076 | 38 | 38 | 0 | 0.025 | 0.0007 | 0.001 | 25 | 1.09 | 1.05 |

### `test_ac6_005_acompanantes_duplicados_o_coincidentes`

| Campo | Valor |
| --- | --- |
| Salud | 65/100 |
| Última ejecución | 50acfac (2026-12-15 00:09:10) |
| Commits ejecutados | 55 |
| Primer commit PASSED | 8d11c4c (2026-12-14 23:20:41) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC6-005] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC6: Identificación de las personas en sala |
| Descripción del criterio | Identificación de las personas en sala. |
| Descripción del caso de prueba | Acompañantes duplicados o coincidentes con el solicitante (impedir identificar dos veces a la misma persona, ya sea repitiendo un correo, con distinta capitalización, o incluyendo el correo del propio solicitante) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.133 | 0.109 | 0.12 | 0.125 | 0.12 | Mediana | 0.136 | 17 |
| Verificación | 0.0077 | 0.007 | 0.0074 | 0.00736 | 0.0074 | Mediana | 0.0077 | 100 |
| Consultas DB | 38 | 23 | 26 | 30.8 | 26 | Mediana | 38 | 0 |
| Lectura | 38 | 23 | 26 | 30.8 | 26 | Mediana | 38 | 0 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.025 | 0.013 | 0.018 | 0.0203 | 0.018 | Mediana | 0.029 | 36 |
| T. DB prom. | 0.0007 | 0.0005 | 0.0007 | 0.000665 | 0.0007 | Mediana | 0.0008 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 25 | 15 | 17 | 20.2 | ≤2 | Absoluta | 25 | 0 |
| Mem. peak | 1.08 | 1.01 | 1.08 | 1.09 | 1.08 | Mediana | 1.14 | 100 |
| Mem. final | 1.04 | 0.974 | 1.04 | 1.04 | 1.04 | Mediana | 1.09 | 100 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Área activa `"Comunicación Audiovisual"` y solicitante (`solicitante@uach.cl`) asociado solo a ella, con sesión iniciada.<br>✓ Paso 1 ya enviado con el bloque de las 08:10 de la fecha pedible.<br>✓ Acompañantes y error esperado: el mismo correo dos veces y el mismo correo con distinta capitalización → `"Hay un correo repetido entre los acompañantes."`; el correo del solicitante con otra capitalización → `"Tu propio correo ya está incluido: eres parte de la cuenta de personas."`.<br>=================== | ===================<br>✓ Cerrar sesión y limpiar cookies del cliente HTTP.<br>✓ Eliminar el usuario y el área de prueba creados en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Enviar el paso 2 con 3 personas y cada par de acompañantes.<br>✓ Realizar `GET` a `/solicitar/?paso=3`.<br>=================== | ===================<br>✓ Cada envío retorna `200 OK` sin avanzar<br>✓ y muestra su error esperado.<br>✓ El paso 3 no es accesible: redirige con `302` a `/solicitar/?paso=2`.<br>=================== |

#### Código del test

_Archivo: `src/solicitudes/tests/test_solicitud_reserva.py` (líneas 1923–1964)_

```python
def test_ac6_005_acompanantes_duplicados_o_coincidentes(fases):
    """[AC6-005] Acompañantes duplicados o coincidentes con el solicitante."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante (`solicitante@uach.cl`) asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        # Paso 1 ya enviado con el bloque de las 08:10 de la fecha pedible.
        fecha = _fecha_base()
        _post_horario(client, fecha, [_bloque(fecha, "08:10")])
        repetido = "Hay un correo repetido entre los acompañantes."
        # Acompañantes y error esperado: el mismo correo dos veces y el mismo correo con distinta capitalización → `"Hay un correo repetido entre los acompañantes."`; el correo del solicitante con otra capitalización → `"Tu propio correo ya está incluido: eres parte de la cuenta de personas."`.
        casos = [
            ([("Camila Rojas", "camila.rojas@uach.cl"), ("Camila R.", "camila.rojas@uach.cl")], repetido),
            ([("Camila Rojas", "camila.rojas@uach.cl"), ("Camila R.", "Camila.Rojas@UACH.cl")], repetido),
            ([("Camila Rojas", "camila.rojas@uach.cl"), ("Yo mismo", "Solicitante@UACH.cl")],
             "Tu propio correo ya está incluido: eres parte de la cuenta de personas."),
        ]

    try:
        with fases.ejecucion():
            # Enviar el paso 2 con 3 personas y cada par de acompañantes.
            respuestas = [(_post_datos(client, personas=3, acompanantes=filas), mensaje) for filas, mensaje in casos]
            # Realizar `GET` a `/solicitar/?paso=3`.
            avance = client.get(_url("solicitar", paso=3))

        with fases.verificacion():
            for response, mensaje in respuestas:
                # Cada envío retorna `200 OK` sin avanzar
                assert response.status_code == 200, mensaje
                # y muestra su error esperado.
                assert mensaje in _errores(_dom(response)), mensaje
            # El paso 3 no es accesible: redirige con `302` a `/solicitar/?paso=2`.
            assert avance.status_code == 302
            assert avance["Location"] == "/solicitar/?paso=2"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.109 | 0.0071 | 23 | 23 | 0 | 0.013 | 0.0006 | 0.001 | 15 | 1.01 | 0.974 |
| `da01bef` | 2026-12-14 | 5/5 | 0.118 | 0.007 | 26 | 26 | 0 | 0.017 | 0.0007 | 0.001 | 17 | 1.06 | 1.02 |
| `29a9106` | 2026-12-14 | 5/5 | 0.117 | 0.0071 | 26 | 26 | 0 | 0.016 | 0.0006 | 0.001 | 17 | 1.06 | 1.02 |
| `48375c8` | 2026-12-14 | 3/3 | 0.117 | 0.0071 | 26 | 26 | 0 | 0.016 | 0.0006 | 0.001 | 17 | 1.06 | 1.02 |
| `b906a21` | 2026-12-14 | 3/3 | 0.117 | 0.0071 | 26 | 26 | 0 | 0.016 | 0.0006 | 0.001 | 17 | 1.06 | 1.02 |
| `b706282` | 2026-12-14 | 5/5 | 0.118 | 0.007 | 26 | 26 | 0 | 0.014 | 0.0005 | 0.001 | 17 | 1.06 | 1.02 |
| `e61af05` | 2026-12-14 | 5/5 | 0.119 | 0.0074 | 26 | 26 | 0 | 0.018 | 0.0007 | 0.001 | 17 | 1.1 | 1.05 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.12 | 0.0073 | 26 | 26 | 0 | 0.018 | 0.0007 | 0.001 | 17 | 1.1 | 1.05 |
| `be6edc7` | 2026-12-14 | 5/5 | 0.121 | 0.0074 | 26 | 26 | 0 | 0.016 | 0.0006 | 0.001 | 17 | 1.1 | 1.06 |
| `561bba1` | 2026-12-14 | 5/5 | 0.12 | 0.0074 | 26 | 26 | 0 | 0.017 | 0.0007 | 0.001 | 17 | 1.11 | 1.06 |
| `d7a12ff` | 2026-12-15 | 5/5 | 0.136 | 0.0074 | 38 | 38 | 0 | 0.029 | 0.0008 | 0.001 | 25 | 1.13 | 1.08 |
| `72ac1e6` | 2026-12-15 | 5/5 | 0.136 | 0.0074 | 38 | 38 | 0 | 0.026 | 0.0007 | 0.001 | 25 | 1.13 | 1.08 |
| `0190b2b` | 2026-12-15 | 5/5 | 0.135 | 0.0077 | 38 | 38 | 0 | 0.027 | 0.0007 | 0.001 | 25 | 1.14 | 1.09 |
| `725d165` | 2026-12-15 | 3/3 | 0.135 | 0.0077 | 38 | 38 | 0 | 0.027 | 0.0007 | 0.001 | 25 | 1.13 | 1.08 |
| `9d2b77c` | 2026-12-15 | 5/5 | 0.134 | 0.0077 | 38 | 38 | 0 | 0.025 | 0.0007 | 0.001 | 25 | 1.08 | 1.03 |
| `fe9d8f1` | 2026-12-15 | 5/5 | 0.133 | 0.0077 | 38 | 38 | 0 | 0.025 | 0.0007 | 0.001 | 25 | 1.08 | 1.04 |
| `50acfac` | 2026-12-15 | 3/3 | 0.133 | 0.0077 | 38 | 38 | 0 | 0.025 | 0.0007 | 0.001 | 25 | 1.08 | 1.04 |

### `test_ac6_006_limite_maximo_de_personas_y_acompanantes`

| Campo | Valor |
| --- | --- |
| Salud | 72/100 |
| Última ejecución | 50acfac (2026-12-15 00:09:10) |
| Commits ejecutados | 55 |
| Primer commit PASSED | 8d11c4c (2026-12-14 23:20:41) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC6-006] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC6: Identificación de las personas en sala |
| Descripción del criterio | Identificación de las personas en sala. |
| Descripción del caso de prueba | Límite máximo de personas y acompañantes (asegurar que no se pueden registrar más personas que el máximo permitido, aun manipulando la cantidad de filas del formulario) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.157 | 0.126 | 0.136 | 0.144 | 0.136 | Mediana | 0.161 | 17 |
| Verificación | 0.0078 | 0.0073 | 0.0076 | 0.00756 | 0.0076 | Mediana | 0.0078 | 100 |
| Consultas DB | 74 | 52 | 54 | 62.1 | 54 | Mediana | 74 | 0 |
| Lectura | 60 | 38 | 40 | 48.1 | 40 | Mediana | 60 | 0 |
| Escritura | 8 | 8 | 8 | 8 | 8 | Mediana | 8 | 100 |
| T. DB total | 0.021 | 0.014 | 0.023 | 0.0266 | 0.023 | Mediana | 0.041 | 100 |
| T. DB prom. | 0.0003 | 0.0003 | 0.0004 | 0.000424 | 0.0004 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 37 | 19 | 20 | 26.9 | ≤2 | Absoluta | 37 | 0 |
| Mem. peak | 1.43 | 1.36 | 1.43 | 1.43 | 1.43 | Mediana | 1.48 | 100 |
| Mem. final | 1.06 | 1 | 1.06 | 1.07 | 1.06 | Mediana | 1.11 | 100 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.<br>✓ Paso 1 ya enviado con el bloque de las 08:10 de la fecha pedible.<br>✓ Cinco acompañantes distintos (`persona1@uach.cl` … `persona5@uach.cl`).<br>=================== | ===================<br>✓ Cerrar sesión y limpiar cookies del cliente HTTP.<br>✓ Eliminar la solicitud, el usuario y el área de prueba creados en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Enviar el paso 2 con 6 personas y 5 acompañantes en 5 filas.<br>✓ Enviar el paso 2 con 5 personas y 5 acompañantes en 5 filas (formulario manipulado).<br>✓ Enviar el paso 2 con 5 personas y 4 acompañantes (el máximo).<br>✓ Enviar el paso 3 con `acepta_terminos=1`.<br>=================== | ===================<br>✓ Con 6 personas retorna `200 OK` con el error `"Como máximo 5 personas en sala."`.<br>✓ Con 5 filas de acompañantes retorna `200 OK` con el error `"Por favor, envíe 4 formularios como máximo."`.<br>✓ Con 5 personas y 4 acompañantes avanza con `302`.<br>✓ La solicitud registrada tiene 5 personas y 4 acompañantes.<br>=================== |

#### Código del test

_Archivo: `src/solicitudes/tests/test_solicitud_reserva.py` (líneas 1967–2010)_

```python
def test_ac6_006_limite_maximo_de_personas_y_acompanantes(fases):
    """[AC6-006] Límite máximo de personas y acompañantes."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        # Paso 1 ya enviado con el bloque de las 08:10 de la fecha pedible.
        fecha = _fecha_base()
        _post_horario(client, fecha, [_bloque(fecha, "08:10")])
        # Cinco acompañantes distintos (`persona1@uach.cl` … `persona5@uach.cl`).
        cinco = [(f"Persona {i}", f"persona{i}@uach.cl") for i in range(1, 6)]

    try:
        with fases.ejecucion():
            # Enviar el paso 2 con 6 personas y 5 acompañantes en 5 filas.
            seis = _post_datos(client, personas=6, acompanantes=cinco, total_filas=5)
            # Enviar el paso 2 con 5 personas y 5 acompañantes en 5 filas (formulario manipulado).
            filas_de_mas = _post_datos(client, personas=5, acompanantes=cinco, total_filas=5)
            # Enviar el paso 2 con 5 personas y 4 acompañantes (el máximo).
            maximo = _post_datos(client, personas=5, acompanantes=cinco[:4])
            # Enviar el paso 3 con `acepta_terminos=1`.
            _post_confirmacion(client)

        with fases.verificacion():
            # Con 6 personas retorna `200 OK` con el error `"Como máximo 5 personas en sala."`.
            assert seis.status_code == 200
            assert "Como máximo 5 personas en sala." in _errores(_dom(seis))
            # Con 5 filas de acompañantes retorna `200 OK` con el error `"Por favor, envíe 4 formularios como máximo."`.
            assert filas_de_mas.status_code == 200
            assert "Por favor, envíe 4 formularios como máximo." in _errores(_dom(filas_de_mas))
            # Con 5 personas y 4 acompañantes avanza con `302`.
            assert maximo.status_code == 302
            # La solicitud registrada tiene 5 personas y 4 acompañantes.
            solicitud = Solicitud.objects.get(solicitante=usuario)
            assert solicitud.personas == 5
            assert solicitud.acompanantes.count() == 4
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar la solicitud, el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.126 | 0.0074 | 52 | 38 | 8 | 0.014 | 0.0003 | 0.001 | 19 | 1.36 | 1 |
| `da01bef` | 2026-12-14 | 5/5 | 0.134 | 0.0073 | 54 | 40 | 8 | 0.023 | 0.0004 | 0.001 | 20 | 1.4 | 1.04 |
| `29a9106` | 2026-12-14 | 5/5 | 0.135 | 0.0073 | 54 | 40 | 8 | 0.028 | 0.0005 | 0.001 | 20 | 1.41 | 1.04 |
| `48375c8` | 2026-12-14 | 3/3 | 0.135 | 0.0073 | 54 | 40 | 8 | 0.019 | 0.0004 | 0.001 | 20 | 1.41 | 1.04 |
| `b906a21` | 2026-12-14 | 3/3 | 0.135 | 0.0073 | 54 | 40 | 8 | 0.019 | 0.0004 | 0.001 | 20 | 1.41 | 1.05 |
| `b706282` | 2026-12-14 | 5/5 | 0.133 | 0.0073 | 54 | 40 | 8 | 0.018 | 0.0003 | 0.001 | 20 | 1.41 | 1.04 |
| `e61af05` | 2026-12-14 | 5/5 | 0.135 | 0.0077 | 54 | 40 | 8 | 0.021 | 0.0004 | 0.001 | 20 | 1.43 | 1.07 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.136 | 0.0076 | 54 | 40 | 8 | 0.025 | 0.0005 | 0.001 | 20 | 1.43 | 1.07 |
| `be6edc7` | 2026-12-14 | 5/5 | 0.136 | 0.0077 | 54 | 40 | 8 | 0.021 | 0.0004 | 0.001 | 20 | 1.44 | 1.08 |
| `561bba1` | 2026-12-14 | 5/5 | 0.135 | 0.0076 | 54 | 40 | 8 | 0.024 | 0.0004 | 0.001 | 20 | 1.44 | 1.08 |
| `d7a12ff` | 2026-12-15 | 5/5 | 0.161 | 0.0077 | 74 | 60 | 8 | 0.039 | 0.0005 | 0.001 | 37 | 1.48 | 1.11 |
| `72ac1e6` | 2026-12-15 | 5/5 | 0.16 | 0.0076 | 74 | 60 | 8 | 0.04 | 0.0005 | 0.001 | 37 | 1.48 | 1.11 |
| `0190b2b` | 2026-12-15 | 5/5 | 0.161 | 0.0078 | 74 | 60 | 8 | 0.041 | 0.0006 | 0.001 | 37 | 1.48 | 1.11 |
| `725d165` | 2026-12-15 | 3/3 | 0.161 | 0.0077 | 74 | 60 | 8 | 0.039 | 0.0005 | 0.001 | 37 | 1.48 | 1.11 |
| `9d2b77c` | 2026-12-15 | 5/5 | 0.158 | 0.0076 | 74 | 60 | 8 | 0.039 | 0.0005 | 0.001 | 37 | 1.43 | 1.06 |
| `fe9d8f1` | 2026-12-15 | 5/5 | 0.157 | 0.0078 | 74 | 60 | 8 | 0.021 | 0.0003 | 0.001 | 37 | 1.43 | 1.06 |
| `50acfac` | 2026-12-15 | 3/3 | 0.157 | 0.0078 | 74 | 60 | 8 | 0.021 | 0.0003 | 0.001 | 37 | 1.43 | 1.06 |

### `test_ac6_007_identificacion_disponible_para_el_validador`

| Campo | Valor |
| --- | --- |
| Salud | 80/100 |
| Última ejecución | 50acfac (2026-12-15 00:09:10) |
| Commits ejecutados | 55 |
| Primer commit PASSED | 8d11c4c (2026-12-14 23:20:41) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC6-007] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC6: Identificación de las personas en sala |
| Descripción del criterio | Identificación de las personas en sala. |
| Descripción del caso de prueba | Identificación disponible para el validador (verificar que el validador puede ver quiénes estarán en sala al revisar la solicitud) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0656 | 0.0543 | 0.0585 | 0.0609 | 0.0585 | Mediana | 0.0685 | 100 |
| Verificación | 0.0011 | 0.0011 | 0.0011 | 0.00114 | 0.0011 | Mediana | 0.0012 | 100 |
| Consultas DB | 52 | 44 | 44 | 47.3 | 44 | Mediana | 52 | 0 |
| Lectura | 43 | 35 | 35 | 38.3 | 35 | Mediana | 43 | 0 |
| Escritura | 5 | 5 | 5 | 5 | 5 | Mediana | 5 | 100 |
| T. DB total | 0.018 | 0.016 | 0.019 | 0.0197 | 0.019 | Mediana | 0.026 | 100 |
| T. DB prom. | 0.0003 | 0.0003 | 0.0004 | 0.000418 | 0.0004 | Mediana | 0.0005 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.002 | 0.00188 | 0.002 | Mediana | 0.002 | 100 |
| Duplicadas (abs.) | 11 | 6 | 6 | 8.06 | ≤2 | Absoluta | 11 | 0 |
| Mem. peak | 0.779 | 0.732 | 0.778 | 0.772 | 0.778 | Mediana | 0.819 | 100 |
| Mem. final | 0.442 | 0.427 | 0.442 | 0.451 | 0.442 | Mediana | 0.487 | 100 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Área activa `"Comunicación Audiovisual"` y solicitante `"Ana Pérez"` asociado solo a ella, con sesión iniciada.<br>✓ Asistente en el paso 3 con 3 personas y los acompañantes `"Camila Rojas"` y `"Pedro Soto"`.<br>✓ Validador (`validador@uach.cl`) con sesión iniciada en otro cliente HTTP.<br>=================== | ===================<br>✓ Cerrar sesión y limpiar cookies de ambos clientes HTTP.<br>✓ Eliminar la solicitud, los usuarios y el área de prueba creados en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Enviar el paso 3 con `acepta_terminos=1`.<br>✓ Con el validador, realizar `GET` a `/validador/` y leer los datos del panel.<br>=================== | ===================<br>✓ El validador ve al encargado `"Ana Pérez"`,<br>✓ la cantidad de personas `3`<br>✓ y a los acompañantes `"Camila Rojas"` y `"Pedro Soto"`.<br>=================== |

#### Código del test

_Archivo: `src/solicitudes/tests/test_solicitud_reserva.py` (líneas 2013–2053)_

```python
def test_ac6_007_identificacion_disponible_para_el_validador(fases):
    """[AC6-007] Identificación disponible para el validador."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante `"Ana Pérez"` asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area], nombre="Ana", apellido="Pérez")
        client = _cliente(usuario)
        # Asistente en el paso 3 con 3 personas y los acompañantes `"Camila Rojas"` y `"Pedro Soto"`.
        fecha = _fecha_base()
        _preparar_confirmacion(client, fecha, [_bloque(fecha, "08:10")], personas=3, acompanantes=[
            ("Camila Rojas", "camila.rojas@uach.cl"), ("Pedro Soto", "pedro.soto@uach.cl"),
        ])
        # Validador (`validador@uach.cl`) con sesión iniciada en otro cliente HTTP.
        validador = _crear_usuario("validador@uach.cl", roles=[Rol.VALIDADOR])
        client_validador = _cliente(validador)

    try:
        with fases.ejecucion():
            # Enviar el paso 3 con `acepta_terminos=1`.
            _post_confirmacion(client)
            # Con el validador, realizar `GET` a `/validador/` y leer los datos del panel.
            datos = _datos_panel(client_validador.get(reverse("panel_validador")))

        with fases.verificacion():
            solicitud = Solicitud.objects.get(solicitante=usuario)
            entrada = next((s for s in datos["solicitudes"] if s["id"] == solicitud.id), None)
            assert entrada is not None
            # El validador ve al encargado `"Ana Pérez"`,
            assert entrada["encargado"]["nombre"] == "Ana Pérez"
            # la cantidad de personas `3`
            assert entrada["personas"] == 3
            # y a los acompañantes `"Camila Rojas"` y `"Pedro Soto"`.
            assert sorted(a["nombre"] for a in entrada["acompanantes"]) == ["Camila Rojas", "Pedro Soto"]
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de ambos clientes HTTP.
            for c in (client, client_validador):
                c.logout()
                c.cookies.clear()
            # Eliminar la solicitud, los usuarios y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario, validador], areas=[area])
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.0543 | 0.0011 | 44 | 35 | 5 | 0.017 | 0.0004 | 0.002 | 6 | 0.732 | 0.427 |
| `da01bef` | 2026-12-14 | 5/5 | 0.0556 | 0.0012 | 44 | 35 | 5 | 0.021 | 0.0005 | 0.002 | 6 | 0.737 | 0.43 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0551 | 0.0012 | 44 | 35 | 5 | 0.017 | 0.0004 | 0.002 | 6 | 0.74 | 0.43 |
| `48375c8` | 2026-12-14 | 3/3 | 0.0551 | 0.0012 | 44 | 35 | 5 | 0.017 | 0.0004 | 0.002 | 6 | 0.74 | 0.43 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0547 | 0.0012 | 44 | 35 | 5 | 0.016 | 0.0004 | 0.002 | 6 | 0.74 | 0.43 |
| `b706282` | 2026-12-14 | 5/5 | 0.0578 | 0.0011 | 44 | 35 | 5 | 0.019 | 0.0004 | 0.002 | 6 | 0.751 | 0.439 |
| `e61af05` | 2026-12-14 | 5/5 | 0.058 | 0.0011 | 44 | 35 | 5 | 0.019 | 0.0004 | 0.002 | 6 | 0.776 | 0.455 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0578 | 0.0012 | 44 | 35 | 5 | 0.021 | 0.0005 | 0.002 | 6 | 0.778 | 0.457 |
| `be6edc7` | 2026-12-14 | 5/5 | 0.0585 | 0.0012 | 44 | 35 | 5 | 0.017 | 0.0004 | 0.002 | 6 | 0.785 | 0.464 |
| `561bba1` | 2026-12-14 | 5/5 | 0.0594 | 0.0011 | 44 | 35 | 5 | 0.02 | 0.0005 | 0.002 | 6 | 0.784 | 0.463 |
| `d7a12ff` | 2026-12-15 | 5/5 | 0.0681 | 0.0011 | 52 | 43 | 5 | 0.023 | 0.0004 | 0.002 | 11 | 0.793 | 0.469 |
| `72ac1e6` | 2026-12-15 | 5/5 | 0.068 | 0.0011 | 52 | 43 | 5 | 0.02 | 0.0004 | 0.002 | 11 | 0.792 | 0.468 |
| `0190b2b` | 2026-12-15 | 5/5 | 0.0685 | 0.0011 | 52 | 43 | 5 | 0.026 | 0.0005 | 0.002 | 11 | 0.818 | 0.486 |
| `725d165` | 2026-12-15 | 3/3 | 0.0685 | 0.0011 | 52 | 43 | 5 | 0.024 | 0.0005 | 0.002 | 11 | 0.819 | 0.487 |
| `9d2b77c` | 2026-12-15 | 5/5 | 0.0654 | 0.0012 | 52 | 43 | 5 | 0.022 | 0.0004 | 0.002 | 11 | 0.779 | 0.442 |
| `fe9d8f1` | 2026-12-15 | 5/5 | 0.0656 | 0.0011 | 52 | 43 | 5 | 0.018 | 0.0003 | 0.001 | 11 | 0.778 | 0.441 |
| `50acfac` | 2026-12-15 | 3/3 | 0.0656 | 0.0011 | 52 | 43 | 5 | 0.018 | 0.0003 | 0.001 | 11 | 0.779 | 0.442 |

### `test_ac6_008_robustez_ante_caracteres_maliciosos`

| Campo | Valor |
| --- | --- |
| Salud | 72/100 |
| Última ejecución | 50acfac (2026-12-15 00:09:10) |
| Commits ejecutados | 55 |
| Primer commit PASSED | 8d11c4c (2026-12-14 23:20:41) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC6-008] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC6: Identificación de las personas en sala |
| Descripción del criterio | Identificación de las personas en sala. |
| Descripción del caso de prueba | Robustez ante caracteres especiales o maliciosos en los datos de personas (proteger el resumen, la confirmación y la bandeja de validación frente a intentos básicos de inyección de código) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.101 | 0.0782 | 0.0875 | 0.0919 | 0.0875 | Mediana | 0.103 | 18 |
| Verificación | 0.002 | 0.0019 | 0.002 | 0.00198 | 0.002 | Mediana | 0.0021 | 100 |
| Consultas DB | 71 | 57 | 59 | 63.8 | 59 | Mediana | 71 | 0 |
| Lectura | 63 | 49 | 51 | 55.8 | 51 | Mediana | 63 | 0 |
| Escritura | 4 | 4 | 4 | 4 | 4 | Mediana | 4 | 100 |
| T. DB total | 0.02 | 0.015 | 0.02 | 0.0226 | 0.02 | Mediana | 0.036 | 100 |
| T. DB prom. | 0.0003 | 0.0003 | 0.0003 | 0.000365 | 0.0003 | Mediana | 0.0005 | 100 |
| Consulta lenta | 0.002 | 0.001 | 0.002 | 0.00194 | 0.002 | Mediana | 0.002 | 100 |
| Duplicadas (abs.) | 27 | 17 | 18 | 21.6 | ≤2 | Absoluta | 27 | 0 |
| Mem. peak | 1.11 | 1.03 | 1.11 | 1.11 | 1.11 | Mediana | 1.16 | 100 |
| Mem. final | 0.829 | 0.773 | 0.829 | 0.833 | 0.829 | Mediana | 0.873 | 100 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.<br>✓ Validador (`validador@uach.cl`) con sesión iniciada en otro cliente HTTP.<br>✓ Cargas maliciosas: nombre `"<script>alert('x')</script>"` y motivo `"<img src=x onerror=alert(1)>"`.<br>✓ Paso 1 y paso 2 enviados con esas cargas, 2 personas y el correo `camila.rojas@uach.cl`.<br>=================== | ===================<br>✓ Cerrar sesión y limpiar cookies de ambos clientes HTTP.<br>✓ Eliminar la solicitud, los usuarios y el área de prueba creados en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Realizar `GET` a `/solicitar/?paso=3`.<br>✓ Enviar el paso 3 con `acepta_terminos=1` y leer la confirmación.<br>✓ Con el validador, realizar `GET` a `/validador/`.<br>=================== | ===================<br>✓ Ninguna página contiene las cargas sin escapar.<br>✓ El resumen y la confirmación muestran las cargas escapadas como texto.<br>✓ Los datos se guardan tal como se escribieron.<br>=================== |

#### Código del test

_Archivo: `src/solicitudes/tests/test_solicitud_reserva.py` (líneas 2056–2102)_

```python
def test_ac6_008_robustez_ante_caracteres_maliciosos(fases):
    """[AC6-008] Robustez ante caracteres especiales o maliciosos en los datos de personas."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        # Validador (`validador@uach.cl`) con sesión iniciada en otro cliente HTTP.
        validador = _crear_usuario("validador@uach.cl", roles=[Rol.VALIDADOR])
        client_validador = _cliente(validador)
        # Cargas maliciosas: nombre `"<script>alert('x')</script>"` y motivo `"<img src=x onerror=alert(1)>"`.
        nombre_xss = "<script>alert('x')</script>"
        motivo_xss = "<img src=x onerror=alert(1)>"
        # Paso 1 y paso 2 enviados con esas cargas, 2 personas y el correo `camila.rojas@uach.cl`.
        fecha = _fecha_base()
        _preparar_confirmacion(client, fecha, [_bloque(fecha, "08:10")], motivo=motivo_xss, personas=2,
                               acompanantes=[(nombre_xss, "camila.rojas@uach.cl")])

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/solicitar/?paso=3`.
            resumen = client.get(_url("solicitar", paso=3)).content.decode()
            # Enviar el paso 3 con `acepta_terminos=1` y leer la confirmación.
            envio = _post_confirmacion(client)
            confirmacion = client.get(envio["Location"]).content.decode()
            # Con el validador, realizar `GET` a `/validador/`.
            panel = client_validador.get(reverse("panel_validador")).content.decode()

        with fases.verificacion():
            # Ninguna página contiene las cargas sin escapar.
            for nombre, html in (("resumen", resumen), ("confirmación", confirmacion), ("panel", panel)):
                assert nombre_xss not in html, nombre
                assert motivo_xss not in html, nombre
            # El resumen y la confirmación muestran las cargas escapadas como texto.
            assert "&lt;script&gt;" in resumen and "&lt;script&gt;" in confirmacion
            # Los datos se guardan tal como se escribieron.
            solicitud = Solicitud.objects.get(solicitante=usuario)
            assert solicitud.motivo == motivo_xss
            assert solicitud.acompanantes.get().nombre == nombre_xss
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies de ambos clientes HTTP.
            for c in (client, client_validador):
                c.logout()
                c.cookies.clear()
            # Eliminar la solicitud, los usuarios y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario, validador], areas=[area])
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.0782 | 0.002 | 57 | 49 | 4 | 0.016 | 0.0003 | 0.002 | 17 | 1.03 | 0.773 |
| `da01bef` | 2026-12-14 | 5/5 | 0.0825 | 0.002 | 59 | 51 | 4 | 0.018 | 0.0003 | 0.002 | 18 | 1.07 | 0.807 |
| `29a9106` | 2026-12-14 | 5/5 | 0.085 | 0.0019 | 59 | 51 | 4 | 0.015 | 0.0003 | 0.002 | 18 | 1.07 | 0.814 |
| `48375c8` | 2026-12-14 | 3/3 | 0.085 | 0.0019 | 59 | 51 | 4 | 0.015 | 0.0003 | 0.002 | 18 | 1.08 | 0.815 |
| `b906a21` | 2026-12-14 | 3/3 | 0.085 | 0.0019 | 59 | 51 | 4 | 0.015 | 0.0003 | 0.002 | 18 | 1.08 | 0.815 |
| `b706282` | 2026-12-14 | 5/5 | 0.0847 | 0.002 | 59 | 51 | 4 | 0.024 | 0.0004 | 0.002 | 18 | 1.08 | 0.822 |
| `e61af05` | 2026-12-14 | 5/5 | 0.0849 | 0.0019 | 59 | 51 | 4 | 0.016 | 0.0003 | 0.001 | 18 | 1.12 | 0.84 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0875 | 0.002 | 59 | 51 | 4 | 0.027 | 0.0005 | 0.002 | 18 | 1.12 | 0.84 |
| `be6edc7` | 2026-12-14 | 5/5 | 0.0877 | 0.002 | 59 | 51 | 4 | 0.027 | 0.0005 | 0.002 | 18 | 1.12 | 0.844 |
| `561bba1` | 2026-12-14 | 5/5 | 0.0875 | 0.002 | 59 | 51 | 4 | 0.024 | 0.0004 | 0.002 | 18 | 1.13 | 0.852 |
| `d7a12ff` | 2026-12-15 | 5/5 | 0.102 | 0.0021 | 71 | 63 | 4 | 0.036 | 0.0005 | 0.002 | 27 | 1.14 | 0.855 |
| `72ac1e6` | 2026-12-15 | 5/5 | 0.103 | 0.002 | 71 | 63 | 4 | 0.019 | 0.0003 | 0.002 | 27 | 1.14 | 0.854 |
| `0190b2b` | 2026-12-15 | 5/5 | 0.103 | 0.002 | 71 | 63 | 4 | 0.031 | 0.0004 | 0.002 | 27 | 1.16 | 0.873 |
| `725d165` | 2026-12-15 | 3/3 | 0.103 | 0.002 | 71 | 63 | 4 | 0.031 | 0.0004 | 0.002 | 27 | 1.16 | 0.871 |
| `9d2b77c` | 2026-12-15 | 5/5 | 0.103 | 0.002 | 71 | 63 | 4 | 0.03 | 0.0004 | 0.002 | 27 | 1.11 | 0.823 |
| `fe9d8f1` | 2026-12-15 | 5/5 | 0.101 | 0.002 | 71 | 63 | 4 | 0.02 | 0.0003 | 0.002 | 27 | 1.11 | 0.828 |
| `50acfac` | 2026-12-15 | 3/3 | 0.101 | 0.002 | 71 | 63 | 4 | 0.02 | 0.0003 | 0.002 | 27 | 1.11 | 0.829 |

### `test_ac7_001_vista_mensual_por_defecto`

| Campo | Valor |
| --- | --- |
| Salud | 70/100 |
| Última ejecución | 50acfac (2026-12-15 00:09:10) |
| Commits ejecutados | 55 |
| Primer commit PASSED | dc057b4 (2026-12-14 22:50:11) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC7-001] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC7: Calendario de lunes a viernes con vista mensual |
| Descripción del criterio | El sistema debe permitir al usuario visualizar un calendario de lunes a viernes, con los bloques disponibles según su rol seleccionado. La vista por defecto debe ser mensual; el cliente la pidió explícitamente como herramienta visual principal. |
| Descripción del caso de prueba | Vista mensual por defecto al iniciar la solicitud (confirmar que el primer paso abre un calendario mensual completo, ubicado en el mes de la primera fecha que se puede pedir) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0497 | 0.0345 | 0.0401 | 0.0414 | 0.0401 | Mediana | 0.0497 | 100 |
| Verificación | 0.0003 | 0.0002 | 0.0003 | 0.000297 | 0.0003 | Mediana | 0.0003 | 100 |
| Consultas DB | 19 | 13 | 16 | 15.8 | 13 | Mín. especial | 19 | 0 |
| Lectura | 16 | 10 | 13 | 12.8 | 10 | Mín. especial | 16 | 0 |
| Escritura | 1 | 1 | 1 | 1 | 1 | Mediana | 1 | 100 |
| T. DB total | 0.009 | 0.005 | 0.0085 | 0.00836 | 0.0085 | Mediana | 0.011 | 100 |
| T. DB prom. | 0.0005 | 0.0004 | 0.0005 | 0.000525 | 0.0005 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 2 | 1 | 2 | 1.61 | ≤2 | Absoluta | 2 | 100 |
| Mem. peak | 0.982 | 0.881 | 0.937 | 0.945 | 0.937 | Mediana | 1.03 | 50 |
| Mem. final | 0.79 | 0.681 | 0.738 | 0.748 | 0.738 | Mediana | 0.836 | 47 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.<br>✓ Primera fecha pedible (`fecha_minima`).<br>=================== | ===================<br>✓ Cerrar sesión y limpiar cookies del cliente HTTP.<br>✓ Eliminar el usuario y el área de prueba creados en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Realizar `GET` a `/solicitar/` y parsear el calendario.<br>=================== | ===================<br>✓ La respuesta retorna `200 OK`.<br>✓ El encabezado del calendario muestra `"<Mes> <año>"` de la primera fecha pedible.<br>✓ La grilla contiene todos los días de ese mes, y solo de ese mes.<br>✓ La primera fecha pedible es seleccionable.<br>=================== |

#### Código del test

_Archivo: `src/solicitudes/tests/test_solicitud_reserva.py` (líneas 2144–2178)_

```python
def test_ac7_001_vista_mensual_por_defecto(fases):
    """[AC7-001] Vista mensual por defecto al iniciar la solicitud."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        # Primera fecha pedible (`fecha_minima`).
        fecha_minima = _fecha_base()

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/solicitar/` y parsear el calendario.
            response = client.get(reverse("solicitar"))
            raiz = _dom(response)
            celdas = _celdas(raiz)

        with fases.verificacion():
            # La respuesta retorna `200 OK`.
            assert response.status_code == 200
            # El encabezado del calendario muestra `"<Mes> <año>"` de la primera fecha pedible.
            assert _mes_actual(raiz) == f"{MESES_TITULO[fecha_minima.month - 1]} {fecha_minima.year}"
            # La grilla contiene todos los días de ese mes, y solo de ese mes.
            _, dias_mes = calendar.monthrange(fecha_minima.year, fecha_minima.month)
            esperadas = {date(fecha_minima.year, fecha_minima.month, d).isoformat() for d in range(1, dias_mes + 1)}
            assert set(celdas) == esperadas
            # La primera fecha pedible es seleccionable.
            assert _seleccionable(celdas.get(fecha_minima.isoformat()))
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-12-14 | 5/5 | 0.0362 | 0.0003 | 16 | 13 | 1 | 0.008 | 0.0005 | 0.001 | 2 | 0.882 | 0.683 |
| `23d383d` | 2026-12-14 | 5/5 | 0.0364 | 0.0003 | 16 | 13 | 1 | 0.008 | 0.0005 | 0.001 | 2 | 0.884 | 0.685 |
| `b7b9a84` | 2026-12-14 | 5/5 | 0.0362 | 0.0003 | 16 | 13 | 1 | 0.008 | 0.0005 | 0.001 | 2 | 0.881 | 0.683 |
| `78208b6` | 2026-12-14 | 5/5 | 0.0345 | 0.0002 | 13 | 10 | 1 | 0.006 | 0.0005 | 0.001 | 1 | 0.882 | 0.681 |
| `124ae67` | 2026-12-14 | 5/5 | 0.0352 | 0.0003 | 13 | 10 | 1 | 0.008 | 0.0006 | 0.001 | 1 | 0.882 | 0.681 |
| `73fdaab` | 2026-12-14 | 5/5 | 0.0355 | 0.0003 | 13 | 10 | 1 | 0.006 | 0.0005 | 0.001 | 1 | 0.887 | 0.685 |
| `4ce86c7` | 2026-12-14 | 5/5 | 0.0357 | 0.0003 | 13 | 10 | 1 | 0.007 | 0.0005 | 0.001 | 1 | 0.885 | 0.684 |
| `c199a04` | 2026-12-14 | 3/3 | 0.0357 | 0.0003 | 13 | 10 | 1 | 0.007 | 0.0005 | 0.001 | 1 | 0.887 | 0.685 |
| `9e699cd` | 2026-12-14 | 3/3 | 0.0357 | 0.0003 | 13 | 10 | 1 | 0.007 | 0.0005 | 0.001 | 1 | 0.886 | 0.685 |
| `09db5d1` | 2026-12-14 | 5/5 | 0.036 | 0.0003 | 13 | 10 | 1 | 0.007 | 0.0005 | 0.001 | 1 | 0.901 | 0.703 |
| `528b490` | 2026-12-14 | 3/3 | 0.036 | 0.0003 | 13 | 10 | 1 | 0.007 | 0.0005 | 0.001 | 1 | 0.901 | 0.702 |
| `45106e9` | 2026-12-14 | 3/3 | 0.036 | 0.0003 | 13 | 10 | 1 | 0.007 | 0.0005 | 0.001 | 1 | 0.901 | 0.702 |
| `27d62e3` | 2026-12-14 | 3/3 | 0.036 | 0.0003 | 13 | 10 | 1 | 0.005 | 0.0004 | 0.001 | 1 | 0.901 | 0.703 |
| `f8fdf0a` | 2026-12-14 | 3/3 | 0.036 | 0.0003 | 13 | 10 | 1 | 0.005 | 0.0004 | 0.001 | 1 | 0.902 | 0.703 |
| `5f0ab22` | 2026-12-14 | 3/3 | 0.036 | 0.0003 | 13 | 10 | 1 | 0.005 | 0.0004 | 0.001 | 1 | 0.902 | 0.703 |
| `5980ffd` | 2026-12-14 | 3/3 | 0.036 | 0.0003 | 13 | 10 | 1 | 0.005 | 0.0004 | 0.001 | 1 | 0.9 | 0.702 |
| `94b675a` | 2026-12-14 | 5/5 | 0.0359 | 0.0003 | 13 | 10 | 1 | 0.007 | 0.0005 | 0.001 | 1 | 0.901 | 0.703 |
| `2865189` | 2026-12-14 | 5/5 | 0.0402 | 0.0003 | 15 | 12 | 1 | 0.009 | 0.0006 | 0.001 | 2 | 0.936 | 0.737 |
| `0036d3b` | 2026-12-14 | 5/5 | 0.04 | 0.0003 | 15 | 12 | 1 | 0.009 | 0.0006 | 0.001 | 2 | 0.938 | 0.739 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.0409 | 0.0003 | 16 | 13 | 1 | 0.008 | 0.0005 | 0.001 | 2 | 0.939 | 0.74 |
| `da01bef` | 2026-12-14 | 5/5 | 0.0447 | 0.0003 | 17 | 14 | 1 | 0.011 | 0.0006 | 0.001 | 2 | 0.985 | 0.785 |
| `29a9106` | 2026-12-14 | 5/5 | 0.046 | 0.0003 | 18 | 15 | 1 | 0.01 | 0.0006 | 0.001 | 2 | 0.993 | 0.793 |
| `48375c8` | 2026-12-14 | 3/3 | 0.046 | 0.0003 | 18 | 15 | 1 | 0.01 | 0.0006 | 0.001 | 2 | 0.992 | 0.793 |
| `b906a21` | 2026-12-14 | 3/3 | 0.046 | 0.0003 | 18 | 15 | 1 | 0.01 | 0.0006 | 0.001 | 2 | 0.992 | 0.792 |
| `b706282` | 2026-12-14 | 5/5 | 0.0458 | 0.0003 | 18 | 15 | 1 | 0.011 | 0.0006 | 0.001 | 2 | 0.99 | 0.791 |
| `e61af05` | 2026-12-14 | 5/5 | 0.0464 | 0.0003 | 18 | 15 | 1 | 0.01 | 0.0006 | 0.001 | 2 | 1.01 | 0.818 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0469 | 0.0003 | 18 | 15 | 1 | 0.011 | 0.0006 | 0.001 | 2 | 1.01 | 0.816 |
| `be6edc7` | 2026-12-14 | 5/5 | 0.0473 | 0.0003 | 18 | 15 | 1 | 0.01 | 0.0006 | 0.001 | 2 | 1.02 | 0.823 |
| `561bba1` | 2026-12-14 | 5/5 | 0.047 | 0.0003 | 18 | 15 | 1 | 0.01 | 0.0006 | 0.001 | 2 | 1.02 | 0.826 |
| `d7a12ff` | 2026-12-15 | 5/5 | 0.049 | 0.0003 | 19 | 16 | 1 | 0.01 | 0.0005 | 0.001 | 2 | 1.03 | 0.832 |
| `72ac1e6` | 2026-12-15 | 5/5 | 0.0491 | 0.0003 | 19 | 16 | 1 | 0.011 | 0.0006 | 0.001 | 2 | 1.02 | 0.83 |
| `0190b2b` | 2026-12-15 | 5/5 | 0.049 | 0.0003 | 19 | 16 | 1 | 0.01 | 0.0005 | 0.001 | 2 | 1.03 | 0.836 |
| `725d165` | 2026-12-15 | 3/3 | 0.049 | 0.0003 | 19 | 16 | 1 | 0.01 | 0.0005 | 0.001 | 2 | 1.02 | 0.834 |
| `9d2b77c` | 2026-12-15 | 5/5 | 0.0497 | 0.0003 | 19 | 16 | 1 | 0.01 | 0.0005 | 0.001 | 2 | 0.978 | 0.785 |
| `fe9d8f1` | 2026-12-15 | 5/5 | 0.0497 | 0.0003 | 19 | 16 | 1 | 0.009 | 0.0005 | 0.001 | 2 | 0.981 | 0.788 |
| `50acfac` | 2026-12-15 | 3/3 | 0.0497 | 0.0003 | 19 | 16 | 1 | 0.009 | 0.0005 | 0.001 | 2 | 0.982 | 0.79 |

### `test_ac7_005_bloques_del_dia_y_su_estado`

| Campo | Valor |
| --- | --- |
| Salud | 84/100 |
| Última ejecución | 50acfac (2026-12-15 00:09:10) |
| Commits ejecutados | 55 |
| Primer commit PASSED | d7a12ff (2026-12-15 00:02:13) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC7-005] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC7: Calendario de lunes a viernes con vista mensual |
| Descripción del criterio | El sistema debe permitir al usuario visualizar un calendario de lunes a viernes, con los bloques disponibles según su rol seleccionado. La vista por defecto debe ser mensual; el cliente la pidió explícitamente como herramienta visual principal. |
| Descripción del caso de prueba | Bloques del día seleccionado y su estado (comprobar que al elegir un día se listan sus bloques con su horario y estado, mostrando como no elegibles los ya pedidos por el usuario y omitiendo los reservados o bloqueados) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0229 | 0.0229 | 0.0234 | 0.0233 | 0.0234 | Mediana | 0.0236 | 100 |
| Verificación | 0.0002 | 0.0002 | 0.0002 | 0.0002 | 0.0002 | Mediana | 0.0002 | 100 |
| Consultas DB | 7 | 7 | 7 | 7 | 7 | Mediana | 7 | 100 |
| Lectura | 7 | 7 | 7 | 7 | 7 | Mediana | 7 | 100 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.004 | 0.004 | 0.004 | 0.00429 | 0.004 | Mediana | 0.006 | 100 |
| T. DB prom. | 0.0006 | 0.0006 | 0.0006 | 0.000643 | 0.0006 | Mediana | 0.0009 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.482 | 0.478 | 0.478 | 0.48 | 0.478 | Mediana | 0.484 | 27 |
| Mem. final | 0.391 | 0.384 | 0.386 | 0.387 | 0.386 | Mediana | 0.391 | 10 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.<br>✓ El solicitante ya tiene una solicitud pendiente para el bloque de las 08:10 de la fecha pedible.<br>✓ Otro solicitante tiene aceptada una reserva del bloque de las 09:40.<br>✓ La Oficina bloqueó por mantención el bloque de las 11:10.<br>=================== | ===================<br>✓ Cerrar sesión y limpiar cookies del cliente HTTP.<br>✓ Eliminar el bloqueo, las solicitudes, los usuarios y el área de prueba creados en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Realizar `GET` a `/solicitar/bloques/?fecha=<fecha>&paso=1` y parsear las tarjetas de bloques.<br>=================== | ===================<br>✓ Se listan exactamente los bloques `"08:10 - 09:40"`, `"14:10 - 15:40"`, `"15:40 - 17:10"` y `"17:10 - 18:40"`.<br>✓ El conteo dice `"4 bloques encontrados"`.<br>✓ El bloque propio de las 08:10 no se puede elegir (casilla `disabled`) y dice `"Respuesta pendiente"`.<br>✓ Los demás se pueden elegir y dicen `"Disponible"`.<br>=================== |

#### Código del test

_Archivo: `src/solicitudes/tests/test_solicitud_reserva.py` (líneas 2307–2348)_

```python
def test_ac7_005_bloques_del_dia_y_su_estado(fases):
    """[AC7-005] Bloques del día seleccionado y su estado."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        fecha = _fecha_base()
        # El solicitante ya tiene una solicitud pendiente para el bloque de las 08:10 de la fecha pedible.
        _solicitud_directa(usuario, area, fecha, [_bloque(fecha, "08:10")])
        # Otro solicitante tiene aceptada una reserva del bloque de las 09:40.
        otro = _crear_usuario("otro@uach.cl", areas=[area])
        _solicitud_directa(otro, area, fecha, [_bloque(fecha, "09:40")], estado=Solicitud.EstadoValidacion.ACEPTADA)
        # La Oficina bloqueó por mantención el bloque de las 11:10.
        bloqueo = Bloqueo.objects.create(desde=fecha, hasta=fecha, bloque=_bloque(fecha, "11:10"), motivo=Motivo.MANTENCION)

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/solicitar/bloques/?fecha=<fecha>&paso=1` y parsear las tarjetas de bloques.
            raiz = _dom(client.get(_url("bloques_dia", fecha=fecha.isoformat(), paso=1)))
            tarjetas = _tarjetas_bloques(raiz)

        with fases.verificacion():
            # Se listan exactamente los bloques `"08:10 - 09:40"`, `"14:10 - 15:40"`, `"15:40 - 17:10"` y `"17:10 - 18:40"`.
            assert list(tarjetas) == ["08:10 - 09:40", "14:10 - 15:40", "15:40 - 17:10", "17:10 - 18:40"]
            # El conteo dice `"4 bloques encontrados"`.
            assert raiz.primero("span", clase="total-bloques").texto == "4 bloques encontrados"
            # El bloque propio de las 08:10 no se puede elegir (casilla `disabled`) y dice `"Respuesta pendiente"`.
            propio = tarjetas["08:10 - 09:40"]
            assert "disabled" in propio["casilla"].attrs
            assert "Respuesta pendiente" in propio["label"].texto
            # Los demás se pueden elegir y dicen `"Disponible"`.
            for hora in ("14:10 - 15:40", "15:40 - 17:10", "17:10 - 18:40"):
                assert "disabled" not in tarjetas[hora]["casilla"].attrs, hora
                assert "Disponible" in tarjetas[hora]["label"].texto, hora
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar el bloqueo, las solicitudes, los usuarios y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario, otro], areas=[area], bloqueos=[bloqueo])
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-12-14 | 0/5 | 0.0222 | 0.0003 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.456 | 0.335 |
| `da01bef` | 2026-12-14 | 0/5 | 0.0224 | 0.0003 | 7 | 7 | 0 | 0.005 | 0.0007 | 0.001 | 0 | 0.457 | 0.337 |
| `29a9106` | 2026-12-14 | 0/5 | 0.0224 | 0.0003 | 7 | 7 | 0 | 0.005 | 0.0007 | 0.001 | 0 | 0.457 | 0.336 |
| `48375c8` | 2026-12-14 | 0/5 | 0.0224 | 0.0003 | 7 | 7 | 0 | 0.006 | 0.0009 | 0.001 | 0 | 0.457 | 0.336 |
| `b906a21` | 2026-12-14 | 0/2 | 0.0226 | 0.0003 | 7 | 7 | 0 | 0.007 | 0.001 | 0.001 | 0 | 0.457 | 0.336 |
| `b706282` | 2026-12-14 | 0/5 | 0.0222 | 0.0003 | 7 | 7 | 0 | 0.005 | 0.0007 | 0.001 | 0 | 0.458 | 0.337 |
| `e61af05` | 2026-12-14 | 0/5 | 0.0224 | 0.0003 | 7 | 7 | 0 | 0.005 | 0.0007 | 0.001 | 0 | 0.456 | 0.335 |
| `2aa7fc9` | 2026-12-14 | 0/5 | 0.0224 | 0.0003 | 7 | 7 | 0 | 0.005 | 0.0007 | 0.001 | 0 | 0.457 | 0.336 |
| `be6edc7` | 2026-12-14 | 0/5 | 0.0224 | 0.0003 | 7 | 7 | 0 | 0.005 | 0.0007 | 0.001 | 0 | 0.458 | 0.337 |
| `561bba1` | 2026-12-14 | 0/5 | 0.0227 | 0.0003 | 7 | 7 | 0 | 0.005 | 0.0007 | 0.001 | 0 | 0.457 | 0.342 |
| `d7a12ff` | 2026-12-15 | 5/5 | 0.0235 | 0.0002 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.478 | 0.386 |
| `72ac1e6` | 2026-12-15 | 5/5 | 0.0234 | 0.0002 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.478 | 0.386 |
| `0190b2b` | 2026-12-15 | 5/5 | 0.0236 | 0.0002 | 7 | 7 | 0 | 0.006 | 0.0009 | 0.001 | 0 | 0.478 | 0.386 |
| `725d165` | 2026-12-15 | 3/3 | 0.0236 | 0.0002 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.478 | 0.384 |
| `9d2b77c` | 2026-12-15 | 5/5 | 0.0229 | 0.0002 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.484 | 0.386 |
| `fe9d8f1` | 2026-12-15 | 5/5 | 0.0229 | 0.0002 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.483 | 0.391 |
| `50acfac` | 2026-12-15 | 3/3 | 0.0229 | 0.0002 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.482 | 0.391 |

### `test_ac7_006_semantica_y_accesibilidad_del_calendario`

| Campo | Valor |
| --- | --- |
| Salud | 70/100 |
| Última ejecución | 50acfac (2026-12-15 00:09:10) |
| Commits ejecutados | 55 |
| Primer commit PASSED | dc057b4 (2026-12-14 22:50:11) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC7-006] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC7: Calendario de lunes a viernes con vista mensual |
| Descripción del criterio | El sistema debe permitir al usuario visualizar un calendario de lunes a viernes, con los bloques disponibles según su rol seleccionado. La vista por defecto debe ser mensual; el cliente la pidió explícitamente como herramienta visual principal. |
| Descripción del caso de prueba | Semántica y accesibilidad del calendario (garantizar que el calendario es navegable y comprensible con teclado y lectores de pantalla, con encabezados de días y fechas identificables) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0499 | 0.0379 | 0.0427 | 0.0441 | 0.0427 | Mediana | 0.0522 | 100 |
| Verificación | 0.0013 | 0.0012 | 0.0012 | 0.00124 | 0.0012 | Mediana | 0.0013 | 100 |
| Consultas DB | 22 | 16 | 19 | 18.8 | 16 | Mín. especial | 22 | 0 |
| Lectura | 16 | 10 | 13 | 12.8 | 10 | Mín. especial | 16 | 0 |
| Escritura | 2 | 2 | 2 | 2 | 2 | Mediana | 2 | 100 |
| T. DB total | 0.011 | 0.007 | 0.0095 | 0.00931 | 0.0095 | Mediana | 0.012 | 100 |
| T. DB prom. | 0.0005 | 0.0004 | 0.0005 | 0.000503 | 0.0005 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 2 | 1 | 2 | 1.61 | ≤2 | Absoluta | 2 | 100 |
| Mem. peak | 1.01 | 0.906 | 0.962 | 0.97 | 0.962 | Mediana | 1.05 | 49 |
| Mem. final | 0.753 | 0.657 | 0.71 | 0.719 | 0.71 | Mediana | 0.799 | 52 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.<br>=================== | ===================<br>✓ Cerrar sesión y limpiar cookies del cliente HTTP.<br>✓ Eliminar el usuario y el área de prueba creados en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Realizar `GET` a `/solicitar/` y parsear su HTML.<br>=================== | ===================<br>✓ El calendario es una región con `aria-label="Calendario del mes"`<br>✓ que contiene una tabla con encabezados de columna (`<th>`) para los días.<br>✓ El mes mostrado es un encabezado (`<h2 class="mes-actual">`).<br>✓ Los controles de mes y año tienen `<label>` vinculado: `"Seleccionar mes"` y `"Seleccionar año"`.<br>✓ Cada día seleccionable tiene su fecha (`data-date`) y un enlace enfocable con el número del día.<br>=================== |

#### Código del test

_Archivo: `src/solicitudes/tests/test_solicitud_reserva.py` (líneas 2351–2392)_

```python
def test_ac7_006_semantica_y_accesibilidad_del_calendario(fases):
    """[AC7-006] Semántica y accesibilidad del calendario."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)

    try:
        with fases.ejecucion():
            # Realizar `GET` a `/solicitar/` y parsear su HTML.
            raiz = _dom(client.get(reverse("solicitar")))
            region = raiz.primero("div", role="region", aria_label="Calendario del mes")

        with fases.verificacion():
            # El calendario es una región con `aria-label="Calendario del mes"`
            assert region is not None
            # que contiene una tabla con encabezados de columna (`<th>`) para los días.
            tabla = region.primero("table")
            assert tabla is not None
            assert [th for th in tabla.buscar("th") if "month" not in th.clases]
            # El mes mostrado es un encabezado (`<h2 class="mes-actual">`).
            assert _mes_actual(raiz)
            # Los controles de mes y año tienen `<label>` vinculado: `"Seleccionar mes"` y `"Seleccionar año"`.
            for texto, nombre in (("Seleccionar mes", "month"), ("Seleccionar año", "year")):
                label, control = _control_de(raiz, texto)
                assert label is not None and control is not None, texto
                assert control.tag == "select" and control.attrs.get("name") == nombre, texto
            # Cada día seleccionable tiene su fecha (`data-date`) y un enlace enfocable con el número del día.
            seleccionables = [td for td in _celdas(raiz).values() if _seleccionable(td)]
            assert seleccionables
            for td in seleccionables:
                enlace = td.primero("a")
                assert enlace.attrs.get("href")
                assert enlace.texto == str(date.fromisoformat(td.attrs["data-date"]).day)
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-12-14 | 5/5 | 0.0385 | 0.0012 | 19 | 13 | 2 | 0.009 | 0.0005 | 0.001 | 2 | 0.907 | 0.659 |
| `23d383d` | 2026-12-14 | 5/5 | 0.0393 | 0.0013 | 19 | 13 | 2 | 0.009 | 0.0005 | 0.001 | 2 | 0.909 | 0.662 |
| `b7b9a84` | 2026-12-14 | 5/5 | 0.0382 | 0.0013 | 19 | 13 | 2 | 0.007 | 0.0004 | 0.001 | 2 | 0.906 | 0.659 |
| `78208b6` | 2026-12-14 | 5/5 | 0.0385 | 0.0012 | 16 | 10 | 2 | 0.008 | 0.0005 | 0.001 | 1 | 0.906 | 0.657 |
| `124ae67` | 2026-12-14 | 5/5 | 0.0379 | 0.0012 | 16 | 10 | 2 | 0.009 | 0.0006 | 0.001 | 1 | 0.907 | 0.657 |
| `73fdaab` | 2026-12-14 | 5/5 | 0.0385 | 0.0012 | 16 | 10 | 2 | 0.008 | 0.0005 | 0.001 | 1 | 0.911 | 0.662 |
| `4ce86c7` | 2026-12-14 | 5/5 | 0.0385 | 0.0012 | 16 | 10 | 2 | 0.008 | 0.0005 | 0.001 | 1 | 0.911 | 0.662 |
| `c199a04` | 2026-12-14 | 3/3 | 0.0382 | 0.0012 | 16 | 10 | 2 | 0.008 | 0.0005 | 0.001 | 1 | 0.911 | 0.662 |
| `9e699cd` | 2026-12-14 | 3/3 | 0.0382 | 0.0012 | 16 | 10 | 2 | 0.008 | 0.0005 | 0.001 | 1 | 0.911 | 0.661 |
| `09db5d1` | 2026-12-14 | 5/5 | 0.0394 | 0.0012 | 16 | 10 | 2 | 0.01 | 0.0006 | 0.001 | 1 | 0.925 | 0.676 |
| `528b490` | 2026-12-14 | 3/3 | 0.0394 | 0.0012 | 16 | 10 | 2 | 0.009 | 0.0006 | 0.001 | 1 | 0.925 | 0.677 |
| `45106e9` | 2026-12-14 | 3/3 | 0.0394 | 0.0012 | 16 | 10 | 2 | 0.008 | 0.0005 | 0.001 | 1 | 0.925 | 0.677 |
| `27d62e3` | 2026-12-14 | 3/3 | 0.0394 | 0.0012 | 16 | 10 | 2 | 0.008 | 0.0005 | 0.001 | 1 | 0.925 | 0.677 |
| `f8fdf0a` | 2026-12-14 | 3/3 | 0.0386 | 0.0012 | 16 | 10 | 2 | 0.008 | 0.0005 | 0.001 | 1 | 0.925 | 0.677 |
| `5f0ab22` | 2026-12-14 | 3/3 | 0.0386 | 0.0012 | 16 | 10 | 2 | 0.008 | 0.0005 | 0.001 | 1 | 0.925 | 0.677 |
| `5980ffd` | 2026-12-14 | 3/3 | 0.0386 | 0.0012 | 16 | 10 | 2 | 0.008 | 0.0005 | 0.001 | 1 | 0.926 | 0.677 |
| `94b675a` | 2026-12-14 | 5/5 | 0.0388 | 0.0012 | 16 | 10 | 2 | 0.007 | 0.0004 | 0.001 | 1 | 0.926 | 0.677 |
| `2865189` | 2026-12-14 | 5/5 | 0.0425 | 0.0012 | 18 | 12 | 2 | 0.01 | 0.0006 | 0.001 | 2 | 0.962 | 0.71 |
| `0036d3b` | 2026-12-14 | 5/5 | 0.0428 | 0.0012 | 18 | 12 | 2 | 0.009 | 0.0005 | 0.001 | 2 | 0.962 | 0.71 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.0435 | 0.0012 | 19 | 13 | 2 | 0.008 | 0.0004 | 0.001 | 2 | 0.963 | 0.712 |
| `da01bef` | 2026-12-14 | 5/5 | 0.0479 | 0.0012 | 20 | 14 | 2 | 0.011 | 0.0005 | 0.001 | 2 | 1.01 | 0.752 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0487 | 0.0012 | 21 | 15 | 2 | 0.01 | 0.0005 | 0.001 | 2 | 1.01 | 0.76 |
| `48375c8` | 2026-12-14 | 3/3 | 0.0487 | 0.0012 | 21 | 15 | 2 | 0.01 | 0.0005 | 0.001 | 2 | 1.02 | 0.761 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0485 | 0.0012 | 21 | 15 | 2 | 0.01 | 0.0005 | 0.001 | 2 | 1.01 | 0.76 |
| `b706282` | 2026-12-14 | 5/5 | 0.0487 | 0.0012 | 21 | 15 | 2 | 0.01 | 0.0005 | 0.001 | 2 | 1.02 | 0.762 |
| `e61af05` | 2026-12-14 | 5/5 | 0.0498 | 0.0013 | 21 | 15 | 2 | 0.011 | 0.0005 | 0.001 | 2 | 1.04 | 0.783 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0498 | 0.0013 | 21 | 15 | 2 | 0.01 | 0.0005 | 0.001 | 2 | 1.03 | 0.78 |
| `be6edc7` | 2026-12-14 | 5/5 | 0.0503 | 0.0013 | 21 | 15 | 2 | 0.01 | 0.0005 | 0.001 | 2 | 1.04 | 0.786 |
| `561bba1` | 2026-12-14 | 5/5 | 0.0505 | 0.0013 | 21 | 15 | 2 | 0.011 | 0.0005 | 0.001 | 2 | 1.05 | 0.792 |
| `d7a12ff` | 2026-12-15 | 5/5 | 0.0522 | 0.0013 | 22 | 16 | 2 | 0.012 | 0.0005 | 0.001 | 2 | 1.05 | 0.796 |
| `72ac1e6` | 2026-12-15 | 5/5 | 0.0521 | 0.0013 | 22 | 16 | 2 | 0.01 | 0.0005 | 0.001 | 2 | 1.05 | 0.795 |
| `0190b2b` | 2026-12-15 | 5/5 | 0.0519 | 0.0013 | 22 | 16 | 2 | 0.01 | 0.0005 | 0.001 | 2 | 1.05 | 0.799 |
| `725d165` | 2026-12-15 | 3/3 | 0.0519 | 0.0013 | 22 | 16 | 2 | 0.01 | 0.0005 | 0.001 | 2 | 1.05 | 0.797 |
| `9d2b77c` | 2026-12-15 | 5/5 | 0.0505 | 0.0013 | 22 | 16 | 2 | 0.011 | 0.0005 | 0.001 | 2 | 1 | 0.75 |
| `fe9d8f1` | 2026-12-15 | 5/5 | 0.0499 | 0.0013 | 22 | 16 | 2 | 0.011 | 0.0005 | 0.001 | 2 | 1.01 | 0.753 |
| `50acfac` | 2026-12-15 | 3/3 | 0.0499 | 0.0013 | 22 | 16 | 2 | 0.011 | 0.0005 | 0.001 | 2 | 1.01 | 0.753 |

### `test_ac9_001_dia_con_bloques_disponibles_seleccionable`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | 50acfac (2026-12-15 00:09:10) |
| Commits ejecutados | 55 |
| Primer commit PASSED | d7a12ff (2026-12-15 00:02:13) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC9-001] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC9: Selección restringida a días con bloques disponibles |
| Descripción del criterio | Dentro de la vista de calendario (mensual), solamente los días que tengan bloques disponibles sean seleccionables para el solicitante. |
| Descripción del caso de prueba | Día con bloques disponibles seleccionable (confirmar que un día hábil con al menos un bloque libre aparece destacado y permite consultar sus bloques) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0666 | 0.0666 | 0.0669 | 0.0669 | 0.0669 | Mediana | 0.0672 | 100 |
| Verificación | 0.0001 | 0.0001 | 0.0001 | 0.0001 | 0.0001 | Mediana | 0.0001 | 100 |
| Consultas DB | 27 | 27 | 27 | 27 | 27 | Mediana | 27 | 100 |
| Lectura | 24 | 24 | 24 | 24 | 24 | Mediana | 24 | 100 |
| Escritura | 1 | 1 | 1 | 1 | 1 | Mediana | 1 | 100 |
| T. DB total | 0.012 | 0.012 | 0.013 | 0.0134 | 0.013 | Mediana | 0.016 | 100 |
| T. DB prom. | 0.0004 | 0.0004 | 0.0005 | 0.000486 | 0.0005 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 6 | 6 | 6 | 6 | ≤2 | Absoluta | 6 | 50 |
| Mem. peak | 1.07 | 1.07 | 1.11 | 1.1 | 1.07 | Mín. especial | 1.12 | 100 |
| Mem. final | 0.956 | 0.95 | 0.994 | 0.978 | 0.95 | Mín. especial | 0.998 | 100 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.<br>✓ Primera fecha pedible, con su jornada completa libre.<br>=================== | ===================<br>✓ Cerrar sesión y limpiar cookies del cliente HTTP.<br>✓ Eliminar el usuario y el área de prueba creados en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Realizar `GET` al calendario del mes de la fecha y leer su celda.<br>✓ Realizar `GET` a la consulta de bloques que indica el enlace de la celda (`hx-get`).<br>=================== | ===================<br>✓ La celda es seleccionable y destacada (clases `dia-seleccionable` y `available`).<br>✓ Su enlace consulta `/solicitar/bloques/?fecha=<fecha>&paso=1`.<br>✓ La consulta lista los seis bloques de la jornada.<br>=================== |

#### Código del test

_Archivo: `src/solicitudes/tests/test_solicitud_reserva.py` (líneas 2603–2636)_

```python
def test_ac9_001_dia_con_bloques_disponibles_seleccionable(fases):
    """[AC9-001] Día con bloques disponibles seleccionable."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        # Primera fecha pedible, con su jornada completa libre.
        fecha = _fecha_base()

    try:
        with fases.ejecucion():
            # Realizar `GET` al calendario del mes de la fecha y leer su celda.
            celda = _celdas(_calendario(client, fecha)).get(fecha.isoformat())
            # Realizar `GET` a la consulta de bloques que indica el enlace de la celda (`hx-get`).
            consulta = celda.primero("a").attrs.get("hx-get") if celda and celda.primero("a") else None
            tarjetas = _tarjetas_bloques(_dom(client.get(consulta))) if consulta else {}

        with fases.verificacion():
            # La celda es seleccionable y destacada (clases `dia-seleccionable` y `available`).
            assert _seleccionable(celda)
            assert "available" in celda.clases
            # Su enlace consulta `/solicitar/bloques/?fecha=<fecha>&paso=1`.
            assert consulta == f"/solicitar/bloques/?fecha={fecha.isoformat()}&paso=1"
            # La consulta lista los seis bloques de la jornada.
            assert list(tarjetas) == ["08:10 - 09:40", "09:40 - 11:10", "11:10 - 12:40",
                                      "14:10 - 15:40", "15:40 - 17:10", "17:10 - 18:40"]
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-12-14 | 0/5 | 0.0491 | 0.0004 | 22 | 19 | 1 | 0.009 | 0.0004 | 0.001 | 5 | 0.93 | 0.81 |
| `23d383d` | 2026-12-14 | 0/5 | 0.0498 | 0.0004 | 22 | 19 | 1 | 0.011 | 0.0005 | 0.001 | 5 | 0.931 | 0.811 |
| `b7b9a84` | 2026-12-14 | 0/5 | 0.05 | 0.0005 | 22 | 19 | 1 | 0.011 | 0.0005 | 0.001 | 5 | 0.932 | 0.811 |
| `78208b6` | 2026-12-14 | 0/5 | 0.0495 | 0.0004 | 19 | 16 | 1 | 0.01 | 0.0005 | 0.001 | 4 | 0.919 | 0.811 |
| `124ae67` | 2026-12-14 | 0/5 | 0.0496 | 0.0005 | 19 | 16 | 1 | 0.01 | 0.0005 | 0.001 | 4 | 0.92 | 0.812 |
| `73fdaab` | 2026-12-14 | 0/5 | 0.0494 | 0.0005 | 19 | 16 | 1 | 0.009 | 0.0005 | 0.001 | 4 | 0.925 | 0.817 |
| `4ce86c7` | 2026-12-14 | 0/5 | 0.0494 | 0.0005 | 19 | 16 | 1 | 0.01 | 0.0005 | 0.001 | 4 | 0.923 | 0.816 |
| `c199a04` | 2026-12-14 | 0/2 | 0.0512 | 0.0005 | 19 | 16 | 1 | 0.013 | 0.0007 | 0.001 | 4 | 0.924 | 0.816 |
| `9e699cd` | 2026-12-14 | 0/2 | 0.0508 | 0.0005 | 19 | 16 | 1 | 0.012 | 0.0006 | 0.001 | 4 | 0.925 | 0.817 |
| `09db5d1` | 2026-12-14 | 0/5 | 0.0514 | 0.0004 | 19 | 16 | 1 | 0.009 | 0.0005 | 0.001 | 4 | 0.941 | 0.831 |
| `528b490` | 2026-12-14 | 0/2 | 0.052 | 0.0005 | 19 | 16 | 1 | 0.011 | 0.0006 | 0.001 | 4 | 0.94 | 0.83 |
| `45106e9` | 2026-12-14 | 0/5 | 0.0507 | 0.0005 | 19 | 16 | 1 | 0.008 | 0.0004 | 0.001 | 4 | 0.94 | 0.83 |
| `27d62e3` | 2026-12-14 | 0/2 | 0.0503 | 0.0005 | 19 | 16 | 1 | 0.014 | 0.0007 | 0.001 | 4 | 0.941 | 0.831 |
| `f8fdf0a` | 2026-12-14 | 0/2 | 0.0502 | 0.0005 | 19 | 16 | 1 | 0.011 | 0.0006 | 0.001 | 4 | 0.938 | 0.828 |
| `5f0ab22` | 2026-12-14 | 0/2 | 0.0512 | 0.0005 | 19 | 16 | 1 | 0.011 | 0.0006 | 0.001 | 4 | 0.941 | 0.83 |
| `5980ffd` | 2026-12-14 | 0/2 | 0.0508 | 0.0005 | 19 | 16 | 1 | 0.012 | 0.0006 | 0.001 | 4 | 0.939 | 0.829 |
| `94b675a` | 2026-12-14 | 0/5 | 0.0504 | 0.0005 | 19 | 16 | 1 | 0.011 | 0.0006 | 0.001 | 4 | 0.941 | 0.83 |
| `2865189` | 2026-12-14 | 0/5 | 0.0542 | 0.0005 | 21 | 18 | 1 | 0.01 | 0.0005 | 0.001 | 5 | 0.976 | 0.863 |
| `0036d3b` | 2026-12-14 | 0/5 | 0.0542 | 0.0005 | 21 | 18 | 1 | 0.012 | 0.0006 | 0.001 | 5 | 0.975 | 0.862 |
| `8d11c4c` | 2026-12-14 | 0/5 | 0.0561 | 0.0005 | 23 | 20 | 1 | 0.012 | 0.0005 | 0.001 | 5 | 0.98 | 0.866 |
| `da01bef` | 2026-12-14 | 0/5 | 0.0602 | 0.0004 | 24 | 21 | 1 | 0.014 | 0.0006 | 0.001 | 5 | 1.02 | 0.905 |
| `29a9106` | 2026-12-14 | 0/5 | 0.0608 | 0.0005 | 25 | 22 | 1 | 0.015 | 0.0006 | 0.001 | 5 | 1.03 | 0.913 |
| `48375c8` | 2026-12-14 | 0/5 | 0.0602 | 0.0004 | 25 | 22 | 1 | 0.013 | 0.0005 | 0.001 | 5 | 1.03 | 0.913 |
| `b906a21` | 2026-12-14 | 0/2 | 0.0614 | 0.0005 | 25 | 22 | 1 | 0.018 | 0.0007 | 0.001 | 5 | 1.03 | 0.912 |
| `b706282` | 2026-12-14 | 0/5 | 0.0606 | 0.0005 | 25 | 22 | 1 | 0.013 | 0.0005 | 0.001 | 5 | 1.03 | 0.91 |
| `e61af05` | 2026-12-14 | 0/5 | 0.0614 | 0.0004 | 25 | 22 | 1 | 0.013 | 0.0005 | 0.001 | 5 | 1.05 | 0.931 |
| `2aa7fc9` | 2026-12-14 | 0/5 | 0.0618 | 0.0005 | 25 | 22 | 1 | 0.013 | 0.0005 | 0.001 | 5 | 1.05 | 0.932 |
| `be6edc7` | 2026-12-14 | 0/5 | 0.0626 | 0.0004 | 25 | 22 | 1 | 0.011 | 0.0004 | 0.001 | 5 | 1.06 | 0.936 |
| `561bba1` | 2026-12-14 | 0/5 | 0.062 | 0.0005 | 25 | 22 | 1 | 0.011 | 0.0004 | 0.001 | 5 | 1.06 | 0.942 |
| `d7a12ff` | 2026-12-15 | 5/5 | 0.0672 | 0.0001 | 27 | 24 | 1 | 0.016 | 0.0006 | 0.001 | 6 | 1.11 | 0.996 |
| `72ac1e6` | 2026-12-15 | 5/5 | 0.0666 | 0.0001 | 27 | 24 | 1 | 0.014 | 0.0005 | 0.001 | 6 | 1.11 | 0.994 |
| `0190b2b` | 2026-12-15 | 5/5 | 0.0672 | 0.0001 | 27 | 24 | 1 | 0.013 | 0.0005 | 0.001 | 6 | 1.12 | 0.998 |
| `725d165` | 2026-12-15 | 3/3 | 0.0672 | 0.0001 | 27 | 24 | 1 | 0.013 | 0.0005 | 0.001 | 6 | 1.12 | 0.998 |
| `9d2b77c` | 2026-12-15 | 5/5 | 0.0669 | 0.0001 | 27 | 24 | 1 | 0.014 | 0.0005 | 0.001 | 6 | 1.07 | 0.95 |
| `fe9d8f1` | 2026-12-15 | 5/5 | 0.0666 | 0.0001 | 27 | 24 | 1 | 0.012 | 0.0004 | 0.001 | 6 | 1.07 | 0.955 |
| `50acfac` | 2026-12-15 | 3/3 | 0.0666 | 0.0001 | 27 | 24 | 1 | 0.012 | 0.0004 | 0.001 | 6 | 1.07 | 0.956 |

### `test_ac9_002_dia_sin_jornada_configurada`

| Campo | Valor |
| --- | --- |
| Salud | 80/100 |
| Última ejecución | 50acfac (2026-12-15 00:09:10) |
| Commits ejecutados | 55 |
| Primer commit PASSED | 8d11c4c (2026-12-14 23:20:41) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC9-002] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC9: Selección restringida a días con bloques disponibles |
| Descripción del criterio | Dentro de la vista de calendario (mensual), solamente los días que tengan bloques disponibles sean seleccionables para el solicitante. |
| Descripción del caso de prueba | Día sin jornada configurada (asegurar que un día sin bloques definidos no puede seleccionarse) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0495 | 0.0421 | 0.0484 | 0.048 | 0.0484 | Mediana | 0.0499 | 100 |
| Verificación | 0.0001 | 0.0001 | 0.0001 | 0.0001 | 0.0001 | Mediana | 0.0001 | 100 |
| Consultas DB | 19 | 16 | 18 | 18.2 | 18 | Mediana | 19 | 0 |
| Lectura | 16 | 13 | 15 | 15.2 | 15 | Mediana | 16 | 0 |
| Escritura | 1 | 1 | 1 | 1 | 1 | Mediana | 1 | 100 |
| T. DB total | 0.008 | 0.008 | 0.009 | 0.00941 | 0.009 | Mediana | 0.012 | 100 |
| T. DB prom. | 0.0004 | 0.0004 | 0.0005 | 0.000524 | 0.0005 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 2 | 2 | 2 | 2 | ≤2 | Absoluta | 2 | 100 |
| Mem. peak | 0.976 | 0.932 | 0.984 | 0.992 | 0.971 | Mín. especial | 1.02 | 100 |
| Mem. final | 0.723 | 0.681 | 0.732 | 0.739 | 0.718 | Mín. especial | 0.768 | 100 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.<br>✓ Los martes quedan sin jornada (bloques de plantilla del martes desactivados).<br>=================== | ===================<br>✓ Cerrar sesión y limpiar cookies del cliente HTTP.<br>✓ Reactivar los bloques del martes.<br>✓ Eliminar el usuario y el área de prueba creados en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Realizar `GET` al calendario del mes del primer martes pedible.<br>=================== | ===================<br>✓ Ningún martes del mes es seleccionable.<br>✓ El primer martes pedible no es seleccionable, y el lunes anterior sí lo es.<br>=================== |

#### Código del test

_Archivo: `src/solicitudes/tests/test_solicitud_reserva.py` (líneas 2639–2673)_

```python
def test_ac9_002_dia_sin_jornada_configurada(fases):
    """[AC9-002] Día sin jornada configurada."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        # Los martes quedan sin jornada (bloques de plantilla del martes desactivados).
        fecha = _fecha_base()
        martes = fecha + timedelta(days=1)
        desactivados = _desactivar_dia(1)

    try:
        with fases.ejecucion():
            # Realizar `GET` al calendario del mes del primer martes pedible.
            celdas = _celdas(_calendario(client, martes))

        with fases.verificacion():
            # Ningún martes del mes es seleccionable.
            martes_del_mes = [td for texto, td in celdas.items() if date.fromisoformat(texto).weekday() == 1]
            assert martes_del_mes
            assert not any(_seleccionable(td) for td in martes_del_mes)
            # El primer martes pedible no es seleccionable, y el lunes anterior sí lo es.
            assert not _seleccionable(celdas.get(martes.isoformat()))
            if fecha.month == martes.month:
                assert _seleccionable(celdas.get(fecha.isoformat()))
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Reactivar los bloques del martes.
            _reactivar(desactivados)
            # Eliminar el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.0421 | 0.0001 | 16 | 13 | 1 | 0.008 | 0.0005 | 0.001 | 2 | 0.932 | 0.681 |
| `da01bef` | 2026-12-14 | 5/5 | 0.0465 | 0.0001 | 17 | 14 | 1 | 0.009 | 0.0005 | 0.001 | 2 | 0.978 | 0.725 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0466 | 0.0001 | 18 | 15 | 1 | 0.01 | 0.0006 | 0.001 | 2 | 0.984 | 0.731 |
| `48375c8` | 2026-12-14 | 3/3 | 0.0466 | 0.0001 | 18 | 15 | 1 | 0.01 | 0.0006 | 0.001 | 2 | 0.984 | 0.731 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0466 | 0.0001 | 18 | 15 | 1 | 0.01 | 0.0006 | 0.001 | 2 | 0.984 | 0.732 |
| `b706282` | 2026-12-14 | 5/5 | 0.0466 | 0.0001 | 18 | 15 | 1 | 0.01 | 0.0006 | 0.001 | 2 | 0.984 | 0.731 |
| `e61af05` | 2026-12-14 | 5/5 | 0.0479 | 0.0001 | 18 | 15 | 1 | 0.009 | 0.0005 | 0.001 | 2 | 1 | 0.751 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0479 | 0.0001 | 18 | 15 | 1 | 0.01 | 0.0006 | 0.001 | 2 | 1 | 0.749 |
| `be6edc7` | 2026-12-14 | 5/5 | 0.0484 | 0.0001 | 18 | 15 | 1 | 0.009 | 0.0005 | 0.001 | 2 | 1.01 | 0.754 |
| `561bba1` | 2026-12-14 | 5/5 | 0.0484 | 0.0001 | 18 | 15 | 1 | 0.009 | 0.0005 | 0.001 | 2 | 1.01 | 0.76 |
| `d7a12ff` | 2026-12-15 | 5/5 | 0.0499 | 0.0001 | 19 | 16 | 1 | 0.01 | 0.0005 | 0.001 | 2 | 1.02 | 0.764 |
| `72ac1e6` | 2026-12-15 | 5/5 | 0.0496 | 0.0001 | 19 | 16 | 1 | 0.01 | 0.0005 | 0.001 | 2 | 1.02 | 0.764 |
| `0190b2b` | 2026-12-15 | 5/5 | 0.0499 | 0.0001 | 19 | 16 | 1 | 0.012 | 0.0006 | 0.001 | 2 | 1.02 | 0.768 |
| `725d165` | 2026-12-15 | 3/3 | 0.0497 | 0.0001 | 19 | 16 | 1 | 0.009 | 0.0005 | 0.001 | 2 | 1.02 | 0.766 |
| `9d2b77c` | 2026-12-15 | 5/5 | 0.0499 | 0.0001 | 19 | 16 | 1 | 0.009 | 0.0005 | 0.001 | 2 | 0.971 | 0.718 |
| `fe9d8f1` | 2026-12-15 | 5/5 | 0.0495 | 0.0001 | 19 | 16 | 1 | 0.008 | 0.0004 | 0.001 | 2 | 0.976 | 0.723 |
| `50acfac` | 2026-12-15 | 3/3 | 0.0495 | 0.0001 | 19 | 16 | 1 | 0.008 | 0.0004 | 0.001 | 2 | 0.976 | 0.723 |

### `test_ac9_003_dia_con_todos_sus_bloques_reservados`

| Campo | Valor |
| --- | --- |
| Salud | 80/100 |
| Última ejecución | 50acfac (2026-12-15 00:09:10) |
| Commits ejecutados | 55 |
| Primer commit PASSED | 8d11c4c (2026-12-14 23:20:41) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC9-003] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC9: Selección restringida a días con bloques disponibles |
| Descripción del criterio | Dentro de la vista de calendario (mensual), solamente los días que tengan bloques disponibles sean seleccionables para el solicitante. |
| Descripción del caso de prueba | Día con todos sus bloques reservados (verificar que un día cuyos bloques ya están aceptados deja de ser seleccionable, mientras que uno con solo solicitudes pendientes de otros sigue disponible) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0741 | 0.0624 | 0.072 | 0.0718 | 0.072 | Mediana | 0.0752 | 100 |
| Verificación | 0 | 0 | 0 | 1.2e-5 | 0 | Mediana | 0.0001 | 100 |
| Consultas DB | 35 | 29 | 33 | 33.5 | 33 | Mediana | 35 | 0 |
| Lectura | 32 | 26 | 30 | 30.5 | 30 | Mediana | 32 | 0 |
| Escritura | 1 | 1 | 1 | 1 | 1 | Mediana | 1 | 100 |
| T. DB total | 0.014 | 0.011 | 0.018 | 0.0164 | 0.018 | Mediana | 0.02 | 100 |
| T. DB prom. | 0.0004 | 0.0003 | 0.0005 | 0.000476 | 0.0005 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 17 | 14 | 16 | 16.2 | ≤2 | Absoluta | 17 | 0 |
| Mem. peak | 0.98 | 0.914 | 0.98 | 0.985 | 0.98 | Mediana | 1.02 | 100 |
| Mem. final | 0.83 | 0.78 | 0.83 | 0.841 | 0.83 | Mediana | 0.874 | 100 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.<br>✓ Otro solicitante tiene aceptados los seis bloques del miércoles de la primera semana pedible<br>✓ y tiene solo pendientes los seis bloques del jueves.<br>=================== | ===================<br>✓ Cerrar sesión y limpiar cookies del cliente HTTP.<br>✓ Eliminar las solicitudes, los usuarios y el área de prueba creados en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Realizar `GET` al calendario del mes de cada uno de esos días.<br>=================== | ===================<br>✓ El miércoles, con todo reservado, no es seleccionable.<br>✓ El jueves, con solo solicitudes pendientes de otro, sigue seleccionable.<br>=================== |

#### Código del test

_Archivo: `src/solicitudes/tests/test_solicitud_reserva.py` (líneas 2676–2708)_

```python
def test_ac9_003_dia_con_todos_sus_bloques_reservados(fases):
    """[AC9-003] Día con todos sus bloques reservados."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        fecha = _fecha_base()
        miercoles, jueves = fecha + timedelta(days=2), fecha + timedelta(days=3)
        # Otro solicitante tiene aceptados los seis bloques del miércoles de la primera semana pedible
        otro = _crear_usuario("otro@uach.cl", areas=[area])
        _solicitud_directa(otro, area, miercoles, _bloques_del_dia(miercoles), estado=Solicitud.EstadoValidacion.ACEPTADA)
        # y tiene solo pendientes los seis bloques del jueves.
        _solicitud_directa(otro, area, jueves, _bloques_del_dia(jueves))

    try:
        with fases.ejecucion():
            # Realizar `GET` al calendario del mes de cada uno de esos días.
            celda_miercoles = _celdas(_calendario(client, miercoles)).get(miercoles.isoformat())
            celda_jueves = _celdas(_calendario(client, jueves)).get(jueves.isoformat())

        with fases.verificacion():
            # El miércoles, con todo reservado, no es seleccionable.
            assert celda_miercoles is not None and not _seleccionable(celda_miercoles)
            # El jueves, con solo solicitudes pendientes de otro, sigue seleccionable.
            assert _seleccionable(celda_jueves)
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar las solicitudes, los usuarios y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario, otro], areas=[area])
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.0624 | 0 | 29 | 26 | 1 | 0.012 | 0.0004 | 0.001 | 14 | 0.914 | 0.78 |
| `da01bef` | 2026-12-14 | 5/5 | 0.0687 | 0 | 31 | 28 | 1 | 0.017 | 0.0005 | 0.001 | 15 | 0.955 | 0.819 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0705 | 0 | 33 | 30 | 1 | 0.018 | 0.0005 | 0.001 | 16 | 0.964 | 0.827 |
| `48375c8` | 2026-12-14 | 3/3 | 0.0705 | 0 | 33 | 30 | 1 | 0.018 | 0.0005 | 0.001 | 16 | 0.964 | 0.827 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0696 | 0 | 33 | 30 | 1 | 0.018 | 0.0005 | 0.001 | 16 | 0.964 | 0.827 |
| `b706282` | 2026-12-14 | 5/5 | 0.0703 | 0.0001 | 33 | 30 | 1 | 0.02 | 0.0006 | 0.001 | 16 | 0.963 | 0.825 |
| `e61af05` | 2026-12-14 | 5/5 | 0.0715 | 0 | 33 | 30 | 1 | 0.019 | 0.0006 | 0.001 | 16 | 0.998 | 0.851 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0716 | 0 | 33 | 30 | 1 | 0.019 | 0.0006 | 0.001 | 16 | 1 | 0.853 |
| `be6edc7` | 2026-12-14 | 5/5 | 0.072 | 0 | 33 | 30 | 1 | 0.018 | 0.0005 | 0.001 | 16 | 1 | 0.858 |
| `561bba1` | 2026-12-14 | 5/5 | 0.0724 | 0 | 33 | 30 | 1 | 0.015 | 0.0005 | 0.001 | 16 | 1.01 | 0.864 |
| `d7a12ff` | 2026-12-15 | 5/5 | 0.0746 | 0.0001 | 35 | 32 | 1 | 0.018 | 0.0005 | 0.001 | 17 | 1.01 | 0.866 |
| `72ac1e6` | 2026-12-15 | 5/5 | 0.0752 | 0 | 35 | 32 | 1 | 0.019 | 0.0005 | 0.001 | 17 | 1.01 | 0.866 |
| `0190b2b` | 2026-12-15 | 5/5 | 0.0745 | 0 | 35 | 32 | 1 | 0.014 | 0.0004 | 0.001 | 17 | 1.02 | 0.874 |
| `725d165` | 2026-12-15 | 3/3 | 0.074 | 0 | 35 | 32 | 1 | 0.014 | 0.0004 | 0.001 | 17 | 1.02 | 0.873 |
| `9d2b77c` | 2026-12-15 | 5/5 | 0.0738 | 0 | 35 | 32 | 1 | 0.011 | 0.0003 | 0.001 | 17 | 0.973 | 0.823 |
| `fe9d8f1` | 2026-12-15 | 5/5 | 0.0741 | 0 | 35 | 32 | 1 | 0.014 | 0.0004 | 0.001 | 17 | 0.979 | 0.83 |
| `50acfac` | 2026-12-15 | 3/3 | 0.0741 | 0 | 35 | 32 | 1 | 0.014 | 0.0004 | 0.001 | 17 | 0.98 | 0.83 |

### `test_ac9_004_dia_bloqueado_por_la_oficina`

| Campo | Valor |
| --- | --- |
| Salud | 74/100 |
| Última ejecución | 50acfac (2026-12-15 00:09:10) |
| Commits ejecutados | 55 |
| Primer commit PASSED | 8d11c4c (2026-12-14 23:20:41) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC9-004] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC9: Selección restringida a días con bloques disponibles |
| Descripción del criterio | Dentro de la vista de calendario (mensual), solamente los días que tengan bloques disponibles sean seleccionables para el solicitante. |
| Descripción del caso de prueba | Día bloqueado por la Oficina (comprobar que un día bloqueado completo por feriado, mantención o evento no es seleccionable y que un bloqueo parcial mantiene seleccionable el día si le queda algún bloque libre) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0895 | 0.0774 | 0.0866 | 0.0877 | 0.0866 | Mediana | 0.093 | 100 |
| Verificación | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| Consultas DB | 43 | 36 | 40 | 40.9 | 40 | Mediana | 43 | 0 |
| Lectura | 40 | 33 | 37 | 37.9 | 37 | Mediana | 40 | 0 |
| Escritura | 1 | 1 | 1 | 1 | 1 | Mediana | 1 | 100 |
| T. DB total | 0.019 | 0.018 | 0.022 | 0.0219 | 0.022 | Mediana | 0.025 | 100 |
| T. DB prom. | 0.0004 | 0.0004 | 0.0005 | 0.000529 | 0.0005 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 21 | 17 | 19 | 19.6 | ≤2 | Absoluta | 21 | 0 |
| Mem. peak | 1.25 | 1.14 | 1.23 | 1.23 | 1.23 | Mediana | 1.29 | 74 |
| Mem. final | 1.07 | 0.973 | 1.05 | 1.05 | 1.05 | Mediana | 1.11 | 70 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.<br>✓ El martes de la primera semana pedible está bloqueado completo por feriado.<br>✓ El miércoles solo tiene bloqueado por mantención el bloque de las 08:10.<br>=================== | ===================<br>✓ Cerrar sesión y limpiar cookies del cliente HTTP.<br>✓ Eliminar los bloqueos, el usuario y el área de prueba creados en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Realizar `GET` al calendario del mes de cada uno de esos días.<br>✓ Consultar los bloques del miércoles.<br>=================== | ===================<br>✓ El martes bloqueado completo no es seleccionable.<br>✓ El miércoles con bloqueo parcial sigue seleccionable<br>✓ y ofrece sus bloques sin el de las 08:10.<br>=================== |

#### Código del test

_Archivo: `src/solicitudes/tests/test_solicitud_reserva.py` (líneas 2711–2748)_

```python
def test_ac9_004_dia_bloqueado_por_la_oficina(fases):
    """[AC9-004] Día bloqueado por la Oficina."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        fecha = _fecha_base()
        martes, miercoles = fecha + timedelta(days=1), fecha + timedelta(days=2)
        # El martes de la primera semana pedible está bloqueado completo por feriado.
        completo = Bloqueo.objects.create(desde=martes, hasta=martes, motivo=Motivo.FERIADO)
        # El miércoles solo tiene bloqueado por mantención el bloque de las 08:10.
        parcial = Bloqueo.objects.create(desde=miercoles, hasta=miercoles, bloque=_bloque(miercoles, "08:10"),
                                         motivo=Motivo.MANTENCION)

    try:
        with fases.ejecucion():
            # Realizar `GET` al calendario del mes de cada uno de esos días.
            celda_martes = _celdas(_calendario(client, martes)).get(martes.isoformat())
            celda_miercoles = _celdas(_calendario(client, miercoles)).get(miercoles.isoformat())
            # Consultar los bloques del miércoles.
            tarjetas = _tarjetas_bloques(_dom(client.get(_url("bloques_dia", fecha=miercoles.isoformat(), paso=1))))

        with fases.verificacion():
            # El martes bloqueado completo no es seleccionable.
            assert celda_martes is not None and not _seleccionable(celda_martes)
            # El miércoles con bloqueo parcial sigue seleccionable
            assert _seleccionable(celda_miercoles)
            # y ofrece sus bloques sin el de las 08:10.
            assert "08:10 - 09:40" not in tarjetas
            assert len(tarjetas) == 5
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar los bloqueos, el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area], bloqueos=[completo, parcial])
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.0774 | 0 | 36 | 33 | 1 | 0.018 | 0.0005 | 0.001 | 17 | 1.14 | 0.973 |
| `da01bef` | 2026-12-14 | 5/5 | 0.0837 | 0 | 38 | 35 | 1 | 0.021 | 0.0006 | 0.001 | 18 | 1.18 | 1.01 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0852 | 0 | 40 | 37 | 1 | 0.023 | 0.0006 | 0.001 | 19 | 1.19 | 1.02 |
| `48375c8` | 2026-12-14 | 3/3 | 0.0852 | 0 | 40 | 37 | 1 | 0.022 | 0.0005 | 0.001 | 19 | 1.19 | 1.02 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0852 | 0 | 40 | 37 | 1 | 0.022 | 0.0005 | 0.001 | 19 | 1.19 | 1.02 |
| `b706282` | 2026-12-14 | 5/5 | 0.0866 | 0 | 40 | 37 | 1 | 0.023 | 0.0006 | 0.001 | 19 | 1.19 | 1.02 |
| `e61af05` | 2026-12-14 | 5/5 | 0.0865 | 0 | 40 | 37 | 1 | 0.023 | 0.0006 | 0.001 | 19 | 1.23 | 1.04 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0864 | 0 | 40 | 37 | 1 | 0.02 | 0.0005 | 0.001 | 19 | 1.22 | 1.04 |
| `be6edc7` | 2026-12-14 | 5/5 | 0.0882 | 0 | 40 | 37 | 1 | 0.022 | 0.0005 | 0.001 | 19 | 1.23 | 1.05 |
| `561bba1` | 2026-12-14 | 5/5 | 0.0862 | 0 | 40 | 37 | 1 | 0.023 | 0.0006 | 0.001 | 19 | 1.24 | 1.05 |
| `d7a12ff` | 2026-12-15 | 5/5 | 0.0919 | 0 | 43 | 40 | 1 | 0.025 | 0.0006 | 0.001 | 21 | 1.28 | 1.1 |
| `72ac1e6` | 2026-12-15 | 5/5 | 0.093 | 0 | 43 | 40 | 1 | 0.022 | 0.0005 | 0.001 | 21 | 1.28 | 1.1 |
| `0190b2b` | 2026-12-15 | 5/5 | 0.0927 | 0 | 43 | 40 | 1 | 0.022 | 0.0005 | 0.001 | 21 | 1.29 | 1.11 |
| `725d165` | 2026-12-15 | 3/3 | 0.0927 | 0 | 43 | 40 | 1 | 0.022 | 0.0005 | 0.001 | 21 | 1.29 | 1.11 |
| `9d2b77c` | 2026-12-15 | 5/5 | 0.0907 | 0 | 43 | 40 | 1 | 0.023 | 0.0005 | 0.001 | 21 | 1.24 | 1.06 |
| `fe9d8f1` | 2026-12-15 | 5/5 | 0.0904 | 0 | 43 | 40 | 1 | 0.023 | 0.0005 | 0.001 | 21 | 1.25 | 1.07 |
| `50acfac` | 2026-12-15 | 3/3 | 0.0895 | 0 | 43 | 40 | 1 | 0.019 | 0.0004 | 0.001 | 21 | 1.25 | 1.07 |

### `test_ac9_005_dias_fuera_del_periodo_permitido`

| Campo | Valor |
| --- | --- |
| Salud | 52/100 |
| Última ejecución | 50acfac (2026-12-15 00:09:10) |
| Commits ejecutados | 55 |
| Primer commit PASSED | dc057b4 (2026-12-14 22:50:11) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC9-005] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC9: Selección restringida a días con bloques disponibles |
| Descripción del criterio | Dentro de la vista de calendario (mensual), solamente los días que tengan bloques disponibles sean seleccionables para el solicitante. |
| Descripción del caso de prueba | Días fuera del período permitido (garantizar que los días anteriores a la primera fecha pedible, según el desfase y el corte semanal, y los posteriores al máximo de anticipación no son seleccionables) |
| Nota | El corte semanal se fuerza con `Parametros` (`pedir_dia`/`pedir_hora`): domingo 23:59 nunca está pasado y lunes 00:00 siempre lo está. Los parámetros originales se restauran en el teardown. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0998 | 0.0724 | 0.0834 | 0.0854 | 0.0834 | Mediana | 0.103 | 17 |
| Verificación | 0.0001 | 0.0001 | 0.0001 | 1.0e-4 | 0.0001 | Mediana | 0.0001 | 100 |
| Consultas DB | 52 | 34 | 43 | 42.5 | 34 | Mín. especial | 52 | 0 |
| Lectura | 48 | 30 | 39 | 38.5 | 30 | Mín. especial | 48 | 0 |
| Escritura | 2 | 2 | 2 | 2 | 2 | Mediana | 2 | 100 |
| T. DB total | 0.026 | 0.009 | 0.02 | 0.0205 | 0.02 | Mediana | 0.029 | 33 |
| T. DB prom. | 0.0005 | 0.0002 | 0.0005 | 0.000492 | 0.0005 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 25 | 14 | 20 | 19.3 | ≤2 | Absoluta | 25 | 0 |
| Mem. peak | 1.29 | 1.11 | 1.19 | 1.21 | 1.19 | Mediana | 1.33 | 31 |
| Mem. final | 1.04 | 0.908 | 0.969 | 0.982 | 0.969 | Mediana | 1.08 | 40 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.<br>✓ Parámetros con el corte semanal el domingo a las 23:59 (aún no pasado), guardando los originales.<br>✓ Primera fecha pedible antes del corte (`antes_del_corte`) y último día pedible (`maxima`).<br>=================== | ===================<br>✓ Restaurar el corte semanal original de los parámetros.<br>✓ Cerrar sesión y limpiar cookies del cliente HTTP.<br>✓ Eliminar el usuario y el área de prueba creados en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Realizar `GET` al calendario del mes de la primera fecha pedible y del mes del máximo.<br>✓ Mover el corte semanal al lunes a las 00:00 (ya pasado) y repetir la consulta del primer mes.<br>=================== | ===================<br>✓ Antes del corte, la primera fecha pedible es seleccionable<br>✓ y el lunes de la semana anterior no lo es.<br>✓ Pasado el corte, esa misma fecha deja de ser seleccionable y lo es la del lunes siguiente.<br>✓ Ninguna fecha posterior al máximo de anticipación es seleccionable.<br>=================== |

#### Código del test

_Archivo: `src/solicitudes/tests/test_solicitud_reserva.py` (líneas 2751–2799)_

```python
def test_ac9_005_dias_fuera_del_periodo_permitido(fases):
    """[AC9-005] Días fuera del período permitido."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        # Parámetros con el corte semanal el domingo a las 23:59 (aún no pasado), guardando los originales.
        parametros = Parametros.cargar()
        originales = (parametros.pedir_dia, parametros.pedir_hora)
        parametros.pedir_dia, parametros.pedir_hora = 6, time(23, 59)
        parametros.save()
        # Primera fecha pedible antes del corte (`antes_del_corte`) y último día pedible (`maxima`).
        antes_del_corte = primera_fecha_pedible()
        _, maxima = _limites()

    try:
        with fases.ejecucion():
            # Realizar `GET` al calendario del mes de la primera fecha pedible y del mes del máximo.
            antes = _celdas(_calendario(client, antes_del_corte))
            final = _celdas(_calendario(client, maxima))
            # Mover el corte semanal al lunes a las 00:00 (ya pasado) y repetir la consulta del primer mes.
            parametros.pedir_dia, parametros.pedir_hora = 0, time(0, 0)
            parametros.save()
            despues = _celdas(_calendario(client, antes_del_corte))

        with fases.verificacion():
            # Antes del corte, la primera fecha pedible es seleccionable
            assert _seleccionable(antes.get(antes_del_corte.isoformat()))
            # y el lunes de la semana anterior no lo es.
            assert not _seleccionable(antes.get((antes_del_corte - timedelta(days=7)).isoformat()))
            # Pasado el corte, esa misma fecha deja de ser seleccionable y lo es la del lunes siguiente.
            assert not _seleccionable(despues.get(antes_del_corte.isoformat()))
            siguiente = antes_del_corte + timedelta(days=7)
            if siguiente.isoformat() in despues:
                assert _seleccionable(despues.get(siguiente.isoformat()))
            # Ninguna fecha posterior al máximo de anticipación es seleccionable.
            assert not any(_seleccionable(td) for texto, td in final.items() if date.fromisoformat(texto) > maxima)
            assert (maxima + timedelta(days=1)).isoformat() not in final
    finally:
        with fases.teardown():
            # Restaurar el corte semanal original de los parámetros.
            parametros.pedir_dia, parametros.pedir_hora = originales
            parametros.save()
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-12-14 | 5/5 | 0.0727 | 0.0001 | 43 | 39 | 2 | 0.018 | 0.0004 | 0.001 | 20 | 1.14 | 0.925 |
| `23d383d` | 2026-12-14 | 5/5 | 0.0729 | 0.0001 | 43 | 39 | 2 | 0.016 | 0.0004 | 0.001 | 20 | 1.14 | 0.927 |
| `b7b9a84` | 2026-12-14 | 5/5 | 0.0732 | 0.0001 | 43 | 39 | 2 | 0.018 | 0.0004 | 0.001 | 20 | 1.14 | 0.927 |
| `78208b6` | 2026-12-14 | 5/5 | 0.0727 | 0.0001 | 34 | 30 | 2 | 0.018 | 0.0005 | 0.001 | 14 | 1.12 | 0.909 |
| `124ae67` | 2026-12-14 | 5/5 | 0.0724 | 0.0001 | 34 | 30 | 2 | 0.016 | 0.0005 | 0.001 | 14 | 1.11 | 0.908 |
| `73fdaab` | 2026-12-14 | 5/5 | 0.0737 | 0.0001 | 34 | 30 | 2 | 0.02 | 0.0006 | 0.001 | 14 | 1.12 | 0.913 |
| `4ce86c7` | 2026-12-14 | 5/5 | 0.0733 | 0.0001 | 34 | 30 | 2 | 0.02 | 0.0006 | 0.001 | 14 | 1.12 | 0.914 |
| `c199a04` | 2026-12-14 | 3/3 | 0.0733 | 0.0001 | 34 | 30 | 2 | 0.02 | 0.0006 | 0.001 | 14 | 1.12 | 0.915 |
| `9e699cd` | 2026-12-14 | 3/3 | 0.0733 | 0.0001 | 34 | 30 | 2 | 0.018 | 0.0005 | 0.001 | 14 | 1.12 | 0.913 |
| `09db5d1` | 2026-12-14 | 5/5 | 0.0745 | 0.0001 | 34 | 30 | 2 | 0.018 | 0.0005 | 0.001 | 14 | 1.14 | 0.931 |
| `528b490` | 2026-12-14 | 3/3 | 0.0745 | 0.0001 | 34 | 30 | 2 | 0.018 | 0.0005 | 0.001 | 14 | 1.14 | 0.93 |
| `45106e9` | 2026-12-14 | 3/3 | 0.0745 | 0.0001 | 34 | 30 | 2 | 0.018 | 0.0005 | 0.001 | 14 | 1.14 | 0.93 |
| `27d62e3` | 2026-12-14 | 3/3 | 0.0736 | 0.0001 | 34 | 30 | 2 | 0.016 | 0.0005 | 0.001 | 14 | 1.14 | 0.931 |
| `f8fdf0a` | 2026-12-14 | 3/3 | 0.0736 | 0.0001 | 34 | 30 | 2 | 0.016 | 0.0005 | 0.001 | 14 | 1.14 | 0.931 |
| `5f0ab22` | 2026-12-14 | 3/3 | 0.0736 | 0.0001 | 34 | 30 | 2 | 0.016 | 0.0005 | 0.001 | 14 | 1.14 | 0.931 |
| `5980ffd` | 2026-12-14 | 3/3 | 0.0736 | 0.0001 | 34 | 30 | 2 | 0.016 | 0.0005 | 0.001 | 14 | 1.14 | 0.932 |
| `94b675a` | 2026-12-14 | 5/5 | 0.0734 | 0.0001 | 34 | 30 | 2 | 0.019 | 0.0006 | 0.001 | 14 | 1.14 | 0.929 |
| `2865189` | 2026-12-14 | 5/5 | 0.0833 | 0.0001 | 40 | 36 | 2 | 0.022 | 0.0005 | 0.001 | 19 | 1.19 | 0.969 |
| `0036d3b` | 2026-12-14 | 5/5 | 0.0835 | 0.0001 | 40 | 36 | 2 | 0.022 | 0.0005 | 0.001 | 19 | 1.19 | 0.969 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.0852 | 0.0001 | 43 | 39 | 2 | 0.022 | 0.0005 | 0.001 | 19 | 1.2 | 0.975 |
| `da01bef` | 2026-12-14 | 5/5 | 0.0929 | 0.0001 | 46 | 42 | 2 | 0.021 | 0.0005 | 0.001 | 21 | 1.25 | 1.02 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0949 | 0.0001 | 49 | 45 | 2 | 0.009 | 0.0002 | 0.001 | 23 | 1.25 | 1.02 |
| `48375c8` | 2026-12-14 | 3/3 | 0.0949 | 0.0001 | 49 | 45 | 2 | 0.009 | 0.0002 | 0.001 | 23 | 1.25 | 1.02 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0949 | 0.0001 | 49 | 45 | 2 | 0.009 | 0.0002 | 0.001 | 23 | 1.26 | 1.03 |
| `b706282` | 2026-12-14 | 5/5 | 0.0958 | 0.0001 | 49 | 45 | 2 | 0.028 | 0.0006 | 0.001 | 23 | 1.26 | 1.03 |
| `e61af05` | 2026-12-14 | 5/5 | 0.0967 | 0.0001 | 49 | 45 | 2 | 0.021 | 0.0004 | 0.001 | 23 | 1.3 | 1.05 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0982 | 0.0001 | 49 | 45 | 2 | 0.026 | 0.0005 | 0.001 | 23 | 1.3 | 1.05 |
| `be6edc7` | 2026-12-14 | 5/5 | 0.099 | 0.0001 | 49 | 45 | 2 | 0.028 | 0.0006 | 0.001 | 23 | 1.3 | 1.06 |
| `561bba1` | 2026-12-14 | 5/5 | 0.0992 | 0.0001 | 49 | 45 | 2 | 0.028 | 0.0006 | 0.001 | 23 | 1.31 | 1.07 |
| `d7a12ff` | 2026-12-15 | 5/5 | 0.102 | 0.0001 | 52 | 48 | 2 | 0.029 | 0.0006 | 0.001 | 25 | 1.32 | 1.07 |
| `72ac1e6` | 2026-12-15 | 5/5 | 0.102 | 0.0001 | 52 | 48 | 2 | 0.026 | 0.0005 | 0.001 | 25 | 1.32 | 1.07 |
| `0190b2b` | 2026-12-15 | 5/5 | 0.103 | 0.0001 | 52 | 48 | 2 | 0.029 | 0.0006 | 0.001 | 25 | 1.33 | 1.08 |
| `725d165` | 2026-12-15 | 3/3 | 0.103 | 0.0001 | 52 | 48 | 2 | 0.029 | 0.0006 | 0.001 | 25 | 1.33 | 1.08 |
| `9d2b77c` | 2026-12-15 | 5/5 | 0.0985 | 0.0001 | 52 | 48 | 2 | 0.026 | 0.0005 | 0.001 | 25 | 1.28 | 1.03 |
| `fe9d8f1` | 2026-12-15 | 5/5 | 0.0998 | 0.0001 | 52 | 48 | 2 | 0.026 | 0.0005 | 0.001 | 25 | 1.28 | 1.03 |
| `50acfac` | 2026-12-15 | 3/3 | 0.0998 | 0.0001 | 52 | 48 | 2 | 0.026 | 0.0005 | 0.001 | 25 | 1.29 | 1.04 |

### `test_ac9_007_cambios_de_jornada_reflejados`

| Campo | Valor |
| --- | --- |
| Salud | 80/100 |
| Última ejecución | 50acfac (2026-12-15 00:09:10) |
| Commits ejecutados | 55 |
| Primer commit PASSED | 8d11c4c (2026-12-14 23:20:41) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC9-007] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC9: Selección restringida a días con bloques disponibles |
| Descripción del criterio | Dentro de la vista de calendario (mensual), solamente los días que tengan bloques disponibles sean seleccionables para el solicitante. |
| Descripción del caso de prueba | Cambios de jornada reflejados en la selección (asegurar que los bloques agregados solo para una fecha y los bloques desactivados se reflejan correctamente en los días seleccionables) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0873 | 0.077 | 0.0859 | 0.0856 | 0.0859 | Mediana | 0.0898 | 100 |
| Verificación | 0.0001 | 0.0001 | 0.0001 | 0.0001 | 0.0001 | Mediana | 0.0001 | 100 |
| Consultas DB | 43 | 36 | 40 | 40.9 | 40 | Mediana | 43 | 0 |
| Lectura | 40 | 33 | 37 | 37.9 | 37 | Mediana | 40 | 0 |
| Escritura | 1 | 1 | 1 | 1 | 1 | Mediana | 1 | 100 |
| T. DB total | 0.019 | 0.011 | 0.019 | 0.0191 | 0.019 | Mediana | 0.023 | 100 |
| T. DB prom. | 0.0004 | 0.0003 | 0.0005 | 0.000476 | 0.0005 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 18 | 14 | 16 | 16.6 | ≤2 | Absoluta | 18 | 0 |
| Mem. peak | 1.21 | 1.12 | 1.21 | 1.2 | 1.21 | Mediana | 1.25 | 100 |
| Mem. final | 1.03 | 0.951 | 1.02 | 1.02 | 1.02 | Mediana | 1.07 | 100 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.<br>✓ Bloque agregado solo para el sábado de la primera semana pedible (10:00 - 11:30).<br>✓ Bloques de plantilla del miércoles desactivados.<br>=================== | ===================<br>✓ Cerrar sesión y limpiar cookies del cliente HTTP.<br>✓ Eliminar el bloque del sábado y reactivar los del miércoles.<br>✓ Eliminar el usuario y el área de prueba creados en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Realizar `GET` al calendario del mes de cada uno de esos días.<br>✓ Consultar los bloques del sábado.<br>=================== | ===================<br>✓ El sábado con su bloque agregado es seleccionable<br>✓ y ofrece solo el bloque `"10:00 - 11:30"`.<br>✓ El sábado siguiente, sin bloque agregado, no es seleccionable.<br>✓ El miércoles con sus bloques desactivados no es seleccionable.<br>=================== |

#### Código del test

_Archivo: `src/solicitudes/tests/test_solicitud_reserva.py` (líneas 2835–2875)_

```python
def test_ac9_007_cambios_de_jornada_reflejados(fases):
    """[AC9-007] Cambios de jornada reflejados en la selección."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        fecha = _fecha_base()
        miercoles, sabado = fecha + timedelta(days=2), fecha + timedelta(days=5)
        # Bloque agregado solo para el sábado de la primera semana pedible (10:00 - 11:30).
        extra = Bloque.objects.create(dia=5, inicio=time(10, 0), termino=time(11, 30), fecha=sabado)
        # Bloques de plantilla del miércoles desactivados.
        desactivados = _desactivar_dia(2)

    try:
        with fases.ejecucion():
            # Realizar `GET` al calendario del mes de cada uno de esos días.
            celdas_sabado = _celdas(_calendario(client, sabado))
            celda_miercoles = _celdas(_calendario(client, miercoles)).get(miercoles.isoformat())
            # Consultar los bloques del sábado.
            tarjetas = _tarjetas_bloques(_dom(client.get(_url("bloques_dia", fecha=sabado.isoformat(), paso=1))))

        with fases.verificacion():
            # El sábado con su bloque agregado es seleccionable
            assert _seleccionable(celdas_sabado.get(sabado.isoformat()))
            # y ofrece solo el bloque `"10:00 - 11:30"`.
            assert list(tarjetas) == ["10:00 - 11:30"]
            # El sábado siguiente, sin bloque agregado, no es seleccionable.
            assert not _seleccionable(celdas_sabado.get((sabado + timedelta(days=7)).isoformat()))
            # El miércoles con sus bloques desactivados no es seleccionable.
            assert celda_miercoles is not None and not _seleccionable(celda_miercoles)
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Eliminar el bloque del sábado y reactivar los del miércoles.
            extra.delete()
            _reactivar(desactivados)
            # Eliminar el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.077 | 0.0001 | 36 | 33 | 1 | 0.017 | 0.0005 | 0.001 | 14 | 1.12 | 0.951 |
| `da01bef` | 2026-12-14 | 5/5 | 0.0826 | 0.0001 | 38 | 35 | 1 | 0.019 | 0.0005 | 0.001 | 15 | 1.16 | 0.988 |
| `29a9106` | 2026-12-14 | 5/5 | 0.0835 | 0.0001 | 40 | 37 | 1 | 0.019 | 0.0005 | 0.001 | 16 | 1.17 | 0.997 |
| `48375c8` | 2026-12-14 | 3/3 | 0.0835 | 0.0001 | 40 | 37 | 1 | 0.019 | 0.0005 | 0.001 | 16 | 1.17 | 0.998 |
| `b906a21` | 2026-12-14 | 3/3 | 0.0835 | 0.0001 | 40 | 37 | 1 | 0.019 | 0.0005 | 0.001 | 16 | 1.17 | 0.998 |
| `b706282` | 2026-12-14 | 5/5 | 0.0839 | 0.0001 | 40 | 37 | 1 | 0.019 | 0.0005 | 0.001 | 16 | 1.17 | 0.996 |
| `e61af05` | 2026-12-14 | 5/5 | 0.0847 | 0.0001 | 40 | 37 | 1 | 0.019 | 0.0005 | 0.001 | 16 | 1.21 | 1.02 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.0859 | 0.0001 | 40 | 37 | 1 | 0.022 | 0.0005 | 0.001 | 16 | 1.21 | 1.02 |
| `be6edc7` | 2026-12-14 | 5/5 | 0.0865 | 0.0001 | 40 | 37 | 1 | 0.023 | 0.0006 | 0.001 | 16 | 1.21 | 1.02 |
| `561bba1` | 2026-12-14 | 5/5 | 0.0856 | 0.0001 | 40 | 37 | 1 | 0.018 | 0.0005 | 0.001 | 16 | 1.22 | 1.03 |
| `d7a12ff` | 2026-12-15 | 5/5 | 0.0879 | 0.0001 | 43 | 40 | 1 | 0.018 | 0.0004 | 0.001 | 18 | 1.24 | 1.06 |
| `72ac1e6` | 2026-12-15 | 5/5 | 0.0898 | 0.0001 | 43 | 40 | 1 | 0.022 | 0.0005 | 0.001 | 18 | 1.24 | 1.06 |
| `0190b2b` | 2026-12-15 | 5/5 | 0.0889 | 0.0001 | 43 | 40 | 1 | 0.021 | 0.0005 | 0.001 | 18 | 1.25 | 1.07 |
| `725d165` | 2026-12-15 | 3/3 | 0.0889 | 0.0001 | 43 | 40 | 1 | 0.021 | 0.0005 | 0.001 | 18 | 1.25 | 1.07 |
| `9d2b77c` | 2026-12-15 | 5/5 | 0.0877 | 0.0001 | 43 | 40 | 1 | 0.011 | 0.0003 | 0.001 | 18 | 1.2 | 1.02 |
| `fe9d8f1` | 2026-12-15 | 5/5 | 0.0873 | 0.0001 | 43 | 40 | 1 | 0.019 | 0.0004 | 0.001 | 18 | 1.21 | 1.03 |
| `50acfac` | 2026-12-15 | 3/3 | 0.0873 | 0.0001 | 43 | 40 | 1 | 0.019 | 0.0004 | 0.001 | 18 | 1.21 | 1.03 |

### `test_ac9_008_rechazo_en_servidor_de_fechas_no_seleccionables`

| Campo | Valor |
| --- | --- |
| Salud | 80/100 |
| Última ejecución | 50acfac (2026-12-15 00:09:10) |
| Commits ejecutados | 55 |
| Primer commit PASSED | 8d11c4c (2026-12-14 23:20:41) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC9-008] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC9: Selección restringida a días con bloques disponibles |
| Descripción del criterio | Dentro de la vista de calendario (mensual), solamente los días que tengan bloques disponibles sean seleccionables para el solicitante. |
| Descripción del caso de prueba | Rechazo en servidor de fechas no seleccionables (impedir que mediante una dirección o un envío manipulado se consulten o soliciten bloques de un fin de semana, una fecha pasada, fuera de período, sin bloques o con formato inválido) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.178 | 0.152 | 0.169 | 0.172 | 0.169 | Mediana | 0.185 | 100 |
| Verificación | 0.0157 | 0.0146 | 0.0153 | 0.0152 | 0.0153 | Mediana | 0.0157 | 100 |
| Consultas DB | 128 | 103 | 113 | 118 | 113 | Mediana | 128 | 0 |
| Lectura | 125 | 100 | 110 | 115 | 110 | Mediana | 125 | 0 |
| Escritura | 1 | 1 | 1 | 1 | 1 | Mediana | 1 | 100 |
| T. DB total | 0.044 | 0.012 | 0.05 | 0.0467 | 0.05 | Mediana | 0.059 | 100 |
| T. DB prom. | 0.0003 | 0.0001 | 0.0004 | 0.0004 | 0.0004 | Mediana | 0.0005 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 97 | 80 | 88 | 91 | ≤2 | Absoluta | 97 | 0 |
| Mem. peak | 1.45 | 1.33 | 1.45 | 1.44 | 1.45 | Mediana | 1.49 | 100 |
| Mem. final | 1.17 | 1.06 | 1.17 | 1.16 | 1.17 | Mediana | 1.22 | 100 |

#### Diseño del caso de prueba

| Setup (Precondiciones) | Teardown (Limpieza) |
| --- | --- |
| ===================<br>✓ Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.<br>✓ Los martes quedan sin jornada (bloques de plantilla del martes desactivados).<br>✓ Fechas manipuladas y error esperado al enviarlas con el bloque de las 08:10 del lunes: sábado → bloques no disponibles; fecha pasada y posterior al máximo → `"La fecha seleccionada no está dentro del período permitido."`; martes sin jornada → bloques no disponibles; `"2026-13-45"` → `"Por favor, selecciona un día disponible en el calendario."`.<br>=================== | ===================<br>✓ Cerrar sesión y limpiar cookies del cliente HTTP.<br>✓ Reactivar los bloques del martes.<br>✓ Eliminar el usuario y el área de prueba creados en base de datos.<br>=================== |
| **Ejecución (Pasos)** | **Verificación (Resultado esperado)** |
| ===================<br>✓ Consultar `/solicitar/bloques/?fecha=<fecha>&paso=1` con cada fecha manipulada.<br>✓ Enviar el paso 1 con cada fecha manipulada y el bloque de las 08:10 del lunes.<br>✓ Realizar `GET` a `/solicitar/?paso=2`.<br>=================== | ===================<br>✓ Cada consulta no ofrece bloques y dice `"No hay bloques disponibles para esta fecha."`.<br>✓ Cada envío retorna `200 OK` con su error esperado.<br>✓ El paso 2 no es accesible: redirige con `302` a `/solicitar/?paso=1`.<br>=================== |

#### Código del test

_Archivo: `src/solicitudes/tests/test_solicitud_reserva.py` (líneas 2878–2929)_

```python
def test_ac9_008_rechazo_en_servidor_de_fechas_no_seleccionables(fases):
    """[AC9-008] Rechazo en servidor de fechas no seleccionables."""
    with fases.setup():
        # Área activa `"Comunicación Audiovisual"` y solicitante asociado solo a ella, con sesión iniciada.
        area = _crear_area("Comunicación Audiovisual")
        usuario = _crear_usuario("solicitante@uach.cl", areas=[area])
        client = _cliente(usuario)
        fecha = _fecha_base()
        _, maxima = _limites()
        lunes = _bloque(fecha, "08:10")
        # Los martes quedan sin jornada (bloques de plantilla del martes desactivados).
        desactivados = _desactivar_dia(1)
        fuera = "La fecha seleccionada no está dentro del período permitido."
        no_disponible = "Uno o más de los bloques seleccionados ya no están disponibles. Por favor, selecciona otros."
        # Fechas manipuladas y error esperado al enviarlas con el bloque de las 08:10 del lunes: sábado → bloques no disponibles; fecha pasada y posterior al máximo → `"La fecha seleccionada no está dentro del período permitido."`; martes sin jornada → bloques no disponibles; `"2026-13-45"` → `"Por favor, selecciona un día disponible en el calendario."`.
        casos = {
            "sábado": ((fecha + timedelta(days=5)).isoformat(), no_disponible),
            "pasada": ((fecha - timedelta(days=28)).isoformat(), fuera),
            "posterior al máximo": ((maxima + timedelta(days=3)).isoformat(), fuera),
            "sin jornada": ((fecha + timedelta(days=1)).isoformat(), no_disponible),
            "formato inválido": ("2026-13-45", "Por favor, selecciona un día disponible en el calendario."),
        }

    try:
        with fases.ejecucion():
            # Consultar `/solicitar/bloques/?fecha=<fecha>&paso=1` con cada fecha manipulada.
            consultas = {n: _dom(client.get(_url("bloques_dia", fecha=f, paso=1))) for n, (f, _) in casos.items()}
            # Enviar el paso 1 con cada fecha manipulada y el bloque de las 08:10 del lunes.
            envios = {n: _post_horario(client, f, [lunes]) for n, (f, _) in casos.items()}
            # Realizar `GET` a `/solicitar/?paso=2`.
            avance = client.get(_url("solicitar", paso=2))

        with fases.verificacion():
            for nombre, (_, mensaje) in casos.items():
                # Cada consulta no ofrece bloques y dice `"No hay bloques disponibles para esta fecha."`.
                assert not _tarjetas_bloques(consultas[nombre]), nombre
                assert "No hay bloques disponibles para esta fecha." in consultas[nombre].texto, nombre
                # Cada envío retorna `200 OK` con su error esperado.
                assert envios[nombre].status_code == 200, nombre
                assert mensaje in _errores(_dom(envios[nombre])), nombre
            # El paso 2 no es accesible: redirige con `302` a `/solicitar/?paso=1`.
            assert avance.status_code == 302
            assert avance["Location"] == "/solicitar/?paso=1"
    finally:
        with fases.teardown():
            # Cerrar sesión y limpiar cookies del cliente HTTP.
            client.logout()
            client.cookies.clear()
            # Reactivar los bloques del martes.
            _reactivar(desactivados)
            # Eliminar el usuario y el área de prueba creados en base de datos.
            _eliminar(usuarios=[usuario], areas=[area])
```

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Consultas DB | Lectura | Escritura | T. DB total | T. DB prom. | Consulta lenta | Duplicadas (abs.) | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-12-14 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-12-14 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-12-14 | 5/5 | 0.152 | 0.0147 | 103 | 100 | 1 | 0.037 | 0.0004 | 0.001 | 80 | 1.33 | 1.06 |
| `da01bef` | 2026-12-14 | 5/5 | 0.164 | 0.0147 | 108 | 105 | 1 | 0.048 | 0.0004 | 0.001 | 84 | 1.39 | 1.12 |
| `29a9106` | 2026-12-14 | 5/5 | 0.165 | 0.0146 | 113 | 110 | 1 | 0.043 | 0.0004 | 0.001 | 88 | 1.41 | 1.13 |
| `48375c8` | 2026-12-14 | 3/3 | 0.165 | 0.0146 | 113 | 110 | 1 | 0.043 | 0.0004 | 0.001 | 88 | 1.4 | 1.13 |
| `b906a21` | 2026-12-14 | 3/3 | 0.165 | 0.0146 | 113 | 110 | 1 | 0.043 | 0.0004 | 0.001 | 88 | 1.4 | 1.13 |
| `b706282` | 2026-12-14 | 5/5 | 0.167 | 0.0148 | 113 | 110 | 1 | 0.057 | 0.0005 | 0.001 | 88 | 1.4 | 1.13 |
| `e61af05` | 2026-12-14 | 5/5 | 0.169 | 0.0152 | 113 | 110 | 1 | 0.05 | 0.0004 | 0.001 | 88 | 1.44 | 1.17 |
| `2aa7fc9` | 2026-12-14 | 5/5 | 0.168 | 0.0152 | 113 | 110 | 1 | 0.051 | 0.0005 | 0.001 | 88 | 1.44 | 1.17 |
| `be6edc7` | 2026-12-14 | 5/5 | 0.169 | 0.0154 | 113 | 110 | 1 | 0.054 | 0.0005 | 0.001 | 88 | 1.45 | 1.18 |
| `561bba1` | 2026-12-14 | 5/5 | 0.168 | 0.0153 | 113 | 110 | 1 | 0.012 | 0.0001 | 0.001 | 88 | 1.45 | 1.18 |
| `d7a12ff` | 2026-12-15 | 5/5 | 0.18 | 0.0153 | 128 | 125 | 1 | 0.051 | 0.0004 | 0.001 | 97 | 1.49 | 1.21 |
| `72ac1e6` | 2026-12-15 | 5/5 | 0.185 | 0.0154 | 128 | 125 | 1 | 0.051 | 0.0004 | 0.001 | 97 | 1.49 | 1.21 |
| `0190b2b` | 2026-12-15 | 5/5 | 0.184 | 0.0156 | 128 | 125 | 1 | 0.051 | 0.0004 | 0.001 | 97 | 1.49 | 1.22 |
| `725d165` | 2026-12-15 | 3/3 | 0.184 | 0.0156 | 128 | 125 | 1 | 0.051 | 0.0004 | 0.001 | 97 | 1.49 | 1.22 |
| `9d2b77c` | 2026-12-15 | 5/5 | 0.179 | 0.0157 | 128 | 125 | 1 | 0.059 | 0.0005 | 0.001 | 97 | 1.45 | 1.17 |
| `fe9d8f1` | 2026-12-15 | 5/5 | 0.178 | 0.0157 | 128 | 125 | 1 | 0.049 | 0.0004 | 0.001 | 97 | 1.45 | 1.17 |
| `50acfac` | 2026-12-15 | 3/3 | 0.178 | 0.0157 | 128 | 125 | 1 | 0.044 | 0.0003 | 0.001 | 97 | 1.45 | 1.17 |
