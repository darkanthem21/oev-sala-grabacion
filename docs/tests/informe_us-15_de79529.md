# Informe de salud de métricas

| Campo | Valor |
| --- | --- |
| Historia de usuario | US-15: Checkout de constancia |
| Último commit | de79529 |
| Criterios de aceptación | 8 |
| Fecha del último commit | 2026-12-20 02:55:57 |
| Ejecución de sus tests | 2026-12-21 02:12:32 |
| Tests incluidos | 34 |
| Commits analizados | 66 |
| Referencia de puntuación | Mediana |
| Informe generado | 21-12-2026, 2:16:48 a. m. |

---

## Resumen general de los tests

| Campo | Valor |
| --- | --- |
| Salud global | 76/100 |
| Omitidos | 0 |
| Excluidos por etiqueta | 0 |
| Sin ejecuciones | 0 |

### Consultas duplicadas (top 10)

| # | Test | Duplicadas | Score | Máx. hist. |
| --- | --- | --- | --- | --- |
| 1 | test_ac3_001_observaciones_y_fotografia | 18 | 0 | 18 |
| 2 | test_ac2_004_respuestas_manipuladas | 9 | 13 | 9 |
| 3 | test_ac2_005_item_incumplido_sin_antecedentes | 9 | 13 | 9 |
| 4 | test_ac3_002_archivo_que_no_es_imagen_valida | 8 | 25 | 8 |
| 5 | test_ac2_002_items_sin_marcar | 6 | 50 | 6 |
| 6 | test_ac3_003_imagen_que_excede_el_tamano | 6 | 50 | 6 |
| 7 | test_ac6_004_reserva_de_varios_bloques_con_ausencia | 6 | 50 | 6 |
| 8 | test_ac2_001_envio_con_todos_los_items | 4 | 75 | 4 |
| 9 | test_ac4_001_registro_asociado_al_bloque | 4 | 75 | 4 |
| 10 | test_ac6_001_ausencia_registrada_como_inasistencia | 4 | 75 | 4 |

### Observaciones QA (top 5)

| Test | Prioridad | Comentario |
| --- | --- | --- |
| ac6_001_ausencia_registrada_como_inasistencia | Alta | Defecto real en `main` (`d9c19fc`): la ausencia marcada en el check-out no cuenta como inasistencia. La vista guarda `Checkout.asistio=False` y muestra "Inasistencia registrada. No se requiere revisión de la sala.", pero la reserva no aparece en `Solicitud.objects.inasistencias()` y el historial del solicitante sigue diciendo "Confirmada".<br>Causa: `inasistencias()` (`solicitudes/models.py`) solo cuenta las reservas aceptadas que quedaron sin confirmar y las canceladas en la misma semana (su docstring dice "el check-out no anota ausencias"), y `estado_clave` no mira el check-out.<br>Corrección: que `inasistencias()` incluya las reservas con algún check-out `asistio=False`, contadas una vez por reserva, y que `estado_clave` lo refleje.<br>Impacto: una ausencia comprobada en la sala no llega a las sanciones de US-10 y US-12 (ADR-G-05). El dato no se pierde: `Checkout.asistio` queda guardado y se cuenta cuando se corrija. La misma corrección resuelve AC6-003 y AC6-004. |
| ac6_003_inasistencia_considerada_para_sancionar | Alta | Defecto real en `main` (`d9c19fc`): la inasistencia registrada por el check-out no aparece en la columna «Inasistencias» de la pestaña Sanciones del administrador.<br>Causa: la pestaña Sanciones (`historial_personas`) y el detalle de la persona (`detalle_de`) usan el mismo criterio de `inasistencias()`, que no cuenta los check-outs con `asistio=False`.<br>Corrección: la de AC6-001, contar en `inasistencias()` las reservas con check-out de ausencia.<br>Impacto: el administrador sanciona sin ver las ausencias comprobadas. El caso solo corre en PostgreSQL, porque la vista usa `ArraySubquery`. |
| ac6_004_reserva_de_varios_bloques_con_ausencia | Alta | Defecto real en `main` (`d9c19fc`): una reserva de dos bloques con la ausencia marcada en los dos registra los dos check-outs con `asistio=False`, pero cuenta 0 inasistencias en vez de 1.<br>Causa: la de AC6-001, `inasistencias()` no lee los check-outs.<br>Corrección: la de AC6-001, contando la reserva una sola vez aunque tenga varios check-outs de ausencia.<br>Impacto: el mismo de AC6-001; al corregirlo hay que cuidar que una reserva de varios bloques no cuente varias inasistencias. |
| ac2_001_envio_con_todos_los_items | Baja | Costo evitable desde `72ac1e6` hasta hoy: cada envío completo del check-out pasa de 19 a 31 sentencias. Escribe una fila por pregunta (9 `INSERT` con el listado inicial, más si el administrador agrega preguntas), anida una transacción y repite lecturas.<br>Causa: `guardar_reporte` (`uso/checkout/services.py`) hace un `RespuestaCheckout.objects.create` por pregunta (línea 56) y está decorada con `@transaction.atomic` (línea 10) dentro de la transacción de la vista; la vista lee el `Checkout` dos veces y llama dos veces a `buscar`.<br>Corrección: `bulk_create` para las respuestas, quitar el `@transaction.atomic` interno y reutilizar el registro leído al inicio. La segunda lectura con `select_for_update` protege de envíos simultáneos y se queda.<br>Impacto: guardar las respuestas por pregunta es lo que pide AC4-004; lo evitable es la forma. El costo deja de crecer con el listado. |
| ac3_001_observaciones_y_fotografia | Baja | Defecto real en `main` (`d9c19fc`): con observaciones finales de menos de 10 caracteres, el formulario responde "Asegúrese de que este valor tenga al menos 10 carácter(es) (tiene2).", el mensaje por defecto de Django: trata de usted, mientras el resto del check-out tutea, y le falta el espacio en "(tiene2)".<br>Causa: el campo `observaciones` del formulario del check-out no define su propio `error_messages["min_length"]`; la misma regla en la observación de un incumplimiento sí tiene el suyo ("Describe el incumplimiento con al menos 10 caracteres.").<br>Corrección: dar al campo un mensaje propio, tuteando, y actualizar el literal de AC3-001 en el `.md` y en el `.py` en el mismo pull request (ADR-G-14).<br>Impacto: solo de redacción. |

### Evolución de ejecuciones por commit

| Commit | Fecha | Ejecutados |
| --- | --- | --- |
| `e940d8f` | 2026-08-31 | 34 |
| `53e9928` | 2026-09-08 | 34 |
| `f357707` | 2026-09-08 | 34 |
| `02652a7` | 2026-09-08 | 34 |
| `52134d7` | 2026-09-08 | 34 |
| `236d796` | 2026-09-08 | 34 |
| `812240f` | 2026-09-22 | 34 |
| `ee7f036` | 2026-09-22 | 34 |
| `47e7649` | 2026-09-22 | 34 |
| `435667d` | 2026-09-26 | 34 |
| `ca284f5` | 2026-09-26 | 34 |
| `7bb0010` | 2026-09-28 | 34 |
| `945a7bd` | 2026-09-28 | 34 |
| `283a6c6` | 2026-09-29 | 34 |
| `56b1819` | 2026-10-02 | 34 |
| `aacc396` | 2026-10-02 | 34 |
| `f6ba198` | 2026-10-03 | 34 |
| `c439918` | 2026-10-04 | 34 |
| `fb76168` | 2026-10-04 | 34 |
| `dc057b4` | 2026-10-04 | 34 |
| `23d383d` | 2026-10-04 | 34 |
| `b7b9a84` | 2026-10-04 | 34 |
| `78208b6` | 2026-10-05 | 34 |
| `124ae67` | 2026-10-05 | 34 |
| `73fdaab` | 2026-10-05 | 34 |
| `4ce86c7` | 2026-10-05 | 34 |
| `c199a04` | 2026-10-05 | 34 |
| `9e699cd` | 2026-10-05 | 34 |
| `09db5d1` | 2026-10-06 | 34 |
| `528b490` | 2026-10-06 | 34 |
| `45106e9` | 2026-10-09 | 34 |
| `27d62e3` | 2026-10-09 | 34 |
| `f8fdf0a` | 2026-10-09 | 34 |
| `5f0ab22` | 2026-10-09 | 34 |
| `5980ffd` | 2026-10-09 | 34 |
| `94b675a` | 2026-10-09 | 34 |
| `2865189` | 2026-10-20 | 34 |
| `0036d3b` | 2026-10-30 | 34 |
| `8d11c4c` | 2026-11-02 | 34 |
| `da01bef` | 2026-11-02 | 34 |
| `29a9106` | 2026-11-02 | 34 |
| `48375c8` | 2026-11-02 | 34 |
| `b906a21` | 2026-11-02 | 34 |
| `b706282` | 2026-11-02 | 34 |
| `e61af05` | 2026-11-03 | 34 |
| `2aa7fc9` | 2026-11-09 | 34 |
| `be6edc7` | 2026-11-09 | 34 |
| `561bba1` | 2026-11-09 | 34 |
| `d7a12ff` | 2026-11-09 | 34 |
| `72ac1e6` | 2026-11-10 | 34 |
| `0190b2b` | 2026-11-10 | 34 |
| `725d165` | 2026-11-10 | 34 |
| `9d2b77c` | 2026-11-10 | 34 |
| `fe9d8f1` | 2026-11-23 | 34 |
| `50acfac` | 2026-11-23 | 34 |
| `63c714a` | 2026-12-10 | 34 |
| `e6f50ac` | 2026-12-10 | 34 |
| `287be7d` | 2026-12-10 | 34 |
| `69c938b` | 2026-12-15 | 34 |
| `eed76db` | 2026-12-15 | 34 |
| `7770bef` | 2026-12-15 | 34 |
| `d9c19fc` | 2026-12-15 | 34 |
| `0ee34aa` | 2026-12-20 | 34 |
| `5f55e1f` | 2026-12-20 | 34 |
| `758fc2d` | 2026-12-20 | 34 |
| `de79529` | 2026-12-20 | 34 |

---

## Detalle por test

### `test_ac1_001_checklist_al_terminar_el_bloque`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 72ac1e6 (2026-11-10 13:28:52) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC1-001] |
| Archivo de implementación | src/uso/checkout/tests/test_checkout_de_constancia.py |
| Criterio de aceptación | AC1: Checklist por bloque finalizado |
| Descripción del criterio | El sistema debe ofrecer un checklist de check-out por cada bloque finalizado, con los ítems: asistencia, limpieza, sin daños, sin faltantes y puntualidad. Esos son los ítems del listado inicial; el administrador puede cambiarlos después y el contenido del listado queda bajo su responsabilidad. |
| Descripción del caso de prueba | Checklist disponible al terminar el bloque (confirmar que el bloque de una reserva aprobada o confirmada ofrece su check-out en cuanto termina y presenta el checklist) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0218 | 0.0218 | 0.0225 | 0.0224 | 0.0225 | Mediana | 0.023 | 100 |
| Verificación | 0.0003 | 0.0003 | 0.0003 | 0.0003 | 0.0003 | Mediana | 0.0003 | 100 |
| Consultas DB | 6 | 6 | 6 | 6 | 6 | Mediana | 6 | 100 |
| Lectura | 6 | 6 | 6 | 6 | 6 | Mediana | 6 | 100 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.004 | 0.004 | 0.004 | 0.00435 | 0.004 | Mediana | 0.005 | 100 |
| T. DB prom. | 0.0007 | 0.0007 | 0.0007 | 0.000735 | 0.0007 | Mediana | 0.0008 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.362 | 0.357 | 0.361 | 0.361 | 0.361 | Mediana | 0.362 | 100 |
| Mem. final | 0.335 | 0.33 | 0.334 | 0.334 | 0.334 | Mediana | 0.335 | 100 |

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
| `0036d3b` | 2026-10-30 | 0/5 | 0.0484 | 0.0009 | 8 | 7 | 1 | 0.005 | 0.0006 | 0.001 | 0 | 1.04 | 1.01 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0486 | 0.0009 | 8 | 7 | 1 | 0.005 | 0.0006 | 0.001 | 0 | 1.04 | 1.01 |
| `da01bef` | 2026-11-02 | 0/5 | 0.0481 | 0.0009 | 8 | 7 | 1 | 0.004 | 0.0005 | 0.001 | 0 | 1.04 | 1.01 |
| `29a9106` | 2026-11-02 | 0/5 | 0.0483 | 0.0009 | 8 | 7 | 1 | 0.005 | 0.0006 | 0.001 | 0 | 1.04 | 1.01 |
| `48375c8` | 2026-11-02 | 0/5 | 0.0478 | 0.0009 | 8 | 7 | 1 | 0.005 | 0.0006 | 0.001 | 0 | 1.04 | 1.01 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0485 | 0.0009 | 8 | 7 | 1 | 0.006 | 0.0008 | 0.001 | 0 | 1.04 | 1.01 |
| `b706282` | 2026-11-02 | 0/5 | 0.0488 | 0.0009 | 8 | 7 | 1 | 0.005 | 0.0006 | 0.001 | 0 | 1.04 | 1.01 |
| `e61af05` | 2026-11-03 | 0/5 | 0.049 | 0.0009 | 8 | 7 | 1 | 0.005 | 0.0006 | 0.001 | 0 | 1.05 | 1.02 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0.0482 | 0.0009 | 8 | 7 | 1 | 0.005 | 0.0006 | 0.001 | 0 | 1.05 | 1.02 |
| `be6edc7` | 2026-11-09 | 0/5 | 0.0489 | 0.0009 | 8 | 7 | 1 | 0.004 | 0.0005 | 0.001 | 0 | 1.05 | 1.02 |
| `561bba1` | 2026-11-09 | 0/5 | 0.0506 | 0.0009 | 8 | 7 | 1 | 0.005 | 0.0006 | 0.001 | 0 | 2.89 | 2.85 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0.0511 | 0.0009 | 8 | 7 | 1 | 0.005 | 0.0006 | 0.001 | 0 | 2.89 | 2.85 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.023 | 0.0003 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 0 | 0.357 | 0.33 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0226 | 0.0003 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 0 | 0.361 | 0.334 |
| `725d165` | 2026-11-10 | 3/3 | 0.0226 | 0.0003 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 0 | 0.361 | 0.334 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0222 | 0.0003 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 0 | 0.362 | 0.335 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.022 | 0.0003 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 0 | 0.362 | 0.335 |
| `50acfac` | 2026-11-23 | 3/3 | 0.022 | 0.0003 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 0 | 0.361 | 0.334 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0229 | 0.0003 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 0 | 0.361 | 0.334 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0229 | 0.0003 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 0 | 0.361 | 0.334 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0229 | 0.0003 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 0 | 0.361 | 0.334 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0225 | 0.0003 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.001 | 0 | 0.361 | 0.334 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0225 | 0.0003 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.001 | 0 | 0.361 | 0.334 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0224 | 0.0003 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.001 | 0 | 0.361 | 0.334 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.022 | 0.0003 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.001 | 0 | 0.361 | 0.334 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0225 | 0.0003 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.001 | 0 | 0.36 | 0.333 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0225 | 0.0003 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.001 | 0 | 0.359 | 0.332 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0218 | 0.0003 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 0 | 0.361 | 0.334 |
| `de79529` | 2026-12-20 | 3/3 | 0.0218 | 0.0003 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 0 | 0.362 | 0.335 |

### `test_ac1_002_items_exigidos_en_el_checklist`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 72ac1e6 (2026-11-10 13:28:52) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC1-002] |
| Archivo de implementación | src/uso/checkout/tests/test_checkout_de_constancia.py |
| Criterio de aceptación | AC1: Checklist por bloque finalizado |
| Descripción del criterio | El sistema debe ofrecer un checklist de check-out por cada bloque finalizado, con los ítems: asistencia, limpieza, sin daños, sin faltantes y puntualidad. Esos son los ítems del listado inicial; el administrador puede cambiarlos después y el contenido del listado queda bajo su responsabilidad. |
| Descripción del caso de prueba | Ítems exigidos en el checklist (verificar que el listado inicial incluye asistencia, limpieza, ausencia de daños, ausencia de faltantes y puntualidad, cada uno identificable y accesible) |
| Nota | El checklist es configurable: estas preguntas son las del listado por defecto (`listado_inicial`). La asistencia se pregunta antes del listado, en su propio paso. Si el administrador cambia el listado, los ítems quedan bajo su responsabilidad (ADR-15-04). |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.065 | 0.0643 | 0.0653 | 0.0656 | 0.0653 | Mediana | 0.067 | 100 |
| Verificación | 0.0003 | 0.0003 | 0.0003 | 0.0003 | 0.0003 | Mediana | 0.0003 | 100 |
| Consultas DB | 19 | 19 | 19 | 19 | 19 | Mediana | 19 | 100 |
| Lectura | 18 | 18 | 18 | 18 | 18 | Mediana | 18 | 100 |
| Escritura | 1 | 1 | 1 | 1 | 1 | Mediana | 1 | 100 |
| T. DB total | 0.008 | 0.008 | 0.01 | 0.00982 | 0.01 | Mediana | 0.011 | 100 |
| T. DB prom. | 0.0004 | 0.0004 | 0.0005 | 0.000512 | 0.0005 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 3 | 3 | 3 | 3 | ≤2 | Absoluta | 3 | 88 |
| Mem. peak | 1.34 | 1.34 | 1.34 | 1.34 | 1.34 | Mediana | 1.35 | 100 |
| Mem. final | 0.535 | 0.527 | 0.533 | 0.533 | 0.533 | Mediana | 0.535 | 100 |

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
| `0036d3b` | 2026-10-30 | 0/5 | 0.0901 | 0.0007 | 20 | 19 | 1 | 0.01 | 0.0005 | 0.001 | 3 | 1.82 | 0.543 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0899 | 0.0007 | 20 | 19 | 1 | 0.012 | 0.0006 | 0.001 | 3 | 1.81 | 0.542 |
| `da01bef` | 2026-11-02 | 0/5 | 0.0898 | 0.0007 | 20 | 19 | 1 | 0.011 | 0.0005 | 0.001 | 3 | 1.81 | 0.542 |
| `29a9106` | 2026-11-02 | 0/5 | 0.0897 | 0.0006 | 20 | 19 | 1 | 0.01 | 0.0005 | 0.001 | 3 | 1.82 | 0.543 |
| `48375c8` | 2026-11-02 | 0/5 | 0.089 | 0.0007 | 20 | 19 | 1 | 0.011 | 0.0005 | 0.001 | 3 | 1.82 | 0.543 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0888 | 0.0007 | 20 | 19 | 1 | 0.012 | 0.0006 | 0.001 | 3 | 1.82 | 0.543 |
| `b706282` | 2026-11-02 | 0/5 | 0.0889 | 0.0007 | 20 | 19 | 1 | 0.009 | 0.0005 | 0.001 | 3 | 1.82 | 0.542 |
| `e61af05` | 2026-11-03 | 0/5 | 0.0902 | 0.0007 | 20 | 19 | 1 | 0.01 | 0.0005 | 0.001 | 3 | 1.84 | 0.553 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0.0887 | 0.0007 | 20 | 19 | 1 | 0.01 | 0.0005 | 0.001 | 3 | 1.83 | 0.551 |
| `be6edc7` | 2026-11-09 | 0/5 | 0.0893 | 0.0007 | 20 | 19 | 1 | 0.01 | 0.0005 | 0.001 | 3 | 1.84 | 0.554 |
| `561bba1` | 2026-11-09 | 0/5 | 0.0922 | 0.0006 | 20 | 19 | 1 | 0.012 | 0.0006 | 0.001 | 3 | 3.67 | 2.39 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0.0927 | 0.0007 | 20 | 19 | 1 | 0.009 | 0.0005 | 0.001 | 3 | 3.67 | 2.39 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0665 | 0.0003 | 19 | 18 | 1 | 0.01 | 0.0005 | 0.001 | 3 | 1.34 | 0.527 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0666 | 0.0003 | 19 | 18 | 1 | 0.011 | 0.0006 | 0.001 | 3 | 1.34 | 0.533 |
| `725d165` | 2026-11-10 | 3/3 | 0.0663 | 0.0003 | 19 | 18 | 1 | 0.011 | 0.0006 | 0.001 | 3 | 1.34 | 0.533 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0655 | 0.0003 | 19 | 18 | 1 | 0.01 | 0.0005 | 0.001 | 3 | 1.34 | 0.533 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0653 | 0.0003 | 19 | 18 | 1 | 0.01 | 0.0005 | 0.001 | 3 | 1.35 | 0.535 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0653 | 0.0003 | 19 | 18 | 1 | 0.01 | 0.0005 | 0.001 | 3 | 1.34 | 0.533 |
| `63c714a` | 2026-12-10 | 5/5 | 0.067 | 0.0003 | 19 | 18 | 1 | 0.01 | 0.0005 | 0.001 | 3 | 1.34 | 0.534 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.067 | 0.0003 | 19 | 18 | 1 | 0.01 | 0.0005 | 0.001 | 3 | 1.34 | 0.533 |
| `287be7d` | 2026-12-10 | 3/3 | 0.067 | 0.0003 | 19 | 18 | 1 | 0.009 | 0.0005 | 0.001 | 3 | 1.34 | 0.534 |
| `69c938b` | 2026-12-15 | 5/5 | 0.065 | 0.0003 | 19 | 18 | 1 | 0.011 | 0.0006 | 0.001 | 3 | 1.34 | 0.533 |
| `eed76db` | 2026-12-15 | 3/3 | 0.065 | 0.0003 | 19 | 18 | 1 | 0.01 | 0.0005 | 0.001 | 3 | 1.34 | 0.533 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0643 | 0.0003 | 19 | 18 | 1 | 0.011 | 0.0006 | 0.001 | 3 | 1.34 | 0.534 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0649 | 0.0003 | 19 | 18 | 1 | 0.01 | 0.0005 | 0.001 | 3 | 1.34 | 0.531 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0649 | 0.0003 | 19 | 18 | 1 | 0.009 | 0.0005 | 0.001 | 3 | 1.34 | 0.533 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0649 | 0.0003 | 19 | 18 | 1 | 0.009 | 0.0005 | 0.001 | 3 | 1.34 | 0.534 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.065 | 0.0003 | 19 | 18 | 1 | 0.008 | 0.0004 | 0.001 | 3 | 1.35 | 0.535 |
| `de79529` | 2026-12-20 | 3/3 | 0.065 | 0.0003 | 19 | 18 | 1 | 0.008 | 0.0004 | 0.001 | 3 | 1.34 | 0.535 |

### `test_ac1_003_bloque_aun_no_terminado`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 0036d3b (2026-10-30 12:12:44) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC1-003] |
| Archivo de implementación | src/uso/checkout/tests/test_checkout_de_constancia.py |
| Criterio de aceptación | AC1: Checklist por bloque finalizado |
| Descripción del criterio | El sistema debe ofrecer un checklist de check-out por cada bloque finalizado, con los ítems: asistencia, limpieza, sin daños, sin faltantes y puntualidad. Esos son los ítems del listado inicial; el administrador puede cambiarlos después y el contenido del listado queda bajo su responsabilidad. |
| Descripción del caso de prueba | Bloque aún no terminado (asegurar que no se puede abrir ni enviar el check-out de un bloque antes de su hora de término, aunque se use la dirección directa) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.016 | 0.0153 | 0.016 | 0.0161 | 0.016 | Mediana | 0.0182 | 100 |
| Verificación | 0.001 | 0.0009 | 0.001 | 0.00099 | 0.001 | Mediana | 0.001 | 100 |
| Consultas DB | 10 | 10 | 10 | 10 | 10 | Mediana | 10 | 100 |
| Lectura | 10 | 10 | 10 | 10 | 10 | Mediana | 10 | 100 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.004 | 0.004 | 0.004 | 0.00452 | 0.004 | Mediana | 0.006 | 100 |
| T. DB prom. | 0.0004 | 0.0004 | 0.0004 | 0.000452 | 0.0004 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.238 | 0.232 | 0.236 | 0.362 | 0.236 | Mediana | 2.07 | 100 |
| Mem. final | 0.171 | 0.168 | 0.17 | 0.296 | 0.17 | Mediana | 2 | 100 |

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
| `0036d3b` | 2026-10-30 | 5/5 | 0.0153 | 0.001 | 10 | 10 | 0 | 0.004 | 0.0004 | 0.001 | 0 | 0.232 | 0.168 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0159 | 0.001 | 10 | 10 | 0 | 0.004 | 0.0004 | 0.001 | 0 | 0.233 | 0.169 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0159 | 0.0009 | 10 | 10 | 0 | 0.004 | 0.0004 | 0.001 | 0 | 0.236 | 0.17 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0155 | 0.001 | 10 | 10 | 0 | 0.005 | 0.0005 | 0.001 | 0 | 0.236 | 0.169 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0155 | 0.001 | 10 | 10 | 0 | 0.005 | 0.0005 | 0.001 | 0 | 0.236 | 0.169 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0155 | 0.001 | 10 | 10 | 0 | 0.005 | 0.0005 | 0.001 | 0 | 0.237 | 0.17 |
| `b706282` | 2026-11-02 | 5/5 | 0.0155 | 0.0009 | 10 | 10 | 0 | 0.005 | 0.0005 | 0.001 | 0 | 0.236 | 0.169 |
| `e61af05` | 2026-11-03 | 3/3 | 0.0155 | 0.0009 | 10 | 10 | 0 | 0.005 | 0.0005 | 0.001 | 0 | 0.235 | 0.169 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0156 | 0.001 | 10 | 10 | 0 | 0.004 | 0.0004 | 0.001 | 0 | 0.236 | 0.169 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0156 | 0.001 | 10 | 10 | 0 | 0.004 | 0.0004 | 0.001 | 0 | 0.235 | 0.168 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0179 | 0.001 | 10 | 10 | 0 | 0.004 | 0.0004 | 0.001 | 0 | 2.07 | 2 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0182 | 0.001 | 10 | 10 | 0 | 0.005 | 0.0005 | 0.001 | 0 | 2.07 | 2 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0163 | 0.001 | 10 | 10 | 0 | 0.005 | 0.0005 | 0.001 | 0 | 0.235 | 0.169 |
| `0190b2b` | 2026-11-10 | 3/3 | 0.0163 | 0.001 | 10 | 10 | 0 | 0.005 | 0.0005 | 0.001 | 0 | 0.234 | 0.168 |
| `725d165` | 2026-11-10 | 3/3 | 0.016 | 0.001 | 10 | 10 | 0 | 0.005 | 0.0005 | 0.001 | 0 | 0.235 | 0.169 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0163 | 0.001 | 10 | 10 | 0 | 0.006 | 0.0006 | 0.001 | 0 | 0.237 | 0.17 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0163 | 0.001 | 10 | 10 | 0 | 0.005 | 0.0005 | 0.001 | 0 | 0.237 | 0.17 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0161 | 0.001 | 10 | 10 | 0 | 0.005 | 0.0005 | 0.001 | 0 | 0.237 | 0.17 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0165 | 0.001 | 10 | 10 | 0 | 0.004 | 0.0004 | 0.001 | 0 | 0.237 | 0.17 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0165 | 0.001 | 10 | 10 | 0 | 0.004 | 0.0004 | 0.001 | 0 | 0.237 | 0.171 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0165 | 0.001 | 10 | 10 | 0 | 0.004 | 0.0004 | 0.001 | 0 | 0.236 | 0.17 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0163 | 0.001 | 10 | 10 | 0 | 0.004 | 0.0004 | 0.001 | 0 | 0.237 | 0.17 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0163 | 0.001 | 10 | 10 | 0 | 0.004 | 0.0004 | 0.001 | 0 | 0.236 | 0.169 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0159 | 0.001 | 10 | 10 | 0 | 0.005 | 0.0005 | 0.001 | 0 | 0.236 | 0.169 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0157 | 0.001 | 10 | 10 | 0 | 0.004 | 0.0004 | 0.001 | 0 | 0.237 | 0.17 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0161 | 0.001 | 10 | 10 | 0 | 0.004 | 0.0004 | 0.001 | 0 | 0.237 | 0.17 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0161 | 0.001 | 10 | 10 | 0 | 0.004 | 0.0004 | 0.001 | 0 | 0.236 | 0.169 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.016 | 0.001 | 10 | 10 | 0 | 0.005 | 0.0005 | 0.001 | 0 | 0.237 | 0.17 |
| `de79529` | 2026-12-20 | 3/3 | 0.016 | 0.001 | 10 | 10 | 0 | 0.004 | 0.0004 | 0.001 | 0 | 0.238 | 0.171 |

### `test_ac1_004_bloque_que_no_corresponde_revisar`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | da01bef (2026-11-02 11:00:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC1-004] |
| Archivo de implementación | src/uso/checkout/tests/test_checkout_de_constancia.py |
| Criterio de aceptación | AC1: Checklist por bloque finalizado |
| Descripción del criterio | El sistema debe ofrecer un checklist de check-out por cada bloque finalizado, con los ítems: asistencia, limpieza, sin daños, sin faltantes y puntualidad. Esos son los ítems del listado inicial; el administrador puede cambiarlos después y el contenido del listado queda bajo su responsabilidad. |
| Descripción del caso de prueba | Bloque que no corresponde revisar (impedir el check-out de bloques de reservas canceladas, no confirmadas o pendientes, y de un código de bloque inexistente) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0325 | 0.0314 | 0.0325 | 0.0324 | 0.0325 | Mediana | 0.0344 | 100 |
| Verificación | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| Consultas DB | 26 | 26 | 26 | 26 | 26 | Mediana | 26 | 100 |
| Lectura | 26 | 26 | 26 | 26 | 26 | Mediana | 26 | 100 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.012 | 0.008 | 0.011 | 0.0114 | 0.011 | Mediana | 0.016 | 100 |
| T. DB prom. | 0.0005 | 0.0003 | 0.0004 | 0.000444 | 0.0004 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.334 | 0.331 | 0.334 | 0.469 | 0.334 | Mediana | 2.17 | 100 |
| Mem. final | 0.242 | 0.24 | 0.242 | 0.378 | 0.242 | Mediana | 2.07 | 100 |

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
| `0036d3b` | 2026-10-30 | 0/5 | 0.0676 | 0.0004 | 29 | 28 | 1 | 0.012 | 0.0004 | 0.001 | 0 | 1.1 | 1.02 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0685 | 0.0003 | 29 | 28 | 1 | 0.016 | 0.0006 | 0.001 | 0 | 1.1 | 1.02 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0314 | 0 | 26 | 26 | 0 | 0.011 | 0.0004 | 0.001 | 0 | 0.332 | 0.242 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0317 | 0 | 26 | 26 | 0 | 0.011 | 0.0004 | 0.001 | 0 | 0.333 | 0.243 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0317 | 0 | 26 | 26 | 0 | 0.011 | 0.0004 | 0.001 | 0 | 0.332 | 0.241 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0317 | 0 | 26 | 26 | 0 | 0.011 | 0.0004 | 0.001 | 0 | 0.333 | 0.242 |
| `b706282` | 2026-11-02 | 5/5 | 0.0326 | 0 | 26 | 26 | 0 | 0.011 | 0.0004 | 0.001 | 0 | 0.334 | 0.242 |
| `e61af05` | 2026-11-03 | 3/3 | 0.0326 | 0 | 26 | 26 | 0 | 0.011 | 0.0004 | 0.001 | 0 | 0.334 | 0.242 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0314 | 0 | 26 | 26 | 0 | 0.01 | 0.0004 | 0.001 | 0 | 0.333 | 0.242 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0314 | 0 | 26 | 26 | 0 | 0.01 | 0.0004 | 0.001 | 0 | 0.332 | 0.242 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0343 | 0 | 26 | 26 | 0 | 0.012 | 0.0005 | 0.001 | 0 | 2.17 | 2.07 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0344 | 0 | 26 | 26 | 0 | 0.012 | 0.0005 | 0.001 | 0 | 2.17 | 2.07 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0329 | 0 | 26 | 26 | 0 | 0.016 | 0.0006 | 0.001 | 0 | 0.331 | 0.24 |
| `0190b2b` | 2026-11-10 | 3/3 | 0.0329 | 0 | 26 | 26 | 0 | 0.016 | 0.0006 | 0.001 | 0 | 0.332 | 0.241 |
| `725d165` | 2026-11-10 | 3/3 | 0.0317 | 0 | 26 | 26 | 0 | 0.01 | 0.0004 | 0.001 | 0 | 0.332 | 0.241 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0328 | 0 | 26 | 26 | 0 | 0.013 | 0.0005 | 0.001 | 0 | 0.336 | 0.244 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0314 | 0 | 26 | 26 | 0 | 0.012 | 0.0005 | 0.001 | 0 | 0.335 | 0.243 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0314 | 0 | 26 | 26 | 0 | 0.01 | 0.0004 | 0.001 | 0 | 0.334 | 0.241 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0331 | 0 | 26 | 26 | 0 | 0.012 | 0.0005 | 0.001 | 0 | 0.335 | 0.242 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0331 | 0 | 26 | 26 | 0 | 0.012 | 0.0005 | 0.001 | 0 | 0.334 | 0.242 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0331 | 0 | 26 | 26 | 0 | 0.012 | 0.0005 | 0.001 | 0 | 0.335 | 0.242 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0322 | 0 | 26 | 26 | 0 | 0.01 | 0.0004 | 0.001 | 0 | 0.335 | 0.242 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0322 | 0 | 26 | 26 | 0 | 0.01 | 0.0004 | 0.001 | 0 | 0.335 | 0.243 |
| `7770bef` | 2026-12-15 | 5/5 | 0.032 | 0 | 26 | 26 | 0 | 0.012 | 0.0005 | 0.001 | 0 | 0.333 | 0.241 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0323 | 0 | 26 | 26 | 0 | 0.011 | 0.0004 | 0.001 | 0 | 0.333 | 0.24 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0327 | 0 | 26 | 26 | 0 | 0.008 | 0.0003 | 0.001 | 0 | 0.335 | 0.242 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0327 | 0 | 26 | 26 | 0 | 0.008 | 0.0003 | 0.001 | 0 | 0.334 | 0.242 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0328 | 0 | 26 | 26 | 0 | 0.013 | 0.0005 | 0.001 | 0 | 0.335 | 0.242 |
| `de79529` | 2026-12-20 | 3/3 | 0.0325 | 0 | 26 | 26 | 0 | 0.012 | 0.0005 | 0.001 | 0 | 0.334 | 0.242 |

### `test_ac1_005_checkout_restringido_al_personal_de_apoyo`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 0036d3b (2026-10-30 12:12:44) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC1-005] |
| Archivo de implementación | src/uso/checkout/tests/test_checkout_de_constancia.py |
| Criterio de aceptación | AC1: Checklist por bloque finalizado |
| Descripción del criterio | El sistema debe ofrecer un checklist de check-out por cada bloque finalizado, con los ítems: asistencia, limpieza, sin daños, sin faltantes y puntualidad. Esos son los ítems del listado inicial; el administrador puede cambiarlos después y el contenido del listado queda bajo su responsabilidad. |
| Descripción del caso de prueba | Check-out restringido al personal de apoyo (impedir que usuarios sin sesión o sin el rol Personal de apoyo abran el checklist o lo envíen) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0167 | 0.0162 | 0.017 | 0.017 | 0.017 | Mediana | 0.0193 | 100 |
| Verificación | 0.0007 | 0.0006 | 0.0007 | 0.000686 | 0.0007 | Mediana | 0.0007 | 100 |
| Consultas DB | 12 | 12 | 12 | 12 | 12 | Mediana | 12 | 100 |
| Lectura | 12 | 12 | 12 | 12 | 12 | Mediana | 12 | 100 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.005 | 0.001 | 0.005 | 0.00497 | 0.005 | Mediana | 0.007 | 100 |
| T. DB prom. | 0.0004 | 0.0001 | 0.0004 | 0.00041 | 0.0004 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.197 | 0.194 | 0.196 | 0.322 | 0.196 | Mediana | 2.03 | 100 |
| Mem. final | 0.154 | 0.151 | 0.154 | 0.28 | 0.154 | Mediana | 1.99 | 100 |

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
| `0036d3b` | 2026-10-30 | 5/5 | 0.0169 | 0.0006 | 12 | 12 | 0 | 0.007 | 0.0006 | 0.001 | 0 | 0.195 | 0.152 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0168 | 0.0007 | 12 | 12 | 0 | 0.006 | 0.0005 | 0.001 | 0 | 0.196 | 0.153 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0167 | 0.0007 | 12 | 12 | 0 | 0.002 | 0.0002 | 0.001 | 0 | 0.197 | 0.153 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0168 | 0.0007 | 12 | 12 | 0 | 0.006 | 0.0005 | 0.001 | 0 | 0.196 | 0.152 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0168 | 0.0007 | 12 | 12 | 0 | 0.006 | 0.0005 | 0.001 | 0 | 0.195 | 0.152 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0168 | 0.0007 | 12 | 12 | 0 | 0.006 | 0.0005 | 0.001 | 0 | 0.196 | 0.153 |
| `b706282` | 2026-11-02 | 5/5 | 0.0162 | 0.0007 | 12 | 12 | 0 | 0.005 | 0.0004 | 0.001 | 0 | 0.197 | 0.153 |
| `e61af05` | 2026-11-03 | 3/3 | 0.0162 | 0.0007 | 12 | 12 | 0 | 0.005 | 0.0004 | 0.001 | 0 | 0.196 | 0.153 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0164 | 0.0007 | 12 | 12 | 0 | 0.004 | 0.0003 | 0.001 | 0 | 0.196 | 0.153 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0164 | 0.0007 | 12 | 12 | 0 | 0.001 | 0.0001 | 0.001 | 0 | 0.195 | 0.153 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0188 | 0.0007 | 12 | 12 | 0 | 0.005 | 0.0004 | 0.001 | 0 | 2.03 | 1.99 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0193 | 0.0007 | 12 | 12 | 0 | 0.007 | 0.0006 | 0.001 | 0 | 2.03 | 1.99 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.017 | 0.0007 | 12 | 12 | 0 | 0.004 | 0.0003 | 0.001 | 0 | 0.194 | 0.151 |
| `0190b2b` | 2026-11-10 | 3/3 | 0.017 | 0.0007 | 12 | 12 | 0 | 0.004 | 0.0003 | 0.001 | 0 | 0.195 | 0.152 |
| `725d165` | 2026-11-10 | 3/3 | 0.017 | 0.0007 | 12 | 12 | 0 | 0.004 | 0.0003 | 0.001 | 0 | 0.194 | 0.152 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0166 | 0.0007 | 12 | 12 | 0 | 0.005 | 0.0004 | 0.001 | 0 | 0.197 | 0.155 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0165 | 0.0007 | 12 | 12 | 0 | 0.004 | 0.0003 | 0.001 | 0 | 0.197 | 0.155 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0165 | 0.0007 | 12 | 12 | 0 | 0.004 | 0.0003 | 0.001 | 0 | 0.196 | 0.154 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0172 | 0.0006 | 12 | 12 | 0 | 0.006 | 0.0005 | 0.001 | 0 | 0.197 | 0.154 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0172 | 0.0006 | 12 | 12 | 0 | 0.001 | 0.0001 | 0.001 | 0 | 0.197 | 0.155 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0172 | 0.0006 | 12 | 12 | 0 | 0.001 | 0.0001 | 0.001 | 0 | 0.196 | 0.154 |
| `69c938b` | 2026-12-15 | 5/5 | 0.017 | 0.0007 | 12 | 12 | 0 | 0.007 | 0.0006 | 0.001 | 0 | 0.197 | 0.155 |
| `eed76db` | 2026-12-15 | 3/3 | 0.017 | 0.0007 | 12 | 12 | 0 | 0.007 | 0.0006 | 0.001 | 0 | 0.197 | 0.155 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0173 | 0.0007 | 12 | 12 | 0 | 0.007 | 0.0006 | 0.001 | 0 | 0.196 | 0.154 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.017 | 0.0007 | 12 | 12 | 0 | 0.007 | 0.0006 | 0.001 | 0 | 0.197 | 0.154 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0171 | 0.0007 | 12 | 12 | 0 | 0.006 | 0.0005 | 0.001 | 0 | 0.196 | 0.154 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0171 | 0.0007 | 12 | 12 | 0 | 0.006 | 0.0005 | 0.001 | 0 | 0.195 | 0.153 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0171 | 0.0007 | 12 | 12 | 0 | 0.006 | 0.0005 | 0.001 | 0 | 0.197 | 0.155 |
| `de79529` | 2026-12-20 | 3/3 | 0.0167 | 0.0007 | 12 | 12 | 0 | 0.005 | 0.0004 | 0.001 | 0 | 0.197 | 0.154 |

### `test_ac2_001_envio_con_todos_los_items`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 72ac1e6 (2026-11-10 13:28:52) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC2-001] |
| Archivo de implementación | src/uso/checkout/tests/test_checkout_de_constancia.py |
| Criterio de aceptación | AC2: Ítems obligatorios marcados |
| Descripción del criterio | El formulario no debe poder enviarse con ítems obligatorios del checklist sin marcar. |
| Descripción del caso de prueba | Envío con todos los ítems respondidos (confirmar que el formulario se acepta cuando todos los ítems obligatorios están marcados) |
| Nota | El envío sigue la redirección a la lista del día (US-14) para leer el aviso, que se muestra en la página siguiente. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0395 | 0.0395 | 0.0403 | 0.0403 | 0.0403 | Mediana | 0.041 | 100 |
| Verificación | 0.0038 | 0.0036 | 0.0038 | 0.00383 | 0.0038 | Mediana | 0.0041 | 100 |
| Consultas DB | 29 | 29 | 29 | 29 | 29 | Mediana | 29 | 100 |
| Lectura | 19 | 19 | 19 | 19 | 19 | Mediana | 19 | 100 |
| Escritura | 10 | 10 | 10 | 10 | 10 | Mediana | 10 | 100 |
| T. DB total | 0.009 | 0.008 | 0.01 | 0.0102 | 0.01 | Mediana | 0.012 | 100 |
| T. DB prom. | 0.0003 | 0.0003 | 0.0003 | 0.000341 | 0.0003 | Mediana | 0.0004 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 4 | 4 | 4 | 4 | ≤2 | Absoluta | 4 | 75 |
| Mem. peak | 0.632 | 0.63 | 0.631 | 0.631 | 0.631 | Mediana | 0.633 | 100 |
| Mem. final | 0.328 | 0.326 | 0.327 | 0.327 | 0.327 | Mediana | 0.328 | 100 |

#### Observaciones QA

| Prioridad | Comentario |
| --- | --- |
| Baja | Costo evitable desde `72ac1e6` hasta hoy: cada envío completo del check-out pasa de 19 a 31 sentencias. Escribe una fila por pregunta (9 `INSERT` con el listado inicial, más si el administrador agrega preguntas), anida una transacción y repite lecturas.<br>Causa: `guardar_reporte` (`uso/checkout/services.py`) hace un `RespuestaCheckout.objects.create` por pregunta (línea 56) y está decorada con `@transaction.atomic` (línea 10) dentro de la transacción de la vista; la vista lee el `Checkout` dos veces y llama dos veces a `buscar`.<br>Corrección: `bulk_create` para las respuestas, quitar el `@transaction.atomic` interno y reutilizar el registro leído al inicio. La segunda lectura con `select_for_update` protege de envíos simultáneos y se queda.<br>Impacto: guardar las respuestas por pregunta es lo que pide AC4-004; lo evitable es la forma. El costo deja de crecer con el listado. |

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
| `0036d3b` | 2026-10-30 | 0/5 | 0.0331 | 0.0029 | 19 | 18 | 1 | 0.009 | 0.0005 | 0.001 | 4 | 0.577 | 0.279 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0334 | 0.0029 | 19 | 18 | 1 | 0.008 | 0.0004 | 0.001 | 4 | 0.579 | 0.28 |
| `da01bef` | 2026-11-02 | 0/5 | 0.0334 | 0.0029 | 19 | 18 | 1 | 0.01 | 0.0005 | 0.001 | 4 | 0.581 | 0.282 |
| `29a9106` | 2026-11-02 | 0/5 | 0.0335 | 0.0028 | 19 | 18 | 1 | 0.009 | 0.0005 | 0.001 | 4 | 0.579 | 0.28 |
| `48375c8` | 2026-11-02 | 0/5 | 0.0334 | 0.0028 | 19 | 18 | 1 | 0.009 | 0.0005 | 0.001 | 4 | 0.582 | 0.282 |
| `b906a21` | 2026-11-02 | 0/2 | 0.034 | 0.0029 | 19 | 18 | 1 | 0.012 | 0.0006 | 0.001 | 4 | 0.581 | 0.282 |
| `b706282` | 2026-11-02 | 0/5 | 0.0334 | 0.0028 | 19 | 18 | 1 | 0.008 | 0.0004 | 0.001 | 4 | 0.581 | 0.283 |
| `e61af05` | 2026-11-03 | 0/5 | 0.0332 | 0.003 | 19 | 18 | 1 | 0.008 | 0.0004 | 0.001 | 4 | 0.581 | 0.289 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0.0334 | 0.003 | 19 | 18 | 1 | 0.008 | 0.0004 | 0.001 | 4 | 0.58 | 0.289 |
| `be6edc7` | 2026-11-09 | 0/5 | 0.0344 | 0.003 | 19 | 18 | 1 | 0.01 | 0.0005 | 0.001 | 4 | 0.579 | 0.29 |
| `561bba1` | 2026-11-09 | 0/5 | 0.0367 | 0.003 | 19 | 18 | 1 | 0.009 | 0.0005 | 0.001 | 4 | 2.41 | 2.12 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0.0364 | 0.003 | 19 | 18 | 1 | 0.008 | 0.0004 | 0.001 | 4 | 2.41 | 2.12 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0402 | 0.0038 | 29 | 19 | 10 | 0.01 | 0.0003 | 0.001 | 4 | 0.632 | 0.327 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.041 | 0.0039 | 29 | 19 | 10 | 0.012 | 0.0004 | 0.001 | 4 | 0.631 | 0.326 |
| `725d165` | 2026-11-10 | 3/3 | 0.041 | 0.0036 | 29 | 19 | 10 | 0.012 | 0.0004 | 0.001 | 4 | 0.631 | 0.327 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0405 | 0.0037 | 29 | 19 | 10 | 0.011 | 0.0004 | 0.001 | 4 | 0.632 | 0.328 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0402 | 0.0037 | 29 | 19 | 10 | 0.012 | 0.0004 | 0.001 | 4 | 0.631 | 0.327 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0398 | 0.0037 | 29 | 19 | 10 | 0.012 | 0.0004 | 0.001 | 4 | 0.63 | 0.326 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0408 | 0.0041 | 29 | 19 | 10 | 0.01 | 0.0003 | 0.001 | 4 | 0.632 | 0.327 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0408 | 0.0041 | 29 | 19 | 10 | 0.01 | 0.0003 | 0.001 | 4 | 0.631 | 0.327 |
| `287be7d` | 2026-12-10 | 5/5 | 0.0401 | 0.0038 | 29 | 19 | 10 | 0.011 | 0.0004 | 0.001 | 4 | 0.63 | 0.327 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0403 | 0.0039 | 29 | 19 | 10 | 0.009 | 0.0003 | 0.001 | 4 | 0.632 | 0.328 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0403 | 0.0039 | 29 | 19 | 10 | 0.009 | 0.0003 | 0.001 | 4 | 0.631 | 0.327 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0403 | 0.0039 | 29 | 19 | 10 | 0.01 | 0.0003 | 0.001 | 4 | 0.631 | 0.327 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0404 | 0.0036 | 29 | 19 | 10 | 0.011 | 0.0004 | 0.001 | 4 | 0.631 | 0.327 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0399 | 0.0039 | 29 | 19 | 10 | 0.008 | 0.0003 | 0.001 | 4 | 0.633 | 0.327 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0399 | 0.0039 | 29 | 19 | 10 | 0.008 | 0.0003 | 0.001 | 4 | 0.631 | 0.327 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0395 | 0.0038 | 29 | 19 | 10 | 0.009 | 0.0003 | 0.001 | 4 | 0.632 | 0.328 |
| `de79529` | 2026-12-20 | 3/3 | 0.0395 | 0.0038 | 29 | 19 | 10 | 0.009 | 0.0003 | 0.001 | 4 | 0.632 | 0.328 |

### `test_ac2_002_items_sin_marcar`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 0036d3b (2026-10-30 12:12:44) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC2-002] |
| Archivo de implementación | src/uso/checkout/tests/test_checkout_de_constancia.py |
| Criterio de aceptación | AC2: Ítems obligatorios marcados |
| Descripción del criterio | El formulario no debe poder enviarse con ítems obligatorios del checklist sin marcar. |
| Descripción del caso de prueba | Envío con ítems obligatorios sin marcar (asegurar que el servidor rechaza el formulario si falta cualquier ítem obligatorio, indicando cuáles, y no registra nada) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0869 | 0.0853 | 0.0895 | 0.0889 | 0.0895 | Mediana | 0.093 | 100 |
| Verificación | 0.0138 | 0.0094 | 0.0138 | 0.0121 | 0.0138 | Mediana | 0.0141 | 100 |
| Consultas DB | 24 | 24 | 24 | 24 | 24 | Mediana | 24 | 100 |
| Lectura | 24 | 24 | 24 | 24 | 24 | Mediana | 24 | 100 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.011 | 0.01 | 0.011 | 0.0108 | 0.011 | Mediana | 0.012 | 100 |
| T. DB prom. | 0.0005 | 0.0004 | 0.0005 | 0.000462 | 0.0005 | Mediana | 0.0005 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 6 | 6 | 6 | 6 | ≤2 | Absoluta | 6 | 50 |
| Mem. peak | 1.86 | 1.66 | 1.86 | 1.91 | 1.86 | Mediana | 3.51 | 100 |
| Mem. final | 1.75 | 1.59 | 1.75 | 1.81 | 1.75 | Mediana | 3.43 | 100 |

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
| `0036d3b` | 2026-10-30 | 5/5 | 0.09 | 0.0095 | 24 | 24 | 0 | 0.011 | 0.0005 | 0.001 | 6 | 1.66 | 1.59 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0897 | 0.0094 | 24 | 24 | 0 | 0.012 | 0.0005 | 0.001 | 6 | 1.66 | 1.59 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0901 | 0.0095 | 24 | 24 | 0 | 0.01 | 0.0004 | 0.001 | 6 | 1.66 | 1.59 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0903 | 0.0096 | 24 | 24 | 0 | 0.01 | 0.0004 | 0.001 | 6 | 1.66 | 1.59 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0903 | 0.0095 | 24 | 24 | 0 | 0.01 | 0.0004 | 0.001 | 6 | 1.66 | 1.59 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0895 | 0.0095 | 24 | 24 | 0 | 0.01 | 0.0004 | 0.001 | 6 | 1.66 | 1.59 |
| `b706282` | 2026-11-02 | 5/5 | 0.0914 | 0.0095 | 24 | 24 | 0 | 0.01 | 0.0004 | 0.001 | 6 | 1.66 | 1.59 |
| `e61af05` | 2026-11-03 | 5/5 | 0.0906 | 0.0097 | 24 | 24 | 0 | 0.011 | 0.0005 | 0.001 | 6 | 1.67 | 1.6 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0897 | 0.0097 | 24 | 24 | 0 | 0.01 | 0.0004 | 0.001 | 6 | 1.67 | 1.6 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0912 | 0.0097 | 24 | 24 | 0 | 0.01 | 0.0004 | 0.001 | 6 | 1.67 | 1.6 |
| `561bba1` | 2026-11-09 | 5/5 | 0.093 | 0.0097 | 24 | 24 | 0 | 0.011 | 0.0005 | 0.001 | 6 | 3.51 | 3.43 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0921 | 0.0097 | 24 | 24 | 0 | 0.011 | 0.0005 | 0.001 | 6 | 3.51 | 3.43 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0911 | 0.0136 | 24 | 24 | 0 | 0.011 | 0.0005 | 0.001 | 6 | 1.86 | 1.75 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.092 | 0.0139 | 24 | 24 | 0 | 0.012 | 0.0005 | 0.001 | 6 | 1.86 | 1.75 |
| `725d165` | 2026-11-10 | 3/3 | 0.0905 | 0.0138 | 24 | 24 | 0 | 0.012 | 0.0005 | 0.001 | 6 | 1.86 | 1.75 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.087 | 0.0137 | 24 | 24 | 0 | 0.012 | 0.0005 | 0.001 | 6 | 1.86 | 1.75 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0882 | 0.0141 | 24 | 24 | 0 | 0.011 | 0.0005 | 0.001 | 6 | 1.86 | 1.75 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0862 | 0.0138 | 24 | 24 | 0 | 0.011 | 0.0005 | 0.001 | 6 | 1.86 | 1.75 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0883 | 0.0141 | 24 | 24 | 0 | 0.01 | 0.0004 | 0.001 | 6 | 1.86 | 1.75 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0883 | 0.0141 | 24 | 24 | 0 | 0.01 | 0.0004 | 0.001 | 6 | 1.86 | 1.75 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0883 | 0.0141 | 24 | 24 | 0 | 0.01 | 0.0004 | 0.001 | 6 | 1.86 | 1.75 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0853 | 0.0139 | 24 | 24 | 0 | 0.011 | 0.0005 | 0.001 | 6 | 1.86 | 1.75 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0853 | 0.0139 | 24 | 24 | 0 | 0.011 | 0.0005 | 0.001 | 6 | 1.86 | 1.75 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0869 | 0.0138 | 24 | 24 | 0 | 0.011 | 0.0005 | 0.001 | 6 | 1.86 | 1.75 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0859 | 0.0138 | 24 | 24 | 0 | 0.01 | 0.0004 | 0.001 | 6 | 1.86 | 1.75 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.086 | 0.0138 | 24 | 24 | 0 | 0.011 | 0.0005 | 0.001 | 6 | 1.86 | 1.75 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.086 | 0.0138 | 24 | 24 | 0 | 0.011 | 0.0005 | 0.001 | 6 | 1.86 | 1.75 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0869 | 0.0138 | 24 | 24 | 0 | 0.011 | 0.0005 | 0.001 | 6 | 1.86 | 1.75 |
| `de79529` | 2026-12-20 | 3/3 | 0.0869 | 0.0138 | 24 | 24 | 0 | 0.011 | 0.0005 | 0.001 | 6 | 1.86 | 1.75 |

### `test_ac2_003_asistencia_sin_indicar`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 72ac1e6 (2026-11-10 13:28:52) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC2-003] |
| Archivo de implementación | src/uso/checkout/tests/test_checkout_de_constancia.py |
| Criterio de aceptación | AC2: Ítems obligatorios marcados |
| Descripción del criterio | El formulario no debe poder enviarse con ítems obligatorios del checklist sin marcar. |
| Descripción del caso de prueba | Asistencia sin indicar (asegurar que no se puede registrar el check-out sin indicar si el solicitante asistió) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0222 | 0.022 | 0.0227 | 0.0226 | 0.0227 | Mediana | 0.0234 | 100 |
| Verificación | 0.0026 | 0.0025 | 0.0026 | 0.00259 | 0.0026 | Mediana | 0.0027 | 100 |
| Consultas DB | 6 | 6 | 6 | 6 | 6 | Mediana | 6 | 100 |
| Lectura | 6 | 6 | 6 | 6 | 6 | Mediana | 6 | 100 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.004 | 0.004 | 0.004 | 0.00424 | 0.004 | Mediana | 0.005 | 100 |
| T. DB prom. | 0.0007 | 0.0007 | 0.0007 | 0.000724 | 0.0007 | Mediana | 0.0008 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.354 | 0.354 | 0.354 | 0.354 | 0.354 | Mediana | 0.355 | 100 |
| Mem. final | 0.311 | 0.309 | 0.311 | 0.311 | 0.311 | Mediana | 0.312 | 100 |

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
| `0036d3b` | 2026-10-30 | 0/5 | 0.0215 | 0.0004 | 12 | 11 | 1 | 0.006 | 0.0005 | 0.001 | 3 | 0.577 | 0.21 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.022 | 0.0004 | 12 | 11 | 1 | 0.006 | 0.0005 | 0.001 | 3 | 0.579 | 0.212 |
| `da01bef` | 2026-11-02 | 0/5 | 0.022 | 0.0004 | 12 | 11 | 1 | 0.006 | 0.0005 | 0.001 | 3 | 0.581 | 0.213 |
| `29a9106` | 2026-11-02 | 0/5 | 0.0218 | 0.0004 | 12 | 11 | 1 | 0.005 | 0.0004 | 0.001 | 3 | 0.579 | 0.211 |
| `48375c8` | 2026-11-02 | 0/5 | 0.0217 | 0.0004 | 12 | 11 | 1 | 0.005 | 0.0004 | 0.001 | 3 | 0.582 | 0.215 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0214 | 0.0004 | 12 | 11 | 1 | 0.006 | 0.0005 | 0.001 | 3 | 0.58 | 0.213 |
| `b706282` | 2026-11-02 | 0/5 | 0.022 | 0.0004 | 12 | 11 | 1 | 0.006 | 0.0005 | 0.001 | 3 | 0.581 | 0.213 |
| `e61af05` | 2026-11-03 | 0/5 | 0.0219 | 0.0004 | 12 | 11 | 1 | 0.007 | 0.0006 | 0.001 | 3 | 0.581 | 0.213 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0.0212 | 0.0004 | 12 | 11 | 1 | 0.005 | 0.0004 | 0.001 | 3 | 0.58 | 0.213 |
| `be6edc7` | 2026-11-09 | 0/5 | 0.0218 | 0.0004 | 12 | 11 | 1 | 0.006 | 0.0005 | 0.001 | 3 | 0.579 | 0.212 |
| `561bba1` | 2026-11-09 | 0/5 | 0.024 | 0.0004 | 12 | 11 | 1 | 0.005 | 0.0004 | 0.001 | 3 | 2.41 | 2.04 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0.0239 | 0.0004 | 12 | 11 | 1 | 0.006 | 0.0005 | 0.001 | 3 | 2.41 | 2.04 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0229 | 0.0025 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 0 | 0.354 | 0.311 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0234 | 0.0027 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 0 | 0.354 | 0.311 |
| `725d165` | 2026-11-10 | 3/3 | 0.0226 | 0.0026 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 0 | 0.355 | 0.311 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0227 | 0.0025 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 0 | 0.355 | 0.312 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0226 | 0.0027 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 0 | 0.354 | 0.311 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0226 | 0.0026 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 0 | 0.354 | 0.311 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0228 | 0.0026 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.001 | 0 | 0.354 | 0.312 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0228 | 0.0026 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.001 | 0 | 0.355 | 0.312 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0228 | 0.0026 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 0 | 0.354 | 0.311 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0227 | 0.0026 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.001 | 0 | 0.355 | 0.312 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0227 | 0.0026 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 0 | 0.354 | 0.311 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0228 | 0.0026 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 0 | 0.354 | 0.312 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0225 | 0.0026 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 0 | 0.355 | 0.309 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.022 | 0.0025 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 0 | 0.354 | 0.311 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.022 | 0.0025 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 0 | 0.355 | 0.311 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0225 | 0.0026 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.001 | 0 | 0.355 | 0.312 |
| `de79529` | 2026-12-20 | 3/3 | 0.0222 | 0.0026 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 0 | 0.354 | 0.311 |

### `test_ac2_004_respuestas_manipuladas`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 0036d3b (2026-10-30 12:12:44) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC2-004] |
| Archivo de implementación | src/uso/checkout/tests/test_checkout_de_constancia.py |
| Criterio de aceptación | AC2: Ítems obligatorios marcados |
| Descripción del criterio | El formulario no debe poder enviarse con ítems obligatorios del checklist sin marcar. |
| Descripción del caso de prueba | Respuestas manipuladas (verificar que se rechazan respuestas con valores no válidos, para ítems que no existen en el checklist o armadas sobre una versión anterior del checklist) |
| Nota | Un campo de respuesta para una pregunta que no existe se ignora: no llega al registro, que solo guarda las preguntas del listado vigente. Un envío armado sobre una revisión anterior del listado se rechaza entero, para que las respuestas no queden asociadas a preguntas que cambiaron. Los dos primeros envíos no deben registrar nada, y el tercero sí: lo que dejó cada uno se lee en Ejecución, antes del envío siguiente. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.108 | 0.106 | 0.108 | 0.109 | 0.108 | Mediana | 0.114 | 100 |
| Verificación | 0.0077 | 0.0056 | 0.0076 | 0.00692 | 0.0076 | Mediana | 0.0079 | 100 |
| Consultas DB | 48 | 38 | 48 | 43.9 | 48 | Mediana | 48 | 100 |
| Lectura | 38 | 37 | 38 | 37.6 | 38 | Mediana | 38 | 100 |
| Escritura | 10 | 1 | 10 | 6.28 | 10 | Mediana | 10 | 100 |
| T. DB total | 0.016 | 0.014 | 0.018 | 0.0181 | 0.018 | Mediana | 0.022 | 100 |
| T. DB prom. | 0.0003 | 0.0003 | 0.0004 | 0.000417 | 0.0004 | Mediana | 0.0005 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 9 | 9 | 9 | 9 | ≤2 | Absoluta | 9 | 13 |
| Mem. peak | 2.18 | 1.99 | 2.18 | 2.23 | 2.18 | Mediana | 3.84 | 100 |
| Mem. final | 1.8 | 1.62 | 1.8 | 1.85 | 1.8 | Mediana | 3.47 | 100 |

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
| `0036d3b` | 2026-10-30 | 5/5 | 0.106 | 0.0058 | 38 | 37 | 1 | 0.016 | 0.0004 | 0.001 | 9 | 1.99 | 1.62 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.107 | 0.0057 | 38 | 37 | 1 | 0.019 | 0.0005 | 0.001 | 9 | 1.99 | 1.62 |
| `da01bef` | 2026-11-02 | 5/5 | 0.107 | 0.0058 | 38 | 37 | 1 | 0.019 | 0.0005 | 0.001 | 9 | 1.99 | 1.62 |
| `29a9106` | 2026-11-02 | 5/5 | 0.106 | 0.0058 | 38 | 37 | 1 | 0.019 | 0.0005 | 0.001 | 9 | 1.99 | 1.62 |
| `48375c8` | 2026-11-02 | 3/3 | 0.106 | 0.0058 | 38 | 37 | 1 | 0.014 | 0.0004 | 0.001 | 9 | 1.99 | 1.62 |
| `b906a21` | 2026-11-02 | 3/3 | 0.106 | 0.0057 | 38 | 37 | 1 | 0.014 | 0.0004 | 0.001 | 9 | 1.99 | 1.62 |
| `b706282` | 2026-11-02 | 5/5 | 0.108 | 0.0056 | 38 | 37 | 1 | 0.016 | 0.0004 | 0.001 | 9 | 1.99 | 1.62 |
| `e61af05` | 2026-11-03 | 5/5 | 0.109 | 0.0058 | 38 | 37 | 1 | 0.018 | 0.0005 | 0.001 | 9 | 2 | 1.63 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.106 | 0.0059 | 38 | 37 | 1 | 0.014 | 0.0004 | 0.001 | 9 | 2 | 1.63 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.108 | 0.0058 | 38 | 37 | 1 | 0.019 | 0.0005 | 0.001 | 9 | 2 | 1.63 |
| `561bba1` | 2026-11-09 | 5/5 | 0.109 | 0.0058 | 38 | 37 | 1 | 0.017 | 0.0004 | 0.001 | 9 | 3.84 | 3.47 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.109 | 0.0058 | 38 | 37 | 1 | 0.017 | 0.0004 | 0.001 | 9 | 3.84 | 3.47 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.114 | 0.0077 | 48 | 38 | 10 | 0.016 | 0.0003 | 0.001 | 9 | 2.18 | 1.8 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.113 | 0.0078 | 48 | 38 | 10 | 0.022 | 0.0005 | 0.001 | 9 | 2.18 | 1.8 |
| `725d165` | 2026-11-10 | 3/3 | 0.113 | 0.0078 | 48 | 38 | 10 | 0.022 | 0.0005 | 0.001 | 9 | 2.18 | 1.8 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.109 | 0.0076 | 48 | 38 | 10 | 0.02 | 0.0004 | 0.001 | 9 | 2.18 | 1.8 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.109 | 0.0079 | 48 | 38 | 10 | 0.018 | 0.0004 | 0.001 | 9 | 2.18 | 1.8 |
| `50acfac` | 2026-11-23 | 3/3 | 0.109 | 0.0077 | 48 | 38 | 10 | 0.017 | 0.0004 | 0.001 | 9 | 2.18 | 1.8 |
| `63c714a` | 2026-12-10 | 5/5 | 0.111 | 0.0077 | 48 | 38 | 10 | 0.021 | 0.0004 | 0.001 | 9 | 2.18 | 1.8 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.111 | 0.0077 | 48 | 38 | 10 | 0.021 | 0.0004 | 0.001 | 9 | 2.18 | 1.8 |
| `287be7d` | 2026-12-10 | 3/3 | 0.111 | 0.0077 | 48 | 38 | 10 | 0.021 | 0.0004 | 0.001 | 9 | 2.18 | 1.8 |
| `69c938b` | 2026-12-15 | 5/5 | 0.108 | 0.0077 | 48 | 38 | 10 | 0.019 | 0.0004 | 0.001 | 9 | 2.18 | 1.8 |
| `eed76db` | 2026-12-15 | 3/3 | 0.108 | 0.0077 | 48 | 38 | 10 | 0.019 | 0.0004 | 0.001 | 9 | 2.18 | 1.8 |
| `7770bef` | 2026-12-15 | 5/5 | 0.109 | 0.0077 | 48 | 38 | 10 | 0.019 | 0.0004 | 0.001 | 9 | 2.18 | 1.8 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.108 | 0.0078 | 48 | 38 | 10 | 0.018 | 0.0004 | 0.001 | 9 | 2.18 | 1.8 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.108 | 0.0076 | 48 | 38 | 10 | 0.017 | 0.0004 | 0.001 | 9 | 2.18 | 1.8 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.108 | 0.0076 | 48 | 38 | 10 | 0.017 | 0.0004 | 0.001 | 9 | 2.18 | 1.8 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.109 | 0.0079 | 48 | 38 | 10 | 0.019 | 0.0004 | 0.001 | 9 | 2.18 | 1.8 |
| `de79529` | 2026-12-20 | 3/3 | 0.108 | 0.0077 | 48 | 38 | 10 | 0.016 | 0.0003 | 0.001 | 9 | 2.18 | 1.8 |

### `test_ac2_005_item_incumplido_sin_antecedentes`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 0036d3b (2026-10-30 12:12:44) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC2-005] |
| Archivo de implementación | src/uso/checkout/tests/test_checkout_de_constancia.py |
| Criterio de aceptación | AC2: Ítems obligatorios marcados |
| Descripción del criterio | El formulario no debe poder enviarse con ítems obligatorios del checklist sin marcar. |
| Descripción del caso de prueba | Ítem incumplido sin antecedentes (comprobar que un ítem marcado como incumplido exige su observación, de al menos 10 caracteres, y su fotografía antes de aceptar el envío) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.12 | 0.12 | 0.125 | 0.125 | 0.125 | Mediana | 0.131 | 100 |
| Verificación | 0.0011 | 0.001 | 0.0011 | 0.0011 | 0.0011 | Mediana | 0.0012 | 100 |
| Consultas DB | 36 | 36 | 36 | 36 | 36 | Mediana | 36 | 100 |
| Lectura | 36 | 36 | 36 | 36 | 36 | Mediana | 36 | 100 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.015 | 0.015 | 0.016 | 0.0164 | 0.016 | Mediana | 0.02 | 100 |
| T. DB prom. | 0.0004 | 0.0004 | 0.0004 | 0.000434 | 0.0004 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 9 | 9 | 9 | 9 | ≤2 | Absoluta | 9 | 13 |
| Mem. peak | 2.57 | 2.28 | 2.57 | 2.58 | 2.57 | Mediana | 4.13 | 100 |
| Mem. final | 2.45 | 2.2 | 2.45 | 2.47 | 2.45 | Mediana | 4.05 | 100 |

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
| `0036d3b` | 2026-10-30 | 5/5 | 0.127 | 0.0011 | 36 | 36 | 0 | 0.015 | 0.0004 | 0.001 | 9 | 2.28 | 2.2 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.126 | 0.0011 | 36 | 36 | 0 | 0.015 | 0.0004 | 0.001 | 9 | 2.28 | 2.2 |
| `da01bef` | 2026-11-02 | 5/5 | 0.128 | 0.0011 | 36 | 36 | 0 | 0.017 | 0.0005 | 0.001 | 9 | 2.28 | 2.2 |
| `29a9106` | 2026-11-02 | 5/5 | 0.125 | 0.001 | 36 | 36 | 0 | 0.016 | 0.0004 | 0.001 | 9 | 2.28 | 2.2 |
| `48375c8` | 2026-11-02 | 3/3 | 0.125 | 0.001 | 36 | 36 | 0 | 0.016 | 0.0004 | 0.001 | 9 | 2.28 | 2.2 |
| `b906a21` | 2026-11-02 | 3/3 | 0.125 | 0.001 | 36 | 36 | 0 | 0.016 | 0.0004 | 0.001 | 9 | 2.28 | 2.2 |
| `b706282` | 2026-11-02 | 5/5 | 0.129 | 0.0011 | 36 | 36 | 0 | 0.017 | 0.0005 | 0.001 | 9 | 2.28 | 2.2 |
| `e61af05` | 2026-11-03 | 5/5 | 0.128 | 0.001 | 36 | 36 | 0 | 0.016 | 0.0004 | 0.001 | 9 | 2.29 | 2.22 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.125 | 0.0011 | 36 | 36 | 0 | 0.015 | 0.0004 | 0.001 | 9 | 2.29 | 2.22 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.127 | 0.001 | 36 | 36 | 0 | 0.016 | 0.0004 | 0.001 | 9 | 2.3 | 2.22 |
| `561bba1` | 2026-11-09 | 5/5 | 0.129 | 0.0011 | 36 | 36 | 0 | 0.016 | 0.0004 | 0.001 | 9 | 4.13 | 4.05 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.131 | 0.0011 | 36 | 36 | 0 | 0.018 | 0.0005 | 0.001 | 9 | 4.13 | 4.05 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.127 | 0.0011 | 36 | 36 | 0 | 0.019 | 0.0005 | 0.001 | 9 | 2.56 | 2.45 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.126 | 0.0012 | 36 | 36 | 0 | 0.02 | 0.0006 | 0.001 | 9 | 2.57 | 2.45 |
| `725d165` | 2026-11-10 | 3/3 | 0.126 | 0.0012 | 36 | 36 | 0 | 0.016 | 0.0004 | 0.001 | 9 | 2.57 | 2.45 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.121 | 0.0012 | 36 | 36 | 0 | 0.016 | 0.0004 | 0.001 | 9 | 2.57 | 2.45 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.122 | 0.0011 | 36 | 36 | 0 | 0.016 | 0.0004 | 0.001 | 9 | 2.57 | 2.45 |
| `50acfac` | 2026-11-23 | 3/3 | 0.122 | 0.0011 | 36 | 36 | 0 | 0.016 | 0.0004 | 0.001 | 9 | 2.57 | 2.45 |
| `63c714a` | 2026-12-10 | 5/5 | 0.126 | 0.0011 | 36 | 36 | 0 | 0.018 | 0.0005 | 0.001 | 9 | 2.57 | 2.45 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.126 | 0.0011 | 36 | 36 | 0 | 0.018 | 0.0005 | 0.001 | 9 | 2.57 | 2.45 |
| `287be7d` | 2026-12-10 | 3/3 | 0.126 | 0.0011 | 36 | 36 | 0 | 0.015 | 0.0004 | 0.001 | 9 | 2.57 | 2.45 |
| `69c938b` | 2026-12-15 | 5/5 | 0.121 | 0.0012 | 36 | 36 | 0 | 0.017 | 0.0005 | 0.001 | 9 | 2.57 | 2.45 |
| `eed76db` | 2026-12-15 | 3/3 | 0.121 | 0.0012 | 36 | 36 | 0 | 0.017 | 0.0005 | 0.001 | 9 | 2.57 | 2.45 |
| `7770bef` | 2026-12-15 | 5/5 | 0.121 | 0.0011 | 36 | 36 | 0 | 0.016 | 0.0004 | 0.001 | 9 | 2.57 | 2.45 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.12 | 0.0011 | 36 | 36 | 0 | 0.016 | 0.0004 | 0.001 | 9 | 2.57 | 2.45 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.12 | 0.0011 | 36 | 36 | 0 | 0.016 | 0.0004 | 0.001 | 9 | 2.56 | 2.45 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.12 | 0.0011 | 36 | 36 | 0 | 0.016 | 0.0004 | 0.001 | 9 | 2.57 | 2.45 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.12 | 0.0011 | 36 | 36 | 0 | 0.015 | 0.0004 | 0.001 | 9 | 2.57 | 2.45 |
| `de79529` | 2026-12-20 | 3/3 | 0.12 | 0.0011 | 36 | 36 | 0 | 0.015 | 0.0004 | 0.001 | 9 | 2.57 | 2.45 |

### `test_ac3_001_observaciones_y_fotografia`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 72ac1e6 (2026-11-10 13:28:52) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC3-001] |
| Archivo de implementación | src/uso/checkout/tests/test_checkout_de_constancia.py |
| Criterio de aceptación | AC3: Observaciones e imagen de evidencia |
| Descripción del criterio | El formulario debe incluir un campo de observaciones y permitir adjuntar al menos una imagen como evidencia. Cada ítem incumplido exige una observación de al menos 10 caracteres y su propia foto. La foto final del cierre es obligatoria aunque se cumplan todos los ítems. Solo se aceptan imágenes JPEG, PNG o WebP de hasta 5 MB. |
| Descripción del caso de prueba | Observaciones y fotografía de evidencia (confirmar que el formulario incluye un campo de observaciones y permite adjuntar una imagen, y que ambas quedan guardadas con el registro) |
| Nota | Las fotos se guardan en una carpeta temporal (`settings.MEDIA_ROOT = tmp_path`) para no dejar archivos en el repositorio. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.186 | 0.184 | 0.187 | 0.187 | 0.187 | Mediana | 0.19 | 100 |
| Verificación | 0.0187 | 0.0185 | 0.0188 | 0.0188 | 0.0188 | Mediana | 0.019 | 100 |
| Consultas DB | 104 | 104 | 104 | 104 | 104 | Mediana | 104 | 100 |
| Lectura | 74 | 74 | 74 | 74 | 74 | Mediana | 74 | 100 |
| Escritura | 30 | 30 | 30 | 30 | 30 | Mediana | 30 | 100 |
| T. DB total | 0.037 | 0.031 | 0.037 | 0.0369 | 0.037 | Mediana | 0.044 | 100 |
| T. DB prom. | 0.0004 | 0.0003 | 0.0004 | 0.000365 | 0.0004 | Mediana | 0.0004 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 18 | 18 | 18 | 18 | ≤2 | Absoluta | 18 | 0 |
| Mem. peak | 3.26 | 3.25 | 3.26 | 3.26 | 3.26 | Mediana | 3.26 | 100 |
| Mem. final | 2.04 | 2.04 | 2.04 | 2.04 | 2.04 | Mediana | 2.04 | 100 |

#### Observaciones QA

| Prioridad | Comentario |
| --- | --- |
| Baja | Defecto real en `main` (`d9c19fc`): con observaciones finales de menos de 10 caracteres, el formulario responde "Asegúrese de que este valor tenga al menos 10 carácter(es) (tiene2).", el mensaje por defecto de Django: trata de usted, mientras el resto del check-out tutea, y le falta el espacio en "(tiene2)".<br>Causa: el campo `observaciones` del formulario del check-out no define su propio `error_messages["min_length"]`; la misma regla en la observación de un incumplimiento sí tiene el suyo ("Describe el incumplimiento con al menos 10 caracteres.").<br>Corrección: dar al campo un mensaje propio, tuteando, y actualizar el literal de AC3-001 en el `.md` y en el `.py` en el mismo pull request (ADR-G-14).<br>Impacto: solo de redacción. |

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
| `0036d3b` | 2026-10-30 | 0/5 | 0.118 | 0.0008 | 68 | 65 | 3 | 0.027 | 0.0004 | 0.001 | 14 | 1.73 | 0.6 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.119 | 0.0008 | 68 | 65 | 3 | 0.026 | 0.0004 | 0.001 | 14 | 1.73 | 0.6 |
| `da01bef` | 2026-11-02 | 0/5 | 0.12 | 0.0008 | 68 | 65 | 3 | 0.024 | 0.0004 | 0.001 | 14 | 1.74 | 0.604 |
| `29a9106` | 2026-11-02 | 0/5 | 0.119 | 0.0008 | 68 | 65 | 3 | 0.02 | 0.0003 | 0.001 | 14 | 1.73 | 0.603 |
| `48375c8` | 2026-11-02 | 0/5 | 0.12 | 0.0008 | 68 | 65 | 3 | 0.024 | 0.0004 | 0.001 | 14 | 1.73 | 0.603 |
| `b906a21` | 2026-11-02 | 0/2 | 0.119 | 0.0008 | 68 | 65 | 3 | 0.027 | 0.0004 | 0.001 | 14 | 1.73 | 0.603 |
| `b706282` | 2026-11-02 | 0/5 | 0.12 | 0.0008 | 68 | 65 | 3 | 0.024 | 0.0004 | 0.001 | 14 | 1.73 | 0.603 |
| `e61af05` | 2026-11-03 | 0/5 | 0.119 | 0.0008 | 68 | 65 | 3 | 0.024 | 0.0004 | 0.001 | 14 | 1.74 | 0.607 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0.118 | 0.0008 | 68 | 65 | 3 | 0.025 | 0.0004 | 0.001 | 14 | 1.75 | 0.608 |
| `be6edc7` | 2026-11-09 | 0/5 | 0.119 | 0.0008 | 68 | 65 | 3 | 0.026 | 0.0004 | 0.001 | 14 | 1.75 | 0.608 |
| `561bba1` | 2026-11-09 | 0/5 | 0.121 | 0.0008 | 68 | 65 | 3 | 0.025 | 0.0004 | 0.001 | 14 | 3.58 | 2.44 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0.121 | 0.0008 | 68 | 65 | 3 | 0.024 | 0.0004 | 0.001 | 14 | 3.58 | 2.44 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.19 | 0.0187 | 104 | 74 | 30 | 0.044 | 0.0004 | 0.001 | 18 | 3.25 | 2.04 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.189 | 0.0189 | 104 | 74 | 30 | 0.035 | 0.0003 | 0.001 | 18 | 3.26 | 2.04 |
| `725d165` | 2026-11-10 | 3/3 | 0.189 | 0.0188 | 104 | 74 | 30 | 0.035 | 0.0003 | 0.001 | 18 | 3.26 | 2.04 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.185 | 0.0185 | 104 | 74 | 30 | 0.036 | 0.0003 | 0.001 | 18 | 3.26 | 2.04 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.187 | 0.0187 | 104 | 74 | 30 | 0.041 | 0.0004 | 0.001 | 18 | 3.26 | 2.04 |
| `50acfac` | 2026-11-23 | 3/3 | 0.187 | 0.0187 | 104 | 74 | 30 | 0.041 | 0.0004 | 0.001 | 18 | 3.26 | 2.04 |
| `63c714a` | 2026-12-10 | 5/5 | 0.19 | 0.0188 | 104 | 74 | 30 | 0.037 | 0.0004 | 0.001 | 18 | 3.26 | 2.04 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.19 | 0.0188 | 104 | 74 | 30 | 0.037 | 0.0004 | 0.001 | 18 | 3.26 | 2.04 |
| `287be7d` | 2026-12-10 | 3/3 | 0.19 | 0.0188 | 104 | 74 | 30 | 0.037 | 0.0004 | 0.001 | 18 | 3.26 | 2.04 |
| `69c938b` | 2026-12-15 | 5/5 | 0.184 | 0.0189 | 104 | 74 | 30 | 0.031 | 0.0003 | 0.001 | 18 | 3.26 | 2.04 |
| `eed76db` | 2026-12-15 | 3/3 | 0.184 | 0.0189 | 104 | 74 | 30 | 0.031 | 0.0003 | 0.001 | 18 | 3.26 | 2.04 |
| `7770bef` | 2026-12-15 | 5/5 | 0.185 | 0.019 | 104 | 74 | 30 | 0.033 | 0.0003 | 0.001 | 18 | 3.26 | 2.04 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.187 | 0.0188 | 104 | 74 | 30 | 0.037 | 0.0004 | 0.001 | 18 | 3.26 | 2.04 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.184 | 0.0188 | 104 | 74 | 30 | 0.039 | 0.0004 | 0.001 | 18 | 3.26 | 2.04 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.184 | 0.0188 | 104 | 74 | 30 | 0.039 | 0.0004 | 0.001 | 18 | 3.26 | 2.04 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.186 | 0.0187 | 104 | 74 | 30 | 0.037 | 0.0004 | 0.001 | 18 | 3.26 | 2.04 |
| `de79529` | 2026-12-20 | 3/3 | 0.186 | 0.0187 | 104 | 74 | 30 | 0.037 | 0.0004 | 0.001 | 18 | 3.26 | 2.04 |

### `test_ac3_002_archivo_que_no_es_imagen_valida`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 72ac1e6 (2026-11-10 13:28:52) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC3-002] |
| Archivo de implementación | src/uso/checkout/tests/test_checkout_de_constancia.py |
| Criterio de aceptación | AC3: Observaciones e imagen de evidencia |
| Descripción del criterio | El formulario debe incluir un campo de observaciones y permitir adjuntar al menos una imagen como evidencia. Cada ítem incumplido exige una observación de al menos 10 caracteres y su propia foto. La foto final del cierre es obligatoria aunque se cumplan todos los ítems. Solo se aceptan imágenes JPEG, PNG o WebP de hasta 5 MB. |
| Descripción del caso de prueba | Archivo que no es una imagen válida (asegurar que se rechazan archivos de un tipo no permitido o que solo aparentan ser imágenes, sin registrar el check-out) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0909 | 0.0905 | 0.092 | 0.093 | 0.092 | Mediana | 0.0983 | 100 |
| Verificación | 0.0117 | 0.0117 | 0.0118 | 0.0118 | 0.0118 | Mediana | 0.012 | 100 |
| Consultas DB | 29 | 29 | 29 | 29 | 29 | Mediana | 29 | 100 |
| Lectura | 28 | 28 | 28 | 28 | 28 | Mediana | 28 | 100 |
| Escritura | 1 | 1 | 1 | 1 | 1 | Mediana | 1 | 100 |
| T. DB total | 0.013 | 0.012 | 0.014 | 0.0139 | 0.014 | Mediana | 0.016 | 100 |
| T. DB prom. | 0.0004 | 0.0004 | 0.0005 | 0.000482 | 0.0005 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 8 | 8 | 8 | 8 | ≤2 | Absoluta | 8 | 25 |
| Mem. peak | 1.87 | 1.87 | 1.87 | 1.87 | 1.87 | Mediana | 1.87 | 100 |
| Mem. final | 1.76 | 1.76 | 1.76 | 1.76 | 1.76 | Mediana | 1.76 | 100 |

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
| `0036d3b` | 2026-10-30 | 0/5 | 0.0365 | 0.0004 | 26 | 24 | 2 | 0.009 | 0.0003 | 0.001 | 6 | 0.596 | 0.252 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0355 | 0.0004 | 26 | 24 | 2 | 0.007 | 0.0003 | 0.001 | 6 | 0.597 | 0.251 |
| `da01bef` | 2026-11-02 | 0/5 | 0.0363 | 0.0004 | 26 | 24 | 2 | 0.007 | 0.0003 | 0.001 | 6 | 0.599 | 0.255 |
| `29a9106` | 2026-11-02 | 0/5 | 0.0356 | 0.0004 | 26 | 24 | 2 | 0.008 | 0.0003 | 0.001 | 6 | 0.597 | 0.253 |
| `48375c8` | 2026-11-02 | 0/5 | 0.0359 | 0.0004 | 26 | 24 | 2 | 0.008 | 0.0003 | 0.001 | 6 | 0.599 | 0.253 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0365 | 0.0004 | 26 | 24 | 2 | 0.009 | 0.0003 | 0.001 | 6 | 0.597 | 0.253 |
| `b706282` | 2026-11-02 | 0/5 | 0.0365 | 0.0004 | 26 | 24 | 2 | 0.007 | 0.0003 | 0.001 | 6 | 0.599 | 0.256 |
| `e61af05` | 2026-11-03 | 0/5 | 0.0343 | 0.0004 | 26 | 24 | 2 | 0.007 | 0.0003 | 0.001 | 6 | 0.6 | 0.255 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0.0358 | 0.0004 | 26 | 24 | 2 | 0.008 | 0.0003 | 0.001 | 6 | 0.599 | 0.253 |
| `be6edc7` | 2026-11-09 | 0/5 | 0.0359 | 0.0003 | 26 | 24 | 2 | 0.008 | 0.0003 | 0.001 | 6 | 0.597 | 0.251 |
| `561bba1` | 2026-11-09 | 0/5 | 0.0383 | 0.0004 | 26 | 24 | 2 | 0.008 | 0.0003 | 0.001 | 6 | 2.43 | 2.09 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0.0386 | 0.0004 | 26 | 24 | 2 | 0.01 | 0.0004 | 0.001 | 6 | 2.43 | 2.09 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0965 | 0.0117 | 29 | 28 | 1 | 0.014 | 0.0005 | 0.001 | 8 | 1.87 | 1.76 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0983 | 0.0119 | 29 | 28 | 1 | 0.014 | 0.0005 | 0.001 | 8 | 1.87 | 1.76 |
| `725d165` | 2026-11-10 | 3/3 | 0.0967 | 0.0119 | 29 | 28 | 1 | 0.013 | 0.0004 | 0.001 | 8 | 1.87 | 1.76 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0914 | 0.0118 | 29 | 28 | 1 | 0.014 | 0.0005 | 0.001 | 8 | 1.87 | 1.76 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0923 | 0.0119 | 29 | 28 | 1 | 0.013 | 0.0004 | 0.001 | 8 | 1.87 | 1.76 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0913 | 0.0118 | 29 | 28 | 1 | 0.012 | 0.0004 | 0.001 | 8 | 1.87 | 1.76 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0947 | 0.012 | 29 | 28 | 1 | 0.014 | 0.0005 | 0.001 | 8 | 1.87 | 1.76 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0947 | 0.012 | 29 | 28 | 1 | 0.014 | 0.0005 | 0.001 | 8 | 1.87 | 1.76 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0947 | 0.0118 | 29 | 28 | 1 | 0.014 | 0.0005 | 0.001 | 8 | 1.87 | 1.76 |
| `69c938b` | 2026-12-15 | 5/5 | 0.092 | 0.0118 | 29 | 28 | 1 | 0.016 | 0.0006 | 0.001 | 8 | 1.87 | 1.76 |
| `eed76db` | 2026-12-15 | 3/3 | 0.092 | 0.0118 | 29 | 28 | 1 | 0.016 | 0.0006 | 0.001 | 8 | 1.87 | 1.76 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0905 | 0.0119 | 29 | 28 | 1 | 0.015 | 0.0005 | 0.001 | 8 | 1.87 | 1.76 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0914 | 0.0118 | 29 | 28 | 1 | 0.014 | 0.0005 | 0.001 | 8 | 1.87 | 1.76 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0914 | 0.0119 | 29 | 28 | 1 | 0.014 | 0.0005 | 0.001 | 8 | 1.87 | 1.76 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0914 | 0.0119 | 29 | 28 | 1 | 0.014 | 0.0005 | 0.001 | 8 | 1.87 | 1.76 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0909 | 0.0117 | 29 | 28 | 1 | 0.013 | 0.0004 | 0.001 | 8 | 1.87 | 1.76 |
| `de79529` | 2026-12-20 | 3/3 | 0.0909 | 0.0117 | 29 | 28 | 1 | 0.013 | 0.0004 | 0.001 | 8 | 1.87 | 1.76 |

### `test_ac3_003_imagen_que_excede_el_tamano`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 72ac1e6 (2026-11-10 13:28:52) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC3-003] |
| Archivo de implementación | src/uso/checkout/tests/test_checkout_de_constancia.py |
| Criterio de aceptación | AC3: Observaciones e imagen de evidencia |
| Descripción del criterio | El formulario debe incluir un campo de observaciones y permitir adjuntar al menos una imagen como evidencia. Cada ítem incumplido exige una observación de al menos 10 caracteres y su propia foto. La foto final del cierre es obligatoria aunque se cumplan todos los ítems. Solo se aceptan imágenes JPEG, PNG o WebP de hasta 5 MB. |
| Descripción del caso de prueba | Imagen que excede el tamaño máximo (verificar que una imagen mayor al límite permitido se rechaza con un mensaje claro) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.102 | 0.101 | 0.102 | 0.102 | 0.102 | Mediana | 0.104 | 100 |
| Verificación | 0.0017 | 0.0017 | 0.0017 | 0.00174 | 0.0017 | Mediana | 0.0019 | 100 |
| Consultas DB | 36 | 36 | 36 | 36 | 36 | Mediana | 36 | 100 |
| Lectura | 26 | 26 | 26 | 26 | 26 | Mediana | 26 | 100 |
| Escritura | 10 | 10 | 10 | 10 | 10 | Mediana | 10 | 100 |
| T. DB total | 0.017 | 0.014 | 0.014 | 0.0151 | 0.014 | Mediana | 0.017 | 100 |
| T. DB prom. | 0.0005 | 0.0004 | 0.0004 | 0.000418 | 0.0004 | Mediana | 0.0005 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 6 | 6 | 6 | 6 | ≤2 | Absoluta | 6 | 50 |
| Mem. peak | 31.2 | 31.2 | 31.2 | 31.2 | 31.2 | Mediana | 31.2 | 100 |
| Mem. final | 16.1 | 16.1 | 16.1 | 16.1 | 16.1 | Mediana | 16.1 | 100 |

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
| `0036d3b` | 2026-10-30 | 0/5 | 0.0541 | 0.0004 | 26 | 24 | 2 | 0.009 | 0.0003 | 0.001 | 6 | 15.7 | 10.3 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0545 | 0.0004 | 26 | 24 | 2 | 0.011 | 0.0004 | 0.001 | 6 | 15.7 | 10.3 |
| `da01bef` | 2026-11-02 | 0/5 | 0.0542 | 0.0004 | 26 | 24 | 2 | 0.01 | 0.0004 | 0.001 | 6 | 15.7 | 10.3 |
| `29a9106` | 2026-11-02 | 0/5 | 0.0549 | 0.0004 | 26 | 24 | 2 | 0.009 | 0.0003 | 0.001 | 6 | 15.7 | 10.3 |
| `48375c8` | 2026-11-02 | 0/5 | 0.0542 | 0.0004 | 26 | 24 | 2 | 0.011 | 0.0004 | 0.001 | 6 | 15.7 | 10.3 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0544 | 0.0004 | 26 | 24 | 2 | 0.013 | 0.0005 | 0.001 | 6 | 15.7 | 10.3 |
| `b706282` | 2026-11-02 | 0/5 | 0.0549 | 0.0004 | 26 | 24 | 2 | 0.011 | 0.0004 | 0.001 | 6 | 15.7 | 10.3 |
| `e61af05` | 2026-11-03 | 0/5 | 0.0544 | 0.0004 | 26 | 24 | 2 | 0.01 | 0.0004 | 0.001 | 6 | 15.7 | 10.3 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0.0538 | 0.0004 | 26 | 24 | 2 | 0.011 | 0.0004 | 0.001 | 6 | 15.7 | 10.3 |
| `be6edc7` | 2026-11-09 | 0/5 | 0.0549 | 0.0004 | 26 | 24 | 2 | 0.012 | 0.0005 | 0.001 | 6 | 15.7 | 10.3 |
| `561bba1` | 2026-11-09 | 0/5 | 0.0555 | 0.0004 | 26 | 24 | 2 | 0.01 | 0.0004 | 0.001 | 6 | 17.5 | 12.1 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0.0553 | 0.0004 | 26 | 24 | 2 | 0.011 | 0.0004 | 0.001 | 6 | 17.5 | 12.1 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.104 | 0.0017 | 36 | 26 | 10 | 0.015 | 0.0004 | 0.001 | 6 | 31.2 | 16.1 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.104 | 0.0017 | 36 | 26 | 10 | 0.017 | 0.0005 | 0.001 | 6 | 31.2 | 16.1 |
| `725d165` | 2026-11-10 | 3/3 | 0.102 | 0.0017 | 36 | 26 | 10 | 0.014 | 0.0004 | 0.001 | 6 | 31.2 | 16.1 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.101 | 0.0017 | 36 | 26 | 10 | 0.016 | 0.0004 | 0.001 | 6 | 31.2 | 16.1 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.101 | 0.0018 | 36 | 26 | 10 | 0.014 | 0.0004 | 0.001 | 6 | 31.2 | 16.1 |
| `50acfac` | 2026-11-23 | 3/3 | 0.101 | 0.0018 | 36 | 26 | 10 | 0.014 | 0.0004 | 0.001 | 6 | 31.2 | 16.1 |
| `63c714a` | 2026-12-10 | 5/5 | 0.104 | 0.0017 | 36 | 26 | 10 | 0.014 | 0.0004 | 0.001 | 6 | 31.2 | 16.1 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.104 | 0.0017 | 36 | 26 | 10 | 0.014 | 0.0004 | 0.001 | 6 | 31.2 | 16.1 |
| `287be7d` | 2026-12-10 | 3/3 | 0.104 | 0.0017 | 36 | 26 | 10 | 0.014 | 0.0004 | 0.001 | 6 | 31.2 | 16.1 |
| `69c938b` | 2026-12-15 | 5/5 | 0.101 | 0.0017 | 36 | 26 | 10 | 0.016 | 0.0004 | 0.001 | 6 | 31.2 | 16.1 |
| `eed76db` | 2026-12-15 | 3/3 | 0.101 | 0.0017 | 36 | 26 | 10 | 0.016 | 0.0004 | 0.001 | 6 | 31.2 | 16.1 |
| `7770bef` | 2026-12-15 | 5/5 | 0.101 | 0.0018 | 36 | 26 | 10 | 0.014 | 0.0004 | 0.001 | 6 | 31.2 | 16.1 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.102 | 0.0019 | 36 | 26 | 10 | 0.016 | 0.0004 | 0.001 | 6 | 31.2 | 16.1 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.101 | 0.0018 | 36 | 26 | 10 | 0.014 | 0.0004 | 0.001 | 6 | 31.2 | 16.1 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.101 | 0.0018 | 36 | 26 | 10 | 0.014 | 0.0004 | 0.001 | 6 | 31.2 | 16.1 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.102 | 0.0017 | 36 | 26 | 10 | 0.017 | 0.0005 | 0.001 | 6 | 31.2 | 16.1 |
| `de79529` | 2026-12-20 | 3/3 | 0.102 | 0.0017 | 36 | 26 | 10 | 0.017 | 0.0005 | 0.001 | 6 | 31.2 | 16.1 |

### `test_ac3_004_acceso_restringido_a_la_evidencia`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 72ac1e6 (2026-11-10 13:28:52) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC3-004] |
| Archivo de implementación | src/uso/checkout/tests/test_checkout_de_constancia.py |
| Criterio de aceptación | AC3: Observaciones e imagen de evidencia |
| Descripción del criterio | El formulario debe incluir un campo de observaciones y permitir adjuntar al menos una imagen como evidencia. Cada ítem incumplido exige una observación de al menos 10 caracteres y su propia foto. La foto final del cierre es obligatoria aunque se cumplan todos los ítems. Solo se aceptan imágenes JPEG, PNG o WebP de hasta 5 MB. |
| Descripción del caso de prueba | Acceso restringido a la evidencia (comprobar que las imágenes adjuntas solo pueden verse con una sesión del personal de apoyo o de administración) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0293 | 0.0288 | 0.0294 | 0.0295 | 0.0294 | Mediana | 0.0303 | 100 |
| Verificación | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| Consultas DB | 26 | 26 | 26 | 26 | 26 | Mediana | 26 | 100 |
| Lectura | 26 | 26 | 26 | 26 | 26 | Mediana | 26 | 100 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.008 | 0.008 | 0.009 | 0.00947 | 0.009 | Mediana | 0.013 | 100 |
| T. DB prom. | 0.0003 | 0.0003 | 0.0003 | 0.000359 | 0.0003 | Mediana | 0.0005 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.521 | 0.52 | 0.521 | 0.521 | 0.521 | Mediana | 0.522 | 100 |
| Mem. final | 0.485 | 0.484 | 0.485 | 0.485 | 0.485 | Mediana | 0.486 | 100 |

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
| `0036d3b` | 2026-10-30 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00416 | 0.00289 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00416 | 0.00289 |
| `da01bef` | 2026-11-02 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00416 | 0.00289 |
| `29a9106` | 2026-11-02 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00416 | 0.00289 |
| `48375c8` | 2026-11-02 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00416 | 0.00289 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00416 | 0.00289 |
| `b706282` | 2026-11-02 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00416 | 0.00289 |
| `e61af05` | 2026-11-03 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00416 | 0.00289 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00416 | 0.00289 |
| `be6edc7` | 2026-11-09 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00416 | 0.00289 |
| `561bba1` | 2026-11-09 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00416 | 0.00289 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00416 | 0.00289 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0288 | 0 | 26 | 26 | 0 | 0.008 | 0.0003 | 0.001 | 0 | 0.521 | 0.484 |
| `0190b2b` | 2026-11-10 | 3/3 | 0.0288 | 0 | 26 | 26 | 0 | 0.008 | 0.0003 | 0.001 | 0 | 0.52 | 0.484 |
| `725d165` | 2026-11-10 | 3/3 | 0.0288 | 0 | 26 | 26 | 0 | 0.008 | 0.0003 | 0.001 | 0 | 0.521 | 0.485 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0297 | 0 | 26 | 26 | 0 | 0.009 | 0.0003 | 0.001 | 0 | 0.52 | 0.485 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0298 | 0 | 26 | 26 | 0 | 0.01 | 0.0004 | 0.001 | 0 | 0.521 | 0.485 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0294 | 0 | 26 | 26 | 0 | 0.01 | 0.0004 | 0.001 | 0 | 0.522 | 0.486 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0293 | 0 | 26 | 26 | 0 | 0.009 | 0.0003 | 0.001 | 0 | 0.52 | 0.485 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0293 | 0 | 26 | 26 | 0 | 0.009 | 0.0003 | 0.001 | 0 | 0.521 | 0.485 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0293 | 0 | 26 | 26 | 0 | 0.009 | 0.0003 | 0.001 | 0 | 0.521 | 0.486 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0303 | 0 | 26 | 26 | 0 | 0.01 | 0.0004 | 0.001 | 0 | 0.521 | 0.485 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0303 | 0 | 26 | 26 | 0 | 0.01 | 0.0004 | 0.001 | 0 | 0.52 | 0.484 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0299 | 0 | 26 | 26 | 0 | 0.013 | 0.0005 | 0.001 | 0 | 0.521 | 0.485 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0294 | 0 | 26 | 26 | 0 | 0.008 | 0.0003 | 0.001 | 0 | 0.521 | 0.485 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0299 | 0 | 26 | 26 | 0 | 0.012 | 0.0005 | 0.001 | 0 | 0.52 | 0.485 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0299 | 0 | 26 | 26 | 0 | 0.012 | 0.0005 | 0.001 | 0 | 0.521 | 0.485 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0293 | 0 | 26 | 26 | 0 | 0.008 | 0.0003 | 0.001 | 0 | 0.52 | 0.484 |
| `de79529` | 2026-12-20 | 3/3 | 0.0293 | 0 | 26 | 26 | 0 | 0.008 | 0.0003 | 0.001 | 0 | 0.521 | 0.485 |

### `test_ac3_005_robustez_ante_caracteres_maliciosos`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 0036d3b (2026-10-30 12:12:44) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC3-005] |
| Archivo de implementación | src/uso/checkout/tests/test_checkout_de_constancia.py |
| Criterio de aceptación | AC3: Observaciones e imagen de evidencia |
| Descripción del criterio | El formulario debe incluir un campo de observaciones y permitir adjuntar al menos una imagen como evidencia. Cada ítem incumplido exige una observación de al menos 10 caracteres y su propia foto. La foto final del cierre es obligatoria aunque se cumplan todos los ítems. Solo se aceptan imágenes JPEG, PNG o WebP de hasta 5 MB. |
| Descripción del caso de prueba | Robustez ante caracteres especiales o maliciosos (proteger la consulta del registro frente a observaciones con código HTML o JavaScript, mostrándolas como texto) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0144 | 0.0132 | 0.0141 | 0.014 | 0.0141 | Mediana | 0.0145 | 100 |
| Verificación | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| Consultas DB | 7 | 7 | 7 | 7.41 | 7 | Mediana | 8 | 100 |
| Lectura | 7 | 7 | 7 | 7.41 | 7 | Mediana | 8 | 100 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.004 | 0.004 | 0.004 | 0.0041 | 0.004 | Mediana | 0.005 | 100 |
| T. DB prom. | 0.0006 | 0.0005 | 0.0006 | 0.000569 | 0.0006 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.156 | 0.155 | 0.157 | 0.167 | 0.157 | Mediana | 0.187 | 100 |
| Mem. final | 0.0765 | 0.0764 | 0.0777 | 0.0789 | 0.0777 | Mediana | 0.0831 | 100 |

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
| `0036d3b` | 2026-10-30 | 5/5 | 0.0133 | 0 | 8 | 8 | 0 | 0.005 | 0.0006 | 0.001 | 0 | 0.178 | 0.0802 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0132 | 0 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 0 | 0.177 | 0.0797 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0135 | 0 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 0 | 0.179 | 0.0817 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0135 | 0 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 0 | 0.178 | 0.0802 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0135 | 0 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 0 | 0.178 | 0.0806 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0133 | 0 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 0 | 0.178 | 0.08 |
| `b706282` | 2026-11-02 | 5/5 | 0.0138 | 0 | 8 | 8 | 0 | 0.005 | 0.0006 | 0.001 | 0 | 0.178 | 0.0804 |
| `e61af05` | 2026-11-03 | 5/5 | 0.0139 | 0 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 0 | 0.186 | 0.0823 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0135 | 0 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 0 | 0.186 | 0.0824 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0137 | 0 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 0 | 0.187 | 0.0831 |
| `561bba1` | 2026-11-09 | 5/5 | 0.014 | 0 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 0 | 0.187 | 0.0827 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0141 | 0 | 8 | 8 | 0 | 0.005 | 0.0006 | 0.001 | 0 | 0.186 | 0.0823 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0142 | 0 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.155 | 0.0772 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.014 | 0 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.156 | 0.0768 |
| `725d165` | 2026-11-10 | 3/3 | 0.014 | 0 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.157 | 0.0775 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0141 | 0 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.158 | 0.0783 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0145 | 0 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.157 | 0.0776 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0145 | 0 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.157 | 0.0775 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0144 | 0 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.157 | 0.0778 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0144 | 0 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.156 | 0.0772 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0144 | 0 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.157 | 0.0775 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0141 | 0 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.157 | 0.0775 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0141 | 0 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.156 | 0.0773 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0141 | 0 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.157 | 0.0777 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0141 | 0 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.156 | 0.0773 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0142 | 0 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.156 | 0.0769 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0142 | 0 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.156 | 0.0771 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0144 | 0 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.155 | 0.0764 |
| `de79529` | 2026-12-20 | 3/3 | 0.0144 | 0 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.156 | 0.0765 |

### `test_ac4_001_registro_asociado_al_bloque`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 0036d3b (2026-10-30 12:12:44) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC4-001] |
| Archivo de implementación | src/uso/checkout/tests/test_checkout_de_constancia.py |
| Criterio de aceptación | AC4: Registro asociado al bloque y no editable |
| Descripción del criterio | Una vez enviado, el registro debe quedar asociado al bloque y no debe ser editable por otras personas ni pasados 10 minutos desde su registro. Dentro de ese plazo, su autor puede corregirlo; editar no reinicia el plazo. |
| Descripción del caso de prueba | Registro asociado al bloque (confirmar que el check-out enviado queda vinculado al bloque y la fecha de la reserva y se consulta desde ese bloque) |
| Nota | La lista del día es la vista de US-14: se abre en Ejecución porque el caso pide ver los dos bloques en ella. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0549 | 0.0463 | 0.0547 | 0.0522 | 0.0547 | Mediana | 0.0563 | 100 |
| Verificación | 0.0031 | 0.0029 | 0.003 | 0.00302 | 0.003 | Mediana | 0.0032 | 100 |
| Consultas DB | 36 | 27 | 36 | 32.3 | 36 | Mediana | 36 | 100 |
| Lectura | 26 | 26 | 26 | 26 | 26 | Mediana | 26 | 100 |
| Escritura | 10 | 1 | 10 | 6.28 | 10 | Mediana | 10 | 100 |
| T. DB total | 0.014 | 0.012 | 0.014 | 0.0144 | 0.014 | Mediana | 0.018 | 100 |
| T. DB prom. | 0.0004 | 0.0004 | 0.0004 | 0.000445 | 0.0004 | Mediana | 0.0005 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 4 | 4 | 4 | 4 | ≤2 | Absoluta | 4 | 75 |
| Mem. peak | 0.633 | 0.578 | 0.631 | 0.738 | 0.631 | Mediana | 2.42 | 100 |
| Mem. final | 0.417 | 0.361 | 0.414 | 0.522 | 0.414 | Mediana | 2.21 | 100 |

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
| `0036d3b` | 2026-10-30 | 5/5 | 0.0463 | 0.0029 | 27 | 26 | 1 | 0.013 | 0.0005 | 0.001 | 4 | 0.578 | 0.361 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0476 | 0.003 | 27 | 26 | 1 | 0.013 | 0.0005 | 0.001 | 4 | 0.58 | 0.363 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0478 | 0.003 | 27 | 26 | 1 | 0.014 | 0.0005 | 0.001 | 4 | 0.581 | 0.365 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0465 | 0.003 | 27 | 26 | 1 | 0.012 | 0.0004 | 0.001 | 4 | 0.58 | 0.366 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0465 | 0.003 | 27 | 26 | 1 | 0.012 | 0.0004 | 0.001 | 4 | 0.582 | 0.366 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0465 | 0.003 | 27 | 26 | 1 | 0.012 | 0.0004 | 0.001 | 4 | 0.58 | 0.365 |
| `b706282` | 2026-11-02 | 5/5 | 0.0472 | 0.003 | 27 | 26 | 1 | 0.012 | 0.0004 | 0.001 | 4 | 0.58 | 0.366 |
| `e61af05` | 2026-11-03 | 5/5 | 0.0484 | 0.0029 | 27 | 26 | 1 | 0.014 | 0.0005 | 0.001 | 4 | 0.587 | 0.375 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0471 | 0.0029 | 27 | 26 | 1 | 0.013 | 0.0005 | 0.001 | 4 | 0.588 | 0.375 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0486 | 0.003 | 27 | 26 | 1 | 0.013 | 0.0005 | 0.001 | 4 | 0.589 | 0.376 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0504 | 0.0031 | 27 | 26 | 1 | 0.013 | 0.0005 | 0.001 | 4 | 2.42 | 2.21 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0507 | 0.0029 | 27 | 26 | 1 | 0.014 | 0.0005 | 0.001 | 4 | 2.42 | 2.21 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0551 | 0.0031 | 36 | 26 | 10 | 0.018 | 0.0005 | 0.001 | 4 | 0.631 | 0.408 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0563 | 0.0031 | 36 | 26 | 10 | 0.016 | 0.0004 | 0.001 | 4 | 0.632 | 0.415 |
| `725d165` | 2026-11-10 | 3/3 | 0.0559 | 0.0031 | 36 | 26 | 10 | 0.015 | 0.0004 | 0.001 | 4 | 0.633 | 0.415 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.056 | 0.003 | 36 | 26 | 10 | 0.014 | 0.0004 | 0.001 | 4 | 0.632 | 0.417 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.055 | 0.0031 | 36 | 26 | 10 | 0.015 | 0.0004 | 0.001 | 4 | 0.63 | 0.415 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0543 | 0.0029 | 36 | 26 | 10 | 0.015 | 0.0004 | 0.001 | 4 | 0.63 | 0.414 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0557 | 0.0031 | 36 | 26 | 10 | 0.015 | 0.0004 | 0.001 | 4 | 0.632 | 0.415 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0557 | 0.0031 | 36 | 26 | 10 | 0.015 | 0.0004 | 0.001 | 4 | 0.631 | 0.415 |
| `287be7d` | 2026-12-10 | 5/5 | 0.0561 | 0.0031 | 36 | 26 | 10 | 0.013 | 0.0004 | 0.001 | 4 | 0.63 | 0.416 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0549 | 0.0032 | 36 | 26 | 10 | 0.017 | 0.0005 | 0.001 | 4 | 0.631 | 0.415 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0549 | 0.0031 | 36 | 26 | 10 | 0.015 | 0.0004 | 0.001 | 4 | 0.63 | 0.414 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0549 | 0.003 | 36 | 26 | 10 | 0.017 | 0.0005 | 0.001 | 4 | 0.631 | 0.414 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0563 | 0.0031 | 36 | 26 | 10 | 0.014 | 0.0004 | 0.001 | 4 | 0.631 | 0.414 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0547 | 0.0029 | 36 | 26 | 10 | 0.018 | 0.0005 | 0.001 | 4 | 0.633 | 0.414 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0547 | 0.0029 | 36 | 26 | 10 | 0.018 | 0.0005 | 0.001 | 4 | 0.632 | 0.415 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0549 | 0.0031 | 36 | 26 | 10 | 0.014 | 0.0004 | 0.001 | 4 | 0.632 | 0.416 |
| `de79529` | 2026-12-20 | 3/3 | 0.0549 | 0.0031 | 36 | 26 | 10 | 0.014 | 0.0004 | 0.001 | 4 | 0.633 | 0.417 |

### `test_ac4_002_segundo_envio_para_el_mismo_bloque`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 72ac1e6 (2026-11-10 13:28:52) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC4-002] |
| Archivo de implementación | src/uso/checkout/tests/test_checkout_de_constancia.py |
| Criterio de aceptación | AC4: Registro asociado al bloque y no editable |
| Descripción del criterio | Una vez enviado, el registro debe quedar asociado al bloque y no debe ser editable por otras personas ni pasados 10 minutos desde su registro. Dentro de ese plazo, su autor puede corregirlo; editar no reinicia el plazo. |
| Descripción del caso de prueba | Segundo envío para el mismo bloque (asegurar que un bloque con check-out registrado no admite otro envío, aunque se repita la petición o se envíe dos veces a la vez) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.044 | 0.043 | 0.0441 | 0.044 | 0.0441 | Mediana | 0.0445 | 100 |
| Verificación | 0.0021 | 0.002 | 0.0021 | 0.00211 | 0.0021 | Mediana | 0.0022 | 100 |
| Consultas DB | 34 | 34 | 34 | 34 | 34 | Mediana | 34 | 100 |
| Lectura | 24 | 24 | 24 | 24 | 24 | Mediana | 24 | 100 |
| Escritura | 10 | 10 | 10 | 10 | 10 | Mediana | 10 | 100 |
| T. DB total | 0.012 | 0.01 | 0.012 | 0.0119 | 0.012 | Mediana | 0.014 | 100 |
| T. DB prom. | 0.0004 | 0.0003 | 0.0004 | 0.000359 | 0.0004 | Mediana | 0.0004 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 3 | 3 | 3 | 3 | ≤2 | Absoluta | 3 | 88 |
| Mem. peak | 0.632 | 0.63 | 0.631 | 0.631 | 0.631 | Mediana | 0.632 | 100 |
| Mem. final | 0.277 | 0.275 | 0.277 | 0.277 | 0.277 | Mediana | 0.278 | 100 |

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
| `0036d3b` | 2026-10-30 | 0/5 | 0.0377 | 0.0019 | 30 | 29 | 1 | 0.007 | 0.0002 | 0.001 | 5 | 0.58 | 0.236 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0396 | 0.002 | 30 | 29 | 1 | 0.008 | 0.0003 | 0.001 | 5 | 0.58 | 0.236 |
| `da01bef` | 2026-11-02 | 0/5 | 0.0401 | 0.0021 | 30 | 29 | 1 | 0.008 | 0.0003 | 0.001 | 5 | 0.581 | 0.238 |
| `29a9106` | 2026-11-02 | 0/5 | 0.0388 | 0.002 | 30 | 29 | 1 | 0.007 | 0.0002 | 0.001 | 5 | 0.58 | 0.236 |
| `48375c8` | 2026-11-02 | 0/5 | 0.0382 | 0.002 | 30 | 29 | 1 | 0.007 | 0.0002 | 0.001 | 5 | 0.581 | 0.237 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0393 | 0.002 | 30 | 29 | 1 | 0.008 | 0.0003 | 0.001 | 5 | 0.58 | 0.235 |
| `b706282` | 2026-11-02 | 0/5 | 0.0391 | 0.002 | 30 | 29 | 1 | 0.007 | 0.0002 | 0.001 | 5 | 0.581 | 0.236 |
| `e61af05` | 2026-11-03 | 0/5 | 0.0395 | 0.002 | 30 | 29 | 1 | 0.008 | 0.0003 | 0.001 | 5 | 0.581 | 0.237 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0.0388 | 0.002 | 30 | 29 | 1 | 0.009 | 0.0003 | 0.001 | 5 | 0.579 | 0.237 |
| `be6edc7` | 2026-11-09 | 0/5 | 0.04 | 0.002 | 30 | 29 | 1 | 0.009 | 0.0003 | 0.001 | 5 | 0.579 | 0.236 |
| `561bba1` | 2026-11-09 | 0/5 | 0.0411 | 0.002 | 30 | 29 | 1 | 0.008 | 0.0003 | 0.001 | 5 | 2.41 | 2.07 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0.0423 | 0.0022 | 30 | 29 | 1 | 0.008 | 0.0003 | 0.001 | 5 | 2.41 | 2.07 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0439 | 0.0021 | 34 | 24 | 10 | 0.014 | 0.0004 | 0.001 | 3 | 0.631 | 0.277 |
| `0190b2b` | 2026-11-10 | 3/3 | 0.0439 | 0.0021 | 34 | 24 | 10 | 0.014 | 0.0004 | 0.001 | 3 | 0.631 | 0.276 |
| `725d165` | 2026-11-10 | 3/3 | 0.0439 | 0.0021 | 34 | 24 | 10 | 0.013 | 0.0004 | 0.001 | 3 | 0.632 | 0.278 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0444 | 0.0021 | 34 | 24 | 10 | 0.013 | 0.0004 | 0.001 | 3 | 0.632 | 0.278 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0445 | 0.0022 | 34 | 24 | 10 | 0.01 | 0.0003 | 0.001 | 3 | 0.631 | 0.277 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0445 | 0.0022 | 34 | 24 | 10 | 0.01 | 0.0003 | 0.001 | 3 | 0.631 | 0.277 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0443 | 0.0021 | 34 | 24 | 10 | 0.011 | 0.0003 | 0.001 | 3 | 0.63 | 0.276 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0443 | 0.0021 | 34 | 24 | 10 | 0.011 | 0.0003 | 0.001 | 3 | 0.631 | 0.276 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0443 | 0.0021 | 34 | 24 | 10 | 0.011 | 0.0003 | 0.001 | 3 | 0.631 | 0.277 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0441 | 0.0021 | 34 | 24 | 10 | 0.011 | 0.0003 | 0.001 | 3 | 0.632 | 0.277 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0441 | 0.0021 | 34 | 24 | 10 | 0.011 | 0.0003 | 0.001 | 3 | 0.631 | 0.275 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0436 | 0.002 | 34 | 24 | 10 | 0.013 | 0.0004 | 0.001 | 3 | 0.632 | 0.275 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0437 | 0.0022 | 34 | 24 | 10 | 0.012 | 0.0004 | 0.001 | 3 | 0.631 | 0.276 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.043 | 0.0021 | 34 | 24 | 10 | 0.012 | 0.0004 | 0.001 | 3 | 0.632 | 0.278 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.043 | 0.0021 | 34 | 24 | 10 | 0.012 | 0.0004 | 0.001 | 3 | 0.63 | 0.276 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0444 | 0.0021 | 34 | 24 | 10 | 0.012 | 0.0004 | 0.001 | 3 | 0.632 | 0.278 |
| `de79529` | 2026-12-20 | 3/3 | 0.044 | 0.0021 | 34 | 24 | 10 | 0.012 | 0.0004 | 0.001 | 3 | 0.632 | 0.277 |

### `test_ac4_003_edicion_de_un_checkout_enviado`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 72ac1e6 (2026-11-10 13:28:52) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC4-003] |
| Archivo de implementación | src/uso/checkout/tests/test_checkout_de_constancia.py |
| Criterio de aceptación | AC4: Registro asociado al bloque y no editable |
| Descripción del criterio | Una vez enviado, el registro debe quedar asociado al bloque y no debe ser editable por otras personas ni pasados 10 minutos desde su registro. Dentro de ese plazo, su autor puede corregirlo; editar no reinicia el plazo. |
| Descripción del caso de prueba | Edición de un check-out enviado (verificar que solo su autor puede corregir el check-out durante los 10 minutos siguientes a su registro, y que pasado ese plazo, o por otra persona, se rechaza sin cambios) |
| Nota | Manda el sistema (ADR-15-03): el autor puede corregir el check-out durante los 10 minutos siguientes a su registro (ver docs/uso.md). A los 10 minutos exactos todavía puede; el caso prueba un segundo después. Que el registro no cambió con el intento de la otra cuenta se lee en Ejecución, antes de que su autor lo edite. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0806 | 0.0806 | 0.0821 | 0.082 | 0.0821 | Mediana | 0.0835 | 100 |
| Verificación | 0.0021 | 0.002 | 0.0021 | 0.00206 | 0.0021 | Mediana | 0.0021 | 100 |
| Consultas DB | 41 | 41 | 41 | 41 | 41 | Mediana | 41 | 100 |
| Lectura | 36 | 36 | 36 | 36 | 36 | Mediana | 36 | 100 |
| Escritura | 5 | 5 | 5 | 5 | 5 | Mediana | 5 | 100 |
| T. DB total | 0.015 | 0.015 | 0.017 | 0.0176 | 0.017 | Mediana | 0.021 | 100 |
| T. DB prom. | 0.0004 | 0.0004 | 0.0004 | 0.000429 | 0.0004 | Mediana | 0.0005 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 1.51 | 1.5 | 1.51 | 1.51 | 1.51 | Mediana | 1.51 | 100 |
| Mem. final | 1.18 | 1.18 | 1.18 | 1.18 | 1.18 | Mediana | 1.18 | 100 |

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
| `0036d3b` | 2026-10-30 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00419 | 0.00292 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00419 | 0.00292 |
| `da01bef` | 2026-11-02 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00419 | 0.00292 |
| `29a9106` | 2026-11-02 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00419 | 0.00292 |
| `48375c8` | 2026-11-02 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00419 | 0.00292 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00419 | 0.00292 |
| `b706282` | 2026-11-02 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00419 | 0.00292 |
| `e61af05` | 2026-11-03 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00419 | 0.00292 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00419 | 0.00292 |
| `be6edc7` | 2026-11-09 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00419 | 0.00292 |
| `561bba1` | 2026-11-09 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00419 | 0.00292 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00419 | 0.00292 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0835 | 0.0021 | 41 | 36 | 5 | 0.017 | 0.0004 | 0.001 | 0 | 1.51 | 1.18 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0821 | 0.0021 | 41 | 36 | 5 | 0.018 | 0.0004 | 0.001 | 0 | 1.51 | 1.18 |
| `725d165` | 2026-11-10 | 3/3 | 0.0821 | 0.002 | 41 | 36 | 5 | 0.018 | 0.0004 | 0.001 | 0 | 1.51 | 1.18 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0814 | 0.0021 | 41 | 36 | 5 | 0.021 | 0.0005 | 0.001 | 0 | 1.51 | 1.18 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0827 | 0.002 | 41 | 36 | 5 | 0.02 | 0.0005 | 0.001 | 0 | 1.51 | 1.18 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0827 | 0.002 | 41 | 36 | 5 | 0.019 | 0.0005 | 0.001 | 0 | 1.51 | 1.18 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0829 | 0.0021 | 41 | 36 | 5 | 0.02 | 0.0005 | 0.001 | 0 | 1.51 | 1.18 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0829 | 0.0021 | 41 | 36 | 5 | 0.02 | 0.0005 | 0.001 | 0 | 1.51 | 1.18 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0829 | 0.0021 | 41 | 36 | 5 | 0.016 | 0.0004 | 0.001 | 0 | 1.51 | 1.18 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0815 | 0.002 | 41 | 36 | 5 | 0.016 | 0.0004 | 0.001 | 0 | 1.51 | 1.18 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0815 | 0.002 | 41 | 36 | 5 | 0.016 | 0.0004 | 0.001 | 0 | 1.51 | 1.18 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0814 | 0.0021 | 41 | 36 | 5 | 0.017 | 0.0004 | 0.001 | 0 | 1.51 | 1.18 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0814 | 0.0021 | 41 | 36 | 5 | 0.018 | 0.0004 | 0.001 | 0 | 1.51 | 1.18 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0809 | 0.002 | 41 | 36 | 5 | 0.016 | 0.0004 | 0.001 | 0 | 1.51 | 1.18 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0809 | 0.002 | 41 | 36 | 5 | 0.016 | 0.0004 | 0.001 | 0 | 1.5 | 1.18 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0823 | 0.0021 | 41 | 36 | 5 | 0.016 | 0.0004 | 0.001 | 0 | 1.51 | 1.18 |
| `de79529` | 2026-12-20 | 3/3 | 0.0806 | 0.0021 | 41 | 36 | 5 | 0.015 | 0.0004 | 0.001 | 0 | 1.51 | 1.18 |

### `test_ac4_004_conservacion_del_checklist_respondido`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 0036d3b (2026-10-30 12:12:44) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC4-004] |
| Archivo de implementación | src/uso/checkout/tests/test_checkout_de_constancia.py |
| Criterio de aceptación | AC4: Registro asociado al bloque y no editable |
| Descripción del criterio | Una vez enviado, el registro debe quedar asociado al bloque y no debe ser editable por otras personas ni pasados 10 minutos desde su registro. Dentro de ese plazo, su autor puede corregirlo; editar no reinicia el plazo. |
| Descripción del caso de prueba | Conservación del checklist respondido (comprobar que el registro conserva las preguntas tal como se respondieron, aunque el administrador cambie después el listado) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0141 | 0.0133 | 0.0141 | 0.014 | 0.0141 | Mediana | 0.0146 | 100 |
| Verificación | 0.0013 | 0.0012 | 0.0013 | 0.00129 | 0.0013 | Mediana | 0.0014 | 100 |
| Consultas DB | 7 | 7 | 7 | 7.41 | 7 | Mediana | 8 | 100 |
| Lectura | 7 | 7 | 7 | 7.41 | 7 | Mediana | 8 | 100 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.004 | 0.003 | 0.004 | 0.00393 | 0.004 | Mediana | 0.005 | 100 |
| T. DB prom. | 0.0006 | 0.0004 | 0.0006 | 0.000552 | 0.0006 | Mediana | 0.0007 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.154 | 0.152 | 0.155 | 0.168 | 0.155 | Mediana | 0.193 | 100 |
| Mem. final | 0.0748 | 0.0744 | 0.0759 | 0.078 | 0.0759 | Mediana | 0.0854 | 100 |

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
| `0036d3b` | 2026-10-30 | 5/5 | 0.0136 | 0.0012 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 0 | 0.182 | 0.0804 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0135 | 0.0013 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 0 | 0.181 | 0.0796 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0136 | 0.0013 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 0 | 0.183 | 0.0812 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0136 | 0.0012 | 8 | 8 | 0 | 0.003 | 0.0004 | 0.001 | 0 | 0.182 | 0.0802 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0136 | 0.0012 | 8 | 8 | 0 | 0.003 | 0.0004 | 0.001 | 0 | 0.182 | 0.0807 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0133 | 0.0012 | 8 | 8 | 0 | 0.003 | 0.0004 | 0.001 | 0 | 0.182 | 0.0802 |
| `b706282` | 2026-11-02 | 5/5 | 0.0137 | 0.0013 | 8 | 8 | 0 | 0.003 | 0.0004 | 0.001 | 0 | 0.182 | 0.0807 |
| `e61af05` | 2026-11-03 | 5/5 | 0.014 | 0.0012 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 0 | 0.19 | 0.0829 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0137 | 0.0012 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 0 | 0.192 | 0.0839 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0138 | 0.0012 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 0 | 0.193 | 0.0854 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0142 | 0.0012 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 0 | 0.193 | 0.0846 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0138 | 0.0012 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 0 | 0.192 | 0.0843 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0141 | 0.0013 | 7 | 7 | 0 | 0.005 | 0.0007 | 0.001 | 0 | 0.152 | 0.0744 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0145 | 0.0013 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.155 | 0.0757 |
| `725d165` | 2026-11-10 | 3/3 | 0.0145 | 0.0013 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.155 | 0.0757 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0141 | 0.0013 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.155 | 0.0761 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0142 | 0.0013 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.154 | 0.0748 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0142 | 0.0013 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.155 | 0.076 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0146 | 0.0014 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.155 | 0.0754 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0146 | 0.0014 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.155 | 0.0756 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0146 | 0.0014 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.154 | 0.0748 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0141 | 0.0014 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.154 | 0.0753 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0141 | 0.0014 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.154 | 0.0747 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0141 | 0.0013 | 7 | 7 | 0 | 0.005 | 0.0007 | 0.001 | 0 | 0.155 | 0.0759 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0142 | 0.0013 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.154 | 0.0753 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0139 | 0.0013 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.154 | 0.075 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0139 | 0.0013 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.154 | 0.0751 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0141 | 0.0013 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.154 | 0.0744 |
| `de79529` | 2026-12-20 | 3/3 | 0.0141 | 0.0013 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.154 | 0.0748 |

### `test_ac5_001_autor_y_fecha_del_envio`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 0036d3b (2026-10-30 12:12:44) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC5-001] |
| Archivo de implementación | src/uso/checkout/tests/test_checkout_de_constancia.py |
| Criterio de aceptación | AC5: Autor y fecha registrados automáticamente |
| Descripción del criterio | El check-out debe registrar automáticamente quién lo completó y la fecha y hora de envío. |
| Descripción del caso de prueba | Autor, fecha y hora del envío (confirmar que el registro guarda automáticamente quién completó el check-out y cuándo lo envió) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.028 | 0.0218 | 0.0278 | 0.0258 | 0.0278 | Mediana | 0.0293 | 100 |
| Verificación | 0.0021 | 0.0019 | 0.0021 | 0.00208 | 0.0021 | Mediana | 0.0022 | 100 |
| Consultas DB | 22 | 12 | 22 | 17.9 | 22 | Mediana | 22 | 100 |
| Lectura | 12 | 11 | 12 | 11.6 | 12 | Mediana | 12 | 100 |
| Escritura | 10 | 1 | 10 | 6.28 | 10 | Mediana | 10 | 100 |
| T. DB total | 0.007 | 0.005 | 0.006 | 0.00662 | 0.006 | Mediana | 0.01 | 100 |
| T. DB prom. | 0.0003 | 0.0003 | 0.0004 | 0.000386 | 0.0004 | Mediana | 0.0005 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 3 | 3 | 3 | 3 | ≤2 | Absoluta | 3 | 88 |
| Mem. peak | 0.632 | 0.579 | 0.631 | 0.737 | 0.631 | Mediana | 2.41 | 100 |
| Mem. final | 0.23 | 0.193 | 0.229 | 0.341 | 0.229 | Mediana | 2.03 | 100 |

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
| `0036d3b` | 2026-10-30 | 5/5 | 0.022 | 0.0019 | 12 | 11 | 1 | 0.005 | 0.0004 | 0.001 | 3 | 0.579 | 0.193 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.022 | 0.0021 | 12 | 11 | 1 | 0.005 | 0.0004 | 0.001 | 3 | 0.579 | 0.194 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0219 | 0.002 | 12 | 11 | 1 | 0.005 | 0.0004 | 0.001 | 3 | 0.581 | 0.195 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0218 | 0.0022 | 12 | 11 | 1 | 0.005 | 0.0004 | 0.001 | 3 | 0.582 | 0.195 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0218 | 0.0022 | 12 | 11 | 1 | 0.005 | 0.0004 | 0.001 | 3 | 0.583 | 0.196 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0218 | 0.0022 | 12 | 11 | 1 | 0.005 | 0.0004 | 0.001 | 3 | 0.58 | 0.194 |
| `b706282` | 2026-11-02 | 5/5 | 0.0219 | 0.002 | 12 | 11 | 1 | 0.006 | 0.0005 | 0.001 | 3 | 0.581 | 0.195 |
| `e61af05` | 2026-11-03 | 3/3 | 0.0219 | 0.002 | 12 | 11 | 1 | 0.006 | 0.0005 | 0.001 | 3 | 0.581 | 0.195 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0218 | 0.0021 | 12 | 11 | 1 | 0.006 | 0.0005 | 0.001 | 3 | 0.58 | 0.194 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0218 | 0.0021 | 12 | 11 | 1 | 0.006 | 0.0005 | 0.001 | 3 | 0.58 | 0.194 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0235 | 0.002 | 12 | 11 | 1 | 0.005 | 0.0004 | 0.001 | 3 | 2.41 | 2.03 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0239 | 0.002 | 12 | 11 | 1 | 0.005 | 0.0004 | 0.001 | 3 | 2.41 | 2.03 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.029 | 0.0021 | 22 | 12 | 10 | 0.009 | 0.0004 | 0.001 | 3 | 0.631 | 0.229 |
| `0190b2b` | 2026-11-10 | 3/3 | 0.0284 | 0.0021 | 22 | 12 | 10 | 0.008 | 0.0004 | 0.001 | 3 | 0.631 | 0.229 |
| `725d165` | 2026-11-10 | 3/3 | 0.028 | 0.0021 | 22 | 12 | 10 | 0.008 | 0.0004 | 0.001 | 3 | 0.631 | 0.229 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0278 | 0.0021 | 22 | 12 | 10 | 0.009 | 0.0004 | 0.001 | 3 | 0.632 | 0.23 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0279 | 0.0021 | 22 | 12 | 10 | 0.006 | 0.0003 | 0.001 | 3 | 0.63 | 0.228 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0279 | 0.0021 | 22 | 12 | 10 | 0.006 | 0.0003 | 0.001 | 3 | 0.63 | 0.228 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0293 | 0.0021 | 22 | 12 | 10 | 0.007 | 0.0003 | 0.001 | 3 | 0.632 | 0.23 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0293 | 0.0021 | 22 | 12 | 10 | 0.007 | 0.0003 | 0.001 | 3 | 0.631 | 0.229 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0293 | 0.0021 | 22 | 12 | 10 | 0.007 | 0.0003 | 0.001 | 3 | 0.631 | 0.229 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0276 | 0.0021 | 22 | 12 | 10 | 0.006 | 0.0003 | 0.001 | 3 | 0.632 | 0.23 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0276 | 0.0021 | 22 | 12 | 10 | 0.006 | 0.0003 | 0.001 | 3 | 0.631 | 0.229 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0285 | 0.0021 | 22 | 12 | 10 | 0.008 | 0.0004 | 0.001 | 3 | 0.631 | 0.229 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.028 | 0.0021 | 22 | 12 | 10 | 0.007 | 0.0003 | 0.001 | 3 | 0.631 | 0.229 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0283 | 0.002 | 22 | 12 | 10 | 0.01 | 0.0005 | 0.001 | 3 | 0.63 | 0.228 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0283 | 0.002 | 22 | 12 | 10 | 0.01 | 0.0005 | 0.001 | 3 | 0.631 | 0.229 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.028 | 0.0021 | 22 | 12 | 10 | 0.007 | 0.0003 | 0.001 | 3 | 0.632 | 0.23 |
| `de79529` | 2026-12-20 | 3/3 | 0.028 | 0.0021 | 22 | 12 | 10 | 0.007 | 0.0003 | 0.001 | 3 | 0.632 | 0.23 |

### `test_ac5_002_autor_y_hora_no_falsificables`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 0036d3b (2026-10-30 12:12:44) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC5-002] |
| Archivo de implementación | src/uso/checkout/tests/test_checkout_de_constancia.py |
| Criterio de aceptación | AC5: Autor y fecha registrados automáticamente |
| Descripción del criterio | El check-out debe registrar automáticamente quién lo completó y la fecha y hora de envío. |
| Descripción del caso de prueba | Autor y hora no falsificables (asegurar que el autor y la hora se toman de la sesión y del servidor, ignorando valores enviados en la petición) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0284 | 0.0215 | 0.0277 | 0.0257 | 0.0277 | Mediana | 0.029 | 100 |
| Verificación | 0.002 | 0.002 | 0.0021 | 0.0021 | 0.0021 | Mediana | 0.0022 | 100 |
| Consultas DB | 22 | 12 | 22 | 17.9 | 22 | Mediana | 22 | 100 |
| Lectura | 12 | 11 | 12 | 11.6 | 12 | Mediana | 12 | 100 |
| Escritura | 10 | 1 | 10 | 6.28 | 10 | Mediana | 10 | 100 |
| T. DB total | 0.007 | 0.005 | 0.006 | 0.00645 | 0.006 | Mediana | 0.009 | 100 |
| T. DB prom. | 0.0003 | 0.0003 | 0.0004 | 0.000376 | 0.0004 | Mediana | 0.0005 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 3 | 3 | 3 | 3 | ≤2 | Absoluta | 3 | 88 |
| Mem. peak | 0.632 | 0.579 | 0.632 | 0.737 | 0.632 | Mediana | 2.41 | 100 |
| Mem. final | 0.229 | 0.193 | 0.229 | 0.341 | 0.229 | Mediana | 2.03 | 100 |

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
| `0036d3b` | 2026-10-30 | 5/5 | 0.0215 | 0.0021 | 12 | 11 | 1 | 0.005 | 0.0004 | 0.001 | 3 | 0.579 | 0.193 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0218 | 0.0022 | 12 | 11 | 1 | 0.006 | 0.0005 | 0.001 | 3 | 0.581 | 0.194 |
| `da01bef` | 2026-11-02 | 5/5 | 0.022 | 0.002 | 12 | 11 | 1 | 0.006 | 0.0005 | 0.001 | 3 | 0.581 | 0.194 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0218 | 0.0021 | 12 | 11 | 1 | 0.005 | 0.0004 | 0.001 | 3 | 0.583 | 0.196 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0218 | 0.0021 | 12 | 11 | 1 | 0.005 | 0.0004 | 0.001 | 3 | 0.582 | 0.195 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0218 | 0.0021 | 12 | 11 | 1 | 0.005 | 0.0004 | 0.001 | 3 | 0.581 | 0.195 |
| `b706282` | 2026-11-02 | 5/5 | 0.0218 | 0.0021 | 12 | 11 | 1 | 0.006 | 0.0005 | 0.001 | 3 | 0.581 | 0.194 |
| `e61af05` | 2026-11-03 | 3/3 | 0.0218 | 0.0021 | 12 | 11 | 1 | 0.006 | 0.0005 | 0.001 | 3 | 0.581 | 0.194 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0216 | 0.0021 | 12 | 11 | 1 | 0.006 | 0.0005 | 0.001 | 3 | 0.581 | 0.195 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0216 | 0.0021 | 12 | 11 | 1 | 0.006 | 0.0005 | 0.001 | 3 | 0.581 | 0.194 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0237 | 0.0021 | 12 | 11 | 1 | 0.005 | 0.0004 | 0.001 | 3 | 2.41 | 2.03 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0243 | 0.0021 | 12 | 11 | 1 | 0.006 | 0.0005 | 0.001 | 3 | 2.41 | 2.03 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.029 | 0.0022 | 22 | 12 | 10 | 0.007 | 0.0003 | 0.001 | 3 | 0.633 | 0.23 |
| `0190b2b` | 2026-11-10 | 3/3 | 0.029 | 0.0022 | 22 | 12 | 10 | 0.007 | 0.0003 | 0.001 | 3 | 0.632 | 0.229 |
| `725d165` | 2026-11-10 | 3/3 | 0.028 | 0.0021 | 22 | 12 | 10 | 0.007 | 0.0003 | 0.001 | 3 | 0.632 | 0.229 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0274 | 0.002 | 22 | 12 | 10 | 0.006 | 0.0003 | 0.001 | 3 | 0.632 | 0.229 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0277 | 0.0021 | 22 | 12 | 10 | 0.006 | 0.0003 | 0.001 | 3 | 0.633 | 0.23 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0277 | 0.0021 | 22 | 12 | 10 | 0.006 | 0.0003 | 0.001 | 3 | 0.633 | 0.23 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0286 | 0.0022 | 22 | 12 | 10 | 0.007 | 0.0003 | 0.001 | 3 | 0.632 | 0.229 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0286 | 0.0022 | 22 | 12 | 10 | 0.007 | 0.0003 | 0.001 | 3 | 0.632 | 0.229 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0286 | 0.0021 | 22 | 12 | 10 | 0.007 | 0.0003 | 0.001 | 3 | 0.632 | 0.229 |
| `69c938b` | 2026-12-15 | 5/5 | 0.028 | 0.0021 | 22 | 12 | 10 | 0.009 | 0.0004 | 0.001 | 3 | 0.632 | 0.23 |
| `eed76db` | 2026-12-15 | 3/3 | 0.028 | 0.0021 | 22 | 12 | 10 | 0.009 | 0.0004 | 0.001 | 3 | 0.632 | 0.229 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0277 | 0.0021 | 22 | 12 | 10 | 0.006 | 0.0003 | 0.001 | 3 | 0.631 | 0.229 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.029 | 0.0021 | 22 | 12 | 10 | 0.008 | 0.0004 | 0.001 | 3 | 0.632 | 0.229 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.028 | 0.0021 | 22 | 12 | 10 | 0.007 | 0.0003 | 0.001 | 3 | 0.633 | 0.23 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.028 | 0.0021 | 22 | 12 | 10 | 0.007 | 0.0003 | 0.001 | 3 | 0.633 | 0.23 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0284 | 0.002 | 22 | 12 | 10 | 0.007 | 0.0003 | 0.001 | 3 | 0.633 | 0.23 |
| `de79529` | 2026-12-20 | 3/3 | 0.0284 | 0.002 | 22 | 12 | 10 | 0.007 | 0.0003 | 0.001 | 3 | 0.632 | 0.229 |

### `test_ac5_003_autor_y_hora_visibles`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 72ac1e6 (2026-11-10 13:28:52) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC5-003] |
| Archivo de implementación | src/uso/checkout/tests/test_checkout_de_constancia.py |
| Criterio de aceptación | AC5: Autor y fecha registrados automáticamente |
| Descripción del criterio | El check-out debe registrar automáticamente quién lo completó y la fecha y hora de envío. |
| Descripción del caso de prueba | Autor y hora visibles en el registro (verificar que al consultar el check-out se muestran quién lo registró y cuándo) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0155 | 0.0149 | 0.0151 | 0.0152 | 0.0151 | Mediana | 0.0155 | 100 |
| Verificación | 0.0003 | 0.0002 | 0.0003 | 0.000294 | 0.0003 | Mediana | 0.0003 | 100 |
| Consultas DB | 7 | 7 | 7 | 7 | 7 | Mediana | 7 | 100 |
| Lectura | 7 | 7 | 7 | 7 | 7 | Mediana | 7 | 100 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.004 | 0.003 | 0.004 | 0.004 | 0.004 | Mediana | 0.005 | 100 |
| T. DB prom. | 0.0006 | 0.0004 | 0.0006 | 0.000576 | 0.0006 | Mediana | 0.0007 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.183 | 0.18 | 0.184 | 0.184 | 0.184 | Mediana | 0.185 | 100 |
| Mem. final | 0.112 | 0.109 | 0.113 | 0.113 | 0.113 | Mediana | 0.113 | 100 |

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
| `0036d3b` | 2026-10-30 | 0/5 | 0.0143 | 0.0005 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 0 | 0.201 | 0.107 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0147 | 0.0005 | 8 | 8 | 0 | 0.005 | 0.0006 | 0.001 | 0 | 0.201 | 0.108 |
| `da01bef` | 2026-11-02 | 0/5 | 0.0146 | 0.0005 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 0 | 0.201 | 0.108 |
| `29a9106` | 2026-11-02 | 0/5 | 0.0147 | 0.0005 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 0 | 0.201 | 0.108 |
| `48375c8` | 2026-11-02 | 0/5 | 0.0144 | 0.0005 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 0 | 0.201 | 0.108 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0146 | 0.0005 | 8 | 8 | 0 | 0.005 | 0.0006 | 0.001 | 0 | 0.201 | 0.107 |
| `b706282` | 2026-11-02 | 0/5 | 0.0147 | 0.0005 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 0 | 0.202 | 0.108 |
| `e61af05` | 2026-11-03 | 0/5 | 0.0145 | 0.0005 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 0 | 0.212 | 0.113 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0.0149 | 0.0005 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 0 | 0.214 | 0.115 |
| `be6edc7` | 2026-11-09 | 0/5 | 0.0144 | 0.0005 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 0 | 0.215 | 0.116 |
| `561bba1` | 2026-11-09 | 0/5 | 0.0153 | 0.0005 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 0 | 0.216 | 0.116 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0.015 | 0.0006 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 0 | 0.215 | 0.116 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.015 | 0.0003 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.18 | 0.109 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0151 | 0.0003 | 7 | 7 | 0 | 0.005 | 0.0007 | 0.001 | 0 | 0.184 | 0.113 |
| `725d165` | 2026-11-10 | 3/3 | 0.0151 | 0.0003 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.184 | 0.113 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0151 | 0.0002 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.184 | 0.113 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.015 | 0.0003 | 7 | 7 | 0 | 0.003 | 0.0004 | 0.001 | 0 | 0.184 | 0.113 |
| `50acfac` | 2026-11-23 | 3/3 | 0.015 | 0.0003 | 7 | 7 | 0 | 0.003 | 0.0004 | 0.001 | 0 | 0.183 | 0.112 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0155 | 0.0003 | 7 | 7 | 0 | 0.005 | 0.0007 | 0.001 | 0 | 0.184 | 0.113 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0155 | 0.0003 | 7 | 7 | 0 | 0.005 | 0.0007 | 0.001 | 0 | 0.184 | 0.113 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0155 | 0.0003 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.184 | 0.113 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0149 | 0.0003 | 7 | 7 | 0 | 0.003 | 0.0004 | 0.001 | 0 | 0.183 | 0.112 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0149 | 0.0003 | 7 | 7 | 0 | 0.003 | 0.0004 | 0.001 | 0 | 0.184 | 0.113 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0153 | 0.0003 | 7 | 7 | 0 | 0.005 | 0.0007 | 0.001 | 0 | 0.184 | 0.113 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0149 | 0.0003 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.185 | 0.113 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0149 | 0.0003 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.184 | 0.113 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0149 | 0.0003 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.184 | 0.113 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0155 | 0.0003 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.183 | 0.112 |
| `de79529` | 2026-12-20 | 3/3 | 0.0155 | 0.0003 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.183 | 0.112 |

### `test_ac6_001_ausencia_registrada_como_inasistencia`

| Campo | Valor |
| --- | --- |
| Salud | 0/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | - |
| Repeticiones PASSED (última ejecución) | 0/2 |
| Caso de prueba | [AC6-001] |
| Archivo de implementación | src/uso/checkout/tests/test_checkout_de_constancia.py |
| Criterio de aceptación | AC6: Ausencia registrada como inasistencia |
| Descripción del criterio | Si el ítem de asistencia se marca como ausencia, la reserva debe quedar registrada como inasistencia en el historial del solicitante. Cuentan como inasistencia la ausencia marcada en el check-out, la reserva no confirmada a tiempo (US-03) y la cancelada en su misma semana. Una reserva de varios bloques es una sola inasistencia. |
| Descripción del caso de prueba | Ausencia registrada como inasistencia (confirmar que al marcar la ausencia la reserva queda como inasistencia en el historial del solicitante) |
| Nota | El envío sigue la redirección a la lista del día (US-14) para leer el aviso, que se muestra en la página siguiente. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0344 | - | - | - | - | - | - | 0 |
| Verificación | 0.0044 | - | - | - | - | - | - | 0 |
| Consultas DB | 21 | - | - | - | - | - | - | 0 |
| Lectura | 19 | - | - | - | - | - | - | 0 |
| Escritura | 2 | - | - | - | - | - | - | 0 |
| T. DB total | 0.014 | - | - | - | - | - | - | 0 |
| T. DB prom. | 0.0007 | - | - | - | - | - | - | 0 |
| Consulta lenta | 0.001 | - | - | - | - | - | - | 0 |
| Duplicadas (abs.) | 4 | - | - | - | ≤2 | Absoluta | 4 | 75 |
| Mem. peak | 0.494 | - | - | - | - | - | - | 0 |
| Mem. final | 0.271 | - | - | - | - | - | - | 0 |

```text
AssertionError: assert [] == [<Solicitud: ... Confirmada)>]
```

#### Observaciones QA

| Prioridad | Comentario |
| --- | --- |
| Alta | Defecto real en `main` (`d9c19fc`): la ausencia marcada en el check-out no cuenta como inasistencia. La vista guarda `Checkout.asistio=False` y muestra "Inasistencia registrada. No se requiere revisión de la sala.", pero la reserva no aparece en `Solicitud.objects.inasistencias()` y el historial del solicitante sigue diciendo "Confirmada".<br>Causa: `inasistencias()` (`solicitudes/models.py`) solo cuenta las reservas aceptadas que quedaron sin confirmar y las canceladas en la misma semana (su docstring dice "el check-out no anota ausencias"), y `estado_clave` no mira el check-out.<br>Corrección: que `inasistencias()` incluya las reservas con algún check-out `asistio=False`, contadas una vez por reserva, y que `estado_clave` lo refleje.<br>Impacto: una ausencia comprobada en la sala no llega a las sanciones de US-10 y US-12 (ADR-G-05). El dato no se pierde: `Checkout.asistio` queda guardado y se cuenta cuando se corrija. La misma corrección resuelve AC6-003 y AC6-004. |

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
| `0036d3b` | 2026-10-30 | 0/5 | 0.0515 | 0 | 13 | 12 | 1 | 0.006 | 0.0005 | 0.001 | 3 | 0.993 | 0.929 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0517 | 0 | 13 | 12 | 1 | 0.006 | 0.0005 | 0.001 | 3 | 0.992 | 0.928 |
| `da01bef` | 2026-11-02 | 0/5 | 0.0517 | 0 | 13 | 12 | 1 | 0.006 | 0.0005 | 0.001 | 3 | 0.992 | 0.928 |
| `29a9106` | 2026-11-02 | 0/5 | 0.052 | 0 | 13 | 12 | 1 | 0.006 | 0.0005 | 0.001 | 3 | 0.991 | 0.928 |
| `48375c8` | 2026-11-02 | 0/5 | 0.0516 | 0 | 13 | 12 | 1 | 0.006 | 0.0005 | 0.001 | 3 | 0.991 | 0.927 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0517 | 0 | 13 | 12 | 1 | 0.007 | 0.0005 | 0.001 | 3 | 0.993 | 0.929 |
| `b706282` | 2026-11-02 | 0/5 | 0.0509 | 0 | 13 | 12 | 1 | 0.007 | 0.0005 | 0.001 | 3 | 0.992 | 0.929 |
| `e61af05` | 2026-11-03 | 0/5 | 0.0512 | 0 | 13 | 12 | 1 | 0.006 | 0.0005 | 0.001 | 3 | 0.998 | 0.932 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0.0513 | 0 | 13 | 12 | 1 | 0.006 | 0.0005 | 0.001 | 3 | 0.998 | 0.933 |
| `be6edc7` | 2026-11-09 | 0/5 | 0.0515 | 0 | 13 | 12 | 1 | 0.006 | 0.0005 | 0.001 | 3 | 0.999 | 0.934 |
| `561bba1` | 2026-11-09 | 0/5 | 0.0552 | 0.0044 | 13 | 12 | 1 | 0.007 | 0.0005 | 0.001 | 3 | 2.83 | 2.77 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0.055 | 0.0045 | 13 | 12 | 1 | 0.006 | 0.0005 | 0.001 | 3 | 2.83 | 2.78 |
| `72ac1e6` | 2026-11-10 | 0/5 | 0.0346 | 0.0043 | 21 | 19 | 2 | 0.011 | 0.0005 | 0.001 | 4 | 0.492 | 0.27 |
| `0190b2b` | 2026-11-10 | 0/5 | 0.0354 | 0.0043 | 21 | 19 | 2 | 0.011 | 0.0005 | 0.001 | 4 | 0.493 | 0.271 |
| `725d165` | 2026-11-10 | 0/2 | 0.0348 | 0.0045 | 21 | 19 | 2 | 0.012 | 0.0006 | 0.001 | 4 | 0.493 | 0.271 |
| `9d2b77c` | 2026-11-10 | 0/5 | 0.0343 | 0.0045 | 21 | 19 | 2 | 0.01 | 0.0005 | 0.001 | 4 | 0.494 | 0.272 |
| `fe9d8f1` | 2026-11-23 | 0/5 | 0.0348 | 0.0044 | 21 | 19 | 2 | 0.011 | 0.0005 | 0.001 | 4 | 0.494 | 0.271 |
| `50acfac` | 2026-11-23 | 0/2 | 0.0347 | 0.0045 | 21 | 19 | 2 | 0.011 | 0.0005 | 0.001 | 4 | 0.493 | 0.271 |
| `63c714a` | 2026-12-10 | 0/5 | 0.0339 | 0.0046 | 21 | 19 | 2 | 0.01 | 0.0005 | 0.001 | 4 | 0.493 | 0.271 |
| `e6f50ac` | 2026-12-10 | 0/5 | 0.0348 | 0.0044 | 21 | 19 | 2 | 0.012 | 0.0006 | 0.001 | 4 | 0.493 | 0.271 |
| `287be7d` | 2026-12-10 | 0/5 | 0.0351 | 0.0044 | 21 | 19 | 2 | 0.012 | 0.0006 | 0.001 | 4 | 0.494 | 0.272 |
| `69c938b` | 2026-12-15 | 0/5 | 0.0338 | 0.0043 | 21 | 19 | 2 | 0.011 | 0.0005 | 0.001 | 4 | 0.493 | 0.271 |
| `eed76db` | 2026-12-15 | 0/2 | 0.0362 | 0.0046 | 21 | 19 | 2 | 0.01 | 0.0005 | 0.001 | 4 | 0.493 | 0.272 |
| `7770bef` | 2026-12-15 | 0/5 | 0.034 | 0.0044 | 21 | 19 | 2 | 0.011 | 0.0005 | 0.001 | 4 | 0.493 | 0.272 |
| `d9c19fc` | 2026-12-15 | 0/5 | 0.0349 | 0.0043 | 21 | 19 | 2 | 0.01 | 0.0005 | 0.001 | 4 | 0.494 | 0.272 |
| `0ee34aa` | 2026-12-20 | 0/5 | 0.0337 | 0.0045 | 21 | 19 | 2 | 0.01 | 0.0005 | 0.001 | 4 | 0.493 | 0.271 |
| `5f55e1f` | 2026-12-20 | 0/5 | 0.0349 | 0.0043 | 21 | 19 | 2 | 0.011 | 0.0005 | 0.001 | 4 | 0.493 | 0.271 |
| `758fc2d` | 2026-12-20 | 0/5 | 0.0346 | 0.0045 | 21 | 19 | 2 | 0.011 | 0.0005 | 0.001 | 4 | 0.494 | 0.273 |
| `de79529` | 2026-12-20 | 0/2 | 0.0344 | 0.0044 | 21 | 19 | 2 | 0.014 | 0.0007 | 0.001 | 4 | 0.494 | 0.271 |

### `test_ac6_002_asistencia_sin_inasistencia`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 72ac1e6 (2026-11-10 13:28:52) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC6-002] |
| Archivo de implementación | src/uso/checkout/tests/test_checkout_de_constancia.py |
| Criterio de aceptación | AC6: Ausencia registrada como inasistencia |
| Descripción del criterio | Si el ítem de asistencia se marca como ausencia, la reserva debe quedar registrada como inasistencia en el historial del solicitante. Cuentan como inasistencia la ausencia marcada en el check-out, la reserva no confirmada a tiempo (US-03) y la cancelada en su misma semana. Una reserva de varios bloques es una sola inasistencia. |
| Descripción del caso de prueba | Asistencia sin inasistencia (verificar que marcar la asistencia no agrega una inasistencia al solicitante) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0288 | 0.0279 | 0.0288 | 0.0287 | 0.0288 | Mediana | 0.0294 | 100 |
| Verificación | 0.0021 | 0.0021 | 0.0022 | 0.0022 | 0.0022 | Mediana | 0.0023 | 100 |
| Consultas DB | 22 | 22 | 22 | 22 | 22 | Mediana | 22 | 100 |
| Lectura | 12 | 12 | 12 | 12 | 12 | Mediana | 12 | 100 |
| Escritura | 10 | 10 | 10 | 10 | 10 | Mediana | 10 | 100 |
| T. DB total | 0.008 | 0.006 | 0.007 | 0.00682 | 0.007 | Mediana | 0.008 | 100 |
| T. DB prom. | 0.0004 | 0.0003 | 0.0003 | 0.000324 | 0.0003 | Mediana | 0.0004 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 3 | 3 | 3 | 3 | ≤2 | Absoluta | 3 | 88 |
| Mem. peak | 0.632 | 0.63 | 0.631 | 0.631 | 0.631 | Mediana | 0.633 | 100 |
| Mem. final | 0.239 | 0.237 | 0.238 | 0.238 | 0.238 | Mediana | 0.239 | 100 |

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
| `0036d3b` | 2026-10-30 | 0/5 | 0.0217 | 0 | 12 | 11 | 1 | 0.005 | 0.0004 | 0.001 | 3 | 0.577 | 0.193 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0218 | 0 | 12 | 11 | 1 | 0.005 | 0.0004 | 0.001 | 3 | 0.579 | 0.195 |
| `da01bef` | 2026-11-02 | 0/5 | 0.022 | 0 | 12 | 11 | 1 | 0.006 | 0.0005 | 0.001 | 3 | 0.581 | 0.196 |
| `29a9106` | 2026-11-02 | 0/5 | 0.0218 | 0 | 12 | 11 | 1 | 0.005 | 0.0004 | 0.001 | 3 | 0.579 | 0.194 |
| `48375c8` | 2026-11-02 | 0/5 | 0.0219 | 0 | 12 | 11 | 1 | 0.006 | 0.0005 | 0.001 | 3 | 0.582 | 0.197 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0218 | 0 | 12 | 11 | 1 | 0.006 | 0.0005 | 0.001 | 3 | 0.581 | 0.196 |
| `b706282` | 2026-11-02 | 0/5 | 0.0222 | 0 | 12 | 11 | 1 | 0.007 | 0.0006 | 0.001 | 3 | 0.581 | 0.196 |
| `e61af05` | 2026-11-03 | 0/5 | 0.0219 | 0 | 12 | 11 | 1 | 0.006 | 0.0005 | 0.001 | 3 | 0.581 | 0.196 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0.0219 | 0 | 12 | 11 | 1 | 0.005 | 0.0004 | 0.001 | 3 | 0.58 | 0.194 |
| `be6edc7` | 2026-11-09 | 0/5 | 0.0217 | 0 | 12 | 11 | 1 | 0.005 | 0.0004 | 0.001 | 3 | 0.579 | 0.194 |
| `561bba1` | 2026-11-09 | 0/5 | 0.0244 | 0.0013 | 12 | 11 | 1 | 0.005 | 0.0004 | 0.001 | 3 | 2.41 | 2.03 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0.0252 | 0.0012 | 12 | 11 | 1 | 0.005 | 0.0004 | 0.001 | 3 | 2.41 | 2.03 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0294 | 0.0023 | 22 | 12 | 10 | 0.008 | 0.0004 | 0.001 | 3 | 0.632 | 0.238 |
| `0190b2b` | 2026-11-10 | 3/3 | 0.0294 | 0.0022 | 22 | 12 | 10 | 0.008 | 0.0004 | 0.001 | 3 | 0.631 | 0.237 |
| `725d165` | 2026-11-10 | 3/3 | 0.0294 | 0.0022 | 22 | 12 | 10 | 0.007 | 0.0003 | 0.001 | 3 | 0.631 | 0.238 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0286 | 0.0021 | 22 | 12 | 10 | 0.006 | 0.0003 | 0.001 | 3 | 0.632 | 0.238 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.029 | 0.0023 | 22 | 12 | 10 | 0.007 | 0.0003 | 0.001 | 3 | 0.631 | 0.237 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0282 | 0.0023 | 22 | 12 | 10 | 0.007 | 0.0003 | 0.001 | 3 | 0.63 | 0.237 |
| `63c714a` | 2026-12-10 | 5/5 | 0.029 | 0.0023 | 22 | 12 | 10 | 0.006 | 0.0003 | 0.001 | 3 | 0.632 | 0.238 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.029 | 0.0023 | 22 | 12 | 10 | 0.006 | 0.0003 | 0.001 | 3 | 0.631 | 0.238 |
| `287be7d` | 2026-12-10 | 3/3 | 0.029 | 0.0023 | 22 | 12 | 10 | 0.006 | 0.0003 | 0.001 | 3 | 0.63 | 0.237 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0294 | 0.0021 | 22 | 12 | 10 | 0.006 | 0.0003 | 0.001 | 3 | 0.632 | 0.238 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0283 | 0.0021 | 22 | 12 | 10 | 0.006 | 0.0003 | 0.001 | 3 | 0.631 | 0.238 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0279 | 0.0021 | 22 | 12 | 10 | 0.006 | 0.0003 | 0.001 | 3 | 0.631 | 0.238 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.028 | 0.0022 | 22 | 12 | 10 | 0.007 | 0.0003 | 0.001 | 3 | 0.631 | 0.238 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0281 | 0.0022 | 22 | 12 | 10 | 0.007 | 0.0003 | 0.001 | 3 | 0.633 | 0.239 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0281 | 0.0022 | 22 | 12 | 10 | 0.007 | 0.0003 | 0.001 | 3 | 0.631 | 0.238 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0288 | 0.0021 | 22 | 12 | 10 | 0.008 | 0.0004 | 0.001 | 3 | 0.632 | 0.239 |
| `de79529` | 2026-12-20 | 3/3 | 0.0288 | 0.0021 | 22 | 12 | 10 | 0.008 | 0.0004 | 0.001 | 3 | 0.632 | 0.239 |

### `test_ac6_003_inasistencia_considerada_para_sancionar`

| Campo | Valor |
| --- | --- |
| Salud | 0/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | - |
| Repeticiones PASSED (última ejecución) | 0/2 |
| Caso de prueba | [AC6-003] |
| Archivo de implementación | src/uso/checkout/tests/test_checkout_de_constancia.py |
| Criterio de aceptación | AC6: Ausencia registrada como inasistencia |
| Descripción del criterio | Si el ítem de asistencia se marca como ausencia, la reserva debe quedar registrada como inasistencia en el historial del solicitante. Cuentan como inasistencia la ausencia marcada en el check-out, la reserva no confirmada a tiempo (US-03) y la cancelada en su misma semana. Una reserva de varios bloques es una sola inasistencia. |
| Descripción del caso de prueba | Inasistencia considerada para sancionar (comprobar que la inasistencia registrada por el check-out cuenta en el total que usa la administración para sancionar) |
| Nota | La pestaña Sanciones cuenta las inasistencias con `ArraySubquery`, que solo existe en PostgreSQL: con SQLite el test se detiene en el motor antes de su aserción.<br><br>La pestaña Sanciones es de US-12 y se mide con el caso, porque el criterio es que la inasistencia cuente ahí: un cambio de esa pestaña cambia también las métricas de este caso. Si baja su salud sin cambios de US-15, corresponde un ajuste `sum` sobre la métrica afectada, con su motivo aquí. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0536 | - | - | - | - | - | - | 0 |
| Verificación | 0.0005 | - | - | - | - | - | - | 0 |
| Consultas DB | 22 | - | - | - | - | - | - | 0 |
| Lectura | 19 | - | - | - | - | - | - | 0 |
| Escritura | 3 | - | - | - | - | - | - | 0 |
| T. DB total | 0.016 | - | - | - | - | - | - | 0 |
| T. DB prom. | 0.0007 | - | - | - | - | - | - | 0 |
| Consulta lenta | 0.004 | - | - | - | - | - | - | 0 |
| Duplicadas (abs.) | 3 | - | - | - | ≤2 | Absoluta | 3 | 88 |
| Mem. peak | 0.742 | - | - | - | - | - | - | 0 |
| Mem. final | 0.373 | - | - | - | - | - | - | 0 |

```text
AssertionError: assert '0' == '1'
```

#### Observaciones QA

| Prioridad | Comentario |
| --- | --- |
| Alta | Defecto real en `main` (`d9c19fc`): la inasistencia registrada por el check-out no aparece en la columna «Inasistencias» de la pestaña Sanciones del administrador.<br>Causa: la pestaña Sanciones (`historial_personas`) y el detalle de la persona (`detalle_de`) usan el mismo criterio de `inasistencias()`, que no cuenta los check-outs con `asistio=False`.<br>Corrección: la de AC6-001, contar en `inasistencias()` las reservas con check-out de ausencia.<br>Impacto: el administrador sanciona sin ver las ausencias comprobadas. El caso solo corre en PostgreSQL, porque la vista usa `ArraySubquery`. |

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
| `0036d3b` | 2026-10-30 | 0/5 | 0.0537 | 0.0003 | 15 | 14 | 1 | 0.008 | 0.0005 | 0.001 | 3 | 0.99 | 0.291 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0548 | 0.0002 | 15 | 14 | 1 | 0.008 | 0.0005 | 0.001 | 3 | 0.99 | 0.291 |
| `da01bef` | 2026-11-02 | 0/5 | 0.0546 | 0.0003 | 15 | 14 | 1 | 0.008 | 0.0005 | 0.001 | 3 | 0.99 | 0.291 |
| `29a9106` | 2026-11-02 | 0/5 | 0.0543 | 0.0002 | 15 | 14 | 1 | 0.007 | 0.0005 | 0.001 | 3 | 0.993 | 0.293 |
| `48375c8` | 2026-11-02 | 0/5 | 0.054 | 0.0002 | 15 | 14 | 1 | 0.007 | 0.0005 | 0.001 | 3 | 0.992 | 0.293 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0546 | 0.0002 | 15 | 14 | 1 | 0.007 | 0.0005 | 0.001 | 3 | 0.99 | 0.291 |
| `b706282` | 2026-11-02 | 0/5 | 0.0539 | 0.0002 | 15 | 14 | 1 | 0.006 | 0.0004 | 0.001 | 3 | 0.992 | 0.292 |
| `e61af05` | 2026-11-03 | 0/5 | 0.0545 | 0.0002 | 15 | 14 | 1 | 0.006 | 0.0004 | 0.001 | 3 | 0.999 | 0.294 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0.0591 | 0.0003 | 17 | 16 | 1 | 0.008 | 0.0005 | 0.001 | 3 | 1.05 | 0.341 |
| `be6edc7` | 2026-11-09 | 0/5 | 0.0603 | 0.0003 | 17 | 16 | 1 | 0.008 | 0.0005 | 0.001 | 3 | 1.05 | 0.343 |
| `561bba1` | 2026-11-09 | 0/5 | 0.0817 | 0.0005 | 21 | 19 | 2 | 0.014 | 0.0007 | 0.004 | 3 | 3.19 | 2.27 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0.0833 | 0.0005 | 21 | 19 | 2 | 0.016 | 0.0008 | 0.003 | 3 | 3.19 | 2.27 |
| `72ac1e6` | 2026-11-10 | 0/5 | 0.053 | 0.0006 | 22 | 19 | 3 | 0.015 | 0.0007 | 0.004 | 3 | 0.738 | 0.367 |
| `0190b2b` | 2026-11-10 | 0/5 | 0.0541 | 0.0005 | 22 | 19 | 3 | 0.014 | 0.0006 | 0.004 | 3 | 0.739 | 0.37 |
| `725d165` | 2026-11-10 | 0/2 | 0.0544 | 0.0005 | 22 | 19 | 3 | 0.017 | 0.0008 | 0.004 | 3 | 0.74 | 0.371 |
| `9d2b77c` | 2026-11-10 | 0/5 | 0.0536 | 0.0005 | 22 | 19 | 3 | 0.014 | 0.0006 | 0.004 | 3 | 0.74 | 0.372 |
| `fe9d8f1` | 2026-11-23 | 0/5 | 0.0538 | 0.0005 | 22 | 19 | 3 | 0.014 | 0.0006 | 0.004 | 3 | 0.74 | 0.37 |
| `50acfac` | 2026-11-23 | 0/2 | 0.0544 | 0.0005 | 22 | 19 | 3 | 0.016 | 0.0007 | 0.004 | 3 | 0.738 | 0.37 |
| `63c714a` | 2026-12-10 | 0/5 | 0.0552 | 0.0005 | 22 | 19 | 3 | 0.014 | 0.0006 | 0.004 | 3 | 0.738 | 0.369 |
| `e6f50ac` | 2026-12-10 | 0/5 | 0.0538 | 0.0005 | 22 | 19 | 3 | 0.014 | 0.0006 | 0.004 | 3 | 0.739 | 0.37 |
| `287be7d` | 2026-12-10 | 0/5 | 0.054 | 0.0005 | 22 | 19 | 3 | 0.015 | 0.0007 | 0.004 | 3 | 0.739 | 0.37 |
| `69c938b` | 2026-12-15 | 0/5 | 0.0534 | 0.0005 | 22 | 19 | 3 | 0.014 | 0.0006 | 0.004 | 3 | 0.739 | 0.37 |
| `eed76db` | 2026-12-15 | 0/2 | 0.0553 | 0.0006 | 22 | 19 | 3 | 0.015 | 0.0007 | 0.004 | 3 | 0.738 | 0.369 |
| `7770bef` | 2026-12-15 | 0/5 | 0.0533 | 0.0005 | 22 | 19 | 3 | 0.012 | 0.0005 | 0.003 | 3 | 0.74 | 0.371 |
| `d9c19fc` | 2026-12-15 | 0/5 | 0.0543 | 0.0005 | 22 | 19 | 3 | 0.014 | 0.0006 | 0.003 | 3 | 0.741 | 0.371 |
| `0ee34aa` | 2026-12-20 | 0/5 | 0.0532 | 0.0005 | 22 | 19 | 3 | 0.014 | 0.0006 | 0.004 | 3 | 0.74 | 0.371 |
| `5f55e1f` | 2026-12-20 | 0/5 | 0.0537 | 0.0005 | 22 | 19 | 3 | 0.014 | 0.0006 | 0.003 | 3 | 0.739 | 0.37 |
| `758fc2d` | 2026-12-20 | 0/5 | 0.0539 | 0.0005 | 22 | 19 | 3 | 0.014 | 0.0006 | 0.004 | 3 | 0.741 | 0.372 |
| `de79529` | 2026-12-20 | 0/2 | 0.0536 | 0.0005 | 22 | 19 | 3 | 0.016 | 0.0007 | 0.004 | 3 | 0.742 | 0.373 |

### `test_ac6_004_reserva_de_varios_bloques_con_ausencia`

| Campo | Valor |
| --- | --- |
| Salud | 0/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | - |
| Repeticiones PASSED (última ejecución) | 0/2 |
| Caso de prueba | [AC6-004] |
| Archivo de implementación | src/uso/checkout/tests/test_checkout_de_constancia.py |
| Criterio de aceptación | AC6: Ausencia registrada como inasistencia |
| Descripción del criterio | Si el ítem de asistencia se marca como ausencia, la reserva debe quedar registrada como inasistencia en el historial del solicitante. Cuentan como inasistencia la ausencia marcada en el check-out, la reserva no confirmada a tiempo (US-03) y la cancelada en su misma semana. Una reserva de varios bloques es una sola inasistencia. |
| Descripción del caso de prueba | Reserva de varios bloques con ausencia (asegurar que una reserva de varios bloques con la ausencia marcada se registra como una sola inasistencia del solicitante) |
| Nota | La inasistencia se cuenta por reserva y no por bloque (ADR-G-05). |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0342 | - | - | - | - | - | - | 0 |
| Verificación | 0.004 | - | - | - | - | - | - | 0 |
| Consultas DB | 27 | - | - | - | - | - | - | 0 |
| Lectura | 24 | - | - | - | - | - | - | 0 |
| Escritura | 3 | - | - | - | - | - | - | 0 |
| T. DB total | 0.013 | - | - | - | - | - | - | 0 |
| T. DB prom. | 0.0005 | - | - | - | - | - | - | 0 |
| Consulta lenta | 0.001 | - | - | - | - | - | - | 0 |
| Duplicadas (abs.) | 6 | - | - | - | ≤2 | Absoluta | 6 | 50 |
| Mem. peak | 0.539 | - | - | - | - | - | - | 0 |
| Mem. final | 0.168 | - | - | - | - | - | - | 0 |

```text
AssertionError: assert 0 == 1
```

#### Observaciones QA

| Prioridad | Comentario |
| --- | --- |
| Alta | Defecto real en `main` (`d9c19fc`): una reserva de dos bloques con la ausencia marcada en los dos registra los dos check-outs con `asistio=False`, pero cuenta 0 inasistencias en vez de 1.<br>Causa: la de AC6-001, `inasistencias()` no lee los check-outs.<br>Corrección: la de AC6-001, contando la reserva una sola vez aunque tenga varios check-outs de ausencia.<br>Impacto: el mismo de AC6-001; al corregirlo hay que cuidar que una reserva de varios bloques no cuente varias inasistencias. |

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
| `0036d3b` | 2026-10-30 | 0/5 | 0.0885 | 0 | 25 | 24 | 1 | 0.01 | 0.0004 | 0.001 | 6 | 1.63 | 0.3 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0888 | 0 | 25 | 24 | 1 | 0.011 | 0.0004 | 0.001 | 6 | 1.63 | 0.301 |
| `da01bef` | 2026-11-02 | 0/5 | 0.0896 | 0 | 25 | 24 | 1 | 0.011 | 0.0004 | 0.001 | 6 | 1.63 | 0.301 |
| `29a9106` | 2026-11-02 | 0/5 | 0.0884 | 0 | 25 | 24 | 1 | 0.012 | 0.0005 | 0.001 | 6 | 1.63 | 0.303 |
| `48375c8` | 2026-11-02 | 0/5 | 0.0883 | 0 | 25 | 24 | 1 | 0.011 | 0.0004 | 0.001 | 6 | 1.63 | 0.3 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0879 | 0 | 25 | 24 | 1 | 0.014 | 0.0006 | 0.001 | 6 | 1.63 | 0.303 |
| `b706282` | 2026-11-02 | 0/5 | 0.0889 | 0 | 25 | 24 | 1 | 0.011 | 0.0004 | 0.001 | 6 | 1.63 | 0.301 |
| `e61af05` | 2026-11-03 | 0/5 | 0.0876 | 0 | 25 | 24 | 1 | 0.011 | 0.0004 | 0.001 | 6 | 1.64 | 0.302 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0.0881 | 0 | 25 | 24 | 1 | 0.011 | 0.0004 | 0.001 | 6 | 1.64 | 0.301 |
| `be6edc7` | 2026-11-09 | 0/5 | 0.0884 | 0 | 25 | 24 | 1 | 0.011 | 0.0004 | 0.001 | 6 | 1.64 | 0.302 |
| `561bba1` | 2026-11-09 | 0/5 | 0.0912 | 0.0002 | 25 | 24 | 1 | 0.01 | 0.0004 | 0.001 | 6 | 3.48 | 2.14 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0.0937 | 0.0002 | 25 | 24 | 1 | 0.011 | 0.0004 | 0.001 | 6 | 3.48 | 2.14 |
| `72ac1e6` | 2026-11-10 | 0/5 | 0.035 | 0.0041 | 27 | 24 | 3 | 0.011 | 0.0004 | 0.001 | 6 | 0.538 | 0.167 |
| `0190b2b` | 2026-11-10 | 0/5 | 0.0353 | 0.004 | 27 | 24 | 3 | 0.012 | 0.0004 | 0.001 | 6 | 0.539 | 0.169 |
| `725d165` | 2026-11-10 | 0/2 | 0.0346 | 0.0041 | 27 | 24 | 3 | 0.013 | 0.0005 | 0.001 | 6 | 0.539 | 0.169 |
| `9d2b77c` | 2026-11-10 | 0/5 | 0.0351 | 0.0041 | 27 | 24 | 3 | 0.012 | 0.0004 | 0.001 | 6 | 0.54 | 0.17 |
| `fe9d8f1` | 2026-11-23 | 0/5 | 0.0342 | 0.0043 | 27 | 24 | 3 | 0.011 | 0.0004 | 0.001 | 6 | 0.538 | 0.168 |
| `50acfac` | 2026-11-23 | 0/2 | 0.0344 | 0.0042 | 27 | 24 | 3 | 0.012 | 0.0004 | 0.001 | 6 | 0.539 | 0.169 |
| `63c714a` | 2026-12-10 | 0/5 | 0.0353 | 0.004 | 27 | 24 | 3 | 0.011 | 0.0004 | 0.001 | 6 | 0.539 | 0.169 |
| `e6f50ac` | 2026-12-10 | 0/5 | 0.0344 | 0.0042 | 27 | 24 | 3 | 0.011 | 0.0004 | 0.001 | 6 | 0.538 | 0.168 |
| `287be7d` | 2026-12-10 | 0/5 | 0.0346 | 0.0041 | 27 | 24 | 3 | 0.012 | 0.0004 | 0.001 | 6 | 0.54 | 0.17 |
| `69c938b` | 2026-12-15 | 0/5 | 0.0347 | 0.0039 | 27 | 24 | 3 | 0.012 | 0.0004 | 0.001 | 6 | 0.538 | 0.168 |
| `eed76db` | 2026-12-15 | 0/2 | 0.0348 | 0.0039 | 27 | 24 | 3 | 0.013 | 0.0005 | 0.001 | 6 | 0.539 | 0.169 |
| `7770bef` | 2026-12-15 | 0/5 | 0.0343 | 0.0039 | 27 | 24 | 3 | 0.011 | 0.0004 | 0.001 | 6 | 0.539 | 0.168 |
| `d9c19fc` | 2026-12-15 | 0/5 | 0.0339 | 0.0038 | 27 | 24 | 3 | 0.012 | 0.0004 | 0.001 | 6 | 0.539 | 0.169 |
| `0ee34aa` | 2026-12-20 | 0/5 | 0.0341 | 0.0039 | 27 | 24 | 3 | 0.012 | 0.0004 | 0.001 | 6 | 0.537 | 0.167 |
| `5f55e1f` | 2026-12-20 | 0/5 | 0.034 | 0.0038 | 27 | 24 | 3 | 0.012 | 0.0004 | 0.001 | 6 | 0.539 | 0.169 |
| `758fc2d` | 2026-12-20 | 0/5 | 0.0343 | 0.004 | 27 | 24 | 3 | 0.012 | 0.0004 | 0.001 | 6 | 0.539 | 0.169 |
| `de79529` | 2026-12-20 | 0/2 | 0.0342 | 0.004 | 27 | 24 | 3 | 0.013 | 0.0005 | 0.001 | 6 | 0.539 | 0.168 |

### `test_ac7_001_pendiente_para_el_personal_de_apoyo`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 0036d3b (2026-10-30 12:12:44) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC7-001] |
| Archivo de implementación | src/uso/checkout/tests/test_checkout_de_constancia.py |
| Criterio de aceptación | AC7: Bloques sin check-out señalados como pendientes |
| Descripción del criterio | Un bloque sin check-out debe quedar señalado como pendiente para el personal técnico y el administrador. |
| Descripción del caso de prueba | Bloque pendiente para el personal de apoyo (confirmar que un bloque terminado sin check-out aparece señalado como pendiente en la vista del personal de apoyo) |
| Nota | La vista de bloques del día es la de US-14 y se mide con el caso, porque el señalamiento del check-out pendiente se ve ahí: un cambio de esa vista cambia también las métricas de este caso. Si baja su salud sin cambios de US-15, corresponde un ajuste `sum` sobre la métrica afectada, con su motivo aquí. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0187 | 0.0177 | 0.0187 | 0.0188 | 0.0187 | Mediana | 0.0209 | 100 |
| Verificación | 0.0015 | 0.0015 | 0.0016 | 0.00157 | 0.0016 | Mediana | 0.0017 | 100 |
| Consultas DB | 7 | 7 | 7 | 7 | 7 | Mediana | 7 | 100 |
| Lectura | 7 | 7 | 7 | 7 | 7 | Mediana | 7 | 100 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.006 | 0.005 | 0.006 | 0.00603 | 0.006 | Mediana | 0.007 | 100 |
| T. DB prom. | 0.0009 | 0.0007 | 0.0009 | 0.000886 | 0.0009 | Mediana | 0.001 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 1 | 1 | 1 | 1 | ≤2 | Absoluta | 1 | 100 |
| Mem. peak | 0.328 | 0.32 | 0.328 | 0.453 | 0.328 | Mediana | 2.16 | 100 |
| Mem. final | 0.202 | 0.191 | 0.201 | 0.325 | 0.201 | Mediana | 2.03 | 100 |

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
| `0036d3b` | 2026-10-30 | 5/5 | 0.0177 | 0.0016 | 7 | 7 | 0 | 0.006 | 0.0009 | 0.001 | 1 | 0.32 | 0.192 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.018 | 0.0015 | 7 | 7 | 0 | 0.006 | 0.0009 | 0.001 | 1 | 0.32 | 0.191 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0182 | 0.0016 | 7 | 7 | 0 | 0.007 | 0.001 | 0.001 | 1 | 0.321 | 0.193 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0181 | 0.0015 | 7 | 7 | 0 | 0.005 | 0.0007 | 0.001 | 1 | 0.322 | 0.194 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0181 | 0.0015 | 7 | 7 | 0 | 0.005 | 0.0007 | 0.001 | 1 | 0.321 | 0.193 |
| `b906a21` | 2026-11-02 | 3/3 | 0.018 | 0.0015 | 7 | 7 | 0 | 0.005 | 0.0007 | 0.001 | 1 | 0.322 | 0.194 |
| `b706282` | 2026-11-02 | 5/5 | 0.0182 | 0.0016 | 7 | 7 | 0 | 0.006 | 0.0009 | 0.001 | 1 | 0.322 | 0.193 |
| `e61af05` | 2026-11-03 | 5/5 | 0.0184 | 0.0015 | 7 | 7 | 0 | 0.006 | 0.0009 | 0.001 | 1 | 0.328 | 0.199 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0183 | 0.0016 | 7 | 7 | 0 | 0.006 | 0.0009 | 0.001 | 1 | 0.327 | 0.198 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0185 | 0.0015 | 7 | 7 | 0 | 0.006 | 0.0009 | 0.001 | 1 | 0.328 | 0.199 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0206 | 0.0015 | 7 | 7 | 0 | 0.006 | 0.0009 | 0.001 | 1 | 2.16 | 2.03 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0209 | 0.0016 | 7 | 7 | 0 | 0.006 | 0.0009 | 0.001 | 1 | 2.16 | 2.03 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0187 | 0.0016 | 7 | 7 | 0 | 0.006 | 0.0009 | 0.001 | 1 | 0.327 | 0.198 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.019 | 0.0016 | 7 | 7 | 0 | 0.007 | 0.001 | 0.001 | 1 | 0.326 | 0.201 |
| `725d165` | 2026-11-10 | 3/3 | 0.0189 | 0.0016 | 7 | 7 | 0 | 0.007 | 0.001 | 0.001 | 1 | 0.328 | 0.202 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0186 | 0.0017 | 7 | 7 | 0 | 0.006 | 0.0009 | 0.001 | 1 | 0.329 | 0.203 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0191 | 0.0016 | 7 | 7 | 0 | 0.006 | 0.0009 | 0.001 | 1 | 0.328 | 0.201 |
| `50acfac` | 2026-11-23 | 3/3 | 0.019 | 0.0016 | 7 | 7 | 0 | 0.006 | 0.0009 | 0.001 | 1 | 0.328 | 0.202 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0194 | 0.0016 | 7 | 7 | 0 | 0.005 | 0.0007 | 0.001 | 1 | 0.328 | 0.202 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0194 | 0.0016 | 7 | 7 | 0 | 0.005 | 0.0007 | 0.001 | 1 | 0.328 | 0.202 |
| `287be7d` | 2026-12-10 | 5/5 | 0.0186 | 0.0016 | 7 | 7 | 0 | 0.007 | 0.001 | 0.001 | 1 | 0.328 | 0.202 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0188 | 0.0016 | 7 | 7 | 0 | 0.006 | 0.0009 | 0.001 | 1 | 0.328 | 0.202 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0188 | 0.0016 | 7 | 7 | 0 | 0.006 | 0.0009 | 0.001 | 1 | 0.328 | 0.202 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0188 | 0.0016 | 7 | 7 | 0 | 0.006 | 0.0009 | 0.001 | 1 | 0.328 | 0.202 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0188 | 0.0016 | 7 | 7 | 0 | 0.006 | 0.0009 | 0.001 | 1 | 0.327 | 0.201 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0188 | 0.0015 | 7 | 7 | 0 | 0.007 | 0.001 | 0.001 | 1 | 0.327 | 0.201 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0188 | 0.0015 | 7 | 7 | 0 | 0.007 | 0.001 | 0.001 | 1 | 0.328 | 0.201 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0187 | 0.0015 | 7 | 7 | 0 | 0.006 | 0.0009 | 0.001 | 1 | 0.328 | 0.202 |
| `de79529` | 2026-12-20 | 3/3 | 0.0187 | 0.0015 | 7 | 7 | 0 | 0.006 | 0.0009 | 0.001 | 1 | 0.328 | 0.202 |

### `test_ac7_002_pendiente_para_el_administrador`

| Campo | Valor |
| --- | --- |
| Salud | 0/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | - |
| Repeticiones PASSED (última ejecución) | 0/2 |
| Caso de prueba | [AC7-002] |
| Archivo de implementación | src/uso/checkout/tests/test_checkout_de_constancia.py |
| Criterio de aceptación | AC7: Bloques sin check-out señalados como pendientes |
| Descripción del criterio | Un bloque sin check-out debe quedar señalado como pendiente para el personal técnico y el administrador. |
| Descripción del caso de prueba | Bloque pendiente para el administrador (verificar que el administrador puede ver los bloques terminados sin check-out señalados como pendientes) |
| Nota | La vista de bloques del día es la de US-14 y se mide con el caso, porque el señalamiento del check-out pendiente se ve ahí: un cambio de esa vista cambia también las métricas de este caso. Si baja su salud sin cambios de US-15, corresponde un ajuste `sum` sobre la métrica afectada, con su motivo aquí.<br><br>Posible falso positivo: el test falla porque el administrador no ve el bloque de Rosa señalado como pendiente de check-out. `/apoyo/` exige el rol de apoyo (`user_passes_test` en `uso/views.py`) y lo redirige a `/apoyo/entrar/`, y `historial_checkout` solo lista los check-outs registrados. AC7 pide el señalamiento "para el personal técnico y el administrador", pero no dice dónde lo ve el administrador, y el caso lo busca en la vista de bloques del día y en el historial. No se pudo descartar que el fallo sea del oráculo y no del código: si ADR-G-20 elige otra vista, el oráculo cambia; si confirma una de estas, es un defecto real (Alta: falta una funcionalidad que el criterio exige) y pasa a la Observación QA. Para resolverlo: cerrar ADR-G-20. Auditoría de US-15 en `d9c19fc`. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0216 | - | - | - | - | - | - | 0 |
| Verificación | 0.0004 | - | - | - | - | - | - | 0 |
| Consultas DB | 7 | - | - | - | - | - | - | 0 |
| Lectura | 7 | - | - | - | - | - | - | 0 |
| Escritura | 0 | - | - | - | - | - | - | 0 |
| T. DB total | 0.005 | - | - | - | - | - | - | 0 |
| T. DB prom. | 0.0007 | - | - | - | - | - | - | 0 |
| Consulta lenta | 0.001 | - | - | - | - | - | - | 0 |
| Duplicadas (abs.) | 0 | - | - | - | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.414 | - | - | - | - | - | - | 0 |
| Mem. final | 0.261 | - | - | - | - | - | - | 0 |

```text
AssertionError: assert ('Rosa Pérez' in '<!doctype html>\n<html lang="es">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width,...", inline: "nearest" });</script>\n<div id="avisos" class="avisos" aria-live="polite">\n\n</div>\n\n</body>\n</html>\n')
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
| `0036d3b` | 2026-10-30 | 0/5 | 0.0057 | 0 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.105 | 0.0896 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0059 | 0 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.106 | 0.09 |
| `da01bef` | 2026-11-02 | 0/5 | 0.0058 | 0 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.106 | 0.0899 |
| `29a9106` | 2026-11-02 | 0/5 | 0.0058 | 0 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.106 | 0.0898 |
| `48375c8` | 2026-11-02 | 0/5 | 0.0057 | 0 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.106 | 0.09 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0058 | 0 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.106 | 0.0898 |
| `b706282` | 2026-11-02 | 0/5 | 0.0057 | 0 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.106 | 0.0898 |
| `e61af05` | 2026-11-03 | 0/5 | 0.0058 | 0 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.106 | 0.0898 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0.0057 | 0 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.105 | 0.089 |
| `be6edc7` | 2026-11-09 | 0/5 | 0.0057 | 0 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.106 | 0.0895 |
| `561bba1` | 2026-11-09 | 0/5 | 0.0057 | 0 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 0.104 | 0.0881 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0.0081 | 0 | 3 | 3 | 0 | 0.002 | 0.0007 | 0.001 | 0 | 1.94 | 1.92 |
| `72ac1e6` | 2026-11-10 | 0/5 | 0.022 | 0.0004 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.412 | 0.258 |
| `0190b2b` | 2026-11-10 | 0/5 | 0.0216 | 0.0004 | 7 | 7 | 0 | 0.005 | 0.0007 | 0.001 | 0 | 0.412 | 0.26 |
| `725d165` | 2026-11-10 | 0/2 | 0.0215 | 0.0004 | 7 | 7 | 0 | 0.002 | 0.0003 | 0.001 | 0 | 0.413 | 0.26 |
| `9d2b77c` | 2026-11-10 | 0/5 | 0.0214 | 0.0004 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.414 | 0.261 |
| `fe9d8f1` | 2026-11-23 | 0/5 | 0.0222 | 0.0004 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.412 | 0.259 |
| `50acfac` | 2026-11-23 | 0/2 | 0.0214 | 0.0004 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.412 | 0.259 |
| `63c714a` | 2026-12-10 | 0/5 | 0.0227 | 0.0004 | 7 | 7 | 0 | 0.005 | 0.0007 | 0.001 | 0 | 0.413 | 0.26 |
| `e6f50ac` | 2026-12-10 | 0/5 | 0.0219 | 0.0004 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.412 | 0.259 |
| `287be7d` | 2026-12-10 | 0/5 | 0.0221 | 0.0004 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.412 | 0.259 |
| `69c938b` | 2026-12-15 | 0/5 | 0.0216 | 0.0004 | 7 | 7 | 0 | 0.002 | 0.0003 | 0.001 | 0 | 0.412 | 0.259 |
| `eed76db` | 2026-12-15 | 0/2 | 0.0218 | 0.0004 | 7 | 7 | 0 | 0.005 | 0.0007 | 0.001 | 0 | 0.413 | 0.26 |
| `7770bef` | 2026-12-15 | 0/5 | 0.0216 | 0.0004 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.411 | 0.259 |
| `d9c19fc` | 2026-12-15 | 0/5 | 0.0216 | 0.0004 | 7 | 7 | 0 | 0.005 | 0.0007 | 0.001 | 0 | 0.411 | 0.259 |
| `0ee34aa` | 2026-12-20 | 0/5 | 0.0214 | 0.0003 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.411 | 0.258 |
| `5f55e1f` | 2026-12-20 | 0/5 | 0.0215 | 0.0004 | 7 | 7 | 0 | 0.006 | 0.0009 | 0.001 | 0 | 0.412 | 0.259 |
| `758fc2d` | 2026-12-20 | 0/5 | 0.0217 | 0.0003 | 7 | 7 | 0 | 0.003 | 0.0004 | 0.001 | 0 | 0.413 | 0.26 |
| `de79529` | 2026-12-20 | 0/2 | 0.0216 | 0.0004 | 7 | 7 | 0 | 0.005 | 0.0007 | 0.001 | 0 | 0.414 | 0.261 |

### `test_ac7_003_fin_del_senalamiento_al_completar`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 72ac1e6 (2026-11-10 13:28:52) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC7-003] |
| Archivo de implementación | src/uso/checkout/tests/test_checkout_de_constancia.py |
| Criterio de aceptación | AC7: Bloques sin check-out señalados como pendientes |
| Descripción del criterio | Un bloque sin check-out debe quedar señalado como pendiente para el personal técnico y el administrador. |
| Descripción del caso de prueba | Fin del señalamiento al completar (asegurar que en cuanto se registra el check-out el bloque deja de figurar como pendiente para ambos) |
| Nota | La vista de bloques del día es la de US-14 y se mide con el caso, porque el señalamiento del check-out pendiente se ve ahí: un cambio de esa vista cambia también las métricas de este caso. Si baja su salud sin cambios de US-15, corresponde un ajuste `sum` sobre la métrica afectada, con su motivo aquí. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0542 | 0.0532 | 0.0543 | 0.0545 | 0.0543 | Mediana | 0.0558 | 100 |
| Verificación | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| Consultas DB | 34 | 34 | 34 | 34 | 34 | Mediana | 34 | 100 |
| Lectura | 24 | 24 | 24 | 24 | 24 | Mediana | 24 | 100 |
| Escritura | 10 | 10 | 10 | 10 | 10 | Mediana | 10 | 100 |
| T. DB total | 0.019 | 0.019 | 0.022 | 0.0214 | 0.022 | Mediana | 0.023 | 100 |
| T. DB prom. | 0.0006 | 0.0006 | 0.0006 | 0.000629 | 0.0006 | Mediana | 0.0007 | 100 |
| Consulta lenta | 0.008 | 0.007 | 0.007 | 0.00724 | 0.007 | Mediana | 0.008 | 100 |
| Duplicadas (abs.) | 4 | 4 | 4 | 4 | ≤2 | Absoluta | 4 | 75 |
| Mem. peak | 0.645 | 0.634 | 0.642 | 0.641 | 0.642 | Mediana | 0.645 | 100 |
| Mem. final | 0.351 | 0.346 | 0.349 | 0.348 | 0.349 | Mediana | 0.351 | 100 |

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
| `0036d3b` | 2026-10-30 | 0/5 | 0.0339 | 0 | 19 | 18 | 1 | 0.008 | 0.0004 | 0.001 | 4 | 0.58 | 0.259 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0346 | 0 | 19 | 18 | 1 | 0.008 | 0.0004 | 0.001 | 4 | 0.581 | 0.258 |
| `da01bef` | 2026-11-02 | 0/5 | 0.035 | 0 | 19 | 18 | 1 | 0.009 | 0.0005 | 0.001 | 4 | 0.58 | 0.261 |
| `29a9106` | 2026-11-02 | 0/5 | 0.0348 | 0 | 19 | 18 | 1 | 0.008 | 0.0004 | 0.001 | 4 | 0.58 | 0.26 |
| `48375c8` | 2026-11-02 | 0/5 | 0.0342 | 0 | 19 | 18 | 1 | 0.009 | 0.0005 | 0.001 | 4 | 0.581 | 0.259 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0353 | 0 | 19 | 18 | 1 | 0.013 | 0.0007 | 0.001 | 4 | 0.58 | 0.259 |
| `b706282` | 2026-11-02 | 0/5 | 0.0345 | 0 | 19 | 18 | 1 | 0.009 | 0.0005 | 0.001 | 4 | 0.582 | 0.26 |
| `e61af05` | 2026-11-03 | 0/5 | 0.035 | 0 | 19 | 18 | 1 | 0.009 | 0.0005 | 0.001 | 4 | 0.581 | 0.261 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0.035 | 0 | 19 | 18 | 1 | 0.011 | 0.0006 | 0.001 | 4 | 0.579 | 0.263 |
| `be6edc7` | 2026-11-09 | 0/5 | 0.0354 | 0 | 19 | 18 | 1 | 0.008 | 0.0004 | 0.001 | 4 | 0.579 | 0.263 |
| `561bba1` | 2026-11-09 | 0/5 | 0.0376 | 0 | 19 | 18 | 1 | 0.01 | 0.0005 | 0.001 | 4 | 2.41 | 2.1 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0.0376 | 0 | 19 | 18 | 1 | 0.008 | 0.0004 | 0.001 | 4 | 2.41 | 2.1 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0552 | 0 | 34 | 24 | 10 | 0.02 | 0.0006 | 0.007 | 4 | 0.634 | 0.346 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0553 | 0 | 34 | 24 | 10 | 0.022 | 0.0006 | 0.007 | 4 | 0.642 | 0.349 |
| `725d165` | 2026-11-10 | 3/3 | 0.0539 | 0 | 34 | 24 | 10 | 0.022 | 0.0006 | 0.007 | 4 | 0.642 | 0.349 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0532 | 0 | 34 | 24 | 10 | 0.02 | 0.0006 | 0.007 | 4 | 0.641 | 0.349 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0555 | 0 | 34 | 24 | 10 | 0.023 | 0.0007 | 0.007 | 4 | 0.641 | 0.348 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0551 | 0 | 34 | 24 | 10 | 0.023 | 0.0007 | 0.007 | 4 | 0.641 | 0.347 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0558 | 0 | 34 | 24 | 10 | 0.022 | 0.0006 | 0.007 | 4 | 0.642 | 0.349 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0558 | 0 | 34 | 24 | 10 | 0.022 | 0.0006 | 0.007 | 4 | 0.642 | 0.349 |
| `287be7d` | 2026-12-10 | 5/5 | 0.0543 | 0 | 34 | 24 | 10 | 0.019 | 0.0006 | 0.007 | 4 | 0.642 | 0.348 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0537 | 0 | 34 | 24 | 10 | 0.022 | 0.0006 | 0.007 | 4 | 0.642 | 0.349 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0537 | 0 | 34 | 24 | 10 | 0.022 | 0.0006 | 0.007 | 4 | 0.642 | 0.349 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0551 | 0 | 34 | 24 | 10 | 0.023 | 0.0007 | 0.008 | 4 | 0.64 | 0.347 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.054 | 0 | 34 | 24 | 10 | 0.023 | 0.0007 | 0.008 | 4 | 0.64 | 0.347 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0538 | 0 | 34 | 24 | 10 | 0.019 | 0.0006 | 0.007 | 4 | 0.641 | 0.347 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0538 | 0 | 34 | 24 | 10 | 0.019 | 0.0006 | 0.007 | 4 | 0.641 | 0.348 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0544 | 0 | 34 | 24 | 10 | 0.023 | 0.0007 | 0.008 | 4 | 0.644 | 0.35 |
| `de79529` | 2026-12-20 | 3/3 | 0.0542 | 0 | 34 | 24 | 10 | 0.019 | 0.0006 | 0.008 | 4 | 0.645 | 0.351 |

### `test_ac7_004_bloques_que_no_requieren_checkout`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | da01bef (2026-11-02 11:00:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC7-004] |
| Archivo de implementación | src/uso/checkout/tests/test_checkout_de_constancia.py |
| Criterio de aceptación | AC7: Bloques sin check-out señalados como pendientes |
| Descripción del criterio | Un bloque sin check-out debe quedar señalado como pendiente para el personal técnico y el administrador. |
| Descripción del caso de prueba | Bloques que no requieren check-out (comprobar que los bloques cancelados, no confirmados o aún no terminados no se señalan como pendientes) |
| Nota | La vista de bloques del día es la de US-14 y se mide con el caso, porque el señalamiento del check-out pendiente se ve ahí: un cambio de esa vista cambia también las métricas de este caso. Si baja su salud sin cambios de US-15, corresponde un ajuste `sum` sobre la métrica afectada, con su motivo aquí. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0295 | 0.028 | 0.0295 | 0.0295 | 0.0295 | Mediana | 0.032 | 100 |
| Verificación | 0.0003 | 0.0003 | 0.0003 | 0.0003 | 0.0003 | Mediana | 0.0003 | 100 |
| Consultas DB | 14 | 14 | 14 | 14 | 14 | Mediana | 14 | 100 |
| Lectura | 14 | 14 | 14 | 14 | 14 | Mediana | 14 | 100 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.009 | 0.008 | 0.011 | 0.0106 | 0.011 | Mediana | 0.012 | 100 |
| T. DB prom. | 0.0006 | 0.0006 | 0.0008 | 0.00077 | 0.0008 | Mediana | 0.0009 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 2 | 2 | 2 | 2 | ≤2 | Absoluta | 2 | 100 |
| Mem. peak | 0.342 | 0.321 | 0.342 | 0.473 | 0.342 | Mediana | 2.17 | 100 |
| Mem. final | 0.252 | 0.234 | 0.252 | 0.384 | 0.252 | Mediana | 2.08 | 100 |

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
| `0036d3b` | 2026-10-30 | 0/5 | 0.0281 | 0.0006 | 14 | 14 | 0 | 0.009 | 0.0006 | 0.001 | 2 | 0.319 | 0.235 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0286 | 0.0006 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.001 | 2 | 0.32 | 0.234 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0283 | 0.0003 | 14 | 14 | 0 | 0.012 | 0.0009 | 0.001 | 2 | 0.321 | 0.235 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0282 | 0.0003 | 14 | 14 | 0 | 0.008 | 0.0006 | 0.001 | 2 | 0.322 | 0.235 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0282 | 0.0003 | 14 | 14 | 0 | 0.008 | 0.0006 | 0.001 | 2 | 0.322 | 0.235 |
| `b906a21` | 2026-11-02 | 3/3 | 0.028 | 0.0003 | 14 | 14 | 0 | 0.008 | 0.0006 | 0.001 | 2 | 0.321 | 0.234 |
| `b706282` | 2026-11-02 | 5/5 | 0.0282 | 0.0003 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.001 | 2 | 0.322 | 0.236 |
| `e61af05` | 2026-11-03 | 5/5 | 0.0292 | 0.0003 | 14 | 14 | 0 | 0.012 | 0.0009 | 0.001 | 2 | 0.334 | 0.245 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0284 | 0.0003 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.001 | 2 | 0.333 | 0.245 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0294 | 0.0003 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.001 | 2 | 0.335 | 0.246 |
| `561bba1` | 2026-11-09 | 5/5 | 0.032 | 0.0003 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.001 | 2 | 2.17 | 2.08 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0308 | 0.0003 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.001 | 2 | 2.17 | 2.08 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0299 | 0.0003 | 14 | 14 | 0 | 0.012 | 0.0009 | 0.001 | 2 | 0.336 | 0.247 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.03 | 0.0003 | 14 | 14 | 0 | 0.012 | 0.0009 | 0.001 | 2 | 0.342 | 0.252 |
| `725d165` | 2026-11-10 | 3/3 | 0.03 | 0.0003 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.001 | 2 | 0.342 | 0.252 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0293 | 0.0003 | 14 | 14 | 0 | 0.012 | 0.0009 | 0.001 | 2 | 0.343 | 0.253 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0297 | 0.0003 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.001 | 2 | 0.343 | 0.253 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0297 | 0.0003 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.001 | 2 | 0.343 | 0.252 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0303 | 0.0003 | 14 | 14 | 0 | 0.012 | 0.0009 | 0.001 | 2 | 0.343 | 0.252 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0303 | 0.0003 | 14 | 14 | 0 | 0.012 | 0.0009 | 0.001 | 2 | 0.343 | 0.253 |
| `287be7d` | 2026-12-10 | 5/5 | 0.0292 | 0.0003 | 14 | 14 | 0 | 0.009 | 0.0006 | 0.001 | 2 | 0.343 | 0.253 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0296 | 0.0003 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.001 | 2 | 0.343 | 0.253 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0296 | 0.0003 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.001 | 2 | 0.343 | 0.252 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0295 | 0.0003 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.001 | 2 | 0.343 | 0.252 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0296 | 0.0003 | 14 | 14 | 0 | 0.012 | 0.0009 | 0.001 | 2 | 0.341 | 0.251 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0295 | 0.0003 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.001 | 2 | 0.342 | 0.252 |
| `5f55e1f` | 2026-12-20 | 3/3 | 0.0295 | 0.0003 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.001 | 2 | 0.343 | 0.253 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0295 | 0.0003 | 14 | 14 | 0 | 0.009 | 0.0006 | 0.001 | 2 | 0.344 | 0.254 |
| `de79529` | 2026-12-20 | 3/3 | 0.0295 | 0.0003 | 14 | 14 | 0 | 0.009 | 0.0006 | 0.001 | 2 | 0.342 | 0.252 |

### `test_ac8_001_respuestas_conservadas_sin_conexion`

| Campo | Valor |
| --- | --- |
| Salud | 0/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | - |
| Repeticiones PASSED (última ejecución) | 0/2 |
| Caso de prueba | [AC8-001] |
| Archivo de implementación | src/uso/checkout/tests/test_checkout_de_constancia.py |
| Criterio de aceptación | AC8: Respaldo en el navegador ante cortes de conexión |
| Descripción del criterio | Que se registre en caché del navegador por si se corta el internet. Se puede enviar cuando vuelva el internet. Se guardan las respuestas y las observaciones, sin las fotos, hasta el fin del día; la copia se borra al registrarse el check-out, y el envío diferido de un bloque que otra persona ya registró se rechaza sin duplicarlo. |
| Descripción del caso de prueba | Respuestas conservadas ante un corte de conexión (verificar que las respuestas y observaciones del checklist, sin las fotos, se guardan en el navegador hasta el fin del día y se recuperan si se pierde la conexión o se recarga la página) |
| Nota | Pendiente de implementación: no hay respaldo del formulario en el navegador. Al implementarlo, estos casos necesitan una prueba de navegador (JavaScript), no solo de servidor; cómo hacerla se decide entonces (ADR-G-13). Las fotos no se guardan en el navegador porque no se pueden proteger allí (ADR-15-01). |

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
| Mem. peak | 0.0024 | - | - | - | - | - | - | 0 |
| Mem. final | 0.00116 | - | - | - | - | - | - | 0 |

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
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `da01bef` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `29a9106` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `48375c8` | 2026-11-02 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `b906a21` | 2026-11-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `b706282` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `e61af05` | 2026-11-03 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `be6edc7` | 2026-11-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `561bba1` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `72ac1e6` | 2026-11-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `0190b2b` | 2026-11-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `725d165` | 2026-11-10 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `9d2b77c` | 2026-11-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `fe9d8f1` | 2026-11-23 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `50acfac` | 2026-11-23 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `63c714a` | 2026-12-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `e6f50ac` | 2026-12-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `287be7d` | 2026-12-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `69c938b` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `eed76db` | 2026-12-15 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `7770bef` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `d9c19fc` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `0ee34aa` | 2026-12-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `5f55e1f` | 2026-12-20 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `758fc2d` | 2026-12-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `de79529` | 2026-12-20 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |

### `test_ac8_002_envio_al_recuperar_la_conexion`

| Campo | Valor |
| --- | --- |
| Salud | 0/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | - |
| Repeticiones PASSED (última ejecución) | 0/2 |
| Caso de prueba | [AC8-002] |
| Archivo de implementación | src/uso/checkout/tests/test_checkout_de_constancia.py |
| Criterio de aceptación | AC8: Respaldo en el navegador ante cortes de conexión |
| Descripción del criterio | Que se registre en caché del navegador por si se corta el internet. Se puede enviar cuando vuelva el internet. Se guardan las respuestas y las observaciones, sin las fotos, hasta el fin del día; la copia se borra al registrarse el check-out, y el envío diferido de un bloque que otra persona ya registró se rechaza sin duplicarlo. |
| Descripción del caso de prueba | Envío al recuperar la conexión (confirmar que el check-out guardado sin conexión se puede enviar al volver la conexión y queda registrado una sola vez) |
| Nota | Pendiente de implementación (ver AC8-001). Que un segundo envío no duplique el registro lo prueba AC4-002 en el servidor. |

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
| Mem. peak | 0.0024 | - | - | - | - | - | - | 0 |
| Mem. final | 0.00116 | - | - | - | - | - | - | 0 |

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
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `da01bef` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `29a9106` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `48375c8` | 2026-11-02 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `b906a21` | 2026-11-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `b706282` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `e61af05` | 2026-11-03 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `be6edc7` | 2026-11-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `561bba1` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `72ac1e6` | 2026-11-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `0190b2b` | 2026-11-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `725d165` | 2026-11-10 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `9d2b77c` | 2026-11-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `fe9d8f1` | 2026-11-23 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `50acfac` | 2026-11-23 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `63c714a` | 2026-12-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `e6f50ac` | 2026-12-10 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `287be7d` | 2026-12-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `69c938b` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `eed76db` | 2026-12-15 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `7770bef` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `d9c19fc` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `0ee34aa` | 2026-12-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `5f55e1f` | 2026-12-20 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `758fc2d` | 2026-12-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `de79529` | 2026-12-20 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |

### `test_ac8_003_limpieza_de_la_copia_local`

| Campo | Valor |
| --- | --- |
| Salud | 0/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | - |
| Repeticiones PASSED (última ejecución) | 0/2 |
| Caso de prueba | [AC8-003] |
| Archivo de implementación | src/uso/checkout/tests/test_checkout_de_constancia.py |
| Criterio de aceptación | AC8: Respaldo en el navegador ante cortes de conexión |
| Descripción del criterio | Que se registre en caché del navegador por si se corta el internet. Se puede enviar cuando vuelva el internet. Se guardan las respuestas y las observaciones, sin las fotos, hasta el fin del día; la copia se borra al registrarse el check-out, y el envío diferido de un bloque que otra persona ya registró se rechaza sin duplicarlo. |
| Descripción del caso de prueba | Limpieza de la copia local tras el envío (asegurar que al registrarse el check-out se borra la copia guardada en el navegador, para que no se reenvíe ni quede expuesta) |
| Nota | Pendiente de implementación (ver AC8-001). |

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
| Mem. peak | 0.0024 | - | - | - | - | - | - | 0 |
| Mem. final | 0.00116 | - | - | - | - | - | - | 0 |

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
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `da01bef` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `29a9106` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `48375c8` | 2026-11-02 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `b706282` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `e61af05` | 2026-11-03 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `be6edc7` | 2026-11-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `561bba1` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `72ac1e6` | 2026-11-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `0190b2b` | 2026-11-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `725d165` | 2026-11-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `9d2b77c` | 2026-11-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `fe9d8f1` | 2026-11-23 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `50acfac` | 2026-11-23 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `63c714a` | 2026-12-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `e6f50ac` | 2026-12-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `287be7d` | 2026-12-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `69c938b` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `eed76db` | 2026-12-15 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `7770bef` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `d9c19fc` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `0ee34aa` | 2026-12-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `5f55e1f` | 2026-12-20 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `758fc2d` | 2026-12-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `de79529` | 2026-12-20 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |

### `test_ac8_004_envio_diferido_de_un_bloque_registrado`

| Campo | Valor |
| --- | --- |
| Salud | 0/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | - |
| Repeticiones PASSED (última ejecución) | 0/2 |
| Caso de prueba | [AC8-004] |
| Archivo de implementación | src/uso/checkout/tests/test_checkout_de_constancia.py |
| Criterio de aceptación | AC8: Respaldo en el navegador ante cortes de conexión |
| Descripción del criterio | Que se registre en caché del navegador por si se corta el internet. Se puede enviar cuando vuelva el internet. Se guardan las respuestas y las observaciones, sin las fotos, hasta el fin del día; la copia se borra al registrarse el check-out, y el envío diferido de un bloque que otra persona ya registró se rechaza sin duplicarlo. |
| Descripción del caso de prueba | Envío diferido de un bloque ya registrado (comprobar que si otra persona registró el check-out mientras no había conexión, el envío diferido se rechaza sin duplicar el registro) |
| Nota | Pendiente de implementación (ver AC8-001). Que el servidor no duplique ni reemplace el registro de la otra persona lo prueba AC4-002; este caso prueba lo que ve quien hizo el envío diferido. Hoy el servidor responde a ese envío con la misma redirección que a uno aceptado. |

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
| Mem. peak | 0.0024 | - | - | - | - | - | - | 0 |
| Mem. final | 0.00116 | - | - | - | - | - | - | 0 |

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
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `da01bef` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `29a9106` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `48375c8` | 2026-11-02 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `b906a21` | 2026-11-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `b706282` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `e61af05` | 2026-11-03 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `be6edc7` | 2026-11-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `561bba1` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `72ac1e6` | 2026-11-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `0190b2b` | 2026-11-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `725d165` | 2026-11-10 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `9d2b77c` | 2026-11-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `fe9d8f1` | 2026-11-23 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `50acfac` | 2026-11-23 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `63c714a` | 2026-12-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `e6f50ac` | 2026-12-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `287be7d` | 2026-12-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `69c938b` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `eed76db` | 2026-12-15 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `7770bef` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `d9c19fc` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `0ee34aa` | 2026-12-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `5f55e1f` | 2026-12-20 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `758fc2d` | 2026-12-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
| `de79529` | 2026-12-20 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00116 |
