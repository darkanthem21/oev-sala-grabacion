# Informe de salud de métricas

| Campo | Valor |
| --- | --- |
| Historia de usuario | US-04: Panel de administrador |
| Último commit | de79529 |
| Criterios de aceptación | 7 |
| Fecha del último commit | 2026-12-20 02:55:57 |
| Ejecución de sus tests | 2026-12-20 20:59:37 |
| Tests incluidos | 31 |
| Commits analizados | 66 |
| Referencia de puntuación | Mediana |
| Informe generado | 20-12-2026, 9:36:56 p. m. |

---

## Resumen general de los tests

| Campo | Valor |
| --- | --- |
| Salud global | 65/100 |
| Omitidos | 0 |
| Excluidos por etiqueta | 0 |
| Sin ejecuciones | 0 |

### Consultas duplicadas (top 10)

| # | Test | Duplicadas | Score | Máx. hist. |
| --- | --- | --- | --- | --- |
| 1 | test_ac1_002_cambio_y_retiro_de_un_bloque | 12 | 0 | 12 |
| 2 | test_ac3_002_bloque_cambiado_con_solicitudes | 9 | 13 | 9 |
| 3 | test_ac3_004_aplicacion_a_solicitudes_nuevas | 8 | 25 | 8 |
| 4 | test_ac1_003_bloque_con_horario_invalido | 5 | 63 | 5 |
| 5 | test_ac4_002_registro_de_cambios_en_la_jornada | 4 | 75 | 4 |
| 6 | test_ac5_002_texto_visible_al_solicitar | 4 | 75 | 4 |
| 7 | test_ac5_003_formato_y_caracteres_especiales | 4 | 75 | 4 |
| 8 | test_ac1_001_configuracion_de_un_bloque | 3 | 88 | 3 |
| 9 | test_ac1_004_configuracion_de_la_anticipacion | 3 | 88 | 3 |
| 10 | test_ac1_005_configuracion_del_plazo_de_confirmacion | 1 | 100 | 1 |

### Observaciones QA (top 5)

| Test | Prioridad | Comentario |
| --- | --- | --- |
| ac5_004_terminos_vacios | Alta | Defecto real en `main` (`d9c19fc`): el panel guarda los términos vacíos o con solo espacios (`''`, `'   '`, `'\n\t '`), deja un registro de cambio y avisa "1 cambio guardado". En el paso 3 del asistente la región de términos queda vacía y la casilla de aceptación sigue ahí.<br>Causa: `Parametros.terminos` es `TextField(blank=True)`, así que el campo del formulario no es obligatorio, y `configuracion/forms.py` no tiene `clean_terminos`.<br>Corrección: agregar `clean_terminos` que rechace el texto vacío tras quitar los espacios, con el aviso "Corrige lo marcado en rojo. No se guardó nada.". Quien lo implemente escribe en el caso el texto literal del error del campo.<br>Impacto: el solicitante acepta un texto que no ve. AC5 lo exige y ADR-G-08 lo decidió. |
| ac7_003_limite_de_bloques_por_solicitud | Alta | Defecto real en `main` (`d9c19fc`): el máximo de bloques por solicitud no se aplica. Con el máximo en 2, una solicitud de 3 bloques se registra completa y queda pendiente.<br>Causa: `max_bloques_solicitud` solo se lee dentro de `configuracion`; ninguna vista, formulario, plantilla ni script de `solicitudes` lo consulta, y la interfaz tampoco limita la selección.<br>Corrección: rechazar en el servidor (paso 1 del asistente y guardado de la solicitud) la selección con más bloques que el máximo, como pide ADR-G-04. Corregir también el texto del formulario de Reglas y el comentario de `Parametros`, que dicen que el máximo "marca" la solicitud.<br>Impacto: AC7 no se cumple y no hace falta manipular la petición para superarlo. |
| ac1_005_configuracion_del_plazo_de_confirmacion | Media | Defecto real en `main` (`d9c19fc`): el recordatorio cuenta el plazo en días corridos. Con el plazo de 5 días hábiles no se avisa la reserva del lunes siguiente.<br>Causa: `recordar_confirmaciones` (código de US-03) filtra con `fecha__lte=hoy + timedelta(days=plazo)`.<br>Corrección: la de US-03 AC1-001, contar el plazo en días hábiles.<br>Impacto: en US-04 se manifiesta en un flujo secundario, que el recordatorio use el valor nuevo del panel. Es el mismo defecto de US-03 AC1-001 y se corrige una sola vez. |
| ac4_002_registro_de_cambios_en_la_jornada | Media | Defecto real en `main` (`d9c19fc`): agregar, cambiar o quitar un bloque de la jornada no deja registro de quién lo hizo ni cuándo; al agregar un bloque no se escribe en ninguna tabla de registro.<br>Causa: los cambios solo escriben en `agenda_bloque`; `Bloque` no tiene autor ni fecha de cambio y no existe una bitácora de la jornada. El registro de bloqueos de US-17 AC6 no la cubre.<br>Corrección: registrar cada alta, cambio y baja de un bloque con el autor y la fecha, como el registro de cambios de los parámetros, y mostrarlo en la pestaña Bloques.<br>Impacto: no hay trazabilidad de los cambios de la jornada. Si el equipo decide que el registro de AC4 no cubre los bloques (ADR-04-01), el caso se retira o pasa a otra historia. |
| ac1_001_configuracion_de_un_bloque | Baja | Costo evitable en `main` (`d9c19fc`): cada render del panel lee dos veces la plantilla semanal. Un `GET` del panel hace 8 consultas en `eed76db` y 11 en `d9c19fc`, con la plantilla y su prefetch de áreas repetidos.<br>Causa: `_contexto` (`agenda/views.py`, línea 303) llama a `plantilla_semanal()` y después a `jornada()`, que la vuelve a llamar (`agenda/models.py`, línea 314). Desde `7770bef` cada lectura arrastra su prefetch de áreas.<br>Corrección: que `jornada()` reciba la plantilla ya leída, o leerla una sola vez en `_contexto` y derivar de ella la jornada.<br>Impacto: de 2 a 3 consultas menos por render; cada guardado de un bloque vuelve a pintar el panel, así que también lo pagan los guardados. |

### Evolución de ejecuciones por commit

| Commit | Fecha | Ejecutados |
| --- | --- | --- |
| `e940d8f` | 2026-08-31 | 31 |
| `53e9928` | 2026-09-08 | 31 |
| `f357707` | 2026-09-08 | 31 |
| `02652a7` | 2026-09-08 | 31 |
| `52134d7` | 2026-09-08 | 31 |
| `236d796` | 2026-09-08 | 31 |
| `812240f` | 2026-09-22 | 31 |
| `ee7f036` | 2026-09-22 | 31 |
| `47e7649` | 2026-09-22 | 31 |
| `435667d` | 2026-09-26 | 31 |
| `ca284f5` | 2026-09-26 | 31 |
| `7bb0010` | 2026-09-28 | 31 |
| `945a7bd` | 2026-09-28 | 31 |
| `283a6c6` | 2026-09-29 | 31 |
| `56b1819` | 2026-10-02 | 31 |
| `aacc396` | 2026-10-02 | 31 |
| `f6ba198` | 2026-10-03 | 31 |
| `c439918` | 2026-10-04 | 31 |
| `fb76168` | 2026-10-04 | 31 |
| `dc057b4` | 2026-10-04 | 31 |
| `23d383d` | 2026-10-04 | 31 |
| `b7b9a84` | 2026-10-04 | 31 |
| `78208b6` | 2026-10-05 | 31 |
| `124ae67` | 2026-10-05 | 31 |
| `73fdaab` | 2026-10-05 | 31 |
| `4ce86c7` | 2026-10-05 | 31 |
| `c199a04` | 2026-10-05 | 31 |
| `9e699cd` | 2026-10-05 | 31 |
| `09db5d1` | 2026-10-06 | 31 |
| `528b490` | 2026-10-06 | 31 |
| `45106e9` | 2026-10-09 | 31 |
| `27d62e3` | 2026-10-09 | 31 |
| `f8fdf0a` | 2026-10-09 | 31 |
| `5f0ab22` | 2026-10-09 | 31 |
| `5980ffd` | 2026-10-09 | 31 |
| `94b675a` | 2026-10-09 | 31 |
| `2865189` | 2026-10-20 | 31 |
| `0036d3b` | 2026-10-30 | 31 |
| `8d11c4c` | 2026-11-02 | 31 |
| `da01bef` | 2026-11-02 | 31 |
| `29a9106` | 2026-11-02 | 31 |
| `48375c8` | 2026-11-02 | 31 |
| `b906a21` | 2026-11-02 | 31 |
| `b706282` | 2026-11-02 | 31 |
| `e61af05` | 2026-11-03 | 31 |
| `2aa7fc9` | 2026-11-09 | 31 |
| `be6edc7` | 2026-11-09 | 31 |
| `561bba1` | 2026-11-09 | 31 |
| `d7a12ff` | 2026-11-09 | 31 |
| `72ac1e6` | 2026-11-10 | 31 |
| `0190b2b` | 2026-11-10 | 31 |
| `725d165` | 2026-11-10 | 31 |
| `9d2b77c` | 2026-11-10 | 31 |
| `fe9d8f1` | 2026-11-23 | 31 |
| `50acfac` | 2026-11-23 | 31 |
| `63c714a` | 2026-12-10 | 31 |
| `e6f50ac` | 2026-12-10 | 31 |
| `287be7d` | 2026-12-10 | 31 |
| `69c938b` | 2026-12-15 | 31 |
| `eed76db` | 2026-12-15 | 31 |
| `7770bef` | 2026-12-15 | 31 |
| `d9c19fc` | 2026-12-15 | 31 |
| `0ee34aa` | 2026-12-20 | 31 |
| `5f55e1f` | 2026-12-20 | 31 |
| `758fc2d` | 2026-12-20 | 31 |
| `de79529` | 2026-12-20 | 31 |

---

## Detalle por test

### `test_ac1_001_configuracion_de_un_bloque`

| Campo | Valor |
| --- | --- |
| Salud | 66/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 2aa7fc9 (2026-11-09 10:21:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC1-001] |
| Archivo de implementación | src/configuracion/tests/test_panel_de_administrador.py |
| Criterio de aceptación | AC1: Parámetros mínimos configurables |
| Descripción del criterio | El panel debe permitir configurar, como mínimo: los bloques horarios en que se divide la jornada (día, hora de inicio y hora de término), la anticipación mínima para solicitar y el plazo de confirmación previa. |
| Descripción del caso de prueba | Configuración de un bloque de la jornada (confirmar que el administrador puede agregar un bloque indicando día, hora de inicio y hora de término, y que pasa a ofrecerse al solicitar) |
| Nota | La consulta de los horarios ofrecidos va en Ejecución porque el criterio es lo que el asistente ofrece: mide también la página del paso 1 de US-02 y los bloques por área de US-05.<br><br>Ajuste de salud: El caso abre páginas del solicitante (US-02), porque el criterio es lo que ve el solicitante. De la revisión del horario en cada paso del asistente de US-02 (`d7a12ff`) y de los bloques por área de US-05 (`7770bef`) vienen `consultas_db` +7, `consultas_lectura` +7, `memoria_peak_mb` +240 KB, `memoria_final_mb` +189 KB, que no son de US-04. Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90`, `memoria_final_mb:sum_90` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.<br><br>Costo explicado: `consultas_lectura` +6 en `7770bef`. Los bloques por área de US-05 suman 3 consultas a cada render del panel y de 2 a 4 a cada guardado de un bloque. Corre en el panel de US-04, pero no lleva ajuste: una parte es la lectura repetida de la plantilla semanal (Observación QA de AC1-001), y descontarla ocultaría ese costo evitable. Su ajuste de salud descuenta solo las páginas del solicitante. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0921 | 0.0677 | 0.0771 | 0.0789 | 0.0771 | Mediana | 0.0921 | 94 |
| Verificación | 0.0103 | 0.0099 | 0.0102 | 0.0102 | 0.0102 | Mediana | 0.0103 | 100 |
| Consultas DB | 29 | 21 | 22 | 23.7 | 22 | Mediana | 29 | 36 |
| Lectura | 28 | 20 | 21 | 22.7 | 21 | Mediana | 28 | 33 |
| Escritura | 1 | 1 | 1 | 1 | 1 | Mediana | 1 | 100 |
| T. DB total | 0.014 | 0.007 | 0.01 | 0.0107 | 0.01 | Mediana | 0.017 | 100 |
| T. DB prom. | 0.0005 | 0.0003 | 0.0005 | 0.000452 | 0.0005 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 3 | 1 | 1 | 1.38 | ≤2 | Absoluta | 3 | 88 |
| Mem. peak | 0.733 | 0.564 | 0.568 | 0.789 | 0.568 | Mediana | 2.4 | 0 |
| Mem. final | 0.456 | 0.302 | 0.307 | 0.523 | 0.307 | Mediana | 2.14 | 0 |

#### Observaciones QA

| Prioridad | Comentario |
| --- | --- |
| Baja | Costo evitable en `main` (`d9c19fc`): cada render del panel lee dos veces la plantilla semanal. Un `GET` del panel hace 8 consultas en `eed76db` y 11 en `d9c19fc`, con la plantilla y su prefetch de áreas repetidos.<br>Causa: `_contexto` (`agenda/views.py`, línea 303) llama a `plantilla_semanal()` y después a `jornada()`, que la vuelve a llamar (`agenda/models.py`, línea 314). Desde `7770bef` cada lectura arrastra su prefetch de áreas.<br>Corrección: que `jornada()` reciba la plantilla ya leída, o leerla una sola vez en `_contexto` y derivar de ella la jornada.<br>Impacto: de 2 a 3 consultas menos por render; cada guardado de un bloque vuelve a pintar el panel, así que también lo pagan los guardados. |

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
| `dc057b4` | 2026-10-04 | 0/5 | 0.0186 | 0.0014 | 10 | 10 | 0 | 0.005 | 0.0005 | 0.001 | 0 | 0.28 | 0.132 |
| `23d383d` | 2026-10-04 | 0/5 | 0.0189 | 0.0014 | 10 | 10 | 0 | 0.005 | 0.0005 | 0.001 | 0 | 0.279 | 0.131 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0.019 | 0.0013 | 10 | 10 | 0 | 0.005 | 0.0005 | 0.001 | 0 | 0.278 | 0.13 |
| `78208b6` | 2026-10-05 | 0/5 | 0.016 | 0.001 | 8 | 8 | 0 | 0.003 | 0.0004 | 0.001 | 0 | 0.259 | 0.123 |
| `124ae67` | 2026-10-05 | 0/5 | 0.0163 | 0.001 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 0 | 0.263 | 0.126 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.0164 | 0.001 | 8 | 8 | 0 | 0.003 | 0.0004 | 0.001 | 0 | 0.297 | 0.16 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.0166 | 0.001 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 0 | 0.295 | 0.159 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0169 | 0.0011 | 8 | 8 | 0 | 0.007 | 0.0009 | 0.001 | 0 | 0.295 | 0.159 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0168 | 0.001 | 8 | 8 | 0 | 0.007 | 0.0009 | 0.001 | 0 | 0.296 | 0.16 |
| `09db5d1` | 2026-10-06 | 0/5 | 0.0168 | 0.0011 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 0 | 0.299 | 0.163 |
| `528b490` | 2026-10-06 | 0/2 | 0.0173 | 0.0012 | 8 | 8 | 0 | 0.005 | 0.0006 | 0.001 | 0 | 0.299 | 0.162 |
| `45106e9` | 2026-10-09 | 0/5 | 0.0167 | 0.0011 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 0 | 0.3 | 0.163 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0165 | 0.0011 | 8 | 8 | 0 | 0.003 | 0.0004 | 0.001 | 0 | 0.297 | 0.16 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0.017 | 0.0011 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 0 | 0.298 | 0.162 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.0169 | 0.0011 | 8 | 8 | 0 | 0.003 | 0.0004 | 0.001 | 0 | 0.298 | 0.161 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.0166 | 0.0011 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 0 | 0.299 | 0.162 |
| `94b675a` | 2026-10-09 | 0/5 | 0.0165 | 0.0011 | 8 | 8 | 0 | 0.003 | 0.0004 | 0.001 | 0 | 0.298 | 0.162 |
| `2865189` | 2026-10-20 | 0/5 | 0.0166 | 0.0011 | 8 | 8 | 0 | 0.003 | 0.0004 | 0.001 | 0 | 0.298 | 0.162 |
| `0036d3b` | 2026-10-30 | 0/5 | 0.0167 | 0.0011 | 8 | 8 | 0 | 0.005 | 0.0006 | 0.001 | 0 | 0.298 | 0.162 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0176 | 0.0011 | 9 | 9 | 0 | 0.006 | 0.0007 | 0.001 | 0 | 0.302 | 0.164 |
| `da01bef` | 2026-11-02 | 0/5 | 0.0173 | 0.001 | 9 | 9 | 0 | 0.003 | 0.0003 | 0.001 | 0 | 0.296 | 0.158 |
| `29a9106` | 2026-11-02 | 0/5 | 0.0174 | 0.0011 | 9 | 9 | 0 | 0.003 | 0.0003 | 0.001 | 0 | 0.295 | 0.158 |
| `48375c8` | 2026-11-02 | 0/5 | 0.0173 | 0.0011 | 9 | 9 | 0 | 0.003 | 0.0003 | 0.001 | 0 | 0.297 | 0.159 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0182 | 0.0012 | 9 | 9 | 0 | 0.007 | 0.0008 | 0.001 | 0 | 0.296 | 0.159 |
| `b706282` | 2026-11-02 | 0/5 | 0.0171 | 0.0011 | 9 | 9 | 0 | 0.003 | 0.0003 | 0.001 | 0 | 0.295 | 0.157 |
| `e61af05` | 2026-11-03 | 0/5 | 0.0173 | 0.0011 | 9 | 9 | 0 | 0.003 | 0.0003 | 0.001 | 0 | 0.297 | 0.159 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0677 | 0.0099 | 21 | 20 | 1 | 0.008 | 0.0004 | 0.001 | 1 | 0.564 | 0.302 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0688 | 0.01 | 21 | 20 | 1 | 0.009 | 0.0004 | 0.001 | 1 | 0.564 | 0.302 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0712 | 0.0101 | 21 | 20 | 1 | 0.01 | 0.0005 | 0.001 | 1 | 2.4 | 2.13 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0726 | 0.01 | 22 | 21 | 1 | 0.012 | 0.0005 | 0.001 | 1 | 2.4 | 2.14 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0711 | 0.01 | 22 | 21 | 1 | 0.009 | 0.0004 | 0.001 | 1 | 0.564 | 0.305 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0722 | 0.0101 | 22 | 21 | 1 | 0.011 | 0.0005 | 0.001 | 1 | 0.569 | 0.307 |
| `725d165` | 2026-11-10 | 3/3 | 0.0719 | 0.0101 | 22 | 21 | 1 | 0.01 | 0.0005 | 0.001 | 1 | 0.568 | 0.307 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0771 | 0.0102 | 22 | 21 | 1 | 0.009 | 0.0004 | 0.001 | 1 | 0.567 | 0.307 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0755 | 0.0102 | 22 | 21 | 1 | 0.009 | 0.0004 | 0.001 | 1 | 0.568 | 0.307 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0755 | 0.0101 | 22 | 21 | 1 | 0.009 | 0.0004 | 0.001 | 1 | 0.568 | 0.307 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0766 | 0.0101 | 22 | 21 | 1 | 0.011 | 0.0005 | 0.001 | 1 | 0.568 | 0.307 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0773 | 0.0102 | 22 | 21 | 1 | 0.01 | 0.0005 | 0.001 | 1 | 0.567 | 0.306 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0773 | 0.0102 | 22 | 21 | 1 | 0.01 | 0.0005 | 0.001 | 1 | 0.567 | 0.306 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0782 | 0.0102 | 22 | 21 | 1 | 0.009 | 0.0004 | 0.001 | 1 | 0.568 | 0.307 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0778 | 0.0102 | 22 | 21 | 1 | 0.007 | 0.0003 | 0.001 | 1 | 0.568 | 0.306 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0911 | 0.0103 | 28 | 27 | 1 | 0.015 | 0.0005 | 0.001 | 2 | 0.732 | 0.453 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0904 | 0.0103 | 28 | 27 | 1 | 0.017 | 0.0006 | 0.001 | 2 | 0.732 | 0.454 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0907 | 0.0103 | 28 | 27 | 1 | 0.015 | 0.0005 | 0.001 | 2 | 0.732 | 0.454 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0904 | 0.0102 | 28 | 27 | 1 | 0.007 | 0.0003 | 0.001 | 2 | 0.731 | 0.453 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0921 | 0.0103 | 29 | 28 | 1 | 0.014 | 0.0005 | 0.001 | 3 | 0.733 | 0.456 |
| `de79529` | 2026-12-20 | 3/3 | 0.0921 | 0.0103 | 29 | 28 | 1 | 0.014 | 0.0005 | 0.001 | 3 | 0.733 | 0.456 |

### `test_ac1_002_cambio_y_retiro_de_un_bloque`

| Campo | Valor |
| --- | --- |
| Salud | 77/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 2aa7fc9 (2026-11-09 10:21:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC1-002] |
| Archivo de implementación | src/configuracion/tests/test_panel_de_administrador.py |
| Criterio de aceptación | AC1: Parámetros mínimos configurables |
| Descripción del criterio | El panel debe permitir configurar, como mínimo: los bloques horarios en que se divide la jornada (día, hora de inicio y hora de término), la anticipación mínima para solicitar y el plazo de confirmación previa. |
| Descripción del caso de prueba | Cambio de horario y retiro de un bloque (verificar que se puede cambiar el horario de un bloque o quitarlo de la jornada y que el calendario de solicitud lo refleja) |
| Nota | La consulta de los horarios ofrecidos va en Ejecución porque el criterio es lo que el asistente ofrece: mide también la página del paso 1 de US-02 y los bloques por área de US-05.<br><br>Ajuste de salud: El caso abre páginas del solicitante (US-02), porque el criterio es lo que ve el solicitante. De la revisión del horario en cada paso del asistente de US-02 (`d7a12ff`) y de los bloques por área de US-05 (`7770bef`) vienen `consultas_db` +12, `consultas_lectura` +12, `memoria_peak_mb` +306 KB, `memoria_final_mb` +53 KB, que no son de US-04. Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90`, `memoria_final_mb:sum_90` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.<br><br>Costo explicado: `consultas_lectura` +11 en `7770bef`. Los bloques por área de US-05 suman 3 consultas a cada render del panel y de 2 a 4 a cada guardado de un bloque. Corre en el panel de US-04, pero no lleva ajuste: una parte es la lectura repetida de la plantilla semanal (Observación QA de AC1-001), y descontarla ocultaría ese costo evitable. Su ajuste de salud descuenta solo las páginas del solicitante. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.169 | 0.131 | 0.144 | 0.148 | 0.144 | Mediana | 0.169 | 90 |
| Verificación | 0.0015 | 0.0014 | 0.0014 | 0.00146 | 0.0014 | Mediana | 0.0016 | 100 |
| Consultas DB | 58 | 45 | 46 | 49.1 | 46 | Mediana | 58 | 48 |
| Lectura | 53 | 40 | 41 | 44.1 | 41 | Mediana | 53 | 41 |
| Escritura | 5 | 5 | 5 | 5 | 5 | Mediana | 5 | 100 |
| T. DB total | 0.029 | 0.008 | 0.022 | 0.021 | 0.022 | Mediana | 0.032 | 100 |
| T. DB prom. | 0.0005 | 0.0002 | 0.0004 | 0.000429 | 0.0004 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 12 | 8 | 8 | 8.95 | ≤2 | Absoluta | 12 | 0 |
| Mem. peak | 1.1 | 0.812 | 0.818 | 1.07 | 0.818 | Mediana | 2.65 | 0 |
| Mem. final | 0.189 | 0.173 | 0.175 | 0.353 | 0.175 | Mediana | 2.01 | 86 |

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
| `dc057b4` | 2026-10-04 | 0/5 | 0.0242 | 0.0003 | 14 | 14 | 0 | 0.004 | 0.0003 | 0.001 | 0 | 0.337 | 0.118 |
| `23d383d` | 2026-10-04 | 0/5 | 0.0253 | 0.0003 | 14 | 14 | 0 | 0.008 | 0.0006 | 0.001 | 0 | 0.337 | 0.118 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0.0251 | 0.0003 | 14 | 14 | 0 | 0.005 | 0.0004 | 0.001 | 0 | 0.337 | 0.119 |
| `78208b6` | 2026-10-05 | 0/5 | 0.0202 | 0.0003 | 10 | 10 | 0 | 0.005 | 0.0005 | 0.001 | 0 | 0.311 | 0.115 |
| `124ae67` | 2026-10-05 | 0/5 | 0.02 | 0.0003 | 10 | 10 | 0 | 0.005 | 0.0005 | 0.001 | 0 | 0.316 | 0.119 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.02 | 0.0003 | 10 | 10 | 0 | 0.003 | 0.0003 | 0.001 | 0 | 0.349 | 0.151 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.0201 | 0.0003 | 10 | 10 | 0 | 0.004 | 0.0004 | 0.001 | 0 | 0.35 | 0.151 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0203 | 0.0003 | 10 | 10 | 0 | 0.005 | 0.0005 | 0.001 | 0 | 0.35 | 0.151 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0202 | 0.0003 | 10 | 10 | 0 | 0.005 | 0.0005 | 0.001 | 0 | 0.349 | 0.15 |
| `09db5d1` | 2026-10-06 | 0/5 | 0.0201 | 0.0003 | 10 | 10 | 0 | 0.003 | 0.0003 | 0.001 | 0 | 0.353 | 0.151 |
| `528b490` | 2026-10-06 | 0/2 | 0.021 | 0.0003 | 10 | 10 | 0 | 0.006 | 0.0006 | 0.001 | 0 | 0.354 | 0.151 |
| `45106e9` | 2026-10-09 | 0/5 | 0.0206 | 0.0003 | 10 | 10 | 0 | 0.004 | 0.0004 | 0.001 | 0 | 0.353 | 0.151 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0202 | 0.0003 | 10 | 10 | 0 | 0.003 | 0.0003 | 0.001 | 0 | 0.353 | 0.15 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0.0202 | 0.0003 | 10 | 10 | 0 | 0.003 | 0.0003 | 0.001 | 0 | 0.353 | 0.151 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.0211 | 0.0003 | 10 | 10 | 0 | 0.007 | 0.0007 | 0.001 | 0 | 0.354 | 0.151 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.0206 | 0.0003 | 10 | 10 | 0 | 0.006 | 0.0006 | 0.001 | 0 | 0.353 | 0.15 |
| `94b675a` | 2026-10-09 | 0/5 | 0.0205 | 0.0003 | 10 | 10 | 0 | 0.006 | 0.0006 | 0.001 | 0 | 0.353 | 0.15 |
| `2865189` | 2026-10-20 | 0/5 | 0.0204 | 0.0003 | 10 | 10 | 0 | 0.003 | 0.0003 | 0.001 | 0 | 0.353 | 0.15 |
| `0036d3b` | 2026-10-30 | 0/5 | 0.0205 | 0.0003 | 10 | 10 | 0 | 0.005 | 0.0005 | 0.001 | 0 | 0.354 | 0.151 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0211 | 0.0003 | 11 | 11 | 0 | 0.005 | 0.0005 | 0.001 | 0 | 0.356 | 0.152 |
| `da01bef` | 2026-11-02 | 0/5 | 0.0208 | 0.0003 | 11 | 11 | 0 | 0.003 | 0.0003 | 0.001 | 0 | 0.351 | 0.147 |
| `29a9106` | 2026-11-02 | 0/5 | 0.021 | 0.0003 | 11 | 11 | 0 | 0.003 | 0.0003 | 0.001 | 0 | 0.351 | 0.148 |
| `48375c8` | 2026-11-02 | 0/5 | 0.0217 | 0.0003 | 11 | 11 | 0 | 0.006 | 0.0005 | 0.001 | 0 | 0.35 | 0.147 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0217 | 0.0003 | 11 | 11 | 0 | 0.007 | 0.0006 | 0.001 | 0 | 0.351 | 0.148 |
| `b706282` | 2026-11-02 | 0/5 | 0.0216 | 0.0003 | 11 | 11 | 0 | 0.006 | 0.0005 | 0.001 | 0 | 0.349 | 0.145 |
| `e61af05` | 2026-11-03 | 0/5 | 0.0217 | 0.0003 | 11 | 11 | 0 | 0.005 | 0.0005 | 0.001 | 0 | 0.351 | 0.147 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.131 | 0.0014 | 45 | 40 | 5 | 0.019 | 0.0004 | 0.001 | 8 | 0.812 | 0.175 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.131 | 0.0014 | 45 | 40 | 5 | 0.018 | 0.0004 | 0.001 | 8 | 0.813 | 0.174 |
| `561bba1` | 2026-11-09 | 5/5 | 0.135 | 0.0014 | 45 | 40 | 5 | 0.017 | 0.0004 | 0.001 | 8 | 2.65 | 2.01 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.137 | 0.0015 | 46 | 41 | 5 | 0.019 | 0.0004 | 0.001 | 8 | 2.65 | 2.01 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.134 | 0.0014 | 46 | 41 | 5 | 0.018 | 0.0004 | 0.001 | 8 | 0.812 | 0.173 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.135 | 0.0015 | 46 | 41 | 5 | 0.015 | 0.0003 | 0.001 | 8 | 0.818 | 0.175 |
| `725d165` | 2026-11-10 | 3/3 | 0.134 | 0.0015 | 46 | 41 | 5 | 0.015 | 0.0003 | 0.001 | 8 | 0.817 | 0.175 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.142 | 0.0015 | 46 | 41 | 5 | 0.019 | 0.0004 | 0.001 | 8 | 0.818 | 0.175 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.143 | 0.0014 | 46 | 41 | 5 | 0.022 | 0.0005 | 0.001 | 8 | 0.816 | 0.174 |
| `50acfac` | 2026-11-23 | 3/3 | 0.143 | 0.0014 | 46 | 41 | 5 | 0.022 | 0.0005 | 0.001 | 8 | 0.817 | 0.175 |
| `63c714a` | 2026-12-10 | 5/5 | 0.144 | 0.0015 | 46 | 41 | 5 | 0.026 | 0.0006 | 0.001 | 8 | 0.818 | 0.174 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.146 | 0.0015 | 46 | 41 | 5 | 0.008 | 0.0002 | 0.001 | 8 | 0.818 | 0.175 |
| `287be7d` | 2026-12-10 | 3/3 | 0.146 | 0.0015 | 46 | 41 | 5 | 0.008 | 0.0002 | 0.001 | 8 | 0.817 | 0.174 |
| `69c938b` | 2026-12-15 | 5/5 | 0.146 | 0.0014 | 46 | 41 | 5 | 0.022 | 0.0005 | 0.001 | 8 | 0.818 | 0.175 |
| `eed76db` | 2026-12-15 | 3/3 | 0.146 | 0.0014 | 46 | 41 | 5 | 0.022 | 0.0005 | 0.001 | 8 | 0.818 | 0.174 |
| `7770bef` | 2026-12-15 | 5/5 | 0.169 | 0.0014 | 57 | 52 | 5 | 0.029 | 0.0005 | 0.001 | 11 | 1.1 | 0.189 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.168 | 0.0014 | 57 | 52 | 5 | 0.025 | 0.0004 | 0.001 | 11 | 1.1 | 0.189 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.167 | 0.0016 | 57 | 52 | 5 | 0.032 | 0.0006 | 0.001 | 11 | 1.1 | 0.19 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.169 | 0.0014 | 57 | 52 | 5 | 0.026 | 0.0005 | 0.001 | 11 | 1.1 | 0.189 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.169 | 0.0016 | 58 | 53 | 5 | 0.029 | 0.0005 | 0.001 | 12 | 1.1 | 0.189 |
| `de79529` | 2026-12-20 | 3/3 | 0.169 | 0.0015 | 58 | 53 | 5 | 0.029 | 0.0005 | 0.001 | 12 | 1.1 | 0.189 |

### `test_ac1_003_bloque_con_horario_invalido`

| Campo | Valor |
| --- | --- |
| Salud | 70/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 2aa7fc9 (2026-11-09 10:21:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC1-003] |
| Archivo de implementación | src/configuracion/tests/test_panel_de_administrador.py |
| Criterio de aceptación | AC1: Parámetros mínimos configurables |
| Descripción del criterio | El panel debe permitir configurar, como mínimo: los bloques horarios en que se divide la jornada (día, hora de inicio y hora de término), la anticipación mínima para solicitar y el plazo de confirmación previa. |
| Descripción del caso de prueba | Bloque con horario inválido (asegurar que se rechaza un bloque cuyo término no es posterior a su inicio o que se cruza con otro del mismo día, sin guardar cambios) |
| Nota | Costo explicado: `consultas_lectura` +6 en `7770bef`. Los bloques por área de US-05 suman 3 consultas a cada render del panel y de 2 a 4 a cada guardado de un bloque. Corre en el panel de US-04, pero no lleva ajuste: una parte es la lectura repetida de la plantilla semanal (Observación QA de AC1-001), y descontarla ocultaría ese costo evitable. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.126 | 0.104 | 0.122 | 0.119 | 0.122 | Mediana | 0.131 | 100 |
| Verificación | 0.0181 | 0.0177 | 0.0181 | 0.018 | 0.0181 | Mediana | 0.0183 | 100 |
| Consultas DB | 31 | 25 | 25 | 26.7 | 25 | Mediana | 31 | 52 |
| Lectura | 31 | 25 | 25 | 26.7 | 25 | Mediana | 31 | 52 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.02 | 0.01 | 0.013 | 0.0138 | 0.013 | Mediana | 0.02 | 100 |
| T. DB prom. | 0.0006 | 0.0004 | 0.0005 | 0.000495 | 0.0005 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 5 | 3 | 3 | 3.57 | ≤2 | Absoluta | 5 | 63 |
| Mem. peak | 1.23 | 0.916 | 1.23 | 1.45 | 0.924 | Mín. especial | 2.76 | 0 |
| Mem. final | 0.888 | 0.6 | 0.888 | 1.12 | 0.604 | Mín. especial | 2.44 | 0 |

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
| `dc057b4` | 2026-10-04 | 0/5 | 0.0167 | 0.0014 | 8 | 8 | 0 | 0.003 | 0.0004 | 0.001 | 0 | 0.231 | 0.174 |
| `23d383d` | 2026-10-04 | 0/5 | 0.0168 | 0.0014 | 8 | 8 | 0 | 0.005 | 0.0006 | 0.001 | 0 | 0.231 | 0.173 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0.0165 | 0.0014 | 8 | 8 | 0 | 0.003 | 0.0004 | 0.001 | 0 | 0.23 | 0.173 |
| `78208b6` | 2026-10-05 | 0/5 | 0.0115 | 0.001 | 4 | 4 | 0 | 0.002 | 0.0005 | 0.001 | 0 | 0.199 | 0.157 |
| `124ae67` | 2026-10-05 | 0/5 | 0.0115 | 0.0011 | 4 | 4 | 0 | 0.002 | 0.0005 | 0.001 | 0 | 0.199 | 0.157 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.0116 | 0.0011 | 4 | 4 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.234 | 0.192 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.0117 | 0.0011 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.233 | 0.192 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0121 | 0.0011 | 4 | 4 | 0 | 0.004 | 0.001 | 0.001 | 0 | 0.233 | 0.192 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.012 | 0.0011 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.233 | 0.192 |
| `09db5d1` | 2026-10-06 | 0/5 | 0.0119 | 0.0011 | 4 | 4 | 0 | 0.002 | 0.0005 | 0.001 | 0 | 0.237 | 0.196 |
| `528b490` | 2026-10-06 | 0/2 | 0.0129 | 0.0013 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.237 | 0.197 |
| `45106e9` | 2026-10-09 | 0/5 | 0.0118 | 0.0011 | 4 | 4 | 0 | 0.002 | 0.0005 | 0.001 | 0 | 0.237 | 0.197 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0124 | 0.0012 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.237 | 0.196 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0.0121 | 0.0011 | 4 | 4 | 0 | 0.004 | 0.001 | 0.001 | 0 | 0.238 | 0.197 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.0122 | 0.0011 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.237 | 0.197 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.0117 | 0.0012 | 4 | 4 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.237 | 0.196 |
| `94b675a` | 2026-10-09 | 0/5 | 0.0119 | 0.0012 | 4 | 4 | 0 | 0.002 | 0.0005 | 0.001 | 0 | 0.237 | 0.197 |
| `2865189` | 2026-10-20 | 0/5 | 0.0121 | 0.0012 | 4 | 4 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.238 | 0.197 |
| `0036d3b` | 2026-10-30 | 0/5 | 0.012 | 0.0011 | 4 | 4 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.237 | 0.196 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0119 | 0.0011 | 4 | 4 | 0 | 0.002 | 0.0005 | 0.001 | 0 | 0.237 | 0.196 |
| `da01bef` | 2026-11-02 | 0/5 | 0.0119 | 0.0011 | 4 | 4 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.238 | 0.196 |
| `29a9106` | 2026-11-02 | 0/5 | 0.012 | 0.0011 | 4 | 4 | 0 | 0.002 | 0.0005 | 0.001 | 0 | 0.237 | 0.196 |
| `48375c8` | 2026-11-02 | 0/5 | 0.0123 | 0.0011 | 4 | 4 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.237 | 0.196 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0128 | 0.0011 | 4 | 4 | 0 | 0.004 | 0.001 | 0.001 | 0 | 0.237 | 0.196 |
| `b706282` | 2026-11-02 | 0/5 | 0.012 | 0.0011 | 4 | 4 | 0 | 0.002 | 0.0005 | 0.001 | 0 | 0.238 | 0.196 |
| `e61af05` | 2026-11-03 | 0/5 | 0.0126 | 0.0012 | 4 | 4 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.24 | 0.199 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.127 | 0.0177 | 25 | 25 | 0 | 0.011 | 0.0004 | 0.001 | 3 | 0.916 | 0.6 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.128 | 0.0177 | 25 | 25 | 0 | 0.012 | 0.0005 | 0.001 | 3 | 0.917 | 0.6 |
| `561bba1` | 2026-11-09 | 5/5 | 0.129 | 0.0177 | 25 | 25 | 0 | 0.011 | 0.0004 | 0.001 | 3 | 2.75 | 2.44 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.13 | 0.0178 | 25 | 25 | 0 | 0.013 | 0.0005 | 0.001 | 3 | 2.75 | 2.44 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.13 | 0.0177 | 25 | 25 | 0 | 0.013 | 0.0005 | 0.001 | 3 | 2.75 | 2.44 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.131 | 0.018 | 25 | 25 | 0 | 0.012 | 0.0005 | 0.001 | 3 | 2.76 | 2.44 |
| `725d165` | 2026-11-10 | 3/3 | 0.13 | 0.018 | 25 | 25 | 0 | 0.012 | 0.0005 | 0.001 | 3 | 2.76 | 2.44 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.105 | 0.0181 | 25 | 25 | 0 | 0.01 | 0.0004 | 0.001 | 3 | 0.924 | 0.604 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.104 | 0.0181 | 25 | 25 | 0 | 0.013 | 0.0005 | 0.001 | 3 | 0.923 | 0.603 |
| `50acfac` | 2026-11-23 | 3/3 | 0.104 | 0.0181 | 25 | 25 | 0 | 0.013 | 0.0005 | 0.001 | 3 | 0.926 | 0.606 |
| `63c714a` | 2026-12-10 | 5/5 | 0.106 | 0.0183 | 25 | 25 | 0 | 0.011 | 0.0004 | 0.001 | 3 | 0.924 | 0.604 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.106 | 0.0183 | 25 | 25 | 0 | 0.011 | 0.0004 | 0.001 | 3 | 0.925 | 0.606 |
| `287be7d` | 2026-12-10 | 3/3 | 0.106 | 0.0183 | 25 | 25 | 0 | 0.011 | 0.0004 | 0.001 | 3 | 0.923 | 0.604 |
| `69c938b` | 2026-12-15 | 5/5 | 0.106 | 0.018 | 25 | 25 | 0 | 0.013 | 0.0005 | 0.001 | 3 | 0.924 | 0.604 |
| `eed76db` | 2026-12-15 | 3/3 | 0.106 | 0.018 | 25 | 25 | 0 | 0.013 | 0.0005 | 0.001 | 3 | 0.924 | 0.604 |
| `7770bef` | 2026-12-15 | 5/5 | 0.124 | 0.0182 | 31 | 31 | 0 | 0.018 | 0.0006 | 0.001 | 5 | 1.23 | 0.891 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.122 | 0.0181 | 31 | 31 | 0 | 0.015 | 0.0005 | 0.001 | 5 | 1.23 | 0.893 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.122 | 0.0181 | 31 | 31 | 0 | 0.019 | 0.0006 | 0.001 | 5 | 1.23 | 0.891 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.122 | 0.0181 | 31 | 31 | 0 | 0.019 | 0.0006 | 0.001 | 5 | 1.23 | 0.891 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.126 | 0.0181 | 31 | 31 | 0 | 0.02 | 0.0006 | 0.001 | 5 | 1.23 | 0.889 |
| `de79529` | 2026-12-20 | 3/3 | 0.126 | 0.0181 | 31 | 31 | 0 | 0.02 | 0.0006 | 0.001 | 5 | 1.23 | 0.888 |

### `test_ac1_004_configuracion_de_la_anticipacion`

| Campo | Valor |
| --- | --- |
| Salud | 89/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 2aa7fc9 (2026-11-09 10:21:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC1-004] |
| Archivo de implementación | src/configuracion/tests/test_panel_de_administrador.py |
| Criterio de aceptación | AC1: Parámetros mínimos configurables |
| Descripción del criterio | El panel debe permitir configurar, como mínimo: los bloques horarios en que se divide la jornada (día, hora de inicio y hora de término), la anticipación mínima para solicitar y el plazo de confirmación previa. |
| Descripción del caso de prueba | Configuración de la anticipación mínima (verificar que el administrador puede ajustar la anticipación mínima para solicitar y que la primera fecha pedible se recalcula con el valor nuevo) |
| Nota | La anticipación mínima se configura con el día y la hora límite para pedir y con el desfase en semanas; la prueba cambia el desfase. La lectura del calendario va en Ejecución porque el criterio es lo que ve el solicitante: mide también el calendario de US-02.<br><br>Ajuste de salud: El caso abre páginas del solicitante (US-02), porque el criterio es lo que ve el solicitante. De la revisión del horario en cada paso del asistente de US-02 (`d7a12ff`) y de los bloques por área de US-05 (`7770bef`) vienen `consultas_db` +2, `consultas_lectura` +2, `memoria_peak_mb` +97 KB, `memoria_final_mb` +24 KB, que no son de US-04. Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90`, `memoria_final_mb:sum_60` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0718 | 0.0603 | 0.0649 | 0.0658 | 0.0649 | Mediana | 0.0718 | 100 |
| Verificación | 0.0037 | 0.0035 | 0.0036 | 0.0036 | 0.0036 | Mediana | 0.0037 | 100 |
| Consultas DB | 32 | 28 | 29 | 29.4 | 29 | Mediana | 32 | 79 |
| Lectura | 29 | 25 | 26 | 26.4 | 26 | Mediana | 29 | 77 |
| Escritura | 3 | 3 | 3 | 3 | 3 | Mediana | 3 | 100 |
| T. DB total | 0.019 | 0.014 | 0.017 | 0.0163 | 0.017 | Mediana | 0.019 | 100 |
| T. DB prom. | 0.0006 | 0.0005 | 0.0006 | 0.000562 | 0.0006 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 3 | 2 | 2 | 2.1 | ≤2 | Absoluta | 3 | 88 |
| Mem. peak | 1.06 | 0.94 | 1.04 | 1.41 | 0.947 | Mín. especial | 2.78 | 54 |
| Mem. final | 0.691 | 0.644 | 0.676 | 1.1 | 0.653 | Mín. especial | 2.49 | 81 |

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
| `dc057b4` | 2026-10-04 | 0/5 | 0.0329 | 0.0013 | 19 | 18 | 1 | 0.008 | 0.0004 | 0.001 | 2 | 0.612 | 0.354 |
| `23d383d` | 2026-10-04 | 0/5 | 0.0339 | 0.0013 | 19 | 18 | 1 | 0.01 | 0.0005 | 0.001 | 2 | 0.612 | 0.355 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0.0334 | 0.0013 | 19 | 18 | 1 | 0.008 | 0.0004 | 0.001 | 2 | 0.612 | 0.354 |
| `78208b6` | 2026-10-05 | 0/5 | 0.0303 | 0.0009 | 14 | 13 | 1 | 0.009 | 0.0006 | 0.001 | 1 | 0.594 | 0.336 |
| `124ae67` | 2026-10-05 | 0/5 | 0.0305 | 0.0009 | 14 | 13 | 1 | 0.009 | 0.0006 | 0.001 | 1 | 0.596 | 0.337 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.0301 | 0.0009 | 14 | 13 | 1 | 0.008 | 0.0006 | 0.001 | 1 | 0.63 | 0.371 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.0307 | 0.0009 | 14 | 13 | 1 | 0.009 | 0.0006 | 0.001 | 1 | 0.629 | 0.37 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0311 | 0.0009 | 14 | 13 | 1 | 0.012 | 0.0009 | 0.001 | 1 | 0.629 | 0.37 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0307 | 0.0009 | 14 | 13 | 1 | 0.009 | 0.0006 | 0.001 | 1 | 0.629 | 0.371 |
| `09db5d1` | 2026-10-06 | 0/5 | 0.0308 | 0.001 | 14 | 13 | 1 | 0.007 | 0.0005 | 0.001 | 1 | 0.634 | 0.375 |
| `528b490` | 2026-10-06 | 0/2 | 0.0325 | 0.0011 | 14 | 13 | 1 | 0.009 | 0.0006 | 0.001 | 1 | 0.634 | 0.375 |
| `45106e9` | 2026-10-09 | 0/5 | 0.0308 | 0.001 | 14 | 13 | 1 | 0.008 | 0.0006 | 0.001 | 1 | 0.634 | 0.375 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0309 | 0.001 | 14 | 13 | 1 | 0.01 | 0.0007 | 0.001 | 1 | 0.634 | 0.375 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0.0314 | 0.001 | 14 | 13 | 1 | 0.01 | 0.0007 | 0.001 | 1 | 0.634 | 0.375 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.0314 | 0.001 | 14 | 13 | 1 | 0.012 | 0.0009 | 0.001 | 1 | 0.633 | 0.374 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.0312 | 0.0011 | 14 | 13 | 1 | 0.011 | 0.0008 | 0.001 | 1 | 0.633 | 0.374 |
| `94b675a` | 2026-10-09 | 0/5 | 0.0311 | 0.001 | 14 | 13 | 1 | 0.008 | 0.0006 | 0.001 | 1 | 0.633 | 0.374 |
| `2865189` | 2026-10-20 | 0/5 | 0.034 | 0.001 | 16 | 15 | 1 | 0.009 | 0.0006 | 0.001 | 2 | 0.653 | 0.389 |
| `0036d3b` | 2026-10-30 | 0/5 | 0.0337 | 0.001 | 16 | 15 | 1 | 0.009 | 0.0006 | 0.001 | 2 | 0.653 | 0.39 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0352 | 0.001 | 17 | 16 | 1 | 0.01 | 0.0006 | 0.001 | 2 | 0.657 | 0.394 |
| `da01bef` | 2026-11-02 | 0/5 | 0.0382 | 0.001 | 18 | 17 | 1 | 0.01 | 0.0006 | 0.001 | 2 | 0.685 | 0.418 |
| `29a9106` | 2026-11-02 | 0/5 | 0.0394 | 0.001 | 19 | 18 | 1 | 0.013 | 0.0007 | 0.001 | 2 | 0.688 | 0.421 |
| `48375c8` | 2026-11-02 | 0/5 | 0.0389 | 0.001 | 19 | 18 | 1 | 0.009 | 0.0005 | 0.001 | 2 | 0.689 | 0.421 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0396 | 0.001 | 19 | 18 | 1 | 0.015 | 0.0008 | 0.001 | 2 | 0.688 | 0.421 |
| `b706282` | 2026-11-02 | 0/5 | 0.0392 | 0.001 | 19 | 18 | 1 | 0.011 | 0.0006 | 0.001 | 2 | 0.687 | 0.42 |
| `e61af05` | 2026-11-03 | 0/5 | 0.0395 | 0.0011 | 19 | 18 | 1 | 0.012 | 0.0006 | 0.001 | 2 | 0.695 | 0.427 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0603 | 0.0035 | 28 | 25 | 3 | 0.015 | 0.0005 | 0.001 | 2 | 0.94 | 0.644 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0606 | 0.0035 | 28 | 25 | 3 | 0.017 | 0.0006 | 0.001 | 2 | 0.942 | 0.646 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0627 | 0.0035 | 28 | 25 | 3 | 0.017 | 0.0006 | 0.001 | 2 | 2.77 | 2.48 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0643 | 0.0035 | 29 | 26 | 3 | 0.018 | 0.0006 | 0.001 | 2 | 2.78 | 2.48 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0639 | 0.0035 | 29 | 26 | 3 | 0.015 | 0.0005 | 0.001 | 2 | 2.78 | 2.48 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0641 | 0.0036 | 29 | 26 | 3 | 0.014 | 0.0005 | 0.001 | 2 | 2.78 | 2.49 |
| `725d165` | 2026-11-10 | 3/3 | 0.0641 | 0.0036 | 29 | 26 | 3 | 0.014 | 0.0005 | 0.001 | 2 | 2.78 | 2.49 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.065 | 0.0036 | 29 | 26 | 3 | 0.018 | 0.0006 | 0.001 | 2 | 0.949 | 0.655 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0647 | 0.0036 | 29 | 26 | 3 | 0.017 | 0.0006 | 0.001 | 2 | 0.946 | 0.652 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0647 | 0.0036 | 29 | 26 | 3 | 0.017 | 0.0006 | 0.001 | 2 | 0.947 | 0.653 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0656 | 0.0037 | 29 | 26 | 3 | 0.016 | 0.0006 | 0.001 | 2 | 0.947 | 0.653 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0661 | 0.0037 | 29 | 26 | 3 | 0.016 | 0.0006 | 0.001 | 2 | 0.948 | 0.654 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0661 | 0.0037 | 29 | 26 | 3 | 0.016 | 0.0006 | 0.001 | 2 | 0.947 | 0.653 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0649 | 0.0036 | 29 | 26 | 3 | 0.014 | 0.0005 | 0.001 | 2 | 0.947 | 0.652 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0649 | 0.0036 | 29 | 26 | 3 | 0.014 | 0.0005 | 0.001 | 2 | 0.948 | 0.653 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0689 | 0.0036 | 30 | 27 | 3 | 0.018 | 0.0006 | 0.001 | 2 | 1.04 | 0.676 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0686 | 0.0035 | 30 | 27 | 3 | 0.015 | 0.0005 | 0.001 | 2 | 1.04 | 0.676 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0682 | 0.0036 | 30 | 27 | 3 | 0.017 | 0.0006 | 0.001 | 2 | 1.04 | 0.676 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0697 | 0.0037 | 31 | 28 | 3 | 0.017 | 0.0005 | 0.001 | 2 | 1.05 | 0.679 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0718 | 0.0037 | 32 | 29 | 3 | 0.019 | 0.0006 | 0.001 | 3 | 1.06 | 0.691 |
| `de79529` | 2026-12-20 | 3/3 | 0.0718 | 0.0037 | 32 | 29 | 3 | 0.019 | 0.0006 | 0.001 | 3 | 1.06 | 0.691 |

### `test_ac1_005_configuracion_del_plazo_de_confirmacion`

| Campo | Valor |
| --- | --- |
| Salud | 0/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | - |
| Repeticiones PASSED (última ejecución) | 0/2 |
| Caso de prueba | [AC1-005] |
| Archivo de implementación | src/configuracion/tests/test_panel_de_administrador.py |
| Criterio de aceptación | AC1: Parámetros mínimos configurables |
| Descripción del criterio | El panel debe permitir configurar, como mínimo: los bloques horarios en que se divide la jornada (día, hora de inicio y hora de término), la anticipación mínima para solicitar y el plazo de confirmación previa. |
| Descripción del caso de prueba | Configuración del plazo de confirmación previa (comprobar que se puede cambiar el plazo de confirmación y que el recordatorio de confirmación usa el valor nuevo) |
| Nota | El plazo se cuenta en días hábiles y los avisos salen desde las 08:00 (US-03 AC1, ADR-03-01 y ADR-G-09). |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0435 | - | - | - | - | - | - | 0 |
| Verificación | 0.0004 | - | - | - | - | - | - | 0 |
| Consultas DB | 16 | - | - | - | - | - | - | 0 |
| Lectura | 14 | - | - | - | - | - | - | 0 |
| Escritura | 2 | - | - | - | - | - | - | 0 |
| T. DB total | 0.008 | - | - | - | - | - | - | 0 |
| T. DB prom. | 0.0005 | - | - | - | - | - | - | 0 |
| Consulta lenta | 0.001 | - | - | - | - | - | - | 0 |
| Duplicadas (abs.) | 1 | - | - | - | ≤2 | Absoluta | 1 | 100 |
| Mem. peak | 0.58 | - | - | - | - | - | - | 0 |
| Mem. final | 0.286 | - | - | - | - | - | - | 0 |

```text
AssertionError: Con el plazo de 5 días hábiles no se avisó la reserva del lunes siguiente, a 5 días hábiles
```

#### Observaciones QA

| Prioridad | Comentario |
| --- | --- |
| Media | Defecto real en `main` (`d9c19fc`): el recordatorio cuenta el plazo en días corridos. Con el plazo de 5 días hábiles no se avisa la reserva del lunes siguiente.<br>Causa: `recordar_confirmaciones` (código de US-03) filtra con `fecha__lte=hoy + timedelta(days=plazo)`.<br>Corrección: la de US-03 AC1-001, contar el plazo en días hábiles.<br>Impacto: en US-04 se manifiesta en un flujo secundario, que el recordatorio use el valor nuevo del panel. Es el mismo defecto de US-03 AC1-001 y se corrige una sola vez. |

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
| `dc057b4` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-10-05 | 0/5 | 0.0007 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0373 | 0.00353 |
| `124ae67` | 2026-10-05 | 0/5 | 0.0007 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0373 | 0.00353 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.0007 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0373 | 0.00353 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.0007 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0373 | 0.00353 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0007 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0373 | 0.00353 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0007 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0373 | 0.00353 |
| `09db5d1` | 2026-10-06 | 0/5 | 0.0007 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0373 | 0.00353 |
| `528b490` | 2026-10-06 | 0/2 | 0.0008 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0373 | 0.00353 |
| `45106e9` | 2026-10-09 | 0/5 | 0.0007 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0373 | 0.00353 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0007 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0373 | 0.00353 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0.0007 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0373 | 0.00353 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.0007 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0373 | 0.00353 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.0008 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0373 | 0.00353 |
| `94b675a` | 2026-10-09 | 0/5 | 0.0007 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0373 | 0.00353 |
| `2865189` | 2026-10-20 | 0/5 | 0.0007 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0373 | 0.00353 |
| `0036d3b` | 2026-10-30 | 0/5 | 0.0007 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0373 | 0.00353 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0007 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0373 | 0.00353 |
| `da01bef` | 2026-11-02 | 0/5 | 0.0148 | 0.0004 | 7 | 7 | 0 | 0.003 | 0.0004 | 0.001 | 1 | 0.29 | 0.169 |
| `29a9106` | 2026-11-02 | 0/5 | 0.0149 | 0.0004 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 1 | 0.291 | 0.17 |
| `48375c8` | 2026-11-02 | 0/5 | 0.0151 | 0.0004 | 7 | 7 | 0 | 0.005 | 0.0007 | 0.001 | 1 | 0.292 | 0.171 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0152 | 0.0004 | 7 | 7 | 0 | 0.005 | 0.0007 | 0.001 | 1 | 0.291 | 0.17 |
| `b706282` | 2026-11-02 | 0/5 | 0.0148 | 0.0004 | 7 | 7 | 0 | 0.003 | 0.0004 | 0.001 | 1 | 0.291 | 0.17 |
| `e61af05` | 2026-11-03 | 0/5 | 0.015 | 0.0004 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 1 | 0.294 | 0.172 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0.0385 | 0.0004 | 16 | 14 | 2 | 0.007 | 0.0004 | 0.001 | 1 | 0.566 | 0.287 |
| `be6edc7` | 2026-11-09 | 0/5 | 0.0382 | 0.0004 | 16 | 14 | 2 | 0.008 | 0.0005 | 0.001 | 1 | 0.566 | 0.287 |
| `561bba1` | 2026-11-09 | 0/5 | 0.0413 | 0.0004 | 16 | 14 | 2 | 0.007 | 0.0004 | 0.001 | 1 | 2.4 | 2.12 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0.0412 | 0.0004 | 16 | 14 | 2 | 0.009 | 0.0006 | 0.001 | 1 | 2.4 | 2.12 |
| `72ac1e6` | 2026-11-10 | 0/5 | 0.0413 | 0.0004 | 16 | 14 | 2 | 0.005 | 0.0003 | 0.001 | 1 | 2.4 | 2.12 |
| `0190b2b` | 2026-11-10 | 0/5 | 0.0413 | 0.0004 | 16 | 14 | 2 | 0.006 | 0.0004 | 0.001 | 1 | 2.4 | 2.12 |
| `725d165` | 2026-11-10 | 0/2 | 0.041 | 0.0004 | 16 | 14 | 2 | 0.008 | 0.0005 | 0.001 | 1 | 2.4 | 2.12 |
| `9d2b77c` | 2026-11-10 | 0/5 | 0.0421 | 0.0004 | 16 | 14 | 2 | 0.007 | 0.0004 | 0.001 | 1 | 0.568 | 0.288 |
| `fe9d8f1` | 2026-11-23 | 0/5 | 0.0418 | 0.0004 | 16 | 14 | 2 | 0.008 | 0.0005 | 0.001 | 1 | 0.569 | 0.288 |
| `50acfac` | 2026-11-23 | 0/2 | 0.0421 | 0.0004 | 16 | 14 | 2 | 0.01 | 0.0006 | 0.001 | 1 | 0.569 | 0.288 |
| `63c714a` | 2026-12-10 | 0/5 | 0.0421 | 0.0004 | 16 | 14 | 2 | 0.009 | 0.0006 | 0.001 | 1 | 0.567 | 0.286 |
| `e6f50ac` | 2026-12-10 | 0/5 | 0.0422 | 0.0004 | 16 | 14 | 2 | 0.006 | 0.0004 | 0.001 | 1 | 0.568 | 0.287 |
| `287be7d` | 2026-12-10 | 0/5 | 0.0421 | 0.0004 | 16 | 14 | 2 | 0.007 | 0.0004 | 0.001 | 1 | 0.569 | 0.288 |
| `69c938b` | 2026-12-15 | 0/5 | 0.042 | 0.0004 | 16 | 14 | 2 | 0.007 | 0.0004 | 0.001 | 1 | 0.568 | 0.287 |
| `eed76db` | 2026-12-15 | 0/2 | 0.0438 | 0.0004 | 16 | 14 | 2 | 0.007 | 0.0004 | 0.001 | 1 | 0.568 | 0.288 |
| `7770bef` | 2026-12-15 | 0/5 | 0.042 | 0.0004 | 16 | 14 | 2 | 0.005 | 0.0003 | 0.001 | 1 | 0.564 | 0.283 |
| `d9c19fc` | 2026-12-15 | 0/5 | 0.042 | 0.0004 | 16 | 14 | 2 | 0.007 | 0.0004 | 0.001 | 1 | 0.564 | 0.284 |
| `0ee34aa` | 2026-12-20 | 0/5 | 0.042 | 0.0004 | 16 | 14 | 2 | 0.008 | 0.0005 | 0.001 | 1 | 0.564 | 0.284 |
| `5f55e1f` | 2026-12-20 | 0/5 | 0.0414 | 0.0004 | 16 | 14 | 2 | 0.008 | 0.0005 | 0.001 | 1 | 0.566 | 0.285 |
| `758fc2d` | 2026-12-20 | 0/5 | 0.0431 | 0.0004 | 16 | 14 | 2 | 0.007 | 0.0004 | 0.001 | 1 | 0.579 | 0.285 |
| `de79529` | 2026-12-20 | 0/2 | 0.0435 | 0.0004 | 16 | 14 | 2 | 0.008 | 0.0005 | 0.001 | 1 | 0.58 | 0.286 |

### `test_ac1_006_valores_fuera_de_rango`

| Campo | Valor |
| --- | --- |
| Salud | 98/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 2aa7fc9 (2026-11-09 10:21:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC1-006] |
| Archivo de implementación | src/configuracion/tests/test_panel_de_administrador.py |
| Criterio de aceptación | AC1: Parámetros mínimos configurables |
| Descripción del criterio | El panel debe permitir configurar, como mínimo: los bloques horarios en que se divide la jornada (día, hora de inicio y hora de término), la anticipación mínima para solicitar y el plazo de confirmación previa. |
| Descripción del caso de prueba | Valores fuera de rango o mal formados (asegurar que valores negativos, fuera de su rango permitido o no numéricos se rechazan sin guardar ningún parámetro) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0556 | 0.0513 | 0.0534 | 0.0533 | 0.0534 | Mediana | 0.0556 | 100 |
| Verificación | 0.0083 | 0.0077 | 0.0079 | 0.00795 | 0.0079 | Mediana | 0.0083 | 100 |
| Consultas DB | 18 | 18 | 18 | 18 | 18 | Mediana | 18 | 100 |
| Lectura | 18 | 18 | 18 | 18 | 18 | Mediana | 18 | 100 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.007 | 0.003 | 0.007 | 0.00743 | 0.007 | Mediana | 0.01 | 100 |
| T. DB prom. | 0.0004 | 0.0002 | 0.0004 | 0.000414 | 0.0004 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.835 | 0.801 | 0.807 | 1.25 | 0.807 | Mediana | 2.64 | 90 |
| Mem. final | 0.797 | 0.765 | 0.77 | 1.21 | 0.77 | Mediana | 2.6 | 90 |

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
| `dc057b4` | 2026-10-04 | 0/5 | 0.024 | 0.0016 | 15 | 15 | 0 | 0.003 | 0.0002 | 0.001 | 0 | 0.292 | 0.214 |
| `23d383d` | 2026-10-04 | 0/5 | 0.0244 | 0.0017 | 15 | 15 | 0 | 0.003 | 0.0002 | 0.001 | 0 | 0.29 | 0.213 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0.0244 | 0.0016 | 15 | 15 | 0 | 0.005 | 0.0003 | 0.001 | 0 | 0.29 | 0.213 |
| `78208b6` | 2026-10-05 | 0/5 | 0.017 | 0.0012 | 9 | 9 | 0 | 0.003 | 0.0003 | 0.001 | 0 | 0.252 | 0.189 |
| `124ae67` | 2026-10-05 | 0/5 | 0.0169 | 0.0012 | 9 | 9 | 0 | 0.001 | 0.0001 | 0.001 | 0 | 0.253 | 0.19 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.017 | 0.0012 | 9 | 9 | 0 | 0.001 | 0.0001 | 0.001 | 0 | 0.289 | 0.225 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.017 | 0.0013 | 9 | 9 | 0 | 0.001 | 0.0001 | 0.001 | 0 | 0.288 | 0.225 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0177 | 0.0013 | 9 | 9 | 0 | 0.006 | 0.0007 | 0.001 | 0 | 0.287 | 0.225 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0175 | 0.0013 | 9 | 9 | 0 | 0.004 | 0.0004 | 0.001 | 0 | 0.288 | 0.225 |
| `09db5d1` | 2026-10-06 | 0/5 | 0.0178 | 0.0013 | 9 | 9 | 0 | 0.002 | 0.0002 | 0.001 | 0 | 0.293 | 0.231 |
| `528b490` | 2026-10-06 | 0/2 | 0.0188 | 0.0015 | 9 | 9 | 0 | 0.006 | 0.0007 | 0.001 | 0 | 0.294 | 0.232 |
| `45106e9` | 2026-10-09 | 0/5 | 0.0176 | 0.0013 | 9 | 9 | 0 | 0.002 | 0.0002 | 0.001 | 0 | 0.294 | 0.232 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0175 | 0.0014 | 9 | 9 | 0 | 0.003 | 0.0003 | 0.001 | 0 | 0.294 | 0.232 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0.0184 | 0.0014 | 9 | 9 | 0 | 0.005 | 0.0006 | 0.001 | 0 | 0.294 | 0.232 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.0173 | 0.0013 | 9 | 9 | 0 | 0 | 0 | 0 | 0 | 0.295 | 0.233 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.0176 | 0.0014 | 9 | 9 | 0 | 0.003 | 0.0003 | 0.001 | 0 | 0.295 | 0.232 |
| `94b675a` | 2026-10-09 | 0/5 | 0.018 | 0.0013 | 9 | 9 | 0 | 0.004 | 0.0004 | 0.001 | 0 | 0.294 | 0.232 |
| `2865189` | 2026-10-20 | 0/5 | 0.0179 | 0.0013 | 9 | 9 | 0 | 0.003 | 0.0003 | 0.001 | 0 | 0.294 | 0.231 |
| `0036d3b` | 2026-10-30 | 0/5 | 0.0176 | 0.0013 | 9 | 9 | 0 | 0.002 | 0.0002 | 0.001 | 0 | 0.294 | 0.231 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.018 | 0.0013 | 9 | 9 | 0 | 0.004 | 0.0004 | 0.001 | 0 | 0.295 | 0.232 |
| `da01bef` | 2026-11-02 | 0/5 | 0.0175 | 0.0013 | 9 | 9 | 0 | 0.002 | 0.0002 | 0.001 | 0 | 0.295 | 0.232 |
| `29a9106` | 2026-11-02 | 0/5 | 0.0175 | 0.0013 | 9 | 9 | 0 | 0.003 | 0.0003 | 0.001 | 0 | 0.294 | 0.231 |
| `48375c8` | 2026-11-02 | 0/5 | 0.0179 | 0.0013 | 9 | 9 | 0 | 0.002 | 0.0002 | 0.001 | 0 | 0.294 | 0.231 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0184 | 0.0013 | 9 | 9 | 0 | 0.005 | 0.0006 | 0.001 | 0 | 0.294 | 0.232 |
| `b706282` | 2026-11-02 | 0/5 | 0.0184 | 0.0013 | 9 | 9 | 0 | 0.004 | 0.0004 | 0.001 | 0 | 0.294 | 0.231 |
| `e61af05` | 2026-11-03 | 0/5 | 0.0189 | 0.0014 | 9 | 9 | 0 | 0.003 | 0.0003 | 0.001 | 0 | 0.298 | 0.234 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0513 | 0.0077 | 18 | 18 | 0 | 0.008 | 0.0004 | 0.001 | 0 | 0.801 | 0.765 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0513 | 0.0077 | 18 | 18 | 0 | 0.007 | 0.0004 | 0.001 | 0 | 0.802 | 0.765 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0541 | 0.0078 | 18 | 18 | 0 | 0.007 | 0.0004 | 0.001 | 0 | 2.64 | 2.6 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.054 | 0.0077 | 18 | 18 | 0 | 0.007 | 0.0004 | 0.001 | 0 | 2.64 | 2.6 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0539 | 0.0079 | 18 | 18 | 0 | 0.006 | 0.0003 | 0.001 | 0 | 2.64 | 2.6 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0543 | 0.0079 | 18 | 18 | 0 | 0.01 | 0.0006 | 0.001 | 0 | 2.64 | 2.6 |
| `725d165` | 2026-11-10 | 3/3 | 0.054 | 0.0079 | 18 | 18 | 0 | 0.01 | 0.0006 | 0.001 | 0 | 2.64 | 2.6 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0513 | 0.0079 | 18 | 18 | 0 | 0.003 | 0.0002 | 0.001 | 0 | 0.807 | 0.77 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0527 | 0.0079 | 18 | 18 | 0 | 0.009 | 0.0005 | 0.001 | 0 | 0.807 | 0.77 |
| `50acfac` | 2026-11-23 | 3/3 | 0.052 | 0.0079 | 18 | 18 | 0 | 0.008 | 0.0004 | 0.001 | 0 | 0.808 | 0.771 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0531 | 0.0081 | 18 | 18 | 0 | 0.01 | 0.0006 | 0.001 | 0 | 0.807 | 0.77 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0531 | 0.0081 | 18 | 18 | 0 | 0.005 | 0.0003 | 0.001 | 0 | 0.807 | 0.77 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0531 | 0.0081 | 18 | 18 | 0 | 0.005 | 0.0003 | 0.001 | 0 | 0.807 | 0.77 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0532 | 0.008 | 18 | 18 | 0 | 0.01 | 0.0006 | 0.001 | 0 | 0.808 | 0.771 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0532 | 0.0079 | 18 | 18 | 0 | 0.006 | 0.0003 | 0.001 | 0 | 0.808 | 0.771 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0536 | 0.0079 | 18 | 18 | 0 | 0.007 | 0.0004 | 0.001 | 0 | 0.807 | 0.77 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0534 | 0.0079 | 18 | 18 | 0 | 0.008 | 0.0004 | 0.001 | 0 | 0.806 | 0.769 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0534 | 0.008 | 18 | 18 | 0 | 0.008 | 0.0004 | 0.001 | 0 | 0.807 | 0.77 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0534 | 0.008 | 18 | 18 | 0 | 0.008 | 0.0004 | 0.001 | 0 | 0.806 | 0.77 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0556 | 0.0083 | 18 | 18 | 0 | 0.007 | 0.0004 | 0.001 | 0 | 0.835 | 0.797 |
| `de79529` | 2026-12-20 | 3/3 | 0.0556 | 0.0083 | 18 | 18 | 0 | 0.007 | 0.0004 | 0.001 | 0 | 0.835 | 0.797 |

### `test_ac1_007_panel_restringido_al_administrador`

| Campo | Valor |
| --- | --- |
| Salud | 77/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | dc057b4 (2026-10-04 18:47:15) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC1-007] |
| Archivo de implementación | src/configuracion/tests/test_panel_de_administrador.py |
| Criterio de aceptación | AC1: Parámetros mínimos configurables |
| Descripción del criterio | El panel debe permitir configurar, como mínimo: los bloques horarios en que se divide la jornada (día, hora de inicio y hora de término), la anticipación mínima para solicitar y el plazo de confirmación previa. |
| Descripción del caso de prueba | Panel restringido al administrador (impedir que usuarios sin sesión o sin el rol Administrador vean o modifiquen los parámetros y la jornada, aun enviando la petición directamente) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0295 | 0.0211 | 0.0226 | 0.0259 | 0.0226 | Mediana | 0.0326 | 100 |
| Verificación | 0.0017 | 0.0016 | 0.0017 | 0.00171 | 0.0017 | Mediana | 0.0018 | 100 |
| Consultas DB | 24 | 16 | 16 | 19.6 | 16 | Mediana | 24 | 0 |
| Lectura | 24 | 16 | 16 | 19.6 | 16 | Mediana | 24 | 0 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.002 | 0.001 | 0.004 | 0.00502 | 0.004 | Mediana | 0.011 | 100 |
| T. DB prom. | 0.0001 | 0 | 0.0003 | 0.000264 | 0.0003 | Mediana | 0.0005 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.293 | 0.271 | 0.274 | 0.398 | 0.274 | Mediana | 2.13 | 85 |
| Mem. final | 0.249 | 0.228 | 0.232 | 0.355 | 0.232 | Mediana | 2.08 | 84 |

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
| `dc057b4` | 2026-10-04 | 5/5 | 0.0228 | 0.0017 | 16 | 16 | 0 | 0.006 | 0.0004 | 0.001 | 0 | 0.271 | 0.229 |
| `23d383d` | 2026-10-04 | 5/5 | 0.0222 | 0.0017 | 16 | 16 | 0 | 0.004 | 0.0003 | 0.001 | 0 | 0.271 | 0.228 |
| `b7b9a84` | 2026-10-04 | 5/5 | 0.0223 | 0.0017 | 16 | 16 | 0 | 0.003 | 0.0002 | 0.001 | 0 | 0.271 | 0.229 |
| `78208b6` | 2026-10-05 | 5/5 | 0.0218 | 0.0017 | 16 | 16 | 0 | 0.002 | 0.0001 | 0.001 | 0 | 0.272 | 0.23 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0226 | 0.0017 | 16 | 16 | 0 | 0.006 | 0.0004 | 0.001 | 0 | 0.273 | 0.231 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0219 | 0.0017 | 16 | 16 | 0 | 0.004 | 0.0003 | 0.001 | 0 | 0.273 | 0.231 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0223 | 0.0016 | 16 | 16 | 0 | 0.004 | 0.0003 | 0.001 | 0 | 0.273 | 0.231 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0223 | 0.0016 | 16 | 16 | 0 | 0.004 | 0.0003 | 0.001 | 0 | 0.273 | 0.231 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0223 | 0.0016 | 16 | 16 | 0 | 0.004 | 0.0003 | 0.001 | 0 | 0.272 | 0.231 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0225 | 0.0017 | 16 | 16 | 0 | 0.004 | 0.0003 | 0.001 | 0 | 0.272 | 0.23 |
| `528b490` | 2026-10-06 | 3/3 | 0.0225 | 0.0017 | 16 | 16 | 0 | 0.004 | 0.0003 | 0.001 | 0 | 0.273 | 0.231 |
| `45106e9` | 2026-10-09 | 3/3 | 0.0221 | 0.0017 | 16 | 16 | 0 | 0.004 | 0.0003 | 0.001 | 0 | 0.273 | 0.231 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0221 | 0.0017 | 16 | 16 | 0 | 0.004 | 0.0003 | 0.001 | 0 | 0.272 | 0.23 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0221 | 0.0017 | 16 | 16 | 0 | 0.004 | 0.0003 | 0.001 | 0 | 0.273 | 0.23 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0221 | 0.0017 | 16 | 16 | 0 | 0.004 | 0.0003 | 0.001 | 0 | 0.271 | 0.229 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0221 | 0.0017 | 16 | 16 | 0 | 0.004 | 0.0003 | 0.001 | 0 | 0.272 | 0.23 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0211 | 0.0016 | 16 | 16 | 0 | 0.001 | 0.0001 | 0.001 | 0 | 0.272 | 0.23 |
| `2865189` | 2026-10-20 | 5/5 | 0.0221 | 0.0018 | 16 | 16 | 0 | 0.004 | 0.0003 | 0.001 | 0 | 0.273 | 0.231 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0217 | 0.0017 | 16 | 16 | 0 | 0.002 | 0.0001 | 0.001 | 0 | 0.274 | 0.232 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0227 | 0.0017 | 16 | 16 | 0 | 0.007 | 0.0004 | 0.001 | 0 | 0.274 | 0.232 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0219 | 0.0017 | 16 | 16 | 0 | 0.003 | 0.0002 | 0.001 | 0 | 0.274 | 0.232 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0221 | 0.0017 | 16 | 16 | 0 | 0.002 | 0.0001 | 0.001 | 0 | 0.274 | 0.232 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0221 | 0.0017 | 16 | 16 | 0 | 0.002 | 0.0001 | 0.001 | 0 | 0.274 | 0.232 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0219 | 0.0017 | 16 | 16 | 0 | 0.002 | 0.0001 | 0.001 | 0 | 0.272 | 0.23 |
| `b706282` | 2026-11-02 | 5/5 | 0.0224 | 0.0016 | 16 | 16 | 0 | 0.005 | 0.0003 | 0.001 | 0 | 0.275 | 0.232 |
| `e61af05` | 2026-11-03 | 3/3 | 0.0224 | 0.0016 | 16 | 16 | 0 | 0.005 | 0.0003 | 0.001 | 0 | 0.276 | 0.233 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.03 | 0.0017 | 24 | 24 | 0 | 0.009 | 0.0004 | 0.001 | 0 | 0.286 | 0.242 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.03 | 0.0017 | 24 | 24 | 0 | 0.009 | 0.0004 | 0.001 | 0 | 0.286 | 0.243 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0302 | 0.0018 | 24 | 24 | 0 | 0.011 | 0.0005 | 0.001 | 0 | 0.286 | 0.243 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0309 | 0.0018 | 24 | 24 | 0 | 0.01 | 0.0004 | 0.001 | 0 | 0.286 | 0.242 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0326 | 0.0018 | 24 | 24 | 0 | 0.007 | 0.0003 | 0.001 | 0 | 2.12 | 2.08 |
| `0190b2b` | 2026-11-10 | 3/3 | 0.0326 | 0.0018 | 24 | 24 | 0 | 0.007 | 0.0003 | 0.001 | 0 | 2.12 | 2.08 |
| `725d165` | 2026-11-10 | 3/3 | 0.0311 | 0.0017 | 24 | 24 | 0 | 0.006 | 0.0003 | 0.001 | 0 | 2.13 | 2.08 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.031 | 0.0018 | 24 | 24 | 0 | 0.005 | 0.0002 | 0.001 | 0 | 0.291 | 0.248 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0307 | 0.0017 | 24 | 24 | 0 | 0.01 | 0.0004 | 0.001 | 0 | 0.291 | 0.248 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0307 | 0.0017 | 24 | 24 | 0 | 0.01 | 0.0004 | 0.001 | 0 | 0.292 | 0.249 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0307 | 0.0018 | 24 | 24 | 0 | 0.007 | 0.0003 | 0.001 | 0 | 0.291 | 0.248 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0307 | 0.0018 | 24 | 24 | 0 | 0.007 | 0.0003 | 0.001 | 0 | 0.291 | 0.248 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0307 | 0.0018 | 24 | 24 | 0 | 0.007 | 0.0003 | 0.001 | 0 | 0.292 | 0.249 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0308 | 0.0018 | 24 | 24 | 0 | 0.008 | 0.0003 | 0.001 | 0 | 0.291 | 0.248 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0308 | 0.0018 | 24 | 24 | 0 | 0.008 | 0.0003 | 0.001 | 0 | 0.292 | 0.249 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0302 | 0.0018 | 24 | 24 | 0 | 0.01 | 0.0004 | 0.001 | 0 | 0.291 | 0.247 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0297 | 0.0017 | 24 | 24 | 0 | 0.001 | 0 | 0.001 | 0 | 0.291 | 0.248 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0301 | 0.0017 | 24 | 24 | 0 | 0.001 | 0 | 0.001 | 0 | 0.291 | 0.248 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0301 | 0.0017 | 24 | 24 | 0 | 0.001 | 0 | 0.001 | 0 | 0.29 | 0.247 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0295 | 0.0017 | 24 | 24 | 0 | 0.002 | 0.0001 | 0.001 | 0 | 0.292 | 0.249 |
| `de79529` | 2026-12-20 | 3/3 | 0.0295 | 0.0017 | 24 | 24 | 0 | 0.002 | 0.0001 | 0.001 | 0 | 0.293 | 0.249 |

### `test_ac2_001_valores_por_defecto`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | dc057b4 (2026-10-04 18:47:15) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC2-001] |
| Archivo de implementación | src/configuracion/tests/test_panel_de_administrador.py |
| Criterio de aceptación | AC2: Valores por defecto editables |
| Descripción del criterio | Cada parámetro debe tener un valor por defecto cargado y ser editable. |
| Descripción del caso de prueba | Valores por defecto en un sistema nuevo (confirmar que, sin configuración previa, cada parámetro tiene su valor por defecto y la jornada semanal viene cargada) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0064 | 0.0059 | 0.0063 | 0.00626 | 0.0063 | Mediana | 0.0067 | 100 |
| Verificación | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| Consultas DB | 7 | 7 | 7 | 7 | 7 | Mediana | 7 | 100 |
| Lectura | 6 | 6 | 6 | 6 | 6 | Mediana | 6 | 100 |
| Escritura | 1 | 1 | 1 | 1 | 1 | Mediana | 1 | 100 |
| T. DB total | 0.002 | 0.002 | 0.002 | 0.00219 | 0.002 | Mediana | 0.003 | 100 |
| T. DB prom. | 0.0003 | 0.0003 | 0.0003 | 0.000319 | 0.0003 | Mediana | 0.0004 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.0625 | 0.0581 | 0.0615 | 0.0605 | 0.0615 | Mediana | 0.0625 | 100 |
| Mem. final | 0.0306 | 0.0277 | 0.0299 | 0.0294 | 0.0299 | Mediana | 0.0307 | 100 |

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
| `dc057b4` | 2026-10-04 | 5/5 | 0.0059 | 0 | 7 | 6 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.0585 | 0.0282 |
| `23d383d` | 2026-10-04 | 5/5 | 0.0062 | 0 | 7 | 6 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.0585 | 0.0282 |
| `b7b9a84` | 2026-10-04 | 5/5 | 0.0061 | 0 | 7 | 6 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.0583 | 0.028 |
| `78208b6` | 2026-10-05 | 5/5 | 0.0061 | 0 | 7 | 6 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.0587 | 0.0284 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0061 | 0 | 7 | 6 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.0585 | 0.0282 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0059 | 0 | 7 | 6 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.0586 | 0.0283 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0061 | 0 | 7 | 6 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.0585 | 0.0282 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0061 | 0 | 7 | 6 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.0581 | 0.0277 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0061 | 0 | 7 | 6 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.0584 | 0.0281 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0059 | 0 | 7 | 6 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.0585 | 0.0282 |
| `528b490` | 2026-10-06 | 3/3 | 0.0059 | 0 | 7 | 6 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.0585 | 0.0282 |
| `45106e9` | 2026-10-09 | 3/3 | 0.0059 | 0 | 7 | 6 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.0582 | 0.0279 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0059 | 0 | 7 | 6 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.0587 | 0.0284 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0059 | 0 | 7 | 6 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.0586 | 0.0283 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0059 | 0 | 7 | 6 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.0584 | 0.0281 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0059 | 0 | 7 | 6 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.0585 | 0.0282 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0063 | 0 | 7 | 6 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.0587 | 0.0284 |
| `2865189` | 2026-10-20 | 5/5 | 0.0061 | 0 | 7 | 6 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.0585 | 0.0282 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.006 | 0 | 7 | 6 | 1 | 0.003 | 0.0004 | 0.001 | 0 | 0.0583 | 0.028 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0063 | 0 | 7 | 6 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.0621 | 0.0304 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0063 | 0 | 7 | 6 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.0622 | 0.0305 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0063 | 0 | 7 | 6 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.062 | 0.0304 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0063 | 0 | 7 | 6 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.0617 | 0.03 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0063 | 0 | 7 | 6 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.0623 | 0.0307 |
| `b706282` | 2026-11-02 | 5/5 | 0.0065 | 0 | 7 | 6 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.0614 | 0.0297 |
| `e61af05` | 2026-11-03 | 3/3 | 0.0065 | 0 | 7 | 6 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.0616 | 0.0299 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0064 | 0 | 7 | 6 | 1 | 0.003 | 0.0004 | 0.001 | 0 | 0.0611 | 0.0295 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0064 | 0 | 7 | 6 | 1 | 0.003 | 0.0004 | 0.001 | 0 | 0.062 | 0.0303 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0067 | 0 | 7 | 6 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.0623 | 0.0306 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0065 | 0 | 7 | 6 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.0623 | 0.0306 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0067 | 0 | 7 | 6 | 1 | 0.003 | 0.0004 | 0.001 | 0 | 0.0617 | 0.0301 |
| `0190b2b` | 2026-11-10 | 3/3 | 0.0067 | 0 | 7 | 6 | 1 | 0.003 | 0.0004 | 0.001 | 0 | 0.0621 | 0.0305 |
| `725d165` | 2026-11-10 | 3/3 | 0.0065 | 0 | 7 | 6 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.0616 | 0.0299 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0063 | 0 | 7 | 6 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.0618 | 0.0301 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0064 | 0 | 7 | 6 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.0621 | 0.0304 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0064 | 0 | 7 | 6 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.0622 | 0.0305 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0063 | 0 | 7 | 6 | 1 | 0.003 | 0.0004 | 0.001 | 0 | 0.0621 | 0.0305 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0063 | 0 | 7 | 6 | 1 | 0.003 | 0.0004 | 0.001 | 0 | 0.062 | 0.0304 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0063 | 0 | 7 | 6 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.062 | 0.0304 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0065 | 0 | 7 | 6 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.0621 | 0.0304 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0065 | 0 | 7 | 6 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.062 | 0.0304 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0066 | 0 | 7 | 6 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.0614 | 0.0299 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0064 | 0 | 7 | 6 | 1 | 0.003 | 0.0004 | 0.001 | 0 | 0.0615 | 0.03 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0064 | 0 | 7 | 6 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.0614 | 0.0299 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0064 | 0 | 7 | 6 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.0617 | 0.0302 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0064 | 0 | 7 | 6 | 1 | 0.003 | 0.0004 | 0.001 | 0 | 0.0621 | 0.0302 |
| `de79529` | 2026-12-20 | 3/3 | 0.0064 | 0 | 7 | 6 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.0625 | 0.0306 |

### `test_ac2_002_edicion_de_cada_parametro`

| Campo | Valor |
| --- | --- |
| Salud | 98/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 2aa7fc9 (2026-11-09 10:21:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC2-002] |
| Archivo de implementación | src/configuracion/tests/test_panel_de_administrador.py |
| Criterio de aceptación | AC2: Valores por defecto editables |
| Descripción del criterio | Cada parámetro debe tener un valor por defecto cargado y ser editable. |
| Descripción del caso de prueba | Edición de cada parámetro (verificar que cada parámetro del panel puede editarse y guardarse por separado) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.289 | 0.261 | 0.28 | 0.276 | 0.28 | Mediana | 0.289 | 100 |
| Verificación | 0.0009 | 0.0009 | 0.0009 | 0.000929 | 0.0009 | Mediana | 0.001 | 100 |
| Consultas DB | 133 | 133 | 133 | 133 | 133 | Mediana | 133 | 100 |
| Lectura | 110 | 110 | 110 | 110 | 110 | Mediana | 110 | 100 |
| Escritura | 23 | 23 | 23 | 23 | 23 | Mediana | 23 | 100 |
| T. DB total | 0.039 | 0.025 | 0.049 | 0.0472 | 0.049 | Mediana | 0.059 | 100 |
| T. DB prom. | 0.0003 | 0.0002 | 0.0004 | 0.000367 | 0.0004 | Mediana | 0.0004 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 3.81 | 3.6 | 3.65 | 4.09 | 3.65 | Mediana | 5.48 | 83 |
| Mem. final | 0.419 | 0.417 | 0.419 | 0.855 | 0.419 | Mediana | 2.25 | 100 |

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
| `dc057b4` | 2026-10-04 | 0/5 | 0.0885 | 0.0003 | 56 | 55 | 1 | 0.015 | 0.0003 | 0.001 | 0 | 1.03 | 0.199 |
| `23d383d` | 2026-10-04 | 0/5 | 0.0879 | 0.0003 | 56 | 55 | 1 | 0.012 | 0.0002 | 0.001 | 0 | 1.02 | 0.198 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0.0896 | 0.0003 | 56 | 55 | 1 | 0.017 | 0.0003 | 0.001 | 0 | 1.03 | 0.199 |
| `78208b6` | 2026-10-05 | 0/5 | 0.0568 | 0.0003 | 34 | 33 | 1 | 0.004 | 0.0001 | 0.001 | 0 | 0.79 | 0.179 |
| `124ae67` | 2026-10-05 | 0/5 | 0.0563 | 0.0003 | 34 | 33 | 1 | 0.002 | 0.0001 | 0.001 | 0 | 0.792 | 0.18 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.0587 | 0.0003 | 34 | 33 | 1 | 0.007 | 0.0002 | 0.001 | 0 | 0.84 | 0.212 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.0586 | 0.0003 | 34 | 33 | 1 | 0.007 | 0.0002 | 0.001 | 0 | 0.841 | 0.214 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0595 | 0.0003 | 34 | 33 | 1 | 0.011 | 0.0003 | 0.001 | 0 | 0.841 | 0.213 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0595 | 0.0003 | 34 | 33 | 1 | 0.01 | 0.0003 | 0.001 | 0 | 0.84 | 0.213 |
| `09db5d1` | 2026-10-06 | 0/5 | 0.0613 | 0.0003 | 34 | 33 | 1 | 0.008 | 0.0002 | 0.001 | 0 | 0.885 | 0.214 |
| `528b490` | 2026-10-06 | 0/2 | 0.0625 | 0.0003 | 34 | 33 | 1 | 0.011 | 0.0003 | 0.001 | 0 | 0.884 | 0.214 |
| `45106e9` | 2026-10-09 | 0/5 | 0.0615 | 0.0003 | 34 | 33 | 1 | 0.009 | 0.0003 | 0.001 | 0 | 0.886 | 0.214 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0611 | 0.0003 | 34 | 33 | 1 | 0.009 | 0.0003 | 0.001 | 0 | 0.887 | 0.215 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0.0603 | 0.0003 | 34 | 33 | 1 | 0.006 | 0.0002 | 0.001 | 0 | 0.887 | 0.214 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.0609 | 0.0003 | 34 | 33 | 1 | 0.008 | 0.0002 | 0.001 | 0 | 0.887 | 0.214 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.061 | 0.0003 | 34 | 33 | 1 | 0.006 | 0.0002 | 0.001 | 0 | 0.886 | 0.213 |
| `94b675a` | 2026-10-09 | 0/5 | 0.0608 | 0.0003 | 34 | 33 | 1 | 0.008 | 0.0002 | 0.001 | 0 | 0.886 | 0.213 |
| `2865189` | 2026-10-20 | 0/5 | 0.0603 | 0.0003 | 34 | 33 | 1 | 0.007 | 0.0002 | 0.001 | 0 | 0.885 | 0.212 |
| `0036d3b` | 2026-10-30 | 0/5 | 0.0599 | 0.0003 | 34 | 33 | 1 | 0.005 | 0.0001 | 0.001 | 0 | 0.886 | 0.212 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0598 | 0.0003 | 34 | 33 | 1 | 0.007 | 0.0002 | 0.001 | 0 | 0.886 | 0.213 |
| `da01bef` | 2026-11-02 | 0/5 | 0.0607 | 0.0003 | 34 | 33 | 1 | 0.007 | 0.0002 | 0.001 | 0 | 0.887 | 0.214 |
| `29a9106` | 2026-11-02 | 0/5 | 0.0606 | 0.0003 | 34 | 33 | 1 | 0.007 | 0.0002 | 0.001 | 0 | 0.886 | 0.212 |
| `48375c8` | 2026-11-02 | 0/5 | 0.0612 | 0.0003 | 34 | 33 | 1 | 0.009 | 0.0003 | 0.001 | 0 | 0.886 | 0.212 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0621 | 0.0003 | 34 | 33 | 1 | 0.011 | 0.0003 | 0.001 | 0 | 0.885 | 0.211 |
| `b706282` | 2026-11-02 | 0/5 | 0.0617 | 0.0003 | 34 | 33 | 1 | 0.01 | 0.0003 | 0.001 | 0 | 0.887 | 0.21 |
| `e61af05` | 2026-11-03 | 0/5 | 0.0641 | 0.0003 | 34 | 33 | 1 | 0.008 | 0.0002 | 0.001 | 0 | 0.924 | 0.211 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.261 | 0.0009 | 133 | 110 | 23 | 0.047 | 0.0004 | 0.001 | 0 | 3.6 | 0.417 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.264 | 0.001 | 133 | 110 | 23 | 0.047 | 0.0004 | 0.001 | 0 | 3.61 | 0.417 |
| `561bba1` | 2026-11-09 | 5/5 | 0.265 | 0.0009 | 133 | 110 | 23 | 0.042 | 0.0003 | 0.001 | 0 | 5.45 | 2.25 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.266 | 0.0009 | 133 | 110 | 23 | 0.05 | 0.0004 | 0.001 | 0 | 5.45 | 2.25 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.269 | 0.0009 | 133 | 110 | 23 | 0.054 | 0.0004 | 0.001 | 0 | 5.46 | 2.25 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.269 | 0.001 | 133 | 110 | 23 | 0.048 | 0.0004 | 0.001 | 0 | 5.48 | 2.25 |
| `725d165` | 2026-11-10 | 3/3 | 0.266 | 0.001 | 133 | 110 | 23 | 0.044 | 0.0003 | 0.001 | 0 | 5.48 | 2.25 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.277 | 0.0009 | 133 | 110 | 23 | 0.038 | 0.0003 | 0.001 | 0 | 3.65 | 0.418 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.276 | 0.0009 | 133 | 110 | 23 | 0.053 | 0.0004 | 0.001 | 0 | 3.65 | 0.419 |
| `50acfac` | 2026-11-23 | 3/3 | 0.276 | 0.0009 | 133 | 110 | 23 | 0.05 | 0.0004 | 0.001 | 0 | 3.65 | 0.417 |
| `63c714a` | 2026-12-10 | 5/5 | 0.282 | 0.0009 | 133 | 110 | 23 | 0.059 | 0.0004 | 0.001 | 0 | 3.65 | 0.419 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.282 | 0.0009 | 133 | 110 | 23 | 0.051 | 0.0004 | 0.001 | 0 | 3.65 | 0.419 |
| `287be7d` | 2026-12-10 | 3/3 | 0.282 | 0.0009 | 133 | 110 | 23 | 0.051 | 0.0004 | 0.001 | 0 | 3.65 | 0.418 |
| `69c938b` | 2026-12-15 | 5/5 | 0.285 | 0.0009 | 133 | 110 | 23 | 0.051 | 0.0004 | 0.001 | 0 | 3.65 | 0.42 |
| `eed76db` | 2026-12-15 | 3/3 | 0.285 | 0.0009 | 133 | 110 | 23 | 0.051 | 0.0004 | 0.001 | 0 | 3.65 | 0.419 |
| `7770bef` | 2026-12-15 | 5/5 | 0.281 | 0.001 | 133 | 110 | 23 | 0.054 | 0.0004 | 0.001 | 0 | 3.65 | 0.419 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.28 | 0.0009 | 133 | 110 | 23 | 0.025 | 0.0002 | 0.001 | 0 | 3.65 | 0.42 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.281 | 0.001 | 133 | 110 | 23 | 0.049 | 0.0004 | 0.001 | 0 | 3.65 | 0.417 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.281 | 0.001 | 133 | 110 | 23 | 0.049 | 0.0004 | 0.001 | 0 | 3.65 | 0.417 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.289 | 0.0009 | 133 | 110 | 23 | 0.039 | 0.0003 | 0.001 | 0 | 3.82 | 0.422 |
| `de79529` | 2026-12-20 | 3/3 | 0.289 | 0.0009 | 133 | 110 | 23 | 0.039 | 0.0003 | 0.001 | 0 | 3.81 | 0.419 |

### `test_ac2_003_guardado_sin_cambios`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 2aa7fc9 (2026-11-09 10:21:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC2-003] |
| Archivo de implementación | src/configuracion/tests/test_panel_de_administrador.py |
| Criterio de aceptación | AC2: Valores por defecto editables |
| Descripción del criterio | Cada parámetro debe tener un valor por defecto cargado y ser editable. |
| Descripción del caso de prueba | Guardado sin cambios (asegurar que guardar sin modificar valores informa que no había nada que cambiar y no altera la configuración) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0343 | 0.0332 | 0.0337 | 0.034 | 0.0337 | Mediana | 0.0358 | 100 |
| Verificación | 0.0038 | 0.0035 | 0.0037 | 0.00366 | 0.0037 | Mediana | 0.0038 | 100 |
| Consultas DB | 11 | 11 | 11 | 11 | 11 | Mediana | 11 | 100 |
| Lectura | 10 | 10 | 10 | 10 | 10 | Mediana | 10 | 100 |
| Escritura | 1 | 1 | 1 | 1 | 1 | Mediana | 1 | 100 |
| T. DB total | 0.005 | 0.004 | 0.005 | 0.00505 | 0.005 | Mediana | 0.007 | 100 |
| T. DB prom. | 0.0005 | 0.0004 | 0.0005 | 0.000486 | 0.0005 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.514 | 0.506 | 0.508 | 0.944 | 0.508 | Mediana | 2.34 | 100 |
| Mem. final | 0.426 | 0.417 | 0.419 | 0.856 | 0.419 | Mediana | 2.25 | 100 |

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
| `dc057b4` | 2026-10-04 | 0/5 | 0.0111 | 0.0016 | 5 | 5 | 0 | 0.002 | 0.0004 | 0.001 | 0 | 0.178 | 0.138 |
| `23d383d` | 2026-10-04 | 0/5 | 0.0111 | 0.0016 | 5 | 5 | 0 | 0.001 | 0.0002 | 0.001 | 0 | 0.178 | 0.138 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0.0111 | 0.0016 | 5 | 5 | 0 | 0.003 | 0.0006 | 0.001 | 0 | 0.178 | 0.138 |
| `78208b6` | 2026-10-05 | 0/5 | 0.0084 | 0.0012 | 3 | 3 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.159 | 0.129 |
| `124ae67` | 2026-10-05 | 0/5 | 0.0083 | 0.0012 | 3 | 3 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.16 | 0.13 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.0086 | 0.0012 | 3 | 3 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.194 | 0.164 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.0085 | 0.0012 | 3 | 3 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.193 | 0.164 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0086 | 0.0013 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.193 | 0.163 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0086 | 0.0014 | 3 | 3 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.193 | 0.164 |
| `09db5d1` | 2026-10-06 | 0/5 | 0.0088 | 0.0013 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.195 | 0.165 |
| `528b490` | 2026-10-06 | 0/2 | 0.0096 | 0.0015 | 3 | 3 | 0 | 0.003 | 0.001 | 0.001 | 0 | 0.195 | 0.166 |
| `45106e9` | 2026-10-09 | 0/5 | 0.0088 | 0.0013 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.196 | 0.166 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0087 | 0.0014 | 3 | 3 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.196 | 0.166 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0.0091 | 0.0013 | 3 | 3 | 0 | 0.003 | 0.001 | 0.001 | 0 | 0.196 | 0.166 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.009 | 0.0013 | 3 | 3 | 0 | 0.003 | 0.001 | 0.001 | 0 | 0.195 | 0.166 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.0088 | 0.0013 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.195 | 0.166 |
| `94b675a` | 2026-10-09 | 0/5 | 0.0087 | 0.0013 | 3 | 3 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.195 | 0.166 |
| `2865189` | 2026-10-20 | 0/5 | 0.0088 | 0.0013 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.195 | 0.166 |
| `0036d3b` | 2026-10-30 | 0/5 | 0.0089 | 0.0013 | 3 | 3 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.195 | 0.166 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0089 | 0.0013 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.195 | 0.166 |
| `da01bef` | 2026-11-02 | 0/5 | 0.0088 | 0.0013 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.196 | 0.166 |
| `29a9106` | 2026-11-02 | 0/5 | 0.0087 | 0.0013 | 3 | 3 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.195 | 0.166 |
| `48375c8` | 2026-11-02 | 0/5 | 0.0089 | 0.0013 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.195 | 0.166 |
| `b906a21` | 2026-11-02 | 0/2 | 0.009 | 0.0013 | 3 | 3 | 0 | 0.003 | 0.001 | 0.001 | 0 | 0.196 | 0.166 |
| `b706282` | 2026-11-02 | 0/5 | 0.0089 | 0.0013 | 3 | 3 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.196 | 0.166 |
| `e61af05` | 2026-11-03 | 0/5 | 0.009 | 0.0014 | 3 | 3 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.198 | 0.168 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0332 | 0.0035 | 11 | 10 | 1 | 0.006 | 0.0005 | 0.001 | 0 | 0.508 | 0.417 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0332 | 0.0035 | 11 | 10 | 1 | 0.005 | 0.0005 | 0.001 | 0 | 0.507 | 0.418 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0352 | 0.0036 | 11 | 10 | 1 | 0.004 | 0.0004 | 0.001 | 0 | 2.33 | 2.25 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0353 | 0.0036 | 11 | 10 | 1 | 0.005 | 0.0005 | 0.001 | 0 | 2.34 | 2.25 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0358 | 0.0037 | 11 | 10 | 1 | 0.004 | 0.0004 | 0.001 | 0 | 2.34 | 2.25 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0353 | 0.0036 | 11 | 10 | 1 | 0.005 | 0.0005 | 0.001 | 0 | 2.34 | 2.25 |
| `725d165` | 2026-11-10 | 3/3 | 0.0353 | 0.0036 | 11 | 10 | 1 | 0.005 | 0.0005 | 0.001 | 0 | 2.34 | 2.25 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0335 | 0.0036 | 11 | 10 | 1 | 0.005 | 0.0005 | 0.001 | 0 | 0.508 | 0.419 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0334 | 0.0036 | 11 | 10 | 1 | 0.007 | 0.0006 | 0.001 | 0 | 0.507 | 0.418 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0334 | 0.0036 | 11 | 10 | 1 | 0.007 | 0.0006 | 0.001 | 0 | 0.508 | 0.419 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0338 | 0.0037 | 11 | 10 | 1 | 0.005 | 0.0005 | 0.001 | 0 | 0.508 | 0.419 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0338 | 0.0037 | 11 | 10 | 1 | 0.004 | 0.0004 | 0.001 | 0 | 0.508 | 0.418 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0338 | 0.0037 | 11 | 10 | 1 | 0.004 | 0.0004 | 0.001 | 0 | 0.507 | 0.418 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0336 | 0.0037 | 11 | 10 | 1 | 0.006 | 0.0005 | 0.001 | 0 | 0.508 | 0.419 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0336 | 0.0037 | 11 | 10 | 1 | 0.005 | 0.0005 | 0.001 | 0 | 0.508 | 0.42 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0334 | 0.0037 | 11 | 10 | 1 | 0.005 | 0.0005 | 0.001 | 0 | 0.507 | 0.418 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0333 | 0.0038 | 11 | 10 | 1 | 0.004 | 0.0004 | 0.001 | 0 | 0.507 | 0.418 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0337 | 0.0037 | 11 | 10 | 1 | 0.005 | 0.0005 | 0.001 | 0 | 0.509 | 0.419 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0337 | 0.0037 | 11 | 10 | 1 | 0.005 | 0.0005 | 0.001 | 0 | 0.506 | 0.418 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0343 | 0.0038 | 11 | 10 | 1 | 0.005 | 0.0005 | 0.001 | 0 | 0.515 | 0.428 |
| `de79529` | 2026-12-20 | 3/3 | 0.0343 | 0.0038 | 11 | 10 | 1 | 0.005 | 0.0005 | 0.001 | 0 | 0.514 | 0.426 |

### `test_ac2_004_configuracion_unica`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | dc057b4 (2026-10-04 18:47:15) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC2-004] |
| Archivo de implementación | src/configuracion/tests/test_panel_de_administrador.py |
| Criterio de aceptación | AC2: Valores por defecto editables |
| Descripción del criterio | Cada parámetro debe tener un valor por defecto cargado y ser editable. |
| Descripción del caso de prueba | Configuración única (comprobar que el sistema mantiene una sola configuración vigente, aunque se intente crear otra) |
| Nota | `Parametros(...).save()` no crea otra fila, pero reemplaza la vigente: los campos que no se indican vuelven a su valor por defecto (los términos, por ejemplo). El criterio solo pide una configuración vigente, así que el oráculo no lo exige. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0092 | 0.0088 | 0.009 | 0.00921 | 0.009 | Mediana | 0.0115 | 100 |
| Verificación | 0.0017 | 0.0015 | 0.0016 | 0.00157 | 0.0016 | Mediana | 0.0018 | 100 |
| Consultas DB | 4 | 4 | 4 | 4 | 4 | Mediana | 4 | 100 |
| Lectura | 3 | 3 | 3 | 3 | 3 | Mediana | 3 | 100 |
| Escritura | 1 | 1 | 1 | 1 | 1 | Mediana | 1 | 100 |
| T. DB total | 0.002 | 0.001 | 0.001 | 0.00151 | 0.001 | Mediana | 0.003 | 100 |
| T. DB prom. | 0.0005 | 0.0003 | 0.0003 | 0.000404 | 0.0003 | Mediana | 0.0008 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.511 | 0.509 | 0.511 | 0.628 | 0.511 | Mediana | 2.34 | 100 |
| Mem. final | 0.478 | 0.475 | 0.477 | 0.594 | 0.477 | Mediana | 2.31 | 100 |

#### Observaciones QA

| Prioridad | Comentario |
| --- | --- |
| Baja | Defecto real en `main` (`d9c19fc`): `Parametros(...).save()` reemplaza la configuración vigente con los valores por defecto. `Parametros(intentos_maximos=7).save()` no crea otra fila, pero sobrescribe la vigente: los términos propios vuelven al texto por defecto, sin aviso y sin registro de cambio.<br>Causa: `Parametros.save` fuerza `pk = 1` y guarda el objeto nuevo completo, con los valores por defecto de los campos que no se indicaron.<br>Corrección: que crear un `Parametros` nuevo cuando ya existe la fila vigente falle, o que solo se pueda obtener y modificar la vigente con `Parametros.cargar()`.<br>Impacto: la interfaz no expone este camino (la administración de Django responde `403` al agregar); solo lo alcanzan código propio o una migración de datos. AC2-004 pide una sola configuración vigente, y la hay. |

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
| `dc057b4` | 2026-10-04 | 5/5 | 0.009 | 0.0015 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.51 | 0.476 |
| `23d383d` | 2026-10-04 | 5/5 | 0.009 | 0.0015 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.509 | 0.475 |
| `b7b9a84` | 2026-10-04 | 5/5 | 0.009 | 0.0016 | 4 | 3 | 1 | 0.001 | 0.0003 | 0.001 | 0 | 0.51 | 0.475 |
| `78208b6` | 2026-10-05 | 5/5 | 0.009 | 0.0016 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.51 | 0.476 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0088 | 0.0016 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.51 | 0.476 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0088 | 0.0016 | 4 | 3 | 1 | 0.001 | 0.0003 | 0.001 | 0 | 0.51 | 0.476 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.009 | 0.0015 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.51 | 0.476 |
| `c199a04` | 2026-10-05 | 3/3 | 0.009 | 0.0015 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.51 | 0.476 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.009 | 0.0015 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.51 | 0.476 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.009 | 0.0015 | 4 | 3 | 1 | 0.001 | 0.0003 | 0.001 | 0 | 0.513 | 0.479 |
| `528b490` | 2026-10-06 | 3/3 | 0.009 | 0.0015 | 4 | 3 | 1 | 0.001 | 0.0003 | 0.001 | 0 | 0.513 | 0.479 |
| `45106e9` | 2026-10-09 | 3/3 | 0.009 | 0.0015 | 4 | 3 | 1 | 0.001 | 0.0003 | 0.001 | 0 | 0.513 | 0.479 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.009 | 0.0015 | 4 | 3 | 1 | 0.001 | 0.0003 | 0.001 | 0 | 0.513 | 0.479 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.009 | 0.0015 | 4 | 3 | 1 | 0.001 | 0.0003 | 0.001 | 0 | 0.513 | 0.479 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.009 | 0.0015 | 4 | 3 | 1 | 0.001 | 0.0003 | 0.001 | 0 | 0.513 | 0.479 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.009 | 0.0015 | 4 | 3 | 1 | 0.001 | 0.0003 | 0.001 | 0 | 0.513 | 0.479 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0089 | 0.0015 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.513 | 0.479 |
| `2865189` | 2026-10-20 | 5/5 | 0.009 | 0.0016 | 4 | 3 | 1 | 0.001 | 0.0003 | 0.001 | 0 | 0.51 | 0.475 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0089 | 0.0015 | 4 | 3 | 1 | 0.001 | 0.0003 | 0.001 | 0 | 0.51 | 0.476 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0089 | 0.0016 | 4 | 3 | 1 | 0.001 | 0.0003 | 0.001 | 0 | 0.51 | 0.476 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0091 | 0.0015 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.51 | 0.476 |
| `29a9106` | 2026-11-02 | 5/5 | 0.009 | 0.0016 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.51 | 0.476 |
| `48375c8` | 2026-11-02 | 3/3 | 0.009 | 0.0016 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.51 | 0.476 |
| `b906a21` | 2026-11-02 | 3/3 | 0.009 | 0.0016 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.51 | 0.476 |
| `b706282` | 2026-11-02 | 5/5 | 0.0089 | 0.0016 | 4 | 3 | 1 | 0.001 | 0.0003 | 0.001 | 0 | 0.51 | 0.476 |
| `e61af05` | 2026-11-03 | 3/3 | 0.0089 | 0.0015 | 4 | 3 | 1 | 0.001 | 0.0003 | 0.001 | 0 | 0.511 | 0.476 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0089 | 0.0016 | 4 | 3 | 1 | 0.001 | 0.0003 | 0.001 | 0 | 0.511 | 0.476 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0089 | 0.0016 | 4 | 3 | 1 | 0.001 | 0.0003 | 0.001 | 0 | 0.511 | 0.476 |
| `561bba1` | 2026-11-09 | 5/5 | 0.009 | 0.0016 | 4 | 3 | 1 | 0.001 | 0.0003 | 0.001 | 0 | 0.511 | 0.477 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0091 | 0.0016 | 4 | 3 | 1 | 0.001 | 0.0003 | 0.001 | 0 | 0.511 | 0.477 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0115 | 0.0017 | 4 | 3 | 1 | 0.001 | 0.0003 | 0.001 | 0 | 2.34 | 2.31 |
| `0190b2b` | 2026-11-10 | 3/3 | 0.0115 | 0.0016 | 4 | 3 | 1 | 0.001 | 0.0003 | 0.001 | 0 | 2.34 | 2.31 |
| `725d165` | 2026-11-10 | 3/3 | 0.0115 | 0.0016 | 4 | 3 | 1 | 0.001 | 0.0003 | 0.001 | 0 | 2.34 | 2.31 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0091 | 0.0016 | 4 | 3 | 1 | 0.001 | 0.0003 | 0.001 | 0 | 0.511 | 0.478 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0092 | 0.0016 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.511 | 0.478 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0092 | 0.0016 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.511 | 0.478 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0093 | 0.0015 | 4 | 3 | 1 | 0.003 | 0.0008 | 0.001 | 0 | 0.511 | 0.477 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0093 | 0.0015 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.511 | 0.477 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0093 | 0.0015 | 4 | 3 | 1 | 0.001 | 0.0003 | 0.001 | 0 | 0.511 | 0.478 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0095 | 0.0016 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.511 | 0.478 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0095 | 0.0016 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.511 | 0.478 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0092 | 0.0015 | 4 | 3 | 1 | 0.001 | 0.0003 | 0.001 | 0 | 0.511 | 0.478 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0093 | 0.0016 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.511 | 0.477 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.009 | 0.0016 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.511 | 0.478 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.009 | 0.0016 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.512 | 0.478 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0092 | 0.0018 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.512 | 0.478 |
| `de79529` | 2026-12-20 | 3/3 | 0.0092 | 0.0017 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.511 | 0.478 |

### `test_ac3_001_anticipacion_con_solicitudes_enviadas`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 2aa7fc9 (2026-11-09 10:21:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC3-001] |
| Archivo de implementación | src/configuracion/tests/test_panel_de_administrador.py |
| Criterio de aceptación | AC3: Cambios sin efecto sobre solicitudes enviadas |
| Descripción del criterio | Los cambios deben aplicarse a las solicitudes nuevas y no deben invalidar las ya enviadas. |
| Descripción del caso de prueba | Cambio de anticipación con solicitudes ya enviadas (verificar que endurecer la anticipación mínima no invalida ni rechaza solicitudes ya enviadas para fechas que dejan de ser pedibles) |
| Nota | El estado tras el cambio se lee dentro de Ejecución porque hace falta entre el guardado y la aprobación. La aprobación es del panel del validador (US-07) y va en Ejecución porque el criterio es que la solicitud se pueda aprobar. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0536 | 0.0482 | 0.0526 | 0.0519 | 0.0526 | Mediana | 0.054 | 100 |
| Verificación | 0.0019 | 0.0018 | 0.0019 | 0.0019 | 0.0019 | Mediana | 0.002 | 100 |
| Consultas DB | 26 | 25 | 26 | 25.6 | 26 | Mediana | 26 | 100 |
| Lectura | 23 | 22 | 23 | 22.6 | 23 | Mediana | 23 | 100 |
| Escritura | 3 | 3 | 3 | 3 | 3 | Mediana | 3 | 100 |
| T. DB total | 0.015 | 0.007 | 0.014 | 0.0133 | 0.014 | Mediana | 0.016 | 100 |
| T. DB prom. | 0.0006 | 0.0003 | 0.0006 | 0.000519 | 0.0006 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.611 | 0.593 | 0.597 | 1.03 | 0.597 | Mediana | 2.43 | 96 |
| Mem. final | 0.352 | 0.347 | 0.349 | 0.785 | 0.349 | Mediana | 2.18 | 100 |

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
| `dc057b4` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-10-05 | 0/5 | 0.0094 | 0 | 4 | 4 | 0 | 0.002 | 0.0005 | 0.001 | 0 | 0.177 | 0.113 |
| `124ae67` | 2026-10-05 | 0/5 | 0.0243 | 0.0012 | 16 | 15 | 1 | 0.012 | 0.0008 | 0.001 | 0 | 0.287 | 0.203 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.0247 | 0.0012 | 16 | 15 | 1 | 0.011 | 0.0007 | 0.001 | 0 | 0.322 | 0.238 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.0248 | 0.0011 | 16 | 15 | 1 | 0.01 | 0.0006 | 0.001 | 0 | 0.322 | 0.238 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0252 | 0.0012 | 16 | 15 | 1 | 0.014 | 0.0009 | 0.001 | 0 | 0.322 | 0.238 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0249 | 0.0012 | 16 | 15 | 1 | 0.015 | 0.0009 | 0.001 | 0 | 0.321 | 0.237 |
| `09db5d1` | 2026-10-06 | 0/5 | 0.025 | 0.0011 | 16 | 15 | 1 | 0.011 | 0.0007 | 0.001 | 0 | 0.325 | 0.239 |
| `528b490` | 2026-10-06 | 0/2 | 0.0255 | 0.0013 | 16 | 15 | 1 | 0.011 | 0.0007 | 0.001 | 0 | 0.326 | 0.24 |
| `45106e9` | 2026-10-09 | 0/5 | 0.0245 | 0.0012 | 16 | 15 | 1 | 0.01 | 0.0006 | 0.001 | 0 | 0.326 | 0.24 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0254 | 0.0011 | 16 | 15 | 1 | 0.012 | 0.0008 | 0.001 | 0 | 0.326 | 0.24 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0.0253 | 0.0012 | 16 | 15 | 1 | 0.013 | 0.0008 | 0.001 | 0 | 0.325 | 0.238 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.0253 | 0.0012 | 16 | 15 | 1 | 0.012 | 0.0008 | 0.001 | 0 | 0.326 | 0.24 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.0248 | 0.0013 | 16 | 15 | 1 | 0.011 | 0.0007 | 0.001 | 0 | 0.326 | 0.239 |
| `94b675a` | 2026-10-09 | 0/5 | 0.025 | 0.0011 | 16 | 15 | 1 | 0.012 | 0.0008 | 0.001 | 0 | 0.325 | 0.239 |
| `2865189` | 2026-10-20 | 0/5 | 0.025 | 0.0012 | 16 | 15 | 1 | 0.01 | 0.0006 | 0.001 | 0 | 0.325 | 0.239 |
| `0036d3b` | 2026-10-30 | 0/5 | 0.0248 | 0.0012 | 16 | 15 | 1 | 0.011 | 0.0007 | 0.001 | 0 | 0.324 | 0.238 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0248 | 0.0012 | 16 | 15 | 1 | 0.009 | 0.0006 | 0.001 | 0 | 0.312 | 0.225 |
| `da01bef` | 2026-11-02 | 0/5 | 0.0241 | 0.0012 | 16 | 15 | 1 | 0.009 | 0.0006 | 0.001 | 0 | 0.317 | 0.229 |
| `29a9106` | 2026-11-02 | 0/5 | 0.0245 | 0.0011 | 16 | 15 | 1 | 0.011 | 0.0007 | 0.001 | 0 | 0.316 | 0.229 |
| `48375c8` | 2026-11-02 | 0/5 | 0.0248 | 0.0012 | 16 | 15 | 1 | 0.011 | 0.0007 | 0.001 | 0 | 0.315 | 0.228 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0249 | 0.0012 | 16 | 15 | 1 | 0.012 | 0.0008 | 0.001 | 0 | 0.316 | 0.228 |
| `b706282` | 2026-11-02 | 0/5 | 0.0246 | 0.0012 | 16 | 15 | 1 | 0.008 | 0.0005 | 0.001 | 0 | 0.315 | 0.227 |
| `e61af05` | 2026-11-03 | 0/5 | 0.0252 | 0.0012 | 16 | 15 | 1 | 0.01 | 0.0006 | 0.001 | 0 | 0.317 | 0.229 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0482 | 0.0019 | 25 | 22 | 3 | 0.015 | 0.0006 | 0.001 | 0 | 0.593 | 0.348 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0485 | 0.0019 | 25 | 22 | 3 | 0.013 | 0.0005 | 0.001 | 0 | 0.594 | 0.348 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0501 | 0.0018 | 25 | 22 | 3 | 0.013 | 0.0005 | 0.001 | 0 | 2.43 | 2.18 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0503 | 0.0018 | 25 | 22 | 3 | 0.013 | 0.0005 | 0.001 | 0 | 2.43 | 2.18 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0512 | 0.0019 | 25 | 22 | 3 | 0.014 | 0.0006 | 0.001 | 0 | 2.43 | 2.18 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0506 | 0.0018 | 25 | 22 | 3 | 0.015 | 0.0006 | 0.001 | 0 | 2.43 | 2.18 |
| `725d165` | 2026-11-10 | 3/3 | 0.0506 | 0.0018 | 25 | 22 | 3 | 0.015 | 0.0006 | 0.001 | 0 | 2.43 | 2.18 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0519 | 0.0019 | 25 | 22 | 3 | 0.016 | 0.0006 | 0.001 | 0 | 0.595 | 0.347 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0526 | 0.0019 | 26 | 23 | 3 | 0.013 | 0.0005 | 0.001 | 0 | 0.598 | 0.35 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0526 | 0.0019 | 26 | 23 | 3 | 0.013 | 0.0005 | 0.001 | 0 | 0.597 | 0.349 |
| `63c714a` | 2026-12-10 | 5/5 | 0.054 | 0.0019 | 26 | 23 | 3 | 0.015 | 0.0006 | 0.001 | 0 | 0.596 | 0.348 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0528 | 0.002 | 26 | 23 | 3 | 0.007 | 0.0003 | 0.001 | 0 | 0.596 | 0.348 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0528 | 0.002 | 26 | 23 | 3 | 0.007 | 0.0003 | 0.001 | 0 | 0.598 | 0.35 |
| `69c938b` | 2026-12-15 | 5/5 | 0.053 | 0.002 | 26 | 23 | 3 | 0.016 | 0.0006 | 0.001 | 0 | 0.596 | 0.348 |
| `eed76db` | 2026-12-15 | 3/3 | 0.053 | 0.0019 | 26 | 23 | 3 | 0.016 | 0.0006 | 0.001 | 0 | 0.596 | 0.348 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0526 | 0.002 | 26 | 23 | 3 | 0.011 | 0.0004 | 0.001 | 0 | 0.597 | 0.349 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0527 | 0.0019 | 26 | 23 | 3 | 0.016 | 0.0006 | 0.001 | 0 | 0.596 | 0.348 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0526 | 0.0018 | 26 | 23 | 3 | 0.014 | 0.0005 | 0.001 | 0 | 0.595 | 0.348 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0532 | 0.0019 | 26 | 23 | 3 | 0.007 | 0.0003 | 0.001 | 0 | 0.596 | 0.348 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0536 | 0.0019 | 26 | 23 | 3 | 0.015 | 0.0006 | 0.001 | 0 | 0.612 | 0.353 |
| `de79529` | 2026-12-20 | 3/3 | 0.0536 | 0.0019 | 26 | 23 | 3 | 0.015 | 0.0006 | 0.001 | 0 | 0.611 | 0.352 |

### `test_ac3_002_bloque_cambiado_con_solicitudes`

| Campo | Valor |
| --- | --- |
| Salud | 81/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 2aa7fc9 (2026-11-09 10:21:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC3-002] |
| Archivo de implementación | src/configuracion/tests/test_panel_de_administrador.py |
| Criterio de aceptación | AC3: Cambios sin efecto sobre solicitudes enviadas |
| Descripción del criterio | Los cambios deben aplicarse a las solicitudes nuevas y no deben invalidar las ya enviadas. |
| Descripción del caso de prueba | Cambio de horario o retiro de un bloque con solicitudes existentes (asegurar que las solicitudes ya enviadas conservan el horario con que se pidieron y no se modifican en silencio) |
| Nota | Cambiar el horario de un bloque con pedidos encima va en dos tiempos (US-17 AC4): primero la lista de afectadas sin guardar nada; al confirmar, las pendientes se rechazan con aviso por correo y el pedido conserva el bloque original (inactivo) con su horario. El estado del bloque se lee dentro de Ejecución porque hace falta entre los dos envíos.<br><br>Costo explicado: `consultas_lectura` +8 en `7770bef`. Los bloques por área de US-05 suman 3 consultas a cada render del panel y de 2 a 4 a cada guardado de un bloque. Corre en el panel de US-04, pero no lleva ajuste: una parte es la lectura repetida de la plantilla semanal (Observación QA de AC1-001), y descontarla ocultaría ese costo evitable. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0774 | 0.0698 | 0.0732 | 0.0735 | 0.0732 | Mediana | 0.0794 | 100 |
| Verificación | 0.0027 | 0.0025 | 0.0027 | 0.00265 | 0.0027 | Mediana | 0.0027 | 100 |
| Consultas DB | 42 | 34 | 34 | 36.3 | 34 | Mediana | 42 | 53 |
| Lectura | 35 | 27 | 27 | 29.3 | 27 | Mediana | 35 | 41 |
| Escritura | 7 | 7 | 7 | 7 | 7 | Mediana | 7 | 100 |
| T. DB total | 0.011 | 0.007 | 0.013 | 0.014 | 0.013 | Mediana | 0.021 | 100 |
| T. DB prom. | 0.0003 | 0.0002 | 0.0004 | 0.0004 | 0.0004 | Mediana | 0.0005 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 9 | 7 | 7 | 7.57 | ≤2 | Absoluta | 9 | 13 |
| Mem. peak | 0.882 | 0.787 | 0.881 | 1.25 | 0.789 | Mín. especial | 2.62 | 57 |
| Mem. final | 0.707 | 0.625 | 0.705 | 1.09 | 0.628 | Mín. especial | 2.46 | 55 |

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
| `dc057b4` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-10-06 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-10-06 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-10-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0078 | 0.0003 | 5 | 5 | 0 | 0.001 | 0.0002 | 0.001 | 0 | 0.144 | 0.0945 |
| `da01bef` | 2026-11-02 | 0/5 | 0.008 | 0.0003 | 5 | 5 | 0 | 0.002 | 0.0004 | 0.001 | 0 | 0.144 | 0.0945 |
| `29a9106` | 2026-11-02 | 0/5 | 0.0079 | 0.0003 | 5 | 5 | 0 | 0.001 | 0.0002 | 0.001 | 0 | 0.143 | 0.0936 |
| `48375c8` | 2026-11-02 | 0/5 | 0.0078 | 0.0003 | 5 | 5 | 0 | 0.001 | 0.0002 | 0.001 | 0 | 0.144 | 0.0943 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0078 | 0.0003 | 5 | 5 | 0 | 0.002 | 0.0004 | 0.001 | 0 | 0.143 | 0.0939 |
| `b706282` | 2026-11-02 | 0/5 | 0.0077 | 0.0003 | 5 | 5 | 0 | 0.001 | 0.0002 | 0.001 | 0 | 0.143 | 0.0932 |
| `e61af05` | 2026-11-03 | 0/5 | 0.0078 | 0.0003 | 5 | 5 | 0 | 0.001 | 0.0002 | 0.001 | 0 | 0.143 | 0.0939 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0713 | 0.0026 | 34 | 27 | 7 | 0.012 | 0.0004 | 0.001 | 7 | 0.787 | 0.625 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0715 | 0.0025 | 34 | 27 | 7 | 0.014 | 0.0004 | 0.001 | 7 | 0.788 | 0.627 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0732 | 0.0027 | 34 | 27 | 7 | 0.013 | 0.0004 | 0.001 | 7 | 2.62 | 2.46 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0742 | 0.0026 | 34 | 27 | 7 | 0.015 | 0.0004 | 0.001 | 7 | 2.62 | 2.46 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0751 | 0.0026 | 34 | 27 | 7 | 0.013 | 0.0004 | 0.001 | 7 | 2.62 | 2.46 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0755 | 0.0027 | 34 | 27 | 7 | 0.016 | 0.0005 | 0.001 | 7 | 2.62 | 2.46 |
| `725d165` | 2026-11-10 | 3/3 | 0.0739 | 0.0027 | 34 | 27 | 7 | 0.016 | 0.0005 | 0.001 | 7 | 2.62 | 2.46 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.07 | 0.0027 | 34 | 27 | 7 | 0.01 | 0.0003 | 0.001 | 7 | 0.789 | 0.627 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0705 | 0.0027 | 34 | 27 | 7 | 0.017 | 0.0005 | 0.001 | 7 | 0.79 | 0.628 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0704 | 0.0027 | 34 | 27 | 7 | 0.017 | 0.0005 | 0.001 | 7 | 0.789 | 0.628 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0698 | 0.0026 | 34 | 27 | 7 | 0.012 | 0.0004 | 0.001 | 7 | 0.789 | 0.627 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0698 | 0.0026 | 34 | 27 | 7 | 0.012 | 0.0004 | 0.001 | 7 | 0.79 | 0.628 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0698 | 0.0026 | 34 | 27 | 7 | 0.012 | 0.0004 | 0.001 | 7 | 0.789 | 0.627 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0705 | 0.0026 | 34 | 27 | 7 | 0.015 | 0.0004 | 0.001 | 7 | 0.79 | 0.628 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0701 | 0.0026 | 34 | 27 | 7 | 0.007 | 0.0002 | 0.001 | 7 | 0.79 | 0.629 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0771 | 0.0027 | 42 | 35 | 7 | 0.013 | 0.0003 | 0.001 | 9 | 0.881 | 0.706 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0785 | 0.0027 | 42 | 35 | 7 | 0.021 | 0.0005 | 0.001 | 9 | 0.881 | 0.705 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0789 | 0.0027 | 42 | 35 | 7 | 0.018 | 0.0004 | 0.001 | 9 | 0.882 | 0.706 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0794 | 0.0026 | 42 | 35 | 7 | 0.019 | 0.0005 | 0.001 | 9 | 0.882 | 0.706 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0774 | 0.0027 | 42 | 35 | 7 | 0.011 | 0.0003 | 0.001 | 9 | 0.882 | 0.707 |
| `de79529` | 2026-12-20 | 3/3 | 0.0774 | 0.0027 | 42 | 35 | 7 | 0.011 | 0.0003 | 0.001 | 9 | 0.882 | 0.707 |

### `test_ac3_003_cambio_del_limite_de_bloques`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 2aa7fc9 (2026-11-09 10:21:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC3-003] |
| Archivo de implementación | src/configuracion/tests/test_panel_de_administrador.py |
| Criterio de aceptación | AC3: Cambios sin efecto sobre solicitudes enviadas |
| Descripción del criterio | Los cambios deben aplicarse a las solicitudes nuevas y no deben invalidar las ya enviadas. |
| Descripción del caso de prueba | Cambio en el límite de bloques por solicitud (comprobar que bajar el límite no altera las solicitudes ya enviadas con más bloques) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0367 | 0.0327 | 0.036 | 0.0357 | 0.036 | Mediana | 0.0368 | 100 |
| Verificación | 0.0059 | 0.0055 | 0.0058 | 0.00583 | 0.0058 | Mediana | 0.006 | 100 |
| Consultas DB | 12 | 12 | 12 | 12 | 12 | Mediana | 12 | 100 |
| Lectura | 10 | 10 | 10 | 10 | 10 | Mediana | 10 | 100 |
| Escritura | 2 | 2 | 2 | 2 | 2 | Mediana | 2 | 100 |
| T. DB total | 0.004 | 0.004 | 0.005 | 0.00505 | 0.005 | Mediana | 0.007 | 100 |
| T. DB prom. | 0.0003 | 0.0003 | 0.0004 | 0.000405 | 0.0004 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.541 | 0.524 | 0.528 | 0.965 | 0.528 | Mediana | 2.36 | 96 |
| Mem. final | 0.432 | 0.422 | 0.424 | 0.861 | 0.424 | Mediana | 2.26 | 100 |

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
| `dc057b4` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-10-05 | 0/5 | 0.0084 | 0.0012 | 3 | 3 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.159 | 0.129 |
| `124ae67` | 2026-10-05 | 0/5 | 0.0084 | 0.0012 | 3 | 3 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.16 | 0.13 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.0087 | 0.0013 | 3 | 3 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.194 | 0.164 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.0087 | 0.0012 | 3 | 3 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.193 | 0.163 |
| `c199a04` | 2026-10-05 | 0/2 | 0.009 | 0.0013 | 3 | 3 | 0 | 0.003 | 0.001 | 0.001 | 0 | 0.193 | 0.164 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0087 | 0.0013 | 3 | 3 | 0 | 0.003 | 0.001 | 0.001 | 0 | 0.193 | 0.163 |
| `09db5d1` | 2026-10-06 | 0/5 | 0.0087 | 0.0013 | 3 | 3 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.195 | 0.166 |
| `528b490` | 2026-10-06 | 0/2 | 0.0094 | 0.0015 | 3 | 3 | 0 | 0.003 | 0.001 | 0.001 | 0 | 0.196 | 0.166 |
| `45106e9` | 2026-10-09 | 0/5 | 0.0088 | 0.0013 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.195 | 0.166 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0088 | 0.0013 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.196 | 0.166 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0.0087 | 0.0013 | 3 | 3 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.196 | 0.166 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.009 | 0.0014 | 3 | 3 | 0 | 0.003 | 0.001 | 0.001 | 0 | 0.196 | 0.166 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.0088 | 0.0013 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.196 | 0.166 |
| `94b675a` | 2026-10-09 | 0/5 | 0.0089 | 0.0013 | 3 | 3 | 0 | 0.003 | 0.001 | 0.001 | 0 | 0.196 | 0.166 |
| `2865189` | 2026-10-20 | 0/5 | 0.0089 | 0.0013 | 3 | 3 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.196 | 0.166 |
| `0036d3b` | 2026-10-30 | 0/5 | 0.0089 | 0.0013 | 3 | 3 | 0 | 0.003 | 0.001 | 0.001 | 0 | 0.196 | 0.166 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0088 | 0.0013 | 3 | 3 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.196 | 0.166 |
| `da01bef` | 2026-11-02 | 0/5 | 0.0088 | 0.0013 | 3 | 3 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.196 | 0.166 |
| `29a9106` | 2026-11-02 | 0/5 | 0.0088 | 0.0013 | 3 | 3 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.196 | 0.166 |
| `48375c8` | 2026-11-02 | 0/5 | 0.0088 | 0.0013 | 3 | 3 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.195 | 0.166 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0089 | 0.0013 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.196 | 0.166 |
| `b706282` | 2026-11-02 | 0/5 | 0.0088 | 0.0013 | 3 | 3 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.196 | 0.166 |
| `e61af05` | 2026-11-03 | 0/5 | 0.009 | 0.0014 | 3 | 3 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.198 | 0.168 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0327 | 0.0055 | 12 | 10 | 2 | 0.005 | 0.0004 | 0.001 | 0 | 0.524 | 0.422 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.033 | 0.0056 | 12 | 10 | 2 | 0.005 | 0.0004 | 0.001 | 0 | 0.524 | 0.422 |
| `561bba1` | 2026-11-09 | 5/5 | 0.035 | 0.0058 | 12 | 10 | 2 | 0.004 | 0.0003 | 0.001 | 0 | 2.36 | 2.26 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0353 | 0.0057 | 12 | 10 | 2 | 0.007 | 0.0006 | 0.001 | 0 | 2.36 | 2.26 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0357 | 0.0058 | 12 | 10 | 2 | 0.007 | 0.0006 | 0.001 | 0 | 2.36 | 2.26 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0353 | 0.0058 | 12 | 10 | 2 | 0.006 | 0.0005 | 0.001 | 0 | 2.36 | 2.26 |
| `725d165` | 2026-11-10 | 3/3 | 0.0353 | 0.0058 | 12 | 10 | 2 | 0.006 | 0.0005 | 0.001 | 0 | 2.36 | 2.26 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.036 | 0.0057 | 12 | 10 | 2 | 0.006 | 0.0005 | 0.001 | 0 | 0.528 | 0.424 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0357 | 0.0058 | 12 | 10 | 2 | 0.004 | 0.0003 | 0.001 | 0 | 0.528 | 0.424 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0357 | 0.0058 | 12 | 10 | 2 | 0.004 | 0.0003 | 0.001 | 0 | 0.529 | 0.425 |
| `63c714a` | 2026-12-10 | 5/5 | 0.036 | 0.006 | 12 | 10 | 2 | 0.006 | 0.0005 | 0.001 | 0 | 0.528 | 0.423 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.036 | 0.006 | 12 | 10 | 2 | 0.004 | 0.0003 | 0.001 | 0 | 0.53 | 0.425 |
| `287be7d` | 2026-12-10 | 3/3 | 0.036 | 0.006 | 12 | 10 | 2 | 0.004 | 0.0003 | 0.001 | 0 | 0.529 | 0.425 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0365 | 0.0059 | 12 | 10 | 2 | 0.005 | 0.0004 | 0.001 | 0 | 0.528 | 0.424 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0365 | 0.0059 | 12 | 10 | 2 | 0.005 | 0.0004 | 0.001 | 0 | 0.528 | 0.424 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0361 | 0.0058 | 12 | 10 | 2 | 0.005 | 0.0004 | 0.001 | 0 | 0.527 | 0.423 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0367 | 0.0059 | 12 | 10 | 2 | 0.004 | 0.0003 | 0.001 | 0 | 0.527 | 0.423 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0368 | 0.0059 | 12 | 10 | 2 | 0.006 | 0.0005 | 0.001 | 0 | 0.528 | 0.423 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0368 | 0.0059 | 12 | 10 | 2 | 0.005 | 0.0004 | 0.001 | 0 | 0.528 | 0.423 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0367 | 0.0059 | 12 | 10 | 2 | 0.004 | 0.0003 | 0.001 | 0 | 0.542 | 0.432 |
| `de79529` | 2026-12-20 | 3/3 | 0.0367 | 0.0059 | 12 | 10 | 2 | 0.004 | 0.0003 | 0.001 | 0 | 0.541 | 0.432 |

### `test_ac3_004_aplicacion_a_solicitudes_nuevas`

| Campo | Valor |
| --- | --- |
| Salud | 86/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 2aa7fc9 (2026-11-09 10:21:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC3-004] |
| Archivo de implementación | src/configuracion/tests/test_panel_de_administrador.py |
| Criterio de aceptación | AC3: Cambios sin efecto sobre solicitudes enviadas |
| Descripción del criterio | Los cambios deben aplicarse a las solicitudes nuevas y no deben invalidar las ya enviadas. |
| Descripción del caso de prueba | Aplicación a solicitudes nuevas (confirmar que una solicitud enviada después del cambio se valida con los valores vigentes) |
| Nota | Los dos envíos del paso 1 son del asistente de US-02 y van en Ejecución porque son el comportamiento bajo prueba.<br><br>Ajuste de salud: El caso abre páginas del solicitante (US-02), porque el criterio es lo que ve el solicitante. De la revisión del horario en cada paso del asistente de US-02 (`d7a12ff`) y de los bloques por área de US-05 (`7770bef`) vienen `consultas_db` +3, `consultas_lectura` +3, `memoria_peak_mb` +145 KB, que no son de US-04. Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0794 | 0.0645 | 0.0694 | 0.0705 | 0.0694 | Mediana | 0.0794 | 100 |
| Verificación | 0.004 | 0.0038 | 0.004 | 0.004 | 0.004 | Mediana | 0.0041 | 100 |
| Consultas DB | 50 | 42 | 43 | 44 | 43 | Mediana | 50 | 67 |
| Lectura | 47 | 39 | 40 | 41 | 40 | Mediana | 47 | 65 |
| Escritura | 3 | 3 | 3 | 3 | 3 | Mediana | 3 | 100 |
| T. DB total | 0.02 | 0.015 | 0.021 | 0.0206 | 0.021 | Mediana | 0.027 | 100 |
| T. DB prom. | 0.0004 | 0.0003 | 0.0005 | 0.000471 | 0.0005 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 8 | 4 | 4 | 4.38 | ≤2 | Absoluta | 8 | 25 |
| Mem. peak | 0.999 | 0.831 | 0.838 | 1.05 | 0.838 | Mediana | 2.67 | 27 |
| Mem. final | 0.295 | 0.283 | 0.288 | 0.462 | 0.288 | Mediana | 2.12 | 100 |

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
| `dc057b4` | 2026-10-04 | 0/5 | 0.0347 | 0.0004 | 29 | 27 | 2 | 0.012 | 0.0004 | 0.001 | 0 | 0.544 | 0.15 |
| `23d383d` | 2026-10-04 | 0/5 | 0.034 | 0.0004 | 29 | 27 | 2 | 0.013 | 0.0004 | 0.001 | 0 | 0.548 | 0.155 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0.0343 | 0.0004 | 29 | 27 | 2 | 0.015 | 0.0005 | 0.001 | 0 | 0.547 | 0.154 |
| `78208b6` | 2026-10-05 | 0/5 | 0.0298 | 0.0004 | 23 | 21 | 2 | 0.012 | 0.0005 | 0.001 | 0 | 0.516 | 0.15 |
| `124ae67` | 2026-10-05 | 0/5 | 0.0292 | 0.0004 | 23 | 21 | 2 | 0.01 | 0.0004 | 0.001 | 0 | 0.517 | 0.15 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.0298 | 0.0004 | 23 | 21 | 2 | 0.013 | 0.0006 | 0.001 | 0 | 0.55 | 0.183 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.0295 | 0.0004 | 23 | 21 | 2 | 0.011 | 0.0005 | 0.001 | 0 | 0.551 | 0.183 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0302 | 0.0004 | 23 | 21 | 2 | 0.015 | 0.0007 | 0.001 | 0 | 0.55 | 0.183 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0299 | 0.0004 | 23 | 21 | 2 | 0.012 | 0.0005 | 0.001 | 0 | 0.55 | 0.183 |
| `09db5d1` | 2026-10-06 | 0/5 | 0.0304 | 0.0004 | 23 | 21 | 2 | 0.013 | 0.0006 | 0.001 | 0 | 0.553 | 0.184 |
| `528b490` | 2026-10-06 | 0/2 | 0.0309 | 0.0004 | 23 | 21 | 2 | 0.015 | 0.0007 | 0.001 | 0 | 0.553 | 0.184 |
| `45106e9` | 2026-10-09 | 0/5 | 0.0297 | 0.0004 | 23 | 21 | 2 | 0.01 | 0.0004 | 0.001 | 0 | 0.554 | 0.184 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0306 | 0.0004 | 23 | 21 | 2 | 0.015 | 0.0007 | 0.001 | 0 | 0.554 | 0.184 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0.0304 | 0.0004 | 23 | 21 | 2 | 0.016 | 0.0007 | 0.001 | 0 | 0.554 | 0.185 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.03 | 0.0004 | 23 | 21 | 2 | 0.012 | 0.0005 | 0.001 | 0 | 0.552 | 0.183 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.0308 | 0.0004 | 23 | 21 | 2 | 0.014 | 0.0006 | 0.001 | 0 | 0.553 | 0.184 |
| `94b675a` | 2026-10-09 | 0/5 | 0.0297 | 0.0004 | 23 | 21 | 2 | 0.01 | 0.0004 | 0.001 | 0 | 0.554 | 0.185 |
| `2865189` | 2026-10-20 | 0/5 | 0.0325 | 0.0004 | 25 | 23 | 2 | 0.015 | 0.0006 | 0.001 | 0 | 0.557 | 0.186 |
| `0036d3b` | 2026-10-30 | 0/5 | 0.0318 | 0.0004 | 25 | 23 | 2 | 0.011 | 0.0004 | 0.001 | 0 | 0.557 | 0.186 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0344 | 0.0004 | 27 | 25 | 2 | 0.014 | 0.0005 | 0.001 | 0 | 0.559 | 0.187 |
| `da01bef` | 2026-11-02 | 0/5 | 0.0339 | 0.0004 | 27 | 25 | 2 | 0.012 | 0.0004 | 0.001 | 0 | 0.556 | 0.184 |
| `29a9106` | 2026-11-02 | 0/5 | 0.0344 | 0.0004 | 27 | 25 | 2 | 0.015 | 0.0006 | 0.001 | 0 | 0.555 | 0.184 |
| `48375c8` | 2026-11-02 | 0/5 | 0.0333 | 0.0004 | 27 | 25 | 2 | 0.01 | 0.0004 | 0.001 | 0 | 0.555 | 0.184 |
| `b906a21` | 2026-11-02 | 0/2 | 0.035 | 0.0004 | 27 | 25 | 2 | 0.016 | 0.0006 | 0.001 | 0 | 0.555 | 0.184 |
| `b706282` | 2026-11-02 | 0/5 | 0.0345 | 0.0004 | 27 | 25 | 2 | 0.017 | 0.0006 | 0.001 | 0 | 0.554 | 0.182 |
| `e61af05` | 2026-11-03 | 0/5 | 0.035 | 0.0004 | 27 | 25 | 2 | 0.014 | 0.0005 | 0.001 | 0 | 0.555 | 0.184 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0645 | 0.0038 | 42 | 39 | 3 | 0.021 | 0.0005 | 0.001 | 4 | 0.832 | 0.284 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0647 | 0.0039 | 42 | 39 | 3 | 0.022 | 0.0005 | 0.001 | 4 | 0.831 | 0.283 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0666 | 0.0038 | 42 | 39 | 3 | 0.021 | 0.0005 | 0.001 | 4 | 2.67 | 2.12 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0677 | 0.0039 | 43 | 40 | 3 | 0.02 | 0.0005 | 0.001 | 4 | 2.67 | 2.12 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0666 | 0.004 | 43 | 40 | 3 | 0.019 | 0.0004 | 0.001 | 4 | 0.834 | 0.285 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0674 | 0.004 | 43 | 40 | 3 | 0.022 | 0.0005 | 0.001 | 4 | 0.836 | 0.287 |
| `725d165` | 2026-11-10 | 3/3 | 0.0658 | 0.004 | 43 | 40 | 3 | 0.021 | 0.0005 | 0.001 | 4 | 0.837 | 0.287 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0689 | 0.004 | 43 | 40 | 3 | 0.022 | 0.0005 | 0.001 | 4 | 0.836 | 0.286 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0689 | 0.0041 | 43 | 40 | 3 | 0.018 | 0.0004 | 0.001 | 4 | 0.838 | 0.288 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0689 | 0.0041 | 43 | 40 | 3 | 0.018 | 0.0004 | 0.001 | 4 | 0.838 | 0.288 |
| `63c714a` | 2026-12-10 | 5/5 | 0.07 | 0.0041 | 43 | 40 | 3 | 0.02 | 0.0005 | 0.001 | 4 | 0.838 | 0.288 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0694 | 0.0041 | 43 | 40 | 3 | 0.021 | 0.0005 | 0.001 | 4 | 0.838 | 0.288 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0694 | 0.0041 | 43 | 40 | 3 | 0.021 | 0.0005 | 0.001 | 4 | 0.837 | 0.288 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0705 | 0.004 | 43 | 40 | 3 | 0.021 | 0.0005 | 0.001 | 4 | 0.838 | 0.288 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0705 | 0.004 | 43 | 40 | 3 | 0.018 | 0.0004 | 0.001 | 4 | 0.838 | 0.287 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0751 | 0.004 | 45 | 42 | 3 | 0.015 | 0.0003 | 0.001 | 4 | 0.98 | 0.288 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0754 | 0.0039 | 45 | 42 | 3 | 0.025 | 0.0006 | 0.001 | 4 | 0.981 | 0.289 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0754 | 0.0041 | 45 | 42 | 3 | 0.027 | 0.0006 | 0.001 | 4 | 0.982 | 0.29 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.075 | 0.004 | 46 | 43 | 3 | 0.021 | 0.0005 | 0.001 | 4 | 0.98 | 0.288 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0794 | 0.004 | 50 | 47 | 3 | 0.02 | 0.0004 | 0.001 | 8 | 0.998 | 0.294 |
| `de79529` | 2026-12-20 | 3/3 | 0.0794 | 0.004 | 50 | 47 | 3 | 0.02 | 0.0004 | 0.001 | 8 | 0.999 | 0.295 |

### `test_ac4_001_registro_de_un_cambio`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 2aa7fc9 (2026-11-09 10:21:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC4-001] |
| Archivo de implementación | src/configuracion/tests/test_panel_de_administrador.py |
| Criterio de aceptación | AC4: Registro de quién y cuándo cambió cada parámetro |
| Descripción del criterio | El sistema debe registrar quién cambió cada parámetro y cuándo. |
| Descripción del caso de prueba | Registro de un cambio de parámetro (confirmar que cada parámetro modificado queda registrado con quién lo cambió, cuándo y sus valores anterior y nuevo) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0383 | 0.0359 | 0.0372 | 0.0374 | 0.0372 | Mediana | 0.039 | 100 |
| Verificación | 0.0019 | 0.0018 | 0.0019 | 0.00192 | 0.0019 | Mediana | 0.002 | 100 |
| Consultas DB | 13 | 13 | 13 | 13 | 13 | Mediana | 13 | 100 |
| Lectura | 10 | 10 | 10 | 10 | 10 | Mediana | 10 | 100 |
| Escritura | 3 | 3 | 3 | 3 | 3 | Mediana | 3 | 100 |
| T. DB total | 0.006 | 0.004 | 0.006 | 0.00533 | 0.006 | Mediana | 0.006 | 100 |
| T. DB prom. | 0.0005 | 0.0003 | 0.0005 | 0.000433 | 0.0005 | Mediana | 0.0005 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.566 | 0.548 | 0.553 | 0.99 | 0.553 | Mediana | 2.39 | 96 |
| Mem. final | 0.289 | 0.287 | 0.288 | 0.724 | 0.288 | Mediana | 2.12 | 100 |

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
| `dc057b4` | 2026-10-04 | 0/5 | 0.0122 | 0.0015 | 6 | 5 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.196 | 0.125 |
| `23d383d` | 2026-10-04 | 0/5 | 0.0124 | 0.0015 | 6 | 5 | 1 | 0.003 | 0.0005 | 0.001 | 0 | 0.196 | 0.125 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0.0124 | 0.0015 | 6 | 5 | 1 | 0.003 | 0.0005 | 0.001 | 0 | 0.196 | 0.125 |
| `78208b6` | 2026-10-05 | 0/5 | 0.0096 | 0.0016 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.177 | 0.122 |
| `124ae67` | 2026-10-05 | 0/5 | 0.0093 | 0.0016 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.177 | 0.122 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.0097 | 0.0015 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.212 | 0.156 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.0099 | 0.0015 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.211 | 0.156 |
| `c199a04` | 2026-10-05 | 0/2 | 0.01 | 0.0016 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.211 | 0.155 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.01 | 0.0016 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.211 | 0.156 |
| `09db5d1` | 2026-10-06 | 0/5 | 0.0101 | 0.0015 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.213 | 0.156 |
| `528b490` | 2026-10-06 | 0/2 | 0.0107 | 0.0016 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.213 | 0.156 |
| `45106e9` | 2026-10-09 | 0/5 | 0.01 | 0.0016 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.213 | 0.156 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0102 | 0.0016 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.214 | 0.156 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0.0101 | 0.0016 | 4 | 3 | 1 | 0.003 | 0.0008 | 0.001 | 0 | 0.213 | 0.156 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.0102 | 0.0016 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.213 | 0.156 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.0102 | 0.0015 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.213 | 0.156 |
| `94b675a` | 2026-10-09 | 0/5 | 0.01 | 0.0015 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.213 | 0.156 |
| `2865189` | 2026-10-20 | 0/5 | 0.0099 | 0.0016 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.213 | 0.156 |
| `0036d3b` | 2026-10-30 | 0/5 | 0.0101 | 0.0016 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.214 | 0.156 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0098 | 0.0015 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.213 | 0.156 |
| `da01bef` | 2026-11-02 | 0/5 | 0.0101 | 0.0015 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.214 | 0.156 |
| `29a9106` | 2026-11-02 | 0/5 | 0.0098 | 0.0016 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.212 | 0.155 |
| `48375c8` | 2026-11-02 | 0/5 | 0.0101 | 0.0015 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.212 | 0.155 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0104 | 0.0016 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.212 | 0.155 |
| `b706282` | 2026-11-02 | 0/5 | 0.01 | 0.0015 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.212 | 0.155 |
| `e61af05` | 2026-11-03 | 0/5 | 0.0104 | 0.0015 | 4 | 3 | 1 | 0.003 | 0.0008 | 0.001 | 0 | 0.215 | 0.156 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0362 | 0.0019 | 13 | 10 | 3 | 0.006 | 0.0005 | 0.001 | 0 | 0.548 | 0.287 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0359 | 0.0018 | 13 | 10 | 3 | 0.005 | 0.0004 | 0.001 | 0 | 0.55 | 0.288 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0384 | 0.0019 | 13 | 10 | 3 | 0.006 | 0.0005 | 0.001 | 0 | 2.38 | 2.12 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0387 | 0.0019 | 13 | 10 | 3 | 0.006 | 0.0005 | 0.001 | 0 | 2.38 | 2.12 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.039 | 0.002 | 13 | 10 | 3 | 0.006 | 0.0005 | 0.001 | 0 | 2.38 | 2.12 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0378 | 0.0019 | 13 | 10 | 3 | 0.005 | 0.0004 | 0.001 | 0 | 2.39 | 2.12 |
| `725d165` | 2026-11-10 | 3/3 | 0.0378 | 0.0019 | 13 | 10 | 3 | 0.005 | 0.0004 | 0.001 | 0 | 2.39 | 2.12 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0372 | 0.0019 | 13 | 10 | 3 | 0.006 | 0.0005 | 0.001 | 0 | 0.553 | 0.288 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0369 | 0.002 | 13 | 10 | 3 | 0.004 | 0.0003 | 0.001 | 0 | 0.553 | 0.289 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0369 | 0.0019 | 13 | 10 | 3 | 0.004 | 0.0003 | 0.001 | 0 | 0.553 | 0.288 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0369 | 0.0019 | 13 | 10 | 3 | 0.006 | 0.0005 | 0.001 | 0 | 0.554 | 0.289 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0369 | 0.0019 | 13 | 10 | 3 | 0.006 | 0.0005 | 0.001 | 0 | 0.553 | 0.288 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0369 | 0.0019 | 13 | 10 | 3 | 0.006 | 0.0005 | 0.001 | 0 | 0.553 | 0.288 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0372 | 0.0019 | 13 | 10 | 3 | 0.006 | 0.0005 | 0.001 | 0 | 0.553 | 0.288 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0372 | 0.0019 | 13 | 10 | 3 | 0.005 | 0.0004 | 0.001 | 0 | 0.553 | 0.288 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0373 | 0.002 | 13 | 10 | 3 | 0.006 | 0.0005 | 0.001 | 0 | 0.552 | 0.287 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0371 | 0.002 | 13 | 10 | 3 | 0.004 | 0.0003 | 0.001 | 0 | 0.552 | 0.288 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0374 | 0.002 | 13 | 10 | 3 | 0.004 | 0.0003 | 0.001 | 0 | 0.552 | 0.287 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0374 | 0.002 | 13 | 10 | 3 | 0.004 | 0.0003 | 0.001 | 0 | 0.552 | 0.288 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0383 | 0.0019 | 13 | 10 | 3 | 0.006 | 0.0005 | 0.001 | 0 | 0.567 | 0.289 |
| `de79529` | 2026-12-20 | 3/3 | 0.0383 | 0.0019 | 13 | 10 | 3 | 0.006 | 0.0005 | 0.001 | 0 | 0.566 | 0.289 |

### `test_ac4_002_registro_de_cambios_en_la_jornada`

| Campo | Valor |
| --- | --- |
| Salud | 0/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | - |
| Repeticiones PASSED (última ejecución) | 0/2 |
| Caso de prueba | [AC4-002] |
| Archivo de implementación | src/configuracion/tests/test_panel_de_administrador.py |
| Criterio de aceptación | AC4: Registro de quién y cuándo cambió cada parámetro |
| Descripción del criterio | El sistema debe registrar quién cambió cada parámetro y cuándo. |
| Descripción del caso de prueba | Registro de cambios en la jornada de bloques (verificar que agregar, cambiar o quitar un bloque también registra quién lo hizo y cuándo) |
| Nota | El AC1 cuenta los bloques entre los parámetros del panel, así que el AC4 también les aplica. Los bloqueos y levantamientos de la sala se registran aparte (US-17 AC6). Quien implemente el registro acota el oráculo a su contenedor: hoy busca en todas las tablas de la página, incluidas las del calendario. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.142 | - | - | - | - | - | - | 0 |
| Verificación | 0.0003 | - | - | - | - | - | - | 0 |
| Consultas DB | 30 | - | - | - | - | - | - | 0 |
| Lectura | 29 | - | - | - | - | - | - | 0 |
| Escritura | 1 | - | - | - | - | - | - | 0 |
| T. DB total | 0.017 | - | - | - | - | - | - | 0 |
| T. DB prom. | 0.0006 | - | - | - | - | - | - | 0 |
| Consulta lenta | 0.001 | - | - | - | - | - | - | 0 |
| Duplicadas (abs.) | 4 | - | - | - | ≤2 | Absoluta | 4 | 75 |
| Mem. peak | 1.41 | - | - | - | - | - | - | 0 |
| Mem. final | 0.612 | - | - | - | - | - | - | 0 |

```text
AssertionError: La pestaña Bloques no registra el bloque agregado ni quién lo agregó
```

#### Observaciones QA

| Prioridad | Comentario |
| --- | --- |
| Media | Defecto real en `main` (`d9c19fc`): agregar, cambiar o quitar un bloque de la jornada no deja registro de quién lo hizo ni cuándo; al agregar un bloque no se escribe en ninguna tabla de registro.<br>Causa: los cambios solo escriben en `agenda_bloque`; `Bloque` no tiene autor ni fecha de cambio y no existe una bitácora de la jornada. El registro de bloqueos de US-17 AC6 no la cubre.<br>Corrección: registrar cada alta, cambio y baja de un bloque con el autor y la fecha, como el registro de cambios de los parámetros, y mostrarlo en la pestaña Bloques.<br>Impacto: no hay trazabilidad de los cambios de la jornada. Si el equipo decide que el registro de AC4 no cubre los bloques (ADR-04-01), el caso se retira o pasa a otra historia. |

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
| `dc057b4` | 2026-10-04 | 0/5 | 0.0129 | 0.0003 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 0 | 0.201 | 0.119 |
| `23d383d` | 2026-10-04 | 0/5 | 0.0131 | 0.0003 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 0 | 0.201 | 0.118 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0.0129 | 0.0003 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 0 | 0.201 | 0.119 |
| `78208b6` | 2026-10-05 | 0/5 | 0.0101 | 0.0003 | 4 | 4 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.19 | 0.116 |
| `124ae67` | 2026-10-05 | 0/5 | 0.0099 | 0.0003 | 4 | 4 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.19 | 0.116 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.0104 | 0.0003 | 4 | 4 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.225 | 0.149 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.0102 | 0.0003 | 4 | 4 | 0 | 0.002 | 0.0005 | 0.001 | 0 | 0.224 | 0.149 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0104 | 0.0003 | 4 | 4 | 0 | 0.004 | 0.001 | 0.001 | 0 | 0.224 | 0.149 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0103 | 0.0003 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.224 | 0.149 |
| `09db5d1` | 2026-10-06 | 0/5 | 0.0105 | 0.0003 | 4 | 4 | 0 | 0.002 | 0.0005 | 0.001 | 0 | 0.227 | 0.15 |
| `528b490` | 2026-10-06 | 0/2 | 0.0113 | 0.0003 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.227 | 0.149 |
| `45106e9` | 2026-10-09 | 0/5 | 0.0105 | 0.0003 | 4 | 4 | 0 | 0.002 | 0.0005 | 0.001 | 0 | 0.227 | 0.15 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0105 | 0.0003 | 4 | 4 | 0 | 0.002 | 0.0005 | 0.001 | 0 | 0.227 | 0.149 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0.0107 | 0.0003 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.227 | 0.149 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.0106 | 0.0003 | 4 | 4 | 0 | 0.002 | 0.0005 | 0.001 | 0 | 0.227 | 0.15 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.0108 | 0.0003 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.227 | 0.149 |
| `94b675a` | 2026-10-09 | 0/5 | 0.0103 | 0.0003 | 4 | 4 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.227 | 0.149 |
| `2865189` | 2026-10-20 | 0/5 | 0.0106 | 0.0003 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.226 | 0.149 |
| `0036d3b` | 2026-10-30 | 0/5 | 0.0106 | 0.0003 | 4 | 4 | 0 | 0.002 | 0.0005 | 0.001 | 0 | 0.227 | 0.149 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0106 | 0.0003 | 4 | 4 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.227 | 0.149 |
| `da01bef` | 2026-11-02 | 0/5 | 0.0103 | 0.0003 | 4 | 4 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.227 | 0.149 |
| `29a9106` | 2026-11-02 | 0/5 | 0.0107 | 0.0003 | 4 | 4 | 0 | 0.002 | 0.0005 | 0.001 | 0 | 0.227 | 0.15 |
| `48375c8` | 2026-11-02 | 0/5 | 0.0105 | 0.0003 | 4 | 4 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.227 | 0.15 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0106 | 0.0003 | 4 | 4 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.227 | 0.149 |
| `b706282` | 2026-11-02 | 0/5 | 0.0106 | 0.0003 | 4 | 4 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.227 | 0.149 |
| `e61af05` | 2026-11-03 | 0/5 | 0.0107 | 0.0003 | 4 | 4 | 0 | 0.001 | 0.0003 | 0.001 | 0 | 0.229 | 0.15 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0.124 | 0.0003 | 22 | 21 | 1 | 0.011 | 0.0005 | 0.001 | 2 | 1.08 | 0.566 |
| `be6edc7` | 2026-11-09 | 0/5 | 0.124 | 0.0003 | 22 | 21 | 1 | 0.009 | 0.0004 | 0.001 | 2 | 1.09 | 0.569 |
| `561bba1` | 2026-11-09 | 0/5 | 0.128 | 0.0003 | 22 | 21 | 1 | 0.01 | 0.0005 | 0.001 | 2 | 2.92 | 2.4 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0.127 | 0.0003 | 22 | 21 | 1 | 0.011 | 0.0005 | 0.001 | 2 | 2.92 | 2.4 |
| `72ac1e6` | 2026-11-10 | 0/5 | 0.129 | 0.0003 | 22 | 21 | 1 | 0.009 | 0.0004 | 0.001 | 2 | 2.92 | 2.4 |
| `0190b2b` | 2026-11-10 | 0/5 | 0.128 | 0.0003 | 22 | 21 | 1 | 0.011 | 0.0005 | 0.001 | 2 | 2.93 | 2.41 |
| `725d165` | 2026-11-10 | 0/2 | 0.128 | 0.0003 | 22 | 21 | 1 | 0.014 | 0.0006 | 0.001 | 2 | 2.93 | 2.41 |
| `9d2b77c` | 2026-11-10 | 0/5 | 0.115 | 0.0003 | 22 | 21 | 1 | 0.011 | 0.0005 | 0.001 | 2 | 1.09 | 0.575 |
| `fe9d8f1` | 2026-11-23 | 0/5 | 0.116 | 0.0003 | 22 | 21 | 1 | 0.012 | 0.0005 | 0.001 | 2 | 1.09 | 0.574 |
| `50acfac` | 2026-11-23 | 0/2 | 0.115 | 0.0003 | 22 | 21 | 1 | 0.011 | 0.0005 | 0.001 | 2 | 1.1 | 0.576 |
| `63c714a` | 2026-12-10 | 0/5 | 0.117 | 0.0003 | 22 | 21 | 1 | 0.008 | 0.0004 | 0.001 | 2 | 1.09 | 0.574 |
| `e6f50ac` | 2026-12-10 | 0/5 | 0.117 | 0.0003 | 22 | 21 | 1 | 0.01 | 0.0005 | 0.001 | 2 | 1.09 | 0.575 |
| `287be7d` | 2026-12-10 | 0/5 | 0.118 | 0.0003 | 22 | 21 | 1 | 0.007 | 0.0003 | 0.001 | 2 | 1.09 | 0.574 |
| `69c938b` | 2026-12-15 | 0/5 | 0.118 | 0.0003 | 22 | 21 | 1 | 0.008 | 0.0004 | 0.001 | 2 | 1.09 | 0.575 |
| `eed76db` | 2026-12-15 | 0/2 | 0.119 | 0.0003 | 22 | 21 | 1 | 0.011 | 0.0005 | 0.001 | 2 | 1.1 | 0.576 |
| `7770bef` | 2026-12-15 | 0/5 | 0.137 | 0.0003 | 30 | 29 | 1 | 0.019 | 0.0006 | 0.001 | 4 | 1.41 | 0.613 |
| `d9c19fc` | 2026-12-15 | 0/5 | 0.137 | 0.0003 | 30 | 29 | 1 | 0.017 | 0.0006 | 0.001 | 4 | 1.41 | 0.611 |
| `0ee34aa` | 2026-12-20 | 0/5 | 0.138 | 0.0003 | 30 | 29 | 1 | 0.017 | 0.0006 | 0.001 | 4 | 1.41 | 0.61 |
| `5f55e1f` | 2026-12-20 | 0/5 | 0.139 | 0.0003 | 30 | 29 | 1 | 0.018 | 0.0006 | 0.001 | 4 | 1.41 | 0.611 |
| `758fc2d` | 2026-12-20 | 0/5 | 0.137 | 0.0003 | 30 | 29 | 1 | 0.019 | 0.0006 | 0.001 | 4 | 1.41 | 0.61 |
| `de79529` | 2026-12-20 | 0/2 | 0.142 | 0.0003 | 30 | 29 | 1 | 0.017 | 0.0006 | 0.001 | 4 | 1.41 | 0.612 |

### `test_ac4_003_varios_parametros_en_un_guardado`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 2aa7fc9 (2026-11-09 10:21:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC4-003] |
| Archivo de implementación | src/configuracion/tests/test_panel_de_administrador.py |
| Criterio de aceptación | AC4: Registro de quién y cuándo cambió cada parámetro |
| Descripción del criterio | El sistema debe registrar quién cambió cada parámetro y cuándo. |
| Descripción del caso de prueba | Varios parámetros en un mismo guardado (comprobar que cada parámetro cambiado genera su propio registro, también el texto de los términos) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0404 | 0.0351 | 0.039 | 0.0386 | 0.039 | Mediana | 0.0404 | 100 |
| Verificación | 0.0038 | 0.0036 | 0.0037 | 0.00372 | 0.0037 | Mediana | 0.0038 | 100 |
| Consultas DB | 13 | 13 | 13 | 13 | 13 | Mediana | 13 | 100 |
| Lectura | 10 | 10 | 10 | 10 | 10 | Mediana | 10 | 100 |
| Escritura | 3 | 3 | 3 | 3 | 3 | Mediana | 3 | 100 |
| T. DB total | 0.005 | 0.005 | 0.006 | 0.00581 | 0.006 | Mediana | 0.007 | 100 |
| T. DB prom. | 0.0004 | 0.0004 | 0.0005 | 0.000462 | 0.0005 | Mediana | 0.0005 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.57 | 0.553 | 0.557 | 0.994 | 0.557 | Mediana | 2.39 | 96 |
| Mem. final | 0.462 | 0.451 | 0.454 | 0.891 | 0.454 | Mediana | 2.29 | 100 |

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
| `dc057b4` | 2026-10-04 | 0/5 | 0.0122 | 0.0016 | 6 | 5 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.196 | 0.155 |
| `23d383d` | 2026-10-04 | 0/5 | 0.0125 | 0.0016 | 6 | 5 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.195 | 0.155 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0.0127 | 0.0016 | 6 | 5 | 1 | 0.003 | 0.0005 | 0.001 | 0 | 0.196 | 0.155 |
| `78208b6` | 2026-10-05 | 0/5 | 0.0096 | 0.0012 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.177 | 0.146 |
| `124ae67` | 2026-10-05 | 0/5 | 0.0096 | 0.0012 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.177 | 0.147 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.0096 | 0.0012 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.211 | 0.181 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.0099 | 0.0012 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.21 | 0.181 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0099 | 0.0013 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.21 | 0.18 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0097 | 0.0013 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.21 | 0.18 |
| `09db5d1` | 2026-10-06 | 0/5 | 0.01 | 0.0014 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.213 | 0.183 |
| `528b490` | 2026-10-06 | 0/2 | 0.0113 | 0.0015 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.213 | 0.183 |
| `45106e9` | 2026-10-09 | 0/5 | 0.0101 | 0.0013 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.213 | 0.183 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0105 | 0.0013 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.213 | 0.183 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0.0101 | 0.0013 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.213 | 0.183 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.0101 | 0.0014 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.213 | 0.183 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.0101 | 0.0013 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.213 | 0.183 |
| `94b675a` | 2026-10-09 | 0/5 | 0.0101 | 0.0013 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.213 | 0.183 |
| `2865189` | 2026-10-20 | 0/5 | 0.01 | 0.0013 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.213 | 0.183 |
| `0036d3b` | 2026-10-30 | 0/5 | 0.01 | 0.0013 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.213 | 0.183 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0102 | 0.0013 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.213 | 0.183 |
| `da01bef` | 2026-11-02 | 0/5 | 0.0099 | 0.0013 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.213 | 0.183 |
| `29a9106` | 2026-11-02 | 0/5 | 0.0102 | 0.0013 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.212 | 0.182 |
| `48375c8` | 2026-11-02 | 0/5 | 0.01 | 0.0013 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.212 | 0.182 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0104 | 0.0013 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.212 | 0.182 |
| `b706282` | 2026-11-02 | 0/5 | 0.0101 | 0.0013 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.212 | 0.182 |
| `e61af05` | 2026-11-03 | 0/5 | 0.0102 | 0.0014 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.214 | 0.184 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0351 | 0.0036 | 13 | 10 | 3 | 0.006 | 0.0005 | 0.001 | 0 | 0.553 | 0.452 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0355 | 0.0036 | 13 | 10 | 3 | 0.006 | 0.0005 | 0.001 | 0 | 0.554 | 0.452 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0382 | 0.0036 | 13 | 10 | 3 | 0.007 | 0.0005 | 0.001 | 0 | 2.39 | 2.29 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0374 | 0.0036 | 13 | 10 | 3 | 0.005 | 0.0004 | 0.001 | 0 | 2.39 | 2.29 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0384 | 0.0037 | 13 | 10 | 3 | 0.007 | 0.0005 | 0.001 | 0 | 2.39 | 2.29 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0381 | 0.0038 | 13 | 10 | 3 | 0.006 | 0.0005 | 0.001 | 0 | 2.39 | 2.29 |
| `725d165` | 2026-11-10 | 3/3 | 0.0377 | 0.0038 | 13 | 10 | 3 | 0.006 | 0.0005 | 0.001 | 0 | 2.39 | 2.29 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0389 | 0.0037 | 13 | 10 | 3 | 0.005 | 0.0004 | 0.001 | 0 | 0.557 | 0.454 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0391 | 0.0038 | 13 | 10 | 3 | 0.006 | 0.0005 | 0.001 | 0 | 0.556 | 0.453 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0391 | 0.0037 | 13 | 10 | 3 | 0.006 | 0.0005 | 0.001 | 0 | 0.557 | 0.454 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0395 | 0.0037 | 13 | 10 | 3 | 0.005 | 0.0004 | 0.001 | 0 | 0.558 | 0.454 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0395 | 0.0037 | 13 | 10 | 3 | 0.005 | 0.0004 | 0.001 | 0 | 0.557 | 0.454 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0395 | 0.0037 | 13 | 10 | 3 | 0.005 | 0.0004 | 0.001 | 0 | 0.557 | 0.453 |
| `69c938b` | 2026-12-15 | 5/5 | 0.039 | 0.0038 | 13 | 10 | 3 | 0.005 | 0.0004 | 0.001 | 0 | 0.558 | 0.454 |
| `eed76db` | 2026-12-15 | 3/3 | 0.039 | 0.0038 | 13 | 10 | 3 | 0.005 | 0.0004 | 0.001 | 0 | 0.557 | 0.454 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0397 | 0.0038 | 13 | 10 | 3 | 0.007 | 0.0005 | 0.001 | 0 | 0.554 | 0.451 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.039 | 0.0038 | 13 | 10 | 3 | 0.006 | 0.0005 | 0.001 | 0 | 0.556 | 0.453 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.039 | 0.0037 | 13 | 10 | 3 | 0.006 | 0.0005 | 0.001 | 0 | 0.556 | 0.453 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.039 | 0.0037 | 13 | 10 | 3 | 0.006 | 0.0005 | 0.001 | 0 | 0.557 | 0.454 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0404 | 0.0038 | 13 | 10 | 3 | 0.007 | 0.0005 | 0.001 | 0 | 0.571 | 0.463 |
| `de79529` | 2026-12-20 | 3/3 | 0.0404 | 0.0038 | 13 | 10 | 3 | 0.005 | 0.0004 | 0.001 | 0 | 0.57 | 0.462 |

### `test_ac4_004_guardado_invalido_o_sin_cambios`

| Campo | Valor |
| --- | --- |
| Salud | 99/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 2aa7fc9 (2026-11-09 10:21:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC4-004] |
| Archivo de implementación | src/configuracion/tests/test_panel_de_administrador.py |
| Criterio de aceptación | AC4: Registro de quién y cuándo cambió cada parámetro |
| Descripción del criterio | El sistema debe registrar quién cambió cada parámetro y cuándo. |
| Descripción del caso de prueba | Guardado inválido o sin cambios (asegurar que un guardado rechazado o que no modifica valores no agrega registros) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0493 | 0.046 | 0.0478 | 0.0477 | 0.0478 | Mediana | 0.0493 | 100 |
| Verificación | 0.0059 | 0.0054 | 0.0057 | 0.00569 | 0.0057 | Mediana | 0.0059 | 100 |
| Consultas DB | 18 | 18 | 18 | 18 | 18 | Mediana | 18 | 100 |
| Lectura | 16 | 16 | 16 | 16 | 16 | Mediana | 16 | 100 |
| Escritura | 2 | 2 | 2 | 2 | 2 | Mediana | 2 | 100 |
| T. DB total | 0.007 | 0.006 | 0.007 | 0.00786 | 0.007 | Mediana | 0.012 | 100 |
| T. DB prom. | 0.0004 | 0.0003 | 0.0004 | 0.000433 | 0.0004 | Mediana | 0.0007 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.819 | 0.804 | 0.807 | 1.24 | 0.807 | Mediana | 2.64 | 98 |
| Mem. final | 0.626 | 0.607 | 0.61 | 1.05 | 0.61 | Mediana | 2.44 | 95 |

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
| `dc057b4` | 2026-10-04 | 0/5 | 0.0193 | 0.0016 | 11 | 10 | 1 | 0.004 | 0.0004 | 0.001 | 0 | 0.257 | 0.193 |
| `23d383d` | 2026-10-04 | 0/5 | 0.0194 | 0.0016 | 11 | 10 | 1 | 0.005 | 0.0005 | 0.001 | 0 | 0.256 | 0.193 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0.0196 | 0.0016 | 11 | 10 | 1 | 0.005 | 0.0005 | 0.001 | 0 | 0.257 | 0.193 |
| `78208b6` | 2026-10-05 | 0/5 | 0.0136 | 0.0012 | 7 | 6 | 1 | 0.001 | 0.0001 | 0.001 | 0 | 0.225 | 0.177 |
| `124ae67` | 2026-10-05 | 0/5 | 0.0146 | 0.0012 | 7 | 6 | 1 | 0.003 | 0.0004 | 0.001 | 0 | 0.225 | 0.177 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.0144 | 0.0012 | 7 | 6 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.26 | 0.211 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.014 | 0.0013 | 7 | 6 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.26 | 0.212 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0146 | 0.0013 | 7 | 6 | 1 | 0.005 | 0.0007 | 0.001 | 0 | 0.259 | 0.211 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0146 | 0.0013 | 7 | 6 | 1 | 0.003 | 0.0004 | 0.001 | 0 | 0.26 | 0.212 |
| `09db5d1` | 2026-10-06 | 0/5 | 0.0149 | 0.0013 | 7 | 6 | 1 | 0.003 | 0.0004 | 0.001 | 0 | 0.263 | 0.216 |
| `528b490` | 2026-10-06 | 0/2 | 0.0158 | 0.0014 | 7 | 6 | 1 | 0.005 | 0.0007 | 0.001 | 0 | 0.263 | 0.216 |
| `45106e9` | 2026-10-09 | 0/5 | 0.0149 | 0.0013 | 7 | 6 | 1 | 0.004 | 0.0006 | 0.001 | 0 | 0.264 | 0.216 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0151 | 0.0013 | 7 | 6 | 1 | 0.005 | 0.0007 | 0.001 | 0 | 0.264 | 0.216 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0.0153 | 0.0015 | 7 | 6 | 1 | 0.004 | 0.0006 | 0.001 | 0 | 0.264 | 0.217 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.0149 | 0.0015 | 7 | 6 | 1 | 0.003 | 0.0004 | 0.001 | 0 | 0.264 | 0.217 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.0151 | 0.0013 | 7 | 6 | 1 | 0.005 | 0.0007 | 0.001 | 0 | 0.264 | 0.217 |
| `94b675a` | 2026-10-09 | 0/5 | 0.0145 | 0.0013 | 7 | 6 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.264 | 0.217 |
| `2865189` | 2026-10-20 | 0/5 | 0.015 | 0.0013 | 7 | 6 | 1 | 0.004 | 0.0006 | 0.001 | 0 | 0.263 | 0.216 |
| `0036d3b` | 2026-10-30 | 0/5 | 0.0149 | 0.0013 | 7 | 6 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.264 | 0.216 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0147 | 0.0013 | 7 | 6 | 1 | 0.003 | 0.0004 | 0.001 | 0 | 0.264 | 0.216 |
| `da01bef` | 2026-11-02 | 0/5 | 0.0148 | 0.0013 | 7 | 6 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.264 | 0.216 |
| `29a9106` | 2026-11-02 | 0/5 | 0.0147 | 0.0013 | 7 | 6 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.262 | 0.215 |
| `48375c8` | 2026-11-02 | 0/5 | 0.0147 | 0.0013 | 7 | 6 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.262 | 0.215 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0152 | 0.0013 | 7 | 6 | 1 | 0.003 | 0.0004 | 0.001 | 0 | 0.263 | 0.215 |
| `b706282` | 2026-11-02 | 0/5 | 0.015 | 0.0013 | 7 | 6 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.263 | 0.215 |
| `e61af05` | 2026-11-03 | 0/5 | 0.0151 | 0.0014 | 7 | 6 | 1 | 0.003 | 0.0004 | 0.001 | 0 | 0.266 | 0.217 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0461 | 0.0054 | 18 | 16 | 2 | 0.009 | 0.0005 | 0.001 | 0 | 0.804 | 0.607 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.046 | 0.0055 | 18 | 16 | 2 | 0.007 | 0.0004 | 0.001 | 0 | 0.804 | 0.608 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0488 | 0.0055 | 18 | 16 | 2 | 0.008 | 0.0004 | 0.001 | 0 | 2.64 | 2.44 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.048 | 0.0056 | 18 | 16 | 2 | 0.008 | 0.0004 | 0.001 | 0 | 2.64 | 2.44 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0491 | 0.0056 | 18 | 16 | 2 | 0.012 | 0.0007 | 0.001 | 0 | 2.64 | 2.44 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0486 | 0.0058 | 18 | 16 | 2 | 0.01 | 0.0006 | 0.001 | 0 | 2.64 | 2.44 |
| `725d165` | 2026-11-10 | 3/3 | 0.0486 | 0.0057 | 18 | 16 | 2 | 0.009 | 0.0005 | 0.001 | 0 | 2.64 | 2.44 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0469 | 0.0056 | 18 | 16 | 2 | 0.008 | 0.0004 | 0.001 | 0 | 0.808 | 0.611 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0466 | 0.0057 | 18 | 16 | 2 | 0.009 | 0.0005 | 0.001 | 0 | 0.806 | 0.609 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0465 | 0.0057 | 18 | 16 | 2 | 0.007 | 0.0004 | 0.001 | 0 | 0.806 | 0.61 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0474 | 0.0057 | 18 | 16 | 2 | 0.006 | 0.0003 | 0.001 | 0 | 0.807 | 0.611 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0474 | 0.0057 | 18 | 16 | 2 | 0.006 | 0.0003 | 0.001 | 0 | 0.807 | 0.611 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0474 | 0.0057 | 18 | 16 | 2 | 0.006 | 0.0003 | 0.001 | 0 | 0.805 | 0.609 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0478 | 0.0057 | 18 | 16 | 2 | 0.007 | 0.0004 | 0.001 | 0 | 0.806 | 0.61 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0478 | 0.0057 | 18 | 16 | 2 | 0.007 | 0.0004 | 0.001 | 0 | 0.806 | 0.609 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0483 | 0.0058 | 18 | 16 | 2 | 0.008 | 0.0004 | 0.001 | 0 | 0.805 | 0.609 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0478 | 0.0058 | 18 | 16 | 2 | 0.01 | 0.0006 | 0.001 | 0 | 0.806 | 0.609 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0475 | 0.0057 | 18 | 16 | 2 | 0.007 | 0.0004 | 0.001 | 0 | 0.807 | 0.61 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0475 | 0.0057 | 18 | 16 | 2 | 0.007 | 0.0004 | 0.001 | 0 | 0.806 | 0.609 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0493 | 0.0059 | 18 | 16 | 2 | 0.007 | 0.0004 | 0.001 | 0 | 0.82 | 0.628 |
| `de79529` | 2026-12-20 | 3/3 | 0.0493 | 0.0059 | 18 | 16 | 2 | 0.007 | 0.0004 | 0.001 | 0 | 0.819 | 0.626 |

### `test_ac4_005_inmutabilidad_del_registro`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | dc057b4 (2026-10-04 18:47:15) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC4-005] |
| Archivo de implementación | src/configuracion/tests/test_panel_de_administrador.py |
| Criterio de aceptación | AC4: Registro de quién y cuándo cambió cada parámetro |
| Descripción del criterio | El sistema debe registrar quién cambió cada parámetro y cuándo. |
| Descripción del caso de prueba | Inmutabilidad del registro (impedir que los registros de cambios se editen o se borren, incluso desde la administración de Django) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0188 | 0.018 | 0.0184 | 0.0187 | 0.0184 | Mediana | 0.0211 | 100 |
| Verificación | 0.0011 | 0.0009 | 0.001 | 0.000991 | 0.001 | Mediana | 0.0011 | 100 |
| Consultas DB | 9 | 9 | 9 | 9 | 9 | Mediana | 9 | 100 |
| Lectura | 9 | 9 | 9 | 9 | 9 | Mediana | 9 | 100 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.001 | 0.001 | 0.002 | 0.00181 | 0.002 | Mediana | 0.003 | 100 |
| T. DB prom. | 0.0001 | 0.0001 | 0.0002 | 0.000181 | 0.0002 | Mediana | 0.0003 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.632 | 0.627 | 0.631 | 0.747 | 0.631 | Mediana | 2.47 | 100 |
| Mem. final | 0.582 | 0.576 | 0.58 | 0.697 | 0.58 | Mediana | 2.41 | 100 |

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
| `dc057b4` | 2026-10-04 | 5/5 | 0.0186 | 0.001 | 9 | 9 | 0 | 0.002 | 0.0002 | 0.001 | 0 | 0.627 | 0.576 |
| `23d383d` | 2026-10-04 | 5/5 | 0.0183 | 0.001 | 9 | 9 | 0 | 0.002 | 0.0002 | 0.001 | 0 | 0.627 | 0.577 |
| `b7b9a84` | 2026-10-04 | 5/5 | 0.0185 | 0.001 | 9 | 9 | 0 | 0.002 | 0.0002 | 0.001 | 0 | 0.627 | 0.577 |
| `78208b6` | 2026-10-05 | 5/5 | 0.0181 | 0.0009 | 9 | 9 | 0 | 0.001 | 0.0001 | 0.001 | 0 | 0.627 | 0.577 |
| `124ae67` | 2026-10-05 | 5/5 | 0.018 | 0.0009 | 9 | 9 | 0 | 0.002 | 0.0002 | 0.001 | 0 | 0.627 | 0.577 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0183 | 0.0009 | 9 | 9 | 0 | 0.002 | 0.0002 | 0.001 | 0 | 0.628 | 0.578 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0184 | 0.0009 | 9 | 9 | 0 | 0.002 | 0.0002 | 0.001 | 0 | 0.628 | 0.577 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0184 | 0.0009 | 9 | 9 | 0 | 0.002 | 0.0002 | 0.001 | 0 | 0.628 | 0.578 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0184 | 0.0009 | 9 | 9 | 0 | 0.002 | 0.0002 | 0.001 | 0 | 0.628 | 0.578 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0183 | 0.001 | 9 | 9 | 0 | 0.002 | 0.0002 | 0.001 | 0 | 0.631 | 0.581 |
| `528b490` | 2026-10-06 | 3/3 | 0.0183 | 0.001 | 9 | 9 | 0 | 0.002 | 0.0002 | 0.001 | 0 | 0.632 | 0.581 |
| `45106e9` | 2026-10-09 | 3/3 | 0.0183 | 0.001 | 9 | 9 | 0 | 0.002 | 0.0002 | 0.001 | 0 | 0.632 | 0.581 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0183 | 0.001 | 9 | 9 | 0 | 0.002 | 0.0002 | 0.001 | 0 | 0.631 | 0.581 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0183 | 0.001 | 9 | 9 | 0 | 0.002 | 0.0002 | 0.001 | 0 | 0.631 | 0.581 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.018 | 0.001 | 9 | 9 | 0 | 0.002 | 0.0002 | 0.001 | 0 | 0.632 | 0.581 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.018 | 0.001 | 9 | 9 | 0 | 0.002 | 0.0002 | 0.001 | 0 | 0.631 | 0.58 |
| `94b675a` | 2026-10-09 | 5/5 | 0.018 | 0.001 | 9 | 9 | 0 | 0.001 | 0.0001 | 0.001 | 0 | 0.631 | 0.58 |
| `2865189` | 2026-10-20 | 5/5 | 0.018 | 0.001 | 9 | 9 | 0 | 0.001 | 0.0001 | 0.001 | 0 | 0.629 | 0.579 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0185 | 0.001 | 9 | 9 | 0 | 0.002 | 0.0002 | 0.001 | 0 | 0.628 | 0.578 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0182 | 0.001 | 9 | 9 | 0 | 0.002 | 0.0002 | 0.001 | 0 | 0.629 | 0.579 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0186 | 0.001 | 9 | 9 | 0 | 0.001 | 0.0001 | 0.001 | 0 | 0.629 | 0.579 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0182 | 0.001 | 9 | 9 | 0 | 0.001 | 0.0001 | 0.001 | 0 | 0.628 | 0.578 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0182 | 0.001 | 9 | 9 | 0 | 0.001 | 0.0001 | 0.001 | 0 | 0.628 | 0.577 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0182 | 0.001 | 9 | 9 | 0 | 0.001 | 0.0001 | 0.001 | 0 | 0.628 | 0.578 |
| `b706282` | 2026-11-02 | 5/5 | 0.0186 | 0.001 | 9 | 9 | 0 | 0.003 | 0.0003 | 0.001 | 0 | 0.628 | 0.577 |
| `e61af05` | 2026-11-03 | 3/3 | 0.0183 | 0.001 | 9 | 9 | 0 | 0.002 | 0.0002 | 0.001 | 0 | 0.628 | 0.577 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0187 | 0.001 | 9 | 9 | 0 | 0.003 | 0.0003 | 0.001 | 0 | 0.629 | 0.578 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0187 | 0.001 | 9 | 9 | 0 | 0.002 | 0.0002 | 0.001 | 0 | 0.629 | 0.579 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0182 | 0.001 | 9 | 9 | 0 | 0.002 | 0.0002 | 0.001 | 0 | 0.63 | 0.579 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0181 | 0.001 | 9 | 9 | 0 | 0.001 | 0.0001 | 0.001 | 0 | 0.63 | 0.579 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0211 | 0.001 | 9 | 9 | 0 | 0.002 | 0.0002 | 0.001 | 0 | 2.46 | 2.41 |
| `0190b2b` | 2026-11-10 | 3/3 | 0.021 | 0.001 | 9 | 9 | 0 | 0.001 | 0.0001 | 0.001 | 0 | 2.46 | 2.41 |
| `725d165` | 2026-11-10 | 3/3 | 0.02 | 0.001 | 9 | 9 | 0 | 0.001 | 0.0001 | 0.001 | 0 | 2.47 | 2.41 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0188 | 0.001 | 9 | 9 | 0 | 0.002 | 0.0002 | 0.001 | 0 | 0.632 | 0.582 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0192 | 0.001 | 9 | 9 | 0 | 0.003 | 0.0003 | 0.001 | 0 | 0.632 | 0.582 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0192 | 0.001 | 9 | 9 | 0 | 0.002 | 0.0002 | 0.001 | 0 | 0.632 | 0.582 |
| `63c714a` | 2026-12-10 | 5/5 | 0.019 | 0.001 | 9 | 9 | 0 | 0.002 | 0.0002 | 0.001 | 0 | 0.633 | 0.583 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.019 | 0.001 | 9 | 9 | 0 | 0.002 | 0.0002 | 0.001 | 0 | 0.632 | 0.582 |
| `287be7d` | 2026-12-10 | 3/3 | 0.019 | 0.001 | 9 | 9 | 0 | 0.002 | 0.0002 | 0.001 | 0 | 0.633 | 0.582 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0184 | 0.001 | 9 | 9 | 0 | 0.002 | 0.0002 | 0.001 | 0 | 0.632 | 0.582 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0184 | 0.001 | 9 | 9 | 0 | 0.001 | 0.0001 | 0.001 | 0 | 0.633 | 0.582 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0193 | 0.001 | 9 | 9 | 0 | 0.002 | 0.0002 | 0.001 | 0 | 0.632 | 0.582 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0193 | 0.001 | 9 | 9 | 0 | 0.001 | 0.0001 | 0.001 | 0 | 0.632 | 0.582 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0194 | 0.001 | 9 | 9 | 0 | 0.003 | 0.0003 | 0.001 | 0 | 0.633 | 0.582 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0194 | 0.001 | 9 | 9 | 0 | 0.003 | 0.0003 | 0.001 | 0 | 0.632 | 0.582 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.019 | 0.0011 | 9 | 9 | 0 | 0.001 | 0.0001 | 0.001 | 0 | 0.632 | 0.582 |
| `de79529` | 2026-12-20 | 3/3 | 0.0188 | 0.0011 | 9 | 9 | 0 | 0.001 | 0.0001 | 0.001 | 0 | 0.632 | 0.582 |

### `test_ac4_006_consulta_del_registro`

| Campo | Valor |
| --- | --- |
| Salud | 99/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 2aa7fc9 (2026-11-09 10:21:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC4-006] |
| Archivo de implementación | src/configuracion/tests/test_panel_de_administrador.py |
| Criterio de aceptación | AC4: Registro de quién y cuándo cambió cada parámetro |
| Descripción del criterio | El sistema debe registrar quién cambió cada parámetro y cuándo. |
| Descripción del caso de prueba | Consulta del registro en el panel (verificar que el panel muestra los últimos cambios con su autor, su fecha y sus valores) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0542 | 0.0478 | 0.0521 | 0.0518 | 0.0521 | Mediana | 0.0542 | 100 |
| Verificación | 0.0008 | 0.0008 | 0.0008 | 0.000824 | 0.0008 | Mediana | 0.0009 | 100 |
| Consultas DB | 18 | 18 | 18 | 18 | 18 | Mediana | 18 | 100 |
| Lectura | 15 | 15 | 15 | 15 | 15 | Mediana | 15 | 100 |
| Escritura | 3 | 3 | 3 | 3 | 3 | Mediana | 3 | 100 |
| T. DB total | 0.007 | 0.006 | 0.007 | 0.00795 | 0.007 | Mediana | 0.01 | 100 |
| T. DB prom. | 0.0004 | 0.0003 | 0.0004 | 0.000448 | 0.0004 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.79 | 0.759 | 0.766 | 1.2 | 0.766 | Mediana | 2.6 | 92 |
| Mem. final | 0.392 | 0.383 | 0.387 | 0.823 | 0.387 | Mediana | 2.22 | 100 |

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
| `dc057b4` | 2026-10-04 | 0/5 | 0.0149 | 0 | 8 | 7 | 1 | 0.003 | 0.0004 | 0.001 | 0 | 0.222 | 0.129 |
| `23d383d` | 2026-10-04 | 0/5 | 0.0149 | 0 | 8 | 7 | 1 | 0.003 | 0.0004 | 0.001 | 0 | 0.221 | 0.129 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0.015 | 0 | 8 | 7 | 1 | 0.004 | 0.0005 | 0.001 | 0 | 0.222 | 0.13 |
| `78208b6` | 2026-10-05 | 0/5 | 0.0123 | 0 | 6 | 5 | 1 | 0.003 | 0.0005 | 0.001 | 0 | 0.21 | 0.127 |
| `124ae67` | 2026-10-05 | 0/5 | 0.0119 | 0 | 6 | 5 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.211 | 0.127 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.0126 | 0 | 6 | 5 | 1 | 0.003 | 0.0005 | 0.001 | 0 | 0.245 | 0.16 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.0122 | 0 | 6 | 5 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.245 | 0.16 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0125 | 0 | 6 | 5 | 1 | 0.005 | 0.0008 | 0.001 | 0 | 0.244 | 0.16 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0127 | 0 | 6 | 5 | 1 | 0.005 | 0.0008 | 0.001 | 0 | 0.244 | 0.16 |
| `09db5d1` | 2026-10-06 | 0/5 | 0.0123 | 0 | 6 | 5 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.247 | 0.16 |
| `528b490` | 2026-10-06 | 0/2 | 0.013 | 0 | 6 | 5 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.247 | 0.16 |
| `45106e9` | 2026-10-09 | 0/5 | 0.0124 | 0 | 6 | 5 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.247 | 0.16 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0128 | 0 | 6 | 5 | 1 | 0.004 | 0.0007 | 0.001 | 0 | 0.247 | 0.161 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0.0127 | 0 | 6 | 5 | 1 | 0.004 | 0.0007 | 0.001 | 0 | 0.247 | 0.16 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.0122 | 0 | 6 | 5 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.247 | 0.16 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.0127 | 0 | 6 | 5 | 1 | 0.003 | 0.0005 | 0.001 | 0 | 0.247 | 0.161 |
| `94b675a` | 2026-10-09 | 0/5 | 0.0125 | 0 | 6 | 5 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.247 | 0.161 |
| `2865189` | 2026-10-20 | 0/5 | 0.0125 | 0 | 6 | 5 | 1 | 0.003 | 0.0005 | 0.001 | 0 | 0.247 | 0.16 |
| `0036d3b` | 2026-10-30 | 0/5 | 0.0126 | 0 | 6 | 5 | 1 | 0.003 | 0.0005 | 0.001 | 0 | 0.248 | 0.161 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0125 | 0 | 6 | 5 | 1 | 0.003 | 0.0005 | 0.001 | 0 | 0.247 | 0.161 |
| `da01bef` | 2026-11-02 | 0/5 | 0.0121 | 0 | 6 | 5 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.247 | 0.16 |
| `29a9106` | 2026-11-02 | 0/5 | 0.0122 | 0 | 6 | 5 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.246 | 0.159 |
| `48375c8` | 2026-11-02 | 0/5 | 0.0125 | 0 | 6 | 5 | 1 | 0.003 | 0.0005 | 0.001 | 0 | 0.246 | 0.159 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0128 | 0 | 6 | 5 | 1 | 0.005 | 0.0008 | 0.001 | 0 | 0.246 | 0.159 |
| `b706282` | 2026-11-02 | 0/5 | 0.0124 | 0 | 6 | 5 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.246 | 0.159 |
| `e61af05` | 2026-11-03 | 0/5 | 0.0128 | 0 | 6 | 5 | 1 | 0.002 | 0.0003 | 0.001 | 0 | 0.248 | 0.16 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0478 | 0.0008 | 18 | 15 | 3 | 0.009 | 0.0005 | 0.001 | 0 | 0.759 | 0.383 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0484 | 0.0009 | 18 | 15 | 3 | 0.007 | 0.0004 | 0.001 | 0 | 0.76 | 0.383 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0507 | 0.0008 | 18 | 15 | 3 | 0.009 | 0.0005 | 0.001 | 0 | 2.59 | 2.22 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0513 | 0.0008 | 18 | 15 | 3 | 0.007 | 0.0004 | 0.001 | 0 | 2.59 | 2.22 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0509 | 0.0008 | 18 | 15 | 3 | 0.007 | 0.0004 | 0.001 | 0 | 2.6 | 2.22 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0505 | 0.0008 | 18 | 15 | 3 | 0.007 | 0.0004 | 0.001 | 0 | 2.6 | 2.22 |
| `725d165` | 2026-11-10 | 3/3 | 0.0503 | 0.0008 | 18 | 15 | 3 | 0.006 | 0.0003 | 0.001 | 0 | 2.6 | 2.22 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0521 | 0.0008 | 18 | 15 | 3 | 0.01 | 0.0006 | 0.001 | 0 | 0.766 | 0.386 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0524 | 0.0008 | 18 | 15 | 3 | 0.007 | 0.0004 | 0.001 | 0 | 0.767 | 0.387 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0524 | 0.0008 | 18 | 15 | 3 | 0.007 | 0.0004 | 0.001 | 0 | 0.766 | 0.387 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0521 | 0.0008 | 18 | 15 | 3 | 0.01 | 0.0006 | 0.001 | 0 | 0.766 | 0.387 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0521 | 0.0008 | 18 | 15 | 3 | 0.01 | 0.0006 | 0.001 | 0 | 0.767 | 0.387 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0521 | 0.0008 | 18 | 15 | 3 | 0.01 | 0.0006 | 0.001 | 0 | 0.767 | 0.388 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0524 | 0.0008 | 18 | 15 | 3 | 0.007 | 0.0004 | 0.001 | 0 | 0.766 | 0.387 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0523 | 0.0008 | 18 | 15 | 3 | 0.007 | 0.0004 | 0.001 | 0 | 0.766 | 0.387 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0521 | 0.0009 | 18 | 15 | 3 | 0.009 | 0.0005 | 0.001 | 0 | 0.764 | 0.384 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0526 | 0.0009 | 18 | 15 | 3 | 0.008 | 0.0004 | 0.001 | 0 | 0.766 | 0.386 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0536 | 0.0009 | 18 | 15 | 3 | 0.008 | 0.0004 | 0.001 | 0 | 0.765 | 0.386 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0536 | 0.0009 | 18 | 15 | 3 | 0.008 | 0.0004 | 0.001 | 0 | 0.766 | 0.387 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0542 | 0.0008 | 18 | 15 | 3 | 0.007 | 0.0004 | 0.001 | 0 | 0.789 | 0.391 |
| `de79529` | 2026-12-20 | 3/3 | 0.0542 | 0.0008 | 18 | 15 | 3 | 0.007 | 0.0004 | 0.001 | 0 | 0.79 | 0.392 |

### `test_ac5_001_edicion_de_los_terminos`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 2aa7fc9 (2026-11-09 10:21:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC5-001] |
| Archivo de implementación | src/configuracion/tests/test_panel_de_administrador.py |
| Criterio de aceptación | AC5: Términos y condiciones editables |
| Descripción del criterio | El panel debe permitir editar el texto de los términos y condiciones sin recompilar. Requisito explícito del cliente (06/08, 31:41). El texto no puede quedar vacío: el panel rechaza guardarlo vacío o con solo espacios. |
| Descripción del caso de prueba | Edición del texto de los términos (confirmar que el administrador puede cambiar el texto desde el panel y que queda guardado) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.037 | 0.0357 | 0.0367 | 0.0369 | 0.0367 | Mediana | 0.0385 | 100 |
| Verificación | 0.004 | 0.0037 | 0.0038 | 0.00384 | 0.0038 | Mediana | 0.004 | 100 |
| Consultas DB | 13 | 13 | 13 | 13 | 13 | Mediana | 13 | 100 |
| Lectura | 10 | 10 | 10 | 10 | 10 | Mediana | 10 | 100 |
| Escritura | 3 | 3 | 3 | 3 | 3 | Mediana | 3 | 100 |
| T. DB total | 0.004 | 0.004 | 0.005 | 0.00514 | 0.005 | Mediana | 0.007 | 100 |
| T. DB prom. | 0.0003 | 0.0003 | 0.0004 | 0.00041 | 0.0004 | Mediana | 0.0005 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.564 | 0.546 | 0.55 | 0.987 | 0.55 | Mediana | 2.38 | 96 |
| Mem. final | 0.457 | 0.446 | 0.448 | 0.885 | 0.448 | Mediana | 2.28 | 99 |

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
| `dc057b4` | 2026-10-04 | 0/5 | 0.0125 | 0.0016 | 6 | 5 | 1 | 0.003 | 0.0005 | 0.001 | 0 | 0.196 | 0.155 |
| `23d383d` | 2026-10-04 | 0/5 | 0.0127 | 0.0016 | 6 | 5 | 1 | 0.004 | 0.0007 | 0.001 | 0 | 0.195 | 0.155 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0.0126 | 0.0016 | 6 | 5 | 1 | 0.004 | 0.0007 | 0.001 | 0 | 0.196 | 0.155 |
| `78208b6` | 2026-10-05 | 0/5 | 0.0096 | 0.0012 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.177 | 0.146 |
| `124ae67` | 2026-10-05 | 0/5 | 0.0098 | 0.0012 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.177 | 0.147 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.0099 | 0.0012 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.211 | 0.181 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.0098 | 0.0012 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.21 | 0.181 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0097 | 0.0014 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.21 | 0.18 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.01 | 0.0013 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.21 | 0.18 |
| `09db5d1` | 2026-10-06 | 0/5 | 0.0101 | 0.0013 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.213 | 0.183 |
| `528b490` | 2026-10-06 | 0/2 | 0.011 | 0.0015 | 4 | 3 | 1 | 0.003 | 0.0008 | 0.001 | 0 | 0.213 | 0.183 |
| `45106e9` | 2026-10-09 | 0/5 | 0.0101 | 0.0013 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.213 | 0.183 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0105 | 0.0014 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.213 | 0.183 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0.0102 | 0.0013 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.213 | 0.183 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.01 | 0.0013 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.213 | 0.183 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.0104 | 0.0013 | 4 | 3 | 1 | 0.003 | 0.0008 | 0.001 | 0 | 0.213 | 0.183 |
| `94b675a` | 2026-10-09 | 0/5 | 0.0101 | 0.0013 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.213 | 0.183 |
| `2865189` | 2026-10-20 | 0/5 | 0.0101 | 0.0013 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.213 | 0.183 |
| `0036d3b` | 2026-10-30 | 0/5 | 0.0101 | 0.0013 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.213 | 0.183 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0101 | 0.0013 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.213 | 0.183 |
| `da01bef` | 2026-11-02 | 0/5 | 0.0102 | 0.0013 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.213 | 0.183 |
| `29a9106` | 2026-11-02 | 0/5 | 0.01 | 0.0013 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.212 | 0.182 |
| `48375c8` | 2026-11-02 | 0/5 | 0.0102 | 0.0013 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.212 | 0.182 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0103 | 0.0014 | 4 | 3 | 1 | 0.003 | 0.0008 | 0.001 | 0 | 0.212 | 0.182 |
| `b706282` | 2026-11-02 | 0/5 | 0.0102 | 0.0013 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.212 | 0.182 |
| `e61af05` | 2026-11-03 | 0/5 | 0.0102 | 0.0014 | 4 | 3 | 1 | 0.002 | 0.0005 | 0.001 | 0 | 0.214 | 0.184 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0357 | 0.0037 | 13 | 10 | 3 | 0.005 | 0.0004 | 0.001 | 0 | 0.546 | 0.446 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0357 | 0.0037 | 13 | 10 | 3 | 0.007 | 0.0005 | 0.001 | 0 | 0.547 | 0.447 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0385 | 0.0037 | 13 | 10 | 3 | 0.006 | 0.0005 | 0.001 | 0 | 2.38 | 2.28 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0382 | 0.0037 | 13 | 10 | 3 | 0.006 | 0.0005 | 0.001 | 0 | 2.38 | 2.28 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.038 | 0.0038 | 13 | 10 | 3 | 0.005 | 0.0004 | 0.001 | 0 | 2.38 | 2.28 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0382 | 0.0039 | 13 | 10 | 3 | 0.005 | 0.0004 | 0.001 | 0 | 2.38 | 2.28 |
| `725d165` | 2026-11-10 | 3/3 | 0.0382 | 0.0038 | 13 | 10 | 3 | 0.005 | 0.0004 | 0.001 | 0 | 2.38 | 2.28 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0365 | 0.0038 | 13 | 10 | 3 | 0.005 | 0.0004 | 0.001 | 0 | 0.55 | 0.448 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0367 | 0.0038 | 13 | 10 | 3 | 0.006 | 0.0005 | 0.001 | 0 | 0.55 | 0.448 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0364 | 0.0038 | 13 | 10 | 3 | 0.006 | 0.0005 | 0.001 | 0 | 0.55 | 0.448 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0368 | 0.0039 | 13 | 10 | 3 | 0.005 | 0.0004 | 0.001 | 0 | 0.55 | 0.448 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0368 | 0.0039 | 13 | 10 | 3 | 0.005 | 0.0004 | 0.001 | 0 | 0.55 | 0.449 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0368 | 0.0039 | 13 | 10 | 3 | 0.005 | 0.0004 | 0.001 | 0 | 0.55 | 0.448 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0364 | 0.0039 | 13 | 10 | 3 | 0.005 | 0.0004 | 0.001 | 0 | 0.55 | 0.448 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0364 | 0.0039 | 13 | 10 | 3 | 0.005 | 0.0004 | 0.001 | 0 | 0.55 | 0.448 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0366 | 0.0039 | 13 | 10 | 3 | 0.004 | 0.0003 | 0.001 | 0 | 0.548 | 0.446 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0364 | 0.0039 | 13 | 10 | 3 | 0.005 | 0.0004 | 0.001 | 0 | 0.55 | 0.448 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0364 | 0.0038 | 13 | 10 | 3 | 0.005 | 0.0004 | 0.001 | 0 | 0.549 | 0.447 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0364 | 0.0038 | 13 | 10 | 3 | 0.005 | 0.0004 | 0.001 | 0 | 0.55 | 0.448 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.037 | 0.004 | 13 | 10 | 3 | 0.004 | 0.0003 | 0.001 | 0 | 0.564 | 0.457 |
| `de79529` | 2026-12-20 | 3/3 | 0.037 | 0.004 | 13 | 10 | 3 | 0.004 | 0.0003 | 0.001 | 0 | 0.564 | 0.457 |

### `test_ac5_002_texto_visible_al_solicitar`

| Campo | Valor |
| --- | --- |
| Salud | 89/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 2aa7fc9 (2026-11-09 10:21:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC5-002] |
| Archivo de implementación | src/configuracion/tests/test_panel_de_administrador.py |
| Criterio de aceptación | AC5: Términos y condiciones editables |
| Descripción del criterio | El panel debe permitir editar el texto de los términos y condiciones sin recompilar. Requisito explícito del cliente (06/08, 31:41). El texto no puede quedar vacío: el panel rechaza guardarlo vacío o con solo espacios. |
| Descripción del caso de prueba | Texto actualizado visible al solicitar (verificar que el paso de confirmación de la solicitud muestra el texto nuevo de inmediato, sin reiniciar ni recompilar) |
| Nota | La lectura del paso 3 va en Ejecución porque el criterio es lo que ve el solicitante: mide también la página del asistente de US-02.<br><br>Ajuste de salud: El caso abre páginas del solicitante (US-02), porque el criterio es lo que ve el solicitante. De la revisión del horario en cada paso del asistente de US-02 (`d7a12ff`) y de los bloques por área de US-05 (`7770bef`) vienen `consultas_db` +5, `consultas_lectura` +5, que no son de US-04. Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0532 | 0.0389 | 0.0479 | 0.0467 | 0.0479 | Mediana | 0.0532 | 100 |
| Verificación | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| Consultas DB | 29 | 20 | 24 | 24.1 | 24 | Mediana | 29 | 58 |
| Lectura | 27 | 18 | 22 | 22.1 | 22 | Mediana | 27 | 55 |
| Escritura | 2 | 2 | 2 | 2 | 2 | Mediana | 2 | 100 |
| T. DB total | 0.006 | 0.006 | 0.013 | 0.012 | 0.013 | Mediana | 0.015 | 100 |
| T. DB prom. | 0.0002 | 0.0002 | 0.0005 | 0.000495 | 0.0005 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 4 | 1 | 1 | 1.29 | ≤2 | Absoluta | 4 | 75 |
| Mem. peak | 0.447 | 0.413 | 0.421 | 0.423 | 0.421 | Mediana | 0.447 | 83 |
| Mem. final | 0.174 | 0.158 | 0.162 | 0.163 | 0.162 | Mediana | 0.174 | 92 |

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
| `dc057b4` | 2026-10-04 | 0/5 | 0.0168 | 0.0007 | 12 | 12 | 0 | 0.005 | 0.0004 | 0.001 | 0 | 0.171 | 0.0787 |
| `23d383d` | 2026-10-04 | 0/5 | 0.0167 | 0.0007 | 12 | 12 | 0 | 0.006 | 0.0005 | 0.001 | 0 | 0.172 | 0.0792 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0.0164 | 0.0007 | 12 | 12 | 0 | 0.006 | 0.0005 | 0.001 | 0 | 0.172 | 0.079 |
| `78208b6` | 2026-10-05 | 0/5 | 0.0128 | 0.0007 | 8 | 8 | 0 | 0.005 | 0.0006 | 0.001 | 0 | 0.153 | 0.0704 |
| `124ae67` | 2026-10-05 | 0/5 | 0.0125 | 0.0007 | 8 | 8 | 0 | 0.003 | 0.0004 | 0.001 | 0 | 0.153 | 0.0706 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.013 | 0.0007 | 8 | 8 | 0 | 0.003 | 0.0004 | 0.001 | 0 | 0.188 | 0.105 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.0131 | 0.0007 | 8 | 8 | 0 | 0.003 | 0.0004 | 0.001 | 0 | 0.188 | 0.104 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0132 | 0.0007 | 8 | 8 | 0 | 0.005 | 0.0006 | 0.001 | 0 | 0.187 | 0.103 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0134 | 0.0007 | 8 | 8 | 0 | 0.005 | 0.0006 | 0.001 | 0 | 0.187 | 0.104 |
| `09db5d1` | 2026-10-06 | 0/5 | 0.0135 | 0.0007 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 0 | 0.193 | 0.105 |
| `528b490` | 2026-10-06 | 0/2 | 0.0139 | 0.0009 | 8 | 8 | 0 | 0.006 | 0.0008 | 0.001 | 0 | 0.193 | 0.105 |
| `45106e9` | 2026-10-09 | 0/5 | 0.0135 | 0.0007 | 8 | 8 | 0 | 0.005 | 0.0006 | 0.001 | 0 | 0.193 | 0.105 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0138 | 0.0007 | 8 | 8 | 0 | 0.006 | 0.0008 | 0.001 | 0 | 0.192 | 0.105 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0.0141 | 0.0007 | 8 | 8 | 0 | 0.006 | 0.0008 | 0.001 | 0 | 0.193 | 0.105 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.0137 | 0.0007 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 0 | 0.192 | 0.105 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.0137 | 0.0007 | 8 | 8 | 0 | 0.006 | 0.0008 | 0.001 | 0 | 0.192 | 0.104 |
| `94b675a` | 2026-10-09 | 0/5 | 0.0132 | 0.0007 | 8 | 8 | 0 | 0.003 | 0.0004 | 0.001 | 0 | 0.193 | 0.105 |
| `2865189` | 2026-10-20 | 0/5 | 0.0165 | 0.0007 | 10 | 10 | 0 | 0.006 | 0.0006 | 0.001 | 1 | 0.2 | 0.108 |
| `0036d3b` | 2026-10-30 | 0/5 | 0.0163 | 0.0007 | 10 | 10 | 0 | 0.005 | 0.0005 | 0.001 | 1 | 0.202 | 0.109 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0164 | 0.0007 | 10 | 10 | 0 | 0.004 | 0.0004 | 0.001 | 1 | 0.202 | 0.109 |
| `da01bef` | 2026-11-02 | 0/5 | 0.0185 | 0.0007 | 11 | 11 | 0 | 0.005 | 0.0005 | 0.001 | 1 | 0.207 | 0.11 |
| `29a9106` | 2026-11-02 | 0/5 | 0.0184 | 0.0007 | 11 | 11 | 0 | 0.007 | 0.0006 | 0.001 | 1 | 0.207 | 0.11 |
| `48375c8` | 2026-11-02 | 0/5 | 0.0181 | 0.0007 | 11 | 11 | 0 | 0.005 | 0.0005 | 0.001 | 1 | 0.207 | 0.111 |
| `b906a21` | 2026-11-02 | 0/2 | 0.018 | 0.0007 | 11 | 11 | 0 | 0.006 | 0.0005 | 0.001 | 1 | 0.207 | 0.111 |
| `b706282` | 2026-11-02 | 0/5 | 0.0179 | 0.0007 | 11 | 11 | 0 | 0.006 | 0.0005 | 0.001 | 1 | 0.207 | 0.11 |
| `e61af05` | 2026-11-03 | 0/5 | 0.0182 | 0.0007 | 11 | 11 | 0 | 0.006 | 0.0005 | 0.001 | 1 | 0.218 | 0.117 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0389 | 0 | 20 | 18 | 2 | 0.011 | 0.0005 | 0.001 | 1 | 0.413 | 0.158 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0392 | 0 | 20 | 18 | 2 | 0.01 | 0.0005 | 0.001 | 1 | 0.414 | 0.158 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0396 | 0 | 20 | 18 | 2 | 0.01 | 0.0005 | 0.001 | 1 | 0.413 | 0.158 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0452 | 0 | 24 | 22 | 2 | 0.015 | 0.0006 | 0.001 | 1 | 0.417 | 0.159 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0449 | 0 | 24 | 22 | 2 | 0.013 | 0.0005 | 0.001 | 1 | 0.418 | 0.16 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0449 | 0 | 24 | 22 | 2 | 0.014 | 0.0006 | 0.001 | 1 | 0.42 | 0.161 |
| `725d165` | 2026-11-10 | 3/3 | 0.0449 | 0 | 24 | 22 | 2 | 0.014 | 0.0006 | 0.001 | 1 | 0.421 | 0.162 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0477 | 0 | 24 | 22 | 2 | 0.014 | 0.0006 | 0.001 | 1 | 0.421 | 0.162 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0479 | 0 | 24 | 22 | 2 | 0.015 | 0.0006 | 0.001 | 1 | 0.421 | 0.162 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0479 | 0 | 24 | 22 | 2 | 0.015 | 0.0006 | 0.001 | 1 | 0.422 | 0.163 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0482 | 0 | 24 | 22 | 2 | 0.013 | 0.0005 | 0.001 | 1 | 0.421 | 0.162 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0479 | 0 | 24 | 22 | 2 | 0.013 | 0.0005 | 0.001 | 1 | 0.421 | 0.163 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0479 | 0 | 24 | 22 | 2 | 0.013 | 0.0005 | 0.001 | 1 | 0.421 | 0.162 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0475 | 0 | 24 | 22 | 2 | 0.01 | 0.0004 | 0.001 | 1 | 0.421 | 0.163 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0475 | 0 | 24 | 22 | 2 | 0.01 | 0.0004 | 0.001 | 1 | 0.421 | 0.163 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0491 | 0 | 25 | 23 | 2 | 0.014 | 0.0006 | 0.001 | 1 | 0.423 | 0.162 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0492 | 0 | 25 | 23 | 2 | 0.012 | 0.0005 | 0.001 | 1 | 0.425 | 0.163 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0481 | 0 | 25 | 23 | 2 | 0.012 | 0.0005 | 0.001 | 1 | 0.424 | 0.163 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0487 | 0 | 25 | 23 | 2 | 0.013 | 0.0005 | 0.001 | 1 | 0.424 | 0.162 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0532 | 0 | 29 | 27 | 2 | 0.006 | 0.0002 | 0.001 | 4 | 0.447 | 0.174 |
| `de79529` | 2026-12-20 | 3/3 | 0.0532 | 0 | 29 | 27 | 2 | 0.006 | 0.0002 | 0.001 | 4 | 0.447 | 0.174 |

### `test_ac5_003_formato_y_caracteres_especiales`

| Campo | Valor |
| --- | --- |
| Salud | 89/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 2aa7fc9 (2026-11-09 10:21:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC5-003] |
| Archivo de implementación | src/configuracion/tests/test_panel_de_administrador.py |
| Criterio de aceptación | AC5: Términos y condiciones editables |
| Descripción del criterio | El panel debe permitir editar el texto de los términos y condiciones sin recompilar. Requisito explícito del cliente (06/08, 31:41). El texto no puede quedar vacío: el panel rechaza guardarlo vacío o con solo espacios. |
| Descripción del caso de prueba | Formato y caracteres especiales del texto (asegurar que los saltos de línea y caracteres especiales se conservan y que el código HTML o JavaScript se muestra como texto) |
| Nota | La lectura del paso 3 va en Ejecución porque el criterio es lo que ve el solicitante: mide también la página del asistente de US-02.<br><br>Ajuste de salud: El caso abre páginas del solicitante (US-02), porque el criterio es lo que ve el solicitante. De la revisión del horario en cada paso del asistente de US-02 (`d7a12ff`) y de los bloques por área de US-05 (`7770bef`) vienen `consultas_db` +5, `consultas_lectura` +5, que no son de US-04. Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0494 | 0.0406 | 0.0452 | 0.0451 | 0.0452 | Mediana | 0.0494 | 100 |
| Verificación | 0.0009 | 0.0009 | 0.0009 | 0.000938 | 0.0009 | Mediana | 0.001 | 100 |
| Consultas DB | 29 | 20 | 24 | 24.1 | 24 | Mediana | 29 | 58 |
| Lectura | 27 | 18 | 22 | 22.1 | 22 | Mediana | 27 | 55 |
| Escritura | 2 | 2 | 2 | 2 | 2 | Mediana | 2 | 100 |
| T. DB total | 0.014 | 0.008 | 0.013 | 0.0131 | 0.013 | Mediana | 0.015 | 100 |
| T. DB prom. | 0.0005 | 0.0004 | 0.0005 | 0.000543 | 0.0005 | Mediana | 0.0007 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 4 | 1 | 1 | 1.29 | ≤2 | Absoluta | 4 | 75 |
| Mem. peak | 0.447 | 0.415 | 0.421 | 0.423 | 0.421 | Mediana | 0.447 | 83 |
| Mem. final | 0.215 | 0.2 | 0.204 | 0.204 | 0.204 | Mediana | 0.216 | 93 |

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
| `dc057b4` | 2026-10-04 | 0/5 | 0.0162 | 0.0014 | 12 | 12 | 0 | 0.004 | 0.0003 | 0.001 | 0 | 0.176 | 0.117 |
| `23d383d` | 2026-10-04 | 0/5 | 0.0163 | 0.0014 | 12 | 12 | 0 | 0.004 | 0.0003 | 0.001 | 0 | 0.177 | 0.117 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0.0168 | 0.0014 | 12 | 12 | 0 | 0.004 | 0.0003 | 0.001 | 0 | 0.176 | 0.117 |
| `78208b6` | 2026-10-05 | 0/5 | 0.013 | 0.0015 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 0 | 0.157 | 0.104 |
| `124ae67` | 2026-10-05 | 0/5 | 0.0126 | 0.0014 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 0 | 0.157 | 0.105 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.0131 | 0.0013 | 8 | 8 | 0 | 0.003 | 0.0004 | 0.001 | 0 | 0.192 | 0.139 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.0132 | 0.0014 | 8 | 8 | 0 | 0.005 | 0.0006 | 0.001 | 0 | 0.191 | 0.138 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0132 | 0.0015 | 8 | 8 | 0 | 0.005 | 0.0006 | 0.001 | 0 | 0.191 | 0.137 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0136 | 0.0014 | 8 | 8 | 0 | 0.005 | 0.0006 | 0.001 | 0 | 0.191 | 0.138 |
| `09db5d1` | 2026-10-06 | 0/5 | 0.0135 | 0.0014 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 0 | 0.197 | 0.142 |
| `528b490` | 2026-10-06 | 0/2 | 0.0139 | 0.0015 | 8 | 8 | 0 | 0.006 | 0.0008 | 0.001 | 0 | 0.197 | 0.142 |
| `45106e9` | 2026-10-09 | 0/5 | 0.0134 | 0.0014 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 0 | 0.197 | 0.142 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0136 | 0.0014 | 8 | 8 | 0 | 0.005 | 0.0006 | 0.001 | 0 | 0.197 | 0.141 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0.0138 | 0.0014 | 8 | 8 | 0 | 0.006 | 0.0008 | 0.001 | 0 | 0.197 | 0.142 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.0136 | 0.0015 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 0 | 0.197 | 0.142 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.0137 | 0.0014 | 8 | 8 | 0 | 0.006 | 0.0008 | 0.001 | 0 | 0.196 | 0.141 |
| `94b675a` | 2026-10-09 | 0/5 | 0.0134 | 0.0014 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 0 | 0.197 | 0.142 |
| `2865189` | 2026-10-20 | 0/5 | 0.0166 | 0.0014 | 10 | 10 | 0 | 0.007 | 0.0007 | 0.001 | 1 | 0.205 | 0.148 |
| `0036d3b` | 2026-10-30 | 0/5 | 0.0158 | 0.0014 | 10 | 10 | 0 | 0.001 | 0.0001 | 0.001 | 1 | 0.206 | 0.149 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0163 | 0.0014 | 10 | 10 | 0 | 0.005 | 0.0005 | 0.001 | 1 | 0.206 | 0.149 |
| `da01bef` | 2026-11-02 | 0/5 | 0.0185 | 0.0014 | 11 | 11 | 0 | 0.007 | 0.0006 | 0.001 | 1 | 0.211 | 0.152 |
| `29a9106` | 2026-11-02 | 0/5 | 0.0188 | 0.0014 | 11 | 11 | 0 | 0.008 | 0.0007 | 0.001 | 1 | 0.211 | 0.152 |
| `48375c8` | 2026-11-02 | 0/5 | 0.0188 | 0.0014 | 11 | 11 | 0 | 0.007 | 0.0006 | 0.001 | 1 | 0.212 | 0.153 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0182 | 0.0014 | 11 | 11 | 0 | 0.005 | 0.0005 | 0.001 | 1 | 0.212 | 0.153 |
| `b706282` | 2026-11-02 | 0/5 | 0.0183 | 0.0014 | 11 | 11 | 0 | 0.006 | 0.0005 | 0.001 | 1 | 0.211 | 0.152 |
| `e61af05` | 2026-11-03 | 0/5 | 0.0192 | 0.0014 | 11 | 11 | 0 | 0.007 | 0.0006 | 0.001 | 1 | 0.223 | 0.164 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0406 | 0.0009 | 20 | 18 | 2 | 0.011 | 0.0005 | 0.001 | 1 | 0.415 | 0.201 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0411 | 0.0009 | 20 | 18 | 2 | 0.013 | 0.0007 | 0.001 | 1 | 0.417 | 0.203 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0411 | 0.0009 | 20 | 18 | 2 | 0.008 | 0.0004 | 0.001 | 1 | 0.418 | 0.204 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0453 | 0.0009 | 24 | 22 | 2 | 0.014 | 0.0006 | 0.001 | 1 | 0.416 | 0.2 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0463 | 0.0009 | 24 | 22 | 2 | 0.015 | 0.0006 | 0.001 | 1 | 0.417 | 0.201 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0449 | 0.0009 | 24 | 22 | 2 | 0.011 | 0.0005 | 0.001 | 1 | 0.42 | 0.203 |
| `725d165` | 2026-11-10 | 3/3 | 0.0446 | 0.0009 | 24 | 22 | 2 | 0.011 | 0.0005 | 0.001 | 1 | 0.42 | 0.203 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0455 | 0.0009 | 24 | 22 | 2 | 0.015 | 0.0006 | 0.001 | 1 | 0.42 | 0.204 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0446 | 0.0009 | 24 | 22 | 2 | 0.015 | 0.0006 | 0.001 | 1 | 0.421 | 0.204 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0446 | 0.0009 | 24 | 22 | 2 | 0.015 | 0.0006 | 0.001 | 1 | 0.421 | 0.204 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0447 | 0.0009 | 24 | 22 | 2 | 0.011 | 0.0005 | 0.001 | 1 | 0.422 | 0.205 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0452 | 0.001 | 24 | 22 | 2 | 0.015 | 0.0006 | 0.001 | 1 | 0.421 | 0.204 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0452 | 0.001 | 24 | 22 | 2 | 0.013 | 0.0005 | 0.001 | 1 | 0.421 | 0.204 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0447 | 0.001 | 24 | 22 | 2 | 0.013 | 0.0005 | 0.001 | 1 | 0.421 | 0.204 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0447 | 0.001 | 24 | 22 | 2 | 0.013 | 0.0005 | 0.001 | 1 | 0.421 | 0.204 |
| `7770bef` | 2026-12-15 | 5/5 | 0.046 | 0.001 | 25 | 23 | 2 | 0.013 | 0.0005 | 0.001 | 1 | 0.424 | 0.204 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0461 | 0.001 | 25 | 23 | 2 | 0.014 | 0.0006 | 0.001 | 1 | 0.424 | 0.204 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0464 | 0.001 | 25 | 23 | 2 | 0.014 | 0.0006 | 0.001 | 1 | 0.424 | 0.204 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0467 | 0.001 | 25 | 23 | 2 | 0.013 | 0.0005 | 0.001 | 1 | 0.425 | 0.205 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0494 | 0.0009 | 29 | 27 | 2 | 0.014 | 0.0005 | 0.001 | 4 | 0.447 | 0.216 |
| `de79529` | 2026-12-20 | 3/3 | 0.0494 | 0.0009 | 29 | 27 | 2 | 0.014 | 0.0005 | 0.001 | 4 | 0.447 | 0.215 |

### `test_ac5_004_terminos_vacios`

| Campo | Valor |
| --- | --- |
| Salud | 0/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | - |
| Repeticiones PASSED (última ejecución) | 0/2 |
| Caso de prueba | [AC5-004] |
| Archivo de implementación | src/configuracion/tests/test_panel_de_administrador.py |
| Criterio de aceptación | AC5: Términos y condiciones editables |
| Descripción del criterio | El panel debe permitir editar el texto de los términos y condiciones sin recompilar. Requisito explícito del cliente (06/08, 31:41). El texto no puede quedar vacío: el panel rechaza guardarlo vacío o con solo espacios. |
| Descripción del caso de prueba | Términos vacíos (impedir que se guarden los términos vacíos o con solo espacios, para que el solicitante nunca tenga que aceptar un texto que no se muestra) |
| Nota | Impide en su origen el caso de los términos vacíos (ADR-G-08), que antes probaba US-02 AC10-006 desde el asistente. Quien implemente el rechazo agrega aquí el texto literal del error. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.06 | - | - | - | - | - | - | 0 |
| Verificación | 0.0031 | - | - | - | - | - | - | 0 |
| Consultas DB | 23 | - | - | - | - | - | - | 0 |
| Lectura | 20 | - | - | - | - | - | - | 0 |
| Escritura | 3 | - | - | - | - | - | - | 0 |
| T. DB total | 0.01 | - | - | - | - | - | - | 0 |
| T. DB prom. | 0.0004 | - | - | - | - | - | - | 0 |
| Consulta lenta | 0.001 | - | - | - | - | - | - | 0 |
| Duplicadas (abs.) | 0 | - | - | - | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.832 | - | - | - | - | - | - | 0 |
| Mem. final | 0.603 | - | - | - | - | - | - | 0 |

```text
AssertionError: Se guardaron términos vacíos
```

#### Observaciones QA

| Prioridad | Comentario |
| --- | --- |
| Alta | Defecto real en `main` (`d9c19fc`): el panel guarda los términos vacíos o con solo espacios (`''`, `'   '`, `'\n\t '`), deja un registro de cambio y avisa "1 cambio guardado". En el paso 3 del asistente la región de términos queda vacía y la casilla de aceptación sigue ahí.<br>Causa: `Parametros.terminos` es `TextField(blank=True)`, así que el campo del formulario no es obligatorio, y `configuracion/forms.py` no tiene `clean_terminos`.<br>Corrección: agregar `clean_terminos` que rechace el texto vacío tras quitar los espacios, con el aviso "Corrige lo marcado en rojo. No se guardó nada.". Quien lo implemente escribe en el caso el texto literal del error del campo.<br>Impacto: el solicitante acepta un texto que no ve. AC5 lo exige y ADR-G-08 lo decidió. |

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
| `dc057b4` | 2026-10-04 | 0/5 | 0.0177 | 0.0033 | 10 | 10 | 0 | 0.002 | 0.0002 | 0.001 | 0 | 0.238 | 0.177 |
| `23d383d` | 2026-10-04 | 0/5 | 0.0184 | 0.0033 | 10 | 10 | 0 | 0.003 | 0.0003 | 0.001 | 0 | 0.238 | 0.177 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0.0183 | 0.0034 | 10 | 10 | 0 | 0.004 | 0.0004 | 0.001 | 0 | 0.237 | 0.176 |
| `78208b6` | 2026-10-05 | 0/5 | 0.0126 | 0.0023 | 6 | 6 | 0 | 0.002 | 0.0003 | 0.001 | 0 | 0.205 | 0.16 |
| `124ae67` | 2026-10-05 | 0/5 | 0.013 | 0.0022 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 0 | 0.205 | 0.16 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.0134 | 0.0023 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 0 | 0.24 | 0.195 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.0132 | 0.0023 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 0 | 0.239 | 0.194 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0133 | 0.0023 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 0 | 0.239 | 0.195 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0136 | 0.0023 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.001 | 0 | 0.239 | 0.194 |
| `09db5d1` | 2026-10-06 | 0/5 | 0.0133 | 0.0025 | 6 | 6 | 0 | 0.001 | 0.0002 | 0.001 | 0 | 0.243 | 0.199 |
| `528b490` | 2026-10-06 | 0/2 | 0.0147 | 0.0027 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 0 | 0.243 | 0.199 |
| `45106e9` | 2026-10-09 | 0/5 | 0.0134 | 0.0025 | 6 | 6 | 0 | 0.002 | 0.0003 | 0.001 | 0 | 0.244 | 0.199 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0137 | 0.0025 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 0 | 0.244 | 0.199 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0.0137 | 0.0025 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 0 | 0.244 | 0.2 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.0135 | 0.0025 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 0 | 0.244 | 0.199 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.0136 | 0.0025 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 0 | 0.244 | 0.199 |
| `94b675a` | 2026-10-09 | 0/5 | 0.0135 | 0.0025 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 0 | 0.243 | 0.199 |
| `2865189` | 2026-10-20 | 0/5 | 0.0132 | 0.0025 | 6 | 6 | 0 | 0.001 | 0.0002 | 0.001 | 0 | 0.244 | 0.199 |
| `0036d3b` | 2026-10-30 | 0/5 | 0.0136 | 0.0025 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 0 | 0.244 | 0.199 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0134 | 0.0025 | 6 | 6 | 0 | 0.002 | 0.0003 | 0.001 | 0 | 0.244 | 0.199 |
| `da01bef` | 2026-11-02 | 0/5 | 0.0134 | 0.0025 | 6 | 6 | 0 | 0.002 | 0.0003 | 0.001 | 0 | 0.244 | 0.199 |
| `29a9106` | 2026-11-02 | 0/5 | 0.0135 | 0.0025 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 0 | 0.244 | 0.199 |
| `48375c8` | 2026-11-02 | 0/5 | 0.0138 | 0.0025 | 6 | 6 | 0 | 0.002 | 0.0003 | 0.001 | 0 | 0.244 | 0.199 |
| `b906a21` | 2026-11-02 | 0/2 | 0.014 | 0.0025 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.001 | 0 | 0.244 | 0.199 |
| `b706282` | 2026-11-02 | 0/5 | 0.0134 | 0.0025 | 6 | 6 | 0 | 0.001 | 0.0002 | 0.001 | 0 | 0.245 | 0.199 |
| `e61af05` | 2026-11-03 | 0/5 | 0.0137 | 0.0027 | 6 | 6 | 0 | 0.001 | 0.0002 | 0.001 | 0 | 0.247 | 0.202 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0.052 | 0.0029 | 23 | 20 | 3 | 0.01 | 0.0004 | 0.001 | 0 | 0.816 | 0.586 |
| `be6edc7` | 2026-11-09 | 0/5 | 0.0523 | 0.0029 | 23 | 20 | 3 | 0.01 | 0.0004 | 0.001 | 0 | 0.816 | 0.586 |
| `561bba1` | 2026-11-09 | 0/5 | 0.0545 | 0.0029 | 23 | 20 | 3 | 0.009 | 0.0004 | 0.001 | 0 | 2.65 | 2.42 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0.0551 | 0.003 | 23 | 20 | 3 | 0.011 | 0.0005 | 0.001 | 0 | 2.65 | 2.42 |
| `72ac1e6` | 2026-11-10 | 0/5 | 0.0548 | 0.0029 | 23 | 20 | 3 | 0.009 | 0.0004 | 0.001 | 0 | 2.65 | 2.42 |
| `0190b2b` | 2026-11-10 | 0/5 | 0.0551 | 0.003 | 23 | 20 | 3 | 0.008 | 0.0003 | 0.001 | 0 | 2.65 | 2.42 |
| `725d165` | 2026-11-10 | 0/2 | 0.0556 | 0.0031 | 23 | 20 | 3 | 0.013 | 0.0006 | 0.001 | 0 | 2.65 | 2.42 |
| `9d2b77c` | 2026-11-10 | 0/5 | 0.0561 | 0.003 | 23 | 20 | 3 | 0.009 | 0.0004 | 0.001 | 0 | 0.817 | 0.588 |
| `fe9d8f1` | 2026-11-23 | 0/5 | 0.0561 | 0.003 | 23 | 20 | 3 | 0.009 | 0.0004 | 0.001 | 0 | 0.819 | 0.589 |
| `50acfac` | 2026-11-23 | 0/2 | 0.0555 | 0.0031 | 23 | 20 | 3 | 0.01 | 0.0004 | 0.001 | 0 | 0.816 | 0.587 |
| `63c714a` | 2026-12-10 | 0/5 | 0.0561 | 0.0031 | 23 | 20 | 3 | 0.006 | 0.0003 | 0.001 | 0 | 0.818 | 0.588 |
| `e6f50ac` | 2026-12-10 | 0/5 | 0.0573 | 0.0031 | 23 | 20 | 3 | 0.011 | 0.0005 | 0.001 | 0 | 0.818 | 0.588 |
| `287be7d` | 2026-12-10 | 0/5 | 0.0566 | 0.0031 | 23 | 20 | 3 | 0.008 | 0.0003 | 0.001 | 0 | 0.818 | 0.588 |
| `69c938b` | 2026-12-15 | 0/5 | 0.0567 | 0.0031 | 23 | 20 | 3 | 0.011 | 0.0005 | 0.001 | 0 | 0.819 | 0.588 |
| `eed76db` | 2026-12-15 | 0/2 | 0.0558 | 0.003 | 23 | 20 | 3 | 0.01 | 0.0004 | 0.001 | 0 | 0.819 | 0.589 |
| `7770bef` | 2026-12-15 | 0/5 | 0.057 | 0.003 | 23 | 20 | 3 | 0.007 | 0.0003 | 0.001 | 0 | 0.816 | 0.587 |
| `d9c19fc` | 2026-12-15 | 0/5 | 0.0563 | 0.0031 | 23 | 20 | 3 | 0.009 | 0.0004 | 0.001 | 0 | 0.818 | 0.588 |
| `0ee34aa` | 2026-12-20 | 0/5 | 0.0574 | 0.003 | 23 | 20 | 3 | 0.008 | 0.0003 | 0.001 | 0 | 0.817 | 0.587 |
| `5f55e1f` | 2026-12-20 | 0/5 | 0.0575 | 0.0031 | 23 | 20 | 3 | 0.007 | 0.0003 | 0.001 | 0 | 0.817 | 0.588 |
| `758fc2d` | 2026-12-20 | 0/5 | 0.0585 | 0.0032 | 23 | 20 | 3 | 0.009 | 0.0004 | 0.001 | 0 | 0.832 | 0.603 |
| `de79529` | 2026-12-20 | 0/2 | 0.06 | 0.0031 | 23 | 20 | 3 | 0.01 | 0.0004 | 0.001 | 0 | 0.832 | 0.603 |

### `test_ac6_001_tope_de_reservas_por_usuario`

| Campo | Valor |
| --- | --- |
| Salud | 0/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | - |
| Repeticiones PASSED (última ejecución) | 0/2 |
| Caso de prueba | [AC6-001] |
| Archivo de implementación | src/configuracion/tests/test_panel_de_administrador.py |
| Criterio de aceptación | AC6: Otros parámetros configurables |
| Descripción del criterio | ¿Qué más debe ser configurable? Candidatos sin definir: tope de reservas por usuario, duración mínima de una reserva, periodicidad con que se resuelven las solicitudes. |
| Descripción del caso de prueba | Tope de reservas por usuario (verificar que el tope de reservas por usuario tiene un valor por defecto, se puede editar y se aplica a las solicitudes nuevas) |
| Nota | Marcado `@pytest.mark.decision_pendiente`: candidato del AC6 sin definir (ADR-G-06). No existe el parámetro. Se prueba como un tope de solicitudes, distinto del tope mensual de bloques, porque ese ya lo prueban AC2-001 (valor por defecto), AC2-002 (edición) y AC7-001 (cómo se aplica, ADR-G-04). Si el equipo decide que es el mismo tope (ADR-04-02), este caso no mide nada propio y se retira. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0 | - | - | - | - | - | - | 0 |
| Verificación | 0 | - | - | - | - | - | - | 0 |
| Consultas DB | 0 | - | - | - | - | - | - | 0 |
| Lectura | 0 | - | - | - | - | - | - | 0 |
| Escritura | 0 | - | - | - | - | - | - | 0 |
| T. DB total | 0 | - | - | - | - | - | - | 0 |
| T. DB prom. | 0 | - | - | - | - | - | - | 0 |
| Consulta lenta | 0 | - | - | - | - | - | - | 0 |
| Duplicadas (abs.) | 0 | - | - | - | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0 | - | - | - | - | - | - | 0 |
| Mem. final | 0 | - | - | - | - | - | - | 0 |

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
| `dc057b4` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-10-06 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-10-06 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-10-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `da01bef` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `29a9106` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `48375c8` | 2026-11-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b906a21` | 2026-11-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b706282` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `e61af05` | 2026-11-03 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `be6edc7` | 2026-11-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `561bba1` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `d7a12ff` | 2026-11-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `72ac1e6` | 2026-11-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0190b2b` | 2026-11-10 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `725d165` | 2026-11-10 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9d2b77c` | 2026-11-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fe9d8f1` | 2026-11-23 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `50acfac` | 2026-11-23 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `63c714a` | 2026-12-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `e6f50ac` | 2026-12-10 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `287be7d` | 2026-12-10 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `69c938b` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `eed76db` | 2026-12-15 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7770bef` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `d9c19fc` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0ee34aa` | 2026-12-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f55e1f` | 2026-12-20 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `758fc2d` | 2026-12-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `de79529` | 2026-12-20 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

### `test_ac6_002_duracion_minima_de_una_reserva`

| Campo | Valor |
| --- | --- |
| Salud | 0/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | - |
| Repeticiones PASSED (última ejecución) | 0/2 |
| Caso de prueba | [AC6-002] |
| Archivo de implementación | src/configuracion/tests/test_panel_de_administrador.py |
| Criterio de aceptación | AC6: Otros parámetros configurables |
| Descripción del criterio | ¿Qué más debe ser configurable? Candidatos sin definir: tope de reservas por usuario, duración mínima de una reserva, periodicidad con que se resuelven las solicitudes. |
| Descripción del caso de prueba | Duración mínima de una reserva (comprobar que se puede definir una duración mínima de reserva y que se aplica al solicitar) |
| Nota | Marcado `@pytest.mark.decision_pendiente`: candidato del AC6 sin definir. No existe el parámetro. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0 | - | - | - | - | - | - | 0 |
| Verificación | 0 | - | - | - | - | - | - | 0 |
| Consultas DB | 0 | - | - | - | - | - | - | 0 |
| Lectura | 0 | - | - | - | - | - | - | 0 |
| Escritura | 0 | - | - | - | - | - | - | 0 |
| T. DB total | 0 | - | - | - | - | - | - | 0 |
| T. DB prom. | 0 | - | - | - | - | - | - | 0 |
| Consulta lenta | 0 | - | - | - | - | - | - | 0 |
| Duplicadas (abs.) | 0 | - | - | - | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0 | - | - | - | - | - | - | 0 |
| Mem. final | 0 | - | - | - | - | - | - | 0 |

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
| `dc057b4` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-10-06 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-10-06 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-10-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `da01bef` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `29a9106` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `48375c8` | 2026-11-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b906a21` | 2026-11-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b706282` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `e61af05` | 2026-11-03 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `be6edc7` | 2026-11-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `561bba1` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `d7a12ff` | 2026-11-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `72ac1e6` | 2026-11-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0190b2b` | 2026-11-10 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `725d165` | 2026-11-10 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9d2b77c` | 2026-11-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fe9d8f1` | 2026-11-23 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `50acfac` | 2026-11-23 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `63c714a` | 2026-12-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `e6f50ac` | 2026-12-10 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `287be7d` | 2026-12-10 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `69c938b` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `eed76db` | 2026-12-15 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7770bef` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `d9c19fc` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0ee34aa` | 2026-12-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f55e1f` | 2026-12-20 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `758fc2d` | 2026-12-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `de79529` | 2026-12-20 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

### `test_ac6_003_periodicidad_de_resolucion`

| Campo | Valor |
| --- | --- |
| Salud | 0/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | - |
| Repeticiones PASSED (última ejecución) | 0/2 |
| Caso de prueba | [AC6-003] |
| Archivo de implementación | src/configuracion/tests/test_panel_de_administrador.py |
| Criterio de aceptación | AC6: Otros parámetros configurables |
| Descripción del criterio | ¿Qué más debe ser configurable? Candidatos sin definir: tope de reservas por usuario, duración mínima de una reserva, periodicidad con que se resuelven las solicitudes. |
| Descripción del caso de prueba | Periodicidad de resolución de las solicitudes (verificar que se puede ajustar cada cuánto se resuelven las solicitudes y que el sistema la respeta) |
| Nota | Marcado `@pytest.mark.decision_pendiente`: candidato del AC6 sin definir. No existe el parámetro. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0 | - | - | - | - | - | - | 0 |
| Verificación | 0 | - | - | - | - | - | - | 0 |
| Consultas DB | 0 | - | - | - | - | - | - | 0 |
| Lectura | 0 | - | - | - | - | - | - | 0 |
| Escritura | 0 | - | - | - | - | - | - | 0 |
| T. DB total | 0 | - | - | - | - | - | - | 0 |
| T. DB prom. | 0 | - | - | - | - | - | - | 0 |
| Consulta lenta | 0 | - | - | - | - | - | - | 0 |
| Duplicadas (abs.) | 0 | - | - | - | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0 | - | - | - | - | - | - | 0 |
| Mem. final | 0 | - | - | - | - | - | - | 0 |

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
| `dc057b4` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `124ae67` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `73fdaab` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `c199a04` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9e699cd` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `09db5d1` | 2026-10-06 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `528b490` | 2026-10-06 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `45106e9` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `27d62e3` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5980ffd` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `94b675a` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2865189` | 2026-10-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `da01bef` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `29a9106` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `48375c8` | 2026-11-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b906a21` | 2026-11-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b706282` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `e61af05` | 2026-11-03 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `be6edc7` | 2026-11-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `561bba1` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `d7a12ff` | 2026-11-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `72ac1e6` | 2026-11-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0190b2b` | 2026-11-10 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `725d165` | 2026-11-10 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `9d2b77c` | 2026-11-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `fe9d8f1` | 2026-11-23 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `50acfac` | 2026-11-23 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `63c714a` | 2026-12-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `e6f50ac` | 2026-12-10 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `287be7d` | 2026-12-10 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `69c938b` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `eed76db` | 2026-12-15 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `7770bef` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `d9c19fc` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `0ee34aa` | 2026-12-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `5f55e1f` | 2026-12-20 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `758fc2d` | 2026-12-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `de79529` | 2026-12-20 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

### `test_ac7_001_limite_de_bloques_por_persona`

| Campo | Valor |
| --- | --- |
| Salud | 0/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | - |
| Repeticiones PASSED (última ejecución) | 0/2 |
| Caso de prueba | [AC7-001] |
| Archivo de implementación | src/configuracion/tests/test_panel_de_administrador.py |
| Criterio de aceptación | AC7: Límite de bloques por oficina y por persona |
| Descripción del criterio | limite de bloques por oficina y persona. La oficina es el área académica (US-05). Los límites por persona y por área se cuentan por mes calendario, sumando las solicitudes pendientes y las aceptadas; la solicitud que los supera se registra y llega marcada al validador. La solicitud con más bloques que el máximo por solicitud se rechaza en el servidor. |
| Descripción del caso de prueba | Límite de bloques por persona (confirmar que se puede configurar cuántos bloques puede pedir una persona en el mes calendario y que la solicitud que lo excede se registra y llega marcada al validador) |
| Nota | Pendiente de implementación: el tope mensual por persona se guarda, pero la solicitud que lo supera no llega marcada al validador como promete el panel de Reglas. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0 | - | - | - | - | - | - | 0 |
| Verificación | 0 | - | - | - | - | - | - | 0 |
| Consultas DB | 0 | - | - | - | - | - | - | 0 |
| Lectura | 0 | - | - | - | - | - | - | 0 |
| Escritura | 0 | - | - | - | - | - | - | 0 |
| T. DB total | 0 | - | - | - | - | - | - | 0 |
| T. DB prom. | 0 | - | - | - | - | - | - | 0 |
| Consulta lenta | 0 | - | - | - | - | - | - | 0 |
| Duplicadas (abs.) | 0 | - | - | - | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.00243 | - | - | - | - | - | - | 0 |
| Mem. final | 0.00119 | - | - | - | - | - | - | 0 |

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
| `dc057b4` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `23d383d` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `78208b6` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `124ae67` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `73fdaab` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `c199a04` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `9e699cd` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `09db5d1` | 2026-10-06 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `528b490` | 2026-10-06 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `45106e9` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `27d62e3` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `5980ffd` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `94b675a` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `2865189` | 2026-10-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `da01bef` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `29a9106` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `48375c8` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `b906a21` | 2026-11-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `b706282` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `e61af05` | 2026-11-03 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `be6edc7` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `561bba1` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `72ac1e6` | 2026-11-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `0190b2b` | 2026-11-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `725d165` | 2026-11-10 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `9d2b77c` | 2026-11-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `fe9d8f1` | 2026-11-23 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `50acfac` | 2026-11-23 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `63c714a` | 2026-12-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `e6f50ac` | 2026-12-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `287be7d` | 2026-12-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `69c938b` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `eed76db` | 2026-12-15 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `7770bef` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `d9c19fc` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `0ee34aa` | 2026-12-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `5f55e1f` | 2026-12-20 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `758fc2d` | 2026-12-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |
| `de79529` | 2026-12-20 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00119 |

### `test_ac7_002_limite_de_bloques_por_oficina`

| Campo | Valor |
| --- | --- |
| Salud | 0/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | - |
| Repeticiones PASSED (última ejecución) | 0/2 |
| Caso de prueba | [AC7-002] |
| Archivo de implementación | src/configuracion/tests/test_panel_de_administrador.py |
| Criterio de aceptación | AC7: Límite de bloques por oficina y por persona |
| Descripción del criterio | limite de bloques por oficina y persona. La oficina es el área académica (US-05). Los límites por persona y por área se cuentan por mes calendario, sumando las solicitudes pendientes y las aceptadas; la solicitud que los supera se registra y llega marcada al validador. La solicitud con más bloques que el máximo por solicitud se rechaza en el servidor. |
| Descripción del caso de prueba | Límite de bloques por oficina (verificar que se puede configurar un límite mensual de bloques por área académica que suma las solicitudes pendientes y aceptadas de todas sus personas, y que la que lo excede llega marcada al validador) |
| Nota | Pendiente de implementación: no existe un límite de bloques por área. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0001 | - | - | - | - | - | - | 0 |
| Verificación | 0 | - | - | - | - | - | - | 0 |
| Consultas DB | 0 | - | - | - | - | - | - | 0 |
| Lectura | 0 | - | - | - | - | - | - | 0 |
| Escritura | 0 | - | - | - | - | - | - | 0 |
| T. DB total | 0 | - | - | - | - | - | - | 0 |
| T. DB prom. | 0 | - | - | - | - | - | - | 0 |
| Consulta lenta | 0 | - | - | - | - | - | - | 0 |
| Duplicadas (abs.) | 0 | - | - | - | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.00243 | - | - | - | - | - | - | 0 |
| Mem. final | 0.00118 | - | - | - | - | - | - | 0 |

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
| `dc057b4` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00118 |
| `23d383d` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00118 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00118 |
| `78208b6` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00118 |
| `124ae67` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00118 |
| `73fdaab` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00118 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00118 |
| `c199a04` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00118 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00118 |
| `09db5d1` | 2026-10-06 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00118 |
| `528b490` | 2026-10-06 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00118 |
| `45106e9` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00118 |
| `27d62e3` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00118 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00118 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00118 |
| `5980ffd` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00118 |
| `94b675a` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00118 |
| `2865189` | 2026-10-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00118 |
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00118 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00118 |
| `da01bef` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00118 |
| `29a9106` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00118 |
| `48375c8` | 2026-11-02 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00118 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00118 |
| `b706282` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00118 |
| `e61af05` | 2026-11-03 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00118 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00118 |
| `be6edc7` | 2026-11-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00118 |
| `561bba1` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00118 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00118 |
| `72ac1e6` | 2026-11-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00118 |
| `0190b2b` | 2026-11-10 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00118 |
| `725d165` | 2026-11-10 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00118 |
| `9d2b77c` | 2026-11-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00118 |
| `fe9d8f1` | 2026-11-23 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00118 |
| `50acfac` | 2026-11-23 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00118 |
| `63c714a` | 2026-12-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00118 |
| `e6f50ac` | 2026-12-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00118 |
| `287be7d` | 2026-12-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00118 |
| `69c938b` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00118 |
| `eed76db` | 2026-12-15 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00118 |
| `7770bef` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00118 |
| `d9c19fc` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00118 |
| `0ee34aa` | 2026-12-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00118 |
| `5f55e1f` | 2026-12-20 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00118 |
| `758fc2d` | 2026-12-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00118 |
| `de79529` | 2026-12-20 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00243 | 0.00118 |

### `test_ac7_003_limite_de_bloques_por_solicitud`

| Campo | Valor |
| --- | --- |
| Salud | 0/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | - |
| Repeticiones PASSED (última ejecución) | 0/2 |
| Caso de prueba | [AC7-003] |
| Archivo de implementación | src/configuracion/tests/test_panel_de_administrador.py |
| Criterio de aceptación | AC7: Límite de bloques por oficina y por persona |
| Descripción del criterio | limite de bloques por oficina y persona. La oficina es el área académica (US-05). Los límites por persona y por área se cuentan por mes calendario, sumando las solicitudes pendientes y las aceptadas; la solicitud que los supera se registra y llega marcada al validador. La solicitud con más bloques que el máximo por solicitud se rechaza en el servidor. |
| Descripción del caso de prueba | Límite de bloques por solicitud (asegurar que una solicitud con más bloques que el máximo configurado se rechaza en el servidor, aunque se manipule el formulario) |
| Nota | El máximo por solicitud se rechaza en el servidor y los topes mensuales se marcan (ADR-G-04). El texto del panel de Reglas todavía dice que la solicitud sobre el máximo «llega marcada». Quien implemente el rechazo agrega aquí el texto literal del error. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0211 | - | - | - | - | - | - | 0 |
| Verificación | 0.0005 | - | - | - | - | - | - | 0 |
| Consultas DB | 16 | - | - | - | - | - | - | 0 |
| Lectura | 15 | - | - | - | - | - | - | 0 |
| Escritura | 1 | - | - | - | - | - | - | 0 |
| T. DB total | 0.008 | - | - | - | - | - | - | 0 |
| T. DB prom. | 0.0005 | - | - | - | - | - | - | 0 |
| Consulta lenta | 0.001 | - | - | - | - | - | - | 0 |
| Duplicadas (abs.) | 1 | - | - | - | ≤2 | Absoluta | 1 | 100 |
| Mem. peak | 0.511 | - | - | - | - | - | - | 0 |
| Mem. final | 0.115 | - | - | - | - | - | - | 0 |

```text
AssertionError: El paso 1 aceptó 3 bloques con un máximo de 2 (respuesta 302)
```

#### Observaciones QA

| Prioridad | Comentario |
| --- | --- |
| Alta | Defecto real en `main` (`d9c19fc`): el máximo de bloques por solicitud no se aplica. Con el máximo en 2, una solicitud de 3 bloques se registra completa y queda pendiente.<br>Causa: `max_bloques_solicitud` solo se lee dentro de `configuracion`; ninguna vista, formulario, plantilla ni script de `solicitudes` lo consulta, y la interfaz tampoco limita la selección.<br>Corrección: rechazar en el servidor (paso 1 del asistente y guardado de la solicitud) la selección con más bloques que el máximo, como pide ADR-G-04. Corregir también el texto del formulario de Reglas y el comentario de `Parametros`, que dicen que el máximo "marca" la solicitud.<br>Impacto: AC7 no se cumple y no hace falta manipular la petición para superarlo. |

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
| `dc057b4` | 2026-10-04 | 0/5 | 0.0163 | 0.0004 | 14 | 13 | 1 | 0.006 | 0.0004 | 0.001 | 0 | 0.444 | 0.11 |
| `23d383d` | 2026-10-04 | 0/5 | 0.0172 | 0.0004 | 14 | 13 | 1 | 0.008 | 0.0006 | 0.001 | 0 | 0.447 | 0.113 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0.0171 | 0.0004 | 14 | 13 | 1 | 0.006 | 0.0004 | 0.001 | 0 | 0.446 | 0.112 |
| `78208b6` | 2026-10-05 | 0/5 | 0.015 | 0.0004 | 12 | 11 | 1 | 0.006 | 0.0005 | 0.001 | 0 | 0.432 | 0.109 |
| `124ae67` | 2026-10-05 | 0/5 | 0.0157 | 0.0004 | 12 | 11 | 1 | 0.006 | 0.0005 | 0.001 | 0 | 0.435 | 0.112 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.0156 | 0.0004 | 12 | 11 | 1 | 0.006 | 0.0005 | 0.001 | 0 | 0.435 | 0.112 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.0154 | 0.0004 | 12 | 11 | 1 | 0.005 | 0.0004 | 0.001 | 0 | 0.436 | 0.113 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0161 | 0.0004 | 12 | 11 | 1 | 0.01 | 0.0008 | 0.001 | 0 | 0.434 | 0.111 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0161 | 0.0004 | 12 | 11 | 1 | 0.009 | 0.0008 | 0.001 | 0 | 0.436 | 0.113 |
| `09db5d1` | 2026-10-06 | 0/5 | 0.0155 | 0.0004 | 12 | 11 | 1 | 0.006 | 0.0005 | 0.001 | 0 | 0.436 | 0.112 |
| `528b490` | 2026-10-06 | 0/2 | 0.016 | 0.0005 | 12 | 11 | 1 | 0.008 | 0.0007 | 0.001 | 0 | 0.436 | 0.112 |
| `45106e9` | 2026-10-09 | 0/5 | 0.0153 | 0.0004 | 12 | 11 | 1 | 0.005 | 0.0004 | 0.001 | 0 | 0.437 | 0.113 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.016 | 0.0005 | 12 | 11 | 1 | 0.007 | 0.0006 | 0.001 | 0 | 0.436 | 0.112 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0.016 | 0.0004 | 12 | 11 | 1 | 0.009 | 0.0008 | 0.001 | 0 | 0.437 | 0.113 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.0161 | 0.0004 | 12 | 11 | 1 | 0.008 | 0.0007 | 0.001 | 0 | 0.435 | 0.111 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.015 | 0.0004 | 12 | 11 | 1 | 0.005 | 0.0004 | 0.001 | 0 | 0.435 | 0.111 |
| `94b675a` | 2026-10-09 | 0/5 | 0.0153 | 0.0004 | 12 | 11 | 1 | 0.005 | 0.0004 | 0.001 | 0 | 0.436 | 0.112 |
| `2865189` | 2026-10-20 | 0/5 | 0.0167 | 0.0004 | 13 | 12 | 1 | 0.006 | 0.0005 | 0.001 | 0 | 0.438 | 0.114 |
| `0036d3b` | 2026-10-30 | 0/5 | 0.0164 | 0.0004 | 13 | 12 | 1 | 0.006 | 0.0005 | 0.001 | 0 | 0.439 | 0.114 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.018 | 0.0004 | 14 | 13 | 1 | 0.009 | 0.0006 | 0.001 | 0 | 0.441 | 0.116 |
| `da01bef` | 2026-11-02 | 0/5 | 0.0179 | 0.0004 | 14 | 13 | 1 | 0.006 | 0.0004 | 0.001 | 0 | 0.437 | 0.112 |
| `29a9106` | 2026-11-02 | 0/5 | 0.0173 | 0.0004 | 14 | 13 | 1 | 0.006 | 0.0004 | 0.001 | 0 | 0.435 | 0.11 |
| `48375c8` | 2026-11-02 | 0/5 | 0.0178 | 0.0004 | 14 | 13 | 1 | 0.006 | 0.0004 | 0.001 | 0 | 0.437 | 0.111 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0181 | 0.0004 | 14 | 13 | 1 | 0.012 | 0.0009 | 0.001 | 0 | 0.436 | 0.11 |
| `b706282` | 2026-11-02 | 0/5 | 0.0179 | 0.0004 | 14 | 13 | 1 | 0.008 | 0.0006 | 0.001 | 0 | 0.435 | 0.109 |
| `e61af05` | 2026-11-03 | 0/5 | 0.0178 | 0.0004 | 14 | 13 | 1 | 0.006 | 0.0004 | 0.001 | 0 | 0.435 | 0.109 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0.0177 | 0.0004 | 14 | 13 | 1 | 0.007 | 0.0005 | 0.001 | 0 | 0.436 | 0.11 |
| `be6edc7` | 2026-11-09 | 0/5 | 0.0176 | 0.0004 | 14 | 13 | 1 | 0.007 | 0.0005 | 0.001 | 0 | 0.435 | 0.109 |
| `561bba1` | 2026-11-09 | 0/5 | 0.02 | 0.0004 | 14 | 13 | 1 | 0.007 | 0.0005 | 0.001 | 0 | 2.27 | 1.94 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0.0195 | 0.0004 | 14 | 13 | 1 | 0.006 | 0.0004 | 0.001 | 0 | 2.27 | 1.94 |
| `72ac1e6` | 2026-11-10 | 0/5 | 0.0182 | 0.0004 | 14 | 13 | 1 | 0.006 | 0.0004 | 0.001 | 0 | 0.436 | 0.11 |
| `0190b2b` | 2026-11-10 | 0/5 | 0.018 | 0.0004 | 14 | 13 | 1 | 0.007 | 0.0005 | 0.001 | 0 | 0.435 | 0.11 |
| `725d165` | 2026-11-10 | 0/2 | 0.0176 | 0.0004 | 14 | 13 | 1 | 0.004 | 0.0003 | 0.001 | 0 | 0.436 | 0.11 |
| `9d2b77c` | 2026-11-10 | 0/5 | 0.0173 | 0.0004 | 14 | 13 | 1 | 0.002 | 0.0001 | 0.001 | 0 | 0.437 | 0.111 |
| `fe9d8f1` | 2026-11-23 | 0/5 | 0.0171 | 0.0004 | 14 | 13 | 1 | 0.005 | 0.0004 | 0.001 | 0 | 0.435 | 0.109 |
| `50acfac` | 2026-11-23 | 0/2 | 0.0181 | 0.0004 | 14 | 13 | 1 | 0.01 | 0.0007 | 0.001 | 0 | 0.436 | 0.11 |
| `63c714a` | 2026-12-10 | 0/5 | 0.0183 | 0.0004 | 14 | 13 | 1 | 0.006 | 0.0004 | 0.001 | 0 | 0.437 | 0.111 |
| `e6f50ac` | 2026-12-10 | 0/5 | 0.0184 | 0.0004 | 14 | 13 | 1 | 0.005 | 0.0004 | 0.001 | 0 | 0.437 | 0.111 |
| `287be7d` | 2026-12-10 | 0/5 | 0.0179 | 0.0004 | 14 | 13 | 1 | 0.004 | 0.0003 | 0.001 | 0 | 0.435 | 0.11 |
| `69c938b` | 2026-12-15 | 0/5 | 0.0182 | 0.0005 | 14 | 13 | 1 | 0.007 | 0.0005 | 0.001 | 0 | 0.438 | 0.112 |
| `eed76db` | 2026-12-15 | 0/2 | 0.0188 | 0.0005 | 14 | 13 | 1 | 0.008 | 0.0006 | 0.001 | 0 | 0.436 | 0.111 |
| `7770bef` | 2026-12-15 | 0/5 | 0.0206 | 0.0005 | 15 | 14 | 1 | 0.008 | 0.0005 | 0.001 | 0 | 0.51 | 0.114 |
| `d9c19fc` | 2026-12-15 | 0/5 | 0.0205 | 0.0004 | 15 | 14 | 1 | 0.005 | 0.0003 | 0.001 | 0 | 0.51 | 0.114 |
| `0ee34aa` | 2026-12-20 | 0/5 | 0.0208 | 0.0005 | 15 | 14 | 1 | 0.005 | 0.0003 | 0.001 | 0 | 0.51 | 0.113 |
| `5f55e1f` | 2026-12-20 | 0/5 | 0.0208 | 0.0004 | 15 | 14 | 1 | 0.007 | 0.0005 | 0.001 | 0 | 0.51 | 0.114 |
| `758fc2d` | 2026-12-20 | 0/5 | 0.0213 | 0.0005 | 16 | 15 | 1 | 0.005 | 0.0003 | 0.001 | 1 | 0.512 | 0.115 |
| `de79529` | 2026-12-20 | 0/2 | 0.0211 | 0.0005 | 16 | 15 | 1 | 0.008 | 0.0005 | 0.001 | 1 | 0.511 | 0.115 |
