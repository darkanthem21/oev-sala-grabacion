# Informe de salud de métricas

| Campo | Valor |
| --- | --- |
| Historia de usuario | US-02: Solicitud de reserva |
| Último commit | de79529 |
| Criterios de aceptación | 9 |
| Fecha del último commit | 2026-12-20 02:55:57 |
| Ejecución de sus tests | 2026-12-20 18:51:30 |
| Tests incluidos | 66 |
| Commits analizados | 66 |
| Referencia de puntuación | Mediana |
| Informe generado | 20-12-2026, 9:36:27 p. m. |

---

## Resumen general de los tests

| Campo | Valor |
| --- | --- |
| Salud global | 67/100 |
| Omitidos | 0 |
| Excluidos por etiqueta | 0 |
| Sin ejecuciones | 0 |

### Consultas duplicadas (top 10)

| # | Test | Duplicadas | Score | Máx. hist. |
| --- | --- | --- | --- | --- |
| 1 | test_ac3_008_bloques_invalidos_o_manipulados | 93 | 0 | 93 |
| 2 | test_ac9_008_rechazo_en_servidor_de_fechas_no_seleccionables | 47 | 0 | 47 |
| 3 | test_ac3_003_varios_bloques_en_una_misma_fecha | 37 | 0 | 37 |
| 4 | test_ac3_010_resumen_previo_coherente_con_lo_registrado | 30 | 0 | 30 |
| 5 | test_ac7_004_navegacion_entre_meses_dentro_de_limites | 27 | 0 | 27 |
| 6 | test_ac4_002_seleccion_valida_y_persistencia_del_area | 26 | 0 | 26 |
| 7 | test_ac3_002_registro_integro_de_solicitud_completa | 25 | 0 | 25 |
| 8 | test_ac5_004_atomicidad_del_registro_ante_un_error | 25 | 0 | 25 |
| 9 | test_ac5_005_sin_duplicados_por_reenvio | 23 | 0 | 23 |
| 10 | test_ac5_006_solicitud_pendiente_propia_repetida | 22 | 0 | 22 |

### Observaciones QA (top 5)

| Test | Prioridad | Comentario |
| --- | --- | --- |
| ac3_001_presencia_y_semantica_de_los_campos | Alta | Defecto real desde `f6ba198` hasta hoy: el paso 2 no ofrece el campo de requerimientos. Su HTML solo tiene los controles `motivo`, `personas`, `paso`, `next` y `csrfmiddlewaretoken`.<br>Causa: `SolicitudForm` define `observaciones` ("Observaciones y requerimientos técnicos", opcional, hasta 500 caracteres), pero `solicitar.html` solo dibuja `form.motivo` y `form.personas`.<br>Corrección: dibujar `form.observaciones` en el paso 2 con su etiqueta y sus errores, igual que el motivo, y mostrarlo en la ficha del resumen del paso 3.<br>Impacto: el solicitante no puede escribir los requerimientos que exige AC3, aunque el validador sí los ve (`_validacion.html`, `resolucion.html`). La misma corrección resuelve AC3-006 y AC3-010. |
| ac3_006_validacion_de_los_requerimientos | Alta | Defecto real desde `f6ba198` hasta hoy: los requerimientos de 501 caracteres responden `200` sin ningún error visible, porque el paso 2 no dibuja el campo y tampoco sus errores.<br>Causa: `solicitar.html` no incluye `form.observaciones`, así que el error de largo máximo de `SolicitudForm` no llega a la página.<br>Corrección: la de AC3-001, dibujar `form.observaciones` con sus errores en el paso 2.<br>Impacto: un solicitante no puede saber por qué no avanza. La validación del largo en el servidor ya existe y no cambia. |
| ac3_010_resumen_previo_coherente_con_lo_registrado | Alta | Defecto real desde `f6ba198` hasta hoy: el resumen previo al envío no muestra los requerimientos. Un envío armado con `observaciones="Micrófono de solapa"` avanza, el resumen no lo muestra y la solicitud lo guarda.<br>Causa: la ficha del resumen del paso 3 en `solicitar.html` no incluye las observaciones.<br>Corrección: agregar los requerimientos a la ficha del resumen, junto al motivo, con la misma corrección de AC3-001.<br>Impacto: el solicitante confirma una solicitud sin ver uno de los datos que se guardan. |
| ac10_004_interpretacion_estricta_de_la_aceptacion | Media | Defecto real en `main` (`d9c19fc`): `acepta_terminos=0` y `acepta_terminos=false` registran la solicitud; solo el valor vacío la rechaza con el mensaje de los términos.<br>Causa: `_manejar_paso_confirmacion` (`solicitudes/views.py`, línea 541) usa `bool(request.POST.get("acepta_terminos"))`, que es verdadero para cualquier texto no vacío.<br>Corrección: aceptar solo el valor que envía la casilla (`"1"`), por ejemplo con un `BooleanField` de formulario o comparando el valor exacto.<br>Impacto: requiere un envío manipulado, porque el navegador solo manda `"1"` o nada. Pero AC10 pide que la solicitud solo se registre con los términos aceptados, y ADR-G-08 pide guardar la evidencia: un registro con `"false"` quedaría como aceptado. |
| ac7_004_navegacion_entre_meses_dentro_de_limites | Media | Defecto real en `main` (`d9c19fc`): `month=13` y `month=0` responden `500` en el asistente, y en el calendario público, sin sesión, `month=13`, `month=0` y `year=99999` también. Un mes o un año no numérico (`abc`) sí responde `200`.<br>Causa: `construir_calendario_contexto` (`solicitudes/calendar.py`, línea 104) llama a `calendar.monthrange(year, month)` sin validar el rango, y `month=13` lanza `IllegalMonthError`.<br>Corrección: validar el mes (1 a 12) y el año antes de construir el calendario, y tratar los valores fuera de rango como los no numéricos.<br>Impacto: es una entrada manipulada en la URL y no expone datos, pero el calendario público deja el error a la vista de cualquiera. |

### Evolución de ejecuciones por commit

| Commit | Fecha | Ejecutados |
| --- | --- | --- |
| `e940d8f` | 2026-08-31 | 66 |
| `53e9928` | 2026-09-08 | 66 |
| `f357707` | 2026-09-08 | 66 |
| `02652a7` | 2026-09-08 | 66 |
| `52134d7` | 2026-09-08 | 66 |
| `236d796` | 2026-09-08 | 66 |
| `812240f` | 2026-09-22 | 66 |
| `ee7f036` | 2026-09-22 | 66 |
| `47e7649` | 2026-09-22 | 66 |
| `435667d` | 2026-09-26 | 66 |
| `ca284f5` | 2026-09-26 | 66 |
| `7bb0010` | 2026-09-28 | 66 |
| `945a7bd` | 2026-09-28 | 66 |
| `283a6c6` | 2026-09-29 | 66 |
| `56b1819` | 2026-10-02 | 66 |
| `aacc396` | 2026-10-02 | 66 |
| `f6ba198` | 2026-10-03 | 66 |
| `c439918` | 2026-10-04 | 66 |
| `fb76168` | 2026-10-04 | 66 |
| `dc057b4` | 2026-10-04 | 66 |
| `23d383d` | 2026-10-04 | 66 |
| `b7b9a84` | 2026-10-04 | 66 |
| `78208b6` | 2026-10-05 | 66 |
| `124ae67` | 2026-10-05 | 66 |
| `73fdaab` | 2026-10-05 | 66 |
| `4ce86c7` | 2026-10-05 | 66 |
| `c199a04` | 2026-10-05 | 66 |
| `9e699cd` | 2026-10-05 | 66 |
| `09db5d1` | 2026-10-06 | 66 |
| `528b490` | 2026-10-06 | 66 |
| `45106e9` | 2026-10-09 | 66 |
| `27d62e3` | 2026-10-09 | 66 |
| `f8fdf0a` | 2026-10-09 | 66 |
| `5f0ab22` | 2026-10-09 | 66 |
| `5980ffd` | 2026-10-09 | 66 |
| `94b675a` | 2026-10-09 | 66 |
| `2865189` | 2026-10-20 | 66 |
| `0036d3b` | 2026-10-30 | 66 |
| `8d11c4c` | 2026-11-02 | 66 |
| `da01bef` | 2026-11-02 | 66 |
| `29a9106` | 2026-11-02 | 66 |
| `48375c8` | 2026-11-02 | 66 |
| `b906a21` | 2026-11-02 | 66 |
| `b706282` | 2026-11-02 | 66 |
| `e61af05` | 2026-11-03 | 66 |
| `2aa7fc9` | 2026-11-09 | 66 |
| `be6edc7` | 2026-11-09 | 66 |
| `561bba1` | 2026-11-09 | 66 |
| `d7a12ff` | 2026-11-09 | 66 |
| `72ac1e6` | 2026-11-10 | 66 |
| `0190b2b` | 2026-11-10 | 66 |
| `725d165` | 2026-11-10 | 66 |
| `9d2b77c` | 2026-11-10 | 66 |
| `fe9d8f1` | 2026-11-23 | 66 |
| `50acfac` | 2026-11-23 | 66 |
| `63c714a` | 2026-12-10 | 66 |
| `e6f50ac` | 2026-12-10 | 66 |
| `287be7d` | 2026-12-10 | 66 |
| `69c938b` | 2026-12-15 | 66 |
| `eed76db` | 2026-12-15 | 66 |
| `7770bef` | 2026-12-15 | 66 |
| `d9c19fc` | 2026-12-15 | 66 |
| `0ee34aa` | 2026-12-20 | 66 |
| `5f55e1f` | 2026-12-20 | 66 |
| `758fc2d` | 2026-12-20 | 66 |
| `de79529` | 2026-12-20 | 66 |

---

## Detalle por test

### `test_ac1_001_solicitante_con_una_sola_area`

| Campo | Valor |
| --- | --- |
| Salud | 69/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | dc057b4 (2026-10-04 18:47:15) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC1-001] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC1: Identificación de áreas o programas del solicitante |
| Descripción del criterio | El sistema debe identificar las áreas o programas académicos a los que pertenece el usuario solicitante. |
| Descripción del caso de prueba | Solicitante con una sola área activa (confirmar que el sistema reconoce su única área, la fija sin pedir selección y la muestra como área de la solicitud desde el primer paso) |
| Nota | Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De los avisos de US-03 (`da01bef`) y de los bloques por área de US-05 (`7770bef`) vienen `consultas_db` +5, `consultas_lectura` +5, `memoria_peak_mb` +218 KB, `memoria_final_mb` +69 KB, que no son de US-02. Las etiquetas `consultas_db:sum_50`, `consultas_lectura:sum_50`, `memoria_peak_mb:sum_80`, `memoria_final_mb:sum_60` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.<br><br>Costo explicado: `consultas_lectura` +5 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0886 | 0.0546 | 0.0701 | 0.0682 | 0.0701 | Mediana | 0.0886 | 88 |
| Verificación | 0.0007 | 0.0007 | 0.0007 | 0.000706 | 0.0007 | Mediana | 0.0008 | 100 |
| Consultas DB | 47 | 24 | 34 | 33.1 | 34 | Mediana | 47 | 24 |
| Lectura | 45 | 22 | 32 | 31.1 | 32 | Mediana | 45 | 19 |
| Escritura | 2 | 2 | 2 | 2 | 2 | Mediana | 2 | 100 |
| T. DB total | 0.029 | 0.01 | 0.02 | 0.0187 | 0.02 | Mediana | 0.029 | 100 |
| T. DB prom. | 0.0006 | 0.0004 | 0.0006 | 0.000545 | 0.0006 | Mediana | 0.0007 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 6 | 1 | 3 | 2.47 | ≤2 | Absoluta | 6 | 50 |
| Mem. peak | 1.09 | 0.787 | 0.856 | 0.875 | 0.856 | Mediana | 1.09 | 0 |
| Mem. final | 0.905 | 0.751 | 0.818 | 0.818 | 0.818 | Mediana | 0.905 | 62 |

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
| `dc057b4` | 2026-10-04 | 5/5 | 0.059 | 0.0007 | 31 | 29 | 2 | 0.012 | 0.0004 | 0.001 | 2 | 0.826 | 0.777 |
| `23d383d` | 2026-10-04 | 5/5 | 0.0592 | 0.0007 | 31 | 29 | 2 | 0.016 | 0.0005 | 0.001 | 2 | 0.826 | 0.777 |
| `b7b9a84` | 2026-10-04 | 5/5 | 0.0593 | 0.0007 | 31 | 29 | 2 | 0.016 | 0.0005 | 0.001 | 2 | 0.824 | 0.775 |
| `78208b6` | 2026-10-05 | 5/5 | 0.0551 | 0.0007 | 24 | 22 | 2 | 0.013 | 0.0005 | 0.001 | 1 | 0.787 | 0.751 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0551 | 0.0007 | 24 | 22 | 2 | 0.012 | 0.0005 | 0.001 | 1 | 0.789 | 0.753 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0555 | 0.0007 | 24 | 22 | 2 | 0.016 | 0.0007 | 0.001 | 1 | 0.79 | 0.754 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0551 | 0.0007 | 24 | 22 | 2 | 0.012 | 0.0005 | 0.001 | 1 | 0.79 | 0.753 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0551 | 0.0007 | 24 | 22 | 2 | 0.012 | 0.0005 | 0.001 | 1 | 0.791 | 0.754 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0551 | 0.0007 | 24 | 22 | 2 | 0.012 | 0.0005 | 0.001 | 1 | 0.791 | 0.754 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0546 | 0.0007 | 24 | 22 | 2 | 0.01 | 0.0004 | 0.001 | 1 | 0.801 | 0.764 |
| `528b490` | 2026-10-06 | 3/3 | 0.0546 | 0.0007 | 24 | 22 | 2 | 0.01 | 0.0004 | 0.001 | 1 | 0.798 | 0.762 |
| `45106e9` | 2026-10-09 | 3/3 | 0.0546 | 0.0007 | 24 | 22 | 2 | 0.01 | 0.0004 | 0.001 | 1 | 0.801 | 0.764 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0546 | 0.0007 | 24 | 22 | 2 | 0.01 | 0.0004 | 0.001 | 1 | 0.799 | 0.762 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0546 | 0.0007 | 24 | 22 | 2 | 0.01 | 0.0004 | 0.001 | 1 | 0.799 | 0.763 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0546 | 0.0007 | 24 | 22 | 2 | 0.01 | 0.0004 | 0.001 | 1 | 0.799 | 0.763 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0546 | 0.0007 | 24 | 22 | 2 | 0.01 | 0.0004 | 0.001 | 1 | 0.8 | 0.763 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0551 | 0.0007 | 24 | 22 | 2 | 0.013 | 0.0005 | 0.001 | 1 | 0.8 | 0.764 |
| `2865189` | 2026-10-20 | 5/5 | 0.062 | 0.0007 | 29 | 27 | 2 | 0.017 | 0.0006 | 0.001 | 3 | 0.822 | 0.786 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0621 | 0.0007 | 29 | 27 | 2 | 0.017 | 0.0006 | 0.001 | 3 | 0.824 | 0.787 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0643 | 0.0007 | 31 | 29 | 2 | 0.02 | 0.0006 | 0.001 | 3 | 0.828 | 0.79 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0699 | 0.0007 | 33 | 31 | 2 | 0.022 | 0.0007 | 0.001 | 3 | 0.854 | 0.816 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0701 | 0.0007 | 34 | 32 | 2 | 0.022 | 0.0006 | 0.001 | 3 | 0.855 | 0.817 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0701 | 0.0007 | 34 | 32 | 2 | 0.02 | 0.0006 | 0.001 | 3 | 0.856 | 0.818 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0692 | 0.0007 | 34 | 32 | 2 | 0.018 | 0.0005 | 0.001 | 3 | 0.855 | 0.818 |
| `b706282` | 2026-11-02 | 5/5 | 0.07 | 0.0007 | 34 | 32 | 2 | 0.018 | 0.0005 | 0.001 | 3 | 0.856 | 0.819 |
| `e61af05` | 2026-11-03 | 5/5 | 0.0706 | 0.0007 | 34 | 32 | 2 | 0.02 | 0.0006 | 0.001 | 3 | 0.876 | 0.838 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0704 | 0.0007 | 34 | 32 | 2 | 0.021 | 0.0006 | 0.001 | 3 | 0.874 | 0.836 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0708 | 0.0007 | 34 | 32 | 2 | 0.021 | 0.0006 | 0.001 | 3 | 0.875 | 0.837 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0706 | 0.0007 | 34 | 32 | 2 | 0.018 | 0.0005 | 0.001 | 3 | 0.877 | 0.839 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0775 | 0.0007 | 39 | 37 | 2 | 0.022 | 0.0006 | 0.001 | 3 | 0.894 | 0.855 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0769 | 0.0008 | 39 | 37 | 2 | 0.025 | 0.0006 | 0.001 | 3 | 0.894 | 0.855 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0763 | 0.0007 | 39 | 37 | 2 | 0.021 | 0.0005 | 0.001 | 3 | 0.9 | 0.861 |
| `725d165` | 2026-11-10 | 3/3 | 0.0763 | 0.0007 | 39 | 37 | 2 | 0.02 | 0.0005 | 0.001 | 3 | 0.899 | 0.86 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0769 | 0.0007 | 39 | 37 | 2 | 0.02 | 0.0005 | 0.001 | 3 | 0.9 | 0.86 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0772 | 0.0008 | 39 | 37 | 2 | 0.025 | 0.0006 | 0.001 | 3 | 0.901 | 0.862 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0772 | 0.0008 | 39 | 37 | 2 | 0.025 | 0.0006 | 0.001 | 3 | 0.901 | 0.862 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0783 | 0.0007 | 39 | 37 | 2 | 0.027 | 0.0007 | 0.001 | 3 | 0.901 | 0.861 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0778 | 0.0007 | 39 | 37 | 2 | 0.022 | 0.0006 | 0.001 | 3 | 0.902 | 0.862 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0778 | 0.0007 | 39 | 37 | 2 | 0.022 | 0.0006 | 0.001 | 3 | 0.901 | 0.862 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0761 | 0.0007 | 39 | 37 | 2 | 0.022 | 0.0006 | 0.001 | 3 | 0.901 | 0.861 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0761 | 0.0007 | 39 | 37 | 2 | 0.022 | 0.0006 | 0.001 | 3 | 0.899 | 0.86 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0841 | 0.0007 | 42 | 40 | 2 | 0.025 | 0.0006 | 0.001 | 3 | 1.07 | 0.888 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0833 | 0.0007 | 42 | 40 | 2 | 0.029 | 0.0007 | 0.001 | 3 | 1.07 | 0.886 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0841 | 0.0007 | 42 | 40 | 2 | 0.027 | 0.0006 | 0.001 | 3 | 1.07 | 0.888 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.085 | 0.0007 | 43 | 41 | 2 | 0.027 | 0.0006 | 0.001 | 3 | 1.09 | 0.898 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0886 | 0.0007 | 47 | 45 | 2 | 0.029 | 0.0006 | 0.001 | 6 | 1.09 | 0.905 |
| `de79529` | 2026-12-20 | 3/3 | 0.0886 | 0.0007 | 47 | 45 | 2 | 0.029 | 0.0006 | 0.001 | 6 | 1.09 | 0.905 |

### `test_ac1_002_solicitante_con_multiples_areas`

| Campo | Valor |
| --- | --- |
| Salud | 98/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | dc057b4 (2026-10-04 18:47:15) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC1-002] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC1: Identificación de áreas o programas del solicitante |
| Descripción del criterio | El sistema debe identificar las áreas o programas académicos a los que pertenece el usuario solicitante. |
| Descripción del caso de prueba | Solicitante con múltiples áreas activas (garantizar que el selector ofrece exactamente las áreas activas del usuario, sin omitir ninguna ni incluir áreas ajenas o desactivadas) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0238 | 0.0171 | 0.0239 | 0.0216 | 0.0239 | Mediana | 0.0249 | 100 |
| Verificación | 0.0002 | 0.0002 | 0.0002 | 0.0002 | 0.0002 | Mediana | 0.0002 | 100 |
| Consultas DB | 9 | 6 | 9 | 7.91 | 9 | Mediana | 9 | 100 |
| Lectura | 9 | 6 | 9 | 7.91 | 9 | Mediana | 9 | 100 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.006 | 0.004 | 0.006 | 0.00615 | 0.006 | Mediana | 0.009 | 100 |
| T. DB prom. | 0.0007 | 0.0006 | 0.0008 | 0.000785 | 0.0008 | Mediana | 0.001 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 2 | 0 | 2 | 1.57 | ≤2 | Absoluta | 2 | 100 |
| Mem. peak | 0.324 | 0.242 | 0.308 | 0.289 | 0.308 | Mediana | 0.324 | 90 |
| Mem. final | 0.303 | 0.224 | 0.287 | 0.27 | 0.287 | Mediana | 0.303 | 89 |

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
| `dc057b4` | 2026-10-04 | 5/5 | 0.0174 | 0.0002 | 7 | 7 | 0 | 0.005 | 0.0007 | 0.001 | 0 | 0.257 | 0.239 |
| `23d383d` | 2026-10-04 | 5/5 | 0.0175 | 0.0002 | 7 | 7 | 0 | 0.005 | 0.0007 | 0.001 | 0 | 0.257 | 0.239 |
| `b7b9a84` | 2026-10-04 | 5/5 | 0.0171 | 0.0002 | 7 | 7 | 0 | 0.005 | 0.0007 | 0.001 | 0 | 0.257 | 0.239 |
| `78208b6` | 2026-10-05 | 5/5 | 0.0176 | 0.0002 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.001 | 1 | 0.242 | 0.224 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0172 | 0.0002 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.001 | 1 | 0.242 | 0.224 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0174 | 0.0002 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.001 | 1 | 0.242 | 0.225 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0174 | 0.0002 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.001 | 1 | 0.242 | 0.224 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0174 | 0.0002 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.001 | 1 | 0.242 | 0.224 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0174 | 0.0002 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.001 | 1 | 0.242 | 0.224 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0176 | 0.0002 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 1 | 0.247 | 0.23 |
| `528b490` | 2026-10-06 | 3/3 | 0.0176 | 0.0002 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 1 | 0.246 | 0.229 |
| `45106e9` | 2026-10-09 | 3/3 | 0.0176 | 0.0002 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 1 | 0.246 | 0.229 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0176 | 0.0002 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 1 | 0.246 | 0.229 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0176 | 0.0002 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 1 | 0.246 | 0.229 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0175 | 0.0002 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 1 | 0.247 | 0.23 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0175 | 0.0002 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 1 | 0.246 | 0.229 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0174 | 0.0002 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 1 | 0.246 | 0.229 |
| `2865189` | 2026-10-20 | 5/5 | 0.0209 | 0.0002 | 8 | 8 | 0 | 0.006 | 0.0008 | 0.001 | 2 | 0.275 | 0.256 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0208 | 0.0002 | 8 | 8 | 0 | 0.006 | 0.0008 | 0.001 | 2 | 0.275 | 0.256 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0206 | 0.0002 | 8 | 8 | 0 | 0.005 | 0.0006 | 0.001 | 2 | 0.275 | 0.256 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0238 | 0.0002 | 9 | 9 | 0 | 0.006 | 0.0007 | 0.001 | 2 | 0.307 | 0.286 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0241 | 0.0002 | 9 | 9 | 0 | 0.008 | 0.0009 | 0.001 | 2 | 0.308 | 0.287 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0241 | 0.0002 | 9 | 9 | 0 | 0.008 | 0.0009 | 0.001 | 2 | 0.308 | 0.287 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0241 | 0.0002 | 9 | 9 | 0 | 0.007 | 0.0008 | 0.001 | 2 | 0.308 | 0.286 |
| `b706282` | 2026-11-02 | 5/5 | 0.0242 | 0.0002 | 9 | 9 | 0 | 0.008 | 0.0009 | 0.001 | 2 | 0.308 | 0.287 |
| `e61af05` | 2026-11-03 | 5/5 | 0.0246 | 0.0002 | 9 | 9 | 0 | 0.009 | 0.001 | 0.001 | 2 | 0.319 | 0.298 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0247 | 0.0002 | 9 | 9 | 0 | 0.007 | 0.0008 | 0.001 | 2 | 0.317 | 0.297 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0249 | 0.0002 | 9 | 9 | 0 | 0.006 | 0.0007 | 0.001 | 2 | 0.318 | 0.297 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0245 | 0.0002 | 9 | 9 | 0 | 0.008 | 0.0009 | 0.001 | 2 | 0.319 | 0.298 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0246 | 0.0002 | 9 | 9 | 0 | 0.008 | 0.0009 | 0.001 | 2 | 0.318 | 0.298 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0248 | 0.0002 | 9 | 9 | 0 | 0.007 | 0.0008 | 0.001 | 2 | 0.318 | 0.298 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0247 | 0.0002 | 9 | 9 | 0 | 0.008 | 0.0009 | 0.001 | 2 | 0.32 | 0.3 |
| `725d165` | 2026-11-10 | 3/3 | 0.0247 | 0.0002 | 9 | 9 | 0 | 0.008 | 0.0009 | 0.001 | 2 | 0.321 | 0.301 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0245 | 0.0002 | 9 | 9 | 0 | 0.007 | 0.0008 | 0.001 | 2 | 0.32 | 0.3 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0241 | 0.0002 | 9 | 9 | 0 | 0.006 | 0.0007 | 0.001 | 2 | 0.321 | 0.301 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0241 | 0.0002 | 9 | 9 | 0 | 0.006 | 0.0007 | 0.001 | 2 | 0.32 | 0.3 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0241 | 0.0002 | 9 | 9 | 0 | 0.008 | 0.0009 | 0.001 | 2 | 0.321 | 0.3 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0244 | 0.0002 | 9 | 9 | 0 | 0.008 | 0.0009 | 0.001 | 2 | 0.321 | 0.301 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0244 | 0.0002 | 9 | 9 | 0 | 0.008 | 0.0009 | 0.001 | 2 | 0.321 | 0.301 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0242 | 0.0002 | 9 | 9 | 0 | 0.007 | 0.0008 | 0.001 | 2 | 0.32 | 0.3 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0242 | 0.0002 | 9 | 9 | 0 | 0.007 | 0.0008 | 0.001 | 2 | 0.321 | 0.3 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0242 | 0.0002 | 9 | 9 | 0 | 0.007 | 0.0008 | 0.001 | 2 | 0.32 | 0.3 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.024 | 0.0002 | 9 | 9 | 0 | 0.007 | 0.0008 | 0.001 | 2 | 0.32 | 0.3 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0239 | 0.0002 | 9 | 9 | 0 | 0.007 | 0.0008 | 0.001 | 2 | 0.321 | 0.301 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0244 | 0.0002 | 9 | 9 | 0 | 0.007 | 0.0008 | 0.001 | 2 | 0.321 | 0.301 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0238 | 0.0002 | 9 | 9 | 0 | 0.006 | 0.0007 | 0.001 | 2 | 0.323 | 0.303 |
| `de79529` | 2026-12-20 | 3/3 | 0.0238 | 0.0002 | 9 | 9 | 0 | 0.006 | 0.0007 | 0.001 | 2 | 0.324 | 0.303 |

### `test_ac1_003_solicitante_sin_areas_activas`

| Campo | Valor |
| --- | --- |
| Salud | 94/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | dc057b4 (2026-10-04 18:47:15) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC1-003] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC1: Identificación de áreas o programas del solicitante |
| Descripción del criterio | El sistema debe identificar las áreas o programas académicos a los que pertenece el usuario solicitante. |
| Descripción del caso de prueba | Solicitante sin áreas activas (asegurar que quien no tiene áreas, o solo tiene áreas desactivadas, recibe un aviso claro en lugar del formulario y no puede registrar solicitudes ni mediante envíos directos) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0845 | 0.0394 | 0.0811 | 0.0669 | 0.0811 | Mediana | 0.0849 | 100 |
| Verificación | 0.0074 | 0.0053 | 0.0065 | 0.00647 | 0.0065 | Mediana | 0.0076 | 100 |
| Consultas DB | 56 | 32 | 56 | 46.8 | 56 | Mediana | 56 | 100 |
| Lectura | 56 | 32 | 56 | 46.8 | 56 | Mediana | 56 | 100 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.033 | 0.005 | 0.027 | 0.0233 | 0.027 | Mediana | 0.035 | 100 |
| T. DB prom. | 0.0006 | 0.0002 | 0.0005 | 0.000479 | 0.0005 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 8 | 0 | 8 | 5.11 | ≤2 | Absoluta | 8 | 25 |
| Mem. peak | 0.513 | 0.328 | 0.47 | 0.438 | 0.47 | Mediana | 0.513 | 70 |
| Mem. final | 0.462 | 0.29 | 0.418 | 0.393 | 0.418 | Mediana | 0.463 | 66 |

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
| `dc057b4` | 2026-10-04 | 5/5 | 0.0399 | 0.0065 | 32 | 32 | 0 | 0.012 | 0.0004 | 0.001 | 0 | 0.342 | 0.307 |
| `23d383d` | 2026-10-04 | 5/5 | 0.0399 | 0.0065 | 32 | 32 | 0 | 0.009 | 0.0003 | 0.001 | 0 | 0.341 | 0.306 |
| `b7b9a84` | 2026-10-04 | 5/5 | 0.0394 | 0.0065 | 32 | 32 | 0 | 0.008 | 0.0003 | 0.001 | 0 | 0.341 | 0.306 |
| `78208b6` | 2026-10-05 | 5/5 | 0.0418 | 0.0053 | 32 | 32 | 0 | 0.015 | 0.0005 | 0.001 | 0 | 0.328 | 0.29 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0416 | 0.0053 | 32 | 32 | 0 | 0.014 | 0.0004 | 0.001 | 0 | 0.329 | 0.291 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0421 | 0.0053 | 32 | 32 | 0 | 0.013 | 0.0004 | 0.001 | 0 | 0.329 | 0.291 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0417 | 0.0053 | 32 | 32 | 0 | 0.013 | 0.0004 | 0.001 | 0 | 0.329 | 0.291 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0417 | 0.0053 | 32 | 32 | 0 | 0.013 | 0.0004 | 0.001 | 0 | 0.329 | 0.291 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0417 | 0.0053 | 32 | 32 | 0 | 0.013 | 0.0004 | 0.001 | 0 | 0.329 | 0.291 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0428 | 0.0057 | 32 | 32 | 0 | 0.013 | 0.0004 | 0.001 | 0 | 0.345 | 0.31 |
| `528b490` | 2026-10-06 | 3/3 | 0.0428 | 0.0057 | 32 | 32 | 0 | 0.013 | 0.0004 | 0.001 | 0 | 0.346 | 0.311 |
| `45106e9` | 2026-10-09 | 3/3 | 0.0428 | 0.0057 | 32 | 32 | 0 | 0.013 | 0.0004 | 0.001 | 0 | 0.346 | 0.31 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0428 | 0.0057 | 32 | 32 | 0 | 0.013 | 0.0004 | 0.001 | 0 | 0.346 | 0.31 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0413 | 0.0057 | 32 | 32 | 0 | 0.011 | 0.0003 | 0.001 | 0 | 0.345 | 0.31 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0413 | 0.0057 | 32 | 32 | 0 | 0.011 | 0.0003 | 0.001 | 0 | 0.346 | 0.31 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0413 | 0.0057 | 32 | 32 | 0 | 0.011 | 0.0003 | 0.001 | 0 | 0.345 | 0.31 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0415 | 0.0057 | 32 | 32 | 0 | 0.005 | 0.0002 | 0.001 | 0 | 0.346 | 0.31 |
| `2865189` | 2026-10-20 | 5/5 | 0.0641 | 0.0059 | 48 | 48 | 0 | 0.024 | 0.0005 | 0.001 | 8 | 0.413 | 0.367 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0644 | 0.0059 | 48 | 48 | 0 | 0.026 | 0.0005 | 0.001 | 8 | 0.415 | 0.368 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0638 | 0.0059 | 48 | 48 | 0 | 0.025 | 0.0005 | 0.001 | 8 | 0.412 | 0.366 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0806 | 0.0058 | 56 | 56 | 0 | 0.034 | 0.0006 | 0.001 | 8 | 0.469 | 0.417 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0811 | 0.0058 | 56 | 56 | 0 | 0.03 | 0.0005 | 0.001 | 8 | 0.467 | 0.416 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0811 | 0.0058 | 56 | 56 | 0 | 0.03 | 0.0005 | 0.001 | 8 | 0.468 | 0.417 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0811 | 0.0058 | 56 | 56 | 0 | 0.03 | 0.0005 | 0.001 | 8 | 0.47 | 0.419 |
| `b706282` | 2026-11-02 | 5/5 | 0.0808 | 0.0058 | 56 | 56 | 0 | 0.027 | 0.0005 | 0.001 | 8 | 0.47 | 0.418 |
| `e61af05` | 2026-11-03 | 5/5 | 0.0822 | 0.0067 | 56 | 56 | 0 | 0.021 | 0.0004 | 0.001 | 8 | 0.51 | 0.46 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0825 | 0.0067 | 56 | 56 | 0 | 0.035 | 0.0006 | 0.001 | 8 | 0.507 | 0.457 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.084 | 0.0069 | 56 | 56 | 0 | 0.031 | 0.0006 | 0.001 | 8 | 0.508 | 0.457 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0816 | 0.0069 | 56 | 56 | 0 | 0.02 | 0.0004 | 0.001 | 8 | 0.51 | 0.459 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0833 | 0.0069 | 56 | 56 | 0 | 0.029 | 0.0005 | 0.001 | 8 | 0.508 | 0.458 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0842 | 0.0069 | 56 | 56 | 0 | 0.031 | 0.0006 | 0.001 | 8 | 0.51 | 0.46 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0841 | 0.0075 | 56 | 56 | 0 | 0.033 | 0.0006 | 0.001 | 8 | 0.512 | 0.462 |
| `725d165` | 2026-11-10 | 3/3 | 0.0841 | 0.0075 | 56 | 56 | 0 | 0.033 | 0.0006 | 0.001 | 8 | 0.513 | 0.463 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0839 | 0.0075 | 56 | 56 | 0 | 0.033 | 0.0006 | 0.001 | 8 | 0.512 | 0.462 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0831 | 0.0075 | 56 | 56 | 0 | 0.033 | 0.0006 | 0.001 | 8 | 0.512 | 0.462 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0831 | 0.0075 | 56 | 56 | 0 | 0.032 | 0.0006 | 0.001 | 8 | 0.512 | 0.462 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0844 | 0.0075 | 56 | 56 | 0 | 0.032 | 0.0006 | 0.001 | 8 | 0.512 | 0.462 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0849 | 0.0075 | 56 | 56 | 0 | 0.032 | 0.0006 | 0.001 | 8 | 0.511 | 0.461 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0842 | 0.0074 | 56 | 56 | 0 | 0.029 | 0.0005 | 0.001 | 8 | 0.512 | 0.462 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0834 | 0.0074 | 56 | 56 | 0 | 0.028 | 0.0005 | 0.001 | 8 | 0.511 | 0.461 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0834 | 0.0074 | 56 | 56 | 0 | 0.028 | 0.0005 | 0.001 | 8 | 0.51 | 0.46 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0842 | 0.0075 | 56 | 56 | 0 | 0.025 | 0.0004 | 0.001 | 8 | 0.51 | 0.46 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0842 | 0.0075 | 56 | 56 | 0 | 0.032 | 0.0006 | 0.001 | 8 | 0.51 | 0.46 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0842 | 0.0075 | 56 | 56 | 0 | 0.032 | 0.0006 | 0.001 | 8 | 0.511 | 0.46 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0843 | 0.0076 | 56 | 56 | 0 | 0.032 | 0.0006 | 0.001 | 8 | 0.51 | 0.46 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0845 | 0.0074 | 56 | 56 | 0 | 0.033 | 0.0006 | 0.001 | 8 | 0.513 | 0.462 |
| `de79529` | 2026-12-20 | 3/3 | 0.0845 | 0.0074 | 56 | 56 | 0 | 0.033 | 0.0006 | 0.001 | 8 | 0.513 | 0.462 |

### `test_ac1_004_cambio_en_areas_durante_el_flujo`

| Campo | Valor |
| --- | --- |
| Salud | 72/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | dc057b4 (2026-10-04 18:47:15) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC1-004] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC1: Identificación de áreas o programas del solicitante |
| Descripción del criterio | El sistema debe identificar las áreas o programas académicos a los que pertenece el usuario solicitante. |
| Descripción del caso de prueba | Cambio en las áreas del usuario durante el flujo (verificar que si el área elegida se desactiva o se le retira al usuario a mitad del asistente, el sistema vuelve a identificar sus áreas vigentes y no permite enviar con un área que ya no le corresponde) |
| Nota | Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De los avisos de US-03 (`da01bef`) y de los bloques por área de US-05 (`7770bef`) vienen `consultas_db` +2, `consultas_lectura` +2, `memoria_peak_mb` +111 KB, que no son de US-02. Las etiquetas `consultas_db:sum_50`, `consultas_lectura:sum_50`, `memoria_peak_mb:sum_80` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.<br><br>Costo explicado: `consultas_lectura` +1 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0476 | 0.0315 | 0.0424 | 0.0395 | 0.0424 | Mediana | 0.0476 | 100 |
| Verificación | 0.0022 | 0.0021 | 0.0022 | 0.00223 | 0.0022 | Mediana | 0.0024 | 100 |
| Consultas DB | 35 | 23 | 31 | 29.2 | 23 | Mín. especial | 35 | 0 |
| Lectura | 34 | 22 | 30 | 28.2 | 22 | Mín. especial | 34 | 0 |
| Escritura | 1 | 1 | 1 | 1 | 1 | Mediana | 1 | 100 |
| T. DB total | 0.022 | 0.009 | 0.014 | 0.0146 | 0.014 | Mediana | 0.022 | 100 |
| T. DB prom. | 0.0006 | 0.0003 | 0.0005 | 0.000496 | 0.0005 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 3 | 1 | 2 | 1.74 | ≤2 | Absoluta | 3 | 88 |
| Mem. peak | 0.607 | 0.476 | 0.515 | 0.516 | 0.515 | Mediana | 0.607 | 35 |
| Mem. final | 0.243 | 0.188 | 0.224 | 0.216 | 0.224 | Mediana | 0.243 | 81 |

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
| `dc057b4` | 2026-10-04 | 5/5 | 0.0347 | 0.0023 | 33 | 32 | 1 | 0.009 | 0.0003 | 0.001 | 2 | 0.478 | 0.198 |
| `23d383d` | 2026-10-04 | 5/5 | 0.0359 | 0.0022 | 33 | 32 | 1 | 0.012 | 0.0004 | 0.001 | 2 | 0.476 | 0.195 |
| `b7b9a84` | 2026-10-04 | 5/5 | 0.0359 | 0.0023 | 33 | 32 | 1 | 0.013 | 0.0004 | 0.001 | 2 | 0.478 | 0.197 |
| `78208b6` | 2026-10-05 | 5/5 | 0.0321 | 0.0022 | 23 | 22 | 1 | 0.009 | 0.0004 | 0.001 | 1 | 0.481 | 0.19 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0319 | 0.0022 | 23 | 22 | 1 | 0.01 | 0.0004 | 0.001 | 1 | 0.48 | 0.189 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0315 | 0.0024 | 23 | 22 | 1 | 0.011 | 0.0005 | 0.001 | 1 | 0.48 | 0.189 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0319 | 0.0024 | 23 | 22 | 1 | 0.011 | 0.0005 | 0.001 | 1 | 0.479 | 0.188 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0319 | 0.0024 | 23 | 22 | 1 | 0.011 | 0.0005 | 0.001 | 1 | 0.48 | 0.188 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0319 | 0.0023 | 23 | 22 | 1 | 0.011 | 0.0005 | 0.001 | 1 | 0.48 | 0.188 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0316 | 0.0022 | 23 | 22 | 1 | 0.012 | 0.0005 | 0.001 | 1 | 0.483 | 0.191 |
| `528b490` | 2026-10-06 | 3/3 | 0.0316 | 0.0022 | 23 | 22 | 1 | 0.01 | 0.0004 | 0.001 | 1 | 0.483 | 0.192 |
| `45106e9` | 2026-10-09 | 3/3 | 0.0316 | 0.0022 | 23 | 22 | 1 | 0.01 | 0.0004 | 0.001 | 1 | 0.483 | 0.192 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0316 | 0.0022 | 23 | 22 | 1 | 0.01 | 0.0004 | 0.001 | 1 | 0.483 | 0.191 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0316 | 0.0022 | 23 | 22 | 1 | 0.01 | 0.0004 | 0.001 | 1 | 0.483 | 0.191 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0316 | 0.0022 | 23 | 22 | 1 | 0.01 | 0.0004 | 0.001 | 1 | 0.483 | 0.191 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0316 | 0.0022 | 23 | 22 | 1 | 0.01 | 0.0004 | 0.001 | 1 | 0.483 | 0.191 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0317 | 0.0023 | 23 | 22 | 1 | 0.012 | 0.0005 | 0.001 | 1 | 0.483 | 0.191 |
| `2865189` | 2026-10-20 | 5/5 | 0.0382 | 0.0022 | 28 | 27 | 1 | 0.013 | 0.0005 | 0.001 | 2 | 0.491 | 0.199 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0382 | 0.0023 | 28 | 27 | 1 | 0.013 | 0.0005 | 0.001 | 2 | 0.491 | 0.2 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0395 | 0.0022 | 29 | 28 | 1 | 0.014 | 0.0005 | 0.001 | 2 | 0.492 | 0.202 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0412 | 0.0022 | 30 | 29 | 1 | 0.013 | 0.0004 | 0.001 | 2 | 0.514 | 0.222 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0424 | 0.0022 | 31 | 30 | 1 | 0.014 | 0.0005 | 0.001 | 2 | 0.514 | 0.222 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0424 | 0.0022 | 31 | 30 | 1 | 0.014 | 0.0005 | 0.001 | 2 | 0.515 | 0.222 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0424 | 0.0022 | 31 | 30 | 1 | 0.014 | 0.0005 | 0.001 | 2 | 0.515 | 0.224 |
| `b706282` | 2026-11-02 | 5/5 | 0.0425 | 0.0022 | 31 | 30 | 1 | 0.017 | 0.0005 | 0.001 | 2 | 0.516 | 0.224 |
| `e61af05` | 2026-11-03 | 5/5 | 0.0433 | 0.0022 | 31 | 30 | 1 | 0.017 | 0.0005 | 0.001 | 2 | 0.521 | 0.23 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0434 | 0.0022 | 31 | 30 | 1 | 0.016 | 0.0005 | 0.001 | 2 | 0.523 | 0.233 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0437 | 0.0022 | 31 | 30 | 1 | 0.015 | 0.0005 | 0.001 | 2 | 0.525 | 0.233 |
| `561bba1` | 2026-11-09 | 5/5 | 0.044 | 0.0022 | 31 | 30 | 1 | 0.018 | 0.0006 | 0.001 | 2 | 0.525 | 0.234 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.045 | 0.0024 | 32 | 31 | 1 | 0.019 | 0.0006 | 0.001 | 2 | 0.527 | 0.235 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0452 | 0.0022 | 32 | 31 | 1 | 0.019 | 0.0006 | 0.001 | 2 | 0.528 | 0.237 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0443 | 0.0022 | 32 | 31 | 1 | 0.017 | 0.0005 | 0.001 | 2 | 0.529 | 0.238 |
| `725d165` | 2026-11-10 | 3/3 | 0.0443 | 0.0022 | 32 | 31 | 1 | 0.017 | 0.0005 | 0.001 | 2 | 0.527 | 0.237 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0428 | 0.0022 | 32 | 31 | 1 | 0.016 | 0.0005 | 0.001 | 2 | 0.528 | 0.237 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0437 | 0.0022 | 32 | 31 | 1 | 0.016 | 0.0005 | 0.001 | 2 | 0.528 | 0.236 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0437 | 0.0022 | 32 | 31 | 1 | 0.016 | 0.0005 | 0.001 | 2 | 0.528 | 0.237 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0434 | 0.0023 | 32 | 31 | 1 | 0.017 | 0.0005 | 0.001 | 2 | 0.527 | 0.237 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0437 | 0.0022 | 32 | 31 | 1 | 0.019 | 0.0006 | 0.001 | 2 | 0.528 | 0.237 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0437 | 0.0022 | 32 | 31 | 1 | 0.019 | 0.0006 | 0.001 | 2 | 0.528 | 0.237 |
| `69c938b` | 2026-12-15 | 5/5 | 0.043 | 0.0022 | 32 | 31 | 1 | 0.018 | 0.0006 | 0.001 | 2 | 0.527 | 0.236 |
| `eed76db` | 2026-12-15 | 3/3 | 0.043 | 0.0022 | 32 | 31 | 1 | 0.016 | 0.0005 | 0.001 | 2 | 0.528 | 0.237 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0463 | 0.0024 | 33 | 32 | 1 | 0.018 | 0.0005 | 0.001 | 2 | 0.6 | 0.238 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0454 | 0.0022 | 33 | 32 | 1 | 0.019 | 0.0006 | 0.001 | 2 | 0.6 | 0.237 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.046 | 0.0023 | 33 | 32 | 1 | 0.02 | 0.0006 | 0.001 | 2 | 0.6 | 0.236 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.047 | 0.0021 | 34 | 33 | 1 | 0.019 | 0.0006 | 0.001 | 2 | 0.603 | 0.239 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0476 | 0.0022 | 35 | 34 | 1 | 0.022 | 0.0006 | 0.001 | 3 | 0.607 | 0.243 |
| `de79529` | 2026-12-20 | 3/3 | 0.0476 | 0.0022 | 35 | 34 | 1 | 0.022 | 0.0006 | 0.001 | 3 | 0.607 | 0.243 |

### `test_ac1_005_acceso_restringido_a_solicitantes`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | dc057b4 (2026-10-04 18:47:15) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC1-005] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC1: Identificación de áreas o programas del solicitante |
| Descripción del criterio | El sistema debe identificar las áreas o programas académicos a los que pertenece el usuario solicitante. |
| Descripción del caso de prueba | Acceso restringido a solicitantes autenticados (impedir que usuarios sin sesión o sin el rol Solicitante accedan al asistente o consulten las áreas, redirigiéndolos al ingreso correspondiente) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0109 | 0.0105 | 0.0108 | 0.0108 | 0.0108 | Mediana | 0.0112 | 100 |
| Verificación | 0.0009 | 0.0008 | 0.0009 | 0.000881 | 0.0009 | Mediana | 0.0009 | 100 |
| Consultas DB | 6 | 6 | 6 | 6 | 6 | Mediana | 6 | 100 |
| Lectura | 6 | 6 | 6 | 6 | 6 | Mediana | 6 | 100 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.003 | 0.002 | 0.003 | 0.00326 | 0.003 | Mediana | 0.005 | 100 |
| T. DB prom. | 0.0005 | 0.0003 | 0.0005 | 0.000543 | 0.0005 | Mediana | 0.0008 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.169 | 0.168 | 0.17 | 0.169 | 0.17 | Mediana | 0.171 | 100 |
| Mem. final | 0.132 | 0.131 | 0.132 | 0.132 | 0.132 | Mediana | 0.134 | 100 |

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
| `dc057b4` | 2026-10-04 | 5/5 | 0.0111 | 0.0009 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 0 | 0.17 | 0.133 |
| `23d383d` | 2026-10-04 | 5/5 | 0.0108 | 0.0009 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 0 | 0.17 | 0.133 |
| `b7b9a84` | 2026-10-04 | 5/5 | 0.0111 | 0.0009 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 0 | 0.169 | 0.132 |
| `78208b6` | 2026-10-05 | 5/5 | 0.0106 | 0.0008 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 0 | 0.17 | 0.133 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0105 | 0.0008 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 0 | 0.17 | 0.133 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.011 | 0.0009 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 0 | 0.17 | 0.133 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0109 | 0.0008 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.001 | 0 | 0.17 | 0.133 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0107 | 0.0008 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 0 | 0.17 | 0.133 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0107 | 0.0008 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 0 | 0.17 | 0.133 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0105 | 0.0009 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 0 | 0.171 | 0.134 |
| `528b490` | 2026-10-06 | 3/3 | 0.0105 | 0.0009 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 0 | 0.17 | 0.133 |
| `45106e9` | 2026-10-09 | 3/3 | 0.0105 | 0.0009 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 0 | 0.17 | 0.133 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0105 | 0.0009 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 0 | 0.17 | 0.133 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0105 | 0.0009 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 0 | 0.17 | 0.133 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0105 | 0.0009 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 0 | 0.17 | 0.133 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0105 | 0.0009 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 0 | 0.17 | 0.133 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0107 | 0.0009 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 0 | 0.17 | 0.133 |
| `2865189` | 2026-10-20 | 5/5 | 0.0109 | 0.0008 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 0 | 0.17 | 0.132 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.011 | 0.0009 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.001 | 0 | 0.17 | 0.133 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0106 | 0.0009 | 6 | 6 | 0 | 0.002 | 0.0003 | 0.001 | 0 | 0.17 | 0.133 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0109 | 0.0008 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 0 | 0.17 | 0.133 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0108 | 0.0009 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 0 | 0.17 | 0.133 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0108 | 0.0009 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 0 | 0.17 | 0.132 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0108 | 0.0009 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 0 | 0.17 | 0.133 |
| `b706282` | 2026-11-02 | 5/5 | 0.0109 | 0.0009 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 0 | 0.17 | 0.133 |
| `e61af05` | 2026-11-03 | 3/3 | 0.0109 | 0.0009 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 0 | 0.17 | 0.132 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0107 | 0.0009 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 0 | 0.17 | 0.132 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0107 | 0.0009 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 0 | 0.168 | 0.131 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0108 | 0.0009 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 0 | 0.17 | 0.132 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0112 | 0.0009 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.001 | 0 | 0.168 | 0.131 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0111 | 0.0009 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 0 | 0.168 | 0.131 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0109 | 0.0009 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 0 | 0.169 | 0.131 |
| `725d165` | 2026-11-10 | 3/3 | 0.0109 | 0.0009 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 0 | 0.169 | 0.132 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0108 | 0.0008 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 0 | 0.169 | 0.131 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0109 | 0.0009 | 6 | 6 | 0 | 0.002 | 0.0003 | 0.001 | 0 | 0.169 | 0.132 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0109 | 0.0009 | 6 | 6 | 0 | 0.002 | 0.0003 | 0.001 | 0 | 0.169 | 0.132 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0109 | 0.0009 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 0 | 0.169 | 0.132 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.011 | 0.0009 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 0 | 0.168 | 0.131 |
| `287be7d` | 2026-12-10 | 3/3 | 0.011 | 0.0009 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 0 | 0.168 | 0.131 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0106 | 0.0009 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 0 | 0.168 | 0.131 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0106 | 0.0009 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 0 | 0.169 | 0.132 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0111 | 0.0009 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 0 | 0.169 | 0.132 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.011 | 0.0009 | 6 | 6 | 0 | 0.002 | 0.0003 | 0.001 | 0 | 0.169 | 0.131 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0108 | 0.0009 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 0 | 0.168 | 0.131 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0108 | 0.0008 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 0 | 0.169 | 0.131 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.011 | 0.0009 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.001 | 0 | 0.169 | 0.132 |
| `de79529` | 2026-12-20 | 3/3 | 0.0109 | 0.0009 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 0 | 0.169 | 0.132 |

### `test_ac10_001_visualizacion_de_los_terminos`

| Campo | Valor |
| --- | --- |
| Salud | 71/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | dc057b4 (2026-10-04 18:47:15) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC10-001] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC10: Términos y condiciones de uso |
| Descripción del criterio | El sistema debe mostrar, en el formulario de solicitud, los términos y condiciones de uso del servicio. La solicitud solo puede ingresarse si los términos y condiciones han sido aceptados. Cada solicitud guarda cuándo se aceptaron y qué versión de los términos. El texto de los términos no puede quedar vacío (US-04 AC5). |
| Descripción del caso de prueba | Visualización de los términos y condiciones (confirmar que antes de enviar se muestran los términos vigentes completos, con la casilla de aceptación desmarcada y el envío deshabilitado) |
| Nota | Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De los avisos de US-03 (`da01bef`) y de los bloques por área de US-05 (`7770bef`) vienen `consultas_db` +2, `consultas_lectura` +2, que no son de US-02. Las etiquetas `consultas_db:sum_30`, `consultas_lectura:sum_30` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.<br><br>Costo explicado: `consultas_lectura` +4 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0272 | 0.0125 | 0.0183 | 0.0182 | 0.0183 | Mediana | 0.0272 | 100 |
| Verificación | 0.0007 | 0.0006 | 0.0006 | 0.00064 | 0.0006 | Mediana | 0.0007 | 100 |
| Consultas DB | 17 | 5 | 8 | 8.81 | 8 | Mediana | 17 | 0 |
| Lectura | 17 | 5 | 8 | 8.81 | 8 | Mediana | 17 | 0 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.009 | 0.002 | 0.004 | 0.0053 | 0.004 | Mediana | 0.01 | 100 |
| T. DB prom. | 0.0005 | 0.0003 | 0.0006 | 0.000594 | 0.0006 | Mediana | 0.0008 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 4 | 0 | 1 | 0.766 | ≤2 | Absoluta | 4 | 75 |
| Mem. peak | 0.239 | 0.208 | 0.214 | 0.218 | 0.214 | Mediana | 0.239 | 68 |
| Mem. final | 0.162 | 0.106 | 0.133 | 0.13 | 0.133 | Mediana | 0.162 | 38 |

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
| `dc057b4` | 2026-10-04 | 5/5 | 0.0129 | 0.0006 | 7 | 7 | 0 | 0.002 | 0.0003 | 0.001 | 0 | 0.215 | 0.113 |
| `23d383d` | 2026-10-04 | 5/5 | 0.0133 | 0.0006 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.214 | 0.112 |
| `b7b9a84` | 2026-10-04 | 5/5 | 0.0129 | 0.0006 | 7 | 7 | 0 | 0.002 | 0.0003 | 0.001 | 0 | 0.214 | 0.113 |
| `78208b6` | 2026-10-05 | 5/5 | 0.0128 | 0.0006 | 5 | 5 | 0 | 0.003 | 0.0006 | 0.001 | 0 | 0.209 | 0.107 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0127 | 0.0006 | 5 | 5 | 0 | 0.003 | 0.0006 | 0.001 | 0 | 0.209 | 0.107 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0125 | 0.0006 | 5 | 5 | 0 | 0.003 | 0.0006 | 0.001 | 0 | 0.209 | 0.107 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0127 | 0.0006 | 5 | 5 | 0 | 0.003 | 0.0006 | 0.001 | 0 | 0.209 | 0.107 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0127 | 0.0006 | 5 | 5 | 0 | 0.003 | 0.0006 | 0.001 | 0 | 0.208 | 0.106 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0127 | 0.0006 | 5 | 5 | 0 | 0.003 | 0.0006 | 0.001 | 0 | 0.208 | 0.106 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0128 | 0.0006 | 5 | 5 | 0 | 0.003 | 0.0006 | 0.001 | 0 | 0.209 | 0.11 |
| `528b490` | 2026-10-06 | 3/3 | 0.0128 | 0.0006 | 5 | 5 | 0 | 0.003 | 0.0006 | 0.001 | 0 | 0.209 | 0.11 |
| `45106e9` | 2026-10-09 | 3/3 | 0.0128 | 0.0006 | 5 | 5 | 0 | 0.003 | 0.0006 | 0.001 | 0 | 0.209 | 0.109 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0128 | 0.0006 | 5 | 5 | 0 | 0.003 | 0.0006 | 0.001 | 0 | 0.209 | 0.109 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0128 | 0.0006 | 5 | 5 | 0 | 0.003 | 0.0006 | 0.001 | 0 | 0.209 | 0.11 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0128 | 0.0006 | 5 | 5 | 0 | 0.003 | 0.0006 | 0.001 | 0 | 0.209 | 0.109 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0128 | 0.0006 | 5 | 5 | 0 | 0.003 | 0.0006 | 0.001 | 0 | 0.209 | 0.11 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0129 | 0.0006 | 5 | 5 | 0 | 0.003 | 0.0006 | 0.001 | 0 | 0.209 | 0.11 |
| `2865189` | 2026-10-20 | 5/5 | 0.0159 | 0.0006 | 7 | 7 | 0 | 0.003 | 0.0004 | 0.001 | 1 | 0.214 | 0.113 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0159 | 0.0006 | 7 | 7 | 0 | 0.003 | 0.0004 | 0.001 | 1 | 0.215 | 0.114 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0156 | 0.0006 | 7 | 7 | 0 | 0.002 | 0.0003 | 0.001 | 1 | 0.214 | 0.114 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0183 | 0.0006 | 8 | 8 | 0 | 0.005 | 0.0006 | 0.001 | 1 | 0.214 | 0.133 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0183 | 0.0006 | 8 | 8 | 0 | 0.005 | 0.0006 | 0.001 | 1 | 0.214 | 0.133 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0183 | 0.0006 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 1 | 0.214 | 0.133 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0183 | 0.0006 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 1 | 0.214 | 0.133 |
| `b706282` | 2026-11-02 | 5/5 | 0.0183 | 0.0006 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 1 | 0.214 | 0.133 |
| `e61af05` | 2026-11-03 | 5/5 | 0.0185 | 0.0006 | 8 | 8 | 0 | 0.005 | 0.0006 | 0.001 | 1 | 0.214 | 0.139 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0182 | 0.0006 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 1 | 0.214 | 0.139 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0186 | 0.0007 | 8 | 8 | 0 | 0.005 | 0.0006 | 0.001 | 1 | 0.214 | 0.14 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0186 | 0.0006 | 8 | 8 | 0 | 0.005 | 0.0006 | 0.001 | 1 | 0.215 | 0.141 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0236 | 0.0007 | 12 | 12 | 0 | 0.008 | 0.0007 | 0.001 | 1 | 0.225 | 0.145 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0235 | 0.0007 | 12 | 12 | 0 | 0.007 | 0.0006 | 0.001 | 1 | 0.225 | 0.145 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0237 | 0.0007 | 12 | 12 | 0 | 0.008 | 0.0007 | 0.001 | 1 | 0.225 | 0.148 |
| `725d165` | 2026-11-10 | 3/3 | 0.0237 | 0.0007 | 12 | 12 | 0 | 0.008 | 0.0007 | 0.001 | 1 | 0.224 | 0.147 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0225 | 0.0007 | 12 | 12 | 0 | 0.008 | 0.0007 | 0.001 | 1 | 0.225 | 0.147 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0227 | 0.0007 | 12 | 12 | 0 | 0.008 | 0.0007 | 0.001 | 1 | 0.225 | 0.148 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0227 | 0.0007 | 12 | 12 | 0 | 0.008 | 0.0007 | 0.001 | 1 | 0.224 | 0.148 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0227 | 0.0007 | 12 | 12 | 0 | 0.008 | 0.0007 | 0.001 | 1 | 0.224 | 0.147 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.023 | 0.0007 | 12 | 12 | 0 | 0.008 | 0.0007 | 0.001 | 1 | 0.225 | 0.148 |
| `287be7d` | 2026-12-10 | 3/3 | 0.023 | 0.0007 | 12 | 12 | 0 | 0.008 | 0.0007 | 0.001 | 1 | 0.224 | 0.147 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0229 | 0.0007 | 12 | 12 | 0 | 0.008 | 0.0007 | 0.001 | 1 | 0.225 | 0.148 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0229 | 0.0007 | 12 | 12 | 0 | 0.008 | 0.0007 | 0.001 | 1 | 0.225 | 0.148 |
| `7770bef` | 2026-12-15 | 5/5 | 0.024 | 0.0007 | 13 | 13 | 0 | 0.01 | 0.0008 | 0.001 | 1 | 0.227 | 0.147 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0236 | 0.0007 | 13 | 13 | 0 | 0.008 | 0.0006 | 0.001 | 1 | 0.229 | 0.149 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.024 | 0.0007 | 13 | 13 | 0 | 0.009 | 0.0007 | 0.001 | 1 | 0.228 | 0.149 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0239 | 0.0007 | 13 | 13 | 0 | 0.01 | 0.0008 | 0.001 | 1 | 0.229 | 0.149 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0272 | 0.0007 | 17 | 17 | 0 | 0.009 | 0.0005 | 0.001 | 4 | 0.239 | 0.162 |
| `de79529` | 2026-12-20 | 3/3 | 0.0272 | 0.0007 | 17 | 17 | 0 | 0.009 | 0.0005 | 0.001 | 4 | 0.239 | 0.162 |

### `test_ac10_002_envio_sin_aceptar_los_terminos`

| Campo | Valor |
| --- | --- |
| Salud | 70/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | dc057b4 (2026-10-04 18:47:15) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC10-002] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC10: Términos y condiciones de uso |
| Descripción del criterio | El sistema debe mostrar, en el formulario de solicitud, los términos y condiciones de uso del servicio. La solicitud solo puede ingresarse si los términos y condiciones han sido aceptados. Cada solicitud guarda cuándo se aceptaron y qué versión de los términos. El texto de los términos no puede quedar vacío (US-04 AC5). |
| Descripción del caso de prueba | Envío sin aceptar los términos (asegurar que el servidor rechaza la solicitud y no registra nada si no se aceptaron los términos, aunque se eluda el bloqueo del botón) |
| Nota | Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De los avisos de US-03 (`da01bef`) y de los bloques por área de US-05 (`7770bef`) vienen `consultas_db` +2, `consultas_lectura` +2, que no son de US-02. Las etiquetas `consultas_db:sum_30`, `consultas_lectura:sum_30` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.<br><br>Costo explicado: `consultas_lectura` +4 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0259 | 0.011 | 0.0169 | 0.0168 | 0.0169 | Mediana | 0.0259 | 100 |
| Verificación | 0.0043 | 0.0038 | 0.0041 | 0.00407 | 0.0041 | Mediana | 0.0043 | 100 |
| Consultas DB | 17 | 5 | 8 | 8.81 | 8 | Mediana | 17 | 0 |
| Lectura | 17 | 5 | 8 | 8.81 | 8 | Mediana | 17 | 0 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.008 | 0.001 | 0.004 | 0.00509 | 0.004 | Mediana | 0.009 | 100 |
| T. DB prom. | 0.0005 | 0.0001 | 0.0006 | 0.00057 | 0.0006 | Mediana | 0.0008 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 4 | 0 | 1 | 0.766 | ≤2 | Absoluta | 4 | 75 |
| Mem. peak | 0.242 | 0.211 | 0.216 | 0.22 | 0.216 | Mediana | 0.242 | 67 |
| Mem. final | 0.147 | 0.0878 | 0.119 | 0.113 | 0.119 | Mediana | 0.147 | 36 |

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
| `dc057b4` | 2026-10-04 | 5/5 | 0.0119 | 0.0042 | 7 | 7 | 0 | 0.005 | 0.0007 | 0.001 | 0 | 0.216 | 0.0913 |
| `23d383d` | 2026-10-04 | 5/5 | 0.0116 | 0.0043 | 7 | 7 | 0 | 0.002 | 0.0003 | 0.001 | 0 | 0.216 | 0.0913 |
| `b7b9a84` | 2026-10-04 | 5/5 | 0.0118 | 0.0042 | 7 | 7 | 0 | 0.001 | 0.0001 | 0.001 | 0 | 0.216 | 0.0912 |
| `78208b6` | 2026-10-05 | 5/5 | 0.0113 | 0.0039 | 5 | 5 | 0 | 0.003 | 0.0006 | 0.001 | 0 | 0.211 | 0.0879 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0111 | 0.0039 | 5 | 5 | 0 | 0.002 | 0.0004 | 0.001 | 0 | 0.211 | 0.0878 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0111 | 0.0038 | 5 | 5 | 0 | 0.002 | 0.0004 | 0.001 | 0 | 0.211 | 0.0879 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.011 | 0.0038 | 5 | 5 | 0 | 0.003 | 0.0006 | 0.001 | 0 | 0.211 | 0.0878 |
| `c199a04` | 2026-10-05 | 3/3 | 0.011 | 0.0038 | 5 | 5 | 0 | 0.003 | 0.0006 | 0.001 | 0 | 0.211 | 0.088 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.011 | 0.0038 | 5 | 5 | 0 | 0.003 | 0.0006 | 0.001 | 0 | 0.211 | 0.0878 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0111 | 0.0039 | 5 | 5 | 0 | 0.003 | 0.0006 | 0.001 | 0 | 0.211 | 0.0909 |
| `528b490` | 2026-10-06 | 3/3 | 0.0111 | 0.0039 | 5 | 5 | 0 | 0.003 | 0.0006 | 0.001 | 0 | 0.211 | 0.0915 |
| `45106e9` | 2026-10-09 | 3/3 | 0.0111 | 0.0039 | 5 | 5 | 0 | 0.003 | 0.0006 | 0.001 | 0 | 0.211 | 0.0912 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0111 | 0.0039 | 5 | 5 | 0 | 0.003 | 0.0006 | 0.001 | 0 | 0.211 | 0.0919 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0111 | 0.0039 | 5 | 5 | 0 | 0.003 | 0.0006 | 0.001 | 0 | 0.211 | 0.0916 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0111 | 0.0039 | 5 | 5 | 0 | 0.003 | 0.0006 | 0.001 | 0 | 0.211 | 0.0913 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0111 | 0.0039 | 5 | 5 | 0 | 0.003 | 0.0006 | 0.001 | 0 | 0.211 | 0.0913 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0113 | 0.0039 | 5 | 5 | 0 | 0.003 | 0.0006 | 0.001 | 0 | 0.211 | 0.0912 |
| `2865189` | 2026-10-20 | 5/5 | 0.0142 | 0.0039 | 7 | 7 | 0 | 0.003 | 0.0004 | 0.001 | 1 | 0.216 | 0.0978 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0142 | 0.0039 | 7 | 7 | 0 | 0.003 | 0.0004 | 0.001 | 1 | 0.216 | 0.0981 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0142 | 0.0039 | 7 | 7 | 0 | 0.003 | 0.0004 | 0.001 | 1 | 0.216 | 0.0983 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0169 | 0.0039 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 1 | 0.217 | 0.119 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0168 | 0.0039 | 8 | 8 | 0 | 0.003 | 0.0004 | 0.001 | 1 | 0.216 | 0.119 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0168 | 0.0039 | 8 | 8 | 0 | 0.003 | 0.0004 | 0.001 | 1 | 0.216 | 0.12 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0168 | 0.0039 | 8 | 8 | 0 | 0.003 | 0.0004 | 0.001 | 1 | 0.216 | 0.119 |
| `b706282` | 2026-11-02 | 5/5 | 0.0171 | 0.0039 | 8 | 8 | 0 | 0.005 | 0.0006 | 0.001 | 1 | 0.217 | 0.119 |
| `e61af05` | 2026-11-03 | 5/5 | 0.0173 | 0.0041 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 1 | 0.216 | 0.126 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0174 | 0.0041 | 8 | 8 | 0 | 0.005 | 0.0006 | 0.001 | 1 | 0.216 | 0.126 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0178 | 0.0041 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 1 | 0.216 | 0.126 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0179 | 0.0042 | 8 | 8 | 0 | 0.005 | 0.0006 | 0.001 | 1 | 0.216 | 0.127 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0226 | 0.0042 | 12 | 12 | 0 | 0.008 | 0.0007 | 0.001 | 1 | 0.228 | 0.132 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0223 | 0.0041 | 12 | 12 | 0 | 0.008 | 0.0007 | 0.001 | 1 | 0.227 | 0.131 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0225 | 0.0043 | 12 | 12 | 0 | 0.008 | 0.0007 | 0.001 | 1 | 0.227 | 0.132 |
| `725d165` | 2026-11-10 | 3/3 | 0.0225 | 0.0043 | 12 | 12 | 0 | 0.008 | 0.0007 | 0.001 | 1 | 0.227 | 0.132 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0216 | 0.0043 | 12 | 12 | 0 | 0.008 | 0.0007 | 0.001 | 1 | 0.227 | 0.132 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0214 | 0.0043 | 12 | 12 | 0 | 0.008 | 0.0007 | 0.001 | 1 | 0.226 | 0.131 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0214 | 0.0043 | 12 | 12 | 0 | 0.007 | 0.0006 | 0.001 | 1 | 0.227 | 0.132 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0213 | 0.0043 | 12 | 12 | 0 | 0.008 | 0.0007 | 0.001 | 1 | 0.227 | 0.132 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0217 | 0.0043 | 12 | 12 | 0 | 0.009 | 0.0008 | 0.001 | 1 | 0.227 | 0.132 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0217 | 0.0043 | 12 | 12 | 0 | 0.008 | 0.0007 | 0.001 | 1 | 0.227 | 0.132 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0209 | 0.0042 | 12 | 12 | 0 | 0.008 | 0.0007 | 0.001 | 1 | 0.226 | 0.131 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0209 | 0.0042 | 12 | 12 | 0 | 0.008 | 0.0007 | 0.001 | 1 | 0.227 | 0.132 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0226 | 0.0042 | 13 | 13 | 0 | 0.009 | 0.0007 | 0.001 | 1 | 0.231 | 0.133 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0226 | 0.0042 | 13 | 13 | 0 | 0.009 | 0.0007 | 0.001 | 1 | 0.231 | 0.133 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0226 | 0.0043 | 13 | 13 | 0 | 0.007 | 0.0005 | 0.001 | 1 | 0.231 | 0.133 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0225 | 0.0042 | 13 | 13 | 0 | 0.009 | 0.0007 | 0.001 | 1 | 0.231 | 0.132 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0259 | 0.0043 | 17 | 17 | 0 | 0.008 | 0.0005 | 0.001 | 4 | 0.242 | 0.147 |
| `de79529` | 2026-12-20 | 3/3 | 0.0259 | 0.0043 | 17 | 17 | 0 | 0.008 | 0.0005 | 0.001 | 4 | 0.242 | 0.147 |

### `test_ac10_003_envio_con_los_terminos_aceptados`

| Campo | Valor |
| --- | --- |
| Salud | 65/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 78208b6 (2026-10-05 10:33:21) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC10-003] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC10: Términos y condiciones de uso |
| Descripción del criterio | El sistema debe mostrar, en el formulario de solicitud, los términos y condiciones de uso del servicio. La solicitud solo puede ingresarse si los términos y condiciones han sido aceptados. Cada solicitud guarda cuándo se aceptaron y qué versión de los términos. El texto de los términos no puede quedar vacío (US-04 AC5). |
| Descripción del caso de prueba | Envío con los términos aceptados (verificar que al aceptar los términos la solicitud se registra correctamente) |
| Nota | Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De los bloques por área de US-05 (`7770bef`) vienen `consultas_db` +4, `consultas_lectura` +4, `memoria_peak_mb` +10 KB, que no son de US-02. Las etiquetas `consultas_db:sum_30`, `consultas_lectura:sum_30`, `memoria_peak_mb:sum_50` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.<br><br>Costo explicado: `consultas_lectura` +8 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011) y +1 en `63c714a` (el bloqueo de la cuenta al enviar, que impide que una sanción y un envío se crucen). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0429 | 0.0186 | 0.0239 | 0.027 | 0.0239 | Mediana | 0.0429 | 62 |
| Verificación | 0.0012 | 0.0011 | 0.0011 | 0.00112 | 0.0011 | Mediana | 0.0012 | 100 |
| Consultas DB | 43 | 20 | 24 | 27 | 24 | Mediana | 43 | 0 |
| Lectura | 40 | 17 | 21 | 24 | 21 | Mediana | 40 | 0 |
| Escritura | 3 | 3 | 3 | 3 | 3 | Mediana | 3 | 100 |
| T. DB total | 0.017 | 0.005 | 0.01 | 0.0113 | 0.01 | Mediana | 0.022 | 100 |
| T. DB prom. | 0.0004 | 0.0003 | 0.0004 | 0.000405 | 0.0004 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 17 | 3 | 5 | 6.86 | ≤2 | Absoluta | 17 | 0 |
| Mem. peak | 0.424 | 0.371 | 0.385 | 0.388 | 0.385 | Mediana | 0.424 | 68 |
| Mem. final | 0.0933 | 0.0558 | 0.0656 | 0.0681 | 0.0656 | Mediana | 0.0933 | 21 |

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
| `dc057b4` | 2026-10-04 | 0/5 | 0.0263 | 0.0014 | 23 | 20 | 3 | 0.009 | 0.0004 | 0.001 | 4 | 0.438 | 0.125 |
| `23d383d` | 2026-10-04 | 0/5 | 0.0245 | 0.0015 | 23 | 20 | 3 | 0.006 | 0.0003 | 0.001 | 4 | 0.437 | 0.124 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0.0246 | 0.0015 | 23 | 20 | 3 | 0.003 | 0.0001 | 0.001 | 4 | 0.436 | 0.124 |
| `78208b6` | 2026-10-05 | 5/5 | 0.0186 | 0.0011 | 20 | 17 | 3 | 0.005 | 0.0003 | 0.001 | 3 | 0.371 | 0.0563 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0188 | 0.0011 | 20 | 17 | 3 | 0.006 | 0.0003 | 0.001 | 3 | 0.373 | 0.0576 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0194 | 0.0012 | 20 | 17 | 3 | 0.006 | 0.0003 | 0.001 | 3 | 0.372 | 0.0567 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.019 | 0.0011 | 20 | 17 | 3 | 0.006 | 0.0003 | 0.001 | 3 | 0.372 | 0.0558 |
| `c199a04` | 2026-10-05 | 3/3 | 0.019 | 0.0011 | 20 | 17 | 3 | 0.006 | 0.0003 | 0.001 | 3 | 0.372 | 0.0564 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.019 | 0.0011 | 20 | 17 | 3 | 0.006 | 0.0003 | 0.001 | 3 | 0.373 | 0.0577 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0188 | 0.0011 | 20 | 17 | 3 | 0.007 | 0.0003 | 0.001 | 3 | 0.373 | 0.0573 |
| `528b490` | 2026-10-06 | 3/3 | 0.0188 | 0.0011 | 20 | 17 | 3 | 0.007 | 0.0003 | 0.001 | 3 | 0.374 | 0.0583 |
| `45106e9` | 2026-10-09 | 3/3 | 0.0188 | 0.0011 | 20 | 17 | 3 | 0.007 | 0.0003 | 0.001 | 3 | 0.373 | 0.0575 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0188 | 0.0011 | 20 | 17 | 3 | 0.007 | 0.0003 | 0.001 | 3 | 0.373 | 0.0576 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0188 | 0.0011 | 20 | 17 | 3 | 0.006 | 0.0003 | 0.001 | 3 | 0.373 | 0.0578 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0188 | 0.0011 | 20 | 17 | 3 | 0.006 | 0.0003 | 0.001 | 3 | 0.374 | 0.058 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0188 | 0.0011 | 20 | 17 | 3 | 0.006 | 0.0003 | 0.001 | 3 | 0.373 | 0.0571 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0192 | 0.0011 | 20 | 17 | 3 | 0.007 | 0.0003 | 0.001 | 3 | 0.373 | 0.0578 |
| `2865189` | 2026-10-20 | 5/5 | 0.0215 | 0.0011 | 22 | 19 | 3 | 0.008 | 0.0004 | 0.001 | 4 | 0.379 | 0.0621 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0217 | 0.0011 | 22 | 19 | 3 | 0.008 | 0.0004 | 0.001 | 4 | 0.378 | 0.0615 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0237 | 0.0011 | 24 | 21 | 3 | 0.009 | 0.0004 | 0.001 | 5 | 0.384 | 0.0648 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0236 | 0.0011 | 24 | 21 | 3 | 0.013 | 0.0005 | 0.001 | 5 | 0.384 | 0.0646 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0233 | 0.0011 | 24 | 21 | 3 | 0.007 | 0.0003 | 0.001 | 5 | 0.386 | 0.0662 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0233 | 0.0011 | 24 | 21 | 3 | 0.007 | 0.0003 | 0.001 | 5 | 0.385 | 0.0651 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0233 | 0.0011 | 24 | 21 | 3 | 0.007 | 0.0003 | 0.001 | 5 | 0.385 | 0.065 |
| `b706282` | 2026-11-02 | 5/5 | 0.0241 | 0.0011 | 24 | 21 | 3 | 0.012 | 0.0005 | 0.001 | 5 | 0.385 | 0.0653 |
| `e61af05` | 2026-11-03 | 3/3 | 0.0238 | 0.0011 | 24 | 21 | 3 | 0.01 | 0.0004 | 0.001 | 5 | 0.385 | 0.0657 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0239 | 0.0012 | 24 | 21 | 3 | 0.011 | 0.0005 | 0.001 | 5 | 0.385 | 0.0659 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0239 | 0.0012 | 24 | 21 | 3 | 0.01 | 0.0004 | 0.001 | 5 | 0.386 | 0.0664 |
| `561bba1` | 2026-11-09 | 5/5 | 0.024 | 0.0012 | 24 | 21 | 3 | 0.009 | 0.0004 | 0.001 | 5 | 0.385 | 0.0654 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.034 | 0.0011 | 32 | 29 | 3 | 0.015 | 0.0005 | 0.001 | 10 | 0.397 | 0.0736 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0341 | 0.0012 | 32 | 29 | 3 | 0.017 | 0.0005 | 0.001 | 10 | 0.397 | 0.0744 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0336 | 0.0011 | 32 | 29 | 3 | 0.016 | 0.0005 | 0.001 | 10 | 0.397 | 0.0736 |
| `725d165` | 2026-11-10 | 3/3 | 0.0336 | 0.0011 | 32 | 29 | 3 | 0.016 | 0.0005 | 0.001 | 10 | 0.397 | 0.0739 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0336 | 0.0011 | 32 | 29 | 3 | 0.017 | 0.0005 | 0.001 | 10 | 0.397 | 0.0746 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0335 | 0.0011 | 32 | 29 | 3 | 0.015 | 0.0005 | 0.001 | 10 | 0.397 | 0.0746 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0335 | 0.0011 | 32 | 29 | 3 | 0.015 | 0.0005 | 0.001 | 10 | 0.396 | 0.0737 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0342 | 0.0011 | 33 | 30 | 3 | 0.016 | 0.0005 | 0.001 | 10 | 0.4 | 0.0773 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0344 | 0.0011 | 33 | 30 | 3 | 0.019 | 0.0006 | 0.001 | 10 | 0.399 | 0.0764 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0344 | 0.0011 | 33 | 30 | 3 | 0.017 | 0.0005 | 0.001 | 10 | 0.4 | 0.0765 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0332 | 0.0011 | 33 | 30 | 3 | 0.012 | 0.0004 | 0.001 | 10 | 0.4 | 0.0767 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0332 | 0.0011 | 33 | 30 | 3 | 0.012 | 0.0004 | 0.001 | 10 | 0.4 | 0.0766 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0384 | 0.0011 | 37 | 34 | 3 | 0.02 | 0.0005 | 0.001 | 12 | 0.411 | 0.0818 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0383 | 0.0011 | 37 | 34 | 3 | 0.019 | 0.0005 | 0.001 | 12 | 0.411 | 0.0826 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0377 | 0.0011 | 37 | 34 | 3 | 0.017 | 0.0005 | 0.001 | 12 | 0.41 | 0.0815 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0389 | 0.0012 | 37 | 34 | 3 | 0.022 | 0.0006 | 0.001 | 12 | 0.411 | 0.0818 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0429 | 0.0012 | 43 | 40 | 3 | 0.017 | 0.0004 | 0.001 | 17 | 0.424 | 0.0933 |
| `de79529` | 2026-12-20 | 3/3 | 0.0429 | 0.0012 | 43 | 40 | 3 | 0.017 | 0.0004 | 0.001 | 17 | 0.424 | 0.0933 |

### `test_ac10_004_interpretacion_estricta_de_la_aceptacion`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 5f55e1f (2026-12-20 02:52:41) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC10-004] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC10: Términos y condiciones de uso |
| Descripción del criterio | El sistema debe mostrar, en el formulario de solicitud, los términos y condiciones de uso del servicio. La solicitud solo puede ingresarse si los términos y condiciones han sido aceptados. Cada solicitud guarda cuándo se aceptaron y qué versión de los términos. El texto de los términos no puede quedar vacío (US-04 AC5). |
| Descripción del caso de prueba | Interpretación estricta de la aceptación (garantizar que solo una aceptación explícita habilita el envío y que valores manipulados de la casilla, como vacío, «0» o «false», se tratan como no aceptados) |
| Nota | Cada valor usa su propio cliente, preparado en el Setup, para que la Ejecución mida solo los tres envíos y un valor aceptado por error no cambie el asistente de los otros. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0672 | 0.0561 | 0.0672 | 0.0635 | 0.0672 | Mediana | 0.0672 | 100 |
| Verificación | 0.0058 | 0.0058 | 0.0058 | 0.0058 | 0.0058 | Mediana | 0.0058 | 100 |
| Consultas DB | 51 | 39 | 51 | 47 | 51 | Mediana | 51 | 100 |
| Lectura | 51 | 39 | 51 | 47 | 51 | Mediana | 51 | 100 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.027 | 0.02 | 0.027 | 0.0247 | 0.027 | Mediana | 0.027 | 100 |
| T. DB prom. | 0.0005 | 0.0005 | 0.0005 | 0.0005 | 0.0005 | Mediana | 0.0005 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 12 | 3 | 12 | 9 | ≤2 | Absoluta | 12 | 0 |
| Mem. peak | 0.319 | 0.297 | 0.319 | 0.312 | 0.319 | Mediana | 0.319 | 100 |
| Mem. final | 0.261 | 0.241 | 0.261 | 0.254 | 0.261 | Mediana | 0.261 | 100 |

#### Observaciones QA

| Prioridad | Comentario |
| --- | --- |
| Media | Defecto real en `main` (`d9c19fc`): `acepta_terminos=0` y `acepta_terminos=false` registran la solicitud; solo el valor vacío la rechaza con el mensaje de los términos.<br>Causa: `_manejar_paso_confirmacion` (`solicitudes/views.py`, línea 541) usa `bool(request.POST.get("acepta_terminos"))`, que es verdadero para cualquier texto no vacío.<br>Corrección: aceptar solo el valor que envía la casilla (`"1"`), por ejemplo con un `BooleanField` de formulario o comparando el valor exacto.<br>Impacto: requiere un envío manipulado, porque el navegador solo manda `"1"` o nada. Pero AC10 pide que la solicitud solo se registre con los términos aceptados, y ADR-G-08 pide guardar la evidencia: un registro con `"false"` quedaría como aceptado. |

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
| `dc057b4` | 2026-10-04 | 0/5 | 0.0531 | 0.0029 | 53 | 47 | 6 | 0.011 | 0.0002 | 0.001 | 8 | 0.529 | 0.208 |
| `23d383d` | 2026-10-04 | 0/5 | 0.053 | 0.003 | 53 | 47 | 6 | 0.012 | 0.0002 | 0.001 | 8 | 0.527 | 0.206 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0.0524 | 0.0029 | 53 | 47 | 6 | 0.011 | 0.0002 | 0.001 | 8 | 0.528 | 0.207 |
| `78208b6` | 2026-10-05 | 0/5 | 0.0449 | 0.0021 | 45 | 39 | 6 | 0.008 | 0.0002 | 0.001 | 6 | 0.49 | 0.17 |
| `124ae67` | 2026-10-05 | 0/5 | 0.0475 | 0.0021 | 45 | 39 | 6 | 0.015 | 0.0003 | 0.001 | 6 | 0.492 | 0.171 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.0463 | 0.0021 | 45 | 39 | 6 | 0.01 | 0.0002 | 0.001 | 6 | 0.491 | 0.171 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.0458 | 0.0021 | 45 | 39 | 6 | 0.012 | 0.0003 | 0.001 | 6 | 0.492 | 0.172 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0455 | 0.0021 | 45 | 39 | 6 | 0.009 | 0.0002 | 0.001 | 6 | 0.492 | 0.171 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0475 | 0.0021 | 45 | 39 | 6 | 0.015 | 0.0003 | 0.001 | 6 | 0.491 | 0.171 |
| `09db5d1` | 2026-10-06 | 0/5 | 0.0465 | 0.0022 | 45 | 39 | 6 | 0.011 | 0.0002 | 0.001 | 6 | 0.496 | 0.175 |
| `528b490` | 2026-10-06 | 0/2 | 0.0485 | 0.0023 | 45 | 39 | 6 | 0.02 | 0.0004 | 0.001 | 6 | 0.495 | 0.174 |
| `45106e9` | 2026-10-09 | 0/5 | 0.0459 | 0.0021 | 45 | 39 | 6 | 0.008 | 0.0002 | 0.001 | 6 | 0.495 | 0.174 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0478 | 0.0022 | 45 | 39 | 6 | 0.016 | 0.0004 | 0.001 | 6 | 0.496 | 0.175 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0.0472 | 0.0023 | 45 | 39 | 6 | 0.012 | 0.0003 | 0.001 | 6 | 0.495 | 0.175 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.0465 | 0.0022 | 45 | 39 | 6 | 0.013 | 0.0003 | 0.001 | 6 | 0.496 | 0.175 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.0485 | 0.0021 | 45 | 39 | 6 | 0.016 | 0.0004 | 0.001 | 6 | 0.496 | 0.176 |
| `94b675a` | 2026-10-09 | 0/5 | 0.0472 | 0.0021 | 45 | 39 | 6 | 0.014 | 0.0003 | 0.001 | 6 | 0.496 | 0.176 |
| `2865189` | 2026-10-20 | 0/5 | 0.0545 | 0.0021 | 51 | 45 | 6 | 0.016 | 0.0003 | 0.001 | 9 | 0.508 | 0.186 |
| `0036d3b` | 2026-10-30 | 0/5 | 0.0544 | 0.0021 | 51 | 45 | 6 | 0.017 | 0.0003 | 0.001 | 9 | 0.51 | 0.187 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0596 | 0.0022 | 55 | 49 | 6 | 0.02 | 0.0004 | 0.001 | 11 | 0.517 | 0.192 |
| `da01bef` | 2026-11-02 | 0/5 | 0.0627 | 0.0022 | 56 | 50 | 6 | 0.02 | 0.0004 | 0.001 | 11 | 0.54 | 0.214 |
| `29a9106` | 2026-11-02 | 0/5 | 0.0617 | 0.0022 | 56 | 50 | 6 | 0.02 | 0.0004 | 0.001 | 11 | 0.537 | 0.211 |
| `48375c8` | 2026-11-02 | 0/5 | 0.062 | 0.0021 | 56 | 50 | 6 | 0.023 | 0.0004 | 0.001 | 11 | 0.538 | 0.212 |
| `b906a21` | 2026-11-02 | 0/2 | 0.063 | 0.0022 | 56 | 50 | 6 | 0.024 | 0.0004 | 0.001 | 11 | 0.537 | 0.212 |
| `b706282` | 2026-11-02 | 0/5 | 0.0629 | 0.0021 | 56 | 50 | 6 | 0.025 | 0.0004 | 0.001 | 11 | 0.538 | 0.212 |
| `e61af05` | 2026-11-03 | 0/5 | 0.0629 | 0.0023 | 56 | 50 | 6 | 0.024 | 0.0004 | 0.001 | 11 | 0.544 | 0.219 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0.0623 | 0.0023 | 56 | 50 | 6 | 0.02 | 0.0004 | 0.001 | 11 | 0.544 | 0.219 |
| `be6edc7` | 2026-11-09 | 0/5 | 0.0633 | 0.0023 | 56 | 50 | 6 | 0.024 | 0.0004 | 0.001 | 11 | 0.544 | 0.219 |
| `561bba1` | 2026-11-09 | 0/5 | 0.0642 | 0.0023 | 56 | 50 | 6 | 0.025 | 0.0004 | 0.001 | 11 | 0.546 | 0.22 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0.0869 | 0.0023 | 76 | 70 | 6 | 0.037 | 0.0005 | 0.001 | 21 | 0.571 | 0.239 |
| `72ac1e6` | 2026-11-10 | 0/5 | 0.0869 | 0.0023 | 76 | 70 | 6 | 0.037 | 0.0005 | 0.001 | 21 | 0.573 | 0.241 |
| `0190b2b` | 2026-11-10 | 0/5 | 0.0853 | 0.0024 | 76 | 70 | 6 | 0.032 | 0.0004 | 0.001 | 21 | 0.573 | 0.241 |
| `725d165` | 2026-11-10 | 0/2 | 0.0891 | 0.0023 | 76 | 70 | 6 | 0.033 | 0.0004 | 0.001 | 21 | 0.572 | 0.24 |
| `9d2b77c` | 2026-11-10 | 0/5 | 0.0854 | 0.0023 | 76 | 70 | 6 | 0.036 | 0.0005 | 0.001 | 21 | 0.573 | 0.241 |
| `fe9d8f1` | 2026-11-23 | 0/5 | 0.0846 | 0.0023 | 76 | 70 | 6 | 0.034 | 0.0004 | 0.001 | 21 | 0.572 | 0.239 |
| `50acfac` | 2026-11-23 | 0/2 | 0.086 | 0.0023 | 76 | 70 | 6 | 0.041 | 0.0005 | 0.001 | 21 | 0.574 | 0.242 |
| `63c714a` | 2026-12-10 | 0/5 | 0.087 | 0.0024 | 78 | 72 | 6 | 0.041 | 0.0005 | 0.001 | 21 | 0.574 | 0.241 |
| `e6f50ac` | 2026-12-10 | 0/5 | 0.0871 | 0.0023 | 78 | 72 | 6 | 0.035 | 0.0004 | 0.001 | 21 | 0.576 | 0.243 |
| `287be7d` | 2026-12-10 | 0/5 | 0.0868 | 0.0023 | 78 | 72 | 6 | 0.035 | 0.0004 | 0.001 | 21 | 0.575 | 0.242 |
| `69c938b` | 2026-12-15 | 0/5 | 0.0867 | 0.0023 | 78 | 72 | 6 | 0.036 | 0.0005 | 0.001 | 21 | 0.575 | 0.243 |
| `eed76db` | 2026-12-15 | 0/2 | 0.0877 | 0.0024 | 78 | 72 | 6 | 0.042 | 0.0005 | 0.001 | 21 | 0.576 | 0.243 |
| `7770bef` | 2026-12-15 | 0/5 | 0.0965 | 0.0024 | 87 | 81 | 6 | 0.043 | 0.0005 | 0.001 | 25 | 0.599 | 0.251 |
| `d9c19fc` | 2026-12-15 | 0/5 | 0.0952 | 0.0023 | 87 | 81 | 6 | 0.043 | 0.0005 | 0.001 | 25 | 0.597 | 0.249 |
| `0ee34aa` | 2026-12-20 | 0/5 | 0.0952 | 0.0023 | 87 | 81 | 6 | 0.039 | 0.0004 | 0.001 | 25 | 0.598 | 0.25 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0561 | 0.0058 | 39 | 39 | 0 | 0.02 | 0.0005 | 0.001 | 3 | 0.297 | 0.241 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0672 | 0.0058 | 51 | 51 | 0 | 0.027 | 0.0005 | 0.001 | 12 | 0.319 | 0.261 |
| `de79529` | 2026-12-20 | 3/3 | 0.0672 | 0.0058 | 51 | 51 | 0 | 0.027 | 0.0005 | 0.001 | 12 | 0.319 | 0.261 |

### `test_ac10_005_terminos_actualizados_por_administracion`

| Campo | Valor |
| --- | --- |
| Salud | 70/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | dc057b4 (2026-10-04 18:47:15) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC10-005] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC10: Términos y condiciones de uso |
| Descripción del criterio | El sistema debe mostrar, en el formulario de solicitud, los términos y condiciones de uso del servicio. La solicitud solo puede ingresarse si los términos y condiciones han sido aceptados. Cada solicitud guarda cuándo se aceptaron y qué versión de los términos. El texto de los términos no puede quedar vacío (US-04 AC5). |
| Descripción del caso de prueba | Términos actualizados por administración (comprobar que un cambio en el texto de los términos se refleja de inmediato en el formulario sin intervenir el código) |
| Nota | El cambio de los términos se guarda directo en `Parametros`, no por la pantalla de US-04 AC5, y va en el Setup para que la Ejecución mida solo el paso 3.<br><br>Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De los avisos de US-03 (`da01bef`) y de los bloques por área de US-05 (`7770bef`) vienen `consultas_db` +2, `consultas_lectura` +2, que no son de US-02. Las etiquetas `consultas_db:sum_30`, `consultas_lectura:sum_30` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.<br><br>Costo explicado: `consultas_lectura` +4 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0285 | 0.0118 | 0.0181 | 0.0182 | 0.0181 | Mediana | 0.0285 | 98 |
| Verificación | 0.0001 | 0 | 0.0001 | 9.8e-5 | 0.0001 | Mediana | 0.0001 | 100 |
| Consultas DB | 17 | 5 | 8 | 8.81 | 8 | Mediana | 17 | 0 |
| Lectura | 17 | 5 | 8 | 8.81 | 8 | Mediana | 17 | 0 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.009 | 0.002 | 0.004 | 0.00517 | 0.004 | Mediana | 0.009 | 100 |
| T. DB prom. | 0.0005 | 0.0003 | 0.0006 | 0.000583 | 0.0006 | Mediana | 0.0008 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 4 | 0 | 1 | 0.766 | ≤2 | Absoluta | 4 | 75 |
| Mem. peak | 0.241 | 0.208 | 0.214 | 0.217 | 0.214 | Mediana | 0.241 | 64 |
| Mem. final | 0.161 | 0.105 | 0.132 | 0.129 | 0.132 | Mediana | 0.161 | 36 |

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
| `dc057b4` | 2026-10-04 | 5/5 | 0.0134 | 0.0001 | 7 | 7 | 0 | 0.003 | 0.0004 | 0.001 | 0 | 0.214 | 0.112 |
| `23d383d` | 2026-10-04 | 5/5 | 0.0131 | 0.0001 | 7 | 7 | 0 | 0.002 | 0.0003 | 0.001 | 0 | 0.213 | 0.111 |
| `b7b9a84` | 2026-10-04 | 5/5 | 0.0133 | 0.0001 | 7 | 7 | 0 | 0.002 | 0.0003 | 0.001 | 0 | 0.213 | 0.111 |
| `78208b6` | 2026-10-05 | 5/5 | 0.0122 | 0.0001 | 5 | 5 | 0 | 0.003 | 0.0006 | 0.001 | 0 | 0.208 | 0.105 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0121 | 0.0001 | 5 | 5 | 0 | 0.003 | 0.0006 | 0.001 | 0 | 0.209 | 0.106 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0121 | 0 | 5 | 5 | 0 | 0.003 | 0.0006 | 0.001 | 0 | 0.208 | 0.106 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0118 | 0.0001 | 5 | 5 | 0 | 0.003 | 0.0006 | 0.001 | 0 | 0.208 | 0.106 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0118 | 0.0001 | 5 | 5 | 0 | 0.003 | 0.0006 | 0.001 | 0 | 0.209 | 0.106 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0118 | 0.0001 | 5 | 5 | 0 | 0.003 | 0.0006 | 0.001 | 0 | 0.208 | 0.106 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0122 | 0.0001 | 5 | 5 | 0 | 0.003 | 0.0006 | 0.001 | 0 | 0.209 | 0.109 |
| `528b490` | 2026-10-06 | 3/3 | 0.0122 | 0.0001 | 5 | 5 | 0 | 0.003 | 0.0006 | 0.001 | 0 | 0.208 | 0.108 |
| `45106e9` | 2026-10-09 | 3/3 | 0.0122 | 0.0001 | 5 | 5 | 0 | 0.003 | 0.0006 | 0.001 | 0 | 0.209 | 0.109 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0122 | 0.0001 | 5 | 5 | 0 | 0.003 | 0.0006 | 0.001 | 0 | 0.209 | 0.109 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0122 | 0.0001 | 5 | 5 | 0 | 0.003 | 0.0006 | 0.001 | 0 | 0.209 | 0.109 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0119 | 0.0001 | 5 | 5 | 0 | 0.003 | 0.0006 | 0.001 | 0 | 0.208 | 0.108 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0119 | 0.0001 | 5 | 5 | 0 | 0.003 | 0.0006 | 0.001 | 0 | 0.208 | 0.108 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0122 | 0.0001 | 5 | 5 | 0 | 0.003 | 0.0006 | 0.001 | 0 | 0.208 | 0.109 |
| `2865189` | 2026-10-20 | 5/5 | 0.0153 | 0.0001 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 1 | 0.214 | 0.112 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0153 | 0.0001 | 7 | 7 | 0 | 0.003 | 0.0004 | 0.001 | 1 | 0.214 | 0.113 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0151 | 0.0001 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 1 | 0.213 | 0.112 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0178 | 0.0001 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 1 | 0.213 | 0.132 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0181 | 0.0001 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 1 | 0.213 | 0.132 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0181 | 0.0001 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 1 | 0.214 | 0.132 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0181 | 0.0001 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 1 | 0.214 | 0.131 |
| `b706282` | 2026-11-02 | 5/5 | 0.0182 | 0.0001 | 8 | 8 | 0 | 0.005 | 0.0006 | 0.001 | 1 | 0.214 | 0.132 |
| `e61af05` | 2026-11-03 | 5/5 | 0.018 | 0.0001 | 8 | 8 | 0 | 0.003 | 0.0004 | 0.001 | 1 | 0.213 | 0.137 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0184 | 0.0001 | 8 | 8 | 0 | 0.005 | 0.0006 | 0.001 | 1 | 0.214 | 0.137 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0186 | 0.0001 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 1 | 0.213 | 0.139 |
| `561bba1` | 2026-11-09 | 5/5 | 0.019 | 0.0001 | 8 | 8 | 0 | 0.005 | 0.0006 | 0.001 | 1 | 0.214 | 0.139 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0233 | 0.0001 | 12 | 12 | 0 | 0.008 | 0.0007 | 0.001 | 1 | 0.225 | 0.143 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0236 | 0.0001 | 12 | 12 | 0 | 0.009 | 0.0008 | 0.001 | 1 | 0.225 | 0.144 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0235 | 0.0001 | 12 | 12 | 0 | 0.007 | 0.0006 | 0.001 | 1 | 0.224 | 0.146 |
| `725d165` | 2026-11-10 | 3/3 | 0.0235 | 0.0001 | 12 | 12 | 0 | 0.007 | 0.0006 | 0.001 | 1 | 0.224 | 0.146 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0235 | 0.0001 | 12 | 12 | 0 | 0.008 | 0.0007 | 0.001 | 1 | 0.224 | 0.146 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0232 | 0.0001 | 12 | 12 | 0 | 0.008 | 0.0007 | 0.001 | 1 | 0.224 | 0.147 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0232 | 0.0001 | 12 | 12 | 0 | 0.008 | 0.0007 | 0.001 | 1 | 0.224 | 0.146 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0236 | 0.0001 | 12 | 12 | 0 | 0.006 | 0.0005 | 0.001 | 1 | 0.224 | 0.146 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0235 | 0.0001 | 12 | 12 | 0 | 0.008 | 0.0007 | 0.001 | 1 | 0.224 | 0.146 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0235 | 0.0001 | 12 | 12 | 0 | 0.008 | 0.0007 | 0.001 | 1 | 0.223 | 0.146 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0237 | 0.0001 | 12 | 12 | 0 | 0.008 | 0.0007 | 0.001 | 1 | 0.225 | 0.146 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0237 | 0.0001 | 12 | 12 | 0 | 0.008 | 0.0007 | 0.001 | 1 | 0.224 | 0.146 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0244 | 0.0001 | 13 | 13 | 0 | 0.008 | 0.0006 | 0.001 | 1 | 0.228 | 0.149 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0246 | 0.0001 | 13 | 13 | 0 | 0.009 | 0.0007 | 0.001 | 1 | 0.229 | 0.15 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0249 | 0.0001 | 13 | 13 | 0 | 0.009 | 0.0007 | 0.001 | 1 | 0.229 | 0.15 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0247 | 0.0001 | 13 | 13 | 0 | 0.008 | 0.0006 | 0.001 | 1 | 0.228 | 0.15 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0285 | 0.0001 | 17 | 17 | 0 | 0.009 | 0.0005 | 0.001 | 4 | 0.241 | 0.161 |
| `de79529` | 2026-12-20 | 3/3 | 0.0285 | 0.0001 | 17 | 17 | 0 | 0.009 | 0.0005 | 0.001 | 4 | 0.241 | 0.161 |

### `test_ac10_007_evidencia_de_la_aceptacion`

| Campo | Valor |
| --- | --- |
| Salud | 0/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | - |
| Repeticiones PASSED (última ejecución) | 0/2 |
| Caso de prueba | [AC10-007] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC10: Términos y condiciones de uso |
| Descripción del criterio | El sistema debe mostrar, en el formulario de solicitud, los términos y condiciones de uso del servicio. La solicitud solo puede ingresarse si los términos y condiciones han sido aceptados. Cada solicitud guarda cuándo se aceptaron y qué versión de los términos. El texto de los términos no puede quedar vacío (US-04 AC5). |
| Descripción del caso de prueba | Evidencia de la aceptación de los términos (asegurar que la solicitud registrada guarda cuándo aceptó el solicitante los términos y cuál versión aceptó) |
| Nota | Pendiente de implementación: la solicitud no guarda la evidencia de la aceptación de los términos (ADR-G-08). Que un valor manipulado como `"false"` no cuente como aceptación lo prueba AC10-004. |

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
| Mem. peak | 0.00241 | - | - | - | - | - | - | 0 |
| Mem. final | 0.00117 | - | - | - | - | - | - | 0 |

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
| `dc057b4` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00117 |
| `23d383d` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00117 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00117 |
| `78208b6` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00117 |
| `124ae67` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00117 |
| `73fdaab` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00117 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00117 |
| `c199a04` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00117 |
| `9e699cd` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00117 |
| `09db5d1` | 2026-10-06 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00117 |
| `528b490` | 2026-10-06 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00117 |
| `45106e9` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00117 |
| `27d62e3` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00117 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00117 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00117 |
| `5980ffd` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00117 |
| `94b675a` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00117 |
| `2865189` | 2026-10-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00117 |
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00117 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00117 |
| `da01bef` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00117 |
| `29a9106` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00117 |
| `48375c8` | 2026-11-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00117 |
| `b906a21` | 2026-11-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00117 |
| `b706282` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00117 |
| `e61af05` | 2026-11-03 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00117 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00117 |
| `be6edc7` | 2026-11-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00117 |
| `561bba1` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00117 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00117 |
| `72ac1e6` | 2026-11-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00117 |
| `0190b2b` | 2026-11-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00117 |
| `725d165` | 2026-11-10 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00117 |
| `9d2b77c` | 2026-11-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00117 |
| `fe9d8f1` | 2026-11-23 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00117 |
| `50acfac` | 2026-11-23 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00117 |
| `63c714a` | 2026-12-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00117 |
| `e6f50ac` | 2026-12-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00117 |
| `287be7d` | 2026-12-10 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00117 |
| `69c938b` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00117 |
| `eed76db` | 2026-12-15 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00117 |
| `7770bef` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00117 |
| `d9c19fc` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00117 |
| `0ee34aa` | 2026-12-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00117 |
| `5f55e1f` | 2026-12-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00117 |
| `758fc2d` | 2026-12-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00117 |
| `de79529` | 2026-12-20 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00117 |

### `test_ac3_001_presencia_y_semantica_de_los_campos`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 5f55e1f (2026-12-20 02:52:41) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC3-001] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC3: Contenido de la solicitud de reserva |
| Descripción del criterio | La solicitud de reserva debe considerar: bloques solicitados, motivo, requerimientos, área académica, cantidad de personas y prioridad de la solicitud. El motivo es obligatorio, de hasta 300 caracteres; los requerimientos son opcionales, de hasta 500. La prioridad de la solicitud es la de su área académica (US-05): el solicitante no la elige. |
| Descripción del caso de prueba | Presencia, semántica y accesibilidad de los campos exigidos (garantizar que el asistente presenta los bloques elegidos, el motivo, los requerimientos, el área académica y la cantidad de personas, correctamente etiquetados y accesibles) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0343 | 0.0338 | 0.0343 | 0.0341 | 0.0343 | Mediana | 0.0343 | 100 |
| Verificación | 0.0016 | 0.0016 | 0.0016 | 0.0016 | 0.0016 | Mediana | 0.0016 | 100 |
| Consultas DB | 14 | 12 | 14 | 13.3 | 14 | Mediana | 14 | 100 |
| Lectura | 14 | 12 | 14 | 13.3 | 14 | Mediana | 14 | 100 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.008 | 0.008 | 0.008 | 0.008 | 0.008 | Mediana | 0.008 | 100 |
| T. DB prom. | 0.0006 | 0.0006 | 0.0006 | 0.000633 | 0.0006 | Mediana | 0.0007 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 2 | 1 | 2 | 1.67 | ≤2 | Absoluta | 2 | 100 |
| Mem. peak | 0.469 | 0.464 | 0.469 | 0.467 | 0.469 | Mediana | 0.469 | 100 |
| Mem. final | 0.436 | 0.431 | 0.436 | 0.434 | 0.436 | Mediana | 0.436 | 100 |

#### Observaciones QA

| Prioridad | Comentario |
| --- | --- |
| Alta | Defecto real desde `f6ba198` hasta hoy: el paso 2 no ofrece el campo de requerimientos. Su HTML solo tiene los controles `motivo`, `personas`, `paso`, `next` y `csrfmiddlewaretoken`.<br>Causa: `SolicitudForm` define `observaciones` ("Observaciones y requerimientos técnicos", opcional, hasta 500 caracteres), pero `solicitar.html` solo dibuja `form.motivo` y `form.personas`.<br>Corrección: dibujar `form.observaciones` en el paso 2 con su etiqueta y sus errores, igual que el motivo, y mostrarlo en la ficha del resumen del paso 3.<br>Impacto: el solicitante no puede escribir los requerimientos que exige AC3, aunque el validador sí los ve (`_validacion.html`, `resolucion.html`). La misma corrección resuelve AC3-006 y AC3-010. |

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
| `dc057b4` | 2026-10-04 | 0/5 | 0.0245 | 0.0008 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 0 | 0.398 | 0.371 |
| `23d383d` | 2026-10-04 | 0/5 | 0.0248 | 0.0008 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 0 | 0.399 | 0.372 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0.025 | 0.0008 | 6 | 6 | 0 | 0.002 | 0.0003 | 0.001 | 0 | 0.399 | 0.372 |
| `78208b6` | 2026-10-05 | 0/5 | 0.0233 | 0.0008 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.386 | 0.361 |
| `124ae67` | 2026-10-05 | 0/5 | 0.0234 | 0.0008 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.387 | 0.361 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.0231 | 0.0008 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.386 | 0.361 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.023 | 0.0008 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.387 | 0.361 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0241 | 0.0008 | 4 | 4 | 0 | 0.004 | 0.001 | 0.001 | 0 | 0.385 | 0.359 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.023 | 0.0008 | 4 | 4 | 0 | 0.004 | 0.001 | 0.001 | 0 | 0.386 | 0.361 |
| `09db5d1` | 2026-10-06 | 0/5 | 0.0233 | 0.0008 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.391 | 0.366 |
| `528b490` | 2026-10-06 | 0/2 | 0.0243 | 0.0008 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.391 | 0.366 |
| `45106e9` | 2026-10-09 | 0/5 | 0.0235 | 0.0008 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.391 | 0.366 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0235 | 0.0008 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.391 | 0.366 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0.0235 | 0.0008 | 4 | 4 | 0 | 0.004 | 0.001 | 0.001 | 0 | 0.391 | 0.366 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.0232 | 0.0008 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.391 | 0.366 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.0234 | 0.0008 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.391 | 0.366 |
| `94b675a` | 2026-10-09 | 0/5 | 0.0233 | 0.0008 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.391 | 0.366 |
| `2865189` | 2026-10-20 | 0/5 | 0.0267 | 0.0008 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 1 | 0.399 | 0.373 |
| `0036d3b` | 2026-10-30 | 0/5 | 0.0267 | 0.0008 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 1 | 0.399 | 0.373 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0265 | 0.0008 | 6 | 6 | 0 | 0.003 | 0.0005 | 0.001 | 1 | 0.399 | 0.373 |
| `da01bef` | 2026-11-02 | 0/5 | 0.0288 | 0.0008 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 1 | 0.422 | 0.394 |
| `29a9106` | 2026-11-02 | 0/5 | 0.0289 | 0.0008 | 7 | 7 | 0 | 0.005 | 0.0007 | 0.001 | 1 | 0.422 | 0.395 |
| `48375c8` | 2026-11-02 | 0/5 | 0.0286 | 0.0008 | 7 | 7 | 0 | 0.005 | 0.0007 | 0.001 | 1 | 0.42 | 0.392 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0292 | 0.0008 | 7 | 7 | 0 | 0.005 | 0.0007 | 0.001 | 1 | 0.421 | 0.393 |
| `b706282` | 2026-11-02 | 0/5 | 0.029 | 0.0008 | 7 | 7 | 0 | 0.005 | 0.0007 | 0.001 | 1 | 0.422 | 0.394 |
| `e61af05` | 2026-11-03 | 0/5 | 0.0291 | 0.0008 | 7 | 7 | 0 | 0.005 | 0.0007 | 0.001 | 1 | 0.433 | 0.405 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0.0292 | 0.0008 | 7 | 7 | 0 | 0.005 | 0.0007 | 0.001 | 1 | 0.433 | 0.405 |
| `be6edc7` | 2026-11-09 | 0/5 | 0.0296 | 0.0008 | 7 | 7 | 0 | 0.005 | 0.0007 | 0.001 | 1 | 0.434 | 0.406 |
| `561bba1` | 2026-11-09 | 0/5 | 0.0293 | 0.0008 | 7 | 7 | 0 | 0.005 | 0.0007 | 0.001 | 1 | 0.434 | 0.406 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0.0343 | 0.0012 | 11 | 11 | 0 | 0.008 | 0.0007 | 0.001 | 1 | 0.449 | 0.42 |
| `72ac1e6` | 2026-11-10 | 0/5 | 0.0344 | 0.0012 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.001 | 1 | 0.449 | 0.42 |
| `0190b2b` | 2026-11-10 | 0/5 | 0.0342 | 0.0012 | 11 | 11 | 0 | 0.008 | 0.0007 | 0.001 | 1 | 0.452 | 0.423 |
| `725d165` | 2026-11-10 | 0/2 | 0.035 | 0.0013 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.001 | 1 | 0.452 | 0.423 |
| `9d2b77c` | 2026-11-10 | 0/5 | 0.0321 | 0.0013 | 11 | 11 | 0 | 0.008 | 0.0007 | 0.001 | 1 | 0.452 | 0.422 |
| `fe9d8f1` | 2026-11-23 | 0/5 | 0.0322 | 0.0012 | 11 | 11 | 0 | 0.008 | 0.0007 | 0.001 | 1 | 0.45 | 0.421 |
| `50acfac` | 2026-11-23 | 0/2 | 0.0326 | 0.0013 | 11 | 11 | 0 | 0.01 | 0.0009 | 0.001 | 1 | 0.449 | 0.42 |
| `63c714a` | 2026-12-10 | 0/5 | 0.0325 | 0.0013 | 11 | 11 | 0 | 0.008 | 0.0007 | 0.001 | 1 | 0.451 | 0.422 |
| `e6f50ac` | 2026-12-10 | 0/5 | 0.0322 | 0.0013 | 11 | 11 | 0 | 0.007 | 0.0006 | 0.001 | 1 | 0.452 | 0.422 |
| `287be7d` | 2026-12-10 | 0/5 | 0.0322 | 0.0013 | 11 | 11 | 0 | 0.007 | 0.0006 | 0.001 | 1 | 0.451 | 0.422 |
| `69c938b` | 2026-12-15 | 0/5 | 0.032 | 0.0012 | 11 | 11 | 0 | 0.008 | 0.0007 | 0.001 | 1 | 0.451 | 0.421 |
| `eed76db` | 2026-12-15 | 0/2 | 0.0324 | 0.0012 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.001 | 1 | 0.452 | 0.423 |
| `7770bef` | 2026-12-15 | 0/5 | 0.0329 | 0.0012 | 12 | 12 | 0 | 0.008 | 0.0007 | 0.001 | 1 | 0.458 | 0.427 |
| `d9c19fc` | 2026-12-15 | 0/5 | 0.0333 | 0.0013 | 12 | 12 | 0 | 0.009 | 0.0008 | 0.001 | 1 | 0.458 | 0.426 |
| `0ee34aa` | 2026-12-20 | 0/5 | 0.0333 | 0.0012 | 12 | 12 | 0 | 0.01 | 0.0008 | 0.001 | 1 | 0.457 | 0.425 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0338 | 0.0016 | 12 | 12 | 0 | 0.008 | 0.0007 | 0.001 | 1 | 0.464 | 0.431 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0343 | 0.0016 | 14 | 14 | 0 | 0.008 | 0.0006 | 0.001 | 2 | 0.469 | 0.436 |
| `de79529` | 2026-12-20 | 3/3 | 0.0343 | 0.0016 | 14 | 14 | 0 | 0.008 | 0.0006 | 0.001 | 2 | 0.469 | 0.436 |

### `test_ac3_002_registro_integro_de_solicitud_completa`

| Campo | Valor |
| --- | --- |
| Salud | 64/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 78208b6 (2026-10-05 10:33:21) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC3-002] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC3: Contenido de la solicitud de reserva |
| Descripción del criterio | La solicitud de reserva debe considerar: bloques solicitados, motivo, requerimientos, área académica, cantidad de personas y prioridad de la solicitud. El motivo es obligatorio, de hasta 300 caracteres; los requerimientos son opcionales, de hasta 500. La prioridad de la solicitud es la de su área académica (US-05): el solicitante no la elige. |
| Descripción del caso de prueba | Registro íntegro de una solicitud completa (confirmar el flujo principal en que todos los datos ingresados quedan guardados fielmente en la solicitud registrada) |
| Nota | Los requerimientos llegan con un envío directo del paso 2: hoy el formulario no dibuja ese campo (AC3-001 lo detecta), así que este caso prueba el registro del dato, no que el solicitante pueda escribirlo.<br><br>Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De los bloques por área de US-05 (`7770bef`) vienen `consultas_db` +6, `consultas_lectura` +6, `memoria_peak_mb` +15 KB, que no son de US-02. Las etiquetas `consultas_db:sum_40`, `consultas_lectura:sum_40`, `memoria_peak_mb:sum_50` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.<br><br>Costo explicado: `consultas_lectura` +10 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011) y +1 en `63c714a` (el bloqueo de la cuenta al enviar, que impide que una sanción y un envío se crucen). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.058 | 0.0249 | 0.0347 | 0.0376 | 0.0347 | Mediana | 0.058 | 61 |
| Verificación | 0.0039 | 0.0039 | 0.004 | 0.00401 | 0.004 | Mediana | 0.0042 | 100 |
| Consultas DB | 58 | 29 | 35 | 38.3 | 35 | Mediana | 58 | 0 |
| Lectura | 53 | 24 | 30 | 33.3 | 30 | Mediana | 53 | 0 |
| Escritura | 5 | 5 | 5 | 5 | 5 | Mediana | 5 | 100 |
| T. DB total | 0.028 | 0.004 | 0.0125 | 0.0151 | 0.0125 | Mediana | 0.031 | 100 |
| T. DB prom. | 0.0005 | 0.0001 | 0.0004 | 0.000359 | 0.0004 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 25 | 6 | 10 | 12.1 | ≤2 | Absoluta | 25 | 0 |
| Mem. peak | 0.45 | 0.39 | 0.405 | 0.409 | 0.405 | Mediana | 0.45 | 63 |
| Mem. final | 0.111 | 0.0726 | 0.0817 | 0.0849 | 0.0817 | Mediana | 0.111 | 13 |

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
| `dc057b4` | 2026-10-04 | 0/5 | 0.0345 | 0.0017 | 34 | 29 | 5 | 0.01 | 0.0003 | 0.001 | 9 | 0.457 | 0.143 |
| `23d383d` | 2026-10-04 | 0/5 | 0.0354 | 0.0018 | 34 | 29 | 5 | 0.013 | 0.0004 | 0.001 | 9 | 0.455 | 0.14 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0.0342 | 0.0017 | 34 | 29 | 5 | 0.007 | 0.0002 | 0.001 | 9 | 0.454 | 0.139 |
| `78208b6` | 2026-10-05 | 5/5 | 0.0249 | 0.004 | 29 | 24 | 5 | 0.004 | 0.0001 | 0.001 | 6 | 0.39 | 0.073 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0272 | 0.0041 | 29 | 24 | 5 | 0.009 | 0.0003 | 0.001 | 6 | 0.391 | 0.0729 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0266 | 0.0039 | 29 | 24 | 5 | 0.009 | 0.0003 | 0.001 | 6 | 0.392 | 0.0735 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0268 | 0.004 | 29 | 24 | 5 | 0.007 | 0.0002 | 0.001 | 6 | 0.391 | 0.0727 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0268 | 0.004 | 29 | 24 | 5 | 0.007 | 0.0002 | 0.001 | 6 | 0.391 | 0.0726 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0268 | 0.004 | 29 | 24 | 5 | 0.007 | 0.0002 | 0.001 | 6 | 0.391 | 0.0734 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0263 | 0.0039 | 29 | 24 | 5 | 0.007 | 0.0002 | 0.001 | 6 | 0.391 | 0.0731 |
| `528b490` | 2026-10-06 | 3/3 | 0.0263 | 0.0039 | 29 | 24 | 5 | 0.007 | 0.0002 | 0.001 | 6 | 0.393 | 0.0743 |
| `45106e9` | 2026-10-09 | 3/3 | 0.0263 | 0.0039 | 29 | 24 | 5 | 0.007 | 0.0002 | 0.001 | 6 | 0.392 | 0.0737 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0263 | 0.0039 | 29 | 24 | 5 | 0.007 | 0.0002 | 0.001 | 6 | 0.392 | 0.0734 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0263 | 0.0039 | 29 | 24 | 5 | 0.007 | 0.0002 | 0.001 | 6 | 0.392 | 0.0729 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0263 | 0.0039 | 29 | 24 | 5 | 0.007 | 0.0002 | 0.001 | 6 | 0.392 | 0.0732 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0263 | 0.0039 | 29 | 24 | 5 | 0.007 | 0.0002 | 0.001 | 6 | 0.392 | 0.0731 |
| `94b675a` | 2026-10-09 | 5/5 | 0.027 | 0.004 | 29 | 24 | 5 | 0.011 | 0.0004 | 0.001 | 6 | 0.392 | 0.0733 |
| `2865189` | 2026-10-20 | 5/5 | 0.0288 | 0.004 | 31 | 26 | 5 | 0.011 | 0.0004 | 0.001 | 7 | 0.394 | 0.0754 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.029 | 0.004 | 31 | 26 | 5 | 0.01 | 0.0003 | 0.001 | 7 | 0.395 | 0.0758 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0341 | 0.004 | 35 | 30 | 5 | 0.016 | 0.0005 | 0.001 | 10 | 0.404 | 0.0808 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0347 | 0.0041 | 35 | 30 | 5 | 0.013 | 0.0004 | 0.001 | 10 | 0.403 | 0.0804 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0341 | 0.0042 | 35 | 30 | 5 | 0.012 | 0.0003 | 0.001 | 10 | 0.405 | 0.0816 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0341 | 0.004 | 35 | 30 | 5 | 0.012 | 0.0003 | 0.001 | 10 | 0.405 | 0.0817 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0341 | 0.004 | 35 | 30 | 5 | 0.012 | 0.0003 | 0.001 | 10 | 0.405 | 0.0816 |
| `b706282` | 2026-11-02 | 5/5 | 0.0351 | 0.004 | 35 | 30 | 5 | 0.016 | 0.0005 | 0.001 | 10 | 0.405 | 0.0823 |
| `e61af05` | 2026-11-03 | 3/3 | 0.0346 | 0.004 | 35 | 30 | 5 | 0.016 | 0.0005 | 0.001 | 10 | 0.405 | 0.0821 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0348 | 0.004 | 35 | 30 | 5 | 0.012 | 0.0003 | 0.001 | 10 | 0.405 | 0.0817 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0348 | 0.004 | 35 | 30 | 5 | 0.012 | 0.0003 | 0.001 | 10 | 0.403 | 0.0804 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0331 | 0.0041 | 35 | 30 | 5 | 0.008 | 0.0002 | 0.001 | 10 | 0.404 | 0.0807 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.046 | 0.0039 | 45 | 40 | 5 | 0.022 | 0.0005 | 0.001 | 17 | 0.418 | 0.0912 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0462 | 0.0042 | 45 | 40 | 5 | 0.023 | 0.0005 | 0.001 | 17 | 0.417 | 0.0905 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0452 | 0.004 | 45 | 40 | 5 | 0.016 | 0.0004 | 0.001 | 17 | 0.419 | 0.093 |
| `725d165` | 2026-11-10 | 3/3 | 0.0452 | 0.0039 | 45 | 40 | 5 | 0.016 | 0.0004 | 0.001 | 17 | 0.417 | 0.0911 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0458 | 0.0042 | 45 | 40 | 5 | 0.02 | 0.0004 | 0.001 | 17 | 0.418 | 0.0919 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0459 | 0.0041 | 45 | 40 | 5 | 0.02 | 0.0004 | 0.001 | 17 | 0.419 | 0.0926 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0459 | 0.004 | 45 | 40 | 5 | 0.02 | 0.0004 | 0.001 | 17 | 0.418 | 0.0915 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0474 | 0.0041 | 46 | 41 | 5 | 0.025 | 0.0005 | 0.001 | 17 | 0.423 | 0.0966 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0474 | 0.0042 | 46 | 41 | 5 | 0.024 | 0.0005 | 0.001 | 17 | 0.421 | 0.0947 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0463 | 0.0042 | 46 | 41 | 5 | 0.023 | 0.0005 | 0.001 | 17 | 0.422 | 0.0961 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0476 | 0.004 | 46 | 41 | 5 | 0.021 | 0.0005 | 0.001 | 17 | 0.422 | 0.0951 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0476 | 0.004 | 46 | 41 | 5 | 0.021 | 0.0005 | 0.001 | 17 | 0.423 | 0.0962 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0512 | 0.004 | 52 | 47 | 5 | 0.021 | 0.0004 | 0.001 | 20 | 0.439 | 0.102 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0518 | 0.004 | 52 | 47 | 5 | 0.023 | 0.0004 | 0.001 | 20 | 0.438 | 0.101 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.053 | 0.004 | 52 | 47 | 5 | 0.027 | 0.0005 | 0.001 | 20 | 0.439 | 0.101 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0528 | 0.0039 | 52 | 47 | 5 | 0.031 | 0.0006 | 0.001 | 20 | 0.438 | 0.1 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.058 | 0.0041 | 58 | 53 | 5 | 0.029 | 0.0005 | 0.001 | 25 | 0.45 | 0.111 |
| `de79529` | 2026-12-20 | 3/3 | 0.058 | 0.0039 | 58 | 53 | 5 | 0.028 | 0.0005 | 0.001 | 25 | 0.45 | 0.111 |

### `test_ac3_003_varios_bloques_en_una_misma_fecha`

| Campo | Valor |
| --- | --- |
| Salud | 56/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 78208b6 (2026-10-05 10:33:21) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC3-003] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC3: Contenido de la solicitud de reserva |
| Descripción del criterio | La solicitud de reserva debe considerar: bloques solicitados, motivo, requerimientos, área académica, cantidad de personas y prioridad de la solicitud. El motivo es obligatorio, de hasta 300 caracteres; los requerimientos son opcionales, de hasta 500. La prioridad de la solicitud es la de su área académica (US-05): el solicitante no la elige. |
| Descripción del caso de prueba | Solicitud de varios bloques en una misma fecha (verificar que una sola solicitud agrupa todos los bloques elegidos del día, sin duplicados ni bloques de otras fechas) |
| Nota | Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De los bloques por área de US-05 (`7770bef`) vienen `consultas_db` +10, `consultas_lectura` +10, `memoria_peak_mb` +128 KB, `memoria_final_mb` +30 KB, que no son de US-02. Las etiquetas `consultas_db:sum_30`, `consultas_lectura:sum_30`, `memoria_peak_mb:sum_80`, `memoria_final_mb:sum_50` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.<br><br>Costo explicado: `consultas_lectura` +18 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011) y +1 en `63c714a` (el bloqueo de la cuenta al enviar, que impide que una sanción y un envío se crucen). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.109 | 0.0545 | 0.0688 | 0.0756 | 0.0688 | Mediana | 0.11 | 56 |
| Verificación | 0.0033 | 0.0032 | 0.0034 | 0.0034 | 0.0034 | Mediana | 0.0035 | 100 |
| Consultas DB | 99 | 50 | 61 | 66.6 | 61 | Mediana | 99 | 0 |
| Lectura | 92 | 43 | 54 | 59.6 | 54 | Mediana | 92 | 0 |
| Escritura | 7 | 7 | 7 | 7 | 7 | Mediana | 7 | 100 |
| T. DB total | 0.052 | 0.012 | 0.0275 | 0.0306 | 0.0275 | Mediana | 0.055 | 84 |
| T. DB prom. | 0.0005 | 0.0002 | 0.0005 | 0.000434 | 0.0005 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 37 | 9 | 15 | 18.2 | ≤2 | Absoluta | 37 | 0 |
| Mem. peak | 0.856 | 0.642 | 0.679 | 0.699 | 0.679 | Mediana | 0.856 | 0 |
| Mem. final | 0.385 | 0.28 | 0.312 | 0.318 | 0.312 | Mediana | 0.385 | 16 |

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
| `dc057b4` | 2026-10-04 | 0/5 | 0.0649 | 0.0003 | 46 | 45 | 1 | 0.025 | 0.0005 | 0.001 | 10 | 0.678 | 0.501 |
| `23d383d` | 2026-10-04 | 0/5 | 0.0624 | 0.0003 | 46 | 45 | 1 | 0.017 | 0.0004 | 0.001 | 10 | 0.677 | 0.498 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0.0625 | 0.0004 | 46 | 45 | 1 | 0.015 | 0.0003 | 0.001 | 10 | 0.678 | 0.499 |
| `78208b6` | 2026-10-05 | 5/5 | 0.0556 | 0.0032 | 50 | 43 | 7 | 0.018 | 0.0004 | 0.001 | 9 | 0.642 | 0.28 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0555 | 0.0033 | 50 | 43 | 7 | 0.022 | 0.0004 | 0.001 | 9 | 0.645 | 0.282 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0557 | 0.0034 | 50 | 43 | 7 | 0.018 | 0.0004 | 0.001 | 9 | 0.645 | 0.283 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0564 | 0.0034 | 50 | 43 | 7 | 0.012 | 0.0002 | 0.001 | 9 | 0.645 | 0.282 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0564 | 0.0034 | 50 | 43 | 7 | 0.012 | 0.0002 | 0.001 | 9 | 0.644 | 0.281 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0564 | 0.0034 | 50 | 43 | 7 | 0.012 | 0.0002 | 0.001 | 9 | 0.644 | 0.282 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0563 | 0.0034 | 50 | 43 | 7 | 0.021 | 0.0004 | 0.001 | 9 | 0.647 | 0.284 |
| `528b490` | 2026-10-06 | 3/3 | 0.0563 | 0.0034 | 50 | 43 | 7 | 0.021 | 0.0004 | 0.001 | 9 | 0.647 | 0.283 |
| `45106e9` | 2026-10-09 | 3/3 | 0.0563 | 0.0034 | 50 | 43 | 7 | 0.021 | 0.0004 | 0.001 | 9 | 0.646 | 0.283 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0563 | 0.0034 | 50 | 43 | 7 | 0.021 | 0.0004 | 0.001 | 9 | 0.647 | 0.283 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0563 | 0.0034 | 50 | 43 | 7 | 0.017 | 0.0003 | 0.001 | 9 | 0.645 | 0.282 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0563 | 0.0034 | 50 | 43 | 7 | 0.017 | 0.0003 | 0.001 | 9 | 0.647 | 0.283 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0563 | 0.0034 | 50 | 43 | 7 | 0.017 | 0.0003 | 0.001 | 9 | 0.646 | 0.282 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0545 | 0.0035 | 50 | 43 | 7 | 0.019 | 0.0004 | 0.001 | 9 | 0.646 | 0.283 |
| `2865189` | 2026-10-20 | 5/5 | 0.0607 | 0.0034 | 54 | 47 | 7 | 0.022 | 0.0004 | 0.001 | 10 | 0.665 | 0.301 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.062 | 0.0034 | 54 | 47 | 7 | 0.026 | 0.0005 | 0.001 | 10 | 0.663 | 0.3 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0692 | 0.0034 | 61 | 54 | 7 | 0.027 | 0.0004 | 0.001 | 15 | 0.675 | 0.309 |
| `da01bef` | 2026-11-02 | 5/5 | 0.069 | 0.0034 | 61 | 54 | 7 | 0.029 | 0.0005 | 0.001 | 15 | 0.678 | 0.31 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0682 | 0.0034 | 61 | 54 | 7 | 0.02 | 0.0003 | 0.001 | 15 | 0.679 | 0.312 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0682 | 0.0034 | 61 | 54 | 7 | 0.02 | 0.0003 | 0.001 | 15 | 0.679 | 0.311 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0682 | 0.0034 | 61 | 54 | 7 | 0.02 | 0.0003 | 0.001 | 15 | 0.679 | 0.311 |
| `b706282` | 2026-11-02 | 5/5 | 0.0686 | 0.0035 | 61 | 54 | 7 | 0.013 | 0.0002 | 0.001 | 15 | 0.679 | 0.312 |
| `e61af05` | 2026-11-03 | 3/3 | 0.0686 | 0.0035 | 61 | 54 | 7 | 0.013 | 0.0002 | 0.001 | 15 | 0.679 | 0.312 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0698 | 0.0034 | 61 | 54 | 7 | 0.029 | 0.0005 | 0.001 | 15 | 0.679 | 0.312 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0698 | 0.0034 | 61 | 54 | 7 | 0.029 | 0.0005 | 0.001 | 15 | 0.676 | 0.309 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0687 | 0.0034 | 61 | 54 | 7 | 0.028 | 0.0005 | 0.001 | 15 | 0.679 | 0.311 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0919 | 0.0035 | 79 | 72 | 7 | 0.04 | 0.0005 | 0.001 | 26 | 0.71 | 0.336 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0913 | 0.0035 | 79 | 72 | 7 | 0.042 | 0.0005 | 0.001 | 26 | 0.712 | 0.339 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0916 | 0.0034 | 79 | 72 | 7 | 0.045 | 0.0006 | 0.001 | 26 | 0.712 | 0.338 |
| `725d165` | 2026-11-10 | 3/3 | 0.0916 | 0.0034 | 79 | 72 | 7 | 0.045 | 0.0006 | 0.001 | 26 | 0.714 | 0.34 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0908 | 0.0035 | 79 | 72 | 7 | 0.043 | 0.0005 | 0.001 | 26 | 0.712 | 0.338 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.091 | 0.0035 | 79 | 72 | 7 | 0.042 | 0.0005 | 0.001 | 26 | 0.711 | 0.338 |
| `50acfac` | 2026-11-23 | 3/3 | 0.091 | 0.0034 | 79 | 72 | 7 | 0.042 | 0.0005 | 0.001 | 26 | 0.713 | 0.34 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0909 | 0.0034 | 80 | 73 | 7 | 0.04 | 0.0005 | 0.001 | 26 | 0.714 | 0.34 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0919 | 0.0034 | 80 | 73 | 7 | 0.045 | 0.0006 | 0.001 | 26 | 0.713 | 0.339 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0919 | 0.0034 | 80 | 73 | 7 | 0.045 | 0.0006 | 0.001 | 26 | 0.714 | 0.34 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0922 | 0.0034 | 80 | 73 | 7 | 0.043 | 0.0005 | 0.001 | 26 | 0.713 | 0.34 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0922 | 0.0034 | 80 | 73 | 7 | 0.043 | 0.0005 | 0.001 | 26 | 0.714 | 0.34 |
| `7770bef` | 2026-12-15 | 5/5 | 0.103 | 0.0033 | 90 | 83 | 7 | 0.053 | 0.0006 | 0.001 | 30 | 0.842 | 0.372 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.104 | 0.0034 | 90 | 83 | 7 | 0.051 | 0.0006 | 0.001 | 30 | 0.841 | 0.371 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.103 | 0.0034 | 90 | 83 | 7 | 0.047 | 0.0005 | 0.001 | 30 | 0.84 | 0.37 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.104 | 0.0035 | 90 | 83 | 7 | 0.05 | 0.0006 | 0.001 | 30 | 0.841 | 0.372 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.11 | 0.0033 | 99 | 92 | 7 | 0.055 | 0.0006 | 0.001 | 37 | 0.856 | 0.385 |
| `de79529` | 2026-12-20 | 3/3 | 0.109 | 0.0033 | 99 | 92 | 7 | 0.052 | 0.0005 | 0.001 | 37 | 0.856 | 0.385 |

### `test_ac3_004_envio_sin_bloques_seleccionados`

| Campo | Valor |
| --- | --- |
| Salud | 76/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | dc057b4 (2026-10-04 18:47:15) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC3-004] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC3: Contenido de la solicitud de reserva |
| Descripción del criterio | La solicitud de reserva debe considerar: bloques solicitados, motivo, requerimientos, área académica, cantidad de personas y prioridad de la solicitud. El motivo es obligatorio, de hasta 300 caracteres; los requerimientos son opcionales, de hasta 500. La prioridad de la solicitud es la de su área académica (US-05): el solicitante no la elige. |
| Descripción del caso de prueba | Envío sin bloques seleccionados (asegurar que el servidor rechaza avanzar sin al menos un bloque aunque se eludan los controles del navegador) |
| Nota | Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De los avisos de US-10 (`2865189`), de los avisos de US-03 (`da01bef`) y de los bloques por área de US-05 (`7770bef`) vienen `consultas_db` +6, `consultas_lectura` +6, `memoria_peak_mb` +254 KB, `memoria_final_mb` +108 KB, que no son de US-02. Las etiquetas `consultas_db:sum_60`, `consultas_lectura:sum_60`, `memoria_peak_mb:sum_70`, `memoria_final_mb:sum_60` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.<br><br>Costo explicado: `consultas_lectura` +1 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0547 | 0.0357 | 0.0448 | 0.0429 | 0.0448 | Mediana | 0.0547 | 100 |
| Verificación | 0.0063 | 0.0052 | 0.0054 | 0.0057 | 0.0054 | Mediana | 0.0064 | 100 |
| Consultas DB | 34 | 20 | 27 | 25.3 | 27 | Mediana | 34 | 48 |
| Lectura | 33 | 19 | 26 | 24.3 | 26 | Mediana | 33 | 46 |
| Escritura | 1 | 1 | 1 | 1 | 1 | Mediana | 1 | 100 |
| T. DB total | 0.02 | 0.01 | 0.013 | 0.014 | 0.013 | Mediana | 0.022 | 100 |
| T. DB prom. | 0.0006 | 0.0004 | 0.0006 | 0.000547 | 0.0006 | Mediana | 0.0007 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 9 | 3 | 5 | 4.83 | ≤2 | Absoluta | 9 | 13 |
| Mem. peak | 0.897 | 0.653 | 0.706 | 0.714 | 0.706 | Mediana | 0.897 | 0 |
| Mem. final | 0.436 | 0.338 | 0.391 | 0.381 | 0.391 | Mediana | 0.436 | 62 |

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
| `dc057b4` | 2026-10-04 | 5/5 | 0.0374 | 0.0054 | 23 | 22 | 1 | 0.012 | 0.0005 | 0.001 | 3 | 0.659 | 0.361 |
| `23d383d` | 2026-10-04 | 5/5 | 0.0368 | 0.0054 | 23 | 22 | 1 | 0.013 | 0.0006 | 0.001 | 3 | 0.659 | 0.36 |
| `b7b9a84` | 2026-10-04 | 5/5 | 0.0376 | 0.0054 | 23 | 22 | 1 | 0.012 | 0.0005 | 0.001 | 3 | 0.659 | 0.36 |
| `78208b6` | 2026-10-05 | 5/5 | 0.0357 | 0.0052 | 20 | 19 | 1 | 0.01 | 0.0005 | 0.001 | 4 | 0.653 | 0.338 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0359 | 0.0052 | 20 | 19 | 1 | 0.011 | 0.0005 | 0.001 | 4 | 0.655 | 0.341 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0359 | 0.0052 | 20 | 19 | 1 | 0.011 | 0.0005 | 0.001 | 4 | 0.655 | 0.34 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0362 | 0.0052 | 20 | 19 | 1 | 0.011 | 0.0005 | 0.001 | 4 | 0.655 | 0.341 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0362 | 0.0052 | 20 | 19 | 1 | 0.011 | 0.0005 | 0.001 | 4 | 0.655 | 0.341 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0362 | 0.0052 | 20 | 19 | 1 | 0.011 | 0.0005 | 0.001 | 4 | 0.654 | 0.34 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0362 | 0.0053 | 20 | 19 | 1 | 0.014 | 0.0007 | 0.001 | 4 | 0.658 | 0.344 |
| `528b490` | 2026-10-06 | 3/3 | 0.0362 | 0.0053 | 20 | 19 | 1 | 0.011 | 0.0005 | 0.001 | 4 | 0.657 | 0.343 |
| `45106e9` | 2026-10-09 | 3/3 | 0.0362 | 0.0053 | 20 | 19 | 1 | 0.011 | 0.0005 | 0.001 | 4 | 0.658 | 0.345 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0362 | 0.0053 | 20 | 19 | 1 | 0.011 | 0.0005 | 0.001 | 4 | 0.658 | 0.344 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0362 | 0.0053 | 20 | 19 | 1 | 0.011 | 0.0005 | 0.001 | 4 | 0.658 | 0.344 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0362 | 0.0053 | 20 | 19 | 1 | 0.011 | 0.0005 | 0.001 | 4 | 0.657 | 0.344 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0362 | 0.0053 | 20 | 19 | 1 | 0.011 | 0.0005 | 0.001 | 4 | 0.658 | 0.344 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0358 | 0.0053 | 20 | 19 | 1 | 0.011 | 0.0005 | 0.001 | 4 | 0.658 | 0.344 |
| `2865189` | 2026-10-20 | 5/5 | 0.04 | 0.0052 | 23 | 22 | 1 | 0.013 | 0.0006 | 0.001 | 5 | 0.675 | 0.361 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0398 | 0.0053 | 23 | 22 | 1 | 0.012 | 0.0005 | 0.001 | 5 | 0.676 | 0.361 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0419 | 0.0053 | 25 | 24 | 1 | 0.014 | 0.0006 | 0.001 | 5 | 0.68 | 0.367 |
| `da01bef` | 2026-11-02 | 5/5 | 0.045 | 0.0053 | 26 | 25 | 1 | 0.015 | 0.0006 | 0.001 | 5 | 0.703 | 0.387 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0448 | 0.0053 | 27 | 26 | 1 | 0.015 | 0.0006 | 0.001 | 5 | 0.706 | 0.39 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0448 | 0.0053 | 27 | 26 | 1 | 0.015 | 0.0006 | 0.001 | 5 | 0.706 | 0.391 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0448 | 0.0053 | 27 | 26 | 1 | 0.015 | 0.0006 | 0.001 | 5 | 0.706 | 0.391 |
| `b706282` | 2026-11-02 | 5/5 | 0.0452 | 0.0053 | 27 | 26 | 1 | 0.016 | 0.0006 | 0.001 | 5 | 0.708 | 0.392 |
| `e61af05` | 2026-11-03 | 5/5 | 0.0456 | 0.0054 | 27 | 26 | 1 | 0.016 | 0.0006 | 0.001 | 5 | 0.712 | 0.396 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0453 | 0.0054 | 27 | 26 | 1 | 0.016 | 0.0006 | 0.001 | 5 | 0.712 | 0.397 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0457 | 0.0054 | 27 | 26 | 1 | 0.015 | 0.0006 | 0.001 | 5 | 0.711 | 0.396 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0447 | 0.0055 | 27 | 26 | 1 | 0.015 | 0.0006 | 0.001 | 5 | 0.712 | 0.397 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0467 | 0.0062 | 28 | 27 | 1 | 0.012 | 0.0004 | 0.001 | 5 | 0.717 | 0.402 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0461 | 0.0063 | 28 | 27 | 1 | 0.016 | 0.0006 | 0.001 | 5 | 0.717 | 0.402 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0464 | 0.0063 | 28 | 27 | 1 | 0.013 | 0.0005 | 0.001 | 5 | 0.719 | 0.404 |
| `725d165` | 2026-11-10 | 3/3 | 0.0464 | 0.0063 | 28 | 27 | 1 | 0.013 | 0.0005 | 0.001 | 5 | 0.719 | 0.404 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0459 | 0.0064 | 28 | 27 | 1 | 0.015 | 0.0005 | 0.001 | 5 | 0.719 | 0.403 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0457 | 0.0064 | 28 | 27 | 1 | 0.012 | 0.0004 | 0.001 | 5 | 0.719 | 0.404 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0457 | 0.0064 | 28 | 27 | 1 | 0.012 | 0.0004 | 0.001 | 5 | 0.72 | 0.405 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0462 | 0.0064 | 28 | 27 | 1 | 0.016 | 0.0006 | 0.001 | 5 | 0.718 | 0.403 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0467 | 0.0064 | 28 | 27 | 1 | 0.017 | 0.0006 | 0.001 | 5 | 0.718 | 0.402 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0467 | 0.0064 | 28 | 27 | 1 | 0.017 | 0.0006 | 0.001 | 5 | 0.718 | 0.403 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0462 | 0.0063 | 28 | 27 | 1 | 0.017 | 0.0006 | 0.001 | 5 | 0.717 | 0.402 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0462 | 0.0063 | 28 | 27 | 1 | 0.012 | 0.0004 | 0.001 | 5 | 0.718 | 0.403 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0517 | 0.0063 | 30 | 29 | 1 | 0.017 | 0.0006 | 0.001 | 6 | 0.886 | 0.427 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.052 | 0.0064 | 30 | 29 | 1 | 0.019 | 0.0006 | 0.001 | 6 | 0.887 | 0.428 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0516 | 0.0064 | 30 | 29 | 1 | 0.019 | 0.0006 | 0.001 | 6 | 0.887 | 0.428 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0535 | 0.0064 | 31 | 30 | 1 | 0.022 | 0.0007 | 0.001 | 6 | 0.891 | 0.43 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0547 | 0.0063 | 34 | 33 | 1 | 0.021 | 0.0006 | 0.001 | 9 | 0.897 | 0.436 |
| `de79529` | 2026-12-20 | 3/3 | 0.0547 | 0.0063 | 34 | 33 | 1 | 0.02 | 0.0006 | 0.001 | 9 | 0.897 | 0.436 |

### `test_ac3_005_validacion_del_motivo`

| Campo | Valor |
| --- | --- |
| Salud | 70/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | dc057b4 (2026-10-04 18:47:15) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC3-005] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC3: Contenido de la solicitud de reserva |
| Descripción del criterio | La solicitud de reserva debe considerar: bloques solicitados, motivo, requerimientos, área académica, cantidad de personas y prioridad de la solicitud. El motivo es obligatorio, de hasta 300 caracteres; los requerimientos son opcionales, de hasta 500. La prioridad de la solicitud es la de su área académica (US-05): el solicitante no la elige. |
| Descripción del caso de prueba | Validación del motivo de la solicitud (garantizar que el motivo es obligatorio, que no se acepta vacío o con solo espacios y que se respeta su largo máximo) |
| Nota | Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De los avisos de US-03 (`da01bef`) y de los bloques por área de US-05 (`7770bef`) vienen `consultas_db` +7, `consultas_lectura` +7, `memoria_peak_mb` +59 KB, que no son de US-02. Las etiquetas `consultas_db:sum_30`, `consultas_lectura:sum_30`, `memoria_peak_mb:sum_50` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.<br><br>Costo explicado: `consultas_lectura` +16 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.098 | 0.0514 | 0.0673 | 0.0707 | 0.0673 | Mediana | 0.098 | 69 |
| Verificación | 0.0079 | 0.0067 | 0.0072 | 0.00723 | 0.0072 | Mediana | 0.0079 | 100 |
| Consultas DB | 55 | 17 | 27 | 30.7 | 27 | Mediana | 55 | 0 |
| Lectura | 54 | 16 | 26 | 29.7 | 26 | Mediana | 54 | 0 |
| Escritura | 1 | 1 | 1 | 1 | 1 | Mediana | 1 | 100 |
| T. DB total | 0.029 | 0.004 | 0.013 | 0.0172 | 0.013 | Mediana | 0.033 | 100 |
| T. DB prom. | 0.0005 | 0.0002 | 0.0005 | 0.000536 | 0.0005 | Mediana | 0.0008 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 7 | 0 | 3 | 2.09 | ≤2 | Absoluta | 7 | 38 |
| Mem. peak | 1.13 | 0.989 | 1.05 | 1.05 | 1.05 | Mediana | 1.13 | 70 |
| Mem. final | 0.777 | 0.655 | 0.708 | 0.709 | 0.708 | Mediana | 0.777 | 65 |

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
| `dc057b4` | 2026-10-04 | 5/5 | 0.0607 | 0.0072 | 25 | 24 | 1 | 0.012 | 0.0005 | 0.001 | 0 | 1.02 | 0.681 |
| `23d383d` | 2026-10-04 | 5/5 | 0.0599 | 0.0072 | 25 | 24 | 1 | 0.004 | 0.0002 | 0.001 | 0 | 1.02 | 0.68 |
| `b7b9a84` | 2026-10-04 | 5/5 | 0.0591 | 0.0072 | 25 | 24 | 1 | 0.005 | 0.0002 | 0.001 | 0 | 1.02 | 0.68 |
| `78208b6` | 2026-10-05 | 5/5 | 0.0522 | 0.0068 | 17 | 16 | 1 | 0.01 | 0.0006 | 0.001 | 0 | 0.99 | 0.657 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0523 | 0.0068 | 17 | 16 | 1 | 0.009 | 0.0005 | 0.001 | 0 | 0.989 | 0.655 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0525 | 0.0067 | 17 | 16 | 1 | 0.013 | 0.0008 | 0.001 | 0 | 0.989 | 0.656 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0514 | 0.0068 | 17 | 16 | 1 | 0.008 | 0.0005 | 0.001 | 0 | 0.989 | 0.655 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0514 | 0.0068 | 17 | 16 | 1 | 0.008 | 0.0005 | 0.001 | 0 | 0.99 | 0.656 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0514 | 0.0067 | 17 | 16 | 1 | 0.008 | 0.0005 | 0.001 | 0 | 0.989 | 0.655 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0525 | 0.0069 | 17 | 16 | 1 | 0.011 | 0.0006 | 0.001 | 0 | 0.997 | 0.663 |
| `528b490` | 2026-10-06 | 3/3 | 0.0525 | 0.0069 | 17 | 16 | 1 | 0.011 | 0.0006 | 0.001 | 0 | 0.997 | 0.663 |
| `45106e9` | 2026-10-09 | 3/3 | 0.0525 | 0.0069 | 17 | 16 | 1 | 0.008 | 0.0005 | 0.001 | 0 | 0.998 | 0.665 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.052 | 0.0069 | 17 | 16 | 1 | 0.007 | 0.0004 | 0.001 | 0 | 0.997 | 0.664 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.052 | 0.0069 | 17 | 16 | 1 | 0.007 | 0.0004 | 0.001 | 0 | 0.996 | 0.662 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.052 | 0.0068 | 17 | 16 | 1 | 0.007 | 0.0004 | 0.001 | 0 | 0.997 | 0.663 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.052 | 0.0068 | 17 | 16 | 1 | 0.007 | 0.0004 | 0.001 | 0 | 0.996 | 0.663 |
| `94b675a` | 2026-10-09 | 5/5 | 0.052 | 0.0069 | 17 | 16 | 1 | 0.01 | 0.0006 | 0.001 | 0 | 0.996 | 0.662 |
| `2865189` | 2026-10-20 | 5/5 | 0.0625 | 0.007 | 24 | 23 | 1 | 0.01 | 0.0004 | 0.001 | 3 | 1.02 | 0.681 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.062 | 0.0069 | 24 | 23 | 1 | 0.01 | 0.0004 | 0.001 | 3 | 1.02 | 0.679 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0619 | 0.0069 | 24 | 23 | 1 | 0.015 | 0.0006 | 0.001 | 3 | 1.02 | 0.682 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0673 | 0.007 | 27 | 26 | 1 | 0.011 | 0.0004 | 0.001 | 3 | 1.05 | 0.708 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0673 | 0.0069 | 27 | 26 | 1 | 0.013 | 0.0005 | 0.001 | 3 | 1.05 | 0.708 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0673 | 0.0069 | 27 | 26 | 1 | 0.013 | 0.0005 | 0.001 | 3 | 1.04 | 0.707 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0673 | 0.0069 | 27 | 26 | 1 | 0.013 | 0.0005 | 0.001 | 3 | 1.04 | 0.706 |
| `b706282` | 2026-11-02 | 5/5 | 0.0674 | 0.007 | 27 | 26 | 1 | 0.009 | 0.0003 | 0.001 | 3 | 1.05 | 0.708 |
| `e61af05` | 2026-11-03 | 5/5 | 0.0693 | 0.0073 | 27 | 26 | 1 | 0.02 | 0.0007 | 0.001 | 3 | 1.06 | 0.723 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0687 | 0.0074 | 27 | 26 | 1 | 0.016 | 0.0006 | 0.001 | 3 | 1.06 | 0.723 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0685 | 0.0074 | 27 | 26 | 1 | 0.013 | 0.0005 | 0.001 | 3 | 1.06 | 0.723 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0679 | 0.0075 | 27 | 26 | 1 | 0.009 | 0.0003 | 0.001 | 3 | 1.06 | 0.724 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0885 | 0.0074 | 43 | 42 | 1 | 0.031 | 0.0007 | 0.001 | 3 | 1.09 | 0.747 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0884 | 0.0074 | 43 | 42 | 1 | 0.026 | 0.0006 | 0.001 | 3 | 1.09 | 0.747 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0886 | 0.0077 | 43 | 42 | 1 | 0.031 | 0.0007 | 0.001 | 3 | 1.09 | 0.749 |
| `725d165` | 2026-11-10 | 3/3 | 0.0886 | 0.0076 | 43 | 42 | 1 | 0.031 | 0.0007 | 0.001 | 3 | 1.09 | 0.748 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0877 | 0.0076 | 43 | 42 | 1 | 0.031 | 0.0007 | 0.001 | 3 | 1.09 | 0.751 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0875 | 0.0076 | 43 | 42 | 1 | 0.028 | 0.0007 | 0.001 | 3 | 1.09 | 0.75 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0875 | 0.0076 | 43 | 42 | 1 | 0.028 | 0.0007 | 0.001 | 3 | 1.09 | 0.749 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0874 | 0.0076 | 43 | 42 | 1 | 0.024 | 0.0006 | 0.001 | 3 | 1.09 | 0.749 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0871 | 0.0077 | 43 | 42 | 1 | 0.028 | 0.0007 | 0.001 | 3 | 1.09 | 0.749 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0871 | 0.0076 | 43 | 42 | 1 | 0.027 | 0.0006 | 0.001 | 3 | 1.09 | 0.748 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0871 | 0.0076 | 43 | 42 | 1 | 0.027 | 0.0006 | 0.001 | 3 | 1.09 | 0.749 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0871 | 0.0076 | 43 | 42 | 1 | 0.027 | 0.0006 | 0.001 | 3 | 1.09 | 0.749 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0912 | 0.0076 | 47 | 46 | 1 | 0.029 | 0.0006 | 0.001 | 3 | 1.11 | 0.754 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0914 | 0.0077 | 47 | 46 | 1 | 0.025 | 0.0005 | 0.001 | 3 | 1.11 | 0.754 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.091 | 0.0076 | 47 | 46 | 1 | 0.027 | 0.0006 | 0.001 | 3 | 1.11 | 0.754 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0932 | 0.0079 | 47 | 46 | 1 | 0.033 | 0.0007 | 0.001 | 3 | 1.12 | 0.767 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.098 | 0.0079 | 55 | 54 | 1 | 0.029 | 0.0005 | 0.001 | 7 | 1.13 | 0.777 |
| `de79529` | 2026-12-20 | 3/3 | 0.098 | 0.0079 | 55 | 54 | 1 | 0.029 | 0.0005 | 0.001 | 7 | 1.13 | 0.777 |

### `test_ac3_006_validacion_de_los_requerimientos`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 5f55e1f (2026-12-20 02:52:41) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC3-006] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC3: Contenido de la solicitud de reserva |
| Descripción del criterio | La solicitud de reserva debe considerar: bloques solicitados, motivo, requerimientos, área académica, cantidad de personas y prioridad de la solicitud. El motivo es obligatorio, de hasta 300 caracteres; los requerimientos son opcionales, de hasta 500. La prioridad de la solicitud es la de su área académica (US-05): el solicitante no la elige. |
| Descripción del caso de prueba | Validación de los requerimientos (comprobar que los requerimientos son opcionales, que su ausencia no impide registrar y que se respeta su largo máximo) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.109 | 0.0984 | 0.109 | 0.105 | 0.109 | Mediana | 0.109 | 100 |
| Verificación | 0.0041 | 0.0041 | 0.0041 | 0.0041 | 0.0041 | Mediana | 0.0041 | 100 |
| Consultas DB | 83 | 71 | 83 | 79 | 83 | Mediana | 83 | 100 |
| Lectura | 78 | 66 | 78 | 74 | 78 | Mediana | 78 | 100 |
| Escritura | 5 | 5 | 5 | 5 | 5 | Mediana | 5 | 100 |
| T. DB total | 0.04 | 0.04 | 0.04 | 0.0417 | 0.04 | Mediana | 0.045 | 100 |
| T. DB prom. | 0.0005 | 0.0005 | 0.0005 | 0.000533 | 0.0005 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 21 | 13 | 21 | 18.3 | ≤2 | Absoluta | 21 | 0 |
| Mem. peak | 0.911 | 0.894 | 0.911 | 0.905 | 0.911 | Mediana | 0.911 | 100 |
| Mem. final | 0.512 | 0.496 | 0.512 | 0.506 | 0.512 | Mediana | 0.512 | 100 |

#### Observaciones QA

| Prioridad | Comentario |
| --- | --- |
| Alta | Defecto real desde `f6ba198` hasta hoy: los requerimientos de 501 caracteres responden `200` sin ningún error visible, porque el paso 2 no dibuja el campo y tampoco sus errores.<br>Causa: `solicitar.html` no incluye `form.observaciones`, así que el error de largo máximo de `SolicitudForm` no llega a la página.<br>Corrección: la de AC3-001, dibujar `form.observaciones` con sus errores en el paso 2.<br>Impacto: un solicitante no puede saber por qué no avanza. La validación del largo en el servidor ya existe y no cambia. |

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
| `dc057b4` | 2026-10-04 | 0/5 | 0.0628 | 0.0032 | 43 | 38 | 5 | 0.017 | 0.0004 | 0.001 | 4 | 0.805 | 0.431 |
| `23d383d` | 2026-10-04 | 0/5 | 0.0626 | 0.003 | 43 | 38 | 5 | 0.018 | 0.0004 | 0.001 | 4 | 0.805 | 0.432 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0.0617 | 0.003 | 43 | 38 | 5 | 0.017 | 0.0004 | 0.001 | 4 | 0.805 | 0.432 |
| `78208b6` | 2026-10-05 | 0/5 | 0.0554 | 0.0029 | 34 | 29 | 5 | 0.013 | 0.0004 | 0.001 | 3 | 0.778 | 0.405 |
| `124ae67` | 2026-10-05 | 0/5 | 0.0557 | 0.003 | 34 | 29 | 5 | 0.014 | 0.0004 | 0.001 | 3 | 0.778 | 0.405 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.0549 | 0.0029 | 34 | 29 | 5 | 0.013 | 0.0004 | 0.001 | 3 | 0.777 | 0.404 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.0555 | 0.0029 | 34 | 29 | 5 | 0.015 | 0.0004 | 0.001 | 3 | 0.777 | 0.404 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0551 | 0.0029 | 34 | 29 | 5 | 0.013 | 0.0004 | 0.001 | 3 | 0.778 | 0.405 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0566 | 0.003 | 34 | 29 | 5 | 0.015 | 0.0004 | 0.001 | 3 | 0.777 | 0.404 |
| `09db5d1` | 2026-10-06 | 0/5 | 0.0559 | 0.003 | 34 | 29 | 5 | 0.016 | 0.0005 | 0.001 | 3 | 0.782 | 0.408 |
| `528b490` | 2026-10-06 | 0/2 | 0.0581 | 0.0033 | 34 | 29 | 5 | 0.02 | 0.0006 | 0.001 | 3 | 0.782 | 0.408 |
| `45106e9` | 2026-10-09 | 0/5 | 0.0553 | 0.003 | 34 | 29 | 5 | 0.014 | 0.0004 | 0.001 | 3 | 0.783 | 0.41 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0547 | 0.003 | 34 | 29 | 5 | 0.013 | 0.0004 | 0.001 | 3 | 0.783 | 0.41 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0.0558 | 0.003 | 34 | 29 | 5 | 0.015 | 0.0004 | 0.001 | 3 | 0.783 | 0.409 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.0556 | 0.0031 | 34 | 29 | 5 | 0.017 | 0.0005 | 0.001 | 3 | 0.782 | 0.408 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.0551 | 0.003 | 34 | 29 | 5 | 0.003 | 0.0001 | 0.001 | 3 | 0.783 | 0.409 |
| `94b675a` | 2026-10-09 | 0/5 | 0.0552 | 0.003 | 34 | 29 | 5 | 0.012 | 0.0004 | 0.001 | 3 | 0.781 | 0.407 |
| `2865189` | 2026-10-20 | 0/5 | 0.063 | 0.0029 | 40 | 35 | 5 | 0.018 | 0.0005 | 0.001 | 5 | 0.795 | 0.42 |
| `0036d3b` | 2026-10-30 | 0/5 | 0.0628 | 0.003 | 40 | 35 | 5 | 0.018 | 0.0005 | 0.001 | 5 | 0.796 | 0.421 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0658 | 0.003 | 42 | 37 | 5 | 0.021 | 0.0005 | 0.001 | 6 | 0.801 | 0.424 |
| `da01bef` | 2026-11-02 | 0/5 | 0.0674 | 0.0029 | 43 | 38 | 5 | 0.021 | 0.0005 | 0.001 | 6 | 0.82 | 0.443 |
| `29a9106` | 2026-11-02 | 0/5 | 0.068 | 0.003 | 43 | 38 | 5 | 0.019 | 0.0004 | 0.001 | 6 | 0.82 | 0.443 |
| `48375c8` | 2026-11-02 | 0/5 | 0.0668 | 0.003 | 43 | 38 | 5 | 0.021 | 0.0005 | 0.001 | 6 | 0.82 | 0.443 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0677 | 0.003 | 43 | 38 | 5 | 0.021 | 0.0005 | 0.001 | 6 | 0.821 | 0.444 |
| `b706282` | 2026-11-02 | 0/5 | 0.0679 | 0.0029 | 43 | 38 | 5 | 0.023 | 0.0005 | 0.001 | 6 | 0.82 | 0.443 |
| `e61af05` | 2026-11-03 | 0/5 | 0.0676 | 0.0031 | 43 | 38 | 5 | 0.013 | 0.0003 | 0.001 | 6 | 0.827 | 0.45 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0.0679 | 0.0031 | 43 | 38 | 5 | 0.019 | 0.0004 | 0.001 | 6 | 0.825 | 0.448 |
| `be6edc7` | 2026-11-09 | 0/5 | 0.0677 | 0.0032 | 43 | 38 | 5 | 0.019 | 0.0004 | 0.001 | 6 | 0.826 | 0.449 |
| `561bba1` | 2026-11-09 | 0/5 | 0.0687 | 0.0031 | 43 | 38 | 5 | 0.021 | 0.0005 | 0.001 | 6 | 0.827 | 0.45 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0.092 | 0.0031 | 63 | 58 | 5 | 0.035 | 0.0006 | 0.001 | 11 | 0.862 | 0.477 |
| `72ac1e6` | 2026-11-10 | 0/5 | 0.0924 | 0.0031 | 63 | 58 | 5 | 0.039 | 0.0006 | 0.001 | 11 | 0.863 | 0.479 |
| `0190b2b` | 2026-11-10 | 0/5 | 0.0921 | 0.0032 | 63 | 58 | 5 | 0.036 | 0.0006 | 0.001 | 11 | 0.862 | 0.479 |
| `725d165` | 2026-11-10 | 0/2 | 0.0926 | 0.0034 | 63 | 58 | 5 | 0.033 | 0.0005 | 0.001 | 11 | 0.862 | 0.478 |
| `9d2b77c` | 2026-11-10 | 0/5 | 0.0905 | 0.0032 | 63 | 58 | 5 | 0.033 | 0.0005 | 0.001 | 11 | 0.862 | 0.478 |
| `fe9d8f1` | 2026-11-23 | 0/5 | 0.0893 | 0.0032 | 63 | 58 | 5 | 0.036 | 0.0006 | 0.001 | 11 | 0.861 | 0.478 |
| `50acfac` | 2026-11-23 | 0/2 | 0.0911 | 0.0032 | 63 | 58 | 5 | 0.038 | 0.0006 | 0.001 | 11 | 0.861 | 0.478 |
| `63c714a` | 2026-12-10 | 0/5 | 0.0917 | 0.0032 | 64 | 59 | 5 | 0.034 | 0.0005 | 0.001 | 11 | 0.865 | 0.482 |
| `e6f50ac` | 2026-12-10 | 0/5 | 0.09 | 0.0032 | 64 | 59 | 5 | 0.035 | 0.0005 | 0.001 | 11 | 0.865 | 0.481 |
| `287be7d` | 2026-12-10 | 0/5 | 0.091 | 0.0032 | 64 | 59 | 5 | 0.033 | 0.0005 | 0.001 | 11 | 0.867 | 0.483 |
| `69c938b` | 2026-12-15 | 0/5 | 0.0904 | 0.0032 | 64 | 59 | 5 | 0.036 | 0.0006 | 0.001 | 11 | 0.866 | 0.482 |
| `eed76db` | 2026-12-15 | 0/2 | 0.0913 | 0.0032 | 64 | 59 | 5 | 0.04 | 0.0006 | 0.001 | 11 | 0.866 | 0.483 |
| `7770bef` | 2026-12-15 | 0/5 | 0.099 | 0.0032 | 71 | 66 | 5 | 0.039 | 0.0005 | 0.001 | 13 | 0.885 | 0.487 |
| `d9c19fc` | 2026-12-15 | 0/5 | 0.098 | 0.0032 | 71 | 66 | 5 | 0.038 | 0.0005 | 0.001 | 13 | 0.885 | 0.487 |
| `0ee34aa` | 2026-12-20 | 0/5 | 0.0983 | 0.0032 | 71 | 66 | 5 | 0.04 | 0.0006 | 0.001 | 13 | 0.885 | 0.487 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0984 | 0.0041 | 71 | 66 | 5 | 0.045 | 0.0006 | 0.001 | 13 | 0.894 | 0.496 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.109 | 0.0041 | 83 | 78 | 5 | 0.04 | 0.0005 | 0.001 | 21 | 0.911 | 0.512 |
| `de79529` | 2026-12-20 | 3/3 | 0.109 | 0.0041 | 83 | 78 | 5 | 0.04 | 0.0005 | 0.001 | 21 | 0.911 | 0.512 |

### `test_ac3_007_cantidad_de_personas_fuera_de_rango`

| Campo | Valor |
| --- | --- |
| Salud | 69/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | dc057b4 (2026-10-04 18:47:15) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC3-007] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC3: Contenido de la solicitud de reserva |
| Descripción del criterio | La solicitud de reserva debe considerar: bloques solicitados, motivo, requerimientos, área académica, cantidad de personas y prioridad de la solicitud. El motivo es obligatorio, de hasta 300 caracteres; los requerimientos son opcionales, de hasta 500. La prioridad de la solicitud es la de su área académica (US-05): el solicitante no la elige. |
| Descripción del caso de prueba | Cantidad de personas fuera de rango o mal formada (asegurar que valores menores a uno, mayores al máximo, vacíos o no numéricos se rechazan sin provocar fallos internos) |
| Nota | Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De los avisos de US-03 (`da01bef`) y de los bloques por área de US-05 (`7770bef`) vienen `consultas_db` +12, `consultas_lectura` +12, `memoria_peak_mb` +75 KB, que no son de US-02. Las etiquetas `consultas_db:sum_30`, `consultas_lectura:sum_30`, `memoria_peak_mb:sum_50` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.<br><br>Costo explicado: `consultas_lectura` +24 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.158 | 0.0819 | 0.112 | 0.114 | 0.112 | Mediana | 0.158 | 68 |
| Verificación | 0.015 | 0.0128 | 0.0136 | 0.0137 | 0.0136 | Mediana | 0.015 | 100 |
| Consultas DB | 89 | 28 | 47 | 51.1 | 47 | Mediana | 89 | 0 |
| Lectura | 89 | 28 | 47 | 51.1 | 47 | Mediana | 89 | 0 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.045 | 0.008 | 0.024 | 0.0275 | 0.024 | Mediana | 0.05 | 96 |
| T. DB prom. | 0.0005 | 0.0003 | 0.0005 | 0.000511 | 0.0005 | Mediana | 0.0007 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 12 | 0 | 6 | 4.09 | ≤2 | Absoluta | 12 | 0 |
| Mem. peak | 1.39 | 1.17 | 1.26 | 1.26 | 1.26 | Mediana | 1.39 | 61 |
| Mem. final | 1.32 | 1.13 | 1.21 | 1.22 | 1.21 | Mediana | 1.32 | 66 |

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
| `dc057b4` | 2026-10-04 | 5/5 | 0.0957 | 0.0137 | 42 | 42 | 0 | 0.016 | 0.0004 | 0.001 | 0 | 1.21 | 1.18 |
| `23d383d` | 2026-10-04 | 5/5 | 0.0971 | 0.0136 | 42 | 42 | 0 | 0.021 | 0.0005 | 0.001 | 0 | 1.21 | 1.18 |
| `b7b9a84` | 2026-10-04 | 5/5 | 0.0966 | 0.0136 | 42 | 42 | 0 | 0.02 | 0.0005 | 0.001 | 0 | 1.22 | 1.18 |
| `78208b6` | 2026-10-05 | 5/5 | 0.0834 | 0.0128 | 28 | 28 | 0 | 0.014 | 0.0005 | 0.001 | 0 | 1.17 | 1.13 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0834 | 0.0129 | 28 | 28 | 0 | 0.013 | 0.0005 | 0.001 | 0 | 1.17 | 1.13 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0822 | 0.0128 | 28 | 28 | 0 | 0.011 | 0.0004 | 0.001 | 0 | 1.17 | 1.13 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0825 | 0.0128 | 28 | 28 | 0 | 0.015 | 0.0005 | 0.001 | 0 | 1.17 | 1.13 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0825 | 0.0128 | 28 | 28 | 0 | 0.015 | 0.0005 | 0.001 | 0 | 1.17 | 1.13 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0825 | 0.0128 | 28 | 28 | 0 | 0.015 | 0.0005 | 0.001 | 0 | 1.17 | 1.13 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0823 | 0.0131 | 28 | 28 | 0 | 0.01 | 0.0004 | 0.001 | 0 | 1.18 | 1.15 |
| `528b490` | 2026-10-06 | 3/3 | 0.0823 | 0.0131 | 28 | 28 | 0 | 0.01 | 0.0004 | 0.001 | 0 | 1.19 | 1.15 |
| `45106e9` | 2026-10-09 | 3/3 | 0.0823 | 0.0131 | 28 | 28 | 0 | 0.01 | 0.0004 | 0.001 | 0 | 1.19 | 1.15 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0823 | 0.0131 | 28 | 28 | 0 | 0.01 | 0.0004 | 0.001 | 0 | 1.18 | 1.15 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0823 | 0.0131 | 28 | 28 | 0 | 0.01 | 0.0004 | 0.001 | 0 | 1.18 | 1.15 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0823 | 0.0131 | 28 | 28 | 0 | 0.01 | 0.0004 | 0.001 | 0 | 1.18 | 1.15 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0823 | 0.0131 | 28 | 28 | 0 | 0.01 | 0.0004 | 0.001 | 0 | 1.18 | 1.15 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0819 | 0.0131 | 28 | 28 | 0 | 0.008 | 0.0003 | 0.001 | 0 | 1.18 | 1.15 |
| `2865189` | 2026-10-20 | 5/5 | 0.101 | 0.0132 | 41 | 41 | 0 | 0.022 | 0.0005 | 0.001 | 6 | 1.22 | 1.18 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.101 | 0.0133 | 41 | 41 | 0 | 0.019 | 0.0005 | 0.001 | 6 | 1.22 | 1.18 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.101 | 0.0132 | 41 | 41 | 0 | 0.022 | 0.0005 | 0.001 | 6 | 1.22 | 1.18 |
| `da01bef` | 2026-11-02 | 5/5 | 0.112 | 0.0132 | 47 | 47 | 0 | 0.02 | 0.0004 | 0.001 | 6 | 1.26 | 1.21 |
| `29a9106` | 2026-11-02 | 5/5 | 0.112 | 0.0133 | 47 | 47 | 0 | 0.024 | 0.0005 | 0.001 | 6 | 1.25 | 1.21 |
| `48375c8` | 2026-11-02 | 3/3 | 0.112 | 0.0131 | 47 | 47 | 0 | 0.024 | 0.0005 | 0.001 | 6 | 1.26 | 1.21 |
| `b906a21` | 2026-11-02 | 3/3 | 0.112 | 0.0131 | 47 | 47 | 0 | 0.024 | 0.0005 | 0.001 | 6 | 1.25 | 1.21 |
| `b706282` | 2026-11-02 | 5/5 | 0.113 | 0.0133 | 47 | 47 | 0 | 0.023 | 0.0005 | 0.001 | 6 | 1.26 | 1.21 |
| `e61af05` | 2026-11-03 | 5/5 | 0.114 | 0.0139 | 47 | 47 | 0 | 0.03 | 0.0006 | 0.001 | 6 | 1.28 | 1.24 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.113 | 0.0139 | 47 | 47 | 0 | 0.024 | 0.0005 | 0.001 | 6 | 1.28 | 1.24 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.113 | 0.014 | 47 | 47 | 0 | 0.024 | 0.0005 | 0.001 | 6 | 1.29 | 1.24 |
| `561bba1` | 2026-11-09 | 5/5 | 0.114 | 0.014 | 47 | 47 | 0 | 0.023 | 0.0005 | 0.001 | 6 | 1.29 | 1.24 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.144 | 0.014 | 71 | 71 | 0 | 0.05 | 0.0007 | 0.001 | 6 | 1.32 | 1.27 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.144 | 0.014 | 71 | 71 | 0 | 0.049 | 0.0007 | 0.001 | 6 | 1.32 | 1.27 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.143 | 0.0145 | 71 | 71 | 0 | 0.047 | 0.0007 | 0.001 | 6 | 1.32 | 1.28 |
| `725d165` | 2026-11-10 | 3/3 | 0.143 | 0.0144 | 71 | 71 | 0 | 0.046 | 0.0006 | 0.001 | 6 | 1.32 | 1.28 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.141 | 0.0145 | 71 | 71 | 0 | 0.046 | 0.0006 | 0.001 | 6 | 1.32 | 1.28 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.141 | 0.0144 | 71 | 71 | 0 | 0.044 | 0.0006 | 0.001 | 6 | 1.32 | 1.28 |
| `50acfac` | 2026-11-23 | 3/3 | 0.141 | 0.0144 | 71 | 71 | 0 | 0.044 | 0.0006 | 0.001 | 6 | 1.32 | 1.28 |
| `63c714a` | 2026-12-10 | 5/5 | 0.142 | 0.0145 | 71 | 71 | 0 | 0.046 | 0.0006 | 0.001 | 6 | 1.33 | 1.28 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.141 | 0.0144 | 71 | 71 | 0 | 0.043 | 0.0006 | 0.001 | 6 | 1.32 | 1.28 |
| `287be7d` | 2026-12-10 | 3/3 | 0.141 | 0.0143 | 71 | 71 | 0 | 0.043 | 0.0006 | 0.001 | 6 | 1.32 | 1.28 |
| `69c938b` | 2026-12-15 | 5/5 | 0.14 | 0.0139 | 71 | 71 | 0 | 0.042 | 0.0006 | 0.001 | 6 | 1.33 | 1.28 |
| `eed76db` | 2026-12-15 | 3/3 | 0.14 | 0.0139 | 71 | 71 | 0 | 0.04 | 0.0006 | 0.001 | 6 | 1.32 | 1.28 |
| `7770bef` | 2026-12-15 | 5/5 | 0.148 | 0.0142 | 77 | 77 | 0 | 0.031 | 0.0004 | 0.001 | 6 | 1.35 | 1.28 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.148 | 0.0145 | 77 | 77 | 0 | 0.04 | 0.0005 | 0.001 | 6 | 1.34 | 1.28 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.147 | 0.0145 | 77 | 77 | 0 | 0.044 | 0.0006 | 0.001 | 6 | 1.34 | 1.28 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.15 | 0.0149 | 77 | 77 | 0 | 0.05 | 0.0006 | 0.001 | 6 | 1.37 | 1.31 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.158 | 0.015 | 89 | 89 | 0 | 0.045 | 0.0005 | 0.001 | 12 | 1.39 | 1.32 |
| `de79529` | 2026-12-20 | 3/3 | 0.158 | 0.015 | 89 | 89 | 0 | 0.045 | 0.0005 | 0.001 | 12 | 1.39 | 1.32 |

### `test_ac3_008_bloques_invalidos_o_manipulados`

| Campo | Valor |
| --- | --- |
| Salud | 70/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 78208b6 (2026-10-05 10:33:21) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC3-008] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC3: Contenido de la solicitud de reserva |
| Descripción del criterio | La solicitud de reserva debe considerar: bloques solicitados, motivo, requerimientos, área académica, cantidad de personas y prioridad de la solicitud. El motivo es obligatorio, de hasta 300 caracteres; los requerimientos son opcionales, de hasta 500. La prioridad de la solicitud es la de su área académica (US-05): el solicitante no la elige. |
| Descripción del caso de prueba | Bloques inválidos o manipulados en el envío (impedir que se registren bloques inexistentes, desactivados, de otro día de la semana, bloqueados o ya reservados mediante identificadores alterados) |
| Nota | Con la selección manipulada, el paso 1 responde con un solo mensaje para cualquier bloque que no se puede pedir; el id no numérico tiene su propio mensaje.<br><br>Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De los avisos de US-03 (`da01bef`) y de los bloques por área de US-05 (`7770bef`) vienen `consultas_db` +27, `consultas_lectura` +27, `memoria_peak_mb` +1486 KB, `memoria_final_mb` +77 KB, que no son de US-02. Las etiquetas `consultas_db:sum_70`, `consultas_lectura:sum_70`, `memoria_peak_mb:sum_90`, `memoria_final_mb:sum_40` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.<br><br>Costo explicado: `consultas_lectura` +7 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.309 | 0.174 | 0.233 | 0.223 | 0.233 | Mediana | 0.309 | 72 |
| Verificación | 0.0338 | 0.0294 | 0.0304 | 0.0317 | 0.0304 | Mediana | 0.0346 | 100 |
| Consultas DB | 232 | 128 | 177 | 166 | 177 | Mediana | 232 | 38 |
| Lectura | 231 | 127 | 176 | 165 | 176 | Mediana | 231 | 38 |
| Escritura | 1 | 1 | 1 | 1 | 1 | Mediana | 1 | 100 |
| T. DB total | 0.12 | 0.062 | 0.088 | 0.0863 | 0.088 | Mediana | 0.12 | 86 |
| T. DB prom. | 0.0005 | 0.0004 | 0.0005 | 0.000511 | 0.0005 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 93 | 46 | 59 | 57.3 | ≤2 | Absoluta | 93 | 0 |
| Mem. peak | 2.67 | 1.05 | 1.18 | 1.35 | 1.18 | Mediana | 2.67 | 0 |
| Mem. final | 1.06 | 0.84 | 0.973 | 0.95 | 0.973 | Mediana | 1.06 | 67 |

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
| `78208b6` | 2026-10-05 | 5/5 | 0.178 | 0.0298 | 128 | 127 | 1 | 0.067 | 0.0005 | 0.001 | 46 | 1.05 | 0.841 |
| `124ae67` | 2026-10-05 | 5/5 | 0.178 | 0.0298 | 128 | 127 | 1 | 0.069 | 0.0005 | 0.001 | 46 | 1.05 | 0.842 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.176 | 0.0296 | 128 | 127 | 1 | 0.068 | 0.0005 | 0.001 | 46 | 1.05 | 0.84 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.174 | 0.0296 | 128 | 127 | 1 | 0.062 | 0.0005 | 0.001 | 46 | 1.05 | 0.843 |
| `c199a04` | 2026-10-05 | 3/3 | 0.174 | 0.0294 | 128 | 127 | 1 | 0.062 | 0.0005 | 0.001 | 46 | 1.05 | 0.842 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.174 | 0.0294 | 128 | 127 | 1 | 0.062 | 0.0005 | 0.001 | 46 | 1.05 | 0.843 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.177 | 0.0301 | 128 | 127 | 1 | 0.066 | 0.0005 | 0.001 | 46 | 1.06 | 0.858 |
| `528b490` | 2026-10-06 | 3/3 | 0.177 | 0.0301 | 128 | 127 | 1 | 0.066 | 0.0005 | 0.001 | 46 | 1.07 | 0.86 |
| `45106e9` | 2026-10-09 | 3/3 | 0.177 | 0.0299 | 128 | 127 | 1 | 0.066 | 0.0005 | 0.001 | 46 | 1.06 | 0.858 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.177 | 0.0299 | 128 | 127 | 1 | 0.066 | 0.0005 | 0.001 | 46 | 1.07 | 0.859 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.177 | 0.0299 | 128 | 127 | 1 | 0.065 | 0.0005 | 0.001 | 46 | 1.06 | 0.858 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.176 | 0.0299 | 128 | 127 | 1 | 0.064 | 0.0005 | 0.001 | 46 | 1.07 | 0.859 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.176 | 0.0299 | 128 | 127 | 1 | 0.064 | 0.0005 | 0.001 | 46 | 1.06 | 0.857 |
| `94b675a` | 2026-10-09 | 5/5 | 0.177 | 0.0303 | 128 | 127 | 1 | 0.066 | 0.0005 | 0.001 | 46 | 1.06 | 0.857 |
| `2865189` | 2026-10-20 | 5/5 | 0.195 | 0.0304 | 143 | 142 | 1 | 0.075 | 0.0005 | 0.001 | 53 | 1.11 | 0.901 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.196 | 0.03 | 143 | 142 | 1 | 0.085 | 0.0006 | 0.001 | 53 | 1.11 | 0.901 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.212 | 0.0301 | 163 | 162 | 1 | 0.083 | 0.0005 | 0.001 | 59 | 1.12 | 0.908 |
| `da01bef` | 2026-11-02 | 5/5 | 0.227 | 0.0302 | 170 | 169 | 1 | 0.073 | 0.0004 | 0.001 | 59 | 1.16 | 0.948 |
| `29a9106` | 2026-11-02 | 5/5 | 0.23 | 0.0298 | 177 | 176 | 1 | 0.088 | 0.0005 | 0.001 | 59 | 1.16 | 0.953 |
| `48375c8` | 2026-11-02 | 3/3 | 0.23 | 0.0298 | 177 | 176 | 1 | 0.088 | 0.0005 | 0.001 | 59 | 1.16 | 0.953 |
| `b906a21` | 2026-11-02 | 3/3 | 0.23 | 0.0298 | 177 | 176 | 1 | 0.088 | 0.0005 | 0.001 | 59 | 1.17 | 0.955 |
| `b706282` | 2026-11-02 | 5/5 | 0.234 | 0.0301 | 177 | 176 | 1 | 0.091 | 0.0005 | 0.001 | 59 | 1.17 | 0.957 |
| `e61af05` | 2026-11-03 | 5/5 | 0.232 | 0.0305 | 177 | 176 | 1 | 0.086 | 0.0005 | 0.001 | 59 | 1.2 | 0.99 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.237 | 0.0309 | 177 | 176 | 1 | 0.098 | 0.0006 | 0.001 | 59 | 1.2 | 0.99 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.236 | 0.031 | 177 | 176 | 1 | 0.082 | 0.0005 | 0.001 | 59 | 1.2 | 0.992 |
| `561bba1` | 2026-11-09 | 5/5 | 0.235 | 0.0311 | 177 | 176 | 1 | 0.091 | 0.0005 | 0.001 | 59 | 1.2 | 0.993 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.242 | 0.0342 | 184 | 183 | 1 | 0.096 | 0.0005 | 0.001 | 59 | 1.23 | 1.01 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.244 | 0.0338 | 184 | 183 | 1 | 0.106 | 0.0006 | 0.001 | 59 | 1.23 | 1.01 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.242 | 0.0343 | 184 | 183 | 1 | 0.098 | 0.0005 | 0.001 | 59 | 1.23 | 1.01 |
| `725d165` | 2026-11-10 | 3/3 | 0.242 | 0.0341 | 184 | 183 | 1 | 0.098 | 0.0005 | 0.001 | 59 | 1.23 | 1.01 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.238 | 0.0344 | 184 | 183 | 1 | 0.091 | 0.0005 | 0.001 | 59 | 1.23 | 1.02 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.24 | 0.0342 | 184 | 183 | 1 | 0.096 | 0.0005 | 0.001 | 59 | 1.23 | 1.01 |
| `50acfac` | 2026-11-23 | 3/3 | 0.24 | 0.0341 | 184 | 183 | 1 | 0.096 | 0.0005 | 0.001 | 59 | 1.23 | 1.02 |
| `63c714a` | 2026-12-10 | 5/5 | 0.242 | 0.0341 | 184 | 183 | 1 | 0.098 | 0.0005 | 0.001 | 59 | 1.23 | 1.01 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.24 | 0.0346 | 184 | 183 | 1 | 0.093 | 0.0005 | 0.001 | 59 | 1.23 | 1.01 |
| `287be7d` | 2026-12-10 | 3/3 | 0.24 | 0.0344 | 184 | 183 | 1 | 0.093 | 0.0005 | 0.001 | 59 | 1.23 | 1.01 |
| `69c938b` | 2026-12-15 | 5/5 | 0.24 | 0.0335 | 184 | 183 | 1 | 0.093 | 0.0005 | 0.001 | 59 | 1.23 | 1.02 |
| `eed76db` | 2026-12-15 | 3/3 | 0.24 | 0.0335 | 184 | 183 | 1 | 0.093 | 0.0005 | 0.001 | 59 | 1.23 | 1.01 |
| `7770bef` | 2026-12-15 | 5/5 | 0.288 | 0.034 | 204 | 203 | 1 | 0.118 | 0.0006 | 0.001 | 72 | 2.63 | 1.03 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.286 | 0.0337 | 204 | 203 | 1 | 0.115 | 0.0006 | 0.001 | 72 | 2.63 | 1.03 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.287 | 0.0339 | 204 | 203 | 1 | 0.118 | 0.0006 | 0.001 | 72 | 2.63 | 1.03 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.294 | 0.034 | 211 | 210 | 1 | 0.116 | 0.0005 | 0.001 | 72 | 2.64 | 1.04 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.309 | 0.0338 | 232 | 231 | 1 | 0.12 | 0.0005 | 0.001 | 93 | 2.67 | 1.06 |
| `de79529` | 2026-12-20 | 3/3 | 0.309 | 0.0338 | 232 | 231 | 1 | 0.12 | 0.0005 | 0.001 | 93 | 2.67 | 1.06 |

### `test_ac3_009_prioridad_de_la_solicitud`

| Campo | Valor |
| --- | --- |
| Salud | 89/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 124ae67 (2026-10-05 11:41:08) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC3-009] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC3: Contenido de la solicitud de reserva |
| Descripción del criterio | La solicitud de reserva debe considerar: bloques solicitados, motivo, requerimientos, área académica, cantidad de personas y prioridad de la solicitud. El motivo es obligatorio, de hasta 300 caracteres; los requerimientos son opcionales, de hasta 500. La prioridad de la solicitud es la de su área académica (US-05): el solicitante no la elige. |
| Descripción del caso de prueba | Prioridad de la solicitud (verificar que cada solicitud queda asociada a la prioridad que le corresponde según su área académica y que esa prioridad llega al validador para ordenar las solicitudes en competencia) |
| Nota | El envío va en el Setup porque el criterio es lo que ve la otra pantalla: la Ejecución mide solo esa consulta, y el registro de la solicitud lo miden AC5-001 y AC10-003.<br><br>Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De los bloques por área de US-05 (`7770bef`) vienen `consultas_db` +5, `consultas_lectura` +5, `memoria_peak_mb` +83 KB, que no son de US-02. Las etiquetas `consultas_db:sum_40`, `consultas_lectura:sum_40`, `memoria_peak_mb:sum_50` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.<br><br>La otra pantalla es el panel del validador (US-07): un cambio de ese panel cambia también las métricas de este caso. Si baja su salud sin cambios de US-02, corresponde un ajuste `sum` sobre la métrica afectada, con su motivo aquí.<br><br>Costo explicado: `consultas_lectura` +8 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011) y +1 en `63c714a` (el bloqueo de la cuenta al enviar, que impide que una sanción y un envío se crucen). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.028 | 0.0168 | 0.0248 | 0.0235 | 0.0248 | Mediana | 0.028 | 100 |
| Verificación | 0.0019 | 0.0017 | 0.0018 | 0.0018 | 0.0018 | Mediana | 0.0019 | 100 |
| Consultas DB | 15 | 9 | 14 | 12.9 | 14 | Mediana | 15 | 86 |
| Lectura | 15 | 9 | 14 | 12.9 | 14 | Mediana | 15 | 86 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.012 | 0.004 | 0.01 | 0.00926 | 0.01 | Mediana | 0.012 | 100 |
| T. DB prom. | 0.0008 | 0.0004 | 0.0007 | 0.000712 | 0.0007 | Mediana | 0.0009 | 100 |
| Consulta lenta | 0.002 | 0.001 | 0.002 | 0.00188 | 0.002 | Mediana | 0.002 | 100 |
| Duplicadas (abs.) | 1 | 0 | 1 | 0.651 | ≤2 | Absoluta | 1 | 100 |
| Mem. peak | 0.538 | 0.365 | 0.445 | 0.447 | 0.445 | Mediana | 0.538 | 24 |
| Mem. final | 0.21 | 0.143 | 0.201 | 0.192 | 0.201 | Mediana | 0.21 | 98 |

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
| `dc057b4` | 2026-10-04 | 0/5 | 0.0108 | 0.0004 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.33 | 0.0998 |
| `23d383d` | 2026-10-04 | 0/5 | 0.0111 | 0.0004 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.329 | 0.0994 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0.0106 | 0.0004 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.329 | 0.0994 |
| `78208b6` | 2026-10-05 | 0/5 | 0.0116 | 0.0019 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.333 | 0.124 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0169 | 0.0018 | 9 | 9 | 0 | 0.005 | 0.0006 | 0.001 | 0 | 0.365 | 0.143 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.017 | 0.0018 | 9 | 9 | 0 | 0.004 | 0.0004 | 0.001 | 0 | 0.37 | 0.144 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0169 | 0.0018 | 9 | 9 | 0 | 0.005 | 0.0006 | 0.001 | 0 | 0.37 | 0.144 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0169 | 0.0018 | 9 | 9 | 0 | 0.005 | 0.0006 | 0.001 | 0 | 0.37 | 0.144 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0168 | 0.0018 | 9 | 9 | 0 | 0.005 | 0.0006 | 0.001 | 0 | 0.37 | 0.144 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0211 | 0.0018 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.436 | 0.186 |
| `528b490` | 2026-10-06 | 3/3 | 0.0211 | 0.0018 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.436 | 0.186 |
| `45106e9` | 2026-10-09 | 3/3 | 0.0211 | 0.0018 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.437 | 0.187 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0211 | 0.0018 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.437 | 0.187 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0211 | 0.0017 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.437 | 0.187 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0211 | 0.0017 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.436 | 0.186 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0211 | 0.0017 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.437 | 0.188 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0213 | 0.0018 | 11 | 11 | 0 | 0.008 | 0.0007 | 0.002 | 0 | 0.437 | 0.188 |
| `2865189` | 2026-10-20 | 5/5 | 0.0213 | 0.0017 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.432 | 0.182 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0212 | 0.0017 | 11 | 11 | 0 | 0.01 | 0.0009 | 0.002 | 0 | 0.432 | 0.183 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0234 | 0.0017 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.426 | 0.192 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0242 | 0.0018 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.431 | 0.195 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0241 | 0.0018 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.435 | 0.196 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0241 | 0.0018 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.434 | 0.195 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0241 | 0.0018 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.434 | 0.195 |
| `b706282` | 2026-11-02 | 5/5 | 0.0247 | 0.0018 | 14 | 14 | 0 | 0.009 | 0.0006 | 0.002 | 1 | 0.436 | 0.197 |
| `e61af05` | 2026-11-03 | 5/5 | 0.0249 | 0.0017 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 0.448 | 0.204 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0248 | 0.0018 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.445 | 0.201 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0251 | 0.0018 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.448 | 0.203 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0257 | 0.0019 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.447 | 0.202 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0252 | 0.0019 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.447 | 0.202 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0249 | 0.0018 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.448 | 0.203 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0252 | 0.0018 | 14 | 14 | 0 | 0.005 | 0.0004 | 0.002 | 1 | 0.459 | 0.206 |
| `725d165` | 2026-11-10 | 3/3 | 0.0252 | 0.0018 | 14 | 14 | 0 | 0.005 | 0.0004 | 0.002 | 1 | 0.456 | 0.203 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0255 | 0.0017 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 0.455 | 0.203 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0256 | 0.0018 | 14 | 14 | 0 | 0.012 | 0.0009 | 0.002 | 1 | 0.456 | 0.203 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0256 | 0.0018 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.458 | 0.205 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0254 | 0.0019 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 0.456 | 0.203 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0256 | 0.0018 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.456 | 0.203 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0256 | 0.0018 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.456 | 0.204 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0252 | 0.0019 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.458 | 0.206 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0252 | 0.0018 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.457 | 0.204 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0275 | 0.0018 | 15 | 15 | 0 | 0.012 | 0.0008 | 0.002 | 1 | 0.528 | 0.204 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0276 | 0.0018 | 15 | 15 | 0 | 0.012 | 0.0008 | 0.002 | 1 | 0.529 | 0.205 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0279 | 0.0019 | 15 | 15 | 0 | 0.011 | 0.0007 | 0.002 | 1 | 0.529 | 0.205 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0274 | 0.0018 | 15 | 15 | 0 | 0.011 | 0.0007 | 0.002 | 1 | 0.528 | 0.204 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.028 | 0.0019 | 15 | 15 | 0 | 0.012 | 0.0008 | 0.002 | 1 | 0.538 | 0.21 |
| `de79529` | 2026-12-20 | 3/3 | 0.028 | 0.0019 | 15 | 15 | 0 | 0.012 | 0.0008 | 0.002 | 1 | 0.538 | 0.21 |

### `test_ac3_010_resumen_previo_coherente_con_lo_registrado`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 5f55e1f (2026-12-20 02:52:41) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC3-010] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC3: Contenido de la solicitud de reserva |
| Descripción del criterio | La solicitud de reserva debe considerar: bloques solicitados, motivo, requerimientos, área académica, cantidad de personas y prioridad de la solicitud. El motivo es obligatorio, de hasta 300 caracteres; los requerimientos son opcionales, de hasta 500. La prioridad de la solicitud es la de su área académica (US-05): el solicitante no la elige. |
| Descripción del caso de prueba | Resumen previo al envío coherente con lo registrado (asegurar que la revisión final muestra exactamente los datos que luego quedan guardados, sin omitir ni alterar ninguno) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0851 | 0.0777 | 0.0851 | 0.0826 | 0.0851 | Mediana | 0.0851 | 100 |
| Verificación | 0.0038 | 0.0038 | 0.0039 | 0.00387 | 0.0039 | Mediana | 0.0039 | 100 |
| Consultas DB | 76 | 66 | 76 | 72.7 | 76 | Mediana | 76 | 100 |
| Lectura | 71 | 61 | 71 | 67.7 | 71 | Mediana | 71 | 100 |
| Escritura | 5 | 5 | 5 | 5 | 5 | Mediana | 5 | 100 |
| T. DB total | 0.031 | 0.031 | 0.031 | 0.033 | 0.031 | Mediana | 0.037 | 100 |
| T. DB prom. | 0.0004 | 0.0004 | 0.0004 | 0.000467 | 0.0004 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 30 | 22 | 30 | 27.3 | ≤2 | Absoluta | 30 | 0 |
| Mem. peak | 0.646 | 0.63 | 0.646 | 0.641 | 0.646 | Mediana | 0.646 | 100 |
| Mem. final | 0.287 | 0.273 | 0.287 | 0.282 | 0.287 | Mediana | 0.287 | 100 |

#### Observaciones QA

| Prioridad | Comentario |
| --- | --- |
| Alta | Defecto real desde `f6ba198` hasta hoy: el resumen previo al envío no muestra los requerimientos. Un envío armado con `observaciones="Micrófono de solapa"` avanza, el resumen no lo muestra y la solicitud lo guarda.<br>Causa: la ficha del resumen del paso 3 en `solicitar.html` no incluye las observaciones.<br>Corrección: agregar los requerimientos a la ficha del resumen, junto al motivo, con la misma corrección de AC3-001.<br>Impacto: el solicitante confirma una solicitud sin ver uno de los datos que se guardan. |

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
| `dc057b4` | 2026-10-04 | 0/5 | 0.0434 | 0.0007 | 41 | 36 | 5 | 0.011 | 0.0003 | 0.001 | 9 | 0.55 | 0.203 |
| `23d383d` | 2026-10-04 | 0/5 | 0.0439 | 0.0006 | 41 | 36 | 5 | 0.013 | 0.0003 | 0.001 | 9 | 0.55 | 0.204 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0.0444 | 0.0007 | 41 | 36 | 5 | 0.012 | 0.0003 | 0.001 | 9 | 0.548 | 0.202 |
| `78208b6` | 2026-10-05 | 0/5 | 0.0374 | 0.0007 | 34 | 29 | 5 | 0.008 | 0.0002 | 0.001 | 6 | 0.523 | 0.192 |
| `124ae67` | 2026-10-05 | 0/5 | 0.0367 | 0.0007 | 34 | 29 | 5 | 0.008 | 0.0002 | 0.001 | 6 | 0.524 | 0.192 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.0379 | 0.0007 | 34 | 29 | 5 | 0.01 | 0.0003 | 0.001 | 6 | 0.523 | 0.192 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.0384 | 0.0007 | 34 | 29 | 5 | 0.013 | 0.0004 | 0.001 | 6 | 0.524 | 0.192 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0397 | 0.0007 | 34 | 29 | 5 | 0.019 | 0.0006 | 0.001 | 6 | 0.524 | 0.192 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0391 | 0.0007 | 34 | 29 | 5 | 0.014 | 0.0004 | 0.001 | 6 | 0.523 | 0.191 |
| `09db5d1` | 2026-10-06 | 0/5 | 0.0385 | 0.0007 | 34 | 29 | 5 | 0.009 | 0.0003 | 0.001 | 6 | 0.53 | 0.197 |
| `528b490` | 2026-10-06 | 0/2 | 0.0413 | 0.0007 | 34 | 29 | 5 | 0.013 | 0.0004 | 0.001 | 6 | 0.53 | 0.198 |
| `45106e9` | 2026-10-09 | 0/5 | 0.0373 | 0.0007 | 34 | 29 | 5 | 0.009 | 0.0003 | 0.001 | 6 | 0.53 | 0.198 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0385 | 0.0007 | 34 | 29 | 5 | 0.013 | 0.0004 | 0.001 | 6 | 0.531 | 0.199 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0.0396 | 0.0007 | 34 | 29 | 5 | 0.013 | 0.0004 | 0.001 | 6 | 0.53 | 0.198 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.039 | 0.0007 | 34 | 29 | 5 | 0.013 | 0.0004 | 0.001 | 6 | 0.53 | 0.198 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.0386 | 0.0007 | 34 | 29 | 5 | 0.013 | 0.0004 | 0.001 | 6 | 0.53 | 0.197 |
| `94b675a` | 2026-10-09 | 0/5 | 0.0391 | 0.0007 | 34 | 29 | 5 | 0.009 | 0.0003 | 0.001 | 6 | 0.53 | 0.198 |
| `2865189` | 2026-10-20 | 0/5 | 0.0441 | 0.0007 | 38 | 33 | 5 | 0.013 | 0.0003 | 0.001 | 8 | 0.538 | 0.205 |
| `0036d3b` | 2026-10-30 | 0/5 | 0.0433 | 0.0007 | 38 | 33 | 5 | 0.011 | 0.0003 | 0.001 | 8 | 0.54 | 0.207 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0488 | 0.0007 | 42 | 37 | 5 | 0.016 | 0.0004 | 0.001 | 11 | 0.549 | 0.212 |
| `da01bef` | 2026-11-02 | 0/5 | 0.0526 | 0.0007 | 43 | 38 | 5 | 0.019 | 0.0004 | 0.001 | 11 | 0.57 | 0.233 |
| `29a9106` | 2026-11-02 | 0/5 | 0.0522 | 0.0007 | 43 | 38 | 5 | 0.016 | 0.0004 | 0.001 | 11 | 0.569 | 0.232 |
| `48375c8` | 2026-11-02 | 0/5 | 0.0508 | 0.0007 | 43 | 38 | 5 | 0.012 | 0.0003 | 0.001 | 11 | 0.569 | 0.232 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0528 | 0.0007 | 43 | 38 | 5 | 0.023 | 0.0005 | 0.001 | 11 | 0.569 | 0.232 |
| `b706282` | 2026-11-02 | 0/5 | 0.052 | 0.0007 | 43 | 38 | 5 | 0.018 | 0.0004 | 0.001 | 11 | 0.569 | 0.232 |
| `e61af05` | 2026-11-03 | 0/5 | 0.0527 | 0.0007 | 43 | 38 | 5 | 0.019 | 0.0004 | 0.001 | 11 | 0.58 | 0.243 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0.0523 | 0.0007 | 43 | 38 | 5 | 0.02 | 0.0005 | 0.001 | 11 | 0.578 | 0.241 |
| `be6edc7` | 2026-11-09 | 0/5 | 0.0535 | 0.0007 | 43 | 38 | 5 | 0.023 | 0.0005 | 0.001 | 11 | 0.579 | 0.243 |
| `561bba1` | 2026-11-09 | 0/5 | 0.0523 | 0.0007 | 43 | 38 | 5 | 0.018 | 0.0004 | 0.001 | 11 | 0.581 | 0.244 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0.0706 | 0.0005 | 58 | 53 | 5 | 0.026 | 0.0004 | 0.001 | 19 | 0.6 | 0.259 |
| `72ac1e6` | 2026-11-10 | 0/5 | 0.0705 | 0.0005 | 58 | 53 | 5 | 0.031 | 0.0005 | 0.001 | 19 | 0.6 | 0.259 |
| `0190b2b` | 2026-11-10 | 0/5 | 0.0711 | 0.0005 | 58 | 53 | 5 | 0.03 | 0.0005 | 0.001 | 19 | 0.604 | 0.262 |
| `725d165` | 2026-11-10 | 0/2 | 0.0714 | 0.0005 | 58 | 53 | 5 | 0.031 | 0.0005 | 0.001 | 19 | 0.604 | 0.263 |
| `9d2b77c` | 2026-11-10 | 0/5 | 0.069 | 0.0005 | 58 | 53 | 5 | 0.026 | 0.0004 | 0.001 | 19 | 0.603 | 0.262 |
| `fe9d8f1` | 2026-11-23 | 0/5 | 0.0696 | 0.0005 | 58 | 53 | 5 | 0.029 | 0.0005 | 0.001 | 19 | 0.604 | 0.263 |
| `50acfac` | 2026-11-23 | 0/2 | 0.0693 | 0.0005 | 58 | 53 | 5 | 0.034 | 0.0006 | 0.001 | 19 | 0.603 | 0.262 |
| `63c714a` | 2026-12-10 | 0/5 | 0.0701 | 0.0005 | 59 | 54 | 5 | 0.031 | 0.0005 | 0.001 | 19 | 0.608 | 0.267 |
| `e6f50ac` | 2026-12-10 | 0/5 | 0.0709 | 0.0005 | 59 | 54 | 5 | 0.034 | 0.0006 | 0.001 | 19 | 0.606 | 0.265 |
| `287be7d` | 2026-12-10 | 0/5 | 0.0704 | 0.0005 | 59 | 54 | 5 | 0.033 | 0.0006 | 0.001 | 19 | 0.607 | 0.266 |
| `69c938b` | 2026-12-15 | 0/5 | 0.0707 | 0.0005 | 59 | 54 | 5 | 0.03 | 0.0005 | 0.001 | 19 | 0.607 | 0.266 |
| `eed76db` | 2026-12-15 | 0/2 | 0.0713 | 0.0005 | 59 | 54 | 5 | 0.036 | 0.0006 | 0.001 | 19 | 0.606 | 0.265 |
| `7770bef` | 2026-12-15 | 0/5 | 0.0772 | 0.0005 | 66 | 61 | 5 | 0.035 | 0.0005 | 0.001 | 22 | 0.629 | 0.272 |
| `d9c19fc` | 2026-12-15 | 0/5 | 0.0763 | 0.0005 | 66 | 61 | 5 | 0.032 | 0.0005 | 0.001 | 22 | 0.629 | 0.272 |
| `0ee34aa` | 2026-12-20 | 0/5 | 0.0766 | 0.0005 | 66 | 61 | 5 | 0.037 | 0.0006 | 0.001 | 22 | 0.628 | 0.271 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0777 | 0.0039 | 66 | 61 | 5 | 0.037 | 0.0006 | 0.001 | 22 | 0.63 | 0.273 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0851 | 0.0039 | 76 | 71 | 5 | 0.031 | 0.0004 | 0.001 | 30 | 0.646 | 0.287 |
| `de79529` | 2026-12-20 | 3/3 | 0.0851 | 0.0038 | 76 | 71 | 5 | 0.031 | 0.0004 | 0.001 | 30 | 0.646 | 0.287 |

### `test_ac3_011_vigencia_del_horario_al_enviar`

| Campo | Valor |
| --- | --- |
| Salud | 79/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | d7a12ff (2026-11-09 11:22:56) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC3-011] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC3: Contenido de la solicitud de reserva |
| Descripción del criterio | La solicitud de reserva debe considerar: bloques solicitados, motivo, requerimientos, área académica, cantidad de personas y prioridad de la solicitud. El motivo es obligatorio, de hasta 300 caracteres; los requerimientos son opcionales, de hasta 500. La prioridad de la solicitud es la de su área académica (US-05): el solicitante no la elige. |
| Descripción del caso de prueba | Vigencia del horario elegido al momento de enviar (garantizar que si el bloque se reserva, se bloquea o sale de la jornada mientras se completa el asistente, el envío se rechaza y se devuelve al usuario a elegir horario) |
| Nota | El cambio de vigencia (reserva aceptada de otro y bloqueo de la Oficina) se simula en base de datos entre el paso 2 y el envío.<br><br>Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De los bloques por área de US-05 (`7770bef`) vienen `consultas_db` +6, `consultas_lectura` +6, `memoria_peak_mb` +298 KB, que no son de US-02. Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.109 | 0.0899 | 0.091 | 0.0955 | 0.091 | Mediana | 0.109 | 91 |
| Verificación | 0.0117 | 0.0114 | 0.0117 | 0.0117 | 0.0117 | Mediana | 0.0118 | 100 |
| Consultas DB | 85 | 69 | 69 | 72.2 | 69 | Mediana | 85 | 54 |
| Lectura | 83 | 67 | 67 | 70.2 | 67 | Mediana | 83 | 52 |
| Escritura | 2 | 2 | 2 | 2 | 2 | Mediana | 2 | 100 |
| T. DB total | 0.04 | 0.033 | 0.037 | 0.0376 | 0.037 | Mediana | 0.044 | 100 |
| T. DB prom. | 0.0005 | 0.0005 | 0.0005 | 0.000528 | 0.0005 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 16 | 8 | 8 | 9.33 | ≤2 | Absoluta | 16 | 0 |
| Mem. peak | 0.773 | 0.461 | 0.464 | 0.563 | 0.464 | Mediana | 0.773 | 0 |
| Mem. final | 0.411 | 0.393 | 0.396 | 0.398 | 0.396 | Mediana | 0.411 | 92 |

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
| `78208b6` | 2026-10-05 | 0/5 | 0.0636 | 0.003 | 49 | 44 | 5 | 0.015 | 0.0003 | 0.001 | 4 | 0.749 | 0.437 |
| `124ae67` | 2026-10-05 | 0/5 | 0.0657 | 0.0031 | 49 | 44 | 5 | 0.019 | 0.0004 | 0.001 | 4 | 0.75 | 0.437 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.0644 | 0.003 | 49 | 44 | 5 | 0.014 | 0.0003 | 0.001 | 4 | 0.752 | 0.438 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.064 | 0.0031 | 49 | 44 | 5 | 0.013 | 0.0003 | 0.001 | 4 | 0.751 | 0.437 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0652 | 0.003 | 49 | 44 | 5 | 0.02 | 0.0004 | 0.001 | 4 | 0.751 | 0.437 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0646 | 0.0032 | 49 | 44 | 5 | 0.014 | 0.0003 | 0.001 | 4 | 0.752 | 0.438 |
| `09db5d1` | 2026-10-06 | 0/5 | 0.0642 | 0.0031 | 49 | 44 | 5 | 0.015 | 0.0003 | 0.001 | 4 | 0.76 | 0.446 |
| `528b490` | 2026-10-06 | 0/2 | 0.0675 | 0.0033 | 49 | 44 | 5 | 0.017 | 0.0003 | 0.001 | 4 | 0.76 | 0.446 |
| `45106e9` | 2026-10-09 | 0/5 | 0.0642 | 0.0029 | 49 | 44 | 5 | 0.014 | 0.0003 | 0.001 | 4 | 0.759 | 0.446 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0647 | 0.0031 | 49 | 44 | 5 | 0.018 | 0.0004 | 0.001 | 4 | 0.759 | 0.445 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0.0655 | 0.0031 | 49 | 44 | 5 | 0.016 | 0.0003 | 0.001 | 4 | 0.759 | 0.445 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.0659 | 0.0031 | 49 | 44 | 5 | 0.02 | 0.0004 | 0.001 | 4 | 0.76 | 0.446 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.0628 | 0.0032 | 49 | 44 | 5 | 0.014 | 0.0003 | 0.001 | 4 | 0.759 | 0.445 |
| `94b675a` | 2026-10-09 | 0/5 | 0.0641 | 0.0031 | 49 | 44 | 5 | 0.017 | 0.0003 | 0.001 | 4 | 0.759 | 0.445 |
| `2865189` | 2026-10-20 | 0/5 | 0.0771 | 0.0031 | 58 | 53 | 5 | 0.023 | 0.0004 | 0.001 | 8 | 0.78 | 0.463 |
| `0036d3b` | 2026-10-30 | 0/5 | 0.0768 | 0.003 | 58 | 53 | 5 | 0.023 | 0.0004 | 0.001 | 8 | 0.78 | 0.463 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0724 | 0.0014 | 47 | 45 | 2 | 0.015 | 0.0003 | 0.001 | 8 | 0.602 | 0.544 |
| `da01bef` | 2026-11-02 | 0/5 | 0.0807 | 0.0013 | 51 | 49 | 2 | 0.02 | 0.0004 | 0.001 | 8 | 0.634 | 0.576 |
| `29a9106` | 2026-11-02 | 0/5 | 0.0809 | 0.0014 | 51 | 49 | 2 | 0.018 | 0.0004 | 0.001 | 8 | 0.631 | 0.573 |
| `48375c8` | 2026-11-02 | 0/5 | 0.0799 | 0.0014 | 51 | 49 | 2 | 0.018 | 0.0004 | 0.001 | 8 | 0.632 | 0.574 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0788 | 0.0015 | 51 | 49 | 2 | 0.016 | 0.0003 | 0.001 | 8 | 0.632 | 0.574 |
| `b706282` | 2026-11-02 | 0/5 | 0.081 | 0.0013 | 51 | 49 | 2 | 0.023 | 0.0005 | 0.001 | 8 | 0.633 | 0.575 |
| `e61af05` | 2026-11-03 | 0/5 | 0.081 | 0.0013 | 51 | 49 | 2 | 0.022 | 0.0004 | 0.001 | 8 | 0.654 | 0.595 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0.0812 | 0.0014 | 51 | 49 | 2 | 0.021 | 0.0004 | 0.001 | 8 | 0.653 | 0.593 |
| `be6edc7` | 2026-11-09 | 0/5 | 0.0811 | 0.0013 | 51 | 49 | 2 | 0.015 | 0.0003 | 0.001 | 8 | 0.654 | 0.594 |
| `561bba1` | 2026-11-09 | 0/5 | 0.0826 | 0.0014 | 51 | 49 | 2 | 0.021 | 0.0004 | 0.001 | 8 | 0.653 | 0.593 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0907 | 0.0116 | 69 | 67 | 2 | 0.038 | 0.0006 | 0.001 | 8 | 0.461 | 0.393 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.091 | 0.0116 | 69 | 67 | 2 | 0.035 | 0.0005 | 0.001 | 8 | 0.462 | 0.394 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0908 | 0.0118 | 69 | 67 | 2 | 0.035 | 0.0005 | 0.001 | 8 | 0.464 | 0.396 |
| `725d165` | 2026-11-10 | 3/3 | 0.0908 | 0.0118 | 69 | 67 | 2 | 0.035 | 0.0005 | 0.001 | 8 | 0.464 | 0.395 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0899 | 0.0118 | 69 | 67 | 2 | 0.034 | 0.0005 | 0.001 | 8 | 0.462 | 0.395 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0901 | 0.0117 | 69 | 67 | 2 | 0.036 | 0.0005 | 0.001 | 8 | 0.464 | 0.395 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0901 | 0.0117 | 69 | 67 | 2 | 0.036 | 0.0005 | 0.001 | 8 | 0.465 | 0.396 |
| `63c714a` | 2026-12-10 | 5/5 | 0.091 | 0.0117 | 69 | 67 | 2 | 0.036 | 0.0005 | 0.001 | 8 | 0.463 | 0.394 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0911 | 0.0118 | 69 | 67 | 2 | 0.038 | 0.0006 | 0.001 | 8 | 0.464 | 0.396 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0911 | 0.0118 | 69 | 67 | 2 | 0.038 | 0.0006 | 0.001 | 8 | 0.463 | 0.395 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0903 | 0.0114 | 69 | 67 | 2 | 0.033 | 0.0005 | 0.001 | 8 | 0.463 | 0.395 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0903 | 0.0114 | 69 | 67 | 2 | 0.033 | 0.0005 | 0.001 | 8 | 0.464 | 0.396 |
| `7770bef` | 2026-12-15 | 5/5 | 0.103 | 0.0118 | 75 | 73 | 2 | 0.043 | 0.0006 | 0.001 | 10 | 0.758 | 0.4 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.103 | 0.0117 | 75 | 73 | 2 | 0.044 | 0.0006 | 0.001 | 10 | 0.757 | 0.397 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.102 | 0.0118 | 75 | 73 | 2 | 0.04 | 0.0005 | 0.001 | 10 | 0.76 | 0.401 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.105 | 0.0117 | 77 | 75 | 2 | 0.042 | 0.0005 | 0.001 | 10 | 0.762 | 0.403 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.109 | 0.0117 | 85 | 83 | 2 | 0.04 | 0.0005 | 0.001 | 16 | 0.773 | 0.411 |
| `de79529` | 2026-12-20 | 3/3 | 0.109 | 0.0117 | 85 | 83 | 2 | 0.04 | 0.0005 | 0.001 | 16 | 0.773 | 0.411 |

### `test_ac3_012_secuencia_obligatoria_de_los_pasos`

| Campo | Valor |
| --- | --- |
| Salud | 78/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | dc057b4 (2026-10-04 18:47:15) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC3-012] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC3: Contenido de la solicitud de reserva |
| Descripción del criterio | La solicitud de reserva debe considerar: bloques solicitados, motivo, requerimientos, área académica, cantidad de personas y prioridad de la solicitud. El motivo es obligatorio, de hasta 300 caracteres; los requerimientos son opcionales, de hasta 500. La prioridad de la solicitud es la de su área académica (US-05): el solicitante no la elige. |
| Descripción del caso de prueba | Secuencia obligatoria de los pasos del asistente (impedir que se salte a pasos posteriores o se envíe la solicitud sin haber completado los anteriores, aun manipulando la dirección o el formulario) |
| Nota | Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De los avisos de US-03 (`da01bef`) y de los bloques por área de US-05 (`7770bef`) vienen `consultas_db` +7, `consultas_lectura` +7, `memoria_peak_mb` +366 KB, `memoria_final_mb` +73 KB, que no son de US-02. Las etiquetas `consultas_db:sum_50`, `consultas_lectura:sum_50`, `memoria_peak_mb:sum_90`, `memoria_final_mb:sum_60` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.<br><br>Costo explicado: `consultas_lectura` +3 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.12 | 0.0731 | 0.099 | 0.093 | 0.099 | Mediana | 0.12 | 89 |
| Verificación | 0.0085 | 0.0079 | 0.0083 | 0.00825 | 0.0083 | Mediana | 0.0086 | 100 |
| Consultas DB | 87 | 53 | 73 | 68.3 | 73 | Mediana | 87 | 62 |
| Lectura | 85 | 51 | 71 | 66.3 | 71 | Mediana | 85 | 61 |
| Escritura | 2 | 2 | 2 | 2 | 2 | Mediana | 2 | 100 |
| T. DB total | 0.05 | 0.015 | 0.037 | 0.0345 | 0.037 | Mediana | 0.051 | 100 |
| T. DB prom. | 0.0006 | 0.0002 | 0.0005 | 0.000509 | 0.0005 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 10 | 3 | 6 | 5.28 | ≤2 | Absoluta | 10 | 0 |
| Mem. peak | 1.28 | 0.847 | 0.926 | 0.949 | 0.926 | Mediana | 1.28 | 0 |
| Mem. final | 0.641 | 0.504 | 0.58 | 0.568 | 0.58 | Mediana | 0.641 | 64 |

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
| `dc057b4` | 2026-10-04 | 5/5 | 0.079 | 0.0083 | 70 | 68 | 2 | 0.028 | 0.0004 | 0.001 | 6 | 0.86 | 0.523 |
| `23d383d` | 2026-10-04 | 5/5 | 0.0777 | 0.0083 | 70 | 68 | 2 | 0.022 | 0.0003 | 0.001 | 6 | 0.859 | 0.521 |
| `b7b9a84` | 2026-10-04 | 5/5 | 0.0785 | 0.0082 | 70 | 68 | 2 | 0.015 | 0.0002 | 0.001 | 6 | 0.859 | 0.521 |
| `78208b6` | 2026-10-05 | 5/5 | 0.0732 | 0.0079 | 53 | 51 | 2 | 0.018 | 0.0003 | 0.001 | 3 | 0.847 | 0.504 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0741 | 0.008 | 53 | 51 | 2 | 0.025 | 0.0005 | 0.001 | 3 | 0.85 | 0.507 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0735 | 0.0079 | 53 | 51 | 2 | 0.026 | 0.0005 | 0.001 | 3 | 0.85 | 0.505 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0737 | 0.0079 | 53 | 51 | 2 | 0.024 | 0.0005 | 0.001 | 3 | 0.85 | 0.506 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0737 | 0.0079 | 53 | 51 | 2 | 0.024 | 0.0005 | 0.001 | 3 | 0.85 | 0.505 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0737 | 0.0079 | 53 | 51 | 2 | 0.024 | 0.0005 | 0.001 | 3 | 0.85 | 0.506 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0745 | 0.0081 | 53 | 51 | 2 | 0.025 | 0.0005 | 0.001 | 3 | 0.856 | 0.512 |
| `528b490` | 2026-10-06 | 3/3 | 0.0745 | 0.0081 | 53 | 51 | 2 | 0.025 | 0.0005 | 0.001 | 3 | 0.856 | 0.511 |
| `45106e9` | 2026-10-09 | 3/3 | 0.0745 | 0.0081 | 53 | 51 | 2 | 0.025 | 0.0005 | 0.001 | 3 | 0.857 | 0.513 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0745 | 0.0081 | 53 | 51 | 2 | 0.025 | 0.0005 | 0.001 | 3 | 0.857 | 0.513 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0745 | 0.0081 | 53 | 51 | 2 | 0.025 | 0.0005 | 0.001 | 3 | 0.857 | 0.513 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0745 | 0.008 | 53 | 51 | 2 | 0.025 | 0.0005 | 0.001 | 3 | 0.857 | 0.513 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0745 | 0.008 | 53 | 51 | 2 | 0.025 | 0.0005 | 0.001 | 3 | 0.855 | 0.511 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0731 | 0.0081 | 53 | 51 | 2 | 0.026 | 0.0005 | 0.001 | 3 | 0.856 | 0.512 |
| `2865189` | 2026-10-20 | 5/5 | 0.0864 | 0.008 | 63 | 61 | 2 | 0.033 | 0.0005 | 0.001 | 6 | 0.887 | 0.543 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0879 | 0.0081 | 63 | 61 | 2 | 0.035 | 0.0006 | 0.001 | 6 | 0.886 | 0.542 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0919 | 0.0081 | 67 | 65 | 2 | 0.039 | 0.0006 | 0.001 | 6 | 0.893 | 0.548 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0959 | 0.0081 | 70 | 68 | 2 | 0.032 | 0.0005 | 0.001 | 6 | 0.922 | 0.576 |
| `29a9106` | 2026-11-02 | 5/5 | 0.099 | 0.0081 | 73 | 71 | 2 | 0.042 | 0.0006 | 0.001 | 6 | 0.926 | 0.579 |
| `48375c8` | 2026-11-02 | 3/3 | 0.099 | 0.0081 | 73 | 71 | 2 | 0.042 | 0.0006 | 0.001 | 6 | 0.926 | 0.58 |
| `b906a21` | 2026-11-02 | 3/3 | 0.099 | 0.0081 | 73 | 71 | 2 | 0.036 | 0.0005 | 0.001 | 6 | 0.926 | 0.58 |
| `b706282` | 2026-11-02 | 5/5 | 0.099 | 0.0081 | 73 | 71 | 2 | 0.039 | 0.0005 | 0.001 | 6 | 0.928 | 0.582 |
| `e61af05` | 2026-11-03 | 5/5 | 0.101 | 0.0083 | 73 | 71 | 2 | 0.042 | 0.0006 | 0.001 | 6 | 0.942 | 0.597 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.1 | 0.0084 | 73 | 71 | 2 | 0.031 | 0.0004 | 0.001 | 6 | 0.941 | 0.597 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0997 | 0.0083 | 73 | 71 | 2 | 0.038 | 0.0005 | 0.001 | 6 | 0.942 | 0.597 |
| `561bba1` | 2026-11-09 | 5/5 | 0.1 | 0.0084 | 73 | 71 | 2 | 0.04 | 0.0005 | 0.001 | 6 | 0.943 | 0.597 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.105 | 0.0084 | 76 | 74 | 2 | 0.038 | 0.0005 | 0.001 | 6 | 0.95 | 0.603 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.104 | 0.0085 | 76 | 74 | 2 | 0.042 | 0.0006 | 0.001 | 6 | 0.949 | 0.604 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.103 | 0.0085 | 76 | 74 | 2 | 0.04 | 0.0005 | 0.001 | 6 | 0.951 | 0.605 |
| `725d165` | 2026-11-10 | 3/3 | 0.103 | 0.0085 | 76 | 74 | 2 | 0.04 | 0.0005 | 0.001 | 6 | 0.949 | 0.603 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.103 | 0.0086 | 76 | 74 | 2 | 0.04 | 0.0005 | 0.001 | 6 | 0.952 | 0.605 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.103 | 0.0086 | 76 | 74 | 2 | 0.037 | 0.0005 | 0.001 | 6 | 0.954 | 0.607 |
| `50acfac` | 2026-11-23 | 3/3 | 0.103 | 0.0086 | 76 | 74 | 2 | 0.037 | 0.0005 | 0.001 | 6 | 0.953 | 0.606 |
| `63c714a` | 2026-12-10 | 5/5 | 0.103 | 0.0086 | 76 | 74 | 2 | 0.039 | 0.0005 | 0.001 | 6 | 0.952 | 0.605 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.105 | 0.0086 | 76 | 74 | 2 | 0.046 | 0.0006 | 0.001 | 6 | 0.951 | 0.604 |
| `287be7d` | 2026-12-10 | 3/3 | 0.105 | 0.0085 | 76 | 74 | 2 | 0.046 | 0.0006 | 0.001 | 6 | 0.952 | 0.606 |
| `69c938b` | 2026-12-15 | 5/5 | 0.102 | 0.0083 | 76 | 74 | 2 | 0.04 | 0.0005 | 0.001 | 6 | 0.953 | 0.606 |
| `eed76db` | 2026-12-15 | 3/3 | 0.102 | 0.0083 | 76 | 74 | 2 | 0.04 | 0.0005 | 0.001 | 6 | 0.951 | 0.604 |
| `7770bef` | 2026-12-15 | 5/5 | 0.114 | 0.0085 | 80 | 78 | 2 | 0.047 | 0.0006 | 0.001 | 6 | 1.26 | 0.629 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.114 | 0.0085 | 80 | 78 | 2 | 0.046 | 0.0006 | 0.001 | 6 | 1.26 | 0.628 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.113 | 0.0084 | 80 | 78 | 2 | 0.036 | 0.0005 | 0.001 | 6 | 1.26 | 0.628 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.118 | 0.0085 | 83 | 81 | 2 | 0.051 | 0.0006 | 0.001 | 6 | 1.27 | 0.634 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.12 | 0.0085 | 87 | 85 | 2 | 0.05 | 0.0006 | 0.001 | 10 | 1.28 | 0.641 |
| `de79529` | 2026-12-20 | 3/3 | 0.12 | 0.0085 | 87 | 85 | 2 | 0.05 | 0.0006 | 0.001 | 10 | 1.28 | 0.641 |

### `test_ac4_001_seleccion_obligatoria_antes_del_calendario`

| Campo | Valor |
| --- | --- |
| Salud | 90/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | dc057b4 (2026-10-04 18:47:15) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC4-001] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC4: Selección de área para usuarios con múltiples áreas |
| Descripción del criterio | Si un usuario pertenece a múltiples áreas académicas, debe dársele la oportunidad de seleccionar cuál área académica requiere el espacio de grabación. Esta selección debe ser consistente con la disponibilidad-exclusividad de los bloques horarios. La exclusividad de bloques por área se prueba en US-05 AC6. |
| Descripción del caso de prueba | Selección obligatoria del área antes del calendario (confirmar que un usuario con varias áreas es dirigido a elegir una antes de ver horarios y que no puede saltarse esa elección) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0246 | 0.0187 | 0.0243 | 0.0227 | 0.0243 | Mediana | 0.0249 | 100 |
| Verificación | 0.001 | 0.0009 | 0.001 | 0.000972 | 0.001 | Mediana | 0.001 | 100 |
| Consultas DB | 20 | 16 | 20 | 18.8 | 16 | Mín. especial | 20 | 50 |
| Lectura | 20 | 16 | 20 | 18.8 | 16 | Mín. especial | 20 | 50 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.013 | 0.005 | 0.011 | 0.0102 | 0.011 | Mediana | 0.013 | 100 |
| T. DB prom. | 0.0007 | 0.0003 | 0.0005 | 0.00054 | 0.0005 | Mediana | 0.0007 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.196 | 0.177 | 0.195 | 0.189 | 0.195 | Mediana | 0.197 | 100 |
| Mem. final | 0.151 | 0.133 | 0.15 | 0.145 | 0.15 | Mediana | 0.151 | 100 |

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
| `dc057b4` | 2026-10-04 | 5/5 | 0.0215 | 0.001 | 20 | 20 | 0 | 0.01 | 0.0005 | 0.001 | 0 | 0.179 | 0.135 |
| `23d383d` | 2026-10-04 | 5/5 | 0.0214 | 0.001 | 20 | 20 | 0 | 0.009 | 0.0005 | 0.001 | 0 | 0.18 | 0.136 |
| `b7b9a84` | 2026-10-04 | 5/5 | 0.0214 | 0.001 | 20 | 20 | 0 | 0.009 | 0.0005 | 0.001 | 0 | 0.18 | 0.136 |
| `78208b6` | 2026-10-05 | 5/5 | 0.0188 | 0.001 | 16 | 16 | 0 | 0.008 | 0.0005 | 0.001 | 0 | 0.177 | 0.134 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0187 | 0.001 | 16 | 16 | 0 | 0.005 | 0.0003 | 0.001 | 0 | 0.177 | 0.134 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0191 | 0.001 | 16 | 16 | 0 | 0.005 | 0.0003 | 0.001 | 0 | 0.177 | 0.134 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0192 | 0.001 | 16 | 16 | 0 | 0.006 | 0.0004 | 0.001 | 0 | 0.178 | 0.134 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0192 | 0.001 | 16 | 16 | 0 | 0.006 | 0.0004 | 0.001 | 0 | 0.177 | 0.133 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0192 | 0.001 | 16 | 16 | 0 | 0.006 | 0.0004 | 0.001 | 0 | 0.178 | 0.134 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0193 | 0.001 | 16 | 16 | 0 | 0.009 | 0.0006 | 0.001 | 0 | 0.178 | 0.135 |
| `528b490` | 2026-10-06 | 3/3 | 0.0193 | 0.001 | 16 | 16 | 0 | 0.009 | 0.0006 | 0.001 | 0 | 0.177 | 0.134 |
| `45106e9` | 2026-10-09 | 3/3 | 0.0193 | 0.001 | 16 | 16 | 0 | 0.009 | 0.0006 | 0.001 | 0 | 0.177 | 0.134 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0193 | 0.001 | 16 | 16 | 0 | 0.009 | 0.0006 | 0.001 | 0 | 0.177 | 0.134 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0193 | 0.001 | 16 | 16 | 0 | 0.009 | 0.0006 | 0.001 | 0 | 0.177 | 0.134 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0193 | 0.001 | 16 | 16 | 0 | 0.008 | 0.0005 | 0.001 | 0 | 0.177 | 0.134 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0193 | 0.001 | 16 | 16 | 0 | 0.008 | 0.0005 | 0.001 | 0 | 0.177 | 0.134 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0194 | 0.001 | 16 | 16 | 0 | 0.009 | 0.0006 | 0.001 | 0 | 0.177 | 0.134 |
| `2865189` | 2026-10-20 | 5/5 | 0.0243 | 0.0009 | 20 | 20 | 0 | 0.011 | 0.0005 | 0.001 | 0 | 0.196 | 0.15 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0242 | 0.0009 | 20 | 20 | 0 | 0.011 | 0.0005 | 0.001 | 0 | 0.196 | 0.151 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0245 | 0.001 | 20 | 20 | 0 | 0.011 | 0.0005 | 0.001 | 0 | 0.196 | 0.151 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0244 | 0.001 | 20 | 20 | 0 | 0.01 | 0.0005 | 0.001 | 0 | 0.196 | 0.151 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0245 | 0.0009 | 20 | 20 | 0 | 0.012 | 0.0006 | 0.001 | 0 | 0.196 | 0.151 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0245 | 0.0009 | 20 | 20 | 0 | 0.012 | 0.0006 | 0.001 | 0 | 0.196 | 0.151 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0245 | 0.0009 | 20 | 20 | 0 | 0.012 | 0.0006 | 0.001 | 0 | 0.196 | 0.151 |
| `b706282` | 2026-11-02 | 5/5 | 0.0245 | 0.0009 | 20 | 20 | 0 | 0.013 | 0.0007 | 0.001 | 0 | 0.196 | 0.151 |
| `e61af05` | 2026-11-03 | 3/3 | 0.0245 | 0.0009 | 20 | 20 | 0 | 0.012 | 0.0006 | 0.001 | 0 | 0.197 | 0.151 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0242 | 0.0009 | 20 | 20 | 0 | 0.011 | 0.0005 | 0.001 | 0 | 0.196 | 0.151 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0242 | 0.0009 | 20 | 20 | 0 | 0.011 | 0.0005 | 0.001 | 0 | 0.195 | 0.15 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0246 | 0.001 | 20 | 20 | 0 | 0.01 | 0.0005 | 0.001 | 0 | 0.195 | 0.15 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0244 | 0.001 | 20 | 20 | 0 | 0.012 | 0.0006 | 0.001 | 0 | 0.195 | 0.15 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0244 | 0.001 | 20 | 20 | 0 | 0.012 | 0.0006 | 0.001 | 0 | 0.195 | 0.15 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0248 | 0.001 | 20 | 20 | 0 | 0.013 | 0.0007 | 0.001 | 0 | 0.196 | 0.15 |
| `725d165` | 2026-11-10 | 3/3 | 0.0248 | 0.001 | 20 | 20 | 0 | 0.013 | 0.0007 | 0.001 | 0 | 0.196 | 0.151 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0245 | 0.001 | 20 | 20 | 0 | 0.012 | 0.0006 | 0.001 | 0 | 0.195 | 0.15 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0242 | 0.0009 | 20 | 20 | 0 | 0.011 | 0.0005 | 0.001 | 0 | 0.195 | 0.15 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0242 | 0.0009 | 20 | 20 | 0 | 0.011 | 0.0005 | 0.001 | 0 | 0.195 | 0.15 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0243 | 0.001 | 20 | 20 | 0 | 0.011 | 0.0005 | 0.001 | 0 | 0.194 | 0.149 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0246 | 0.001 | 20 | 20 | 0 | 0.011 | 0.0005 | 0.001 | 0 | 0.195 | 0.149 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0246 | 0.001 | 20 | 20 | 0 | 0.009 | 0.0005 | 0.001 | 0 | 0.194 | 0.149 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0249 | 0.001 | 20 | 20 | 0 | 0.011 | 0.0005 | 0.001 | 0 | 0.195 | 0.15 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0248 | 0.001 | 20 | 20 | 0 | 0.01 | 0.0005 | 0.001 | 0 | 0.194 | 0.149 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0245 | 0.0009 | 20 | 20 | 0 | 0.01 | 0.0005 | 0.001 | 0 | 0.195 | 0.149 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0244 | 0.001 | 20 | 20 | 0 | 0.012 | 0.0006 | 0.001 | 0 | 0.196 | 0.15 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0242 | 0.0009 | 20 | 20 | 0 | 0.011 | 0.0005 | 0.001 | 0 | 0.196 | 0.15 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0248 | 0.001 | 20 | 20 | 0 | 0.013 | 0.0007 | 0.001 | 0 | 0.195 | 0.151 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0246 | 0.001 | 20 | 20 | 0 | 0.013 | 0.0007 | 0.001 | 0 | 0.196 | 0.151 |
| `de79529` | 2026-12-20 | 3/3 | 0.0246 | 0.001 | 20 | 20 | 0 | 0.013 | 0.0007 | 0.001 | 0 | 0.196 | 0.151 |

### `test_ac4_002_seleccion_valida_y_persistencia_del_area`

| Campo | Valor |
| --- | --- |
| Salud | 64/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 78208b6 (2026-10-05 10:33:21) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC4-002] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC4: Selección de área para usuarios con múltiples áreas |
| Descripción del criterio | Si un usuario pertenece a múltiples áreas académicas, debe dársele la oportunidad de seleccionar cuál área académica requiere el espacio de grabación. Esta selección debe ser consistente con la disponibilidad-exclusividad de los bloques horarios. La exclusividad de bloques por área se prueba en US-05 AC6. |
| Descripción del caso de prueba | Selección válida y persistencia del área elegida (verificar que el área seleccionada se mantiene durante todo el asistente y queda registrada en la solicitud, y no otra de sus áreas) |
| Nota | Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De los avisos de US-03 (`da01bef`) y de los bloques por área de US-05 (`7770bef`) vienen `consultas_db` +10, `consultas_lectura` +10, `memoria_peak_mb` +159 KB, `memoria_final_mb` +67 KB, que no son de US-02. Las etiquetas `consultas_db:sum_30`, `consultas_lectura:sum_30`, `memoria_peak_mb:sum_70`, `memoria_final_mb:sum_60` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.<br><br>Costo explicado: `consultas_lectura` +20 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011) y +1 en `63c714a` (el bloqueo de la cuenta al enviar, que impide que una sanción y un envío se crucen). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.148 | 0.0782 | 0.0997 | 0.105 | 0.0997 | Mediana | 0.148 | 62 |
| Verificación | 0.0018 | 0.0016 | 0.0018 | 0.00176 | 0.0018 | Mediana | 0.0018 | 100 |
| Consultas DB | 108 | 50 | 64 | 69.5 | 64 | Mediana | 108 | 0 |
| Lectura | 102 | 44 | 58 | 63.5 | 58 | Mediana | 102 | 0 |
| Escritura | 6 | 6 | 6 | 6 | 6 | Mediana | 6 | 100 |
| T. DB total | 0.049 | 0.018 | 0.0325 | 0.0338 | 0.0325 | Mediana | 0.056 | 100 |
| T. DB prom. | 0.0005 | 0.0003 | 0.0005 | 0.000477 | 0.0005 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 26 | 4 | 8 | 9.5 | ≤2 | Absoluta | 26 | 0 |
| Mem. peak | 1.37 | 1.09 | 1.18 | 1.19 | 1.18 | Mediana | 1.37 | 36 |
| Mem. final | 0.58 | 0.44 | 0.496 | 0.496 | 0.496 | Mediana | 0.58 | 38 |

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
| `dc057b4` | 2026-10-04 | 0/5 | 0.0876 | 0.0003 | 62 | 56 | 6 | 0.027 | 0.0004 | 0.001 | 4 | 1.14 | 0.47 |
| `23d383d` | 2026-10-04 | 0/5 | 0.0886 | 0.0003 | 62 | 56 | 6 | 0.022 | 0.0004 | 0.001 | 4 | 1.14 | 0.467 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0.0872 | 0.0003 | 62 | 56 | 6 | 0.021 | 0.0003 | 0.001 | 4 | 1.14 | 0.469 |
| `78208b6` | 2026-10-05 | 5/5 | 0.0798 | 0.0017 | 50 | 44 | 6 | 0.022 | 0.0004 | 0.001 | 4 | 1.09 | 0.44 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0799 | 0.0017 | 50 | 44 | 6 | 0.018 | 0.0004 | 0.001 | 4 | 1.1 | 0.442 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0784 | 0.0017 | 50 | 44 | 6 | 0.02 | 0.0004 | 0.001 | 4 | 1.1 | 0.442 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0782 | 0.0017 | 50 | 44 | 6 | 0.02 | 0.0004 | 0.001 | 4 | 1.09 | 0.442 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0782 | 0.0017 | 50 | 44 | 6 | 0.02 | 0.0004 | 0.001 | 4 | 1.1 | 0.442 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0782 | 0.0017 | 50 | 44 | 6 | 0.02 | 0.0004 | 0.001 | 4 | 1.09 | 0.441 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.079 | 0.0018 | 50 | 44 | 6 | 0.02 | 0.0004 | 0.001 | 4 | 1.11 | 0.447 |
| `528b490` | 2026-10-06 | 3/3 | 0.079 | 0.0018 | 50 | 44 | 6 | 0.02 | 0.0004 | 0.001 | 4 | 1.11 | 0.446 |
| `45106e9` | 2026-10-09 | 3/3 | 0.079 | 0.0017 | 50 | 44 | 6 | 0.02 | 0.0004 | 0.001 | 4 | 1.11 | 0.446 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.079 | 0.0017 | 50 | 44 | 6 | 0.02 | 0.0004 | 0.001 | 4 | 1.11 | 0.446 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.079 | 0.0017 | 50 | 44 | 6 | 0.02 | 0.0004 | 0.001 | 4 | 1.11 | 0.446 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.079 | 0.0017 | 50 | 44 | 6 | 0.018 | 0.0004 | 0.001 | 4 | 1.11 | 0.446 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.079 | 0.0017 | 50 | 44 | 6 | 0.018 | 0.0004 | 0.001 | 4 | 1.1 | 0.445 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0794 | 0.0016 | 50 | 44 | 6 | 0.019 | 0.0004 | 0.001 | 4 | 1.1 | 0.444 |
| `2865189` | 2026-10-20 | 5/5 | 0.0906 | 0.0017 | 59 | 53 | 6 | 0.027 | 0.0005 | 0.001 | 7 | 1.13 | 0.465 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0898 | 0.0017 | 59 | 53 | 6 | 0.024 | 0.0004 | 0.001 | 7 | 1.13 | 0.467 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0949 | 0.0018 | 62 | 56 | 6 | 0.025 | 0.0004 | 0.001 | 8 | 1.14 | 0.472 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0994 | 0.0018 | 64 | 58 | 6 | 0.03 | 0.0005 | 0.001 | 8 | 1.17 | 0.491 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0993 | 0.0018 | 64 | 58 | 6 | 0.033 | 0.0005 | 0.001 | 8 | 1.17 | 0.492 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0993 | 0.0018 | 64 | 58 | 6 | 0.033 | 0.0005 | 0.001 | 8 | 1.17 | 0.493 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0993 | 0.0018 | 64 | 58 | 6 | 0.033 | 0.0005 | 0.001 | 8 | 1.17 | 0.492 |
| `b706282` | 2026-11-02 | 5/5 | 0.0994 | 0.0017 | 64 | 58 | 6 | 0.032 | 0.0005 | 0.001 | 8 | 1.17 | 0.494 |
| `e61af05` | 2026-11-03 | 5/5 | 0.1 | 0.0017 | 64 | 58 | 6 | 0.035 | 0.0005 | 0.001 | 8 | 1.19 | 0.499 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.1 | 0.0018 | 64 | 58 | 6 | 0.032 | 0.0005 | 0.001 | 8 | 1.19 | 0.497 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.101 | 0.0018 | 64 | 58 | 6 | 0.025 | 0.0004 | 0.001 | 8 | 1.19 | 0.498 |
| `561bba1` | 2026-11-09 | 5/5 | 0.1 | 0.0018 | 64 | 58 | 6 | 0.02 | 0.0003 | 0.001 | 8 | 1.19 | 0.498 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.125 | 0.0018 | 84 | 78 | 6 | 0.047 | 0.0006 | 0.001 | 13 | 1.22 | 0.523 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.125 | 0.0018 | 84 | 78 | 6 | 0.047 | 0.0006 | 0.001 | 13 | 1.22 | 0.527 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.124 | 0.0018 | 84 | 78 | 6 | 0.047 | 0.0006 | 0.001 | 13 | 1.23 | 0.527 |
| `725d165` | 2026-11-10 | 3/3 | 0.124 | 0.0018 | 84 | 78 | 6 | 0.047 | 0.0006 | 0.001 | 13 | 1.23 | 0.529 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.124 | 0.0018 | 84 | 78 | 6 | 0.047 | 0.0006 | 0.001 | 13 | 1.23 | 0.529 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.124 | 0.0018 | 84 | 78 | 6 | 0.045 | 0.0005 | 0.001 | 13 | 1.23 | 0.529 |
| `50acfac` | 2026-11-23 | 3/3 | 0.124 | 0.0018 | 84 | 78 | 6 | 0.045 | 0.0005 | 0.001 | 13 | 1.23 | 0.528 |
| `63c714a` | 2026-12-10 | 5/5 | 0.127 | 0.0018 | 85 | 79 | 6 | 0.051 | 0.0006 | 0.001 | 13 | 1.23 | 0.53 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.125 | 0.0018 | 85 | 79 | 6 | 0.045 | 0.0005 | 0.001 | 13 | 1.23 | 0.529 |
| `287be7d` | 2026-12-10 | 3/3 | 0.125 | 0.0018 | 85 | 79 | 6 | 0.045 | 0.0005 | 0.001 | 13 | 1.23 | 0.529 |
| `69c938b` | 2026-12-15 | 5/5 | 0.123 | 0.0018 | 85 | 79 | 6 | 0.047 | 0.0006 | 0.001 | 13 | 1.23 | 0.531 |
| `eed76db` | 2026-12-15 | 3/3 | 0.123 | 0.0018 | 85 | 79 | 6 | 0.047 | 0.0006 | 0.001 | 13 | 1.23 | 0.531 |
| `7770bef` | 2026-12-15 | 5/5 | 0.135 | 0.0018 | 93 | 87 | 6 | 0.045 | 0.0005 | 0.001 | 15 | 1.35 | 0.561 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.136 | 0.0018 | 93 | 87 | 6 | 0.052 | 0.0006 | 0.001 | 15 | 1.35 | 0.56 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.135 | 0.0018 | 93 | 87 | 6 | 0.051 | 0.0005 | 0.001 | 15 | 1.34 | 0.559 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.136 | 0.0018 | 93 | 87 | 6 | 0.05 | 0.0005 | 0.001 | 15 | 1.35 | 0.56 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.148 | 0.0018 | 108 | 102 | 6 | 0.056 | 0.0005 | 0.001 | 26 | 1.37 | 0.58 |
| `de79529` | 2026-12-20 | 3/3 | 0.148 | 0.0018 | 108 | 102 | 6 | 0.049 | 0.0005 | 0.001 | 26 | 1.37 | 0.58 |

### `test_ac4_003_envio_del_selector_sin_elegir_area`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | dc057b4 (2026-10-04 18:47:15) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC4-003] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC4: Selección de área para usuarios con múltiples áreas |
| Descripción del criterio | Si un usuario pertenece a múltiples áreas académicas, debe dársele la oportunidad de seleccionar cuál área académica requiere el espacio de grabación. Esta selección debe ser consistente con la disponibilidad-exclusividad de los bloques horarios. La exclusividad de bloques por área se prueba en US-05 AC6. |
| Descripción del caso de prueba | Envío del selector sin elegir un área (asegurar que el servidor rechaza continuar sin una selección y lo informa de forma clara) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0299 | 0.0218 | 0.0291 | 0.0268 | 0.0291 | Mediana | 0.0304 | 100 |
| Verificación | 0.0025 | 0.002 | 0.0023 | 0.00227 | 0.0023 | Mediana | 0.0025 | 100 |
| Consultas DB | 14 | 10 | 14 | 12.6 | 14 | Mediana | 14 | 100 |
| Lectura | 14 | 10 | 14 | 12.6 | 14 | Mediana | 14 | 100 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.012 | 0.005 | 0.01 | 0.00911 | 0.01 | Mediana | 0.012 | 100 |
| T. DB prom. | 0.0009 | 0.0005 | 0.0007 | 0.000721 | 0.0007 | Mediana | 0.0009 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 2 | 0 | 2 | 1.57 | ≤2 | Absoluta | 2 | 100 |
| Mem. peak | 0.335 | 0.262 | 0.326 | 0.305 | 0.326 | Mediana | 0.335 | 98 |
| Mem. final | 0.294 | 0.224 | 0.285 | 0.265 | 0.285 | Mediana | 0.294 | 99 |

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
| `dc057b4` | 2026-10-04 | 5/5 | 0.022 | 0.0023 | 12 | 12 | 0 | 0.009 | 0.0008 | 0.001 | 0 | 0.272 | 0.235 |
| `23d383d` | 2026-10-04 | 5/5 | 0.0219 | 0.0023 | 12 | 12 | 0 | 0.007 | 0.0006 | 0.001 | 0 | 0.272 | 0.236 |
| `b7b9a84` | 2026-10-04 | 5/5 | 0.0223 | 0.0023 | 12 | 12 | 0 | 0.007 | 0.0006 | 0.001 | 0 | 0.272 | 0.235 |
| `78208b6` | 2026-10-05 | 5/5 | 0.022 | 0.002 | 10 | 10 | 0 | 0.007 | 0.0007 | 0.001 | 1 | 0.262 | 0.224 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0221 | 0.002 | 10 | 10 | 0 | 0.005 | 0.0005 | 0.001 | 1 | 0.262 | 0.224 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0218 | 0.002 | 10 | 10 | 0 | 0.006 | 0.0006 | 0.001 | 1 | 0.262 | 0.224 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0223 | 0.002 | 10 | 10 | 0 | 0.007 | 0.0007 | 0.001 | 1 | 0.262 | 0.224 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0223 | 0.002 | 10 | 10 | 0 | 0.007 | 0.0007 | 0.001 | 1 | 0.262 | 0.224 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0223 | 0.002 | 10 | 10 | 0 | 0.007 | 0.0007 | 0.001 | 1 | 0.262 | 0.224 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0223 | 0.0021 | 10 | 10 | 0 | 0.007 | 0.0007 | 0.001 | 1 | 0.266 | 0.228 |
| `528b490` | 2026-10-06 | 3/3 | 0.0223 | 0.0021 | 10 | 10 | 0 | 0.007 | 0.0007 | 0.001 | 1 | 0.266 | 0.227 |
| `45106e9` | 2026-10-09 | 3/3 | 0.0223 | 0.0021 | 10 | 10 | 0 | 0.007 | 0.0007 | 0.001 | 1 | 0.266 | 0.228 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0223 | 0.0021 | 10 | 10 | 0 | 0.007 | 0.0007 | 0.001 | 1 | 0.265 | 0.227 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0223 | 0.0021 | 10 | 10 | 0 | 0.007 | 0.0007 | 0.001 | 1 | 0.266 | 0.228 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0223 | 0.0021 | 10 | 10 | 0 | 0.007 | 0.0007 | 0.001 | 1 | 0.266 | 0.228 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0222 | 0.0021 | 10 | 10 | 0 | 0.006 | 0.0006 | 0.001 | 1 | 0.265 | 0.227 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0222 | 0.0021 | 10 | 10 | 0 | 0.007 | 0.0007 | 0.001 | 1 | 0.265 | 0.227 |
| `2865189` | 2026-10-20 | 5/5 | 0.0267 | 0.0021 | 13 | 13 | 0 | 0.01 | 0.0008 | 0.001 | 2 | 0.292 | 0.254 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0265 | 0.0021 | 13 | 13 | 0 | 0.009 | 0.0007 | 0.001 | 2 | 0.293 | 0.255 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0266 | 0.0021 | 13 | 13 | 0 | 0.009 | 0.0007 | 0.001 | 2 | 0.294 | 0.256 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0293 | 0.0021 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.001 | 2 | 0.325 | 0.285 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0289 | 0.0021 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.001 | 2 | 0.326 | 0.285 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0289 | 0.0021 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.001 | 2 | 0.327 | 0.285 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0289 | 0.0021 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.001 | 2 | 0.326 | 0.285 |
| `b706282` | 2026-11-02 | 5/5 | 0.0298 | 0.0021 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.001 | 2 | 0.326 | 0.285 |
| `e61af05` | 2026-11-03 | 5/5 | 0.0299 | 0.0023 | 14 | 14 | 0 | 0.009 | 0.0006 | 0.001 | 2 | 0.332 | 0.292 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0298 | 0.0023 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.001 | 2 | 0.332 | 0.291 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0298 | 0.0023 | 14 | 14 | 0 | 0.009 | 0.0006 | 0.001 | 2 | 0.332 | 0.291 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0304 | 0.0024 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.001 | 2 | 0.332 | 0.29 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0298 | 0.0024 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.001 | 2 | 0.332 | 0.291 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0301 | 0.0024 | 14 | 14 | 0 | 0.008 | 0.0006 | 0.001 | 2 | 0.331 | 0.291 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0302 | 0.0025 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.001 | 2 | 0.333 | 0.292 |
| `725d165` | 2026-11-10 | 3/3 | 0.0302 | 0.0025 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.001 | 2 | 0.334 | 0.292 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0297 | 0.0025 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.001 | 2 | 0.332 | 0.291 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0291 | 0.0025 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.001 | 2 | 0.334 | 0.293 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0291 | 0.0025 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.001 | 2 | 0.333 | 0.292 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0297 | 0.0025 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.001 | 2 | 0.333 | 0.292 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0295 | 0.0025 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.001 | 2 | 0.333 | 0.291 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0295 | 0.0025 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.001 | 2 | 0.334 | 0.291 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0297 | 0.0025 | 14 | 14 | 0 | 0.012 | 0.0009 | 0.001 | 2 | 0.333 | 0.291 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0297 | 0.0025 | 14 | 14 | 0 | 0.012 | 0.0009 | 0.001 | 2 | 0.333 | 0.292 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0295 | 0.0025 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.001 | 2 | 0.333 | 0.292 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.03 | 0.0025 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.001 | 2 | 0.332 | 0.291 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0297 | 0.0025 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.001 | 2 | 0.333 | 0.292 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0295 | 0.0025 | 14 | 14 | 0 | 0.009 | 0.0006 | 0.001 | 2 | 0.333 | 0.292 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0299 | 0.0025 | 14 | 14 | 0 | 0.012 | 0.0009 | 0.001 | 2 | 0.335 | 0.294 |
| `de79529` | 2026-12-20 | 3/3 | 0.0299 | 0.0025 | 14 | 14 | 0 | 0.012 | 0.0009 | 0.001 | 2 | 0.335 | 0.294 |

### `test_ac4_004_seleccion_de_area_ajena_o_desactivada`

| Campo | Valor |
| --- | --- |
| Salud | 98/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | dc057b4 (2026-10-04 18:47:15) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC4-004] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC4: Selección de área para usuarios con múltiples áreas |
| Descripción del criterio | Si un usuario pertenece a múltiples áreas académicas, debe dársele la oportunidad de seleccionar cuál área académica requiere el espacio de grabación. Esta selección debe ser consistente con la disponibilidad-exclusividad de los bloques horarios. La exclusividad de bloques por área se prueba en US-05 AC6. |
| Descripción del caso de prueba | Selección de un área ajena o desactivada (impedir que mediante un envío manipulado se asigne la solicitud a un área a la que el usuario no pertenece o que no está activa) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0758 | 0.0488 | 0.0728 | 0.0651 | 0.0728 | Mediana | 0.0758 | 100 |
| Verificación | 0.0054 | 0.0044 | 0.005 | 0.00499 | 0.005 | Mediana | 0.0056 | 100 |
| Consultas DB | 44 | 31 | 44 | 39.4 | 44 | Mediana | 44 | 100 |
| Lectura | 44 | 31 | 44 | 39.4 | 44 | Mediana | 44 | 100 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.03 | 0.007 | 0.029 | 0.0247 | 0.029 | Mediana | 0.034 | 100 |
| T. DB prom. | 0.0007 | 0.0002 | 0.0007 | 0.000615 | 0.0007 | Mediana | 0.0008 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 8 | 0 | 8 | 6.3 | ≤2 | Absoluta | 8 | 25 |
| Mem. peak | 0.64 | 0.514 | 0.614 | 0.589 | 0.614 | Mediana | 0.64 | 88 |
| Mem. final | 0.593 | 0.473 | 0.567 | 0.545 | 0.567 | Mediana | 0.593 | 87 |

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
| `dc057b4` | 2026-10-04 | 5/5 | 0.052 | 0.005 | 36 | 36 | 0 | 0.02 | 0.0006 | 0.001 | 0 | 0.543 | 0.503 |
| `23d383d` | 2026-10-04 | 5/5 | 0.0517 | 0.005 | 36 | 36 | 0 | 0.021 | 0.0006 | 0.001 | 0 | 0.542 | 0.503 |
| `b7b9a84` | 2026-10-04 | 5/5 | 0.0521 | 0.005 | 36 | 36 | 0 | 0.019 | 0.0005 | 0.001 | 0 | 0.543 | 0.503 |
| `78208b6` | 2026-10-05 | 5/5 | 0.0512 | 0.0044 | 31 | 31 | 0 | 0.02 | 0.0006 | 0.001 | 4 | 0.514 | 0.473 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0505 | 0.0044 | 31 | 31 | 0 | 0.017 | 0.0005 | 0.001 | 4 | 0.515 | 0.474 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0513 | 0.0044 | 31 | 31 | 0 | 0.022 | 0.0007 | 0.001 | 4 | 0.515 | 0.474 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0505 | 0.0044 | 31 | 31 | 0 | 0.016 | 0.0005 | 0.001 | 4 | 0.515 | 0.474 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0505 | 0.0044 | 31 | 31 | 0 | 0.016 | 0.0005 | 0.001 | 4 | 0.516 | 0.475 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0505 | 0.0044 | 31 | 31 | 0 | 0.016 | 0.0005 | 0.001 | 4 | 0.516 | 0.474 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0508 | 0.0046 | 31 | 31 | 0 | 0.017 | 0.0005 | 0.001 | 4 | 0.527 | 0.486 |
| `528b490` | 2026-10-06 | 3/3 | 0.0508 | 0.0046 | 31 | 31 | 0 | 0.017 | 0.0005 | 0.001 | 4 | 0.525 | 0.484 |
| `45106e9` | 2026-10-09 | 3/3 | 0.0508 | 0.0046 | 31 | 31 | 0 | 0.017 | 0.0005 | 0.001 | 4 | 0.526 | 0.485 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0488 | 0.0046 | 31 | 31 | 0 | 0.007 | 0.0002 | 0.001 | 4 | 0.525 | 0.485 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0488 | 0.0046 | 31 | 31 | 0 | 0.007 | 0.0002 | 0.001 | 4 | 0.525 | 0.485 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0488 | 0.0046 | 31 | 31 | 0 | 0.007 | 0.0002 | 0.001 | 4 | 0.525 | 0.485 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0488 | 0.0046 | 31 | 31 | 0 | 0.007 | 0.0002 | 0.001 | 4 | 0.524 | 0.484 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0494 | 0.0046 | 31 | 31 | 0 | 0.014 | 0.0005 | 0.001 | 4 | 0.525 | 0.485 |
| `2865189` | 2026-10-20 | 5/5 | 0.0633 | 0.0047 | 40 | 40 | 0 | 0.026 | 0.0007 | 0.001 | 8 | 0.572 | 0.529 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.064 | 0.0047 | 40 | 40 | 0 | 0.029 | 0.0007 | 0.001 | 8 | 0.572 | 0.528 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0638 | 0.0047 | 40 | 40 | 0 | 0.014 | 0.0003 | 0.001 | 8 | 0.57 | 0.526 |
| `da01bef` | 2026-11-02 | 5/5 | 0.072 | 0.0047 | 44 | 44 | 0 | 0.025 | 0.0006 | 0.001 | 8 | 0.613 | 0.567 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0728 | 0.0047 | 44 | 44 | 0 | 0.029 | 0.0007 | 0.001 | 8 | 0.613 | 0.565 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0728 | 0.0047 | 44 | 44 | 0 | 0.029 | 0.0007 | 0.001 | 8 | 0.613 | 0.566 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0726 | 0.0047 | 44 | 44 | 0 | 0.029 | 0.0007 | 0.001 | 8 | 0.614 | 0.567 |
| `b706282` | 2026-11-02 | 5/5 | 0.0728 | 0.0047 | 44 | 44 | 0 | 0.033 | 0.0008 | 0.001 | 8 | 0.615 | 0.568 |
| `e61af05` | 2026-11-03 | 5/5 | 0.0734 | 0.0051 | 44 | 44 | 0 | 0.032 | 0.0007 | 0.001 | 8 | 0.634 | 0.587 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0741 | 0.0051 | 44 | 44 | 0 | 0.029 | 0.0007 | 0.001 | 8 | 0.635 | 0.588 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.075 | 0.0051 | 44 | 44 | 0 | 0.031 | 0.0007 | 0.001 | 8 | 0.634 | 0.588 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0741 | 0.0052 | 44 | 44 | 0 | 0.032 | 0.0007 | 0.001 | 8 | 0.633 | 0.587 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0741 | 0.0052 | 44 | 44 | 0 | 0.03 | 0.0007 | 0.001 | 8 | 0.632 | 0.586 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0745 | 0.0052 | 44 | 44 | 0 | 0.034 | 0.0008 | 0.001 | 8 | 0.634 | 0.588 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.074 | 0.0055 | 44 | 44 | 0 | 0.03 | 0.0007 | 0.001 | 8 | 0.636 | 0.591 |
| `725d165` | 2026-11-10 | 3/3 | 0.074 | 0.0055 | 44 | 44 | 0 | 0.03 | 0.0007 | 0.001 | 8 | 0.636 | 0.59 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0751 | 0.0056 | 44 | 44 | 0 | 0.031 | 0.0007 | 0.001 | 8 | 0.637 | 0.59 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0758 | 0.0055 | 44 | 44 | 0 | 0.032 | 0.0007 | 0.001 | 8 | 0.638 | 0.592 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0746 | 0.0055 | 44 | 44 | 0 | 0.032 | 0.0007 | 0.001 | 8 | 0.637 | 0.59 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0745 | 0.0055 | 44 | 44 | 0 | 0.029 | 0.0007 | 0.001 | 8 | 0.638 | 0.591 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0758 | 0.0055 | 44 | 44 | 0 | 0.03 | 0.0007 | 0.001 | 8 | 0.637 | 0.591 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0758 | 0.0055 | 44 | 44 | 0 | 0.03 | 0.0007 | 0.001 | 8 | 0.637 | 0.59 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0752 | 0.0054 | 44 | 44 | 0 | 0.034 | 0.0008 | 0.001 | 8 | 0.638 | 0.591 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0752 | 0.0054 | 44 | 44 | 0 | 0.034 | 0.0008 | 0.001 | 8 | 0.637 | 0.59 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0751 | 0.0055 | 44 | 44 | 0 | 0.03 | 0.0007 | 0.001 | 8 | 0.638 | 0.591 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0756 | 0.0055 | 44 | 44 | 0 | 0.033 | 0.0008 | 0.001 | 8 | 0.635 | 0.588 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0747 | 0.0055 | 44 | 44 | 0 | 0.03 | 0.0007 | 0.001 | 8 | 0.637 | 0.59 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0752 | 0.0055 | 44 | 44 | 0 | 0.034 | 0.0008 | 0.001 | 8 | 0.636 | 0.589 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0758 | 0.0054 | 44 | 44 | 0 | 0.03 | 0.0007 | 0.001 | 8 | 0.64 | 0.593 |
| `de79529` | 2026-12-20 | 3/3 | 0.0758 | 0.0054 | 44 | 44 | 0 | 0.03 | 0.0007 | 0.001 | 8 | 0.64 | 0.593 |

### `test_ac4_005_cambio_de_area_durante_el_flujo`

| Campo | Valor |
| --- | --- |
| Salud | 93/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | dc057b4 (2026-10-04 18:47:15) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC4-005] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC4: Selección de área para usuarios con múltiples áreas |
| Descripción del criterio | Si un usuario pertenece a múltiples áreas académicas, debe dársele la oportunidad de seleccionar cuál área académica requiere el espacio de grabación. Esta selección debe ser consistente con la disponibilidad-exclusividad de los bloques horarios. La exclusividad de bloques por área se prueba en US-05 AC6. |
| Descripción del caso de prueba | Cambio de área durante el flujo (garantizar que al cambiar de área se descartan el día y los bloques elegidos para la anterior, para que el horario siempre corresponda al área vigente) |
| Nota | Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De los avisos de US-03 (`da01bef`) y de los bloques por área de US-05 (`7770bef`) vienen `consultas_db` +3, `consultas_lectura` +3, `memoria_peak_mb` +121 KB, que no son de US-02. Las etiquetas `consultas_db:sum_60`, `consultas_lectura:sum_60`, `memoria_peak_mb:sum_80` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.<br><br>Costo explicado: `consultas_lectura` +1 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0631 | 0.0405 | 0.0557 | 0.0518 | 0.0557 | Mediana | 0.0632 | 100 |
| Verificación | 0.0054 | 0.0047 | 0.005 | 0.00506 | 0.005 | Mediana | 0.0055 | 100 |
| Consultas DB | 41 | 27 | 37 | 34.2 | 37 | Mediana | 41 | 78 |
| Lectura | 40 | 26 | 36 | 33.2 | 36 | Mediana | 40 | 78 |
| Escritura | 1 | 1 | 1 | 1 | 1 | Mediana | 1 | 100 |
| T. DB total | 0.023 | 0.013 | 0.019 | 0.0191 | 0.019 | Mediana | 0.025 | 100 |
| T. DB prom. | 0.0006 | 0.0003 | 0.0006 | 0.000564 | 0.0006 | Mediana | 0.0007 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 6 | 2 | 5 | 4.26 | ≤2 | Absoluta | 6 | 50 |
| Mem. peak | 0.513 | 0.461 | 0.497 | 0.488 | 0.497 | Mediana | 0.513 | 94 |
| Mem. final | 0.332 | 0.26 | 0.306 | 0.298 | 0.306 | Mediana | 0.332 | 77 |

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
| `dc057b4` | 2026-10-04 | 5/5 | 0.043 | 0.0051 | 34 | 33 | 1 | 0.017 | 0.0005 | 0.001 | 2 | 0.471 | 0.273 |
| `23d383d` | 2026-10-04 | 5/5 | 0.0436 | 0.0049 | 34 | 33 | 1 | 0.017 | 0.0005 | 0.001 | 2 | 0.47 | 0.271 |
| `b7b9a84` | 2026-10-04 | 5/5 | 0.0436 | 0.005 | 34 | 33 | 1 | 0.017 | 0.0005 | 0.001 | 2 | 0.47 | 0.271 |
| `78208b6` | 2026-10-05 | 5/5 | 0.0417 | 0.0048 | 27 | 26 | 1 | 0.015 | 0.0006 | 0.001 | 3 | 0.463 | 0.262 |
| `124ae67` | 2026-10-05 | 5/5 | 0.042 | 0.0048 | 27 | 26 | 1 | 0.016 | 0.0006 | 0.001 | 3 | 0.463 | 0.261 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0405 | 0.0047 | 27 | 26 | 1 | 0.013 | 0.0005 | 0.001 | 3 | 0.462 | 0.26 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0421 | 0.0047 | 27 | 26 | 1 | 0.017 | 0.0006 | 0.001 | 3 | 0.462 | 0.26 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0421 | 0.0047 | 27 | 26 | 1 | 0.017 | 0.0006 | 0.001 | 3 | 0.461 | 0.261 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0417 | 0.0047 | 27 | 26 | 1 | 0.017 | 0.0006 | 0.001 | 3 | 0.462 | 0.26 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0419 | 0.0048 | 27 | 26 | 1 | 0.016 | 0.0006 | 0.001 | 3 | 0.466 | 0.266 |
| `528b490` | 2026-10-06 | 3/3 | 0.0419 | 0.0048 | 27 | 26 | 1 | 0.016 | 0.0006 | 0.001 | 3 | 0.465 | 0.265 |
| `45106e9` | 2026-10-09 | 3/3 | 0.0419 | 0.0048 | 27 | 26 | 1 | 0.016 | 0.0006 | 0.001 | 3 | 0.466 | 0.266 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0419 | 0.0048 | 27 | 26 | 1 | 0.014 | 0.0005 | 0.001 | 3 | 0.466 | 0.265 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0417 | 0.0048 | 27 | 26 | 1 | 0.014 | 0.0005 | 0.001 | 3 | 0.466 | 0.265 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0417 | 0.0048 | 27 | 26 | 1 | 0.014 | 0.0005 | 0.001 | 3 | 0.466 | 0.265 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0417 | 0.0048 | 27 | 26 | 1 | 0.014 | 0.0005 | 0.001 | 3 | 0.466 | 0.267 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0424 | 0.0048 | 27 | 26 | 1 | 0.013 | 0.0005 | 0.001 | 3 | 0.466 | 0.265 |
| `2865189` | 2026-10-20 | 5/5 | 0.0497 | 0.0049 | 33 | 32 | 1 | 0.015 | 0.0005 | 0.001 | 5 | 0.475 | 0.277 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0491 | 0.0049 | 33 | 32 | 1 | 0.015 | 0.0005 | 0.001 | 5 | 0.475 | 0.278 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.051 | 0.0049 | 34 | 33 | 1 | 0.014 | 0.0004 | 0.001 | 5 | 0.476 | 0.28 |
| `da01bef` | 2026-11-02 | 5/5 | 0.055 | 0.0049 | 36 | 35 | 1 | 0.022 | 0.0006 | 0.001 | 5 | 0.498 | 0.305 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0557 | 0.0049 | 37 | 36 | 1 | 0.019 | 0.0005 | 0.001 | 5 | 0.497 | 0.306 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0557 | 0.0049 | 37 | 36 | 1 | 0.019 | 0.0005 | 0.001 | 5 | 0.497 | 0.305 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0557 | 0.0049 | 37 | 36 | 1 | 0.019 | 0.0005 | 0.001 | 5 | 0.497 | 0.306 |
| `b706282` | 2026-11-02 | 5/5 | 0.0556 | 0.0049 | 37 | 36 | 1 | 0.019 | 0.0005 | 0.001 | 5 | 0.497 | 0.305 |
| `e61af05` | 2026-11-03 | 5/5 | 0.0563 | 0.0051 | 37 | 36 | 1 | 0.021 | 0.0006 | 0.001 | 5 | 0.503 | 0.318 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0565 | 0.0052 | 37 | 36 | 1 | 0.022 | 0.0006 | 0.001 | 5 | 0.504 | 0.317 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0569 | 0.0052 | 37 | 36 | 1 | 0.024 | 0.0006 | 0.001 | 5 | 0.504 | 0.318 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0576 | 0.0053 | 37 | 36 | 1 | 0.023 | 0.0006 | 0.001 | 5 | 0.505 | 0.319 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0583 | 0.0052 | 38 | 37 | 1 | 0.025 | 0.0007 | 0.001 | 5 | 0.505 | 0.323 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0581 | 0.0052 | 38 | 37 | 1 | 0.021 | 0.0006 | 0.001 | 5 | 0.504 | 0.324 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0586 | 0.0054 | 38 | 37 | 1 | 0.025 | 0.0007 | 0.001 | 5 | 0.506 | 0.326 |
| `725d165` | 2026-11-10 | 3/3 | 0.0586 | 0.0054 | 38 | 37 | 1 | 0.025 | 0.0007 | 0.001 | 5 | 0.505 | 0.325 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0584 | 0.0053 | 38 | 37 | 1 | 0.025 | 0.0007 | 0.001 | 5 | 0.505 | 0.323 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0574 | 0.0053 | 38 | 37 | 1 | 0.021 | 0.0006 | 0.001 | 5 | 0.505 | 0.325 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0574 | 0.0053 | 38 | 37 | 1 | 0.021 | 0.0006 | 0.001 | 5 | 0.504 | 0.324 |
| `63c714a` | 2026-12-10 | 5/5 | 0.059 | 0.0054 | 38 | 37 | 1 | 0.025 | 0.0007 | 0.001 | 5 | 0.505 | 0.324 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0585 | 0.0053 | 38 | 37 | 1 | 0.024 | 0.0006 | 0.001 | 5 | 0.505 | 0.325 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0585 | 0.0053 | 38 | 37 | 1 | 0.024 | 0.0006 | 0.001 | 5 | 0.505 | 0.326 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0574 | 0.0052 | 38 | 37 | 1 | 0.02 | 0.0005 | 0.001 | 5 | 0.504 | 0.324 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0574 | 0.0052 | 38 | 37 | 1 | 0.02 | 0.0005 | 0.001 | 5 | 0.505 | 0.326 |
| `7770bef` | 2026-12-15 | 5/5 | 0.06 | 0.0054 | 39 | 38 | 1 | 0.022 | 0.0006 | 0.001 | 5 | 0.506 | 0.325 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0609 | 0.0055 | 39 | 38 | 1 | 0.024 | 0.0006 | 0.001 | 5 | 0.505 | 0.324 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0606 | 0.0054 | 39 | 38 | 1 | 0.023 | 0.0006 | 0.001 | 5 | 0.506 | 0.325 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.061 | 0.0054 | 40 | 39 | 1 | 0.013 | 0.0003 | 0.001 | 5 | 0.511 | 0.329 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0632 | 0.0054 | 41 | 40 | 1 | 0.023 | 0.0006 | 0.001 | 6 | 0.513 | 0.332 |
| `de79529` | 2026-12-20 | 3/3 | 0.0631 | 0.0054 | 41 | 40 | 1 | 0.023 | 0.0006 | 0.001 | 6 | 0.513 | 0.332 |

### `test_ac4_006_sin_selector_para_usuarios_de_una_sola_area`

| Campo | Valor |
| --- | --- |
| Salud | 66/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | dc057b4 (2026-10-04 18:47:15) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC4-006] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC4: Selección de área para usuarios con múltiples áreas |
| Descripción del criterio | Si un usuario pertenece a múltiples áreas académicas, debe dársele la oportunidad de seleccionar cuál área académica requiere el espacio de grabación. Esta selección debe ser consistente con la disponibilidad-exclusividad de los bloques horarios. La exclusividad de bloques por área se prueba en US-05 AC6. |
| Descripción del caso de prueba | Ausencia del selector para usuarios con una sola área (verificar que quien tiene una única área no ve el paso de selección ni la opción de cambiar área, ni puede forzarlos) |
| Nota | Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De los avisos de US-03 (`da01bef`) y de los bloques por área de US-05 (`7770bef`) vienen `consultas_db` +5, `consultas_lectura` +5, `memoria_peak_mb` +205 KB, `memoria_final_mb` +69 KB, que no son de US-02. Las etiquetas `consultas_db:sum_50`, `consultas_lectura:sum_50`, `memoria_peak_mb:sum_90`, `memoria_final_mb:sum_60` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.<br><br>Costo explicado: `consultas_lectura` +5 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0961 | 0.061 | 0.0791 | 0.077 | 0.0791 | Mediana | 0.0972 | 91 |
| Verificación | 0.01 | 0.0091 | 0.0095 | 0.00957 | 0.0095 | Mediana | 0.0102 | 100 |
| Consultas DB | 62 | 36 | 49 | 47.5 | 36 | Mín. especial | 62 | 0 |
| Lectura | 60 | 34 | 47 | 45.4 | 34 | Mín. especial | 60 | 0 |
| Escritura | 2 | 2 | 2 | 2.13 | 2 | Mediana | 4 | 100 |
| T. DB total | 0.031 | 0.014 | 0.024 | 0.025 | 0.024 | Mediana | 0.038 | 100 |
| T. DB prom. | 0.0005 | 0.0004 | 0.0005 | 0.000517 | 0.0005 | Mediana | 0.0007 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 6 | 1 | 3 | 2.47 | ≤2 | Absoluta | 6 | 50 |
| Mem. peak | 0.953 | 0.704 | 0.761 | 0.767 | 0.761 | Mediana | 0.953 | 3 |
| Mem. final | 0.721 | 0.59 | 0.652 | 0.647 | 0.652 | Mediana | 0.721 | 62 |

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
| `dc057b4` | 2026-10-04 | 5/5 | 0.0726 | 0.0095 | 51 | 47 | 4 | 0.023 | 0.0005 | 0.001 | 2 | 0.735 | 0.612 |
| `23d383d` | 2026-10-04 | 5/5 | 0.0728 | 0.0095 | 51 | 47 | 4 | 0.021 | 0.0004 | 0.001 | 2 | 0.735 | 0.613 |
| `b7b9a84` | 2026-10-04 | 5/5 | 0.0729 | 0.0095 | 51 | 47 | 4 | 0.025 | 0.0005 | 0.001 | 2 | 0.733 | 0.61 |
| `78208b6` | 2026-10-05 | 5/5 | 0.0617 | 0.0091 | 36 | 34 | 2 | 0.019 | 0.0005 | 0.001 | 1 | 0.704 | 0.59 |
| `124ae67` | 2026-10-05 | 5/5 | 0.061 | 0.0093 | 36 | 34 | 2 | 0.014 | 0.0004 | 0.001 | 1 | 0.705 | 0.591 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0611 | 0.0091 | 36 | 34 | 2 | 0.019 | 0.0005 | 0.001 | 1 | 0.705 | 0.591 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0618 | 0.0091 | 36 | 34 | 2 | 0.019 | 0.0005 | 0.001 | 1 | 0.705 | 0.591 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0618 | 0.0091 | 36 | 34 | 2 | 0.019 | 0.0005 | 0.001 | 1 | 0.705 | 0.591 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0618 | 0.0091 | 36 | 34 | 2 | 0.019 | 0.0005 | 0.001 | 1 | 0.704 | 0.591 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.062 | 0.0092 | 36 | 34 | 2 | 0.021 | 0.0006 | 0.001 | 1 | 0.709 | 0.597 |
| `528b490` | 2026-10-06 | 3/3 | 0.062 | 0.0092 | 36 | 34 | 2 | 0.017 | 0.0005 | 0.001 | 1 | 0.708 | 0.596 |
| `45106e9` | 2026-10-09 | 3/3 | 0.062 | 0.0092 | 36 | 34 | 2 | 0.017 | 0.0005 | 0.001 | 1 | 0.71 | 0.598 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.062 | 0.0092 | 36 | 34 | 2 | 0.016 | 0.0004 | 0.001 | 1 | 0.709 | 0.597 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.062 | 0.0092 | 36 | 34 | 2 | 0.016 | 0.0004 | 0.001 | 1 | 0.709 | 0.597 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0614 | 0.0092 | 36 | 34 | 2 | 0.016 | 0.0004 | 0.001 | 1 | 0.708 | 0.597 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0614 | 0.0092 | 36 | 34 | 2 | 0.016 | 0.0004 | 0.001 | 1 | 0.71 | 0.597 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0615 | 0.0091 | 36 | 34 | 2 | 0.017 | 0.0005 | 0.001 | 1 | 0.709 | 0.597 |
| `2865189` | 2026-10-20 | 5/5 | 0.0726 | 0.0093 | 44 | 42 | 2 | 0.022 | 0.0005 | 0.001 | 3 | 0.732 | 0.622 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0723 | 0.0094 | 44 | 42 | 2 | 0.024 | 0.0005 | 0.001 | 3 | 0.732 | 0.622 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0735 | 0.0094 | 46 | 44 | 2 | 0.023 | 0.0005 | 0.001 | 3 | 0.735 | 0.625 |
| `da01bef` | 2026-11-02 | 5/5 | 0.079 | 0.0093 | 48 | 46 | 2 | 0.027 | 0.0006 | 0.001 | 3 | 0.757 | 0.649 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0791 | 0.0093 | 49 | 47 | 2 | 0.022 | 0.0004 | 0.001 | 3 | 0.761 | 0.652 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0791 | 0.0093 | 49 | 47 | 2 | 0.022 | 0.0004 | 0.001 | 3 | 0.76 | 0.652 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0791 | 0.0093 | 49 | 47 | 2 | 0.022 | 0.0004 | 0.001 | 3 | 0.759 | 0.651 |
| `b706282` | 2026-11-02 | 5/5 | 0.0806 | 0.0093 | 49 | 47 | 2 | 0.024 | 0.0005 | 0.001 | 3 | 0.761 | 0.654 |
| `e61af05` | 2026-11-03 | 5/5 | 0.0808 | 0.0096 | 49 | 47 | 2 | 0.027 | 0.0006 | 0.001 | 3 | 0.766 | 0.663 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0806 | 0.0097 | 49 | 47 | 2 | 0.027 | 0.0006 | 0.001 | 3 | 0.766 | 0.662 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0803 | 0.0097 | 49 | 47 | 2 | 0.026 | 0.0005 | 0.001 | 3 | 0.765 | 0.664 |
| `561bba1` | 2026-11-09 | 5/5 | 0.081 | 0.0097 | 49 | 47 | 2 | 0.023 | 0.0005 | 0.001 | 3 | 0.765 | 0.662 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0857 | 0.0099 | 54 | 52 | 2 | 0.03 | 0.0006 | 0.001 | 3 | 0.768 | 0.679 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0876 | 0.0098 | 54 | 52 | 2 | 0.03 | 0.0006 | 0.001 | 3 | 0.769 | 0.681 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0864 | 0.01 | 54 | 52 | 2 | 0.028 | 0.0005 | 0.001 | 3 | 0.77 | 0.681 |
| `725d165` | 2026-11-10 | 3/3 | 0.0864 | 0.01 | 54 | 52 | 2 | 0.028 | 0.0005 | 0.001 | 3 | 0.771 | 0.682 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0857 | 0.01 | 54 | 52 | 2 | 0.032 | 0.0006 | 0.001 | 3 | 0.771 | 0.681 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0859 | 0.01 | 54 | 52 | 2 | 0.031 | 0.0006 | 0.001 | 3 | 0.771 | 0.682 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0859 | 0.01 | 54 | 52 | 2 | 0.031 | 0.0006 | 0.001 | 3 | 0.773 | 0.681 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0859 | 0.0102 | 54 | 52 | 2 | 0.032 | 0.0006 | 0.001 | 3 | 0.77 | 0.681 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0871 | 0.01 | 54 | 52 | 2 | 0.033 | 0.0006 | 0.001 | 3 | 0.77 | 0.681 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0871 | 0.01 | 54 | 52 | 2 | 0.033 | 0.0006 | 0.001 | 3 | 0.771 | 0.682 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0852 | 0.0097 | 54 | 52 | 2 | 0.029 | 0.0005 | 0.001 | 3 | 0.77 | 0.683 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0852 | 0.0097 | 54 | 52 | 2 | 0.029 | 0.0005 | 0.001 | 3 | 0.771 | 0.681 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0922 | 0.01 | 57 | 55 | 2 | 0.036 | 0.0006 | 0.001 | 3 | 0.937 | 0.707 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0926 | 0.01 | 57 | 55 | 2 | 0.038 | 0.0007 | 0.001 | 3 | 0.938 | 0.707 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0921 | 0.0099 | 57 | 55 | 2 | 0.035 | 0.0006 | 0.001 | 3 | 0.937 | 0.707 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0949 | 0.0101 | 58 | 56 | 2 | 0.036 | 0.0006 | 0.001 | 3 | 0.946 | 0.715 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0972 | 0.0102 | 62 | 60 | 2 | 0.031 | 0.0005 | 0.001 | 6 | 0.953 | 0.721 |
| `de79529` | 2026-12-20 | 3/3 | 0.0961 | 0.01 | 62 | 60 | 2 | 0.031 | 0.0005 | 0.001 | 6 | 0.953 | 0.721 |

### `test_ac4_008_informacion_de_la_unidad_acotada_al_area`

| Campo | Valor |
| --- | --- |
| Salud | 82/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | d7a12ff (2026-11-09 11:22:56) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC4-008] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC4: Selección de área para usuarios con múltiples áreas |
| Descripción del criterio | Si un usuario pertenece a múltiples áreas académicas, debe dársele la oportunidad de seleccionar cuál área académica requiere el espacio de grabación. Esta selección debe ser consistente con la disponibilidad-exclusividad de los bloques horarios. La exclusividad de bloques por área se prueba en US-05 AC6. |
| Descripción del caso de prueba | Información de la unidad acotada al área elegida (comprobar que los compañeros que piden el mismo bloque se informan solo para el área seleccionada, sin exponer los de otras áreas) |
| Nota | Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De los bloques por área de US-05 (`7770bef`) vienen `consultas_db` +3, `consultas_lectura` +3, `memoria_peak_mb` +206 KB, `memoria_final_mb` +14 KB, que no son de US-02. Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90`, `memoria_final_mb:sum_60` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0599 | 0.049 | 0.05 | 0.0526 | 0.05 | Mediana | 0.0599 | 100 |
| Verificación | 0.0009 | 0.0008 | 0.0009 | 0.000894 | 0.0009 | Mediana | 0.0009 | 100 |
| Consultas DB | 37 | 31 | 31 | 32.3 | 31 | Mediana | 37 | 61 |
| Lectura | 36 | 30 | 30 | 31.3 | 30 | Mediana | 36 | 60 |
| Escritura | 1 | 1 | 1 | 1 | 1 | Mediana | 1 | 100 |
| T. DB total | 0.012 | 0.012 | 0.016 | 0.0161 | 0.016 | Mediana | 0.019 | 100 |
| T. DB prom. | 0.0003 | 0.0003 | 0.0005 | 0.000489 | 0.0005 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 4 | 1 | 1 | 1.33 | ≤2 | Absoluta | 4 | 75 |
| Mem. peak | 0.813 | 0.605 | 0.607 | 0.674 | 0.607 | Mediana | 0.813 | 0 |
| Mem. final | 0.445 | 0.429 | 0.431 | 0.435 | 0.431 | Mediana | 0.445 | 94 |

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
| `78208b6` | 2026-10-05 | 0/5 | 0.0405 | 0.0004 | 25 | 24 | 1 | 0.011 | 0.0004 | 0.001 | 1 | 0.569 | 0.336 |
| `124ae67` | 2026-10-05 | 0/5 | 0.0415 | 0.0004 | 25 | 24 | 1 | 0.01 | 0.0004 | 0.001 | 1 | 0.571 | 0.339 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.0409 | 0.0004 | 25 | 24 | 1 | 0.009 | 0.0004 | 0.001 | 1 | 0.571 | 0.338 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.0414 | 0.0004 | 25 | 24 | 1 | 0.014 | 0.0006 | 0.001 | 1 | 0.57 | 0.337 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0423 | 0.0004 | 25 | 24 | 1 | 0.015 | 0.0006 | 0.001 | 1 | 0.571 | 0.338 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0421 | 0.0004 | 25 | 24 | 1 | 0.015 | 0.0006 | 0.001 | 1 | 0.571 | 0.338 |
| `09db5d1` | 2026-10-06 | 0/5 | 0.0417 | 0.0004 | 25 | 24 | 1 | 0.015 | 0.0006 | 0.001 | 1 | 0.572 | 0.34 |
| `528b490` | 2026-10-06 | 0/2 | 0.0421 | 0.0005 | 25 | 24 | 1 | 0.012 | 0.0005 | 0.001 | 1 | 0.572 | 0.339 |
| `45106e9` | 2026-10-09 | 0/5 | 0.0416 | 0.0004 | 25 | 24 | 1 | 0.011 | 0.0004 | 0.001 | 1 | 0.572 | 0.34 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0423 | 0.0004 | 25 | 24 | 1 | 0.014 | 0.0006 | 0.001 | 1 | 0.572 | 0.339 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0.0417 | 0.0004 | 25 | 24 | 1 | 0.011 | 0.0004 | 0.001 | 1 | 0.572 | 0.34 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.0421 | 0.0004 | 25 | 24 | 1 | 0.017 | 0.0007 | 0.001 | 1 | 0.573 | 0.341 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.042 | 0.0004 | 25 | 24 | 1 | 0.013 | 0.0005 | 0.001 | 1 | 0.572 | 0.341 |
| `94b675a` | 2026-10-09 | 0/5 | 0.0414 | 0.0004 | 25 | 24 | 1 | 0.012 | 0.0005 | 0.001 | 1 | 0.572 | 0.34 |
| `2865189` | 2026-10-20 | 0/5 | 0.042 | 0.0004 | 26 | 25 | 1 | 0.011 | 0.0004 | 0.001 | 1 | 0.575 | 0.34 |
| `0036d3b` | 2026-10-30 | 0/5 | 0.0423 | 0.0004 | 26 | 25 | 1 | 0.012 | 0.0005 | 0.001 | 1 | 0.576 | 0.341 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0443 | 0.0004 | 29 | 28 | 1 | 0.011 | 0.0004 | 0.001 | 1 | 0.565 | 0.331 |
| `da01bef` | 2026-11-02 | 0/5 | 0.0446 | 0.0004 | 29 | 28 | 1 | 0.015 | 0.0005 | 0.001 | 1 | 0.567 | 0.332 |
| `29a9106` | 2026-11-02 | 0/5 | 0.0453 | 0.0004 | 29 | 28 | 1 | 0.017 | 0.0006 | 0.001 | 1 | 0.566 | 0.331 |
| `48375c8` | 2026-11-02 | 0/5 | 0.0446 | 0.0004 | 29 | 28 | 1 | 0.013 | 0.0004 | 0.001 | 1 | 0.566 | 0.33 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0449 | 0.0004 | 29 | 28 | 1 | 0.015 | 0.0005 | 0.001 | 1 | 0.567 | 0.331 |
| `b706282` | 2026-11-02 | 0/5 | 0.0453 | 0.0004 | 29 | 28 | 1 | 0.016 | 0.0006 | 0.001 | 1 | 0.566 | 0.332 |
| `e61af05` | 2026-11-03 | 0/5 | 0.0452 | 0.0004 | 29 | 28 | 1 | 0.015 | 0.0005 | 0.001 | 1 | 0.566 | 0.334 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0.0443 | 0.0004 | 29 | 28 | 1 | 0.015 | 0.0005 | 0.001 | 1 | 0.565 | 0.331 |
| `be6edc7` | 2026-11-09 | 0/5 | 0.0454 | 0.0004 | 29 | 28 | 1 | 0.017 | 0.0006 | 0.001 | 1 | 0.567 | 0.332 |
| `561bba1` | 2026-11-09 | 0/5 | 0.0454 | 0.0004 | 29 | 28 | 1 | 0.015 | 0.0005 | 0.001 | 1 | 0.566 | 0.332 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0496 | 0.0009 | 31 | 30 | 1 | 0.013 | 0.0004 | 0.001 | 1 | 0.605 | 0.429 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0505 | 0.0009 | 31 | 30 | 1 | 0.018 | 0.0006 | 0.001 | 1 | 0.607 | 0.432 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0498 | 0.0009 | 31 | 30 | 1 | 0.016 | 0.0005 | 0.001 | 1 | 0.605 | 0.431 |
| `725d165` | 2026-11-10 | 3/3 | 0.0498 | 0.0009 | 31 | 30 | 1 | 0.016 | 0.0005 | 0.001 | 1 | 0.605 | 0.431 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.049 | 0.0009 | 31 | 30 | 1 | 0.016 | 0.0005 | 0.001 | 1 | 0.605 | 0.43 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0501 | 0.0009 | 31 | 30 | 1 | 0.016 | 0.0005 | 0.001 | 1 | 0.607 | 0.431 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0501 | 0.0009 | 31 | 30 | 1 | 0.016 | 0.0005 | 0.001 | 1 | 0.607 | 0.431 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0492 | 0.0009 | 31 | 30 | 1 | 0.013 | 0.0004 | 0.001 | 1 | 0.608 | 0.431 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0499 | 0.0009 | 31 | 30 | 1 | 0.017 | 0.0005 | 0.001 | 1 | 0.605 | 0.429 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0499 | 0.0009 | 31 | 30 | 1 | 0.017 | 0.0005 | 0.001 | 1 | 0.606 | 0.431 |
| `69c938b` | 2026-12-15 | 5/5 | 0.05 | 0.0009 | 31 | 30 | 1 | 0.019 | 0.0006 | 0.001 | 1 | 0.606 | 0.431 |
| `eed76db` | 2026-12-15 | 3/3 | 0.05 | 0.0009 | 31 | 30 | 1 | 0.019 | 0.0006 | 0.001 | 1 | 0.607 | 0.431 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0572 | 0.0008 | 34 | 33 | 1 | 0.015 | 0.0004 | 0.001 | 1 | 0.809 | 0.441 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0575 | 0.0009 | 34 | 33 | 1 | 0.019 | 0.0006 | 0.001 | 1 | 0.808 | 0.441 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0575 | 0.0009 | 34 | 33 | 1 | 0.017 | 0.0005 | 0.001 | 1 | 0.809 | 0.442 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0574 | 0.0009 | 34 | 33 | 1 | 0.019 | 0.0006 | 0.001 | 1 | 0.809 | 0.442 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0599 | 0.0009 | 37 | 36 | 1 | 0.012 | 0.0003 | 0.001 | 4 | 0.813 | 0.445 |
| `de79529` | 2026-12-20 | 3/3 | 0.0599 | 0.0009 | 37 | 36 | 1 | 0.012 | 0.0003 | 0.001 | 4 | 0.813 | 0.445 |

### `test_ac5_001_registro_con_estado_pendiente`

| Campo | Valor |
| --- | --- |
| Salud | 66/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 09db5d1 (2026-10-06 00:14:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC5-001] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC5: Registro con estado de validación pendiente |
| Descripción del criterio | Una vez enviada la solicitud, debe quedar registrada en sistema con estado de validación pendiente. |
| Descripción del caso de prueba | Registro de la solicitud con estado de validación pendiente (confirmar que la solicitud enviada queda guardada como pendiente de validación, sin confirmación habilitada y sin datos de resolución) |
| Nota | Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De los bloques por área de US-05 (`7770bef`) vienen `consultas_db` +4, `consultas_lectura` +4, `memoria_peak_mb` +10 KB, que no son de US-02. Las etiquetas `consultas_db:sum_30`, `consultas_lectura:sum_30`, `memoria_peak_mb:sum_50` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.<br><br>Costo explicado: `consultas_lectura` +8 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011) y +1 en `63c714a` (el bloqueo de la cuenta al enviar, que impide que una sanción y un envío se crucen). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0435 | 0.0192 | 0.0245 | 0.0285 | 0.0245 | Mediana | 0.0436 | 63 |
| Verificación | 0.0012 | 0.0011 | 0.0011 | 0.00114 | 0.0011 | Mediana | 0.0012 | 100 |
| Consultas DB | 43 | 20 | 24 | 28.1 | 24 | Mediana | 43 | 0 |
| Lectura | 40 | 17 | 21 | 25.1 | 21 | Mediana | 40 | 0 |
| Escritura | 3 | 3 | 3 | 3 | 3 | Mediana | 3 | 100 |
| T. DB total | 0.02 | 0.007 | 0.011 | 0.0127 | 0.011 | Mediana | 0.022 | 100 |
| T. DB prom. | 0.0005 | 0.0002 | 0.00045 | 0.000429 | 0.00045 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 17 | 3 | 5 | 7.47 | ≤2 | Absoluta | 17 | 0 |
| Mem. peak | 0.424 | 0.373 | 0.386 | 0.391 | 0.386 | Mediana | 0.424 | 69 |
| Mem. final | 0.0933 | 0.0571 | 0.0663 | 0.0699 | 0.0663 | Mediana | 0.0933 | 24 |

#### Observaciones QA

| Prioridad | Comentario |
| --- | --- |
| Baja | Costo evitable en `main` (`d9c19fc`): el envío del paso 3 revisa el mismo horario cuatro veces. Un envío con 1 bloque hace 41 consultas, 13 de ellas repetidas.<br>Causa: `solicitar` (`solicitudes/views.py`, línea 415) llama a `motivo_horario_invalido` en toda petición del paso 2 o 3; `guardar_solicitud_completa` (`solicitudes/services.py`, línea 228) la vuelve a llamar, y cada `SolicitudBloque` pasa por `full_clean()` y luego por `save()`, que llama otra vez a `clean()` (`solicitudes/models.py`, líneas 373 y 423).<br>Corrección: dejar una sola revisión del horario dentro de la transacción del envío (la de `guardar_solicitud_completa`) y no repetir `clean()` en `save()` cuando el objeto ya pasó por `full_clean()`.<br>Impacto: la primera revisión es la que exige AC3-011 y se mantiene; las otras tres son costo de cada envío. No cambia lo que se acepta o se rechaza. |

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
| `dc057b4` | 2026-10-04 | 0/5 | 0.0251 | 0.0004 | 23 | 20 | 3 | 0.007 | 0.0003 | 0.001 | 4 | 0.438 | 0.125 |
| `23d383d` | 2026-10-04 | 0/5 | 0.0241 | 0.0004 | 23 | 20 | 3 | 0.005 | 0.0002 | 0.001 | 4 | 0.437 | 0.124 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0.0253 | 0.0004 | 23 | 20 | 3 | 0.008 | 0.0003 | 0.001 | 4 | 0.436 | 0.124 |
| `78208b6` | 2026-10-05 | 0/5 | 0.0195 | 0.0011 | 20 | 17 | 3 | 0.009 | 0.0005 | 0.001 | 3 | 0.371 | 0.0563 |
| `124ae67` | 2026-10-05 | 0/5 | 0.019 | 0.0012 | 20 | 17 | 3 | 0.007 | 0.0003 | 0.001 | 3 | 0.373 | 0.0576 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.0192 | 0.0012 | 20 | 17 | 3 | 0.007 | 0.0003 | 0.001 | 3 | 0.372 | 0.0567 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.0189 | 0.0011 | 20 | 17 | 3 | 0.007 | 0.0003 | 0.001 | 3 | 0.372 | 0.0558 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0198 | 0.0011 | 20 | 17 | 3 | 0.007 | 0.0003 | 0.001 | 3 | 0.372 | 0.0564 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.02 | 0.0012 | 20 | 17 | 3 | 0.008 | 0.0004 | 0.001 | 3 | 0.373 | 0.0577 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0195 | 0.0011 | 20 | 17 | 3 | 0.007 | 0.0003 | 0.001 | 3 | 0.373 | 0.0573 |
| `528b490` | 2026-10-06 | 3/3 | 0.0195 | 0.0011 | 20 | 17 | 3 | 0.007 | 0.0003 | 0.001 | 3 | 0.374 | 0.0583 |
| `45106e9` | 2026-10-09 | 3/3 | 0.0195 | 0.0011 | 20 | 17 | 3 | 0.007 | 0.0003 | 0.001 | 3 | 0.373 | 0.0575 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0195 | 0.0011 | 20 | 17 | 3 | 0.007 | 0.0003 | 0.001 | 3 | 0.373 | 0.0576 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0192 | 0.0011 | 20 | 17 | 3 | 0.007 | 0.0003 | 0.001 | 3 | 0.373 | 0.0578 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0192 | 0.0011 | 20 | 17 | 3 | 0.007 | 0.0003 | 0.001 | 3 | 0.374 | 0.058 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0192 | 0.0011 | 20 | 17 | 3 | 0.007 | 0.0003 | 0.001 | 3 | 0.373 | 0.0571 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0197 | 0.0011 | 20 | 17 | 3 | 0.008 | 0.0004 | 0.001 | 3 | 0.373 | 0.0578 |
| `2865189` | 2026-10-20 | 5/5 | 0.0211 | 0.0011 | 22 | 19 | 3 | 0.01 | 0.0005 | 0.001 | 4 | 0.379 | 0.0621 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0216 | 0.0011 | 22 | 19 | 3 | 0.008 | 0.0004 | 0.001 | 4 | 0.378 | 0.0615 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0241 | 0.0011 | 24 | 21 | 3 | 0.01 | 0.0004 | 0.001 | 5 | 0.384 | 0.0648 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0243 | 0.0011 | 24 | 21 | 3 | 0.011 | 0.0005 | 0.001 | 5 | 0.384 | 0.0646 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0236 | 0.0012 | 24 | 21 | 3 | 0.01 | 0.0004 | 0.001 | 5 | 0.386 | 0.0662 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0236 | 0.0012 | 24 | 21 | 3 | 0.01 | 0.0004 | 0.001 | 5 | 0.385 | 0.0651 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0236 | 0.0012 | 24 | 21 | 3 | 0.01 | 0.0004 | 0.001 | 5 | 0.385 | 0.065 |
| `b706282` | 2026-11-02 | 5/5 | 0.0238 | 0.0011 | 24 | 21 | 3 | 0.01 | 0.0004 | 0.001 | 5 | 0.385 | 0.0653 |
| `e61af05` | 2026-11-03 | 3/3 | 0.0238 | 0.0011 | 24 | 21 | 3 | 0.01 | 0.0004 | 0.001 | 5 | 0.385 | 0.0657 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0242 | 0.0012 | 24 | 21 | 3 | 0.011 | 0.0005 | 0.001 | 5 | 0.385 | 0.0659 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0232 | 0.0012 | 24 | 21 | 3 | 0.011 | 0.0005 | 0.001 | 5 | 0.386 | 0.0664 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0247 | 0.0011 | 24 | 21 | 3 | 0.01 | 0.0004 | 0.001 | 5 | 0.385 | 0.0654 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0339 | 0.0012 | 32 | 29 | 3 | 0.017 | 0.0005 | 0.001 | 10 | 0.397 | 0.0736 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0335 | 0.0011 | 32 | 29 | 3 | 0.015 | 0.0005 | 0.001 | 10 | 0.397 | 0.0744 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0337 | 0.0011 | 32 | 29 | 3 | 0.017 | 0.0005 | 0.001 | 10 | 0.397 | 0.0736 |
| `725d165` | 2026-11-10 | 3/3 | 0.0337 | 0.0011 | 32 | 29 | 3 | 0.017 | 0.0005 | 0.001 | 10 | 0.397 | 0.0739 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0334 | 0.0012 | 32 | 29 | 3 | 0.015 | 0.0005 | 0.001 | 10 | 0.397 | 0.0746 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0332 | 0.0012 | 32 | 29 | 3 | 0.014 | 0.0004 | 0.001 | 10 | 0.397 | 0.0746 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0332 | 0.0012 | 32 | 29 | 3 | 0.014 | 0.0004 | 0.001 | 10 | 0.396 | 0.0737 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0325 | 0.0011 | 33 | 30 | 3 | 0.007 | 0.0002 | 0.001 | 10 | 0.4 | 0.0773 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0343 | 0.0011 | 33 | 30 | 3 | 0.018 | 0.0005 | 0.001 | 10 | 0.399 | 0.0764 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0343 | 0.0011 | 33 | 30 | 3 | 0.018 | 0.0005 | 0.001 | 10 | 0.4 | 0.0765 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0339 | 0.0011 | 33 | 30 | 3 | 0.017 | 0.0005 | 0.001 | 10 | 0.4 | 0.0767 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0339 | 0.0011 | 33 | 30 | 3 | 0.016 | 0.0005 | 0.001 | 10 | 0.4 | 0.0766 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0388 | 0.0012 | 37 | 34 | 3 | 0.022 | 0.0006 | 0.001 | 12 | 0.411 | 0.0818 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0384 | 0.0011 | 37 | 34 | 3 | 0.019 | 0.0005 | 0.001 | 12 | 0.411 | 0.0826 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0389 | 0.0012 | 37 | 34 | 3 | 0.02 | 0.0005 | 0.001 | 12 | 0.41 | 0.0815 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0379 | 0.0012 | 37 | 34 | 3 | 0.017 | 0.0005 | 0.001 | 12 | 0.411 | 0.0818 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0436 | 0.0012 | 43 | 40 | 3 | 0.022 | 0.0005 | 0.001 | 17 | 0.424 | 0.0933 |
| `de79529` | 2026-12-20 | 3/3 | 0.0435 | 0.0012 | 43 | 40 | 3 | 0.02 | 0.0005 | 0.001 | 17 | 0.424 | 0.0933 |

### `test_ac5_002_confirmacion_del_envio_al_solicitante`

| Campo | Valor |
| --- | --- |
| Salud | 72/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 78208b6 (2026-10-05 10:33:21) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC5-002] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC5: Registro con estado de validación pendiente |
| Descripción del criterio | Una vez enviada la solicitud, debe quedar registrada en sistema con estado de validación pendiente. |
| Descripción del caso de prueba | Confirmación del envío al solicitante (verificar que tras enviar se muestra el número de la solicitud y su estado en revisión, y que esa confirmación solo es accesible para su dueño) |
| Nota | Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De los avisos de US-03 (`da01bef`) y de los bloques por área de US-05 (`7770bef`) vienen `consultas_db` +5, `consultas_lectura` +5, `memoria_peak_mb` +50 KB, que no son de US-02. Las etiquetas `consultas_db:sum_40`, `consultas_lectura:sum_40`, `memoria_peak_mb:sum_60` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.<br><br>Costo explicado: `consultas_lectura` +8 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011) y +1 en `63c714a` (el bloqueo de la cuenta al enviar, que impide que una sanción y un envío se crucen). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0647 | 0.0357 | 0.0473 | 0.048 | 0.0473 | Mediana | 0.0647 | 84 |
| Verificación | 0.0028 | 0.0025 | 0.00275 | 0.00271 | 0.00275 | Mediana | 0.0029 | 100 |
| Consultas DB | 55 | 30 | 36 | 38.3 | 36 | Mediana | 55 | 0 |
| Lectura | 52 | 27 | 33 | 35.3 | 33 | Mediana | 52 | 0 |
| Escritura | 3 | 3 | 3 | 3 | 3 | Mediana | 3 | 100 |
| T. DB total | 0.018 | 0.008 | 0.016 | 0.016 | 0.016 | Mediana | 0.026 | 100 |
| T. DB prom. | 0.0003 | 0.0003 | 0.0004 | 0.000405 | 0.0004 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 17 | 3 | 5 | 6.86 | ≤2 | Absoluta | 17 | 0 |
| Mem. peak | 0.424 | 0.371 | 0.385 | 0.389 | 0.385 | Mediana | 0.424 | 68 |
| Mem. final | 0.299 | 0.227 | 0.267 | 0.26 | 0.267 | Mediana | 0.299 | 64 |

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
| `dc057b4` | 2026-10-04 | 0/5 | 0.0246 | 0 | 23 | 20 | 3 | 0.005 | 0.0002 | 0.001 | 4 | 0.439 | 0.128 |
| `23d383d` | 2026-10-04 | 0/5 | 0.0256 | 0 | 23 | 20 | 3 | 0.008 | 0.0003 | 0.001 | 4 | 0.435 | 0.124 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0.0256 | 0 | 23 | 20 | 3 | 0.009 | 0.0004 | 0.001 | 4 | 0.437 | 0.126 |
| `78208b6` | 2026-10-05 | 5/5 | 0.0357 | 0.0025 | 30 | 27 | 3 | 0.008 | 0.0003 | 0.001 | 3 | 0.371 | 0.227 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0366 | 0.0025 | 30 | 27 | 3 | 0.01 | 0.0003 | 0.001 | 3 | 0.372 | 0.229 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.036 | 0.0025 | 30 | 27 | 3 | 0.008 | 0.0003 | 0.001 | 3 | 0.372 | 0.228 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0366 | 0.0025 | 30 | 27 | 3 | 0.01 | 0.0003 | 0.001 | 3 | 0.373 | 0.229 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0366 | 0.0025 | 30 | 27 | 3 | 0.01 | 0.0003 | 0.001 | 3 | 0.372 | 0.228 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0366 | 0.0025 | 30 | 27 | 3 | 0.01 | 0.0003 | 0.001 | 3 | 0.373 | 0.228 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0365 | 0.0026 | 30 | 27 | 3 | 0.009 | 0.0003 | 0.001 | 3 | 0.372 | 0.235 |
| `528b490` | 2026-10-06 | 3/3 | 0.0365 | 0.0026 | 30 | 27 | 3 | 0.009 | 0.0003 | 0.001 | 3 | 0.373 | 0.236 |
| `45106e9` | 2026-10-09 | 3/3 | 0.0365 | 0.0026 | 30 | 27 | 3 | 0.009 | 0.0003 | 0.001 | 3 | 0.373 | 0.235 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0365 | 0.0026 | 30 | 27 | 3 | 0.009 | 0.0003 | 0.001 | 3 | 0.373 | 0.236 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0365 | 0.0026 | 30 | 27 | 3 | 0.009 | 0.0003 | 0.001 | 3 | 0.372 | 0.235 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0365 | 0.0026 | 30 | 27 | 3 | 0.009 | 0.0003 | 0.001 | 3 | 0.372 | 0.235 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0365 | 0.0026 | 30 | 27 | 3 | 0.009 | 0.0003 | 0.001 | 3 | 0.373 | 0.236 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0369 | 0.0026 | 30 | 27 | 3 | 0.01 | 0.0003 | 0.001 | 3 | 0.373 | 0.236 |
| `2865189` | 2026-10-20 | 5/5 | 0.0407 | 0.0026 | 33 | 30 | 3 | 0.013 | 0.0004 | 0.001 | 4 | 0.377 | 0.238 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0405 | 0.0026 | 33 | 30 | 3 | 0.013 | 0.0004 | 0.001 | 4 | 0.379 | 0.239 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0432 | 0.0026 | 35 | 32 | 3 | 0.016 | 0.0005 | 0.001 | 5 | 0.384 | 0.242 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0461 | 0.0027 | 36 | 33 | 3 | 0.017 | 0.0005 | 0.001 | 5 | 0.384 | 0.264 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0471 | 0.0026 | 36 | 33 | 3 | 0.016 | 0.0004 | 0.001 | 5 | 0.385 | 0.263 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0471 | 0.0026 | 36 | 33 | 3 | 0.016 | 0.0004 | 0.001 | 5 | 0.385 | 0.264 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0471 | 0.0026 | 36 | 33 | 3 | 0.016 | 0.0004 | 0.001 | 5 | 0.385 | 0.262 |
| `b706282` | 2026-11-02 | 5/5 | 0.0473 | 0.0027 | 36 | 33 | 3 | 0.017 | 0.0005 | 0.001 | 5 | 0.385 | 0.263 |
| `e61af05` | 2026-11-03 | 5/5 | 0.0476 | 0.0028 | 36 | 33 | 3 | 0.015 | 0.0004 | 0.001 | 5 | 0.386 | 0.271 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0476 | 0.0028 | 36 | 33 | 3 | 0.018 | 0.0005 | 0.001 | 5 | 0.385 | 0.27 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0473 | 0.0028 | 36 | 33 | 3 | 0.013 | 0.0004 | 0.001 | 5 | 0.385 | 0.27 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0472 | 0.0028 | 36 | 33 | 3 | 0.016 | 0.0004 | 0.001 | 5 | 0.386 | 0.271 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0573 | 0.0028 | 44 | 41 | 3 | 0.021 | 0.0005 | 0.001 | 10 | 0.398 | 0.277 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0577 | 0.0028 | 44 | 41 | 3 | 0.022 | 0.0005 | 0.001 | 10 | 0.397 | 0.277 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0576 | 0.0029 | 44 | 41 | 3 | 0.023 | 0.0005 | 0.001 | 10 | 0.397 | 0.276 |
| `725d165` | 2026-11-10 | 3/3 | 0.0576 | 0.0029 | 44 | 41 | 3 | 0.023 | 0.0005 | 0.001 | 10 | 0.398 | 0.278 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0557 | 0.0029 | 44 | 41 | 3 | 0.021 | 0.0005 | 0.001 | 10 | 0.397 | 0.278 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0556 | 0.0028 | 44 | 41 | 3 | 0.017 | 0.0004 | 0.001 | 10 | 0.398 | 0.278 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0556 | 0.0028 | 44 | 41 | 3 | 0.017 | 0.0004 | 0.001 | 10 | 0.398 | 0.278 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0569 | 0.0029 | 45 | 42 | 3 | 0.023 | 0.0005 | 0.001 | 10 | 0.4 | 0.279 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0572 | 0.0029 | 45 | 42 | 3 | 0.022 | 0.0005 | 0.001 | 10 | 0.4 | 0.278 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0572 | 0.0029 | 45 | 42 | 3 | 0.022 | 0.0005 | 0.001 | 10 | 0.4 | 0.28 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0567 | 0.0028 | 45 | 42 | 3 | 0.026 | 0.0006 | 0.001 | 10 | 0.4 | 0.28 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0567 | 0.0028 | 45 | 42 | 3 | 0.025 | 0.0006 | 0.001 | 10 | 0.4 | 0.28 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0604 | 0.0029 | 49 | 46 | 3 | 0.02 | 0.0004 | 0.001 | 12 | 0.411 | 0.287 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0607 | 0.0028 | 49 | 46 | 3 | 0.025 | 0.0005 | 0.001 | 12 | 0.41 | 0.285 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0608 | 0.0028 | 49 | 46 | 3 | 0.025 | 0.0005 | 0.001 | 12 | 0.411 | 0.285 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0614 | 0.0029 | 49 | 46 | 3 | 0.02 | 0.0004 | 0.001 | 12 | 0.411 | 0.285 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0647 | 0.0028 | 55 | 52 | 3 | 0.018 | 0.0003 | 0.001 | 17 | 0.424 | 0.299 |
| `de79529` | 2026-12-20 | 3/3 | 0.0647 | 0.0028 | 55 | 52 | 3 | 0.018 | 0.0003 | 0.001 | 17 | 0.424 | 0.299 |

### `test_ac5_003_estado_pendiente_visible_para_solicitante_y_validador`

| Campo | Valor |
| --- | --- |
| Salud | 92/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 09db5d1 (2026-10-06 00:14:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC5-003] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC5: Registro con estado de validación pendiente |
| Descripción del criterio | Una vez enviada la solicitud, debe quedar registrada en sistema con estado de validación pendiente. |
| Descripción del caso de prueba | Visibilidad del estado pendiente para el solicitante y el validador (asegurar que la solicitud aparece en revisión en el historial del solicitante y como pendiente en la bandeja de validación) |
| Nota | El envío va en el Setup porque el criterio es lo que ve la otra pantalla: la Ejecución mide solo esa consulta, y el registro de la solicitud lo miden AC5-001 y AC10-003.<br><br>Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De los avisos de US-03 (`da01bef`) y de los bloques por área de US-05 (`7770bef`) vienen `consultas_db` +7, `consultas_lectura` +7, `memoria_peak_mb` +131 KB, que no son de US-02. Las etiquetas `consultas_db:sum_40`, `consultas_lectura:sum_40`, `memoria_peak_mb:sum_70` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.<br><br>Las otras pantallas son Mis solicitudes (US-09) y el panel del validador (US-07): un cambio de esas páginas cambia también las métricas de este caso. Si baja su salud sin cambios de US-02, corresponde un ajuste `sum` sobre la métrica afectada, con su motivo aquí.<br><br>Costo explicado: `consultas_lectura` +8 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011) y +1 en `63c714a` (el bloqueo de la cuenta al enviar, que impide que una sanción y un envío se crucen). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0472 | 0.0343 | 0.0443 | 0.0421 | 0.0443 | Mediana | 0.0474 | 100 |
| Verificación | 0.0028 | 0.0025 | 0.0027 | 0.00266 | 0.0027 | Mediana | 0.0028 | 100 |
| Consultas DB | 26 | 19 | 25 | 23.6 | 25 | Mediana | 26 | 92 |
| Lectura | 26 | 19 | 25 | 23.6 | 25 | Mediana | 26 | 92 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.015 | 0.011 | 0.015 | 0.0146 | 0.015 | Mediana | 0.019 | 100 |
| T. DB prom. | 0.0006 | 0.0005 | 0.0006 | 0.000616 | 0.0006 | Mediana | 0.0008 | 100 |
| Consulta lenta | 0.002 | 0.002 | 0.002 | 0.002 | 0.002 | Mediana | 0.002 | 100 |
| Duplicadas (abs.) | 3 | 1 | 3 | 2.45 | ≤2 | Absoluta | 3 | 88 |
| Mem. peak | 0.659 | 0.522 | 0.566 | 0.569 | 0.566 | Mediana | 0.659 | 40 |
| Mem. final | 0.257 | 0.213 | 0.248 | 0.239 | 0.248 | Mediana | 0.257 | 98 |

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
| `dc057b4` | 2026-10-04 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00377 | 0.00247 |
| `23d383d` | 2026-10-04 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00377 | 0.00247 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00377 | 0.00247 |
| `78208b6` | 2026-10-05 | 0/5 | 0.0255 | 0.0027 | 13 | 13 | 0 | 0.006 | 0.0005 | 0.001 | 1 | 0.443 | 0.164 |
| `124ae67` | 2026-10-05 | 0/5 | 0.0308 | 0.0025 | 18 | 18 | 0 | 0.01 | 0.0006 | 0.001 | 1 | 0.457 | 0.182 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.0302 | 0.0025 | 17 | 17 | 0 | 0.01 | 0.0006 | 0.001 | 1 | 0.462 | 0.181 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.03 | 0.0024 | 17 | 17 | 0 | 0.007 | 0.0004 | 0.001 | 1 | 0.461 | 0.18 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0301 | 0.0025 | 17 | 17 | 0 | 0.007 | 0.0004 | 0.001 | 1 | 0.461 | 0.18 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0308 | 0.0025 | 17 | 17 | 0 | 0.009 | 0.0005 | 0.001 | 1 | 0.462 | 0.181 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0349 | 0.0025 | 19 | 19 | 0 | 0.011 | 0.0006 | 0.002 | 1 | 0.529 | 0.214 |
| `528b490` | 2026-10-06 | 3/3 | 0.0349 | 0.0025 | 19 | 19 | 0 | 0.011 | 0.0006 | 0.002 | 1 | 0.529 | 0.214 |
| `45106e9` | 2026-10-09 | 3/3 | 0.0349 | 0.0025 | 19 | 19 | 0 | 0.011 | 0.0006 | 0.002 | 1 | 0.528 | 0.213 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0349 | 0.0025 | 19 | 19 | 0 | 0.011 | 0.0006 | 0.002 | 1 | 0.528 | 0.214 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0349 | 0.0025 | 19 | 19 | 0 | 0.011 | 0.0006 | 0.002 | 1 | 0.527 | 0.213 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0349 | 0.0025 | 19 | 19 | 0 | 0.011 | 0.0006 | 0.002 | 1 | 0.53 | 0.215 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0344 | 0.0025 | 19 | 19 | 0 | 0.011 | 0.0006 | 0.002 | 1 | 0.529 | 0.214 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0343 | 0.0026 | 19 | 19 | 0 | 0.012 | 0.0006 | 0.002 | 1 | 0.529 | 0.215 |
| `2865189` | 2026-10-20 | 5/5 | 0.0361 | 0.0025 | 20 | 20 | 0 | 0.013 | 0.0007 | 0.002 | 1 | 0.529 | 0.214 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0362 | 0.0026 | 20 | 20 | 0 | 0.013 | 0.0007 | 0.002 | 1 | 0.531 | 0.216 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0384 | 0.0025 | 23 | 23 | 0 | 0.012 | 0.0005 | 0.002 | 2 | 0.522 | 0.221 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0431 | 0.0026 | 25 | 25 | 0 | 0.014 | 0.0006 | 0.002 | 3 | 0.544 | 0.242 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0435 | 0.0026 | 25 | 25 | 0 | 0.016 | 0.0006 | 0.002 | 3 | 0.548 | 0.243 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0435 | 0.0026 | 25 | 25 | 0 | 0.016 | 0.0006 | 0.002 | 3 | 0.545 | 0.24 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0435 | 0.0026 | 25 | 25 | 0 | 0.016 | 0.0006 | 0.002 | 3 | 0.547 | 0.242 |
| `b706282` | 2026-11-02 | 5/5 | 0.043 | 0.0026 | 25 | 25 | 0 | 0.014 | 0.0006 | 0.002 | 3 | 0.55 | 0.242 |
| `e61af05` | 2026-11-03 | 5/5 | 0.0443 | 0.0027 | 25 | 25 | 0 | 0.019 | 0.0008 | 0.002 | 3 | 0.567 | 0.25 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0441 | 0.0027 | 25 | 25 | 0 | 0.016 | 0.0006 | 0.002 | 3 | 0.563 | 0.246 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0444 | 0.0027 | 25 | 25 | 0 | 0.013 | 0.0005 | 0.002 | 3 | 0.566 | 0.248 |
| `561bba1` | 2026-11-09 | 5/5 | 0.045 | 0.0027 | 25 | 25 | 0 | 0.018 | 0.0007 | 0.002 | 3 | 0.566 | 0.248 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0443 | 0.0027 | 25 | 25 | 0 | 0.016 | 0.0006 | 0.002 | 3 | 0.565 | 0.247 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0446 | 0.0027 | 25 | 25 | 0 | 0.017 | 0.0007 | 0.002 | 3 | 0.566 | 0.249 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0447 | 0.0028 | 25 | 25 | 0 | 0.017 | 0.0007 | 0.002 | 3 | 0.578 | 0.251 |
| `725d165` | 2026-11-10 | 3/3 | 0.0447 | 0.0028 | 25 | 25 | 0 | 0.017 | 0.0007 | 0.002 | 3 | 0.576 | 0.25 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0445 | 0.0027 | 25 | 25 | 0 | 0.012 | 0.0005 | 0.002 | 3 | 0.577 | 0.25 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0447 | 0.0027 | 25 | 25 | 0 | 0.013 | 0.0005 | 0.002 | 3 | 0.576 | 0.249 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0447 | 0.0027 | 25 | 25 | 0 | 0.013 | 0.0005 | 0.002 | 3 | 0.574 | 0.248 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0444 | 0.0027 | 25 | 25 | 0 | 0.015 | 0.0006 | 0.002 | 3 | 0.576 | 0.25 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0447 | 0.0028 | 25 | 25 | 0 | 0.016 | 0.0006 | 0.002 | 3 | 0.576 | 0.25 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0447 | 0.0028 | 25 | 25 | 0 | 0.016 | 0.0006 | 0.002 | 3 | 0.577 | 0.25 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0443 | 0.0027 | 25 | 25 | 0 | 0.016 | 0.0006 | 0.002 | 3 | 0.576 | 0.249 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0443 | 0.0027 | 25 | 25 | 0 | 0.016 | 0.0006 | 0.002 | 3 | 0.575 | 0.249 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0468 | 0.0028 | 26 | 26 | 0 | 0.018 | 0.0007 | 0.002 | 3 | 0.648 | 0.25 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.047 | 0.0028 | 26 | 26 | 0 | 0.016 | 0.0006 | 0.002 | 3 | 0.65 | 0.252 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0474 | 0.0027 | 26 | 26 | 0 | 0.018 | 0.0007 | 0.002 | 3 | 0.649 | 0.251 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0471 | 0.0028 | 26 | 26 | 0 | 0.018 | 0.0007 | 0.002 | 3 | 0.649 | 0.251 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0472 | 0.0028 | 26 | 26 | 0 | 0.015 | 0.0006 | 0.002 | 3 | 0.659 | 0.257 |
| `de79529` | 2026-12-20 | 3/3 | 0.0472 | 0.0028 | 26 | 26 | 0 | 0.015 | 0.0006 | 0.002 | 3 | 0.659 | 0.257 |

### `test_ac5_004_atomicidad_del_registro_ante_un_error`

| Campo | Valor |
| --- | --- |
| Salud | 69/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | dc057b4 (2026-10-04 18:47:15) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC5-004] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC5: Registro con estado de validación pendiente |
| Descripción del criterio | Una vez enviada la solicitud, debe quedar registrada en sistema con estado de validación pendiente. |
| Descripción del caso de prueba | Atomicidad del registro ante un error (garantizar que si el envío falla en cualquier punto no quedan solicitudes, bloques ni acompañantes registrados a medias) |
| Nota | El fallo se inyecta con `mock.patch.object(Acompanante.objects, "create", side_effect=DatabaseError)`, el último paso del registro; el cliente HTTP devuelve el error interno como respuesta (`raise_request_exception = False`).<br><br>Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De los bloques por área de US-05 (`7770bef`) y de los avisos de US-03 (`da01bef`) vienen `consultas_db` +6, `consultas_lectura` +6, `memoria_peak_mb` +29 KB, que no son de US-02. Las etiquetas `consultas_db:sum_40`, `consultas_lectura:sum_40`, `memoria_peak_mb:sum_50` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.<br><br>Costo explicado: `consultas_lectura` +10 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011) y +1 en `63c714a` (el bloqueo de la cuenta al enviar, que impide que una sanción y un envío se crucen). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.06 | 0.0276 | 0.0363 | 0.039 | 0.0363 | Mediana | 0.06 | 62 |
| Verificación | 0.0022 | 0.002 | 0.0022 | 0.00222 | 0.0022 | Mediana | 0.0024 | 100 |
| Consultas DB | 56 | 27 | 33 | 36.1 | 33 | Mediana | 56 | 0 |
| Lectura | 53 | 24 | 30 | 33.1 | 30 | Mediana | 53 | 0 |
| Escritura | 3 | 3 | 3 | 3 | 3 | Mediana | 3 | 100 |
| T. DB total | 0.027 | 0.006 | 0.015 | 0.0147 | 0.015 | Mediana | 0.029 | 100 |
| T. DB prom. | 0.0005 | 0.0002 | 0.0004 | 0.000394 | 0.0004 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 25 | 6 | 10 | 11.9 | ≤2 | Absoluta | 25 | 0 |
| Mem. peak | 0.627 | 0.51 | 0.562 | 0.563 | 0.562 | Mediana | 0.627 | 60 |
| Mem. final | 0.555 | 0.459 | 0.506 | 0.505 | 0.506 | Mediana | 0.555 | 67 |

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
| `dc057b4` | 2026-10-04 | 5/5 | 0.0311 | 0.0022 | 32 | 29 | 3 | 0.008 | 0.0003 | 0.001 | 9 | 0.516 | 0.465 |
| `23d383d` | 2026-10-04 | 5/5 | 0.0316 | 0.0022 | 32 | 29 | 3 | 0.008 | 0.0003 | 0.001 | 9 | 0.517 | 0.466 |
| `b7b9a84` | 2026-10-04 | 5/5 | 0.0326 | 0.0022 | 32 | 29 | 3 | 0.01 | 0.0003 | 0.001 | 9 | 0.517 | 0.466 |
| `78208b6` | 2026-10-05 | 5/5 | 0.0287 | 0.0021 | 27 | 24 | 3 | 0.006 | 0.0002 | 0.001 | 6 | 0.51 | 0.459 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0289 | 0.0023 | 27 | 24 | 3 | 0.008 | 0.0003 | 0.001 | 6 | 0.522 | 0.471 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0288 | 0.0022 | 27 | 24 | 3 | 0.009 | 0.0003 | 0.001 | 6 | 0.526 | 0.475 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0286 | 0.0023 | 27 | 24 | 3 | 0.01 | 0.0004 | 0.001 | 6 | 0.527 | 0.475 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0286 | 0.0023 | 27 | 24 | 3 | 0.01 | 0.0004 | 0.001 | 6 | 0.526 | 0.474 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0286 | 0.0023 | 27 | 24 | 3 | 0.01 | 0.0004 | 0.001 | 6 | 0.526 | 0.475 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0288 | 0.0023 | 27 | 24 | 3 | 0.009 | 0.0003 | 0.001 | 6 | 0.53 | 0.478 |
| `528b490` | 2026-10-06 | 3/3 | 0.0288 | 0.0023 | 27 | 24 | 3 | 0.008 | 0.0003 | 0.001 | 6 | 0.531 | 0.48 |
| `45106e9` | 2026-10-09 | 3/3 | 0.0288 | 0.0023 | 27 | 24 | 3 | 0.008 | 0.0003 | 0.001 | 6 | 0.531 | 0.479 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0288 | 0.0023 | 27 | 24 | 3 | 0.008 | 0.0003 | 0.001 | 6 | 0.531 | 0.479 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0288 | 0.0023 | 27 | 24 | 3 | 0.008 | 0.0003 | 0.001 | 6 | 0.531 | 0.48 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0276 | 0.0023 | 27 | 24 | 3 | 0.006 | 0.0002 | 0.001 | 6 | 0.53 | 0.479 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0276 | 0.0023 | 27 | 24 | 3 | 0.006 | 0.0002 | 0.001 | 6 | 0.531 | 0.48 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0287 | 0.0022 | 27 | 24 | 3 | 0.009 | 0.0003 | 0.001 | 6 | 0.532 | 0.48 |
| `2865189` | 2026-10-20 | 5/5 | 0.0304 | 0.0022 | 29 | 26 | 3 | 0.007 | 0.0002 | 0.001 | 7 | 0.536 | 0.483 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0312 | 0.0024 | 29 | 26 | 3 | 0.01 | 0.0003 | 0.001 | 7 | 0.536 | 0.484 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0359 | 0.002 | 33 | 30 | 3 | 0.012 | 0.0004 | 0.001 | 10 | 0.55 | 0.493 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0363 | 0.0021 | 33 | 30 | 3 | 0.015 | 0.0005 | 0.001 | 10 | 0.561 | 0.504 |
| `29a9106` | 2026-11-02 | 5/5 | 0.035 | 0.0022 | 33 | 30 | 3 | 0.015 | 0.0005 | 0.001 | 10 | 0.561 | 0.504 |
| `48375c8` | 2026-11-02 | 3/3 | 0.035 | 0.0022 | 33 | 30 | 3 | 0.015 | 0.0005 | 0.001 | 10 | 0.562 | 0.506 |
| `b906a21` | 2026-11-02 | 3/3 | 0.035 | 0.0022 | 33 | 30 | 3 | 0.015 | 0.0005 | 0.001 | 10 | 0.561 | 0.504 |
| `b706282` | 2026-11-02 | 5/5 | 0.0364 | 0.0021 | 33 | 30 | 3 | 0.015 | 0.0005 | 0.001 | 10 | 0.568 | 0.511 |
| `e61af05` | 2026-11-03 | 3/3 | 0.0364 | 0.0021 | 33 | 30 | 3 | 0.015 | 0.0005 | 0.001 | 10 | 0.568 | 0.511 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0367 | 0.0022 | 33 | 30 | 3 | 0.016 | 0.0005 | 0.001 | 10 | 0.567 | 0.51 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0367 | 0.0022 | 33 | 30 | 3 | 0.016 | 0.0005 | 0.001 | 10 | 0.566 | 0.509 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0367 | 0.0023 | 33 | 30 | 3 | 0.016 | 0.0005 | 0.001 | 10 | 0.567 | 0.51 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0465 | 0.0023 | 43 | 40 | 3 | 0.011 | 0.0003 | 0.001 | 17 | 0.591 | 0.531 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.046 | 0.0022 | 43 | 40 | 3 | 0.012 | 0.0003 | 0.001 | 17 | 0.589 | 0.529 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.048 | 0.0022 | 43 | 40 | 3 | 0.018 | 0.0004 | 0.001 | 17 | 0.589 | 0.529 |
| `725d165` | 2026-11-10 | 3/3 | 0.048 | 0.0022 | 43 | 40 | 3 | 0.018 | 0.0004 | 0.001 | 17 | 0.59 | 0.53 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0487 | 0.0021 | 43 | 40 | 3 | 0.018 | 0.0004 | 0.001 | 17 | 0.59 | 0.53 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0476 | 0.0023 | 43 | 40 | 3 | 0.019 | 0.0004 | 0.001 | 17 | 0.59 | 0.53 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0476 | 0.0023 | 43 | 40 | 3 | 0.019 | 0.0004 | 0.001 | 17 | 0.59 | 0.53 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0488 | 0.0021 | 44 | 41 | 3 | 0.024 | 0.0005 | 0.001 | 17 | 0.595 | 0.535 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0493 | 0.0022 | 44 | 41 | 3 | 0.018 | 0.0004 | 0.001 | 17 | 0.594 | 0.534 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0493 | 0.0022 | 44 | 41 | 3 | 0.018 | 0.0004 | 0.001 | 17 | 0.593 | 0.534 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0488 | 0.0022 | 44 | 41 | 3 | 0.024 | 0.0005 | 0.001 | 17 | 0.593 | 0.533 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0488 | 0.0022 | 44 | 41 | 3 | 0.024 | 0.0005 | 0.001 | 17 | 0.594 | 0.534 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0539 | 0.0022 | 50 | 47 | 3 | 0.027 | 0.0005 | 0.001 | 20 | 0.612 | 0.541 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0554 | 0.0022 | 50 | 47 | 3 | 0.029 | 0.0006 | 0.001 | 20 | 0.611 | 0.541 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0546 | 0.0022 | 50 | 47 | 3 | 0.027 | 0.0005 | 0.001 | 20 | 0.611 | 0.54 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0547 | 0.0022 | 50 | 47 | 3 | 0.025 | 0.0005 | 0.001 | 20 | 0.613 | 0.542 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.06 | 0.0024 | 56 | 53 | 3 | 0.027 | 0.0005 | 0.001 | 25 | 0.627 | 0.555 |
| `de79529` | 2026-12-20 | 3/3 | 0.06 | 0.0022 | 56 | 53 | 3 | 0.027 | 0.0005 | 0.001 | 25 | 0.627 | 0.555 |

### `test_ac5_005_sin_duplicados_por_reenvio`

| Campo | Valor |
| --- | --- |
| Salud | 66/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 78208b6 (2026-10-05 10:33:21) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC5-005] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC5: Registro con estado de validación pendiente |
| Descripción del criterio | Una vez enviada la solicitud, debe quedar registrada en sistema con estado de validación pendiente. |
| Descripción del caso de prueba | Prevención de registros duplicados por reenvío (evitar que un doble clic, una recarga o un reenvío del formulario generen más de una solicitud) |
| Nota | Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De los avisos de US-03 (`da01bef`) y de los bloques por área de US-05 (`7770bef`) vienen `consultas_db` +9, `consultas_lectura` +9, `memoria_peak_mb` +178 KB, que no son de US-02. Las etiquetas `consultas_db:sum_40`, `consultas_lectura:sum_40`, `memoria_peak_mb:sum_80` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.<br><br>Costo explicado: `consultas_lectura` +10 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011) y +1 en `63c714a` (el bloqueo de la cuenta al enviar, que impide que una sanción y un envío se crucen). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.111 | 0.0591 | 0.0824 | 0.081 | 0.0824 | Mediana | 0.111 | 77 |
| Verificación | 0.0018 | 0.0018 | 0.002 | 0.00195 | 0.002 | Mediana | 0.0021 | 100 |
| Consultas DB | 90 | 47 | 63 | 63 | 63 | Mediana | 90 | 14 |
| Lectura | 86 | 43 | 59 | 59 | 59 | Mediana | 86 | 8 |
| Escritura | 4 | 4 | 4 | 4 | 4 | Mediana | 4 | 100 |
| T. DB total | 0.045 | 0.017 | 0.028 | 0.0288 | 0.028 | Mediana | 0.046 | 100 |
| T. DB prom. | 0.0005 | 0.0003 | 0.00045 | 0.00045 | 0.00045 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 23 | 5 | 9 | 10.3 | ≤2 | Absoluta | 23 | 0 |
| Mem. peak | 0.708 | 0.521 | 0.565 | 0.573 | 0.565 | Mediana | 0.708 | 4 |
| Mem. final | 0.445 | 0.327 | 0.396 | 0.384 | 0.396 | Mediana | 0.445 | 58 |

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
| `dc057b4` | 2026-10-04 | 0/5 | 0.0417 | 0 | 37 | 33 | 4 | 0.011 | 0.0003 | 0.001 | 6 | 0.532 | 0.212 |
| `23d383d` | 2026-10-04 | 0/5 | 0.0412 | 0 | 37 | 33 | 4 | 0.013 | 0.0004 | 0.001 | 6 | 0.53 | 0.211 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0.0411 | 0 | 37 | 33 | 4 | 0.011 | 0.0003 | 0.001 | 6 | 0.529 | 0.21 |
| `78208b6` | 2026-10-05 | 5/5 | 0.0601 | 0.002 | 47 | 43 | 4 | 0.018 | 0.0004 | 0.001 | 5 | 0.521 | 0.328 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0599 | 0.002 | 47 | 43 | 4 | 0.019 | 0.0004 | 0.001 | 5 | 0.522 | 0.328 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0591 | 0.0019 | 47 | 43 | 4 | 0.018 | 0.0004 | 0.001 | 5 | 0.522 | 0.329 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0605 | 0.002 | 47 | 43 | 4 | 0.017 | 0.0004 | 0.001 | 5 | 0.522 | 0.327 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0604 | 0.0019 | 47 | 43 | 4 | 0.017 | 0.0004 | 0.001 | 5 | 0.522 | 0.329 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0604 | 0.0019 | 47 | 43 | 4 | 0.017 | 0.0004 | 0.001 | 5 | 0.523 | 0.33 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.06 | 0.0019 | 47 | 43 | 4 | 0.019 | 0.0004 | 0.001 | 5 | 0.525 | 0.336 |
| `528b490` | 2026-10-06 | 3/3 | 0.06 | 0.0019 | 47 | 43 | 4 | 0.019 | 0.0004 | 0.001 | 5 | 0.525 | 0.337 |
| `45106e9` | 2026-10-09 | 3/3 | 0.06 | 0.0019 | 47 | 43 | 4 | 0.019 | 0.0004 | 0.001 | 5 | 0.526 | 0.337 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.06 | 0.0019 | 47 | 43 | 4 | 0.018 | 0.0004 | 0.001 | 5 | 0.525 | 0.336 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.06 | 0.0019 | 47 | 43 | 4 | 0.018 | 0.0004 | 0.001 | 5 | 0.525 | 0.335 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0597 | 0.0019 | 47 | 43 | 4 | 0.018 | 0.0004 | 0.001 | 5 | 0.525 | 0.337 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0597 | 0.0019 | 47 | 43 | 4 | 0.018 | 0.0004 | 0.001 | 5 | 0.525 | 0.336 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0606 | 0.0019 | 47 | 43 | 4 | 0.022 | 0.0005 | 0.001 | 5 | 0.525 | 0.336 |
| `2865189` | 2026-10-20 | 5/5 | 0.0688 | 0.002 | 54 | 50 | 4 | 0.021 | 0.0004 | 0.001 | 8 | 0.533 | 0.353 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0704 | 0.002 | 54 | 50 | 4 | 0.025 | 0.0005 | 0.001 | 8 | 0.536 | 0.354 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0738 | 0.002 | 58 | 54 | 4 | 0.026 | 0.0004 | 0.001 | 9 | 0.538 | 0.357 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0805 | 0.002 | 61 | 57 | 4 | 0.026 | 0.0004 | 0.001 | 9 | 0.559 | 0.382 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0824 | 0.002 | 63 | 59 | 4 | 0.03 | 0.0005 | 0.001 | 9 | 0.562 | 0.389 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0824 | 0.002 | 63 | 59 | 4 | 0.03 | 0.0005 | 0.001 | 9 | 0.562 | 0.388 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0811 | 0.0019 | 63 | 59 | 4 | 0.028 | 0.0004 | 0.001 | 9 | 0.562 | 0.387 |
| `b706282` | 2026-11-02 | 5/5 | 0.0816 | 0.0021 | 63 | 59 | 4 | 0.029 | 0.0005 | 0.001 | 9 | 0.561 | 0.388 |
| `e61af05` | 2026-11-03 | 5/5 | 0.0825 | 0.0019 | 63 | 59 | 4 | 0.027 | 0.0004 | 0.001 | 9 | 0.568 | 0.403 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0826 | 0.002 | 63 | 59 | 4 | 0.028 | 0.0004 | 0.001 | 9 | 0.567 | 0.404 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0815 | 0.0019 | 63 | 59 | 4 | 0.02 | 0.0003 | 0.001 | 9 | 0.57 | 0.406 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0827 | 0.002 | 63 | 59 | 4 | 0.027 | 0.0004 | 0.001 | 9 | 0.569 | 0.405 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0947 | 0.002 | 73 | 69 | 4 | 0.036 | 0.0005 | 0.001 | 14 | 0.583 | 0.416 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0945 | 0.0019 | 73 | 69 | 4 | 0.035 | 0.0005 | 0.001 | 14 | 0.584 | 0.417 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.095 | 0.002 | 73 | 69 | 4 | 0.038 | 0.0005 | 0.001 | 14 | 0.583 | 0.416 |
| `725d165` | 2026-11-10 | 3/3 | 0.095 | 0.002 | 73 | 69 | 4 | 0.037 | 0.0005 | 0.001 | 14 | 0.583 | 0.418 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0944 | 0.002 | 73 | 69 | 4 | 0.039 | 0.0005 | 0.001 | 14 | 0.584 | 0.416 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0923 | 0.002 | 73 | 69 | 4 | 0.036 | 0.0005 | 0.001 | 14 | 0.583 | 0.417 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0923 | 0.002 | 73 | 69 | 4 | 0.035 | 0.0005 | 0.001 | 14 | 0.583 | 0.418 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0939 | 0.002 | 74 | 70 | 4 | 0.035 | 0.0005 | 0.001 | 14 | 0.586 | 0.42 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0956 | 0.002 | 74 | 70 | 4 | 0.037 | 0.0005 | 0.001 | 14 | 0.586 | 0.42 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0956 | 0.002 | 74 | 70 | 4 | 0.037 | 0.0005 | 0.001 | 14 | 0.586 | 0.42 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0944 | 0.002 | 74 | 70 | 4 | 0.038 | 0.0005 | 0.001 | 14 | 0.585 | 0.42 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0944 | 0.002 | 74 | 70 | 4 | 0.037 | 0.0005 | 0.001 | 14 | 0.587 | 0.42 |
| `7770bef` | 2026-12-15 | 5/5 | 0.103 | 0.002 | 80 | 76 | 4 | 0.031 | 0.0004 | 0.001 | 16 | 0.687 | 0.427 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.104 | 0.0019 | 80 | 76 | 4 | 0.046 | 0.0006 | 0.001 | 16 | 0.686 | 0.426 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.104 | 0.0019 | 80 | 76 | 4 | 0.04 | 0.0005 | 0.001 | 16 | 0.687 | 0.426 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.107 | 0.0019 | 82 | 78 | 4 | 0.044 | 0.0005 | 0.001 | 16 | 0.691 | 0.429 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.111 | 0.0018 | 90 | 86 | 4 | 0.045 | 0.0005 | 0.001 | 23 | 0.708 | 0.445 |
| `de79529` | 2026-12-20 | 3/3 | 0.111 | 0.0018 | 90 | 86 | 4 | 0.045 | 0.0005 | 0.001 | 23 | 0.708 | 0.445 |

### `test_ac5_006_solicitud_pendiente_propia_repetida`

| Campo | Valor |
| --- | --- |
| Salud | 77/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | d7a12ff (2026-11-09 11:22:56) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC5-006] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC5: Registro con estado de validación pendiente |
| Descripción del criterio | Una vez enviada la solicitud, debe quedar registrada en sistema con estado de validación pendiente. |
| Descripción del caso de prueba | Solicitud pendiente propia repetida para el mismo bloque (impedir que el mismo usuario registre otra solicitud pendiente para un bloque y fecha que ya tiene pedidos) |
| Nota | Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De los bloques por área de US-05 (`7770bef`) vienen `consultas_db` +6, `consultas_lectura` +6, `memoria_peak_mb` +369 KB, que no son de US-02. Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0989 | 0.0784 | 0.0794 | 0.0843 | 0.0794 | Mediana | 0.0989 | 88 |
| Verificación | 0.0131 | 0.0127 | 0.0131 | 0.0131 | 0.0131 | Mediana | 0.0132 | 100 |
| Consultas DB | 72 | 57 | 57 | 60.1 | 57 | Mediana | 72 | 47 |
| Lectura | 71 | 56 | 56 | 59.1 | 56 | Mediana | 71 | 46 |
| Escritura | 1 | 1 | 1 | 1 | 1 | Mediana | 1 | 100 |
| T. DB total | 0.037 | 0.025 | 0.033 | 0.0335 | 0.033 | Mediana | 0.041 | 100 |
| T. DB prom. | 0.0005 | 0.0004 | 0.0006 | 0.000556 | 0.0006 | Mediana | 0.0007 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 22 | 13 | 13 | 14.7 | ≤2 | Absoluta | 22 | 0 |
| Mem. peak | 0.842 | 0.461 | 0.465 | 0.588 | 0.465 | Mediana | 0.842 | 0 |
| Mem. final | 0.362 | 0.343 | 0.347 | 0.349 | 0.347 | Mediana | 0.362 | 92 |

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
| `78208b6` | 2026-10-05 | 0/5 | 0.0433 | 0.0004 | 33 | 32 | 1 | 0.011 | 0.0003 | 0.001 | 8 | 0.313 | 0.209 |
| `124ae67` | 2026-10-05 | 0/5 | 0.0439 | 0.0004 | 33 | 32 | 1 | 0.011 | 0.0003 | 0.001 | 8 | 0.315 | 0.21 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.044 | 0.0004 | 33 | 32 | 1 | 0.012 | 0.0004 | 0.001 | 8 | 0.315 | 0.209 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.0434 | 0.0004 | 33 | 32 | 1 | 0.011 | 0.0003 | 0.001 | 8 | 0.315 | 0.209 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0453 | 0.0004 | 33 | 32 | 1 | 0.014 | 0.0004 | 0.001 | 8 | 0.315 | 0.21 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.045 | 0.0004 | 33 | 32 | 1 | 0.018 | 0.0005 | 0.001 | 8 | 0.315 | 0.209 |
| `09db5d1` | 2026-10-06 | 0/5 | 0.0446 | 0.0004 | 33 | 32 | 1 | 0.009 | 0.0003 | 0.001 | 8 | 0.321 | 0.216 |
| `528b490` | 2026-10-06 | 0/2 | 0.0452 | 0.0004 | 33 | 32 | 1 | 0.011 | 0.0003 | 0.001 | 8 | 0.321 | 0.215 |
| `45106e9` | 2026-10-09 | 0/5 | 0.0441 | 0.0004 | 33 | 32 | 1 | 0.011 | 0.0003 | 0.001 | 8 | 0.322 | 0.216 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0454 | 0.0005 | 33 | 32 | 1 | 0.011 | 0.0003 | 0.001 | 8 | 0.321 | 0.215 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0.045 | 0.0004 | 33 | 32 | 1 | 0.013 | 0.0004 | 0.001 | 8 | 0.321 | 0.216 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.0448 | 0.0004 | 33 | 32 | 1 | 0.012 | 0.0004 | 0.001 | 8 | 0.32 | 0.215 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.0451 | 0.0004 | 33 | 32 | 1 | 0.014 | 0.0004 | 0.001 | 8 | 0.321 | 0.216 |
| `94b675a` | 2026-10-09 | 0/5 | 0.0438 | 0.0004 | 33 | 32 | 1 | 0.009 | 0.0003 | 0.001 | 8 | 0.321 | 0.215 |
| `2865189` | 2026-10-20 | 0/5 | 0.051 | 0.0004 | 38 | 37 | 1 | 0.016 | 0.0004 | 0.001 | 11 | 0.332 | 0.225 |
| `0036d3b` | 2026-10-30 | 0/5 | 0.0506 | 0.0004 | 38 | 37 | 1 | 0.014 | 0.0004 | 0.001 | 11 | 0.334 | 0.228 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0549 | 0.0004 | 42 | 41 | 1 | 0.016 | 0.0004 | 0.001 | 12 | 0.339 | 0.232 |
| `da01bef` | 2026-11-02 | 0/5 | 0.0592 | 0.0004 | 44 | 43 | 1 | 0.02 | 0.0005 | 0.001 | 12 | 0.363 | 0.255 |
| `29a9106` | 2026-11-02 | 0/5 | 0.0604 | 0.0004 | 45 | 44 | 1 | 0.02 | 0.0004 | 0.001 | 12 | 0.366 | 0.258 |
| `48375c8` | 2026-11-02 | 0/5 | 0.0607 | 0.0004 | 45 | 44 | 1 | 0.02 | 0.0004 | 0.001 | 12 | 0.366 | 0.257 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0603 | 0.0004 | 45 | 44 | 1 | 0.017 | 0.0004 | 0.001 | 12 | 0.365 | 0.256 |
| `b706282` | 2026-11-02 | 0/5 | 0.0603 | 0.0004 | 45 | 44 | 1 | 0.017 | 0.0004 | 0.001 | 12 | 0.366 | 0.257 |
| `e61af05` | 2026-11-03 | 0/5 | 0.0606 | 0.0004 | 45 | 44 | 1 | 0.017 | 0.0004 | 0.001 | 12 | 0.378 | 0.269 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0.0582 | 0.0004 | 45 | 44 | 1 | 0.01 | 0.0002 | 0.001 | 12 | 0.377 | 0.268 |
| `be6edc7` | 2026-11-09 | 0/5 | 0.0611 | 0.0004 | 45 | 44 | 1 | 0.021 | 0.0005 | 0.001 | 12 | 0.378 | 0.27 |
| `561bba1` | 2026-11-09 | 0/5 | 0.0611 | 0.0004 | 45 | 44 | 1 | 0.02 | 0.0004 | 0.001 | 12 | 0.379 | 0.27 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0787 | 0.0131 | 57 | 56 | 1 | 0.025 | 0.0004 | 0.001 | 13 | 0.461 | 0.343 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0784 | 0.013 | 57 | 56 | 1 | 0.03 | 0.0005 | 0.001 | 13 | 0.464 | 0.346 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0795 | 0.0132 | 57 | 56 | 1 | 0.034 | 0.0006 | 0.001 | 13 | 0.465 | 0.347 |
| `725d165` | 2026-11-10 | 3/3 | 0.0795 | 0.0131 | 57 | 56 | 1 | 0.032 | 0.0006 | 0.001 | 13 | 0.466 | 0.347 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0794 | 0.0132 | 57 | 56 | 1 | 0.032 | 0.0006 | 0.001 | 13 | 0.463 | 0.345 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0787 | 0.0132 | 57 | 56 | 1 | 0.03 | 0.0005 | 0.001 | 13 | 0.463 | 0.345 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0787 | 0.0132 | 57 | 56 | 1 | 0.03 | 0.0005 | 0.001 | 13 | 0.463 | 0.345 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0794 | 0.0132 | 57 | 56 | 1 | 0.034 | 0.0006 | 0.001 | 13 | 0.466 | 0.347 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0793 | 0.0132 | 57 | 56 | 1 | 0.033 | 0.0006 | 0.001 | 13 | 0.465 | 0.347 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0793 | 0.0132 | 57 | 56 | 1 | 0.033 | 0.0006 | 0.001 | 13 | 0.463 | 0.345 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0793 | 0.0127 | 57 | 56 | 1 | 0.03 | 0.0005 | 0.001 | 13 | 0.466 | 0.348 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0784 | 0.0127 | 57 | 56 | 1 | 0.028 | 0.0005 | 0.001 | 13 | 0.464 | 0.346 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0919 | 0.0131 | 63 | 62 | 1 | 0.041 | 0.0007 | 0.001 | 16 | 0.831 | 0.353 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0918 | 0.0129 | 63 | 62 | 1 | 0.036 | 0.0006 | 0.001 | 16 | 0.829 | 0.351 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0923 | 0.0131 | 63 | 62 | 1 | 0.04 | 0.0006 | 0.001 | 16 | 0.83 | 0.352 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.095 | 0.0132 | 65 | 64 | 1 | 0.041 | 0.0006 | 0.001 | 16 | 0.833 | 0.354 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0989 | 0.0131 | 72 | 71 | 1 | 0.037 | 0.0005 | 0.001 | 22 | 0.842 | 0.362 |
| `de79529` | 2026-12-20 | 3/3 | 0.0989 | 0.0131 | 72 | 71 | 1 | 0.037 | 0.0005 | 0.001 | 22 | 0.842 | 0.362 |

### `test_ac5_007_doble_envio_simultaneo`

| Campo | Valor |
| --- | --- |
| Salud | 95/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 23d383d (2026-10-04 18:59:10) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC5-007] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC5: Registro con estado de validación pendiente |
| Descripción del criterio | Una vez enviada la solicitud, debe quedar registrada en sistema con estado de validación pendiente. |
| Descripción del caso de prueba | Doble envío simultáneo (garantizar que dos envíos del paso 3 que llegan al mismo tiempo, desde la misma sesión, registran una sola solicitud) |
| Nota | Único caso de concurrencia con hilos (ADR-G-12): los demás simulan la simultaneidad en secuencia. Requiere PostgreSQL, porque SQLite serializa las escrituras y el choque no ocurre; con SQLite el caso se salta. Las consultas de los hilos no entran en las métricas de la fase de ejecución, que solo mide la conexión del hilo principal.<br><br>La protección contra el doble envío viene del bloqueo de la cuenta que `63c714a` agregó en `guardar_solicitud_completa` para US-10: de `8d11c4c` a `50acfac` el caso fallaba de forma intermitente y desde `63c714a` pasa siempre. Si ese bloqueo se quita, la carrera vuelve y este caso es el único que la detecta, solo en PostgreSQL (ADR-G-12). |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0846 | 0.0489 | 0.0771 | 0.0984 | 0.0771 | Mediana | 0.236 | 100 |
| Verificación | 0.0019 | 0.0019 | 0.0021 | 0.0021 | 0.0021 | Mediana | 0.0024 | 100 |
| Consultas DB | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Lectura | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Escritura | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| T. DB total | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| T. DB prom. | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Consulta lenta | — | 0 | 0 | 0 | 0 | Mediana | 0 | No aplica |
| Duplicadas (abs.) | — | 0 | 0 | 0 | ≤2 | Absoluta | 0 | No aplica |
| Mem. peak | 0.458 | 0.424 | 0.445 | 0.46 | 0.434 | Mín. especial | 0.782 | 85 |
| Mem. final | 0.184 | 0.0682 | 0.173 | 0.153 | 0.173 | Mediana | 0.184 | 93 |

#### Histórico de métricas por commit

| Commit | Fecha | PASSED | Ejecución | Verificación | Mem. peak | Mem. final |
| --- | --- | --- | --- | --- | --- | --- |
| `e940d8f` | 2026-08-31 | 0/5 | 0 | 0 | 0 | 0 |
| `53e9928` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 |
| `f357707` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 |
| `02652a7` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 |
| `52134d7` | 2026-09-08 | 0/2 | 0 | 0 | 0 | 0 |
| `236d796` | 2026-09-08 | 0/5 | 0 | 0 | 0 | 0 |
| `812240f` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 |
| `ee7f036` | 2026-09-22 | 0/5 | 0 | 0 | 0 | 0 |
| `47e7649` | 2026-09-22 | 0/2 | 0 | 0 | 0 | 0 |
| `435667d` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 |
| `ca284f5` | 2026-09-26 | 0/5 | 0 | 0 | 0 | 0 |
| `7bb0010` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 |
| `945a7bd` | 2026-09-28 | 0/5 | 0 | 0 | 0 | 0 |
| `283a6c6` | 2026-09-29 | 0/5 | 0 | 0 | 0 | 0 |
| `56b1819` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 |
| `aacc396` | 2026-10-02 | 0/2 | 0 | 0 | 0 | 0 |
| `f6ba198` | 2026-10-03 | 0/5 | 0 | 0 | 0 | 0 |
| `c439918` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 |
| `fb76168` | 2026-10-04 | 0/2 | 0 | 0 | 0 | 0 |
| `dc057b4` | 2026-10-04 | 0/5 | 0.0528 | 0.0039 | 0.784 | 0.154 |
| `23d383d` | 2026-10-04 | 1/5 | 0.0533 | 0.0024 | 0.782 | 0.153 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0.0531 | 0.0038 | 0.782 | 0.152 |
| `78208b6` | 2026-10-05 | 0/5 | 0.0438 | 0.004 | 0.422 | 0.0669 |
| `124ae67` | 2026-10-05 | 1/5 | 0.0489 | 0.0022 | 0.424 | 0.0682 |
| `73fdaab` | 2026-10-05 | 1/5 | 0.134 | 0.0021 | 0.439 | 0.136 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.0439 | 0.0042 | 0.424 | 0.068 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0442 | 0.0045 | 0.428 | 0.0683 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0452 | 0.0043 | 0.424 | 0.068 |
| `09db5d1` | 2026-10-06 | 0/5 | 0.044 | 0.0045 | 0.424 | 0.0678 |
| `528b490` | 2026-10-06 | 0/2 | 0.045 | 0.0045 | 0.428 | 0.0689 |
| `45106e9` | 2026-10-09 | 1/5 | 0.137 | 0.0022 | 0.434 | 0.137 |
| `27d62e3` | 2026-10-09 | 2/3 | 0.136 | 0.0022 | 0.434 | 0.136 |
| `f8fdf0a` | 2026-10-09 | 2/3 | 0.135 | 0.0021 | 0.439 | 0.136 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.0448 | 0.0044 | 0.423 | 0.0669 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.0443 | 0.0044 | 0.425 | 0.0687 |
| `94b675a` | 2026-10-09 | 1/5 | 0.134 | 0.0021 | 0.438 | 0.136 |
| `2865189` | 2026-10-20 | 0/5 | 0.0478 | 0.0041 | 0.434 | 0.0713 |
| `0036d3b` | 2026-10-30 | 1/5 | 0.0553 | 0.0022 | 0.429 | 0.0714 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0528 | 0.0041 | 0.435 | 0.0729 |
| `da01bef` | 2026-11-02 | 0/5 | 0.0529 | 0.0042 | 0.438 | 0.0722 |
| `29a9106` | 2026-11-02 | 0/5 | 0.0522 | 0.0043 | 0.435 | 0.0722 |
| `48375c8` | 2026-11-02 | 0/5 | 0.0524 | 0.0044 | 0.439 | 0.0724 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0538 | 0.0045 | 0.437 | 0.0714 |
| `b706282` | 2026-11-02 | 0/5 | 0.0527 | 0.0043 | 0.435 | 0.0722 |
| `e61af05` | 2026-11-03 | 0/5 | 0.0536 | 0.0043 | 0.436 | 0.0732 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0.0523 | 0.004 | 0.436 | 0.0735 |
| `be6edc7` | 2026-11-09 | 0/5 | 0.053 | 0.0045 | 0.434 | 0.0718 |
| `561bba1` | 2026-11-09 | 0/5 | 0.0533 | 0.0042 | 0.433 | 0.0705 |
| `d7a12ff` | 2026-11-09 | 1/5 | 0.236 | 0.002 | 0.457 | 0.175 |
| `72ac1e6` | 2026-11-10 | 0/5 | 0.0701 | 0.0042 | 0.444 | 0.0751 |
| `0190b2b` | 2026-11-10 | 1/5 | 0.235 | 0.0023 | 0.448 | 0.171 |
| `725d165` | 2026-11-10 | 0/2 | 0.0727 | 0.0041 | 0.443 | 0.0746 |
| `9d2b77c` | 2026-11-10 | 1/5 | 0.0784 | 0.002 | 0.447 | 0.0733 |
| `fe9d8f1` | 2026-11-23 | 2/5 | 0.0786 | 0.002 | 0.459 | 0.175 |
| `50acfac` | 2026-11-23 | 2/3 | 0.0786 | 0.002 | 0.459 | 0.175 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0702 | 0.0021 | 0.443 | 0.173 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.07 | 0.0021 | 0.439 | 0.174 |
| `287be7d` | 2026-12-10 | 3/3 | 0.07 | 0.0021 | 0.442 | 0.173 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0696 | 0.0021 | 0.443 | 0.174 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0696 | 0.002 | 0.441 | 0.172 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0759 | 0.0021 | 0.452 | 0.177 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0752 | 0.0021 | 0.452 | 0.175 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0755 | 0.002 | 0.453 | 0.175 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0759 | 0.002 | 0.453 | 0.175 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0846 | 0.002 | 0.46 | 0.184 |
| `de79529` | 2026-12-20 | 3/3 | 0.0846 | 0.0019 | 0.458 | 0.184 |

### `test_ac6_001_identificacion_completa_de_las_personas`

| Campo | Valor |
| --- | --- |
| Salud | 64/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 78208b6 (2026-10-05 10:33:21) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC6-001] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC6: Identificación de las personas en sala |
| Descripción del criterio | Identificación de las personas en sala. |
| Descripción del caso de prueba | Identificación completa de las personas en sala (confirmar que al declarar varias personas se registran el nombre y el correo de cada acompañante junto con el solicitante) |
| Nota | Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De los bloques por área de US-05 (`7770bef`) vienen `consultas_db` +5, `consultas_lectura` +5, `memoria_peak_mb` +13 KB, que no son de US-02. Las etiquetas `consultas_db:sum_30`, `consultas_lectura:sum_30`, `memoria_peak_mb:sum_30` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.<br><br>Costo explicado: `consultas_lectura` +12 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011) y +1 en `63c714a` (el bloqueo de la cuenta al enviar, que impide que una sanción y un envío se crucen). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0998 | 0.0674 | 0.0742 | 0.0791 | 0.0742 | Mediana | 0.0998 | 79 |
| Verificación | 0.0019 | 0.0018 | 0.0019 | 0.00191 | 0.0019 | Mediana | 0.002 | 100 |
| Consultas DB | 58 | 27 | 32 | 36.5 | 32 | Mediana | 58 | 0 |
| Lectura | 52 | 21 | 26 | 30.5 | 26 | Mediana | 52 | 0 |
| Escritura | 6 | 6 | 6 | 6 | 6 | Mediana | 6 | 100 |
| T. DB total | 0.025 | 0.008 | 0.014 | 0.0159 | 0.014 | Mediana | 0.029 | 100 |
| T. DB prom. | 0.0004 | 0.0003 | 0.0004 | 0.000418 | 0.0004 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 18 | 3 | 5 | 6.91 | ≤2 | Absoluta | 18 | 0 |
| Mem. peak | 0.518 | 0.447 | 0.46 | 0.47 | 0.46 | Mediana | 0.518 | 56 |
| Mem. final | 0.152 | 0.0989 | 0.108 | 0.116 | 0.108 | Mediana | 0.152 | 0 |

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
| `dc057b4` | 2026-10-04 | 0/5 | 0.0762 | 0.0005 | 32 | 26 | 6 | 0.01 | 0.0003 | 0.001 | 4 | 0.515 | 0.171 |
| `23d383d` | 2026-10-04 | 0/5 | 0.0769 | 0.0005 | 32 | 26 | 6 | 0.015 | 0.0005 | 0.001 | 4 | 0.514 | 0.169 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0.0761 | 0.0005 | 32 | 26 | 6 | 0.012 | 0.0004 | 0.001 | 4 | 0.515 | 0.171 |
| `78208b6` | 2026-10-05 | 5/5 | 0.0681 | 0.002 | 27 | 21 | 6 | 0.009 | 0.0003 | 0.001 | 3 | 0.447 | 0.0989 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0674 | 0.002 | 27 | 21 | 6 | 0.009 | 0.0003 | 0.001 | 3 | 0.449 | 0.1 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0684 | 0.0019 | 27 | 21 | 6 | 0.011 | 0.0004 | 0.001 | 3 | 0.449 | 0.1 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0677 | 0.002 | 27 | 21 | 6 | 0.009 | 0.0003 | 0.001 | 3 | 0.449 | 0.1 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0677 | 0.002 | 27 | 21 | 6 | 0.009 | 0.0003 | 0.001 | 3 | 0.449 | 0.1 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0677 | 0.002 | 27 | 21 | 6 | 0.009 | 0.0003 | 0.001 | 3 | 0.449 | 0.101 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0684 | 0.0019 | 27 | 21 | 6 | 0.01 | 0.0004 | 0.001 | 3 | 0.45 | 0.101 |
| `528b490` | 2026-10-06 | 3/3 | 0.0684 | 0.0019 | 27 | 21 | 6 | 0.01 | 0.0004 | 0.001 | 3 | 0.451 | 0.101 |
| `45106e9` | 2026-10-09 | 3/3 | 0.0684 | 0.0019 | 27 | 21 | 6 | 0.01 | 0.0004 | 0.001 | 3 | 0.451 | 0.102 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0684 | 0.0019 | 27 | 21 | 6 | 0.01 | 0.0004 | 0.001 | 3 | 0.45 | 0.101 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.068 | 0.0019 | 27 | 21 | 6 | 0.01 | 0.0004 | 0.001 | 3 | 0.451 | 0.101 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0675 | 0.0019 | 27 | 21 | 6 | 0.01 | 0.0004 | 0.001 | 3 | 0.45 | 0.101 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0675 | 0.0019 | 27 | 21 | 6 | 0.01 | 0.0004 | 0.001 | 3 | 0.451 | 0.102 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0681 | 0.0018 | 27 | 21 | 6 | 0.009 | 0.0003 | 0.001 | 3 | 0.45 | 0.101 |
| `2865189` | 2026-10-20 | 5/5 | 0.0723 | 0.0019 | 30 | 24 | 6 | 0.011 | 0.0004 | 0.001 | 4 | 0.454 | 0.105 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0714 | 0.0019 | 30 | 24 | 6 | 0.008 | 0.0003 | 0.001 | 4 | 0.454 | 0.104 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0739 | 0.0019 | 32 | 26 | 6 | 0.011 | 0.0003 | 0.001 | 5 | 0.459 | 0.107 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0736 | 0.0019 | 32 | 26 | 6 | 0.016 | 0.0005 | 0.001 | 5 | 0.46 | 0.109 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0745 | 0.0019 | 32 | 26 | 6 | 0.014 | 0.0004 | 0.001 | 5 | 0.46 | 0.108 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0745 | 0.0019 | 32 | 26 | 6 | 0.014 | 0.0004 | 0.001 | 5 | 0.458 | 0.107 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0745 | 0.0019 | 32 | 26 | 6 | 0.014 | 0.0004 | 0.001 | 5 | 0.459 | 0.107 |
| `b706282` | 2026-11-02 | 5/5 | 0.0742 | 0.0019 | 32 | 26 | 6 | 0.013 | 0.0004 | 0.001 | 5 | 0.459 | 0.107 |
| `e61af05` | 2026-11-03 | 3/3 | 0.0742 | 0.0019 | 32 | 26 | 6 | 0.013 | 0.0004 | 0.001 | 5 | 0.462 | 0.11 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0742 | 0.0019 | 32 | 26 | 6 | 0.016 | 0.0005 | 0.001 | 5 | 0.459 | 0.108 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0742 | 0.0019 | 32 | 26 | 6 | 0.016 | 0.0005 | 0.001 | 5 | 0.459 | 0.107 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0742 | 0.0019 | 32 | 26 | 6 | 0.012 | 0.0004 | 0.001 | 5 | 0.46 | 0.108 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0883 | 0.002 | 44 | 38 | 6 | 0.023 | 0.0005 | 0.001 | 10 | 0.486 | 0.13 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0893 | 0.0019 | 44 | 38 | 6 | 0.024 | 0.0005 | 0.001 | 10 | 0.485 | 0.129 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0886 | 0.0019 | 44 | 38 | 6 | 0.021 | 0.0005 | 0.001 | 10 | 0.484 | 0.128 |
| `725d165` | 2026-11-10 | 3/3 | 0.0885 | 0.0019 | 44 | 38 | 6 | 0.021 | 0.0005 | 0.001 | 10 | 0.486 | 0.13 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0888 | 0.0019 | 44 | 38 | 6 | 0.022 | 0.0005 | 0.001 | 10 | 0.485 | 0.129 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0896 | 0.0019 | 44 | 38 | 6 | 0.022 | 0.0005 | 0.001 | 10 | 0.487 | 0.131 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0896 | 0.0019 | 44 | 38 | 6 | 0.021 | 0.0005 | 0.001 | 10 | 0.485 | 0.129 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0895 | 0.0019 | 45 | 39 | 6 | 0.022 | 0.0005 | 0.001 | 10 | 0.487 | 0.131 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0892 | 0.0019 | 45 | 39 | 6 | 0.018 | 0.0004 | 0.001 | 10 | 0.488 | 0.132 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0892 | 0.0019 | 45 | 39 | 6 | 0.018 | 0.0004 | 0.001 | 10 | 0.487 | 0.131 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0887 | 0.0018 | 45 | 39 | 6 | 0.02 | 0.0004 | 0.001 | 10 | 0.488 | 0.132 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0887 | 0.0018 | 45 | 39 | 6 | 0.02 | 0.0004 | 0.001 | 10 | 0.488 | 0.131 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0937 | 0.002 | 50 | 44 | 6 | 0.024 | 0.0005 | 0.001 | 12 | 0.505 | 0.139 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0947 | 0.0019 | 50 | 44 | 6 | 0.027 | 0.0005 | 0.001 | 12 | 0.503 | 0.138 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0936 | 0.002 | 50 | 44 | 6 | 0.026 | 0.0005 | 0.001 | 12 | 0.504 | 0.139 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0942 | 0.002 | 50 | 44 | 6 | 0.029 | 0.0006 | 0.001 | 12 | 0.504 | 0.138 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0998 | 0.0019 | 58 | 52 | 6 | 0.025 | 0.0004 | 0.001 | 18 | 0.518 | 0.152 |
| `de79529` | 2026-12-20 | 3/3 | 0.0998 | 0.0019 | 58 | 52 | 6 | 0.025 | 0.0004 | 0.001 | 18 | 0.518 | 0.152 |

### `test_ac6_002_solicitante_como_unica_persona`

| Campo | Valor |
| --- | --- |
| Salud | 60/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 78208b6 (2026-10-05 10:33:21) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC6-002] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC6: Identificación de las personas en sala |
| Descripción del criterio | Identificación de las personas en sala. |
| Descripción del caso de prueba | Solicitante como única persona en sala (verificar que con una sola persona no se exigen acompañantes y la solicitud se registra correctamente) |
| Nota | Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De los bloques por área de US-05 (`7770bef`) vienen `consultas_db` +5, `consultas_lectura` +5, `memoria_peak_mb` +14 KB, que no son de US-02. Las etiquetas `consultas_db:sum_30`, `consultas_lectura:sum_30`, `memoria_peak_mb:sum_40` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.<br><br>Costo explicado: `consultas_lectura` +12 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011) y +1 en `63c714a` (el bloqueo de la cuenta al enviar, que impide que una sanción y un envío se crucen). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0603 | 0.0251 | 0.0327 | 0.0377 | 0.0327 | Mediana | 0.0603 | 46 |
| Verificación | 0.0021 | 0.0021 | 0.0022 | 0.00218 | 0.0022 | Mediana | 0.0023 | 100 |
| Consultas DB | 56 | 25 | 30 | 34.5 | 30 | Mediana | 56 | 0 |
| Lectura | 52 | 21 | 26 | 30.5 | 26 | Mediana | 52 | 0 |
| Escritura | 4 | 4 | 4 | 4 | 4 | Mediana | 4 | 100 |
| T. DB total | 0.029 | 0.005 | 0.013 | 0.0163 | 0.013 | Mediana | 0.029 | 100 |
| T. DB prom. | 0.0005 | 0.0002 | 0.0004 | 0.000441 | 0.0004 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 18 | 3 | 5 | 6.91 | ≤2 | Absoluta | 18 | 0 |
| Mem. peak | 0.502 | 0.426 | 0.442 | 0.452 | 0.442 | Mediana | 0.502 | 54 |
| Mem. final | 0.137 | 0.0807 | 0.092 | 0.0998 | 0.092 | Mediana | 0.137 | 0 |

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
| `dc057b4` | 2026-10-04 | 0/5 | 0.0345 | 0.0005 | 30 | 26 | 4 | 0.011 | 0.0004 | 0.001 | 4 | 0.496 | 0.152 |
| `23d383d` | 2026-10-04 | 0/5 | 0.0345 | 0.0005 | 30 | 26 | 4 | 0.01 | 0.0003 | 0.001 | 4 | 0.497 | 0.153 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0.0337 | 0.0006 | 30 | 26 | 4 | 0.006 | 0.0002 | 0.001 | 4 | 0.497 | 0.153 |
| `78208b6` | 2026-10-05 | 5/5 | 0.0265 | 0.0022 | 25 | 21 | 4 | 0.008 | 0.0003 | 0.001 | 3 | 0.426 | 0.0807 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0263 | 0.0022 | 25 | 21 | 4 | 0.008 | 0.0003 | 0.001 | 3 | 0.429 | 0.083 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0274 | 0.0022 | 25 | 21 | 4 | 0.011 | 0.0004 | 0.001 | 3 | 0.428 | 0.082 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0263 | 0.0022 | 25 | 21 | 4 | 0.007 | 0.0003 | 0.001 | 3 | 0.428 | 0.0816 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0263 | 0.0022 | 25 | 21 | 4 | 0.007 | 0.0003 | 0.001 | 3 | 0.429 | 0.0826 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0263 | 0.0022 | 25 | 21 | 4 | 0.007 | 0.0003 | 0.001 | 3 | 0.429 | 0.0824 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0269 | 0.0021 | 25 | 21 | 4 | 0.01 | 0.0004 | 0.001 | 3 | 0.43 | 0.0832 |
| `528b490` | 2026-10-06 | 3/3 | 0.0269 | 0.0021 | 25 | 21 | 4 | 0.01 | 0.0004 | 0.001 | 3 | 0.43 | 0.0831 |
| `45106e9` | 2026-10-09 | 3/3 | 0.0268 | 0.0021 | 25 | 21 | 4 | 0.01 | 0.0004 | 0.001 | 3 | 0.431 | 0.0842 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0268 | 0.0021 | 25 | 21 | 4 | 0.01 | 0.0004 | 0.001 | 3 | 0.43 | 0.0838 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0268 | 0.0021 | 25 | 21 | 4 | 0.01 | 0.0004 | 0.001 | 3 | 0.43 | 0.0833 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0268 | 0.0021 | 25 | 21 | 4 | 0.01 | 0.0004 | 0.001 | 3 | 0.43 | 0.0837 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0268 | 0.0021 | 25 | 21 | 4 | 0.01 | 0.0004 | 0.001 | 3 | 0.43 | 0.0829 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0251 | 0.0022 | 25 | 21 | 4 | 0.005 | 0.0002 | 0.001 | 3 | 0.429 | 0.0825 |
| `2865189` | 2026-10-20 | 5/5 | 0.03 | 0.0021 | 28 | 24 | 4 | 0.012 | 0.0004 | 0.001 | 4 | 0.436 | 0.0888 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0303 | 0.0021 | 28 | 24 | 4 | 0.011 | 0.0004 | 0.001 | 4 | 0.435 | 0.0882 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0325 | 0.0022 | 30 | 26 | 4 | 0.012 | 0.0004 | 0.001 | 5 | 0.44 | 0.09 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0323 | 0.0022 | 30 | 26 | 4 | 0.011 | 0.0004 | 0.001 | 5 | 0.442 | 0.0914 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0327 | 0.0022 | 30 | 26 | 4 | 0.013 | 0.0004 | 0.001 | 5 | 0.442 | 0.0919 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0327 | 0.0022 | 30 | 26 | 4 | 0.013 | 0.0004 | 0.001 | 5 | 0.441 | 0.0901 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0327 | 0.0022 | 30 | 26 | 4 | 0.013 | 0.0004 | 0.001 | 5 | 0.443 | 0.0919 |
| `b706282` | 2026-11-02 | 5/5 | 0.0323 | 0.0022 | 30 | 26 | 4 | 0.012 | 0.0004 | 0.001 | 5 | 0.442 | 0.0912 |
| `e61af05` | 2026-11-03 | 3/3 | 0.0323 | 0.0022 | 30 | 26 | 4 | 0.012 | 0.0004 | 0.001 | 5 | 0.443 | 0.092 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0329 | 0.0022 | 30 | 26 | 4 | 0.016 | 0.0005 | 0.001 | 5 | 0.444 | 0.0936 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0329 | 0.0022 | 30 | 26 | 4 | 0.016 | 0.0005 | 0.001 | 5 | 0.442 | 0.092 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0332 | 0.0022 | 30 | 26 | 4 | 0.018 | 0.0006 | 0.001 | 5 | 0.443 | 0.0926 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.047 | 0.0023 | 42 | 38 | 4 | 0.023 | 0.0005 | 0.001 | 10 | 0.468 | 0.113 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.047 | 0.0022 | 42 | 38 | 4 | 0.023 | 0.0005 | 0.001 | 10 | 0.469 | 0.114 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0471 | 0.0022 | 42 | 38 | 4 | 0.023 | 0.0005 | 0.001 | 10 | 0.469 | 0.114 |
| `725d165` | 2026-11-10 | 3/3 | 0.0471 | 0.0022 | 42 | 38 | 4 | 0.023 | 0.0005 | 0.001 | 10 | 0.469 | 0.114 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0475 | 0.0022 | 42 | 38 | 4 | 0.024 | 0.0006 | 0.001 | 10 | 0.469 | 0.114 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.047 | 0.0022 | 42 | 38 | 4 | 0.025 | 0.0006 | 0.001 | 10 | 0.469 | 0.114 |
| `50acfac` | 2026-11-23 | 3/3 | 0.047 | 0.0022 | 42 | 38 | 4 | 0.025 | 0.0006 | 0.001 | 10 | 0.468 | 0.113 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0477 | 0.0022 | 43 | 39 | 4 | 0.023 | 0.0005 | 0.001 | 10 | 0.471 | 0.116 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0482 | 0.0022 | 43 | 39 | 4 | 0.023 | 0.0005 | 0.001 | 10 | 0.471 | 0.116 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0482 | 0.0022 | 43 | 39 | 4 | 0.023 | 0.0005 | 0.001 | 10 | 0.47 | 0.115 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0475 | 0.0022 | 43 | 39 | 4 | 0.017 | 0.0004 | 0.001 | 10 | 0.47 | 0.115 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0475 | 0.0022 | 43 | 39 | 4 | 0.017 | 0.0004 | 0.001 | 10 | 0.47 | 0.115 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0525 | 0.0022 | 48 | 44 | 4 | 0.025 | 0.0005 | 0.001 | 12 | 0.487 | 0.123 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0522 | 0.0021 | 48 | 44 | 4 | 0.026 | 0.0005 | 0.001 | 12 | 0.486 | 0.123 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0534 | 0.0023 | 48 | 44 | 4 | 0.028 | 0.0006 | 0.001 | 12 | 0.488 | 0.124 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.053 | 0.0022 | 48 | 44 | 4 | 0.029 | 0.0006 | 0.001 | 12 | 0.487 | 0.123 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0603 | 0.0022 | 56 | 52 | 4 | 0.029 | 0.0005 | 0.001 | 18 | 0.502 | 0.137 |
| `de79529` | 2026-12-20 | 3/3 | 0.0603 | 0.0021 | 56 | 52 | 4 | 0.029 | 0.0005 | 0.001 | 18 | 0.502 | 0.137 |

### `test_ac6_003_discrepancia_entre_cantidad_e_identificados`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 5f55e1f (2026-12-20 02:52:41) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC6-003] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC6: Identificación de las personas en sala |
| Descripción del criterio | Identificación de las personas en sala. |
| Descripción del caso de prueba | Discrepancia entre la cantidad declarada y las personas identificadas (asegurar que se rechaza declarar más o menos personas que acompañantes identificados, informando cuántos faltan o sobran) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.103 | 0.101 | 0.103 | 0.103 | 0.103 | Mediana | 0.103 | 100 |
| Verificación | 0.0055 | 0.0055 | 0.0055 | 0.00553 | 0.0055 | Mediana | 0.0056 | 100 |
| Consultas DB | 33 | 29 | 33 | 31.7 | 33 | Mediana | 33 | 100 |
| Lectura | 33 | 29 | 33 | 31.7 | 33 | Mediana | 33 | 100 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.017 | 0.017 | 0.017 | 0.0177 | 0.017 | Mediana | 0.019 | 100 |
| T. DB prom. | 0.0005 | 0.0005 | 0.0005 | 0.000567 | 0.0005 | Mediana | 0.0007 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 4 | 2 | 4 | 3.33 | ≤2 | Absoluta | 4 | 75 |
| Mem. peak | 0.607 | 0.601 | 0.607 | 0.605 | 0.607 | Mediana | 0.607 | 100 |
| Mem. final | 0.552 | 0.547 | 0.552 | 0.55 | 0.552 | Mediana | 0.552 | 100 |

#### Observaciones QA

| Prioridad | Comentario |
| --- | --- |
| Baja | Defecto real en `main` (`d9c19fc`): el mensaje de personas y acompañantes cuenta mal. Con 3 personas y 1 acompañante dice "faltan los datos de 2 acompañante(s); tienes 1 completo(s)", y con 2 personas y 2 acompañantes dice "faltan los datos de 1 acompañante(s); tienes 2 completo(s)".<br>Causa: `revisar_acompanantes` (`solicitudes/services.py`, líneas 35 a 39) escribe en el mensaje la cantidad esperada en vez de la diferencia, y usa el mismo texto cuando sobran acompañantes.<br>Corrección: informar la diferencia (`esperados - len(llenos)`) cuando faltan y un texto propio cuando sobran. Quien lo corrija escribe el literal en el caso, en el `.md` y en el `.py`.<br>Impacto: el rechazo ya funciona; lo que falla es la información que recibe el solicitante. |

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
| `dc057b4` | 2026-10-04 | 0/5 | 0.0843 | 0.003 | 18 | 18 | 0 | 0.011 | 0.0006 | 0.001 | 0 | 0.519 | 0.475 |
| `23d383d` | 2026-10-04 | 0/5 | 0.0839 | 0.003 | 18 | 18 | 0 | 0.009 | 0.0005 | 0.001 | 0 | 0.519 | 0.476 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0.0842 | 0.003 | 18 | 18 | 0 | 0.005 | 0.0003 | 0.001 | 0 | 0.519 | 0.476 |
| `78208b6` | 2026-10-05 | 0/5 | 0.0778 | 0.0028 | 12 | 12 | 0 | 0.008 | 0.0007 | 0.001 | 0 | 0.503 | 0.464 |
| `124ae67` | 2026-10-05 | 0/5 | 0.0774 | 0.0028 | 12 | 12 | 0 | 0.007 | 0.0006 | 0.001 | 0 | 0.504 | 0.465 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.0767 | 0.0028 | 12 | 12 | 0 | 0.006 | 0.0005 | 0.001 | 0 | 0.504 | 0.464 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.0777 | 0.0028 | 12 | 12 | 0 | 0.008 | 0.0007 | 0.001 | 0 | 0.503 | 0.464 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0781 | 0.0029 | 12 | 12 | 0 | 0.01 | 0.0008 | 0.001 | 0 | 0.503 | 0.464 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0793 | 0.0029 | 12 | 12 | 0 | 0.008 | 0.0007 | 0.001 | 0 | 0.504 | 0.465 |
| `09db5d1` | 2026-10-06 | 0/5 | 0.0766 | 0.0029 | 12 | 12 | 0 | 0.006 | 0.0005 | 0.001 | 0 | 0.51 | 0.471 |
| `528b490` | 2026-10-06 | 0/2 | 0.0808 | 0.003 | 12 | 12 | 0 | 0.011 | 0.0009 | 0.001 | 0 | 0.51 | 0.471 |
| `45106e9` | 2026-10-09 | 0/5 | 0.0771 | 0.0028 | 12 | 12 | 0 | 0.007 | 0.0006 | 0.001 | 0 | 0.51 | 0.471 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0809 | 0.003 | 12 | 12 | 0 | 0.01 | 0.0008 | 0.001 | 0 | 0.508 | 0.47 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0.079 | 0.0029 | 12 | 12 | 0 | 0.011 | 0.0009 | 0.001 | 0 | 0.509 | 0.47 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.0774 | 0.0029 | 12 | 12 | 0 | 0.01 | 0.0008 | 0.001 | 0 | 0.509 | 0.47 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.079 | 0.003 | 12 | 12 | 0 | 0.01 | 0.0008 | 0.001 | 0 | 0.51 | 0.471 |
| `94b675a` | 2026-10-09 | 0/5 | 0.0773 | 0.0029 | 12 | 12 | 0 | 0.009 | 0.0008 | 0.001 | 0 | 0.509 | 0.471 |
| `2865189` | 2026-10-20 | 0/5 | 0.084 | 0.0029 | 17 | 17 | 0 | 0.013 | 0.0008 | 0.001 | 2 | 0.522 | 0.482 |
| `0036d3b` | 2026-10-30 | 0/5 | 0.0835 | 0.0029 | 17 | 17 | 0 | 0.006 | 0.0004 | 0.001 | 2 | 0.522 | 0.483 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0837 | 0.0029 | 17 | 17 | 0 | 0.01 | 0.0006 | 0.001 | 2 | 0.522 | 0.482 |
| `da01bef` | 2026-11-02 | 0/5 | 0.0885 | 0.0029 | 19 | 19 | 0 | 0.01 | 0.0005 | 0.001 | 2 | 0.549 | 0.507 |
| `29a9106` | 2026-11-02 | 0/5 | 0.0878 | 0.0029 | 19 | 19 | 0 | 0.011 | 0.0006 | 0.001 | 2 | 0.548 | 0.506 |
| `48375c8` | 2026-11-02 | 0/5 | 0.0885 | 0.0029 | 19 | 19 | 0 | 0.012 | 0.0006 | 0.001 | 2 | 0.549 | 0.507 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0882 | 0.0029 | 19 | 19 | 0 | 0.011 | 0.0006 | 0.001 | 2 | 0.549 | 0.507 |
| `b706282` | 2026-11-02 | 0/5 | 0.0885 | 0.0029 | 19 | 19 | 0 | 0.011 | 0.0006 | 0.001 | 2 | 0.549 | 0.507 |
| `e61af05` | 2026-11-03 | 0/5 | 0.0892 | 0.003 | 19 | 19 | 0 | 0.011 | 0.0006 | 0.001 | 2 | 0.562 | 0.519 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0.0895 | 0.003 | 19 | 19 | 0 | 0.013 | 0.0007 | 0.001 | 2 | 0.56 | 0.517 |
| `be6edc7` | 2026-11-09 | 0/5 | 0.09 | 0.003 | 19 | 19 | 0 | 0.013 | 0.0007 | 0.001 | 2 | 0.562 | 0.518 |
| `561bba1` | 2026-11-09 | 0/5 | 0.0898 | 0.003 | 19 | 19 | 0 | 0.011 | 0.0006 | 0.001 | 2 | 0.562 | 0.519 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0.0986 | 0.003 | 27 | 27 | 0 | 0.016 | 0.0006 | 0.001 | 2 | 0.58 | 0.533 |
| `72ac1e6` | 2026-11-10 | 0/5 | 0.0994 | 0.003 | 27 | 27 | 0 | 0.018 | 0.0007 | 0.001 | 2 | 0.582 | 0.536 |
| `0190b2b` | 2026-11-10 | 0/5 | 0.0996 | 0.0032 | 27 | 27 | 0 | 0.016 | 0.0006 | 0.001 | 2 | 0.582 | 0.535 |
| `725d165` | 2026-11-10 | 0/2 | 0.1 | 0.0031 | 27 | 27 | 0 | 0.019 | 0.0007 | 0.001 | 2 | 0.584 | 0.537 |
| `9d2b77c` | 2026-11-10 | 0/5 | 0.0981 | 0.0031 | 27 | 27 | 0 | 0.017 | 0.0006 | 0.001 | 2 | 0.584 | 0.537 |
| `fe9d8f1` | 2026-11-23 | 0/5 | 0.0988 | 0.0031 | 27 | 27 | 0 | 0.018 | 0.0007 | 0.001 | 2 | 0.583 | 0.536 |
| `50acfac` | 2026-11-23 | 0/2 | 0.1 | 0.0032 | 27 | 27 | 0 | 0.022 | 0.0008 | 0.001 | 2 | 0.582 | 0.535 |
| `63c714a` | 2026-12-10 | 0/5 | 0.0991 | 0.0031 | 27 | 27 | 0 | 0.017 | 0.0006 | 0.001 | 2 | 0.583 | 0.536 |
| `e6f50ac` | 2026-12-10 | 0/5 | 0.0981 | 0.0032 | 27 | 27 | 0 | 0.017 | 0.0006 | 0.001 | 2 | 0.582 | 0.536 |
| `287be7d` | 2026-12-10 | 0/5 | 0.0978 | 0.003 | 27 | 27 | 0 | 0.017 | 0.0006 | 0.001 | 2 | 0.584 | 0.537 |
| `69c938b` | 2026-12-15 | 0/5 | 0.0969 | 0.003 | 27 | 27 | 0 | 0.014 | 0.0005 | 0.001 | 2 | 0.584 | 0.537 |
| `eed76db` | 2026-12-15 | 0/2 | 0.0989 | 0.0032 | 27 | 27 | 0 | 0.017 | 0.0006 | 0.001 | 2 | 0.583 | 0.536 |
| `7770bef` | 2026-12-15 | 0/5 | 0.0996 | 0.0031 | 29 | 29 | 0 | 0.017 | 0.0006 | 0.001 | 2 | 0.59 | 0.538 |
| `d9c19fc` | 2026-12-15 | 0/5 | 0.1 | 0.0031 | 29 | 29 | 0 | 0.02 | 0.0007 | 0.001 | 2 | 0.592 | 0.539 |
| `0ee34aa` | 2026-12-20 | 0/5 | 0.1 | 0.0031 | 29 | 29 | 0 | 0.016 | 0.0006 | 0.001 | 2 | 0.591 | 0.539 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.101 | 0.0056 | 29 | 29 | 0 | 0.019 | 0.0007 | 0.001 | 2 | 0.601 | 0.547 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.103 | 0.0055 | 33 | 33 | 0 | 0.017 | 0.0005 | 0.001 | 4 | 0.607 | 0.552 |
| `de79529` | 2026-12-20 | 3/3 | 0.103 | 0.0055 | 33 | 33 | 0 | 0.017 | 0.0005 | 0.001 | 4 | 0.607 | 0.552 |

### `test_ac6_004_datos_de_acompanante_incompletos_o_invalidos`

| Campo | Valor |
| --- | --- |
| Salud | 72/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | dc057b4 (2026-10-04 18:47:15) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC6-004] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC6: Identificación de las personas en sala |
| Descripción del criterio | Identificación de las personas en sala. |
| Descripción del caso de prueba | Datos de acompañante incompletos o inválidos (garantizar que se exigen nombre y correo válidos para cada acompañante, indicando qué dato falta en cada caso) |
| Nota | Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De los avisos de US-03 (`da01bef`) y de los bloques por área de US-05 (`7770bef`) vienen `consultas_db` +6, `consultas_lectura` +6, `memoria_peak_mb` +59 KB, que no son de US-02. Las etiquetas `consultas_db:sum_30`, `consultas_lectura:sum_30`, `memoria_peak_mb:sum_50` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.<br><br>Costo explicado: `consultas_lectura` +12 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.127 | 0.0882 | 0.105 | 0.106 | 0.105 | Mediana | 0.127 | 88 |
| Verificación | 0.0079 | 0.0068 | 0.0073 | 0.00727 | 0.0073 | Mediana | 0.0079 | 100 |
| Consultas DB | 47 | 16 | 26 | 27.9 | 26 | Mediana | 47 | 0 |
| Lectura | 47 | 16 | 26 | 27.9 | 26 | Mediana | 47 | 0 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.021 | 0.005 | 0.014 | 0.0156 | 0.014 | Mediana | 0.032 | 100 |
| T. DB prom. | 0.0004 | 0.0003 | 0.0006 | 0.000536 | 0.0006 | Mediana | 0.0008 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 6 | 0 | 3 | 2.04 | ≤2 | Absoluta | 6 | 50 |
| Mem. peak | 0.799 | 0.668 | 0.726 | 0.725 | 0.726 | Mediana | 0.799 | 64 |
| Mem. final | 0.746 | 0.63 | 0.685 | 0.683 | 0.685 | Mediana | 0.746 | 69 |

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
| `dc057b4` | 2026-10-04 | 5/5 | 0.0975 | 0.0072 | 24 | 24 | 0 | 0.012 | 0.0005 | 0.001 | 0 | 0.687 | 0.65 |
| `23d383d` | 2026-10-04 | 5/5 | 0.0976 | 0.0073 | 24 | 24 | 0 | 0.014 | 0.0006 | 0.001 | 0 | 0.686 | 0.649 |
| `b7b9a84` | 2026-10-04 | 5/5 | 0.0975 | 0.0073 | 24 | 24 | 0 | 0.011 | 0.0005 | 0.001 | 0 | 0.686 | 0.649 |
| `78208b6` | 2026-10-05 | 5/5 | 0.09 | 0.0069 | 16 | 16 | 0 | 0.01 | 0.0006 | 0.001 | 0 | 0.668 | 0.63 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0893 | 0.0068 | 16 | 16 | 0 | 0.01 | 0.0006 | 0.001 | 0 | 0.67 | 0.632 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.089 | 0.0068 | 16 | 16 | 0 | 0.011 | 0.0007 | 0.001 | 0 | 0.67 | 0.632 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0889 | 0.0068 | 16 | 16 | 0 | 0.009 | 0.0006 | 0.001 | 0 | 0.669 | 0.631 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0882 | 0.0068 | 16 | 16 | 0 | 0.009 | 0.0006 | 0.001 | 0 | 0.67 | 0.632 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0882 | 0.0068 | 16 | 16 | 0 | 0.005 | 0.0003 | 0.001 | 0 | 0.671 | 0.632 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0895 | 0.0069 | 16 | 16 | 0 | 0.007 | 0.0004 | 0.001 | 0 | 0.678 | 0.639 |
| `528b490` | 2026-10-06 | 3/3 | 0.0895 | 0.0069 | 16 | 16 | 0 | 0.007 | 0.0004 | 0.001 | 0 | 0.678 | 0.639 |
| `45106e9` | 2026-10-09 | 3/3 | 0.0895 | 0.0069 | 16 | 16 | 0 | 0.007 | 0.0004 | 0.001 | 0 | 0.678 | 0.64 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0895 | 0.0069 | 16 | 16 | 0 | 0.005 | 0.0003 | 0.001 | 0 | 0.676 | 0.638 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0888 | 0.0069 | 16 | 16 | 0 | 0.005 | 0.0003 | 0.001 | 0 | 0.678 | 0.64 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0888 | 0.0069 | 16 | 16 | 0 | 0.005 | 0.0003 | 0.001 | 0 | 0.678 | 0.639 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0884 | 0.0069 | 16 | 16 | 0 | 0.005 | 0.0003 | 0.001 | 0 | 0.678 | 0.64 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0888 | 0.007 | 16 | 16 | 0 | 0.007 | 0.0004 | 0.001 | 0 | 0.678 | 0.639 |
| `2865189` | 2026-10-20 | 5/5 | 0.099 | 0.007 | 23 | 23 | 0 | 0.013 | 0.0006 | 0.001 | 3 | 0.697 | 0.658 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0983 | 0.007 | 23 | 23 | 0 | 0.015 | 0.0007 | 0.001 | 3 | 0.697 | 0.658 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0981 | 0.007 | 23 | 23 | 0 | 0.011 | 0.0005 | 0.001 | 3 | 0.697 | 0.658 |
| `da01bef` | 2026-11-02 | 5/5 | 0.104 | 0.0071 | 26 | 26 | 0 | 0.013 | 0.0005 | 0.001 | 3 | 0.726 | 0.685 |
| `29a9106` | 2026-11-02 | 5/5 | 0.105 | 0.007 | 26 | 26 | 0 | 0.014 | 0.0005 | 0.001 | 3 | 0.724 | 0.683 |
| `48375c8` | 2026-11-02 | 3/3 | 0.105 | 0.007 | 26 | 26 | 0 | 0.014 | 0.0005 | 0.001 | 3 | 0.726 | 0.685 |
| `b906a21` | 2026-11-02 | 3/3 | 0.105 | 0.007 | 26 | 26 | 0 | 0.014 | 0.0005 | 0.001 | 3 | 0.725 | 0.683 |
| `b706282` | 2026-11-02 | 5/5 | 0.104 | 0.007 | 26 | 26 | 0 | 0.015 | 0.0006 | 0.001 | 3 | 0.725 | 0.685 |
| `e61af05` | 2026-11-03 | 5/5 | 0.105 | 0.0073 | 26 | 26 | 0 | 0.014 | 0.0005 | 0.001 | 3 | 0.741 | 0.7 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.105 | 0.0074 | 26 | 26 | 0 | 0.015 | 0.0006 | 0.001 | 3 | 0.739 | 0.698 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.105 | 0.0075 | 26 | 26 | 0 | 0.016 | 0.0006 | 0.001 | 3 | 0.741 | 0.699 |
| `561bba1` | 2026-11-09 | 5/5 | 0.105 | 0.0075 | 26 | 26 | 0 | 0.012 | 0.0005 | 0.001 | 3 | 0.741 | 0.7 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.12 | 0.0075 | 38 | 38 | 0 | 0.025 | 0.0007 | 0.001 | 3 | 0.763 | 0.719 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.121 | 0.0075 | 38 | 38 | 0 | 0.026 | 0.0007 | 0.001 | 3 | 0.764 | 0.721 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.121 | 0.0077 | 38 | 38 | 0 | 0.026 | 0.0007 | 0.001 | 3 | 0.765 | 0.721 |
| `725d165` | 2026-11-10 | 3/3 | 0.121 | 0.0077 | 38 | 38 | 0 | 0.026 | 0.0007 | 0.001 | 3 | 0.766 | 0.722 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.118 | 0.0077 | 38 | 38 | 0 | 0.017 | 0.0004 | 0.001 | 3 | 0.765 | 0.721 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.119 | 0.0077 | 38 | 38 | 0 | 0.022 | 0.0006 | 0.001 | 3 | 0.766 | 0.722 |
| `50acfac` | 2026-11-23 | 3/3 | 0.119 | 0.0076 | 38 | 38 | 0 | 0.022 | 0.0006 | 0.001 | 3 | 0.766 | 0.722 |
| `63c714a` | 2026-12-10 | 5/5 | 0.12 | 0.0077 | 38 | 38 | 0 | 0.027 | 0.0007 | 0.001 | 3 | 0.766 | 0.722 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.119 | 0.0076 | 38 | 38 | 0 | 0.023 | 0.0006 | 0.001 | 3 | 0.765 | 0.721 |
| `287be7d` | 2026-12-10 | 3/3 | 0.119 | 0.0076 | 38 | 38 | 0 | 0.023 | 0.0006 | 0.001 | 3 | 0.766 | 0.722 |
| `69c938b` | 2026-12-15 | 5/5 | 0.119 | 0.0074 | 38 | 38 | 0 | 0.024 | 0.0006 | 0.001 | 3 | 0.765 | 0.72 |
| `eed76db` | 2026-12-15 | 3/3 | 0.119 | 0.0074 | 38 | 38 | 0 | 0.024 | 0.0006 | 0.001 | 3 | 0.765 | 0.721 |
| `7770bef` | 2026-12-15 | 5/5 | 0.122 | 0.0077 | 41 | 41 | 0 | 0.026 | 0.0006 | 0.001 | 3 | 0.776 | 0.724 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.123 | 0.0077 | 41 | 41 | 0 | 0.032 | 0.0008 | 0.001 | 3 | 0.776 | 0.724 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.122 | 0.0077 | 41 | 41 | 0 | 0.024 | 0.0006 | 0.001 | 3 | 0.777 | 0.724 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.123 | 0.0079 | 41 | 41 | 0 | 0.021 | 0.0005 | 0.001 | 3 | 0.79 | 0.738 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.127 | 0.0079 | 47 | 47 | 0 | 0.021 | 0.0004 | 0.001 | 6 | 0.798 | 0.746 |
| `de79529` | 2026-12-20 | 3/3 | 0.127 | 0.0079 | 47 | 47 | 0 | 0.021 | 0.0004 | 0.001 | 6 | 0.799 | 0.746 |

### `test_ac6_005_acompanantes_duplicados_o_coincidentes`

| Campo | Valor |
| --- | --- |
| Salud | 72/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | dc057b4 (2026-10-04 18:47:15) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC6-005] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC6: Identificación de las personas en sala |
| Descripción del criterio | Identificación de las personas en sala. |
| Descripción del caso de prueba | Acompañantes duplicados o coincidentes con el solicitante (impedir identificar dos veces a la misma persona, ya sea repitiendo un correo, con distinta capitalización, o incluyendo el correo del propio solicitante) |
| Nota | Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De los avisos de US-03 (`da01bef`) y de los bloques por área de US-05 (`7770bef`) vienen `consultas_db` +6, `consultas_lectura` +6, `memoria_peak_mb` +57 KB, que no son de US-02. Las etiquetas `consultas_db:sum_30`, `consultas_lectura:sum_30`, `memoria_peak_mb:sum_50` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.<br><br>Costo explicado: `consultas_lectura` +12 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.128 | 0.0882 | 0.104 | 0.106 | 0.104 | Mediana | 0.128 | 87 |
| Verificación | 0.0079 | 0.0068 | 0.0073 | 0.00732 | 0.0073 | Mediana | 0.008 | 100 |
| Consultas DB | 47 | 16 | 26 | 27.9 | 26 | Mediana | 47 | 0 |
| Lectura | 47 | 16 | 26 | 27.9 | 26 | Mediana | 47 | 0 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.025 | 0.006 | 0.015 | 0.0161 | 0.015 | Mediana | 0.028 | 100 |
| T. DB prom. | 0.0005 | 0.0004 | 0.0006 | 0.00056 | 0.0006 | Mediana | 0.0007 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 6 | 0 | 3 | 2.04 | ≤2 | Absoluta | 6 | 50 |
| Mem. peak | 0.788 | 0.655 | 0.711 | 0.712 | 0.711 | Mediana | 0.788 | 61 |
| Mem. final | 0.729 | 0.616 | 0.669 | 0.667 | 0.669 | Mediana | 0.729 | 69 |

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
| `dc057b4` | 2026-10-04 | 5/5 | 0.0981 | 0.0072 | 24 | 24 | 0 | 0.012 | 0.0005 | 0.001 | 0 | 0.674 | 0.631 |
| `23d383d` | 2026-10-04 | 5/5 | 0.0981 | 0.0073 | 24 | 24 | 0 | 0.011 | 0.0005 | 0.001 | 0 | 0.673 | 0.63 |
| `b7b9a84` | 2026-10-04 | 5/5 | 0.0971 | 0.0073 | 24 | 24 | 0 | 0.009 | 0.0004 | 0.001 | 0 | 0.674 | 0.631 |
| `78208b6` | 2026-10-05 | 5/5 | 0.0899 | 0.0069 | 16 | 16 | 0 | 0.009 | 0.0006 | 0.001 | 0 | 0.656 | 0.617 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0891 | 0.0069 | 16 | 16 | 0 | 0.011 | 0.0007 | 0.001 | 0 | 0.656 | 0.617 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0882 | 0.0068 | 16 | 16 | 0 | 0.007 | 0.0004 | 0.001 | 0 | 0.656 | 0.617 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0883 | 0.0068 | 16 | 16 | 0 | 0.007 | 0.0004 | 0.001 | 0 | 0.655 | 0.616 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0883 | 0.0068 | 16 | 16 | 0 | 0.007 | 0.0004 | 0.001 | 0 | 0.655 | 0.617 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0883 | 0.0068 | 16 | 16 | 0 | 0.007 | 0.0004 | 0.001 | 0 | 0.656 | 0.616 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.089 | 0.007 | 16 | 16 | 0 | 0.008 | 0.0005 | 0.001 | 0 | 0.664 | 0.624 |
| `528b490` | 2026-10-06 | 3/3 | 0.089 | 0.007 | 16 | 16 | 0 | 0.008 | 0.0005 | 0.001 | 0 | 0.663 | 0.624 |
| `45106e9` | 2026-10-09 | 3/3 | 0.089 | 0.007 | 16 | 16 | 0 | 0.008 | 0.0005 | 0.001 | 0 | 0.663 | 0.624 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.089 | 0.007 | 16 | 16 | 0 | 0.008 | 0.0005 | 0.001 | 0 | 0.663 | 0.624 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0888 | 0.007 | 16 | 16 | 0 | 0.008 | 0.0005 | 0.001 | 0 | 0.663 | 0.624 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0888 | 0.007 | 16 | 16 | 0 | 0.006 | 0.0004 | 0.001 | 0 | 0.663 | 0.623 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0888 | 0.007 | 16 | 16 | 0 | 0.006 | 0.0004 | 0.001 | 0 | 0.664 | 0.624 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0892 | 0.007 | 16 | 16 | 0 | 0.011 | 0.0007 | 0.001 | 0 | 0.663 | 0.624 |
| `2865189` | 2026-10-20 | 5/5 | 0.0982 | 0.007 | 23 | 23 | 0 | 0.01 | 0.0004 | 0.001 | 3 | 0.681 | 0.642 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0987 | 0.0071 | 23 | 23 | 0 | 0.013 | 0.0006 | 0.001 | 3 | 0.682 | 0.643 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0988 | 0.0071 | 23 | 23 | 0 | 0.012 | 0.0005 | 0.001 | 3 | 0.682 | 0.642 |
| `da01bef` | 2026-11-02 | 5/5 | 0.104 | 0.0071 | 26 | 26 | 0 | 0.015 | 0.0006 | 0.001 | 3 | 0.711 | 0.669 |
| `29a9106` | 2026-11-02 | 5/5 | 0.104 | 0.007 | 26 | 26 | 0 | 0.013 | 0.0005 | 0.001 | 3 | 0.71 | 0.668 |
| `48375c8` | 2026-11-02 | 3/3 | 0.104 | 0.007 | 26 | 26 | 0 | 0.013 | 0.0005 | 0.001 | 3 | 0.711 | 0.668 |
| `b906a21` | 2026-11-02 | 3/3 | 0.103 | 0.007 | 26 | 26 | 0 | 0.011 | 0.0004 | 0.001 | 3 | 0.711 | 0.668 |
| `b706282` | 2026-11-02 | 5/5 | 0.105 | 0.007 | 26 | 26 | 0 | 0.017 | 0.0007 | 0.001 | 3 | 0.711 | 0.669 |
| `e61af05` | 2026-11-03 | 5/5 | 0.106 | 0.0075 | 26 | 26 | 0 | 0.018 | 0.0007 | 0.001 | 3 | 0.727 | 0.684 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.106 | 0.0074 | 26 | 26 | 0 | 0.016 | 0.0006 | 0.001 | 3 | 0.727 | 0.683 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.105 | 0.0075 | 26 | 26 | 0 | 0.015 | 0.0006 | 0.001 | 3 | 0.729 | 0.684 |
| `561bba1` | 2026-11-09 | 5/5 | 0.106 | 0.0075 | 26 | 26 | 0 | 0.018 | 0.0007 | 0.001 | 3 | 0.727 | 0.683 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.121 | 0.0075 | 38 | 38 | 0 | 0.028 | 0.0007 | 0.001 | 3 | 0.752 | 0.704 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.121 | 0.0075 | 38 | 38 | 0 | 0.022 | 0.0006 | 0.001 | 3 | 0.753 | 0.705 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.121 | 0.0077 | 38 | 38 | 0 | 0.026 | 0.0007 | 0.001 | 3 | 0.754 | 0.705 |
| `725d165` | 2026-11-10 | 3/3 | 0.121 | 0.0077 | 38 | 38 | 0 | 0.026 | 0.0007 | 0.001 | 3 | 0.754 | 0.705 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.119 | 0.0077 | 38 | 38 | 0 | 0.023 | 0.0006 | 0.001 | 3 | 0.755 | 0.705 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.119 | 0.0078 | 38 | 38 | 0 | 0.025 | 0.0007 | 0.001 | 3 | 0.755 | 0.704 |
| `50acfac` | 2026-11-23 | 3/3 | 0.119 | 0.0077 | 38 | 38 | 0 | 0.025 | 0.0007 | 0.001 | 3 | 0.751 | 0.702 |
| `63c714a` | 2026-12-10 | 5/5 | 0.12 | 0.0077 | 38 | 38 | 0 | 0.022 | 0.0006 | 0.001 | 3 | 0.755 | 0.706 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.121 | 0.0078 | 38 | 38 | 0 | 0.024 | 0.0006 | 0.001 | 3 | 0.754 | 0.705 |
| `287be7d` | 2026-12-10 | 3/3 | 0.121 | 0.0078 | 38 | 38 | 0 | 0.024 | 0.0006 | 0.001 | 3 | 0.754 | 0.705 |
| `69c938b` | 2026-12-15 | 5/5 | 0.119 | 0.0075 | 38 | 38 | 0 | 0.023 | 0.0006 | 0.001 | 3 | 0.754 | 0.704 |
| `eed76db` | 2026-12-15 | 3/3 | 0.119 | 0.0075 | 38 | 38 | 0 | 0.023 | 0.0006 | 0.001 | 3 | 0.754 | 0.706 |
| `7770bef` | 2026-12-15 | 5/5 | 0.122 | 0.0078 | 41 | 41 | 0 | 0.024 | 0.0006 | 0.001 | 3 | 0.766 | 0.709 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.123 | 0.0077 | 41 | 41 | 0 | 0.027 | 0.0007 | 0.001 | 3 | 0.765 | 0.708 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.122 | 0.0077 | 41 | 41 | 0 | 0.024 | 0.0006 | 0.001 | 3 | 0.765 | 0.709 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.123 | 0.008 | 41 | 41 | 0 | 0.025 | 0.0006 | 0.001 | 3 | 0.781 | 0.722 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.128 | 0.0079 | 47 | 47 | 0 | 0.025 | 0.0005 | 0.001 | 6 | 0.788 | 0.729 |
| `de79529` | 2026-12-20 | 3/3 | 0.128 | 0.0079 | 47 | 47 | 0 | 0.025 | 0.0005 | 0.001 | 6 | 0.788 | 0.729 |

### `test_ac6_006_limite_maximo_de_personas_y_acompanantes`

| Campo | Valor |
| --- | --- |
| Salud | 70/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | dc057b4 (2026-10-04 18:47:15) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC6-006] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC6: Identificación de las personas en sala |
| Descripción del criterio | Identificación de las personas en sala. |
| Descripción del caso de prueba | Límite máximo de personas y acompañantes (asegurar que no se pueden registrar más personas que el máximo permitido, aun manipulando la cantidad de filas del formulario) |
| Nota | Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De los avisos de US-03 (`da01bef`) y de los bloques por área de US-05 (`7770bef`) vienen `consultas_db` +9, `consultas_lectura` +9, `memoria_peak_mb` +62 KB, que no son de US-02. Las etiquetas `consultas_db:sum_30`, `consultas_lectura:sum_30`, `memoria_peak_mb:sum_40` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.<br><br>Costo explicado: `consultas_lectura` +20 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011) y +1 en `63c714a` (el bloqueo de la cuenta al enviar, que impide que una sanción y un envío se crucen). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.161 | 0.103 | 0.12 | 0.125 | 0.12 | Mediana | 0.161 | 74 |
| Verificación | 0.0079 | 0.0071 | 0.0074 | 0.0075 | 0.0074 | Mediana | 0.008 | 100 |
| Consultas DB | 88 | 37 | 48 | 53.7 | 48 | Mediana | 88 | 0 |
| Lectura | 80 | 29 | 40 | 45.7 | 40 | Mediana | 80 | 0 |
| Escritura | 8 | 8 | 8 | 8 | 8 | Mediana | 8 | 100 |
| T. DB total | 0.039 | 0.01 | 0.019 | 0.0237 | 0.019 | Mediana | 0.043 | 100 |
| T. DB prom. | 0.0004 | 0.0002 | 0.0004 | 0.000428 | 0.0004 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 22 | 3 | 7 | 8.09 | ≤2 | Absoluta | 22 | 0 |
| Mem. peak | 1.15 | 1 | 1.05 | 1.06 | 1.05 | Mediana | 1.15 | 65 |
| Mem. final | 0.771 | 0.645 | 0.692 | 0.694 | 0.692 | Mediana | 0.771 | 58 |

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
| `dc057b4` | 2026-10-04 | 5/5 | 0.114 | 0.0073 | 46 | 38 | 8 | 0.018 | 0.0004 | 0.001 | 4 | 1.02 | 0.646 |
| `23d383d` | 2026-10-04 | 5/5 | 0.114 | 0.0074 | 46 | 38 | 8 | 0.01 | 0.0002 | 0.001 | 4 | 1.02 | 0.647 |
| `b7b9a84` | 2026-10-04 | 5/5 | 0.114 | 0.0073 | 46 | 38 | 8 | 0.015 | 0.0003 | 0.001 | 4 | 1.02 | 0.647 |
| `78208b6` | 2026-10-05 | 5/5 | 0.104 | 0.0072 | 37 | 29 | 8 | 0.014 | 0.0004 | 0.001 | 3 | 1 | 0.645 |
| `124ae67` | 2026-10-05 | 5/5 | 0.104 | 0.0073 | 37 | 29 | 8 | 0.013 | 0.0004 | 0.001 | 3 | 1 | 0.646 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.103 | 0.0072 | 37 | 29 | 8 | 0.013 | 0.0004 | 0.001 | 3 | 1 | 0.646 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.103 | 0.0071 | 37 | 29 | 8 | 0.015 | 0.0004 | 0.001 | 3 | 1 | 0.645 |
| `c199a04` | 2026-10-05 | 3/3 | 0.103 | 0.0071 | 37 | 29 | 8 | 0.015 | 0.0004 | 0.001 | 3 | 1 | 0.646 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.103 | 0.0071 | 37 | 29 | 8 | 0.015 | 0.0004 | 0.001 | 3 | 1 | 0.645 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.104 | 0.0073 | 37 | 29 | 8 | 0.017 | 0.0005 | 0.001 | 3 | 1.01 | 0.651 |
| `528b490` | 2026-10-06 | 3/3 | 0.104 | 0.0073 | 37 | 29 | 8 | 0.011 | 0.0003 | 0.001 | 3 | 1.01 | 0.652 |
| `45106e9` | 2026-10-09 | 3/3 | 0.104 | 0.0073 | 37 | 29 | 8 | 0.011 | 0.0003 | 0.001 | 3 | 1.01 | 0.652 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.104 | 0.0073 | 37 | 29 | 8 | 0.011 | 0.0003 | 0.001 | 3 | 1.01 | 0.652 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.104 | 0.0072 | 37 | 29 | 8 | 0.011 | 0.0003 | 0.001 | 3 | 1.01 | 0.651 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.104 | 0.0072 | 37 | 29 | 8 | 0.011 | 0.0003 | 0.001 | 3 | 1.01 | 0.653 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.104 | 0.0072 | 37 | 29 | 8 | 0.011 | 0.0003 | 0.001 | 3 | 1.01 | 0.65 |
| `94b675a` | 2026-10-09 | 5/5 | 0.104 | 0.0072 | 37 | 29 | 8 | 0.016 | 0.0004 | 0.001 | 3 | 1.01 | 0.651 |
| `2865189` | 2026-10-20 | 5/5 | 0.114 | 0.0073 | 44 | 36 | 8 | 0.018 | 0.0004 | 0.001 | 6 | 1.03 | 0.666 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.113 | 0.0073 | 44 | 36 | 8 | 0.018 | 0.0004 | 0.001 | 6 | 1.02 | 0.664 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.114 | 0.0072 | 46 | 38 | 8 | 0.019 | 0.0004 | 0.001 | 7 | 1.03 | 0.669 |
| `da01bef` | 2026-11-02 | 5/5 | 0.12 | 0.0073 | 48 | 40 | 8 | 0.023 | 0.0005 | 0.001 | 7 | 1.06 | 0.692 |
| `29a9106` | 2026-11-02 | 5/5 | 0.12 | 0.0074 | 48 | 40 | 8 | 0.019 | 0.0004 | 0.001 | 7 | 1.05 | 0.691 |
| `48375c8` | 2026-11-02 | 3/3 | 0.12 | 0.0074 | 48 | 40 | 8 | 0.019 | 0.0004 | 0.001 | 7 | 1.05 | 0.691 |
| `b906a21` | 2026-11-02 | 3/3 | 0.12 | 0.0074 | 48 | 40 | 8 | 0.019 | 0.0004 | 0.001 | 7 | 1.05 | 0.692 |
| `b706282` | 2026-11-02 | 5/5 | 0.119 | 0.0074 | 48 | 40 | 8 | 0.02 | 0.0004 | 0.001 | 7 | 1.05 | 0.69 |
| `e61af05` | 2026-11-03 | 5/5 | 0.12 | 0.0075 | 48 | 40 | 8 | 0.018 | 0.0004 | 0.001 | 7 | 1.07 | 0.703 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.121 | 0.0075 | 48 | 40 | 8 | 0.019 | 0.0004 | 0.001 | 7 | 1.07 | 0.703 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.122 | 0.0077 | 48 | 40 | 8 | 0.023 | 0.0005 | 0.001 | 7 | 1.07 | 0.704 |
| `561bba1` | 2026-11-09 | 5/5 | 0.12 | 0.0077 | 48 | 40 | 8 | 0.023 | 0.0005 | 0.001 | 7 | 1.07 | 0.705 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.143 | 0.0077 | 68 | 60 | 8 | 0.036 | 0.0005 | 0.001 | 12 | 1.1 | 0.732 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.144 | 0.0077 | 68 | 60 | 8 | 0.035 | 0.0005 | 0.001 | 12 | 1.1 | 0.732 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.144 | 0.0078 | 68 | 60 | 8 | 0.035 | 0.0005 | 0.001 | 12 | 1.1 | 0.732 |
| `725d165` | 2026-11-10 | 3/3 | 0.144 | 0.0078 | 68 | 60 | 8 | 0.035 | 0.0005 | 0.001 | 12 | 1.1 | 0.733 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.143 | 0.0078 | 68 | 60 | 8 | 0.036 | 0.0005 | 0.001 | 12 | 1.1 | 0.735 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.143 | 0.0079 | 68 | 60 | 8 | 0.033 | 0.0005 | 0.001 | 12 | 1.1 | 0.735 |
| `50acfac` | 2026-11-23 | 3/3 | 0.143 | 0.0078 | 68 | 60 | 8 | 0.033 | 0.0005 | 0.001 | 12 | 1.1 | 0.733 |
| `63c714a` | 2026-12-10 | 5/5 | 0.144 | 0.0078 | 69 | 61 | 8 | 0.037 | 0.0005 | 0.001 | 12 | 1.1 | 0.736 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.144 | 0.0078 | 69 | 61 | 8 | 0.039 | 0.0006 | 0.001 | 12 | 1.1 | 0.733 |
| `287be7d` | 2026-12-10 | 3/3 | 0.144 | 0.0078 | 69 | 61 | 8 | 0.039 | 0.0006 | 0.001 | 12 | 1.1 | 0.735 |
| `69c938b` | 2026-12-15 | 5/5 | 0.142 | 0.0075 | 69 | 61 | 8 | 0.026 | 0.0004 | 0.001 | 12 | 1.1 | 0.735 |
| `eed76db` | 2026-12-15 | 3/3 | 0.142 | 0.0075 | 69 | 61 | 8 | 0.026 | 0.0004 | 0.001 | 12 | 1.1 | 0.736 |
| `7770bef` | 2026-12-15 | 5/5 | 0.152 | 0.0077 | 76 | 68 | 8 | 0.042 | 0.0006 | 0.001 | 14 | 1.13 | 0.746 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.15 | 0.008 | 76 | 68 | 8 | 0.037 | 0.0005 | 0.001 | 14 | 1.13 | 0.744 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.151 | 0.0079 | 76 | 68 | 8 | 0.043 | 0.0006 | 0.001 | 14 | 1.13 | 0.745 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.152 | 0.008 | 76 | 68 | 8 | 0.041 | 0.0005 | 0.001 | 14 | 1.14 | 0.753 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.161 | 0.0079 | 88 | 80 | 8 | 0.039 | 0.0004 | 0.001 | 22 | 1.15 | 0.771 |
| `de79529` | 2026-12-20 | 3/3 | 0.161 | 0.0079 | 88 | 80 | 8 | 0.039 | 0.0004 | 0.001 | 22 | 1.15 | 0.771 |

### `test_ac6_007_identificacion_disponible_para_el_validador`

| Campo | Valor |
| --- | --- |
| Salud | 90/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 124ae67 (2026-10-05 11:41:08) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC6-007] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC6: Identificación de las personas en sala |
| Descripción del criterio | Identificación de las personas en sala. |
| Descripción del caso de prueba | Identificación disponible para el validador (verificar que el validador puede ver quiénes estarán en sala al revisar la solicitud) |
| Nota | El envío va en el Setup porque el criterio es lo que ve la otra pantalla: la Ejecución mide solo esa consulta, y el registro de la solicitud lo miden AC5-001 y AC10-003.<br><br>Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De los bloques por área de US-05 (`7770bef`) vienen `consultas_db` +5, `consultas_lectura` +5, `memoria_peak_mb` +86 KB, que no son de US-02. Las etiquetas `consultas_db:sum_40`, `consultas_lectura:sum_40`, `memoria_peak_mb:sum_60` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.<br><br>La otra pantalla es el panel del validador (US-07): un cambio de ese panel cambia también las métricas de este caso. Si baja su salud sin cambios de US-02, corresponde un ajuste `sum` sobre la métrica afectada, con su motivo aquí.<br><br>Costo explicado: `consultas_lectura` +8 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011) y +1 en `63c714a` (el bloqueo de la cuenta al enviar, que impide que una sanción y un envío se crucen). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0279 | 0.0164 | 0.0245 | 0.0234 | 0.0245 | Mediana | 0.0279 | 100 |
| Verificación | 0.0011 | 0.001 | 0.0011 | 0.0011 | 0.0011 | Mediana | 0.0012 | 100 |
| Consultas DB | 15 | 9 | 14 | 12.9 | 14 | Mediana | 15 | 86 |
| Lectura | 15 | 9 | 14 | 12.9 | 14 | Mediana | 15 | 86 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.012 | 0.001 | 0.01 | 0.00933 | 0.01 | Mediana | 0.012 | 100 |
| T. DB prom. | 0.0008 | 0.0001 | 0.0007 | 0.000702 | 0.0007 | Mediana | 0.0009 | 100 |
| Consulta lenta | 0.002 | 0.001 | 0.002 | 0.00188 | 0.002 | Mediana | 0.002 | 100 |
| Duplicadas (abs.) | 1 | 0 | 1 | 0.651 | ≤2 | Absoluta | 1 | 100 |
| Mem. peak | 0.536 | 0.363 | 0.445 | 0.446 | 0.445 | Mediana | 0.536 | 25 |
| Mem. final | 0.138 | 0.0897 | 0.131 | 0.125 | 0.131 | Mediana | 0.138 | 100 |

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
| `dc057b4` | 2026-10-04 | 0/5 | 0.0105 | 0.0013 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.33 | 0.0303 |
| `23d383d` | 2026-10-04 | 0/5 | 0.0108 | 0.0013 | 4 | 4 | 0 | 0.003 | 0.0008 | 0.001 | 0 | 0.33 | 0.0307 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0.0106 | 0.0013 | 4 | 4 | 0 | 0.002 | 0.0005 | 0.001 | 0 | 0.33 | 0.0302 |
| `78208b6` | 2026-10-05 | 0/5 | 0.0113 | 0.0013 | 4 | 4 | 0 | 0.002 | 0.0005 | 0.001 | 0 | 0.334 | 0.0588 |
| `124ae67` | 2026-10-05 | 5/5 | 0.017 | 0.0012 | 9 | 9 | 0 | 0.006 | 0.0007 | 0.001 | 0 | 0.363 | 0.0907 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0164 | 0.0011 | 9 | 9 | 0 | 0.001 | 0.0001 | 0.001 | 0 | 0.367 | 0.0901 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0167 | 0.0011 | 9 | 9 | 0 | 0.003 | 0.0003 | 0.001 | 0 | 0.368 | 0.0902 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0167 | 0.0011 | 9 | 9 | 0 | 0.003 | 0.0003 | 0.001 | 0 | 0.368 | 0.0903 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0167 | 0.0011 | 9 | 9 | 0 | 0.003 | 0.0003 | 0.001 | 0 | 0.367 | 0.0897 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0209 | 0.0011 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.435 | 0.123 |
| `528b490` | 2026-10-06 | 3/3 | 0.0209 | 0.001 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.432 | 0.12 |
| `45106e9` | 2026-10-09 | 3/3 | 0.0209 | 0.001 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.433 | 0.121 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0209 | 0.001 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.435 | 0.123 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0209 | 0.001 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.435 | 0.123 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0209 | 0.001 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.432 | 0.12 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0209 | 0.001 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.433 | 0.121 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0213 | 0.0011 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.432 | 0.12 |
| `2865189` | 2026-10-20 | 5/5 | 0.0209 | 0.0011 | 11 | 11 | 0 | 0.009 | 0.0008 | 0.002 | 0 | 0.432 | 0.121 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0211 | 0.0011 | 11 | 11 | 0 | 0.008 | 0.0007 | 0.002 | 0 | 0.435 | 0.123 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0239 | 0.0011 | 14 | 14 | 0 | 0.012 | 0.0009 | 0.002 | 1 | 0.424 | 0.127 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0244 | 0.0011 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.428 | 0.129 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0245 | 0.0011 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 0.433 | 0.131 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0245 | 0.0011 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 0.433 | 0.131 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0236 | 0.0011 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.433 | 0.131 |
| `b706282` | 2026-11-02 | 5/5 | 0.0243 | 0.0011 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 0.436 | 0.131 |
| `e61af05` | 2026-11-03 | 5/5 | 0.0244 | 0.0011 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.447 | 0.133 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0246 | 0.0011 | 14 | 14 | 0 | 0.009 | 0.0006 | 0.002 | 1 | 0.445 | 0.132 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0251 | 0.0011 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.445 | 0.13 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0252 | 0.0012 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.447 | 0.132 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0254 | 0.0011 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.446 | 0.131 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0248 | 0.0012 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.446 | 0.132 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0254 | 0.0011 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 0.456 | 0.133 |
| `725d165` | 2026-11-10 | 3/3 | 0.0254 | 0.0011 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 0.455 | 0.132 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0255 | 0.0011 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.455 | 0.131 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0253 | 0.0011 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.455 | 0.132 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0253 | 0.0011 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.455 | 0.132 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0252 | 0.0011 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.002 | 1 | 0.457 | 0.133 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0251 | 0.0012 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.453 | 0.13 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0251 | 0.0012 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.455 | 0.132 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0254 | 0.0011 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.455 | 0.131 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0254 | 0.0011 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.002 | 1 | 0.455 | 0.132 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0277 | 0.0011 | 15 | 15 | 0 | 0.011 | 0.0007 | 0.002 | 1 | 0.527 | 0.133 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0274 | 0.0012 | 15 | 15 | 0 | 0.011 | 0.0007 | 0.002 | 1 | 0.528 | 0.134 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0277 | 0.0011 | 15 | 15 | 0 | 0.012 | 0.0008 | 0.002 | 1 | 0.527 | 0.133 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0273 | 0.0011 | 15 | 15 | 0 | 0.011 | 0.0007 | 0.002 | 1 | 0.528 | 0.134 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0279 | 0.0012 | 15 | 15 | 0 | 0.012 | 0.0008 | 0.002 | 1 | 0.536 | 0.138 |
| `de79529` | 2026-12-20 | 3/3 | 0.0279 | 0.0011 | 15 | 15 | 0 | 0.012 | 0.0008 | 0.002 | 1 | 0.536 | 0.138 |

### `test_ac6_008_robustez_ante_caracteres_maliciosos`

| Campo | Valor |
| --- | --- |
| Salud | 64/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 78208b6 (2026-10-05 10:33:21) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC6-008] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC6: Identificación de las personas en sala |
| Descripción del criterio | Identificación de las personas en sala. |
| Descripción del caso de prueba | Robustez ante caracteres especiales o maliciosos en los datos de personas (proteger el resumen, la confirmación y la bandeja de validación frente a intentos básicos de inyección de código) |
| Nota | El panel del validador es uno de los tres lugares que nombra el caso, así que su costo se mide con él.<br><br>Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De los avisos de US-03 (`da01bef`) y de los bloques por área de US-05 (`7770bef`) vienen `consultas_db` +8, `consultas_lectura` +8, `memoria_peak_mb` +127 KB, que no son de US-02. Las etiquetas `consultas_db:sum_40`, `consultas_lectura:sum_40`, `memoria_peak_mb:sum_70` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.<br><br>Costo explicado: `consultas_lectura` +12 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011) y +1 en `63c714a` (el bloqueo de la cuenta al enviar, que impide que una sanción y un envío se crucen). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.102 | 0.0423 | 0.0706 | 0.0711 | 0.0706 | Mediana | 0.102 | 70 |
| Verificación | 0.0019 | 0.0019 | 0.0019 | 0.00193 | 0.0019 | Mediana | 0.0021 | 100 |
| Consultas DB | 84 | 36 | 55 | 56.9 | 55 | Mediana | 84 | 0 |
| Lectura | 80 | 32 | 51 | 52.9 | 51 | Mediana | 80 | 0 |
| Escritura | 4 | 4 | 4 | 4 | 4 | Mediana | 4 | 100 |
| T. DB total | 0.042 | 0.007 | 0.026 | 0.0245 | 0.026 | Mediana | 0.042 | 100 |
| T. DB prom. | 0.0005 | 0.0002 | 0.0004 | 0.000405 | 0.0004 | Mediana | 0.0005 | 100 |
| Consulta lenta | 0.002 | 0.001 | 0.002 | 0.00186 | 0.002 | Mediana | 0.002 | 100 |
| Duplicadas (abs.) | 22 | 3 | 7 | 8.32 | ≤2 | Absoluta | 22 | 0 |
| Mem. peak | 0.725 | 0.476 | 0.584 | 0.583 | 0.584 | Mediana | 0.725 | 9 |
| Mem. final | 0.351 | 0.242 | 0.311 | 0.304 | 0.311 | Mediana | 0.351 | 59 |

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
| `dc057b4` | 2026-10-04 | 0/5 | 0.0335 | 0 | 31 | 27 | 4 | 0.008 | 0.0003 | 0.001 | 4 | 0.498 | 0.154 |
| `23d383d` | 2026-10-04 | 0/5 | 0.0339 | 0 | 31 | 27 | 4 | 0.008 | 0.0003 | 0.001 | 4 | 0.498 | 0.154 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0.0332 | 0 | 31 | 27 | 4 | 0.008 | 0.0003 | 0.001 | 4 | 0.499 | 0.155 |
| `78208b6` | 2026-10-05 | 5/5 | 0.0423 | 0.002 | 36 | 32 | 4 | 0.007 | 0.0002 | 0.001 | 3 | 0.476 | 0.242 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0481 | 0.0019 | 41 | 37 | 4 | 0.01 | 0.0002 | 0.001 | 3 | 0.477 | 0.257 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.048 | 0.0021 | 41 | 37 | 4 | 0.015 | 0.0004 | 0.001 | 3 | 0.476 | 0.258 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0477 | 0.0019 | 41 | 37 | 4 | 0.011 | 0.0003 | 0.001 | 3 | 0.477 | 0.257 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0467 | 0.0019 | 41 | 37 | 4 | 0.01 | 0.0002 | 0.001 | 3 | 0.476 | 0.258 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0466 | 0.0019 | 41 | 37 | 4 | 0.009 | 0.0002 | 0.001 | 3 | 0.476 | 0.257 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0535 | 0.0019 | 43 | 39 | 4 | 0.019 | 0.0004 | 0.002 | 3 | 0.541 | 0.287 |
| `528b490` | 2026-10-06 | 3/3 | 0.0535 | 0.0019 | 43 | 39 | 4 | 0.019 | 0.0004 | 0.002 | 3 | 0.537 | 0.283 |
| `45106e9` | 2026-10-09 | 3/3 | 0.0535 | 0.0019 | 43 | 39 | 4 | 0.015 | 0.0003 | 0.002 | 3 | 0.538 | 0.284 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0533 | 0.0019 | 43 | 39 | 4 | 0.015 | 0.0003 | 0.002 | 3 | 0.539 | 0.286 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0533 | 0.0019 | 43 | 39 | 4 | 0.015 | 0.0003 | 0.002 | 3 | 0.54 | 0.286 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0516 | 0.0019 | 43 | 39 | 4 | 0.014 | 0.0003 | 0.002 | 3 | 0.539 | 0.285 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0516 | 0.0019 | 43 | 39 | 4 | 0.014 | 0.0003 | 0.002 | 3 | 0.538 | 0.285 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0519 | 0.002 | 43 | 39 | 4 | 0.015 | 0.0003 | 0.002 | 3 | 0.538 | 0.284 |
| `2865189` | 2026-10-20 | 5/5 | 0.0597 | 0.0019 | 48 | 44 | 4 | 0.019 | 0.0004 | 0.002 | 5 | 0.551 | 0.29 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0591 | 0.0019 | 48 | 44 | 4 | 0.021 | 0.0004 | 0.002 | 5 | 0.549 | 0.287 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0643 | 0.002 | 53 | 49 | 4 | 0.011 | 0.0002 | 0.002 | 7 | 0.547 | 0.289 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0676 | 0.0019 | 55 | 51 | 4 | 0.01 | 0.0002 | 0.002 | 7 | 0.573 | 0.31 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0704 | 0.0019 | 55 | 51 | 4 | 0.026 | 0.0005 | 0.002 | 7 | 0.574 | 0.31 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0704 | 0.0019 | 55 | 51 | 4 | 0.026 | 0.0005 | 0.002 | 7 | 0.574 | 0.31 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0704 | 0.0019 | 55 | 51 | 4 | 0.026 | 0.0005 | 0.002 | 7 | 0.572 | 0.308 |
| `b706282` | 2026-11-02 | 5/5 | 0.0693 | 0.002 | 55 | 51 | 4 | 0.027 | 0.0005 | 0.002 | 7 | 0.576 | 0.31 |
| `e61af05` | 2026-11-03 | 5/5 | 0.071 | 0.002 | 55 | 51 | 4 | 0.026 | 0.0005 | 0.002 | 7 | 0.594 | 0.314 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0708 | 0.002 | 55 | 51 | 4 | 0.026 | 0.0005 | 0.002 | 7 | 0.592 | 0.312 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0713 | 0.0019 | 55 | 51 | 4 | 0.022 | 0.0004 | 0.002 | 7 | 0.596 | 0.315 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0709 | 0.0019 | 55 | 51 | 4 | 0.024 | 0.0004 | 0.002 | 7 | 0.597 | 0.316 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0859 | 0.0019 | 67 | 63 | 4 | 0.033 | 0.0005 | 0.002 | 12 | 0.605 | 0.32 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0858 | 0.002 | 67 | 63 | 4 | 0.031 | 0.0005 | 0.002 | 12 | 0.606 | 0.321 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0852 | 0.0019 | 67 | 63 | 4 | 0.036 | 0.0005 | 0.002 | 12 | 0.613 | 0.324 |
| `725d165` | 2026-11-10 | 3/3 | 0.0852 | 0.0019 | 67 | 63 | 4 | 0.036 | 0.0005 | 0.002 | 12 | 0.61 | 0.322 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0857 | 0.002 | 67 | 63 | 4 | 0.034 | 0.0005 | 0.002 | 12 | 0.612 | 0.323 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0859 | 0.002 | 67 | 63 | 4 | 0.026 | 0.0004 | 0.002 | 12 | 0.612 | 0.323 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0859 | 0.002 | 67 | 63 | 4 | 0.026 | 0.0004 | 0.002 | 12 | 0.611 | 0.323 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0868 | 0.0019 | 68 | 64 | 4 | 0.03 | 0.0004 | 0.002 | 12 | 0.614 | 0.326 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0861 | 0.0019 | 68 | 64 | 4 | 0.037 | 0.0005 | 0.002 | 12 | 0.614 | 0.325 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0861 | 0.0019 | 68 | 64 | 4 | 0.037 | 0.0005 | 0.002 | 12 | 0.613 | 0.324 |
| `69c938b` | 2026-12-15 | 5/5 | 0.086 | 0.0019 | 68 | 64 | 4 | 0.031 | 0.0005 | 0.002 | 12 | 0.614 | 0.325 |
| `eed76db` | 2026-12-15 | 3/3 | 0.086 | 0.0019 | 68 | 64 | 4 | 0.031 | 0.0005 | 0.002 | 12 | 0.615 | 0.326 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0928 | 0.002 | 74 | 70 | 4 | 0.038 | 0.0005 | 0.002 | 14 | 0.702 | 0.333 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0942 | 0.002 | 74 | 70 | 4 | 0.039 | 0.0005 | 0.002 | 14 | 0.7 | 0.331 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0932 | 0.0019 | 74 | 70 | 4 | 0.04 | 0.0005 | 0.002 | 14 | 0.701 | 0.331 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0946 | 0.0019 | 74 | 70 | 4 | 0.037 | 0.0005 | 0.002 | 14 | 0.701 | 0.332 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.102 | 0.0019 | 84 | 80 | 4 | 0.042 | 0.0005 | 0.002 | 22 | 0.725 | 0.351 |
| `de79529` | 2026-12-20 | 3/3 | 0.102 | 0.0019 | 84 | 80 | 4 | 0.042 | 0.0005 | 0.002 | 22 | 0.725 | 0.351 |

### `test_ac7_001_vista_mensual_por_defecto`

| Campo | Valor |
| --- | --- |
| Salud | 79/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | dc057b4 (2026-10-04 18:47:15) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC7-001] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC7: Calendario de lunes a viernes con vista mensual |
| Descripción del criterio | El sistema debe permitir al usuario visualizar un calendario de lunes a viernes, con los bloques disponibles según el área académica seleccionada. La exclusividad de bloques por área se prueba en US-05 AC6. La vista por defecto debe ser mensual; el cliente la pidió explícitamente como herramienta visual principal. |
| Descripción del caso de prueba | Vista mensual por defecto al iniciar la solicitud (confirmar que el primer paso abre un calendario mensual completo, ubicado en el mes de la primera fecha que se puede pedir) |
| Nota | Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De los avisos de US-10 (`2865189`), de los avisos de US-03 (`da01bef`) y de los bloques por área de US-05 (`7770bef`) vienen `consultas_db` +4, `consultas_lectura` +4, `memoria_peak_mb` +178 KB, `memoria_final_mb` +102 KB, que no son de US-02. Las etiquetas `consultas_db:sum_60`, `consultas_lectura:sum_60`, `memoria_peak_mb:sum_80`, `memoria_final_mb:sum_70` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.<br><br>Costo explicado: `consultas_lectura` +1 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0408 | 0.0253 | 0.0334 | 0.0317 | 0.0334 | Mediana | 0.0409 | 100 |
| Verificación | 0.0003 | 0.0003 | 0.0003 | 0.0003 | 0.0003 | Mediana | 0.0003 | 100 |
| Consultas DB | 20 | 11 | 16 | 14.8 | 16 | Mediana | 20 | 50 |
| Lectura | 19 | 10 | 15 | 13.8 | 15 | Mediana | 19 | 47 |
| Escritura | 1 | 1 | 1 | 1 | 1 | Mediana | 1 | 100 |
| T. DB total | 0.014 | 0.007 | 0.01 | 0.00977 | 0.01 | Mediana | 0.014 | 100 |
| T. DB prom. | 0.0007 | 0.0006 | 0.0006 | 0.00064 | 0.0006 | Mediana | 0.0008 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 3 | 1 | 2 | 1.74 | ≤2 | Absoluta | 3 | 88 |
| Mem. peak | 0.712 | 0.541 | 0.598 | 0.593 | 0.598 | Mediana | 0.712 | 29 |
| Mem. final | 0.46 | 0.356 | 0.413 | 0.402 | 0.413 | Mediana | 0.46 | 62 |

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
| `dc057b4` | 2026-10-04 | 5/5 | 0.0264 | 0.0003 | 14 | 13 | 1 | 0.009 | 0.0006 | 0.001 | 2 | 0.551 | 0.37 |
| `23d383d` | 2026-10-04 | 5/5 | 0.0261 | 0.0003 | 14 | 13 | 1 | 0.01 | 0.0007 | 0.001 | 2 | 0.551 | 0.37 |
| `b7b9a84` | 2026-10-04 | 5/5 | 0.0259 | 0.0003 | 14 | 13 | 1 | 0.008 | 0.0006 | 0.001 | 2 | 0.55 | 0.369 |
| `78208b6` | 2026-10-05 | 5/5 | 0.0259 | 0.0003 | 11 | 10 | 1 | 0.007 | 0.0006 | 0.001 | 1 | 0.541 | 0.356 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0256 | 0.0003 | 11 | 10 | 1 | 0.007 | 0.0006 | 0.001 | 1 | 0.541 | 0.356 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0257 | 0.0003 | 11 | 10 | 1 | 0.008 | 0.0007 | 0.001 | 1 | 0.541 | 0.357 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0253 | 0.0003 | 11 | 10 | 1 | 0.007 | 0.0006 | 0.001 | 1 | 0.541 | 0.356 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0253 | 0.0003 | 11 | 10 | 1 | 0.007 | 0.0006 | 0.001 | 1 | 0.542 | 0.357 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0253 | 0.0003 | 11 | 10 | 1 | 0.007 | 0.0006 | 0.001 | 1 | 0.541 | 0.356 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0256 | 0.0003 | 11 | 10 | 1 | 0.008 | 0.0007 | 0.001 | 1 | 0.545 | 0.362 |
| `528b490` | 2026-10-06 | 3/3 | 0.0256 | 0.0003 | 11 | 10 | 1 | 0.008 | 0.0007 | 0.001 | 1 | 0.543 | 0.36 |
| `45106e9` | 2026-10-09 | 3/3 | 0.0256 | 0.0003 | 11 | 10 | 1 | 0.007 | 0.0006 | 0.001 | 1 | 0.543 | 0.361 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0256 | 0.0003 | 11 | 10 | 1 | 0.007 | 0.0006 | 0.001 | 1 | 0.543 | 0.361 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0256 | 0.0003 | 11 | 10 | 1 | 0.007 | 0.0006 | 0.001 | 1 | 0.544 | 0.361 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0256 | 0.0003 | 11 | 10 | 1 | 0.007 | 0.0006 | 0.001 | 1 | 0.543 | 0.361 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0256 | 0.0003 | 11 | 10 | 1 | 0.007 | 0.0006 | 0.001 | 1 | 0.544 | 0.361 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0262 | 0.0003 | 11 | 10 | 1 | 0.007 | 0.0006 | 0.001 | 1 | 0.543 | 0.361 |
| `2865189` | 2026-10-20 | 5/5 | 0.0289 | 0.0003 | 13 | 12 | 1 | 0.009 | 0.0007 | 0.001 | 2 | 0.561 | 0.377 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0288 | 0.0003 | 13 | 12 | 1 | 0.008 | 0.0006 | 0.001 | 2 | 0.562 | 0.378 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0299 | 0.0003 | 14 | 13 | 1 | 0.01 | 0.0007 | 0.001 | 2 | 0.567 | 0.383 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0323 | 0.0003 | 15 | 14 | 1 | 0.01 | 0.0007 | 0.001 | 2 | 0.594 | 0.409 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0334 | 0.0003 | 16 | 15 | 1 | 0.01 | 0.0006 | 0.001 | 2 | 0.597 | 0.412 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0334 | 0.0003 | 16 | 15 | 1 | 0.01 | 0.0006 | 0.001 | 2 | 0.598 | 0.413 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0334 | 0.0003 | 16 | 15 | 1 | 0.01 | 0.0006 | 0.001 | 2 | 0.598 | 0.413 |
| `b706282` | 2026-11-02 | 5/5 | 0.0337 | 0.0003 | 16 | 15 | 1 | 0.011 | 0.0007 | 0.001 | 2 | 0.598 | 0.413 |
| `e61af05` | 2026-11-03 | 5/5 | 0.034 | 0.0003 | 16 | 15 | 1 | 0.011 | 0.0007 | 0.001 | 2 | 0.602 | 0.422 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0339 | 0.0003 | 16 | 15 | 1 | 0.01 | 0.0006 | 0.001 | 2 | 0.603 | 0.422 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0339 | 0.0003 | 16 | 15 | 1 | 0.01 | 0.0006 | 0.001 | 2 | 0.602 | 0.422 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0341 | 0.0003 | 16 | 15 | 1 | 0.01 | 0.0006 | 0.001 | 2 | 0.603 | 0.423 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0351 | 0.0003 | 17 | 16 | 1 | 0.011 | 0.0006 | 0.001 | 2 | 0.607 | 0.426 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0353 | 0.0003 | 17 | 16 | 1 | 0.012 | 0.0007 | 0.001 | 2 | 0.606 | 0.427 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0352 | 0.0003 | 17 | 16 | 1 | 0.011 | 0.0006 | 0.001 | 2 | 0.606 | 0.429 |
| `725d165` | 2026-11-10 | 3/3 | 0.0352 | 0.0003 | 17 | 16 | 1 | 0.01 | 0.0006 | 0.001 | 2 | 0.608 | 0.431 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0358 | 0.0003 | 17 | 16 | 1 | 0.011 | 0.0006 | 0.001 | 2 | 0.607 | 0.43 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.036 | 0.0003 | 17 | 16 | 1 | 0.013 | 0.0008 | 0.001 | 2 | 0.607 | 0.429 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0357 | 0.0003 | 17 | 16 | 1 | 0.013 | 0.0008 | 0.001 | 2 | 0.608 | 0.43 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0359 | 0.0003 | 17 | 16 | 1 | 0.01 | 0.0006 | 0.001 | 2 | 0.606 | 0.429 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.036 | 0.0003 | 17 | 16 | 1 | 0.011 | 0.0006 | 0.001 | 2 | 0.608 | 0.43 |
| `287be7d` | 2026-12-10 | 3/3 | 0.036 | 0.0003 | 17 | 16 | 1 | 0.011 | 0.0006 | 0.001 | 2 | 0.606 | 0.429 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0352 | 0.0003 | 17 | 16 | 1 | 0.011 | 0.0006 | 0.001 | 2 | 0.607 | 0.429 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0352 | 0.0003 | 17 | 16 | 1 | 0.011 | 0.0006 | 0.001 | 2 | 0.606 | 0.428 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0389 | 0.0003 | 18 | 17 | 1 | 0.012 | 0.0007 | 0.001 | 2 | 0.704 | 0.454 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0389 | 0.0003 | 18 | 17 | 1 | 0.012 | 0.0007 | 0.001 | 2 | 0.705 | 0.454 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0374 | 0.0003 | 18 | 17 | 1 | 0.011 | 0.0006 | 0.001 | 2 | 0.704 | 0.454 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.04 | 0.0003 | 19 | 18 | 1 | 0.014 | 0.0007 | 0.001 | 2 | 0.71 | 0.459 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0409 | 0.0003 | 20 | 19 | 1 | 0.014 | 0.0007 | 0.001 | 3 | 0.712 | 0.46 |
| `de79529` | 2026-12-20 | 3/3 | 0.0408 | 0.0003 | 20 | 19 | 1 | 0.014 | 0.0007 | 0.001 | 3 | 0.712 | 0.46 |

### `test_ac7_002_calendario_restringido_a_dias_habiles`

| Campo | Valor |
| --- | --- |
| Salud | 0/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | - |
| Repeticiones PASSED (última ejecución) | 0/2 |
| Caso de prueba | [AC7-002] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC7: Calendario de lunes a viernes con vista mensual |
| Descripción del criterio | El sistema debe permitir al usuario visualizar un calendario de lunes a viernes, con los bloques disponibles según el área académica seleccionada. La exclusividad de bloques por área se prueba en US-05 AC6. La vista por defecto debe ser mensual; el cliente la pidió explícitamente como herramienta visual principal. |
| Descripción del caso de prueba | Calendario restringido a días hábiles (garantizar que el calendario presenta solo los días de lunes a viernes y que sábados y domingos nunca pueden elegirse) |
| Nota | Los encabezados se comprueban al final para que, si fallan, el resultado muestre antes si el fin de semana se puede elegir. El caso usa el mes de la primera fecha pedible y el siguiente, sea cual sea el día en que corre. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0694 | - | - | - | - | - | - | 0 |
| Verificación | 0.0043 | - | - | - | - | - | - | 0 |
| Consultas DB | 39 | - | - | - | - | - | - | 0 |
| Lectura | 38 | - | - | - | - | - | - | 0 |
| Escritura | 1 | - | - | - | - | - | - | 0 |
| T. DB total | 0.028 | - | - | - | - | - | - | 0 |
| T. DB prom. | 0.0007 | - | - | - | - | - | - | 0 |
| Consulta lenta | 0.001 | - | - | - | - | - | - | 0 |
| Duplicadas (abs.) | 6 | - | - | - | ≤2 | Absoluta | 6 | 50 |
| Mem. peak | 0.87 | - | - | - | - | - | - | 0 |
| Mem. final | 0.538 | - | - | - | - | - | - | 0 |

```text
AssertionError: El calendario muestra las columnas ['Lun', 'Mar', 'Mié', 'Jue', 'Vie', 'Sáb', 'Dom']
```

#### Observaciones QA

| Prioridad | Comentario |
| --- | --- |
| Baja | Defecto real en `main` (`d9c19fc`): el calendario dibuja 7 columnas, con los encabezados `Sáb` y `Dom`, aunque AC7 pide un calendario de lunes a viernes. Ninguna celda de fin de semana es seleccionable y el modelo rechaza un bloque de sábado.<br>Causa: `AgendaCalendar` hereda de `calendar.HTMLCalendar` y dibuja la semana completa (`['Lun', 'Mar', 'Mié', 'Jue', 'Vie', 'Sáb', 'Dom']`).<br>Corrección: dibujar solo las columnas de lunes a viernes en `AgendaCalendar` (encabezados y celdas).<br>Impacto: solo de presentación; el fin de semana ya no se puede elegir. Si el equipo decide que lunes a viernes es un requisito visual del cliente (ADR-02-06), sube a Media. |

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
| `dc057b4` | 2026-10-04 | 0/5 | 0.0422 | 0.0039 | 27 | 26 | 1 | 0.01 | 0.0004 | 0.001 | 4 | 0.611 | 0.449 |
| `23d383d` | 2026-10-04 | 0/5 | 0.0422 | 0.0039 | 27 | 26 | 1 | 0.011 | 0.0004 | 0.001 | 4 | 0.61 | 0.448 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0.0436 | 0.0039 | 27 | 26 | 1 | 0.011 | 0.0004 | 0.001 | 4 | 0.612 | 0.45 |
| `78208b6` | 2026-10-05 | 0/5 | 0.0424 | 0.0038 | 21 | 20 | 1 | 0.014 | 0.0007 | 0.001 | 2 | 0.587 | 0.429 |
| `124ae67` | 2026-10-05 | 0/5 | 0.0426 | 0.0041 | 21 | 20 | 1 | 0.013 | 0.0006 | 0.001 | 2 | 0.586 | 0.429 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.0417 | 0.0038 | 21 | 20 | 1 | 0.012 | 0.0006 | 0.001 | 2 | 0.587 | 0.43 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.0417 | 0.0038 | 21 | 20 | 1 | 0.011 | 0.0005 | 0.001 | 2 | 0.587 | 0.429 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0424 | 0.0038 | 21 | 20 | 1 | 0.016 | 0.0008 | 0.001 | 2 | 0.587 | 0.429 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0417 | 0.0038 | 21 | 20 | 1 | 0.016 | 0.0008 | 0.001 | 2 | 0.586 | 0.429 |
| `09db5d1` | 2026-10-06 | 0/5 | 0.042 | 0.0037 | 21 | 20 | 1 | 0.012 | 0.0006 | 0.001 | 2 | 0.596 | 0.434 |
| `528b490` | 2026-10-06 | 0/2 | 0.0446 | 0.0042 | 21 | 20 | 1 | 0.014 | 0.0007 | 0.001 | 2 | 0.595 | 0.434 |
| `45106e9` | 2026-10-09 | 0/5 | 0.0423 | 0.0037 | 21 | 20 | 1 | 0.013 | 0.0006 | 0.001 | 2 | 0.595 | 0.434 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0433 | 0.0042 | 21 | 20 | 1 | 0.017 | 0.0008 | 0.001 | 2 | 0.595 | 0.434 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0.0425 | 0.0038 | 21 | 20 | 1 | 0.014 | 0.0007 | 0.001 | 2 | 0.595 | 0.434 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.0428 | 0.0041 | 21 | 20 | 1 | 0.014 | 0.0007 | 0.001 | 2 | 0.595 | 0.434 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.0434 | 0.0039 | 21 | 20 | 1 | 0.019 | 0.0009 | 0.001 | 2 | 0.595 | 0.434 |
| `94b675a` | 2026-10-09 | 0/5 | 0.0419 | 0.0038 | 21 | 20 | 1 | 0.012 | 0.0006 | 0.001 | 2 | 0.597 | 0.435 |
| `2865189` | 2026-10-20 | 0/5 | 0.0476 | 0.0037 | 25 | 24 | 1 | 0.016 | 0.0006 | 0.001 | 4 | 0.619 | 0.452 |
| `0036d3b` | 2026-10-30 | 0/5 | 0.0482 | 0.0037 | 25 | 24 | 1 | 0.013 | 0.0005 | 0.001 | 4 | 0.617 | 0.45 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0497 | 0.0039 | 27 | 26 | 1 | 0.017 | 0.0006 | 0.001 | 4 | 0.624 | 0.456 |
| `da01bef` | 2026-11-02 | 0/5 | 0.0549 | 0.0038 | 29 | 28 | 1 | 0.019 | 0.0007 | 0.001 | 4 | 0.654 | 0.481 |
| `29a9106` | 2026-11-02 | 0/5 | 0.0558 | 0.0041 | 31 | 30 | 1 | 0.019 | 0.0006 | 0.001 | 4 | 0.657 | 0.483 |
| `48375c8` | 2026-11-02 | 0/5 | 0.0564 | 0.004 | 31 | 30 | 1 | 0.017 | 0.0005 | 0.001 | 4 | 0.658 | 0.485 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0561 | 0.0041 | 31 | 30 | 1 | 0.018 | 0.0006 | 0.001 | 4 | 0.658 | 0.485 |
| `b706282` | 2026-11-02 | 0/5 | 0.0565 | 0.0041 | 31 | 30 | 1 | 0.018 | 0.0006 | 0.001 | 4 | 0.658 | 0.485 |
| `e61af05` | 2026-11-03 | 0/5 | 0.0568 | 0.0042 | 31 | 30 | 1 | 0.017 | 0.0005 | 0.001 | 4 | 0.677 | 0.494 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0.0572 | 0.0043 | 31 | 30 | 1 | 0.019 | 0.0006 | 0.001 | 4 | 0.677 | 0.494 |
| `be6edc7` | 2026-11-09 | 0/5 | 0.0577 | 0.0041 | 31 | 30 | 1 | 0.019 | 0.0006 | 0.001 | 4 | 0.679 | 0.495 |
| `561bba1` | 2026-11-09 | 0/5 | 0.0575 | 0.0043 | 31 | 30 | 1 | 0.019 | 0.0006 | 0.001 | 4 | 0.679 | 0.496 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0.0599 | 0.004 | 33 | 32 | 1 | 0.018 | 0.0005 | 0.001 | 4 | 0.685 | 0.499 |
| `72ac1e6` | 2026-11-10 | 0/5 | 0.0599 | 0.0041 | 33 | 32 | 1 | 0.018 | 0.0005 | 0.001 | 4 | 0.685 | 0.499 |
| `0190b2b` | 2026-11-10 | 0/5 | 0.0597 | 0.0042 | 33 | 32 | 1 | 0.018 | 0.0005 | 0.001 | 4 | 0.691 | 0.505 |
| `725d165` | 2026-11-10 | 0/2 | 0.0605 | 0.0044 | 33 | 32 | 1 | 0.023 | 0.0007 | 0.001 | 4 | 0.69 | 0.504 |
| `9d2b77c` | 2026-11-10 | 0/5 | 0.0592 | 0.004 | 33 | 32 | 1 | 0.019 | 0.0006 | 0.001 | 4 | 0.69 | 0.504 |
| `fe9d8f1` | 2026-11-23 | 0/5 | 0.06 | 0.0041 | 33 | 32 | 1 | 0.02 | 0.0006 | 0.001 | 4 | 0.691 | 0.505 |
| `50acfac` | 2026-11-23 | 0/2 | 0.0599 | 0.0044 | 33 | 32 | 1 | 0.021 | 0.0006 | 0.001 | 4 | 0.692 | 0.506 |
| `63c714a` | 2026-12-10 | 0/5 | 0.0599 | 0.0042 | 33 | 32 | 1 | 0.017 | 0.0005 | 0.001 | 4 | 0.691 | 0.504 |
| `e6f50ac` | 2026-12-10 | 0/5 | 0.0593 | 0.004 | 33 | 32 | 1 | 0.019 | 0.0006 | 0.001 | 4 | 0.69 | 0.504 |
| `287be7d` | 2026-12-10 | 0/5 | 0.0592 | 0.0045 | 33 | 32 | 1 | 0.018 | 0.0005 | 0.001 | 4 | 0.691 | 0.505 |
| `69c938b` | 2026-12-15 | 0/5 | 0.0581 | 0.0041 | 33 | 32 | 1 | 0.019 | 0.0006 | 0.001 | 4 | 0.69 | 0.503 |
| `eed76db` | 2026-12-15 | 0/2 | 0.061 | 0.0044 | 33 | 32 | 1 | 0.023 | 0.0007 | 0.001 | 4 | 0.69 | 0.504 |
| `7770bef` | 2026-12-15 | 0/5 | 0.0652 | 0.0041 | 35 | 34 | 1 | 0.025 | 0.0007 | 0.001 | 4 | 0.861 | 0.53 |
| `d9c19fc` | 2026-12-15 | 0/5 | 0.0647 | 0.0043 | 35 | 34 | 1 | 0.021 | 0.0006 | 0.001 | 4 | 0.861 | 0.53 |
| `0ee34aa` | 2026-12-20 | 0/5 | 0.0652 | 0.0042 | 35 | 34 | 1 | 0.022 | 0.0006 | 0.001 | 4 | 0.861 | 0.53 |
| `5f55e1f` | 2026-12-20 | 0/5 | 0.0671 | 0.004 | 37 | 36 | 1 | 0.023 | 0.0006 | 0.001 | 4 | 0.865 | 0.533 |
| `758fc2d` | 2026-12-20 | 0/5 | 0.0684 | 0.004 | 39 | 38 | 1 | 0.024 | 0.0006 | 0.001 | 6 | 0.87 | 0.537 |
| `de79529` | 2026-12-20 | 0/2 | 0.0694 | 0.0043 | 39 | 38 | 1 | 0.028 | 0.0007 | 0.001 | 6 | 0.87 | 0.538 |

### `test_ac7_004_navegacion_entre_meses_dentro_de_limites`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 5f55e1f (2026-12-20 02:52:41) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC7-004] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC7: Calendario de lunes a viernes con vista mensual |
| Descripción del criterio | El sistema debe permitir al usuario visualizar un calendario de lunes a viernes, con los bloques disponibles según el área académica seleccionada. La exclusividad de bloques por área se prueba en US-05 AC6. La vista por defecto debe ser mensual; el cliente la pidió explícitamente como herramienta visual principal. |
| Descripción del caso de prueba | Navegación entre meses dentro de los límites permitidos (asegurar que se puede avanzar y retroceder de mes manteniendo la vista mensual, sin salir del período pedible ni fallar ante parámetros inválidos) |
| Nota | Los meses se calculan desde los límites de reserva del día en que corre, así que el caso no depende de la fecha. Si varios parámetros inválidos fallan, el mensaje los nombra a todos. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.242 | 0.235 | 0.242 | 0.24 | 0.242 | Mediana | 0.242 | 100 |
| Verificación | 0.025 | 0.0249 | 0.025 | 0.025 | 0.025 | Mediana | 0.025 | 100 |
| Consultas DB | 172 | 163 | 172 | 169 | 172 | Mediana | 172 | 100 |
| Lectura | 171 | 162 | 171 | 168 | 171 | Mediana | 171 | 100 |
| Escritura | 1 | 1 | 1 | 1 | 1 | Mediana | 1 | 100 |
| T. DB total | 0.097 | 0.095 | 0.097 | 0.0963 | 0.097 | Mediana | 0.097 | 100 |
| T. DB prom. | 0.0006 | 0.0006 | 0.0006 | 0.0006 | 0.0006 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 27 | 18 | 27 | 24 | ≤2 | Absoluta | 27 | 0 |
| Mem. peak | 2.02 | 2.01 | 2.02 | 2.01 | 2.02 | Mediana | 2.02 | 100 |
| Mem. final | 1.17 | 1.16 | 1.17 | 1.17 | 1.17 | Mediana | 1.17 | 100 |

#### Observaciones QA

| Prioridad | Comentario |
| --- | --- |
| Media | Defecto real en `main` (`d9c19fc`): `month=13` y `month=0` responden `500` en el asistente, y en el calendario público, sin sesión, `month=13`, `month=0` y `year=99999` también. Un mes o un año no numérico (`abc`) sí responde `200`.<br>Causa: `construir_calendario_contexto` (`solicitudes/calendar.py`, línea 104) llama a `calendar.monthrange(year, month)` sin validar el rango, y `month=13` lanza `IllegalMonthError`.<br>Corrección: validar el mes (1 a 12) y el año antes de construir el calendario, y tratar los valores fuera de rango como los no numéricos.<br>Impacto: es una entrada manipulada en la URL y no expone datos, pero el calendario público deja el error a la vista de cualquiera. |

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
| `dc057b4` | 2026-10-04 | 0/5 | 0.127 | 0.0103 | 108 | 107 | 1 | 0.046 | 0.0004 | 0.001 | 16 | 1.26 | 1.09 |
| `23d383d` | 2026-10-04 | 0/5 | 0.127 | 0.0102 | 108 | 107 | 1 | 0.049 | 0.0005 | 0.001 | 16 | 1.26 | 1.09 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0.124 | 0.0102 | 108 | 107 | 1 | 0.039 | 0.0004 | 0.001 | 16 | 1.26 | 1.09 |
| `78208b6` | 2026-10-05 | 0/5 | 0.119 | 0.0098 | 81 | 80 | 1 | 0.036 | 0.0004 | 0.001 | 7 | 1.21 | 1.04 |
| `124ae67` | 2026-10-05 | 0/5 | 0.118 | 0.0099 | 81 | 80 | 1 | 0.033 | 0.0004 | 0.001 | 7 | 1.21 | 1.04 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.119 | 0.0099 | 81 | 80 | 1 | 0.037 | 0.0005 | 0.001 | 7 | 1.21 | 1.04 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.117 | 0.0098 | 81 | 80 | 1 | 0.033 | 0.0004 | 0.001 | 7 | 1.22 | 1.04 |
| `c199a04` | 2026-10-05 | 0/2 | 0.121 | 0.0099 | 81 | 80 | 1 | 0.042 | 0.0005 | 0.001 | 7 | 1.22 | 1.04 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.12 | 0.01 | 81 | 80 | 1 | 0.047 | 0.0006 | 0.001 | 7 | 1.21 | 1.04 |
| `09db5d1` | 2026-10-06 | 0/5 | 0.119 | 0.0101 | 81 | 80 | 1 | 0.04 | 0.0005 | 0.001 | 7 | 1.24 | 1.06 |
| `528b490` | 2026-10-06 | 0/2 | 0.121 | 0.0104 | 81 | 80 | 1 | 0.045 | 0.0006 | 0.001 | 7 | 1.24 | 1.06 |
| `45106e9` | 2026-10-09 | 0/5 | 0.12 | 0.01 | 81 | 80 | 1 | 0.038 | 0.0005 | 0.001 | 7 | 1.24 | 1.06 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.123 | 0.0103 | 81 | 80 | 1 | 0.022 | 0.0003 | 0.001 | 7 | 1.24 | 1.06 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0.12 | 0.0101 | 81 | 80 | 1 | 0.04 | 0.0005 | 0.001 | 7 | 1.24 | 1.06 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.118 | 0.01 | 81 | 80 | 1 | 0.039 | 0.0005 | 0.001 | 7 | 1.24 | 1.06 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.121 | 0.0103 | 81 | 80 | 1 | 0.041 | 0.0005 | 0.001 | 7 | 1.24 | 1.06 |
| `94b675a` | 2026-10-09 | 0/5 | 0.12 | 0.0102 | 81 | 80 | 1 | 0.037 | 0.0005 | 0.001 | 7 | 1.24 | 1.06 |
| `2865189` | 2026-10-20 | 0/5 | 0.138 | 0.01 | 97 | 96 | 1 | 0.043 | 0.0004 | 0.001 | 14 | 1.28 | 1.1 |
| `0036d3b` | 2026-10-30 | 0/5 | 0.139 | 0.01 | 97 | 96 | 1 | 0.047 | 0.0005 | 0.001 | 14 | 1.28 | 1.1 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.147 | 0.01 | 104 | 103 | 1 | 0.052 | 0.0005 | 0.001 | 14 | 1.29 | 1.11 |
| `da01bef` | 2026-11-02 | 0/5 | 0.16 | 0.01 | 111 | 110 | 1 | 0.06 | 0.0005 | 0.001 | 14 | 1.34 | 1.15 |
| `29a9106` | 2026-11-02 | 0/5 | 0.167 | 0.0101 | 118 | 117 | 1 | 0.055 | 0.0005 | 0.001 | 14 | 1.35 | 1.16 |
| `48375c8` | 2026-11-02 | 0/5 | 0.167 | 0.01 | 118 | 117 | 1 | 0.061 | 0.0005 | 0.001 | 14 | 1.35 | 1.16 |
| `b906a21` | 2026-11-02 | 0/2 | 0.169 | 0.0102 | 118 | 117 | 1 | 0.062 | 0.0005 | 0.001 | 14 | 1.35 | 1.16 |
| `b706282` | 2026-11-02 | 0/5 | 0.17 | 0.0101 | 118 | 117 | 1 | 0.066 | 0.0006 | 0.001 | 14 | 1.35 | 1.17 |
| `e61af05` | 2026-11-03 | 0/5 | 0.167 | 0.0105 | 118 | 117 | 1 | 0.06 | 0.0005 | 0.001 | 14 | 1.4 | 1.2 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0.169 | 0.0103 | 118 | 117 | 1 | 0.063 | 0.0005 | 0.001 | 14 | 1.4 | 1.2 |
| `be6edc7` | 2026-11-09 | 0/5 | 0.169 | 0.0103 | 118 | 117 | 1 | 0.062 | 0.0005 | 0.001 | 14 | 1.4 | 1.2 |
| `561bba1` | 2026-11-09 | 0/5 | 0.169 | 0.0104 | 118 | 117 | 1 | 0.061 | 0.0005 | 0.001 | 14 | 1.4 | 1.2 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0.178 | 0.0105 | 125 | 124 | 1 | 0.067 | 0.0005 | 0.001 | 14 | 1.42 | 1.22 |
| `72ac1e6` | 2026-11-10 | 0/5 | 0.177 | 0.0104 | 125 | 124 | 1 | 0.061 | 0.0005 | 0.001 | 14 | 1.42 | 1.22 |
| `0190b2b` | 2026-11-10 | 0/5 | 0.179 | 0.0107 | 125 | 124 | 1 | 0.068 | 0.0005 | 0.001 | 14 | 1.43 | 1.22 |
| `725d165` | 2026-11-10 | 0/2 | 0.178 | 0.0109 | 125 | 124 | 1 | 0.066 | 0.0005 | 0.001 | 14 | 1.43 | 1.23 |
| `9d2b77c` | 2026-11-10 | 0/5 | 0.177 | 0.0106 | 125 | 124 | 1 | 0.055 | 0.0004 | 0.001 | 14 | 1.42 | 1.22 |
| `fe9d8f1` | 2026-11-23 | 0/5 | 0.176 | 0.0106 | 125 | 124 | 1 | 0.06 | 0.0005 | 0.001 | 14 | 1.43 | 1.23 |
| `50acfac` | 2026-11-23 | 0/2 | 0.178 | 0.0107 | 125 | 124 | 1 | 0.072 | 0.0006 | 0.001 | 14 | 1.43 | 1.22 |
| `63c714a` | 2026-12-10 | 0/5 | 0.177 | 0.0106 | 125 | 124 | 1 | 0.062 | 0.0005 | 0.001 | 14 | 1.43 | 1.22 |
| `e6f50ac` | 2026-12-10 | 0/5 | 0.178 | 0.0107 | 125 | 124 | 1 | 0.065 | 0.0005 | 0.001 | 14 | 1.43 | 1.23 |
| `287be7d` | 2026-12-10 | 0/5 | 0.175 | 0.0106 | 125 | 124 | 1 | 0.07 | 0.0006 | 0.001 | 14 | 1.43 | 1.23 |
| `69c938b` | 2026-12-15 | 0/5 | 0.176 | 0.0108 | 125 | 124 | 1 | 0.065 | 0.0005 | 0.001 | 14 | 1.43 | 1.22 |
| `eed76db` | 2026-12-15 | 0/2 | 0.179 | 0.0107 | 125 | 124 | 1 | 0.067 | 0.0005 | 0.001 | 14 | 1.43 | 1.23 |
| `7770bef` | 2026-12-15 | 0/5 | 0.195 | 0.0106 | 132 | 131 | 1 | 0.071 | 0.0005 | 0.001 | 14 | 1.96 | 1.25 |
| `d9c19fc` | 2026-12-15 | 0/5 | 0.194 | 0.0105 | 132 | 131 | 1 | 0.073 | 0.0006 | 0.001 | 14 | 1.96 | 1.25 |
| `0ee34aa` | 2026-12-20 | 0/5 | 0.195 | 0.0105 | 132 | 131 | 1 | 0.077 | 0.0006 | 0.001 | 14 | 1.96 | 1.25 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.235 | 0.0249 | 163 | 162 | 1 | 0.095 | 0.0006 | 0.001 | 18 | 2.01 | 1.16 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.242 | 0.025 | 172 | 171 | 1 | 0.097 | 0.0006 | 0.001 | 27 | 2.02 | 1.17 |
| `de79529` | 2026-12-20 | 3/3 | 0.242 | 0.025 | 172 | 171 | 1 | 0.097 | 0.0006 | 0.001 | 27 | 2.02 | 1.17 |

### `test_ac7_005_bloques_del_dia_y_su_estado`

| Campo | Valor |
| --- | --- |
| Salud | 80/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | d7a12ff (2026-11-09 11:22:56) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC7-005] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC7: Calendario de lunes a viernes con vista mensual |
| Descripción del criterio | El sistema debe permitir al usuario visualizar un calendario de lunes a viernes, con los bloques disponibles según el área académica seleccionada. La exclusividad de bloques por área se prueba en US-05 AC6. La vista por defecto debe ser mensual; el cliente la pidió explícitamente como herramienta visual principal. |
| Descripción del caso de prueba | Bloques del día seleccionado y su estado (comprobar que al elegir un día se listan sus bloques con su horario y estado, mostrando como no elegibles los ya pedidos por el usuario y omitiendo los reservados o bloqueados) |
| Nota | Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De los bloques por área de US-05 (`7770bef`) vienen `consultas_db` +1, `consultas_lectura` +1, `memoria_peak_mb` +82 KB, `memoria_final_mb` +13 KB, que no son de US-02. Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90`, `memoria_final_mb:sum_90` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0207 | 0.0173 | 0.0176 | 0.0185 | 0.0176 | Mediana | 0.0208 | 100 |
| Verificación | 0.0002 | 0.0002 | 0.0002 | 0.0002 | 0.0002 | Mediana | 0.0002 | 100 |
| Consultas DB | 9 | 7 | 7 | 7.44 | 7 | Mediana | 9 | 43 |
| Lectura | 9 | 7 | 7 | 7.44 | 7 | Mediana | 9 | 43 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.005 | 0.004 | 0.005 | 0.005 | 0.005 | Mediana | 0.007 | 100 |
| T. DB prom. | 0.0006 | 0.0006 | 0.00065 | 0.000689 | 0.00065 | Mediana | 0.0009 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 1 | 0 | 0 | 0.111 | ≤2 | Absoluta | 1 | 100 |
| Mem. peak | 0.429 | 0.347 | 0.349 | 0.374 | 0.349 | Mediana | 0.429 | 17 |
| Mem. final | 0.26 | 0.249 | 0.25 | 0.253 | 0.25 | Mediana | 0.26 | 97 |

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
| `78208b6` | 2026-10-05 | 0/5 | 0.0161 | 0.0004 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 0 | 0.353 | 0.239 |
| `124ae67` | 2026-10-05 | 0/5 | 0.0165 | 0.0004 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 0 | 0.355 | 0.239 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.0165 | 0.0004 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 0 | 0.354 | 0.238 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.0164 | 0.0004 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.001 | 0 | 0.353 | 0.238 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0167 | 0.0004 | 6 | 6 | 0 | 0.006 | 0.001 | 0.001 | 0 | 0.354 | 0.239 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0165 | 0.0004 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 0 | 0.355 | 0.239 |
| `09db5d1` | 2026-10-06 | 0/5 | 0.0163 | 0.0004 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 0 | 0.356 | 0.24 |
| `528b490` | 2026-10-06 | 0/2 | 0.0171 | 0.0005 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.001 | 0 | 0.355 | 0.239 |
| `45106e9` | 2026-10-09 | 0/5 | 0.0163 | 0.0004 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 0 | 0.356 | 0.24 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0166 | 0.0004 | 6 | 6 | 0 | 0.006 | 0.001 | 0.001 | 0 | 0.356 | 0.24 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0.017 | 0.0004 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 0 | 0.356 | 0.24 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.0165 | 0.0004 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.001 | 0 | 0.354 | 0.239 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.0165 | 0.0004 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 0 | 0.355 | 0.24 |
| `94b675a` | 2026-10-09 | 0/5 | 0.0165 | 0.0004 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.001 | 0 | 0.356 | 0.24 |
| `2865189` | 2026-10-20 | 0/5 | 0.0165 | 0.0004 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 0 | 0.355 | 0.24 |
| `0036d3b` | 2026-10-30 | 0/5 | 0.0165 | 0.0004 | 6 | 6 | 0 | 0.004 | 0.0007 | 0.001 | 0 | 0.355 | 0.24 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.017 | 0.0004 | 7 | 7 | 0 | 0.005 | 0.0007 | 0.001 | 0 | 0.346 | 0.23 |
| `da01bef` | 2026-11-02 | 0/5 | 0.017 | 0.0004 | 7 | 7 | 0 | 0.005 | 0.0007 | 0.001 | 0 | 0.348 | 0.231 |
| `29a9106` | 2026-11-02 | 0/5 | 0.0171 | 0.0004 | 7 | 7 | 0 | 0.005 | 0.0007 | 0.001 | 0 | 0.348 | 0.231 |
| `48375c8` | 2026-11-02 | 0/5 | 0.0171 | 0.0004 | 7 | 7 | 0 | 0.005 | 0.0007 | 0.001 | 0 | 0.348 | 0.23 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0173 | 0.0004 | 7 | 7 | 0 | 0.006 | 0.0009 | 0.001 | 0 | 0.347 | 0.23 |
| `b706282` | 2026-11-02 | 0/5 | 0.0169 | 0.0004 | 7 | 7 | 0 | 0.005 | 0.0007 | 0.001 | 0 | 0.348 | 0.231 |
| `e61af05` | 2026-11-03 | 0/5 | 0.0169 | 0.0004 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.348 | 0.231 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0.017 | 0.0004 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.348 | 0.231 |
| `be6edc7` | 2026-11-09 | 0/5 | 0.017 | 0.0004 | 7 | 7 | 0 | 0.005 | 0.0007 | 0.001 | 0 | 0.347 | 0.231 |
| `561bba1` | 2026-11-09 | 0/5 | 0.0171 | 0.0004 | 7 | 7 | 0 | 0.005 | 0.0007 | 0.001 | 0 | 0.347 | 0.23 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0177 | 0.0002 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.347 | 0.249 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0178 | 0.0002 | 7 | 7 | 0 | 0.005 | 0.0007 | 0.001 | 0 | 0.348 | 0.25 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0176 | 0.0002 | 7 | 7 | 0 | 0.005 | 0.0007 | 0.001 | 0 | 0.349 | 0.251 |
| `725d165` | 2026-11-10 | 3/3 | 0.0176 | 0.0002 | 7 | 7 | 0 | 0.005 | 0.0007 | 0.001 | 0 | 0.348 | 0.25 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0177 | 0.0002 | 7 | 7 | 0 | 0.006 | 0.0009 | 0.001 | 0 | 0.347 | 0.249 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0174 | 0.0002 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.349 | 0.25 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0174 | 0.0002 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.35 | 0.251 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0174 | 0.0002 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.347 | 0.249 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0174 | 0.0002 | 7 | 7 | 0 | 0.005 | 0.0007 | 0.001 | 0 | 0.348 | 0.25 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0174 | 0.0002 | 7 | 7 | 0 | 0.005 | 0.0007 | 0.001 | 0 | 0.349 | 0.25 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0173 | 0.0002 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.347 | 0.249 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0173 | 0.0002 | 7 | 7 | 0 | 0.004 | 0.0006 | 0.001 | 0 | 0.348 | 0.249 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0201 | 0.0002 | 8 | 8 | 0 | 0.006 | 0.0008 | 0.001 | 0 | 0.425 | 0.257 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0202 | 0.0002 | 8 | 8 | 0 | 0.007 | 0.0009 | 0.001 | 0 | 0.426 | 0.258 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0198 | 0.0002 | 8 | 8 | 0 | 0.005 | 0.0006 | 0.001 | 0 | 0.426 | 0.258 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0205 | 0.0002 | 8 | 8 | 0 | 0.007 | 0.0009 | 0.001 | 0 | 0.425 | 0.257 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0208 | 0.0002 | 9 | 9 | 0 | 0.005 | 0.0006 | 0.001 | 1 | 0.429 | 0.26 |
| `de79529` | 2026-12-20 | 3/3 | 0.0207 | 0.0002 | 9 | 9 | 0 | 0.005 | 0.0006 | 0.001 | 1 | 0.429 | 0.26 |

### `test_ac7_006_semantica_y_accesibilidad_del_calendario`

| Campo | Valor |
| --- | --- |
| Salud | 80/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | dc057b4 (2026-10-04 18:47:15) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC7-006] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC7: Calendario de lunes a viernes con vista mensual |
| Descripción del criterio | El sistema debe permitir al usuario visualizar un calendario de lunes a viernes, con los bloques disponibles según el área académica seleccionada. La exclusividad de bloques por área se prueba en US-05 AC6. La vista por defecto debe ser mensual; el cliente la pidió explícitamente como herramienta visual principal. |
| Descripción del caso de prueba | Semántica y accesibilidad del calendario (garantizar que el calendario es navegable y comprensible con teclado y lectores de pantalla, con encabezados de días y fechas identificables) |
| Nota | Comprueba la estructura que entrega el servidor; el uso con teclado y lector de pantalla queda fuera de pytest (ADR-G-13).<br><br>Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De los avisos de US-10 (`2865189`), de los avisos de US-03 (`da01bef`) y de los bloques por área de US-05 (`7770bef`) vienen `consultas_db` +4, `consultas_lectura` +4, `memoria_peak_mb` +179 KB, `memoria_final_mb` +99 KB, que no son de US-02. Las etiquetas `consultas_db:sum_60`, `consultas_lectura:sum_60`, `memoria_peak_mb:sum_80`, `memoria_final_mb:sum_70` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.<br><br>Costo explicado: `consultas_lectura` +1 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0417 | 0.0271 | 0.0349 | 0.0332 | 0.0349 | Mediana | 0.0417 | 100 |
| Verificación | 0.0018 | 0.0016 | 0.0017 | 0.00169 | 0.0017 | Mediana | 0.0018 | 100 |
| Consultas DB | 21 | 12 | 17 | 15.8 | 17 | Mediana | 21 | 53 |
| Lectura | 19 | 10 | 15 | 13.8 | 15 | Mediana | 19 | 47 |
| Escritura | 2 | 2 | 2 | 2 | 2 | Mediana | 2 | 100 |
| T. DB total | 0.015 | 0.006 | 0.01 | 0.0101 | 0.01 | Mediana | 0.015 | 100 |
| T. DB prom. | 0.0007 | 0.0004 | 0.0007 | 0.000651 | 0.0007 | Mediana | 0.0008 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 3 | 1 | 2 | 1.74 | ≤2 | Absoluta | 3 | 88 |
| Mem. peak | 0.736 | 0.565 | 0.622 | 0.617 | 0.622 | Mediana | 0.736 | 32 |
| Mem. final | 0.41 | 0.319 | 0.369 | 0.358 | 0.369 | Mediana | 0.41 | 64 |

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
| `dc057b4` | 2026-10-04 | 5/5 | 0.0276 | 0.0017 | 15 | 13 | 2 | 0.009 | 0.0006 | 0.001 | 2 | 0.575 | 0.331 |
| `23d383d` | 2026-10-04 | 5/5 | 0.0271 | 0.0017 | 15 | 13 | 2 | 0.006 | 0.0004 | 0.001 | 2 | 0.575 | 0.331 |
| `b7b9a84` | 2026-10-04 | 5/5 | 0.0274 | 0.0017 | 15 | 13 | 2 | 0.007 | 0.0005 | 0.001 | 2 | 0.575 | 0.331 |
| `78208b6` | 2026-10-05 | 5/5 | 0.0278 | 0.0016 | 12 | 10 | 2 | 0.009 | 0.0008 | 0.001 | 1 | 0.565 | 0.319 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0276 | 0.0017 | 12 | 10 | 2 | 0.008 | 0.0007 | 0.001 | 1 | 0.565 | 0.319 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0273 | 0.0016 | 12 | 10 | 2 | 0.008 | 0.0007 | 0.001 | 1 | 0.565 | 0.32 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0274 | 0.0016 | 12 | 10 | 2 | 0.009 | 0.0008 | 0.001 | 1 | 0.565 | 0.32 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0274 | 0.0016 | 12 | 10 | 2 | 0.009 | 0.0008 | 0.001 | 1 | 0.565 | 0.32 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0274 | 0.0016 | 12 | 10 | 2 | 0.008 | 0.0007 | 0.001 | 1 | 0.565 | 0.32 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0281 | 0.0017 | 12 | 10 | 2 | 0.009 | 0.0008 | 0.001 | 1 | 0.569 | 0.323 |
| `528b490` | 2026-10-06 | 3/3 | 0.0281 | 0.0017 | 12 | 10 | 2 | 0.009 | 0.0008 | 0.001 | 1 | 0.568 | 0.322 |
| `45106e9` | 2026-10-09 | 3/3 | 0.0281 | 0.0017 | 12 | 10 | 2 | 0.007 | 0.0006 | 0.001 | 1 | 0.569 | 0.323 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0281 | 0.0017 | 12 | 10 | 2 | 0.007 | 0.0006 | 0.001 | 1 | 0.568 | 0.322 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0281 | 0.0016 | 12 | 10 | 2 | 0.007 | 0.0006 | 0.001 | 1 | 0.568 | 0.322 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.028 | 0.0016 | 12 | 10 | 2 | 0.007 | 0.0006 | 0.001 | 1 | 0.568 | 0.322 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0278 | 0.0016 | 12 | 10 | 2 | 0.007 | 0.0006 | 0.001 | 1 | 0.568 | 0.323 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0281 | 0.0016 | 12 | 10 | 2 | 0.008 | 0.0007 | 0.001 | 1 | 0.568 | 0.322 |
| `2865189` | 2026-10-20 | 5/5 | 0.0308 | 0.0017 | 14 | 12 | 2 | 0.009 | 0.0006 | 0.001 | 2 | 0.587 | 0.337 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0307 | 0.0017 | 14 | 12 | 2 | 0.009 | 0.0006 | 0.001 | 2 | 0.587 | 0.337 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0322 | 0.0017 | 15 | 13 | 2 | 0.011 | 0.0007 | 0.001 | 2 | 0.591 | 0.341 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0343 | 0.0017 | 16 | 14 | 2 | 0.01 | 0.0006 | 0.001 | 2 | 0.62 | 0.366 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0349 | 0.0017 | 17 | 15 | 2 | 0.011 | 0.0006 | 0.001 | 2 | 0.622 | 0.369 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0349 | 0.0017 | 17 | 15 | 2 | 0.011 | 0.0006 | 0.001 | 2 | 0.622 | 0.369 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0349 | 0.0017 | 17 | 15 | 2 | 0.011 | 0.0006 | 0.001 | 2 | 0.622 | 0.369 |
| `b706282` | 2026-11-02 | 5/5 | 0.035 | 0.0017 | 17 | 15 | 2 | 0.012 | 0.0007 | 0.001 | 2 | 0.622 | 0.369 |
| `e61af05` | 2026-11-03 | 5/5 | 0.0353 | 0.0017 | 17 | 15 | 2 | 0.011 | 0.0006 | 0.001 | 2 | 0.629 | 0.375 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0344 | 0.0017 | 17 | 15 | 2 | 0.008 | 0.0005 | 0.001 | 2 | 0.627 | 0.374 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0355 | 0.0017 | 17 | 15 | 2 | 0.012 | 0.0007 | 0.001 | 2 | 0.627 | 0.374 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0352 | 0.0017 | 17 | 15 | 2 | 0.01 | 0.0006 | 0.001 | 2 | 0.628 | 0.375 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0364 | 0.0017 | 18 | 16 | 2 | 0.01 | 0.0006 | 0.001 | 2 | 0.631 | 0.377 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.037 | 0.0017 | 18 | 16 | 2 | 0.012 | 0.0007 | 0.001 | 2 | 0.631 | 0.377 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0367 | 0.0017 | 18 | 16 | 2 | 0.012 | 0.0007 | 0.001 | 2 | 0.632 | 0.379 |
| `725d165` | 2026-11-10 | 3/3 | 0.0367 | 0.0017 | 18 | 16 | 2 | 0.012 | 0.0007 | 0.001 | 2 | 0.632 | 0.38 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0363 | 0.0017 | 18 | 16 | 2 | 0.01 | 0.0006 | 0.001 | 2 | 0.632 | 0.38 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0363 | 0.0017 | 18 | 16 | 2 | 0.009 | 0.0005 | 0.001 | 2 | 0.632 | 0.381 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0363 | 0.0017 | 18 | 16 | 2 | 0.009 | 0.0005 | 0.001 | 2 | 0.633 | 0.381 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0362 | 0.0018 | 18 | 16 | 2 | 0.01 | 0.0006 | 0.001 | 2 | 0.63 | 0.379 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0367 | 0.0017 | 18 | 16 | 2 | 0.013 | 0.0007 | 0.001 | 2 | 0.631 | 0.379 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0367 | 0.0017 | 18 | 16 | 2 | 0.013 | 0.0007 | 0.001 | 2 | 0.631 | 0.379 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0362 | 0.0017 | 18 | 16 | 2 | 0.012 | 0.0007 | 0.001 | 2 | 0.632 | 0.38 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0362 | 0.0017 | 18 | 16 | 2 | 0.012 | 0.0007 | 0.001 | 2 | 0.631 | 0.379 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0394 | 0.0018 | 19 | 17 | 2 | 0.013 | 0.0007 | 0.001 | 2 | 0.73 | 0.405 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0396 | 0.0017 | 19 | 17 | 2 | 0.013 | 0.0007 | 0.001 | 2 | 0.729 | 0.404 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0396 | 0.0018 | 19 | 17 | 2 | 0.014 | 0.0007 | 0.001 | 2 | 0.729 | 0.404 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0407 | 0.0017 | 20 | 18 | 2 | 0.013 | 0.0007 | 0.001 | 2 | 0.733 | 0.407 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0417 | 0.0018 | 21 | 19 | 2 | 0.015 | 0.0007 | 0.001 | 3 | 0.736 | 0.41 |
| `de79529` | 2026-12-20 | 3/3 | 0.0417 | 0.0018 | 21 | 19 | 2 | 0.015 | 0.0007 | 0.001 | 3 | 0.736 | 0.41 |

### `test_ac8_001_mismo_horario_en_rango_valido`

| Campo | Valor |
| --- | --- |
| Salud | 0/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | - |
| Repeticiones PASSED (última ejecución) | 0/2 |
| Caso de prueba | [AC8-001] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC8: Solicitud de un mismo horario en un rango de tiempo |
| Descripción del criterio | Poder solicitar un mismo horario en un determinado rango de tiempo. Se registra una solicitud por cada fecha, solo de fechas hábiles y dentro del período pedible, con el mismo área, motivo, requerimientos y personas en todas. Si en alguna fecha el horario no está disponible, el sistema muestra qué fechas están libres y cuáles no, con el motivo, y registra las libres solo si el solicitante lo confirma. Un fallo en una fecha no deja solicitudes a medias. |
| Descripción del caso de prueba | Solicitud de un mismo horario en un rango válido (confirmar el flujo principal en que un mismo horario se solicita para todas las fechas correspondientes dentro del rango indicado) |
| Nota | Pendiente de implementación: el asistente no permite solicitar un mismo horario en un rango de fechas. El rango no cruza fines de semana ni cambios de mes: eso lo prueba AC8-006. |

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
| Mem. final | 0.00115 | - | - | - | - | - | - | 0 |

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
| `dc057b4` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `23d383d` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `78208b6` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `124ae67` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `73fdaab` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `c199a04` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `9e699cd` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `09db5d1` | 2026-10-06 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `528b490` | 2026-10-06 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `45106e9` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `5980ffd` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `94b675a` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `2865189` | 2026-10-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `da01bef` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `29a9106` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `48375c8` | 2026-11-02 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `b906a21` | 2026-11-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `b706282` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `e61af05` | 2026-11-03 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `be6edc7` | 2026-11-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `561bba1` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `72ac1e6` | 2026-11-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `0190b2b` | 2026-11-10 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `725d165` | 2026-11-10 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `9d2b77c` | 2026-11-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `fe9d8f1` | 2026-11-23 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `50acfac` | 2026-11-23 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `63c714a` | 2026-12-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `e6f50ac` | 2026-12-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `287be7d` | 2026-12-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `69c938b` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `eed76db` | 2026-12-15 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `7770bef` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `d9c19fc` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `0ee34aa` | 2026-12-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `5f55e1f` | 2026-12-20 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `758fc2d` | 2026-12-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `de79529` | 2026-12-20 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |

### `test_ac8_002_rango_invertido`

| Campo | Valor |
| --- | --- |
| Salud | 0/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | - |
| Repeticiones PASSED (última ejecución) | 0/2 |
| Caso de prueba | [AC8-002] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC8: Solicitud de un mismo horario en un rango de tiempo |
| Descripción del criterio | Poder solicitar un mismo horario en un determinado rango de tiempo. Se registra una solicitud por cada fecha, solo de fechas hábiles y dentro del período pedible, con el mismo área, motivo, requerimientos y personas en todas. Si en alguna fecha el horario no está disponible, el sistema muestra qué fechas están libres y cuáles no, con el motivo, y registra las libres solo si el solicitante lo confirma. Un fallo en una fecha no deja solicitudes a medias. |
| Descripción del caso de prueba | Rango con fecha de término anterior a la de inicio (asegurar que el sistema rechaza un rango invertido sin registrar ninguna solicitud) |
| Nota | Pendiente de implementación: el asistente no permite solicitar un mismo horario en un rango de fechas. |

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
| Mem. final | 0.00115 | - | - | - | - | - | - | 0 |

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
| `dc057b4` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `23d383d` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `78208b6` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `124ae67` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `73fdaab` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `c199a04` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `9e699cd` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `09db5d1` | 2026-10-06 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `528b490` | 2026-10-06 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `45106e9` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `27d62e3` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `5980ffd` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `94b675a` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `2865189` | 2026-10-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `da01bef` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `29a9106` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `48375c8` | 2026-11-02 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `b906a21` | 2026-11-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `b706282` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `e61af05` | 2026-11-03 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `be6edc7` | 2026-11-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `561bba1` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `72ac1e6` | 2026-11-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `0190b2b` | 2026-11-10 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `725d165` | 2026-11-10 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `9d2b77c` | 2026-11-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `fe9d8f1` | 2026-11-23 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `50acfac` | 2026-11-23 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `63c714a` | 2026-12-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `e6f50ac` | 2026-12-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `287be7d` | 2026-12-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `69c938b` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `eed76db` | 2026-12-15 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `7770bef` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `d9c19fc` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `0ee34aa` | 2026-12-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `5f55e1f` | 2026-12-20 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `758fc2d` | 2026-12-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `de79529` | 2026-12-20 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |

### `test_ac8_003_rango_fuera_del_periodo`

| Campo | Valor |
| --- | --- |
| Salud | 0/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | - |
| Repeticiones PASSED (última ejecución) | 0/2 |
| Caso de prueba | [AC8-003] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC8: Solicitud de un mismo horario en un rango de tiempo |
| Descripción del criterio | Poder solicitar un mismo horario en un determinado rango de tiempo. Se registra una solicitud por cada fecha, solo de fechas hábiles y dentro del período pedible, con el mismo área, motivo, requerimientos y personas en todas. Si en alguna fecha el horario no está disponible, el sistema muestra qué fechas están libres y cuáles no, con el motivo, y registra las libres solo si el solicitante lo confirma. Un fallo en una fecha no deja solicitudes a medias. |
| Descripción del caso de prueba | Rango fuera del período permitido (verificar que se rechazan rangos que comienzan antes de la primera fecha pedible o terminan después del máximo de anticipación) |
| Nota | Pendiente de implementación: el asistente no permite solicitar un mismo horario en un rango de fechas. Al implementarlo, los bordes se toman de los límites de reserva del día en que corre (como AC7-004), no de fechas fijas. |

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
| Mem. final | 0.00115 | - | - | - | - | - | - | 0 |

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
| `dc057b4` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `23d383d` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `78208b6` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `124ae67` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `73fdaab` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `c199a04` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `09db5d1` | 2026-10-06 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `528b490` | 2026-10-06 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `45106e9` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `5980ffd` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `94b675a` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `2865189` | 2026-10-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `da01bef` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `29a9106` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `48375c8` | 2026-11-02 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `b906a21` | 2026-11-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `b706282` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `e61af05` | 2026-11-03 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `be6edc7` | 2026-11-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `561bba1` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `72ac1e6` | 2026-11-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `0190b2b` | 2026-11-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `725d165` | 2026-11-10 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `9d2b77c` | 2026-11-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `fe9d8f1` | 2026-11-23 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `50acfac` | 2026-11-23 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `63c714a` | 2026-12-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `e6f50ac` | 2026-12-10 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `287be7d` | 2026-12-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `69c938b` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `eed76db` | 2026-12-15 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `7770bef` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `d9c19fc` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `0ee34aa` | 2026-12-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `5f55e1f` | 2026-12-20 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `758fc2d` | 2026-12-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `de79529` | 2026-12-20 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |

### `test_ac8_004_rango_con_fechas_no_disponibles`

| Campo | Valor |
| --- | --- |
| Salud | 0/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | - |
| Repeticiones PASSED (última ejecución) | 0/2 |
| Caso de prueba | [AC8-004] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC8: Solicitud de un mismo horario en un rango de tiempo |
| Descripción del criterio | Poder solicitar un mismo horario en un determinado rango de tiempo. Se registra una solicitud por cada fecha, solo de fechas hábiles y dentro del período pedible, con el mismo área, motivo, requerimientos y personas en todas. Si en alguna fecha el horario no está disponible, el sistema muestra qué fechas están libres y cuáles no, con el motivo, y registra las libres solo si el solicitante lo confirma. Un fallo en una fecha no deja solicitudes a medias. |
| Descripción del caso de prueba | Rango con fechas en que el horario no está disponible (comprobar que, si en alguna fecha el horario está reservado, bloqueado o fuera de jornada, el sistema muestra el detalle de cada fecha y registra las libres solo cuando el solicitante lo confirma) |
| Nota | Pendiente de implementación: el asistente no permite solicitar un mismo horario en un rango de fechas. Al implementarlo, cada motivo (reservado, bloqueado, fuera de jornada) lleva su propia aserción con mensaje, para saber cuál falla. |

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
| Mem. final | 0.00115 | - | - | - | - | - | - | 0 |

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
| `dc057b4` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `23d383d` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `78208b6` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `124ae67` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `73fdaab` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `c199a04` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `9e699cd` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `09db5d1` | 2026-10-06 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `528b490` | 2026-10-06 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `45106e9` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `5980ffd` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `94b675a` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `2865189` | 2026-10-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `da01bef` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `29a9106` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `48375c8` | 2026-11-02 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `b906a21` | 2026-11-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `b706282` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `e61af05` | 2026-11-03 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `be6edc7` | 2026-11-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `561bba1` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `72ac1e6` | 2026-11-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `0190b2b` | 2026-11-10 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `725d165` | 2026-11-10 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `9d2b77c` | 2026-11-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `fe9d8f1` | 2026-11-23 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `50acfac` | 2026-11-23 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `63c714a` | 2026-12-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `e6f50ac` | 2026-12-10 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `287be7d` | 2026-12-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `69c938b` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `eed76db` | 2026-12-15 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `7770bef` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `d9c19fc` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `0ee34aa` | 2026-12-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `5f55e1f` | 2026-12-20 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `758fc2d` | 2026-12-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `de79529` | 2026-12-20 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |

### `test_ac8_005_rango_de_un_solo_dia`

| Campo | Valor |
| --- | --- |
| Salud | 0/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | - |
| Repeticiones PASSED (última ejecución) | 0/2 |
| Caso de prueba | [AC8-005] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC8: Solicitud de un mismo horario en un rango de tiempo |
| Descripción del criterio | Poder solicitar un mismo horario en un determinado rango de tiempo. Se registra una solicitud por cada fecha, solo de fechas hábiles y dentro del período pedible, con el mismo área, motivo, requerimientos y personas en todas. Si en alguna fecha el horario no está disponible, el sistema muestra qué fechas están libres y cuáles no, con el motivo, y registra las libres solo si el solicitante lo confirma. Un fallo en una fecha no deja solicitudes a medias. |
| Descripción del caso de prueba | Rango de un solo día (verificar que un rango cuyo inicio y término coinciden equivale a una solicitud simple de esa fecha) |
| Nota | Pendiente de implementación: el asistente no permite solicitar un mismo horario en un rango de fechas. |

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
| Mem. final | 0.00115 | - | - | - | - | - | - | 0 |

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
| `dc057b4` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `23d383d` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `78208b6` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `124ae67` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `73fdaab` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `c199a04` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `9e699cd` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `09db5d1` | 2026-10-06 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `528b490` | 2026-10-06 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `45106e9` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `94b675a` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `2865189` | 2026-10-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `da01bef` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `29a9106` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `48375c8` | 2026-11-02 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `b906a21` | 2026-11-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `b706282` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `e61af05` | 2026-11-03 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `be6edc7` | 2026-11-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `561bba1` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `72ac1e6` | 2026-11-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `0190b2b` | 2026-11-10 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `725d165` | 2026-11-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `9d2b77c` | 2026-11-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `fe9d8f1` | 2026-11-23 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `50acfac` | 2026-11-23 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `63c714a` | 2026-12-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `e6f50ac` | 2026-12-10 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `287be7d` | 2026-12-10 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `69c938b` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `eed76db` | 2026-12-15 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `7770bef` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `d9c19fc` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `0ee34aa` | 2026-12-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `5f55e1f` | 2026-12-20 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `758fc2d` | 2026-12-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `de79529` | 2026-12-20 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |

### `test_ac8_006_rango_de_varias_semanas_o_meses`

| Campo | Valor |
| --- | --- |
| Salud | 0/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | - |
| Repeticiones PASSED (última ejecución) | 0/2 |
| Caso de prueba | [AC8-006] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC8: Solicitud de un mismo horario en un rango de tiempo |
| Descripción del criterio | Poder solicitar un mismo horario en un determinado rango de tiempo. Se registra una solicitud por cada fecha, solo de fechas hábiles y dentro del período pedible, con el mismo área, motivo, requerimientos y personas en todas. Si en alguna fecha el horario no está disponible, el sistema muestra qué fechas están libres y cuáles no, con el motivo, y registra las libres solo si el solicitante lo confirma. Un fallo en una fecha no deja solicitudes a medias. |
| Descripción del caso de prueba | Rango que abarca varias semanas o meses (garantizar que el rango genera solo fechas hábiles correctas al cruzar fines de semana y cambios de mes) |
| Nota | Pendiente de implementación: el asistente no permite solicitar un mismo horario en un rango de fechas. Al implementarlo, el rango empieza en el último lunes pedible de un mes, para que cruce el cambio de mes sea cual sea el día en que corre. |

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
| Mem. final | 0.00115 | - | - | - | - | - | - | 0 |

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
| `dc057b4` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `23d383d` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `78208b6` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `124ae67` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `73fdaab` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `c199a04` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `9e699cd` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `09db5d1` | 2026-10-06 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `528b490` | 2026-10-06 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `45106e9` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `5980ffd` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `94b675a` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `2865189` | 2026-10-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `da01bef` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `29a9106` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `48375c8` | 2026-11-02 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `b906a21` | 2026-11-02 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `b706282` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `e61af05` | 2026-11-03 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `be6edc7` | 2026-11-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `561bba1` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `72ac1e6` | 2026-11-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `0190b2b` | 2026-11-10 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `725d165` | 2026-11-10 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `9d2b77c` | 2026-11-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `fe9d8f1` | 2026-11-23 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `50acfac` | 2026-11-23 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `63c714a` | 2026-12-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `e6f50ac` | 2026-12-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `287be7d` | 2026-12-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `69c938b` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `eed76db` | 2026-12-15 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `7770bef` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `d9c19fc` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `0ee34aa` | 2026-12-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `5f55e1f` | 2026-12-20 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `758fc2d` | 2026-12-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `de79529` | 2026-12-20 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |

### `test_ac8_007_atomicidad_y_no_duplicidad_del_rango`

| Campo | Valor |
| --- | --- |
| Salud | 0/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | - |
| Repeticiones PASSED (última ejecución) | 0/2 |
| Caso de prueba | [AC8-007] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC8: Solicitud de un mismo horario en un rango de tiempo |
| Descripción del criterio | Poder solicitar un mismo horario en un determinado rango de tiempo. Se registra una solicitud por cada fecha, solo de fechas hábiles y dentro del período pedible, con el mismo área, motivo, requerimientos y personas en todas. Si en alguna fecha el horario no está disponible, el sistema muestra qué fechas están libres y cuáles no, con el motivo, y registra las libres solo si el solicitante lo confirma. Un fallo en una fecha no deja solicitudes a medias. |
| Descripción del caso de prueba | Atomicidad y no duplicidad de la solicitud por rango (asegurar que un fallo en una de las fechas no deja solicitudes parciales y que reenviar el rango no las duplica) |
| Nota | Pendiente de implementación: el asistente no permite solicitar un mismo horario en un rango de fechas. |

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
| Mem. final | 0.00115 | - | - | - | - | - | - | 0 |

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
| `dc057b4` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `23d383d` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `78208b6` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `124ae67` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `73fdaab` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `09db5d1` | 2026-10-06 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `528b490` | 2026-10-06 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `45106e9` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `27d62e3` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `94b675a` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `2865189` | 2026-10-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `da01bef` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `29a9106` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `48375c8` | 2026-11-02 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `b706282` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `e61af05` | 2026-11-03 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `be6edc7` | 2026-11-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `561bba1` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `72ac1e6` | 2026-11-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `0190b2b` | 2026-11-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `725d165` | 2026-11-10 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `9d2b77c` | 2026-11-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `fe9d8f1` | 2026-11-23 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `50acfac` | 2026-11-23 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `63c714a` | 2026-12-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `e6f50ac` | 2026-12-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `287be7d` | 2026-12-10 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `69c938b` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `eed76db` | 2026-12-15 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `7770bef` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `d9c19fc` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `0ee34aa` | 2026-12-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `5f55e1f` | 2026-12-20 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `758fc2d` | 2026-12-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `de79529` | 2026-12-20 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |

### `test_ac8_008_datos_comunes_a_todo_el_rango`

| Campo | Valor |
| --- | --- |
| Salud | 0/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | - |
| Repeticiones PASSED (última ejecución) | 0/2 |
| Caso de prueba | [AC8-008] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC8: Solicitud de un mismo horario en un rango de tiempo |
| Descripción del criterio | Poder solicitar un mismo horario en un determinado rango de tiempo. Se registra una solicitud por cada fecha, solo de fechas hábiles y dentro del período pedible, con el mismo área, motivo, requerimientos y personas en todas. Si en alguna fecha el horario no está disponible, el sistema muestra qué fechas están libres y cuáles no, con el motivo, y registra las libres solo si el solicitante lo confirma. Un fallo en una fecha no deja solicitudes a medias. |
| Descripción del caso de prueba | Datos de la actividad comunes a todo el rango (verificar que el área, el motivo, los requerimientos y las personas en sala quedan iguales en todas las fechas solicitadas) |
| Nota | Pendiente de implementación: el asistente no permite solicitar un mismo horario en un rango de fechas.<br><br>Cuando se implemente la solicitud por rango, este caso heredará el defecto de AC3-001: hoy el paso 2 no ofrece el campo de requerimientos (Observación QA de AC3-001). AC3-002 ya registra los requerimientos con un envío directo y lo dice en sus Notas. |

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
| Mem. final | 0.00115 | - | - | - | - | - | - | 0 |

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
| `dc057b4` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `23d383d` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `78208b6` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `124ae67` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `73fdaab` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `9e699cd` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `09db5d1` | 2026-10-06 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `528b490` | 2026-10-06 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `45106e9` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `5980ffd` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `94b675a` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `2865189` | 2026-10-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `da01bef` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `29a9106` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `48375c8` | 2026-11-02 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `b706282` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `e61af05` | 2026-11-03 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `be6edc7` | 2026-11-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `561bba1` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `72ac1e6` | 2026-11-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `0190b2b` | 2026-11-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `725d165` | 2026-11-10 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `9d2b77c` | 2026-11-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `fe9d8f1` | 2026-11-23 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `50acfac` | 2026-11-23 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `63c714a` | 2026-12-10 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `e6f50ac` | 2026-12-10 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `287be7d` | 2026-12-10 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `69c938b` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `eed76db` | 2026-12-15 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `7770bef` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `d9c19fc` | 2026-12-15 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `0ee34aa` | 2026-12-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `5f55e1f` | 2026-12-20 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `758fc2d` | 2026-12-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |
| `de79529` | 2026-12-20 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0024 | 0.00115 |

### `test_ac9_001_dia_con_bloques_disponibles_seleccionable`

| Campo | Valor |
| --- | --- |
| Salud | 80/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | d7a12ff (2026-11-09 11:22:56) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC9-001] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC9: Selección restringida a días con bloques disponibles |
| Descripción del criterio | Dentro de la vista de calendario (mensual), solamente los días que tengan bloques disponibles sean seleccionables para el solicitante. Un bloque deja de estar disponible cuando tiene una solicitud aceptada; con solo solicitudes pendientes de otros sigue disponible, para que el validador elija (US-07 AC2). Un día cuyos bloques libres ya pidió el mismo usuario no es seleccionable para él. |
| Descripción del caso de prueba | Día con bloques disponibles seleccionable (confirmar que un día hábil con al menos un bloque libre aparece destacado y permite consultar sus bloques) |
| Nota | Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De los bloques por área de US-05 (`7770bef`) vienen `consultas_db` +2, `consultas_lectura` +2, `memoria_peak_mb` +170 KB, `memoria_final_mb` +24 KB, que no son de US-02. Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90`, `memoria_final_mb:sum_70` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0575 | 0.0491 | 0.05 | 0.0518 | 0.05 | Mediana | 0.0575 | 100 |
| Verificación | 0 | 0 | 0.0001 | 8.9e-5 | 0.0001 | Mediana | 0.0001 | 100 |
| Consultas DB | 30 | 25 | 25 | 26.1 | 25 | Mediana | 30 | 60 |
| Lectura | 29 | 24 | 24 | 25.1 | 24 | Mediana | 29 | 58 |
| Escritura | 1 | 1 | 1 | 1 | 1 | Mediana | 1 | 100 |
| T. DB total | 0.016 | 0.013 | 0.015 | 0.0151 | 0.015 | Mediana | 0.019 | 100 |
| T. DB prom. | 0.0005 | 0.0005 | 0.0006 | 0.000583 | 0.0006 | Mediana | 0.0007 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 4 | 2 | 2 | 2.22 | ≤2 | Absoluta | 4 | 75 |
| Mem. peak | 0.837 | 0.654 | 0.659 | 0.716 | 0.659 | Mediana | 0.837 | 0 |
| Mem. final | 0.556 | 0.519 | 0.523 | 0.532 | 0.523 | Mediana | 0.556 | 81 |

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
| `dc057b4` | 2026-10-04 | 0/5 | 0.0381 | 0.0005 | 20 | 19 | 1 | 0.01 | 0.0005 | 0.001 | 2 | 0.583 | 0.447 |
| `23d383d` | 2026-10-04 | 0/5 | 0.0366 | 0.0005 | 20 | 19 | 1 | 0.01 | 0.0005 | 0.001 | 2 | 0.583 | 0.447 |
| `b7b9a84` | 2026-10-04 | 0/5 | 0.0378 | 0.0005 | 20 | 19 | 1 | 0.01 | 0.0005 | 0.001 | 2 | 0.583 | 0.447 |
| `78208b6` | 2026-10-05 | 0/5 | 0.0376 | 0.0005 | 17 | 16 | 1 | 0.009 | 0.0005 | 0.001 | 1 | 0.558 | 0.435 |
| `124ae67` | 2026-10-05 | 0/5 | 0.0372 | 0.0005 | 17 | 16 | 1 | 0.009 | 0.0005 | 0.001 | 1 | 0.561 | 0.437 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.0373 | 0.0005 | 17 | 16 | 1 | 0.01 | 0.0006 | 0.001 | 1 | 0.562 | 0.439 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.0368 | 0.0005 | 17 | 16 | 1 | 0.01 | 0.0006 | 0.001 | 1 | 0.562 | 0.438 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0379 | 0.0005 | 17 | 16 | 1 | 0.013 | 0.0008 | 0.001 | 1 | 0.56 | 0.436 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0377 | 0.0005 | 17 | 16 | 1 | 0.01 | 0.0006 | 0.001 | 1 | 0.561 | 0.437 |
| `09db5d1` | 2026-10-06 | 0/5 | 0.0372 | 0.0005 | 17 | 16 | 1 | 0.011 | 0.0006 | 0.001 | 1 | 0.567 | 0.441 |
| `528b490` | 2026-10-06 | 0/2 | 0.039 | 0.0006 | 17 | 16 | 1 | 0.013 | 0.0008 | 0.001 | 1 | 0.566 | 0.44 |
| `45106e9` | 2026-10-09 | 0/5 | 0.038 | 0.0005 | 17 | 16 | 1 | 0.01 | 0.0006 | 0.001 | 1 | 0.566 | 0.44 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0375 | 0.0005 | 17 | 16 | 1 | 0.013 | 0.0008 | 0.001 | 1 | 0.565 | 0.439 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0.0372 | 0.0005 | 17 | 16 | 1 | 0.011 | 0.0006 | 0.001 | 1 | 0.566 | 0.44 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.0373 | 0.0005 | 17 | 16 | 1 | 0.012 | 0.0007 | 0.001 | 1 | 0.565 | 0.439 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.037 | 0.0005 | 17 | 16 | 1 | 0.009 | 0.0005 | 0.001 | 1 | 0.564 | 0.438 |
| `94b675a` | 2026-10-09 | 0/5 | 0.0372 | 0.0005 | 17 | 16 | 1 | 0.009 | 0.0005 | 0.001 | 1 | 0.567 | 0.441 |
| `2865189` | 2026-10-20 | 0/5 | 0.0403 | 0.0005 | 19 | 18 | 1 | 0.01 | 0.0005 | 0.001 | 2 | 0.581 | 0.452 |
| `0036d3b` | 2026-10-30 | 0/5 | 0.0398 | 0.0005 | 19 | 18 | 1 | 0.011 | 0.0006 | 0.001 | 2 | 0.582 | 0.453 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0418 | 0.0005 | 21 | 20 | 1 | 0.012 | 0.0006 | 0.001 | 2 | 0.589 | 0.459 |
| `da01bef` | 2026-11-02 | 0/5 | 0.0449 | 0.0005 | 22 | 21 | 1 | 0.014 | 0.0006 | 0.001 | 2 | 0.612 | 0.48 |
| `29a9106` | 2026-11-02 | 0/5 | 0.0452 | 0.0005 | 23 | 22 | 1 | 0.013 | 0.0006 | 0.001 | 2 | 0.615 | 0.482 |
| `48375c8` | 2026-11-02 | 0/5 | 0.0456 | 0.0005 | 23 | 22 | 1 | 0.013 | 0.0006 | 0.001 | 2 | 0.615 | 0.482 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0457 | 0.0005 | 23 | 22 | 1 | 0.013 | 0.0006 | 0.001 | 2 | 0.615 | 0.483 |
| `b706282` | 2026-11-02 | 0/5 | 0.0459 | 0.0005 | 23 | 22 | 1 | 0.014 | 0.0006 | 0.001 | 2 | 0.614 | 0.482 |
| `e61af05` | 2026-11-03 | 0/5 | 0.0452 | 0.0005 | 23 | 22 | 1 | 0.013 | 0.0006 | 0.001 | 2 | 0.624 | 0.486 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0.0457 | 0.0005 | 23 | 22 | 1 | 0.012 | 0.0005 | 0.001 | 2 | 0.623 | 0.486 |
| `be6edc7` | 2026-11-09 | 0/5 | 0.0471 | 0.0005 | 23 | 22 | 1 | 0.014 | 0.0006 | 0.001 | 2 | 0.624 | 0.487 |
| `561bba1` | 2026-11-09 | 0/5 | 0.0462 | 0.0005 | 23 | 22 | 1 | 0.013 | 0.0006 | 0.001 | 2 | 0.625 | 0.487 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0503 | 0.0001 | 25 | 24 | 1 | 0.013 | 0.0005 | 0.001 | 2 | 0.654 | 0.519 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.05 | 0.0001 | 25 | 24 | 1 | 0.014 | 0.0006 | 0.001 | 2 | 0.657 | 0.521 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.05 | 0.0001 | 25 | 24 | 1 | 0.016 | 0.0006 | 0.001 | 2 | 0.66 | 0.524 |
| `725d165` | 2026-11-10 | 3/3 | 0.0499 | 0.0001 | 25 | 24 | 1 | 0.016 | 0.0006 | 0.001 | 2 | 0.659 | 0.523 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0493 | 0 | 25 | 24 | 1 | 0.013 | 0.0005 | 0.001 | 2 | 0.659 | 0.523 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0499 | 0.0001 | 25 | 24 | 1 | 0.014 | 0.0006 | 0.001 | 2 | 0.66 | 0.525 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0496 | 0.0001 | 25 | 24 | 1 | 0.014 | 0.0006 | 0.001 | 2 | 0.658 | 0.523 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0492 | 0.0001 | 25 | 24 | 1 | 0.014 | 0.0006 | 0.001 | 2 | 0.658 | 0.522 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0495 | 0.0001 | 25 | 24 | 1 | 0.014 | 0.0006 | 0.001 | 2 | 0.658 | 0.522 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0495 | 0.0001 | 25 | 24 | 1 | 0.014 | 0.0006 | 0.001 | 2 | 0.658 | 0.523 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0491 | 0.0001 | 25 | 24 | 1 | 0.015 | 0.0006 | 0.001 | 2 | 0.658 | 0.522 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0491 | 0.0001 | 25 | 24 | 1 | 0.015 | 0.0006 | 0.001 | 2 | 0.659 | 0.524 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0552 | 0.0001 | 27 | 26 | 1 | 0.016 | 0.0006 | 0.001 | 2 | 0.826 | 0.546 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0549 | 0.0001 | 27 | 26 | 1 | 0.015 | 0.0006 | 0.001 | 2 | 0.827 | 0.547 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0552 | 0.0001 | 27 | 26 | 1 | 0.017 | 0.0006 | 0.001 | 2 | 0.827 | 0.547 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0568 | 0.0001 | 28 | 27 | 1 | 0.019 | 0.0007 | 0.001 | 2 | 0.83 | 0.55 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0575 | 0.0001 | 30 | 29 | 1 | 0.016 | 0.0005 | 0.001 | 4 | 0.837 | 0.556 |
| `de79529` | 2026-12-20 | 3/3 | 0.0575 | 0 | 30 | 29 | 1 | 0.016 | 0.0005 | 0.001 | 4 | 0.837 | 0.556 |

### `test_ac9_002_dia_sin_jornada_configurada`

| Campo | Valor |
| --- | --- |
| Salud | 75/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | dc057b4 (2026-10-04 18:47:15) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC9-002] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC9: Selección restringida a días con bloques disponibles |
| Descripción del criterio | Dentro de la vista de calendario (mensual), solamente los días que tengan bloques disponibles sean seleccionables para el solicitante. Un bloque deja de estar disponible cuando tiene una solicitud aceptada; con solo solicitudes pendientes de otros sigue disponible, para que el validador elija (US-07 AC2). Un día cuyos bloques libres ya pidió el mismo usuario no es seleccionable para él. |
| Descripción del caso de prueba | Día sin jornada configurada (asegurar que un día sin bloques definidos no puede seleccionarse) |
| Nota | Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De los avisos de US-03 (`da01bef`) y de los bloques por área de US-05 (`7770bef`) vienen `consultas_db` +4, `consultas_lectura` +4, `memoria_peak_mb` +187 KB, `memoria_final_mb` +66 KB, que no son de US-02. Las etiquetas `consultas_db:sum_50`, `consultas_lectura:sum_50`, `memoria_peak_mb:sum_70`, `memoria_final_mb:sum_60` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.<br><br>Costo explicado: `consultas_lectura` +2 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0676 | 0.0419 | 0.0557 | 0.0525 | 0.0557 | Mediana | 0.0684 | 97 |
| Verificación | 0.0001 | 0.0001 | 0.0001 | 1.0e-4 | 0.0001 | Mediana | 0.0001 | 100 |
| Consultas DB | 39 | 21 | 31 | 28.6 | 31 | Mediana | 39 | 48 |
| Lectura | 38 | 20 | 30 | 27.6 | 30 | Mediana | 38 | 47 |
| Escritura | 1 | 1 | 1 | 1 | 1 | Mediana | 1 | 100 |
| T. DB total | 0.021 | 0.007 | 0.014 | 0.015 | 0.014 | Mediana | 0.023 | 100 |
| T. DB prom. | 0.0005 | 0.0003 | 0.0005 | 0.000519 | 0.0005 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 6 | 2 | 4 | 3.49 | ≤2 | Absoluta | 6 | 50 |
| Mem. peak | 0.819 | 0.565 | 0.635 | 0.643 | 0.635 | Mediana | 0.819 | 0 |
| Mem. final | 0.526 | 0.418 | 0.472 | 0.464 | 0.472 | Mediana | 0.526 | 61 |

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
| `dc057b4` | 2026-10-04 | 5/5 | 0.0426 | 0.0001 | 27 | 26 | 1 | 0.007 | 0.0003 | 0.001 | 4 | 0.59 | 0.438 |
| `23d383d` | 2026-10-04 | 5/5 | 0.043 | 0.0001 | 27 | 26 | 1 | 0.012 | 0.0004 | 0.001 | 4 | 0.591 | 0.439 |
| `b7b9a84` | 2026-10-04 | 5/5 | 0.0433 | 0.0001 | 27 | 26 | 1 | 0.012 | 0.0004 | 0.001 | 4 | 0.59 | 0.438 |
| `78208b6` | 2026-10-05 | 5/5 | 0.042 | 0.0001 | 21 | 20 | 1 | 0.009 | 0.0004 | 0.001 | 2 | 0.566 | 0.418 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0427 | 0.0001 | 21 | 20 | 1 | 0.01 | 0.0005 | 0.001 | 2 | 0.565 | 0.418 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0421 | 0.0001 | 21 | 20 | 1 | 0.013 | 0.0006 | 0.001 | 2 | 0.566 | 0.418 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0424 | 0.0001 | 21 | 20 | 1 | 0.011 | 0.0005 | 0.001 | 2 | 0.566 | 0.418 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0419 | 0.0001 | 21 | 20 | 1 | 0.011 | 0.0005 | 0.001 | 2 | 0.566 | 0.418 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0419 | 0.0001 | 21 | 20 | 1 | 0.011 | 0.0005 | 0.001 | 2 | 0.566 | 0.418 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0421 | 0.0001 | 21 | 20 | 1 | 0.013 | 0.0006 | 0.001 | 2 | 0.575 | 0.423 |
| `528b490` | 2026-10-06 | 3/3 | 0.0421 | 0.0001 | 21 | 20 | 1 | 0.012 | 0.0006 | 0.001 | 2 | 0.573 | 0.422 |
| `45106e9` | 2026-10-09 | 3/3 | 0.0421 | 0.0001 | 21 | 20 | 1 | 0.012 | 0.0006 | 0.001 | 2 | 0.573 | 0.422 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0421 | 0.0001 | 21 | 20 | 1 | 0.012 | 0.0006 | 0.001 | 2 | 0.574 | 0.422 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0421 | 0.0001 | 21 | 20 | 1 | 0.012 | 0.0006 | 0.001 | 2 | 0.574 | 0.423 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0421 | 0.0001 | 21 | 20 | 1 | 0.011 | 0.0005 | 0.001 | 2 | 0.573 | 0.422 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0421 | 0.0001 | 21 | 20 | 1 | 0.011 | 0.0005 | 0.001 | 2 | 0.573 | 0.422 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0422 | 0.0001 | 21 | 20 | 1 | 0.012 | 0.0006 | 0.001 | 2 | 0.574 | 0.423 |
| `2865189` | 2026-10-20 | 5/5 | 0.0474 | 0.0001 | 25 | 24 | 1 | 0.013 | 0.0005 | 0.001 | 4 | 0.597 | 0.44 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0481 | 0.0001 | 25 | 24 | 1 | 0.013 | 0.0005 | 0.001 | 4 | 0.598 | 0.441 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0503 | 0.0001 | 27 | 26 | 1 | 0.015 | 0.0006 | 0.001 | 4 | 0.6 | 0.442 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0545 | 0.0001 | 29 | 28 | 1 | 0.015 | 0.0005 | 0.001 | 4 | 0.631 | 0.469 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0557 | 0.0001 | 31 | 30 | 1 | 0.014 | 0.0005 | 0.001 | 4 | 0.635 | 0.472 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0557 | 0.0001 | 31 | 30 | 1 | 0.014 | 0.0005 | 0.001 | 4 | 0.635 | 0.472 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0557 | 0.0001 | 31 | 30 | 1 | 0.014 | 0.0005 | 0.001 | 4 | 0.635 | 0.471 |
| `b706282` | 2026-11-02 | 5/5 | 0.0556 | 0.0001 | 31 | 30 | 1 | 0.015 | 0.0005 | 0.001 | 4 | 0.635 | 0.472 |
| `e61af05` | 2026-11-03 | 5/5 | 0.0568 | 0.0001 | 31 | 30 | 1 | 0.018 | 0.0006 | 0.001 | 4 | 0.655 | 0.482 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0551 | 0.0001 | 31 | 30 | 1 | 0.014 | 0.0005 | 0.001 | 4 | 0.653 | 0.48 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0567 | 0.0001 | 31 | 30 | 1 | 0.018 | 0.0006 | 0.001 | 4 | 0.655 | 0.482 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0572 | 0.0001 | 31 | 30 | 1 | 0.019 | 0.0006 | 0.001 | 4 | 0.657 | 0.483 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0593 | 0.0001 | 33 | 32 | 1 | 0.019 | 0.0006 | 0.001 | 4 | 0.662 | 0.486 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0589 | 0.0001 | 33 | 32 | 1 | 0.018 | 0.0005 | 0.001 | 4 | 0.662 | 0.486 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0593 | 0.0001 | 33 | 32 | 1 | 0.017 | 0.0005 | 0.001 | 4 | 0.668 | 0.492 |
| `725d165` | 2026-11-10 | 3/3 | 0.0589 | 0.0001 | 33 | 32 | 1 | 0.017 | 0.0005 | 0.001 | 4 | 0.666 | 0.49 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.059 | 0.0001 | 33 | 32 | 1 | 0.018 | 0.0005 | 0.001 | 4 | 0.667 | 0.491 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0591 | 0.0001 | 33 | 32 | 1 | 0.018 | 0.0005 | 0.001 | 4 | 0.667 | 0.491 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0591 | 0.0001 | 33 | 32 | 1 | 0.018 | 0.0005 | 0.001 | 4 | 0.668 | 0.492 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0593 | 0.0001 | 33 | 32 | 1 | 0.017 | 0.0005 | 0.001 | 4 | 0.669 | 0.492 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0594 | 0.0001 | 33 | 32 | 1 | 0.018 | 0.0005 | 0.001 | 4 | 0.667 | 0.49 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0594 | 0.0001 | 33 | 32 | 1 | 0.018 | 0.0005 | 0.001 | 4 | 0.668 | 0.491 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0573 | 0.0001 | 33 | 32 | 1 | 0.014 | 0.0004 | 0.001 | 4 | 0.668 | 0.492 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0573 | 0.0001 | 33 | 32 | 1 | 0.014 | 0.0004 | 0.001 | 4 | 0.667 | 0.491 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0647 | 0.0001 | 35 | 34 | 1 | 0.022 | 0.0006 | 0.001 | 4 | 0.808 | 0.517 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0644 | 0.0001 | 35 | 34 | 1 | 0.02 | 0.0006 | 0.001 | 4 | 0.808 | 0.517 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0641 | 0.0001 | 35 | 34 | 1 | 0.02 | 0.0006 | 0.001 | 4 | 0.807 | 0.516 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0665 | 0.0001 | 37 | 36 | 1 | 0.02 | 0.0005 | 0.001 | 4 | 0.814 | 0.522 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0684 | 0.0001 | 39 | 38 | 1 | 0.023 | 0.0006 | 0.001 | 6 | 0.819 | 0.526 |
| `de79529` | 2026-12-20 | 3/3 | 0.0676 | 0.0001 | 39 | 38 | 1 | 0.021 | 0.0005 | 0.001 | 6 | 0.819 | 0.526 |

### `test_ac9_003_dia_con_todos_sus_bloques_reservados`

| Campo | Valor |
| --- | --- |
| Salud | 78/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 78208b6 (2026-10-05 10:33:21) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC9-003] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC9: Selección restringida a días con bloques disponibles |
| Descripción del criterio | Dentro de la vista de calendario (mensual), solamente los días que tengan bloques disponibles sean seleccionables para el solicitante. Un bloque deja de estar disponible cuando tiene una solicitud aceptada; con solo solicitudes pendientes de otros sigue disponible, para que el validador elija (US-07 AC2). Un día cuyos bloques libres ya pidió el mismo usuario no es seleccionable para él. |
| Descripción del caso de prueba | Día con todos sus bloques reservados (verificar que un día cuyos bloques ya están aceptados deja de ser seleccionable, mientras que uno con solo solicitudes pendientes de otros sigue disponible) |
| Nota | Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De los avisos de US-03 (`da01bef`) y de los bloques por área de US-05 (`7770bef`) vienen `consultas_db` +4, `consultas_lectura` +4, `memoria_peak_mb` +189 KB, que no son de US-02. Las etiquetas `consultas_db:sum_50`, `consultas_lectura:sum_50`, `memoria_peak_mb:sum_80` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.<br><br>Costo explicado: `consultas_lectura` +2 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0681 | 0.0417 | 0.0565 | 0.0532 | 0.0565 | Mediana | 0.0681 | 97 |
| Verificación | 0 | 0 | 0 | 4.5e-6 | 0 | Mediana | 0.0001 | 100 |
| Consultas DB | 39 | 21 | 31 | 28.7 | 31 | Mediana | 39 | 48 |
| Lectura | 38 | 20 | 30 | 27.7 | 30 | Mediana | 38 | 47 |
| Escritura | 1 | 1 | 1 | 1 | 1 | Mediana | 1 | 100 |
| T. DB total | 0.025 | 0.011 | 0.017 | 0.0166 | 0.017 | Mediana | 0.025 | 100 |
| T. DB prom. | 0.0006 | 0.0004 | 0.0006 | 0.000577 | 0.0006 | Mediana | 0.0007 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 6 | 2 | 4 | 3.45 | ≤2 | Absoluta | 6 | 50 |
| Mem. peak | 0.817 | 0.572 | 0.637 | 0.645 | 0.637 | Mediana | 0.817 | 0 |
| Mem. final | 0.489 | 0.416 | 0.461 | 0.453 | 0.461 | Mediana | 0.489 | 83 |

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
| `78208b6` | 2026-10-05 | 5/5 | 0.042 | 0 | 21 | 20 | 1 | 0.014 | 0.0007 | 0.001 | 2 | 0.574 | 0.418 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0422 | 0 | 21 | 20 | 1 | 0.014 | 0.0007 | 0.001 | 2 | 0.573 | 0.417 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0419 | 0 | 21 | 20 | 1 | 0.012 | 0.0006 | 0.001 | 2 | 0.573 | 0.418 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0417 | 0 | 21 | 20 | 1 | 0.014 | 0.0007 | 0.001 | 2 | 0.573 | 0.417 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0417 | 0 | 21 | 20 | 1 | 0.013 | 0.0006 | 0.001 | 2 | 0.572 | 0.416 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0417 | 0 | 21 | 20 | 1 | 0.013 | 0.0006 | 0.001 | 2 | 0.573 | 0.418 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.042 | 0 | 21 | 20 | 1 | 0.013 | 0.0006 | 0.001 | 2 | 0.583 | 0.423 |
| `528b490` | 2026-10-06 | 3/3 | 0.042 | 0 | 21 | 20 | 1 | 0.013 | 0.0006 | 0.001 | 2 | 0.581 | 0.422 |
| `45106e9` | 2026-10-09 | 3/3 | 0.042 | 0 | 21 | 20 | 1 | 0.013 | 0.0006 | 0.001 | 2 | 0.582 | 0.422 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.042 | 0 | 21 | 20 | 1 | 0.013 | 0.0006 | 0.001 | 2 | 0.582 | 0.422 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.042 | 0 | 21 | 20 | 1 | 0.013 | 0.0006 | 0.001 | 2 | 0.582 | 0.423 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.042 | 0 | 21 | 20 | 1 | 0.013 | 0.0006 | 0.001 | 2 | 0.58 | 0.421 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.042 | 0 | 21 | 20 | 1 | 0.013 | 0.0006 | 0.001 | 2 | 0.582 | 0.422 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0417 | 0 | 21 | 20 | 1 | 0.011 | 0.0005 | 0.001 | 2 | 0.581 | 0.422 |
| `2865189` | 2026-10-20 | 5/5 | 0.0476 | 0 | 25 | 24 | 1 | 0.013 | 0.0005 | 0.001 | 4 | 0.605 | 0.44 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.047 | 0 | 25 | 24 | 1 | 0.017 | 0.0007 | 0.001 | 4 | 0.605 | 0.44 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0492 | 0 | 27 | 26 | 1 | 0.012 | 0.0004 | 0.001 | 4 | 0.598 | 0.432 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0544 | 0 | 29 | 28 | 1 | 0.018 | 0.0006 | 0.001 | 4 | 0.62 | 0.45 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0563 | 0 | 31 | 30 | 1 | 0.019 | 0.0006 | 0.001 | 4 | 0.626 | 0.456 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0563 | 0 | 31 | 30 | 1 | 0.019 | 0.0006 | 0.001 | 4 | 0.627 | 0.457 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0563 | 0 | 31 | 30 | 1 | 0.012 | 0.0004 | 0.001 | 4 | 0.626 | 0.456 |
| `b706282` | 2026-11-02 | 5/5 | 0.0563 | 0 | 31 | 30 | 1 | 0.018 | 0.0006 | 0.001 | 4 | 0.626 | 0.456 |
| `e61af05` | 2026-11-03 | 5/5 | 0.0567 | 0.0001 | 31 | 30 | 1 | 0.018 | 0.0006 | 0.001 | 4 | 0.648 | 0.467 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0566 | 0 | 31 | 30 | 1 | 0.017 | 0.0005 | 0.001 | 4 | 0.647 | 0.467 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0573 | 0 | 31 | 30 | 1 | 0.02 | 0.0006 | 0.001 | 4 | 0.648 | 0.468 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0571 | 0 | 31 | 30 | 1 | 0.014 | 0.0005 | 0.001 | 4 | 0.647 | 0.466 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0592 | 0 | 33 | 32 | 1 | 0.019 | 0.0006 | 0.001 | 4 | 0.654 | 0.471 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0589 | 0 | 33 | 32 | 1 | 0.021 | 0.0006 | 0.001 | 4 | 0.653 | 0.47 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0591 | 0 | 33 | 32 | 1 | 0.018 | 0.0005 | 0.001 | 4 | 0.66 | 0.477 |
| `725d165` | 2026-11-10 | 3/3 | 0.0591 | 0 | 33 | 32 | 1 | 0.018 | 0.0005 | 0.001 | 4 | 0.659 | 0.476 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0582 | 0 | 33 | 32 | 1 | 0.018 | 0.0005 | 0.001 | 4 | 0.66 | 0.476 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0593 | 0 | 33 | 32 | 1 | 0.019 | 0.0006 | 0.001 | 4 | 0.66 | 0.477 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0591 | 0 | 33 | 32 | 1 | 0.019 | 0.0006 | 0.001 | 4 | 0.659 | 0.476 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0597 | 0 | 33 | 32 | 1 | 0.017 | 0.0005 | 0.001 | 4 | 0.659 | 0.475 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0587 | 0 | 33 | 32 | 1 | 0.019 | 0.0006 | 0.001 | 4 | 0.659 | 0.476 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0587 | 0 | 33 | 32 | 1 | 0.019 | 0.0006 | 0.001 | 4 | 0.659 | 0.475 |
| `69c938b` | 2026-12-15 | 5/5 | 0.058 | 0 | 33 | 32 | 1 | 0.016 | 0.0005 | 0.001 | 4 | 0.658 | 0.475 |
| `eed76db` | 2026-12-15 | 3/3 | 0.058 | 0 | 33 | 32 | 1 | 0.016 | 0.0005 | 0.001 | 4 | 0.659 | 0.476 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0639 | 0 | 35 | 34 | 1 | 0.02 | 0.0006 | 0.001 | 4 | 0.808 | 0.481 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0643 | 0 | 35 | 34 | 1 | 0.021 | 0.0006 | 0.001 | 4 | 0.807 | 0.481 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0641 | 0 | 35 | 34 | 1 | 0.021 | 0.0006 | 0.001 | 4 | 0.809 | 0.482 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0669 | 0 | 37 | 36 | 1 | 0.022 | 0.0006 | 0.001 | 4 | 0.812 | 0.485 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0681 | 0.0001 | 39 | 38 | 1 | 0.025 | 0.0006 | 0.001 | 6 | 0.817 | 0.489 |
| `de79529` | 2026-12-20 | 3/3 | 0.0681 | 0 | 39 | 38 | 1 | 0.025 | 0.0006 | 0.001 | 6 | 0.817 | 0.489 |

### `test_ac9_004_dia_bloqueado_por_la_oficina`

| Campo | Valor |
| --- | --- |
| Salud | 73/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | dc057b4 (2026-10-04 18:47:15) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC9-004] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC9: Selección restringida a días con bloques disponibles |
| Descripción del criterio | Dentro de la vista de calendario (mensual), solamente los días que tengan bloques disponibles sean seleccionables para el solicitante. Un bloque deja de estar disponible cuando tiene una solicitud aceptada; con solo solicitudes pendientes de otros sigue disponible, para que el validador elija (US-07 AC2). Un día cuyos bloques libres ya pidió el mismo usuario no es seleccionable para él. |
| Descripción del caso de prueba | Día bloqueado por la Oficina (comprobar que un día bloqueado completo por feriado, mantención o evento no es seleccionable y que un bloqueo parcial mantiene seleccionable el día si le queda algún bloque libre) |
| Nota | Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De los avisos de US-03 (`da01bef`) y de los bloques por área de US-05 (`7770bef`) vienen `consultas_db` +5, `consultas_lectura` +5, `memoria_peak_mb` +291 KB, `memoria_final_mb` +66 KB, que no son de US-02. Las etiquetas `consultas_db:sum_50`, `consultas_lectura:sum_50`, `memoria_peak_mb:sum_80`, `memoria_final_mb:sum_40` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.<br><br>Costo explicado: `consultas_lectura` +3 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0865 | 0.0544 | 0.0693 | 0.0668 | 0.0693 | Mediana | 0.0866 | 90 |
| Verificación | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| Consultas DB | 49 | 27 | 38 | 35.8 | 38 | Mediana | 49 | 42 |
| Lectura | 48 | 26 | 37 | 34.8 | 37 | Mediana | 48 | 41 |
| Escritura | 1 | 1 | 1 | 1 | 1 | Mediana | 1 | 100 |
| T. DB total | 0.027 | 0.014 | 0.02 | 0.0195 | 0.02 | Mediana | 0.027 | 100 |
| T. DB prom. | 0.0006 | 0.0005 | 0.0006 | 0.000562 | 0.0006 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 7 | 2 | 4 | 3.53 | ≤2 | Absoluta | 7 | 38 |
| Mem. peak | 1.12 | 0.746 | 0.815 | 0.845 | 0.815 | Mediana | 1.12 | 0 |
| Mem. final | 0.692 | 0.56 | 0.612 | 0.615 | 0.612 | Mediana | 0.692 | 52 |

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
| `dc057b4` | 2026-10-04 | 5/5 | 0.0562 | 0 | 33 | 32 | 1 | 0.017 | 0.0005 | 0.001 | 4 | 0.778 | 0.58 |
| `23d383d` | 2026-10-04 | 5/5 | 0.0552 | 0 | 33 | 32 | 1 | 0.015 | 0.0005 | 0.001 | 4 | 0.776 | 0.578 |
| `b7b9a84` | 2026-10-04 | 5/5 | 0.0559 | 0 | 33 | 32 | 1 | 0.016 | 0.0005 | 0.001 | 4 | 0.776 | 0.578 |
| `78208b6` | 2026-10-05 | 5/5 | 0.055 | 0 | 27 | 26 | 1 | 0.016 | 0.0006 | 0.001 | 2 | 0.746 | 0.56 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0548 | 0 | 27 | 26 | 1 | 0.016 | 0.0006 | 0.001 | 2 | 0.747 | 0.561 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0547 | 0 | 27 | 26 | 1 | 0.014 | 0.0005 | 0.001 | 2 | 0.747 | 0.561 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0544 | 0 | 27 | 26 | 1 | 0.015 | 0.0006 | 0.001 | 2 | 0.747 | 0.561 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0544 | 0 | 27 | 26 | 1 | 0.015 | 0.0006 | 0.001 | 2 | 0.747 | 0.561 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0544 | 0 | 27 | 26 | 1 | 0.015 | 0.0006 | 0.001 | 2 | 0.748 | 0.562 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0549 | 0 | 27 | 26 | 1 | 0.015 | 0.0006 | 0.001 | 2 | 0.759 | 0.568 |
| `528b490` | 2026-10-06 | 3/3 | 0.0549 | 0 | 27 | 26 | 1 | 0.015 | 0.0006 | 0.001 | 2 | 0.757 | 0.566 |
| `45106e9` | 2026-10-09 | 3/3 | 0.0549 | 0 | 27 | 26 | 1 | 0.015 | 0.0006 | 0.001 | 2 | 0.756 | 0.565 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0549 | 0 | 27 | 26 | 1 | 0.015 | 0.0006 | 0.001 | 2 | 0.758 | 0.567 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0549 | 0 | 27 | 26 | 1 | 0.015 | 0.0006 | 0.001 | 2 | 0.756 | 0.565 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0549 | 0 | 27 | 26 | 1 | 0.015 | 0.0006 | 0.001 | 2 | 0.756 | 0.565 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0549 | 0 | 27 | 26 | 1 | 0.015 | 0.0006 | 0.001 | 2 | 0.757 | 0.566 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0557 | 0 | 27 | 26 | 1 | 0.016 | 0.0006 | 0.001 | 2 | 0.757 | 0.566 |
| `2865189` | 2026-10-20 | 5/5 | 0.0606 | 0 | 31 | 30 | 1 | 0.018 | 0.0006 | 0.001 | 4 | 0.78 | 0.583 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0609 | 0 | 31 | 30 | 1 | 0.017 | 0.0005 | 0.001 | 4 | 0.781 | 0.584 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0642 | 0 | 34 | 33 | 1 | 0.02 | 0.0006 | 0.001 | 4 | 0.786 | 0.588 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0688 | 0 | 36 | 35 | 1 | 0.022 | 0.0006 | 0.001 | 4 | 0.81 | 0.608 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0693 | 0 | 38 | 37 | 1 | 0.018 | 0.0005 | 0.001 | 4 | 0.815 | 0.612 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0693 | 0 | 38 | 37 | 1 | 0.018 | 0.0005 | 0.001 | 4 | 0.815 | 0.611 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0693 | 0 | 38 | 37 | 1 | 0.018 | 0.0005 | 0.001 | 4 | 0.813 | 0.61 |
| `b706282` | 2026-11-02 | 5/5 | 0.0702 | 0 | 38 | 37 | 1 | 0.021 | 0.0006 | 0.001 | 4 | 0.815 | 0.612 |
| `e61af05` | 2026-11-03 | 5/5 | 0.0697 | 0 | 38 | 37 | 1 | 0.019 | 0.0005 | 0.001 | 4 | 0.837 | 0.624 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0704 | 0 | 38 | 37 | 1 | 0.021 | 0.0006 | 0.001 | 4 | 0.834 | 0.621 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0706 | 0 | 38 | 37 | 1 | 0.023 | 0.0006 | 0.001 | 4 | 0.835 | 0.622 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0706 | 0 | 38 | 37 | 1 | 0.022 | 0.0006 | 0.001 | 4 | 0.837 | 0.623 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0749 | 0 | 41 | 40 | 1 | 0.023 | 0.0006 | 0.001 | 4 | 0.861 | 0.65 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0743 | 0 | 41 | 40 | 1 | 0.022 | 0.0005 | 0.001 | 4 | 0.861 | 0.651 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0746 | 0 | 41 | 40 | 1 | 0.02 | 0.0005 | 0.001 | 4 | 0.868 | 0.656 |
| `725d165` | 2026-11-10 | 3/3 | 0.0746 | 0 | 41 | 40 | 1 | 0.02 | 0.0005 | 0.001 | 4 | 0.868 | 0.657 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0743 | 0 | 41 | 40 | 1 | 0.021 | 0.0005 | 0.001 | 4 | 0.869 | 0.658 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0728 | 0 | 41 | 40 | 1 | 0.023 | 0.0006 | 0.001 | 4 | 0.869 | 0.658 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0728 | 0 | 41 | 40 | 1 | 0.023 | 0.0006 | 0.001 | 4 | 0.869 | 0.657 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0738 | 0 | 41 | 40 | 1 | 0.021 | 0.0005 | 0.001 | 4 | 0.868 | 0.657 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0739 | 0 | 41 | 40 | 1 | 0.024 | 0.0006 | 0.001 | 4 | 0.867 | 0.655 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0739 | 0 | 41 | 40 | 1 | 0.024 | 0.0006 | 0.001 | 4 | 0.868 | 0.657 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0733 | 0 | 41 | 40 | 1 | 0.022 | 0.0005 | 0.001 | 4 | 0.869 | 0.657 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0733 | 0 | 41 | 40 | 1 | 0.022 | 0.0005 | 0.001 | 4 | 0.868 | 0.657 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0821 | 0 | 44 | 43 | 1 | 0.027 | 0.0006 | 0.001 | 4 | 1.11 | 0.684 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0821 | 0 | 44 | 43 | 1 | 0.023 | 0.0005 | 0.001 | 4 | 1.11 | 0.684 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0811 | 0 | 44 | 43 | 1 | 0.022 | 0.0005 | 0.001 | 4 | 1.11 | 0.682 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0843 | 0 | 46 | 45 | 1 | 0.027 | 0.0006 | 0.001 | 4 | 1.11 | 0.687 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0866 | 0 | 49 | 48 | 1 | 0.027 | 0.0006 | 0.001 | 7 | 1.12 | 0.692 |
| `de79529` | 2026-12-20 | 3/3 | 0.0865 | 0 | 49 | 48 | 1 | 0.027 | 0.0006 | 0.001 | 7 | 1.12 | 0.692 |

### `test_ac9_005_dias_fuera_del_periodo_permitido`

| Campo | Valor |
| --- | --- |
| Salud | 75/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | dc057b4 (2026-10-04 18:47:15) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC9-005] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC9: Selección restringida a días con bloques disponibles |
| Descripción del criterio | Dentro de la vista de calendario (mensual), solamente los días que tengan bloques disponibles sean seleccionables para el solicitante. Un bloque deja de estar disponible cuando tiene una solicitud aceptada; con solo solicitudes pendientes de otros sigue disponible, para que el validador elija (US-07 AC2). Un día cuyos bloques libres ya pidió el mismo usuario no es seleccionable para él. |
| Descripción del caso de prueba | Días fuera del período permitido (garantizar que los días anteriores a la primera fecha pedible, según el desfase y el corte semanal, y los posteriores al máximo de anticipación no son seleccionables) |
| Nota | El corte semanal se fuerza con `Parametros` (`pedir_dia`/`pedir_hora`): domingo 23:59 nunca está pasado y lunes 00:00 siempre lo está. Los parámetros originales se restauran en el teardown. El corte semanal se cambia en Ejecución porque el caso compara el mismo calendario antes y después del corte; suma una escritura constante. Las fechas salen de `primera_fecha_pedible()`, así que el caso no depende del día en que corre, salvo el domingo entre las 23:59 y las 24:00, cuando el corte "aún no pasado" ya pasó.<br><br>Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De los avisos de US-10 (`2865189`), de los avisos de US-03 (`da01bef`) y de los bloques por área de US-05 (`7770bef`) vienen `consultas_db` +16, `consultas_lectura` +16, `memoria_peak_mb` +427 KB, `memoria_final_mb` +113 KB, que no son de US-02. Las etiquetas `consultas_db:sum_60`, `consultas_lectura:sum_60`, `memoria_peak_mb:sum_80`, `memoria_final_mb:sum_60` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.<br><br>Costo explicado: `consultas_lectura` +4 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.125 | 0.0739 | 0.101 | 0.0952 | 0.101 | Mediana | 0.126 | 86 |
| Verificación | 0.0001 | 0.0001 | 0.0001 | 1.0e-4 | 0.0001 | Mediana | 0.0001 | 100 |
| Consultas DB | 78 | 42 | 62 | 57.2 | 62 | Mediana | 78 | 48 |
| Lectura | 76 | 40 | 60 | 55.2 | 60 | Mediana | 76 | 47 |
| Escritura | 2 | 2 | 2 | 2 | 2 | Mediana | 2 | 100 |
| T. DB total | 0.045 | 0.018 | 0.033 | 0.0302 | 0.033 | Mediana | 0.045 | 100 |
| T. DB prom. | 0.0006 | 0.0004 | 0.0005 | 0.000511 | 0.0005 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 12 | 4 | 8 | 6.98 | ≤2 | Absoluta | 12 | 0 |
| Mem. peak | 1.44 | 0.954 | 1.06 | 1.09 | 1.06 | Mediana | 1.44 | 0 |
| Mem. final | 0.828 | 0.686 | 0.757 | 0.752 | 0.757 | Mediana | 0.828 | 67 |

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
| `dc057b4` | 2026-10-04 | 5/5 | 0.0779 | 0.0001 | 54 | 52 | 2 | 0.023 | 0.0004 | 0.001 | 8 | 1 | 0.724 |
| `23d383d` | 2026-10-04 | 5/5 | 0.0773 | 0.0001 | 54 | 52 | 2 | 0.022 | 0.0004 | 0.001 | 8 | 0.997 | 0.721 |
| `b7b9a84` | 2026-10-04 | 5/5 | 0.0775 | 0.0001 | 54 | 52 | 2 | 0.026 | 0.0005 | 0.001 | 8 | 0.997 | 0.721 |
| `78208b6` | 2026-10-05 | 5/5 | 0.0756 | 0.0001 | 42 | 40 | 2 | 0.022 | 0.0005 | 0.001 | 4 | 0.956 | 0.687 |
| `124ae67` | 2026-10-05 | 5/5 | 0.0751 | 0.0001 | 42 | 40 | 2 | 0.022 | 0.0005 | 0.001 | 4 | 0.956 | 0.687 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.0747 | 0.0001 | 42 | 40 | 2 | 0.025 | 0.0006 | 0.001 | 4 | 0.956 | 0.687 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.074 | 0.0001 | 42 | 40 | 2 | 0.022 | 0.0005 | 0.001 | 4 | 0.954 | 0.686 |
| `c199a04` | 2026-10-05 | 3/3 | 0.074 | 0.0001 | 42 | 40 | 2 | 0.022 | 0.0005 | 0.001 | 4 | 0.956 | 0.687 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0739 | 0.0001 | 42 | 40 | 2 | 0.022 | 0.0005 | 0.001 | 4 | 0.956 | 0.687 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0748 | 0.0001 | 42 | 40 | 2 | 0.018 | 0.0004 | 0.001 | 4 | 0.974 | 0.698 |
| `528b490` | 2026-10-06 | 3/3 | 0.0748 | 0.0001 | 42 | 40 | 2 | 0.018 | 0.0004 | 0.001 | 4 | 0.972 | 0.696 |
| `45106e9` | 2026-10-09 | 3/3 | 0.0748 | 0.0001 | 42 | 40 | 2 | 0.018 | 0.0004 | 0.001 | 4 | 0.973 | 0.697 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0748 | 0.0001 | 42 | 40 | 2 | 0.018 | 0.0004 | 0.001 | 4 | 0.972 | 0.696 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0748 | 0.0001 | 42 | 40 | 2 | 0.018 | 0.0004 | 0.001 | 4 | 0.974 | 0.698 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0748 | 0.0001 | 42 | 40 | 2 | 0.018 | 0.0004 | 0.001 | 4 | 0.973 | 0.696 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0748 | 0.0001 | 42 | 40 | 2 | 0.018 | 0.0004 | 0.001 | 4 | 0.972 | 0.696 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0749 | 0.0001 | 42 | 40 | 2 | 0.022 | 0.0005 | 0.001 | 4 | 0.973 | 0.696 |
| `2865189` | 2026-10-20 | 5/5 | 0.0864 | 0.0001 | 50 | 48 | 2 | 0.03 | 0.0006 | 0.001 | 8 | 1 | 0.717 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0865 | 0.0001 | 50 | 48 | 2 | 0.028 | 0.0006 | 0.001 | 8 | 1 | 0.717 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0899 | 0.0001 | 54 | 52 | 2 | 0.028 | 0.0005 | 0.001 | 8 | 1.01 | 0.724 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0979 | 0.0001 | 58 | 56 | 2 | 0.036 | 0.0006 | 0.001 | 8 | 1.05 | 0.754 |
| `29a9106` | 2026-11-02 | 5/5 | 0.101 | 0.0001 | 62 | 60 | 2 | 0.034 | 0.0005 | 0.001 | 8 | 1.05 | 0.756 |
| `48375c8` | 2026-11-02 | 3/3 | 0.101 | 0.0001 | 62 | 60 | 2 | 0.034 | 0.0005 | 0.001 | 8 | 1.06 | 0.757 |
| `b906a21` | 2026-11-02 | 3/3 | 0.101 | 0.0001 | 62 | 60 | 2 | 0.034 | 0.0005 | 0.001 | 8 | 1.06 | 0.757 |
| `b706282` | 2026-11-02 | 5/5 | 0.102 | 0.0001 | 62 | 60 | 2 | 0.031 | 0.0005 | 0.001 | 8 | 1.05 | 0.756 |
| `e61af05` | 2026-11-03 | 5/5 | 0.104 | 0.0001 | 62 | 60 | 2 | 0.037 | 0.0006 | 0.001 | 8 | 1.09 | 0.775 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.103 | 0.0001 | 62 | 60 | 2 | 0.034 | 0.0005 | 0.001 | 8 | 1.09 | 0.773 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.104 | 0.0001 | 62 | 60 | 2 | 0.033 | 0.0005 | 0.001 | 8 | 1.1 | 0.777 |
| `561bba1` | 2026-11-09 | 5/5 | 0.103 | 0.0001 | 62 | 60 | 2 | 0.032 | 0.0005 | 0.001 | 8 | 1.1 | 0.777 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.109 | 0.0001 | 66 | 64 | 2 | 0.04 | 0.0006 | 0.001 | 8 | 1.11 | 0.782 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.108 | 0.0001 | 66 | 64 | 2 | 0.034 | 0.0005 | 0.001 | 8 | 1.1 | 0.781 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.109 | 0.0001 | 66 | 64 | 2 | 0.037 | 0.0006 | 0.001 | 8 | 1.12 | 0.794 |
| `725d165` | 2026-11-10 | 3/3 | 0.108 | 0.0001 | 66 | 64 | 2 | 0.03 | 0.0005 | 0.001 | 8 | 1.12 | 0.793 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.107 | 0.0001 | 66 | 64 | 2 | 0.039 | 0.0006 | 0.001 | 8 | 1.12 | 0.792 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.106 | 0.0001 | 66 | 64 | 2 | 0.037 | 0.0006 | 0.001 | 8 | 1.12 | 0.793 |
| `50acfac` | 2026-11-23 | 3/3 | 0.106 | 0.0001 | 66 | 64 | 2 | 0.036 | 0.0005 | 0.001 | 8 | 1.12 | 0.795 |
| `63c714a` | 2026-12-10 | 5/5 | 0.106 | 0.0001 | 66 | 64 | 2 | 0.033 | 0.0005 | 0.001 | 8 | 1.12 | 0.792 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.107 | 0.0001 | 66 | 64 | 2 | 0.035 | 0.0005 | 0.001 | 8 | 1.12 | 0.793 |
| `287be7d` | 2026-12-10 | 3/3 | 0.107 | 0.0001 | 66 | 64 | 2 | 0.033 | 0.0005 | 0.001 | 8 | 1.12 | 0.794 |
| `69c938b` | 2026-12-15 | 5/5 | 0.107 | 0.0001 | 66 | 64 | 2 | 0.034 | 0.0005 | 0.001 | 8 | 1.12 | 0.794 |
| `eed76db` | 2026-12-15 | 3/3 | 0.107 | 0.0001 | 66 | 64 | 2 | 0.034 | 0.0005 | 0.001 | 8 | 1.12 | 0.792 |
| `7770bef` | 2026-12-15 | 5/5 | 0.118 | 0.0001 | 70 | 68 | 2 | 0.043 | 0.0006 | 0.001 | 8 | 1.43 | 0.82 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.118 | 0.0001 | 70 | 68 | 2 | 0.04 | 0.0006 | 0.001 | 8 | 1.43 | 0.819 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.117 | 0.0001 | 70 | 68 | 2 | 0.038 | 0.0005 | 0.001 | 8 | 1.43 | 0.819 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.123 | 0.0001 | 74 | 72 | 2 | 0.043 | 0.0006 | 0.001 | 8 | 1.44 | 0.824 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.126 | 0.0001 | 78 | 76 | 2 | 0.045 | 0.0006 | 0.001 | 12 | 1.44 | 0.828 |
| `de79529` | 2026-12-20 | 3/3 | 0.125 | 0.0001 | 78 | 76 | 2 | 0.045 | 0.0006 | 0.001 | 12 | 1.44 | 0.828 |

### `test_ac9_006_dia_con_bloques_libres_ya_pedidos_por_el_usuario`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 5f55e1f (2026-12-20 02:52:41) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC9-006] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC9: Selección restringida a días con bloques disponibles |
| Descripción del criterio | Dentro de la vista de calendario (mensual), solamente los días que tengan bloques disponibles sean seleccionables para el solicitante. Un bloque deja de estar disponible cuando tiene una solicitud aceptada; con solo solicitudes pendientes de otros sigue disponible, para que el validador elija (US-07 AC2). Un día cuyos bloques libres ya pidió el mismo usuario no es seleccionable para él. |
| Descripción del caso de prueba | Día cuyos bloques libres ya fueron pedidos por el mismo usuario (verificar que no se ofrece como seleccionable un día en el que el usuario no tiene ningún bloque nuevo que pueda pedir) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.057 | 0.0557 | 0.057 | 0.0566 | 0.057 | Mediana | 0.057 | 100 |
| Verificación | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| Consultas DB | 30 | 28 | 30 | 29.3 | 30 | Mediana | 30 | 100 |
| Lectura | 29 | 27 | 29 | 28.3 | 29 | Mediana | 29 | 100 |
| Escritura | 1 | 1 | 1 | 1 | 1 | Mediana | 1 | 100 |
| T. DB total | 0.017 | 0.017 | 0.017 | 0.0173 | 0.017 | Mediana | 0.018 | 100 |
| T. DB prom. | 0.0006 | 0.0006 | 0.0006 | 0.0006 | 0.0006 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 4 | 2 | 4 | 3.33 | ≤2 | Absoluta | 4 | 75 |
| Mem. peak | 0.778 | 0.775 | 0.778 | 0.777 | 0.778 | Mediana | 0.778 | 100 |
| Mem. final | 0.5 | 0.497 | 0.5 | 0.499 | 0.5 | Mediana | 0.5 | 100 |

#### Observaciones QA

| Prioridad | Comentario |
| --- | --- |
| Media | Defecto real en `main` (`d9c19fc`): con los 6 bloques de un día pendientes para el mismo usuario, el día sigue apareciendo seleccionable en el calendario; el panel del día muestra las 6 casillas deshabilitadas y el paso 1 rechaza la elección.<br>Causa: `obtener_dias_con_disponibilidad(year, month, area_id)` (`solicitudes/services.py`, línea 90) no recibe al usuario, así que no descuenta los bloques que él mismo ya tiene pendientes. El panel del día sí lo hace.<br>Corrección: pasar el usuario a `obtener_dias_con_disponibilidad` y descontar sus bloques pendientes con el mismo criterio que el panel del día.<br>Impacto: el usuario no registra nada indebido, pero llega a un día sin opciones. AC9 lo exige (ADR-02-05). |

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
| `78208b6` | 2026-10-05 | 0/5 | 0.037 | 0.0002 | 17 | 16 | 1 | 0.01 | 0.0006 | 0.001 | 1 | 0.538 | 0.413 |
| `124ae67` | 2026-10-05 | 0/5 | 0.0369 | 0.0002 | 17 | 16 | 1 | 0.009 | 0.0005 | 0.001 | 1 | 0.54 | 0.415 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.0368 | 0.0002 | 17 | 16 | 1 | 0.009 | 0.0005 | 0.001 | 1 | 0.54 | 0.415 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.0373 | 0.0002 | 17 | 16 | 1 | 0.013 | 0.0008 | 0.001 | 1 | 0.541 | 0.415 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0368 | 0.0002 | 17 | 16 | 1 | 0.011 | 0.0006 | 0.001 | 1 | 0.541 | 0.415 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0375 | 0.0002 | 17 | 16 | 1 | 0.012 | 0.0007 | 0.001 | 1 | 0.541 | 0.415 |
| `09db5d1` | 2026-10-06 | 0/5 | 0.0373 | 0.0002 | 17 | 16 | 1 | 0.008 | 0.0005 | 0.001 | 1 | 0.547 | 0.419 |
| `528b490` | 2026-10-06 | 0/2 | 0.0381 | 0.0002 | 17 | 16 | 1 | 0.011 | 0.0006 | 0.001 | 1 | 0.546 | 0.417 |
| `45106e9` | 2026-10-09 | 0/5 | 0.0373 | 0.0002 | 17 | 16 | 1 | 0.011 | 0.0006 | 0.001 | 1 | 0.547 | 0.419 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0375 | 0.0002 | 17 | 16 | 1 | 0.013 | 0.0008 | 0.001 | 1 | 0.547 | 0.419 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0.0373 | 0.0002 | 17 | 16 | 1 | 0.013 | 0.0008 | 0.001 | 1 | 0.547 | 0.418 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.0373 | 0.0002 | 17 | 16 | 1 | 0.01 | 0.0006 | 0.001 | 1 | 0.546 | 0.418 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.0376 | 0.0002 | 17 | 16 | 1 | 0.011 | 0.0006 | 0.001 | 1 | 0.547 | 0.419 |
| `94b675a` | 2026-10-09 | 0/5 | 0.0373 | 0.0002 | 17 | 16 | 1 | 0.01 | 0.0006 | 0.001 | 1 | 0.547 | 0.418 |
| `2865189` | 2026-10-20 | 0/5 | 0.0401 | 0.0002 | 19 | 18 | 1 | 0.011 | 0.0006 | 0.001 | 2 | 0.563 | 0.432 |
| `0036d3b` | 2026-10-30 | 0/5 | 0.0402 | 0.0002 | 19 | 18 | 1 | 0.011 | 0.0006 | 0.001 | 2 | 0.564 | 0.433 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0412 | 0.0002 | 21 | 20 | 1 | 0.011 | 0.0005 | 0.001 | 2 | 0.556 | 0.424 |
| `da01bef` | 2026-11-02 | 0/5 | 0.0442 | 0.0002 | 22 | 21 | 1 | 0.011 | 0.0005 | 0.001 | 2 | 0.579 | 0.445 |
| `29a9106` | 2026-11-02 | 0/5 | 0.0449 | 0.0002 | 23 | 22 | 1 | 0.012 | 0.0005 | 0.001 | 2 | 0.582 | 0.447 |
| `48375c8` | 2026-11-02 | 0/5 | 0.0451 | 0.0002 | 23 | 22 | 1 | 0.012 | 0.0005 | 0.001 | 2 | 0.582 | 0.447 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0448 | 0.0002 | 23 | 22 | 1 | 0.014 | 0.0006 | 0.001 | 2 | 0.582 | 0.448 |
| `b706282` | 2026-11-02 | 0/5 | 0.0454 | 0.0002 | 23 | 22 | 1 | 0.013 | 0.0006 | 0.001 | 2 | 0.583 | 0.449 |
| `e61af05` | 2026-11-03 | 0/5 | 0.0456 | 0.0002 | 23 | 22 | 1 | 0.012 | 0.0005 | 0.001 | 2 | 0.595 | 0.455 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0.0459 | 0.0002 | 23 | 22 | 1 | 0.012 | 0.0005 | 0.001 | 2 | 0.594 | 0.455 |
| `be6edc7` | 2026-11-09 | 0/5 | 0.0456 | 0.0002 | 23 | 22 | 1 | 0.012 | 0.0005 | 0.001 | 2 | 0.591 | 0.451 |
| `561bba1` | 2026-11-09 | 0/5 | 0.0458 | 0.0002 | 23 | 22 | 1 | 0.013 | 0.0006 | 0.001 | 2 | 0.593 | 0.453 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0.0494 | 0.0002 | 25 | 24 | 1 | 0.013 | 0.0005 | 0.001 | 2 | 0.62 | 0.485 |
| `72ac1e6` | 2026-11-10 | 0/5 | 0.0492 | 0.0002 | 25 | 24 | 1 | 0.015 | 0.0006 | 0.001 | 2 | 0.621 | 0.487 |
| `0190b2b` | 2026-11-10 | 0/5 | 0.0492 | 0.0002 | 25 | 24 | 1 | 0.014 | 0.0006 | 0.001 | 2 | 0.623 | 0.488 |
| `725d165` | 2026-11-10 | 0/2 | 0.0488 | 0.0002 | 25 | 24 | 1 | 0.013 | 0.0005 | 0.001 | 2 | 0.624 | 0.489 |
| `9d2b77c` | 2026-11-10 | 0/5 | 0.0497 | 0.0002 | 25 | 24 | 1 | 0.014 | 0.0006 | 0.001 | 2 | 0.624 | 0.489 |
| `fe9d8f1` | 2026-11-23 | 0/5 | 0.0494 | 0.0002 | 25 | 24 | 1 | 0.015 | 0.0006 | 0.001 | 2 | 0.626 | 0.491 |
| `50acfac` | 2026-11-23 | 0/2 | 0.0502 | 0.0002 | 25 | 24 | 1 | 0.019 | 0.0008 | 0.001 | 2 | 0.625 | 0.49 |
| `63c714a` | 2026-12-10 | 0/5 | 0.0488 | 0.0002 | 25 | 24 | 1 | 0.012 | 0.0005 | 0.001 | 2 | 0.624 | 0.489 |
| `e6f50ac` | 2026-12-10 | 0/5 | 0.0497 | 0.0002 | 25 | 24 | 1 | 0.015 | 0.0006 | 0.001 | 2 | 0.625 | 0.489 |
| `287be7d` | 2026-12-10 | 0/5 | 0.0492 | 0.0002 | 25 | 24 | 1 | 0.009 | 0.0004 | 0.001 | 2 | 0.624 | 0.489 |
| `69c938b` | 2026-12-15 | 0/5 | 0.0485 | 0.0002 | 25 | 24 | 1 | 0.014 | 0.0006 | 0.001 | 2 | 0.624 | 0.489 |
| `eed76db` | 2026-12-15 | 0/2 | 0.05 | 0.0002 | 25 | 24 | 1 | 0.017 | 0.0007 | 0.001 | 2 | 0.625 | 0.49 |
| `7770bef` | 2026-12-15 | 0/5 | 0.0543 | 0.0002 | 27 | 26 | 1 | 0.012 | 0.0004 | 0.001 | 2 | 0.773 | 0.494 |
| `d9c19fc` | 2026-12-15 | 0/5 | 0.0551 | 0.0002 | 27 | 26 | 1 | 0.017 | 0.0006 | 0.001 | 2 | 0.774 | 0.495 |
| `0ee34aa` | 2026-12-20 | 0/5 | 0.0544 | 0.0002 | 27 | 26 | 1 | 0.016 | 0.0006 | 0.001 | 2 | 0.774 | 0.495 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0557 | 0 | 28 | 27 | 1 | 0.018 | 0.0006 | 0.001 | 2 | 0.775 | 0.497 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.057 | 0 | 30 | 29 | 1 | 0.017 | 0.0006 | 0.001 | 4 | 0.778 | 0.5 |
| `de79529` | 2026-12-20 | 3/3 | 0.057 | 0 | 30 | 29 | 1 | 0.017 | 0.0006 | 0.001 | 4 | 0.778 | 0.5 |

### `test_ac9_007_cambios_de_jornada_reflejados`

| Campo | Valor |
| --- | --- |
| Salud | 77/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 8d11c4c (2026-11-02 10:55:23) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC9-007] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC9: Selección restringida a días con bloques disponibles |
| Descripción del criterio | Dentro de la vista de calendario (mensual), solamente los días que tengan bloques disponibles sean seleccionables para el solicitante. Un bloque deja de estar disponible cuando tiene una solicitud aceptada; con solo solicitudes pendientes de otros sigue disponible, para que el validador elija (US-07 AC2). Un día cuyos bloques libres ya pidió el mismo usuario no es seleccionable para él. |
| Descripción del caso de prueba | Cambios de jornada reflejados en la selección (asegurar que los bloques agregados solo para una fecha y los bloques desactivados se reflejan correctamente en los días seleccionables) |
| Nota | Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De los avisos de US-03 (`da01bef`) y de los bloques por área de US-05 (`7770bef`) vienen `consultas_db` +8, `consultas_lectura` +8, `memoria_peak_mb` +252 KB, `memoria_final_mb` +66 KB, que no son de US-02. Las etiquetas `consultas_db:sum_60`, `consultas_lectura:sum_60`, `memoria_peak_mb:sum_80`, `memoria_final_mb:sum_50` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.<br><br>Costo explicado: `consultas_lectura` +3 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0848 | 0.0607 | 0.0697 | 0.0711 | 0.0697 | Mediana | 0.0855 | 93 |
| Verificación | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| Consultas DB | 52 | 34 | 41 | 41.4 | 41 | Mediana | 52 | 46 |
| Lectura | 51 | 33 | 40 | 40.4 | 40 | Mediana | 51 | 45 |
| Escritura | 1 | 1 | 1 | 1 | 1 | Mediana | 1 | 100 |
| T. DB total | 0.029 | 0.016 | 0.021 | 0.0216 | 0.021 | Mediana | 0.032 | 100 |
| T. DB prom. | 0.0006 | 0.0004 | 0.0005 | 0.000518 | 0.0005 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 7 | 4 | 4 | 4.21 | ≤2 | Absoluta | 7 | 38 |
| Mem. peak | 1 | 0.721 | 0.785 | 0.82 | 0.785 | Mediana | 1 | 0 |
| Mem. final | 0.624 | 0.536 | 0.588 | 0.585 | 0.588 | Mediana | 0.624 | 81 |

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
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0607 | 0 | 34 | 33 | 1 | 0.016 | 0.0005 | 0.001 | 4 | 0.721 | 0.536 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0651 | 0 | 36 | 35 | 1 | 0.019 | 0.0005 | 0.001 | 4 | 0.748 | 0.559 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0661 | 0 | 38 | 37 | 1 | 0.022 | 0.0006 | 0.001 | 4 | 0.75 | 0.56 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0661 | 0 | 38 | 37 | 1 | 0.022 | 0.0006 | 0.001 | 4 | 0.752 | 0.561 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0661 | 0 | 38 | 37 | 1 | 0.022 | 0.0006 | 0.001 | 4 | 0.749 | 0.559 |
| `b706282` | 2026-11-02 | 5/5 | 0.0649 | 0 | 38 | 37 | 1 | 0.018 | 0.0005 | 0.001 | 4 | 0.751 | 0.561 |
| `e61af05` | 2026-11-03 | 5/5 | 0.0665 | 0 | 38 | 37 | 1 | 0.021 | 0.0006 | 0.001 | 4 | 0.772 | 0.571 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0664 | 0 | 38 | 37 | 1 | 0.017 | 0.0004 | 0.001 | 4 | 0.77 | 0.569 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0673 | 0 | 38 | 37 | 1 | 0.02 | 0.0005 | 0.001 | 4 | 0.771 | 0.57 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0668 | 0 | 38 | 37 | 1 | 0.02 | 0.0005 | 0.001 | 4 | 0.772 | 0.572 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0704 | 0 | 41 | 40 | 1 | 0.021 | 0.0005 | 0.001 | 4 | 0.778 | 0.581 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0699 | 0 | 41 | 40 | 1 | 0.02 | 0.0005 | 0.001 | 4 | 0.781 | 0.584 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0701 | 0 | 41 | 40 | 1 | 0.023 | 0.0006 | 0.001 | 4 | 0.786 | 0.588 |
| `725d165` | 2026-11-10 | 3/3 | 0.0701 | 0 | 41 | 40 | 1 | 0.023 | 0.0006 | 0.001 | 4 | 0.785 | 0.588 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0707 | 0 | 41 | 40 | 1 | 0.021 | 0.0005 | 0.001 | 4 | 0.786 | 0.588 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0695 | 0 | 41 | 40 | 1 | 0.017 | 0.0004 | 0.001 | 4 | 0.786 | 0.589 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0695 | 0 | 41 | 40 | 1 | 0.017 | 0.0004 | 0.001 | 4 | 0.785 | 0.588 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0703 | 0 | 41 | 40 | 1 | 0.02 | 0.0005 | 0.001 | 4 | 0.786 | 0.588 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0704 | 0 | 41 | 40 | 1 | 0.018 | 0.0004 | 0.001 | 4 | 0.785 | 0.587 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0704 | 0 | 41 | 40 | 1 | 0.018 | 0.0004 | 0.001 | 4 | 0.785 | 0.588 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0691 | 0 | 41 | 40 | 1 | 0.022 | 0.0005 | 0.001 | 4 | 0.785 | 0.587 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0691 | 0 | 41 | 40 | 1 | 0.022 | 0.0005 | 0.001 | 4 | 0.787 | 0.59 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0799 | 0 | 47 | 46 | 1 | 0.025 | 0.0005 | 0.001 | 4 | 0.993 | 0.616 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0805 | 0 | 47 | 46 | 1 | 0.025 | 0.0005 | 0.001 | 4 | 0.991 | 0.614 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0809 | 0 | 47 | 46 | 1 | 0.028 | 0.0006 | 0.001 | 4 | 0.993 | 0.616 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0826 | 0 | 49 | 48 | 1 | 0.027 | 0.0006 | 0.001 | 4 | 0.997 | 0.619 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0855 | 0 | 52 | 51 | 1 | 0.032 | 0.0006 | 0.001 | 7 | 1 | 0.624 |
| `de79529` | 2026-12-20 | 3/3 | 0.0848 | 0 | 52 | 51 | 1 | 0.029 | 0.0006 | 0.001 | 7 | 1 | 0.624 |

### `test_ac9_008_rechazo_en_servidor_de_fechas_no_seleccionables`

| Campo | Valor |
| --- | --- |
| Salud | 62/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | dc057b4 (2026-10-04 18:47:15) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC9-008] |
| Archivo de implementación | src/solicitudes/tests/test_solicitud_reserva.py |
| Criterio de aceptación | AC9: Selección restringida a días con bloques disponibles |
| Descripción del criterio | Dentro de la vista de calendario (mensual), solamente los días que tengan bloques disponibles sean seleccionables para el solicitante. Un bloque deja de estar disponible cuando tiene una solicitud aceptada; con solo solicitudes pendientes de otros sigue disponible, para que el validador elija (US-07 AC2). Un día cuyos bloques libres ya pidió el mismo usuario no es seleccionable para él. |
| Descripción del caso de prueba | Rechazo en servidor de fechas no seleccionables (impedir que mediante una dirección o un envío manipulado se consulten o soliciten bloques de un fin de semana, una fecha pasada, fuera de período, sin bloques o con formato inválido) |
| Nota | Ajuste de salud: Las páginas del asistente cargan funciones de otras historias. De los avisos de US-03 (`da01bef`) y de los bloques por área de US-05 (`7770bef`) vienen `consultas_db` +16, `consultas_lectura` +16, `memoria_peak_mb` +729 KB, `memoria_final_mb` +89 KB, que no son de US-02. Las etiquetas `consultas_db:sum_40`, `consultas_lectura:sum_40`, `memoria_peak_mb:sum_90`, `memoria_final_mb:sum_50` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes.<br><br>Costo explicado: `consultas_lectura` +15 en `d7a12ff` (la revisión del horario en cada paso del asistente, que exige AC3-011). Son costos de US-02 y no llevan ajuste: la salud tiene que mostrarlos. Parte de la revisión del horario es la repetición evitable que describe la Observación QA de AC5-001. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.201 | 0.106 | 0.148 | 0.141 | 0.148 | Mediana | 0.201 | 71 |
| Verificación | 0.0178 | 0.0167 | 0.0174 | 0.0174 | 0.0174 | Mediana | 0.0183 | 100 |
| Consultas DB | 159 | 79 | 111 | 107 | 111 | Mediana | 159 | 14 |
| Lectura | 158 | 78 | 110 | 106 | 110 | Mediana | 158 | 13 |
| Escritura | 1 | 1 | 1 | 1 | 1 | Mediana | 1 | 100 |
| T. DB total | 0.074 | 0.024 | 0.042 | 0.0454 | 0.042 | Mediana | 0.076 | 71 |
| T. DB prom. | 0.0005 | 0.0003 | 0.0004 | 0.000421 | 0.0004 | Mediana | 0.0005 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 47 | 16 | 26 | 24.4 | ≤2 | Absoluta | 47 | 0 |
| Mem. peak | 1.74 | 0.787 | 1.01 | 1.07 | 1.01 | Mediana | 1.74 | 0 |
| Mem. final | 0.831 | 0.635 | 0.738 | 0.723 | 0.738 | Mediana | 0.831 | 54 |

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
| `dc057b4` | 2026-10-04 | 5/5 | 0.106 | 0.0174 | 89 | 88 | 1 | 0.04 | 0.0004 | 0.001 | 16 | 0.79 | 0.654 |
| `23d383d` | 2026-10-04 | 5/5 | 0.107 | 0.0175 | 89 | 88 | 1 | 0.036 | 0.0004 | 0.001 | 16 | 0.787 | 0.652 |
| `b7b9a84` | 2026-10-04 | 5/5 | 0.106 | 0.0172 | 89 | 88 | 1 | 0.032 | 0.0004 | 0.001 | 16 | 0.789 | 0.653 |
| `78208b6` | 2026-10-05 | 5/5 | 0.11 | 0.0167 | 79 | 78 | 1 | 0.035 | 0.0004 | 0.001 | 19 | 0.909 | 0.639 |
| `124ae67` | 2026-10-05 | 5/5 | 0.108 | 0.0167 | 79 | 78 | 1 | 0.03 | 0.0004 | 0.001 | 19 | 0.908 | 0.638 |
| `73fdaab` | 2026-10-05 | 5/5 | 0.11 | 0.0167 | 79 | 78 | 1 | 0.036 | 0.0005 | 0.001 | 19 | 0.905 | 0.635 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.109 | 0.0168 | 79 | 78 | 1 | 0.024 | 0.0003 | 0.001 | 19 | 0.906 | 0.636 |
| `c199a04` | 2026-10-05 | 3/3 | 0.109 | 0.0168 | 79 | 78 | 1 | 0.024 | 0.0003 | 0.001 | 19 | 0.905 | 0.635 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.109 | 0.0167 | 79 | 78 | 1 | 0.024 | 0.0003 | 0.001 | 19 | 0.905 | 0.635 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.109 | 0.017 | 79 | 78 | 1 | 0.031 | 0.0004 | 0.001 | 19 | 0.921 | 0.651 |
| `528b490` | 2026-10-06 | 3/3 | 0.109 | 0.017 | 79 | 78 | 1 | 0.031 | 0.0004 | 0.001 | 19 | 0.918 | 0.648 |
| `45106e9` | 2026-10-09 | 3/3 | 0.109 | 0.017 | 79 | 78 | 1 | 0.031 | 0.0004 | 0.001 | 19 | 0.919 | 0.649 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.109 | 0.017 | 79 | 78 | 1 | 0.031 | 0.0004 | 0.001 | 19 | 0.919 | 0.649 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.109 | 0.017 | 79 | 78 | 1 | 0.031 | 0.0004 | 0.001 | 19 | 0.917 | 0.647 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.107 | 0.0169 | 79 | 78 | 1 | 0.031 | 0.0004 | 0.001 | 19 | 0.919 | 0.649 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.107 | 0.0169 | 79 | 78 | 1 | 0.031 | 0.0004 | 0.001 | 19 | 0.919 | 0.648 |
| `94b675a` | 2026-10-09 | 5/5 | 0.109 | 0.017 | 79 | 78 | 1 | 0.035 | 0.0004 | 0.001 | 19 | 0.918 | 0.648 |
| `2865189` | 2026-10-20 | 5/5 | 0.123 | 0.017 | 90 | 89 | 1 | 0.041 | 0.0005 | 0.001 | 24 | 0.954 | 0.685 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.124 | 0.017 | 90 | 89 | 1 | 0.041 | 0.0005 | 0.001 | 24 | 0.952 | 0.682 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.133 | 0.0169 | 101 | 100 | 1 | 0.042 | 0.0004 | 0.001 | 26 | 0.964 | 0.693 |
| `da01bef` | 2026-11-02 | 5/5 | 0.144 | 0.017 | 106 | 105 | 1 | 0.052 | 0.0005 | 0.001 | 26 | 1 | 0.731 |
| `29a9106` | 2026-11-02 | 5/5 | 0.148 | 0.017 | 111 | 110 | 1 | 0.042 | 0.0004 | 0.001 | 26 | 1.01 | 0.736 |
| `48375c8` | 2026-11-02 | 3/3 | 0.148 | 0.017 | 111 | 110 | 1 | 0.042 | 0.0004 | 0.001 | 26 | 1.01 | 0.738 |
| `b906a21` | 2026-11-02 | 3/3 | 0.148 | 0.017 | 111 | 110 | 1 | 0.042 | 0.0004 | 0.001 | 26 | 1.01 | 0.735 |
| `b706282` | 2026-11-02 | 5/5 | 0.149 | 0.017 | 111 | 110 | 1 | 0.047 | 0.0004 | 0.001 | 26 | 1.01 | 0.738 |
| `e61af05` | 2026-11-03 | 5/5 | 0.149 | 0.0175 | 111 | 110 | 1 | 0.057 | 0.0005 | 0.001 | 26 | 1.03 | 0.763 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.149 | 0.0175 | 111 | 110 | 1 | 0.046 | 0.0004 | 0.001 | 26 | 1.03 | 0.762 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.15 | 0.0178 | 111 | 110 | 1 | 0.053 | 0.0005 | 0.001 | 26 | 1.03 | 0.76 |
| `561bba1` | 2026-11-09 | 5/5 | 0.149 | 0.0178 | 111 | 110 | 1 | 0.054 | 0.0005 | 0.001 | 26 | 1.03 | 0.762 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.161 | 0.0179 | 126 | 125 | 1 | 0.052 | 0.0004 | 0.001 | 26 | 1.05 | 0.774 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.162 | 0.0178 | 126 | 125 | 1 | 0.051 | 0.0004 | 0.001 | 26 | 1.05 | 0.776 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.162 | 0.0183 | 126 | 125 | 1 | 0.055 | 0.0004 | 0.001 | 26 | 1.05 | 0.778 |
| `725d165` | 2026-11-10 | 3/3 | 0.162 | 0.0181 | 126 | 125 | 1 | 0.055 | 0.0004 | 0.001 | 26 | 1.06 | 0.778 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.16 | 0.0182 | 126 | 125 | 1 | 0.058 | 0.0005 | 0.001 | 26 | 1.06 | 0.777 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.158 | 0.0182 | 126 | 125 | 1 | 0.054 | 0.0004 | 0.001 | 26 | 1.06 | 0.778 |
| `50acfac` | 2026-11-23 | 3/3 | 0.158 | 0.0182 | 126 | 125 | 1 | 0.054 | 0.0004 | 0.001 | 26 | 1.06 | 0.779 |
| `63c714a` | 2026-12-10 | 5/5 | 0.16 | 0.0182 | 126 | 125 | 1 | 0.034 | 0.0003 | 0.001 | 26 | 1.06 | 0.778 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.161 | 0.0181 | 126 | 125 | 1 | 0.054 | 0.0004 | 0.001 | 26 | 1.06 | 0.778 |
| `287be7d` | 2026-12-10 | 3/3 | 0.161 | 0.0181 | 126 | 125 | 1 | 0.054 | 0.0004 | 0.001 | 26 | 1.06 | 0.778 |
| `69c938b` | 2026-12-15 | 5/5 | 0.159 | 0.0178 | 126 | 125 | 1 | 0.051 | 0.0004 | 0.001 | 26 | 1.06 | 0.776 |
| `eed76db` | 2026-12-15 | 3/3 | 0.159 | 0.0178 | 126 | 125 | 1 | 0.049 | 0.0004 | 0.001 | 26 | 1.06 | 0.777 |
| `7770bef` | 2026-12-15 | 5/5 | 0.185 | 0.0179 | 137 | 136 | 1 | 0.069 | 0.0005 | 0.001 | 30 | 1.72 | 0.806 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.184 | 0.0177 | 137 | 136 | 1 | 0.062 | 0.0005 | 0.001 | 30 | 1.72 | 0.805 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.183 | 0.018 | 137 | 136 | 1 | 0.07 | 0.0005 | 0.001 | 30 | 1.72 | 0.807 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.189 | 0.0181 | 142 | 141 | 1 | 0.068 | 0.0005 | 0.001 | 30 | 1.73 | 0.814 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.201 | 0.0179 | 159 | 158 | 1 | 0.076 | 0.0005 | 0.001 | 47 | 1.74 | 0.831 |
| `de79529` | 2026-12-20 | 3/3 | 0.201 | 0.0178 | 159 | 158 | 1 | 0.074 | 0.0005 | 0.001 | 47 | 1.74 | 0.831 |
