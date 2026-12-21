# Conclusiones del cruce: informe US-02 (de79529) frente a casos y pruebas

| Dato | Valor |
| --- | --- |
| Fecha del análisis | 2026-12-21 |
| Rama | `fix/casos-prueba` (sobre `main` en `de79529`) |
| Informe analizado | `docs/tests/informe_us-02_de79529.md` (66 tests, 66 commits, salud global 67/100, 0 excluidos por etiqueta) |
| Datos crudos | `docs/tests/1-us-02.csv` (18 243 líneas con la cabecera, 20 columnas) |
| Casos documentados | `docs/tests/us-02-solicitud-de-reserva.md` |
| Implementación de las pruebas | `src/solicitudes/tests/test_solicitud_reserva.py` |
| Código revisado (solo lectura) | `src/solicitudes/views.py` (`solicitar`, `_manejar_paso_confirmacion`), `src/solicitudes/services.py` (`revisar_acompanantes`, `obtener_dias_con_disponibilidad`, `marcas`, `guardar_solicitud_completa`, `motivo_horario_invalido`), `src/solicitudes/wizard.py` (`obtener_limites_reserva`), `src/solicitudes/calendar.py` (`AgendaCalendar`, `construir_calendario_contexto`), `src/solicitudes/models.py` (`SolicitudBloque.clean` y `save`), `src/solicitudes/forms.py`, `src/solicitudes/templates/solicitudes/solicitar.html`, `src/agenda/models.py` (`primera_fecha_pedible`, `Bloqueo`, `Motivo`), `src/configuracion/models.py` (`Parametros.cargar`), `src/conftest.py`, `src/utiles_pruebas.py` |
| Motor de salud revisado | `../qa-metricas`: `src/domain.js` y `config.json` (HEAD `1ab233f`), y `docs/pendientes-calculo-de-salud.md` |
| Heredado del ciclo anterior | 9 Observaciones QA; 42 Notas `Ajuste de salud:`, 0 `Posible falso positivo:`, 37 `Costo explicado:`, 0 `Depende de ADR` |
| Supuestos | (1) Historia US-02, `hash7` = `de79529`, que es a la vez el «Último commit» del informe, el último commit del CSV y `HEAD` de `main`. (2) El ajuste N se cuenta desde el último commit PASSED en que la métrica estaba dentro de objetivo + tolerancia; los saltos de `758fc2d` (US-04, #69) no se descuentan, porque su mayor parte es una repetición evitable dentro del código de US-02 (R-2) y la parte necesaria no se puede separar con certeza de la evitable. (3) No se proponen ajustes de las métricas de tiempo: los saltos de tiempo de `7770bef` existen, pero una sola máquina y una sola tanda de medición (todas las filas medidas el 2026-12-20) no dan certeza de cuánto es del commit y cuánto del ruido; quedan como Nota. (4) Las reproducciones se hicieron con SQLite (`DB_ENGINE=sqlite3`) en copias del scratchpad; las cifras de consultas coinciden con las del CSV (PostgreSQL), las duplicadas difieren en 1 en algunos tests. (5) El `.md` de la historia tiene un cambio sin confirmar del pipeline 2 (la etiqueta `sin_db` de AC5-007); se toma como vigente, porque es la que usó la herramienta |

Este documento es la única salida del pipeline 3. No modifica el `.md` de la historia, el `.py`, el CSV ni el informe de la herramienta: cada hallazgo lleva su destino y lo aplica el pipeline 4 (`docs/tests/qa-4-consumir-los-informes-de-conclusiones.md`).

## Contenido

1. Cómo leer este informe
2. Resumen
3. Método y pruebas realizadas
4. Causas transversales (C-1 a C-5)
5. Defectos reales (D-1) y observaciones reales menores (R-1 y R-2)
6. Análisis test por test
7. Salud global recalculada
8. Recomendaciones ordenadas
9. Referencias

---

## 1. Cómo leer este informe

Cada test se juzga en dos niveles, porque pueden ser falsos por separado:

- **Resultado** (PASSED, FAILED o SKIPPED): ¿el test pasa o falla por la razón que dice probar? Un **falso positivo del resultado** es un test que pasa aunque el criterio no se cumple, o que falla por algo que no es un defecto.
- **Salud** (las métricas del informe): ¿la baja de salud refleja un cambio real del código de US-02? Un **falso positivo de salud** es una métrica baja que no se debe a US-02: un artefacto de la herramienta, código de otra historia medido dentro del test, ruido de medición.

Los veredictos y los destinos son los del pipeline 3 del ciclo QA (`docs/tests/qa-3-escribir-el-informe-de-conclusiones.md`, sección 10). Cada punto de «Qué hacer» empieza con su destino: A.1 Observación QA, A.2 corrección por código, A.3 `posible_falso_positivo`, A.4 Nota y ajuste de salud, A.5 ADR, A.6 informe rezagado, B pendientes de la herramienta.

Las causas que se repiten en muchos tests se explican una vez en la sección 4 (C-n, con su tipo: FP, X, V, documental u operativo) y cada test las cita. Los defectos reales son D-n y las observaciones reales menores R-n (sección 5).

---

## 2. Resumen

1. **De los 66 tests, 9 son sanos, 25 tienen resultado real con salud falsa, 20 tienen resultado real con costo necesario, 3 son defectos reales y 9 no están implementados.** Ningún test es un posible falso positivo del resultado. Los sanos son AC1-005, AC3-001, AC3-006, AC3-010, AC4-003, AC6-003, AC7-004, AC9-006 y AC10-004 (siete de ellos con un 100 que todavía no dice mucho: C-4). «Salud falsa» quiere decir que más de la mitad de lo que le falta para 100 es código de otras historias (C-1); «costo necesario», que la mayor parte es código de US-02 (C-2), a veces con la repetición evitable R-2. Los defectos reales son AC7-002 (D-1), AC5-001 (R-1) y AC10-001 (R-2). Los no implementados son AC8-001 a AC8-008 y AC10-007, en `skip` en los 47 commits medidos y sin ningún FAILED.
2. **Hay un defecto real y dos costos evitables, todos de prioridad Baja.** D-1 (AC7-002): el calendario sigue dibujando las columnas `Sáb` y `Dom` (E4: `AgendaCalendar` de `de79529` dibuja `['Lun', 'Mar', 'Mié', 'Jue', 'Vie', 'Sáb', 'Dom']`); depende de ADR-02-06, que sigue Propuesto. R-1 (AC5-001): el envío del paso 3 sigue revisando el horario cuatro veces y ahora hace 43 consultas, 17 duplicadas en el CSV (E1). R-2 (AC10-001, nuevo): desde `758fc2d` cada petición del asistente lee `Parametros` de 2 a 7 veces; el paso 3 hace 17 consultas y 4 son la misma lectura de `Parametros` (E1).
3. **La mayor causa de la salud baja es el código de otras historias en las páginas del asistente (C-1), sobre todo `7770bef` (US-05, #65), y la segunda es la repetición de `Parametros` que trajo `758fc2d` (R-2).** `7770bef` sube las consultas una mediana de +3,5 en 42 tests (hasta +20 en AC3-008) y la memoria pico una mediana de +101 KB en 39 tests (hasta +1433 KB en AC3-008). `758fc2d` sube las consultas una mediana de +6 en 46 tests (hasta +21). No hay una regresión de US-02 sin explicar: las subidas propias son `d7a12ff` (#54, la revisión del horario en cada paso que exige AC3-011), `63c714a` (#60, el bloqueo de la cuenta al enviar) y `5f55e1f` (#68, las correcciones de este ciclo), y todas son costos necesarios (C-2).
4. **La salud global es 67/100 en la herramienta y en la reproducción M1; la prevista tras el consumo es 85/100.** M1 reproduce los 66 tests sin ninguna diferencia (67,29). Con `sin_implementacion` en los 9 casos no implementados sube a 78 (77,91), y con los ajustes de C-1 que este informe propone, a 85 (85,33). No queda otro artefacto demostrable que se pueda quitar: lo que sigue bajo 100 son costos propios (C-2), el costo evitable R-2, el defecto D-1 y las métricas de tiempo sin ajuste.
5. **No hay posibles falsos positivos del resultado.** Los oráculos se leyeron todos (M5): los que aceptan dos salidas (`status != 302 or ...`) se completan con una consulta a la base de datos que sí puede fallar. Sí hay 7 tests cuyo 100 es «por construcción», con solo 3 commits PASSED (C-4): su salud no dice nada todavía.
6. **De lo heredado, 7 de las 9 Observaciones QA ya no corresponden, porque `5f55e1f` (#68) corrigió sus defectos.** Son las de AC3-001, AC3-006, AC3-010, AC6-003, AC7-004, AC9-006 y AC10-004: sus tests fallaban hasta `0ee34aa` y pasan desde `5f55e1f` (E2), y el código de `main` lo confirma. Siguen las de AC5-001 (con cifras nuevas) y AC7-002. De las 42 Notas `Ajuste de salud:`, 39 se vuelven a proponer con N recalculado (casi todos menores que los heredados, porque `758fc2d` y `5f55e1f` agrandaron la subida) y 3 se quitan (AC10-001, AC10-002 y AC10-005, con N = 10); además se proponen ajustes nuevos en AC1-002, AC1-003, AC4-001, AC4-004 y AC5-007. De los 37 `Costo explicado:`, 34 siguen siendo ciertos y 3 no (AC3-009, AC5-003 y AC6-007: su Ejecución no subió en `d7a12ff`). Dos Notas de contexto quedaron viejas: la de AC3-002 y la de AC8-008 dicen que el paso 2 no dibuja los requerimientos.
7. **No hay riesgos operativos.** Las 18 242 filas del CSV son de commits de la primera línea de `main` (script 12.3: 0 filas ajenas) y la integridad de los archivos protegidos se comprobó al final sin diferencias. Sí hay un hueco en la serie: los 19 primeros commits, incluidos el PR de US-02 (`f6ba198`, #19) y sus documentos (`c439918`, `fb76168`), no se midieron porque el módulo de pruebas no se puede importar ahí (C-3).

---

## 3. Método y pruebas realizadas

| N.º | Prueba | Resultado |
| --- | --- | --- |
| M1 | Reimplementación en Python del motor de salud (`src/domain.js` y `config.json` de `../qa-metricas`): valor por commit (mínimo de las PASSED en tiempos, mediana en conteos y memoria, sin las filas copiadas si hay propias), tolerancia, objetivo (mediana o mínimo especial), escala relativa, salud por test y global | Los 66 tests dan la misma salud que el informe; global 67,29 → 67. 0 diferencias |
| M2 | Saltos por commit, agregados y por test, de consultas, tiempo y memoria (script 12.1) | Saltos ajenos: `2865189` (US-10, #42) +4 consultas en 39 tests y +23 KB; `8d11c4c` (#43) +2 en 29; `da01bef` (US-03, #44) +2 en 32 y +28 KB en 29; `29a9106` (US-05, #45) +2 en 16; `e61af05` (#49) +19 KB en 22; `7770bef` (US-05, #65) +3,5 en 42 y +101 KB en 39; `758fc2d` (US-04, #69) +6 en 46 y +13 KB en 24. Saltos propios: `d7a12ff` (#54) +7,5 en 34 y +23 KB; `63c714a` (#60) +1 en 12; `5f55e1f` (#68) +2 en 19 y +12 KB. Favorable: `78208b6` (US-09, #27) −6 en 25 y −18 KB |
| M3 | Mensajes de error por commit y tramos de resultado de cada test (script 12.2) | `e940d8f..fb76168` (19 commits): todos los tests en ERROR de colección (C-3). Desde `dc057b4`: 47 commits medidos. Tramo `dc057b4..b7b9a84` con fallos de formato o de modelo (`Solicitud(fecha)`, `200 == 302`). 7 tests fallan hasta `0ee34aa` con la aserción de su defecto y pasan desde `5f55e1f`. AC7-002 falla en los 47 commits con la misma aserción de encabezados. AC8-001..008 y AC10-007 en `skip` en los 47 |
| M4 | Ruido de memoria: 689 pares de fila medida contra fila copiada del mismo test | Pico: mediana 0,46 KB, p90 1,50 KB, p99 3,32 KB, máximo 5,40 KB. Final: mediana 0,51 KB, máximo 3,76 KB. Ningún par supera el piso de 8 KB |
| M5 | Lectura completa de los casos del `.md` y del `.py`: qué se mide en Ejecución, oráculos, dependencias de otras historias o de la fecha | Las páginas del asistente cargan avisos y bloques de otras historias dentro de la acción bajo prueba (C-1). AC3-009, AC5-003 y AC6-007 miden solo pantallas de US-07 y US-09. El módulo importa `Bloqueo` y `Motivo` al cargar (C-3). Ningún oráculo débil sin respaldo; ninguna lectura de verificación en Ejecución; AC9-005 depende de la hora solo el domingo entre 23:59 y 24:00 (ya dicho en su Nota) |
| E1 | `sonda_flujo.py`: el asistente petición por petición, fuera de pytest, en 26 commits (`git archive`, SQLite, cliente con middleware), con consultas, lecturas, escrituras, duplicadas por petición, lecturas de `Parametros` y tablas | En `de79529`: GET `/solicitar/` 20 consultas (3 de `Parametros`), GET bloques del día 10 (2), POST paso 1 13 (2), GET paso 2 14 (2), POST paso 2 13 (2), GET paso 3 17 (4), POST paso 3 43 con 18 duplicadas (7), calendario público 7 (2). En `5f55e1f` las mismas peticiones leían `Parametros` 2, 1, 1, 0, 0, 1, 2 y 1 veces |
| E2 | Los 8 tests de las Observaciones QA heredadas, con el `.py` vigente, en copias de `0ee34aa` (antes de `5f55e1f`) y de `de79529` | `0ee34aa`: 8 FAILED, cada uno con la aserción de su defecto. `de79529`: 7 PASSED y AC7-002 FAILED |
| E3 | `sonda_cal_pub.py`: calendario público sin sesión con `month=13`, `month=0`, `year=99999` y `year=abc`, fuera de pytest | `0ee34aa`: 500, 500, 500, 200. `de79529`: 200 en los cuatro |
| E4 | `sonda_cal.py`: encabezados que dibuja `AgendaCalendar` para enero de 2027, fuera de pytest | `['Lun', 'Mar', 'Mié', 'Jue', 'Vie', 'Sáb', 'Dom']` |
| P1 | `pytest -m us02` tres veces en una copia del proyecto con SQLite | Las tres: 1 failed (AC7-002), 55 passed, 10 skipped (los 9 «Pendiente de implementación» y AC5-007, que requiere PostgreSQL), de 30 a 33 s. Las consultas de los 55 tests coinciden con el CSV de `de79529`; `consultas_duplicadas` da +1 en 18 tests (+4 en AC4-004) con SQLite |
| Integridad | `sha256sum -c` de los 54 archivos protegidos (`.md`, CSV, ADR, `conftest.py`, `utiles_pruebas.py`) al inicio y al final | Sin diferencias |

**Límites del método.**

- Las reproducciones usan SQLite. Las consultas coinciden con PostgreSQL, pero AC5-007 se salta y las duplicadas pueden diferir en 1; por eso las cifras de duplicadas de los defectos se citan del CSV.
- No se midió el tramo `e940d8f..fb76168` con las importaciones corregidas: se sabe por qué no se midió (C-3), no qué habría dado.
- Los saltos de tiempo de `7770bef` (por ejemplo +48 ms en AC3-008) no se ajustan (supuesto 3); si el ciclo siguiente los confirma con más de una tanda, se pueden ajustar.
- La parte necesaria de `758fc2d` (una lectura de `Parametros` y el conteo de `marcas` en el paso 3) no se separó de la evitable en cada test; por eso no se descuenta nada de ese commit (supuesto 2).

---

## 4. Causas transversales

### C-1. Las páginas del asistente cargan código de otras historias (X)

**Qué pasa.** Las páginas que mide US-02 (el asistente `/solicitar/`, el panel de bloques del día, el calendario y la confirmación) dibujan avisos, bloques y estilos de otras historias. Cada commit que agrega algo a esas piezas sube las consultas y la memoria de los tests de US-02 sin que cambie el código de la historia. Es la acción bajo prueba (el criterio es lo que ve el solicitante en esas páginas), así que no se puede mover a Setup: se descuenta con ajuste.

**Tests afectados.** 44 tests con ajuste propuesto (sección 6). Los más afectados: AC1-004, AC3-004, AC3-008, AC3-011, AC3-012, AC4-006, AC4-008, AC5-006, AC7-005 y AC9-001 a AC9-007.

**Evidencia.** M2 y E1. `7770bef` (bloques por área, US-05, #65): +1 consulta en cada petición del asistente (E1, entre `69c938b` y `7770bef`: GET paso 3 12 → 13 consultas, POST paso 3 33 → 37, todas de `personas_area`), +3,5 consultas de mediana en 42 tests y +101 KB de memoria pico en 39 tests, con +1433 KB en AC3-008 (que dibuja siete veces el panel de bloques). `2865189` (US-10, #42): +2 consultas en GET `/solicitar/` y en los pasos 2 y 3 (los avisos de sanción), +5 en AC1-004 y +8 en AC4-006. `8d11c4c` (#43), `da01bef` (US-03, #44) y `29a9106` (US-05, #45): +1 o +2 cada uno. `e61af05` (identidad visual, #49): solo memoria, +11 a +41 KB en AC1-002, AC1-003 y AC4-004. En AC3-009, AC5-003 y AC6-007 la Ejecución mide solo el panel del validador (US-07) o Mis solicitudes (US-09): toda su subida es ajena. `78208b6` (US-09, #27) bajó las consultas (−6 en 25 tests); esa bajada no se ajusta, pero fijó el mínimo especial de AC4-001 (C-5).

**Cómo comprobarlo.** Correr `sonda_flujo.py` sobre `69c938b` y `7770bef`: cada petición del asistente suma al menos una lectura de `personas_area` (las áreas de cada bloque). Para la memoria, la serie de `memoria_peak_mb` de AC3-008 salta de 1,23 MB en `69c938b` a 2,63 MB en `7770bef`.

**Destino.** A.4: ajuste `<métrica>:sum_N` por test con el N de la sección 6, recalculado con esta medición; se reescribe la Nota `Ajuste de salud:` con las cifras nuevas. Donde N < 20, la Nota queda como costo explicado sin ajuste.

### C-2. Costos propios de US-02 (V)

**Qué pasa.** Tres commits de `main` suben las métricas con código de US-02 que exige su criterio:

- `d7a12ff` (#54): el asistente revisa la vigencia del horario en cada petición de los pasos 2 y 3, que es lo que pide AC3-011. E1: GET paso 2 7 → 11 consultas, POST paso 2 6 → 10, GET paso 3 8 → 12, POST paso 3 24 → 32.
- `63c714a` (#60, US-10): `guardar_solicitud_completa` bloquea la cuenta del solicitante (`select_for_update`) al enviar; es lo que hace pasar siempre a AC5-007 y está en el código de envío de US-02. +1 consulta en cada envío.
- `5f55e1f` (#68): las correcciones de este ciclo. El calendario descuenta los bloques que el usuario ya pidió (AC9-006): +1 consulta en cada calendario dibujado (E1: GET `/solicitar/` 18 → 19). El paso 2 dibuja el campo de requerimientos (AC3-001): +11 a +29 KB de memoria en los tests que pasan por él.

**Tests afectados.** Los 34 tests con `d7a12ff` en su subida, los 12 con `63c714a` y los 19 con `5f55e1f` (sección 6).

**Evidencia.** M2 y E1, con las cifras de cada test en la sección 6. Las de `d7a12ff` y `63c714a` coinciden con las de las Notas heredadas en todos los tests menos AC3-009, AC5-003 y AC6-007, donde la Ejecución no pasa por el asistente y no subió (14, 25 y 14 lecturas antes y después de `d7a12ff`).

**Cómo comprobarlo.** Comparar E1 entre `561bba1` y `d7a12ff`, y entre `0ee34aa` y `5f55e1f`.

**Destino.** A.4, solo Nota `Costo explicado:`, sin ajuste. Se agrega `5f55e1f` donde corresponde y se quita el `Costo explicado:` de AC3-009, AC5-003 y AC6-007.

### C-3. El módulo de pruebas no se puede importar en los primeros 19 commits (FP)

**Qué pasa.** De `e940d8f` a `fb76168` todos los tests dan ERROR de colección. El `.py` importa al cargar `Bloqueo` y `Motivo` de `agenda.models` (línea 14), que llegan con `dc057b4` (US-17, #23). Así, el PR de US-02 (`f6ba198`, #19) y los dos commits de documentación que lo siguen (`c439918`, `fb76168`) no tienen ninguna medición. Además, en `dc057b4..b7b9a84` muchos tests fallan por la forma del modelo de ese momento: `Solicitud` no tiene `fecha` hasta `78208b6` (US-09, #27), el paso 3 respondía `200` en vez de redirigir, y AC5-001, AC5-003 y AC9-007 usan campos que llegan con `09db5d1` y `8d11c4c`. Esos fallos son anacronismos: no rebajan la salud (solo cuentan las PASSED), pero acortan la serie.

**Tests afectados.** Los 66 en `e940d8f..fb76168`; 19 tests más en `dc057b4..b7b9a84`.

**Evidencia.** M3: `ImportError: No module named 'oev.settings'` en `e940d8f` y `f357707`, y `ERROR src/solicitudes/tests/test_solicitud_reserva.py` en los otros 17. `git show f6ba198:src/agenda/models.py` solo tiene `Dia`, `Bloque`, `plantilla_semanal`, `disponibilidad` y `primera_fecha_pedible`; `Bloqueo` y `Motivo` aparecen en `dc057b4`. `Parametros` y `obtener_limites_reserva` ya existen en `f6ba198`.

**Cómo comprobarlo.** `git show f6ba198:src/agenda/models.py | grep -n '^class'`.

**Destino.** A.2: mover `Bloqueo` y `Motivo` del encabezado del `.py` a los tests que los usan (AC3-008, AC3-011, AC7-005 y AC9-004), como hace `src/utiles_pruebas.py` con sus modelos, para que el resto del módulo se pueda colectar en `f6ba198`. No cambia ningún guion del `.md`. Lo demás del tramo `dc057b4..b7b9a84` es inevitable: Ninguno.

### C-4. Siete tests están en 100 con solo tres commits PASSED (FP)

**Qué pasa.** AC3-001, AC3-006, AC3-010, AC6-003, AC7-004, AC9-006 y AC10-004 fallaron hasta `0ee34aa` por su defecto y pasan en `5f55e1f`, `758fc2d` y `de79529`. Con tres valores, el objetivo es su mediana y el último valor cae dentro: el 100 es «por construcción». No es una salud falsa en contra de la historia, pero no dice nada hasta que la serie crezca. AC5-007 tiene 24 PASSED, pero solo 11 seguidos (desde `63c714a`).

**Tests afectados.** Los siete nombrados; AC5-007 en menor medida.

**Evidencia.** M3 y M1: los siete tienen 3 PASSED de 66 commits y salud 100 en las 10 métricas. Sin ellos, la salud prevista bajaría de 85,33 a 83,28.

**Cómo comprobarlo.** Contar las filas PASSED por commit de cada test en el CSV.

**Destino.** Ninguno en los casos: no cambia ningún veredicto. B: que el informe marque la salud de un test con menos de cierto número de commits PASSED (sección 7).

### C-5. Un mínimo especial fijado por una bajada ajena que otro commit ajeno revirtió (FP)

**Qué pasa.** El objetivo de un conteo puede ser un mínimo especial: una bajada que se mantiene dos commits seguidos. En AC4-001, `78208b6` (US-09, #27) bajó las consultas de 20 a 16 y `2865189` (US-10, #42) las devolvió a 20. Las dos son ajenas a US-02, pero la herramienta toma 16 como objetivo y el test queda en 90 sin que US-02 haya cambiado. AC1-004 (objetivo 23) y AC4-006 tienen el mismo patrón, mezclado con otras subidas ajenas.

**Tests afectados.** AC4-001, AC1-004 y AC4-006 (`consultas_db` y `consultas_lectura`).

**Evidencia.** M1 y M2: en AC4-001, el objetivo de `consultas_db` es el mínimo especial 16, el último valor es 20 y la única subida desde ese mínimo es `2865189` +4.

**Cómo comprobarlo.** La serie de `consultas_db` de AC4-001 en el CSV: 20 hasta `b7b9a84`, 16 desde `78208b6`, 20 desde `2865189`.

**Destino.** A.4: el ajuste de la sección 6 lo cubre (N = 90 en AC4-001 y N = 80 en AC1-004, con todo el salto ajeno). B: que el mínimo especial caduque cuando la bajada que lo fijó se revierte (sección 7).

---

## 5. Defectos reales y observaciones reales menores

### D-1. El calendario dibuja las columnas de sábado y domingo (Baja). Caso AC7-002

**Qué pasa.** Desde el primer commit medido (`dc057b4`) hasta `de79529`, el calendario (`AgendaCalendar`, el mismo en el asistente y en la página pública) dibuja 7 columnas, con los encabezados `Sáb` y `Dom`, aunque AC7 pide un calendario de lunes a viernes. Ninguna celda de fin de semana es seleccionable y el modelo rechaza un bloque de sábado: el test pasa esas dos aserciones y falla solo en los encabezados. El literal cambió de `['LUN', …, 'DOM']` a `['Lun', …, 'Dom']` en `0190b2b` (#55), pero es la misma aserción.

**Causa.** `AgendaCalendar` (`src/solicitudes/calendar.py`, línea 10) hereda de `calendar.HTMLCalendar` y dibuja la semana completa con `DIAS_SEMANA = ["Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom"]`.

**Reproducción.** E4: `AgendaCalendar(...).formatmonth(2027, 1)` en `de79529` dibuja `['Lun', 'Mar', 'Mié', 'Jue', 'Vie', 'Sáb', 'Dom']`. E2 y P1: AC7-002 falla en `0ee34aa`, en `de79529` y en las tres corridas.

**Corrección.** Dibujar solo las columnas de lunes a viernes en `AgendaCalendar` (encabezados y celdas).

**Impacto.** Solo de presentación: el fin de semana ya no se puede elegir. Si el equipo decide que lunes a viernes es un requisito visual del cliente (ADR-02-06), sube a Media.

**Destino.** A.1 (Baja): la Observación QA heredada sigue, con `d9c19fc` cambiado por `de79529`. A.5: ADR-02-06 sigue Propuesto; decidirlo fija la prioridad.

### R-1. El envío del paso 3 revisa el mismo horario cuatro veces (Baja). Caso AC5-001

**Qué pasa.** Desde `d7a12ff`, un envío del paso 3 con 1 bloque revisa el horario cuatro veces. En `de79529` hace 43 consultas, 17 de ellas duplicadas (CSV de AC5-001; E1 da 43 y 18 con SQLite). En `d9c19fc` eran 41 y 13: las nuevas vienen de `7770bef` y de R-2.

**Causa.** `solicitar` (`src/solicitudes/views.py`, líneas 414 a 418) llama a `motivo_horario_invalido` en toda petición del paso 2 o 3; `guardar_solicitud_completa` (`src/solicitudes/services.py`, línea 267) la vuelve a llamar, y cada `SolicitudBloque` pasa por `full_clean()` (`services.py`, línea 304) y luego por `save()`, que llama otra vez a `clean()` (`src/solicitudes/models.py`, líneas 377 y 427).

**Reproducción.** E1: el POST del paso 3 en `de79529` lee `solicitudes_solicitudbloque` 10 veces, `personas_area` 7, `agenda_bloque` 4 y `agenda_bloqueo` 4, y tiene 18 consultas repetidas dentro de la misma petición.

**Corrección.** Dejar una sola revisión del horario dentro de la transacción del envío (la de `guardar_solicitud_completa`) y no repetir `clean()` en `save()` cuando el objeto ya pasó por `full_clean()`.

**Impacto.** La primera revisión es la que exige AC3-011 y se mantiene; las otras tres son costo de cada envío. No cambia lo que se acepta o se rechaza.

**Destino.** A.1 (Baja): la Observación QA heredada sigue; se actualizan las cifras (43 consultas, 17 duplicadas, en `de79529`) y las líneas.

### R-2. Cada petición del asistente lee `Parametros` varias veces (Baja). Caso AC10-001

**Qué pasa.** Desde `758fc2d` (US-04, #69), cada petición del asistente lee la fila de `Parametros` de 2 a 7 veces con la misma consulta. GET del paso 3 (lo que mide AC10-001): 17 consultas, 4 de ellas a `configuracion_parametros`, y las 4 duplicadas del CSV son esas. Envío del paso 3: 7 lecturas de `Parametros` de 43 consultas. En `5f55e1f` esas peticiones leían `Parametros` 1 y 2 veces. Sube las consultas de 46 tests (mediana +6, hasta +21 en AC3-008).

**Causa.** `Parametros.cargar()` (`src/configuracion/models.py`, línea 105) hace un `get_or_create` en cada llamada, sin guardar el resultado. `758fc2d` cambió `obtener_limites_reserva` (`src/solicitudes/wizard.py`, línea 9) para leer `meses_anticipacion` de `Parametros`; esa función ya leía `Parametros` dentro de `primera_fecha_pedible` (`src/agenda/models.py`, línea 395), así que cada llamada hace dos lecturas. Y se llama en `construir_calendario_contexto` (`calendar.py`, línea 93), en el formulario del paso 1 (`forms.py`, línea 59) y en `motivo_horario_invalido` (`services.py`, línea 541), que corre en cada petición de los pasos 2 y 3. `marcas` (`services.py`, línea 218) y los términos (`views.py`, línea 539) la leen otra vez.

**Reproducción.** E1: lecturas de `Parametros` por petición en `5f55e1f` y en `758fc2d`: GET `/solicitar/` 2 → 3, bloques del día 1 → 2, POST paso 1 1 → 2, GET paso 2 0 → 2, POST paso 2 0 → 2, GET paso 3 1 → 4, POST paso 3 2 → 7, calendario público 1 → 2. `de79529` da lo mismo que `758fc2d`.

**Corrección.** Leer `Parametros` una vez por petición y pasarlo: que `obtener_limites_reserva` y `primera_fecha_pedible` acepten los parámetros ya leídos, y que la vista los entregue a `motivo_horario_invalido`, a `marcas` y a la plantilla.

**Impacto.** De 1 a 5 consultas de más por petición, sin efecto en lo que se acepta o se rechaza. La parte necesaria de `758fc2d` (leer `meses_anticipacion` y contar los bloques del mes en `marcas`) se mantiene. Lo introdujo un PR de US-04, pero las lecturas repetidas están en funciones de US-02.

**Destino.** A.1 (Baja): Observación QA nueva en AC10-001.

---

## 6. Análisis test por test

En los campos «Salud» se dan las métricas bajo 100. «Con ajuste» es la salud del test con los ajustes que propone «Qué hacer», calculada con M1. Las cifras de saltos son de `consultas_lectura` (las de `consultas_db` son iguales) y, en memoria, de `memoria_peak_mb` salvo que se diga otra cosa. Las Notas heredadas de cada caso se revisan dentro de «Qué hacer».

### AC1: Identificación de áreas o programas del solicitante

#### Caso AC1-001 · Solicitante con una sola área

- **Salud:** 69/100 (`duracion_ejecucion` 88, `consultas_db` 24, `consultas_lectura` 19, `memoria_peak_mb` 0, `memoria_final_mb` 62). Con ajuste: 82/100.
- **Resultado:** PASSED en los 47 commits medidos, desde `dc057b4`; ERROR de colección en los 19 anteriores (C-3).
- **Veredicto:** Resultado real, costo necesario.
- **Por qué:** La Ejecución recorre el inicio, el paso 1 y el paso 2. Las consultas subieron 13 desde `561bba1` (de 32 a 45 lecturas): `d7a12ff` +5 y `5f55e1f` +1 son de US-02 (C-2), `758fc2d` +4 es la repetición de `Parametros` (R-2) y solo `7770bef` +3 es ajeno. En memoria pasa lo contrario: de los +243 KB de pico, `7770bef` trae +179 KB y `e61af05` +20 KB.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:**
  - A.4: `consultas_db:sum_20` y `consultas_lectura:sum_20` (3 de 13 = 23 % → 20), `memoria_peak_mb:sum_80` (200 de 243 KB = 82 % → 80) y `memoria_final_mb:sum_50` (48 de 88 KB = 55 % → 50). Reescribir la Nota `Ajuste de salud:` heredada (50, 50, 80, 60) con estas cifras y nombrar `7770bef` y `e61af05` en vez de `da01bef`, que ya no salta en este test.
  - A.4: la Nota `Costo explicado:` (+5 en `d7a12ff`) sigue siendo cierta; agregar +1 en `5f55e1f` (el calendario descuenta los bloques del propio usuario, AC9-006).
- **¿Se descarta con certeza?:** Sí para la parte ajena: los tres commits ajenos tienen saltos persistentes mayores que la tolerancia y E1 los repite fuera de pytest.

#### Caso AC1-002 · Solicitante con varias áreas

- **Salud:** 98/100 (`memoria_peak_mb` 90, `memoria_final_mb` 89). Con ajuste: 99/100.
- **Resultado:** PASSED en los 47 commits medidos, desde `dc057b4`.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** Solo mide un GET del selector de área. Su memoria subió 16 KB desde `b706282`, de los que 11 KB llegan con `e61af05` (identidad visual, #49), que cambió las plantillas base; ningún commit de US-02 movió este test.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:**
  - A.4: `memoria_peak_mb:sum_70` (11 de 16 KB = 70 %) y `memoria_final_mb:sum_70` (12 de 16 KB = 71 % → 70), con una Nota `Ajuste de salud:` nueva que nombre `e61af05`.
- **¿Se descarta con certeza?:** Sí: el salto de `e61af05` supera el piso de 8 KB y M4 da un ruido máximo de 5,4 KB.

#### Caso AC1-003 · Solicitante sin áreas activas

- **Salud:** 94/100 (`memoria_peak_mb` 70, `memoria_final_mb` 66). Con ajuste: 99/100.
- **Resultado:** PASSED en los 47 commits medidos, desde `dc057b4`.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** Dibuja ocho veces la página «No puedes solicitar todavía» (dos usuarios, cuatro peticiones cada uno). De los +44 KB que subió su memoria desde `b706282`, +41 KB (pico) y +42 KB (final) vienen de `e61af05`; las consultas no cambiaron.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:**
  - A.4: `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90` (41 y 42 de 44 KB = 93 % y 95 %, tope 90), con una Nota `Ajuste de salud:` nueva que nombre `e61af05`.
- **¿Se descarta con certeza?:** Sí: el único salto mayor que la tolerancia es el de `e61af05`.

#### Caso AC1-004 · Cambio de áreas durante el flujo

- **Salud:** 72/100 (`consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 35, `memoria_final_mb` 81). Con ajuste: 93/100.
- **Resultado:** PASSED en los 47 commits medidos, desde `dc057b4`.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** El objetivo de las consultas es el mínimo especial 22 lecturas, que fijó la bajada de `78208b6` (C-5). Desde `94b675a` subieron 12: `2865189` +5 (avisos de sanción de US-10), `8d11c4c`, `da01bef`, `29a9106` y `7770bef` +1 cada uno, en total 9 ajenos; `d7a12ff` y `5f55e1f` +1 cada uno son propios y `758fc2d` +1 es R-2. La memoria pico subió 94 KB desde `e61af05`, 74 KB de ellos en `7770bef`.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:**
  - A.4: `consultas_db:sum_80` y `consultas_lectura:sum_80` (9 de 12 = 75 % → 80), `memoria_peak_mb:sum_80` (74 de 94 KB = 79 % → 80). Reescribir la Nota heredada (50, 50, 80) con `2865189`, `8d11c4c`, `29a9106` y `7770bef`; `memoria_final_mb` ya no lleva ajuste (+19 KB sin ningún salto ajeno mayor que la tolerancia).
  - A.4: el `Costo explicado:` (+1 en `d7a12ff`) sigue siendo cierto; agregar +1 en `5f55e1f`.
  - B: el mínimo especial fijado por una bajada ajena revertida (C-5).
- **¿Se descarta con certeza?:** Sí: los cinco saltos ajenos son persistentes y E1 los muestra en las peticiones del asistente (`2865189`: +2 consultas en GET `/solicitar/` y en los pasos 2 y 3).

#### Caso AC1-005 · Acceso solo para solicitantes

- **Salud:** 100/100.
- **Resultado:** PASSED en los 47 commits medidos, desde `dc057b4`.
- **Veredicto:** Sano.
- **Por qué:** Las cinco peticiones son redirecciones al ingreso, que no dibujan el asistente; ninguna métrica se movió fuera de su tolerancia en la serie.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí.

### AC3: Contenido de la solicitud de reserva

#### Caso AC3-001 · Campos exigidos en el paso 2

- **Salud:** 100/100 (por construcción, C-4).
- **Resultado:** PASSED en 3 commits, desde `5f55e1f`. FAILED de `dc057b4` a `561bba1` (el resumen del horario con otro formato) y de `d7a12ff` a `0ee34aa` con «El formulario no ofrece un campo de requerimientos.»
- **Veredicto:** Sano.
- **Por qué:** El defecto de la Observación QA heredada ya no está: `5f55e1f` (#68) dibuja `form.observaciones` con su etiqueta y sus errores (`solicitar.html`, líneas 150 a 152). E2: el test falla en `0ee34aa` con la aserción del defecto y pasa en `de79529`. Su salud es 100 porque tiene tres valores.
- **Observaciones de la prueba:** El tramo `dc057b4..561bba1` falla por el literal del resumen (`Bloques: 08:10 - 09:40`), que el código de ese momento escribía de otra forma: cambio de formato, no defecto.
- **Qué hacer:**
  - A.1: quitar la Etiqueta QA (Alta) y la Observación QA heredadas: el defecto ya no está desde `5f55e1f`.
- **¿Se descarta con certeza?:** Sí: el código de `main` y E2 lo confirman.

#### Caso AC3-002 · Registro íntegro de una solicitud

- **Salud:** 64/100 (`duracion_ejecucion` 61, `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 63, `memoria_final_mb` 13). Con ajuste: 71/100.
- **Resultado:** PASSED en 44 commits, desde `78208b6`. FAILED de `dc057b4` a `b7b9a84` con `assert 200 == 302` (el paso 3 no redirigía y `Solicitud` no tenía `fecha`: C-3).
- **Veredicto:** Resultado real, costo necesario.
- **Por qué:** Mide un envío del paso 3 con dos bloques y un acompañante. Las lecturas subieron 23 desde `561bba1`, de 30 a 53: `d7a12ff` +10 y `63c714a` +1 (C-2), `758fc2d` +6 (R-2) y `7770bef` +6 (ajeno). La memoria final (+31 KB) no tiene ningún salto ajeno.
- **Observaciones de la prueba:** La Nota de contexto heredada dice que hoy el formulario no dibuja los requerimientos; desde `5f55e1f` sí los dibuja, así que el caso ya prueba un dato que el solicitante puede escribir.
- **Qué hacer:**
  - A.4: `consultas_db:sum_30` y `consultas_lectura:sum_30` (6 de 23 = 26 % → 30), `memoria_peak_mb:sum_40` (17 de 46 KB = 37 % → 40). La Nota heredada (40, 40, 50) se reescribe con estas cifras.
  - A.4: el `Costo explicado:` (+10 en `d7a12ff`, +1 en `63c714a`) sigue siendo cierto.
  - A.4: quitar la Nota de contexto sobre el envío directo de los requerimientos, que ya no corresponde.
- **¿Se descarta con certeza?:** Sí para el ajuste: `7770bef` suma lecturas de `personas_area` en el envío (E1: +4 con un bloque) sin tocar el código de envío de US-02.

#### Caso AC3-003 · Varios bloques en una misma fecha

- **Salud:** 56/100 (`duracion_ejecucion` 56, `consultas_db` 0, `consultas_lectura` 0, `tiempo_db_total_s` 84, `memoria_peak_mb` 0, `memoria_final_mb` 16). Con ajuste: 72/100.
- **Resultado:** PASSED en 44 commits, desde `78208b6`. FAILED de `dc057b4` a `b7b9a84` con `assert [200, 200, 200] == [302, 302, 302]` (C-3).
- **Veredicto:** Resultado real, costo necesario.
- **Por qué:** Recorre los tres pasos con tres bloques, así que cada revisión del horario se multiplica. Las lecturas subieron 38 desde `561bba1` (de 54 a 92): `d7a12ff` +18 y `63c714a` +1 son propios, `758fc2d` +9 es R-2 y `7770bef` +10 es ajeno. En memoria pico, `7770bef` trae 131 de los 181 KB.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:**
  - A.4: `consultas_db:sum_30` y `consultas_lectura:sum_30` (10 de 38 = 26 % → 30), `memoria_peak_mb:sum_70` (131 de 181 KB = 72 % → 70) y `memoria_final_mb:sum_40` (33 de 75 KB = 44 % → 40). Reescribe la Nota heredada (30, 30, 80, 50).
  - A.4: el `Costo explicado:` (+18 en `d7a12ff`, +1 en `63c714a`) sigue siendo cierto. `duracion_ejecucion` subió 40 ms, 11 de `7770bef`: sin ajuste (supuesto 3), se dice en la Nota.
- **¿Se descarta con certeza?:** Sí para las consultas y la memoria; no para el tiempo, que queda sin ajuste.

#### Caso AC3-004 · Envío sin bloques

- **Salud:** 76/100 (`consultas_db` 48, `consultas_lectura` 46, `memoria_peak_mb` 0, `memoria_final_mb` 62). Con ajuste: 90/100.
- **Resultado:** PASSED en los 47 commits medidos, desde `dc057b4`.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** Envía el paso 1 vacío, que vuelve a dibujar el calendario y el panel de bloques. La memoria pico subió 195 KB desde `561bba1` y 173 KB son de `7770bef`. Las consultas subieron 7: `7770bef` +2, `d7a12ff` +1, `5f55e1f` +1 y `758fc2d` +3.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:**
  - A.4: `consultas_db:sum_30` y `consultas_lectura:sum_30` (2 de 7 = 29 % → 30), `memoria_peak_mb:sum_90` (173 de 195 KB = 89 % → 90) y `memoria_final_mb:sum_50` (24 de 47 KB = 52 % → 50). La Nota heredada (60, 60, 70, 60) nombraba `2865189` y `da01bef`, que ya no están en la subida desde el objetivo; se reescribe.
  - A.4: el `Costo explicado:` (+1 en `d7a12ff`) sigue siendo cierto; agregar +1 en `5f55e1f`.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC3-005 · Validación del motivo

- **Salud:** 70/100 (`duracion_ejecucion` 69, `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 70, `memoria_final_mb` 65). Con ajuste: 72/100.
- **Resultado:** PASSED en los 47 commits medidos, desde `dc057b4`.
- **Veredicto:** Resultado real, costo necesario.
- **Por qué:** Cuatro envíos del paso 2, y cada uno revisa el horario desde `d7a12ff`. Las lecturas subieron 28 (de 26 a 54): `d7a12ff` +16 y `758fc2d` +8 (dos lecturas de `Parametros` por envío) explican casi todo; `7770bef` solo +4. En memoria, los propios (`d7a12ff` +29 KB, `5f55e1f` +13 KB) pesan más que los ajenos (`e61af05` +15 KB, `7770bef` +17 KB).
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:**
  - A.4: `memoria_peak_mb:sum_40` (32 de 88 KB = 36 % → 40) y `memoria_final_mb:sum_20` (15 de 71 KB = 21 % → 20). Las consultas ya no llevan ajuste (4 de 28 = 14 % → 10, bajo 20): se quita `consultas_db:sum_30` y `consultas_lectura:sum_30` de la Nota heredada y queda como costo explicado.
  - A.4: el `Costo explicado:` (+16 en `d7a12ff`) sigue siendo cierto; agregar `5f55e1f` en memoria (+13 KB, el campo de requerimientos).
- **¿Se descarta con certeza?:** Sí.

#### Caso AC3-006 · Validación de los requerimientos

- **Salud:** 100/100 (por construcción, C-4).
- **Resultado:** PASSED en 3 commits, desde `5f55e1f`. FAILED de `dc057b4` a `0ee34aa` con «El error de los requerimientos no es visible: el paso 2 no dibuja el campo.»
- **Veredicto:** Sano.
- **Por qué:** La Observación QA heredada ya no corresponde: `5f55e1f` dibuja los errores de `form.observaciones` (`solicitar.html`, línea 152). E2: en `0ee34aa` el error de 501 caracteres no aparece (`[]`) y en `de79529` sí.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:**
  - A.1: quitar la Etiqueta QA (Alta) y la Observación QA heredadas.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC3-007 · Cantidad de personas fuera de rango

- **Salud:** 69/100 (`duracion_ejecucion` 68, `consultas_db` 0, `consultas_lectura` 0, `tiempo_db_total_s` 96, `memoria_peak_mb` 61, `memoria_final_mb` 66). Con ajuste: 72/100.
- **Resultado:** PASSED en los 47 commits medidos, desde `dc057b4`.
- **Veredicto:** Resultado real, costo necesario.
- **Por qué:** Seis envíos del paso 2 con valores inválidos más un GET del paso 3: las lecturas pasaron de 47 a 89. `d7a12ff` +24 (cuatro lecturas por envío) y `758fc2d` +12 son de US-02; `7770bef` +6 es ajeno. La memoria tiene más parte ajena: `e61af05` +30 KB y `7770bef` +22 KB de 135 KB en pico.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:**
  - A.4: `memoria_peak_mb:sum_40` (52 de 135 KB = 38 % → 40) y `memoria_final_mb:sum_30` (30 de 112 KB = 27 % → 30). Las consultas ya no llevan ajuste (6 de 42 = 14 % → 10): se quita `consultas_db:sum_30` y `consultas_lectura:sum_30` de la Nota heredada.
  - A.4: el `Costo explicado:` (+24 en `d7a12ff`) sigue siendo cierto; agregar `5f55e1f` (+29 KB de memoria).
- **¿Se descarta con certeza?:** Sí.

#### Caso AC3-008 · Bloques inválidos o manipulados

- **Salud:** 70/100 (`duracion_ejecucion` 72, `consultas_db` 38, `consultas_lectura` 38, `tiempo_db_total_s` 86, `memoria_peak_mb` 0, `memoria_final_mb` 67). Con ajuste: 86/100.
- **Resultado:** PASSED en 44 commits, desde `78208b6`. FAILED de `dc057b4` a `b7b9a84` con `TypeError: Solicitud() got unexpected keyword arguments: 'fecha'` (C-3).
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** Siete envíos del paso 1 rechazados, cada uno con el calendario y el panel de bloques. Es el test que más sufre `7770bef`: +1433 KB de memoria pico (de 1,23 MB a 2,63 MB) y +20 lecturas. También es el que más sufre R-2: `758fc2d` +21 lecturas, tres por envío. Los propios son `d7a12ff` +7 y `5f55e1f` +7.
- **Observaciones de la prueba:** Importa `Bloqueo` y `Motivo`, que llegan en `dc057b4`: es uno de los cuatro tests de C-3. Es también el que más duplicadas tiene en el informe (93).
- **Qué hacer:**
  - A.4: `consultas_db:sum_40` y `consultas_lectura:sum_40` (20 de 55 = 36 % → 40), `memoria_peak_mb:sum_90` (1467 de 1517 KB = 97 %, tope 90) y `memoria_final_mb:sum_60` (50 de 90 KB = 56 % → 60). Reescribe la Nota heredada (70, 70, 90, 40); `da01bef` ya no está en la subida. El tiempo (`7770bef` +49 ms en Ejecución y +25 ms en base de datos) queda sin ajuste (supuesto 3).
  - A.4: el `Costo explicado:` (+7 en `d7a12ff`) sigue siendo cierto; agregar +7 en `5f55e1f` (el calendario descuenta los bloques del usuario en cada uno de los siete envíos).
  - A.2: importar `Bloqueo` y `Motivo` dentro del test (C-3).
- **¿Se descarta con certeza?:** Sí para consultas y memoria; el tiempo no se descuenta.

#### Caso AC3-009 · Prioridad de la solicitud

- **Salud:** 89/100 (`consultas_db` 86, `consultas_lectura` 86, `memoria_peak_mb` 24, `memoria_final_mb` 98). Con ajuste: 99/100.
- **Resultado:** PASSED en 43 commits, desde `124ae67`. FAILED de `dc057b4` a `78208b6`: el panel del validador no tenía todavía los datos (US-07, C-3).
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** La Ejecución mide solo el panel del validador (US-07): toda su subida es ajena. Las lecturas pasaron de 14 a 15 en `7770bef`; la memoria pico subió 95 KB desde `72ac1e6`, 73 KB en `7770bef` y 11 KB en `0190b2b`.
- **Observaciones de la prueba:** La Ejecución depende de una pantalla de otra historia, como dice su Nota; está bien ubicada, porque el criterio es lo que ve el validador.
- **Qué hacer:**
  - A.4: `consultas_db:sum_90` y `consultas_lectura:sum_90` (1 de 1 = 100 %, tope 90) y `memoria_peak_mb:sum_90` (84 de 95 KB = 88 % → 90). La Nota heredada (40, 40, 50) se reescribe: hoy la única subida de consultas es la de `7770bef`.
  - A.4: quitar el `Costo explicado:` heredado (+8 en `d7a12ff`, +1 en `63c714a`): el envío está en Setup y la Ejecución no subió en esos commits (14 lecturas antes y después).
- **¿Se descarta con certeza?:** Sí: la Ejecución no ejecuta código de US-02.

#### Caso AC3-010 · Resumen previo coherente

- **Salud:** 100/100 (por construcción, C-4).
- **Resultado:** PASSED en 3 commits, desde `5f55e1f`. FAILED de `dc057b4` a `561bba1` (el separador del horario era «–») y de `d7a12ff` a `0ee34aa` con «El resumen omite los requerimientos.»
- **Veredicto:** Sano.
- **Por qué:** La Observación QA heredada ya no corresponde: el resumen del paso 3 muestra «Requerimientos» (`solicitar.html`, líneas 219 y 220) desde `5f55e1f`. E2: en `0ee34aa` el resumen no contiene «Micrófono de solapa» y en `de79529` sí.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:**
  - A.1: quitar la Etiqueta QA (Alta) y la Observación QA heredadas.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC3-011 · Vigencia del horario al enviar

- **Salud:** 79/100 (`duracion_ejecucion` 91, `consultas_db` 54, `consultas_lectura` 52, `memoria_peak_mb` 0, `memoria_final_mb` 92). Con ajuste: 92/100.
- **Resultado:** PASSED en 18 commits, desde `d7a12ff`. Antes falló con `Solicitud(fecha)` (C-3), con `assert not True` de `78208b6` a `0036d3b` y con `assert 200 == 302` de `8d11c4c` a `561bba1`: la revisión del horario al enviar no existía hasta `d7a12ff`, que es el commit que la agregó.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** Dos envíos rechazados por un horario que dejó de estar vigente, con sus páginas y dos GET del paso 2. Las lecturas subieron 16 desde `eed76db` (de 67 a 83): `7770bef` +6, `758fc2d` +8 y `5f55e1f` +2. La memoria pico, +317 KB, es casi toda de `7770bef` (+302 KB).
- **Observaciones de la prueba:** Importa `Bloqueo` y `Motivo` (C-3).
- **Qué hacer:**
  - A.4: `consultas_db:sum_40` y `consultas_lectura:sum_40` (6 de 16 = 38 % → 40) y `memoria_peak_mb:sum_90` (302 de 317 KB = 95 %, tope 90). La Nota heredada (90, 90, 90) baja en consultas porque `758fc2d` y `5f55e1f` agrandaron la subida.
  - A.4: Nota `Costo explicado:` nueva: +2 en `5f55e1f`.
  - A.2: importar `Bloqueo` y `Motivo` dentro del test (C-3).
- **¿Se descarta con certeza?:** Sí.

#### Caso AC3-012 · Secuencia obligatoria de los pasos

- **Salud:** 78/100 (`duracion_ejecucion` 89, `consultas_db` 62, `consultas_lectura` 61, `memoria_peak_mb` 0, `memoria_final_mb` 64). Con ajuste: 91/100.
- **Resultado:** PASSED en los 47 commits medidos, desde `dc057b4`.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** Siete peticiones con saltos de paso y valores de `paso` inválidos; varias redirigen al calendario. La memoria pico subió 359 KB desde `b706282`, 320 KB de `7770bef` y 15 KB de `e61af05`. Las lecturas subieron 14: `7770bef` +4, `758fc2d` +4, `d7a12ff` +3 y `5f55e1f` +3.
- **Observaciones de la prueba:** El oráculo del envío acepta cualquier respuesta que no sea la redirección a «enviada», pero lo completa la comprobación de que no se registró ninguna solicitud.
- **Qué hacer:**
  - A.4: `consultas_db:sum_30` y `consultas_lectura:sum_30` (4 de 14 = 29 % → 30), `memoria_peak_mb:sum_90` (335 de 359 KB = 93 %, tope 90) y `memoria_final_mb:sum_70` (42 de 62 KB = 68 % → 70). Reescribe la Nota heredada (50, 50, 90, 60).
  - A.4: el `Costo explicado:` (+3 en `d7a12ff`) sigue siendo cierto; agregar +3 en `5f55e1f`.
- **¿Se descarta con certeza?:** Sí.

### AC4: Selección de área para usuarios con múltiples áreas

#### Caso AC4-001 · Área obligatoria antes del calendario

- **Salud:** 90/100 (`consultas_db` 50, `consultas_lectura` 50). Con ajuste: 99/100.
- **Resultado:** PASSED en los 47 commits medidos, desde `dc057b4`.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** Es el caso puro de C-5: cuatro peticiones que redirigen al selector. Las consultas eran 20 hasta `b7b9a84`, bajaron a 16 con `78208b6` (US-09) y volvieron a 20 con `2865189` (US-10). La herramienta toma 16 como objetivo, y la única subida desde ahí es ajena. Ningún commit de US-02 movió este test.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:**
  - A.4: `consultas_db:sum_90` y `consultas_lectura:sum_90` (4 de 4 = 100 %, tope 90), con una Nota `Ajuste de salud:` nueva que nombre `78208b6` y `2865189`.
  - B: que el mínimo especial caduque cuando se revierte la bajada que lo fijó (C-5).
- **¿Se descarta con certeza?:** Sí: la serie vuelve exactamente al valor anterior a `78208b6`.

#### Caso AC4-002 · Selección válida y persistencia del área

- **Salud:** 64/100 (`duracion_ejecucion` 62, `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 36, `memoria_final_mb` 38). Con ajuste: 74/100.
- **Resultado:** PASSED en 44 commits, desde `78208b6`. FAILED de `dc057b4` a `b7b9a84` con `assert 200 == 302` (C-3).
- **Veredicto:** Resultado real, costo necesario.
- **Por qué:** Recorre el asistente entero con el área elegida (selector, pasos 1 a 3 y envío), así que acumula todos los costos. Las lecturas pasaron de 58 a 102: `d7a12ff` +20 y `63c714a` +1 son propios, `758fc2d` +15 es R-2 y `7770bef` +8 es ajeno. En memoria pico `7770bef` trae 119 de 202 KB.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:**
  - A.4: `consultas_db:sum_20` y `consultas_lectura:sum_20` (8 de 44 = 18 % → 20), `memoria_peak_mb:sum_60` (119 de 202 KB = 59 % → 60) y `memoria_final_mb:sum_40` (31 de 86 KB = 36 % → 40). Reescribe la Nota heredada (30, 30, 70, 60); `da01bef` ya no está en la subida.
  - A.4: el `Costo explicado:` (+20 en `d7a12ff`, +1 en `63c714a`) sigue siendo cierto.
- **¿Se descarta con certeza?:** Sí para la parte ajustada.

#### Caso AC4-003 · Selector enviado sin área

- **Salud:** 100/100 (`memoria_peak_mb` 98, `memoria_final_mb` 99, que redondean a 100).
- **Resultado:** PASSED en los 47 commits medidos, desde `dc057b4`.
- **Veredicto:** Sano.
- **Por qué:** Un POST vacío al selector y un GET del inicio. La memoria subió 9 y 10 KB desde `5f55e1f`, apenas sobre el piso y sin un commit al que atribuirla; no llega a bajar la salud del test.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC4-004 · Área ajena o desactivada

- **Salud:** 98/100 (`memoria_peak_mb` 88, `memoria_final_mb` 87). Con ajuste: 99/100.
- **Resultado:** PASSED en los 47 commits medidos, desde `dc057b4`.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** Envía cinco valores inválidos al selector, que lo vuelve a dibujar cada vez. Su memoria subió 26 y 27 KB desde `b706282`, 19 KB de ellos en `e61af05` (plantillas base); las consultas no cambiaron.
- **Observaciones de la prueba:** Con SQLite da 4 duplicadas más que con PostgreSQL (P1); no afecta a la medición, que es con PostgreSQL.
- **Qué hacer:**
  - A.4: `memoria_peak_mb:sum_70` y `memoria_final_mb:sum_70` (19 de 26 y de 27 KB = 72 % y 71 % → 70), con una Nota `Ajuste de salud:` nueva que nombre `e61af05`.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC4-005 · Cambio de área durante el flujo

- **Salud:** 93/100 (`consultas_db` 78, `consultas_lectura` 78, `memoria_peak_mb` 94, `memoria_final_mb` 77). Con ajuste: 95/100.
- **Resultado:** PASSED en los 47 commits medidos, desde `dc057b4`.
- **Veredicto:** Resultado real, costo necesario.
- **Por qué:** Las lecturas subieron 4 desde `561bba1` (de 36 a 40): `d7a12ff` +1 y `5f55e1f` +1 son propios, `758fc2d` +1 es R-2 y `7770bef` +1 es ajeno. En memoria final, `e61af05` trae 13 de los 26 KB.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:**
  - A.4: `consultas_db:sum_30` y `consultas_lectura:sum_30` (1 de 4 = 25 % → 30) y `memoria_final_mb:sum_50` (13 de 26 KB = 50 %). La Nota heredada (60, 60 y `memoria_peak_mb:sum_80`) se reescribe: la memoria pico ya no tiene un salto ajeno en su subida desde el objetivo y pierde el ajuste.
  - A.4: el `Costo explicado:` (+1 en `d7a12ff`) sigue siendo cierto; agregar +1 en `5f55e1f`.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC4-006 · Sin selector con una sola área

- **Salud:** 66/100 (`duracion_ejecucion` 91, `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 3, `memoria_final_mb` 62). Con ajuste: 88/100.
- **Resultado:** PASSED en los 47 commits medidos, desde `dc057b4`.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** Seis peticiones de un usuario con una sola área, que vuelven al asistente. El objetivo de las consultas es un mínimo especial (34 lecturas) que fijó `78208b6` (C-5). Desde ahí subieron 26: ajenos `2865189` +8, `8d11c4c` +2, `da01bef` +2, `29a9106` +1 y `7770bef` +3, en total 16; propios `d7a12ff` +5 y `5f55e1f` +1; R-2 `758fc2d` +4. En memoria pico, `7770bef` trae 170 de 197 KB.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:**
  - A.4: `consultas_db:sum_60` y `consultas_lectura:sum_60` (16 de 26 = 62 % → 60), `memoria_peak_mb:sum_90` (170 de 197 KB = 86 % → 90) y `memoria_final_mb:sum_50` (37 de 71 KB = 52 % → 50). Reescribe la Nota heredada (50, 50, 90, 60).
  - A.4: el `Costo explicado:` (+5 en `d7a12ff`) sigue siendo cierto; agregar +1 en `5f55e1f`.
  - B: mínimo especial con bajada ajena revertida (C-5).
- **¿Se descarta con certeza?:** Sí.

#### Caso AC4-008 · Información de la unidad acotada al área

- **Salud:** 82/100 (`consultas_db` 61, `consultas_lectura` 60, `memoria_peak_mb` 0, `memoria_final_mb` 94). Con ajuste: 95/100.
- **Resultado:** PASSED en 18 commits, desde `d7a12ff`. FAILED antes con `Solicitud(fecha)` (C-3) y con `assert None is not None` de `78208b6` a `561bba1`: el panel de bloques no mostraba quién pidió cada bloque hasta `d7a12ff` (#54, «publicar solicitantes»).
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** Tres consultas del panel de bloques del día. Desde `eed76db`, `7770bef` (bloques por área) suma 3 lecturas y 207 KB de memoria pico, de 6 lecturas y 211 KB en total; `758fc2d` suma las otras 3 lecturas (una de `Parametros` por panel).
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:**
  - A.4: `consultas_db:sum_50` y `consultas_lectura:sum_50` (3 de 6 = 50 %), `memoria_peak_mb:sum_90` (207 de 211 KB = 98 %, tope 90) y `memoria_final_mb:sum_70` (10 de 15 KB = 67 % → 70). La Nota heredada (90, 90, 90, 60) baja en consultas por `758fc2d`.
- **¿Se descarta con certeza?:** Sí.

### AC5: Registro con estado de validación pendiente

#### Caso AC5-001 · Registro con estado pendiente

- **Salud:** 66/100 (`duracion_ejecucion` 63, `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 69, `memoria_final_mb` 24). Con ajuste: 71/100.
- **Resultado:** PASSED en 38 commits, desde `09db5d1`. FAILED de `dc057b4` a `b7b9a84` (`assert 200 == 302`), en `78208b6` (`resuelta_por`) y de `124ae67` a `9e699cd` (`asignada_a`): campos que el test lee y que llegan después (C-3).
- **Veredicto:** Defecto real.
- **Por qué:** Es el envío del paso 3 con un bloque, la petición más cara del asistente: 43 consultas y 17 duplicadas en el CSV de `de79529`. Las lecturas pasaron de 21 a 40 desde `561bba1`: `d7a12ff` +8 (revisión del horario), `63c714a` +1, `758fc2d` +6 (7 lecturas de `Parametros` en el envío, R-2) y `7770bef` +4. La revisión repetida del horario (R-1) sigue: E1 muestra la misma petición con 18 consultas repetidas.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:**
  - A.1 (R-1): la Observación QA heredada (Baja) sigue; actualizar «41 consultas, 13 de ellas repetidas» en `d9c19fc` a «43 consultas, 17 de ellas duplicadas» en `de79529`, y las líneas a `views.py` 414 a 418, `services.py` 267 y 304 y `models.py` 377 y 427.
  - A.4: `consultas_db:sum_20` y `consultas_lectura:sum_20` (4 de 19 = 21 % → 20) y `memoria_peak_mb:sum_30` (11 de 39 KB = 28 % → 30), solo por la parte de `7770bef`. Reescribe la Nota heredada (30, 30, 50).
  - A.4: el `Costo explicado:` (+8 en `d7a12ff`, +1 en `63c714a`) sigue siendo cierto; la parte evitable sigue nombrada como R-1.
- **¿Se descarta con certeza?:** Sí: el defecto se reprodujo fuera de pytest (E1) y el código de `main` lo explica.

#### Caso AC5-002 · Confirmación del envío

- **Salud:** 72/100 (`duracion_ejecucion` 84, `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 68, `memoria_final_mb` 64). Con ajuste: 77/100.
- **Resultado:** PASSED en 44 commits, desde `78208b6`. FAILED de `dc057b4` a `b7b9a84` con `KeyError: 'location'` (el envío no redirigía, C-3).
- **Veredicto:** Resultado real, costo necesario.
- **Por qué:** El envío más las dos visitas a la página de confirmación (la propia y la de otro usuario). Sube igual que AC5-001 en el envío (19 lecturas, de 33 a 52), y la memoria final, +33 KB, no tiene salto ajeno: 14 KB son de `758fc2d`.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:**
  - A.4: `consultas_db:sum_20` y `consultas_lectura:sum_20` (4 de 19 = 21 % → 20) y `memoria_peak_mb:sum_30` (11 de 39 KB = 28 % → 30). Reescribe la Nota heredada (40, 40, 60); `da01bef` ya no está en la subida.
  - A.4: el `Costo explicado:` (+8 en `d7a12ff`, +1 en `63c714a`) sigue siendo cierto.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC5-003 · Estado pendiente visible

- **Salud:** 92/100 (`consultas_db` 92, `consultas_lectura` 92, `memoria_peak_mb` 40, `memoria_final_mb` 98). Con ajuste: 99/100.
- **Resultado:** PASSED en 38 commits, desde `09db5d1`. FAILED antes con `NoReverseMatch` de `mis_solicitudes`, con el panel sin datos y con `KeyError: 'fecha'` en el panel (pantallas de US-09 y US-07 que llegan después, C-3).
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** La Ejecución mide Mis solicitudes (US-09) y el panel del validador (US-07): ninguna página de US-02. Las lecturas pasaron de 25 a 26 en `7770bef`; la memoria pico subió 96 KB desde `72ac1e6`, 75 KB en `7770bef` y 11 KB en `0190b2b`. Los 10 KB de `758fc2d` son las marcas de tope que US-04 agregó al panel.
- **Observaciones de la prueba:** Ninguna: la dependencia de otras pantallas está dicha en su Nota y es lo que pide el criterio.
- **Qué hacer:**
  - A.4: `consultas_db:sum_90` y `consultas_lectura:sum_90` (1 de 1, tope 90) y `memoria_peak_mb:sum_90` (86 de 96 KB = 90 %). Reescribe la Nota heredada (40, 40, 70).
  - A.4: quitar el `Costo explicado:` heredado (+8 en `d7a12ff`, +1 en `63c714a`): la Ejecución no subió en esos commits (25 lecturas antes y después).
- **¿Se descarta con certeza?:** Sí.

#### Caso AC5-004 · Atomicidad ante un error

- **Salud:** 69/100 (`duracion_ejecucion` 62, `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 60, `memoria_final_mb` 67). Con ajuste: 76/100.
- **Resultado:** PASSED en los 47 commits medidos, desde `dc057b4`.
- **Veredicto:** Resultado real, costo necesario.
- **Por qué:** Un envío que falla al crear el acompañante y vuelve atrás. Llega más lejos que un envío normal antes de fallar, así que paga toda la revisión: las lecturas pasaron de 30 a 53, con `d7a12ff` +10, `63c714a` +1, `758fc2d` +6 y `7770bef` +6.
- **Observaciones de la prueba:** El oráculo de la respuesta acepta cualquier cosa que no sea la redirección a «enviada», pero lo completan tres consultas a la base de datos (solicitud, bloques y acompañante) que sí pueden fallar.
- **Qué hacer:**
  - A.4: `consultas_db:sum_30` y `consultas_lectura:sum_30` (6 de 23 = 26 % → 30) y `memoria_peak_mb:sum_30` (18 de 66 KB = 27 % → 30). Reescribe la Nota heredada (40, 40, 50).
  - A.4: el `Costo explicado:` (+10 en `d7a12ff`, +1 en `63c714a`) sigue siendo cierto.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC5-005 · Sin duplicados por reenvío

- **Salud:** 66/100 (`duracion_ejecucion` 77, `consultas_db` 14, `consultas_lectura` 8, `memoria_peak_mb` 4, `memoria_final_mb` 58). Con ajuste: 76/100.
- **Resultado:** PASSED en 44 commits, desde `78208b6`. FAILED de `dc057b4` a `b7b9a84` con `KeyError: 'location'` (C-3).
- **Veredicto:** Resultado real, costo necesario.
- **Por qué:** Tres envíos y una recarga de la confirmación. Las lecturas subieron 27 desde `561bba1` (de 59 a 86): `d7a12ff` +10, `63c714a` +1 y `5f55e1f` +2 son propios, `758fc2d` +8 es R-2 y `7770bef` +6 es ajeno. En memoria pico, en cambio, `7770bef` trae 103 de 147 KB.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:**
  - A.4: `consultas_db:sum_20` y `consultas_lectura:sum_20` (6 de 27 = 22 % → 20) y `memoria_peak_mb:sum_70` (103 de 147 KB = 70 %). Reescribe la Nota heredada (40, 40, 80).
  - A.4: el `Costo explicado:` (+10 en `d7a12ff`, +1 en `63c714a`) sigue siendo cierto; agregar +2 en `5f55e1f`.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC5-006 · Solicitud pendiente propia repetida

- **Salud:** 77/100 (`duracion_ejecucion` 88, `consultas_db` 47, `consultas_lectura` 46, `memoria_peak_mb` 0, `memoria_final_mb` 92). Con ajuste: 91/100.
- **Resultado:** PASSED en 18 commits, desde `d7a12ff`. FAILED antes con `Solicitud(fecha)` (C-3) y con `assert 200 == 302` de `78208b6` a `561bba1`: el rechazo del bloque ya pedido por el mismo usuario llegó con `d7a12ff`.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** Un envío rechazado, su página y un nuevo paso 1. La memoria pico subió 386 KB desde `eed76db`, 376 KB de `7770bef`. Las lecturas subieron 15: `7770bef` +6, `758fc2d` +7 y `5f55e1f` +2.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:**
  - A.4: `consultas_db:sum_40` y `consultas_lectura:sum_40` (6 de 15 = 40 %) y `memoria_peak_mb:sum_90` (376 de 386 KB = 97 %, tope 90). La Nota heredada (90, 90, 90) baja en consultas por `758fc2d` y `5f55e1f`.
  - A.4: Nota `Costo explicado:` nueva: +2 en `5f55e1f`.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC5-007 · Doble envío simultáneo

- **Salud:** 95/100 (`memoria_peak_mb` 85, `memoria_final_mb` 93; sin las métricas de base de datos, por `sin_db`). Con ajuste: 97/100.
- **Resultado:** PASSED en 24 commits, siempre desde `63c714a` (11 seguidos). FAILED de forma intermitente con `assert 2 == 1` entre `dc057b4` y `725d165`, como dice su Nota.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** El objetivo de la memoria pico es un mínimo especial (445 KB); desde `eed76db` subió 25 KB, 11 KB en `7770bef`. La memoria final subió 11 KB desde `5f55e1f`, 9 KB en `758fc2d` (las marcas del envío), que no se descuenta (supuesto 2). Nada de US-02 lo bajó.
- **Observaciones de la prueba:** Con SQLite se salta (P1); solo PostgreSQL lo mide, y su Nota lo dice. La protección viene de `63c714a`; si se quita, este es el único caso que lo detecta.
- **Qué hacer:**
  - A.4: `memoria_peak_mb:sum_50` (11 de 25 KB = 46 % → 50), con una Nota `Ajuste de salud:` nueva que nombre `7770bef`.
- **¿Se descarta con certeza?:** Sí para la parte ajustada.

### AC6: Identificación de las personas en sala

#### Caso AC6-001 · Identificación completa de las personas

- **Salud:** 64/100 (`duracion_ejecucion` 79, `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 56, `memoria_final_mb` 0). Con ajuste: 69/100.
- **Resultado:** PASSED en 44 commits, desde `78208b6`. FAILED de `dc057b4` a `b7b9a84` con `assert (302 == 302 and 200 == 302)` (el paso 3 no redirigía, C-3).
- **Veredicto:** Resultado real, costo necesario.
- **Por qué:** El paso 2 con dos acompañantes y el envío. Las lecturas pasaron de 26 a 52: `d7a12ff` +12 y `63c714a` +1 son propios, `758fc2d` +8 es R-2 y `7770bef` +5 es ajeno. La memoria final (0 puntos, +45 KB) es toda propia: `d7a12ff` +22 KB y `758fc2d` +14 KB.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:**
  - A.4: `consultas_db:sum_20` y `consultas_lectura:sum_20` (5 de 26 = 19 % → 20) y `memoria_peak_mb:sum_30` (17 de 60 KB = 28 % → 30). Reescribe la Nota heredada (30, 30, 30).
  - A.4: el `Costo explicado:` (+12 en `d7a12ff`, +1 en `63c714a`) sigue siendo cierto.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC6-002 · Solicitante como única persona

- **Salud:** 60/100 (`duracion_ejecucion` 46, `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 54, `memoria_final_mb` 0). Con ajuste: 67/100.
- **Resultado:** PASSED en 44 commits, desde `78208b6`. FAILED de `dc057b4` a `b7b9a84` con `assert (302 == 302 and 200 == 302)` (C-3).
- **Veredicto:** Resultado real, costo necesario.
- **Por qué:** Igual que AC6-001 sin acompañantes: las lecturas también suben 26 (de 26 a 52) con el mismo reparto, pero la memoria final tiene una parte ajena (`7770bef` +9 KB de 46 KB) que en AC6-001 no supera la tolerancia. Es el test con peor `duracion_ejecucion` (46), con +28 ms desde `561bba1`, 14 de ellos en `d7a12ff`.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:**
  - A.4: `consultas_db:sum_20` y `consultas_lectura:sum_20` (5 de 26 = 19 % → 20), `memoria_peak_mb:sum_30` (17 de 61 KB = 28 % → 30) y `memoria_final_mb:sum_20` (9 de 46 KB = 20 %). Reescribe la Nota heredada (30, 30, 40).
  - A.4: el `Costo explicado:` (+12 en `d7a12ff`, +1 en `63c714a`) sigue siendo cierto.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC6-003 · Discrepancia entre cantidad e identificados

- **Salud:** 100/100 (por construcción, C-4).
- **Resultado:** PASSED en 3 commits, desde `5f55e1f`. FAILED de `dc057b4` a `0ee34aa` con el mensaje «Declaraste 3 personas en sala, así que faltan los datos de 2 acompañante(s); tienes 1 completo(s).»
- **Veredicto:** Sano.
- **Por qué:** La Observación QA heredada ya no corresponde: `revisar_acompanantes` (`services.py`, líneas 40 y 42) informa ahora la diferencia («Faltan los datos de N acompañantes») y tiene un texto propio cuando sobran («Sobra 1 acompañante»). E2: falla en `0ee34aa` y pasa en `de79529`.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:**
  - A.1: quitar la Etiqueta QA (Baja) y la Observación QA heredadas.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC6-004 · Acompañante incompleto o inválido

- **Salud:** 72/100 (`duracion_ejecucion` 88, `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 64, `memoria_final_mb` 69). Con ajuste: 74/100.
- **Resultado:** PASSED en los 47 commits medidos, desde `dc057b4`.
- **Veredicto:** Resultado real, costo necesario.
- **Por qué:** Cuatro envíos del paso 2 con un acompañante mal escrito. Las lecturas pasaron de 26 a 47: `d7a12ff` +12 (tres por envío) y `758fc2d` +6 son de US-02; `7770bef` +3 es ajeno. En memoria, `e61af05` y `7770bef` suman 27 de 75 KB en pico.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:**
  - A.4: `memoria_peak_mb:sum_40` (27 de 75 KB = 36 % → 40) y `memoria_final_mb:sum_20` (15 de 63 KB = 24 % → 20). Las consultas pierden el ajuste (3 de 21 = 14 % → 10): se quita `consultas_db:sum_30` y `consultas_lectura:sum_30` de la Nota heredada.
  - A.4: el `Costo explicado:` (+12 en `d7a12ff`) sigue siendo cierto; agregar `5f55e1f` en memoria (+13 KB).
- **¿Se descarta con certeza?:** Sí.

#### Caso AC6-005 · Acompañantes duplicados o coincidentes

- **Salud:** 72/100 (`duracion_ejecucion` 87, `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 61, `memoria_final_mb` 69). Con ajuste: 74/100.
- **Resultado:** PASSED en los 47 commits medidos, desde `dc057b4`.
- **Veredicto:** Resultado real, costo necesario.
- **Por qué:** Tiene las mismas lecturas que AC6-004 (de 26 a 47, con el mismo reparto), pero su memoria final no tiene parte de `7770bef` sobre la tolerancia ni de `758fc2d`: de 62 KB, 15 son de `e61af05` y 34 de `d7a12ff` y `5f55e1f`.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:**
  - A.4: `memoria_peak_mb:sum_40` (29 de 79 KB = 37 % → 40) y `memoria_final_mb:sum_30` (15,4 de 61,7 KB = 25 % → 30). Las consultas pierden el ajuste (3 de 21 = 14 % → 10): se quita `consultas_db:sum_30` y `consultas_lectura:sum_30` de la Nota heredada.
  - A.4: el `Costo explicado:` (+12 en `d7a12ff`) sigue siendo cierto; agregar `5f55e1f` en memoria (+16 y +13 KB).
- **¿Se descarta con certeza?:** Sí.

#### Caso AC6-006 · Límite de personas y acompañantes

- **Salud:** 70/100 (`duracion_ejecucion` 74, `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 65, `memoria_final_mb` 58). Con ajuste: 76/100.
- **Resultado:** PASSED en los 47 commits medidos, desde `dc057b4`.
- **Veredicto:** Resultado real, costo necesario.
- **Por qué:** Tres envíos del paso 2 con cinco filas de acompañantes y el envío final. Las lecturas pasaron de 40 a 80: `d7a12ff` +20 y `63c714a` +1 son propios, `758fc2d` +12 es R-2 y `7770bef` +7 es ajeno.
- **Observaciones de la prueba:** El envío final (`_post_confirmacion`) está en Ejecución y no tiene aserción propia sobre la respuesta: lo usa la Verificación para comprobar que se registran 5 personas. Es parte del escenario del caso, no una lectura de verificación.
- **Qué hacer:**
  - A.4: `consultas_db:sum_20` y `consultas_lectura:sum_20` (7 de 40 = 18 % → 20), `memoria_peak_mb:sum_40` (36 de 103 KB = 35 % → 40) y `memoria_final_mb:sum_30` (22 de 82 KB = 27 % → 30). Reescribe la Nota heredada (30, 30, 40).
  - A.4: el `Costo explicado:` (+20 en `d7a12ff`, +1 en `63c714a`) sigue siendo cierto.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC6-007 · Identificación visible para el validador

- **Salud:** 90/100 (`consultas_db` 86, `consultas_lectura` 86, `memoria_peak_mb` 25). Con ajuste: 99/100.
- **Resultado:** PASSED en 43 commits, desde `124ae67`. FAILED de `dc057b4` a `78208b6` con `assert None is not None`: el panel del validador no existía con esos datos (US-07, C-3).
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** Mide solo el panel del validador, como AC3-009 pero leyendo los acompañantes: +1 lectura en `7770bef` (de 14 a 15) y +94 KB de pico desde `72ac1e6`, 74 KB en `7770bef` y 10 KB en `0190b2b`.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:**
  - A.4: `consultas_db:sum_90` y `consultas_lectura:sum_90` (1 de 1, tope 90) y `memoria_peak_mb:sum_90` (84 de 94 KB = 89 % → 90). Reescribe la Nota heredada (40, 40, 60).
  - A.4: quitar el `Costo explicado:` heredado (+8 en `d7a12ff`, +1 en `63c714a`): la Ejecución no subió en esos commits (14 lecturas antes y después).
- **¿Se descarta con certeza?:** Sí.

#### Caso AC6-008 · Caracteres especiales o maliciosos

- **Salud:** 64/100 (`duracion_ejecucion` 70, `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 9, `memoria_final_mb` 59). Con ajuste: 73/100.
- **Resultado:** PASSED en 44 commits, desde `78208b6`. FAILED de `dc057b4` a `b7b9a84` con `KeyError: 'location'` (C-3).
- **Veredicto:** Resultado real, costo necesario.
- **Por qué:** Resumen, envío, confirmación y panel del validador con datos maliciosos. Las lecturas pasaron de 51 a 80: `d7a12ff` +12 y `63c714a` +1, `758fc2d` +10 (es el que más lee `Parametros` después de AC3-008) y `7770bef` +6. En memoria pico, `7770bef` trae 89 de 144 KB.
- **Observaciones de la prueba:** Ninguna: el panel del validador es uno de los lugares que nombra el caso, como dice su Nota.
- **Qué hacer:**
  - A.4: `consultas_db:sum_20` y `consultas_lectura:sum_20` (6 de 29 = 21 % → 20) y `memoria_peak_mb:sum_60` (89 de 144 KB = 62 % → 60). Reescribe la Nota heredada (40, 40, 70).
  - A.4: el `Costo explicado:` (+12 en `d7a12ff`, +1 en `63c714a`) sigue siendo cierto.
- **¿Se descarta con certeza?:** Sí.

### AC7: Calendario de lunes a viernes con vista mensual

#### Caso AC7-001 · Vista mensual por defecto

- **Salud:** 79/100 (`consultas_db` 50, `consultas_lectura` 47, `memoria_peak_mb` 29, `memoria_final_mb` 62). Con ajuste: 91/100.
- **Resultado:** PASSED en los 47 commits medidos, desde `dc057b4`.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** Un GET del inicio del asistente. La memoria pico subió 117 KB desde `561bba1`, 101 KB de `7770bef`; la final, 49 KB, con `7770bef` +27 KB y `e61af05` +10 KB. Las lecturas subieron 4 (de 15 a 19), una por commit: `7770bef`, `d7a12ff`, `5f55e1f` y `758fc2d`.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:**
  - A.4: `consultas_db:sum_30` y `consultas_lectura:sum_30` (1 de 4 = 25 % → 30), `memoria_peak_mb:sum_90` (101 de 117 KB = 86 % → 90) y `memoria_final_mb:sum_80` (37 de 49 KB = 75 % → 80). Reescribe la Nota heredada (60, 60, 80, 70); `2865189` y `da01bef` ya no están en la subida desde el objetivo.
  - A.4: el `Costo explicado:` (+1 en `d7a12ff`) sigue siendo cierto; agregar +1 en `5f55e1f`.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC7-002 · Calendario de días hábiles

- **Salud:** 0/100 (las 10 métricas en 0: ningún commit PASSED).
- **Resultado:** FAILED en los 47 commits medidos, siempre en la aserción de los encabezados: «El calendario muestra las columnas ['LUN', …, 'DOM']» hasta `72ac1e6` y «['Lun', …, 'Dom']» desde `0190b2b`. Las aserciones anteriores (ninguna celda de fin de semana seleccionable, el modelo rechaza un bloque de sábado) pasan.
- **Veredicto:** Defecto real.
- **Por qué:** Es D-1. Descartado el tramo anacrónico, falla siempre la misma aserción del oráculo; el cambio de mayúsculas de `0190b2b` es solo de formato. E4 lo confirma fuera de pytest y `AgendaCalendar` (`calendar.py`, línea 13) tiene los siete nombres. No lleva `sin_implementacion`: la funcionalidad existe y está mal en una parte.
- **Observaciones de la prueba:** Las aserciones están ordenadas para que el fallo muestre primero lo que sí funciona, como dice su Nota. El caso usa el mes de la primera fecha pedible y el siguiente, así que no depende del día en que corre.
- **Qué hacer:**
  - A.1 (D-1): la Observación QA heredada (Baja) sigue; cambiar «en `main` (`d9c19fc`)» por «desde `dc057b4` hasta `de79529`».
  - A.5: ADR-02-06 (Propuesto) decide si lunes a viernes es un requisito visual; si se acepta, la prioridad sube a Media.
- **¿Se descarta con certeza?:** Sí: el defecto está en el código de `main` y se reprodujo fuera de pytest.

#### Caso AC7-004 · Navegación entre meses

- **Salud:** 100/100 (por construcción, C-4).
- **Resultado:** PASSED en 3 commits, desde `5f55e1f`. FAILED de `dc057b4` a `0ee34aa` con «Responden con error interno: month=13, month=0».
- **Veredicto:** Sano.
- **Por qué:** La Observación QA heredada ya no corresponde: `construir_calendario_contexto` (`calendar.py`, línea 103) valida el mes y el año y, fuera de rango, vuelve a la primera fecha pedible. E3: en el calendario público sin sesión, `month=13`, `month=0` y `year=99999` daban 500 en `0ee34aa` y dan 200 en `de79529`.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:**
  - A.1: quitar la Etiqueta QA (Media) y la Observación QA heredadas.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC7-005 · Bloques del día y su estado

- **Salud:** 80/100 (`consultas_db` 43, `consultas_lectura` 43, `memoria_peak_mb` 17, `memoria_final_mb` 97). Con ajuste: 93/100.
- **Resultado:** PASSED en 18 commits, desde `d7a12ff`. FAILED antes con `Solicitud(fecha)` (C-3) y con «'Respuesta pendiente' in …» de `78208b6` a `561bba1`: el estado de cada bloque se publicó en `d7a12ff`.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** Un solo panel de bloques del día. Las lecturas pasaron de 7 a 9 desde `eed76db`: +1 de `7770bef` (las áreas de los bloques) y +1 de `758fc2d` (otra lectura de `Parametros`). La memoria pico, +83 KB, es casi toda de `7770bef` (+78 KB).
- **Observaciones de la prueba:** Importa `Bloqueo` y `Motivo` (C-3).
- **Qué hacer:**
  - A.4: `consultas_db:sum_50` y `consultas_lectura:sum_50` (1 de 2 = 50 %) y `memoria_peak_mb:sum_90` (78 de 83 KB = 95 %, tope 90). La Nota heredada (90, 90, 90, 90) baja en consultas por `758fc2d`; `memoria_final_mb` pierde el ajuste (+10 KB desde `5f55e1f`, sin salto ajeno).
  - A.2: importar `Bloqueo` y `Motivo` dentro del test (C-3).
- **¿Se descarta con certeza?:** Sí.

#### Caso AC7-006 · Semántica y accesibilidad del calendario

- **Salud:** 80/100 (`consultas_db` 53, `consultas_lectura` 47, `memoria_peak_mb` 32, `memoria_final_mb` 64). Con ajuste: 91/100.
- **Resultado:** PASSED en los 47 commits medidos, desde `dc057b4`.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** El mismo GET del inicio que AC7-001, con la región del calendario: las lecturas suben igual (de 15 a 19), pero su memoria final tiene menos parte ajena (26 de 42 KB, solo `7770bef`).
- **Observaciones de la prueba:** El uso con teclado y lector de pantalla queda fuera de pytest (ADR-G-13), como dice su Nota.
- **Qué hacer:**
  - A.4: `consultas_db:sum_30` y `consultas_lectura:sum_30` (1 de 4 = 25 % → 30), `memoria_peak_mb:sum_90` (102 de 117 KB = 87 % → 90) y `memoria_final_mb:sum_60` (26 de 42 KB = 62 % → 60). Reescribe la Nota heredada (60, 60, 80, 70).
  - A.4: el `Costo explicado:` (+1 en `d7a12ff`) sigue siendo cierto; agregar +1 en `5f55e1f`.
- **¿Se descarta con certeza?:** Sí.

### AC8: Solicitud de un mismo horario en un rango de tiempo

#### Caso AC8-001 · Mismo horario en un rango válido

- **Salud:** 0/100 en el informe; S/IMPL tras el consumo.
- **Resultado:** SKIPPED («Pendiente de implementación») en los 47 commits medidos, sin ningún FAILED.
- **Veredicto:** No implementado.
- **Por qué:** El asistente no tiene solicitud por rango (ADR-02-02, Aceptado, la define). Sin la etiqueta, la herramienta le da 0 y lo promedia: los nueve casos no implementados bajan la global de 78 a 67.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:**
  - `sin_implementacion`: agregar la etiqueta en el campo 8.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC8-002 · Rango invertido

- **Salud:** 0/100 en el informe; S/IMPL tras el consumo.
- **Resultado:** SKIPPED en los 47 commits medidos, sin ningún FAILED.
- **Veredicto:** No implementado.
- **Por qué:** Depende de la misma funcionalidad que AC8-001; el rechazo de un término anterior al inicio no tiene dónde ocurrir todavía.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:**
  - `sin_implementacion`: agregar la etiqueta en el campo 8.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC8-003 · Rango fuera del período

- **Salud:** 0/100 en el informe; S/IMPL tras el consumo.
- **Resultado:** SKIPPED en los 47 commits medidos, sin ningún FAILED.
- **Veredicto:** No implementado.
- **Por qué:** Sin solicitud por rango no hay bordes del rango que comparar con el período pedible.
- **Observaciones de la prueba:** Su Nota ya pide tomar los bordes de los límites del día en que corre; con R-2 corregido, esos límites salen de `Parametros` leído una vez.
- **Qué hacer:**
  - `sin_implementacion`: agregar la etiqueta en el campo 8.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC8-004 · Rango con fechas no disponibles

- **Salud:** 0/100 en el informe; S/IMPL tras el consumo.
- **Resultado:** SKIPPED en los 47 commits medidos, sin ningún FAILED.
- **Veredicto:** No implementado.
- **Por qué:** La pantalla que muestra fechas libres y ocupadas con su motivo no existe.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:**
  - `sin_implementacion`: agregar la etiqueta en el campo 8.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC8-005 · Rango de un solo día

- **Salud:** 0/100 en el informe; S/IMPL tras el consumo.
- **Resultado:** SKIPPED en los 47 commits medidos, sin ningún FAILED.
- **Veredicto:** No implementado.
- **Por qué:** El caso borde del rango (inicio igual a término) depende de la misma funcionalidad ausente.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:**
  - `sin_implementacion`: agregar la etiqueta en el campo 8.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC8-006 · Rango de varias semanas o meses

- **Salud:** 0/100 en el informe; S/IMPL tras el consumo.
- **Resultado:** SKIPPED en los 47 commits medidos, sin ningún FAILED.
- **Veredicto:** No implementado.
- **Por qué:** No hay solicitud por rango que cruce fines de semana o cambios de mes.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:**
  - `sin_implementacion`: agregar la etiqueta en el campo 8.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC8-007 · Atomicidad del rango

- **Salud:** 0/100 en el informe; S/IMPL tras el consumo.
- **Resultado:** SKIPPED en los 47 commits medidos, sin ningún FAILED.
- **Veredicto:** No implementado.
- **Por qué:** No existe el registro de varias solicitudes en una sola transacción.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:**
  - `sin_implementacion`: agregar la etiqueta en el campo 8.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC8-008 · Datos comunes a todo el rango

- **Salud:** 0/100 en el informe; S/IMPL tras el consumo.
- **Resultado:** SKIPPED en los 47 commits medidos, sin ningún FAILED.
- **Veredicto:** No implementado.
- **Por qué:** No hay rango al que copiar área, motivo, requerimientos y personas.
- **Observaciones de la prueba:** La segunda Nota heredada dice que este caso heredará el defecto de AC3-001 porque el paso 2 no ofrece los requerimientos; desde `5f55e1f` sí los ofrece, así que esa Nota ya no corresponde.
- **Qué hacer:**
  - `sin_implementacion`: agregar la etiqueta en el campo 8.
  - A.4: quitar la Nota sobre el defecto de AC3-001.
- **¿Se descarta con certeza?:** Sí.

### AC9: Selección restringida a días con bloques disponibles

#### Caso AC9-001 · Día con bloques disponibles

- **Salud:** 80/100 (`consultas_db` 60, `consultas_lectura` 58, `memoria_peak_mb` 0, `memoria_final_mb` 81). Con ajuste: 94/100.
- **Resultado:** PASSED en 18 commits, desde `d7a12ff`. FAILED de `dc057b4` a `561bba1` porque el enlace del día no llevaba `&paso=1`: cambio de formato que trajo `d7a12ff`.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** El calendario y el panel del día que enlaza. Las lecturas subieron 5 desde `eed76db` (de 24 a 29): `7770bef` +2, `758fc2d` +2 y `5f55e1f` +1. La memoria pico, +182 KB, es de `7770bef` en +171 KB.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:**
  - A.4: `consultas_db:sum_40` y `consultas_lectura:sum_40` (2 de 5 = 40 %), `memoria_peak_mb:sum_90` (171 de 182 KB = 94 %, tope 90) y `memoria_final_mb:sum_70` (23 de 33 KB = 70 %). La Nota heredada (90, 90, 90, 70) baja en consultas por `758fc2d` y `5f55e1f`.
  - A.4: Nota `Costo explicado:` nueva: +1 en `5f55e1f`.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC9-002 · Día sin jornada configurada

- **Salud:** 75/100 (`duracion_ejecucion` 97, `consultas_db` 48, `consultas_lectura` 47, `memoria_peak_mb` 0, `memoria_final_mb` 61). Con ajuste: 90/100.
- **Resultado:** PASSED en los 47 commits medidos, desde `dc057b4`.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** Dos calendarios de dos meses. Cada commit que toca el calendario suma una lectura por calendario: `7770bef`, `d7a12ff`, `5f55e1f` y `758fc2d` +2 cada uno, de 30 a 38. En memoria pico, `7770bef` +144 KB y `e61af05` +20 KB de 188 KB.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:**
  - A.4: `consultas_db:sum_30` y `consultas_lectura:sum_30` (2 de 8 = 25 % → 30), `memoria_peak_mb:sum_90` (164 de 188 KB = 87 % → 90) y `memoria_final_mb:sum_70` (36 de 55 KB = 66 % → 70). Reescribe la Nota heredada (50, 50, 70, 60).
  - A.4: el `Costo explicado:` (+2 en `d7a12ff`) sigue siendo cierto; agregar +2 en `5f55e1f`.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC9-003 · Día con todos sus bloques reservados

- **Salud:** 78/100 (`duracion_ejecucion` 97, `consultas_db` 48, `consultas_lectura` 47, `memoria_peak_mb` 0, `memoria_final_mb` 83). Con ajuste: 90/100.
- **Resultado:** PASSED en 44 commits, desde `78208b6`. FAILED de `dc057b4` a `b7b9a84` con `Solicitud(fecha)` (C-3).
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** Las mismas dos lecturas por commit que AC9-002 (de 30 a 38), con reservas aceptadas en el Setup. Se distingue en la memoria final: +28 KB sin ningún salto ajeno mayor que la tolerancia, así que no lleva ajuste ahí.
- **Observaciones de la prueba:** Tiene dos aserciones, pero son las dos del criterio (lleno no seleccionable; con solo pendientes de otro, seleccionable) y pueden fallar.
- **Qué hacer:**
  - A.4: `consultas_db:sum_30` y `consultas_lectura:sum_30` (2 de 8 = 25 % → 30) y `memoria_peak_mb:sum_90` (174 de 184 KB = 95 %, tope 90). Reescribe la Nota heredada (50, 50, 80).
  - A.4: el `Costo explicado:` (+2 en `d7a12ff`) sigue siendo cierto; agregar +2 en `5f55e1f`.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC9-004 · Día bloqueado por la Oficina

- **Salud:** 73/100 (`duracion_ejecucion` 90, `consultas_db` 42, `consultas_lectura` 41, `memoria_peak_mb` 0, `memoria_final_mb` 52). Con ajuste: 87/100.
- **Resultado:** PASSED en los 47 commits medidos, desde `dc057b4`.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** Dos calendarios y un panel del día bloqueado. Las lecturas subieron 11 desde `561bba1` (de 37 a 48): `7770bef` +3, `d7a12ff` +3, `758fc2d` +3 y `5f55e1f` +2. La memoria pico, +313 KB, es de `7770bef` en +249 KB y de `e61af05` en +22 KB.
- **Observaciones de la prueba:** Importa `Bloqueo` y `Motivo` (C-3).
- **Qué hacer:**
  - A.4: `consultas_db:sum_30` y `consultas_lectura:sum_30` (3 de 11 = 27 % → 30), `memoria_peak_mb:sum_90` (271 de 313 KB = 86 % → 90) y `memoria_final_mb:sum_50` (40 de 83 KB = 48 % → 50). Reescribe la Nota heredada (50, 50, 80, 40).
  - A.4: el `Costo explicado:` (+3 en `d7a12ff`) sigue siendo cierto; agregar +2 en `5f55e1f`.
  - A.2: importar `Bloqueo` y `Motivo` dentro del test (C-3).
- **¿Se descarta con certeza?:** Sí.

#### Caso AC9-005 · Días fuera del período permitido

- **Salud:** 75/100 (`duracion_ejecucion` 86, `consultas_db` 48, `consultas_lectura` 47, `memoria_peak_mb` 0, `memoria_final_mb` 67). Con ajuste: 90/100.
- **Resultado:** PASSED en los 47 commits medidos, desde `dc057b4`.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** Cuatro calendarios y un cambio del corte semanal. Las lecturas suben 4 por commit en `7770bef`, `d7a12ff`, `5f55e1f` y `758fc2d`, una por calendario (de 60 a 76). En memoria pico, los ajenos son `7770bef` +323 KB, `e61af05` +39 KB y `0190b2b` +14 KB de 396 KB.
- **Observaciones de la prueba:** Escribe `Parametros` en Ejecución para mover el corte, como dice su Nota: una escritura constante que no baja la salud. Depende de la hora solo el domingo entre las 23:59 y las 24:00.
- **Qué hacer:**
  - A.4: `consultas_db:sum_30` y `consultas_lectura:sum_30` (4 de 16 = 25 % → 30), `memoria_peak_mb:sum_90` (376 de 396 KB = 95 %, tope 90) y `memoria_final_mb:sum_80` (61 de 73 KB = 84 % → 80). Reescribe la Nota heredada (60, 60, 80, 60).
  - A.4: el `Costo explicado:` (+4 en `d7a12ff`) sigue siendo cierto; agregar +4 en `5f55e1f`.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC9-006 · Día ya pedido por el mismo usuario

- **Salud:** 100/100 (por construcción, C-4).
- **Resultado:** PASSED en 3 commits, desde `5f55e1f`. FAILED de `dc057b4` a `b7b9a84` con `Solicitud(fecha)` (C-3) y de `78208b6` a `0ee34aa` con «El día sigue seleccionable aunque el usuario ya pidió todos sus bloques.»
- **Veredicto:** Sano.
- **Por qué:** La Observación QA heredada ya no corresponde: `obtener_dias_con_disponibilidad` (`services.py`, línea 93) recibe ahora al usuario y descuenta sus bloques pendientes. E2: falla en `0ee34aa` y pasa en `de79529`. Es la consulta de más que se ve en el calendario desde `5f55e1f` (C-2).
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:**
  - A.1: quitar la Etiqueta QA (Media) y la Observación QA heredadas.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC9-007 · Cambios de jornada reflejados

- **Salud:** 77/100 (`duracion_ejecucion` 93, `consultas_db` 46, `consultas_lectura` 45, `memoria_peak_mb` 0, `memoria_final_mb` 81). Con ajuste: 92/100.
- **Resultado:** PASSED en 28 commits, desde `8d11c4c`. FAILED de `dc057b4` a `0036d3b` con `TypeError: Bloque() got unexpected keyword arguments: 'fecha'`: los bloques de una fecha llegan con `8d11c4c` (C-3).
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** Dos calendarios y un panel con un bloque agregado. Las lecturas subieron 3 en `d7a12ff` (de 37 a 40), dentro del objetivo, y desde `eed76db` 11 más: `7770bef` +6, `758fc2d` +3 y `5f55e1f` +2. La memoria pico, +223 KB, es de `7770bef` en +211 KB.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:**
  - A.4: `consultas_db:sum_50` y `consultas_lectura:sum_50` (6 de 11 = 55 % → 50), `memoria_peak_mb:sum_90` (211 de 223 KB = 95 %, tope 90) y `memoria_final_mb:sum_70` (27 de 37 KB = 73 % → 70). Reescribe la Nota heredada (60, 60, 80, 50); `da01bef` ya no está en la subida.
  - A.4: el `Costo explicado:` (+3 en `d7a12ff`) sigue siendo cierto; agregar +2 en `5f55e1f`.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC9-008 · Rechazo en servidor de fechas no seleccionables

- **Salud:** 62/100 (`duracion_ejecucion` 71, `consultas_db` 14, `consultas_lectura` 13, `tiempo_db_total_s` 71, `memoria_peak_mb` 0, `memoria_final_mb` 54). Con ajuste: 78/100.
- **Resultado:** PASSED en los 47 commits medidos, desde `dc057b4`.
- **Veredicto:** Resultado real, costo necesario.
- **Por qué:** Cinco paneles y cinco envíos del paso 1 con fechas prohibidas, más un GET del paso 2: es el test con más lecturas después de AC3-008 (158). Subieron 48 desde `561bba1`: `d7a12ff` +15 y `5f55e1f` +5 son propios, `758fc2d` +17 es R-2 y `7770bef` +11 es ajeno. En memoria pico, `7770bef` trae 674 de 753 KB.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:**
  - A.4: `consultas_db:sum_20` y `consultas_lectura:sum_20` (11 de 48 = 23 % → 20), `memoria_peak_mb:sum_90` (699 de 753 KB = 93 %, tope 90) y `memoria_final_mb:sum_60` (55 de 95 KB = 58 % → 60). Reescribe la Nota heredada (40, 40, 90, 50). El tiempo (`7770bef` +26 ms) queda sin ajuste (supuesto 3).
  - A.4: el `Costo explicado:` (+15 en `d7a12ff`) sigue siendo cierto; agregar +5 en `5f55e1f`.
- **¿Se descarta con certeza?:** Sí para consultas y memoria.

### AC10: Términos y condiciones de uso

#### Caso AC10-001 · Visualización de los términos

- **Salud:** 71/100 (`consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 68, `memoria_final_mb` 38). Sin ajuste.
- **Resultado:** PASSED en los 47 commits medidos, desde `dc057b4`.
- **Veredicto:** Defecto real.
- **Por qué:** Es R-2. La Ejecución es un GET del paso 3: 17 consultas, 4 de ellas la misma lectura de `Parametros` y las 4 duplicadas del CSV. Las lecturas pasaron de 8 a 17 desde `561bba1`: `d7a12ff` +4 (revisión del horario, C-2), `758fc2d` +4 (R-2) y `7770bef` +1. E1 da en `758fc2d` 4 lecturas de `Parametros` donde `5f55e1f` hacía 1.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:**
  - A.1 (R-2): Etiqueta QA Baja y Observación QA nueva con los cuatro guiones de R-2.
  - A.4: quitar `consultas_db:sum_30` y `consultas_lectura:sum_30` de la Nota heredada: la parte ajena es 1 de 9 (11 % → 10, bajo 20). La Nota queda como costo explicado: +1 de `7770bef`.
  - A.4: el `Costo explicado:` (+4 en `d7a12ff`) sigue siendo cierto.
- **¿Se descarta con certeza?:** Sí: E1 lo reproduce fuera de pytest y el código de `main` lo explica.

#### Caso AC10-002 · Envío sin aceptar los términos

- **Salud:** 70/100 (`consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 67, `memoria_final_mb` 36). Sin ajuste.
- **Resultado:** PASSED en los 47 commits medidos, desde `dc057b4`.
- **Veredicto:** Resultado real, costo necesario.
- **Por qué:** El envío rechazado sale antes de guardar, así que cuesta lo mismo que el GET del paso 3 (17 lecturas, de 8): `d7a12ff` +4, `758fc2d` +4 y `7770bef` +1. La memoria final (+28 KB) no tiene parte ajena; 15 KB llegan con `758fc2d`.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:**
  - A.4: quitar `consultas_db:sum_30` y `consultas_lectura:sum_30` de la Nota heredada (1 de 9 → 10); queda como costo explicado.
  - A.4: el `Costo explicado:` (+4 en `d7a12ff`) sigue siendo cierto; la parte de `758fc2d` es R-2 (Observación en AC10-001).
- **¿Se descarta con certeza?:** Sí.

#### Caso AC10-003 · Envío con los términos aceptados

- **Salud:** 65/100 (`duracion_ejecucion` 62, `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 68, `memoria_final_mb` 21). Con ajuste: 70/100.
- **Resultado:** PASSED en 44 commits, desde `78208b6`. FAILED de `dc057b4` a `b7b9a84` con `assert 200 == 302` (C-3).
- **Veredicto:** Resultado real, costo necesario.
- **Por qué:** El mismo envío que AC5-001 con otra verificación: las mismas lecturas (de 21 a 40) con el mismo reparto, y la memoria final sube 28 KB desde `d7a12ff`, 12 KB de `758fc2d`. Lo que lo diferencia de AC5-001 es que no se le asigna R-1, que se reporta una sola vez.
- **Observaciones de la prueba:** Dos aserciones, que cubren lo que pide el caso (se registra una sola solicitud y se redirige a su confirmación); `Solicitud.objects.get` falla si hay cero o dos.
- **Qué hacer:**
  - A.4: `consultas_db:sum_20` y `consultas_lectura:sum_20` (4 de 19 = 21 % → 20) y `memoria_peak_mb:sum_30` (11 de 39 KB = 28 % → 30). Reescribe la Nota heredada (30, 30, 50).
  - A.4: el `Costo explicado:` (+8 en `d7a12ff`, +1 en `63c714a`) sigue siendo cierto.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC10-004 · Aceptación estricta

- **Salud:** 100/100 (por construcción, C-4).
- **Resultado:** PASSED en 3 commits, desde `5f55e1f`. FAILED de `dc057b4` a `0ee34aa` («acepta_terminos='0' se tomó como aceptación» desde `78208b6`).
- **Veredicto:** Sano.
- **Por qué:** La Observación QA heredada ya no corresponde: `_manejar_paso_confirmacion` (`views.py`, línea 544) acepta solo `"1"`, `"on"` o `"true"`. E2: falla en `0ee34aa` y pasa en `de79529`. Sus tres envíos sí leen `Parametros` más veces desde `758fc2d` (39 consultas y 3 duplicadas en `5f55e1f`, 51 y 12 en `758fc2d` y `de79529`), pero con tres valores el objetivo es la mediana, 51, y no se nota (C-4).
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:**
  - A.1: quitar la Etiqueta QA (Media) y la Observación QA heredadas.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC10-005 · Términos actualizados por administración

- **Salud:** 70/100 (`duracion_ejecucion` 98, `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 64, `memoria_final_mb` 36). Sin ajuste.
- **Resultado:** PASSED en los 47 commits medidos, desde `dc057b4`.
- **Veredicto:** Resultado real, costo necesario.
- **Por qué:** También es un GET del paso 3, con los términos cambiados en el Setup; sube como AC10-001 (de 8 a 17 lecturas), pero no se le asigna R-2, que se reporta una vez. Su memoria final (+30 KB) tiene 11 KB de `758fc2d` y ningún salto ajeno.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:**
  - A.4: quitar `consultas_db:sum_30` y `consultas_lectura:sum_30` de la Nota heredada (1 de 9 → 10); queda como costo explicado.
  - A.4: el `Costo explicado:` (+4 en `d7a12ff`) sigue siendo cierto; la parte de `758fc2d` es R-2.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC10-007 · Evidencia de la aceptación

- **Salud:** 0/100 en el informe; S/IMPL tras el consumo.
- **Resultado:** SKIPPED en los 47 commits medidos, sin ningún FAILED.
- **Veredicto:** No implementado.
- **Por qué:** La solicitud no guarda cuándo se aceptaron los términos ni qué versión (ADR-G-08, Aceptado). AC10-004 ya prueba que un valor manipulado no cuenta como aceptación.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:**
  - `sin_implementacion`: agregar la etiqueta en el campo 8.
- **¿Se descarta con certeza?:** Sí.

---

## 7. Salud global recalculada

| Escenario | Tests | Salud global |
| --- | --- | --- |
| Informe de la herramienta (sin correcciones) | 66 | 67/100 |
| Reproducción M1 | 66 | 67/100 (67,29; igual en los 66 tests) |
| Previsión tras el consumo: `sin_implementacion` en AC8-001 a AC8-008 y AC10-007 | 57 | 78/100 (77,91) |
| Previsión tras el consumo: lo anterior más los ajustes de la sección 6 (C-1 y C-5) | 57 | 85/100 (85,33) |
| Sin artefactos demostrables: no queda ningún C-n que se pueda quitar además de los anteriores (C-2 es costo propio; C-3 no baja la salud; C-4 la sube) | 57 | 85/100 (85,33) |

Como referencia, no como escenario: sin los siete tests de C-4, que están en 100 por construcción, la previsión sería 83/100 (83,28, 50 tests); y sin AC7-002 (D-1), 87/100 (86,86, 56 tests).

| Test | Salud | Causa restante |
| --- | --- | --- |
| AC7-002 | 0 | D-1: los encabezados `Sáb` y `Dom` |
| AC6-002 | 67 | C-2 (`d7a12ff` +12 lecturas, +28 ms) y R-2 (`758fc2d` +8) |
| AC6-001 | 69 | C-2 (`d7a12ff` +12) y R-2 (+8); memoria final propia (+45 KB) |
| AC10-002 | 70 | C-2 (`d7a12ff` +4) y R-2 (+4) |
| AC10-003 | 70 | C-2 (`d7a12ff` +8, `63c714a` +1), R-2 (+6) y tiempo |
| AC10-005 | 70 | C-2 (`d7a12ff` +4) y R-2 (+4) |
| AC10-001 | 71 | R-2 (+4) y C-2 (`d7a12ff` +4) |
| AC3-002 | 71 | C-2 (`d7a12ff` +10, `63c714a` +1), R-2 (+6), memoria final y tiempo |
| AC5-001 | 71 | R-1, R-2 (+6) y C-2 (`d7a12ff` +8) |
| AC3-003 | 72 | C-2 (`d7a12ff` +18), R-2 (+9) y tiempo (+40 ms) |
| AC3-005 | 72 | C-2 (`d7a12ff` +16) y R-2 (+8) |
| AC3-007 | 72 | C-2 (`d7a12ff` +24) y R-2 (+12) |
| AC6-008 | 73 | C-2 (`d7a12ff` +12), R-2 (+10) y tiempo |
| AC4-002 | 74 | C-2 (`d7a12ff` +20), R-2 (+15) y tiempo |
| AC6-004 | 74 | C-2 (`d7a12ff` +12) y R-2 (+6) |
| AC6-005 | 74 | C-2 (`d7a12ff` +12) y R-2 (+6) |
| AC5-004 | 76 | C-2 (`d7a12ff` +10), R-2 (+6) y tiempo |
| AC5-005 | 76 | C-2 (`d7a12ff` +10, `5f55e1f` +2), R-2 (+8) |
| AC6-006 | 76 | C-2 (`d7a12ff` +20), R-2 (+12) y tiempo |
| AC5-002 | 77 | C-2 (`d7a12ff` +8) y R-2 (+6) |
| AC9-008 | 78 | C-2 (`d7a12ff` +15, `5f55e1f` +5), R-2 (+17) y tiempo (`7770bef` +26 ms sin ajuste) |
| AC1-001 | 82 | C-2 (`d7a12ff` +5) y R-2 (+4) |
| AC3-008 | 86 | R-2 (+21), C-2 (+14) y tiempo (`7770bef` +49 ms sin ajuste) |
| AC9-004 | 87 | C-2, R-2 y la parte ajena que el tope 90 deja |
| AC4-006 | 88 | C-2 (`d7a12ff` +5), R-2 (+4) y el tope 90 |
| AC3-004, AC9-002, AC9-003, AC9-005 | 90 | C-2 y R-2 (+2 a +4 cada uno) y el tope 90 |
| AC3-012, AC7-001, AC7-006 | 91 | C-2 y R-2 (+1 a +4) |
| AC5-006 | 91 | R-2 (+7) y C-2 (`5f55e1f` +2) |
| AC3-011, AC9-007 | 92 | R-2 (+8 y +3), C-2 (`5f55e1f` +2) y tiempo |
| AC1-004, AC7-005 | 93 | R-2 (+1) y el tope 90 |
| AC9-001 | 94 | R-2 (+2) y C-2 (`5f55e1f` +1) |
| AC4-005, AC4-008 | 95 | C-2 y R-2 (+1 y +3) |
| AC5-007 | 97 | Memoria final de `758fc2d` (+9 KB, supuesto 2) |
| AC1-002, AC1-003, AC3-009, AC4-001, AC4-004, AC5-003, AC6-007 | 99 | El tope 90 de los ajustes |

**Lo que esto dice de la herramienta.**

- B: el mínimo especial no caduca cuando la bajada que lo fijó se revierte. H-2 exige que la bajada persista dos commits, pero en AC4-001 la de `78208b6` persistió 14 commits y la revirtió `2865189`, otro commit ajeno: el objetivo queda en 16 consultas para siempre y el test en 90 sin cambios de US-02 (C-5; también AC1-004 y AC4-006). Propuesta: si la serie vuelve a un valor igual o mayor que el anterior a la bajada y se mantiene dos commits, el mínimo especial deja de valer.
- B: el informe no distingue un 100 con tres commits PASSED de un 100 con cuarenta. Siete tests de US-02 están en 100 por construcción (C-4) y AC10-004 esconde así las 12 consultas de más de `758fc2d`. Propuesta: marcar en el informe los tests con menos de cinco commits PASSED, sin cambiar su salud.
- Nada para P-1 ni P-2: M4 da un ruido de memoria de 5,4 KB como máximo, bajo el piso de 8 KB, y US-02 no tiene un escalón global nuevo (el de `9d2b77c` no aparece en esta serie).

---

## 8. Recomendaciones ordenadas

| N.º | Qué | Dónde | Resuelve | Destino | Prioridad |
| --- | --- | --- | --- | --- | --- |
| 1 | Quitar la Etiqueta QA y la Observación QA de los siete casos cuyo defecto corrigió `5f55e1f` | `.md`: AC3-001, AC3-006, AC3-010 (Alta), AC7-004, AC9-006, AC10-004 (Media), AC6-003 (Baja) | Observaciones heredadas que ya no corresponden | A.1 | Alta |
| 2 | Agregar `sin_implementacion` a los nueve casos no implementados | `.md`, campo 8: AC8-001 a AC8-008 y AC10-007 | 9 tests en 0 que bajan la global de 78 a 67 | `sin_implementacion` | Alta |
| 3 | Reescribir las 39 Notas `Ajuste de salud:` con el N nuevo, quitar las de AC10-001, AC10-002 y AC10-005, y agregar las de AC1-002, AC1-003, AC4-001, AC4-004 y AC5-007, con sus etiquetas | `.md`, campos 8 y Notas (sección 6) | C-1 y C-5; global prevista 85 | A.4 | Alta |
| 4 | Leer `Parametros` una vez por petición en el asistente | `src/solicitudes/wizard.py` (`obtener_limites_reserva`), `services.py` (`motivo_horario_invalido`, `marcas`), `views.py`, `calendar.py`, `forms.py` | R-2 (AC10-001) | A.1 | Baja |
| 5 | Una sola revisión del horario en el envío del paso 3; actualizar las cifras de la Observación | `src/solicitudes/views.py` (`solicitar`), `services.py` (`guardar_solicitud_completa`), `models.py` (`SolicitudBloque.save`) | R-1 (AC5-001) | A.1 | Baja |
| 6 | Dibujar solo lunes a viernes en el calendario; actualizar «desde» en la Observación | `src/solicitudes/calendar.py` (`AgendaCalendar`) | D-1 (AC7-002) | A.1 | Baja |
| 7 | Decidir si lunes a viernes es un requisito visual del cliente | ADR-02-06 (Propuesto) | Prioridad de D-1 | A.5 | Media |
| 8 | Agregar `5f55e1f` a los `Costo explicado:` de los 23 casos donde sube (19 en consultas, 4 solo en memoria), y quitar los de AC3-009, AC5-003 y AC6-007 | `.md`, Notas | C-2 | A.4 | Media |
| 9 | Quitar las Notas de contexto que dicen que el paso 2 no dibuja los requerimientos | `.md`, Notas de AC3-002 y AC8-008 | Notas desactualizadas | A.4 | Media |
| 10 | Importar `Bloqueo` y `Motivo` dentro de los cuatro tests que los usan | `.py`: AC3-008, AC3-011, AC7-005, AC9-004 | C-3: el PR de US-02 (`f6ba198`) sin medir | A.2 | Media |
| 11 | Que el mínimo especial caduque si se revierte la bajada que lo fijó | `../qa-metricas/docs/pendientes-calculo-de-salud.md` | C-5 | B | Baja |
| 12 | Marcar en el informe los tests con menos de cinco commits PASSED | `../qa-metricas/docs/pendientes-calculo-de-salud.md` | C-4 | B | Baja |

---

## 9. Referencias

- Ciclo QA: `docs/tests/qa-1-escribir-casos-de-prueba.md` (casos), `docs/tests/qa-2-medir-y-generar-el-informe.md` (2.2, salud sin correcciones; 5.5, patrones prohibidos), `docs/tests/qa-3-escribir-el-informe-de-conclusiones.md` (secciones 6 a 13), `docs/tests/qa-4-consumir-los-informes-de-conclusiones.md` (consumo), `docs/tests/qa-5-trabajo-entre-ciclos.md` (5.1, prioridades; 5.3, formato de la Observación QA; prefijos de las Notas).
- ADR: `docs/adr/adr-us-02-solicitud-de-reserva.md` (ADR-02-02 Aceptado, rango; ADR-02-05 Aceptado, día ya pedido; ADR-02-06 Propuesto, lunes a viernes); `docs/adr/adr-general.md` (ADR-G-08 Aceptado, evidencia de los términos; ADR-G-12 Aceptado, concurrencia; ADR-G-13 Aceptado, accesibilidad fuera de pytest).
- Commits de `main` citados:
  - `e940d8f` (inicio del repositorio), `f357707`, `53e9928`, `02652a7`;
  - `f6ba198` (#19, US-02 solicitud de reserva), `c439918` (#21, documentos de US-02), `fb76168` (#22, documentos de US-07);
  - `dc057b4` (#23, US-17 restringir bloques), `b7b9a84`, `78208b6` (#27, US-09 historial de solicitudes), `124ae67` (#28, US-07 validación), `9e699cd`, `09db5d1` (#34, agenda y flotantes), `94b675a` (#41, US-04 panel de administrador), `2865189` (#42, US-10 historial de sanciones), `0036d3b`, `8d11c4c` (#43, jornada por semana), `da01bef` (#44, US-03 recordatorio), `29a9106` (#45, US-05 áreas), `b706282` (#48, US-11 historial del validador), `e61af05` (#49, identidad visual);
  - `561bba1` (#53, US-12 historial de sanciones del administrador), `d7a12ff` (#54, US-02 publicar solicitantes), `72ac1e6`, `0190b2b` (#55, auditoría de interfaz), `725d165`, `9d2b77c`, `50acfac`, `63c714a` (#60, auditoría de US-10), `69c938b`, `eed76db` (#64, servidor compartido), `7770bef` (#65, bloques por área), `d9c19fc` (#66, casos de prueba), `0ee34aa` (#67, defectos QA del ingreso), `5f55e1f` (#68, defectos QA de la solicitud), `758fc2d` (#69, US-04 marcas de tope), `de79529` (#70, diagramas al día).
- Herramienta: `../qa-metricas/src/domain.js`, `../qa-metricas/config.json` (`PISO`, `TOLERANCIA_MIN`, `ESCALA_RELATIVA`, `MIN_ESPECIAL_PERSISTENCIA`, `ETIQUETAS`) y `../qa-metricas/docs/pendientes-calculo-de-salud.md` (H-1 a H-9, P-1, P-2).
