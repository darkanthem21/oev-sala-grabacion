# Informe de salud de métricas

| Campo | Valor |
| --- | --- |
| Historia de usuario | US-03: Notificación para confirmar la reserva solicitada |
| Último commit | de79529 |
| Criterios de aceptación | 4 |
| Fecha del último commit | 2026-12-20 02:55:57 |
| Ejecución de sus tests | 2026-12-20 19:47:15 |
| Tests incluidos | 20 |
| Commits analizados | 66 |
| Referencia de puntuación | Mediana |
| Informe generado | 20-12-2026, 9:36:39 p. m. |

---

## Resumen general de los tests

| Campo | Valor |
| --- | --- |
| Salud global | 75/100 |
| Omitidos | 0 |
| Excluidos por etiqueta | 0 |
| Sin ejecuciones | 0 |

### Consultas duplicadas (top 10)

| # | Test | Duplicadas | Score | Máx. hist. |
| --- | --- | --- | --- | --- |
| 1 | test_ac2_003_alerta_que_desaparece | 6 | 50 | 6 |
| 2 | test_ac4_004_accion_repetida_o_fuera_de_plazo | 6 | 50 | 6 |
| 3 | test_ac2_002_alerta_dentro_de_la_plataforma | 4 | 75 | 4 |
| 4 | test_ac2_004_alerta_solo_para_su_dueno | 4 | 75 | 4 |
| 5 | test_ac4_002_cancelacion_de_la_reserva | 4 | 75 | 4 |
| 6 | test_ac1_004_ejecuciones_repetidas | 3 | 88 | 3 |
| 7 | test_ac1_005_recuperacion_tras_tarea_detenida | 3 | 88 | 3 |
| 8 | test_ac1_002_reservas_fuera_del_plazo | 2 | 100 | 2 |
| 9 | test_ac4_001_confirmacion_de_la_asistencia | 2 | 100 | 2 |
| 10 | test_ac1_006_plazo_tomado_de_la_configuracion | 1 | 100 | 1 |

### Observaciones QA (top 5)

| Test | Prioridad | Comentario |
| --- | --- | --- |
| ac1_001_reservas_a_dos_dias | Alta | Defecto real en `main` (`d9c19fc`): la tarea cuenta el plazo en días corridos y no en hábiles. Con la tarea cada hora, la reserva del lunes se recuerda el sábado a las 00:05 y la del martes, el domingo, en vez del jueves anterior que pide AC1.<br>Causa: `recordar_confirmaciones` (`solicitudes/services.py`, línea 592) filtra con `fecha__lte=hoy + timedelta(days=plazo)`.<br>Corrección: calcular la fecha límite sumando `plazo` días hábiles a hoy (saltando sábados y domingos) y filtrar con esa fecha.<br>Impacto: para la reserva del lunes, el aviso y el plazo para confirmar caen en el fin de semana. Si el solicitante no confirma, la reserva cuenta como inasistencia (ADR-G-05) y alimenta las sanciones. La misma corrección resuelve AC1-006 y US-04 AC1-005. |
| ac1_006_plazo_tomado_de_la_configuracion | Alta | Defecto real en `main` (`d9c19fc`): el plazo se lee de la configuración, pero se cuenta en días corridos. Con el plazo de 4 días hábiles no se avisa la reserva del miércoles siguiente.<br>Causa: la de AC1-001, `recordar_confirmaciones` suma `timedelta(days=plazo)`.<br>Corrección: la de AC1-001, contar el plazo configurado en días hábiles.<br>Impacto: cambiar el plazo en el panel no produce el efecto que espera el administrador cuando entre medio hay un fin de semana. |
| ac3_002_botones_de_confirmar_y_cancelar | Media | Defecto real en `main` (`d9c19fc`): el correo es de texto plano (`content_subtype=plain`), sin alternativa HTML y sin los botones «Confirmar asistencia» y «Cancelar reserva»; solo trae las dos direcciones completas.<br>Causa: `notificaciones.services.avisar` envía con `send_mail` solo el texto, y `recordatorio.txt` no tiene las etiquetas de las dos acciones.<br>Corrección: enviar un correo con alternativa HTML (`EmailMultiAlternatives`) que tenga los dos botones, y conservar la versión de texto plano. Quien lo implemente escribe en el caso cómo se reconoce cada botón.<br>Impacto: las dos acciones se pueden hacer desde los enlaces del texto; lo que no se cumple es el formato que exige AC3 (ADR-03-02). Si el equipo considera los botones parte del flujo principal, sube a Alta. |
| ac1_002_reservas_fuera_del_plazo | Baja | Defecto real en `main` (`d9c19fc`): la tarea envía avisos a cualquier hora; fuera de pytest, todos salen a las 00:05. AC1 dice que la tarea corre cada hora, pero solo envía avisos desde las 08:00.<br>Causa: ni `recordar_confirmaciones` ni el comando revisan la hora, y el contenedor `tareas` corre la tarea y duerme 3600 s en un bucle (`docker-compose.yml`, líneas 47 a 53).<br>Corrección: que `recordar_confirmaciones` no envíe nada antes de las 08:00 locales.<br>Impacto: correos de madrugada; no cambia el plazo para confirmar ni pone datos en riesgo. Cuando se corrija, el caso seguirá fallando en la aserción de las 10:00 hasta que se corrija el conteo en días hábiles de AC1-001. |
| ac3_001_resumen_de_la_reserva | Baja | Defecto real en `main` (`d9c19fc`): el resumen del correo incluye el número, la fecha, el área y el horario, pero no el motivo de la reserva.<br>Causa: `recordatorio.txt` no usa `solicitud.motivo`.<br>Corrección: agregar el motivo a la plantilla. Si se agrega también la versión HTML (AC3-002), escapar el motivo en ella, porque la plantilla de texto usa `{% autoescape off %}`.<br>Impacto: el resumen es menos útil para reconocer la reserva; no cambia el flujo de confirmar o cancelar. |

### Evolución de ejecuciones por commit

| Commit | Fecha | Ejecutados |
| --- | --- | --- |
| `e940d8f` | 2026-08-31 | 20 |
| `53e9928` | 2026-09-08 | 20 |
| `f357707` | 2026-09-08 | 20 |
| `02652a7` | 2026-09-08 | 20 |
| `52134d7` | 2026-09-08 | 20 |
| `236d796` | 2026-09-08 | 20 |
| `812240f` | 2026-09-22 | 20 |
| `ee7f036` | 2026-09-22 | 20 |
| `47e7649` | 2026-09-22 | 20 |
| `435667d` | 2026-09-26 | 20 |
| `ca284f5` | 2026-09-26 | 20 |
| `7bb0010` | 2026-09-28 | 20 |
| `945a7bd` | 2026-09-28 | 20 |
| `283a6c6` | 2026-09-29 | 20 |
| `56b1819` | 2026-10-02 | 20 |
| `aacc396` | 2026-10-02 | 20 |
| `f6ba198` | 2026-10-03 | 20 |
| `c439918` | 2026-10-04 | 20 |
| `fb76168` | 2026-10-04 | 20 |
| `dc057b4` | 2026-10-04 | 20 |
| `23d383d` | 2026-10-04 | 20 |
| `b7b9a84` | 2026-10-04 | 20 |
| `78208b6` | 2026-10-05 | 20 |
| `124ae67` | 2026-10-05 | 20 |
| `73fdaab` | 2026-10-05 | 20 |
| `4ce86c7` | 2026-10-05 | 20 |
| `c199a04` | 2026-10-05 | 20 |
| `9e699cd` | 2026-10-05 | 20 |
| `09db5d1` | 2026-10-06 | 20 |
| `528b490` | 2026-10-06 | 20 |
| `45106e9` | 2026-10-09 | 20 |
| `27d62e3` | 2026-10-09 | 20 |
| `f8fdf0a` | 2026-10-09 | 20 |
| `5f0ab22` | 2026-10-09 | 20 |
| `5980ffd` | 2026-10-09 | 20 |
| `94b675a` | 2026-10-09 | 20 |
| `2865189` | 2026-10-20 | 20 |
| `0036d3b` | 2026-10-30 | 20 |
| `8d11c4c` | 2026-11-02 | 20 |
| `da01bef` | 2026-11-02 | 20 |
| `29a9106` | 2026-11-02 | 20 |
| `48375c8` | 2026-11-02 | 20 |
| `b906a21` | 2026-11-02 | 20 |
| `b706282` | 2026-11-02 | 20 |
| `e61af05` | 2026-11-03 | 20 |
| `2aa7fc9` | 2026-11-09 | 20 |
| `be6edc7` | 2026-11-09 | 20 |
| `561bba1` | 2026-11-09 | 20 |
| `d7a12ff` | 2026-11-09 | 20 |
| `72ac1e6` | 2026-11-10 | 20 |
| `0190b2b` | 2026-11-10 | 20 |
| `725d165` | 2026-11-10 | 20 |
| `9d2b77c` | 2026-11-10 | 20 |
| `fe9d8f1` | 2026-11-23 | 20 |
| `50acfac` | 2026-11-23 | 20 |
| `63c714a` | 2026-12-10 | 20 |
| `e6f50ac` | 2026-12-10 | 20 |
| `287be7d` | 2026-12-10 | 20 |
| `69c938b` | 2026-12-15 | 20 |
| `eed76db` | 2026-12-15 | 20 |
| `7770bef` | 2026-12-15 | 20 |
| `d9c19fc` | 2026-12-15 | 20 |
| `0ee34aa` | 2026-12-20 | 20 |
| `5f55e1f` | 2026-12-20 | 20 |
| `758fc2d` | 2026-12-20 | 20 |
| `de79529` | 2026-12-20 | 20 |

---

## Detalle por test

### `test_ac1_001_reservas_a_dos_dias`

| Campo | Valor |
| --- | --- |
| Salud | 0/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | - |
| Repeticiones PASSED (última ejecución) | 0/2 |
| Caso de prueba | [AC1-001] |
| Archivo de implementación | src/solicitudes/tests/test_confirmacion_de_reserva.py |
| Criterio de aceptación | AC1: Identificación diaria de las reservas por confirmar |
| Descripción del criterio | El sistema debe identificar diariamente (a una cierta hora del día) todas las reservas aprobadas cuya fechas estén a dos días. Sería una scheduled task. La distancia se cuenta en días hábiles y es el plazo de confirmación previa configurado (2 días hábiles por defecto, US-04 AC1): la reserva del lunes se avisa el jueves anterior. La tarea corre cada hora, pero solo envía avisos desde las 08:00. |
| Descripción del caso de prueba | Reservas aprobadas a dos días de su fecha (confirmar que la tarea programada identifica todas las reservas aprobadas y sin confirmar cuya fecha está a dos días hábiles, también cuando entre medio hay un fin de semana) |
| Nota | La tarea programada es el comando `recordar_confirmaciones`; en producción la corre el contenedor de tareas cada hora (docs/despliegue.md) y solo envía desde las 08:00 (ADR-03-01). La marca del recordatorio impide repetirlo. Con días corridos, la reserva del lunes se avisaría el sábado; con días hábiles se avisa el jueves. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0056 | - | - | - | - | - | - | 0 |
| Verificación | 0.0002 | - | - | - | - | - | - | 0 |
| Consultas DB | 2 | - | - | - | - | - | - | 0 |
| Lectura | 2 | - | - | - | - | - | - | 0 |
| Escritura | 0 | - | - | - | - | - | - | 0 |
| T. DB total | 0.002 | - | - | - | - | - | - | 0 |
| T. DB prom. | 0.001 | - | - | - | - | - | - | 0 |
| Consulta lenta | 0.001 | - | - | - | - | - | - | 0 |
| Duplicadas (abs.) | 0 | - | - | - | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.126 | - | - | - | - | - | - | 0 |
| Mem. final | 0.0438 | - | - | - | - | - | - | 0 |

```text
AssertionError: El jueves no se avisaron las reservas del lunes, a dos días hábiles: '2026-12-24 10:00 recordatorios enviados: 0'
```

#### Observaciones QA

| Prioridad | Comentario |
| --- | --- |
| Alta | Defecto real en `main` (`d9c19fc`): la tarea cuenta el plazo en días corridos y no en hábiles. Con la tarea cada hora, la reserva del lunes se recuerda el sábado a las 00:05 y la del martes, el domingo, en vez del jueves anterior que pide AC1.<br>Causa: `recordar_confirmaciones` (`solicitudes/services.py`, línea 592) filtra con `fecha__lte=hoy + timedelta(days=plazo)`.<br>Corrección: calcular la fecha límite sumando `plazo` días hábiles a hoy (saltando sábados y domingos) y filtrar con esa fecha.<br>Impacto: para la reserva del lunes, el aviso y el plazo para confirmar caen en el fin de semana. Si el solicitante no confirma, la reserva cuenta como inasistencia (ADR-G-05) y alimenta las sanciones. La misma corrección resuelve AC1-006 y US-04 AC1-005. |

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
| `124ae67` | 2026-10-05 | 0/5 | 0.0007 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0381 | 0.00471 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.0007 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0381 | 0.00471 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.0007 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0381 | 0.00471 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0007 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0381 | 0.00471 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0007 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0381 | 0.00471 |
| `09db5d1` | 2026-10-06 | 0/5 | 0.0007 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0381 | 0.00471 |
| `528b490` | 2026-10-06 | 0/2 | 0.0008 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0381 | 0.00471 |
| `45106e9` | 2026-10-09 | 0/5 | 0.0007 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0381 | 0.00471 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0007 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0381 | 0.00471 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0.0007 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0381 | 0.00471 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.0007 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0381 | 0.00471 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.0007 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0381 | 0.00471 |
| `94b675a` | 2026-10-09 | 0/5 | 0.0007 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0381 | 0.00471 |
| `2865189` | 2026-10-20 | 0/5 | 0.0007 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0381 | 0.00471 |
| `0036d3b` | 2026-10-30 | 0/5 | 0.0007 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0381 | 0.00471 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0007 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0381 | 0.00471 |
| `da01bef` | 2026-11-02 | 0/5 | 0.0052 | 0.0002 | 2 | 2 | 0 | 0.002 | 0.001 | 0.001 | 0 | 0.122 | 0.042 |
| `29a9106` | 2026-11-02 | 0/5 | 0.0053 | 0.0002 | 2 | 2 | 0 | 0.002 | 0.001 | 0.001 | 0 | 0.124 | 0.0431 |
| `48375c8` | 2026-11-02 | 0/5 | 0.0052 | 0.0002 | 2 | 2 | 0 | 0.002 | 0.001 | 0.001 | 0 | 0.124 | 0.0427 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0053 | 0.0002 | 2 | 2 | 0 | 0.002 | 0.001 | 0.001 | 0 | 0.124 | 0.043 |
| `b706282` | 2026-11-02 | 0/5 | 0.0053 | 0.0002 | 2 | 2 | 0 | 0.002 | 0.001 | 0.001 | 0 | 0.124 | 0.043 |
| `e61af05` | 2026-11-03 | 0/5 | 0.0052 | 0.0002 | 2 | 2 | 0 | 0.002 | 0.001 | 0.001 | 0 | 0.124 | 0.0427 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0.0053 | 0.0002 | 2 | 2 | 0 | 0.002 | 0.001 | 0.001 | 0 | 0.124 | 0.0423 |
| `be6edc7` | 2026-11-09 | 0/5 | 0.0052 | 0.0002 | 2 | 2 | 0 | 0.002 | 0.001 | 0.001 | 0 | 0.124 | 0.0424 |
| `561bba1` | 2026-11-09 | 0/5 | 0.0053 | 0.0002 | 2 | 2 | 0 | 0.002 | 0.001 | 0.001 | 0 | 0.124 | 0.0426 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0.0054 | 0.0002 | 2 | 2 | 0 | 0.002 | 0.001 | 0.001 | 0 | 0.124 | 0.0427 |
| `72ac1e6` | 2026-11-10 | 0/5 | 0.0053 | 0.0002 | 2 | 2 | 0 | 0.002 | 0.001 | 0.001 | 0 | 0.124 | 0.0428 |
| `0190b2b` | 2026-11-10 | 0/5 | 0.0054 | 0.0002 | 2 | 2 | 0 | 0.002 | 0.001 | 0.001 | 0 | 0.124 | 0.0425 |
| `725d165` | 2026-11-10 | 0/2 | 0.0054 | 0.0002 | 2 | 2 | 0 | 0.002 | 0.001 | 0.001 | 0 | 0.124 | 0.0425 |
| `9d2b77c` | 2026-11-10 | 0/5 | 0.0052 | 0.0002 | 2 | 2 | 0 | 0.002 | 0.001 | 0.001 | 0 | 0.124 | 0.0427 |
| `fe9d8f1` | 2026-11-23 | 0/5 | 0.0053 | 0.0002 | 2 | 2 | 0 | 0.002 | 0.001 | 0.001 | 0 | 0.124 | 0.0428 |
| `50acfac` | 2026-11-23 | 0/2 | 0.0055 | 0.0002 | 2 | 2 | 0 | 0.002 | 0.001 | 0.001 | 0 | 0.124 | 0.0426 |
| `63c714a` | 2026-12-10 | 0/5 | 0.0055 | 0.0002 | 2 | 2 | 0 | 0.002 | 0.001 | 0.001 | 0 | 0.124 | 0.0426 |
| `e6f50ac` | 2026-12-10 | 0/5 | 0.0053 | 0.0002 | 2 | 2 | 0 | 0.002 | 0.001 | 0.001 | 0 | 0.124 | 0.0428 |
| `287be7d` | 2026-12-10 | 0/5 | 0.0054 | 0.0002 | 2 | 2 | 0 | 0.002 | 0.001 | 0.001 | 0 | 0.124 | 0.0426 |
| `69c938b` | 2026-12-15 | 0/5 | 0.0053 | 0.0002 | 2 | 2 | 0 | 0.002 | 0.001 | 0.001 | 0 | 0.124 | 0.0428 |
| `eed76db` | 2026-12-15 | 0/2 | 0.0053 | 0.0002 | 2 | 2 | 0 | 0.002 | 0.001 | 0.001 | 0 | 0.124 | 0.0429 |
| `7770bef` | 2026-12-15 | 0/5 | 0.0053 | 0.0002 | 2 | 2 | 0 | 0.002 | 0.001 | 0.001 | 0 | 0.123 | 0.0422 |
| `d9c19fc` | 2026-12-15 | 0/5 | 0.0053 | 0.0002 | 2 | 2 | 0 | 0.002 | 0.001 | 0.001 | 0 | 0.124 | 0.0424 |
| `0ee34aa` | 2026-12-20 | 0/5 | 0.0053 | 0.0002 | 2 | 2 | 0 | 0.002 | 0.001 | 0.001 | 0 | 0.124 | 0.0427 |
| `5f55e1f` | 2026-12-20 | 0/5 | 0.0053 | 0.0002 | 2 | 2 | 0 | 0.002 | 0.001 | 0.001 | 0 | 0.124 | 0.0422 |
| `758fc2d` | 2026-12-20 | 0/5 | 0.0053 | 0.0002 | 2 | 2 | 0 | 0.002 | 0.001 | 0.001 | 0 | 0.126 | 0.0435 |
| `de79529` | 2026-12-20 | 0/2 | 0.0056 | 0.0002 | 2 | 2 | 0 | 0.002 | 0.001 | 0.001 | 0 | 0.126 | 0.0438 |

### `test_ac1_002_reservas_fuera_del_plazo`

| Campo | Valor |
| --- | --- |
| Salud | 0/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | - |
| Repeticiones PASSED (última ejecución) | 0/2 |
| Caso de prueba | [AC1-002] |
| Archivo de implementación | src/solicitudes/tests/test_confirmacion_de_reserva.py |
| Criterio de aceptación | AC1: Identificación diaria de las reservas por confirmar |
| Descripción del criterio | El sistema debe identificar diariamente (a una cierta hora del día) todas las reservas aprobadas cuya fechas estén a dos días. Sería una scheduled task. La distancia se cuenta en días hábiles y es el plazo de confirmación previa configurado (2 días hábiles por defecto, US-04 AC1): la reserva del lunes se avisa el jueves anterior. La tarea corre cada hora, pero solo envía avisos desde las 08:00. |
| Descripción del caso de prueba | Reservas fuera del plazo (verificar que no se identifican reservas cuya fecha está a más de dos días hábiles, ni las de hoy o ya pasadas, y que antes de las 08:00 no se envía ningún aviso) |
| Nota | Las reservas se crean a una distancia exacta de hoy con `bulk_create`, sin las reglas del modelo, porque la tarea solo mira la fecha. Con días corridos, el martes estaría a cinco días y el lunes a cuatro: ninguna se avisaría. La reserva del viernes está a un día con cualquier forma de contar: si se avisa a las 07:59, falta la regla de las 08:00. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0153 | - | - | - | - | - | - | 0 |
| Verificación | 0.0004 | - | - | - | - | - | - | 0 |
| Consultas DB | 6 | - | - | - | - | - | - | 0 |
| Lectura | 5 | - | - | - | - | - | - | 0 |
| Escritura | 1 | - | - | - | - | - | - | 0 |
| T. DB total | 0.006 | - | - | - | - | - | - | 0 |
| T. DB prom. | 0.001 | - | - | - | - | - | - | 0 |
| Consulta lenta | 0.002 | - | - | - | - | - | - | 0 |
| Duplicadas (abs.) | 2 | - | - | - | ≤2 | Absoluta | 2 | 100 |
| Mem. peak | 0.449 | - | - | - | - | - | - | 0 |
| Mem. final | 0.293 | - | - | - | - | - | - | 0 |

```text
AssertionError: Se enviaron avisos antes de las 08:00
```

#### Observaciones QA

| Prioridad | Comentario |
| --- | --- |
| Baja | Defecto real en `main` (`d9c19fc`): la tarea envía avisos a cualquier hora; fuera de pytest, todos salen a las 00:05. AC1 dice que la tarea corre cada hora, pero solo envía avisos desde las 08:00.<br>Causa: ni `recordar_confirmaciones` ni el comando revisan la hora, y el contenedor `tareas` corre la tarea y duerme 3600 s en un bucle (`docker-compose.yml`, líneas 47 a 53).<br>Corrección: que `recordar_confirmaciones` no envíe nada antes de las 08:00 locales.<br>Impacto: correos de madrugada; no cambia el plazo para confirmar ni pone datos en riesgo. Cuando se corrija, el caso seguirá fallando en la aserción de las 10:00 hasta que se corrija el conteo en días hábiles de AC1-001. |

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
| `124ae67` | 2026-10-05 | 0/5 | 0.0008 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0382 | 0.0037 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.0007 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0383 | 0.0038 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.0008 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0383 | 0.0038 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0008 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0382 | 0.00375 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0008 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0383 | 0.0038 |
| `09db5d1` | 2026-10-06 | 0/5 | 0.0008 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0383 | 0.0038 |
| `528b490` | 2026-10-06 | 0/2 | 0.0008 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0383 | 0.0038 |
| `45106e9` | 2026-10-09 | 0/5 | 0.0008 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0383 | 0.0038 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0008 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0383 | 0.0038 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0.0008 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0383 | 0.0038 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.0008 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0383 | 0.0038 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.0008 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0383 | 0.0038 |
| `94b675a` | 2026-10-09 | 0/5 | 0.0007 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0383 | 0.0038 |
| `2865189` | 2026-10-20 | 0/5 | 0.0008 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0383 | 0.0038 |
| `0036d3b` | 2026-10-30 | 0/5 | 0.0008 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0383 | 0.0038 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0008 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0383 | 0.0038 |
| `da01bef` | 2026-11-02 | 0/5 | 0.0148 | 0.0004 | 6 | 5 | 1 | 0.005 | 0.0008 | 0.001 | 2 | 0.447 | 0.291 |
| `29a9106` | 2026-11-02 | 0/5 | 0.015 | 0.0004 | 6 | 5 | 1 | 0.004 | 0.0007 | 0.001 | 2 | 0.448 | 0.291 |
| `48375c8` | 2026-11-02 | 0/5 | 0.0149 | 0.0004 | 6 | 5 | 1 | 0.005 | 0.0008 | 0.001 | 2 | 0.448 | 0.292 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0151 | 0.0004 | 6 | 5 | 1 | 0.006 | 0.001 | 0.002 | 2 | 0.447 | 0.291 |
| `b706282` | 2026-11-02 | 0/5 | 0.0149 | 0.0004 | 6 | 5 | 1 | 0.005 | 0.0008 | 0.001 | 2 | 0.448 | 0.291 |
| `e61af05` | 2026-11-03 | 0/5 | 0.0149 | 0.0004 | 6 | 5 | 1 | 0.005 | 0.0008 | 0.001 | 2 | 0.447 | 0.292 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0.0151 | 0.0004 | 6 | 5 | 1 | 0.006 | 0.001 | 0.002 | 2 | 0.447 | 0.291 |
| `be6edc7` | 2026-11-09 | 0/5 | 0.015 | 0.0004 | 6 | 5 | 1 | 0.005 | 0.0008 | 0.001 | 2 | 0.447 | 0.291 |
| `561bba1` | 2026-11-09 | 0/5 | 0.0151 | 0.0004 | 6 | 5 | 1 | 0.005 | 0.0008 | 0.001 | 2 | 0.448 | 0.292 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0.0152 | 0.0004 | 6 | 5 | 1 | 0.005 | 0.0008 | 0.001 | 2 | 0.448 | 0.292 |
| `72ac1e6` | 2026-11-10 | 0/5 | 0.0168 | 0.0004 | 6 | 5 | 1 | 0.005 | 0.0008 | 0.001 | 2 | 2.28 | 2.12 |
| `0190b2b` | 2026-11-10 | 0/5 | 0.0174 | 0.0004 | 6 | 5 | 1 | 0.005 | 0.0008 | 0.001 | 2 | 2.28 | 2.12 |
| `725d165` | 2026-11-10 | 0/2 | 0.0181 | 0.0004 | 6 | 5 | 1 | 0.006 | 0.001 | 0.002 | 2 | 2.28 | 2.12 |
| `9d2b77c` | 2026-11-10 | 0/5 | 0.0151 | 0.0004 | 6 | 5 | 1 | 0.004 | 0.0007 | 0.001 | 2 | 0.447 | 0.291 |
| `fe9d8f1` | 2026-11-23 | 0/5 | 0.0152 | 0.0004 | 6 | 5 | 1 | 0.005 | 0.0008 | 0.001 | 2 | 0.448 | 0.291 |
| `50acfac` | 2026-11-23 | 0/2 | 0.0156 | 0.0004 | 6 | 5 | 1 | 0.006 | 0.001 | 0.002 | 2 | 0.448 | 0.292 |
| `63c714a` | 2026-12-10 | 0/5 | 0.0152 | 0.0004 | 6 | 5 | 1 | 0.005 | 0.0008 | 0.001 | 2 | 0.447 | 0.291 |
| `e6f50ac` | 2026-12-10 | 0/5 | 0.0152 | 0.0004 | 6 | 5 | 1 | 0.005 | 0.0008 | 0.001 | 2 | 0.448 | 0.292 |
| `287be7d` | 2026-12-10 | 0/5 | 0.0152 | 0.0004 | 6 | 5 | 1 | 0.005 | 0.0008 | 0.001 | 2 | 0.447 | 0.291 |
| `69c938b` | 2026-12-15 | 0/5 | 0.015 | 0.0004 | 6 | 5 | 1 | 0.005 | 0.0008 | 0.001 | 2 | 0.448 | 0.291 |
| `eed76db` | 2026-12-15 | 0/2 | 0.0153 | 0.0004 | 6 | 5 | 1 | 0.005 | 0.0008 | 0.001 | 2 | 0.447 | 0.292 |
| `7770bef` | 2026-12-15 | 0/5 | 0.015 | 0.0004 | 6 | 5 | 1 | 0.004 | 0.0007 | 0.001 | 2 | 0.447 | 0.291 |
| `d9c19fc` | 2026-12-15 | 0/5 | 0.0151 | 0.0004 | 6 | 5 | 1 | 0.005 | 0.0008 | 0.001 | 2 | 0.446 | 0.291 |
| `0ee34aa` | 2026-12-20 | 0/5 | 0.0152 | 0.0004 | 6 | 5 | 1 | 0.004 | 0.0007 | 0.001 | 2 | 0.447 | 0.291 |
| `5f55e1f` | 2026-12-20 | 0/5 | 0.0152 | 0.0004 | 6 | 5 | 1 | 0.005 | 0.0008 | 0.002 | 2 | 0.446 | 0.29 |
| `758fc2d` | 2026-12-20 | 0/5 | 0.0153 | 0.0004 | 6 | 5 | 1 | 0.006 | 0.001 | 0.002 | 2 | 0.449 | 0.293 |
| `de79529` | 2026-12-20 | 0/2 | 0.0153 | 0.0004 | 6 | 5 | 1 | 0.006 | 0.001 | 0.002 | 2 | 0.449 | 0.293 |

### `test_ac1_003_solicitudes_que_no_corresponde_notificar`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | da01bef (2026-11-02 11:00:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC1-003] |
| Archivo de implementación | src/solicitudes/tests/test_confirmacion_de_reserva.py |
| Criterio de aceptación | AC1: Identificación diaria de las reservas por confirmar |
| Descripción del criterio | El sistema debe identificar diariamente (a una cierta hora del día) todas las reservas aprobadas cuya fechas estén a dos días. Sería una scheduled task. La distancia se cuenta en días hábiles y es el plazo de confirmación previa configurado (2 días hábiles por defecto, US-04 AC1): la reserva del lunes se avisa el jueves anterior. La tarea corre cada hora, pero solo envía avisos desde las 08:00. |
| Descripción del caso de prueba | Solicitudes que no corresponde notificar (asegurar que se excluyen las solicitudes pendientes, rechazadas o retiradas y las reservas ya confirmadas o canceladas) |
| Nota | La reserva de control prueba que la tarea corrió: sin ella, el caso pasaría también si la tarea no avisara nada. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0119 | 0.0116 | 0.0119 | 0.0121 | 0.0119 | Mediana | 0.014 | 100 |
| Verificación | 0.002 | 0.0019 | 0.0019 | 0.00195 | 0.0019 | Mediana | 0.002 | 100 |
| Consultas DB | 4 | 4 | 4 | 4 | 4 | Mediana | 4 | 100 |
| Lectura | 3 | 3 | 3 | 3 | 3 | Mediana | 3 | 100 |
| Escritura | 1 | 1 | 1 | 1 | 1 | Mediana | 1 | 100 |
| T. DB total | 0.005 | 0.003 | 0.004 | 0.004 | 0.004 | Mediana | 0.005 | 100 |
| T. DB prom. | 0.0013 | 0.0008 | 0.001 | 0.00101 | 0.001 | Mediana | 0.0013 | 100 |
| Consulta lenta | 0.002 | 0.001 | 0.001 | 0.00119 | 0.001 | Mediana | 0.002 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.431 | 0.429 | 0.43 | 0.634 | 0.43 | Mediana | 2.26 | 100 |
| Mem. final | 0.287 | 0.285 | 0.286 | 0.49 | 0.286 | Mediana | 2.12 | 100 |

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
| `124ae67` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00253 | 0.00139 |
| `73fdaab` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00253 | 0.00139 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00253 | 0.00139 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00253 | 0.00139 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00253 | 0.00139 |
| `09db5d1` | 2026-10-06 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00253 | 0.00139 |
| `528b490` | 2026-10-06 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00253 | 0.00139 |
| `45106e9` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00253 | 0.00139 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00253 | 0.00139 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00253 | 0.00139 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00253 | 0.00139 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00253 | 0.00139 |
| `94b675a` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00253 | 0.00139 |
| `2865189` | 2026-10-20 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00253 | 0.00139 |
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00253 | 0.00139 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00253 | 0.00139 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0118 | 0.002 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.429 | 0.286 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0118 | 0.0019 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.43 | 0.286 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0118 | 0.0019 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.43 | 0.286 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0118 | 0.0019 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.43 | 0.286 |
| `b706282` | 2026-11-02 | 5/5 | 0.0117 | 0.002 | 4 | 3 | 1 | 0.003 | 0.0008 | 0.001 | 0 | 0.43 | 0.286 |
| `e61af05` | 2026-11-03 | 3/3 | 0.0117 | 0.002 | 4 | 3 | 1 | 0.003 | 0.0008 | 0.001 | 0 | 0.43 | 0.286 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0119 | 0.0019 | 4 | 3 | 1 | 0.005 | 0.0013 | 0.002 | 0 | 0.43 | 0.286 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0119 | 0.0019 | 4 | 3 | 1 | 0.005 | 0.0013 | 0.002 | 0 | 0.43 | 0.287 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0118 | 0.002 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.43 | 0.286 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.012 | 0.002 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.43 | 0.286 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.014 | 0.002 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 2.26 | 2.12 |
| `0190b2b` | 2026-11-10 | 3/3 | 0.014 | 0.002 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 2.26 | 2.12 |
| `725d165` | 2026-11-10 | 3/3 | 0.0139 | 0.002 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 2.26 | 2.12 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0119 | 0.0019 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.429 | 0.286 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0118 | 0.002 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.43 | 0.286 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0118 | 0.002 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.43 | 0.286 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0121 | 0.002 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.429 | 0.285 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0121 | 0.0019 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.43 | 0.286 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0121 | 0.0019 | 4 | 3 | 1 | 0.003 | 0.0008 | 0.001 | 0 | 0.43 | 0.286 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0119 | 0.0019 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.43 | 0.286 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0117 | 0.0019 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.429 | 0.285 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0116 | 0.0019 | 4 | 3 | 1 | 0.003 | 0.0008 | 0.001 | 0 | 0.43 | 0.286 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0119 | 0.0019 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.43 | 0.286 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0119 | 0.0019 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.429 | 0.286 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.012 | 0.0019 | 4 | 3 | 1 | 0.004 | 0.001 | 0.002 | 0 | 0.429 | 0.285 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0119 | 0.002 | 4 | 3 | 1 | 0.005 | 0.0013 | 0.002 | 0 | 0.431 | 0.287 |
| `de79529` | 2026-12-20 | 3/3 | 0.0119 | 0.002 | 4 | 3 | 1 | 0.005 | 0.0013 | 0.002 | 0 | 0.431 | 0.287 |

### `test_ac1_004_ejecuciones_repetidas`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | da01bef (2026-11-02 11:00:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC1-004] |
| Archivo de implementación | src/solicitudes/tests/test_confirmacion_de_reserva.py |
| Criterio de aceptación | AC1: Identificación diaria de las reservas por confirmar |
| Descripción del criterio | El sistema debe identificar diariamente (a una cierta hora del día) todas las reservas aprobadas cuya fechas estén a dos días. Sería una scheduled task. La distancia se cuenta en días hábiles y es el plazo de confirmación previa configurado (2 días hábiles por defecto, US-04 AC1): la reserva del lunes se avisa el jueves anterior. La tarea corre cada hora, pero solo envía avisos desde las 08:00. |
| Descripción del caso de prueba | Ejecuciones repetidas de la tarea (garantizar que correr la tarea más de una vez, el mismo día o en días siguientes, no notifica dos veces la misma reserva) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0167 | 0.0165 | 0.0167 | 0.0169 | 0.0167 | Mediana | 0.019 | 100 |
| Verificación | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| Consultas DB | 8 | 8 | 8 | 8 | 8 | Mediana | 8 | 100 |
| Lectura | 7 | 7 | 7 | 7 | 7 | Mediana | 7 | 100 |
| Escritura | 1 | 1 | 1 | 1 | 1 | Mediana | 1 | 100 |
| T. DB total | 0.006 | 0.006 | 0.006 | 0.00604 | 0.006 | Mediana | 0.007 | 100 |
| T. DB prom. | 0.0008 | 0.0008 | 0.0008 | 0.000804 | 0.0008 | Mediana | 0.0009 | 100 |
| Consulta lenta | 0.002 | 0.001 | 0.001 | 0.00111 | 0.001 | Mediana | 0.002 | 100 |
| Duplicadas (abs.) | 3 | 3 | 3 | 3 | ≤2 | Absoluta | 3 | 88 |
| Mem. peak | 0.431 | 0.429 | 0.43 | 0.634 | 0.43 | Mediana | 2.26 | 100 |
| Mem. final | 0.297 | 0.296 | 0.297 | 0.5 | 0.297 | Mediana | 2.13 | 100 |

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
| `124ae67` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00126 |
| `73fdaab` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00126 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00126 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00126 |
| `9e699cd` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00126 |
| `09db5d1` | 2026-10-06 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00126 |
| `528b490` | 2026-10-06 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00126 |
| `45106e9` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00126 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00126 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00126 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00126 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00126 |
| `94b675a` | 2026-10-09 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00126 |
| `2865189` | 2026-10-20 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00126 |
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00126 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00126 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0166 | 0 | 8 | 7 | 1 | 0.006 | 0.0008 | 0.001 | 3 | 0.429 | 0.296 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0166 | 0 | 8 | 7 | 1 | 0.006 | 0.0008 | 0.001 | 3 | 0.43 | 0.297 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0166 | 0 | 8 | 7 | 1 | 0.006 | 0.0008 | 0.001 | 3 | 0.431 | 0.297 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0166 | 0 | 8 | 7 | 1 | 0.006 | 0.0008 | 0.001 | 3 | 0.43 | 0.297 |
| `b706282` | 2026-11-02 | 5/5 | 0.0165 | 0 | 8 | 7 | 1 | 0.006 | 0.0008 | 0.001 | 3 | 0.43 | 0.296 |
| `e61af05` | 2026-11-03 | 3/3 | 0.0165 | 0 | 8 | 7 | 1 | 0.006 | 0.0008 | 0.001 | 3 | 0.43 | 0.296 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0168 | 0 | 8 | 7 | 1 | 0.006 | 0.0008 | 0.001 | 3 | 0.43 | 0.296 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0168 | 0 | 8 | 7 | 1 | 0.006 | 0.0008 | 0.001 | 3 | 0.43 | 0.297 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0167 | 0 | 8 | 7 | 1 | 0.006 | 0.0008 | 0.001 | 3 | 0.43 | 0.297 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0168 | 0 | 8 | 7 | 1 | 0.006 | 0.0008 | 0.001 | 3 | 0.43 | 0.297 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.019 | 0 | 8 | 7 | 1 | 0.006 | 0.0008 | 0.001 | 3 | 2.26 | 2.13 |
| `0190b2b` | 2026-11-10 | 3/3 | 0.019 | 0 | 8 | 7 | 1 | 0.006 | 0.0008 | 0.001 | 3 | 2.26 | 2.13 |
| `725d165` | 2026-11-10 | 3/3 | 0.0189 | 0 | 8 | 7 | 1 | 0.006 | 0.0008 | 0.001 | 3 | 2.26 | 2.13 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0166 | 0 | 8 | 7 | 1 | 0.006 | 0.0008 | 0.001 | 3 | 0.43 | 0.296 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0165 | 0 | 8 | 7 | 1 | 0.006 | 0.0008 | 0.001 | 3 | 0.43 | 0.296 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0165 | 0 | 8 | 7 | 1 | 0.006 | 0.0008 | 0.001 | 3 | 0.43 | 0.296 |
| `63c714a` | 2026-12-10 | 5/5 | 0.017 | 0 | 8 | 7 | 1 | 0.006 | 0.0008 | 0.001 | 3 | 0.43 | 0.296 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.017 | 0 | 8 | 7 | 1 | 0.006 | 0.0008 | 0.001 | 3 | 0.43 | 0.296 |
| `287be7d` | 2026-12-10 | 3/3 | 0.017 | 0 | 8 | 7 | 1 | 0.006 | 0.0008 | 0.001 | 3 | 0.43 | 0.296 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0168 | 0 | 8 | 7 | 1 | 0.006 | 0.0008 | 0.001 | 3 | 0.43 | 0.297 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0165 | 0 | 8 | 7 | 1 | 0.006 | 0.0008 | 0.001 | 3 | 0.43 | 0.297 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0166 | 0 | 8 | 7 | 1 | 0.006 | 0.0008 | 0.001 | 3 | 0.43 | 0.297 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0167 | 0 | 8 | 7 | 1 | 0.006 | 0.0008 | 0.001 | 3 | 0.43 | 0.297 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0168 | 0 | 8 | 7 | 1 | 0.006 | 0.0008 | 0.001 | 3 | 0.43 | 0.297 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0167 | 0 | 8 | 7 | 1 | 0.007 | 0.0009 | 0.002 | 3 | 0.43 | 0.297 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0167 | 0 | 8 | 7 | 1 | 0.006 | 0.0008 | 0.002 | 3 | 0.432 | 0.299 |
| `de79529` | 2026-12-20 | 3/3 | 0.0167 | 0 | 8 | 7 | 1 | 0.006 | 0.0008 | 0.002 | 3 | 0.431 | 0.297 |

### `test_ac1_005_recuperacion_tras_tarea_detenida`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | da01bef (2026-11-02 11:00:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC1-005] |
| Archivo de implementación | src/solicitudes/tests/test_confirmacion_de_reserva.py |
| Criterio de aceptación | AC1: Identificación diaria de las reservas por confirmar |
| Descripción del criterio | El sistema debe identificar diariamente (a una cierta hora del día) todas las reservas aprobadas cuya fechas estén a dos días. Sería una scheduled task. La distancia se cuenta en días hábiles y es el plazo de confirmación previa configurado (2 días hábiles por defecto, US-04 AC1): la reserva del lunes se avisa el jueves anterior. La tarea corre cada hora, pero solo envía avisos desde las 08:00. |
| Descripción del caso de prueba | Recuperación tras una tarea detenida o un envío fallido (comprobar que si la tarea no corrió o un envío falló, la ejecución siguiente notifica las reservas que siguen a tiempo y no las que ya pasaron) |
| Nota | La marca de la reserva tras el envío fallido se lee en Ejecución porque la corrida siguiente la cambia. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0187 | 0.018 | 0.0183 | 0.0185 | 0.0183 | Mediana | 0.0201 | 100 |
| Verificación | 0.002 | 0.0018 | 0.0019 | 0.00194 | 0.0019 | Mediana | 0.0021 | 100 |
| Consultas DB | 8 | 8 | 8 | 8 | 8 | Mediana | 8 | 100 |
| Lectura | 7 | 7 | 7 | 7 | 7 | Mediana | 7 | 100 |
| Escritura | 1 | 1 | 1 | 1 | 1 | Mediana | 1 | 100 |
| T. DB total | 0.007 | 0.005 | 0.006 | 0.00637 | 0.006 | Mediana | 0.007 | 100 |
| T. DB prom. | 0.0009 | 0.0006 | 0.0008 | 0.00083 | 0.0008 | Mediana | 0.0009 | 100 |
| Consulta lenta | 0.002 | 0.001 | 0.001 | 0.00119 | 0.001 | Mediana | 0.002 | 100 |
| Duplicadas (abs.) | 3 | 3 | 3 | 3 | ≤2 | Absoluta | 3 | 88 |
| Mem. peak | 0.763 | 0.748 | 0.755 | 0.957 | 0.755 | Mediana | 2.59 | 100 |
| Mem. final | 0.611 | 0.596 | 0.604 | 0.806 | 0.604 | Mediana | 2.44 | 100 |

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
| `124ae67` | 2026-10-05 | 0/5 | 0.0004 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0279 | 0.00135 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.0004 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0279 | 0.00135 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.0004 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0279 | 0.00135 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0004 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0279 | 0.00135 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0004 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0279 | 0.00135 |
| `09db5d1` | 2026-10-06 | 0/5 | 0.0004 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0279 | 0.00135 |
| `528b490` | 2026-10-06 | 0/2 | 0.0004 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0279 | 0.00135 |
| `45106e9` | 2026-10-09 | 0/5 | 0.0004 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0279 | 0.00135 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0004 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0279 | 0.00135 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0.0004 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0279 | 0.00135 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.0004 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0279 | 0.00135 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.0004 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0279 | 0.00135 |
| `94b675a` | 2026-10-09 | 0/5 | 0.0004 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0279 | 0.00135 |
| `2865189` | 2026-10-20 | 0/5 | 0.0004 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0279 | 0.00135 |
| `0036d3b` | 2026-10-30 | 0/5 | 0.0004 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0279 | 0.00135 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0004 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0279 | 0.00135 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0181 | 0.0019 | 8 | 7 | 1 | 0.006 | 0.0008 | 0.001 | 3 | 0.748 | 0.597 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0181 | 0.002 | 8 | 7 | 1 | 0.006 | 0.0008 | 0.001 | 3 | 0.748 | 0.597 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0181 | 0.002 | 8 | 7 | 1 | 0.006 | 0.0008 | 0.001 | 3 | 0.748 | 0.597 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0181 | 0.0019 | 8 | 7 | 1 | 0.006 | 0.0008 | 0.001 | 3 | 0.749 | 0.598 |
| `b706282` | 2026-11-02 | 5/5 | 0.0182 | 0.002 | 8 | 7 | 1 | 0.006 | 0.0008 | 0.001 | 3 | 0.749 | 0.598 |
| `e61af05` | 2026-11-03 | 3/3 | 0.0182 | 0.002 | 8 | 7 | 1 | 0.006 | 0.0008 | 0.001 | 3 | 0.748 | 0.597 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0183 | 0.0019 | 8 | 7 | 1 | 0.007 | 0.0009 | 0.001 | 3 | 0.748 | 0.597 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0183 | 0.0019 | 8 | 7 | 1 | 0.007 | 0.0009 | 0.001 | 3 | 0.748 | 0.597 |
| `561bba1` | 2026-11-09 | 5/5 | 0.018 | 0.0019 | 8 | 7 | 1 | 0.006 | 0.0008 | 0.001 | 3 | 0.748 | 0.596 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0182 | 0.0019 | 8 | 7 | 1 | 0.007 | 0.0009 | 0.001 | 3 | 0.756 | 0.605 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0201 | 0.0019 | 8 | 7 | 1 | 0.007 | 0.0009 | 0.002 | 3 | 2.59 | 2.44 |
| `0190b2b` | 2026-11-10 | 3/3 | 0.0201 | 0.0019 | 8 | 7 | 1 | 0.007 | 0.0009 | 0.002 | 3 | 2.59 | 2.44 |
| `725d165` | 2026-11-10 | 3/3 | 0.0201 | 0.0019 | 8 | 7 | 1 | 0.007 | 0.0009 | 0.001 | 3 | 2.59 | 2.44 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0183 | 0.002 | 8 | 7 | 1 | 0.007 | 0.0009 | 0.001 | 3 | 0.755 | 0.604 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0184 | 0.002 | 8 | 7 | 1 | 0.006 | 0.0008 | 0.001 | 3 | 0.755 | 0.604 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0184 | 0.0019 | 8 | 7 | 1 | 0.006 | 0.0008 | 0.001 | 3 | 0.755 | 0.604 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0183 | 0.0019 | 8 | 7 | 1 | 0.007 | 0.0009 | 0.001 | 3 | 0.755 | 0.604 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.0183 | 0.0019 | 8 | 7 | 1 | 0.005 | 0.0006 | 0.001 | 3 | 0.755 | 0.604 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0183 | 0.0019 | 8 | 7 | 1 | 0.005 | 0.0006 | 0.001 | 3 | 0.756 | 0.604 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0181 | 0.0019 | 8 | 7 | 1 | 0.006 | 0.0008 | 0.001 | 3 | 0.756 | 0.605 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0181 | 0.0019 | 8 | 7 | 1 | 0.006 | 0.0008 | 0.001 | 3 | 0.756 | 0.604 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0185 | 0.002 | 8 | 7 | 1 | 0.007 | 0.0009 | 0.001 | 3 | 0.757 | 0.606 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0181 | 0.002 | 8 | 7 | 1 | 0.006 | 0.0008 | 0.001 | 3 | 0.757 | 0.606 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0187 | 0.002 | 8 | 7 | 1 | 0.006 | 0.0008 | 0.001 | 3 | 0.756 | 0.606 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0182 | 0.0018 | 8 | 7 | 1 | 0.007 | 0.0009 | 0.002 | 3 | 0.757 | 0.606 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0189 | 0.0021 | 8 | 7 | 1 | 0.007 | 0.0009 | 0.002 | 3 | 0.763 | 0.612 |
| `de79529` | 2026-12-20 | 3/3 | 0.0187 | 0.002 | 8 | 7 | 1 | 0.007 | 0.0009 | 0.002 | 3 | 0.763 | 0.611 |

### `test_ac1_006_plazo_tomado_de_la_configuracion`

| Campo | Valor |
| --- | --- |
| Salud | 0/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | - |
| Repeticiones PASSED (última ejecución) | 0/2 |
| Caso de prueba | [AC1-006] |
| Archivo de implementación | src/solicitudes/tests/test_confirmacion_de_reserva.py |
| Criterio de aceptación | AC1: Identificación diaria de las reservas por confirmar |
| Descripción del criterio | El sistema debe identificar diariamente (a una cierta hora del día) todas las reservas aprobadas cuya fechas estén a dos días. Sería una scheduled task. La distancia se cuenta en días hábiles y es el plazo de confirmación previa configurado (2 días hábiles por defecto, US-04 AC1): la reserva del lunes se avisa el jueves anterior. La tarea corre cada hora, pero solo envía avisos desde las 08:00. |
| Descripción del caso de prueba | Plazo tomado de la configuración (verificar que los dos días hábiles se leen del plazo de confirmación previa configurado y que cambiarlo cambia las reservas identificadas) |
| Nota | «A dos días» es el valor por defecto del plazo de confirmación previa (US-04), no una constante (ADR-G-09), y se cuenta en días hábiles (ADR-03-01): con días corridos el miércoles estaría a seis días y no se avisaría con 4. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0076 | - | - | - | - | - | - | 0 |
| Verificación | 0.0004 | - | - | - | - | - | - | 0 |
| Consultas DB | 5 | - | - | - | - | - | - | 0 |
| Lectura | 4 | - | - | - | - | - | - | 0 |
| Escritura | 1 | - | - | - | - | - | - | 0 |
| T. DB total | 0.005 | - | - | - | - | - | - | 0 |
| T. DB prom. | 0.001 | - | - | - | - | - | - | 0 |
| Consulta lenta | 0.002 | - | - | - | - | - | - | 0 |
| Duplicadas (abs.) | 1 | - | - | - | ≤2 | Absoluta | 1 | 100 |
| Mem. peak | 0.126 | - | - | - | - | - | - | 0 |
| Mem. final | 0.0444 | - | - | - | - | - | - | 0 |

```text
AssertionError: Con el plazo de 4 días hábiles no se avisó la reserva del miércoles siguiente, a 4 días hábiles
```

#### Observaciones QA

| Prioridad | Comentario |
| --- | --- |
| Alta | Defecto real en `main` (`d9c19fc`): el plazo se lee de la configuración, pero se cuenta en días corridos. Con el plazo de 4 días hábiles no se avisa la reserva del miércoles siguiente.<br>Causa: la de AC1-001, `recordar_confirmaciones` suma `timedelta(days=plazo)`.<br>Corrección: la de AC1-001, contar el plazo configurado en días hábiles.<br>Impacto: cambiar el plazo en el panel no produce el efecto que espera el administrador cuando entre medio hay un fin de semana. |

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
| `124ae67` | 2026-10-05 | 0/5 | 0.0007 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0381 | 0.00344 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.0007 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0381 | 0.00344 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.0007 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0381 | 0.00344 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0007 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0381 | 0.00344 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0007 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0381 | 0.00344 |
| `09db5d1` | 2026-10-06 | 0/5 | 0.0007 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0381 | 0.00344 |
| `528b490` | 2026-10-06 | 0/2 | 0.0008 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0381 | 0.00344 |
| `45106e9` | 2026-10-09 | 0/5 | 0.0007 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0381 | 0.00344 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0007 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0381 | 0.00344 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0.0007 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0381 | 0.00344 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.0007 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0381 | 0.00344 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.0007 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0381 | 0.00344 |
| `94b675a` | 2026-10-09 | 0/5 | 0.0007 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0381 | 0.00344 |
| `2865189` | 2026-10-20 | 0/5 | 0.0007 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0381 | 0.00344 |
| `0036d3b` | 2026-10-30 | 0/5 | 0.0007 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0381 | 0.00344 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0007 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0381 | 0.00344 |
| `da01bef` | 2026-11-02 | 0/5 | 0.007 | 0.0004 | 5 | 4 | 1 | 0.004 | 0.0008 | 0.001 | 1 | 0.121 | 0.0415 |
| `29a9106` | 2026-11-02 | 0/5 | 0.0073 | 0.0004 | 5 | 4 | 1 | 0.004 | 0.0008 | 0.001 | 1 | 0.122 | 0.0424 |
| `48375c8` | 2026-11-02 | 0/5 | 0.0073 | 0.0004 | 5 | 4 | 1 | 0.004 | 0.0008 | 0.001 | 1 | 0.122 | 0.0425 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0075 | 0.0004 | 5 | 4 | 1 | 0.004 | 0.0008 | 0.001 | 1 | 0.122 | 0.0423 |
| `b706282` | 2026-11-02 | 0/5 | 0.0074 | 0.0004 | 5 | 4 | 1 | 0.004 | 0.0008 | 0.001 | 1 | 0.123 | 0.043 |
| `e61af05` | 2026-11-03 | 0/5 | 0.0071 | 0.0004 | 5 | 4 | 1 | 0.004 | 0.0008 | 0.001 | 1 | 0.123 | 0.0431 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0.0072 | 0.0004 | 5 | 4 | 1 | 0.004 | 0.0008 | 0.001 | 1 | 0.123 | 0.0427 |
| `be6edc7` | 2026-11-09 | 0/5 | 0.0074 | 0.0004 | 5 | 4 | 1 | 0.004 | 0.0008 | 0.001 | 1 | 0.123 | 0.0431 |
| `561bba1` | 2026-11-09 | 0/5 | 0.0073 | 0.0004 | 5 | 4 | 1 | 0.004 | 0.0008 | 0.001 | 1 | 0.123 | 0.043 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0.0074 | 0.0004 | 5 | 4 | 1 | 0.004 | 0.0008 | 0.001 | 1 | 0.122 | 0.0425 |
| `72ac1e6` | 2026-11-10 | 0/5 | 0.0073 | 0.0004 | 5 | 4 | 1 | 0.004 | 0.0008 | 0.001 | 1 | 0.123 | 0.0429 |
| `0190b2b` | 2026-11-10 | 0/5 | 0.0076 | 0.0004 | 5 | 4 | 1 | 0.004 | 0.0008 | 0.001 | 1 | 0.121 | 0.0415 |
| `725d165` | 2026-11-10 | 0/2 | 0.0074 | 0.0004 | 5 | 4 | 1 | 0.004 | 0.0008 | 0.001 | 1 | 0.122 | 0.0426 |
| `9d2b77c` | 2026-11-10 | 0/5 | 0.0072 | 0.0004 | 5 | 4 | 1 | 0.004 | 0.0008 | 0.001 | 1 | 0.122 | 0.0424 |
| `fe9d8f1` | 2026-11-23 | 0/5 | 0.0073 | 0.0004 | 5 | 4 | 1 | 0.004 | 0.0008 | 0.001 | 1 | 0.122 | 0.0423 |
| `50acfac` | 2026-11-23 | 0/2 | 0.0074 | 0.0005 | 5 | 4 | 1 | 0.005 | 0.001 | 0.001 | 1 | 0.122 | 0.0424 |
| `63c714a` | 2026-12-10 | 0/5 | 0.0072 | 0.0004 | 5 | 4 | 1 | 0.004 | 0.0008 | 0.001 | 1 | 0.122 | 0.0424 |
| `e6f50ac` | 2026-12-10 | 0/5 | 0.0074 | 0.0004 | 5 | 4 | 1 | 0.004 | 0.0008 | 0.001 | 1 | 0.122 | 0.042 |
| `287be7d` | 2026-12-10 | 0/5 | 0.0073 | 0.0004 | 5 | 4 | 1 | 0.004 | 0.0008 | 0.001 | 1 | 0.123 | 0.043 |
| `69c938b` | 2026-12-15 | 0/5 | 0.0075 | 0.0004 | 5 | 4 | 1 | 0.004 | 0.0008 | 0.001 | 1 | 0.122 | 0.0424 |
| `eed76db` | 2026-12-15 | 0/2 | 0.0076 | 0.0004 | 5 | 4 | 1 | 0.004 | 0.0008 | 0.001 | 1 | 0.123 | 0.0429 |
| `7770bef` | 2026-12-15 | 0/5 | 0.0073 | 0.0004 | 5 | 4 | 1 | 0.004 | 0.0008 | 0.001 | 1 | 0.122 | 0.0424 |
| `d9c19fc` | 2026-12-15 | 0/5 | 0.0073 | 0.0004 | 5 | 4 | 1 | 0.004 | 0.0008 | 0.001 | 1 | 0.122 | 0.042 |
| `0ee34aa` | 2026-12-20 | 0/5 | 0.0073 | 0.0004 | 5 | 4 | 1 | 0.004 | 0.0008 | 0.001 | 1 | 0.122 | 0.0419 |
| `5f55e1f` | 2026-12-20 | 0/5 | 0.0075 | 0.0004 | 5 | 4 | 1 | 0.004 | 0.0008 | 0.001 | 1 | 0.122 | 0.0425 |
| `758fc2d` | 2026-12-20 | 0/5 | 0.0075 | 0.0004 | 5 | 4 | 1 | 0.004 | 0.0008 | 0.001 | 1 | 0.126 | 0.045 |
| `de79529` | 2026-12-20 | 0/2 | 0.0076 | 0.0004 | 5 | 4 | 1 | 0.005 | 0.001 | 0.002 | 1 | 0.126 | 0.0444 |

### `test_ac2_001_notificacion_por_correo`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | da01bef (2026-11-02 11:00:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC2-001] |
| Archivo de implementación | src/solicitudes/tests/test_confirmacion_de_reserva.py |
| Criterio de aceptación | AC2: Notificación por correo y en la plataforma |
| Descripción del criterio | El sistema debe enviar la notificación por correo electrónico (según la dirección de correo del usuario) y también como una alerta dentro de la plataforma web. |
| Descripción del caso de prueba | Notificación por correo electrónico (confirmar que el recordatorio se envía al correo registrado del solicitante de cada reserva, y solo a él) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.012 | 0.0116 | 0.0119 | 0.0121 | 0.0119 | Mediana | 0.014 | 100 |
| Verificación | 0 | 0 | 0.0001 | 7.8e-5 | 0.0001 | Mediana | 0.0001 | 100 |
| Consultas DB | 4 | 4 | 4 | 4 | 4 | Mediana | 4 | 100 |
| Lectura | 3 | 3 | 3 | 3 | 3 | Mediana | 3 | 100 |
| Escritura | 1 | 1 | 1 | 1 | 1 | Mediana | 1 | 100 |
| T. DB total | 0.004 | 0.003 | 0.004 | 0.00407 | 0.004 | Mediana | 0.005 | 100 |
| T. DB prom. | 0.001 | 0.0008 | 0.001 | 0.00103 | 0.001 | Mediana | 0.0013 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.00126 | 0.001 | Mediana | 0.002 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.432 | 0.429 | 0.43 | 0.634 | 0.43 | Mediana | 2.26 | 100 |
| Mem. final | 0.287 | 0.286 | 0.286 | 0.49 | 0.286 | Mediana | 2.12 | 100 |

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
| `124ae67` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00238 | 0.00124 |
| `73fdaab` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00238 | 0.00124 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00238 | 0.00124 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00238 | 0.00124 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00238 | 0.00124 |
| `09db5d1` | 2026-10-06 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00238 | 0.00124 |
| `528b490` | 2026-10-06 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00238 | 0.00124 |
| `45106e9` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00238 | 0.00124 |
| `27d62e3` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00238 | 0.00124 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00238 | 0.00124 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00238 | 0.00124 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00238 | 0.00124 |
| `94b675a` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00238 | 0.00124 |
| `2865189` | 2026-10-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00238 | 0.00124 |
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00238 | 0.00124 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00238 | 0.00124 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0118 | 0.0001 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.429 | 0.286 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0119 | 0.0001 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.431 | 0.287 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0119 | 0.0001 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.431 | 0.287 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0119 | 0.0001 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.43 | 0.286 |
| `b706282` | 2026-11-02 | 5/5 | 0.012 | 0.0001 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.43 | 0.286 |
| `e61af05` | 2026-11-03 | 3/3 | 0.012 | 0.0001 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.43 | 0.286 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.012 | 0.0001 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.43 | 0.286 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.012 | 0.0001 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.43 | 0.286 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0116 | 0.0001 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.43 | 0.286 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0121 | 0.0001 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.431 | 0.286 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.014 | 0.0001 | 4 | 3 | 1 | 0.005 | 0.0013 | 0.002 | 0 | 2.26 | 2.12 |
| `0190b2b` | 2026-11-10 | 3/3 | 0.014 | 0.0001 | 4 | 3 | 1 | 0.005 | 0.0013 | 0.002 | 0 | 2.26 | 2.12 |
| `725d165` | 2026-11-10 | 3/3 | 0.014 | 0.0001 | 4 | 3 | 1 | 0.005 | 0.0013 | 0.002 | 0 | 2.26 | 2.12 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0119 | 0 | 4 | 3 | 1 | 0.004 | 0.001 | 0.002 | 0 | 0.43 | 0.286 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0119 | 0.0001 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.43 | 0.286 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0119 | 0.0001 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.43 | 0.286 |
| `63c714a` | 2026-12-10 | 5/5 | 0.012 | 0 | 4 | 3 | 1 | 0.004 | 0.001 | 0.002 | 0 | 0.43 | 0.286 |
| `e6f50ac` | 2026-12-10 | 3/3 | 0.012 | 0 | 4 | 3 | 1 | 0.004 | 0.001 | 0.002 | 0 | 0.43 | 0.286 |
| `287be7d` | 2026-12-10 | 3/3 | 0.012 | 0 | 4 | 3 | 1 | 0.004 | 0.001 | 0.002 | 0 | 0.43 | 0.286 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0118 | 0.0001 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.43 | 0.286 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0118 | 0.0001 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.43 | 0.286 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0118 | 0.0001 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.43 | 0.286 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0118 | 0.0001 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.43 | 0.286 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0119 | 0.0001 | 4 | 3 | 1 | 0.003 | 0.0008 | 0.001 | 0 | 0.43 | 0.286 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0118 | 0.0001 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.43 | 0.287 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.012 | 0 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.431 | 0.287 |
| `de79529` | 2026-12-20 | 3/3 | 0.012 | 0 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.432 | 0.287 |

### `test_ac2_002_alerta_dentro_de_la_plataforma`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | da01bef (2026-11-02 11:00:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC2-002] |
| Archivo de implementación | src/solicitudes/tests/test_confirmacion_de_reserva.py |
| Criterio de aceptación | AC2: Notificación por correo y en la plataforma |
| Descripción del criterio | El sistema debe enviar la notificación por correo electrónico (según la dirección de correo del usuario) y también como una alerta dentro de la plataforma web. |
| Descripción del caso de prueba | Alerta dentro de la plataforma (verificar que, tras el recordatorio, el solicitante ve al ingresar una alerta con las reservas que tiene por confirmar) |
| Nota | La página Mis solicitudes (US-09) se mide con el caso, porque allí se muestran la franja y los avisos; un cambio de esa página cambia también las métricas de este caso. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0541 | 0.0523 | 0.0532 | 0.0537 | 0.0532 | Mediana | 0.0566 | 100 |
| Verificación | 0.0001 | 0 | 0.0001 | 9.6e-5 | 0.0001 | Mediana | 0.0001 | 100 |
| Consultas DB | 26 | 26 | 26 | 26 | 26 | Mediana | 26 | 100 |
| Lectura | 25 | 25 | 25 | 25 | 25 | Mediana | 25 | 100 |
| Escritura | 1 | 1 | 1 | 1 | 1 | Mediana | 1 | 100 |
| T. DB total | 0.016 | 0.013 | 0.015 | 0.0148 | 0.015 | Mediana | 0.017 | 100 |
| T. DB prom. | 0.0006 | 0.0005 | 0.0006 | 0.000567 | 0.0006 | Mediana | 0.0007 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 4 | 4 | 4 | 4 | ≤2 | Absoluta | 4 | 75 |
| Mem. peak | 0.721 | 0.692 | 0.719 | 0.985 | 0.719 | Mediana | 2.55 | 100 |
| Mem. final | 0.511 | 0.501 | 0.508 | 0.779 | 0.508 | Mediana | 2.34 | 100 |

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
| `124ae67` | 2026-10-05 | 0/5 | 0.0199 | 0 | 9 | 9 | 0 | 0.005 | 0.0006 | 0.001 | 1 | 0.303 | 0.166 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.0196 | 0 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 1 | 0.3 | 0.166 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.0197 | 0 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 1 | 0.3 | 0.166 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0197 | 0 | 8 | 8 | 0 | 0.005 | 0.0006 | 0.001 | 1 | 0.3 | 0.166 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.02 | 0 | 8 | 8 | 0 | 0.005 | 0.0006 | 0.001 | 1 | 0.3 | 0.166 |
| `09db5d1` | 2026-10-06 | 0/5 | 0.0203 | 0 | 8 | 8 | 0 | 0.005 | 0.0006 | 0.001 | 1 | 0.301 | 0.167 |
| `528b490` | 2026-10-06 | 0/2 | 0.0213 | 0 | 8 | 8 | 0 | 0.006 | 0.0008 | 0.001 | 1 | 0.301 | 0.167 |
| `45106e9` | 2026-10-09 | 0/5 | 0.0205 | 0 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 1 | 0.301 | 0.168 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0201 | 0 | 8 | 8 | 0 | 0.005 | 0.0006 | 0.001 | 1 | 0.301 | 0.167 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0.0203 | 0 | 8 | 8 | 0 | 0.005 | 0.0006 | 0.001 | 1 | 0.301 | 0.168 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.0202 | 0 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 1 | 0.301 | 0.167 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.0205 | 0 | 8 | 8 | 0 | 0.005 | 0.0006 | 0.001 | 1 | 0.301 | 0.167 |
| `94b675a` | 2026-10-09 | 0/5 | 0.02 | 0 | 8 | 8 | 0 | 0.005 | 0.0006 | 0.001 | 1 | 0.301 | 0.167 |
| `2865189` | 2026-10-20 | 0/5 | 0.022 | 0 | 9 | 9 | 0 | 0.005 | 0.0006 | 0.001 | 1 | 0.321 | 0.179 |
| `0036d3b` | 2026-10-30 | 0/5 | 0.0219 | 0 | 9 | 9 | 0 | 0.006 | 0.0007 | 0.001 | 1 | 0.321 | 0.181 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0221 | 0 | 9 | 9 | 0 | 0.006 | 0.0007 | 0.001 | 1 | 0.321 | 0.18 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0525 | 0 | 26 | 25 | 1 | 0.015 | 0.0006 | 0.001 | 4 | 0.693 | 0.501 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0529 | 0.0001 | 26 | 25 | 1 | 0.016 | 0.0006 | 0.001 | 4 | 0.694 | 0.502 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0529 | 0.0001 | 26 | 25 | 1 | 0.016 | 0.0006 | 0.001 | 4 | 0.693 | 0.501 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0523 | 0.0001 | 26 | 25 | 1 | 0.015 | 0.0006 | 0.001 | 4 | 0.692 | 0.501 |
| `b706282` | 2026-11-02 | 5/5 | 0.0526 | 0.0001 | 26 | 25 | 1 | 0.015 | 0.0006 | 0.001 | 4 | 0.693 | 0.501 |
| `e61af05` | 2026-11-03 | 5/5 | 0.0536 | 0.0001 | 26 | 25 | 1 | 0.016 | 0.0006 | 0.001 | 4 | 0.712 | 0.506 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0542 | 0.0001 | 26 | 25 | 1 | 0.017 | 0.0007 | 0.001 | 4 | 0.711 | 0.505 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0529 | 0.0001 | 26 | 25 | 1 | 0.015 | 0.0006 | 0.001 | 4 | 0.713 | 0.507 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0532 | 0.0001 | 26 | 25 | 1 | 0.016 | 0.0006 | 0.001 | 4 | 0.714 | 0.507 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0565 | 0.0001 | 26 | 25 | 1 | 0.015 | 0.0006 | 0.001 | 4 | 2.55 | 2.34 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0566 | 0.0001 | 26 | 25 | 1 | 0.015 | 0.0006 | 0.001 | 4 | 2.55 | 2.34 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0562 | 0.0001 | 26 | 25 | 1 | 0.016 | 0.0006 | 0.001 | 4 | 2.55 | 2.34 |
| `725d165` | 2026-11-10 | 3/3 | 0.0562 | 0.0001 | 26 | 25 | 1 | 0.015 | 0.0006 | 0.001 | 4 | 2.55 | 2.34 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0523 | 0.0001 | 26 | 25 | 1 | 0.013 | 0.0005 | 0.001 | 4 | 0.72 | 0.51 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0528 | 0.0001 | 26 | 25 | 1 | 0.014 | 0.0005 | 0.001 | 4 | 0.719 | 0.509 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0528 | 0.0001 | 26 | 25 | 1 | 0.014 | 0.0005 | 0.001 | 4 | 0.719 | 0.508 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0537 | 0.0001 | 26 | 25 | 1 | 0.013 | 0.0005 | 0.001 | 4 | 0.72 | 0.51 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0532 | 0.0001 | 26 | 25 | 1 | 0.013 | 0.0005 | 0.001 | 4 | 0.719 | 0.509 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0532 | 0.0001 | 26 | 25 | 1 | 0.013 | 0.0005 | 0.001 | 4 | 0.72 | 0.51 |
| `69c938b` | 2026-12-15 | 5/5 | 0.053 | 0.0001 | 26 | 25 | 1 | 0.014 | 0.0005 | 0.001 | 4 | 0.718 | 0.508 |
| `eed76db` | 2026-12-15 | 3/3 | 0.053 | 0.0001 | 26 | 25 | 1 | 0.014 | 0.0005 | 0.001 | 4 | 0.718 | 0.508 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0531 | 0.0001 | 26 | 25 | 1 | 0.013 | 0.0005 | 0.001 | 4 | 0.719 | 0.509 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0535 | 0.0001 | 26 | 25 | 1 | 0.015 | 0.0006 | 0.001 | 4 | 0.718 | 0.507 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0536 | 0.0001 | 26 | 25 | 1 | 0.014 | 0.0005 | 0.001 | 4 | 0.719 | 0.509 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0539 | 0.0001 | 26 | 25 | 1 | 0.016 | 0.0006 | 0.001 | 4 | 0.718 | 0.508 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0541 | 0.0001 | 26 | 25 | 1 | 0.016 | 0.0006 | 0.001 | 4 | 0.721 | 0.51 |
| `de79529` | 2026-12-20 | 3/3 | 0.0541 | 0.0001 | 26 | 25 | 1 | 0.016 | 0.0006 | 0.001 | 4 | 0.721 | 0.511 |

### `test_ac2_003_alerta_que_desaparece`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | da01bef (2026-11-02 11:00:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC2-003] |
| Archivo de implementación | src/solicitudes/tests/test_confirmacion_de_reserva.py |
| Criterio de aceptación | AC2: Notificación por correo y en la plataforma |
| Descripción del criterio | El sistema debe enviar la notificación por correo electrónico (según la dirección de correo del usuario) y también como una alerta dentro de la plataforma web. |
| Descripción del caso de prueba | Alerta que desaparece al resolverse (asegurar que la alerta deja de mostrarse cuando la reserva se confirma, se cancela o llega su fecha) |
| Nota | La página Mis solicitudes (US-09) se mide con el caso, porque allí se muestran la franja y los avisos; un cambio de esa página cambia también las métricas de este caso. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0848 | 0.0814 | 0.0836 | 0.0835 | 0.0836 | Mediana | 0.0861 | 100 |
| Verificación | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| Consultas DB | 48 | 48 | 48 | 48 | 48 | Mediana | 48 | 100 |
| Lectura | 46 | 46 | 46 | 46 | 46 | Mediana | 46 | 100 |
| Escritura | 2 | 2 | 2 | 2 | 2 | Mediana | 2 | 100 |
| T. DB total | 0.023 | 0.008 | 0.027 | 0.025 | 0.027 | Mediana | 0.032 | 100 |
| T. DB prom. | 0.0005 | 0.0002 | 0.0006 | 0.000533 | 0.0006 | Mediana | 0.0007 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 6 | 6 | 6 | 6 | ≤2 | Absoluta | 6 | 50 |
| Mem. peak | 0.76 | 0.714 | 0.756 | 0.815 | 0.756 | Mediana | 2.58 | 100 |
| Mem. final | 0.243 | 0.237 | 0.241 | 0.308 | 0.241 | Mediana | 2.08 | 100 |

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
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0814 | 0 | 48 | 46 | 2 | 0.029 | 0.0006 | 0.001 | 6 | 0.715 | 0.238 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0821 | 0 | 48 | 46 | 2 | 0.027 | 0.0006 | 0.001 | 6 | 0.714 | 0.237 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0821 | 0 | 48 | 46 | 2 | 0.027 | 0.0006 | 0.001 | 6 | 0.716 | 0.239 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0821 | 0 | 48 | 46 | 2 | 0.027 | 0.0006 | 0.001 | 6 | 0.715 | 0.238 |
| `b706282` | 2026-11-02 | 5/5 | 0.0821 | 0 | 48 | 46 | 2 | 0.026 | 0.0005 | 0.001 | 6 | 0.716 | 0.239 |
| `e61af05` | 2026-11-03 | 5/5 | 0.0832 | 0 | 48 | 46 | 2 | 0.032 | 0.0007 | 0.001 | 6 | 0.745 | 0.241 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0832 | 0 | 48 | 46 | 2 | 0.027 | 0.0006 | 0.001 | 6 | 0.746 | 0.242 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0841 | 0 | 48 | 46 | 2 | 0.027 | 0.0006 | 0.001 | 6 | 0.749 | 0.242 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0834 | 0 | 48 | 46 | 2 | 0.028 | 0.0006 | 0.001 | 6 | 0.745 | 0.239 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0861 | 0 | 48 | 46 | 2 | 0.03 | 0.0006 | 0.001 | 6 | 2.58 | 2.08 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0828 | 0 | 48 | 46 | 2 | 0.026 | 0.0005 | 0.001 | 6 | 0.747 | 0.24 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0838 | 0 | 48 | 46 | 2 | 0.026 | 0.0005 | 0.001 | 6 | 0.757 | 0.241 |
| `725d165` | 2026-11-10 | 3/3 | 0.0838 | 0 | 48 | 46 | 2 | 0.026 | 0.0005 | 0.001 | 6 | 0.758 | 0.242 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0836 | 0 | 48 | 46 | 2 | 0.025 | 0.0005 | 0.001 | 6 | 0.757 | 0.241 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0838 | 0 | 48 | 46 | 2 | 0.008 | 0.0002 | 0.001 | 6 | 0.755 | 0.24 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0838 | 0 | 48 | 46 | 2 | 0.008 | 0.0002 | 0.001 | 6 | 0.756 | 0.24 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0833 | 0 | 48 | 46 | 2 | 0.027 | 0.0006 | 0.001 | 6 | 0.757 | 0.241 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0844 | 0 | 48 | 46 | 2 | 0.028 | 0.0006 | 0.001 | 6 | 0.757 | 0.241 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0844 | 0 | 48 | 46 | 2 | 0.028 | 0.0006 | 0.001 | 6 | 0.757 | 0.241 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0827 | 0 | 48 | 46 | 2 | 0.022 | 0.0005 | 0.001 | 6 | 0.756 | 0.24 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0827 | 0 | 48 | 46 | 2 | 0.022 | 0.0005 | 0.001 | 6 | 0.756 | 0.24 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0838 | 0 | 48 | 46 | 2 | 0.027 | 0.0006 | 0.001 | 6 | 0.756 | 0.24 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0842 | 0 | 48 | 46 | 2 | 0.027 | 0.0006 | 0.001 | 6 | 0.756 | 0.24 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0843 | 0 | 48 | 46 | 2 | 0.023 | 0.0005 | 0.001 | 6 | 0.757 | 0.241 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0836 | 0 | 48 | 46 | 2 | 0.026 | 0.0005 | 0.001 | 6 | 0.757 | 0.241 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0848 | 0 | 48 | 46 | 2 | 0.023 | 0.0005 | 0.001 | 6 | 0.759 | 0.243 |
| `de79529` | 2026-12-20 | 3/3 | 0.0848 | 0 | 48 | 46 | 2 | 0.023 | 0.0005 | 0.001 | 6 | 0.76 | 0.243 |

### `test_ac2_004_alerta_solo_para_su_dueno`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | da01bef (2026-11-02 11:00:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC2-004] |
| Archivo de implementación | src/solicitudes/tests/test_confirmacion_de_reserva.py |
| Criterio de aceptación | AC2: Notificación por correo y en la plataforma |
| Descripción del criterio | El sistema debe enviar la notificación por correo electrónico (según la dirección de correo del usuario) y también como una alerta dentro de la plataforma web. |
| Descripción del caso de prueba | Alerta visible solo para su dueño (comprobar que la alerta de una reserva no se muestra a otros usuarios) |
| Nota | La página Mis solicitudes (US-09) se mide con el caso, porque allí se muestran la franja y los avisos; un cambio de esa página cambia también las métricas de este caso. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0391 | 0.0378 | 0.0388 | 0.0388 | 0.0388 | Mediana | 0.0403 | 100 |
| Verificación | 0 | 0 | 0 | 7.4e-6 | 0 | Mediana | 0.0001 | 100 |
| Consultas DB | 20 | 20 | 20 | 20 | 20 | Mediana | 20 | 100 |
| Lectura | 20 | 20 | 20 | 20 | 20 | Mediana | 20 | 100 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.009 | 0.006 | 0.011 | 0.0103 | 0.011 | Mediana | 0.012 | 100 |
| T. DB prom. | 0.0005 | 0.0003 | 0.0005 | 0.000496 | 0.0005 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 4 | 4 | 4 | 4 | ≤2 | Absoluta | 4 | 75 |
| Mem. peak | 0.405 | 0.377 | 0.404 | 0.467 | 0.404 | Mediana | 2.23 | 100 |
| Mem. final | 0.222 | 0.212 | 0.221 | 0.288 | 0.221 | Mediana | 2.05 | 100 |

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
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0379 | 0 | 20 | 20 | 0 | 0.012 | 0.0006 | 0.001 | 4 | 0.379 | 0.215 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0378 | 0 | 20 | 20 | 0 | 0.011 | 0.0005 | 0.001 | 4 | 0.378 | 0.213 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0378 | 0 | 20 | 20 | 0 | 0.011 | 0.0005 | 0.001 | 4 | 0.377 | 0.212 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0378 | 0 | 20 | 20 | 0 | 0.011 | 0.0005 | 0.001 | 4 | 0.378 | 0.213 |
| `b706282` | 2026-11-02 | 5/5 | 0.0379 | 0.0001 | 20 | 20 | 0 | 0.012 | 0.0006 | 0.001 | 4 | 0.379 | 0.214 |
| `e61af05` | 2026-11-03 | 5/5 | 0.0389 | 0 | 20 | 20 | 0 | 0.01 | 0.0005 | 0.001 | 4 | 0.398 | 0.219 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0387 | 0 | 20 | 20 | 0 | 0.012 | 0.0006 | 0.001 | 4 | 0.397 | 0.219 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0379 | 0 | 20 | 20 | 0 | 0.011 | 0.0005 | 0.001 | 4 | 0.401 | 0.221 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0388 | 0 | 20 | 20 | 0 | 0.012 | 0.0006 | 0.001 | 4 | 0.398 | 0.218 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0403 | 0 | 20 | 20 | 0 | 0.01 | 0.0005 | 0.001 | 4 | 2.23 | 2.05 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0388 | 0.0001 | 20 | 20 | 0 | 0.01 | 0.0005 | 0.001 | 4 | 0.4 | 0.22 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0391 | 0 | 20 | 20 | 0 | 0.011 | 0.0005 | 0.001 | 4 | 0.405 | 0.222 |
| `725d165` | 2026-11-10 | 3/3 | 0.0391 | 0 | 20 | 20 | 0 | 0.011 | 0.0005 | 0.001 | 4 | 0.405 | 0.222 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0393 | 0 | 20 | 20 | 0 | 0.011 | 0.0005 | 0.001 | 4 | 0.405 | 0.222 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0387 | 0 | 20 | 20 | 0 | 0.01 | 0.0005 | 0.001 | 4 | 0.405 | 0.222 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0387 | 0 | 20 | 20 | 0 | 0.01 | 0.0005 | 0.001 | 4 | 0.405 | 0.221 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0395 | 0 | 20 | 20 | 0 | 0.011 | 0.0005 | 0.001 | 4 | 0.404 | 0.221 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.039 | 0 | 20 | 20 | 0 | 0.006 | 0.0003 | 0.001 | 4 | 0.404 | 0.221 |
| `287be7d` | 2026-12-10 | 3/3 | 0.039 | 0 | 20 | 20 | 0 | 0.006 | 0.0003 | 0.001 | 4 | 0.404 | 0.221 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0385 | 0 | 20 | 20 | 0 | 0.01 | 0.0005 | 0.001 | 4 | 0.404 | 0.221 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0385 | 0 | 20 | 20 | 0 | 0.01 | 0.0005 | 0.001 | 4 | 0.404 | 0.221 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0394 | 0 | 20 | 20 | 0 | 0.011 | 0.0005 | 0.001 | 4 | 0.406 | 0.223 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0391 | 0 | 20 | 20 | 0 | 0.008 | 0.0004 | 0.001 | 4 | 0.406 | 0.223 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0392 | 0 | 20 | 20 | 0 | 0.011 | 0.0005 | 0.001 | 4 | 0.406 | 0.223 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0387 | 0 | 20 | 20 | 0 | 0.011 | 0.0005 | 0.001 | 4 | 0.405 | 0.222 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0391 | 0 | 20 | 20 | 0 | 0.009 | 0.0005 | 0.001 | 4 | 0.405 | 0.222 |
| `de79529` | 2026-12-20 | 3/3 | 0.0391 | 0 | 20 | 20 | 0 | 0.009 | 0.0005 | 0.001 | 4 | 0.405 | 0.222 |

### `test_ac3_001_resumen_de_la_reserva`

| Campo | Valor |
| --- | --- |
| Salud | 0/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | - |
| Repeticiones PASSED (última ejecución) | 0/2 |
| Caso de prueba | [AC3-001] |
| Archivo de implementación | src/solicitudes/tests/test_confirmacion_de_reserva.py |
| Criterio de aceptación | AC3: Contenido y acciones del mensaje |
| Descripción del criterio | El mensaje debe incluir: un resumen de la reserva, un botón "Confirmar asistencia" y otro botón "Cancelar reserva". Los botones deben ser funcionales, conducir a la plataforma y gatillar la acción. El correo va en HTML con los dos botones y conserva una versión de texto plano. Cada botón abre la reserva en la plataforma y la acción se completa con un segundo clic, para que un antivirus o la vista previa del correo no la gatillen solos. |
| Descripción del caso de prueba | Resumen de la reserva en el mensaje (garantizar que el mensaje incluye la fecha, el horario, el área y el motivo de la reserva) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0122 | - | - | - | - | - | - | 0 |
| Verificación | 0.0003 | - | - | - | - | - | - | 0 |
| Consultas DB | 4 | - | - | - | - | - | - | 0 |
| Lectura | 3 | - | - | - | - | - | - | 0 |
| Escritura | 1 | - | - | - | - | - | - | 0 |
| T. DB total | 0.005 | - | - | - | - | - | - | 0 |
| T. DB prom. | 0.0013 | - | - | - | - | - | - | 0 |
| Consulta lenta | 0.002 | - | - | - | - | - | - | 0 |
| Duplicadas (abs.) | 0 | - | - | - | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.431 | - | - | - | - | - | - | 0 |
| Mem. final | 0.287 | - | - | - | - | - | - | 0 |

```text
AssertionError: El resumen del correo no incluye el motivo
```

#### Observaciones QA

| Prioridad | Comentario |
| --- | --- |
| Baja | Defecto real en `main` (`d9c19fc`): el resumen del correo incluye el número, la fecha, el área y el horario, pero no el motivo de la reserva.<br>Causa: `recordatorio.txt` no usa `solicitud.motivo`.<br>Corrección: agregar el motivo a la plantilla. Si se agrega también la versión HTML (AC3-002), escapar el motivo en ella, porque la plantilla de texto usa `{% autoescape off %}`.<br>Impacto: el resumen es menos útil para reconocer la reserva; no cambia el flujo de confirmar o cancelar. |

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
| `124ae67` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00127 |
| `73fdaab` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00127 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00127 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00127 |
| `9e699cd` | 2026-10-05 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00127 |
| `09db5d1` | 2026-10-06 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00127 |
| `528b490` | 2026-10-06 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00127 |
| `45106e9` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00127 |
| `27d62e3` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00127 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00127 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00127 |
| `5980ffd` | 2026-10-09 | 0/2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00127 |
| `94b675a` | 2026-10-09 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00127 |
| `2865189` | 2026-10-20 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00127 |
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00127 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00241 | 0.00127 |
| `da01bef` | 2026-11-02 | 0/5 | 0.0117 | 0.0003 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.429 | 0.285 |
| `29a9106` | 2026-11-02 | 0/5 | 0.0118 | 0.0004 | 4 | 3 | 1 | 0.003 | 0.0008 | 0.001 | 0 | 0.43 | 0.286 |
| `48375c8` | 2026-11-02 | 0/5 | 0.0116 | 0.0003 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.431 | 0.287 |
| `b906a21` | 2026-11-02 | 0/2 | 0.012 | 0.0003 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.431 | 0.287 |
| `b706282` | 2026-11-02 | 0/5 | 0.0118 | 0.0003 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.43 | 0.286 |
| `e61af05` | 2026-11-03 | 0/5 | 0.0118 | 0.0003 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.43 | 0.286 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0.0119 | 0.0003 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.43 | 0.286 |
| `be6edc7` | 2026-11-09 | 0/5 | 0.0118 | 0.0003 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.43 | 0.286 |
| `561bba1` | 2026-11-09 | 0/5 | 0.0118 | 0.0003 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.43 | 0.286 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0.0119 | 0.0004 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.43 | 0.286 |
| `72ac1e6` | 2026-11-10 | 0/5 | 0.0139 | 0.0003 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 2.26 | 2.12 |
| `0190b2b` | 2026-11-10 | 0/5 | 0.0141 | 0.0003 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 2.26 | 2.12 |
| `725d165` | 2026-11-10 | 0/2 | 0.0145 | 0.0004 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 2.26 | 2.12 |
| `9d2b77c` | 2026-11-10 | 0/5 | 0.0118 | 0.0003 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.43 | 0.286 |
| `fe9d8f1` | 2026-11-23 | 0/5 | 0.0119 | 0.0003 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.43 | 0.286 |
| `50acfac` | 2026-11-23 | 0/2 | 0.012 | 0.0004 | 4 | 3 | 1 | 0.005 | 0.0013 | 0.002 | 0 | 0.43 | 0.286 |
| `63c714a` | 2026-12-10 | 0/5 | 0.012 | 0.0003 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.43 | 0.286 |
| `e6f50ac` | 2026-12-10 | 0/5 | 0.0119 | 0.0003 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.43 | 0.286 |
| `287be7d` | 2026-12-10 | 0/5 | 0.012 | 0.0003 | 4 | 3 | 1 | 0.005 | 0.0013 | 0.002 | 0 | 0.43 | 0.286 |
| `69c938b` | 2026-12-15 | 0/5 | 0.0119 | 0.0003 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.43 | 0.286 |
| `eed76db` | 2026-12-15 | 0/2 | 0.0123 | 0.0003 | 4 | 3 | 1 | 0.005 | 0.0013 | 0.002 | 0 | 0.43 | 0.286 |
| `7770bef` | 2026-12-15 | 0/5 | 0.012 | 0.0003 | 4 | 3 | 1 | 0.004 | 0.001 | 0.002 | 0 | 0.43 | 0.286 |
| `d9c19fc` | 2026-12-15 | 0/5 | 0.0123 | 0.0003 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.43 | 0.286 |
| `0ee34aa` | 2026-12-20 | 0/5 | 0.0119 | 0.0004 | 4 | 3 | 1 | 0.004 | 0.001 | 0.002 | 0 | 0.43 | 0.286 |
| `5f55e1f` | 2026-12-20 | 0/5 | 0.0119 | 0.0004 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.43 | 0.286 |
| `758fc2d` | 2026-12-20 | 0/5 | 0.012 | 0.0003 | 4 | 3 | 1 | 0.005 | 0.0013 | 0.002 | 0 | 0.432 | 0.288 |
| `de79529` | 2026-12-20 | 0/2 | 0.0122 | 0.0003 | 4 | 3 | 1 | 0.005 | 0.0013 | 0.002 | 0 | 0.431 | 0.287 |

### `test_ac3_002_botones_de_confirmar_y_cancelar`

| Campo | Valor |
| --- | --- |
| Salud | 0/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | - |
| Repeticiones PASSED (última ejecución) | 0/2 |
| Caso de prueba | [AC3-002] |
| Archivo de implementación | src/solicitudes/tests/test_confirmacion_de_reserva.py |
| Criterio de aceptación | AC3: Contenido y acciones del mensaje |
| Descripción del criterio | El mensaje debe incluir: un resumen de la reserva, un botón "Confirmar asistencia" y otro botón "Cancelar reserva". Los botones deben ser funcionales, conducir a la plataforma y gatillar la acción. El correo va en HTML con los dos botones y conserva una versión de texto plano. Cada botón abre la reserva en la plataforma y la acción se completa con un segundo clic, para que un antivirus o la vista previa del correo no la gatillen solos. |
| Descripción del caso de prueba | Botones «Confirmar asistencia» y «Cancelar reserva» (verificar que el mensaje incluye ambos botones, con direcciones completas de la plataforma que llevan a la acción de esa reserva) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0136 | - | - | - | - | - | - | 0 |
| Verificación | 0.0004 | - | - | - | - | - | - | 0 |
| Consultas DB | 4 | - | - | - | - | - | - | 0 |
| Lectura | 3 | - | - | - | - | - | - | 0 |
| Escritura | 1 | - | - | - | - | - | - | 0 |
| T. DB total | 0.004 | - | - | - | - | - | - | 0 |
| T. DB prom. | 0.001 | - | - | - | - | - | - | 0 |
| Consulta lenta | 0.001 | - | - | - | - | - | - | 0 |
| Duplicadas (abs.) | 0 | - | - | - | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.457 | - | - | - | - | - | - | 0 |
| Mem. final | 0.295 | - | - | - | - | - | - | 0 |

```text
AssertionError: El correo no ofrece el botón «Confirmar asistencia»
```

#### Observaciones QA

| Prioridad | Comentario |
| --- | --- |
| Media | Defecto real en `main` (`d9c19fc`): el correo es de texto plano (`content_subtype=plain`), sin alternativa HTML y sin los botones «Confirmar asistencia» y «Cancelar reserva»; solo trae las dos direcciones completas.<br>Causa: `notificaciones.services.avisar` envía con `send_mail` solo el texto, y `recordatorio.txt` no tiene las etiquetas de las dos acciones.<br>Corrección: enviar un correo con alternativa HTML (`EmailMultiAlternatives`) que tenga los dos botones, y conservar la versión de texto plano. Quien lo implemente escribe en el caso cómo se reconoce cada botón.<br>Impacto: las dos acciones se pueden hacer desde los enlaces del texto; lo que no se cumple es el formato que exige AC3 (ADR-03-02). Si el equipo considera los botones parte del flujo principal, sube a Alta. |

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
| `124ae67` | 2026-10-05 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0035 | 0.00237 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0035 | 0.00237 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0035 | 0.00237 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0035 | 0.00237 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0035 | 0.00237 |
| `09db5d1` | 2026-10-06 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0035 | 0.00237 |
| `528b490` | 2026-10-06 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0035 | 0.00237 |
| `45106e9` | 2026-10-09 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0035 | 0.00237 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0035 | 0.00237 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0035 | 0.00237 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0035 | 0.00237 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0035 | 0.00237 |
| `94b675a` | 2026-10-09 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0035 | 0.00237 |
| `2865189` | 2026-10-20 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0035 | 0.00237 |
| `0036d3b` | 2026-10-30 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0035 | 0.00237 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0035 | 0.00237 |
| `da01bef` | 2026-11-02 | 0/5 | 0.0131 | 0.0003 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.455 | 0.294 |
| `29a9106` | 2026-11-02 | 0/5 | 0.0131 | 0.0003 | 4 | 3 | 1 | 0.003 | 0.0008 | 0.001 | 0 | 0.456 | 0.294 |
| `48375c8` | 2026-11-02 | 0/5 | 0.0131 | 0.0003 | 4 | 3 | 1 | 0.003 | 0.0008 | 0.001 | 0 | 0.455 | 0.294 |
| `b906a21` | 2026-11-02 | 0/2 | 0.0133 | 0.0003 | 4 | 3 | 1 | 0.003 | 0.0008 | 0.001 | 0 | 0.455 | 0.294 |
| `b706282` | 2026-11-02 | 0/5 | 0.013 | 0.0003 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.456 | 0.295 |
| `e61af05` | 2026-11-03 | 0/5 | 0.0131 | 0.0003 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.455 | 0.294 |
| `2aa7fc9` | 2026-11-09 | 0/5 | 0.0132 | 0.0003 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.456 | 0.295 |
| `be6edc7` | 2026-11-09 | 0/5 | 0.0133 | 0.0003 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.456 | 0.294 |
| `561bba1` | 2026-11-09 | 0/5 | 0.0131 | 0.0003 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.456 | 0.294 |
| `d7a12ff` | 2026-11-09 | 0/5 | 0.0132 | 0.0003 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.456 | 0.294 |
| `72ac1e6` | 2026-11-10 | 0/5 | 0.0153 | 0.0003 | 4 | 3 | 1 | 0.003 | 0.0008 | 0.001 | 0 | 2.29 | 2.13 |
| `0190b2b` | 2026-11-10 | 0/5 | 0.0153 | 0.0003 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 2.29 | 2.13 |
| `725d165` | 2026-11-10 | 0/2 | 0.0156 | 0.0003 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 2.29 | 2.13 |
| `9d2b77c` | 2026-11-10 | 0/5 | 0.0133 | 0.0003 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.456 | 0.294 |
| `fe9d8f1` | 2026-11-23 | 0/5 | 0.0133 | 0.0003 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.456 | 0.294 |
| `50acfac` | 2026-11-23 | 0/2 | 0.0133 | 0.0004 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.455 | 0.294 |
| `63c714a` | 2026-12-10 | 0/5 | 0.0133 | 0.0003 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.456 | 0.294 |
| `e6f50ac` | 2026-12-10 | 0/5 | 0.0132 | 0.0003 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.455 | 0.294 |
| `287be7d` | 2026-12-10 | 0/5 | 0.0133 | 0.0003 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.456 | 0.294 |
| `69c938b` | 2026-12-15 | 0/5 | 0.0133 | 0.0003 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.456 | 0.294 |
| `eed76db` | 2026-12-15 | 0/2 | 0.0136 | 0.0003 | 4 | 3 | 1 | 0.005 | 0.0013 | 0.002 | 0 | 0.456 | 0.294 |
| `7770bef` | 2026-12-15 | 0/5 | 0.0132 | 0.0003 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.456 | 0.294 |
| `d9c19fc` | 2026-12-15 | 0/5 | 0.0131 | 0.0003 | 4 | 3 | 1 | 0.003 | 0.0008 | 0.001 | 0 | 0.456 | 0.295 |
| `0ee34aa` | 2026-12-20 | 0/5 | 0.0131 | 0.0003 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.456 | 0.294 |
| `5f55e1f` | 2026-12-20 | 0/5 | 0.0135 | 0.0003 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.455 | 0.294 |
| `758fc2d` | 2026-12-20 | 0/5 | 0.0134 | 0.0003 | 4 | 3 | 1 | 0.004 | 0.001 | 0.002 | 0 | 0.457 | 0.295 |
| `de79529` | 2026-12-20 | 0/2 | 0.0136 | 0.0004 | 4 | 3 | 1 | 0.004 | 0.001 | 0.001 | 0 | 0.457 | 0.295 |

### `test_ac3_003_botones_sin_sesion_iniciada`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | 73fdaab (2026-10-05 12:11:34) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC3-003] |
| Archivo de implementación | src/solicitudes/tests/test_confirmacion_de_reserva.py |
| Criterio de aceptación | AC3: Contenido y acciones del mensaje |
| Descripción del criterio | El mensaje debe incluir: un resumen de la reserva, un botón "Confirmar asistencia" y otro botón "Cancelar reserva". Los botones deben ser funcionales, conducir a la plataforma y gatillar la acción. El correo va en HTML con los dos botones y conserva una versión de texto plano. Cada botón abre la reserva en la plataforma y la acción se completa con un segundo clic, para que un antivirus o la vista previa del correo no la gatillen solos. |
| Descripción del caso de prueba | Botones abiertos sin sesión iniciada (asegurar que al abrir un botón sin sesión se pide ingresar y después se vuelve a la acción de esa reserva) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0109 | 0.0109 | 0.012 | 0.0121 | 0.012 | Mediana | 0.0148 | 100 |
| Verificación | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| Consultas DB | 6 | 6 | 7 | 6.9 | 6 | Mín. especial | 7 | 100 |
| Lectura | 3 | 3 | 4 | 3.9 | 3 | Mín. especial | 4 | 100 |
| Escritura | 3 | 3 | 3 | 3 | 3 | Mediana | 3 | 100 |
| T. DB total | 0.002 | 0.002 | 0.003 | 0.00262 | 0.003 | Mediana | 0.004 | 100 |
| T. DB prom. | 0.0003 | 0.0003 | 0.0004 | 0.000371 | 0.0004 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.424 | 0.424 | 0.435 | 0.565 | 0.424 | Mín. especial | 2.27 | 100 |
| Mem. final | 0.117 | 0.117 | 0.126 | 0.256 | 0.117 | Mín. especial | 1.96 | 100 |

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
| `73fdaab` | 2026-10-05 | 5/5 | 0.0117 | 0 | 7 | 4 | 3 | 0.002 | 0.0003 | 0.001 | 0 | 0.436 | 0.127 |
| `4ce86c7` | 2026-10-05 | 5/5 | 0.0118 | 0 | 7 | 4 | 3 | 0.002 | 0.0003 | 0.001 | 0 | 0.436 | 0.126 |
| `c199a04` | 2026-10-05 | 3/3 | 0.0117 | 0 | 7 | 4 | 3 | 0.002 | 0.0003 | 0.001 | 0 | 0.436 | 0.127 |
| `9e699cd` | 2026-10-05 | 3/3 | 0.0117 | 0 | 7 | 4 | 3 | 0.002 | 0.0003 | 0.001 | 0 | 0.435 | 0.126 |
| `09db5d1` | 2026-10-06 | 5/5 | 0.0121 | 0 | 7 | 4 | 3 | 0.003 | 0.0004 | 0.001 | 0 | 0.436 | 0.126 |
| `528b490` | 2026-10-06 | 3/3 | 0.0121 | 0 | 7 | 4 | 3 | 0.003 | 0.0004 | 0.001 | 0 | 0.436 | 0.126 |
| `45106e9` | 2026-10-09 | 3/3 | 0.0121 | 0 | 7 | 4 | 3 | 0.003 | 0.0004 | 0.001 | 0 | 0.435 | 0.126 |
| `27d62e3` | 2026-10-09 | 3/3 | 0.0121 | 0 | 7 | 4 | 3 | 0.003 | 0.0004 | 0.001 | 0 | 0.436 | 0.127 |
| `f8fdf0a` | 2026-10-09 | 3/3 | 0.0119 | 0 | 7 | 4 | 3 | 0.003 | 0.0004 | 0.001 | 0 | 0.435 | 0.126 |
| `5f0ab22` | 2026-10-09 | 3/3 | 0.0118 | 0 | 7 | 4 | 3 | 0.003 | 0.0004 | 0.001 | 0 | 0.436 | 0.127 |
| `5980ffd` | 2026-10-09 | 3/3 | 0.0116 | 0 | 7 | 4 | 3 | 0.002 | 0.0003 | 0.001 | 0 | 0.435 | 0.126 |
| `94b675a` | 2026-10-09 | 5/5 | 0.0119 | 0 | 7 | 4 | 3 | 0.002 | 0.0003 | 0.001 | 0 | 0.436 | 0.126 |
| `2865189` | 2026-10-20 | 5/5 | 0.0115 | 0 | 7 | 4 | 3 | 0.002 | 0.0003 | 0.001 | 0 | 0.435 | 0.126 |
| `0036d3b` | 2026-10-30 | 5/5 | 0.0119 | 0 | 7 | 4 | 3 | 0.003 | 0.0004 | 0.001 | 0 | 0.435 | 0.126 |
| `8d11c4c` | 2026-11-02 | 5/5 | 0.0118 | 0 | 7 | 4 | 3 | 0.002 | 0.0003 | 0.001 | 0 | 0.436 | 0.127 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0118 | 0 | 7 | 4 | 3 | 0.002 | 0.0003 | 0.001 | 0 | 0.435 | 0.126 |
| `29a9106` | 2026-11-02 | 5/5 | 0.012 | 0 | 7 | 4 | 3 | 0.004 | 0.0006 | 0.001 | 0 | 0.435 | 0.126 |
| `48375c8` | 2026-11-02 | 3/3 | 0.012 | 0 | 7 | 4 | 3 | 0.004 | 0.0006 | 0.001 | 0 | 0.435 | 0.126 |
| `b906a21` | 2026-11-02 | 3/3 | 0.012 | 0 | 7 | 4 | 3 | 0.004 | 0.0006 | 0.001 | 0 | 0.435 | 0.126 |
| `b706282` | 2026-11-02 | 5/5 | 0.0121 | 0 | 7 | 4 | 3 | 0.003 | 0.0004 | 0.001 | 0 | 0.435 | 0.126 |
| `e61af05` | 2026-11-03 | 3/3 | 0.0121 | 0 | 7 | 4 | 3 | 0.003 | 0.0004 | 0.001 | 0 | 0.435 | 0.126 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0125 | 0 | 7 | 4 | 3 | 0.003 | 0.0004 | 0.001 | 0 | 0.435 | 0.126 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0125 | 0 | 7 | 4 | 3 | 0.003 | 0.0004 | 0.001 | 0 | 0.435 | 0.126 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0125 | 0 | 7 | 4 | 3 | 0.004 | 0.0006 | 0.001 | 0 | 0.434 | 0.125 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0119 | 0 | 7 | 4 | 3 | 0.003 | 0.0004 | 0.001 | 0 | 0.435 | 0.126 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0145 | 0 | 7 | 4 | 3 | 0.002 | 0.0003 | 0.001 | 0 | 2.27 | 1.96 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0148 | 0 | 7 | 4 | 3 | 0.002 | 0.0003 | 0.001 | 0 | 2.27 | 1.96 |
| `725d165` | 2026-11-10 | 3/3 | 0.0148 | 0 | 7 | 4 | 3 | 0.002 | 0.0003 | 0.001 | 0 | 2.27 | 1.96 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.012 | 0 | 7 | 4 | 3 | 0.002 | 0.0003 | 0.001 | 0 | 0.435 | 0.126 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0122 | 0 | 7 | 4 | 3 | 0.003 | 0.0004 | 0.001 | 0 | 0.434 | 0.125 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0122 | 0 | 7 | 4 | 3 | 0.003 | 0.0004 | 0.001 | 0 | 0.434 | 0.125 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0122 | 0 | 7 | 4 | 3 | 0.002 | 0.0003 | 0.001 | 0 | 0.434 | 0.125 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0127 | 0 | 7 | 4 | 3 | 0.003 | 0.0004 | 0.001 | 0 | 0.434 | 0.125 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0127 | 0 | 7 | 4 | 3 | 0.003 | 0.0004 | 0.001 | 0 | 0.434 | 0.125 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0118 | 0 | 7 | 4 | 3 | 0.002 | 0.0003 | 0.001 | 0 | 0.435 | 0.125 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0118 | 0 | 7 | 4 | 3 | 0.002 | 0.0003 | 0.001 | 0 | 0.434 | 0.125 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0127 | 0 | 7 | 4 | 3 | 0.003 | 0.0004 | 0.001 | 0 | 0.434 | 0.125 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0125 | 0 | 7 | 4 | 3 | 0.003 | 0.0004 | 0.001 | 0 | 0.434 | 0.125 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0111 | 0 | 6 | 3 | 3 | 0.002 | 0.0003 | 0.001 | 0 | 0.424 | 0.117 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0112 | 0 | 6 | 3 | 3 | 0.002 | 0.0003 | 0.001 | 0 | 0.424 | 0.117 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0109 | 0 | 6 | 3 | 3 | 0.002 | 0.0003 | 0.001 | 0 | 0.424 | 0.117 |
| `de79529` | 2026-12-20 | 3/3 | 0.0109 | 0 | 6 | 3 | 3 | 0.002 | 0.0003 | 0.001 | 0 | 0.424 | 0.117 |

### `test_ac3_004_botones_sobre_una_reserva_ajena`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | da01bef (2026-11-02 11:00:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC3-004] |
| Archivo de implementación | src/solicitudes/tests/test_confirmacion_de_reserva.py |
| Criterio de aceptación | AC3: Contenido y acciones del mensaje |
| Descripción del criterio | El mensaje debe incluir: un resumen de la reserva, un botón "Confirmar asistencia" y otro botón "Cancelar reserva". Los botones deben ser funcionales, conducir a la plataforma y gatillar la acción. El correo va en HTML con los dos botones y conserva una versión de texto plano. Cada botón abre la reserva en la plataforma y la acción se completa con un segundo clic, para que un antivirus o la vista previa del correo no la gatillen solos. |
| Descripción del caso de prueba | Botones usados sobre una reserva ajena (impedir que un usuario confirme o cancele una reserva que no es suya usando el enlace de otra persona) |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0227 | 0.0218 | 0.0223 | 0.0226 | 0.0223 | Mediana | 0.0249 | 100 |
| Verificación | 0.0011 | 0.0011 | 0.0011 | 0.00111 | 0.0011 | Mediana | 0.0012 | 100 |
| Consultas DB | 16 | 16 | 16 | 16 | 16 | Mediana | 16 | 100 |
| Lectura | 16 | 16 | 16 | 16 | 16 | Mediana | 16 | 100 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.007 | 0.003 | 0.007 | 0.00622 | 0.007 | Mediana | 0.009 | 100 |
| T. DB prom. | 0.0004 | 0.0002 | 0.0004 | 0.000378 | 0.0004 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.308 | 0.305 | 0.307 | 0.51 | 0.307 | Mediana | 2.14 | 100 |
| Mem. final | 0.198 | 0.196 | 0.198 | 0.402 | 0.198 | Mediana | 2.03 | 100 |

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
| `124ae67` | 2026-10-05 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00401 | 0.00269 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.0133 | 0 | 8 | 8 | 0 | 0.005 | 0.0006 | 0.001 | 0 | 0.218 | 0.14 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.0134 | 0 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 0 | 0.217 | 0.14 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0133 | 0 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 0 | 0.218 | 0.14 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0136 | 0 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 0 | 0.218 | 0.14 |
| `09db5d1` | 2026-10-06 | 0/5 | 0.0133 | 0 | 8 | 8 | 0 | 0.003 | 0.0004 | 0.001 | 0 | 0.222 | 0.144 |
| `528b490` | 2026-10-06 | 0/2 | 0.0141 | 0 | 8 | 8 | 0 | 0.006 | 0.0008 | 0.001 | 0 | 0.222 | 0.144 |
| `45106e9` | 2026-10-09 | 0/5 | 0.0133 | 0 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 0 | 0.221 | 0.143 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0133 | 0 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 0 | 0.222 | 0.144 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0.0133 | 0 | 8 | 8 | 0 | 0.006 | 0.0008 | 0.001 | 0 | 0.221 | 0.143 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.0133 | 0 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 0 | 0.222 | 0.144 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.0134 | 0 | 8 | 8 | 0 | 0.006 | 0.0008 | 0.001 | 0 | 0.222 | 0.144 |
| `94b675a` | 2026-10-09 | 0/5 | 0.0132 | 0 | 8 | 8 | 0 | 0.003 | 0.0004 | 0.001 | 0 | 0.222 | 0.144 |
| `2865189` | 2026-10-20 | 0/5 | 0.0134 | 0 | 8 | 8 | 0 | 0.003 | 0.0004 | 0.001 | 0 | 0.218 | 0.14 |
| `0036d3b` | 2026-10-30 | 0/5 | 0.0135 | 0 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 0 | 0.219 | 0.141 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0136 | 0 | 8 | 8 | 0 | 0.004 | 0.0005 | 0.001 | 0 | 0.219 | 0.141 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0218 | 0.0011 | 16 | 16 | 0 | 0.004 | 0.0003 | 0.001 | 0 | 0.306 | 0.199 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0223 | 0.0011 | 16 | 16 | 0 | 0.007 | 0.0004 | 0.001 | 0 | 0.307 | 0.199 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0223 | 0.0011 | 16 | 16 | 0 | 0.007 | 0.0004 | 0.001 | 0 | 0.307 | 0.199 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0221 | 0.0011 | 16 | 16 | 0 | 0.005 | 0.0003 | 0.001 | 0 | 0.307 | 0.199 |
| `b706282` | 2026-11-02 | 5/5 | 0.0223 | 0.0011 | 16 | 16 | 0 | 0.005 | 0.0003 | 0.001 | 0 | 0.307 | 0.199 |
| `e61af05` | 2026-11-03 | 3/3 | 0.0223 | 0.0011 | 16 | 16 | 0 | 0.005 | 0.0003 | 0.001 | 0 | 0.306 | 0.199 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0223 | 0.0011 | 16 | 16 | 0 | 0.009 | 0.0006 | 0.001 | 0 | 0.305 | 0.198 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0223 | 0.0011 | 16 | 16 | 0 | 0.009 | 0.0006 | 0.001 | 0 | 0.306 | 0.199 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0224 | 0.0011 | 16 | 16 | 0 | 0.005 | 0.0003 | 0.001 | 0 | 0.305 | 0.198 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0226 | 0.0011 | 16 | 16 | 0 | 0.007 | 0.0004 | 0.001 | 0 | 0.307 | 0.199 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0249 | 0.0011 | 16 | 16 | 0 | 0.007 | 0.0004 | 0.001 | 0 | 2.14 | 2.03 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0247 | 0.0011 | 16 | 16 | 0 | 0.007 | 0.0004 | 0.001 | 0 | 2.14 | 2.03 |
| `725d165` | 2026-11-10 | 3/3 | 0.0247 | 0.0011 | 16 | 16 | 0 | 0.007 | 0.0004 | 0.001 | 0 | 2.14 | 2.03 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0222 | 0.0011 | 16 | 16 | 0 | 0.007 | 0.0004 | 0.001 | 0 | 0.308 | 0.199 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0219 | 0.0011 | 16 | 16 | 0 | 0.003 | 0.0002 | 0.001 | 0 | 0.307 | 0.198 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0219 | 0.0011 | 16 | 16 | 0 | 0.003 | 0.0002 | 0.001 | 0 | 0.307 | 0.198 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0227 | 0.0011 | 16 | 16 | 0 | 0.009 | 0.0006 | 0.001 | 0 | 0.306 | 0.197 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0225 | 0.0012 | 16 | 16 | 0 | 0.007 | 0.0004 | 0.001 | 0 | 0.306 | 0.197 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0225 | 0.0012 | 16 | 16 | 0 | 0.007 | 0.0004 | 0.001 | 0 | 0.306 | 0.197 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0223 | 0.0011 | 16 | 16 | 0 | 0.007 | 0.0004 | 0.001 | 0 | 0.307 | 0.198 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0223 | 0.0011 | 16 | 16 | 0 | 0.007 | 0.0004 | 0.001 | 0 | 0.307 | 0.198 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0226 | 0.0011 | 16 | 16 | 0 | 0.005 | 0.0003 | 0.001 | 0 | 0.306 | 0.197 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0221 | 0.0011 | 16 | 16 | 0 | 0.006 | 0.0004 | 0.001 | 0 | 0.305 | 0.196 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0227 | 0.0011 | 16 | 16 | 0 | 0.005 | 0.0003 | 0.001 | 0 | 0.307 | 0.198 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0223 | 0.0011 | 16 | 16 | 0 | 0.004 | 0.0003 | 0.001 | 0 | 0.307 | 0.198 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0227 | 0.0011 | 16 | 16 | 0 | 0.007 | 0.0004 | 0.001 | 0 | 0.308 | 0.198 |
| `de79529` | 2026-12-20 | 3/3 | 0.0227 | 0.0011 | 16 | 16 | 0 | 0.007 | 0.0004 | 0.001 | 0 | 0.308 | 0.198 |

### `test_ac3_005_robustez_ante_caracteres_maliciosos`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | da01bef (2026-11-02 11:00:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC3-005] |
| Archivo de implementación | src/solicitudes/tests/test_confirmacion_de_reserva.py |
| Criterio de aceptación | AC3: Contenido y acciones del mensaje |
| Descripción del criterio | El mensaje debe incluir: un resumen de la reserva, un botón "Confirmar asistencia" y otro botón "Cancelar reserva". Los botones deben ser funcionales, conducir a la plataforma y gatillar la acción. El correo va en HTML con los dos botones y conserva una versión de texto plano. Cada botón abre la reserva en la plataforma y la acción se completa con un segundo clic, para que un antivirus o la vista previa del correo no la gatillen solos. |
| Descripción del caso de prueba | Robustez ante caracteres especiales o maliciosos (proteger el mensaje y las páginas de la acción frente a datos de la reserva con código HTML o JavaScript) |
| Nota | Cuando el correo tenga versión HTML (AC3-002) y el motivo (AC3-001), este caso debe cubrir también el correo: la plantilla de texto usa `autoescape off`. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0309 | 0.0278 | 0.0305 | 0.0299 | 0.0305 | Mediana | 0.0313 | 100 |
| Verificación | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| Consultas DB | 14 | 14 | 14 | 14 | 14 | Mediana | 14 | 100 |
| Lectura | 14 | 14 | 14 | 14 | 14 | Mediana | 14 | 100 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.008 | 0.007 | 0.009 | 0.00919 | 0.009 | Mediana | 0.011 | 100 |
| T. DB prom. | 0.0006 | 0.0005 | 0.0006 | 0.000644 | 0.0006 | Mediana | 0.0008 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.364 | 0.356 | 0.362 | 0.565 | 0.362 | Mediana | 2.2 | 100 |
| Mem. final | 0.22 | 0.214 | 0.217 | 0.42 | 0.217 | Mediana | 2.05 | 100 |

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
| `124ae67` | 2026-10-05 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00407 | 0.00269 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.0137 | 0 | 5 | 5 | 0 | 0.004 | 0.0008 | 0.001 | 0 | 0.307 | 0.153 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.0137 | 0 | 5 | 5 | 0 | 0.004 | 0.0008 | 0.001 | 0 | 0.307 | 0.153 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0139 | 0 | 5 | 5 | 0 | 0.004 | 0.0008 | 0.001 | 0 | 0.306 | 0.152 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0138 | 0 | 5 | 5 | 0 | 0.005 | 0.001 | 0.001 | 0 | 0.306 | 0.152 |
| `09db5d1` | 2026-10-06 | 0/5 | 0.014 | 0 | 5 | 5 | 0 | 0.004 | 0.0008 | 0.001 | 0 | 0.307 | 0.153 |
| `528b490` | 2026-10-06 | 0/2 | 0.0146 | 0 | 5 | 5 | 0 | 0.004 | 0.0008 | 0.001 | 0 | 0.308 | 0.154 |
| `45106e9` | 2026-10-09 | 0/5 | 0.0137 | 0 | 5 | 5 | 0 | 0.004 | 0.0008 | 0.001 | 0 | 0.307 | 0.153 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0141 | 0 | 5 | 5 | 0 | 0.005 | 0.001 | 0.001 | 0 | 0.307 | 0.153 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0.0139 | 0 | 5 | 5 | 0 | 0.004 | 0.0008 | 0.001 | 0 | 0.307 | 0.153 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.0139 | 0 | 5 | 5 | 0 | 0.004 | 0.0008 | 0.001 | 0 | 0.308 | 0.154 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.014 | 0 | 5 | 5 | 0 | 0.005 | 0.001 | 0.001 | 0 | 0.308 | 0.154 |
| `94b675a` | 2026-10-09 | 0/5 | 0.0135 | 0 | 5 | 5 | 0 | 0.004 | 0.0008 | 0.001 | 0 | 0.308 | 0.154 |
| `2865189` | 2026-10-20 | 0/5 | 0.0159 | 0 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.001 | 0 | 0.33 | 0.168 |
| `0036d3b` | 2026-10-30 | 0/5 | 0.0159 | 0 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.001 | 0 | 0.33 | 0.168 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.016 | 0 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.001 | 0 | 0.33 | 0.167 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0278 | 0 | 14 | 14 | 0 | 0.007 | 0.0005 | 0.001 | 0 | 0.356 | 0.214 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0282 | 0 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.001 | 0 | 0.356 | 0.214 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0282 | 0 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.001 | 0 | 0.356 | 0.214 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0282 | 0 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.001 | 0 | 0.356 | 0.214 |
| `b706282` | 2026-11-02 | 5/5 | 0.0281 | 0 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.001 | 0 | 0.356 | 0.214 |
| `e61af05` | 2026-11-03 | 5/5 | 0.0288 | 0 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.001 | 0 | 0.362 | 0.217 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0292 | 0 | 14 | 14 | 0 | 0.009 | 0.0006 | 0.001 | 0 | 0.361 | 0.216 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0287 | 0 | 14 | 14 | 0 | 0.009 | 0.0006 | 0.001 | 0 | 0.363 | 0.216 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0291 | 0 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.001 | 0 | 0.362 | 0.216 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0292 | 0 | 14 | 14 | 0 | 0.007 | 0.0005 | 0.001 | 0 | 0.362 | 0.217 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0308 | 0 | 14 | 14 | 0 | 0.009 | 0.0006 | 0.001 | 0 | 2.2 | 2.05 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0313 | 0 | 14 | 14 | 0 | 0.009 | 0.0006 | 0.001 | 0 | 2.2 | 2.05 |
| `725d165` | 2026-11-10 | 3/3 | 0.0313 | 0 | 14 | 14 | 0 | 0.009 | 0.0006 | 0.001 | 0 | 2.2 | 2.05 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0308 | 0 | 14 | 14 | 0 | 0.009 | 0.0006 | 0.001 | 0 | 0.363 | 0.218 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0304 | 0 | 14 | 14 | 0 | 0.008 | 0.0006 | 0.001 | 0 | 0.362 | 0.217 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0304 | 0 | 14 | 14 | 0 | 0.008 | 0.0006 | 0.001 | 0 | 0.362 | 0.217 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0305 | 0 | 14 | 14 | 0 | 0.009 | 0.0006 | 0.001 | 0 | 0.362 | 0.217 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0306 | 0 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.001 | 0 | 0.362 | 0.217 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0306 | 0 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.001 | 0 | 0.362 | 0.218 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0305 | 0 | 14 | 14 | 0 | 0.008 | 0.0006 | 0.001 | 0 | 0.362 | 0.217 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0305 | 0 | 14 | 14 | 0 | 0.008 | 0.0006 | 0.001 | 0 | 0.362 | 0.217 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0304 | 0 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.001 | 0 | 0.362 | 0.217 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0305 | 0 | 14 | 14 | 0 | 0.009 | 0.0006 | 0.001 | 0 | 0.362 | 0.217 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.031 | 0 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.001 | 0 | 0.362 | 0.217 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0308 | 0 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.001 | 0 | 0.361 | 0.217 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0309 | 0 | 14 | 14 | 0 | 0.009 | 0.0006 | 0.001 | 0 | 0.363 | 0.218 |
| `de79529` | 2026-12-20 | 3/3 | 0.0309 | 0 | 14 | 14 | 0 | 0.008 | 0.0006 | 0.001 | 0 | 0.364 | 0.22 |

### `test_ac4_001_confirmacion_de_la_asistencia`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | da01bef (2026-11-02 11:00:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC4-001] |
| Archivo de implementación | src/solicitudes/tests/test_confirmacion_de_reserva.py |
| Criterio de aceptación | AC4: Resultado de confirmar o cancelar |
| Descripción del criterio | Si el usuario hace clic en "Confirmar", el sistema debe redirigirlo a una página de éxito y cambiar el estado de la reserva a "Confirmado". Flujo análogo si se da clic en "Cancelar reserva". La página de éxito es Mis solicitudes con un aviso del resultado. |
| Descripción del caso de prueba | Confirmación de la asistencia (confirmar que al confirmar la reserva queda en estado «Confirmada» y el usuario llega a una página de éxito) |
| Nota | La «página de éxito» es Mis solicitudes con el aviso de confirmación, como describe docs/uso.md. La página Mis solicitudes (US-09) se mide con el caso, porque allí se muestran la franja y los avisos; un cambio de esa página cambia también las métricas de este caso. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0277 | 0.0272 | 0.028 | 0.0283 | 0.028 | Mediana | 0.0316 | 100 |
| Verificación | 0.0032 | 0.0028 | 0.0031 | 0.00306 | 0.0031 | Mediana | 0.0032 | 100 |
| Consultas DB | 17 | 17 | 17 | 17 | 17 | Mediana | 17 | 100 |
| Lectura | 16 | 16 | 16 | 16 | 16 | Mediana | 16 | 100 |
| Escritura | 1 | 1 | 1 | 1 | 1 | Mediana | 1 | 100 |
| T. DB total | 0.009 | 0.009 | 0.011 | 0.0109 | 0.011 | Mediana | 0.015 | 100 |
| T. DB prom. | 0.0005 | 0.0005 | 0.0006 | 0.00063 | 0.0006 | Mediana | 0.0009 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 2 | 2 | 2 | 2 | ≤2 | Absoluta | 2 | 100 |
| Mem. peak | 0.413 | 0.412 | 0.413 | 0.476 | 0.413 | Mediana | 2.13 | 100 |
| Mem. final | 0.225 | 0.215 | 0.223 | 0.29 | 0.223 | Mediana | 2.06 | 100 |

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
| `8d11c4c` | 2026-11-02 | 0/5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0282 | 0.0029 | 17 | 16 | 1 | 0.011 | 0.0006 | 0.001 | 2 | 0.413 | 0.215 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0286 | 0.0028 | 17 | 16 | 1 | 0.012 | 0.0007 | 0.001 | 2 | 0.414 | 0.217 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0286 | 0.0028 | 17 | 16 | 1 | 0.012 | 0.0007 | 0.001 | 2 | 0.413 | 0.217 |
| `b906a21` | 2026-11-02 | 3/3 | 0.028 | 0.0028 | 17 | 16 | 1 | 0.009 | 0.0005 | 0.001 | 2 | 0.414 | 0.217 |
| `b706282` | 2026-11-02 | 5/5 | 0.0286 | 0.0029 | 17 | 16 | 1 | 0.012 | 0.0007 | 0.001 | 2 | 0.414 | 0.217 |
| `e61af05` | 2026-11-03 | 5/5 | 0.0284 | 0.003 | 17 | 16 | 1 | 0.01 | 0.0006 | 0.001 | 2 | 0.413 | 0.223 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.029 | 0.0031 | 17 | 16 | 1 | 0.01 | 0.0006 | 0.001 | 2 | 0.413 | 0.223 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0285 | 0.0031 | 17 | 16 | 1 | 0.01 | 0.0006 | 0.001 | 2 | 0.413 | 0.224 |
| `561bba1` | 2026-11-09 | 5/5 | 0.029 | 0.003 | 17 | 16 | 1 | 0.011 | 0.0006 | 0.001 | 2 | 0.412 | 0.223 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0316 | 0.003 | 17 | 16 | 1 | 0.011 | 0.0006 | 0.001 | 2 | 2.13 | 2.06 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0291 | 0.0031 | 17 | 16 | 1 | 0.015 | 0.0009 | 0.001 | 2 | 0.413 | 0.223 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0285 | 0.0031 | 17 | 16 | 1 | 0.01 | 0.0006 | 0.001 | 2 | 0.413 | 0.223 |
| `725d165` | 2026-11-10 | 3/3 | 0.0285 | 0.0031 | 17 | 16 | 1 | 0.01 | 0.0006 | 0.001 | 2 | 0.412 | 0.223 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0272 | 0.0031 | 17 | 16 | 1 | 0.01 | 0.0006 | 0.001 | 2 | 0.413 | 0.223 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.028 | 0.0032 | 17 | 16 | 1 | 0.01 | 0.0006 | 0.001 | 2 | 0.412 | 0.222 |
| `50acfac` | 2026-11-23 | 3/3 | 0.028 | 0.0032 | 17 | 16 | 1 | 0.01 | 0.0006 | 0.001 | 2 | 0.412 | 0.223 |
| `63c714a` | 2026-12-10 | 5/5 | 0.028 | 0.0032 | 17 | 16 | 1 | 0.011 | 0.0006 | 0.001 | 2 | 0.412 | 0.223 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.028 | 0.0031 | 17 | 16 | 1 | 0.012 | 0.0007 | 0.001 | 2 | 0.412 | 0.223 |
| `287be7d` | 2026-12-10 | 3/3 | 0.028 | 0.0031 | 17 | 16 | 1 | 0.012 | 0.0007 | 0.001 | 2 | 0.412 | 0.223 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0278 | 0.0031 | 17 | 16 | 1 | 0.013 | 0.0008 | 0.001 | 2 | 0.412 | 0.223 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0274 | 0.0031 | 17 | 16 | 1 | 0.011 | 0.0006 | 0.001 | 2 | 0.412 | 0.223 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0281 | 0.0031 | 17 | 16 | 1 | 0.013 | 0.0008 | 0.001 | 2 | 0.412 | 0.223 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0277 | 0.0031 | 17 | 16 | 1 | 0.011 | 0.0006 | 0.001 | 2 | 0.412 | 0.223 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0276 | 0.0032 | 17 | 16 | 1 | 0.009 | 0.0005 | 0.001 | 2 | 0.412 | 0.223 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0273 | 0.0031 | 17 | 16 | 1 | 0.011 | 0.0006 | 0.001 | 2 | 0.412 | 0.224 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0277 | 0.0032 | 17 | 16 | 1 | 0.009 | 0.0005 | 0.001 | 2 | 0.413 | 0.224 |
| `de79529` | 2026-12-20 | 3/3 | 0.0277 | 0.0032 | 17 | 16 | 1 | 0.009 | 0.0005 | 0.001 | 2 | 0.413 | 0.225 |

### `test_ac4_002_cancelacion_de_la_reserva`

| Campo | Valor |
| --- | --- |
| Salud | 92/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | da01bef (2026-11-02 11:00:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC4-002] |
| Archivo de implementación | src/solicitudes/tests/test_confirmacion_de_reserva.py |
| Criterio de aceptación | AC4: Resultado de confirmar o cancelar |
| Descripción del criterio | Si el usuario hace clic en "Confirmar", el sistema debe redirigirlo a una página de éxito y cambiar el estado de la reserva a "Confirmado". Flujo análogo si se da clic en "Cancelar reserva". La página de éxito es Mis solicitudes con un aviso del resultado. |
| Descripción del caso de prueba | Cancelación de la reserva (verificar que al cancelar la reserva queda cancelada, su horario vuelve a ofrecerse y el usuario llega a una página de éxito) |
| Nota | La consulta de los horarios después de cancelar abre el asistente de US-02, así que también mide ese código (y el de bloques por área, US-05 AC6).<br><br>Ajuste de salud: De la revisión del horario en cada paso del asistente de US-02 (`d7a12ff`) y de los bloques por área de US-05 (`7770bef`) vienen `consultas_db` +4, `consultas_lectura` +4, `memoria_peak_mb` +219 KB, `memoria_final_mb` +32 KB, que no son de US-03. Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90`, `memoria_final_mb:sum_80` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0474 | 0.0429 | 0.045 | 0.045 | 0.045 | Mediana | 0.048 | 100 |
| Verificación | 0.003 | 0.0027 | 0.003 | 0.00294 | 0.003 | Mediana | 0.0031 | 100 |
| Consultas DB | 34 | 31 | 32 | 32 | 32 | Mediana | 34 | 88 |
| Lectura | 33 | 30 | 31 | 31 | 31 | Mediana | 33 | 87 |
| Escritura | 1 | 1 | 1 | 1 | 1 | Mediana | 1 | 100 |
| T. DB total | 0.017 | 0.01 | 0.015 | 0.0149 | 0.015 | Mediana | 0.019 | 100 |
| T. DB prom. | 0.0005 | 0.0003 | 0.0005 | 0.000459 | 0.0005 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 4 | 3 | 3 | 3.07 | ≤2 | Absoluta | 4 | 75 |
| Mem. peak | 0.593 | 0.495 | 0.516 | 0.527 | 0.516 | Mediana | 0.594 | 46 |
| Mem. final | 0.354 | 0.341 | 0.348 | 0.348 | 0.348 | Mediana | 0.355 | 100 |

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
| `124ae67` | 2026-10-05 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00465 | 0.00283 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00465 | 0.00283 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00465 | 0.00283 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00465 | 0.00283 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00465 | 0.00283 |
| `09db5d1` | 2026-10-06 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00465 | 0.00283 |
| `528b490` | 2026-10-06 | 0/2 | 0.0002 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00465 | 0.00283 |
| `45106e9` | 2026-10-09 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00465 | 0.00283 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00465 | 0.00283 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00465 | 0.00283 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00465 | 0.00283 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00465 | 0.00283 |
| `94b675a` | 2026-10-09 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00465 | 0.00283 |
| `2865189` | 2026-10-20 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00465 | 0.00283 |
| `0036d3b` | 2026-10-30 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00465 | 0.00283 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00465 | 0.00283 |
| `da01bef` | 2026-11-02 | 5/5 | 0.043 | 0.0028 | 31 | 30 | 1 | 0.016 | 0.0005 | 0.001 | 3 | 0.499 | 0.344 |
| `29a9106` | 2026-11-02 | 5/5 | 0.043 | 0.0027 | 31 | 30 | 1 | 0.016 | 0.0005 | 0.001 | 3 | 0.496 | 0.342 |
| `48375c8` | 2026-11-02 | 3/3 | 0.043 | 0.0027 | 31 | 30 | 1 | 0.016 | 0.0005 | 0.001 | 3 | 0.496 | 0.342 |
| `b906a21` | 2026-11-02 | 3/3 | 0.043 | 0.0027 | 31 | 30 | 1 | 0.016 | 0.0005 | 0.001 | 3 | 0.495 | 0.341 |
| `b706282` | 2026-11-02 | 5/5 | 0.043 | 0.0028 | 31 | 30 | 1 | 0.015 | 0.0005 | 0.001 | 3 | 0.496 | 0.342 |
| `e61af05` | 2026-11-03 | 5/5 | 0.0434 | 0.0029 | 31 | 30 | 1 | 0.017 | 0.0005 | 0.001 | 3 | 0.5 | 0.347 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0434 | 0.0028 | 31 | 30 | 1 | 0.016 | 0.0005 | 0.001 | 3 | 0.501 | 0.347 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0429 | 0.0028 | 31 | 30 | 1 | 0.017 | 0.0005 | 0.001 | 3 | 0.5 | 0.347 |
| `561bba1` | 2026-11-09 | 5/5 | 0.043 | 0.0029 | 31 | 30 | 1 | 0.017 | 0.0005 | 0.001 | 3 | 0.501 | 0.347 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0457 | 0.003 | 32 | 31 | 1 | 0.013 | 0.0004 | 0.001 | 3 | 0.516 | 0.348 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.045 | 0.0029 | 32 | 31 | 1 | 0.014 | 0.0004 | 0.001 | 3 | 0.516 | 0.348 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0448 | 0.0031 | 32 | 31 | 1 | 0.013 | 0.0004 | 0.001 | 3 | 0.516 | 0.349 |
| `725d165` | 2026-11-10 | 3/3 | 0.0448 | 0.003 | 32 | 31 | 1 | 0.013 | 0.0004 | 0.001 | 3 | 0.515 | 0.348 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0451 | 0.003 | 32 | 31 | 1 | 0.01 | 0.0003 | 0.001 | 3 | 0.516 | 0.349 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0453 | 0.003 | 32 | 31 | 1 | 0.015 | 0.0005 | 0.001 | 3 | 0.517 | 0.349 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0453 | 0.003 | 32 | 31 | 1 | 0.015 | 0.0005 | 0.001 | 3 | 0.515 | 0.348 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0449 | 0.0031 | 32 | 31 | 1 | 0.012 | 0.0004 | 0.001 | 3 | 0.515 | 0.348 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.045 | 0.003 | 32 | 31 | 1 | 0.012 | 0.0004 | 0.001 | 3 | 0.517 | 0.349 |
| `287be7d` | 2026-12-10 | 3/3 | 0.045 | 0.003 | 32 | 31 | 1 | 0.012 | 0.0004 | 0.001 | 3 | 0.516 | 0.349 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0455 | 0.0031 | 32 | 31 | 1 | 0.014 | 0.0004 | 0.001 | 3 | 0.516 | 0.349 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0452 | 0.003 | 32 | 31 | 1 | 0.014 | 0.0004 | 0.001 | 3 | 0.517 | 0.35 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0475 | 0.003 | 33 | 32 | 1 | 0.017 | 0.0005 | 0.001 | 3 | 0.588 | 0.349 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0479 | 0.003 | 33 | 32 | 1 | 0.014 | 0.0004 | 0.001 | 3 | 0.589 | 0.35 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0474 | 0.0031 | 33 | 32 | 1 | 0.015 | 0.0005 | 0.001 | 3 | 0.59 | 0.351 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.048 | 0.003 | 33 | 32 | 1 | 0.019 | 0.0006 | 0.001 | 3 | 0.588 | 0.349 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0474 | 0.003 | 34 | 33 | 1 | 0.017 | 0.0005 | 0.001 | 4 | 0.594 | 0.355 |
| `de79529` | 2026-12-20 | 3/3 | 0.0474 | 0.003 | 34 | 33 | 1 | 0.017 | 0.0005 | 0.001 | 4 | 0.593 | 0.354 |

### `test_ac4_003_apertura_del_enlace_sin_accion`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | da01bef (2026-11-02 11:00:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC4-003] |
| Archivo de implementación | src/solicitudes/tests/test_confirmacion_de_reserva.py |
| Criterio de aceptación | AC4: Resultado de confirmar o cancelar |
| Descripción del criterio | Si el usuario hace clic en "Confirmar", el sistema debe redirigirlo a una página de éxito y cambiar el estado de la reserva a "Confirmado". Flujo análogo si se da clic en "Cancelar reserva". La página de éxito es Mis solicitudes con un aviso del resultado. |
| Descripción del caso de prueba | Protección frente a aperturas automáticas del enlace (asegurar que una simple apertura del enlace, como la que hacen los antivirus o las vistas previas del correo, no confirma ni cancela la reserva por sí sola) |
| Nota | Abrir el enlace muestra la reserva y la acción se confirma con un envío `POST`, para que un lector de correo o un antivirus que abre los enlaces no confirme ni cancele solo. El AC3 pide que el botón «gatille la acción»: con esta decisión la gatilla en un segundo clic. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0312 | 0.0293 | 0.0311 | 0.0308 | 0.0311 | Mediana | 0.0329 | 100 |
| Verificación | 0.0039 | 0.0032 | 0.0038 | 0.00364 | 0.0038 | Mediana | 0.0039 | 100 |
| Consultas DB | 14 | 14 | 14 | 14 | 14 | Mediana | 14 | 100 |
| Lectura | 14 | 14 | 14 | 14 | 14 | Mediana | 14 | 100 |
| Escritura | 0 | 0 | 0 | 0 | 0 | Mediana | 0 | 100 |
| T. DB total | 0.009 | 0.007 | 0.01 | 0.00941 | 0.01 | Mediana | 0.011 | 100 |
| T. DB prom. | 0.0006 | 0.0005 | 0.0007 | 0.000656 | 0.0007 | Mediana | 0.0008 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.364 | 0.356 | 0.362 | 0.565 | 0.362 | Mediana | 2.2 | 100 |
| Mem. final | 0.286 | 0.272 | 0.284 | 0.486 | 0.284 | Mediana | 2.12 | 100 |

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
| `124ae67` | 2026-10-05 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00411 | 0.00279 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.0142 | 0 | 5 | 5 | 0 | 0.005 | 0.001 | 0.001 | 0 | 0.307 | 0.179 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.0142 | 0 | 5 | 5 | 0 | 0.005 | 0.001 | 0.001 | 0 | 0.307 | 0.18 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0142 | 0 | 5 | 5 | 0 | 0.004 | 0.0008 | 0.001 | 0 | 0.306 | 0.179 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0143 | 0 | 5 | 5 | 0 | 0.005 | 0.001 | 0.001 | 0 | 0.306 | 0.179 |
| `09db5d1` | 2026-10-06 | 0/5 | 0.0144 | 0 | 5 | 5 | 0 | 0.004 | 0.0008 | 0.001 | 0 | 0.307 | 0.182 |
| `528b490` | 2026-10-06 | 0/2 | 0.0152 | 0 | 5 | 5 | 0 | 0.005 | 0.001 | 0.001 | 0 | 0.308 | 0.183 |
| `45106e9` | 2026-10-09 | 0/5 | 0.0146 | 0 | 5 | 5 | 0 | 0.004 | 0.0008 | 0.001 | 0 | 0.307 | 0.182 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0144 | 0 | 5 | 5 | 0 | 0.004 | 0.0008 | 0.001 | 0 | 0.307 | 0.183 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0.0147 | 0 | 5 | 5 | 0 | 0.005 | 0.001 | 0.001 | 0 | 0.307 | 0.182 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.0146 | 0 | 5 | 5 | 0 | 0.004 | 0.0008 | 0.001 | 0 | 0.308 | 0.183 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.0147 | 0 | 5 | 5 | 0 | 0.005 | 0.001 | 0.001 | 0 | 0.308 | 0.183 |
| `94b675a` | 2026-10-09 | 0/5 | 0.0145 | 0 | 5 | 5 | 0 | 0.004 | 0.0008 | 0.001 | 0 | 0.308 | 0.183 |
| `2865189` | 2026-10-20 | 0/5 | 0.0166 | 0 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.001 | 0 | 0.33 | 0.2 |
| `0036d3b` | 2026-10-30 | 0/5 | 0.0167 | 0 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.001 | 0 | 0.33 | 0.2 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0164 | 0 | 6 | 6 | 0 | 0.005 | 0.0008 | 0.001 | 0 | 0.33 | 0.2 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0295 | 0.0033 | 14 | 14 | 0 | 0.009 | 0.0006 | 0.001 | 0 | 0.356 | 0.273 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0293 | 0.0032 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.001 | 0 | 0.356 | 0.273 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0293 | 0.0032 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.001 | 0 | 0.356 | 0.272 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0293 | 0.0032 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.001 | 0 | 0.356 | 0.273 |
| `b706282` | 2026-11-02 | 5/5 | 0.0298 | 0.0033 | 14 | 14 | 0 | 0.009 | 0.0006 | 0.001 | 0 | 0.356 | 0.273 |
| `e61af05` | 2026-11-03 | 5/5 | 0.03 | 0.0036 | 14 | 14 | 0 | 0.009 | 0.0006 | 0.001 | 0 | 0.363 | 0.285 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.03 | 0.0035 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.001 | 0 | 0.362 | 0.283 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0302 | 0.0035 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.001 | 0 | 0.363 | 0.284 |
| `561bba1` | 2026-11-09 | 5/5 | 0.03 | 0.0035 | 14 | 14 | 0 | 0.009 | 0.0006 | 0.001 | 0 | 0.362 | 0.284 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0304 | 0.0036 | 14 | 14 | 0 | 0.009 | 0.0006 | 0.001 | 0 | 0.362 | 0.284 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0327 | 0.0035 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.001 | 0 | 2.2 | 2.12 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0329 | 0.0039 | 14 | 14 | 0 | 0.011 | 0.0008 | 0.001 | 0 | 2.2 | 2.12 |
| `725d165` | 2026-11-10 | 3/3 | 0.0328 | 0.0038 | 14 | 14 | 0 | 0.008 | 0.0006 | 0.001 | 0 | 2.2 | 2.12 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0313 | 0.0038 | 14 | 14 | 0 | 0.008 | 0.0006 | 0.001 | 0 | 0.363 | 0.284 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0312 | 0.0038 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.001 | 0 | 0.362 | 0.284 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0312 | 0.0038 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.001 | 0 | 0.362 | 0.283 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0315 | 0.0037 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.001 | 0 | 0.362 | 0.284 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0309 | 0.0038 | 14 | 14 | 0 | 0.009 | 0.0006 | 0.001 | 0 | 0.362 | 0.284 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0309 | 0.0038 | 14 | 14 | 0 | 0.009 | 0.0006 | 0.001 | 0 | 0.362 | 0.284 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0313 | 0.0038 | 14 | 14 | 0 | 0.007 | 0.0005 | 0.001 | 0 | 0.362 | 0.284 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0311 | 0.0038 | 14 | 14 | 0 | 0.007 | 0.0005 | 0.001 | 0 | 0.362 | 0.284 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0309 | 0.0037 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.001 | 0 | 0.362 | 0.284 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0312 | 0.0038 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.001 | 0 | 0.362 | 0.284 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0311 | 0.0038 | 14 | 14 | 0 | 0.009 | 0.0006 | 0.001 | 0 | 0.362 | 0.284 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0313 | 0.0038 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.001 | 0 | 0.361 | 0.284 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0312 | 0.0039 | 14 | 14 | 0 | 0.01 | 0.0007 | 0.001 | 0 | 0.364 | 0.286 |
| `de79529` | 2026-12-20 | 3/3 | 0.0312 | 0.0039 | 14 | 14 | 0 | 0.009 | 0.0006 | 0.001 | 0 | 0.364 | 0.286 |

### `test_ac4_004_accion_repetida_o_fuera_de_plazo`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | da01bef (2026-11-02 11:00:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC4-004] |
| Archivo de implementación | src/solicitudes/tests/test_confirmacion_de_reserva.py |
| Criterio de aceptación | AC4: Resultado de confirmar o cancelar |
| Descripción del criterio | Si el usuario hace clic en "Confirmar", el sistema debe redirigirlo a una página de éxito y cambiar el estado de la reserva a "Confirmado". Flujo análogo si se da clic en "Cancelar reserva". La página de éxito es Mis solicitudes con un aviso del resultado. |
| Descripción del caso de prueba | Acción repetida o fuera de plazo (comprobar que confirmar una reserva ya confirmada o cancelada, o hacerlo en el plazo en que ya no corresponde, no cambia nada e informa por qué) |
| Nota | La página Mis solicitudes (US-09) se mide con el caso, porque allí se muestran la franja y los avisos; un cambio de esa página cambia también las métricas de este caso. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0799 | 0.0784 | 0.0799 | 0.0804 | 0.0799 | Mediana | 0.0841 | 100 |
| Verificación | 0.0085 | 0.0077 | 0.0084 | 0.00832 | 0.0084 | Mediana | 0.0086 | 100 |
| Consultas DB | 51 | 51 | 51 | 51 | 51 | Mediana | 51 | 100 |
| Lectura | 49 | 49 | 49 | 49 | 49 | Mediana | 49 | 100 |
| Escritura | 2 | 2 | 2 | 2 | 2 | Mediana | 2 | 100 |
| T. DB total | 0.029 | 0.023 | 0.029 | 0.0289 | 0.029 | Mediana | 0.034 | 100 |
| T. DB prom. | 0.0006 | 0.0005 | 0.0006 | 0.000559 | 0.0006 | Mediana | 0.0007 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 6 | 6 | 6 | 6 | ≤2 | Absoluta | 6 | 50 |
| Mem. peak | 0.789 | 0.771 | 0.785 | 0.987 | 0.785 | Mediana | 2.62 | 100 |
| Mem. final | 0.505 | 0.481 | 0.5 | 0.701 | 0.5 | Mediana | 2.33 | 100 |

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
| `124ae67` | 2026-10-05 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00404 | 0.00272 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.0445 | 0 | 28 | 26 | 2 | 0.015 | 0.0005 | 0.001 | 2 | 0.605 | 0.321 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.0442 | 0 | 28 | 26 | 2 | 0.014 | 0.0005 | 0.001 | 2 | 0.606 | 0.32 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0444 | 0 | 28 | 26 | 2 | 0.015 | 0.0005 | 0.001 | 2 | 0.605 | 0.32 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0455 | 0 | 28 | 26 | 2 | 0.023 | 0.0008 | 0.001 | 2 | 0.606 | 0.322 |
| `09db5d1` | 2026-10-06 | 0/5 | 0.0452 | 0 | 28 | 26 | 2 | 0.016 | 0.0006 | 0.001 | 2 | 0.609 | 0.327 |
| `528b490` | 2026-10-06 | 0/2 | 0.0463 | 0 | 28 | 26 | 2 | 0.018 | 0.0006 | 0.001 | 2 | 0.609 | 0.327 |
| `45106e9` | 2026-10-09 | 0/5 | 0.0448 | 0 | 28 | 26 | 2 | 0.019 | 0.0007 | 0.001 | 2 | 0.609 | 0.327 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0454 | 0 | 28 | 26 | 2 | 0.019 | 0.0007 | 0.001 | 2 | 0.607 | 0.326 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0.0454 | 0 | 28 | 26 | 2 | 0.02 | 0.0007 | 0.001 | 2 | 0.609 | 0.327 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.0451 | 0 | 28 | 26 | 2 | 0.017 | 0.0006 | 0.001 | 2 | 0.609 | 0.327 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.0454 | 0 | 28 | 26 | 2 | 0.021 | 0.0008 | 0.001 | 2 | 0.609 | 0.327 |
| `94b675a` | 2026-10-09 | 0/5 | 0.0447 | 0 | 28 | 26 | 2 | 0.015 | 0.0005 | 0.001 | 2 | 0.609 | 0.326 |
| `2865189` | 2026-10-20 | 0/5 | 0.0489 | 0 | 30 | 28 | 2 | 0.017 | 0.0006 | 0.001 | 2 | 0.624 | 0.347 |
| `0036d3b` | 2026-10-30 | 0/5 | 0.0494 | 0 | 30 | 28 | 2 | 0.019 | 0.0006 | 0.001 | 2 | 0.624 | 0.346 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0492 | 0 | 30 | 28 | 2 | 0.018 | 0.0006 | 0.001 | 2 | 0.624 | 0.346 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0803 | 0.0081 | 51 | 49 | 2 | 0.03 | 0.0006 | 0.001 | 6 | 0.771 | 0.481 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0799 | 0.0077 | 51 | 49 | 2 | 0.028 | 0.0005 | 0.001 | 6 | 0.773 | 0.482 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0799 | 0.0077 | 51 | 49 | 2 | 0.028 | 0.0005 | 0.001 | 6 | 0.773 | 0.483 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0799 | 0.0077 | 51 | 49 | 2 | 0.028 | 0.0005 | 0.001 | 6 | 0.774 | 0.483 |
| `b706282` | 2026-11-02 | 5/5 | 0.0805 | 0.0079 | 51 | 49 | 2 | 0.024 | 0.0005 | 0.001 | 6 | 0.774 | 0.483 |
| `e61af05` | 2026-11-03 | 5/5 | 0.0817 | 0.0084 | 51 | 49 | 2 | 0.031 | 0.0006 | 0.001 | 6 | 0.785 | 0.499 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0819 | 0.0083 | 51 | 49 | 2 | 0.032 | 0.0006 | 0.001 | 6 | 0.784 | 0.499 |
| `be6edc7` | 2026-11-09 | 5/5 | 0.0814 | 0.0083 | 51 | 49 | 2 | 0.023 | 0.0005 | 0.001 | 6 | 0.787 | 0.501 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0811 | 0.0084 | 51 | 49 | 2 | 0.032 | 0.0006 | 0.001 | 6 | 0.785 | 0.5 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.0815 | 0.0084 | 51 | 49 | 2 | 0.025 | 0.0005 | 0.001 | 6 | 0.785 | 0.5 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0841 | 0.0084 | 51 | 49 | 2 | 0.032 | 0.0006 | 0.001 | 6 | 2.62 | 2.33 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0839 | 0.0085 | 51 | 49 | 2 | 0.027 | 0.0005 | 0.001 | 6 | 2.62 | 2.33 |
| `725d165` | 2026-11-10 | 3/3 | 0.0839 | 0.0083 | 51 | 49 | 2 | 0.027 | 0.0005 | 0.001 | 6 | 2.62 | 2.33 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0798 | 0.0085 | 51 | 49 | 2 | 0.028 | 0.0005 | 0.001 | 6 | 0.786 | 0.501 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0795 | 0.0084 | 51 | 49 | 2 | 0.031 | 0.0006 | 0.001 | 6 | 0.784 | 0.499 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0795 | 0.0084 | 51 | 49 | 2 | 0.031 | 0.0006 | 0.001 | 6 | 0.783 | 0.498 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0798 | 0.0083 | 51 | 49 | 2 | 0.034 | 0.0007 | 0.001 | 6 | 0.786 | 0.501 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0795 | 0.0086 | 51 | 49 | 2 | 0.027 | 0.0005 | 0.001 | 6 | 0.786 | 0.501 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0795 | 0.0086 | 51 | 49 | 2 | 0.027 | 0.0005 | 0.001 | 6 | 0.786 | 0.501 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0784 | 0.0084 | 51 | 49 | 2 | 0.031 | 0.0006 | 0.001 | 6 | 0.784 | 0.499 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0784 | 0.0084 | 51 | 49 | 2 | 0.028 | 0.0005 | 0.001 | 6 | 0.784 | 0.499 |
| `7770bef` | 2026-12-15 | 5/5 | 0.0789 | 0.0084 | 51 | 49 | 2 | 0.029 | 0.0006 | 0.001 | 6 | 0.785 | 0.5 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0786 | 0.0084 | 51 | 49 | 2 | 0.029 | 0.0006 | 0.001 | 6 | 0.784 | 0.499 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0797 | 0.0085 | 51 | 49 | 2 | 0.03 | 0.0006 | 0.001 | 6 | 0.784 | 0.499 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0792 | 0.0085 | 51 | 49 | 2 | 0.03 | 0.0006 | 0.001 | 6 | 0.785 | 0.5 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0799 | 0.0086 | 51 | 49 | 2 | 0.029 | 0.0006 | 0.001 | 6 | 0.789 | 0.504 |
| `de79529` | 2026-12-20 | 3/3 | 0.0799 | 0.0085 | 51 | 49 | 2 | 0.029 | 0.0006 | 0.001 | 6 | 0.789 | 0.505 |

### `test_ac4_005_confirmar_y_cancelar_a_la_vez`

| Campo | Valor |
| --- | --- |
| Salud | 100/100 |
| Última ejecución | de79529 (2026-12-20 02:55:57) |
| Commits ejecutados | 66 |
| Primer commit PASSED | da01bef (2026-11-02 11:00:27) |
| Repeticiones PASSED (última ejecución) | 3/3 |
| Caso de prueba | [AC4-005] |
| Archivo de implementación | src/solicitudes/tests/test_confirmacion_de_reserva.py |
| Criterio de aceptación | AC4: Resultado de confirmar o cancelar |
| Descripción del criterio | Si el usuario hace clic en "Confirmar", el sistema debe redirigirlo a una página de éxito y cambiar el estado de la reserva a "Confirmado". Flujo análogo si se da clic en "Cancelar reserva". La página de éxito es Mis solicitudes con un aviso del resultado. |
| Descripción del caso de prueba | Confirmar y cancelar a la vez (garantizar que si se confirma y se cancela la misma reserva al mismo tiempo, queda en un solo estado coherente) |
| Nota | La simultaneidad se reproduce en secuencia entre dos pestañas. `cancelar_solicitud` bloquea la fila y `confirmar_solicitud` es un UPDATE condicionado, así que en producción una espera a la otra. |

| Métrica | Último | Mín. hist. | Mediana (OK) | Promedio (OK) | Obj. (100) | Tipo obj. | Máx. hist. | Score |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Ejecución | 0.0363 | 0.0351 | 0.0363 | 0.0364 | 0.0363 | Mediana | 0.0387 | 100 |
| Verificación | 0.002 | 0.0019 | 0.002 | 0.00197 | 0.002 | Mediana | 0.0021 | 100 |
| Consultas DB | 30 | 30 | 30 | 30 | 30 | Mediana | 30 | 100 |
| Lectura | 26 | 26 | 26 | 26 | 26 | Mediana | 26 | 100 |
| Escritura | 4 | 4 | 4 | 4 | 4 | Mediana | 4 | 100 |
| T. DB total | 0.015 | 0.004 | 0.016 | 0.0155 | 0.016 | Mediana | 0.019 | 100 |
| T. DB prom. | 0.0005 | 0.0001 | 0.0005 | 0.000515 | 0.0005 | Mediana | 0.0006 | 100 |
| Consulta lenta | 0.001 | 0.001 | 0.001 | 0.001 | 0.001 | Mediana | 0.001 | 100 |
| Duplicadas (abs.) | 0 | 0 | 0 | 0 | ≤2 | Absoluta | 0 | 100 |
| Mem. peak | 0.555 | 0.551 | 0.552 | 0.756 | 0.552 | Mediana | 2.39 | 100 |
| Mem. final | 0.16 | 0.156 | 0.157 | 0.361 | 0.157 | Mediana | 1.99 | 100 |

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
| `124ae67` | 2026-10-05 | 0/5 | 0.0001 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.00405 | 0.00273 |
| `73fdaab` | 2026-10-05 | 0/5 | 0.0099 | 0 | 6 | 5 | 1 | 0.004 | 0.0007 | 0.001 | 0 | 0.432 | 0.107 |
| `4ce86c7` | 2026-10-05 | 0/5 | 0.0101 | 0 | 6 | 5 | 1 | 0.005 | 0.0008 | 0.001 | 0 | 0.433 | 0.108 |
| `c199a04` | 2026-10-05 | 0/2 | 0.0105 | 0 | 6 | 5 | 1 | 0.005 | 0.0008 | 0.001 | 0 | 0.432 | 0.107 |
| `9e699cd` | 2026-10-05 | 0/2 | 0.0103 | 0 | 6 | 5 | 1 | 0.005 | 0.0008 | 0.001 | 0 | 0.432 | 0.107 |
| `09db5d1` | 2026-10-06 | 0/5 | 0.0101 | 0 | 6 | 5 | 1 | 0.006 | 0.001 | 0.001 | 0 | 0.433 | 0.108 |
| `528b490` | 2026-10-06 | 0/2 | 0.0106 | 0 | 6 | 5 | 1 | 0.005 | 0.0008 | 0.001 | 0 | 0.432 | 0.108 |
| `45106e9` | 2026-10-09 | 0/5 | 0.0102 | 0 | 6 | 5 | 1 | 0.005 | 0.0008 | 0.001 | 0 | 0.432 | 0.108 |
| `27d62e3` | 2026-10-09 | 0/2 | 0.0103 | 0 | 6 | 5 | 1 | 0.005 | 0.0008 | 0.001 | 0 | 0.433 | 0.108 |
| `f8fdf0a` | 2026-10-09 | 0/2 | 0.0105 | 0 | 6 | 5 | 1 | 0.006 | 0.001 | 0.001 | 0 | 0.432 | 0.108 |
| `5f0ab22` | 2026-10-09 | 0/2 | 0.0105 | 0 | 6 | 5 | 1 | 0.006 | 0.001 | 0.001 | 0 | 0.433 | 0.108 |
| `5980ffd` | 2026-10-09 | 0/2 | 0.0104 | 0 | 6 | 5 | 1 | 0.006 | 0.001 | 0.001 | 0 | 0.432 | 0.108 |
| `94b675a` | 2026-10-09 | 0/5 | 0.0099 | 0 | 6 | 5 | 1 | 0.005 | 0.0008 | 0.001 | 0 | 0.432 | 0.107 |
| `2865189` | 2026-10-20 | 0/5 | 0.0101 | 0 | 6 | 5 | 1 | 0.005 | 0.0008 | 0.001 | 0 | 0.432 | 0.107 |
| `0036d3b` | 2026-10-30 | 0/5 | 0.0101 | 0 | 6 | 5 | 1 | 0.005 | 0.0008 | 0.001 | 0 | 0.431 | 0.107 |
| `8d11c4c` | 2026-11-02 | 0/5 | 0.0104 | 0 | 6 | 5 | 1 | 0.005 | 0.0008 | 0.001 | 0 | 0.432 | 0.107 |
| `da01bef` | 2026-11-02 | 5/5 | 0.0351 | 0.002 | 30 | 26 | 4 | 0.004 | 0.0001 | 0.001 | 0 | 0.553 | 0.159 |
| `29a9106` | 2026-11-02 | 5/5 | 0.0365 | 0.0019 | 30 | 26 | 4 | 0.018 | 0.0006 | 0.001 | 0 | 0.552 | 0.157 |
| `48375c8` | 2026-11-02 | 3/3 | 0.0365 | 0.0019 | 30 | 26 | 4 | 0.018 | 0.0006 | 0.001 | 0 | 0.552 | 0.157 |
| `b906a21` | 2026-11-02 | 3/3 | 0.0365 | 0.0019 | 30 | 26 | 4 | 0.018 | 0.0006 | 0.001 | 0 | 0.552 | 0.157 |
| `b706282` | 2026-11-02 | 5/5 | 0.0364 | 0.002 | 30 | 26 | 4 | 0.018 | 0.0006 | 0.001 | 0 | 0.554 | 0.159 |
| `e61af05` | 2026-11-03 | 3/3 | 0.0364 | 0.002 | 30 | 26 | 4 | 0.018 | 0.0006 | 0.001 | 0 | 0.553 | 0.158 |
| `2aa7fc9` | 2026-11-09 | 5/5 | 0.0352 | 0.002 | 30 | 26 | 4 | 0.014 | 0.0005 | 0.001 | 0 | 0.553 | 0.158 |
| `be6edc7` | 2026-11-09 | 3/3 | 0.0352 | 0.0019 | 30 | 26 | 4 | 0.014 | 0.0005 | 0.001 | 0 | 0.554 | 0.159 |
| `561bba1` | 2026-11-09 | 5/5 | 0.0363 | 0.0019 | 30 | 26 | 4 | 0.015 | 0.0005 | 0.001 | 0 | 0.552 | 0.157 |
| `d7a12ff` | 2026-11-09 | 5/5 | 0.036 | 0.0019 | 30 | 26 | 4 | 0.016 | 0.0005 | 0.001 | 0 | 0.553 | 0.158 |
| `72ac1e6` | 2026-11-10 | 5/5 | 0.0383 | 0.002 | 30 | 26 | 4 | 0.015 | 0.0005 | 0.001 | 0 | 2.39 | 1.99 |
| `0190b2b` | 2026-11-10 | 5/5 | 0.0387 | 0.0019 | 30 | 26 | 4 | 0.017 | 0.0006 | 0.001 | 0 | 2.39 | 1.99 |
| `725d165` | 2026-11-10 | 3/3 | 0.0384 | 0.0019 | 30 | 26 | 4 | 0.016 | 0.0005 | 0.001 | 0 | 2.39 | 1.99 |
| `9d2b77c` | 2026-11-10 | 5/5 | 0.0361 | 0.002 | 30 | 26 | 4 | 0.012 | 0.0004 | 0.001 | 0 | 0.551 | 0.156 |
| `fe9d8f1` | 2026-11-23 | 5/5 | 0.0364 | 0.0021 | 30 | 26 | 4 | 0.016 | 0.0005 | 0.001 | 0 | 0.551 | 0.156 |
| `50acfac` | 2026-11-23 | 3/3 | 0.0364 | 0.002 | 30 | 26 | 4 | 0.016 | 0.0005 | 0.001 | 0 | 0.551 | 0.156 |
| `63c714a` | 2026-12-10 | 5/5 | 0.0361 | 0.002 | 30 | 26 | 4 | 0.015 | 0.0005 | 0.001 | 0 | 0.551 | 0.156 |
| `e6f50ac` | 2026-12-10 | 5/5 | 0.0358 | 0.002 | 30 | 26 | 4 | 0.015 | 0.0005 | 0.001 | 0 | 0.552 | 0.157 |
| `287be7d` | 2026-12-10 | 3/3 | 0.0358 | 0.002 | 30 | 26 | 4 | 0.015 | 0.0005 | 0.001 | 0 | 0.551 | 0.156 |
| `69c938b` | 2026-12-15 | 5/5 | 0.0362 | 0.002 | 30 | 26 | 4 | 0.017 | 0.0006 | 0.001 | 0 | 0.551 | 0.156 |
| `eed76db` | 2026-12-15 | 3/3 | 0.0362 | 0.002 | 30 | 26 | 4 | 0.017 | 0.0006 | 0.001 | 0 | 0.551 | 0.156 |
| `7770bef` | 2026-12-15 | 5/5 | 0.036 | 0.002 | 30 | 26 | 4 | 0.016 | 0.0005 | 0.001 | 0 | 0.551 | 0.156 |
| `d9c19fc` | 2026-12-15 | 5/5 | 0.0356 | 0.002 | 30 | 26 | 4 | 0.016 | 0.0005 | 0.001 | 0 | 0.551 | 0.156 |
| `0ee34aa` | 2026-12-20 | 5/5 | 0.0359 | 0.002 | 30 | 26 | 4 | 0.014 | 0.0005 | 0.001 | 0 | 0.552 | 0.157 |
| `5f55e1f` | 2026-12-20 | 5/5 | 0.0369 | 0.0019 | 30 | 26 | 4 | 0.019 | 0.0006 | 0.001 | 0 | 0.553 | 0.158 |
| `758fc2d` | 2026-12-20 | 5/5 | 0.0363 | 0.002 | 30 | 26 | 4 | 0.015 | 0.0005 | 0.001 | 0 | 0.554 | 0.159 |
| `de79529` | 2026-12-20 | 3/3 | 0.0363 | 0.002 | 30 | 26 | 4 | 0.015 | 0.0005 | 0.001 | 0 | 0.555 | 0.16 |
