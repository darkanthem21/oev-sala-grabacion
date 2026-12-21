# Informe de salud de métricas

| Campo | Valor |
| --- | --- |
| Historia de usuario | US-07: Panel de validación de solicitudes |
| Último commit | de79529 |
| Criterios de aceptación | 6 |
| Fecha del último commit | 2026-12-20 02:55:57 |
| Ejecución de sus tests | 2026-12-20 23:13:24 |
| Tests incluidos | 32 |
| Commits analizados | 66 |
| Referencia de puntuación | Mediana |
| Informe generado | 20-12-2026, 11:30:20 p. m. |

---

## Resumen general de los tests

| Campo | Valor |
| --- | --- |
| Salud global | 86/100 |
| Omitidos | 0 |
| Excluidos por etiqueta | 0 |
| Sin ejecuciones | 0 |

### Consultas duplicadas (top 10)

| # | Test | Duplicadas | Score | Máx. hist. |
| --- | --- | --- | --- | --- |
| 1 | test_ac6_001_solicitud_nueva_sin_aprobacion_automatica | 17 | 0 | 17 |
| 2 | test_ac6_002_aprobacion_forzada_desde_el_envio | 17 | 0 | 17 |
| 3 | test_ac1_004_acceso_restringido | 2 | 100 | 3 |
| 4 | test_ac4_003_motivo_comunicado_al_solicitante | 2 | 100 | 2 |
| 5 | test_ac4_004_motivo_solo_al_solicitante_correspondiente | 2 | 100 | 2 |
| 6 | test_ac1_001_datos_de_cada_solicitud_pendiente | 1 | 100 | 1 |
| 7 | test_ac1_002_solo_solicitudes_pendientes | 1 | 100 | 1 |
| 8 | test_ac1_003_ninguna_pendiente_fuera_de_alcance | 1 | 100 | 1 |
| 9 | test_ac1_005_robustez_ante_caracteres_maliciosos | 1 | 100 | 1 |
| 10 | test_ac2_001_competencia_por_el_mismo_bloque | 1 | 100 | 1 |

### Observaciones QA (top 5)

| Test | Prioridad | Comentario |
| --- | --- | --- |
| ac6_003_solicitud_sin_resolver_al_llegar_su_fecha | Alta | Funcionalidad que el criterio exige y no está implementada: las solicitudes pendientes no vencen. Con el reloj fijado, las pendientes de ayer y de hoy siguen pendientes, y la de hoy sigue en la bandeja del validador; solo se pueden rechazar a mano.<br>Causa: ningún archivo de `src/` implementa el vencimiento. `recordar_confirmaciones` solo trabaja con las aceptadas, y `resolver` impide aprobar una solicitud con `fecha <= hoy`, pero no la rechaza.<br>Corrección: que la tarea programada rechace las pendientes cuya fecha llegó, con un motivo automático y sin validador, y las saque de la bandeja (ADR-07-03). Quien lo implemente escribe en el caso el texto literal del motivo; si va en otra tarea que `recordar_confirmaciones`, cambia el paso de Ejecución.<br>Impacto: AC6 no se cumple. Lo que sí se cumple es que ninguna solicitud se aprueba sola (aprobar una vencida responde `400`). |
| ac6_005_aviso_de_la_solicitud_vencida | Alta | Funcionalidad que el criterio exige y no está implementada: cuando una solicitud vence sin resolverse, el solicitante no recibe ningún correo, porque el vencimiento no existe.<br>Causa: la de AC6-003, ningún archivo de `src/` implementa el vencimiento.<br>Corrección: al vencer cada solicitud, enviar al solicitante un correo con el motivo automático guardado, con la misma tarea de AC6-003.<br>Impacto: el solicitante no se entera de que su solicitud no se atendió. |
| ac1_006_panel_en_fin_de_semana | Media | Defecto real en `main` (`d9c19fc`): si hoy es sábado o domingo y hay una solicitud pendiente fechada ese mismo fin de semana, `GET /validador/` responde `500` (`IndexError`). La misma pendiente en un día hábil no rompe el panel.<br>Causa: `cargar` (`solicitudes/validacion.py`) hace partir las semanas en la siguiente cuando hoy es fin de semana, pero toma la última de la pendiente más lejana con `fecha__gte=hoy`. Con una pendiente de este fin de semana la lista de semanas queda vacía y `semanas[-1]` falla (línea 61). Se llega a ese estado porque `Solicitud.clean` valida la fecha solo al crear y la administración de Django permite cambiarla.<br>Corrección: validar la fecha también al editar una solicitud, y que `cargar` tolere una lista de semanas vacía o tome las pendientes desde `primera`.<br>Impacto: solo se alcanza desde la administración, pero deja al validador sin panel todo el fin de semana. No hay pérdida de datos. |
| ac1_001_datos_de_cada_solicitud_pendiente | Baja | Costo evitable en `main` (`d9c19fc`): cada apertura del panel lee dos veces los bloqueos del mismo rango (`agenda_bloqueo`). Existe desde `6531049`.<br>Causa: `cargar` (`solicitudes/validacion.py`) llama a `_dias_bloqueados` (línea 83) y a `disponibilidad` (línea 78) con el mismo rango, y las dos repiten el mismo `SELECT`.<br>Corrección: leer los bloqueos una vez en `cargar` y pasárselos a las dos.<br>Impacto: una consulta menos por apertura del panel. No cambia lo que se muestra. |
| ac1_004_acceso_restringido | Baja | Defecto real en `main` (`d9c19fc`): el nombre de ruta `panel_validador` está registrado dos veces, en `/validador/` y en `/solicitar/validacion/`. `reverse("panel_validador")` devuelve solo una.<br>Causa: `oev/urls.py` (línea 17) y `solicitudes/urls.py` (línea 16) usan el mismo `name`.<br>Corrección: dejar una sola ruta del panel, o dar a la segunda un nombre propio.<br>Impacto: la segunda ruta queda viva sin un nombre con que enlazarla. AC1-004 recorre las dos mientras existan. |

### Evolución de ejecuciones por commit

| Commit | Fecha | Ejecutados |
| --- | --- | --- |
| `e940d8f` | 2026-08-31 | 32 |
| `53e9928` | 2026-09-08 | 32 |
| `f357707` | 2026-09-08 | 32 |
| `02652a7` | 2026-09-08 | 32 |
| `52134d7` | 2026-09-08 | 32 |
| `236d796` | 2026-09-08 | 32 |
| `812240f` | 2026-09-22 | 32 |
| `ee7f036` | 2026-09-22 | 32 |
| `47e7649` | 2026-09-22 | 32 |
| `435667d` | 2026-09-26 | 32 |
| `ca284f5` | 2026-09-26 | 32 |
| `7bb0010` | 2026-09-28 | 32 |
| `945a7bd` | 2026-09-28 | 32 |
| `283a6c6` | 2026-09-29 | 32 |
| `56b1819` | 2026-10-02 | 32 |
| `aacc396` | 2026-10-02 | 32 |
| `f6ba198` | 2026-10-03 | 32 |
| `c439918` | 2026-10-04 | 32 |
| `fb76168` | 2026-10-04 | 32 |
| `dc057b4` | 2026-10-04 | 32 |
| `23d383d` | 2026-10-04 | 32 |
| `b7b9a84` | 2026-10-04 | 32 |
| `78208b6` | 2026-10-05 | 32 |
| `124ae67` | 2026-10-05 | 32 |
| `73fdaab` | 2026-10-05 | 32 |
| `4ce86c7` | 2026-10-05 | 32 |
| `c199a04` | 2026-10-05 | 32 |
| `9e699cd` | 2026-10-05 | 32 |
| `09db5d1` | 2026-10-06 | 32 |
| `528b490` | 2026-10-06 | 32 |
| `45106e9` | 2026-10-09 | 32 |
| `27d62e3` | 2026-10-09 | 32 |
| `f8fdf0a` | 2026-10-09 | 32 |
| `5f0ab22` | 2026-10-09 | 32 |
| `5980ffd` | 2026-10-09 | 32 |
| `94b675a` | 2026-10-09 | 32 |
| `2865189` | 2026-10-20 | 32 |
| `0036d3b` | 2026-10-30 | 32 |
| `8d11c4c` | 2026-11-02 | 32 |
| `da01bef` | 2026-11-02 | 32 |
| `29a9106` | 2026-11-02 | 32 |
| `48375c8` | 2026-11-02 | 32 |
| `b906a21` | 2026-11-02 | 32 |
| `b706282` | 2026-11-02 | 32 |
| `e61af05` | 2026-11-03 | 32 |
| `2aa7fc9` | 2026-11-09 | 32 |
| `be6edc7` | 2026-11-09 | 32 |
| `561bba1` | 2026-11-09 | 32 |
| `d7a12ff` | 2026-11-09 | 32 |
| `72ac1e6` | 2026-11-10 | 32 |
| `0190b2b` | 2026-11-10 | 32 |
| `725d165` | 2026-11-10 | 32 |
| `9d2b77c` | 2026-11-10 | 32 |
| `fe9d8f1` | 2026-11-23 | 32 |
| `50acfac` | 2026-11-23 | 32 |
| `63c714a` | 2026-12-10 | 32 |
| `e6f50ac` | 2026-12-10 | 32 |
| `287be7d` | 2026-12-10 | 32 |
| `69c938b` | 2026-12-15 | 32 |
| `eed76db` | 2026-12-15 | 32 |
| `7770bef` | 2026-12-15 | 32 |
| `d9c19fc` | 2026-12-15 | 32 |
| `0ee34aa` | 2026-12-20 | 32 |
| `5f55e1f` | 2026-12-20 | 32 |
| `758fc2d` | 2026-12-20 | 32 |
| `de79529` | 2026-12-20 | 32 |

---

## Detalle por test

### `test_ac1_001_datos_de_cada_solicitud_pendiente`

| Campo | Valor |
| --- | --- |
| Salud | 90/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 09db5d1 (2026-10-06 00:14:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC1-001] |
| Archivo de implementación | src/solicitudes/tests/test_validacion_de_solicitudes.py |
| Criterio de aceptación | AC1: Listado de solicitudes pendientes |
| Descripción del criterio | La vista debe listar las solicitudes pendientes con solicitante, área académica, bloques y fecha pedidos, motivo y cantidad de personas. |
| Descripción del caso de prueba | Datos de cada solicitud pendiente (garantizar que el panel muestra, por cada solicitud pendiente, el solicitante, el área académica, la fecha, los bloques pedidos, el motivo y la cantidad de personas) |
| Nota | El panel del validador se dibuja en el navegador (Alpine) con los datos que el servidor entrega en `<script id="datos-panel">`. La prueba verifica ese contrato de datos; la presentación visual no la cubre pytest.<br><br>Ajuste de salud: El panel del validador carga los bloques por área en cada apertura. De los bloques por área de US-05 (`7770bef`) vienen `consultas_db` +1, `consultas_lectura` +1, `memoria_peak_mb` +80 KB, que no son de US-07. Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_50` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0308 | 0.0241 | 0.0277 | 0.0272 | 0.0277 | Mediana | 0.0308 | 100 |
| Verificación | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| Consultas DB | 15 | 11 | 14 | 13.4 | 14 | Mediana | 15 | 86 |
| Lectura | 15 | 11 | 14 | 13.4 | 14 | Mediana | 15 | 86 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.012 | 0.006 | 0.0095 | 0.00963 | 0.0095 | Mediana | 0.013 | 100 |
| T. DB prom. | 0.0008 | 0.0004 | 0.0007 | 0.000711 | 0.0007 | Mediana | 0.0009 | 100 |
| Consulta lenta | 0.002 | 0.002 | 0.002 | 0.002 | 0.002 | Mediana | 0.002 | 100 |
| Duplicadas (abs.) | 1 | 0 | 1 | 0.737 | ≤2 | Absoluta | 1 | 100 |
| Mem. peak | 0.62 | 0.5 | 0.522 | 0.681 | 0.522 | Mediana | 2.37 | 31 |
| Mem. final | 0.222 | 0.205 | 0.21 | 0.356 | 0.21 | Mediana | 2.05 | 93 |

#### Observaciones QA

| Prioridad | Comentario |
| --- | --- |
| Baja | Costo evitable en `main` (`d9c19fc`): cada apertura del panel lee dos veces los bloqueos del mismo rango (`agenda_bloqueo`). Existe desde `6531049`.<br>Causa: `cargar` (`solicitudes/validacion.py`) llama a `_dias_bloqueados` (línea 83) y a `disponibilidad` (línea 78) con el mismo rango, y las dos repiten el mismo `SELECT`.<br>Corrección: leer los bloqueos una vez en `cargar` y pasárselos a las dos.<br>Impacto: una consulta menos por apertura del panel. No cambia lo que se muestra. |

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
| `78208b6` | 2026-10-05 | 0/5 | 0.0137 | 0 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.412 | 0.137 |
| `124ae67` | 2026-10-05 | 0/5 | 0.0193 | 0 | 9 | 9 | 0 | 0.006 | 0.0007 | 0.002 | 0 | 0.447 | 0.176 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.0197 | 0 | 9 | 9 | 0 | 0.007 | 0.0008 | 0.002 | 0 | 0.452 | 0.176 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.0197 | 0 | 9 | 9 | 0 | 0.007 | 0.0008 | 0.002 | 0 | 0.452 | 0.176 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0197 | 0 | 9 | 9 | 0 | 0.006 | 0.0007 | 0.002 | 0 | 0.452 | 0.177 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0198 | 0 | 9 | 9 | 0 | 0.006 | 0.0007 | 0.002 | 0 | 0.453 | 0.177 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0241 | 0 | 11 | 11 | 0 | 0.008 | 0.0007 | 0.002 | 0 | 0.517 | 0.207 |
| `528b490` | 2026-10-06 | 3/3 | 0.0241 | 0 | 11 | 11 | 0 | 0.008 | 0.0007 | 0.002 | 0 | 0.518 | 0.208 |
| `45106e9` | 2026-10-09 | 3/3 | 0.0241 | 0 | 11 | 11 | 0 | 0.008 | 0.0007 | 0.002 | 0 | 0.518 | 0.208 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0241 | 0 | 11 | 11 | 0 | 0.008 | 0.0007 | 0.002 | 0 | 0.518 | 0.209 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0241 | 0 | 11 | 11 | 0 | 0.008 | 0.0007 | 0.002 | 0 | 0.519 | 0.209 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0241 | 0 | 11 | 11 | 0 | 0.008 | 0.0007 | 0.002 | 0 | 0.52 | 0.21 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0241 | 0 | 11 | 11 | 0 | 0.008 | 0.0007 | 0.002 | 0 | 0.519 | 0.209 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0244 | 0 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.519 | 0.209 |
| `2865189` | 2026-10-20 | 5/5 | 0.0241 | 0 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.516 | 0.206 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0244 | 0 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.519 | 0.209 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0267 | 0 | 14 | 14 | 0 | 0.006 | 0.0004 | 0.002 | 1 | 0.5 | 0.205 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0264 | 0 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.505 | 0.208 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0257 | 0 | 14 | 14 | 0 | 0.009 | 0.0006 | 0.002 | 1 | 0.508 | 0.208 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0257 | 0 | 14 | 14 | 0 | 0.009 | 0.0006 | 0.002 | 1 | 0.51 | 0.21 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0257 | 0 | 14 | 14 | 0 | 0.009 | 0.0006 | 0.002 | 1 | 0.508 | 0.207 |
| `b706282` | 2026-11-02 | 5/5 | 0.027 | 0 | 14 | 14 | 0 | 0.009 | 0.0006 | 0.002 | 1 | 0.511 | 0.208 |
| `e61af05` | 2026-11-03 | 5/5 | 0.0273 | 0 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.521 | 0.209 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0265 | 0 | 14 | 14 | 0 | 0.008 | 0.0006 | 0.002 | 1 | 0.522 | 0.21 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0275 | 0 | 14 | 14 | 0 | 0.012 | 0.0009 | 0.002 | 1 | 0.525 | 0.212 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0278 | 0 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 0.522 | 0.209 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0278 | 0 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.522 | 0.209 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0297 | 0 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 2.36 | 2.05 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0296 | 0 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 2.37 | 2.05 |
| `725d165` | 2026-11-10 | 3/3 | 0.0296 | 0 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 2.37 | 2.04 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0279 | 0 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 0.532 | 0.211 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0281 | 0 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 0.532 | 0.211 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0281 | 0 | 14 | 14 | 0 | 0.009 | 0.0006 | 0.002 | 1 | 0.532 | 0.211 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0282 | 0 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.533 | 0.212 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0283 | 0 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.533 | 0.212 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0283 | 0 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.533 | 0.211 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0286 | 0 | 14 | 14 | 0 | 0.007 | 0.0005 | 0.002 | 1 | 0.535 | 0.213 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0286 | 0 | 14 | 14 | 0 | 0.007 | 0.0005 | 0.002 | 1 | 0.533 | 0.212 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0303 | 0 | 15 | 15 | 0 | 0.011 | 0.0007 | 0.002 | 1 | 0.61 | 0.216 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0305 | 0 | 15 | 15 | 0 | 0.013 | 0.0009 | 0.002 | 1 | 0.608 | 0.214 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0306 | 0 | 15 | 15 | 0 | 0.012 | 0.0008 | 0.002 | 1 | 0.609 | 0.215 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.03 | 0 | 15 | 15 | 0 | 0.013 | 0.0009 | 0.002 | 1 | 0.61 | 0.216 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0308 | 0 | 15 | 15 | 0 | 0.012 | 0.0008 | 0.002 | 1 | 0.619 | 0.221 |
| `de79529` | 2026-12-20 | 3/3 | 0.0308 | 0 | 15 | 15 | 0 | 0.012 | 0.0008 | 0.002 | 1 | 0.62 | 0.222 |

### `test_ac1_002_solo_solicitudes_pendientes`

| Campo | Valor |
| --- | --- |
| Salud | 90/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 09db5d1 (2026-10-06 00:14:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC1-002] |
| Archivo de implementación | src/solicitudes/tests/test_validacion_de_solicitudes.py |
| Criterio de aceptación | AC1: Listado de solicitudes pendientes |
| Descripción del criterio | La vista debe listar las solicitudes pendientes con solicitante, área académica, bloques y fecha pedidos, motivo y cantidad de personas. |
| Descripción del caso de prueba | Solo solicitudes pendientes por resolver (verificar que las solicitudes aceptadas, rechazadas o retiradas no aparecen entre las que hay que resolver) |
| Nota | Ajuste de salud: El panel del validador carga los bloques por área en cada apertura. De los bloques por área de US-05 (`7770bef`) vienen `consultas_db` +1, `consultas_lectura` +1, `memoria_peak_mb` +80 KB, que no son de US-07. Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_50` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0319 | 0.0251 | 0.0287 | 0.0285 | 0.0287 | Mediana | 0.0321 | 100 |
| Verificación | 0.0012 | 0.0011 | 0.0011 | 0.00114 | 0.0011 | Mediana | 0.0012 | 100 |
| Consultas DB | 16 | 12 | 15 | 14.4 | 15 | Mediana | 16 | 87 |
| Lectura | 16 | 12 | 15 | 14.4 | 15 | Mediana | 16 | 87 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.013 | 0.008 | 0.011 | 0.0103 | 0.011 | Mediana | 0.013 | 100 |
| T. DB prom. | 0.0008 | 0.0005 | 0.0007 | 0.000716 | 0.0007 | Mediana | 0.0009 | 100 |
| Consulta lenta | 0.002 | 0.002 | 0.002 | 0.002 | 0.002 | Mediana | 0.002 | 100 |
| Duplicadas (abs.) | 1 | 0 | 1 | 0.737 | ≤2 | Absoluta | 1 | 100 |
| Mem. peak | 0.62 | 0.502 | 0.525 | 0.683 | 0.525 | Mediana | 2.37 | 33 |
| Mem. final | 0.214 | 0.2 | 0.205 | 0.35 | 0.205 | Mediana | 2.04 | 97 |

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
| `78208b6` | 2026-10-05 | 0/5 | 0.0136 | 0.0004 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.411 | 0.136 |
| `124ae67` | 2026-10-05 | 0/5 | 0.0198 | 0 | 9 | 9 | 0 | 0.007 | 0.0008 | 0.002 | 0 | 0.442 | 0.172 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.0196 | 0 | 9 | 9 | 0 | 0.007 | 0.0008 | 0.002 | 0 | 0.448 | 0.172 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.0194 | 0 | 9 | 9 | 0 | 0.007 | 0.0008 | 0.002 | 0 | 0.448 | 0.172 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0198 | 0 | 9 | 9 | 0 | 0.008 | 0.0009 | 0.002 | 0 | 0.448 | 0.173 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0198 | 0 | 9 | 9 | 0 | 0.008 | 0.0009 | 0.002 | 0 | 0.447 | 0.172 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0253 | 0.0011 | 12 | 12 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.521 | 0.204 |
| `528b490` | 2026-10-06 | 3/3 | 0.0253 | 0.0011 | 12 | 12 | 0 | 0.008 | 0.0007 | 0.002 | 0 | 0.522 | 0.204 |
| `45106e9` | 2026-10-09 | 3/3 | 0.0253 | 0.0011 | 12 | 12 | 0 | 0.008 | 0.0007 | 0.002 | 0 | 0.521 | 0.204 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0253 | 0.0011 | 12 | 12 | 0 | 0.008 | 0.0007 | 0.002 | 0 | 0.521 | 0.203 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0253 | 0.0011 | 12 | 12 | 0 | 0.008 | 0.0007 | 0.002 | 0 | 0.521 | 0.204 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0253 | 0.0011 | 12 | 12 | 0 | 0.008 | 0.0007 | 0.002 | 0 | 0.521 | 0.204 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0251 | 0.0011 | 12 | 12 | 0 | 0.008 | 0.0007 | 0.002 | 0 | 0.522 | 0.204 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0255 | 0.0011 | 12 | 12 | 0 | 0.01 | 0.0008 | 0.002 | 0 | 0.521 | 0.204 |
| `2865189` | 2026-10-20 | 5/5 | 0.0257 | 0.0012 | 12 | 12 | 0 | 0.011 | 0.0009 | 0.002 | 0 | 0.521 | 0.203 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0254 | 0.0011 | 12 | 12 | 0 | 0.01 | 0.0008 | 0.002 | 0 | 0.521 | 0.204 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.028 | 0.0012 | 15 | 15 | 0 | 0.008 | 0.0005 | 0.002 | 1 | 0.502 | 0.2 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0277 | 0.0011 | 15 | 15 | 0 | 0.009 | 0.0006 | 0.002 | 1 | 0.508 | 0.203 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0278 | 0.0011 | 15 | 15 | 0 | 0.011 | 0.0007 | 0.002 | 1 | 0.513 | 0.204 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0278 | 0.0011 | 15 | 15 | 0 | 0.011 | 0.0007 | 0.002 | 1 | 0.511 | 0.203 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0278 | 0.0011 | 15 | 15 | 0 | 0.011 | 0.0007 | 0.002 | 1 | 0.512 | 0.203 |
| `b706282` | 2026-11-02 | 5/5 | 0.0284 | 0.0012 | 15 | 15 | 0 | 0.009 | 0.0006 | 0.002 | 1 | 0.513 | 0.202 |
| `e61af05` | 2026-11-03 | 5/5 | 0.0285 | 0.0011 | 15 | 15 | 0 | 0.011 | 0.0007 | 0.002 | 1 | 0.523 | 0.204 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0294 | 0.0012 | 15 | 15 | 0 | 0.011 | 0.0007 | 0.002 | 1 | 0.525 | 0.205 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0287 | 0.0012 | 15 | 15 | 0 | 0.009 | 0.0006 | 0.002 | 1 | 0.527 | 0.206 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0285 | 0.0012 | 15 | 15 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.525 | 0.204 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0286 | 0.0011 | 15 | 15 | 0 | 0.012 | 0.0008 | 0.002 | 1 | 0.525 | 0.204 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0311 | 0.0012 | 15 | 15 | 0 | 0.009 | 0.0006 | 0.002 | 1 | 2.36 | 2.04 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.031 | 0.0012 | 15 | 15 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 2.37 | 2.04 |
| `725d165` | 2026-11-10 | 3/3 | 0.031 | 0.0012 | 15 | 15 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 2.37 | 2.04 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0287 | 0.0012 | 15 | 15 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.536 | 0.207 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0295 | 0.0011 | 15 | 15 | 0 | 0.011 | 0.0007 | 0.002 | 1 | 0.534 | 0.205 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0295 | 0.0011 | 15 | 15 | 0 | 0.011 | 0.0007 | 0.002 | 1 | 0.535 | 0.205 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0293 | 0.0011 | 15 | 15 | 0 | 0.011 | 0.0007 | 0.002 | 1 | 0.536 | 0.206 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0294 | 0.0011 | 15 | 15 | 0 | 0.011 | 0.0007 | 0.002 | 1 | 0.535 | 0.206 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0294 | 0.0011 | 15 | 15 | 0 | 0.011 | 0.0007 | 0.002 | 1 | 0.536 | 0.207 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0296 | 0.0012 | 15 | 15 | 0 | 0.011 | 0.0007 | 0.002 | 1 | 0.537 | 0.208 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0296 | 0.0012 | 15 | 15 | 0 | 0.011 | 0.0007 | 0.002 | 1 | 0.535 | 0.205 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0315 | 0.0011 | 16 | 16 | 0 | 0.013 | 0.0008 | 0.002 | 1 | 0.613 | 0.211 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0309 | 0.0011 | 16 | 16 | 0 | 0.012 | 0.0008 | 0.002 | 1 | 0.613 | 0.211 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0314 | 0.0011 | 16 | 16 | 0 | 0.013 | 0.0008 | 0.002 | 1 | 0.613 | 0.211 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0321 | 0.0012 | 16 | 16 | 0 | 0.012 | 0.0008 | 0.002 | 1 | 0.613 | 0.212 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0319 | 0.0012 | 16 | 16 | 0 | 0.013 | 0.0008 | 0.002 | 1 | 0.62 | 0.214 |
| `de79529` | 2026-12-20 | 3/3 | 0.0319 | 0.0012 | 16 | 16 | 0 | 0.013 | 0.0008 | 0.002 | 1 | 0.62 | 0.214 |

### `test_ac1_003_ninguna_pendiente_fuera_de_alcance`

| Campo | Valor |
| --- | --- |
| Salud | 92/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 8d11c4c (2026-11-02 10:55:23) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC1-003] |
| Archivo de implementación | src/solicitudes/tests/test_validacion_de_solicitudes.py |
| Criterio de aceptación | AC1: Listado de solicitudes pendientes |
| Descripción del criterio | La vista debe listar las solicitudes pendientes con solicitante, área académica, bloques y fecha pedidos, motivo y cantidad de personas. |
| Descripción del caso de prueba | Ninguna solicitud pendiente fuera de alcance (asegurar que el validador puede llegar a toda solicitud pendiente, aunque sea de otra semana o pida un bloque que ya se quitó de la jornada) |
| Nota | La pendiente con su bloque desactivado se arma con `update()`, como queda cuando el administrador quita un bloque de la jornada.<br><br>Ajuste de salud: El panel del validador carga los bloques por área en cada apertura. De los bloques por área de US-05 (`7770bef`) vienen `consultas_db` +1, `consultas_lectura` +1, `memoria_peak_mb` +79 KB, que no son de US-07. Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_50` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0307 | 0.027 | 0.0284 | 0.0288 | 0.0284 | Mediana | 0.0308 | 100 |
| Verificación | 0.0001 | 0 | 0.0001 | 8.2e-5 | 0.0001 | Mediana | 0.0001 | 100 |
| Consultas DB | 15 | 14 | 14 | 14.2 | 14 | Mediana | 15 | 86 |
| Lectura | 15 | 14 | 14 | 14.2 | 14 | Mediana | 15 | 86 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.012 | 0.009 | 0.01 | 0.0103 | 0.01 | Mediana | 0.012 | 100 |
| T. DB prom. | 0.0008 | 0.0006 | 0.0007 | 0.000707 | 0.0007 | Mediana | 0.0009 | 100 |
| Consulta lenta | 0.002 | 0.002 | 0.002 | 0.002 | 0.002 | Mediana | 0.002 | 100 |
| Duplicadas (abs.) | 1 | 1 | 1 | 1 | ≤2 | Absoluta | 1 | 100 |
| Mem. peak | 0.63 | 0.514 | 0.547 | 0.752 | 0.547 | Mediana | 2.38 | 45 |
| Mem. final | 0.222 | 0.206 | 0.213 | 0.41 | 0.213 | Mediana | 2.05 | 99 |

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
| `78208b6` | 2026-10-05 | 0/5 | 0.0136 | 0.0005 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.412 | 0.136 |
| `124ae67` | 2026-10-05 | 0/5 | 0.0196 | 0.0001 | 9 | 9 | 0 | 0.007 | 0.0008 | 0.002 | 0 | 0.455 | 0.176 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.0199 | 0.0001 | 9 | 9 | 0 | 0.007 | 0.0008 | 0.002 | 0 | 0.46 | 0.176 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.0201 | 0.0001 | 9 | 9 | 0 | 0.007 | 0.0008 | 0.002 | 0 | 0.46 | 0.176 |
| `c199a04` | 2026-10-05 | 0/2 | 0.02 | 0.0001 | 9 | 9 | 0 | 0.007 | 0.0008 | 0.002 | 0 | 0.461 | 0.177 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0202 | 0.0001 | 9 | 9 | 0 | 0.008 | 0.0009 | 0.002 | 0 | 0.46 | 0.176 |
| `09db5d1` | 2026-10-06 | 0/5 | 0.0241 | 0.0005 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.526 | 0.206 |
| `528b490` | 2026-10-06 | 0/2 | 0.0254 | 0.0005 | 11 | 11 | 0 | 0.008 | 0.0007 | 0.002 | 0 | 0.527 | 0.207 |
| `45106e9` | 2026-10-09 | 0/5 | 0.0247 | 0.0005 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.528 | 0.207 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0245 | 0.0005 | 11 | 11 | 0 | 0.01 | 0.0009 | 0.002 | 0 | 0.527 | 0.206 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0.0246 | 0.0005 | 11 | 11 | 0 | 0.012 | 0.0011 | 0.002 | 0 | 0.528 | 0.208 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.025 | 0.0005 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.528 | 0.208 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.0244 | 0.0005 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.528 | 0.207 |
| `94b675a` | 2026-10-09 | 0/5 | 0.0244 | 0.0005 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.528 | 0.208 |
| `2865189` | 2026-10-20 | 0/5 | 0.0246 | 0.0005 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.525 | 0.205 |
| `0036d3b` | 2026-10-30 | 0/5 | 0.0247 | 0.0005 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.525 | 0.204 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0272 | 0.0001 | 14 | 14 | 0 | 0.009 | 0.0006 | 0.002 | 1 | 0.514 | 0.206 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0273 | 0 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.518 | 0.208 |
| `29a9106` | 2026-11-02 | 5/5 | 0.027 | 0.0001 | 14 | 14 | 0 | 0.009 | 0.0006 | 0.002 | 1 | 0.524 | 0.211 |
| `48375c8` | 2026-11-02 | 3/3 | 0.027 | 0.0001 | 14 | 14 | 0 | 0.009 | 0.0006 | 0.002 | 1 | 0.525 | 0.212 |
| `b906a21` | 2026-11-02 | 3/3 | 0.027 | 0.0001 | 14 | 14 | 0 | 0.009 | 0.0006 | 0.002 | 1 | 0.523 | 0.21 |
| `b706282` | 2026-11-02 | 5/5 | 0.0273 | 0.0001 | 14 | 14 | 0 | 0.009 | 0.0006 | 0.002 | 1 | 0.524 | 0.208 |
| `e61af05` | 2026-11-03 | 5/5 | 0.0279 | 0.0001 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.535 | 0.21 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0281 | 0 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 0.536 | 0.212 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0284 | 0.0001 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.538 | 0.213 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0283 | 0.0001 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 0.536 | 0.211 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0284 | 0.0001 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.537 | 0.212 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0302 | 0.0001 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 2.37 | 2.05 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0308 | 0.0001 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 2.38 | 2.05 |
| `725d165` | 2026-11-10 | 3/3 | 0.0308 | 0.0001 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 2.38 | 2.05 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0283 | 0.0001 | 14 | 14 | 0 | 0.012 | 0.0009 | 0.002 | 1 | 0.547 | 0.213 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0284 | 0 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.546 | 0.212 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0283 | 0 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.547 | 0.213 |
| `63c714a` | 2026-12-10 | 5/5 | 0.028 | 0 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.548 | 0.214 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0281 | 0.0001 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.547 | 0.213 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0281 | 0.0001 | 14 | 14 | 0 | 0.009 | 0.0006 | 0.002 | 1 | 0.549 | 0.215 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0287 | 0.0001 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.548 | 0.214 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0287 | 0.0001 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.548 | 0.214 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0307 | 0.0001 | 15 | 15 | 0 | 0.011 | 0.0007 | 0.002 | 1 | 0.621 | 0.217 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0306 | 0.0001 | 15 | 15 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.62 | 0.216 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0307 | 0.0001 | 15 | 15 | 0 | 0.011 | 0.0007 | 0.002 | 1 | 0.621 | 0.216 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0306 | 0.0001 | 15 | 15 | 0 | 0.011 | 0.0007 | 0.002 | 1 | 0.621 | 0.216 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0307 | 0.0001 | 15 | 15 | 0 | 0.012 | 0.0008 | 0.002 | 1 | 0.63 | 0.221 |
| `de79529` | 2026-12-20 | 3/3 | 0.0307 | 0.0001 | 15 | 15 | 0 | 0.012 | 0.0008 | 0.002 | 1 | 0.63 | 0.222 |

### `test_ac1_004_acceso_restringido`

| Campo | Valor |
| --- | --- |
| Salud | 90/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 2aa7fc9 (2026-11-09 10:21:27) |
| Repeticiones PASSED (última ejecución) | 0/2 |
| Caso de prueba | [AC1-004] |
| Archivo de implementación | src/solicitudes/tests/test_validacion_de_solicitudes.py |
| Criterio de aceptación | AC1: Listado de solicitudes pendientes |
| Descripción del criterio | La vista debe listar las solicitudes pendientes con solicitante, área académica, bloques y fecha pedidos, motivo y cantidad de personas. |
| Descripción del caso de prueba | Acceso restringido al validador y al administrador (impedir que usuarios sin sesión o sin esos roles vean el panel o los datos de las solicitudes) |
| Nota | `/solicitar/validacion/` registra el mismo nombre de ruta que `/validador/` (`panel_validador`); mientras existan las dos, el caso recorre ambas. El administrador entra a la validación por su propia pestaña (ADR-G-10).<br><br>Ajuste de salud: El panel del validador carga los bloques por área en cada apertura. De los bloques por área de US-05 (`7770bef`) vienen `consultas_db` +2, `consultas_lectura` +2, `memoria_peak_mb` +175 KB, `memoria_final_mb` +29 KB, que no son de US-07. Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90`, `memoria_final_mb:sum_60` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0594 | 0.0728 | 0.0749 | 0.0761 | 0.0749 | Mediana | 0.0825 | 100 |
| Verificación | 0.0006 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| Consultas DB | 35 | 54 | 54 | 54.6 | 54 | Mediana | 57 | 100 |
| Lectura | 35 | 54 | 54 | 54.6 | 54 | Mediana | 57 | 100 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.022 | 0.024 | 0.029 | 0.0304 | 0.029 | Mediana | 0.038 | 100 |
| T. DB prom. | 0.0006 | 0.0004 | 0.0005 | 0.000553 | 0.0005 | Mediana | 0.0007 | 100 |
| Consulta lenta | 0.002 | 0.002 | 0.002 | 0.002 | 0.002 | Mediana | 0.002 | 100 |
| Duplicadas (abs.) | 2 | 3 | 3 | 3 | ≤2 | Absoluta | 3 | 100 |
| Mem. peak | 0.936 | 0.714 | 0.721 | 1.06 | 0.721 | Mediana | 2.55 | 0 |
| Mem. final | 0.532 | 0.534 | 0.539 | 0.832 | 0.539 | Mediana | 2.37 | 100 |

```text
AssertionError: assert (200 == 200 and 404 == 200)
```

#### Observaciones QA

| Prioridad | Comentario |
| --- | --- |
| Baja | Defecto real en `main` (`d9c19fc`): el nombre de ruta `panel_validador` está registrado dos veces, en `/validador/` y en `/solicitar/validacion/`. `reverse("panel_validador")` devuelve solo una.<br>Causa: `oev/urls.py` (línea 17) y `solicitudes/urls.py` (línea 16) usan el mismo `name`.<br>Corrección: dejar una sola ruta del panel, o dar a la segunda un nombre propio.<br>Impacto: la segunda ruta queda viva sin un nombre con que enlazarla. AC1-004 recorre las dos mientras existan. |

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
| `f6ba198` | 2026-10-03 | 0/5 | 0.033 | 0 | 24 | 24 | 0 | 0.008 | 0.0003 | 0.001 | 0 | 0.43 | 0.346 |
| `c439918` | 2026-10-04 | 0/2 | 0.0326 | 0 | 24 | 24 | 0 | 0.009 | 0.0004 | 0.001 | 0 | 0.429 | 0.345 |
| `fb76168` | 2026-10-04 | 0/2 | 0.0337 | 0 | 24 | 24 | 0 | 0.009 | 0.0004 | 0.001 | 0 | 0.429 | 0.345 |
| `dc057b4` | 2026-10-04 | 0/5 | 0.0357 | 0 | 26 | 26 | 0 | 0.006 | 0.0002 | 0.001 | 0 | 0.469 | 0.37 |
| `23d383d` | 2026-10-04 | 0/5 | 0.0352 | 0 | 26 | 26 | 0 | 0.007 | 0.0003 | 0.001 | 0 | 0.469 | 0.369 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0.0357 | 0 | 26 | 26 | 0 | 0.003 | 0.0001 | 0.001 | 0 | 0.469 | 0.369 |
| `78208b6` | 2026-10-05 | 0/5 | 0.0353 | 0 | 26 | 26 | 0 | 0.013 | 0.0005 | 0.001 | 0 | 0.454 | 0.362 |
| `124ae67` | 2026-10-05 | 0/5 | 0.0415 | 0.0004 | 32 | 32 | 0 | 0.01 | 0.0003 | 0.002 | 0 | 0.444 | 0.375 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.0405 | 0.0004 | 32 | 32 | 0 | 0.006 | 0.0002 | 0.002 | 0 | 0.45 | 0.377 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.0403 | 0.0005 | 32 | 32 | 0 | 0.005 | 0.0002 | 0.002 | 0 | 0.449 | 0.375 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0402 | 0.0005 | 32 | 32 | 0 | 0.004 | 0.0001 | 0.002 | 0 | 0.451 | 0.376 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.043 | 0.0004 | 32 | 32 | 0 | 0.015 | 0.0005 | 0.002 | 0 | 0.45 | 0.377 |
| `09db5d1` | 2026-10-06 | 0/5 | 0.0532 | 0.0004 | 38 | 38 | 0 | 0.011 | 0.0003 | 0.002 | 0 | 0.551 | 0.44 |
| `528b490` | 2026-10-06 | 0/2 | 0.0541 | 0.0005 | 38 | 38 | 0 | 0.03 | 0.0008 | 0.002 | 0 | 0.548 | 0.438 |
| `45106e9` | 2026-10-09 | 0/5 | 0.0521 | 0.0004 | 38 | 38 | 0 | 0.011 | 0.0003 | 0.002 | 0 | 0.549 | 0.438 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0548 | 0.0005 | 38 | 38 | 0 | 0.021 | 0.0006 | 0.002 | 0 | 0.548 | 0.438 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0.054 | 0.0004 | 38 | 38 | 0 | 0.019 | 0.0005 | 0.002 | 0 | 0.549 | 0.438 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.0539 | 0.0005 | 38 | 38 | 0 | 0.02 | 0.0005 | 0.002 | 0 | 0.548 | 0.438 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.0544 | 0.0005 | 38 | 38 | 0 | 0.025 | 0.0007 | 0.002 | 0 | 0.55 | 0.438 |
| `94b675a` | 2026-10-09 | 0/5 | 0.0543 | 0.0004 | 38 | 38 | 0 | 0.012 | 0.0003 | 0.002 | 0 | 0.55 | 0.439 |
| `2865189` | 2026-10-20 | 0/5 | 0.0537 | 0.0004 | 38 | 38 | 0 | 0.014 | 0.0004 | 0.002 | 0 | 0.549 | 0.439 |
| `0036d3b` | 2026-10-30 | 0/5 | 0.0533 | 0.0005 | 38 | 38 | 0 | 0.017 | 0.0004 | 0.002 | 0 | 0.551 | 0.441 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0595 | 0.0004 | 44 | 44 | 0 | 0.021 | 0.0005 | 0.002 | 2 | 0.548 | 0.447 |
| `da01bef` | 2026-11-02 | 0/5 | 0.0588 | 0.0005 | 44 | 44 | 0 | 0.016 | 0.0004 | 0.002 | 2 | 0.551 | 0.45 |
| `29a9106` | 2026-11-02 | 0/5 | 0.0593 | 0.0005 | 44 | 44 | 0 | 0.024 | 0.0005 | 0.002 | 2 | 0.554 | 0.451 |
| `48375c8` | 2026-11-02 | 0/5 | 0.0587 | 0.0004 | 44 | 44 | 0 | 0.026 | 0.0006 | 0.002 | 2 | 0.554 | 0.451 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0583 | 0.0004 | 44 | 44 | 0 | 0.024 | 0.0005 | 0.002 | 2 | 0.552 | 0.45 |
| `b706282` | 2026-11-02 | 0/5 | 0.0592 | 0.0005 | 44 | 44 | 0 | 0.025 | 0.0006 | 0.002 | 2 | 0.557 | 0.454 |
| `e61af05` | 2026-11-03 | 0/5 | 0.0601 | 0.0004 | 44 | 44 | 0 | 0.022 | 0.0005 | 0.002 | 2 | 0.567 | 0.463 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0744 | 0 | 54 | 54 | 0 | 0.029 | 0.0005 | 0.002 | 3 | 0.715 | 0.535 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0732 | 0 | 54 | 54 | 0 | 0.03 | 0.0006 | 0.002 | 3 | 0.716 | 0.536 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0728 | 0 | 54 | 54 | 0 | 0.026 | 0.0005 | 0.002 | 3 | 0.716 | 0.536 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0749 | 0 | 54 | 54 | 0 | 0.025 | 0.0005 | 0.002 | 3 | 0.714 | 0.534 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0759 | 0 | 54 | 54 | 0 | 0.029 | 0.0005 | 0.002 | 3 | 2.55 | 2.37 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0767 | 0 | 54 | 54 | 0 | 0.033 | 0.0006 | 0.002 | 3 | 2.55 | 2.37 |
| `725d165` | 2026-11-10 | 3/3 | 0.0767 | 0 | 54 | 54 | 0 | 0.033 | 0.0006 | 0.002 | 3 | 2.55 | 2.37 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0743 | 0 | 54 | 54 | 0 | 0.027 | 0.0005 | 0.002 | 3 | 0.721 | 0.539 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0742 | 0 | 54 | 54 | 0 | 0.029 | 0.0005 | 0.002 | 3 | 0.719 | 0.537 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0742 | 0 | 54 | 54 | 0 | 0.029 | 0.0005 | 0.002 | 3 | 0.72 | 0.538 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0736 | 0 | 54 | 54 | 0 | 0.024 | 0.0004 | 0.002 | 3 | 0.722 | 0.54 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0731 | 0 | 54 | 54 | 0 | 0.028 | 0.0005 | 0.002 | 3 | 0.721 | 0.539 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0731 | 0 | 54 | 54 | 0 | 0.028 | 0.0005 | 0.002 | 3 | 0.721 | 0.539 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0754 | 0 | 54 | 54 | 0 | 0.033 | 0.0006 | 0.002 | 3 | 0.72 | 0.538 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0754 | 0 | 54 | 54 | 0 | 0.032 | 0.0006 | 0.002 | 3 | 0.719 | 0.537 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0823 | 0 | 57 | 57 | 0 | 0.038 | 0.0007 | 0.002 | 3 | 0.961 | 0.563 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0825 | 0 | 57 | 57 | 0 | 0.034 | 0.0006 | 0.002 | 3 | 0.962 | 0.564 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0819 | 0 | 57 | 57 | 0 | 0.033 | 0.0006 | 0.002 | 3 | 0.961 | 0.563 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.082 | 0 | 57 | 57 | 0 | 0.038 | 0.0007 | 0.002 | 3 | 0.963 | 0.565 |
| `758fc2d` | 2026-12-20 | 0/5 | 0.0572 | 0.0005 | 35 | 35 | 0 | 0.015 | 0.0004 | 0.002 | 2 | 0.937 | 0.534 |
| `de79529` | 2026-12-20 | 0/2 | 0.0594 | 0.0006 | 35 | 35 | 0 | 0.022 | 0.0006 | 0.002 | 2 | 0.936 | 0.532 |

### `test_ac1_005_robustez_ante_caracteres_maliciosos`

| Campo | Valor |
| --- | --- |
| Salud | 88/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 124ae67 (2026-10-05 11:41:08) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC1-005] |
| Archivo de implementación | src/solicitudes/tests/test_validacion_de_solicitudes.py |
| Criterio de aceptación | AC1: Listado de solicitudes pendientes |
| Descripción del criterio | La vista debe listar las solicitudes pendientes con solicitante, área académica, bloques y fecha pedidos, motivo y cantidad de personas. |
| Descripción del caso de prueba | Robustez ante caracteres especiales o maliciosos (proteger el panel frente a motivos o nombres con código HTML o JavaScript, mostrándolos como texto) |
| Nota | La segunda mitad (que el texto se muestre como texto) la hace la plantilla del componente en el navegador (ADR-G-13): el test comprueba que el HTML no trae las etiquetas sin escapar y que los datos conservan el texto original.<br><br>Ajuste de salud: El panel del validador carga los bloques por área en cada apertura. De los bloques por área de US-05 (`7770bef`) vienen `consultas_db` +1, `consultas_lectura` +1, `memoria_peak_mb` +83 KB, que no son de US-07. Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_50` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0301 | 0.0197 | 0.0275 | 0.0267 | 0.0275 | Mediana | 0.031 | 100 |
| Verificación | 0.0001 | 0 | 0.0001 | 7.0e-5 | 0.0001 | Mediana | 0.0001 | 100 |
| Consultas DB | 15 | 9 | 14 | 12.9 | 14 | Mediana | 15 | 86 |
| Lectura | 15 | 9 | 14 | 12.9 | 14 | Mediana | 15 | 86 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.012 | 0.006 | 0.01 | 0.00981 | 0.01 | Mediana | 0.012 | 100 |
| T. DB prom. | 0.0008 | 0.0006 | 0.0008 | 0.000767 | 0.0008 | Mediana | 0.0009 | 100 |
| Consulta lenta | 0.002 | 0.002 | 0.002 | 0.002 | 0.002 | Mediana | 0.002 | 100 |
| Duplicadas (abs.) | 1 | 0 | 1 | 0.651 | ≤2 | Absoluta | 1 | 100 |
| Mem. peak | 0.676 | 0.499 | 0.578 | 0.71 | 0.557 | Mín. especial | 2.42 | 20 |
| Mem. final | 0.333 | 0.276 | 0.319 | 0.443 | 0.319 | Mediana | 2.16 | 92 |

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
| `78208b6` | 2026-10-05 | 0/5 | 0.0139 | 0.0001 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.473 | 0.244 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0197 | 0 | 9 | 9 | 0 | 0.006 | 0.0007 | 0.002 | 0 | 0.499 | 0.276 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0197 | 0 | 9 | 9 | 0 | 0.006 | 0.0007 | 0.002 | 0 | 0.506 | 0.278 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0201 | 0.0001 | 9 | 9 | 0 | 0.007 | 0.0008 | 0.002 | 0 | 0.506 | 0.278 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0198 | 0 | 9 | 9 | 0 | 0.007 | 0.0008 | 0.002 | 0 | 0.506 | 0.278 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0198 | 0 | 9 | 9 | 0 | 0.007 | 0.0008 | 0.002 | 0 | 0.507 | 0.279 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0245 | 0.0001 | 11 | 11 | 0 | 0.01 | 0.0009 | 0.002 | 0 | 0.578 | 0.318 |
| `528b490` | 2026-10-06 | 3/3 | 0.0245 | 0.0001 | 11 | 11 | 0 | 0.01 | 0.0009 | 0.002 | 0 | 0.577 | 0.317 |
| `45106e9` | 2026-10-09 | 3/3 | 0.0245 | 0.0001 | 11 | 11 | 0 | 0.01 | 0.0009 | 0.002 | 0 | 0.577 | 0.316 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0243 | 0.0001 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.577 | 0.317 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0243 | 0.0001 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.578 | 0.317 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0241 | 0.0001 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.577 | 0.317 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0241 | 0.0001 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.577 | 0.317 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0245 | 0.0001 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.578 | 0.318 |
| `2865189` | 2026-10-20 | 5/5 | 0.0243 | 0.0001 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.575 | 0.315 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0241 | 0.0001 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.578 | 0.317 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0268 | 0 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.551 | 0.304 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0277 | 0 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.557 | 0.307 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0273 | 0 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 0.562 | 0.309 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0273 | 0 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 0.564 | 0.311 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0268 | 0 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 0.563 | 0.31 |
| `b706282` | 2026-11-02 | 5/5 | 0.0278 | 0 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 0.565 | 0.312 |
| `e61af05` | 2026-11-03 | 5/5 | 0.0286 | 0 | 14 | 14 | 0 | 0.012 | 0.0009 | 0.002 | 1 | 0.576 | 0.319 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0282 | 0.0001 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 0.578 | 0.32 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0289 | 0 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 0.582 | 0.323 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0289 | 0.0001 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 0.578 | 0.319 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0286 | 0 | 14 | 14 | 0 | 0.008 | 0.0006 | 0.002 | 1 | 0.578 | 0.32 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0308 | 0.0001 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 2.41 | 2.15 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.031 | 0.0001 | 14 | 14 | 0 | 0.008 | 0.0006 | 0.002 | 1 | 2.42 | 2.16 |
| `725d165` | 2026-11-10 | 3/3 | 0.031 | 0.0001 | 14 | 14 | 0 | 0.008 | 0.0006 | 0.002 | 1 | 2.42 | 2.16 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0275 | 0.0001 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.592 | 0.325 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0283 | 0.0001 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 0.589 | 0.323 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0283 | 0.0001 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 0.59 | 0.323 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0285 | 0.0001 | 14 | 14 | 0 | 0.009 | 0.0006 | 0.002 | 1 | 0.59 | 0.323 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0274 | 0.0001 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 0.591 | 0.325 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0274 | 0.0001 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 0.591 | 0.325 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0285 | 0.0001 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.59 | 0.324 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0282 | 0.0001 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.59 | 0.323 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0306 | 0.0001 | 15 | 15 | 0 | 0.012 | 0.0008 | 0.002 | 1 | 0.666 | 0.326 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0306 | 0.0001 | 15 | 15 | 0 | 0.012 | 0.0008 | 0.002 | 1 | 0.666 | 0.327 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0303 | 0.0001 | 15 | 15 | 0 | 0.011 | 0.0007 | 0.002 | 1 | 0.667 | 0.327 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0299 | 0.0001 | 15 | 15 | 0 | 0.011 | 0.0007 | 0.002 | 1 | 0.668 | 0.329 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0304 | 0.0001 | 15 | 15 | 0 | 0.012 | 0.0008 | 0.002 | 1 | 0.676 | 0.333 |
| `de79529` | 2026-12-20 | 3/3 | 0.0301 | 0.0001 | 15 | 15 | 0 | 0.012 | 0.0008 | 0.002 | 1 | 0.676 | 0.333 |

### `test_ac1_006_panel_en_fin_de_semana`

| Campo | Valor |
| --- | --- |
| Salud | 74/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 78208b6 (2026-10-05 10:33:21) |
| Repeticiones PASSED (última ejecución) | 0/2 |
| Caso de prueba | [AC1-006] |
| Archivo de implementación | src/solicitudes/tests/test_validacion_de_solicitudes.py |
| Criterio de aceptación | AC1: Listado de solicitudes pendientes |
| Descripción del criterio | La vista debe listar las solicitudes pendientes con solicitante, área académica, bloques y fecha pedidos, motivo y cantidad de personas. |
| Descripción del caso de prueba | Panel en fin de semana con una pendiente de ese fin de semana (impedir que una solicitud pendiente fechada en sábado o domingo deje al validador sin panel) |
| Nota | El asistente no deja pedir sábados ni domingos y `Solicitud.clean` valida la fecha solo al crear, pero la administración de Django permite cambiar la fecha de una pendiente sin validarla. El caso arma ese estado con `update()`. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0144 | 0.0099 | 0.0099 | 0.0099 | 0.0099 | Mediana | 0.0099 | 100 |
| Verificación | 0.0005 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| Consultas DB | 6 | 4 | 4 | 4 | 4 | Mediana | 4 | 0 |
| Lectura | 6 | 4 | 4 | 4 | 4 | Mediana | 4 | 0 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.006 | 0.003 | 0.003 | 0.003 | 0.003 | Mediana | 0.003 | 100 |
| T. DB prom. | 0.001 | 0.0008 | 0.0008 | 0.0008 | 0.0008 | Mediana | 0.0008 | 100 |
| Consulta lenta | 0.002 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.355 | 0.317 | 0.317 | 0.317 | 0.317 | Mediana | 0.317 | 100 |
| Mem. final | 0.31 | 0.182 | 0.182 | 0.182 | 0.182 | Mediana | 0.182 | 39 |

```text
AssertionError: El panel responde 500 en fin de semana con una pendiente de ese día
```

#### Observaciones QA

| Prioridad | Comentario |
| --- | --- |
| Media | Defecto real en `main` (`d9c19fc`): si hoy es sábado o domingo y hay una solicitud pendiente fechada ese mismo fin de semana, `GET /validador/` responde `500` (`IndexError`). La misma pendiente en un día hábil no rompe el panel.<br>Causa: `cargar` (`solicitudes/validacion.py`) hace partir las semanas en la siguiente cuando hoy es fin de semana, pero toma la última de la pendiente más lejana con `fecha__gte=hoy`. Con una pendiente de este fin de semana la lista de semanas queda vacía y `semanas[-1]` falla (línea 61). Se llega a ese estado porque `Solicitud.clean` valida la fecha solo al crear y la administración de Django permite cambiarla.<br>Corrección: validar la fecha también al editar una solicitud, y que `cargar` tolere una lista de semanas vacía o tome las pendientes desde `primera`.<br>Impacto: solo se alcanza desde la administración, pero deja al validador sin panel todo el fin de semana. No hay pérdida de datos. |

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
| `78208b6` | 2026-10-05 | 5/5 | 0.0099 | 0 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.317 | 0.182 |
| `124ae67` | 2026-10-05 | 0/5 | 0.0154 | 0.0004 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.002 | 0 | 0.518 | 0.472 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.0153 | 0.0004 | 8 | 8 | 0 | 0.005 | 0.0006 | 0.002 | 0 | 0.518 | 0.473 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.0153 | 0.0004 | 8 | 8 | 0 | 0.005 | 0.0006 | 0.002 | 0 | 0.518 | 0.472 |
| `c199a04` | 2026-10-05 | 0/2 | 0.015 | 0.0005 | 8 | 8 | 0 | 0.006 | 0.0008 | 0.002 | 0 | 0.519 | 0.474 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0151 | 0.0004 | 8 | 8 | 0 | 0.007 | 0.0009 | 0.002 | 0 | 0.519 | 0.473 |
| `09db5d1` | 2026-10-06 | 0/5 | 0.0134 | 0.0005 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.002 | 0 | 0.345 | 0.303 |
| `528b490` | 2026-10-06 | 0/2 | 0.0145 | 0.0005 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.002 | 0 | 0.346 | 0.303 |
| `45106e9` | 2026-10-09 | 0/5 | 0.0131 | 0.0005 | 6 | 6 | 0 | 0.006 | 0.001 | 0.002 | 0 | 0.346 | 0.304 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0134 | 0.0005 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.002 | 0 | 0.346 | 0.303 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0.0134 | 0.0005 | 6 | 6 | 0 | 0.006 | 0.001 | 0.002 | 0 | 0.346 | 0.304 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.0134 | 0.0005 | 6 | 6 | 0 | 0.006 | 0.001 | 0.002 | 0 | 0.346 | 0.304 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.0133 | 0.0004 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.002 | 0 | 0.346 | 0.303 |
| `94b675a` | 2026-10-09 | 0/5 | 0.0136 | 0.0004 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.002 | 0 | 0.346 | 0.304 |
| `2865189` | 2026-10-20 | 0/5 | 0.0133 | 0.0004 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.002 | 0 | 0.344 | 0.302 |
| `0036d3b` | 2026-10-30 | 0/5 | 0.0134 | 0.0004 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.002 | 0 | 0.344 | 0.302 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0129 | 0.0005 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.002 | 0 | 0.341 | 0.298 |
| `da01bef` | 2026-11-02 | 0/5 | 0.0128 | 0.0005 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.002 | 0 | 0.346 | 0.302 |
| `29a9106` | 2026-11-02 | 0/5 | 0.0129 | 0.0005 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.002 | 0 | 0.349 | 0.304 |
| `48375c8` | 2026-11-02 | 0/5 | 0.0129 | 0.0004 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.002 | 0 | 0.348 | 0.304 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0132 | 0.0004 | 6 | 6 | 0 | 0.006 | 0.001 | 0.002 | 0 | 0.348 | 0.304 |
| `b706282` | 2026-11-02 | 0/5 | 0.013 | 0.0004 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.002 | 0 | 0.354 | 0.31 |
| `e61af05` | 2026-11-03 | 0/5 | 0.0132 | 0.0004 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.002 | 0 | 0.354 | 0.31 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0.0129 | 0.0004 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.002 | 0 | 0.353 | 0.309 |
| `be6edc7` | 2026-11-09 | 0/5 | 0.0131 | 0.0004 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.002 | 0 | 0.354 | 0.309 |
| `561bba1` | 2026-11-09 | 0/5 | 0.013 | 0.0004 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.002 | 0 | 0.352 | 0.308 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0.0128 | 0.0004 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.002 | 0 | 0.354 | 0.31 |
| `72ac1e6` | 2026-11-10 | 0/5 | 0.0152 | 0.0004 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.002 | 0 | 2.19 | 2.14 |
| `0190b2b` | 2026-11-10 | 0/5 | 0.0152 | 0.0005 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.002 | 0 | 2.19 | 2.14 |
| `725d165` | 2026-11-10 | 0/2 | 0.0152 | 0.0004 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.002 | 0 | 2.19 | 2.14 |
| `9d2b77c` | 2026-11-10 | 0/5 | 0.0131 | 0.0005 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.002 | 0 | 0.355 | 0.311 |
| `fe9d8f1` | 2026-11-23 | 0/5 | 0.0132 | 0.0004 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.002 | 0 | 0.354 | 0.31 |
| `50acfac` | 2026-11-23 | 0/2 | 0.0135 | 0.0005 | 6 | 6 | 0 | 0.006 | 0.001 | 0.002 | 0 | 0.355 | 0.31 |
| `63c714a` | 2026-12-10 | 0/5 | 0.0132 | 0.0004 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.002 | 0 | 0.355 | 0.311 |
| `e6f50ac` | 2026-12-10 | 0/5 | 0.0131 | 0.0004 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.002 | 0 | 0.356 | 0.311 |
| `287be7d` | 2026-12-10 | 0/5 | 0.013 | 0.0004 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.002 | 0 | 0.355 | 0.311 |
| `69c938b` | 2026-12-15 | 0/5 | 0.0134 | 0.0004 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.002 | 0 | 0.355 | 0.311 |
| `eed76db` | 2026-12-15 | 0/2 | 0.0145 | 0.0004 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.002 | 0 | 0.355 | 0.311 |
| `7770bef` | 2026-12-15 | 0/5 | 0.0131 | 0.0004 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.002 | 0 | 0.351 | 0.306 |
| `d9c19fc` | 2026-12-15 | 0/5 | 0.013 | 0.0005 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.002 | 0 | 0.351 | 0.307 |
| `0ee34aa` | 2026-12-20 | 0/5 | 0.0132 | 0.0004 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.002 | 0 | 0.351 | 0.307 |
| `5f55e1f` | 2026-12-20 | 0/5 | 0.0132 | 0.0005 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.002 | 0 | 0.351 | 0.307 |
| `758fc2d` | 2026-12-20 | 0/5 | 0.0132 | 0.0004 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.002 | 0 | 0.355 | 0.31 |
| `de79529` | 2026-12-20 | 0/2 | 0.0144 | 0.0005 | 6 | 6 | 0 | 0.006 | 0.001 | 0.002 | 0 | 0.355 | 0.31 |

### `test_ac2_001_competencia_por_el_mismo_bloque`

| Campo | Valor |
| --- | --- |
| Salud | 90/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 09db5d1 (2026-10-06 00:14:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC2-001] |
| Archivo de implementación | src/solicitudes/tests/test_validacion_de_solicitudes.py |
| Criterio de aceptación | AC2: Solicitudes en competencia mostradas juntas |
| Descripción del criterio | Cuando dos o más solicitudes pidan el mismo bloque en la misma fecha, la vista debe mostrarlas juntas para poder compararlas |
| Descripción del caso de prueba | Dos o más solicitudes por el mismo bloque y fecha (confirmar que se muestran juntas, con los datos de cada una para compararlas) |
| Nota | Los topes los arma el navegador agrupando por fecha y bloque (por id, no por hora). La prueba arma los grupos con la misma regla sobre los datos del servidor; no verifica el dibujo.<br><br>Ajuste de salud: El panel del validador carga los bloques por área en cada apertura. De los bloques por área de US-05 (`7770bef`) vienen `consultas_db` +1, `consultas_lectura` +1, `memoria_peak_mb` +79 KB, que no son de US-07. Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_50` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0313 | 0.0243 | 0.0278 | 0.0277 | 0.0278 | Mediana | 0.0314 | 100 |
| Verificación | 0.0001 | 0 | 0.0001 | 8.7e-5 | 0.0001 | Mediana | 0.0001 | 100 |
| Consultas DB | 15 | 11 | 14 | 13.4 | 14 | Mediana | 15 | 86 |
| Lectura | 15 | 11 | 14 | 13.4 | 14 | Mediana | 15 | 86 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.01 | 0.008 | 0.01 | 0.00989 | 0.01 | Mediana | 0.013 | 100 |
| T. DB prom. | 0.0007 | 0.0006 | 0.0008 | 0.000739 | 0.0008 | Mediana | 0.0009 | 100 |
| Consulta lenta | 0.002 | 0.002 | 0.002 | 0.002 | 0.002 | Mediana | 0.002 | 100 |
| Duplicadas (abs.) | 1 | 0 | 1 | 0.737 | ≤2 | Absoluta | 1 | 100 |
| Mem. peak | 0.638 | 0.516 | 0.542 | 0.699 | 0.542 | Mediana | 2.39 | 35 |
| Mem. final | 0.22 | 0.201 | 0.21 | 0.355 | 0.21 | Mediana | 2.04 | 94 |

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
| `78208b6` | 2026-10-05 | 0/5 | 0.0137 | 0 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.412 | 0.136 |
| `124ae67` | 2026-10-05 | 0/5 | 0.02 | 0 | 9 | 9 | 0 | 0.006 | 0.0007 | 0.002 | 0 | 0.466 | 0.178 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.0201 | 0 | 9 | 9 | 0 | 0.007 | 0.0008 | 0.002 | 0 | 0.471 | 0.178 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.0202 | 0 | 9 | 9 | 0 | 0.007 | 0.0008 | 0.002 | 0 | 0.471 | 0.178 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0201 | 0 | 9 | 9 | 0 | 0.006 | 0.0007 | 0.002 | 0 | 0.472 | 0.179 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0207 | 0 | 9 | 9 | 0 | 0.008 | 0.0009 | 0.002 | 0 | 0.471 | 0.177 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0243 | 0.0001 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.536 | 0.207 |
| `528b490` | 2026-10-06 | 3/3 | 0.0243 | 0.0001 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.537 | 0.208 |
| `45106e9` | 2026-10-09 | 3/3 | 0.0243 | 0.0001 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.537 | 0.208 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0243 | 0 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.536 | 0.207 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0243 | 0 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.537 | 0.208 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0243 | 0 | 11 | 11 | 0 | 0.008 | 0.0007 | 0.002 | 0 | 0.537 | 0.208 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0243 | 0 | 11 | 11 | 0 | 0.008 | 0.0007 | 0.002 | 0 | 0.537 | 0.208 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0248 | 0.0001 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.536 | 0.207 |
| `2865189` | 2026-10-20 | 5/5 | 0.0248 | 0.0001 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.536 | 0.207 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0246 | 0 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.537 | 0.208 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0269 | 0.0001 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 0.516 | 0.201 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0269 | 0.0001 | 14 | 14 | 0 | 0.009 | 0.0006 | 0.002 | 1 | 0.521 | 0.205 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0267 | 0.0001 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.528 | 0.208 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0267 | 0.0001 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.528 | 0.208 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0267 | 0.0001 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.529 | 0.209 |
| `b706282` | 2026-11-02 | 5/5 | 0.0279 | 0.0001 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 0.53 | 0.208 |
| `e61af05` | 2026-11-03 | 5/5 | 0.0278 | 0.0001 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 0.54 | 0.208 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0275 | 0.0001 | 14 | 14 | 0 | 0.008 | 0.0006 | 0.002 | 1 | 0.541 | 0.209 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0276 | 0.0001 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 0.542 | 0.21 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0278 | 0.0001 | 14 | 14 | 0 | 0.008 | 0.0006 | 0.002 | 1 | 0.542 | 0.21 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0281 | 0.0001 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 0.542 | 0.21 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0305 | 0.0001 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 2.38 | 2.04 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.031 | 0.0001 | 14 | 14 | 0 | 0.009 | 0.0006 | 0.002 | 1 | 2.38 | 2.04 |
| `725d165` | 2026-11-10 | 3/3 | 0.031 | 0.0001 | 14 | 14 | 0 | 0.009 | 0.0006 | 0.002 | 1 | 2.39 | 2.04 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0283 | 0.0001 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 0.552 | 0.211 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0287 | 0.0001 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 0.55 | 0.209 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0287 | 0.0001 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 0.551 | 0.21 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0284 | 0.0001 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.552 | 0.211 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0283 | 0.0001 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 0.552 | 0.211 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0283 | 0.0001 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 0.552 | 0.211 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0286 | 0.0001 | 14 | 14 | 0 | 0.009 | 0.0006 | 0.002 | 1 | 0.552 | 0.211 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0286 | 0.0001 | 14 | 14 | 0 | 0.009 | 0.0006 | 0.002 | 1 | 0.552 | 0.211 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0311 | 0.0001 | 15 | 15 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.628 | 0.215 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0307 | 0.0001 | 15 | 15 | 0 | 0.011 | 0.0007 | 0.002 | 1 | 0.63 | 0.216 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0309 | 0.0001 | 15 | 15 | 0 | 0.012 | 0.0008 | 0.002 | 1 | 0.629 | 0.215 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.031 | 0.0001 | 15 | 15 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.627 | 0.214 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0314 | 0.0001 | 15 | 15 | 0 | 0.013 | 0.0009 | 0.002 | 1 | 0.635 | 0.218 |
| `de79529` | 2026-12-20 | 3/3 | 0.0313 | 0.0001 | 15 | 15 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.638 | 0.22 |

### `test_ac2_002_mismo_bloque_en_fechas_distintas`

| Campo | Valor |
| --- | --- |
| Salud | 91/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 09db5d1 (2026-10-06 00:14:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC2-002] |
| Archivo de implementación | src/solicitudes/tests/test_validacion_de_solicitudes.py |
| Criterio de aceptación | AC2: Solicitudes en competencia mostradas juntas |
| Descripción del criterio | Cuando dos o más solicitudes pidan el mismo bloque en la misma fecha, la vista debe mostrarlas juntas para poder compararlas |
| Descripción del caso de prueba | Mismo bloque en fechas distintas (verificar que las solicitudes de un mismo bloque en fechas diferentes no se agrupan) |
| Nota | El agrupamiento lo hace el componente en el navegador (ADR-G-13): el test comprueba los datos con que agrupa, no el dibujo.<br><br>Ajuste de salud: El panel del validador carga los bloques por área en cada apertura. De los bloques por área de US-05 (`7770bef`) vienen `consultas_db` +1, `consultas_lectura` +1, `memoria_peak_mb` +81 KB, que no son de US-07. Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_50` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0307 | 0.0242 | 0.0279 | 0.0275 | 0.0279 | Mediana | 0.0307 | 100 |
| Verificación | 0 | 0 | 0 | 5.3e-6 | 0 | Mediana | 0.0001 | 100 |
| Consultas DB | 15 | 11 | 14 | 13.4 | 14 | Mediana | 15 | 86 |
| Lectura | 15 | 11 | 14 | 13.4 | 14 | Mediana | 15 | 86 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.011 | 0.009 | 0.01 | 0.0101 | 0.01 | Mediana | 0.013 | 100 |
| T. DB prom. | 0.0007 | 0.0006 | 0.0008 | 0.000747 | 0.0008 | Mediana | 0.0009 | 100 |
| Consulta lenta | 0.002 | 0.002 | 0.002 | 0.002 | 0.002 | Mediana | 0.002 | 100 |
| Duplicadas (abs.) | 1 | 0 | 1 | 0.737 | ≤2 | Absoluta | 1 | 100 |
| Mem. peak | 0.627 | 0.508 | 0.534 | 0.69 | 0.534 | Mediana | 2.38 | 36 |
| Mem. final | 0.219 | 0.202 | 0.211 | 0.355 | 0.211 | Mediana | 2.04 | 100 |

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
| `78208b6` | 2026-10-05 | 0/5 | 0.0138 | 0 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.412 | 0.137 |
| `124ae67` | 2026-10-05 | 0/5 | 0.0198 | 0 | 9 | 9 | 0 | 0.007 | 0.0008 | 0.002 | 0 | 0.455 | 0.177 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.0201 | 0 | 9 | 9 | 0 | 0.007 | 0.0008 | 0.002 | 0 | 0.46 | 0.177 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.0198 | 0 | 9 | 9 | 0 | 0.007 | 0.0008 | 0.002 | 0 | 0.46 | 0.177 |
| `c199a04` | 2026-10-05 | 0/2 | 0.02 | 0 | 9 | 9 | 0 | 0.006 | 0.0007 | 0.002 | 0 | 0.461 | 0.178 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.02 | 0 | 9 | 9 | 0 | 0.007 | 0.0008 | 0.002 | 0 | 0.46 | 0.177 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0243 | 0 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.527 | 0.207 |
| `528b490` | 2026-10-06 | 3/3 | 0.0243 | 0 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.527 | 0.207 |
| `45106e9` | 2026-10-09 | 3/3 | 0.0243 | 0 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.528 | 0.208 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0243 | 0 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.526 | 0.206 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0243 | 0 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.527 | 0.207 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0243 | 0 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.527 | 0.207 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0243 | 0 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.526 | 0.207 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0246 | 0.0001 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.527 | 0.208 |
| `2865189` | 2026-10-20 | 5/5 | 0.0246 | 0 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.525 | 0.205 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0242 | 0 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.528 | 0.208 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0273 | 0.0001 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.508 | 0.202 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0273 | 0 | 14 | 14 | 0 | 0.012 | 0.0009 | 0.002 | 1 | 0.513 | 0.205 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0275 | 0 | 14 | 14 | 0 | 0.009 | 0.0006 | 0.002 | 1 | 0.518 | 0.207 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0275 | 0 | 14 | 14 | 0 | 0.009 | 0.0006 | 0.002 | 1 | 0.521 | 0.209 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0275 | 0 | 14 | 14 | 0 | 0.009 | 0.0006 | 0.002 | 1 | 0.518 | 0.207 |
| `b706282` | 2026-11-02 | 5/5 | 0.0268 | 0 | 14 | 14 | 0 | 0.009 | 0.0006 | 0.002 | 1 | 0.521 | 0.207 |
| `e61af05` | 2026-11-03 | 5/5 | 0.0278 | 0 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.53 | 0.208 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0281 | 0 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 0.532 | 0.21 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0276 | 0 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 0.534 | 0.21 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0283 | 0 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.534 | 0.211 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.028 | 0 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.535 | 0.211 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0303 | 0 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 2.37 | 2.04 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0301 | 0 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 2.38 | 2.04 |
| `725d165` | 2026-11-10 | 3/3 | 0.0301 | 0 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 2.38 | 2.04 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0277 | 0 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.545 | 0.212 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0285 | 0 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 0.544 | 0.211 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0285 | 0 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 0.543 | 0.211 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0283 | 0 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 0.544 | 0.212 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.028 | 0 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.544 | 0.212 |
| `287be7d` | 2026-12-10 | 3/3 | 0.028 | 0 | 14 | 14 | 0 | 0.009 | 0.0006 | 0.002 | 1 | 0.544 | 0.212 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0283 | 0 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 0.544 | 0.211 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0283 | 0 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 0.544 | 0.212 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0307 | 0 | 15 | 15 | 0 | 0.013 | 0.0009 | 0.002 | 1 | 0.62 | 0.215 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0298 | 0 | 15 | 15 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.62 | 0.215 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0307 | 0 | 15 | 15 | 0 | 0.013 | 0.0009 | 0.002 | 1 | 0.619 | 0.215 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0302 | 0 | 15 | 15 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.62 | 0.216 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0307 | 0 | 15 | 15 | 0 | 0.011 | 0.0007 | 0.002 | 1 | 0.628 | 0.22 |
| `de79529` | 2026-12-20 | 3/3 | 0.0307 | 0 | 15 | 15 | 0 | 0.011 | 0.0007 | 0.002 | 1 | 0.627 | 0.219 |

### `test_ac2_003_coincidencia_en_uno_de_varios_bloques`

| Campo | Valor |
| --- | --- |
| Salud | 90/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 09db5d1 (2026-10-06 00:14:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC2-003] |
| Archivo de implementación | src/solicitudes/tests/test_validacion_de_solicitudes.py |
| Criterio de aceptación | AC2: Solicitudes en competencia mostradas juntas |
| Descripción del criterio | Cuando dos o más solicitudes pidan el mismo bloque en la misma fecha, la vista debe mostrarlas juntas para poder compararlas |
| Descripción del caso de prueba | Solicitudes de varios bloques que coinciden en uno (asegurar que dos solicitudes que comparten solo uno de sus bloques se muestran en competencia, indicando qué otros bloques pide cada una) |
| Nota | Ajuste de salud: El panel del validador carga los bloques por área en cada apertura. De los bloques por área de US-05 (`7770bef`) vienen `consultas_db` +1, `consultas_lectura` +1, `memoria_peak_mb` +79 KB, que no son de US-07. Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_50` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0309 | 0.0241 | 0.0276 | 0.0275 | 0.0276 | Mediana | 0.0311 | 100 |
| Verificación | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| Consultas DB | 15 | 11 | 14 | 13.4 | 14 | Mediana | 15 | 86 |
| Lectura | 15 | 11 | 14 | 13.4 | 14 | Mediana | 15 | 86 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.012 | 0.008 | 0.01 | 0.00997 | 0.01 | Mediana | 0.013 | 100 |
| T. DB prom. | 0.0008 | 0.0006 | 0.0007 | 0.000737 | 0.0007 | Mediana | 0.0009 | 100 |
| Consulta lenta | 0.002 | 0.002 | 0.002 | 0.002 | 0.002 | Mediana | 0.002 | 100 |
| Duplicadas (abs.) | 1 | 0 | 1 | 0.737 | ≤2 | Absoluta | 1 | 100 |
| Mem. peak | 0.629 | 0.509 | 0.534 | 0.692 | 0.534 | Mediana | 2.38 | 35 |
| Mem. final | 0.219 | 0.201 | 0.21 | 0.355 | 0.21 | Mediana | 2.04 | 97 |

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
| `78208b6` | 2026-10-05 | 0/5 | 0.0138 | 0 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.411 | 0.137 |
| `124ae67` | 2026-10-05 | 0/5 | 0.0197 | 0 | 9 | 9 | 0 | 0.007 | 0.0008 | 0.002 | 0 | 0.458 | 0.179 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.0202 | 0 | 9 | 9 | 0 | 0.007 | 0.0008 | 0.002 | 0 | 0.464 | 0.178 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.0198 | 0 | 9 | 9 | 0 | 0.008 | 0.0009 | 0.002 | 0 | 0.464 | 0.179 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0208 | 0 | 9 | 9 | 0 | 0.008 | 0.0009 | 0.002 | 0 | 0.464 | 0.179 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0204 | 0 | 9 | 9 | 0 | 0.008 | 0.0009 | 0.002 | 0 | 0.464 | 0.179 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0242 | 0 | 11 | 11 | 0 | 0.008 | 0.0007 | 0.002 | 0 | 0.529 | 0.208 |
| `528b490` | 2026-10-06 | 3/3 | 0.0242 | 0 | 11 | 11 | 0 | 0.008 | 0.0007 | 0.002 | 0 | 0.529 | 0.207 |
| `45106e9` | 2026-10-09 | 3/3 | 0.0242 | 0 | 11 | 11 | 0 | 0.008 | 0.0007 | 0.002 | 0 | 0.53 | 0.208 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0242 | 0 | 11 | 11 | 0 | 0.008 | 0.0007 | 0.002 | 0 | 0.529 | 0.207 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0242 | 0 | 11 | 11 | 0 | 0.008 | 0.0007 | 0.002 | 0 | 0.53 | 0.208 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0242 | 0 | 11 | 11 | 0 | 0.008 | 0.0007 | 0.002 | 0 | 0.529 | 0.207 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0242 | 0 | 11 | 11 | 0 | 0.008 | 0.0007 | 0.002 | 0 | 0.53 | 0.208 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0241 | 0 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.53 | 0.208 |
| `2865189` | 2026-10-20 | 5/5 | 0.0244 | 0 | 11 | 11 | 0 | 0.01 | 0.0009 | 0.002 | 0 | 0.529 | 0.207 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0247 | 0 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.529 | 0.207 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0272 | 0 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.509 | 0.201 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0264 | 0 | 14 | 14 | 0 | 0.008 | 0.0006 | 0.002 | 1 | 0.514 | 0.204 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0272 | 0 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 0.521 | 0.208 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0272 | 0 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 0.52 | 0.208 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0271 | 0 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.522 | 0.21 |
| `b706282` | 2026-11-02 | 5/5 | 0.0274 | 0 | 14 | 14 | 0 | 0.009 | 0.0006 | 0.002 | 1 | 0.52 | 0.205 |
| `e61af05` | 2026-11-03 | 5/5 | 0.028 | 0 | 14 | 14 | 0 | 0.012 | 0.0009 | 0.002 | 1 | 0.531 | 0.207 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0271 | 0 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.532 | 0.208 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0276 | 0 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.534 | 0.209 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0279 | 0 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.534 | 0.209 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0278 | 0 | 14 | 14 | 0 | 0.009 | 0.0006 | 0.002 | 1 | 0.535 | 0.21 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0304 | 0 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 2.37 | 2.04 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0301 | 0 | 14 | 14 | 0 | 0.012 | 0.0009 | 0.002 | 1 | 2.38 | 2.04 |
| `725d165` | 2026-11-10 | 3/3 | 0.0301 | 0 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 2.38 | 2.04 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0277 | 0 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.544 | 0.211 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0284 | 0 | 14 | 14 | 0 | 0.009 | 0.0006 | 0.002 | 1 | 0.544 | 0.211 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0284 | 0 | 14 | 14 | 0 | 0.009 | 0.0006 | 0.002 | 1 | 0.543 | 0.21 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0284 | 0 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 0.545 | 0.211 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0276 | 0 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.545 | 0.212 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0276 | 0 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.545 | 0.211 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0283 | 0 | 14 | 14 | 0 | 0.012 | 0.0009 | 0.002 | 1 | 0.545 | 0.211 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0283 | 0 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.544 | 0.211 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0311 | 0 | 15 | 15 | 0 | 0.011 | 0.0007 | 0.002 | 1 | 0.621 | 0.215 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0303 | 0 | 15 | 15 | 0 | 0.011 | 0.0007 | 0.002 | 1 | 0.621 | 0.215 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0307 | 0 | 15 | 15 | 0 | 0.012 | 0.0008 | 0.002 | 1 | 0.622 | 0.216 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0305 | 0 | 15 | 15 | 0 | 0.013 | 0.0009 | 0.002 | 1 | 0.62 | 0.214 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0309 | 0 | 15 | 15 | 0 | 0.012 | 0.0008 | 0.002 | 1 | 0.631 | 0.221 |
| `de79529` | 2026-12-20 | 3/3 | 0.0309 | 0 | 15 | 15 | 0 | 0.012 | 0.0008 | 0.002 | 1 | 0.629 | 0.219 |

### `test_ac2_004_orden_por_prioridad_del_area`

| Campo | Valor |
| --- | --- |
| Salud | 90/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 124ae67 (2026-10-05 11:41:08) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC2-004] |
| Archivo de implementación | src/solicitudes/tests/test_validacion_de_solicitudes.py |
| Criterio de aceptación | AC2: Solicitudes en competencia mostradas juntas |
| Descripción del criterio | Cuando dos o más solicitudes pidan el mismo bloque en la misma fecha, la vista debe mostrarlas juntas para poder compararlas |
| Descripción del caso de prueba | Orden por prioridad del área (comprobar que dentro del grupo las solicitudes se ordenan por la prioridad de su área y se sugiere la de mayor prioridad) |
| Nota | El orden y la sugerencia los calcula el navegador con la prioridad de cada área, que el servidor entrega en `areas`. La prueba verifica que los datos permiten ese orden; no verifica la sugerencia dibujada. El orden y la sugerencia de cuál aprobar los hace el componente en el navegador (ADR-G-13): el test ordena con los datos que entrega el servidor.<br><br>Ajuste de salud: El panel del validador carga los bloques por área en cada apertura. De los bloques por área de US-05 (`7770bef`) vienen `consultas_db` +1, `consultas_lectura` +1, `memoria_peak_mb` +81 KB, que no son de US-07. Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_50` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0309 | 0.02 | 0.0273 | 0.0266 | 0.0273 | Mediana | 0.031 | 100 |
| Verificación | 0 | 0 | 0 | 1.6e-5 | 0 | Mediana | 0.0001 | 100 |
| Consultas DB | 15 | 9 | 14 | 12.9 | 14 | Mediana | 15 | 86 |
| Lectura | 15 | 9 | 14 | 12.9 | 14 | Mediana | 15 | 86 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.012 | 0.006 | 0.01 | 0.00991 | 0.01 | Mediana | 0.014 | 100 |
| T. DB prom. | 0.0008 | 0.0005 | 0.0008 | 0.00077 | 0.0008 | Mediana | 0.0009 | 100 |
| Consulta lenta | 0.002 | 0.002 | 0.002 | 0.002 | 0.002 | Mediana | 0.002 | 100 |
| Duplicadas (abs.) | 1 | 0 | 1 | 0.651 | ≤2 | Absoluta | 1 | 100 |
| Mem. peak | 0.628 | 0.455 | 0.53 | 0.663 | 0.53 | Mediana | 2.38 | 32 |
| Mem. final | 0.219 | 0.176 | 0.208 | 0.333 | 0.208 | Mediana | 2.04 | 94 |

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
| `78208b6` | 2026-10-05 | 0/5 | 0.0136 | 0.0004 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.412 | 0.136 |
| `124ae67` | 2026-10-05 | 5/5 | 0.02 | 0 | 9 | 9 | 0 | 0.006 | 0.0007 | 0.002 | 0 | 0.455 | 0.176 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0201 | 0 | 9 | 9 | 0 | 0.007 | 0.0008 | 0.002 | 0 | 0.461 | 0.176 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0201 | 0 | 9 | 9 | 0 | 0.007 | 0.0008 | 0.002 | 0 | 0.461 | 0.177 |
| `c199a04` | 2026-10-05 | 3/3 | 0.02 | 0 | 9 | 9 | 0 | 0.007 | 0.0008 | 0.002 | 0 | 0.461 | 0.177 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.02 | 0 | 9 | 9 | 0 | 0.007 | 0.0008 | 0.002 | 0 | 0.461 | 0.176 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0243 | 0 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.527 | 0.207 |
| `528b490` | 2026-10-06 | 3/3 | 0.0243 | 0 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.528 | 0.207 |
| `45106e9` | 2026-10-09 | 3/3 | 0.0243 | 0 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.529 | 0.208 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0243 | 0 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.526 | 0.206 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0243 | 0 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.527 | 0.206 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0243 | 0 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.528 | 0.207 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0243 | 0 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.527 | 0.207 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0246 | 0 | 11 | 11 | 0 | 0.01 | 0.0009 | 0.002 | 0 | 0.527 | 0.207 |
| `2865189` | 2026-10-20 | 5/5 | 0.0249 | 0.0001 | 11 | 11 | 0 | 0.01 | 0.0009 | 0.002 | 0 | 0.527 | 0.206 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0249 | 0.0001 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.527 | 0.207 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.027 | 0.0001 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 0.508 | 0.202 |
| `da01bef` | 2026-11-02 | 5/5 | 0.027 | 0 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 0.512 | 0.204 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0265 | 0 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 0.517 | 0.206 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0265 | 0 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 0.517 | 0.206 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0265 | 0 | 14 | 14 | 0 | 0.009 | 0.0006 | 0.002 | 1 | 0.517 | 0.206 |
| `b706282` | 2026-11-02 | 5/5 | 0.027 | 0 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.517 | 0.204 |
| `e61af05` | 2026-11-03 | 5/5 | 0.0279 | 0.0001 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.53 | 0.208 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0273 | 0 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.531 | 0.209 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0278 | 0 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 0.531 | 0.208 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0277 | 0 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.533 | 0.209 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0279 | 0.0001 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.532 | 0.209 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0299 | 0 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 2.37 | 2.04 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0306 | 0 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 2.37 | 2.04 |
| `725d165` | 2026-11-10 | 3/3 | 0.0301 | 0 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 2.38 | 2.04 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0285 | 0 | 14 | 14 | 0 | 0.012 | 0.0009 | 0.002 | 1 | 0.543 | 0.211 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0281 | 0 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 0.542 | 0.21 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0281 | 0 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 0.542 | 0.21 |
| `63c714a` | 2026-12-10 | 5/5 | 0.028 | 0 | 14 | 14 | 0 | 0.009 | 0.0006 | 0.002 | 1 | 0.544 | 0.211 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0279 | 0 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.542 | 0.21 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0279 | 0 | 14 | 14 | 0 | 0.007 | 0.0005 | 0.002 | 1 | 0.542 | 0.21 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0282 | 0 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 0.542 | 0.21 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0282 | 0 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.542 | 0.21 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0305 | 0 | 15 | 15 | 0 | 0.011 | 0.0007 | 0.002 | 1 | 0.62 | 0.215 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0307 | 0 | 15 | 15 | 0 | 0.012 | 0.0008 | 0.002 | 1 | 0.619 | 0.215 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0307 | 0.0001 | 15 | 15 | 0 | 0.012 | 0.0008 | 0.002 | 1 | 0.62 | 0.215 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.031 | 0.0001 | 15 | 15 | 0 | 0.014 | 0.0009 | 0.002 | 1 | 0.618 | 0.214 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0309 | 0 | 15 | 15 | 0 | 0.012 | 0.0008 | 0.002 | 1 | 0.628 | 0.219 |
| `de79529` | 2026-12-20 | 3/3 | 0.0309 | 0 | 15 | 15 | 0 | 0.012 | 0.0008 | 0.002 | 1 | 0.628 | 0.219 |

### `test_ac2_005_solicitud_sin_competencia`

| Campo | Valor |
| --- | --- |
| Salud | 90/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 09db5d1 (2026-10-06 00:14:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC2-005] |
| Archivo de implementación | src/solicitudes/tests/test_validacion_de_solicitudes.py |
| Criterio de aceptación | AC2: Solicitudes en competencia mostradas juntas |
| Descripción del criterio | Cuando dos o más solicitudes pidan el mismo bloque en la misma fecha, la vista debe mostrarlas juntas para poder compararlas |
| Descripción del caso de prueba | Solicitud sin competencia (verificar que una solicitud que nadie más disputa se presenta sola, sin agruparse con otras) |
| Nota | Ajuste de salud: El panel del validador carga los bloques por área en cada apertura. De los bloques por área de US-05 (`7770bef`) vienen `consultas_db` +1, `consultas_lectura` +1, `memoria_peak_mb` +82 KB, que no son de US-07. Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_50` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0308 | 0.0243 | 0.028 | 0.0274 | 0.028 | Mediana | 0.0311 | 100 |
| Verificación | 0 | 0 | 0 | 1.8e-5 | 0 | Mediana | 0.0001 | 100 |
| Consultas DB | 15 | 11 | 14 | 13.4 | 14 | Mediana | 15 | 86 |
| Lectura | 15 | 11 | 14 | 13.4 | 14 | Mediana | 15 | 86 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.011 | 0.008 | 0.01 | 0.00984 | 0.01 | Mediana | 0.012 | 100 |
| T. DB prom. | 0.0007 | 0.0006 | 0.00075 | 0.000737 | 0.00075 | Mediana | 0.0009 | 100 |
| Consulta lenta | 0.002 | 0.002 | 0.002 | 0.002 | 0.002 | Mediana | 0.002 | 100 |
| Duplicadas (abs.) | 1 | 0 | 1 | 0.737 | ≤2 | Absoluta | 1 | 100 |
| Mem. peak | 0.627 | 0.506 | 0.531 | 0.689 | 0.531 | Mediana | 2.38 | 34 |
| Mem. final | 0.218 | 0.201 | 0.209 | 0.353 | 0.209 | Mediana | 2.04 | 97 |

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
| `78208b6` | 2026-10-05 | 0/5 | 0.0138 | 0 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.412 | 0.136 |
| `124ae67` | 2026-10-05 | 0/5 | 0.0198 | 0 | 9 | 9 | 0 | 0.007 | 0.0008 | 0.002 | 0 | 0.455 | 0.176 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.02 | 0 | 9 | 9 | 0 | 0.007 | 0.0008 | 0.002 | 0 | 0.46 | 0.176 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.0198 | 0 | 9 | 9 | 0 | 0.007 | 0.0008 | 0.002 | 0 | 0.461 | 0.177 |
| `c199a04` | 2026-10-05 | 0/2 | 0.02 | 0 | 9 | 9 | 0 | 0.008 | 0.0009 | 0.002 | 0 | 0.462 | 0.178 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0201 | 0 | 9 | 9 | 0 | 0.007 | 0.0008 | 0.002 | 0 | 0.46 | 0.176 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0243 | 0 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.527 | 0.207 |
| `528b490` | 2026-10-06 | 3/3 | 0.0243 | 0 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.526 | 0.206 |
| `45106e9` | 2026-10-09 | 3/3 | 0.0243 | 0 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.528 | 0.208 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0243 | 0 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.527 | 0.206 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0243 | 0 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.525 | 0.205 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0243 | 0 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.528 | 0.208 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0243 | 0 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.527 | 0.207 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0247 | 0.0001 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.527 | 0.207 |
| `2865189` | 2026-10-20 | 5/5 | 0.0244 | 0 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.525 | 0.205 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0247 | 0.0001 | 11 | 11 | 0 | 0.01 | 0.0009 | 0.002 | 0 | 0.526 | 0.206 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0271 | 0 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 0.506 | 0.201 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0271 | 0.0001 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 0.511 | 0.204 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0264 | 0 | 14 | 14 | 0 | 0.008 | 0.0006 | 0.002 | 1 | 0.516 | 0.205 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0264 | 0 | 14 | 14 | 0 | 0.008 | 0.0006 | 0.002 | 1 | 0.518 | 0.207 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0264 | 0 | 14 | 14 | 0 | 0.008 | 0.0006 | 0.002 | 1 | 0.516 | 0.205 |
| `b706282` | 2026-11-02 | 5/5 | 0.0271 | 0 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.518 | 0.205 |
| `e61af05` | 2026-11-03 | 5/5 | 0.0282 | 0.0001 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.53 | 0.208 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0279 | 0 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 0.532 | 0.21 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0274 | 0 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.532 | 0.209 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0281 | 0 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.53 | 0.207 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0278 | 0 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 0.531 | 0.208 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0301 | 0 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 2.37 | 2.04 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0299 | 0 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 2.37 | 2.04 |
| `725d165` | 2026-11-10 | 3/3 | 0.0299 | 0 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 2.38 | 2.04 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.028 | 0 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.542 | 0.211 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0281 | 0 | 14 | 14 | 0 | 0.008 | 0.0006 | 0.002 | 1 | 0.541 | 0.209 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0281 | 0 | 14 | 14 | 0 | 0.008 | 0.0006 | 0.002 | 1 | 0.541 | 0.209 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0281 | 0 | 14 | 14 | 0 | 0.008 | 0.0006 | 0.002 | 1 | 0.541 | 0.209 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.028 | 0.0001 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.544 | 0.212 |
| `287be7d` | 2026-12-10 | 3/3 | 0.028 | 0.0001 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.542 | 0.21 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0282 | 0 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 0.542 | 0.21 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0282 | 0 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 0.541 | 0.209 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0302 | 0.0001 | 15 | 15 | 0 | 0.012 | 0.0008 | 0.002 | 1 | 0.618 | 0.213 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0311 | 0 | 15 | 15 | 0 | 0.012 | 0.0008 | 0.002 | 1 | 0.617 | 0.213 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0306 | 0 | 15 | 15 | 0 | 0.011 | 0.0007 | 0.002 | 1 | 0.618 | 0.214 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0303 | 0 | 15 | 15 | 0 | 0.012 | 0.0008 | 0.002 | 1 | 0.618 | 0.213 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0308 | 0 | 15 | 15 | 0 | 0.011 | 0.0007 | 0.002 | 1 | 0.625 | 0.217 |
| `de79529` | 2026-12-20 | 3/3 | 0.0308 | 0 | 15 | 15 | 0 | 0.011 | 0.0007 | 0.002 | 1 | 0.627 | 0.218 |

### `test_ac3_001_aprobacion_en_competencia`

| Campo | Valor |
| --- | --- |
| Salud | 97/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 124ae67 (2026-10-05 11:41:08) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC3-001] |
| Archivo de implementación | src/solicitudes/tests/test_validacion_de_solicitudes.py |
| Criterio de aceptación | AC3: Una sola aprobación por bloque y fecha |
| Descripción del criterio | El validador debe poder aprobar a lo más una solicitud por bloque y fecha. Al aprobar una solicitud, las que piden alguno de sus bloques en esa fecha se rechazan enteras, aunque pidan también otros bloques; las que no compiten no cambian. |
| Descripción del caso de prueba | Aprobación de una solicitud en competencia (confirmar que aprobar una solicitud rechaza enteras las que piden alguno de sus bloques en esa fecha, y solo esas) |
| Nota | Costo explicado: `consultas_lectura` +1 en `fe9d8f1` (US-08), porque cada `POST` a `resolver_solicitud` consulta los grupos de la cuenta dos veces. No lleva ajuste: es la lectura que elimina la corrección de la Observación QA de AC3-001, y descontarla ocultaría ese costo evitable. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0206 | 0.0195 | 0.0202 | 0.0205 | 0.0202 | Mediana | 0.0227 | 100 |
| Verificación | 0.0047 | 0.0042 | 0.0044 | 0.0044 | 0.0044 | Mediana | 0.0047 | 100 |
| Consultas DB | 16 | 15 | 15 | 15.3 | 15 | Mediana | 16 | 87 |
| Lectura | 14 | 13 | 13 | 13.3 | 13 | Mediana | 14 | 85 |
| Escritura | 2 | 2 | 2 | 2 | 2 | Mediana | 2 | 100 |
| T. DB total | 0.008 | 0.004 | 0.007 | 0.00767 | 0.007 | Mediana | 0.012 | 100 |
| T. DB prom. | 0.0005 | 0.0003 | 0.0005 | 0.000507 | 0.0005 | Mediana | 0.0008 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.209 | 0.2 | 0.207 | 0.336 | 0.207 | Mediana | 2.04 | 100 |
| Mem. final | 0.161 | 0.153 | 0.159 | 0.289 | 0.159 | Mediana | 1.99 | 100 |

#### Observaciones QA

| Prioridad | Comentario |
| --- | --- |
| Baja | Costo evitable desde `fe9d8f1` hasta hoy: cada `POST` a `resolver_solicitud` consulta los grupos de la cuenta dos veces, y el historial de validación (US-11) hace dos `SELECT 1 … auth_group` idénticos. Es la lectura de más que tienen 16 tests de AC3 a AC6.<br>Causa: `puede_validar` (`solicitudes/views.py`, línea 59) evalúa `es_administrador` y después `tiene_rol(Rol.VALIDADOR)`, cada uno con su consulta; `_envoltorio_validacion` (línea 103) vuelve a llamar a `es_administrador`, y `tiene_rol` no guarda el resultado.<br>Corrección: `tiene_rol(Rol.ADMINISTRADOR, Rol.VALIDADOR)` resuelve los dos roles en una sola consulta (sin olvidar `is_active`), o guardar los roles de la cuenta durante la petición.<br>Impacto: una consulta menos por resolución y otra en el historial de validación (US-08 la ve en sus pantallas por rol). No cambia quién puede validar. |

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
| `78208b6` | 2026-10-05 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00449 | 0.00319 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0199 | 0.0042 | 15 | 13 | 2 | 0.009 | 0.0006 | 0.001 | 0 | 0.21 | 0.163 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.02 | 0.0045 | 15 | 13 | 2 | 0.007 | 0.0005 | 0.001 | 0 | 0.212 | 0.165 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0201 | 0.0042 | 15 | 13 | 2 | 0.006 | 0.0004 | 0.001 | 0 | 0.212 | 0.165 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0196 | 0.0042 | 15 | 13 | 2 | 0.006 | 0.0004 | 0.001 | 0 | 0.21 | 0.163 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0196 | 0.0042 | 15 | 13 | 2 | 0.006 | 0.0004 | 0.001 | 0 | 0.21 | 0.163 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0202 | 0.0042 | 15 | 13 | 2 | 0.01 | 0.0007 | 0.001 | 0 | 0.214 | 0.167 |
| `528b490` | 2026-10-06 | 3/3 | 0.0202 | 0.0042 | 15 | 13 | 2 | 0.007 | 0.0005 | 0.001 | 0 | 0.214 | 0.167 |
| `45106e9` | 2026-10-09 | 3/3 | 0.0202 | 0.0042 | 15 | 13 | 2 | 0.007 | 0.0005 | 0.001 | 0 | 0.214 | 0.167 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0202 | 0.0042 | 15 | 13 | 2 | 0.007 | 0.0005 | 0.001 | 0 | 0.214 | 0.166 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0202 | 0.0042 | 15 | 13 | 2 | 0.007 | 0.0005 | 0.001 | 0 | 0.214 | 0.167 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0202 | 0.0042 | 15 | 13 | 2 | 0.007 | 0.0005 | 0.001 | 0 | 0.213 | 0.166 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0202 | 0.0042 | 15 | 13 | 2 | 0.007 | 0.0005 | 0.001 | 0 | 0.214 | 0.167 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0204 | 0.0045 | 15 | 13 | 2 | 0.009 | 0.0006 | 0.001 | 0 | 0.214 | 0.167 |
| `2865189` | 2026-10-20 | 5/5 | 0.0202 | 0.0043 | 15 | 13 | 2 | 0.009 | 0.0006 | 0.001 | 0 | 0.214 | 0.167 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0204 | 0.0045 | 15 | 13 | 2 | 0.008 | 0.0005 | 0.001 | 0 | 0.214 | 0.167 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0195 | 0.0045 | 15 | 13 | 2 | 0.005 | 0.0003 | 0.001 | 0 | 0.2 | 0.153 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0202 | 0.0044 | 15 | 13 | 2 | 0.004 | 0.0003 | 0.001 | 0 | 0.204 | 0.156 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0198 | 0.0045 | 15 | 13 | 2 | 0.006 | 0.0004 | 0.001 | 0 | 0.203 | 0.155 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0198 | 0.0045 | 15 | 13 | 2 | 0.006 | 0.0004 | 0.001 | 0 | 0.203 | 0.156 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0198 | 0.0045 | 15 | 13 | 2 | 0.006 | 0.0004 | 0.001 | 0 | 0.203 | 0.156 |
| `b706282` | 2026-11-02 | 5/5 | 0.02 | 0.0043 | 15 | 13 | 2 | 0.009 | 0.0006 | 0.001 | 0 | 0.202 | 0.154 |
| `e61af05` | 2026-11-03 | 3/3 | 0.02 | 0.0043 | 15 | 13 | 2 | 0.009 | 0.0006 | 0.001 | 0 | 0.203 | 0.156 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0206 | 0.0044 | 15 | 13 | 2 | 0.009 | 0.0006 | 0.001 | 0 | 0.206 | 0.159 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0204 | 0.0044 | 15 | 13 | 2 | 0.009 | 0.0006 | 0.001 | 0 | 0.206 | 0.159 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0204 | 0.0044 | 15 | 13 | 2 | 0.007 | 0.0005 | 0.001 | 0 | 0.205 | 0.158 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0198 | 0.0046 | 15 | 13 | 2 | 0.009 | 0.0006 | 0.001 | 0 | 0.205 | 0.158 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0227 | 0.0044 | 15 | 13 | 2 | 0.006 | 0.0004 | 0.001 | 0 | 2.04 | 1.99 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0225 | 0.0043 | 15 | 13 | 2 | 0.01 | 0.0007 | 0.001 | 0 | 2.04 | 1.99 |
| `725d165` | 2026-11-10 | 3/3 | 0.0225 | 0.0043 | 15 | 13 | 2 | 0.01 | 0.0007 | 0.001 | 0 | 2.04 | 1.99 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0202 | 0.0047 | 15 | 13 | 2 | 0.007 | 0.0005 | 0.001 | 0 | 0.205 | 0.158 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0211 | 0.0047 | 16 | 14 | 2 | 0.008 | 0.0005 | 0.001 | 0 | 0.206 | 0.158 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0211 | 0.0047 | 16 | 14 | 2 | 0.008 | 0.0005 | 0.001 | 0 | 0.205 | 0.157 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0206 | 0.0042 | 16 | 14 | 2 | 0.007 | 0.0004 | 0.001 | 0 | 0.207 | 0.159 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.021 | 0.0045 | 16 | 14 | 2 | 0.007 | 0.0004 | 0.001 | 0 | 0.206 | 0.158 |
| `287be7d` | 2026-12-10 | 3/3 | 0.021 | 0.0045 | 16 | 14 | 2 | 0.007 | 0.0004 | 0.001 | 0 | 0.207 | 0.159 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0208 | 0.0045 | 16 | 14 | 2 | 0.007 | 0.0004 | 0.001 | 0 | 0.207 | 0.159 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0208 | 0.0045 | 16 | 14 | 2 | 0.007 | 0.0004 | 0.001 | 0 | 0.208 | 0.16 |
| `7770bef` | 2026-12-15 | 5/5 | 0.021 | 0.0042 | 16 | 14 | 2 | 0.011 | 0.0007 | 0.001 | 0 | 0.206 | 0.159 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0213 | 0.0044 | 16 | 14 | 2 | 0.009 | 0.0006 | 0.001 | 0 | 0.206 | 0.158 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0211 | 0.0046 | 16 | 14 | 2 | 0.012 | 0.0008 | 0.001 | 0 | 0.206 | 0.158 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0206 | 0.0043 | 16 | 14 | 2 | 0.007 | 0.0004 | 0.001 | 0 | 0.207 | 0.159 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0206 | 0.0047 | 16 | 14 | 2 | 0.008 | 0.0005 | 0.001 | 0 | 0.209 | 0.161 |
| `de79529` | 2026-12-20 | 3/3 | 0.0206 | 0.0047 | 16 | 14 | 2 | 0.008 | 0.0005 | 0.001 | 0 | 0.209 | 0.161 |

### `test_ac3_002_segunda_aprobacion_del_mismo_bloque`

| Campo | Valor |
| --- | --- |
| Salud | 96/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 124ae67 (2026-10-05 11:41:08) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC3-002] |
| Archivo de implementación | src/solicitudes/tests/test_validacion_de_solicitudes.py |
| Criterio de aceptación | AC3: Una sola aprobación por bloque y fecha |
| Descripción del criterio | El validador debe poder aprobar a lo más una solicitud por bloque y fecha. Al aprobar una solicitud, las que piden alguno de sus bloques en esa fecha se rechazan enteras, aunque pidan también otros bloques; las que no compiten no cambian. |
| Descripción del caso de prueba | Segunda aprobación del mismo bloque y fecha (asegurar que no se puede aprobar una solicitud si cualquiera de sus bloques ya está aprobado para otra ese día) |
| Nota | Costo explicado: `consultas_lectura` +1 en `fe9d8f1` (US-08), porque cada `POST` a `resolver_solicitud` consulta los grupos de la cuenta dos veces. No lleva ajuste: es la lectura que elimina la corrección de la Observación QA de AC3-001, y descontarla ocultaría ese costo evitable. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0179 | 0.0159 | 0.0169 | 0.0171 | 0.0169 | Mediana | 0.0187 | 100 |
| Verificación | 0.0012 | 0.0012 | 0.0013 | 0.00126 | 0.0013 | Mediana | 0.0014 | 100 |
| Consultas DB | 11 | 10 | 10 | 10.3 | 10 | Mediana | 11 | 80 |
| Lectura | 11 | 10 | 10 | 10.3 | 10 | Mediana | 11 | 80 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.008 | 0.004 | 0.006 | 0.00653 | 0.006 | Mediana | 0.01 | 100 |
| T. DB prom. | 0.0007 | 0.0004 | 0.0006 | 0.000626 | 0.0006 | Mediana | 0.0009 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 1 | 1 | 1 | 1 | ≤2 | Absoluta | 1 | 100 |
| Mem. peak | 0.202 | 0.196 | 0.201 | 0.331 | 0.201 | Mediana | 2.03 | 100 |
| Mem. final | 0.156 | 0.152 | 0.155 | 0.287 | 0.155 | Mediana | 1.99 | 100 |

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
| `78208b6` | 2026-10-05 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00436 | 0.00306 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0166 | 0.0013 | 10 | 10 | 0 | 0.007 | 0.0007 | 0.001 | 1 | 0.21 | 0.166 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0169 | 0.0013 | 10 | 10 | 0 | 0.008 | 0.0008 | 0.001 | 1 | 0.211 | 0.166 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0159 | 0.0013 | 10 | 10 | 0 | 0.005 | 0.0005 | 0.001 | 1 | 0.21 | 0.166 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0159 | 0.0013 | 10 | 10 | 0 | 0.005 | 0.0005 | 0.001 | 1 | 0.211 | 0.167 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0159 | 0.0013 | 10 | 10 | 0 | 0.005 | 0.0005 | 0.001 | 1 | 0.21 | 0.166 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0166 | 0.0012 | 10 | 10 | 0 | 0.008 | 0.0008 | 0.001 | 1 | 0.213 | 0.168 |
| `528b490` | 2026-10-06 | 3/3 | 0.0166 | 0.0012 | 10 | 10 | 0 | 0.006 | 0.0006 | 0.001 | 1 | 0.212 | 0.167 |
| `45106e9` | 2026-10-09 | 3/3 | 0.0166 | 0.0012 | 10 | 10 | 0 | 0.006 | 0.0006 | 0.001 | 1 | 0.211 | 0.167 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0166 | 0.0012 | 10 | 10 | 0 | 0.006 | 0.0006 | 0.001 | 1 | 0.212 | 0.168 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0166 | 0.0012 | 10 | 10 | 0 | 0.006 | 0.0006 | 0.001 | 1 | 0.212 | 0.167 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0166 | 0.0012 | 10 | 10 | 0 | 0.006 | 0.0006 | 0.001 | 1 | 0.211 | 0.166 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0166 | 0.0012 | 10 | 10 | 0 | 0.006 | 0.0006 | 0.001 | 1 | 0.212 | 0.167 |
| `94b675a` | 2026-10-09 | 5/5 | 0.017 | 0.0013 | 10 | 10 | 0 | 0.006 | 0.0006 | 0.001 | 1 | 0.211 | 0.167 |
| `2865189` | 2026-10-20 | 5/5 | 0.0169 | 0.0013 | 10 | 10 | 0 | 0.008 | 0.0008 | 0.001 | 1 | 0.21 | 0.166 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.017 | 0.0013 | 10 | 10 | 0 | 0.008 | 0.0008 | 0.001 | 1 | 0.212 | 0.167 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.017 | 0.0013 | 10 | 10 | 0 | 0.007 | 0.0007 | 0.001 | 1 | 0.196 | 0.152 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0169 | 0.0013 | 10 | 10 | 0 | 0.004 | 0.0004 | 0.001 | 1 | 0.199 | 0.154 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0164 | 0.0013 | 10 | 10 | 0 | 0.006 | 0.0006 | 0.001 | 1 | 0.199 | 0.154 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0164 | 0.0013 | 10 | 10 | 0 | 0.006 | 0.0006 | 0.001 | 1 | 0.199 | 0.154 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0164 | 0.0013 | 10 | 10 | 0 | 0.006 | 0.0006 | 0.001 | 1 | 0.2 | 0.155 |
| `b706282` | 2026-11-02 | 5/5 | 0.0168 | 0.0012 | 10 | 10 | 0 | 0.007 | 0.0007 | 0.001 | 1 | 0.197 | 0.153 |
| `e61af05` | 2026-11-03 | 3/3 | 0.0168 | 0.0012 | 10 | 10 | 0 | 0.007 | 0.0007 | 0.001 | 1 | 0.198 | 0.153 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0163 | 0.0013 | 10 | 10 | 0 | 0.005 | 0.0005 | 0.001 | 1 | 0.198 | 0.153 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0163 | 0.0013 | 10 | 10 | 0 | 0.005 | 0.0005 | 0.001 | 1 | 0.199 | 0.154 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0167 | 0.0013 | 10 | 10 | 0 | 0.004 | 0.0004 | 0.001 | 1 | 0.198 | 0.153 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0168 | 0.0012 | 10 | 10 | 0 | 0.007 | 0.0007 | 0.001 | 1 | 0.199 | 0.154 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0187 | 0.0013 | 10 | 10 | 0 | 0.007 | 0.0007 | 0.001 | 1 | 2.03 | 1.99 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0185 | 0.0012 | 10 | 10 | 0 | 0.005 | 0.0005 | 0.001 | 1 | 2.03 | 1.99 |
| `725d165` | 2026-11-10 | 3/3 | 0.0185 | 0.0012 | 10 | 10 | 0 | 0.005 | 0.0005 | 0.001 | 1 | 2.03 | 1.99 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.017 | 0.0014 | 10 | 10 | 0 | 0.007 | 0.0007 | 0.001 | 1 | 0.199 | 0.154 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0175 | 0.0013 | 11 | 11 | 0 | 0.008 | 0.0007 | 0.001 | 1 | 0.199 | 0.153 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0175 | 0.0013 | 11 | 11 | 0 | 0.008 | 0.0007 | 0.001 | 1 | 0.2 | 0.155 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0178 | 0.0013 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.001 | 1 | 0.2 | 0.154 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0176 | 0.0012 | 11 | 11 | 0 | 0.007 | 0.0006 | 0.001 | 1 | 0.201 | 0.155 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0176 | 0.0012 | 11 | 11 | 0 | 0.007 | 0.0006 | 0.001 | 1 | 0.201 | 0.155 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0177 | 0.0012 | 11 | 11 | 0 | 0.006 | 0.0005 | 0.001 | 1 | 0.2 | 0.154 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0177 | 0.0012 | 11 | 11 | 0 | 0.006 | 0.0005 | 0.001 | 1 | 0.201 | 0.155 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0179 | 0.0012 | 11 | 11 | 0 | 0.007 | 0.0006 | 0.001 | 1 | 0.199 | 0.154 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0177 | 0.0012 | 11 | 11 | 0 | 0.01 | 0.0009 | 0.001 | 1 | 0.199 | 0.154 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0178 | 0.0013 | 11 | 11 | 0 | 0.008 | 0.0007 | 0.001 | 1 | 0.2 | 0.154 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0176 | 0.0013 | 11 | 11 | 0 | 0.005 | 0.0005 | 0.001 | 1 | 0.199 | 0.154 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0179 | 0.0012 | 11 | 11 | 0 | 0.008 | 0.0007 | 0.001 | 1 | 0.203 | 0.157 |
| `de79529` | 2026-12-20 | 3/3 | 0.0179 | 0.0012 | 11 | 11 | 0 | 0.008 | 0.0007 | 0.001 | 1 | 0.202 | 0.156 |

### `test_ac3_003_aprobaciones_simultaneas`

| Campo | Valor |
| --- | --- |
| Salud | 96/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 09db5d1 (2026-10-06 00:14:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC3-003] |
| Archivo de implementación | src/solicitudes/tests/test_validacion_de_solicitudes.py |
| Criterio de aceptación | AC3: Una sola aprobación por bloque y fecha |
| Descripción del criterio | El validador debe poder aprobar a lo más una solicitud por bloque y fecha. Al aprobar una solicitud, las que piden alguno de sus bloques en esa fecha se rechazan enteras, aunque pidan también otros bloques; las que no compiten no cambian. |
| Descripción del caso de prueba | Aprobaciones simultáneas de dos validadores (garantizar que si dos validadores aprueban a la vez solicitudes que compiten, solo una queda aceptada) |
| Nota | La simultaneidad se reproduce en secuencia: el segundo validador resuelve con la pantalla de antes. En producción `services.resolver` bloquea las filas de la solicitud y sus rivales (`SELECT … FOR UPDATE`) para que dos resoluciones a la vez se esperen.<br><br>Costo explicado: `consultas_lectura` +2 en `fe9d8f1` (US-08), porque cada `POST` a `resolver_solicitud` consulta los grupos de la cuenta dos veces. No lleva ajuste: es la lectura que elimina la corrección de la Observación QA de AC3-001, y descontarla ocultaría ese costo evitable. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0303 | 0.028 | 0.0291 | 0.0295 | 0.0291 | Mediana | 0.0316 | 100 |
| Verificación | 0.0015 | 0.0014 | 0.0015 | 0.00148 | 0.0015 | Mediana | 0.0016 | 100 |
| Consultas DB | 23 | 21 | 21 | 21.7 | 21 | Mediana | 23 | 81 |
| Lectura | 21 | 19 | 19 | 19.7 | 19 | Mediana | 21 | 79 |
| Escritura | 2 | 2 | 2 | 2 | 2 | Mediana | 2 | 100 |
| T. DB total | 0.01 | 0.007 | 0.012 | 0.0121 | 0.012 | Mediana | 0.017 | 100 |
| T. DB prom. | 0.0004 | 0.0003 | 0.0006 | 0.000553 | 0.0006 | Mediana | 0.0007 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.245 | 0.233 | 0.241 | 0.386 | 0.241 | Mediana | 2.07 | 100 |
| Mem. final | 0.202 | 0.193 | 0.199 | 0.345 | 0.199 | Mediana | 2.03 | 100 |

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
| `78208b6` | 2026-10-05 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00437 | 0.00307 |
| `124ae67` | 2026-10-05 | 0/5 | 0.0284 | 0.0006 | 21 | 19 | 2 | 0.009 | 0.0004 | 0.001 | 0 | 0.24 | 0.201 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.0284 | 0.0007 | 21 | 19 | 2 | 0.009 | 0.0004 | 0.001 | 0 | 0.243 | 0.203 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.0284 | 0.0007 | 21 | 19 | 2 | 0.009 | 0.0004 | 0.001 | 0 | 0.243 | 0.204 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0297 | 0.0006 | 21 | 19 | 2 | 0.014 | 0.0007 | 0.001 | 0 | 0.243 | 0.203 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0284 | 0.0007 | 21 | 19 | 2 | 0.014 | 0.0007 | 0.001 | 0 | 0.243 | 0.203 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.029 | 0.0015 | 21 | 19 | 2 | 0.013 | 0.0006 | 0.001 | 0 | 0.247 | 0.206 |
| `528b490` | 2026-10-06 | 3/3 | 0.029 | 0.0015 | 21 | 19 | 2 | 0.013 | 0.0006 | 0.001 | 0 | 0.246 | 0.206 |
| `45106e9` | 2026-10-09 | 3/3 | 0.029 | 0.0015 | 21 | 19 | 2 | 0.013 | 0.0006 | 0.001 | 0 | 0.247 | 0.206 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.029 | 0.0015 | 21 | 19 | 2 | 0.011 | 0.0005 | 0.001 | 0 | 0.245 | 0.205 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0288 | 0.0015 | 21 | 19 | 2 | 0.01 | 0.0005 | 0.001 | 0 | 0.247 | 0.206 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0288 | 0.0015 | 21 | 19 | 2 | 0.01 | 0.0005 | 0.001 | 0 | 0.246 | 0.206 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0288 | 0.0015 | 21 | 19 | 2 | 0.007 | 0.0003 | 0.001 | 0 | 0.247 | 0.206 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0294 | 0.0014 | 21 | 19 | 2 | 0.011 | 0.0005 | 0.001 | 0 | 0.247 | 0.206 |
| `2865189` | 2026-10-20 | 5/5 | 0.0288 | 0.0015 | 21 | 19 | 2 | 0.014 | 0.0007 | 0.001 | 0 | 0.244 | 0.204 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0292 | 0.0014 | 21 | 19 | 2 | 0.012 | 0.0006 | 0.001 | 0 | 0.248 | 0.207 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0281 | 0.0014 | 21 | 19 | 2 | 0.008 | 0.0004 | 0.001 | 0 | 0.233 | 0.193 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0288 | 0.0015 | 21 | 19 | 2 | 0.011 | 0.0005 | 0.001 | 0 | 0.237 | 0.196 |
| `29a9106` | 2026-11-02 | 5/5 | 0.029 | 0.0015 | 21 | 19 | 2 | 0.013 | 0.0006 | 0.001 | 0 | 0.239 | 0.198 |
| `48375c8` | 2026-11-02 | 3/3 | 0.029 | 0.0015 | 21 | 19 | 2 | 0.013 | 0.0006 | 0.001 | 0 | 0.24 | 0.199 |
| `b906a21` | 2026-11-02 | 3/3 | 0.029 | 0.0015 | 21 | 19 | 2 | 0.013 | 0.0006 | 0.001 | 0 | 0.239 | 0.198 |
| `b706282` | 2026-11-02 | 5/5 | 0.0291 | 0.0015 | 21 | 19 | 2 | 0.012 | 0.0006 | 0.001 | 0 | 0.237 | 0.196 |
| `e61af05` | 2026-11-03 | 3/3 | 0.0291 | 0.0015 | 21 | 19 | 2 | 0.012 | 0.0006 | 0.001 | 0 | 0.238 | 0.197 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0286 | 0.0015 | 21 | 19 | 2 | 0.011 | 0.0005 | 0.001 | 0 | 0.239 | 0.198 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0286 | 0.0014 | 21 | 19 | 2 | 0.011 | 0.0005 | 0.001 | 0 | 0.238 | 0.197 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0287 | 0.0015 | 21 | 19 | 2 | 0.013 | 0.0006 | 0.001 | 0 | 0.238 | 0.197 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.028 | 0.0016 | 21 | 19 | 2 | 0.009 | 0.0004 | 0.001 | 0 | 0.239 | 0.198 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0316 | 0.0015 | 21 | 19 | 2 | 0.013 | 0.0006 | 0.001 | 0 | 2.07 | 2.03 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0305 | 0.0016 | 21 | 19 | 2 | 0.01 | 0.0005 | 0.001 | 0 | 2.07 | 2.03 |
| `725d165` | 2026-11-10 | 3/3 | 0.0305 | 0.0016 | 21 | 19 | 2 | 0.01 | 0.0005 | 0.001 | 0 | 2.07 | 2.03 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0289 | 0.0015 | 21 | 19 | 2 | 0.009 | 0.0004 | 0.001 | 0 | 0.24 | 0.198 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0305 | 0.0014 | 23 | 21 | 2 | 0.013 | 0.0006 | 0.001 | 0 | 0.24 | 0.198 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0305 | 0.0014 | 23 | 21 | 2 | 0.013 | 0.0006 | 0.001 | 0 | 0.241 | 0.199 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0304 | 0.0014 | 23 | 21 | 2 | 0.015 | 0.0007 | 0.001 | 0 | 0.241 | 0.199 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0296 | 0.0014 | 23 | 21 | 2 | 0.012 | 0.0005 | 0.001 | 0 | 0.241 | 0.198 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0296 | 0.0014 | 23 | 21 | 2 | 0.012 | 0.0005 | 0.001 | 0 | 0.243 | 0.2 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0304 | 0.0015 | 23 | 21 | 2 | 0.015 | 0.0007 | 0.001 | 0 | 0.242 | 0.2 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0304 | 0.0015 | 23 | 21 | 2 | 0.015 | 0.0007 | 0.001 | 0 | 0.242 | 0.2 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0314 | 0.0015 | 23 | 21 | 2 | 0.016 | 0.0007 | 0.001 | 0 | 0.24 | 0.197 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0305 | 0.0014 | 23 | 21 | 2 | 0.017 | 0.0007 | 0.001 | 0 | 0.24 | 0.198 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0306 | 0.0014 | 23 | 21 | 2 | 0.014 | 0.0006 | 0.001 | 0 | 0.241 | 0.198 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0301 | 0.0014 | 23 | 21 | 2 | 0.008 | 0.0003 | 0.001 | 0 | 0.241 | 0.199 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0308 | 0.0015 | 23 | 21 | 2 | 0.016 | 0.0007 | 0.001 | 0 | 0.245 | 0.203 |
| `de79529` | 2026-12-20 | 3/3 | 0.0303 | 0.0015 | 23 | 21 | 2 | 0.01 | 0.0004 | 0.001 | 0 | 0.245 | 0.202 |

### `test_ac3_004_solicitud_ya_resuelta_o_retirada`

| Campo | Valor |
| --- | --- |
| Salud | 93/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 09db5d1 (2026-10-06 00:14:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC3-004] |
| Archivo de implementación | src/solicitudes/tests/test_validacion_de_solicitudes.py |
| Criterio de aceptación | AC3: Una sola aprobación por bloque y fecha |
| Descripción del criterio | El validador debe poder aprobar a lo más una solicitud por bloque y fecha. Al aprobar una solicitud, las que piden alguno de sus bloques en esa fecha se rechazan enteras, aunque pidan también otros bloques; las que no compiten no cambian. |
| Descripción del caso de prueba | Solicitud ya resuelta o retirada (verificar que resolver una solicitud que otro validador ya resolvió, o que el solicitante retiró, se rechaza con un aviso y sin cambios) |
| Nota | Costo explicado: `consultas_lectura` +2 en `fe9d8f1` (US-08), porque cada `POST` a `resolver_solicitud` consulta los grupos de la cuenta dos veces. No lleva ajuste: es la lectura que elimina la corrección de la Observación QA de AC3-001, y descontarla ocultaría ese costo evitable. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0186 | 0.0162 | 0.0171 | 0.0175 | 0.0171 | Mediana | 0.019 | 100 |
| Verificación | 0.0028 | 0.0026 | 0.0027 | 0.00274 | 0.0027 | Mediana | 0.003 | 100 |
| Consultas DB | 14 | 12 | 12 | 12.7 | 12 | Mediana | 14 | 67 |
| Lectura | 14 | 12 | 12 | 12.7 | 12 | Mediana | 14 | 67 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.007 | 0.004 | 0.007 | 0.00655 | 0.007 | Mediana | 0.009 | 100 |
| T. DB prom. | 0.0005 | 0.0003 | 0.0005 | 0.000518 | 0.0005 | Mediana | 0.0007 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.124 | 0.117 | 0.119 | 0.12 | 0.119 | Mediana | 0.124 | 100 |
| Mem. final | 0.0652 | 0.0618 | 0.063 | 0.0634 | 0.063 | Mediana | 0.0659 | 100 |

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
| `124ae67` | 2026-10-05 | 0/5 | 0.0164 | 0.0006 | 12 | 12 | 0 | 0.004 | 0.0003 | 0.001 | 0 | 0.115 | 0.0614 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.0166 | 0.0006 | 12 | 12 | 0 | 0.004 | 0.0003 | 0.001 | 0 | 0.116 | 0.0619 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.0169 | 0.0006 | 12 | 12 | 0 | 0.004 | 0.0003 | 0.001 | 0 | 0.115 | 0.0616 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0163 | 0.0007 | 12 | 12 | 0 | 0.005 | 0.0004 | 0.001 | 0 | 0.116 | 0.062 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0171 | 0.0006 | 12 | 12 | 0 | 0.007 | 0.0006 | 0.001 | 0 | 0.116 | 0.0616 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0172 | 0.0027 | 12 | 12 | 0 | 0.007 | 0.0006 | 0.001 | 0 | 0.118 | 0.062 |
| `528b490` | 2026-10-06 | 3/3 | 0.0172 | 0.0027 | 12 | 12 | 0 | 0.007 | 0.0006 | 0.001 | 0 | 0.118 | 0.0624 |
| `45106e9` | 2026-10-09 | 3/3 | 0.0172 | 0.0027 | 12 | 12 | 0 | 0.007 | 0.0006 | 0.001 | 0 | 0.117 | 0.0619 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0171 | 0.0027 | 12 | 12 | 0 | 0.007 | 0.0006 | 0.001 | 0 | 0.117 | 0.0622 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0171 | 0.0027 | 12 | 12 | 0 | 0.007 | 0.0006 | 0.001 | 0 | 0.117 | 0.0621 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0169 | 0.0027 | 12 | 12 | 0 | 0.007 | 0.0006 | 0.001 | 0 | 0.118 | 0.0622 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0169 | 0.0027 | 12 | 12 | 0 | 0.007 | 0.0006 | 0.001 | 0 | 0.118 | 0.063 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0165 | 0.0026 | 12 | 12 | 0 | 0.004 | 0.0003 | 0.001 | 0 | 0.118 | 0.0623 |
| `2865189` | 2026-10-20 | 5/5 | 0.0169 | 0.0027 | 12 | 12 | 0 | 0.006 | 0.0005 | 0.001 | 0 | 0.118 | 0.063 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0171 | 0.0027 | 12 | 12 | 0 | 0.005 | 0.0004 | 0.001 | 0 | 0.118 | 0.0627 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0173 | 0.0028 | 12 | 12 | 0 | 0.008 | 0.0007 | 0.001 | 0 | 0.117 | 0.0618 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0167 | 0.003 | 12 | 12 | 0 | 0.005 | 0.0004 | 0.001 | 0 | 0.12 | 0.0633 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0169 | 0.0028 | 12 | 12 | 0 | 0.005 | 0.0004 | 0.001 | 0 | 0.119 | 0.0628 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0169 | 0.0028 | 12 | 12 | 0 | 0.005 | 0.0004 | 0.001 | 0 | 0.119 | 0.0626 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0169 | 0.0028 | 12 | 12 | 0 | 0.005 | 0.0004 | 0.001 | 0 | 0.118 | 0.0621 |
| `b706282` | 2026-11-02 | 5/5 | 0.0169 | 0.0027 | 12 | 12 | 0 | 0.006 | 0.0005 | 0.001 | 0 | 0.118 | 0.0618 |
| `e61af05` | 2026-11-03 | 3/3 | 0.0169 | 0.0027 | 12 | 12 | 0 | 0.006 | 0.0005 | 0.001 | 0 | 0.118 | 0.0622 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0162 | 0.0027 | 12 | 12 | 0 | 0.007 | 0.0006 | 0.001 | 0 | 0.119 | 0.0627 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0162 | 0.0027 | 12 | 12 | 0 | 0.007 | 0.0006 | 0.001 | 0 | 0.119 | 0.0632 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0165 | 0.0028 | 12 | 12 | 0 | 0.006 | 0.0005 | 0.001 | 0 | 0.12 | 0.0637 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0173 | 0.0028 | 12 | 12 | 0 | 0.007 | 0.0006 | 0.001 | 0 | 0.119 | 0.063 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0166 | 0.0027 | 12 | 12 | 0 | 0.004 | 0.0003 | 0.001 | 0 | 0.119 | 0.0624 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0168 | 0.0029 | 12 | 12 | 0 | 0.006 | 0.0005 | 0.001 | 0 | 0.12 | 0.0638 |
| `725d165` | 2026-11-10 | 3/3 | 0.0168 | 0.0029 | 12 | 12 | 0 | 0.006 | 0.0005 | 0.001 | 0 | 0.119 | 0.0626 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0165 | 0.0027 | 12 | 12 | 0 | 0.006 | 0.0005 | 0.001 | 0 | 0.121 | 0.0642 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0179 | 0.0028 | 14 | 14 | 0 | 0.005 | 0.0004 | 0.001 | 0 | 0.124 | 0.0659 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0179 | 0.0028 | 14 | 14 | 0 | 0.005 | 0.0004 | 0.001 | 0 | 0.122 | 0.0645 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0187 | 0.0027 | 14 | 14 | 0 | 0.009 | 0.0006 | 0.001 | 0 | 0.122 | 0.0647 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.019 | 0.0027 | 14 | 14 | 0 | 0.008 | 0.0006 | 0.001 | 0 | 0.123 | 0.0652 |
| `287be7d` | 2026-12-10 | 3/3 | 0.019 | 0.0026 | 14 | 14 | 0 | 0.008 | 0.0006 | 0.001 | 0 | 0.123 | 0.0656 |
| `69c938b` | 2026-12-15 | 5/5 | 0.019 | 0.0027 | 14 | 14 | 0 | 0.008 | 0.0006 | 0.001 | 0 | 0.122 | 0.0646 |
| `eed76db` | 2026-12-15 | 3/3 | 0.019 | 0.0027 | 14 | 14 | 0 | 0.007 | 0.0005 | 0.001 | 0 | 0.122 | 0.0644 |
| `7770bef` | 2026-12-15 | 5/5 | 0.019 | 0.0028 | 14 | 14 | 0 | 0.009 | 0.0006 | 0.001 | 0 | 0.122 | 0.0643 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.019 | 0.0026 | 14 | 14 | 0 | 0.009 | 0.0006 | 0.001 | 0 | 0.123 | 0.0653 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0183 | 0.0028 | 14 | 14 | 0 | 0.006 | 0.0004 | 0.001 | 0 | 0.123 | 0.065 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0181 | 0.0026 | 14 | 14 | 0 | 0.007 | 0.0005 | 0.001 | 0 | 0.123 | 0.0651 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.019 | 0.0028 | 14 | 14 | 0 | 0.008 | 0.0006 | 0.001 | 0 | 0.123 | 0.0645 |
| `de79529` | 2026-12-20 | 3/3 | 0.0186 | 0.0028 | 14 | 14 | 0 | 0.007 | 0.0005 | 0.001 | 0 | 0.124 | 0.0652 |

### `test_ac3_005_bloque_liberado_por_una_cancelacion`

| Campo | Valor |
| --- | --- |
| Salud | 97/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 124ae67 (2026-10-05 11:41:08) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC3-005] |
| Archivo de implementación | src/solicitudes/tests/test_validacion_de_solicitudes.py |
| Criterio de aceptación | AC3: Una sola aprobación por bloque y fecha |
| Descripción del criterio | El validador debe poder aprobar a lo más una solicitud por bloque y fecha. Al aprobar una solicitud, las que piden alguno de sus bloques en esa fecha se rechazan enteras, aunque pidan también otros bloques; las que no compiten no cambian. |
| Descripción del caso de prueba | Bloque liberado por una cancelación (comprobar que si la reserva aprobada se cancela, el bloque puede aprobarse de nuevo para otra solicitud de esa fecha) |
| Nota | Costo explicado: `consultas_lectura` +1 en `fe9d8f1` (US-08), porque cada `POST` a `resolver_solicitud` consulta los grupos de la cuenta dos veces. No lleva ajuste: es la lectura que elimina la corrección de la Observación QA de AC3-001, y descontarla ocultaría ese costo evitable. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0183 | 0.0172 | 0.0178 | 0.018 | 0.0178 | Mediana | 0.0199 | 100 |
| Verificación | 0.0012 | 0.0011 | 0.0012 | 0.00117 | 0.0012 | Mediana | 0.0013 | 100 |
| Consultas DB | 13 | 12 | 12 | 12.3 | 12 | Mediana | 13 | 83 |
| Lectura | 12 | 11 | 11 | 11.3 | 11 | Mediana | 12 | 82 |
| Escritura | 1 | 1 | 1 | 1 | 1 | Mediana | 1 | 100 |
| T. DB total | 0.009 | 0.005 | 0.008 | 0.00793 | 0.008 | Mediana | 0.01 | 100 |
| T. DB prom. | 0.0007 | 0.0004 | 0.0007 | 0.000663 | 0.0007 | Mediana | 0.0008 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.199 | 0.191 | 0.198 | 0.327 | 0.198 | Mediana | 2.03 | 100 |
| Mem. final | 0.153 | 0.146 | 0.151 | 0.281 | 0.151 | Mediana | 1.98 | 100 |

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
| `78208b6` | 2026-10-05 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00427 | 0.00297 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0172 | 0.0012 | 12 | 11 | 1 | 0.008 | 0.0007 | 0.001 | 0 | 0.202 | 0.157 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0177 | 0.0012 | 12 | 11 | 1 | 0.007 | 0.0006 | 0.001 | 0 | 0.202 | 0.157 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0179 | 0.0011 | 12 | 11 | 1 | 0.008 | 0.0007 | 0.001 | 0 | 0.204 | 0.159 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0173 | 0.0011 | 12 | 11 | 1 | 0.008 | 0.0007 | 0.001 | 0 | 0.204 | 0.158 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0173 | 0.0011 | 12 | 11 | 1 | 0.008 | 0.0007 | 0.001 | 0 | 0.204 | 0.159 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0178 | 0.0011 | 12 | 11 | 1 | 0.007 | 0.0006 | 0.001 | 0 | 0.205 | 0.16 |
| `528b490` | 2026-10-06 | 3/3 | 0.0178 | 0.0011 | 12 | 11 | 1 | 0.007 | 0.0006 | 0.001 | 0 | 0.205 | 0.16 |
| `45106e9` | 2026-10-09 | 3/3 | 0.0178 | 0.0011 | 12 | 11 | 1 | 0.007 | 0.0006 | 0.001 | 0 | 0.203 | 0.158 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0178 | 0.0011 | 12 | 11 | 1 | 0.007 | 0.0006 | 0.001 | 0 | 0.203 | 0.158 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0178 | 0.0011 | 12 | 11 | 1 | 0.007 | 0.0006 | 0.001 | 0 | 0.204 | 0.159 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0178 | 0.0011 | 12 | 11 | 1 | 0.007 | 0.0006 | 0.001 | 0 | 0.204 | 0.159 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0178 | 0.0011 | 12 | 11 | 1 | 0.007 | 0.0006 | 0.001 | 0 | 0.204 | 0.159 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0177 | 0.0012 | 12 | 11 | 1 | 0.007 | 0.0006 | 0.001 | 0 | 0.204 | 0.159 |
| `2865189` | 2026-10-20 | 5/5 | 0.0184 | 0.0012 | 12 | 11 | 1 | 0.007 | 0.0006 | 0.001 | 0 | 0.204 | 0.159 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0177 | 0.0012 | 12 | 11 | 1 | 0.007 | 0.0006 | 0.001 | 0 | 0.203 | 0.158 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0176 | 0.0012 | 12 | 11 | 1 | 0.009 | 0.0008 | 0.001 | 0 | 0.191 | 0.146 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0178 | 0.0011 | 12 | 11 | 1 | 0.008 | 0.0007 | 0.001 | 0 | 0.194 | 0.148 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0176 | 0.0012 | 12 | 11 | 1 | 0.006 | 0.0005 | 0.001 | 0 | 0.194 | 0.148 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0176 | 0.0012 | 12 | 11 | 1 | 0.006 | 0.0005 | 0.001 | 0 | 0.195 | 0.149 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0176 | 0.0012 | 12 | 11 | 1 | 0.006 | 0.0005 | 0.001 | 0 | 0.194 | 0.148 |
| `b706282` | 2026-11-02 | 5/5 | 0.0173 | 0.0012 | 12 | 11 | 1 | 0.009 | 0.0008 | 0.001 | 0 | 0.193 | 0.147 |
| `e61af05` | 2026-11-03 | 3/3 | 0.0173 | 0.0011 | 12 | 11 | 1 | 0.009 | 0.0008 | 0.001 | 0 | 0.192 | 0.146 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0175 | 0.0012 | 12 | 11 | 1 | 0.006 | 0.0005 | 0.001 | 0 | 0.196 | 0.15 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0175 | 0.0012 | 12 | 11 | 1 | 0.006 | 0.0005 | 0.001 | 0 | 0.196 | 0.15 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0175 | 0.0012 | 12 | 11 | 1 | 0.01 | 0.0008 | 0.001 | 0 | 0.196 | 0.15 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0174 | 0.0012 | 12 | 11 | 1 | 0.005 | 0.0004 | 0.001 | 0 | 0.196 | 0.15 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0197 | 0.0012 | 12 | 11 | 1 | 0.009 | 0.0008 | 0.001 | 0 | 2.03 | 1.98 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0199 | 0.0012 | 12 | 11 | 1 | 0.009 | 0.0008 | 0.001 | 0 | 2.03 | 1.98 |
| `725d165` | 2026-11-10 | 3/3 | 0.0199 | 0.0012 | 12 | 11 | 1 | 0.009 | 0.0008 | 0.001 | 0 | 2.03 | 1.98 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0175 | 0.0012 | 12 | 11 | 1 | 0.005 | 0.0004 | 0.001 | 0 | 0.196 | 0.15 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0183 | 0.0013 | 13 | 12 | 1 | 0.008 | 0.0006 | 0.001 | 0 | 0.197 | 0.15 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0183 | 0.0012 | 13 | 12 | 1 | 0.008 | 0.0006 | 0.001 | 0 | 0.198 | 0.151 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0183 | 0.0012 | 13 | 12 | 1 | 0.006 | 0.0005 | 0.001 | 0 | 0.198 | 0.152 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0183 | 0.0012 | 13 | 12 | 1 | 0.01 | 0.0008 | 0.001 | 0 | 0.197 | 0.151 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0183 | 0.0012 | 13 | 12 | 1 | 0.01 | 0.0008 | 0.001 | 0 | 0.198 | 0.151 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0183 | 0.0012 | 13 | 12 | 1 | 0.01 | 0.0008 | 0.001 | 0 | 0.198 | 0.151 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0183 | 0.0012 | 13 | 12 | 1 | 0.01 | 0.0008 | 0.001 | 0 | 0.197 | 0.15 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0183 | 0.0012 | 13 | 12 | 1 | 0.01 | 0.0008 | 0.001 | 0 | 0.196 | 0.15 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0186 | 0.0011 | 13 | 12 | 1 | 0.01 | 0.0008 | 0.001 | 0 | 0.197 | 0.151 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0183 | 0.0012 | 13 | 12 | 1 | 0.01 | 0.0008 | 0.001 | 0 | 0.197 | 0.15 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0189 | 0.0012 | 13 | 12 | 1 | 0.01 | 0.0008 | 0.001 | 0 | 0.197 | 0.15 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0183 | 0.0012 | 13 | 12 | 1 | 0.009 | 0.0007 | 0.001 | 0 | 0.199 | 0.153 |
| `de79529` | 2026-12-20 | 3/3 | 0.0183 | 0.0012 | 13 | 12 | 1 | 0.009 | 0.0007 | 0.001 | 0 | 0.199 | 0.153 |

### `test_ac4_001_rechazo_con_motivo`

| Campo | Valor |
| --- | --- |
| Salud | 95/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 124ae67 (2026-10-05 11:41:08) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC4-001] |
| Archivo de implementación | src/solicitudes/tests/test_validacion_de_solicitudes.py |
| Criterio de aceptación | AC4: Rechazo con motivo comunicado al solicitante |
| Descripción del criterio | Rechazar debe exigir un motivo (puede ser que la sala esta ocupada), de al menos 10 caracteres, y ese motivo debe llegarle al solicitante. |
| Descripción del caso de prueba | Rechazo con motivo (confirmar que al rechazar con un motivo válido la solicitud queda rechazada con ese motivo guardado) |
| Nota | Costo explicado: `consultas_lectura` +1 en `fe9d8f1` (US-08), porque cada `POST` a `resolver_solicitud` consulta los grupos de la cuenta dos veces. No lleva ajuste: es la lectura que elimina la corrección de la Observación QA de AC3-001, y descontarla ocultaría ese costo evitable. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0152 | 0.0136 | 0.0142 | 0.0145 | 0.0142 | Mediana | 0.0164 | 100 |
| Verificación | 0.0012 | 0.0011 | 0.0012 | 0.0012 | 0.0012 | Mediana | 0.0013 | 100 |
| Consultas DB | 10 | 9 | 9 | 9.3 | 9 | Mediana | 10 | 78 |
| Lectura | 9 | 8 | 8 | 8.3 | 8 | Mediana | 9 | 75 |
| Escritura | 1 | 1 | 1 | 1 | 1 | Mediana | 1 | 100 |
| T. DB total | 0.006 | 0.005 | 0.006 | 0.00635 | 0.006 | Mediana | 0.008 | 100 |
| T. DB prom. | 0.0006 | 0.0005 | 0.0007 | 0.000705 | 0.0007 | Mediana | 0.0009 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.183 | 0.177 | 0.18 | 0.308 | 0.18 | Mediana | 2.01 | 100 |
| Mem. final | 0.142 | 0.137 | 0.14 | 0.268 | 0.14 | Mediana | 1.97 | 100 |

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
| `78208b6` | 2026-10-05 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00427 | 0.00297 |
| `124ae67` | 2026-10-05 | 5/5 | 0.014 | 0.0012 | 9 | 8 | 1 | 0.005 | 0.0006 | 0.001 | 0 | 0.177 | 0.14 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0141 | 0.0012 | 9 | 8 | 1 | 0.005 | 0.0006 | 0.001 | 0 | 0.178 | 0.14 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0141 | 0.0011 | 9 | 8 | 1 | 0.006 | 0.0007 | 0.001 | 0 | 0.178 | 0.14 |
| `c199a04` | 2026-10-05 | 3/3 | 0.014 | 0.0011 | 9 | 8 | 1 | 0.006 | 0.0007 | 0.001 | 0 | 0.178 | 0.14 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.014 | 0.0011 | 9 | 8 | 1 | 0.006 | 0.0007 | 0.001 | 0 | 0.179 | 0.141 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0138 | 0.0012 | 9 | 8 | 1 | 0.006 | 0.0007 | 0.001 | 0 | 0.179 | 0.141 |
| `528b490` | 2026-10-06 | 3/3 | 0.0138 | 0.0012 | 9 | 8 | 1 | 0.006 | 0.0007 | 0.001 | 0 | 0.178 | 0.141 |
| `45106e9` | 2026-10-09 | 3/3 | 0.0138 | 0.0012 | 9 | 8 | 1 | 0.006 | 0.0007 | 0.001 | 0 | 0.178 | 0.141 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0138 | 0.0012 | 9 | 8 | 1 | 0.006 | 0.0007 | 0.001 | 0 | 0.179 | 0.141 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0138 | 0.0012 | 9 | 8 | 1 | 0.006 | 0.0007 | 0.001 | 0 | 0.179 | 0.141 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0138 | 0.0012 | 9 | 8 | 1 | 0.006 | 0.0007 | 0.001 | 0 | 0.179 | 0.141 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0138 | 0.0011 | 9 | 8 | 1 | 0.006 | 0.0007 | 0.001 | 0 | 0.179 | 0.141 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0142 | 0.0013 | 9 | 8 | 1 | 0.007 | 0.0008 | 0.001 | 0 | 0.18 | 0.142 |
| `2865189` | 2026-10-20 | 5/5 | 0.014 | 0.0012 | 9 | 8 | 1 | 0.005 | 0.0006 | 0.001 | 0 | 0.178 | 0.14 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.014 | 0.0012 | 9 | 8 | 1 | 0.006 | 0.0007 | 0.001 | 0 | 0.179 | 0.141 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0144 | 0.0011 | 9 | 8 | 1 | 0.005 | 0.0006 | 0.001 | 0 | 0.177 | 0.137 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0141 | 0.0012 | 9 | 8 | 1 | 0.006 | 0.0007 | 0.001 | 0 | 0.18 | 0.14 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0139 | 0.0012 | 9 | 8 | 1 | 0.008 | 0.0009 | 0.001 | 0 | 0.18 | 0.14 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0139 | 0.0012 | 9 | 8 | 1 | 0.007 | 0.0008 | 0.001 | 0 | 0.181 | 0.14 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0139 | 0.0012 | 9 | 8 | 1 | 0.006 | 0.0007 | 0.001 | 0 | 0.181 | 0.141 |
| `b706282` | 2026-11-02 | 5/5 | 0.0142 | 0.0012 | 9 | 8 | 1 | 0.008 | 0.0009 | 0.001 | 0 | 0.18 | 0.14 |
| `e61af05` | 2026-11-03 | 3/3 | 0.0142 | 0.0012 | 9 | 8 | 1 | 0.007 | 0.0008 | 0.001 | 0 | 0.179 | 0.139 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0143 | 0.0012 | 9 | 8 | 1 | 0.005 | 0.0006 | 0.001 | 0 | 0.18 | 0.14 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0143 | 0.0012 | 9 | 8 | 1 | 0.005 | 0.0006 | 0.001 | 0 | 0.181 | 0.141 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0145 | 0.0012 | 9 | 8 | 1 | 0.007 | 0.0008 | 0.001 | 0 | 0.18 | 0.14 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.014 | 0.0012 | 9 | 8 | 1 | 0.006 | 0.0007 | 0.001 | 0 | 0.18 | 0.14 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0162 | 0.0012 | 9 | 8 | 1 | 0.005 | 0.0006 | 0.001 | 0 | 2.01 | 1.97 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0164 | 0.0012 | 9 | 8 | 1 | 0.007 | 0.0008 | 0.001 | 0 | 2.01 | 1.97 |
| `725d165` | 2026-11-10 | 3/3 | 0.0164 | 0.0012 | 9 | 8 | 1 | 0.007 | 0.0008 | 0.001 | 0 | 2.01 | 1.97 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0136 | 0.0012 | 9 | 8 | 1 | 0.006 | 0.0007 | 0.001 | 0 | 0.181 | 0.141 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0149 | 0.0012 | 10 | 9 | 1 | 0.007 | 0.0007 | 0.001 | 0 | 0.181 | 0.14 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0149 | 0.0012 | 10 | 9 | 1 | 0.007 | 0.0007 | 0.001 | 0 | 0.181 | 0.14 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0151 | 0.0012 | 10 | 9 | 1 | 0.007 | 0.0007 | 0.001 | 0 | 0.181 | 0.141 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0151 | 0.0012 | 10 | 9 | 1 | 0.008 | 0.0008 | 0.001 | 0 | 0.182 | 0.141 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0151 | 0.0012 | 10 | 9 | 1 | 0.008 | 0.0008 | 0.001 | 0 | 0.181 | 0.14 |
| `69c938b` | 2026-12-15 | 5/5 | 0.015 | 0.0013 | 10 | 9 | 1 | 0.008 | 0.0008 | 0.001 | 0 | 0.181 | 0.14 |
| `eed76db` | 2026-12-15 | 3/3 | 0.015 | 0.0013 | 10 | 9 | 1 | 0.008 | 0.0008 | 0.001 | 0 | 0.18 | 0.14 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0153 | 0.0012 | 10 | 9 | 1 | 0.005 | 0.0005 | 0.001 | 0 | 0.181 | 0.14 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0151 | 0.0012 | 10 | 9 | 1 | 0.006 | 0.0006 | 0.001 | 0 | 0.18 | 0.139 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0153 | 0.0012 | 10 | 9 | 1 | 0.006 | 0.0006 | 0.001 | 0 | 0.18 | 0.139 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.015 | 0.0013 | 10 | 9 | 1 | 0.008 | 0.0008 | 0.001 | 0 | 0.18 | 0.14 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0153 | 0.0012 | 10 | 9 | 1 | 0.006 | 0.0006 | 0.001 | 0 | 0.184 | 0.143 |
| `de79529` | 2026-12-20 | 3/3 | 0.0152 | 0.0012 | 10 | 9 | 1 | 0.006 | 0.0006 | 0.001 | 0 | 0.183 | 0.142 |

### `test_ac4_002_rechazo_sin_motivo_suficiente`

| Campo | Valor |
| --- | --- |
| Salud | 94/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 09db5d1 (2026-10-06 00:14:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC4-002] |
| Archivo de implementación | src/solicitudes/tests/test_validacion_de_solicitudes.py |
| Criterio de aceptación | AC4: Rechazo con motivo comunicado al solicitante |
| Descripción del criterio | Rechazar debe exigir un motivo (puede ser que la sala esta ocupada), de al menos 10 caracteres, y ese motivo debe llegarle al solicitante. |
| Descripción del caso de prueba | Rechazo sin motivo o con un motivo insuficiente (asegurar que se rechaza la acción si el motivo está vacío, tiene solo espacios o no alcanza el largo mínimo, sin cambiar la solicitud) |
| Nota | Costo explicado: `consultas_lectura` +3 en `fe9d8f1` (US-08), porque cada `POST` a `resolver_solicitud` consulta los grupos de la cuenta dos veces. No lleva ajuste: es la lectura que elimina la corrección de la Observación QA de AC3-001, y descontarla ocultaría ese costo evitable. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0502 | 0.0444 | 0.0461 | 0.0472 | 0.0461 | Mediana | 0.0509 | 100 |
| Verificación | 0.0021 | 0.002 | 0.0021 | 0.00212 | 0.0021 | Mediana | 0.0023 | 100 |
| Consultas DB | 38 | 33 | 33 | 34.7 | 33 | Mediana | 38 | 70 |
| Lectura | 37 | 32 | 32 | 33.7 | 32 | Mediana | 37 | 69 |
| Escritura | 1 | 1 | 1 | 1 | 1 | Mediana | 1 | 100 |
| T. DB total | 0.019 | 0.009 | 0.016 | 0.0159 | 0.016 | Mediana | 0.024 | 100 |
| T. DB prom. | 0.0005 | 0.0003 | 0.0005 | 0.000461 | 0.0005 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.338 | 0.324 | 0.33 | 0.475 | 0.33 | Mediana | 2.16 | 100 |
| Mem. final | 0.246 | 0.237 | 0.242 | 0.386 | 0.242 | Mediana | 2.07 | 100 |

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
| `78208b6` | 2026-10-05 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00452 | 0.00316 |
| `124ae67` | 2026-10-05 | 0/5 | 0.0447 | 0.0008 | 33 | 32 | 1 | 0.016 | 0.0005 | 0.001 | 0 | 0.322 | 0.237 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.0457 | 0.0008 | 33 | 32 | 1 | 0.014 | 0.0004 | 0.001 | 0 | 0.325 | 0.24 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.0446 | 0.0008 | 33 | 32 | 1 | 0.015 | 0.0005 | 0.001 | 0 | 0.325 | 0.24 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0451 | 0.0008 | 33 | 32 | 1 | 0.017 | 0.0005 | 0.001 | 0 | 0.324 | 0.238 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0461 | 0.0008 | 33 | 32 | 1 | 0.014 | 0.0004 | 0.001 | 0 | 0.324 | 0.238 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0462 | 0.0021 | 33 | 32 | 1 | 0.012 | 0.0004 | 0.001 | 0 | 0.326 | 0.241 |
| `528b490` | 2026-10-06 | 3/3 | 0.0455 | 0.0021 | 33 | 32 | 1 | 0.009 | 0.0003 | 0.001 | 0 | 0.324 | 0.239 |
| `45106e9` | 2026-10-09 | 3/3 | 0.0455 | 0.0021 | 33 | 32 | 1 | 0.009 | 0.0003 | 0.001 | 0 | 0.324 | 0.239 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0455 | 0.0021 | 33 | 32 | 1 | 0.009 | 0.0003 | 0.001 | 0 | 0.326 | 0.24 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0455 | 0.0021 | 33 | 32 | 1 | 0.009 | 0.0003 | 0.001 | 0 | 0.326 | 0.241 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0452 | 0.0021 | 33 | 32 | 1 | 0.009 | 0.0003 | 0.001 | 0 | 0.324 | 0.239 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0452 | 0.0021 | 33 | 32 | 1 | 0.009 | 0.0003 | 0.001 | 0 | 0.325 | 0.24 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0459 | 0.002 | 33 | 32 | 1 | 0.012 | 0.0004 | 0.001 | 0 | 0.327 | 0.241 |
| `2865189` | 2026-10-20 | 5/5 | 0.0462 | 0.0021 | 33 | 32 | 1 | 0.01 | 0.0003 | 0.001 | 0 | 0.324 | 0.239 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0463 | 0.0022 | 33 | 32 | 1 | 0.017 | 0.0005 | 0.001 | 0 | 0.326 | 0.24 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0444 | 0.0022 | 33 | 32 | 1 | 0.011 | 0.0003 | 0.001 | 0 | 0.324 | 0.237 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0458 | 0.0022 | 33 | 32 | 1 | 0.012 | 0.0004 | 0.001 | 0 | 0.327 | 0.24 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0454 | 0.002 | 33 | 32 | 1 | 0.018 | 0.0005 | 0.001 | 0 | 0.329 | 0.241 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0454 | 0.002 | 33 | 32 | 1 | 0.017 | 0.0005 | 0.001 | 0 | 0.331 | 0.243 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0454 | 0.002 | 33 | 32 | 1 | 0.017 | 0.0005 | 0.001 | 0 | 0.328 | 0.24 |
| `b706282` | 2026-11-02 | 5/5 | 0.0452 | 0.0021 | 33 | 32 | 1 | 0.016 | 0.0005 | 0.001 | 0 | 0.327 | 0.239 |
| `e61af05` | 2026-11-03 | 3/3 | 0.0452 | 0.0021 | 33 | 32 | 1 | 0.016 | 0.0005 | 0.001 | 0 | 0.326 | 0.238 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0448 | 0.0021 | 33 | 32 | 1 | 0.018 | 0.0005 | 0.001 | 0 | 0.33 | 0.242 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0448 | 0.0021 | 33 | 32 | 1 | 0.018 | 0.0005 | 0.001 | 0 | 0.328 | 0.24 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0461 | 0.0022 | 33 | 32 | 1 | 0.018 | 0.0005 | 0.001 | 0 | 0.328 | 0.24 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0457 | 0.0023 | 33 | 32 | 1 | 0.015 | 0.0005 | 0.001 | 0 | 0.33 | 0.242 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0467 | 0.0022 | 33 | 32 | 1 | 0.015 | 0.0005 | 0.001 | 0 | 2.16 | 2.07 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0482 | 0.0021 | 33 | 32 | 1 | 0.016 | 0.0005 | 0.001 | 0 | 2.16 | 2.07 |
| `725d165` | 2026-11-10 | 3/3 | 0.0472 | 0.0021 | 33 | 32 | 1 | 0.016 | 0.0005 | 0.001 | 0 | 2.16 | 2.07 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0454 | 0.0022 | 33 | 32 | 1 | 0.012 | 0.0004 | 0.001 | 0 | 0.331 | 0.242 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0503 | 0.0021 | 38 | 37 | 1 | 0.022 | 0.0006 | 0.001 | 0 | 0.336 | 0.244 |
| `50acfac` | 2026-11-23 | 3/3 | 0.05 | 0.0021 | 38 | 37 | 1 | 0.022 | 0.0006 | 0.001 | 0 | 0.335 | 0.243 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0505 | 0.002 | 38 | 37 | 1 | 0.024 | 0.0006 | 0.001 | 0 | 0.335 | 0.244 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0509 | 0.0021 | 38 | 37 | 1 | 0.021 | 0.0006 | 0.001 | 0 | 0.334 | 0.243 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0505 | 0.0021 | 38 | 37 | 1 | 0.019 | 0.0005 | 0.001 | 0 | 0.336 | 0.244 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0497 | 0.0022 | 38 | 37 | 1 | 0.016 | 0.0004 | 0.001 | 0 | 0.334 | 0.242 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0497 | 0.0022 | 38 | 37 | 1 | 0.016 | 0.0004 | 0.001 | 0 | 0.335 | 0.244 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0503 | 0.0022 | 38 | 37 | 1 | 0.023 | 0.0006 | 0.001 | 0 | 0.335 | 0.243 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0504 | 0.0021 | 38 | 37 | 1 | 0.02 | 0.0005 | 0.001 | 0 | 0.335 | 0.244 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0503 | 0.0022 | 38 | 37 | 1 | 0.022 | 0.0006 | 0.001 | 0 | 0.334 | 0.243 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0494 | 0.0022 | 38 | 37 | 1 | 0.021 | 0.0006 | 0.001 | 0 | 0.336 | 0.244 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0502 | 0.0021 | 38 | 37 | 1 | 0.019 | 0.0005 | 0.001 | 0 | 0.337 | 0.246 |
| `de79529` | 2026-12-20 | 3/3 | 0.0502 | 0.0021 | 38 | 37 | 1 | 0.019 | 0.0005 | 0.001 | 0 | 0.338 | 0.246 |

### `test_ac4_003_motivo_comunicado_al_solicitante`

| Campo | Valor |
| --- | --- |
| Salud | 98/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 124ae67 (2026-10-05 11:41:08) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC4-003] |
| Archivo de implementación | src/solicitudes/tests/test_validacion_de_solicitudes.py |
| Criterio de aceptación | AC4: Rechazo con motivo comunicado al solicitante |
| Descripción del criterio | Rechazar debe exigir un motivo (puede ser que la sala esta ocupada), de al menos 10 caracteres, y ese motivo debe llegarle al solicitante. |
| Descripción del caso de prueba | Motivo comunicado al solicitante (verificar que el solicitante recibe un correo con el motivo y lo ve en el historial de sus solicitudes) |
| Nota | Los correos salen al confirmar la transacción (`transaction.on_commit`); la prueba los ejecuta con `django_capture_on_commit_callbacks`. El historial es la página de Mis solicitudes (US-09) y va en Ejecución porque el criterio es lo que ve el solicitante.<br><br>Costo explicado: `consultas_lectura` +1 en `fe9d8f1` (US-08), porque cada `POST` a `resolver_solicitud` consulta los grupos de la cuenta dos veces. No lleva ajuste: es la lectura que elimina la corrección de la Observación QA de AC3-001, y descontarla ocultaría ese costo evitable. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0411 | 0.0333 | 0.0402 | 0.0386 | 0.0402 | Mediana | 0.0431 | 100 |
| Verificación | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| Consultas DB | 21 | 17 | 20 | 19.3 | 20 | Mediana | 21 | 90 |
| Lectura | 20 | 16 | 19 | 18.3 | 19 | Mediana | 20 | 89 |
| Escritura | 1 | 1 | 1 | 1 | 1 | Mediana | 1 | 100 |
| T. DB total | 0.011 | 0.007 | 0.01 | 0.00998 | 0.01 | Mediana | 0.013 | 100 |
| T. DB prom. | 0.0005 | 0.0003 | 0.0005 | 0.000521 | 0.0005 | Mediana | 0.0007 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 2 | 1 | 2 | 1.63 | ≤2 | Absoluta | 2 | 100 |
| Mem. peak | 0.597 | 0.537 | 0.59 | 0.787 | 0.59 | Mediana | 2.43 | 100 |
| Mem. final | 0.507 | 0.462 | 0.502 | 0.703 | 0.502 | Mediana | 2.34 | 100 |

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
| `78208b6` | 2026-10-05 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00493 | 0.00305 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0333 | 0 | 18 | 17 | 1 | 0.007 | 0.0004 | 0.001 | 1 | 0.539 | 0.463 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0338 | 0 | 17 | 16 | 1 | 0.008 | 0.0005 | 0.001 | 1 | 0.538 | 0.462 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0336 | 0 | 17 | 16 | 1 | 0.007 | 0.0004 | 0.001 | 1 | 0.537 | 0.462 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0336 | 0 | 17 | 16 | 1 | 0.007 | 0.0004 | 0.001 | 1 | 0.538 | 0.462 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0336 | 0 | 17 | 16 | 1 | 0.007 | 0.0004 | 0.001 | 1 | 0.538 | 0.463 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.034 | 0 | 17 | 16 | 1 | 0.009 | 0.0005 | 0.001 | 1 | 0.543 | 0.465 |
| `528b490` | 2026-10-06 | 3/3 | 0.034 | 0 | 17 | 16 | 1 | 0.009 | 0.0005 | 0.001 | 1 | 0.544 | 0.466 |
| `45106e9` | 2026-10-09 | 3/3 | 0.034 | 0 | 17 | 16 | 1 | 0.009 | 0.0005 | 0.001 | 1 | 0.544 | 0.466 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.034 | 0 | 17 | 16 | 1 | 0.008 | 0.0005 | 0.001 | 1 | 0.542 | 0.464 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.034 | 0 | 17 | 16 | 1 | 0.008 | 0.0005 | 0.001 | 1 | 0.544 | 0.466 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.034 | 0 | 17 | 16 | 1 | 0.008 | 0.0005 | 0.001 | 1 | 0.543 | 0.466 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.034 | 0 | 17 | 16 | 1 | 0.008 | 0.0005 | 0.001 | 1 | 0.544 | 0.466 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0346 | 0 | 17 | 16 | 1 | 0.01 | 0.0006 | 0.001 | 1 | 0.544 | 0.466 |
| `2865189` | 2026-10-20 | 5/5 | 0.0363 | 0 | 18 | 17 | 1 | 0.01 | 0.0006 | 0.001 | 1 | 0.558 | 0.477 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0364 | 0 | 18 | 17 | 1 | 0.01 | 0.0006 | 0.001 | 1 | 0.559 | 0.479 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0361 | 0 | 18 | 17 | 1 | 0.008 | 0.0004 | 0.001 | 1 | 0.556 | 0.475 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0409 | 0 | 20 | 19 | 1 | 0.012 | 0.0006 | 0.001 | 2 | 0.58 | 0.497 |
| `29a9106` | 2026-11-02 | 5/5 | 0.04 | 0 | 20 | 19 | 1 | 0.01 | 0.0005 | 0.001 | 2 | 0.581 | 0.498 |
| `48375c8` | 2026-11-02 | 3/3 | 0.04 | 0 | 20 | 19 | 1 | 0.01 | 0.0005 | 0.001 | 2 | 0.581 | 0.497 |
| `b906a21` | 2026-11-02 | 3/3 | 0.04 | 0 | 20 | 19 | 1 | 0.01 | 0.0005 | 0.001 | 2 | 0.581 | 0.498 |
| `b706282` | 2026-11-02 | 5/5 | 0.0402 | 0 | 20 | 19 | 1 | 0.008 | 0.0004 | 0.001 | 2 | 0.58 | 0.497 |
| `e61af05` | 2026-11-03 | 5/5 | 0.0405 | 0 | 20 | 19 | 1 | 0.013 | 0.0007 | 0.001 | 2 | 0.59 | 0.502 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0407 | 0 | 20 | 19 | 1 | 0.007 | 0.0003 | 0.001 | 2 | 0.592 | 0.504 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0401 | 0 | 20 | 19 | 1 | 0.011 | 0.0005 | 0.001 | 2 | 0.592 | 0.503 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0428 | 0 | 20 | 19 | 1 | 0.013 | 0.0007 | 0.001 | 2 | 2.42 | 2.34 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0431 | 0 | 20 | 19 | 1 | 0.012 | 0.0006 | 0.001 | 2 | 2.43 | 2.34 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.043 | 0 | 20 | 19 | 1 | 0.011 | 0.0005 | 0.001 | 2 | 2.43 | 2.34 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0429 | 0 | 20 | 19 | 1 | 0.01 | 0.0005 | 0.001 | 2 | 2.43 | 2.34 |
| `725d165` | 2026-11-10 | 3/3 | 0.0429 | 0 | 20 | 19 | 1 | 0.01 | 0.0005 | 0.001 | 2 | 2.43 | 2.34 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0401 | 0 | 20 | 19 | 1 | 0.01 | 0.0005 | 0.001 | 2 | 0.595 | 0.507 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0415 | 0 | 21 | 20 | 1 | 0.012 | 0.0006 | 0.001 | 2 | 0.596 | 0.507 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0412 | 0 | 21 | 20 | 1 | 0.012 | 0.0006 | 0.001 | 2 | 0.596 | 0.507 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0414 | 0 | 21 | 20 | 1 | 0.012 | 0.0006 | 0.001 | 2 | 0.597 | 0.508 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0405 | 0 | 21 | 20 | 1 | 0.012 | 0.0006 | 0.001 | 2 | 0.596 | 0.508 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0405 | 0 | 21 | 20 | 1 | 0.012 | 0.0006 | 0.001 | 2 | 0.597 | 0.508 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0412 | 0 | 21 | 20 | 1 | 0.01 | 0.0005 | 0.001 | 2 | 0.596 | 0.507 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0412 | 0 | 21 | 20 | 1 | 0.01 | 0.0005 | 0.001 | 2 | 0.596 | 0.507 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0409 | 0 | 21 | 20 | 1 | 0.012 | 0.0006 | 0.001 | 2 | 0.592 | 0.503 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0403 | 0 | 21 | 20 | 1 | 0.012 | 0.0006 | 0.001 | 2 | 0.593 | 0.504 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0407 | 0 | 21 | 20 | 1 | 0.009 | 0.0004 | 0.001 | 2 | 0.592 | 0.503 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0403 | 0 | 21 | 20 | 1 | 0.012 | 0.0006 | 0.001 | 2 | 0.592 | 0.503 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0411 | 0 | 21 | 20 | 1 | 0.013 | 0.0006 | 0.001 | 2 | 0.598 | 0.508 |
| `de79529` | 2026-12-20 | 3/3 | 0.0411 | 0 | 21 | 20 | 1 | 0.011 | 0.0005 | 0.001 | 2 | 0.597 | 0.507 |

### `test_ac4_004_motivo_solo_al_solicitante_correspondiente`

| Campo | Valor |
| --- | --- |
| Salud | 98/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 124ae67 (2026-10-05 11:41:08) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC4-004] |
| Archivo de implementación | src/solicitudes/tests/test_validacion_de_solicitudes.py |
| Criterio de aceptación | AC4: Rechazo con motivo comunicado al solicitante |
| Descripción del criterio | Rechazar debe exigir un motivo (puede ser que la sala esta ocupada), de al menos 10 caracteres, y ese motivo debe llegarle al solicitante. |
| Descripción del caso de prueba | Motivo dirigido solo al solicitante correspondiente (comprobar que el correo y el motivo llegan únicamente a quien hizo la solicitud rechazada) |
| Nota | Igual que AC4-003: los correos se ejecutan con `django_capture_on_commit_callbacks`. El historial es la página de Mis solicitudes (US-09) y va en Ejecución porque el criterio es lo que ve el solicitante.<br><br>Costo explicado: `consultas_lectura` +1 en `fe9d8f1` (US-08), porque cada `POST` a `resolver_solicitud` consulta los grupos de la cuenta dos veces. No lleva ajuste: es la lectura que elimina la corrección de la Observación QA de AC3-001, y descontarla ocultaría ese costo evitable. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0395 | 0.0316 | 0.0378 | 0.0368 | 0.0378 | Mediana | 0.0406 | 100 |
| Verificación | 0.0012 | 0.0011 | 0.0012 | 0.00118 | 0.0012 | Mediana | 0.0014 | 100 |
| Consultas DB | 21 | 17 | 20 | 19.3 | 20 | Mediana | 21 | 90 |
| Lectura | 20 | 16 | 19 | 18.3 | 19 | Mediana | 20 | 89 |
| Escritura | 1 | 1 | 1 | 1 | 1 | Mediana | 1 | 100 |
| T. DB total | 0.012 | 0.006 | 0.01 | 0.00991 | 0.01 | Mediana | 0.013 | 100 |
| T. DB prom. | 0.0006 | 0.0003 | 0.0005 | 0.000523 | 0.0005 | Mediana | 0.0007 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 2 | 1 | 2 | 1.63 | ≤2 | Absoluta | 2 | 100 |
| Mem. peak | 0.57 | 0.516 | 0.566 | 0.764 | 0.566 | Mediana | 2.4 | 100 |
| Mem. final | 0.465 | 0.428 | 0.462 | 0.665 | 0.462 | Mediana | 2.3 | 100 |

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
| `78208b6` | 2026-10-05 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00496 | 0.00308 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0329 | 0.0011 | 18 | 17 | 1 | 0.009 | 0.0005 | 0.001 | 1 | 0.518 | 0.429 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.032 | 0.0011 | 17 | 16 | 1 | 0.007 | 0.0004 | 0.001 | 1 | 0.517 | 0.429 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0318 | 0.0011 | 17 | 16 | 1 | 0.008 | 0.0005 | 0.001 | 1 | 0.516 | 0.429 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0316 | 0.0011 | 17 | 16 | 1 | 0.008 | 0.0005 | 0.001 | 1 | 0.517 | 0.429 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0316 | 0.0011 | 17 | 16 | 1 | 0.008 | 0.0005 | 0.001 | 1 | 0.516 | 0.428 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0329 | 0.0012 | 17 | 16 | 1 | 0.008 | 0.0005 | 0.001 | 1 | 0.522 | 0.431 |
| `528b490` | 2026-10-06 | 3/3 | 0.0329 | 0.0012 | 17 | 16 | 1 | 0.008 | 0.0005 | 0.001 | 1 | 0.522 | 0.431 |
| `45106e9` | 2026-10-09 | 3/3 | 0.0329 | 0.0012 | 17 | 16 | 1 | 0.008 | 0.0005 | 0.001 | 1 | 0.522 | 0.431 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0327 | 0.0012 | 17 | 16 | 1 | 0.008 | 0.0005 | 0.001 | 1 | 0.521 | 0.43 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0327 | 0.0012 | 17 | 16 | 1 | 0.008 | 0.0005 | 0.001 | 1 | 0.522 | 0.431 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0327 | 0.0012 | 17 | 16 | 1 | 0.008 | 0.0005 | 0.001 | 1 | 0.521 | 0.431 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0322 | 0.0012 | 17 | 16 | 1 | 0.008 | 0.0005 | 0.001 | 1 | 0.521 | 0.431 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0321 | 0.0013 | 17 | 16 | 1 | 0.009 | 0.0005 | 0.001 | 1 | 0.522 | 0.431 |
| `2865189` | 2026-10-20 | 5/5 | 0.0345 | 0.0012 | 18 | 17 | 1 | 0.01 | 0.0006 | 0.001 | 1 | 0.537 | 0.443 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0339 | 0.0012 | 18 | 17 | 1 | 0.009 | 0.0005 | 0.001 | 1 | 0.537 | 0.443 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0346 | 0.0011 | 18 | 17 | 1 | 0.008 | 0.0004 | 0.001 | 1 | 0.533 | 0.439 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0389 | 0.0013 | 20 | 19 | 1 | 0.013 | 0.0007 | 0.001 | 2 | 0.559 | 0.461 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0378 | 0.0012 | 20 | 19 | 1 | 0.012 | 0.0006 | 0.001 | 2 | 0.56 | 0.463 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0378 | 0.0012 | 20 | 19 | 1 | 0.012 | 0.0006 | 0.001 | 2 | 0.56 | 0.463 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0377 | 0.0012 | 20 | 19 | 1 | 0.012 | 0.0006 | 0.001 | 2 | 0.56 | 0.462 |
| `b706282` | 2026-11-02 | 5/5 | 0.0375 | 0.0012 | 20 | 19 | 1 | 0.011 | 0.0005 | 0.001 | 2 | 0.558 | 0.46 |
| `e61af05` | 2026-11-03 | 5/5 | 0.0369 | 0.0012 | 20 | 19 | 1 | 0.009 | 0.0005 | 0.001 | 2 | 0.566 | 0.463 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0378 | 0.0012 | 20 | 19 | 1 | 0.01 | 0.0005 | 0.001 | 2 | 0.568 | 0.464 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0381 | 0.0012 | 20 | 19 | 1 | 0.01 | 0.0005 | 0.001 | 2 | 0.567 | 0.464 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0403 | 0.0012 | 20 | 19 | 1 | 0.008 | 0.0004 | 0.001 | 2 | 2.4 | 2.3 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0403 | 0.0012 | 20 | 19 | 1 | 0.006 | 0.0003 | 0.001 | 2 | 2.4 | 2.3 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0406 | 0.0011 | 20 | 19 | 1 | 0.013 | 0.0007 | 0.001 | 2 | 2.4 | 2.3 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0404 | 0.0012 | 20 | 19 | 1 | 0.011 | 0.0005 | 0.001 | 2 | 2.4 | 2.3 |
| `725d165` | 2026-11-10 | 3/3 | 0.0404 | 0.0012 | 20 | 19 | 1 | 0.011 | 0.0005 | 0.001 | 2 | 2.4 | 2.3 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0383 | 0.0011 | 20 | 19 | 1 | 0.006 | 0.0003 | 0.001 | 2 | 0.57 | 0.466 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0402 | 0.0012 | 21 | 20 | 1 | 0.012 | 0.0006 | 0.001 | 2 | 0.57 | 0.465 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0401 | 0.0012 | 21 | 20 | 1 | 0.012 | 0.0006 | 0.001 | 2 | 0.57 | 0.465 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0394 | 0.0011 | 21 | 20 | 1 | 0.012 | 0.0006 | 0.001 | 2 | 0.57 | 0.466 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0393 | 0.0011 | 21 | 20 | 1 | 0.01 | 0.0005 | 0.001 | 2 | 0.57 | 0.465 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0393 | 0.0011 | 21 | 20 | 1 | 0.01 | 0.0005 | 0.001 | 2 | 0.57 | 0.466 |
| `69c938b` | 2026-12-15 | 5/5 | 0.04 | 0.0012 | 21 | 20 | 1 | 0.013 | 0.0006 | 0.001 | 2 | 0.57 | 0.465 |
| `eed76db` | 2026-12-15 | 3/3 | 0.04 | 0.0012 | 21 | 20 | 1 | 0.012 | 0.0006 | 0.001 | 2 | 0.57 | 0.465 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0397 | 0.0012 | 21 | 20 | 1 | 0.011 | 0.0005 | 0.001 | 2 | 0.566 | 0.461 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0396 | 0.0014 | 21 | 20 | 1 | 0.01 | 0.0005 | 0.001 | 2 | 0.567 | 0.462 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0396 | 0.0012 | 21 | 20 | 1 | 0.012 | 0.0006 | 0.001 | 2 | 0.566 | 0.461 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0393 | 0.0012 | 21 | 20 | 1 | 0.012 | 0.0006 | 0.001 | 2 | 0.567 | 0.462 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0395 | 0.0012 | 21 | 20 | 1 | 0.012 | 0.0006 | 0.001 | 2 | 0.571 | 0.466 |
| `de79529` | 2026-12-20 | 3/3 | 0.0395 | 0.0012 | 21 | 20 | 1 | 0.012 | 0.0006 | 0.001 | 2 | 0.57 | 0.465 |

### `test_ac4_005_motivo_al_aprobar_otra`

| Campo | Valor |
| --- | --- |
| Salud | 97/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 09db5d1 (2026-10-06 00:14:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC4-005] |
| Archivo de implementación | src/solicitudes/tests/test_validacion_de_solicitudes.py |
| Criterio de aceptación | AC4: Rechazo con motivo comunicado al solicitante |
| Descripción del criterio | Rechazar debe exigir un motivo (puede ser que la sala esta ocupada), de al menos 10 caracteres, y ese motivo debe llegarle al solicitante. |
| Descripción del caso de prueba | Motivo de las solicitudes rechazadas al aprobar otra (verificar que al aprobar una solicitud en competencia se exige el motivo para las demás y que a cada una le llega) |
| Nota | Igual que AC4-003: los correos se ejecutan con `django_capture_on_commit_callbacks`.<br><br>Costo explicado: `consultas_lectura` +2 en `fe9d8f1` (US-08), porque cada `POST` a `resolver_solicitud` consulta los grupos de la cuenta dos veces. No lleva ajuste: es la lectura que elimina la corrección de la Observación QA de AC3-001, y descontarla ocultaría ese costo evitable. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0438 | 0.0406 | 0.0422 | 0.0423 | 0.0422 | Mediana | 0.0438 | 100 |
| Verificación | 0.0001 | 0.0001 | 0.0001 | 1.0e-4 | 0.0001 | Mediana | 0.0001 | 100 |
| Consultas DB | 29 | 27 | 27 | 27.7 | 27 | Mediana | 29 | 85 |
| Lectura | 26 | 24 | 24 | 24.7 | 24 | Mediana | 26 | 83 |
| Escritura | 3 | 3 | 3 | 3 | 3 | Mediana | 3 | 100 |
| T. DB total | 0.012 | 0.007 | 0.014 | 0.014 | 0.014 | Mediana | 0.019 | 100 |
| T. DB prom. | 0.0004 | 0.0003 | 0.0005 | 0.000518 | 0.0005 | Mediana | 0.0007 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.6 | 0.588 | 0.597 | 0.79 | 0.597 | Mediana | 2.43 | 100 |
| Mem. final | 0.439 | 0.429 | 0.436 | 0.63 | 0.436 | Mediana | 2.27 | 100 |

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
| `78208b6` | 2026-10-05 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00436 | 0.00306 |
| `124ae67` | 2026-10-05 | 0/5 | 0.0413 | 0.0009 | 27 | 24 | 3 | 0.012 | 0.0004 | 0.001 | 0 | 0.598 | 0.439 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.0411 | 0.0009 | 27 | 24 | 3 | 0.015 | 0.0006 | 0.001 | 0 | 0.6 | 0.441 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.0411 | 0.0009 | 27 | 24 | 3 | 0.014 | 0.0005 | 0.001 | 0 | 0.599 | 0.44 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0415 | 0.0009 | 27 | 24 | 3 | 0.015 | 0.0006 | 0.001 | 0 | 0.599 | 0.44 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.042 | 0.001 | 27 | 24 | 3 | 0.015 | 0.0006 | 0.001 | 0 | 0.599 | 0.44 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0414 | 0.0001 | 27 | 24 | 3 | 0.013 | 0.0005 | 0.001 | 0 | 0.602 | 0.443 |
| `528b490` | 2026-10-06 | 3/3 | 0.0414 | 0.0001 | 27 | 24 | 3 | 0.013 | 0.0005 | 0.001 | 0 | 0.602 | 0.443 |
| `45106e9` | 2026-10-09 | 3/3 | 0.0414 | 0.0001 | 27 | 24 | 3 | 0.013 | 0.0005 | 0.001 | 0 | 0.603 | 0.445 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0414 | 0.0001 | 27 | 24 | 3 | 0.013 | 0.0005 | 0.001 | 0 | 0.601 | 0.442 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0414 | 0.0001 | 27 | 24 | 3 | 0.013 | 0.0005 | 0.001 | 0 | 0.603 | 0.444 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0413 | 0.0001 | 27 | 24 | 3 | 0.011 | 0.0004 | 0.001 | 0 | 0.602 | 0.443 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0413 | 0.0001 | 27 | 24 | 3 | 0.011 | 0.0004 | 0.001 | 0 | 0.603 | 0.444 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0427 | 0.0001 | 27 | 24 | 3 | 0.018 | 0.0007 | 0.001 | 0 | 0.601 | 0.442 |
| `2865189` | 2026-10-20 | 5/5 | 0.0408 | 0.0001 | 27 | 24 | 3 | 0.008 | 0.0003 | 0.001 | 0 | 0.602 | 0.443 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0411 | 0.0001 | 27 | 24 | 3 | 0.016 | 0.0006 | 0.001 | 0 | 0.602 | 0.443 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0406 | 0.0001 | 27 | 24 | 3 | 0.012 | 0.0004 | 0.001 | 0 | 0.588 | 0.429 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0423 | 0.0001 | 27 | 24 | 3 | 0.016 | 0.0006 | 0.001 | 0 | 0.592 | 0.432 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0414 | 0.0001 | 27 | 24 | 3 | 0.014 | 0.0005 | 0.001 | 0 | 0.593 | 0.433 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0414 | 0.0001 | 27 | 24 | 3 | 0.014 | 0.0005 | 0.001 | 0 | 0.592 | 0.432 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0414 | 0.0001 | 27 | 24 | 3 | 0.014 | 0.0005 | 0.001 | 0 | 0.593 | 0.434 |
| `b706282` | 2026-11-02 | 5/5 | 0.0421 | 0.0001 | 27 | 24 | 3 | 0.017 | 0.0006 | 0.001 | 0 | 0.591 | 0.432 |
| `e61af05` | 2026-11-03 | 3/3 | 0.0421 | 0.0001 | 27 | 24 | 3 | 0.013 | 0.0005 | 0.001 | 0 | 0.592 | 0.432 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0406 | 0.0001 | 27 | 24 | 3 | 0.018 | 0.0007 | 0.001 | 0 | 0.595 | 0.435 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0406 | 0.0001 | 27 | 24 | 3 | 0.018 | 0.0007 | 0.001 | 0 | 0.595 | 0.436 |
| `561bba1` | 2026-11-09 | 5/5 | 0.041 | 0.0001 | 27 | 24 | 3 | 0.015 | 0.0006 | 0.001 | 0 | 0.594 | 0.435 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0433 | 0.0001 | 27 | 24 | 3 | 0.014 | 0.0005 | 0.001 | 0 | 2.43 | 2.27 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0435 | 0.0001 | 27 | 24 | 3 | 0.019 | 0.0007 | 0.001 | 0 | 2.43 | 2.27 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0434 | 0.0001 | 27 | 24 | 3 | 0.018 | 0.0007 | 0.001 | 0 | 2.43 | 2.27 |
| `725d165` | 2026-11-10 | 3/3 | 0.0434 | 0.0001 | 27 | 24 | 3 | 0.015 | 0.0006 | 0.001 | 0 | 2.43 | 2.27 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0412 | 0.0001 | 27 | 24 | 3 | 0.007 | 0.0003 | 0.001 | 0 | 0.596 | 0.436 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0432 | 0.0001 | 29 | 26 | 3 | 0.008 | 0.0003 | 0.001 | 0 | 0.597 | 0.436 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0432 | 0.0001 | 29 | 26 | 3 | 0.008 | 0.0003 | 0.001 | 0 | 0.595 | 0.435 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0434 | 0.0001 | 29 | 26 | 3 | 0.016 | 0.0006 | 0.001 | 0 | 0.598 | 0.437 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0426 | 0.0001 | 29 | 26 | 3 | 0.011 | 0.0004 | 0.001 | 0 | 0.597 | 0.436 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0426 | 0.0001 | 29 | 26 | 3 | 0.011 | 0.0004 | 0.001 | 0 | 0.598 | 0.437 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0434 | 0.0001 | 29 | 26 | 3 | 0.015 | 0.0005 | 0.001 | 0 | 0.597 | 0.436 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0434 | 0.0001 | 29 | 26 | 3 | 0.015 | 0.0005 | 0.001 | 0 | 0.597 | 0.436 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0433 | 0.0001 | 29 | 26 | 3 | 0.017 | 0.0006 | 0.001 | 0 | 0.596 | 0.436 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0434 | 0.0001 | 29 | 26 | 3 | 0.019 | 0.0007 | 0.001 | 0 | 0.597 | 0.436 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0435 | 0.0001 | 29 | 26 | 3 | 0.019 | 0.0007 | 0.001 | 0 | 0.596 | 0.435 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0435 | 0.0001 | 29 | 26 | 3 | 0.017 | 0.0006 | 0.001 | 0 | 0.595 | 0.434 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0438 | 0.0001 | 29 | 26 | 3 | 0.012 | 0.0004 | 0.001 | 0 | 0.599 | 0.438 |
| `de79529` | 2026-12-20 | 3/3 | 0.0438 | 0.0001 | 29 | 26 | 3 | 0.012 | 0.0004 | 0.001 | 0 | 0.6 | 0.439 |

### `test_ac5_001_registro_de_validador_hora_y_motivo`

| Campo | Valor |
| --- | --- |
| Salud | 96/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 124ae67 (2026-10-05 11:41:08) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC5-001] |
| Archivo de implementación | src/solicitudes/tests/test_validacion_de_solicitudes.py |
| Criterio de aceptación | AC5: Registro de cada resolución |
| Descripción del criterio | Cada resolución debe quedar registrada con el validador, la hora y el motivo. |
| Descripción del caso de prueba | Registro de validador, hora y motivo (confirmar que cada aprobación o rechazo guarda quién resolvió, la fecha y hora y, si corresponde, el motivo) |
| Nota | Costo explicado: `consultas_lectura` +2 en `fe9d8f1` (US-08), porque cada `POST` a `resolver_solicitud` consulta los grupos de la cuenta dos veces. No lleva ajuste: es la lectura que elimina la corrección de la Observación QA de AC3-001, y descontarla ocultaría ese costo evitable. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0298 | 0.0266 | 0.028 | 0.0285 | 0.028 | Mediana | 0.0303 | 100 |
| Verificación | 0.0035 | 0.0032 | 0.0034 | 0.00342 | 0.0034 | Mediana | 0.0037 | 100 |
| Consultas DB | 23 | 21 | 21 | 21.6 | 21 | Mediana | 23 | 81 |
| Lectura | 21 | 19 | 19 | 19.6 | 19 | Mediana | 21 | 79 |
| Escritura | 2 | 2 | 2 | 2 | 2 | Mediana | 2 | 100 |
| T. DB total | 0.013 | 0.005 | 0.012 | 0.0117 | 0.012 | Mediana | 0.017 | 100 |
| T. DB prom. | 0.0006 | 0.0002 | 0.0006 | 0.000542 | 0.0006 | Mediana | 0.0007 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.225 | 0.215 | 0.222 | 0.351 | 0.222 | Mediana | 2.05 | 100 |
| Mem. final | 0.172 | 0.165 | 0.17 | 0.299 | 0.17 | Mediana | 2 | 100 |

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
| `78208b6` | 2026-10-05 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00441 | 0.0031 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0275 | 0.0036 | 21 | 19 | 2 | 0.011 | 0.0005 | 0.001 | 0 | 0.227 | 0.176 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0277 | 0.0032 | 21 | 19 | 2 | 0.008 | 0.0004 | 0.001 | 0 | 0.227 | 0.177 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0266 | 0.0035 | 21 | 19 | 2 | 0.005 | 0.0002 | 0.001 | 0 | 0.228 | 0.177 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0266 | 0.0034 | 21 | 19 | 2 | 0.005 | 0.0002 | 0.001 | 0 | 0.228 | 0.177 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0266 | 0.0033 | 21 | 19 | 2 | 0.005 | 0.0002 | 0.001 | 0 | 0.227 | 0.177 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.028 | 0.0034 | 21 | 19 | 2 | 0.011 | 0.0005 | 0.001 | 0 | 0.23 | 0.179 |
| `528b490` | 2026-10-06 | 3/3 | 0.028 | 0.0034 | 21 | 19 | 2 | 0.011 | 0.0005 | 0.001 | 0 | 0.229 | 0.178 |
| `45106e9` | 2026-10-09 | 3/3 | 0.028 | 0.0034 | 21 | 19 | 2 | 0.011 | 0.0005 | 0.001 | 0 | 0.229 | 0.178 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.028 | 0.0034 | 21 | 19 | 2 | 0.011 | 0.0005 | 0.001 | 0 | 0.229 | 0.177 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0278 | 0.0034 | 21 | 19 | 2 | 0.011 | 0.0005 | 0.001 | 0 | 0.228 | 0.177 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0277 | 0.0033 | 21 | 19 | 2 | 0.011 | 0.0005 | 0.001 | 0 | 0.229 | 0.178 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0277 | 0.0033 | 21 | 19 | 2 | 0.011 | 0.0005 | 0.001 | 0 | 0.229 | 0.178 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0278 | 0.0036 | 21 | 19 | 2 | 0.012 | 0.0006 | 0.001 | 0 | 0.229 | 0.178 |
| `2865189` | 2026-10-20 | 5/5 | 0.0277 | 0.0032 | 21 | 19 | 2 | 0.014 | 0.0007 | 0.001 | 0 | 0.228 | 0.177 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0282 | 0.0034 | 21 | 19 | 2 | 0.013 | 0.0006 | 0.001 | 0 | 0.23 | 0.179 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0267 | 0.0034 | 21 | 19 | 2 | 0.007 | 0.0003 | 0.001 | 0 | 0.215 | 0.165 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0285 | 0.0035 | 21 | 19 | 2 | 0.014 | 0.0007 | 0.001 | 0 | 0.219 | 0.167 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0281 | 0.0034 | 21 | 19 | 2 | 0.015 | 0.0007 | 0.001 | 0 | 0.22 | 0.168 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0281 | 0.0034 | 21 | 19 | 2 | 0.015 | 0.0007 | 0.001 | 0 | 0.219 | 0.167 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0278 | 0.0034 | 21 | 19 | 2 | 0.013 | 0.0006 | 0.001 | 0 | 0.219 | 0.168 |
| `b706282` | 2026-11-02 | 5/5 | 0.0283 | 0.0035 | 21 | 19 | 2 | 0.012 | 0.0006 | 0.001 | 0 | 0.217 | 0.166 |
| `e61af05` | 2026-11-03 | 3/3 | 0.028 | 0.0035 | 21 | 19 | 2 | 0.012 | 0.0006 | 0.001 | 0 | 0.218 | 0.166 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0278 | 0.0033 | 21 | 19 | 2 | 0.01 | 0.0005 | 0.001 | 0 | 0.22 | 0.168 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0278 | 0.0033 | 21 | 19 | 2 | 0.01 | 0.0005 | 0.001 | 0 | 0.22 | 0.168 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0277 | 0.0035 | 21 | 19 | 2 | 0.012 | 0.0006 | 0.001 | 0 | 0.219 | 0.167 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0279 | 0.0037 | 21 | 19 | 2 | 0.012 | 0.0006 | 0.001 | 0 | 0.218 | 0.167 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0299 | 0.0032 | 21 | 19 | 2 | 0.013 | 0.0006 | 0.001 | 0 | 2.05 | 2 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0296 | 0.0034 | 21 | 19 | 2 | 0.013 | 0.0006 | 0.001 | 0 | 2.05 | 2 |
| `725d165` | 2026-11-10 | 3/3 | 0.0296 | 0.0034 | 21 | 19 | 2 | 0.012 | 0.0006 | 0.001 | 0 | 2.05 | 2 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0275 | 0.0033 | 21 | 19 | 2 | 0.01 | 0.0005 | 0.001 | 0 | 0.22 | 0.168 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.03 | 0.0034 | 23 | 21 | 2 | 0.006 | 0.0003 | 0.001 | 0 | 0.221 | 0.169 |
| `50acfac` | 2026-11-23 | 3/3 | 0.03 | 0.0034 | 23 | 21 | 2 | 0.006 | 0.0003 | 0.001 | 0 | 0.221 | 0.168 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0293 | 0.0034 | 23 | 21 | 2 | 0.015 | 0.0007 | 0.001 | 0 | 0.221 | 0.169 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0294 | 0.0035 | 23 | 21 | 2 | 0.015 | 0.0007 | 0.001 | 0 | 0.221 | 0.169 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0294 | 0.0035 | 23 | 21 | 2 | 0.015 | 0.0007 | 0.001 | 0 | 0.221 | 0.168 |
| `69c938b` | 2026-12-15 | 5/5 | 0.03 | 0.0037 | 23 | 21 | 2 | 0.017 | 0.0007 | 0.001 | 0 | 0.222 | 0.17 |
| `eed76db` | 2026-12-15 | 3/3 | 0.03 | 0.0037 | 23 | 21 | 2 | 0.017 | 0.0007 | 0.001 | 0 | 0.221 | 0.169 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0303 | 0.0036 | 23 | 21 | 2 | 0.017 | 0.0007 | 0.001 | 0 | 0.221 | 0.169 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0293 | 0.0033 | 23 | 21 | 2 | 0.014 | 0.0006 | 0.001 | 0 | 0.222 | 0.17 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.029 | 0.0034 | 23 | 21 | 2 | 0.009 | 0.0004 | 0.001 | 0 | 0.222 | 0.17 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0299 | 0.0033 | 23 | 21 | 2 | 0.015 | 0.0007 | 0.001 | 0 | 0.222 | 0.169 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0298 | 0.0035 | 23 | 21 | 2 | 0.013 | 0.0006 | 0.001 | 0 | 0.227 | 0.174 |
| `de79529` | 2026-12-20 | 3/3 | 0.0298 | 0.0035 | 23 | 21 | 2 | 0.013 | 0.0006 | 0.001 | 0 | 0.225 | 0.172 |

### `test_ac5_002_registro_de_rechazos_por_competencia`

| Campo | Valor |
| --- | --- |
| Salud | 97/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 09db5d1 (2026-10-06 00:14:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC5-002] |
| Archivo de implementación | src/solicitudes/tests/test_validacion_de_solicitudes.py |
| Criterio de aceptación | AC5: Registro de cada resolución |
| Descripción del criterio | Cada resolución debe quedar registrada con el validador, la hora y el motivo. |
| Descripción del caso de prueba | Registro de los rechazos por competencia (verificar que las solicitudes rechazadas al aprobar otra registran al mismo validador, la misma hora y la solicitud que obtuvo el bloque) |
| Nota | Costo explicado: `consultas_lectura` +1 en `fe9d8f1` (US-08), porque cada `POST` a `resolver_solicitud` consulta los grupos de la cuenta dos veces. No lleva ajuste: es la lectura que elimina la corrección de la Observación QA de AC3-001, y descontarla ocultaría ese costo evitable. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0202 | 0.0195 | 0.0203 | 0.0205 | 0.0203 | Mediana | 0.0223 | 100 |
| Verificación | 0.0034 | 0.0031 | 0.0034 | 0.00341 | 0.0034 | Mediana | 0.0037 | 100 |
| Consultas DB | 16 | 15 | 15 | 15.3 | 15 | Mediana | 16 | 87 |
| Lectura | 14 | 13 | 13 | 13.3 | 13 | Mediana | 14 | 85 |
| Escritura | 2 | 2 | 2 | 2 | 2 | Mediana | 2 | 100 |
| T. DB total | 0.005 | 0.005 | 0.0075 | 0.00774 | 0.0075 | Mediana | 0.011 | 100 |
| T. DB prom. | 0.0003 | 0.0003 | 0.0005 | 0.000508 | 0.0005 | Mediana | 0.0007 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.209 | 0.2 | 0.207 | 0.352 | 0.207 | Mediana | 2.04 | 100 |
| Mem. final | 0.157 | 0.149 | 0.155 | 0.302 | 0.155 | Mediana | 1.99 | 100 |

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
| `78208b6` | 2026-10-05 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00427 | 0.00297 |
| `124ae67` | 2026-10-05 | 0/5 | 0.0199 | 0.0033 | 15 | 13 | 2 | 0.008 | 0.0005 | 0.001 | 0 | 0.211 | 0.16 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.0202 | 0.0032 | 15 | 13 | 2 | 0.007 | 0.0005 | 0.001 | 0 | 0.212 | 0.161 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.0196 | 0.0032 | 15 | 13 | 2 | 0.007 | 0.0005 | 0.001 | 0 | 0.212 | 0.161 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0206 | 0.0036 | 15 | 13 | 2 | 0.008 | 0.0005 | 0.001 | 0 | 0.211 | 0.161 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0202 | 0.0033 | 15 | 13 | 2 | 0.01 | 0.0007 | 0.001 | 0 | 0.211 | 0.161 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0201 | 0.0033 | 15 | 13 | 2 | 0.006 | 0.0004 | 0.001 | 0 | 0.214 | 0.164 |
| `528b490` | 2026-10-06 | 3/3 | 0.0201 | 0.0033 | 15 | 13 | 2 | 0.006 | 0.0004 | 0.001 | 0 | 0.214 | 0.163 |
| `45106e9` | 2026-10-09 | 3/3 | 0.0201 | 0.0033 | 15 | 13 | 2 | 0.006 | 0.0004 | 0.001 | 0 | 0.214 | 0.163 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0201 | 0.0033 | 15 | 13 | 2 | 0.006 | 0.0004 | 0.001 | 0 | 0.213 | 0.163 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0201 | 0.0033 | 15 | 13 | 2 | 0.006 | 0.0004 | 0.001 | 0 | 0.214 | 0.164 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0201 | 0.0033 | 15 | 13 | 2 | 0.006 | 0.0004 | 0.001 | 0 | 0.213 | 0.163 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0201 | 0.0033 | 15 | 13 | 2 | 0.006 | 0.0004 | 0.001 | 0 | 0.215 | 0.165 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0206 | 0.0036 | 15 | 13 | 2 | 0.009 | 0.0006 | 0.001 | 0 | 0.214 | 0.164 |
| `2865189` | 2026-10-20 | 5/5 | 0.02 | 0.0035 | 15 | 13 | 2 | 0.008 | 0.0005 | 0.001 | 0 | 0.214 | 0.164 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0206 | 0.0031 | 15 | 13 | 2 | 0.009 | 0.0006 | 0.001 | 0 | 0.213 | 0.163 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0204 | 0.0037 | 15 | 13 | 2 | 0.009 | 0.0006 | 0.001 | 0 | 0.2 | 0.149 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0203 | 0.0034 | 15 | 13 | 2 | 0.007 | 0.0005 | 0.001 | 0 | 0.203 | 0.153 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0195 | 0.0032 | 15 | 13 | 2 | 0.007 | 0.0005 | 0.001 | 0 | 0.204 | 0.154 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0195 | 0.0032 | 15 | 13 | 2 | 0.007 | 0.0005 | 0.001 | 0 | 0.203 | 0.152 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0195 | 0.0032 | 15 | 13 | 2 | 0.007 | 0.0005 | 0.001 | 0 | 0.203 | 0.152 |
| `b706282` | 2026-11-02 | 5/5 | 0.0201 | 0.0037 | 15 | 13 | 2 | 0.007 | 0.0005 | 0.001 | 0 | 0.204 | 0.153 |
| `e61af05` | 2026-11-03 | 3/3 | 0.0201 | 0.0037 | 15 | 13 | 2 | 0.007 | 0.0005 | 0.001 | 0 | 0.202 | 0.151 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0203 | 0.0034 | 15 | 13 | 2 | 0.009 | 0.0006 | 0.001 | 0 | 0.205 | 0.154 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0203 | 0.0034 | 15 | 13 | 2 | 0.009 | 0.0006 | 0.001 | 0 | 0.206 | 0.155 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0202 | 0.0035 | 15 | 13 | 2 | 0.009 | 0.0006 | 0.001 | 0 | 0.205 | 0.155 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0199 | 0.0035 | 15 | 13 | 2 | 0.008 | 0.0005 | 0.001 | 0 | 0.205 | 0.154 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.022 | 0.0033 | 15 | 13 | 2 | 0.006 | 0.0004 | 0.001 | 0 | 2.04 | 1.99 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0223 | 0.0035 | 15 | 13 | 2 | 0.011 | 0.0007 | 0.001 | 0 | 2.04 | 1.99 |
| `725d165` | 2026-11-10 | 3/3 | 0.0223 | 0.0035 | 15 | 13 | 2 | 0.009 | 0.0006 | 0.001 | 0 | 2.04 | 1.99 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0197 | 0.0035 | 15 | 13 | 2 | 0.005 | 0.0003 | 0.001 | 0 | 0.206 | 0.155 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0207 | 0.0034 | 16 | 14 | 2 | 0.005 | 0.0003 | 0.001 | 0 | 0.206 | 0.155 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0207 | 0.0034 | 16 | 14 | 2 | 0.005 | 0.0003 | 0.001 | 0 | 0.206 | 0.155 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0209 | 0.0036 | 16 | 14 | 2 | 0.011 | 0.0007 | 0.001 | 0 | 0.206 | 0.155 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0207 | 0.0035 | 16 | 14 | 2 | 0.009 | 0.0006 | 0.001 | 0 | 0.208 | 0.156 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0207 | 0.0034 | 16 | 14 | 2 | 0.009 | 0.0006 | 0.001 | 0 | 0.208 | 0.156 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0209 | 0.0034 | 16 | 14 | 2 | 0.01 | 0.0006 | 0.001 | 0 | 0.207 | 0.155 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0209 | 0.0034 | 16 | 14 | 2 | 0.01 | 0.0006 | 0.001 | 0 | 0.207 | 0.155 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0214 | 0.0035 | 16 | 14 | 2 | 0.009 | 0.0006 | 0.001 | 0 | 0.206 | 0.155 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0208 | 0.0034 | 16 | 14 | 2 | 0.009 | 0.0006 | 0.001 | 0 | 0.206 | 0.155 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0209 | 0.0034 | 16 | 14 | 2 | 0.011 | 0.0007 | 0.001 | 0 | 0.206 | 0.155 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0209 | 0.0034 | 16 | 14 | 2 | 0.011 | 0.0007 | 0.001 | 0 | 0.205 | 0.154 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0202 | 0.0034 | 16 | 14 | 2 | 0.005 | 0.0003 | 0.001 | 0 | 0.208 | 0.157 |
| `de79529` | 2026-12-20 | 3/3 | 0.0202 | 0.0034 | 16 | 14 | 2 | 0.005 | 0.0003 | 0.001 | 0 | 0.209 | 0.157 |

### `test_ac5_003_resolucion_de_un_administrador`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | fe9d8f1 (2026-11-23 12:19:10) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC5-003] |
| Archivo de implementación | src/solicitudes/tests/test_validacion_de_solicitudes.py |
| Criterio de aceptación | AC5: Registro de cada resolución |
| Descripción del criterio | Cada resolución debe quedar registrada con el validador, la hora y el motivo. |
| Descripción del caso de prueba | Resolución hecha por un administrador (asegurar que si un administrador resuelve desde su panel, la resolución queda registrada a su nombre) |
| Nota | Entre `2aa7fc9` y `9d2b77c` el administrador por rol abría la pestaña Validación, pero `resolver_solicitud` todavía exigía `is_staff`: ese tramo FAILED del historial fue un defecto real, corregido en `fe9d8f1` (US-08). |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0181 | 0.0175 | 0.0177 | 0.0178 | 0.0177 | Mediana | 0.0181 | 100 |
| Verificación | 0.002 | 0.0018 | 0.002 | 0.00198 | 0.002 | Mediana | 0.0021 | 100 |
| Consultas DB | 12 | 12 | 12 | 12 | 12 | Mediana | 12 | 100 |
| Lectura | 11 | 11 | 11 | 11 | 11 | Mediana | 11 | 100 |
| Escritura | 1 | 1 | 1 | 1 | 1 | Mediana | 1 | 100 |
| T. DB total | 0.008 | 0.004 | 0.008 | 0.00777 | 0.008 | Mediana | 0.01 | 100 |
| T. DB prom. | 0.0007 | 0.0003 | 0.0007 | 0.000646 | 0.0007 | Mediana | 0.0008 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.198 | 0.193 | 0.195 | 0.195 | 0.195 | Mediana | 0.198 | 100 |
| Mem. final | 0.151 | 0.147 | 0.148 | 0.149 | 0.148 | Mediana | 0.152 | 100 |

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
| `78208b6` | 2026-10-05 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00426 | 0.00295 |
| `124ae67` | 2026-10-05 | 0/5 | 0.0061 | 0.0003 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.118 | 0.0959 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.0059 | 0.0003 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.119 | 0.096 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.0062 | 0.0003 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.119 | 0.0963 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0063 | 0.0003 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.118 | 0.0957 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0066 | 0.0003 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.119 | 0.0962 |
| `09db5d1` | 2026-10-06 | 0/5 | 0.0062 | 0.0003 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.119 | 0.0964 |
| `528b490` | 2026-10-06 | 0/2 | 0.0068 | 0.0004 | 3 | 3 | 0 | 0.003 | 0.001 | 0.001 | 0 | 0.119 | 0.0961 |
| `45106e9` | 2026-10-09 | 0/5 | 0.0064 | 0.0003 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.119 | 0.0963 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0063 | 0.0003 | 3 | 3 | 0 | 0.003 | 0.001 | 0.001 | 0 | 0.119 | 0.0963 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0.0064 | 0.0003 | 3 | 3 | 0 | 0.003 | 0.001 | 0.001 | 0 | 0.119 | 0.0961 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.0062 | 0.0003 | 3 | 3 | 0 | 0.003 | 0.001 | 0.001 | 0 | 0.119 | 0.0961 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.0068 | 0.0003 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.119 | 0.096 |
| `94b675a` | 2026-10-09 | 0/5 | 0.0066 | 0.0003 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.119 | 0.0962 |
| `2865189` | 2026-10-20 | 0/5 | 0.0063 | 0.0003 | 3 | 3 | 0 | 0.003 | 0.001 | 0.001 | 0 | 0.119 | 0.0958 |
| `0036d3b` | 2026-10-30 | 0/5 | 0.0062 | 0.0003 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.119 | 0.0962 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0064 | 0.0003 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.118 | 0.0955 |
| `da01bef` | 2026-11-02 | 0/5 | 0.0063 | 0.0003 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.118 | 0.0954 |
| `29a9106` | 2026-11-02 | 0/5 | 0.006 | 0.0003 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.118 | 0.0956 |
| `48375c8` | 2026-11-02 | 0/5 | 0.0061 | 0.0003 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.118 | 0.0952 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0061 | 0.0003 | 3 | 3 | 0 | 0.003 | 0.001 | 0.001 | 0 | 0.118 | 0.095 |
| `b706282` | 2026-11-02 | 0/5 | 0.0061 | 0.0003 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.118 | 0.0952 |
| `e61af05` | 2026-11-03 | 0/5 | 0.006 | 0.0003 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.118 | 0.095 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0.0063 | 0.0003 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.118 | 0.0952 |
| `be6edc7` | 2026-11-09 | 0/5 | 0.0061 | 0.0003 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.118 | 0.0953 |
| `561bba1` | 2026-11-09 | 0/5 | 0.0062 | 0.0003 | 3 | 3 | 0 | 0.003 | 0.001 | 0.001 | 0 | 0.117 | 0.0941 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0.006 | 0.0003 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.118 | 0.0946 |
| `72ac1e6` | 2026-11-10 | 0/5 | 0.0083 | 0.0003 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 1.95 | 1.93 |
| `0190b2b` | 2026-11-10 | 0/5 | 0.0086 | 0.0003 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 1.95 | 1.93 |
| `725d165` | 2026-11-10 | 0/2 | 0.0089 | 0.0003 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 1.95 | 1.93 |
| `9d2b77c` | 2026-11-10 | 0/5 | 0.0061 | 0.0003 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.118 | 0.0952 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0177 | 0.0021 | 12 | 11 | 1 | 0.01 | 0.0008 | 0.001 | 0 | 0.193 | 0.147 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0177 | 0.0021 | 12 | 11 | 1 | 0.01 | 0.0008 | 0.001 | 0 | 0.194 | 0.148 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0175 | 0.0019 | 12 | 11 | 1 | 0.005 | 0.0004 | 0.001 | 0 | 0.194 | 0.148 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0177 | 0.002 | 12 | 11 | 1 | 0.008 | 0.0007 | 0.001 | 0 | 0.195 | 0.148 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0177 | 0.002 | 12 | 11 | 1 | 0.008 | 0.0007 | 0.001 | 0 | 0.194 | 0.148 |
| `69c938b` | 2026-12-15 | 5/5 | 0.018 | 0.0019 | 12 | 11 | 1 | 0.004 | 0.0003 | 0.001 | 0 | 0.195 | 0.148 |
| `eed76db` | 2026-12-15 | 3/3 | 0.018 | 0.0019 | 12 | 11 | 1 | 0.004 | 0.0003 | 0.001 | 0 | 0.195 | 0.148 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0179 | 0.002 | 12 | 11 | 1 | 0.01 | 0.0008 | 0.001 | 0 | 0.196 | 0.149 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0175 | 0.0018 | 12 | 11 | 1 | 0.009 | 0.0008 | 0.001 | 0 | 0.194 | 0.148 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0181 | 0.0019 | 12 | 11 | 1 | 0.007 | 0.0006 | 0.001 | 0 | 0.195 | 0.149 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0176 | 0.0021 | 12 | 11 | 1 | 0.01 | 0.0008 | 0.001 | 0 | 0.196 | 0.15 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0181 | 0.002 | 12 | 11 | 1 | 0.008 | 0.0007 | 0.001 | 0 | 0.198 | 0.152 |
| `de79529` | 2026-12-20 | 3/3 | 0.0181 | 0.002 | 12 | 11 | 1 | 0.008 | 0.0007 | 0.001 | 0 | 0.198 | 0.151 |

### `test_ac5_004_inmutabilidad_de_la_resolucion`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | b706282 (2026-11-02 16:26:33) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC5-004] |
| Archivo de implementación | src/solicitudes/tests/test_validacion_de_solicitudes.py |
| Criterio de aceptación | AC5: Registro de cada resolución |
| Descripción del criterio | Cada resolución debe quedar registrada con el validador, la hora y el motivo. |
| Descripción del caso de prueba | Inmutabilidad de la resolución (impedir que una solicitud resuelta se edite o se borre, desde el panel o desde la administración de Django) |
| Nota | Hasta `b906a21` un superusuario podía borrar una solicitud resuelta desde la administración: ese tramo FAILED del historial fue un defecto real, corregido en `b706282` (US-11). Los dos envíos a la administración de Django van en Ejecución porque el criterio es que la resolución no se pueda cambiar por ningún camino.<br><br>Costo explicado: `consultas_lectura` +1 en `fe9d8f1` (US-08), porque cada `POST` a `resolver_solicitud` consulta los grupos de la cuenta dos veces. No lleva ajuste: es la lectura que elimina la corrección de la Observación QA de AC3-001, y descontarla ocultaría ese costo evitable. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0218 | 0.0204 | 0.0215 | 0.0215 | 0.0215 | Mediana | 0.023 | 100 |
| Verificación | 0.0019 | 0.0018 | 0.0019 | 0.00187 | 0.0019 | Mediana | 0.0019 | 100 |
| Consultas DB | 13 | 12 | 13 | 12.6 | 13 | Mediana | 13 | 100 |
| Lectura | 13 | 12 | 13 | 12.6 | 13 | Mediana | 13 | 100 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.002 | 0.001 | 0.005 | 0.00426 | 0.005 | Mediana | 0.007 | 100 |
| T. DB prom. | 0.0002 | 0.0001 | 0.0004 | 0.000352 | 0.0004 | Mediana | 0.0005 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.558 | 0.551 | 0.556 | 0.555 | 0.556 | Mediana | 0.558 | 100 |
| Mem. final | 0.498 | 0.491 | 0.496 | 0.495 | 0.496 | Mediana | 0.498 | 100 |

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
| `124ae67` | 2026-10-05 | 0/5 | 0.0905 | 0.0006 | 29 | 25 | 4 | 0.011 | 0.0004 | 0.001 | 0 | 1.79 | 1.27 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.0908 | 0.0006 | 29 | 25 | 4 | 0.009 | 0.0003 | 0.001 | 0 | 1.79 | 1.27 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.0902 | 0.0006 | 29 | 25 | 4 | 0.007 | 0.0002 | 0.001 | 0 | 1.79 | 1.27 |
| `c199a04` | 2026-10-05 | 0/2 | 0.092 | 0.0006 | 29 | 25 | 4 | 0.014 | 0.0005 | 0.001 | 0 | 1.79 | 1.27 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0955 | 0.0007 | 29 | 25 | 4 | 0.013 | 0.0004 | 0.001 | 0 | 1.79 | 1.27 |
| `09db5d1` | 2026-10-06 | 0/5 | 0.0942 | 0.0004 | 31 | 27 | 4 | 0.01 | 0.0003 | 0.001 | 0 | 1.81 | 1.28 |
| `528b490` | 2026-10-06 | 0/2 | 0.0962 | 0.0005 | 31 | 27 | 4 | 0.014 | 0.0005 | 0.001 | 0 | 1.82 | 1.28 |
| `45106e9` | 2026-10-09 | 0/5 | 0.0957 | 0.0004 | 31 | 27 | 4 | 0.013 | 0.0004 | 0.001 | 0 | 1.81 | 1.28 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.095 | 0.0004 | 31 | 27 | 4 | 0.013 | 0.0004 | 0.001 | 0 | 1.81 | 1.28 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0.0951 | 0.0005 | 31 | 27 | 4 | 0.016 | 0.0005 | 0.001 | 0 | 1.82 | 1.28 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.095 | 0.0004 | 31 | 27 | 4 | 0.014 | 0.0005 | 0.001 | 0 | 1.82 | 1.28 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.0944 | 0.0004 | 31 | 27 | 4 | 0.015 | 0.0005 | 0.001 | 0 | 1.81 | 1.28 |
| `94b675a` | 2026-10-09 | 0/5 | 0.0939 | 0.0004 | 31 | 27 | 4 | 0.011 | 0.0004 | 0.001 | 0 | 1.81 | 1.28 |
| `2865189` | 2026-10-20 | 0/5 | 0.0955 | 0.0004 | 31 | 27 | 4 | 0.013 | 0.0004 | 0.001 | 0 | 1.83 | 1.3 |
| `0036d3b` | 2026-10-30 | 0/5 | 0.097 | 0.0004 | 34 | 30 | 4 | 0.008 | 0.0002 | 0.001 | 0 | 1.85 | 1.31 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0988 | 0.0004 | 34 | 30 | 4 | 0.013 | 0.0004 | 0.001 | 0 | 1.85 | 1.31 |
| `da01bef` | 2026-11-02 | 0/5 | 0.0991 | 0.0004 | 34 | 30 | 4 | 0.015 | 0.0004 | 0.001 | 0 | 1.85 | 1.32 |
| `29a9106` | 2026-11-02 | 0/5 | 0.098 | 0.0004 | 34 | 30 | 4 | 0.016 | 0.0005 | 0.001 | 0 | 1.87 | 1.34 |
| `48375c8` | 2026-11-02 | 0/5 | 0.098 | 0.0004 | 34 | 30 | 4 | 0.012 | 0.0004 | 0.001 | 0 | 1.87 | 1.33 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0977 | 0.0004 | 34 | 30 | 4 | 0.012 | 0.0004 | 0.001 | 0 | 1.87 | 1.34 |
| `b706282` | 2026-11-02 | 5/5 | 0.0208 | 0.0018 | 12 | 12 | 0 | 0.005 | 0.0004 | 0.001 | 0 | 0.551 | 0.491 |
| `e61af05` | 2026-11-03 | 3/3 | 0.0208 | 0.0018 | 12 | 12 | 0 | 0.005 | 0.0004 | 0.001 | 0 | 0.551 | 0.492 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0204 | 0.0018 | 12 | 12 | 0 | 0.003 | 0.0003 | 0.001 | 0 | 0.553 | 0.494 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0204 | 0.0018 | 12 | 12 | 0 | 0.003 | 0.0003 | 0.001 | 0 | 0.552 | 0.492 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0213 | 0.0018 | 12 | 12 | 0 | 0.005 | 0.0004 | 0.001 | 0 | 0.553 | 0.494 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0206 | 0.0019 | 12 | 12 | 0 | 0.003 | 0.0003 | 0.001 | 0 | 0.553 | 0.493 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0213 | 0.0019 | 12 | 12 | 0 | 0.006 | 0.0005 | 0.001 | 0 | 0.554 | 0.494 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0207 | 0.0019 | 12 | 12 | 0 | 0.005 | 0.0004 | 0.001 | 0 | 0.554 | 0.495 |
| `725d165` | 2026-11-10 | 3/3 | 0.0207 | 0.0019 | 12 | 12 | 0 | 0.005 | 0.0004 | 0.001 | 0 | 0.554 | 0.494 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0214 | 0.0019 | 12 | 12 | 0 | 0.001 | 0.0001 | 0.001 | 0 | 0.555 | 0.496 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0215 | 0.0019 | 13 | 13 | 0 | 0.005 | 0.0004 | 0.001 | 0 | 0.556 | 0.497 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0215 | 0.0019 | 13 | 13 | 0 | 0.005 | 0.0004 | 0.001 | 0 | 0.557 | 0.497 |
| `63c714a` | 2026-12-10 | 5/5 | 0.022 | 0.0019 | 13 | 13 | 0 | 0.006 | 0.0005 | 0.001 | 0 | 0.556 | 0.497 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0226 | 0.0019 | 13 | 13 | 0 | 0.004 | 0.0003 | 0.001 | 0 | 0.557 | 0.498 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0221 | 0.0019 | 13 | 13 | 0 | 0.004 | 0.0003 | 0.001 | 0 | 0.557 | 0.497 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0219 | 0.0019 | 13 | 13 | 0 | 0.005 | 0.0004 | 0.001 | 0 | 0.556 | 0.496 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0219 | 0.0019 | 13 | 13 | 0 | 0.005 | 0.0004 | 0.001 | 0 | 0.557 | 0.497 |
| `7770bef` | 2026-12-15 | 5/5 | 0.023 | 0.0019 | 13 | 13 | 0 | 0.007 | 0.0005 | 0.001 | 0 | 0.556 | 0.496 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0211 | 0.0018 | 13 | 13 | 0 | 0.002 | 0.0002 | 0.001 | 0 | 0.557 | 0.497 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.022 | 0.0019 | 13 | 13 | 0 | 0.005 | 0.0004 | 0.001 | 0 | 0.555 | 0.496 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0219 | 0.0018 | 13 | 13 | 0 | 0.005 | 0.0004 | 0.001 | 0 | 0.556 | 0.497 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0218 | 0.0019 | 13 | 13 | 0 | 0.002 | 0.0002 | 0.001 | 0 | 0.558 | 0.498 |
| `de79529` | 2026-12-20 | 3/3 | 0.0218 | 0.0019 | 13 | 13 | 0 | 0.002 | 0.0002 | 0.001 | 0 | 0.558 | 0.498 |

### `test_ac5_005_datos_de_resolucion_no_falsificables`

| Campo | Valor |
| --- | --- |
| Salud | 97/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 124ae67 (2026-10-05 11:41:08) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC5-005] |
| Archivo de implementación | src/solicitudes/tests/test_validacion_de_solicitudes.py |
| Criterio de aceptación | AC5: Registro de cada resolución |
| Descripción del criterio | Cada resolución debe quedar registrada con el validador, la hora y el motivo. |
| Descripción del caso de prueba | Datos de resolución no falsificables (asegurar que el validador y la hora se toman de la sesión y del servidor, no de valores enviados en la petición) |
| Nota | Costo explicado: `consultas_lectura` +1 en `fe9d8f1` (US-08), porque cada `POST` a `resolver_solicitud` consulta los grupos de la cuenta dos veces. No lleva ajuste: es la lectura que elimina la corrección de la Observación QA de AC3-001, y descontarla ocultaría ese costo evitable. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.019 | 0.0172 | 0.018 | 0.0182 | 0.018 | Mediana | 0.0202 | 100 |
| Verificación | 0.002 | 0.0019 | 0.002 | 0.00197 | 0.002 | Mediana | 0.0021 | 100 |
| Consultas DB | 13 | 12 | 12 | 12.3 | 12 | Mediana | 13 | 83 |
| Lectura | 12 | 11 | 11 | 11.3 | 11 | Mediana | 12 | 82 |
| Escritura | 1 | 1 | 1 | 1 | 1 | Mediana | 1 | 100 |
| T. DB total | 0.012 | 0.004 | 0.008 | 0.00847 | 0.008 | Mediana | 0.012 | 100 |
| T. DB prom. | 0.0009 | 0.0003 | 0.0007 | 0.000695 | 0.0007 | Mediana | 0.0009 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.2 | 0.193 | 0.198 | 0.327 | 0.198 | Mediana | 2.03 | 100 |
| Mem. final | 0.15 | 0.143 | 0.148 | 0.278 | 0.148 | Mediana | 1.98 | 100 |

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
| `78208b6` | 2026-10-05 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00442 | 0.00311 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0174 | 0.0019 | 12 | 11 | 1 | 0.009 | 0.0008 | 0.001 | 0 | 0.202 | 0.154 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0177 | 0.002 | 12 | 11 | 1 | 0.007 | 0.0006 | 0.001 | 0 | 0.204 | 0.156 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.018 | 0.002 | 12 | 11 | 1 | 0.008 | 0.0007 | 0.001 | 0 | 0.205 | 0.157 |
| `c199a04` | 2026-10-05 | 3/3 | 0.018 | 0.002 | 12 | 11 | 1 | 0.008 | 0.0007 | 0.001 | 0 | 0.205 | 0.157 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.018 | 0.002 | 12 | 11 | 1 | 0.008 | 0.0007 | 0.001 | 0 | 0.204 | 0.155 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.018 | 0.0019 | 12 | 11 | 1 | 0.007 | 0.0006 | 0.001 | 0 | 0.206 | 0.157 |
| `528b490` | 2026-10-06 | 3/3 | 0.018 | 0.0019 | 12 | 11 | 1 | 0.007 | 0.0006 | 0.001 | 0 | 0.205 | 0.157 |
| `45106e9` | 2026-10-09 | 3/3 | 0.018 | 0.0019 | 12 | 11 | 1 | 0.007 | 0.0006 | 0.001 | 0 | 0.205 | 0.156 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0178 | 0.0019 | 12 | 11 | 1 | 0.007 | 0.0006 | 0.001 | 0 | 0.204 | 0.156 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0178 | 0.0019 | 12 | 11 | 1 | 0.007 | 0.0006 | 0.001 | 0 | 0.205 | 0.157 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0178 | 0.0019 | 12 | 11 | 1 | 0.007 | 0.0006 | 0.001 | 0 | 0.204 | 0.156 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0178 | 0.0019 | 12 | 11 | 1 | 0.007 | 0.0006 | 0.001 | 0 | 0.206 | 0.158 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0182 | 0.002 | 12 | 11 | 1 | 0.009 | 0.0008 | 0.001 | 0 | 0.206 | 0.158 |
| `2865189` | 2026-10-20 | 5/5 | 0.018 | 0.002 | 12 | 11 | 1 | 0.009 | 0.0008 | 0.001 | 0 | 0.205 | 0.156 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0179 | 0.002 | 12 | 11 | 1 | 0.009 | 0.0008 | 0.001 | 0 | 0.203 | 0.155 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0176 | 0.0021 | 12 | 11 | 1 | 0.008 | 0.0007 | 0.001 | 0 | 0.193 | 0.143 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0182 | 0.0021 | 12 | 11 | 1 | 0.009 | 0.0008 | 0.001 | 0 | 0.195 | 0.145 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0177 | 0.002 | 12 | 11 | 1 | 0.01 | 0.0008 | 0.001 | 0 | 0.195 | 0.145 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0177 | 0.002 | 12 | 11 | 1 | 0.01 | 0.0008 | 0.001 | 0 | 0.196 | 0.146 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0177 | 0.002 | 12 | 11 | 1 | 0.01 | 0.0008 | 0.001 | 0 | 0.195 | 0.145 |
| `b706282` | 2026-11-02 | 5/5 | 0.0172 | 0.002 | 12 | 11 | 1 | 0.007 | 0.0006 | 0.001 | 0 | 0.195 | 0.146 |
| `e61af05` | 2026-11-03 | 3/3 | 0.0172 | 0.002 | 12 | 11 | 1 | 0.007 | 0.0006 | 0.001 | 0 | 0.194 | 0.144 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.018 | 0.0021 | 12 | 11 | 1 | 0.01 | 0.0008 | 0.001 | 0 | 0.195 | 0.146 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.018 | 0.0021 | 12 | 11 | 1 | 0.009 | 0.0008 | 0.001 | 0 | 0.196 | 0.145 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0173 | 0.0019 | 12 | 11 | 1 | 0.004 | 0.0003 | 0.001 | 0 | 0.195 | 0.145 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0177 | 0.002 | 12 | 11 | 1 | 0.005 | 0.0004 | 0.001 | 0 | 0.195 | 0.146 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0202 | 0.0019 | 12 | 11 | 1 | 0.01 | 0.0008 | 0.001 | 0 | 2.03 | 1.98 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0197 | 0.0021 | 12 | 11 | 1 | 0.008 | 0.0007 | 0.001 | 0 | 2.03 | 1.98 |
| `725d165` | 2026-11-10 | 3/3 | 0.0197 | 0.002 | 12 | 11 | 1 | 0.008 | 0.0007 | 0.001 | 0 | 2.03 | 1.98 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0175 | 0.0019 | 12 | 11 | 1 | 0.007 | 0.0006 | 0.001 | 0 | 0.195 | 0.146 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0188 | 0.002 | 13 | 12 | 1 | 0.008 | 0.0006 | 0.001 | 0 | 0.197 | 0.147 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0188 | 0.002 | 13 | 12 | 1 | 0.008 | 0.0006 | 0.001 | 0 | 0.197 | 0.147 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0188 | 0.002 | 13 | 12 | 1 | 0.011 | 0.0008 | 0.001 | 0 | 0.197 | 0.147 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0184 | 0.0019 | 13 | 12 | 1 | 0.007 | 0.0005 | 0.001 | 0 | 0.196 | 0.147 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0184 | 0.0019 | 13 | 12 | 1 | 0.007 | 0.0005 | 0.001 | 0 | 0.196 | 0.146 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0189 | 0.0019 | 13 | 12 | 1 | 0.01 | 0.0008 | 0.001 | 0 | 0.196 | 0.147 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0189 | 0.0019 | 13 | 12 | 1 | 0.01 | 0.0008 | 0.001 | 0 | 0.196 | 0.146 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0185 | 0.0019 | 13 | 12 | 1 | 0.01 | 0.0008 | 0.001 | 0 | 0.197 | 0.148 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0185 | 0.0019 | 13 | 12 | 1 | 0.01 | 0.0008 | 0.001 | 0 | 0.198 | 0.148 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0188 | 0.002 | 13 | 12 | 1 | 0.011 | 0.0008 | 0.001 | 0 | 0.198 | 0.148 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0189 | 0.002 | 13 | 12 | 1 | 0.01 | 0.0008 | 0.001 | 0 | 0.197 | 0.147 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.019 | 0.002 | 13 | 12 | 1 | 0.012 | 0.0009 | 0.001 | 0 | 0.2 | 0.15 |
| `de79529` | 2026-12-20 | 3/3 | 0.019 | 0.002 | 13 | 12 | 1 | 0.012 | 0.0009 | 0.001 | 0 | 0.2 | 0.15 |

### `test_ac5_006_consulta_del_registro`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | b706282 (2026-11-02 16:26:33) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC5-006] |
| Archivo de implementación | src/solicitudes/tests/test_validacion_de_solicitudes.py |
| Criterio de aceptación | AC5: Registro de cada resolución |
| Descripción del criterio | Cada resolución debe quedar registrada con el validador, la hora y el motivo. |
| Descripción del caso de prueba | Consulta del registro (comprobar que el historial de validación muestra cada resolución con su validador, su hora y su motivo) |
| Nota | El historial de validación es la vista de US-11.<br><br>Costo explicado: `consultas_lectura` +3 en `fe9d8f1` (US-08), porque cada `POST` a `resolver_solicitud` consulta los grupos de la cuenta dos veces. No lleva ajuste: es la lectura que elimina la corrección de la Observación QA de AC3-001, y descontarla ocultaría ese costo evitable. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0436 | 0.0406 | 0.0436 | 0.0429 | 0.0436 | Mediana | 0.0442 | 100 |
| Verificación | 0.0013 | 0.0012 | 0.0012 | 0.00124 | 0.0012 | Mediana | 0.0014 | 100 |
| Consultas DB | 20 | 17 | 20 | 18.7 | 20 | Mediana | 20 | 100 |
| Lectura | 19 | 16 | 19 | 17.7 | 19 | Mediana | 19 | 100 |
| Escritura | 1 | 1 | 1 | 1 | 1 | Mediana | 1 | 100 |
| T. DB total | 0.013 | 0.007 | 0.011 | 0.0112 | 0.011 | Mediana | 0.014 | 100 |
| T. DB prom. | 0.0007 | 0.0003 | 0.0006 | 0.000587 | 0.0006 | Mediana | 0.0007 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 1 | 0 | 1 | 0.565 | ≤2 | Absoluta | 1 | 100 |
| Mem. peak | 0.563 | 0.556 | 0.564 | 0.802 | 0.564 | Mediana | 2.4 | 100 |
| Mem. final | 0.324 | 0.313 | 0.326 | 0.563 | 0.326 | Mediana | 2.16 | 100 |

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
| `78208b6` | 2026-10-05 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00438 | 0.00307 |
| `124ae67` | 2026-10-05 | 0/5 | 0.014 | 0 | 9 | 8 | 1 | 0.006 | 0.0007 | 0.001 | 0 | 0.177 | 0.14 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.014 | 0 | 9 | 8 | 1 | 0.006 | 0.0007 | 0.001 | 0 | 0.178 | 0.14 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.0136 | 0 | 9 | 8 | 1 | 0.005 | 0.0006 | 0.001 | 0 | 0.177 | 0.139 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0146 | 0 | 9 | 8 | 1 | 0.006 | 0.0007 | 0.001 | 0 | 0.178 | 0.14 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0143 | 0 | 9 | 8 | 1 | 0.006 | 0.0007 | 0.001 | 0 | 0.179 | 0.141 |
| `09db5d1` | 2026-10-06 | 0/5 | 0.0146 | 0 | 9 | 8 | 1 | 0.006 | 0.0007 | 0.001 | 0 | 0.179 | 0.141 |
| `528b490` | 2026-10-06 | 0/2 | 0.0151 | 0 | 9 | 8 | 1 | 0.006 | 0.0007 | 0.001 | 0 | 0.179 | 0.14 |
| `45106e9` | 2026-10-09 | 0/5 | 0.0142 | 0 | 9 | 8 | 1 | 0.007 | 0.0008 | 0.001 | 0 | 0.179 | 0.14 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0144 | 0 | 9 | 8 | 1 | 0.007 | 0.0008 | 0.001 | 0 | 0.179 | 0.14 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0.0144 | 0 | 9 | 8 | 1 | 0.007 | 0.0008 | 0.001 | 0 | 0.179 | 0.14 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.0142 | 0 | 9 | 8 | 1 | 0.007 | 0.0008 | 0.001 | 0 | 0.179 | 0.141 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.0146 | 0 | 9 | 8 | 1 | 0.007 | 0.0008 | 0.001 | 0 | 0.179 | 0.141 |
| `94b675a` | 2026-10-09 | 0/5 | 0.0142 | 0 | 9 | 8 | 1 | 0.006 | 0.0007 | 0.001 | 0 | 0.179 | 0.141 |
| `2865189` | 2026-10-20 | 0/5 | 0.0147 | 0 | 9 | 8 | 1 | 0.006 | 0.0007 | 0.001 | 0 | 0.178 | 0.14 |
| `0036d3b` | 2026-10-30 | 0/5 | 0.0144 | 0 | 9 | 8 | 1 | 0.006 | 0.0007 | 0.001 | 0 | 0.179 | 0.14 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0141 | 0 | 9 | 8 | 1 | 0.006 | 0.0007 | 0.001 | 0 | 0.177 | 0.137 |
| `da01bef` | 2026-11-02 | 0/5 | 0.0144 | 0 | 9 | 8 | 1 | 0.004 | 0.0004 | 0.001 | 0 | 0.18 | 0.14 |
| `29a9106` | 2026-11-02 | 0/5 | 0.0142 | 0 | 9 | 8 | 1 | 0.007 | 0.0008 | 0.001 | 0 | 0.181 | 0.14 |
| `48375c8` | 2026-11-02 | 0/5 | 0.0139 | 0 | 9 | 8 | 1 | 0.006 | 0.0007 | 0.001 | 0 | 0.181 | 0.14 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0143 | 0 | 9 | 8 | 1 | 0.008 | 0.0009 | 0.001 | 0 | 0.181 | 0.14 |
| `b706282` | 2026-11-02 | 5/5 | 0.0407 | 0.0012 | 17 | 16 | 1 | 0.012 | 0.0007 | 0.001 | 0 | 0.556 | 0.313 |
| `e61af05` | 2026-11-03 | 5/5 | 0.0412 | 0.0013 | 17 | 16 | 1 | 0.011 | 0.0006 | 0.001 | 0 | 0.561 | 0.319 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0411 | 0.0013 | 17 | 16 | 1 | 0.011 | 0.0006 | 0.001 | 0 | 0.562 | 0.319 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0409 | 0.0012 | 17 | 16 | 1 | 0.012 | 0.0007 | 0.001 | 0 | 0.564 | 0.321 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0406 | 0.0012 | 17 | 16 | 1 | 0.008 | 0.0005 | 0.001 | 0 | 0.562 | 0.32 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0409 | 0.0014 | 17 | 16 | 1 | 0.012 | 0.0007 | 0.001 | 0 | 0.561 | 0.319 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0434 | 0.0012 | 17 | 16 | 1 | 0.011 | 0.0006 | 0.001 | 0 | 2.4 | 2.15 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0436 | 0.0012 | 17 | 16 | 1 | 0.011 | 0.0006 | 0.001 | 0 | 2.4 | 2.16 |
| `725d165` | 2026-11-10 | 3/3 | 0.0436 | 0.0012 | 17 | 16 | 1 | 0.011 | 0.0006 | 0.001 | 0 | 2.4 | 2.16 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.041 | 0.0013 | 17 | 16 | 1 | 0.007 | 0.0004 | 0.001 | 0 | 0.564 | 0.326 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0442 | 0.0013 | 20 | 19 | 1 | 0.012 | 0.0006 | 0.001 | 1 | 0.563 | 0.326 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0442 | 0.0013 | 20 | 19 | 1 | 0.012 | 0.0006 | 0.001 | 1 | 0.565 | 0.327 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0439 | 0.0012 | 20 | 19 | 1 | 0.012 | 0.0006 | 0.001 | 1 | 0.565 | 0.327 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0437 | 0.0012 | 20 | 19 | 1 | 0.011 | 0.0005 | 0.001 | 1 | 0.566 | 0.329 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0437 | 0.0012 | 20 | 19 | 1 | 0.011 | 0.0005 | 0.001 | 1 | 0.565 | 0.327 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0442 | 0.0012 | 20 | 19 | 1 | 0.01 | 0.0005 | 0.001 | 1 | 0.565 | 0.327 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0442 | 0.0012 | 20 | 19 | 1 | 0.01 | 0.0005 | 0.001 | 1 | 0.566 | 0.328 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0441 | 0.0012 | 20 | 19 | 1 | 0.014 | 0.0007 | 0.001 | 1 | 0.561 | 0.323 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0437 | 0.0012 | 20 | 19 | 1 | 0.014 | 0.0007 | 0.001 | 1 | 0.56 | 0.322 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0428 | 0.0013 | 20 | 19 | 1 | 0.012 | 0.0006 | 0.001 | 1 | 0.56 | 0.322 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0432 | 0.0012 | 20 | 19 | 1 | 0.007 | 0.0003 | 0.001 | 1 | 0.561 | 0.323 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0436 | 0.0013 | 20 | 19 | 1 | 0.013 | 0.0007 | 0.001 | 1 | 0.564 | 0.326 |
| `de79529` | 2026-12-20 | 3/3 | 0.0436 | 0.0013 | 20 | 19 | 1 | 0.013 | 0.0007 | 0.001 | 1 | 0.563 | 0.324 |

### `test_ac6_001_solicitud_nueva_sin_aprobacion_automatica`

| Campo | Valor |
| --- | --- |
| Salud | 65/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 124ae67 (2026-10-05 11:41:08) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC6-001] |
| Archivo de implementación | src/solicitudes/tests/test_validacion_de_solicitudes.py |
| Criterio de aceptación | AC6: Ninguna solicitud aprobada sin validador |
| Descripción del criterio | Ninguna solicitud debe aprobarse sola: toda reserva pasa por el validador. Una solicitud que nadie resolvió antes de su fecha vence sola: queda rechazada sin validador, con un motivo automático, sale de la bandeja del validador y se avisa al solicitante. |
| Descripción del caso de prueba | Solicitud nueva sin aprobación automática (confirmar que toda solicitud enviada queda pendiente, aunque no tenga competencia ni restricciones) |
| Nota | El envío del paso 3 es del asistente de US-02 y va en Ejecución porque es el comportamiento bajo prueba.<br><br>Ajuste de salud: El caso envía el paso 3 del asistente de US-02, porque el criterio es lo que pasa al enviar. De la revisión del horario en cada paso del asistente de US-02 (`d7a12ff`) y de los bloques por área de US-05 (`7770bef`) vienen `consultas_db` +20, `consultas_lectura` +20, `memoria_peak_mb` +213 KB, `memoria_final_mb` +50 KB, que no son de US-07. Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_80`, `memoria_final_mb:sum_70` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.043 | 0.0183 | 0.024 | 0.0271 | 0.024 | Mediana | 0.0433 | 63 |
| Verificación | 0.0011 | 0.001 | 0.0011 | 0.00114 | 0.0011 | Mediana | 0.0012 | 100 |
| Consultas DB | 43 | 20 | 24 | 27.1 | 24 | Mediana | 43 | 0 |
| Lectura | 40 | 17 | 21 | 24.1 | 21 | Mediana | 40 | 0 |
| Escritura | 3 | 3 | 3 | 3 | 3 | Mediana | 3 | 100 |
| T. DB total | 0.018 | 0.004 | 0.01 | 0.0107 | 0.01 | Mediana | 0.021 | 100 |
| T. DB prom. | 0.0004 | 0.0002 | 0.0004 | 0.000374 | 0.0004 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 17 | 3 | 5 | 6.95 | ≤2 | Absoluta | 17 | 0 |
| Mem. peak | 0.422 | 0.374 | 0.385 | 0.388 | 0.385 | Mediana | 0.422 | 69 |
| Mem. final | 0.0926 | 0.0587 | 0.0653 | 0.0681 | 0.0653 | Mediana | 0.0926 | 22 |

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
| `f6ba198` | 2026-10-03 | 0/5 | 0.0213 | 0.0004 | 23 | 20 | 3 | 0.006 | 0.0003 | 0.001 | 4 | 0.39 | 0.0741 |
| `c439918` | 2026-10-04 | 0/2 | 0.0227 | 0.0005 | 23 | 20 | 3 | 0.012 | 0.0005 | 0.001 | 4 | 0.389 | 0.0739 |
| `fb76168` | 2026-10-04 | 0/2 | 0.0217 | 0.0004 | 23 | 20 | 3 | 0.008 | 0.0003 | 0.001 | 4 | 0.39 | 0.0743 |
| `dc057b4` | 2026-10-04 | 0/5 | 0.0218 | 0.0004 | 23 | 20 | 3 | 0.003 | 0.0001 | 0.001 | 4 | 0.389 | 0.0736 |
| `23d383d` | 2026-10-04 | 0/5 | 0.0207 | 0.0005 | 23 | 20 | 3 | 0.005 | 0.0002 | 0.001 | 4 | 0.39 | 0.0748 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0.021 | 0.0004 | 23 | 20 | 3 | 0.004 | 0.0002 | 0.001 | 4 | 0.39 | 0.0744 |
| `78208b6` | 2026-10-05 | 0/5 | 0.0184 | 0.0011 | 20 | 17 | 3 | 0.004 | 0.0002 | 0.001 | 3 | 0.374 | 0.0593 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0187 | 0.001 | 20 | 17 | 3 | 0.007 | 0.0003 | 0.001 | 3 | 0.375 | 0.0599 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0186 | 0.0012 | 20 | 17 | 3 | 0.006 | 0.0003 | 0.001 | 3 | 0.375 | 0.0596 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0185 | 0.0011 | 20 | 17 | 3 | 0.005 | 0.0003 | 0.001 | 3 | 0.376 | 0.0603 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0184 | 0.0011 | 20 | 17 | 3 | 0.005 | 0.0003 | 0.001 | 3 | 0.375 | 0.0599 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0184 | 0.0011 | 20 | 17 | 3 | 0.005 | 0.0003 | 0.001 | 3 | 0.375 | 0.0596 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0183 | 0.0011 | 20 | 17 | 3 | 0.004 | 0.0002 | 0.001 | 3 | 0.374 | 0.0587 |
| `528b490` | 2026-10-06 | 3/3 | 0.0183 | 0.0011 | 20 | 17 | 3 | 0.004 | 0.0002 | 0.001 | 3 | 0.374 | 0.0587 |
| `45106e9` | 2026-10-09 | 3/3 | 0.0183 | 0.0011 | 20 | 17 | 3 | 0.004 | 0.0002 | 0.001 | 3 | 0.375 | 0.0594 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0183 | 0.0011 | 20 | 17 | 3 | 0.004 | 0.0002 | 0.001 | 3 | 0.376 | 0.06 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0183 | 0.0011 | 20 | 17 | 3 | 0.004 | 0.0002 | 0.001 | 3 | 0.374 | 0.059 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0183 | 0.0011 | 20 | 17 | 3 | 0.004 | 0.0002 | 0.001 | 3 | 0.375 | 0.0598 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0183 | 0.0011 | 20 | 17 | 3 | 0.004 | 0.0002 | 0.001 | 3 | 0.375 | 0.0592 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0185 | 0.0011 | 20 | 17 | 3 | 0.006 | 0.0003 | 0.001 | 3 | 0.374 | 0.059 |
| `2865189` | 2026-10-20 | 5/5 | 0.0212 | 0.0012 | 22 | 19 | 3 | 0.007 | 0.0003 | 0.001 | 4 | 0.377 | 0.0613 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0217 | 0.0012 | 22 | 19 | 3 | 0.01 | 0.0005 | 0.001 | 4 | 0.377 | 0.0612 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0237 | 0.0012 | 24 | 21 | 3 | 0.006 | 0.0003 | 0.001 | 5 | 0.385 | 0.0653 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0244 | 0.0012 | 24 | 21 | 3 | 0.012 | 0.0005 | 0.001 | 5 | 0.384 | 0.0641 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0239 | 0.0011 | 24 | 21 | 3 | 0.007 | 0.0003 | 0.001 | 5 | 0.384 | 0.0646 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0239 | 0.0011 | 24 | 21 | 3 | 0.007 | 0.0003 | 0.001 | 5 | 0.385 | 0.0659 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0239 | 0.0011 | 24 | 21 | 3 | 0.007 | 0.0003 | 0.001 | 5 | 0.385 | 0.0651 |
| `b706282` | 2026-11-02 | 5/5 | 0.0239 | 0.0012 | 24 | 21 | 3 | 0.01 | 0.0004 | 0.001 | 5 | 0.384 | 0.0642 |
| `e61af05` | 2026-11-03 | 5/5 | 0.0241 | 0.0012 | 24 | 21 | 3 | 0.012 | 0.0005 | 0.001 | 5 | 0.384 | 0.0644 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.024 | 0.0012 | 24 | 21 | 3 | 0.008 | 0.0003 | 0.001 | 5 | 0.384 | 0.065 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0246 | 0.0012 | 24 | 21 | 3 | 0.007 | 0.0003 | 0.001 | 5 | 0.384 | 0.0655 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0236 | 0.0012 | 24 | 21 | 3 | 0.007 | 0.0003 | 0.001 | 5 | 0.385 | 0.0659 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0332 | 0.0011 | 32 | 29 | 3 | 0.016 | 0.0005 | 0.001 | 10 | 0.396 | 0.0731 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0345 | 0.0012 | 32 | 29 | 3 | 0.016 | 0.0005 | 0.001 | 10 | 0.395 | 0.0722 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.033 | 0.0011 | 32 | 29 | 3 | 0.017 | 0.0005 | 0.001 | 10 | 0.395 | 0.0723 |
| `725d165` | 2026-11-10 | 3/3 | 0.033 | 0.0011 | 32 | 29 | 3 | 0.017 | 0.0005 | 0.001 | 10 | 0.395 | 0.0726 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0335 | 0.0012 | 32 | 29 | 3 | 0.017 | 0.0005 | 0.001 | 10 | 0.395 | 0.0727 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0332 | 0.0011 | 32 | 29 | 3 | 0.012 | 0.0004 | 0.001 | 10 | 0.395 | 0.0721 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0332 | 0.0011 | 32 | 29 | 3 | 0.012 | 0.0004 | 0.001 | 10 | 0.395 | 0.0722 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0343 | 0.0012 | 33 | 30 | 3 | 0.015 | 0.0005 | 0.001 | 10 | 0.397 | 0.0743 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0346 | 0.0012 | 33 | 30 | 3 | 0.017 | 0.0005 | 0.001 | 10 | 0.397 | 0.074 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0346 | 0.0012 | 33 | 30 | 3 | 0.017 | 0.0005 | 0.001 | 10 | 0.399 | 0.0759 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0341 | 0.0011 | 33 | 30 | 3 | 0.013 | 0.0004 | 0.001 | 10 | 0.398 | 0.075 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0341 | 0.0011 | 33 | 30 | 3 | 0.013 | 0.0004 | 0.001 | 10 | 0.397 | 0.0746 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0385 | 0.0011 | 37 | 34 | 3 | 0.019 | 0.0005 | 0.001 | 12 | 0.407 | 0.078 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.039 | 0.0011 | 37 | 34 | 3 | 0.021 | 0.0006 | 0.001 | 12 | 0.408 | 0.0789 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0378 | 0.0012 | 37 | 34 | 3 | 0.019 | 0.0005 | 0.001 | 12 | 0.408 | 0.0792 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0381 | 0.0012 | 37 | 34 | 3 | 0.02 | 0.0005 | 0.001 | 12 | 0.41 | 0.0811 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0433 | 0.0011 | 43 | 40 | 3 | 0.021 | 0.0005 | 0.001 | 17 | 0.422 | 0.0917 |
| `de79529` | 2026-12-20 | 3/3 | 0.043 | 0.0011 | 43 | 40 | 3 | 0.018 | 0.0004 | 0.001 | 17 | 0.422 | 0.0926 |

### `test_ac6_002_aprobacion_forzada_desde_el_envio`

| Campo | Valor |
| --- | --- |
| Salud | 66/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 78208b6 (2026-10-05 10:33:21) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC6-002] |
| Archivo de implementación | src/solicitudes/tests/test_validacion_de_solicitudes.py |
| Criterio de aceptación | AC6: Ninguna solicitud aprobada sin validador |
| Descripción del criterio | Ninguna solicitud debe aprobarse sola: toda reserva pasa por el validador. Una solicitud que nadie resolvió antes de su fecha vence sola: queda rechazada sin validador, con un motivo automático, sale de la bandeja del validador y se avisa al solicitante. |
| Descripción del caso de prueba | Aprobación forzada desde el envío (impedir que el solicitante registre una solicitud aprobada manipulando el formulario o enviando campos de estado) |
| Nota | Ajuste de salud: El caso envía el paso 3 del asistente de US-02, porque el criterio es lo que pasa al enviar. De la revisión del horario en cada paso del asistente de US-02 (`d7a12ff`) y de los bloques por área de US-05 (`7770bef`) vienen `consultas_db` +12, `consultas_lectura` +12, `memoria_peak_mb` +23 KB, que no son de US-07. Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0434 | 0.0185 | 0.0242 | 0.0272 | 0.0242 | Mediana | 0.0434 | 62 |
| Verificación | 0.0012 | 0.001 | 0.0011 | 0.00111 | 0.0011 | Mediana | 0.0013 | 100 |
| Consultas DB | 43 | 20 | 24 | 27 | 24 | Mediana | 43 | 0 |
| Lectura | 40 | 17 | 21 | 24 | 21 | Mediana | 40 | 0 |
| Escritura | 3 | 3 | 3 | 3 | 3 | Mediana | 3 | 100 |
| T. DB total | 0.016 | 0.004 | 0.0085 | 0.0101 | 0.0085 | Mediana | 0.02 | 100 |
| T. DB prom. | 0.0004 | 0.0002 | 0.0004 | 0.000373 | 0.0004 | Mediana | 0.0005 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 17 | 3 | 5 | 6.86 | ≤2 | Absoluta | 17 | 0 |
| Mem. peak | 0.422 | 0.374 | 0.385 | 0.389 | 0.385 | Mediana | 0.422 | 71 |
| Mem. final | 0.0914 | 0.0588 | 0.0657 | 0.0685 | 0.0657 | Mediana | 0.0921 | 29 |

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
| `f6ba198` | 2026-10-03 | 0/5 | 0.0213 | 0.0004 | 23 | 20 | 3 | 0.006 | 0.0003 | 0.001 | 4 | 0.391 | 0.0753 |
| `c439918` | 2026-10-04 | 0/2 | 0.0225 | 0.0005 | 23 | 20 | 3 | 0.008 | 0.0003 | 0.001 | 4 | 0.391 | 0.075 |
| `fb76168` | 2026-10-04 | 0/2 | 0.022 | 0.0005 | 23 | 20 | 3 | 0.008 | 0.0003 | 0.001 | 4 | 0.39 | 0.0745 |
| `dc057b4` | 2026-10-04 | 0/5 | 0.0209 | 0.0004 | 23 | 20 | 3 | 0.004 | 0.0002 | 0.001 | 4 | 0.39 | 0.0746 |
| `23d383d` | 2026-10-04 | 0/5 | 0.0216 | 0.0005 | 23 | 20 | 3 | 0.004 | 0.0002 | 0.001 | 4 | 0.391 | 0.075 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0.0217 | 0.0004 | 23 | 20 | 3 | 0.006 | 0.0003 | 0.001 | 4 | 0.39 | 0.0742 |
| `78208b6` | 2026-10-05 | 5/5 | 0.0188 | 0.0011 | 20 | 17 | 3 | 0.005 | 0.0003 | 0.001 | 3 | 0.374 | 0.0597 |
| `124ae67` | 2026-10-05 | 5/5 | 0.019 | 0.0012 | 20 | 17 | 3 | 0.007 | 0.0003 | 0.001 | 3 | 0.376 | 0.0605 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0185 | 0.0012 | 20 | 17 | 3 | 0.006 | 0.0003 | 0.001 | 3 | 0.376 | 0.0604 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0185 | 0.0011 | 20 | 17 | 3 | 0.005 | 0.0003 | 0.001 | 3 | 0.377 | 0.0611 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0185 | 0.0011 | 20 | 17 | 3 | 0.005 | 0.0003 | 0.001 | 3 | 0.376 | 0.0601 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0185 | 0.0011 | 20 | 17 | 3 | 0.005 | 0.0003 | 0.001 | 3 | 0.375 | 0.0601 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.019 | 0.001 | 20 | 17 | 3 | 0.006 | 0.0003 | 0.001 | 3 | 0.376 | 0.0601 |
| `528b490` | 2026-10-06 | 3/3 | 0.019 | 0.001 | 20 | 17 | 3 | 0.005 | 0.0003 | 0.001 | 3 | 0.376 | 0.0606 |
| `45106e9` | 2026-10-09 | 3/3 | 0.019 | 0.001 | 20 | 17 | 3 | 0.005 | 0.0003 | 0.001 | 3 | 0.376 | 0.06 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.019 | 0.001 | 20 | 17 | 3 | 0.005 | 0.0003 | 0.001 | 3 | 0.374 | 0.0589 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.019 | 0.001 | 20 | 17 | 3 | 0.005 | 0.0003 | 0.001 | 3 | 0.375 | 0.0598 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.019 | 0.001 | 20 | 17 | 3 | 0.005 | 0.0003 | 0.001 | 3 | 0.375 | 0.0591 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.019 | 0.001 | 20 | 17 | 3 | 0.005 | 0.0003 | 0.001 | 3 | 0.374 | 0.0588 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0194 | 0.0013 | 20 | 17 | 3 | 0.006 | 0.0003 | 0.001 | 3 | 0.375 | 0.0595 |
| `2865189` | 2026-10-20 | 5/5 | 0.0219 | 0.0011 | 22 | 19 | 3 | 0.009 | 0.0004 | 0.001 | 4 | 0.379 | 0.0627 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0216 | 0.0011 | 22 | 19 | 3 | 0.008 | 0.0004 | 0.001 | 4 | 0.379 | 0.062 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0238 | 0.0012 | 24 | 21 | 3 | 0.008 | 0.0003 | 0.001 | 5 | 0.385 | 0.0653 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0245 | 0.0012 | 24 | 21 | 3 | 0.008 | 0.0003 | 0.001 | 5 | 0.385 | 0.065 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0241 | 0.0011 | 24 | 21 | 3 | 0.007 | 0.0003 | 0.001 | 5 | 0.385 | 0.0656 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0236 | 0.0011 | 24 | 21 | 3 | 0.007 | 0.0003 | 0.001 | 5 | 0.385 | 0.0658 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0236 | 0.0011 | 24 | 21 | 3 | 0.007 | 0.0003 | 0.001 | 5 | 0.385 | 0.0657 |
| `b706282` | 2026-11-02 | 5/5 | 0.0238 | 0.0012 | 24 | 21 | 3 | 0.008 | 0.0003 | 0.001 | 5 | 0.385 | 0.0656 |
| `e61af05` | 2026-11-03 | 5/5 | 0.0232 | 0.0012 | 24 | 21 | 3 | 0.004 | 0.0002 | 0.001 | 5 | 0.385 | 0.0648 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0243 | 0.0011 | 24 | 21 | 3 | 0.01 | 0.0004 | 0.001 | 5 | 0.385 | 0.0663 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0247 | 0.0011 | 24 | 21 | 3 | 0.009 | 0.0004 | 0.001 | 5 | 0.385 | 0.0656 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0245 | 0.0011 | 24 | 21 | 3 | 0.009 | 0.0004 | 0.001 | 5 | 0.386 | 0.0663 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0337 | 0.0011 | 32 | 29 | 3 | 0.015 | 0.0005 | 0.001 | 10 | 0.396 | 0.0727 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0334 | 0.0011 | 32 | 29 | 3 | 0.012 | 0.0004 | 0.001 | 10 | 0.396 | 0.0728 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0339 | 0.0012 | 32 | 29 | 3 | 0.016 | 0.0005 | 0.001 | 10 | 0.396 | 0.0731 |
| `725d165` | 2026-11-10 | 3/3 | 0.0334 | 0.0011 | 32 | 29 | 3 | 0.016 | 0.0005 | 0.001 | 10 | 0.395 | 0.0726 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.034 | 0.0011 | 32 | 29 | 3 | 0.016 | 0.0005 | 0.001 | 10 | 0.395 | 0.0723 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0342 | 0.0011 | 32 | 29 | 3 | 0.015 | 0.0005 | 0.001 | 10 | 0.397 | 0.0742 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0342 | 0.0011 | 32 | 29 | 3 | 0.015 | 0.0005 | 0.001 | 10 | 0.396 | 0.0735 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0336 | 0.0011 | 33 | 30 | 3 | 0.012 | 0.0004 | 0.001 | 10 | 0.398 | 0.0747 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0345 | 0.0011 | 33 | 30 | 3 | 0.013 | 0.0004 | 0.001 | 10 | 0.399 | 0.076 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0341 | 0.0011 | 33 | 30 | 3 | 0.013 | 0.0004 | 0.001 | 10 | 0.399 | 0.0761 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0341 | 0.0011 | 33 | 30 | 3 | 0.013 | 0.0004 | 0.001 | 10 | 0.398 | 0.0753 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0341 | 0.0011 | 33 | 30 | 3 | 0.013 | 0.0004 | 0.001 | 10 | 0.399 | 0.076 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0387 | 0.0011 | 37 | 34 | 3 | 0.018 | 0.0005 | 0.001 | 12 | 0.41 | 0.0807 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0386 | 0.0012 | 37 | 34 | 3 | 0.02 | 0.0005 | 0.001 | 12 | 0.41 | 0.081 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0391 | 0.0012 | 37 | 34 | 3 | 0.018 | 0.0005 | 0.001 | 12 | 0.409 | 0.08 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0382 | 0.0011 | 37 | 34 | 3 | 0.017 | 0.0005 | 0.001 | 12 | 0.41 | 0.0806 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0434 | 0.0012 | 43 | 40 | 3 | 0.016 | 0.0004 | 0.001 | 17 | 0.422 | 0.0921 |
| `de79529` | 2026-12-20 | 3/3 | 0.0434 | 0.0012 | 43 | 40 | 3 | 0.016 | 0.0004 | 0.001 | 17 | 0.422 | 0.0914 |

### `test_ac6_003_solicitud_sin_resolver_al_llegar_su_fecha`

| Campo | Valor |
| --- | --- |
| Salud | 0/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | - |
| Repeticiones PASSED (última ejecución) | 0/2 |
| Caso de prueba | [AC6-003] |
| Archivo de implementación | src/solicitudes/tests/test_validacion_de_solicitudes.py |
| Criterio de aceptación | AC6: Ninguna solicitud aprobada sin validador |
| Descripción del criterio | Ninguna solicitud debe aprobarse sola: toda reserva pasa por el validador. Una solicitud que nadie resolvió antes de su fecha vence sola: queda rechazada sin validador, con un motivo automático, sale de la bandeja del validador y se avisa al solicitante. |
| Descripción del caso de prueba | Solicitud sin resolver al llegar su fecha (verificar que una solicitud que nadie resolvió no pasa a aprobada por el paso del tiempo, sino que vence: queda rechazada con un motivo automático y sale de la bandeja) |
| Nota | La solicitud que nadie resolvió vence sola al pasar su fecha (ADR-07-03). AC6 dice "antes de su fecha": la del mismo día ya no se puede aprobar (`resolver` rechaza `fecha <= hoy`), así que el caso la deja llegar a su fecha. El caso supone que el vencimiento corre en la tarea programada; si va en otra tarea, se cambia el paso de ejecución. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0073 | - | - | - | - | - | - | 0 |
| Verificación | 0.0025 | - | - | - | - | - | - | 0 |
| Consultas DB | 3 | - | - | - | - | - | - | 0 |
| Lectura | 3 | - | - | - | - | - | - | 0 |
| Escritura | 0 | - | - | - | - | - | - | 0 |
| T. DB total | 0.003 | - | - | - | - | - | - | 0 |
| T. DB prom. | 0.001 | - | - | - | - | - | - | 0 |
| Consulta lenta | 0.001 | - | - | - | - | - | - | 0 |
| Duplicadas (abs.) | 0 | - | - | - | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.13 | - | - | - | - | - | - | 0 |
| Mem. final | 0.0923 | - | - | - | - | - | - | 0 |

```text
AssertionError: La solicitud vencida sigue pendiente
```

#### Observaciones QA

| Prioridad | Comentario |
| --- | --- |
| Alta | Funcionalidad que el criterio exige y no está implementada: las solicitudes pendientes no vencen. Con el reloj fijado, las pendientes de ayer y de hoy siguen pendientes, y la de hoy sigue en la bandeja del validador; solo se pueden rechazar a mano.<br>Causa: ningún archivo de `src/` implementa el vencimiento. `recordar_confirmaciones` solo trabaja con las aceptadas, y `resolver` impide aprobar una solicitud con `fecha <= hoy`, pero no la rechaza.<br>Corrección: que la tarea programada rechace las pendientes cuya fecha llegó, con un motivo automático y sin validador, y las saque de la bandeja (ADR-07-03). Quien lo implemente escribe en el caso el texto literal del motivo; si va en otra tarea que `recordar_confirmaciones`, cambia el paso de Ejecución.<br>Impacto: AC6 no se cumple. Lo que sí se cumple es que ninguna solicitud se aprueba sola (aprobar una vencida responde `400`). |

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
| `78208b6` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00244 | 0.0013 |
| `124ae67` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00244 | 0.0013 |
| `73fdaab` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00244 | 0.0013 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00244 | 0.0013 |
| `c199a04` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00244 | 0.0013 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00244 | 0.0013 |
| `09db5d1` | 2026-10-06 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00244 | 0.0013 |
| `528b490` | 2026-10-06 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00244 | 0.0013 |
| `45106e9` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00244 | 0.0013 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00244 | 0.0013 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00244 | 0.0013 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00244 | 0.0013 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00244 | 0.0013 |
| `94b675a` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00244 | 0.0013 |
| `2865189` | 2026-10-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00244 | 0.0013 |
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00244 | 0.0013 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00244 | 0.0013 |
| `da01bef` | 2026-11-02 | 0/5 | 0.0069 | 0.0024 | 3 | 3 | 0 | 0.003 | 0.001 | 0.001 | 0 | 0.13 | 0.0931 |
| `29a9106` | 2026-11-02 | 0/5 | 0.0067 | 0.0025 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.13 | 0.0932 |
| `48375c8` | 2026-11-02 | 0/5 | 0.0067 | 0.0024 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.131 | 0.0934 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0068 | 0.0025 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.13 | 0.0934 |
| `b706282` | 2026-11-02 | 0/5 | 0.0067 | 0.0025 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.13 | 0.093 |
| `e61af05` | 2026-11-03 | 0/5 | 0.0069 | 0.0024 | 3 | 3 | 0 | 0.003 | 0.001 | 0.001 | 0 | 0.131 | 0.0936 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0.0066 | 0.0024 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.132 | 0.0947 |
| `be6edc7` | 2026-11-09 | 0/5 | 0.0068 | 0.0026 | 3 | 3 | 0 | 0.003 | 0.001 | 0.001 | 0 | 0.132 | 0.0946 |
| `561bba1` | 2026-11-09 | 0/5 | 0.0067 | 0.0025 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.131 | 0.0936 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0.0068 | 0.0025 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.131 | 0.0934 |
| `72ac1e6` | 2026-11-10 | 0/5 | 0.0088 | 0.0025 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 1.96 | 1.93 |
| `0190b2b` | 2026-11-10 | 0/5 | 0.009 | 0.0024 | 3 | 3 | 0 | 0.003 | 0.001 | 0.001 | 0 | 1.96 | 1.93 |
| `725d165` | 2026-11-10 | 0/2 | 0.0093 | 0.0025 | 3 | 3 | 0 | 0.003 | 0.001 | 0.001 | 0 | 1.96 | 1.93 |
| `9d2b77c` | 2026-11-10 | 0/5 | 0.0068 | 0.0024 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.132 | 0.095 |
| `fe9d8f1` | 2026-11-23 | 0/5 | 0.0069 | 0.0024 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.131 | 0.0938 |
| `50acfac` | 2026-11-23 | 0/2 | 0.007 | 0.0026 | 3 | 3 | 0 | 0.003 | 0.001 | 0.001 | 0 | 0.131 | 0.0937 |
| `63c714a` | 2026-12-10 | 0/5 | 0.0067 | 0.0025 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.131 | 0.0942 |
| `e6f50ac` | 2026-12-10 | 0/5 | 0.0069 | 0.0025 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.131 | 0.0939 |
| `287be7d` | 2026-12-10 | 0/5 | 0.0068 | 0.0024 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.131 | 0.0938 |
| `69c938b` | 2026-12-15 | 0/5 | 0.007 | 0.0025 | 3 | 3 | 0 | 0.003 | 0.001 | 0.001 | 0 | 0.131 | 0.0942 |
| `eed76db` | 2026-12-15 | 0/2 | 0.0069 | 0.0026 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.131 | 0.0942 |
| `7770bef` | 2026-12-15 | 0/5 | 0.0067 | 0.0024 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.127 | 0.0902 |
| `d9c19fc` | 2026-12-15 | 0/5 | 0.0066 | 0.0024 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.127 | 0.0902 |
| `0ee34aa` | 2026-12-20 | 0/5 | 0.0065 | 0.0025 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.127 | 0.0904 |
| `5f55e1f` | 2026-12-20 | 0/5 | 0.0069 | 0.0025 | 3 | 3 | 0 | 0.003 | 0.001 | 0.001 | 0 | 0.127 | 0.0903 |
| `758fc2d` | 2026-12-20 | 0/5 | 0.0067 | 0.0025 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.131 | 0.0936 |
| `de79529` | 2026-12-20 | 0/2 | 0.0073 | 0.0025 | 3 | 3 | 0 | 0.003 | 0.001 | 0.001 | 0 | 0.13 | 0.0923 |

### `test_ac6_004_aprobacion_por_un_rol_no_autorizado`

| Campo | Valor |
| --- | --- |
| Salud | 87/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 124ae67 (2026-10-05 11:41:08) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC6-004] |
| Archivo de implementación | src/solicitudes/tests/test_validacion_de_solicitudes.py |
| Criterio de aceptación | AC6: Ninguna solicitud aprobada sin validador |
| Descripción del criterio | Ninguna solicitud debe aprobarse sola: toda reserva pasa por el validador. Una solicitud que nadie resolvió antes de su fecha vence sola: queda rechazada sin validador, con un motivo automático, sale de la bandeja del validador y se avisa al solicitante. |
| Descripción del caso de prueba | Aprobación por un rol no autorizado (asegurar que solo un validador o un administrador puede aprobar, y que la acción de un solicitante o del personal de apoyo se rechaza) |
| Nota | Costo explicado: `consultas_lectura` +2 en `fe9d8f1` (US-08), porque cada `POST` a `resolver_solicitud` consulta los grupos de la cuenta dos veces. No lleva ajuste: es la lectura que elimina la corrección de la Observación QA de AC3-001, y descontarla ocultaría ese costo evitable. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0119 | 0.0097 | 0.0102 | 0.0107 | 0.0102 | Mediana | 0.0126 | 100 |
| Verificación | 0.0014 | 0.0012 | 0.0012 | 0.00125 | 0.0012 | Mediana | 0.0014 | 100 |
| Consultas DB | 8 | 6 | 6 | 6.6 | 6 | Mediana | 8 | 33 |
| Lectura | 8 | 6 | 6 | 6.6 | 6 | Mediana | 8 | 33 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.004 | 0 | 0.002 | 0.00277 | 0.002 | Mediana | 0.006 | 100 |
| T. DB prom. | 0.0005 | 0 | 0.0003 | 0.000402 | 0.0003 | Mediana | 0.0008 | 100 |
| Consulta lenta | 0.001 | 0 | 0.001 | 0.000977 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.149 | 0.145 | 0.147 | 0.275 | 0.147 | Mediana | 1.98 | 100 |
| Mem. final | 0.12 | 0.118 | 0.12 | 0.248 | 0.12 | Mediana | 1.95 | 100 |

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
| `78208b6` | 2026-10-05 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00439 | 0.00304 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0101 | 0.0012 | 6 | 6 | 0 | 0.002 | 0.0003 | 0.001 | 0 | 0.147 | 0.12 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0099 | 0.0012 | 6 | 6 | 0 | 0 | 0 | 0 | 0 | 0.147 | 0.12 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0102 | 0.0013 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 0 | 0.147 | 0.12 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0102 | 0.0013 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 0 | 0.147 | 0.12 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0102 | 0.0013 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 0 | 0.147 | 0.12 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0098 | 0.0012 | 6 | 6 | 0 | 0.002 | 0.0003 | 0.001 | 0 | 0.147 | 0.121 |
| `528b490` | 2026-10-06 | 3/3 | 0.0098 | 0.0012 | 6 | 6 | 0 | 0.002 | 0.0003 | 0.001 | 0 | 0.147 | 0.12 |
| `45106e9` | 2026-10-09 | 3/3 | 0.0098 | 0.0012 | 6 | 6 | 0 | 0.002 | 0.0003 | 0.001 | 0 | 0.147 | 0.12 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0098 | 0.0012 | 6 | 6 | 0 | 0.002 | 0.0003 | 0.001 | 0 | 0.147 | 0.12 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0098 | 0.0012 | 6 | 6 | 0 | 0.002 | 0.0003 | 0.001 | 0 | 0.147 | 0.12 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0098 | 0.0012 | 6 | 6 | 0 | 0.002 | 0.0003 | 0.001 | 0 | 0.147 | 0.12 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0098 | 0.0012 | 6 | 6 | 0 | 0.002 | 0.0003 | 0.001 | 0 | 0.147 | 0.12 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0101 | 0.0012 | 6 | 6 | 0 | 0.001 | 0.0002 | 0.001 | 0 | 0.147 | 0.12 |
| `2865189` | 2026-10-20 | 5/5 | 0.0102 | 0.0012 | 6 | 6 | 0 | 0.002 | 0.0003 | 0.001 | 0 | 0.147 | 0.12 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0101 | 0.0012 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 0 | 0.147 | 0.12 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0101 | 0.0013 | 6 | 6 | 0 | 0.001 | 0.0002 | 0.001 | 0 | 0.148 | 0.121 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0103 | 0.0014 | 6 | 6 | 0 | 0.002 | 0.0003 | 0.001 | 0 | 0.147 | 0.12 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0099 | 0.0012 | 6 | 6 | 0 | 0.002 | 0.0003 | 0.001 | 0 | 0.147 | 0.12 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0099 | 0.0012 | 6 | 6 | 0 | 0.002 | 0.0003 | 0.001 | 0 | 0.147 | 0.12 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0097 | 0.0012 | 6 | 6 | 0 | 0.002 | 0.0003 | 0.001 | 0 | 0.147 | 0.12 |
| `b706282` | 2026-11-02 | 5/5 | 0.0101 | 0.0013 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 0 | 0.147 | 0.12 |
| `e61af05` | 2026-11-03 | 3/3 | 0.0101 | 0.0013 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 0 | 0.147 | 0.119 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.01 | 0.0013 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 0 | 0.147 | 0.12 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.01 | 0.0013 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 0 | 0.147 | 0.119 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0097 | 0.0012 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 0 | 0.145 | 0.118 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0102 | 0.0012 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 0 | 0.146 | 0.118 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0126 | 0.0012 | 6 | 6 | 0 | 0.002 | 0.0003 | 0.001 | 0 | 1.98 | 1.95 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0122 | 0.0012 | 6 | 6 | 0 | 0.002 | 0.0003 | 0.001 | 0 | 1.98 | 1.95 |
| `725d165` | 2026-11-10 | 3/3 | 0.0122 | 0.0012 | 6 | 6 | 0 | 0.002 | 0.0003 | 0.001 | 0 | 1.98 | 1.95 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0102 | 0.0013 | 6 | 6 | 0 | 0.002 | 0.0003 | 0.001 | 0 | 0.146 | 0.119 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0118 | 0.0013 | 8 | 8 | 0 | 0.005 | 0.0006 | 0.001 | 0 | 0.149 | 0.119 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0118 | 0.0013 | 8 | 8 | 0 | 0.005 | 0.0006 | 0.001 | 0 | 0.149 | 0.12 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0119 | 0.0013 | 8 | 8 | 0 | 0.006 | 0.0008 | 0.001 | 0 | 0.15 | 0.12 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0116 | 0.0012 | 8 | 8 | 0 | 0.003 | 0.0004 | 0.001 | 0 | 0.15 | 0.121 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0116 | 0.0012 | 8 | 8 | 0 | 0.003 | 0.0004 | 0.001 | 0 | 0.149 | 0.12 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0118 | 0.0012 | 8 | 8 | 0 | 0.002 | 0.0003 | 0.001 | 0 | 0.15 | 0.12 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0118 | 0.0012 | 8 | 8 | 0 | 0.002 | 0.0003 | 0.001 | 0 | 0.15 | 0.12 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0117 | 0.0012 | 8 | 8 | 0 | 0.005 | 0.0006 | 0.001 | 0 | 0.149 | 0.12 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0118 | 0.0012 | 8 | 8 | 0 | 0.005 | 0.0006 | 0.001 | 0 | 0.149 | 0.119 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0113 | 0.0013 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 0 | 0.149 | 0.12 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0121 | 0.0013 | 8 | 8 | 0 | 0.003 | 0.0004 | 0.001 | 0 | 0.149 | 0.12 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0119 | 0.0014 | 8 | 8 | 0 | 0.005 | 0.0006 | 0.001 | 0 | 0.15 | 0.12 |
| `de79529` | 2026-12-20 | 3/3 | 0.0119 | 0.0014 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 0 | 0.149 | 0.12 |

### `test_ac6_005_aviso_de_la_solicitud_vencida`

| Campo | Valor |
| --- | --- |
| Salud | 0/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | - |
| Repeticiones PASSED (última ejecución) | 0/2 |
| Caso de prueba | [AC6-005] |
| Archivo de implementación | src/solicitudes/tests/test_validacion_de_solicitudes.py |
| Criterio de aceptación | AC6: Ninguna solicitud aprobada sin validador |
| Descripción del criterio | Ninguna solicitud debe aprobarse sola: toda reserva pasa por el validador. Una solicitud que nadie resolvió antes de su fecha vence sola: queda rechazada sin validador, con un motivo automático, sale de la bandeja del validador y se avisa al solicitante. |
| Descripción del caso de prueba | Aviso de la solicitud vencida (comprobar que, cuando una solicitud vence sin resolverse, el solicitante recibe un correo con el motivo, y nadie más) |
| Nota | La solicitud vencida se rechaza sola con un motivo automático (ADR-07-03). Quien implemente el vencimiento escribe aquí el texto literal del motivo. El caso supone que lo hace la tarea que corre cada hora; si el vencimiento va en otra tarea, se cambia el paso de ejecución. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0035 | - | - | - | - | - | - | 0 |
| Verificación | 0.0004 | - | - | - | - | - | - | 0 |
| Consultas DB | 2 | - | - | - | - | - | - | 0 |
| Lectura | 2 | - | - | - | - | - | - | 0 |
| Escritura | 0 | - | - | - | - | - | - | 0 |
| T. DB total | 0.002 | - | - | - | - | - | - | 0 |
| T. DB prom. | 0.001 | - | - | - | - | - | - | 0 |
| Consulta lenta | 0.001 | - | - | - | - | - | - | 0 |
| Duplicadas (abs.) | 0 | - | - | - | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.0804 | - | - | - | - | - | - | 0 |
| Mem. final | 0.0328 | - | - | - | - | - | - | 0 |

```text
AssertionError: No se avisó la solicitud vencida
```

#### Observaciones QA

| Prioridad | Comentario |
| --- | --- |
| Alta | Funcionalidad que el criterio exige y no está implementada: cuando una solicitud vence sin resolverse, el solicitante no recibe ningún correo, porque el vencimiento no existe.<br>Causa: la de AC6-003, ningún archivo de `src/` implementa el vencimiento.<br>Corrección: al vencer cada solicitud, enviar al solicitante un correo con el motivo automático guardado, con la misma tarea de AC6-003.<br>Impacto: el solicitante no se entera de que su solicitud no se atendió. |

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
| `78208b6` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00244 | 0.0013 |
| `124ae67` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00244 | 0.0013 |
| `73fdaab` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00244 | 0.0013 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00244 | 0.0013 |
| `c199a04` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00244 | 0.0013 |
| `9e699cd` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00244 | 0.0013 |
| `09db5d1` | 2026-10-06 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00244 | 0.0013 |
| `528b490` | 2026-10-06 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00244 | 0.0013 |
| `45106e9` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00244 | 0.0013 |
| `27d62e3` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00244 | 0.0013 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00244 | 0.0013 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00244 | 0.0013 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00244 | 0.0013 |
| `94b675a` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00244 | 0.0013 |
| `2865189` | 2026-10-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00244 | 0.0013 |
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00244 | 0.0013 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00244 | 0.0013 |
| `da01bef` | 2026-11-02 | 0/5 | 0.0034 | 0.0004 | 2 | 2 | 0 | 0.002 | 0.001 | 0.001 | 0 | 0.0786 | 0.033 |
| `29a9106` | 2026-11-02 | 0/5 | 0.0031 | 0.0003 | 2 | 2 | 0 | 0.002 | 0.001 | 0.001 | 0 | 0.0802 | 0.0339 |
| `48375c8` | 2026-11-02 | 0/5 | 0.0033 | 0.0003 | 2 | 2 | 0 | 0.002 | 0.001 | 0.001 | 0 | 0.0801 | 0.0338 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0034 | 0.0004 | 2 | 2 | 0 | 0.002 | 0.001 | 0.001 | 0 | 0.0802 | 0.0338 |
| `b706282` | 2026-11-02 | 0/5 | 0.0033 | 0.0003 | 2 | 2 | 0 | 0.002 | 0.001 | 0.001 | 0 | 0.0799 | 0.0336 |
| `e61af05` | 2026-11-03 | 0/5 | 0.0034 | 0.0004 | 2 | 2 | 0 | 0.002 | 0.001 | 0.001 | 0 | 0.0799 | 0.0336 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0.0033 | 0.0004 | 2 | 2 | 0 | 0.002 | 0.001 | 0.001 | 0 | 0.0803 | 0.034 |
| `be6edc7` | 2026-11-09 | 0/5 | 0.0033 | 0.0004 | 2 | 2 | 0 | 0.002 | 0.001 | 0.001 | 0 | 0.081 | 0.0345 |
| `561bba1` | 2026-11-09 | 0/5 | 0.0033 | 0.0003 | 2 | 2 | 0 | 0.002 | 0.001 | 0.001 | 0 | 0.0808 | 0.0345 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0.0033 | 0.0004 | 2 | 2 | 0 | 0.002 | 0.001 | 0.001 | 0 | 0.0808 | 0.0344 |
| `72ac1e6` | 2026-11-10 | 0/5 | 0.0032 | 0.0003 | 2 | 2 | 0 | 0.002 | 0.001 | 0.001 | 0 | 0.0803 | 0.0338 |
| `0190b2b` | 2026-11-10 | 0/5 | 0.0033 | 0.0003 | 2 | 2 | 0 | 0.002 | 0.001 | 0.001 | 0 | 0.0802 | 0.0339 |
| `725d165` | 2026-11-10 | 0/2 | 0.0036 | 0.0003 | 2 | 2 | 0 | 0.002 | 0.001 | 0.001 | 0 | 0.0807 | 0.0343 |
| `9d2b77c` | 2026-11-10 | 0/5 | 0.0032 | 0.0004 | 2 | 2 | 0 | 0.002 | 0.001 | 0.001 | 0 | 0.0811 | 0.0347 |
| `fe9d8f1` | 2026-11-23 | 0/5 | 0.0033 | 0.0004 | 2 | 2 | 0 | 0.002 | 0.001 | 0.001 | 0 | 0.0804 | 0.0339 |
| `50acfac` | 2026-11-23 | 0/2 | 0.0035 | 0.0004 | 2 | 2 | 0 | 0.002 | 0.001 | 0.001 | 0 | 0.0808 | 0.0345 |
| `63c714a` | 2026-12-10 | 0/5 | 0.0033 | 0.0004 | 2 | 2 | 0 | 0.002 | 0.001 | 0.001 | 0 | 0.0806 | 0.0341 |
| `e6f50ac` | 2026-12-10 | 0/5 | 0.0033 | 0.0004 | 2 | 2 | 0 | 0.002 | 0.001 | 0.001 | 0 | 0.0807 | 0.0343 |
| `287be7d` | 2026-12-10 | 0/5 | 0.0035 | 0.0004 | 2 | 2 | 0 | 0.002 | 0.001 | 0.001 | 0 | 0.0807 | 0.0341 |
| `69c938b` | 2026-12-15 | 0/5 | 0.0033 | 0.0004 | 2 | 2 | 0 | 0.002 | 0.001 | 0.001 | 0 | 0.0806 | 0.0341 |
| `eed76db` | 2026-12-15 | 0/2 | 0.0037 | 0.0004 | 2 | 2 | 0 | 0.002 | 0.001 | 0.001 | 0 | 0.0806 | 0.0342 |
| `7770bef` | 2026-12-15 | 0/5 | 0.0033 | 0.0004 | 2 | 2 | 0 | 0.002 | 0.001 | 0.001 | 0 | 0.077 | 0.0306 |
| `d9c19fc` | 2026-12-15 | 0/5 | 0.0032 | 0.0003 | 2 | 2 | 0 | 0.002 | 0.001 | 0.001 | 0 | 0.0769 | 0.0306 |
| `0ee34aa` | 2026-12-20 | 0/5 | 0.0034 | 0.0004 | 2 | 2 | 0 | 0.002 | 0.001 | 0.001 | 0 | 0.0771 | 0.0307 |
| `5f55e1f` | 2026-12-20 | 0/5 | 0.0033 | 0.0004 | 2 | 2 | 0 | 0.002 | 0.001 | 0.001 | 0 | 0.0772 | 0.0309 |
| `758fc2d` | 2026-12-20 | 0/5 | 0.0034 | 0.0003 | 2 | 2 | 0 | 0.002 | 0.001 | 0.001 | 0 | 0.0798 | 0.0323 |
| `de79529` | 2026-12-20 | 0/2 | 0.0035 | 0.0004 | 2 | 2 | 0 | 0.002 | 0.001 | 0.001 | 0 | 0.0804 | 0.0328 |
