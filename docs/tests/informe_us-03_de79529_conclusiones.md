# Conclusiones del cruce: informe US-03 (de79529) frente a casos y pruebas

| Dato | Valor |
| --- | --- |
| Fecha del análisis | 2026-12-21 |
| Rama | `fix/casos-prueba` (sobre `main` en `de79529`) |
| Informe analizado | `docs/tests/informe_us-03_de79529.md` (20 tests, 66 commits, salud global 75/100, 0 excluidos por etiqueta) |
| Datos crudos | `docs/tests/1-us-03.csv` (5497 líneas, 20 columnas) |
| Casos documentados | `docs/tests/us-03-notificacion-para-confirmar-la-reserva.md` |
| Implementación de las pruebas | `src/solicitudes/tests/test_confirmacion_de_reserva.py` |
| Código revisado (solo lectura) | `src/solicitudes/services.py` (`confirmar_solicitud`, `_avisar_cancelacion`, `cancelar_solicitud`, `recordar_confirmaciones`), `src/solicitudes/models.py` (`por_confirmar`, `puede_confirmarse`, `confirmar_hasta`, `inicio`, `puede_cancelarse`), `src/solicitudes/views.py` (`confirmar`, `cancelar`, `bloques_dia`), `src/solicitudes/management/commands/recordar_confirmaciones.py`, `src/notificaciones/services.py` (`avisar`), `src/notificaciones/templates/notificaciones/recordatorio.txt`, `src/solicitudes/templates/solicitudes/_base.html`, `_aviso_confirmar.html` y `_tabla_historial.html`, `src/configuracion/models.py` (`Parametros.cargar`), `docker-compose.yml` (servicio `tareas`), `src/conftest.py`, `src/utiles_pruebas.py` |
| Motor de salud revisado | `../qa-metricas`: `src/domain.js` y `config.json` |
| Heredado del ciclo anterior | 5 Observaciones QA; 1 Nota `Ajuste de salud:`, 0 `Posible falso positivo:`, 0 `Costo explicado:`, 0 `Depende de ADR` |
| Supuestos | (1) `<hash7>` = `de79529`: coincide con «Último commit» del informe, con el último commit del CSV y con la cabeza de `main`; hay un solo informe de la herramienta para US-03. (2) El código de producción de la rama es el de `de79529`: la rama solo agrega commits de pruebas y documentos, y `src/` difiere de `main` solo en pruebas, `conftest.py` y `utiles_pruebas.py`. (3) La subida de cada métrica, para calcular N, se cuenta desde el primer PASSED (`da01bef`); `758fc2d` (US-04) es ajeno a US-03. (4) Las reproducciones usan SQLite; los conteos de consultas coincidieron con el CSV en todos los commits medidos (E6, P1). (5) El pico global de memoria (C-2) se atribuye al entorno del runner, como en los informes de conclusiones de US-04, US-05 y US-07; no se reprodujo. (6) Si los feriados cuentan como días hábiles no está decidido: la corrección de D-1 cuenta solo sábados y domingos hasta que lo decida ADR-03-03 (propuesto aquí). (7) La consulta del asistente de AC4-002 se queda en Ejecución: es una petición HTTP y la Verificación no hace peticiones (qa-1, 7.2) |

Este documento es la única salida del pipeline 3. No modifica el `.md` de la historia, el `.py`, el CSV ni el informe de la herramienta: cada hallazgo lleva su destino y lo aplica el pipeline 4 (`docs/tests/qa-4-consumir-los-informes-de-conclusiones.md`).

## Contenido

1. Cómo leer este informe
2. Resumen
3. Método y pruebas realizadas
4. Causas transversales (C-1 a C-7)
5. Defectos reales (D-1 a D-5) y observaciones reales menores (R-1 y R-2)
6. Análisis test por test
7. Salud global recalculada
8. Recomendaciones ordenadas
9. Referencias

---

## 1. Cómo leer este informe

Cada test se juzga en dos niveles, porque pueden ser falsos por separado:

- **Resultado** (PASSED, FAILED o SKIPPED): ¿el test pasa o falla por la razón que dice probar? Un **falso positivo del resultado** es un test que pasa aunque el criterio no se cumple, o que falla por algo que no es un defecto.
- **Salud** (las métricas del informe): ¿la baja de salud refleja un cambio real del código de US-03? Un **falso positivo de salud** es una métrica baja que no se debe a US-03: un artefacto de la herramienta, código de otra historia medido dentro del test, ruido de medición.

Los veredictos y los destinos son los del pipeline 3 del ciclo QA (`docs/tests/qa-3-escribir-el-informe-de-conclusiones.md`, sección 10). Cada punto de «Qué hacer» empieza con su destino: A.1 Observación QA, A.2 corrección por código, A.3 `posible_falso_positivo`, A.4 Nota y ajuste de salud, A.5 ADR, A.6 informe rezagado, B pendientes de la herramienta.

Las causas que se repiten en muchos tests se explican una vez en la sección 4 (C-n, con su tipo: FP, X, V, documental u operativo) y cada test las cita. Los defectos reales son D-n y las observaciones reales menores R-n (sección 5).

---

## 2. Resumen

1. **De los 20 tests: 13 sanos, 0 con resultado real y salud FP, 0 con un costo necesario, 7 con un defecto real, 0 no implementados y 0 con un posible falso positivo del resultado.** Los 7 son los 5 tests que fallan (D-1 a D-5) y dos que pasan con una observación menor (R-1 en AC2-002, R-2 en AC4-002). La única baja de salud de un test que pasa, AC4-002 (92), es además un falso positivo de salud (C-1).
2. **Hay cinco defectos y dos costos evitables, todos reproducidos fuera de pytest.**
   - D-1 (Alta, AC1-001): la tarea cuenta el plazo en días corridos; la reserva del lunes se recuerda el sábado y la del martes, el domingo (E1).
   - D-2 (Alta, AC1-006): por la misma causa, el plazo configurado en 4 días hábiles no avisa la reserva del miércoles siguiente; hace falta configurar 6 (E3).
   - D-3 (Baja, AC1-002): la tarea envía a cualquier hora, también a las 00:05, 03:00 y 07:59 (E2).
   - D-4 (Baja, AC3-001): el correo no incluye el motivo de la reserva (E4).
   - D-5 (Media, AC3-002): el correo es solo texto plano, sin versión HTML ni botones (E5).
   - R-1 (Baja, AC2-002): Mis solicitudes lee dos veces las reservas por confirmar en cada carga de «Próximas» (E7).
   - R-2 (Baja, AC4-002): cancelar lee dos veces la reserva y sus bloques, y una vez más cada bloque (E8).
3. **La mayor causa de la salud baja son los fallos de D-1 a D-5, y no hay ninguna regresión de US-03.** Los 5 tests que fallan valen 0 y bajan el global de 100 a 75. Entre los 15 que pasan, la única baja es AC4-002, por código de US-02 (`d7a12ff`), US-05 (`7770bef`) y US-04 (`758fc2d`) que corre en su Ejecución al consultar el asistente (C-1). Ningún commit de US-03 posterior a `da01bef` cambió las métricas.
4. **Salud global:**
   - herramienta: 75;
   - reproducida (M1): 74,6, con las 20 saludes y todas las métricas iguales al informe;
   - prevista tras el consumo, con el ajuste de AC4-002: 74,95 (AC4-002 pasa de 92 a 99);
   - los 15 tests que pasan: 99,5 sin ajustes y 99,9 con él.
5. **Ningún test pasa o falla sin probar lo que dice.** Hay dos fragilidades que conviene cerrar antes de corregir los defectos:
   - AC3-002 aceptaría un correo de texto plano que escriba «Confirmar asistencia»: no exige la versión HTML que pide AC3 (ADR-03-02).
   - AC1-004 y AC2-003 mueven el día parcheando solo `timezone.localdate` y dejan `timezone.now` en otro día. Si la corrección de D-1 o de D-3 lee la fecha de `timezone.localtime()`, la variante «al día siguiente» de AC1-004 deja de probar el día siguiente y AC2-003 falla sin defecto (C-6).
6. **Lo heredado:**
   - Observaciones QA: las 5 siguen, porque los 5 defectos persisten en `de79529`. Se reescriben: citan `d9c19fc` y la línea 592, dicen que los avisos salen «a las 00:05», y la de AC3-002 deja abierta una subida a Alta que ADR-03-02 ya cerró (C-5).
   - Ajuste de salud de AC4-002: se vuelve a proponer con N recalculados (90, 90, 90) y nombrando también `758fc2d`. La parte de `memoria_final_mb` se quita, porque la métrica ya da 100 sin ajuste.
   - La Nota de AC1-001 dice que la tarea «solo envía desde las 08:00»: hoy no es cierto (D-3).
7. **Riesgos operativos:**
   - el CSV no tiene filas ajenas a la medición (0 de 5496) y sus filas copiadas difieren de las propias en menos de 2 KB de memoria (M4);
   - la comprobación de integridad encontró cambiados durante la sesión `docs/tests/us-17-restringir-bloques.md` y `docs/tests/us-20-modificar-el-formulario-de-check-out.md`, que este análisis no tocó (C-7);
   - el árbol de trabajo tiene cambios sin commit de otras sesiones en `docs/adr/` y `docs/tests/`; ninguno toca los archivos de US-03.

---

## 3. Método y pruebas realizadas

| N.º | Prueba | Resultado |
| --- | --- | --- |
| M1 | Reimplementación en Python de `scoreMetric`, `toleranciaRuido`, `minimoEspecialDe`, `limiteCeroDe`, `puntajeEvolutivo`, `escalonPersistenteDe`, la agregación por commit de `analyze` (mínimo en tiempos, filas propias sobre copiadas en conteos y memoria) y `aplicarAjusteSaludAPuntaje`, con `config.json` y el orden de `git rev-list --first-parent main` | Las 20 saludes y las puntuaciones por métrica son iguales a las del informe (0 diferencias); en AC4-002, `consultas_db` 88, `consultas_lectura` 87 y `memoria_peak_mb` 46. Global 74,60, que el informe redondea a 75 |
| M2 | Serie por commit de cada métrica de los 15 tests con PASSED y commit de cada salto (scripts 12.1 y 12.3), cruzados con `git show --stat` | Conteos constantes desde el primer PASSED en 14 tests. AC3-003 baja 1 consulta en `0ee34aa` (US-01). AC4-002 sube 1 en `d7a12ff`, `7770bef` y `758fc2d`. Memoria: escalones chicos de `e61af05` (11 a 30 KB) en 5 tests y el pico global de C-2 |
| M3 | Tramos de resultado por commit con su mensaje (script 12.2) | `ERROR` de `e940d8f` a `aacc396` (no hay proyecto que colectar); `TypeError` por el campo `fecha` de `f6ba198` a `b7b9a84`; `FieldDoesNotExist` (`resuelta_por`) en `78208b6`; faltan el comando y las rutas hasta `73fdaab` y `da01bef` (C-3). Desde `da01bef`, 27 commits: 15 tests pasan siempre y 5 fallan siempre con el mismo mensaje del oráculo |
| M4 | Ruido de memoria sobre código idéntico: 135 pares de fila copiada y fila propia del mismo commit | Pico: mediana 0,27 KB, p90 0,86 KB, máximo 1,62 KB. Final: mediana 0,32 KB, p90 0,95 KB, máximo 1,87 KB. 0 pares superan los 8 KB de `TOLERANCIA_MIN`: la tolerancia cubre el ruido de US-03 |
| M5 | Lectura de los 20 casos del `.md`, las 20 funciones del `.py`, `conftest.py`, `utiles_pruebas.py`, los ADR de US-03 y generales, y el código de `main` que ejercitan | Observaciones de oráculo, fase y reloj en cada test (sección 6) |
| E1 | Script Django en `de79529`: `recordar_confirmaciones` a las 10:00 de cada día del 24 al 31 de diciembre, con plazo 2 y una reserva aceptada en cada día hábil siguiente | Jueves 24 y viernes 25: 0 avisos. Sábado 26: avisa la del lunes 28. Domingo 27: la del martes 29. Lunes 28: la del miércoles 30. Miércoles 30: la del viernes 1. El plazo se cuenta en días corridos |
| E2 | Jueves 24 a las 00:05, 03:00 y 07:59, con una reserva del viernes 25 | Las tres veces, «recordatorios enviados: 1» y un correo. Ni el servicio ni el comando miran la hora |
| E3 | Jueves 24 a las 10:00, reserva del miércoles 30 (4 días hábiles, 6 corridos), plazos 2, 4, 5 y 6 | 0, 0, 0 y 1 avisos: solo el plazo 6 (corrido) la avisa |
| E4 | Correo del recordatorio de una reserva con motivo propio; lectura de `recordatorio.txt` | Asunto «Confirma tu reserva de la sala de grabación del 30/12». El cuerpo trae número, fecha, área, horario, el plazo para confirmar (martes 29) y las dos direcciones completas; no trae el motivo, y la plantilla no usa `solicitud.motivo` |
| E5 | Clase y alternativas del mismo correo | `EmailMultiAlternatives` con `content_subtype` `plain` y `alternatives` vacío: no hay HTML ni los textos «Confirmar asistencia» y «Cancelar reserva» |
| E6 | Consultas por tramo de la Ejecución de AC4-002 en `da01bef`, `561bba1`, `d7a12ff`, `eed76db`, `7770bef`, `5f55e1f`, `758fc2d` y `de79529` (copias con `git archive` y las ayudas de la rama) | `POST` de cancelar: 13 (12 lecturas). Página de éxito: 11. Asistente (`horarios_ofrecidos`): 7, 7, 8, 8, 9, 9, 10, 10. Totales 31 → 32 → 33 → 34, iguales al CSV. Lo agregado: una lectura de `personas_area` (`d7a12ff`), el prefetch de `agenda_bloque_areas` (`7770bef`) y una segunda lectura de `configuracion_parametros` (`758fc2d`) |
| E7 | Consultas de `GET /solicitar/mis-solicitudes/` en `de79529`, vistas «Próximas» y «Anteriores», con una reserva por confirmar | Próximas: 11 consultas; duplicadas el `COUNT` de la paginación (US-09) y el `SELECT` de las reservas por confirmar, que piden `_aviso_confirmar.html` (línea 6) y `_tabla_historial.html` (línea 31). Anteriores: 8, con el `COUNT` dos veces. Explica las duplicadas de AC2-002 (4), AC2-003 (6), AC2-004 (4), AC4-001 (2) y AC4-004 (6) |
| E8 | `POST` de cancelar con reservas de 1, 2 y 3 bloques, registrando las consultas | 13, 14 y 15 consultas. Orden: sesión, usuario, grupo, la reserva (vista), sus bloques, la reserva (bloqueo), sus bloques otra vez, un `agenda_bloque` por bloque, `UPDATE`, el validador, el solicitante, los bloques (aviso), `personas_area`. Con la reserva bloqueada leída una vez con sus relaciones se ahorrarían unas 4 consultas con 1 bloque y 6 con 3 (estimación, no medida) |
| E9 | Memoria por tramo de la Ejecución de AC4-002 con `tracemalloc` en los mismos commits de E6 | Solo relativa (SQLite): el `POST` (~598 KB de pico) y la página (~250 KB) no cambian; el asistente pasa de 136 a 163 KB en `d7a12ff` y a 236 KB en `7770bef`. Mismo sentido y orden que los saltos del CSV (+14,8 y +72,5 KB) |
| E10 | Consultas duplicadas de AC1-004 y AC1-005 en una Ejecución con varias vueltas de la tarea | Las 3 duplicadas son el `SELECT` de `configuracion_parametros` repetido en cada vuelta y el de las reservas por avisar. La tarea no hace peticiones, así que toda la Ejecución es un solo segmento para el conteo por petición |
| P1 | Suite `-m us03` 3 veces en la copia, SQLite, por turnos | Las 3 veces: 15 pasan y 5 fallan (AC1-001, AC1-002, AC1-006, AC3-001, AC3-002), con los mismos mensajes del CSV. Los conteos de consultas y de duplicadas son iguales a los del último commit del CSV |

Límites del método:

- Las reproducciones usan SQLite y la herramienta PostgreSQL. Los conteos de consultas coincidieron siempre con el CSV (E6, P1); la memoria de E9 solo se usa para ver qué tramo crece, no para sus KB.
- E1 a E3 corren el servicio con el reloj fijado en fechas de diciembre de 2026. No prueban cómo trataría la corrección los feriados, que no están decididos (ADR-03-03).
- La concurrencia real de AC4-005 no se probó: ADR-G-12 acepta la prueba secuencial. La lectura del código confirma el bloqueo de fila al cancelar (`select_for_update`, línea 606) y el `UPDATE` condicionado al confirmar (línea 521).
- El ahorro de R-2 en E8 es una estimación por conteo de consultas repetidas; no se emuló la corrección.
- El pico de +1,8 MB (C-2) no se reprodujo: es del entorno del runner.

---

## 4. Causas transversales

### C-1. Código de otras historias dentro de la Ejecución (X)

**Qué pasa.**
- AC4-002 comprueba que el horario cancelado vuelve a ofrecerse consultando el asistente de US-02 dentro de la Ejecución (`horarios_ofrecidos`, una petición a `bloques_dia`). Ese tramo pasó de 7 a 10 consultas por tres commits ajenos a US-03: `d7a12ff` (PR #54, US-02) agrega una lectura de `personas_area`, `7770bef` (PR #65, US-05) el prefetch de las áreas de cada bloque y `758fc2d` (PR #69, US-04) una segunda lectura de `Parametros`. En memoria, `d7a12ff` suma 14,8 KB y `7770bef` 72,5 KB al pico.
- AC2-002, AC2-003, AC2-004, AC4-001, AC4-004 y la página de éxito de AC4-002 cargan Mis solicitudes (US-09), con su paginación (el `COUNT` duplicado de E7). Ese costo es constante desde `da01bef` y no baja ningún puntaje.
- `e61af05` (PR #49, identidad visual) sube de 11 a 30 KB la memoria de las páginas renderizadas en AC2-002, AC2-003, AC2-004, AC4-003 y AC4-004. La mediana lo absorbe: ningún puntaje cambia.

**Tests afectados.** AC4-002 (`consultas_db` 88, `consultas_lectura` 87, `memoria_peak_mb` 46). Sin efecto en la salud: AC2-002, AC2-003, AC2-004, AC4-001, AC4-003 y AC4-004.

**Evidencia.**
- E6 reparte la subida de 31 a 34 consultas una por una, con las mismas cifras que el CSV.
- E9 ubica el crecimiento de memoria en el tramo del asistente; el `POST` de cancelar y la página de éxito no cambian.
- `git show --stat d7a12ff 7770bef 758fc2d` no toca `cancelar_solicitud`, `confirmar_solicitud` ni `recordar_confirmaciones`.

**Cómo comprobarlo.** `consultas_db` de AC4-002 por commit en el CSV: 31 hasta `561bba1`, 32 en `d7a12ff`, 33 en `7770bef`, 34 en `758fc2d`. E6 repite la serie.

**Destino.**
- A.4: reemplazar el `Ajuste de salud:` heredado de AC4-002 por uno con N recalculado:

  | Métrica | Primer PASSED → último | Ajeno | N |
  | --- | --- | --- | --- |
  | `consultas_db` | 31 → 34 | 3 de 3 (`d7a12ff`, `7770bef`, `758fc2d`) | 90 |
  | `consultas_lectura` | 30 → 33 | 3 de 3 | 90 |
  | `memoria_peak_mb` | 511 → 607 KB (+97 KB) | 87 de 97 KB (`d7a12ff` +14,8, `7770bef` +72,5) | 90 |
  | `memoria_final_mb` | sin saltos | — | se quita el `sum_80` heredado: da 100 sin ajuste |

- A.4: reescribir la Nota de contexto de AC4-002: la consulta del asistente va en Ejecución porque el criterio pide ver el horario ofrecido de nuevo y la Verificación no hace peticiones (qa-1, 7.2).
- Lo demás de C-1 (Mis solicitudes, `e61af05`): ninguno. Es parte de la acción que el criterio pide observar y no baja la salud.

### C-2. Pico global de memoria de +1,8 MB (FP)

**Qué pasa.** En 17 tests la memoria sube a la vez unos 1877 KB y vuelve después, con el mismo código de US-03 y las mismas consultas:
- de `72ac1e6` a `725d165` (vuelve en `9d2b77c`): AC1-002, AC1-003, AC1-004, AC1-005, AC2-001, AC3-001, AC3-002, AC3-003, AC3-004, AC3-005, AC4-003, AC4-004 y AC4-005;
- de `d7a12ff` a `725d165`: AC2-002;
- solo en `d7a12ff`: AC2-003, AC2-004 y AC4-001 (en el pico de AC4-001, +1,72 MB).

No aparece en AC1-001, AC1-006 ni AC4-002.

**Tests afectados.** 17 de 20 (14 de los 15 que pasan). No cambia ningún puntaje: el último valor y la mediana no lo incluyen.

**Evidencia.** Script 12.1 (M2). Es el mismo pico que los informes de conclusiones de US-04, US-05 y US-07 documentan como del entorno del runner.

**Cómo comprobarlo.** `memoria_peak_mb` de AC1-003 por commit: 0,43 MB → 2,26 MB en `72ac1e6` → 0,43 MB en `9d2b77c`, con 4 consultas en todos.

**Destino.** B: evidencia para P-1 (test de control vacío por commit) en `../qa-metricas/docs/pendientes-calculo-de-salud.md`.

### C-3. Tramo anacrónico antes de `da01bef` (FP)

**Qué pasa.** Las pruebas de hoy corren sobre commits en que US-03 no existía: hasta `aacc396` no hay proyecto que colectar (`ERROR`); de `f6ba198` a `b7b9a84` `Solicitud` no acepta `fecha` (`TypeError`), en `78208b6` falta `resuelta_por` (`FieldDoesNotExist`) y en `124ae67` faltan el comando y la ruta `confirmar_solicitud`. La confirmación llega en `73fdaab` (PR #29) y el recordatorio y la cancelación en `da01bef` (PR #44).

**Tests afectados.** Los 20. AC3-003 pasa desde `73fdaab` (42 commits); los demás pasan o fallan por el oráculo desde `da01bef` (27 commits).

**Evidencia.** Script 12.2 (M3). Los fallos anteriores a `da01bef` son de colección, de modelo o `NoReverseMatch`; ninguno es del oráculo. Los imports perezosos de `_recordar` (qa-1, 8.5) ya evitan que la colección falle desde `73fdaab`.

**Cómo comprobarlo.** `mensaje_error` de cualquier test en `124ae67` y en `73fdaab`.

**Destino.** Ninguno: la herramienta toma el objetivo de las PASSED y el resultado del último commit.

### C-4. Duplicadas entre vueltas de la tarea (FP)

**Qué pasa.** El conteo de duplicadas de `conftest.py` separa la Ejecución por petición (H-8). Los tests que corren la tarea varias veces no hacen peticiones, así que todas sus vueltas forman un solo segmento: la lectura de `Parametros` y la de las reservas por avisar, una por vuelta, cuentan como duplicadas.

**Tests afectados.** AC1-004 (3), AC1-005 (3), AC1-002 (2) y AC1-006 (1).

**Evidencia.** E10. Una sola vuelta de la tarea no repite ninguna consulta (AC1-003, AC2-001: 0 duplicadas).

**Cómo comprobarlo.** Correr dos veces `recordar_confirmaciones` dentro de un `CaptureQueriesContext` y comparar con una sola vuelta.

**Destino.** B: registrar en `../qa-metricas/docs/pendientes-calculo-de-salud.md` que H-8 segmenta solo por petición y que las llamadas directas a servicios o comandos quedan en un segmento. No baja la salud (las duplicadas no entran en ella), pero infla el top 10 del informe.

### C-5. Observaciones y Notas heredadas desactualizadas (documental)

**Qué pasa.**
- Las 5 Observaciones dicen «Defecto real en `main` (`d9c19fc`)». El defecto sigue en `de79529`.
- La de AC1-001 cita la línea 592 de `solicitudes/services.py`; hoy el filtro está en la línea 634.
- Las de AC1-001 y AC1-002 dicen que los avisos salen «a las 00:05». El contenedor `tareas` duerme 60 s al arrancar y después 3600 s entre vueltas (`docker-compose.yml`, líneas 51 a 53): la hora depende de cuándo arrancó, y lo que es cierto es que la primera vuelta después de medianoche ya envía.
- La de AC3-002 termina con «Si el equipo considera los botones parte del flujo principal, sube a Alta». ADR-03-02 está aceptado y fija el formato; el impacto no cambió, así que la prioridad queda en Media sin condicional.
- La Nota de AC1-001 dice que en producción la tarea «solo envía desde las 08:00 (ADR-03-01)». Es lo que decide el ADR, no lo que hace el sistema (D-3).

**Tests afectados.** AC1-001, AC1-002, AC1-006, AC3-001 y AC3-002.

**Evidencia.** `git show de79529:src/solicitudes/services.py | grep -n "fecha__lte=hoy"` (línea 634); `docker-compose.yml`; ADR-03-02; E2.

**Cómo comprobarlo.** Las mismas órdenes.

**Destino.** A.1: reescribir las 5 Observaciones con los textos de D-1 a D-5 (sección 5). A.4: reescribir la Nota de AC1-001.

### C-6. Fecha movida sin mover el reloj (FP)

**Qué pasa.** AC1-004 (la vuelta «al día siguiente») y AC2-003 (la alerta que desaparece cuando llega la fecha) parchean `django.utils.timezone.localdate` y dejan `timezone.now` en el lunes fijado por `_con_reloj`. Hoy funciona, porque `recordar_confirmaciones` y `por_confirmar` leen `localdate()`. Si una corrección lee la fecha o la hora de `timezone.localtime()` (D-3 necesita la hora; D-1 puede calcular el límite desde ahí), AC1-004 corre su vuelta «de mañana» otra vez el lunes y pasa sin probar el día siguiente, y AC2-003 sigue viendo la alerta y falla sin defecto.

**Tests afectados.** AC1-004 y AC2-003.

**Evidencia.** M5: líneas 239 y 421 del `.py`. El resto del archivo fija el reloj con `_con_reloj`.

**Cómo comprobarlo.** Cambiar en una copia `por_confirmar` para que use `timezone.localtime().date()`: AC2-003 falla en la aserción de la fecha llegada.

**Destino.** A.2: reemplazar los dos `mock.patch("django.utils.timezone.localdate", …)` por `_con_reloj(...)` con el momento del día siguiente (AC1-004) o de la fecha de la reserva (AC2-003) a las 10:00. Los guiones del `.md` no cambian: ya dicen «al día siguiente» y «llega su fecha».

### C-7. Operativo

**Qué pasa.**
- El CSV tiene 5496 filas, todas de commits de la primera línea de `main` (script 12.3: 0 ajenas).
- La comprobación de integridad de la huella tomada al empezar encontró cambiados `docs/tests/us-17-restringir-bloques.md` y `docs/tests/us-20-modificar-el-formulario-de-check-out.md`. Este análisis no los tocó: los cambió otra sesión o el usuario. Los archivos de US-03 (`.md`, CSV, informe), `conftest.py` y `utiles_pruebas.py` no cambiaron.

**Tests afectados.** Ninguno.

**Evidencia.** `LC_ALL=C sha256sum -c`; `git status`.

**Cómo comprobarlo.** Las mismas órdenes.

**Destino.** Operativo: avisar en el mensaje final.

---

## 5. Defectos reales y observaciones reales menores

### D-1. El plazo de confirmación se cuenta en días corridos (Alta). Caso AC1-001

**Qué pasa.** Defecto real desde `da01bef` hasta hoy (`de79529`). Con el plazo por defecto de 2 días, la tarea avisa la reserva del lunes el sábado y la del martes el domingo, y el jueves no avisa nada (E1). AC1 pide días hábiles: la reserva del lunes se avisa el jueves anterior (ADR-03-01, aceptado).

**Causa.** `recordar_confirmaciones` (`src/solicitudes/services.py`, línea 634) filtra con `fecha__lte=hoy + timedelta(days=plazo)`.

**Reproducción.** E1; AC1-001 falla en los 27 commits desde `da01bef` con «El jueves no se avisaron las reservas del lunes, a dos días hábiles: '2026-12-24 10:00 recordatorios enviados: 0'».

**Corrección.** Calcular la fecha límite sumando `plazo` días hábiles a hoy (saltando sábados y domingos; los feriados, según ADR-03-03) y filtrar con esa fecha.

**Impacto.** Para la reserva del lunes, el aviso y el plazo para confirmar caen en el fin de semana. Si el solicitante no confirma, la reserva cuenta como inasistencia (ADR-G-05) y alimenta las sanciones. La misma corrección resuelve D-2 y US-04 AC1-005.

**Destino.** A.1 (Alta): reescribir la Observación de AC1-001 con este texto (C-5).

### D-2. El plazo configurado no se cuenta en días hábiles (Alta). Caso AC1-006

**Qué pasa.** Defecto real desde `da01bef` hasta hoy (`de79529`). El plazo sí se lee de la configuración, pero con días corridos: un jueves, con el plazo en 4 días hábiles, la reserva del miércoles siguiente (4 hábiles, 6 corridos) no se avisa; solo se avisa con el plazo en 6 (E3).

**Causa.** La de D-1.

**Reproducción.** E3; AC1-006 falla desde `da01bef` con «Con el plazo de 4 días hábiles no se avisó la reserva del miércoles siguiente, a 4 días hábiles».

**Corrección.** La de D-1.

**Impacto.** Cambiar el plazo en el panel (US-04) no produce el efecto que espera el administrador cuando entre medio hay un fin de semana. Se mantiene en Alta porque comparte causa y corrección con D-1.

**Destino.** A.1 (Alta): reescribir la Observación de AC1-006 con este texto (C-5).

### D-3. La tarea envía avisos antes de las 08:00 (Baja). Caso AC1-002

**Qué pasa.** Defecto real desde `da01bef` hasta hoy (`de79529`). La tarea envía a cualquier hora: a las 00:05, 03:00 y 07:59 avisa igual que a las 10:00 (E2). En producción, la primera vuelta del contenedor `tareas` después de medianoche ya envía los avisos del día. AC1 dice que la tarea corre cada hora, pero solo envía desde las 08:00.

**Causa.** Ni `recordar_confirmaciones` ni el comando `recordar_confirmaciones` miran la hora, y el contenedor `tareas` corre la tarea en un bucle que duerme 3600 s (`docker-compose.yml`, líneas 51 a 53).

**Reproducción.** E2; AC1-002 falla desde `da01bef` con «Se enviaron avisos antes de las 08:00».

**Corrección.** Que `recordar_confirmaciones` no envíe ni marque nada si `timezone.localtime()` es anterior a las 08:00; la vuelta de las 08:00 o la siguiente envía lo pendiente.

**Impacto.** Correos de madrugada; no cambia el plazo para confirmar ni pone datos en riesgo. Cuando se corrija, el caso seguirá fallando en la aserción de las 10:00 hasta que se corrija D-1.

**Destino.** A.1 (Baja): reescribir la Observación de AC1-002 con este texto (C-5).

### D-4. El correo no incluye el motivo de la reserva (Baja). Caso AC3-001

**Qué pasa.** Defecto real desde `da01bef` hasta hoy (`de79529`). El resumen del recordatorio trae el número, la fecha, el área, el horario y el plazo para confirmar, pero no el motivo que pide AC3-001 (E4).

**Causa.** `src/notificaciones/templates/notificaciones/recordatorio.txt` no usa `solicitud.motivo`.

**Reproducción.** E4; AC3-001 falla desde `da01bef` con «El resumen del correo no incluye el motivo».

**Corrección.** Agregar el motivo a la plantilla. Al agregar la versión HTML (D-5), escapar el motivo en ella, porque la plantilla de texto usa `{% autoescape off %}` (AC3-005).

**Impacto.** El resumen es menos útil para reconocer la reserva; no cambia el flujo de confirmar o cancelar.

**Destino.** A.1 (Baja): reescribir la Observación de AC3-001 con este texto (C-5).

### D-5. El correo no tiene versión HTML ni botones (Media). Caso AC3-002

**Qué pasa.** Defecto real desde `da01bef` hasta hoy (`de79529`). El recordatorio es de texto plano (`content_subtype` `plain`, sin alternativas), sin los botones «Confirmar asistencia» y «Cancelar reserva»; solo trae las dos direcciones completas (E5). AC3 y ADR-03-02 (aceptado) piden un correo HTML con los dos botones que conserve la versión de texto plano.

**Causa.** `avisar` (`src/notificaciones/services.py`, línea 12) envía con `send_mail` solo el texto, y `recordatorio.txt` no tiene las etiquetas de las dos acciones.

**Reproducción.** E5; AC3-002 falla desde `da01bef` con «El correo no ofrece el botón «Confirmar asistencia»».

**Corrección.** Enviar el recordatorio con `EmailMultiAlternatives` y una plantilla HTML con los dos botones, conservando la versión de texto plano. Quien lo implemente escribe en el caso cómo se reconoce cada botón (ADR-G-14).

**Impacto.** Las dos acciones se pueden hacer desde los enlaces del texto; lo que no se cumple es el formato que exige AC3. ADR-03-02 ya fijó ese formato, así que la prioridad queda en Media sin condicional.

**Destino.** A.1 (Media): reescribir la Observación de AC3-002 con este texto, sin la frase «sube a Alta» (C-5).

### R-1. Mis solicitudes lee dos veces las reservas por confirmar (Baja). Caso AC2-002

**Qué pasa.** Desde `da01bef`, cada carga de «Próximas» en Mis solicitudes consulta dos veces las reservas por confirmar del usuario: una para la franja de aviso y otra para decidir si mostrar el texto de la tabla (E7). Las demás páginas del solicitante la consultan una vez.

**Causa.** `_aviso_confirmar.html` (línea 6, incluida en todas las páginas del solicitante por `_base.html`, línea 40) y `_tabla_historial.html` (línea 31, de `d50c83c`, dentro de `da01bef`) evalúan por separado `user.solicitudes.por_confirmar`, que es un `QuerySet` nuevo en cada acceso.

**Reproducción.** E7: 11 consultas en «Próximas», con el `SELECT` de las reservas por confirmar dos veces.

**Corrección.** Calcular `por_confirmar` una vez por petición (en la vista de Mis solicitudes o en un procesador de contexto) y usar ese valor en las dos plantillas. Ahorra 1 consulta por carga de «Próximas».

**Impacto.** Una consulta de más por carga; aparece como duplicada en AC2-002, AC2-003, AC2-004, AC4-001 y AC4-004. No baja la salud.

**Destino.** A.1 (Baja): Observación nueva en AC2-002.

### R-2. Cancelar lee dos veces la reserva y una vez cada bloque (Baja). Caso AC4-002

**Qué pasa.** Desde `da01bef`, el `POST` de cancelar hace 13 consultas con una reserva de 1 bloque y suma una por cada bloque más (14 y 15 con 2 y 3 bloques, E8). La vista lee la reserva y sus bloques; el servicio vuelve a leerlas al bloquear la fila, `puede_cancelarse` lee cada bloque (`inicio` recorre `solicitudes_bloques` sin el bloque precargado) y el aviso al validador lee de nuevo los bloques, el validador y el solicitante.

**Causa.** `cancelar_solicitud` (`src/solicitudes/services.py`, línea 606) bloquea con `select_for_update().filter(...).first()` sin `select_related` ni `prefetch_related`; `Solicitud.inicio` (`src/solicitudes/models.py`, línea 259) accede a `sb.bloque` de cada bloque.

**Reproducción.** E8.

**Corrección.** Leer la fila bloqueada con `select_for_update(of=("self",))` (como en la línea 375), `select_related("solicitante", "resuelta_por", "area")` y `prefetch_related("solicitudes_bloques__bloque")`, y pasar esa instancia a `puede_cancelarse` y a `_avisar_cancelacion`. Ahorro estimado: 4 consultas con 1 bloque y 6 con 3.

**Impacto.** Consultas de más en una acción poco frecuente; constante desde `da01bef`, no baja la salud.

**Destino.** A.1 (Baja): Observación nueva en AC4-002.

---

## 6. Análisis test por test

### AC1: Identificación diaria de las reservas por confirmar

#### Caso AC1-001 · Reservas aprobadas a dos días de su fecha

- **Salud:** 0, porque el último resultado es FAILED.
- **Resultado:** FAILED en los 27 commits desde `da01bef`, siempre con «El jueves no se avisaron las reservas del lunes, a dos días hábiles: '2026-12-24 10:00 recordatorios enviados: 0'». Antes, el tramo anacrónico de C-3.
- **Veredicto:** Defecto real (D-1).
- **Por qué:**
  - El oráculo es el de AC1 y ADR-03-01: el jueves a las 10:00 deben avisarse las reservas del lunes. E1 muestra que el jueves 24 se avisan 0 y que la del lunes 28 se avisa el sábado 26.
  - El mensaje no cambió en 27 commits: ningún cambio de `main` tocó el filtro de la línea 634.
  - Es uno de los 3 tests sin el pico de C-2: no tiene métricas que lo enmascaren ni que lo agraven.
- **Observaciones de la prueba:** ninguna. El reloj se fija con `_con_reloj` en el jueves siguiente y las reservas se crean relativas a ese día; el mensaje de la aserción trae la salida de la tarea, que basta para leer el fallo (qa-1, 8.4).
- **Qué hacer:**
  - A.1 (Alta): reescribir la Observación con el texto de D-1 (C-5).
  - A.4: reescribir la Nota: «en producción la corre el contenedor de tareas cada hora (docs/despliegue.md) y debe enviar solo desde las 08:00 (ADR-03-01); hoy no lo hace (AC1-002)».
  - A.5: proponer ADR-03-03, «¿Los feriados cuentan como días hábiles?». Hoy un feriado solo existe como bloqueo de la agenda con motivo feriado y nada en el sistema cuenta días hábiles; la decisión fija cómo corrige D-1 una reserva cuyo plazo cruza un feriado, y afecta también a US-04 AC1-005.
- **¿Se descarta con certeza?:** Sí: E1 reproduce el conteo en días corridos fuera de pytest, día por día.

#### Caso AC1-002 · Reservas fuera del plazo

- **Salud:** 0, porque el último resultado es FAILED.
- **Resultado:** FAILED en los 27 commits desde `da01bef` con «Se enviaron avisos antes de las 08:00». Antes, C-3.
- **Veredicto:** Defecto real (D-3).
- **Por qué:**
  - El caso falla en su primera aserción, la de las 07:59: E2 envía un aviso también a las 00:05 y a las 03:00.
  - Detrás de esa aserción hay otra que hoy también fallaría: a las 10:00 del jueves espera 2 avisos (viernes y lunes) y, con días corridos, solo se avisa el viernes; el lunes está a 4 días corridos (D-1).
  - Sus 2 duplicadas son las de C-4 (dos vueltas de la tarea); tiene el pico de C-2 de `72ac1e6` a `725d165`.
- **Observaciones de la prueba:** ninguna. La Nota explica por qué la reserva del viernes detecta la regla de las 08:00 con cualquier forma de contar los días.
- **Qué hacer:**
  - A.1 (Baja): reescribir la Observación con el texto de D-3 (C-5): «la primera vuelta después de medianoche» en lugar de «a las 00:05», y las líneas 51 a 53 de `docker-compose.yml`.
- **¿Se descarta con certeza?:** Sí: E2 lo reproduce a tres horas distintas y el código no tiene ninguna comparación con la hora.

#### Caso AC1-003 · Solicitudes que no corresponde notificar

- **Salud:** 100.
- **Resultado:** PASSED en los 27 commits desde `da01bef`.
- **Veredicto:** Sano.
- **Por qué:**
  - 4 consultas en todos los commits (3 lecturas y la escritura de la marca de la reserva de control): la tarea no lee nada de las 5 solicitudes excluidas, porque el filtro de `recordar_confirmaciones` ya las deja fuera.
  - La única variación de memoria es el pico de C-2 (0,43 → 2,26 MB en `72ac1e6`, de vuelta en `9d2b77c`).
- **Observaciones de la prueba:** ninguna. La reserva de control evita que el caso pase porque la tarea no avisa nada (qa-1, 6.3: «cada caso debe poder fallar»).
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí: el control avisa 1 y las 5 excluidas quedan sin marca en los 27 commits.

#### Caso AC1-004 · Ejecuciones repetidas de la tarea

- **Salud:** 100.
- **Resultado:** PASSED en los 27 commits desde `da01bef`.
- **Veredicto:** Sano.
- **Por qué:**
  - 8 consultas constantes por tres vueltas de la tarea: la primera avisa y marca (1 escritura), las otras dos solo leen.
  - Sus 3 duplicadas son las de C-4: `Parametros` y las reservas por avisar en cada vuelta (E10).
  - La vuelta «al día siguiente» mueve solo `localdate` (C-6). Hoy es correcta, porque la tarea lee `localdate()`.
- **Observaciones de la prueba:** C-6: la vuelta del día siguiente debe fijar `timezone.now` en el martes, no solo `localdate`, para seguir probando el día siguiente cuando D-1 o D-3 se corrijan.
- **Qué hacer:**
  - A.2: en el `.py`, cambiar `mock.patch("django.utils.timezone.localdate", …)` por `_con_reloj(_lunes_a_las(time(10, 0)) + timedelta(days=1))` en la tercera vuelta. El guion no cambia.
- **¿Se descarta con certeza?:** Sí para el resultado de hoy; la fragilidad de C-6 aparece recién con una corrección que lea la hora.

#### Caso AC1-005 · Recuperación tras una tarea detenida o un envío fallido

- **Salud:** 100.
- **Resultado:** PASSED en los 27 commits desde `da01bef`.
- **Veredicto:** Sano.
- **Por qué:**
  - 8 consultas constantes; las 3 duplicadas son de C-4 (dos vueltas, la primera con el envío fallido).
  - `memoria_final_mb` sube 8,2 KB en `d7a12ff`, apenas sobre la tolerancia; la mediana lo absorbe y la métrica da 100.
  - La lectura de la marca dentro de la Ejecución (`refresh_from_db`) está explicada en su Nota: hace falta entre la vuelta fallida y la siguiente.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí: el envío fallido deja la reserva sin marca y la vuelta siguiente la avisa en los 27 commits.

#### Caso AC1-006 · Plazo tomado de la configuración

- **Salud:** 0, porque el último resultado es FAILED.
- **Resultado:** FAILED en los 27 commits desde `da01bef` con «Con el plazo de 4 días hábiles no se avisó la reserva del miércoles siguiente, a 4 días hábiles». Antes, C-3.
- **Veredicto:** Defecto real (D-2).
- **Por qué:**
  - La primera parte del caso (con plazo 2, el miércoles no se avisa) pasa; falla la segunda, con plazo 4. E3 muestra que solo el plazo 6 la avisa: el plazo se lee de la configuración, pero se suma en días corridos.
  - Su 1 duplicada es de C-4. Como AC1-001, no tiene el pico de C-2.
- **Observaciones de la prueba:** ninguna. La Nota ya explica que «a dos días» es el valor por defecto (ADR-G-09) y por qué el miércoles detecta los días corridos.
- **Qué hacer:**
  - A.1 (Alta): reescribir la Observación con el texto de D-2 (C-5).
- **¿Se descarta con certeza?:** Sí: E3 lo reproduce con 4 valores del plazo.

### AC2: Notificación por correo y en la plataforma

#### Caso AC2-001 · Notificación por correo electrónico

- **Salud:** 100.
- **Resultado:** PASSED en los 27 commits desde `da01bef`.
- **Veredicto:** Sano.
- **Por qué:**
  - 4 consultas constantes, como AC1-003: una vuelta de la tarea con una sola reserva que avisar.
  - La memoria solo muestra C-2.
- **Observaciones de la prueba:** ninguna. Comprueba el destinatario único con dos solicitantes, lo que impide que un envío a todos pase.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC2-002 · Alerta dentro de la plataforma

- **Salud:** 100.
- **Resultado:** PASSED en los 27 commits desde `da01bef`.
- **Veredicto:** Defecto real (R-1).
- **Por qué:**
  - 26 consultas constantes: dos cargas de Mis solicitudes (11 cada una, antes y después de la tarea) y una vuelta de la tarea (4). Las 4 duplicadas son 2 por carga: el `COUNT` de la paginación (US-09) y la lectura repetida de las reservas por confirmar (R-1, E7).
  - El pico sube 19,1 KB en `e61af05` (identidad visual, C-1), absorbido por la mediana. El pico de C-2 aquí va de `d7a12ff` a `725d165`.
- **Observaciones de la prueba:** ninguna. La página se carga en Ejecución porque mostrar la alerta es la acción que pide el criterio.
- **Qué hacer:**
  - A.1 (Baja): Observación nueva con el texto de R-1.
- **¿Se descarta con certeza?:** Sí: E7 muestra la misma consulta dos veces con su plantilla de origen.

#### Caso AC2-003 · Alerta que desaparece al resolverse

- **Salud:** 100.
- **Resultado:** PASSED en los 27 commits desde `da01bef`.
- **Veredicto:** Sano.
- **Por qué:**
  - 48 consultas constantes: tres cargas de Mis solicitudes con una confirmación y una cancelación entre medio. Sus 6 duplicadas son las 2 de E7 en cada carga (incluye R-1).
  - Pico: +30,2 KB en `e61af05` y +10,0 KB en `0190b2b` (PR #55, auditoría de interfaz), ambos absorbidos. El pico de C-2 está solo en `d7a12ff`.
  - La variante «llega su fecha» parchea `localdate` con la fecha de la reserva (C-6).
- **Observaciones de la prueba:** C-6: si `por_confirmar` pasa a leer `timezone.localtime()`, el caso fallaría sin defecto, porque `timezone.now` sigue en el lunes.
- **Qué hacer:**
  - A.2: en el `.py`, cambiar `mock.patch("django.utils.timezone.localdate", return_value=tres.fecha)` por `_con_reloj(timezone.make_aware(datetime.combine(tres.fecha, time(10, 0))))`. El guion no cambia.
- **¿Se descarta con certeza?:** Sí para el resultado de hoy; C-6 es una fragilidad a futuro.

#### Caso AC2-004 · Alerta visible solo para su dueño

- **Salud:** 100.
- **Resultado:** PASSED en los 27 commits desde `da01bef`.
- **Veredicto:** Sano.
- **Por qué:**
  - 20 lecturas y 0 escrituras constantes: la tarea corre en Setup y la Ejecución solo carga Mis solicitudes como `luis@uach.cl` y como la dueña. Las 4 duplicadas son las 2 de E7 en cada carga.
  - Pico: +19,4 KB en `e61af05`, absorbido; C-2 solo en `d7a12ff`.
- **Observaciones de la prueba:** ninguna. La carga como la dueña es el control: impide que el caso pase porque la franja no se muestra a nadie.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí.

### AC3: Contenido y acciones del mensaje

#### Caso AC3-001 · Resumen de la reserva en el mensaje

- **Salud:** 0, porque el último resultado es FAILED.
- **Resultado:** FAILED en los 27 commits desde `da01bef` con «El resumen del correo no incluye el motivo». Antes, C-3.
- **Veredicto:** Defecto real (D-4).
- **Por qué:**
  - Las aserciones de la fecha, el horario y el área pasan; falla la del motivo. E4 confirma que la plantilla no lo usa.
  - Tiene el pico de C-2 de `72ac1e6` a `725d165`, sin efecto en el 0.
- **Observaciones de la prueba:** ninguna. El motivo es el de `_reserva`, «Grabación de clase», que no aparece en el asunto ni en la plantilla: el oráculo solo pasa si el correo incluye el motivo.
- **Qué hacer:**
  - A.1 (Baja): reescribir la Observación con el texto de D-4 (C-5).
- **¿Se descarta con certeza?:** Sí: E4 y la plantilla.

#### Caso AC3-002 · Botones «Confirmar asistencia» y «Cancelar reserva»

- **Salud:** 0, porque el último resultado es FAILED.
- **Resultado:** FAILED en los 27 commits desde `da01bef` con «El correo no ofrece el botón «Confirmar asistencia»». Antes, C-3.
- **Veredicto:** Defecto real (D-5).
- **Por qué:**
  - E5: el correo no tiene alternativa HTML ni los textos de los botones; las direcciones completas sí están.
  - El oráculo busca «Confirmar asistencia» en el cuerpo y en las alternativas juntos. Un correo de texto plano que escribiera ese texto pasaría sin la versión HTML que exige AC3 (ADR-03-02).
- **Observaciones de la prueba:** al oráculo le falta la versión HTML. AC3 dice «El correo va en HTML con los dos botones y conserva una versión de texto plano», y ningún guion lo verifica.
- **Qué hacer:**
  - A.1 (Media): reescribir la Observación con el texto de D-5, sin el condicional (C-5).
  - A.2: agregar en Verificación el guion «El mensaje tiene una versión HTML además del texto plano (ADR-03-02).» y en el `.py`, bajo él, `assert any(tipo == "text/html" for _, tipo in getattr(correo, "alternatives", [])), "El correo no tiene versión HTML (ADR-03-02)"`.
- **¿Se descarta con certeza?:** Sí que hoy es un defecto (E5). Sin el guion nuevo, el caso podría pasar en el futuro sin cumplir el formato.

#### Caso AC3-003 · Botones abiertos sin sesión iniciada

- **Salud:** 100.
- **Resultado:** PASSED en 42 commits, desde `73fdaab`: la confirmación llegó antes que el recordatorio (C-3).
- **Veredicto:** Sano.
- **Por qué:**
  - 7 → 6 consultas y 4 → 3 lecturas en `0ee34aa` (PR #67, corrección de US-01): el ingreso dejó de leer una vez de más. El objetivo es el `min_especial` 6, así que la baja no penaliza.
  - La memoria baja 10 KB en el mismo commit; fuera de eso, solo C-2.
- **Observaciones de la prueba:** ninguna. Las 3 escrituras son del ingreso, que es parte de la acción que pide el criterio: abrir el enlace sin sesión no escribe.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC3-004 · Botones usados sobre una reserva ajena

- **Salud:** 100.
- **Resultado:** PASSED en los 27 commits desde `da01bef`. De `73fdaab` a `8d11c4c`, `NoReverseMatch` de `cancelar_solicitud` (C-3).
- **Veredicto:** Sano.
- **Por qué:**
  - 16 lecturas y 0 escrituras constantes: las cuatro peticiones ajenas (abrir y enviar cada acción) responden sin escribir.
  - La memoria solo muestra C-2.
- **Observaciones de la prueba:** ninguna. Verifica también que la reserva no cambió en la base de datos, no solo la respuesta.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC3-005 · Robustez ante caracteres especiales o maliciosos

- **Salud:** 100.
- **Resultado:** PASSED en los 27 commits desde `da01bef`. Antes, C-3.
- **Veredicto:** Sano.
- **Por qué:**
  - 14 lecturas constantes en las páginas de confirmar y cancelar con el motivo malicioso.
  - La memoria solo muestra C-2.
  - Su Nota pide cubrir también el correo cuando tenga versión HTML; hoy el correo es texto plano, donde el escape no aplica.
- **Observaciones de la prueba:** ninguna nueva. Cuando se corrija D-5, el guion del correo de la Nota pasa a ser necesario; D-4 ya lo advierte en su corrección.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí para las páginas; el correo HTML no existe todavía.

### AC4: Resultado de confirmar o cancelar

#### Caso AC4-001 · Confirmación de la asistencia

- **Salud:** 100.
- **Resultado:** PASSED en los 27 commits desde `da01bef`.
- **Veredicto:** Sano.
- **Por qué:**
  - 17 consultas constantes (16 lecturas y el `UPDATE` condicionado de `confirmar_solicitud`). Las 2 duplicadas son las de E7 en la página de éxito.
  - El pico de C-2 aparece solo en `d7a12ff` (+1,72 MB); no hay otros saltos.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC4-002 · Cancelación de la reserva

- **Salud:** 92. Bajo 100: `consultas_db` 88, `consultas_lectura` 87, `memoria_peak_mb` 46. Con el ajuste propuesto, 99.
- **Resultado:** PASSED en los 27 commits desde `da01bef`.
- **Veredicto:** Defecto real (R-2); la baja de salud es un falso positivo (C-1).
- **Por qué:**
  - Consultas 31 → 32 en `d7a12ff` → 33 en `7770bef` → 34 en `758fc2d`, las tres en el tramo del asistente (E6). El `POST` de cancelar y la página de éxito no cambiaron.
  - Pico 511 → 607 KB: +14,8 KB en `d7a12ff` y +72,5 KB en `7770bef`, en el asistente (E9). La memoria final no tiene saltos y da 100.
  - Las 13 consultas del `POST` incluyen lecturas repetidas de la reserva y de sus bloques (R-2), constantes desde `da01bef`.
  - Sus 4 duplicadas: el usuario releído en el `POST`, las dos de la página de éxito (E7) y, desde `758fc2d`, `Parametros` en el asistente.
- **Observaciones de la prueba:** ninguna. La consulta del asistente va en Ejecución porque la Verificación no hace peticiones (qa-1, 7.2); la Nota debe decirlo.
- **Qué hacer:**
  - A.1 (Baja): Observación nueva con el texto de R-2.
  - A.4: reemplazar el `Ajuste de salud:` heredado por: «De la lectura de las áreas del solicitante en el asistente de US-02 (`d7a12ff`), de los bloques por área de US-05 (`7770bef`) y de la segunda lectura de los parámetros de US-04 (`758fc2d`) vienen `consultas_db` +3 de 3, `consultas_lectura` +3 de 3 y `memoria_peak_mb` +87 de 97 KB, que no son de US-03. Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90` descuentan esa parte», con el resto del texto heredado (N, tope 90 y cuándo quitarlas). Se quita `memoria_final_mb:sum_80`.
  - A.4: reescribir la Nota de contexto: «Ver de nuevo los horarios ofrecidos abre el asistente de US-02, así que también mide ese código (y el de US-04 y US-05). Va en Ejecución porque es una petición y el criterio pide ver el horario ofrecido de nuevo».
- **¿Se descarta con certeza?:** Sí: E6 reparte las 3 consultas una por una con las cifras del CSV, y E9 ubica la memoria en el asistente.

#### Caso AC4-003 · Protección frente a aperturas automáticas del enlace

- **Salud:** 100.
- **Resultado:** PASSED en los 27 commits desde `da01bef`. Antes, C-3.
- **Veredicto:** Sano.
- **Por qué:**
  - 14 lecturas y 0 escrituras constantes: los `GET` de los dos enlaces muestran la página del segundo clic sin cambiar la reserva.
  - `memoria_final_mb` sube 11,3 KB en `e61af05` (C-1), absorbido; además, C-2.
- **Observaciones de la prueba:** ninguna. Verifica en la base de datos que el estado no cambió, además de la página.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC4-004 · Acción repetida o fuera de plazo

- **Salud:** 100.
- **Resultado:** PASSED en los 27 commits desde `da01bef`. Antes, C-3.
- **Veredicto:** Sano.
- **Por qué:**
  - 51 consultas constantes (49 lecturas, 2 escrituras): las 2 escrituras son los `UPDATE` condicionados de las dos confirmaciones, que no cambian ninguna fila (`confirmar_solicitud`, línea 521); la cancelación repetida no escribe. Las 6 duplicadas son las 2 de E7 en cada una de las tres páginas de Mis solicitudes.
  - `e61af05` suma 11,6 KB al pico y 16,6 KB a la final, absorbidos; además, C-2.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC4-005 · Confirmar y cancelar a la vez

- **Salud:** 100.
- **Resultado:** PASSED en los 27 commits desde `da01bef`. Antes, C-3.
- **Veredicto:** Sano.
- **Por qué:**
  - 30 consultas constantes (26 lecturas, 4 escrituras).
  - La memoria solo muestra C-2.
  - Su Nota describe bien el mecanismo: `cancelar_solicitud` bloquea la fila (línea 606) y `confirmar_solicitud` hace un `UPDATE` condicionado al estado (línea 521).
- **Observaciones de la prueba:** ninguna. La prueba secuencial está aceptada en ADR-G-12; no prueba la carrera real (límites del método).
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí para lo que prueba; la concurrencia real queda fuera por decisión de ADR-G-12.

---

## 7. Salud global recalculada

| Escenario | Tests | Salud global |
| --- | --- | --- |
| Informe de la herramienta (sin correcciones, qa-2, 2.2) | 20 | 75 |
| Reproducción M1 | 20 | 74,6 (igual, por redondeo) |
| Previsión tras el consumo: ajuste de AC4-002 (`sum_90` en `consultas_db`, `consultas_lectura` y `memoria_peak_mb`), defectos en 0 | 20 | **74,95** |
| Solo los 15 tests que pasan, sin ajustes | 15 | 99,5 |
| Solo los 15 tests que pasan, con el ajuste de AC4-002 | 15 | 99,9 |

Tests que siguen bajo 100 en la previsión:

| Test | Salud | Causa restante |
| --- | --- | --- |
| AC1-001 | 0 | D-1 |
| AC1-002 | 0 | D-3 (y D-1 en su aserción de las 10:00) |
| AC1-006 | 0 | D-2 |
| AC3-001 | 0 | D-4 |
| AC3-002 | 0 | D-5 |
| AC4-002 | 99 | Resto del tope 90 de N (C-1): `consultas_db` 99, `consultas_lectura` 99, `memoria_peak_mb` 95 |

Con D-1 a D-5 corregidos, la previsión es que los 20 tests queden entre 99 y 100 en el ciclo siguiente.

**Lo que esto dice de la herramienta.**

- B: el pico global de +1,8 MB en 17 tests de US-03 es evidencia para P-1. No cambia ningún puntaje, pero un test de control lo habría marcado como global (C-2).
- B: el conteo de duplicadas por petición (H-8) no separa las vueltas de una tarea llamada directamente; registrar el caso en los pendientes (C-4).
- B: el informe Markdown no muestra la marca ⤴ del escalón (H-4) que sí muestra la vista web (`src/views.js`): en AC4-002 el escalón de `d7a12ff` en consultas y el de `7770bef` en el pico solo se ven en la web. Exportarla en `features/report/report.js`.

---

## 8. Recomendaciones ordenadas

| N.º | Qué | Dónde | Resuelve | Destino | Prioridad |
| --- | --- | --- | --- | --- | --- |
| 1 | Contar el plazo de confirmación en días hábiles | `solicitudes/services.py` (`recordar_confirmaciones`, línea 634) | D-1 y D-2 (AC1-001, AC1-006; también US-04 AC1-005) | A.1 | Alta |
| 2 | Enviar el recordatorio en HTML con los dos botones, conservando el texto plano | `notificaciones/services.py`, plantilla HTML nueva | D-5, AC3-002 | A.1 | Media |
| 3 | Exigir la versión HTML en el oráculo de AC3-002 | `.md` y `.py` de US-03 | AC3-002 | A.2 | Media |
| 4 | Decidir si los feriados (bloqueos con motivo feriado) cuentan como días hábiles: ADR-03-03 propuesto | `docs/adr/adr-us-03-notificacion-para-confirmar-la-reserva.md` | D-1, D-2 | A.5 | Media |
| 5 | Reemplazar el ajuste heredado de AC4-002 y reescribir su Nota | `.md` de US-03 | C-1, salud | A.4 | Media |
| 6 | Fijar el reloj con `_con_reloj` en AC1-004 y AC2-003 | `.py` de US-03 | C-6 | A.2 | Media |
| 7 | No enviar avisos antes de las 08:00 locales | `solicitudes/services.py` | D-3, AC1-002 | A.1 | Baja |
| 8 | Agregar el motivo al recordatorio (escapado en la versión HTML) | `recordatorio.txt` | D-4, AC3-001 | A.1 | Baja |
| 9 | Reescribir la Nota de AC1-001 (la regla de las 08:00 es lo decidido, no lo que hace hoy) | `.md` de US-03 | C-5 | A.4 | Baja |
| 10 | Leer las reservas por confirmar una vez por petición | `_aviso_confirmar.html`, `_tabla_historial.html`, vista de Mis solicitudes | R-1, AC2-002 | A.1 | Baja |
| 11 | Leer la reserva bloqueada una vez, con sus bloques y personas | `solicitudes/services.py` (`cancelar_solicitud`) | R-2, AC4-002 | A.1 | Baja |
| 12 | Evidencia para P-1, duplicadas entre vueltas de una tarea y escalón ⤴ en el Markdown | `../qa-metricas/docs/pendientes-calculo-de-salud.md`, `features/report/report.js` | C-2, C-4 | B | Baja |

Las Observaciones de D-1 a D-5 (filas 1, 2, 7 y 8) se reescriben sobre las heredadas, con los textos de la sección 5 (C-5).

---

## 9. Referencias

- Ciclo QA:
  - `docs/tests/qa-1-escribir-casos-de-prueba.md`, 6.3, 7.2, 7.3 y 8.4 a 8.6 (criterios de revisión de las pruebas);
  - `docs/tests/qa-2-medir-y-generar-el-informe.md`, 1.2 (runner con las pruebas de la rama), 2.2 (etiquetas quitadas), 5.3 (etiquetas), 5.5 (patrones) y 5.6 (cálculo de salud);
  - `docs/tests/qa-3-escribir-el-informe-de-conclusiones.md`, secciones 6 a 11;
  - `docs/tests/qa-5-trabajo-entre-ciclos.md`, 5.1 a 5.4 (prioridades, Observación QA y Notas).
- Decisiones de US-03 (`docs/adr/adr-us-03-notificacion-para-confirmar-la-reserva.md`):
  - ADR-03-01: tarea cada hora, envío desde las 08:00 y días hábiles (AC1-001, AC1-002, AC1-006);
  - ADR-03-02: correo HTML con botones y segundo clic (AC3-002, AC4-003).
- Decisiones generales (`docs/adr/adr-general.md`):
  - ADR-G-05: inasistencia (impacto de D-1);
  - ADR-G-09: plazo configurable, 2 por defecto (AC1-006);
  - ADR-G-12: concurrencia probada en secuencia (AC4-005);
  - ADR-G-14: literales por quien implementa (D-5);
  - ADR-G-22: división en US-03a y US-03b.
- Commits de `main` citados:
  - `e940d8f`, `02652a7` (#4), `aacc396` (#18), `f6ba198` (#19), `b7b9a84` (#25), `78208b6` (#27), `124ae67` (#28);
  - `73fdaab` (#29), `4ce86c7` (#30), `8d11c4c` (#43), `da01bef` (#44, con `d50c83c`), `29a9106` (#45), `e61af05` (#49);
  - `2aa7fc9` (#51), `561bba1` (#53), `d7a12ff` (#54), `72ac1e6` (#50), `0190b2b` (#55), `725d165` (#56), `9d2b77c` (#57);
  - `eed76db` (#64), `7770bef` (#65), `d9c19fc` (#66), `0ee34aa` (#67), `5f55e1f` (#68), `758fc2d` (#69), `de79529` (#70).
- Commits de la rama: `2c7b8a8` (consumo de las conclusiones de US-03 en `d9c19fc`), `723ea6f` (etiquetas quitadas).
- Herramienta:
  - `../qa-metricas/src/domain.js`: `analyze`, `scoreMetric`, `toleranciaRuido`, `minimoEspecialDe`, `limiteCeroDe`, `puntajeEvolutivo`, `escalonPersistenteDe`, `aplicarAjusteSaludAPuntaje`;
  - `../qa-metricas/config.json`;
  - `../qa-metricas/src/views.js` (marca ⤴) y `../qa-metricas/features/report/report.js`;
  - `../qa-metricas/docs/pendientes-calculo-de-salud.md`, H-4, H-8, P-1 y P-2.
