# Conclusiones del cruce: informe US-02 (d9c19fc) frente a casos y pruebas

| Dato | Valor |
| --- | --- |
| Fecha del análisis | 2026-12-19 |
| Rama | `fix/casos-prueba` (sobre `main` en `d9c19fc`) |
| Informe analizado | `docs/tests/informe_us-02_d9c19fc.md` (66 tests, 62 commits, 9 criterios, salud global 49/100, 0 omitidos) |
| Datos crudos | `docs/tests/1-us-02.csv` (16 914 líneas, 20 columnas) |
| Casos documentados | `docs/tests/us-02-solicitud-de-reserva.md` (copia de trabajo, con un cambio sin commit en AC5-007 que no es de este análisis) |
| Implementación de las pruebas | `src/solicitudes/tests/test_solicitud_reserva.py` y las ayudas de `src/utiles_pruebas.py` |
| Código revisado (solo lectura) | `src/solicitudes/views.py` (`solicitar`, `_manejar_paso_confirmacion`), `src/solicitudes/services.py` (`revisar_acompanantes`, `obtener_dias_con_disponibilidad`, `guardar_solicitud_completa`, `motivo_horario_invalido`), `src/solicitudes/calendar.py`, `src/solicitudes/forms.py`, `src/solicitudes/models.py` (`SolicitudBloque.clean` y `save`), `src/solicitudes/templates/solicitudes/solicitar.html`, `src/agenda/models.py`, `src/conftest.py` |
| Motor de salud revisado | repositorio `qa-metricas`, `src/domain.js` (`scoreMetric`, `toleranciaRuido`) |

Este documento es la única salida del análisis. No modifica el `.md` de la historia, el `.py`, el CSV, el informe de la herramienta ni las ADR. Por eso no usa el formato de los documentos de pruebas: lo que aquí se propone cambiar en esos archivos queda como recomendación.

## Contenido

1. Cómo leer este informe
2. Resumen
3. Método y pruebas realizadas (con los supuestos del análisis)
4. Causas transversales (C-1 a C-14) y verificación de las hipótesis heredadas de US-01
5. Defectos reales (D-1 a D-6), observación real menor (R-1) y hallazgo histórico (H-1)
6. Análisis test por test
7. Salud global recalculada
8. Recomendaciones ordenadas
9. Referencias

---

## 1. Cómo leer este informe

Cada test se juzga en dos niveles, porque pueden ser falsos por separado:

- **Resultado** (PASSED, FAILED o SKIPPED): ¿el test pasa o falla por la razón que dice probar? Un **falso positivo del resultado** es un test que pasa aunque el criterio no se cumple, o que falla por algo que no es un defecto.
- **Salud** (las métricas del informe): ¿la baja de salud refleja un cambio real del código de US-02? Un **falso positivo de salud** es una métrica baja que no se debe a US-02: un artefacto de la herramienta, código de otra historia medido dentro del test, ruido de medición.

Veredictos usados:

| Veredicto | Significado |
| --- | --- |
| **Sano** | Resultado real y salud real (100 o casi). |
| **Resultado real, salud FP** | El test prueba lo que dice, pero la salud baja por causas ajenas a US-02 o por costos necesarios de la propia historia (V). |
| **Defecto real** | El test falla y el defecto se confirmó por una segunda vía (protocolo 7.4). |
| **No implementado** | Test en `skip` en todos los commits: la funcionalidad no existe. Su 0 no es un defecto. |
| **Posible FP del resultado** | El test pasa, pero su oráculo es débil o no ejerce el escenario como lo haría el usuario. |

Las causas que se repiten en muchos tests se explican una vez en la sección 4 (C-n) y cada test las cita. Los códigos R, X, V y FP son los del protocolo QA, sección 7.1. Los números de commit entre paréntesis son los del orden del informe (0 = `e940d8f`, 61 = `d9c19fc`) solo cuando hace falta; en general se citan los hashes.

---

## 2. Resumen

1. **De los 66 tests, 8 fallan por defectos reales, 9 no están implementados y 49 pasan.** Los 8 fallos corresponden a 6 defectos, todos confirmados fuera de pytest (E1 a E6):
   - D-1 (Alta): el paso 2 no ofrece el campo de requerimientos y el resumen no lo muestra (AC3-001, AC3-006, AC3-010). Es el ejemplo de prioridad Alta del protocolo 9.1.
   - D-2 (Media): `month=13` o `month=0` en el calendario producen un 500, también en el calendario público sin sesión (AC7-004).
   - D-3 (Media): un día cuyos bloques ya pidió el mismo usuario sigue seleccionable (AC9-006; ADR-02-05 lo anticipa).
   - D-4 (Media): `acepta_terminos=0` y `acepta_terminos=false` registran la solicitud (AC10-004).
   - D-5 (Baja): el calendario muestra las columnas Sáb y Dom, aunque nunca son seleccionables (AC7-002).
   - D-6 (Baja): el mensaje de AC6 cuenta mal: con 3 personas y 1 acompañante dice "faltan 2"; con acompañantes de más dice "faltan" en vez de "sobran" (AC6-003).
2. **Ninguna baja de salud de los 49 tests que pasan se debe a un defecto de US-02.** Las bajas se explican por:
   - commits de otras historias que agregan consultas a las páginas del asistente, medidos y atribuidos uno por uno (E8): `78208b6` (US-09), `2865189` (US-10), `8d11c4c` (jornada), `da01bef` (US-03), `29a9106` (US-05) y `7770bef` (bloques por área) (C-4);
   - costos necesarios de la propia historia (V): `d7a12ff`, que volvió a validar el horario en cada paso (AC3-011), y `63c714a`, que bloquea la fila de la cuenta al enviar y de paso corrigió la carrera de AC5-007 (H-1);
   - la memoria, con saltos globales reales de otras historias (`da01bef`, `e61af05`, `9d2b77c`, `7770bef`) y una tolerancia del orden del ruido (C-1);
   - el tiempo de base de datos, cuyo ruido sobre código idéntico (hasta 18 ms) supera su piso de 5 ms (C-13).
3. **El 49/100 global no es comparable con el protocolo.** La herramienta cuenta con 0 los 9 no implementados (C-8). Con la regla del protocolo (excluir esos 9 y dejar los 8 defectos en 0) la salud global es **56,3**. Si además se quitan la memoria y los escalones de consultas de los commits X medidos en E8, sube a **72,1**; los 49 tests que pasan quedan en 83,9.
4. **Hay una observación real menor (R-1, Baja):** el envío del paso 3 revisa el mismo horario 4 veces (1 en la vista, 1 en el servicio y 2 en `SolicitudBloque.clean`). Es el ejemplo de prioridad Baja del protocolo 9.1 y se midió en E7: 41 consultas, 13 repetidas, con 1 solo bloque.
5. **Un test que pasa tiene riesgo de falso positivo del resultado:** AC3-002 confirma que los requerimientos "ingresados" quedan guardados, pero los envía con un `POST` armado a mano, porque el formulario no tiene ese campo (D-1).
6. **La hipótesis del `SAVEPOINT` de US-08 (C-3 de US-01) no se cumple en US-02:** no hay salto en `2aa7fc9`, porque ninguna Ejecución guarda al usuario. La de la tolerancia de memoria se cumple solo en parte: en US-02 las bajas grandes vienen de saltos reales de otras historias, no del ruido (E9).
7. **Anacronismo evitable:** la ayuda `bloque` de `src/utiles_pruebas.py` filtra por `fecha__isnull`, un campo que llegó en `8d11c4c`. Por eso 46 tests fallan con `FieldError` en los 19 commits anteriores, aunque el asistente ya existía. En 35 de ellos, que pasan desde `8d11c4c`, la ventana de referencia se acorta de 43 a 24 commits (C-7).
8. **Riesgo operativo (C-10):** al correr pytest en la copia de trabajo, el CSV de 16 914 líneas y 20 columnas quedó reemplazado por uno de 199 líneas y 19 columnas. En este análisis eso pasó solo en la copia del scratchpad; el CSV del repositorio se verificó intacto.

---

## 3. Método y pruebas realizadas

| N.º | Prueba | Resultado |
| --- | --- | --- |
| M1 | Reimplementación del motor de salud de `qa-metricas` (`scoreMetric`, `toleranciaRuido`, promedio de 10 métricas, `sin_db`, duplicadas absolutas) sobre el CSV, con el redondeo de JavaScript (`Math.round`, medio hacia arriba) | 66 de 66 tests dan la misma salud que el informe. La global da 48,58 y el informe 49. Con el `round` de Python (redondeo bancario) 4 tests salían 1 punto abajo (AC3-011, AC4-005, AC6-007, AC9-002): esa es también la causa de la diferencia de AC4-009 en el análisis de US-01. |
| M2 | Serie por commit de cada métrica y commits donde cambia (scripts 13.2 y 13.3 del protocolo) | Todos los saltos de consultas son de lectura; ninguno de escritura. Hay saltos en 8 commits: `78208b6`, `2865189`, `8d11c4c`, `da01bef`, `29a9106`, `d7a12ff`, `63c714a` y `7770bef`. Ninguno en `2aa7fc9`. |
| M3 | Tramos de resultado por commit, con el mensaje de error de cada tramo | Anacronismo por la ayuda `bloque` (C-7). Fallos persistentes de la misma aserción en los 8 tests con defecto. Tramo intermitente de AC5-007 que termina en `63c714a` (H-1). |
| M4 | Ruido sobre código idéntico: (a) memoria en 362 pares de fila real y fila copiada del mismo commit (16 commits); (b) tiempo entre `7770bef` y `d9c19fc`, que no cambia nada en `src/` | (a) Memoria pico: mediana 1,02 KB, p90 3,07 KB, máximo 10,24 KB, 116 pares iguales; memoria final: mediana 1,02 KB, p90 3,07 KB, máximo 11,26 KB. La memoria se midió en 1 de las 5 repeticiones en los 2451 grupos (test, commit) con PASSED o FAILED. La tolerancia de la herramienta en las 98 métricas de memoria: mínimo 0, mediana 3,49 KB, máximo 8,59 KB, 3 en 0. (b) `tiempo_db_total_s`: mediana 2 ms, p90 6 ms, máximo 18 ms (49 tests); `duracion_ejecucion`: mediana 0,5 ms, máximo 2,3 ms. |
| M5 | Lectura de las 66 funciones de prueba, de los 66 casos del `.md`, de las ayudas y del código de `main` que ejercen | Observaciones de oráculo, alcance y fase en cada test (sección 6). |
| E1 | Script Django independiente de pytest (SQLite en memoria, sin `conftest.py`): paso 2 del asistente y envío con requerimientos | El HTML del paso 2 solo tiene los controles `motivo`, `personas`, `paso`, `next` y `csrfmiddlewaretoken`; no aparece "observaciones" ni "requerimiento". Un `POST` con 501 caracteres responde `200` sin ningún error visible. Un `POST` armado a mano con `observaciones="Micrófono de solapa"` avanza (`302`), el resumen del paso 3 no lo muestra (su ficha: Fecha, Horario, Solicitante, Área académica, Motivo, Personas en sala) y la solicitud lo guarda. |
| E2 | Mismo script: paso 3 con `acepta_terminos` igual a `""`, `"0"`, `"false"` | `""` responde `200` con "Tienes que aceptar los términos y condiciones para enviar la solicitud.". `"0"` y `"false"` responden `302` a `/solicitar/enviada/1/` y `/solicitar/enviada/2/`: se registran 2 solicitudes. |
| E3 | `GET /solicitar/` con `month=13`, `month=0`, `month=abc` y `year=abc`; y `GET /solicitar/calendario/` (público, sin sesión) con `month=13`, `month=0` y `year=99999` | En el asistente, `month=13` y `month=0` responden `500`; `abc` en mes o año responde `200`. La excepción es `IllegalMonthError: bad month number 13; must be 1-12` en `solicitudes/calendar.py:104` (`calendar.monthrange(year, month)`). En el calendario público los tres responden `500`. |
| E4 | Calendario del asistente y modelo `Bloque` | Encabezados `['Lun', 'Mar', 'Mié', 'Jue', 'Vie', 'Sáb', 'Dom']`. 10 celdas de sábado o domingo, ninguna seleccionable. `Bloque(dia=5).full_clean()` rechaza con `{'dia': ['Valor 5 no es una opción válida.']}`. |
| E5 | Usuario con los 6 bloques de `2027-01-04` pendientes | La celda del día es seleccionable (`['mon', 'available', 'dia-seleccionable']`). El panel del día muestra 6 casillas, las 6 deshabilitadas. Elegir el día y un bloque en el paso 1 responde `200` con "Uno o más de los bloques seleccionados ya no están disponibles…". Para otro usuario la celda es seleccionable, lo que es correcto (ADR-02-05, punto 1). |
| E6 | Paso 2 con combinaciones de personas y acompañantes | 3 y 1: "Declaraste 3 personas en sala, así que faltan los datos de 2 acompañante(s); tienes 1 completo(s).". 1 y 1: "… faltan los datos de 0 acompañante(s); tienes 1 completo(s).". 2 y 2: "… faltan los datos de 1 acompañante(s); tienes 2 completo(s).". 4 y 1: "faltan … 3". 2 y 0: "faltan … 1". |
| E7 | Un `POST` del paso 3 con 1 bloque, registrando consultas y contando llamadas | 41 consultas, 28 distintas, 13 repetidas: 4 veces el `SELECT` de áreas, 4 el de `Bloqueo`, 4 el de `SolicitudBloque` y 4 el `EXISTS` de solicitudes del bloque. Llamadas: `motivo_horario_invalido` 1 vez desde la vista y 1 desde `guardar_solicitud_completa`, y `SolicitudBloque.clean` 2 veces (`full_clean` y `save`). |
| E8 | El mismo conteo de consultas, para las acciones del asistente, en 14 árboles extraídos con `git archive`: cada commit con salto y su padre (`b7b9a84`/`78208b6`, `94b675a`/`2865189`, `0036d3b`/`8d11c4c`, `8d11c4c`/`da01bef`, `da01bef`/`29a9106`, `561bba1`/`d7a12ff`, `50acfac`/`63c714a`, `eed76db`/`7770bef`) | Los totales coinciden exactamente con el CSV donde el test hace una sola acción: `GET` del paso 1 = 16, 13, 15, 16, 17, 18, 19, 20 (AC7-001); `GET` del paso 3 = 7, 8, 12, 13 (AC10-001); `POST` del paso 3 = 28, 36, 37, 41 (AC10-003 y AC5-001); `GET` de bloques del día = 7, 8 (AC7-005). Las consultas agregadas o quitadas en cada salto están en C-4. |
| E9 | Pico de `tracemalloc` de 4 envíos del paso 1 y un `GET` del paso 2, en frío y en caliente, en `eed76db` y `7770bef` | En caliente: 0,597 a 0,608 MB en `eed76db`, 0,981 a 1,268 MB en `7770bef`. En frío los dos rondan 9 MB (importaciones). El salto de memoria de `7770bef` es real, no ruido ni costo de importación. |
| P1 | Suite US-02 ejecutada 3 veces sobre una copia del proyecto en el scratchpad (`DB_ENGINE=sqlite3`) | Las 3 veces: 8 fallan (AC3-001, AC3-006, AC3-010, AC6-003, AC7-002, AC7-004, AC9-006, AC10-004), 48 pasan, 10 se saltan (los 9 no implementados y AC5-007, que necesita PostgreSQL), en unos 18 a 21 s y en orden distinto cada vez (`pytest-randomly`). Los mensajes son los mismos que en `d9c19fc`. Coincide con la última columna del informe (allí AC5-007 pasa 5/5 en PostgreSQL). |

Límites del método:

- E1 a E9 y P1 usan SQLite y la herramienta usa PostgreSQL. Los conteos de E8 coinciden con el CSV en todas las acciones comparadas, así que el motor no cambia la atribución. AC5-007 no se puede reproducir en SQLite (H-1 se apoya en el CSV y en la lectura del código).
- La memoria no se reproduce con la precisión que usa la herramienta. E9 compara órdenes de magnitud (cientos de KB), no los KB de la tolerancia.
- Las pruebas dependen de la fecha del día (C-14). E1 a E9 y P1 se corrieron el 2026-12-19 y la primera fecha pedible fue la misma que en el historial (`2027-01-04`).

Supuestos del análisis (ambigüedades decididas sin consultar):

1. La etiqueta `sin_db` de AC5-007 está en la copia de trabajo y no en el commit. Se toma como vigente porque la herramienta la usó: con ella, M1 da el 92 del informe.
2. `63c714a` (PR #60, auditoría de US-10) se clasifica V en la sección 7: la fila bloqueada protege el doble envío de AC5-007, que es de US-02. Se informa también el escenario que lo trata como X.
3. `7770bef` (bloques por área) se clasifica X: según ADR-G-03, la exclusividad por área se prueba en US-05 AC6, aunque su costo caiga en funciones del asistente.
4. Los tres tests de D-1 cuentan como un solo defecto. Las prioridades de D-3, D-4 y D-5 se eligieron por el impacto descrito (protocolo 9.1, último párrafo); su justificación está en cada defecto.
5. El par `7770bef`–`d9c19fc` se usa como medida del ruido de tiempo porque `git diff --stat 7770bef d9c19fc -- src` está vacío.

---

## 4. Causas transversales

Verificación de las hipótesis heredadas del análisis de US-01, con datos de US-02:

| Hipótesis de US-01 | Dato de US-02 | Resultado |
| --- | --- | --- |
| C-1. La tolerancia de memoria es más estrecha que el ruido | M4: tolerancia mediana 3,49 KB frente a ruido con p90 de 3,07 KB y máximo de 11 KB; E9 | Parcial. La tolerancia está en el p90 del ruido; las bajas fuertes vienen de saltos reales de otras historias |
| C-2. Conteos sin tolerancia, objetivo en el mínimo histórico | Todos los objetivos de consultas son la mediana; `min_especial` aparece solo en memoria | Confirmada la tolerancia 0; el `min_especial` de conteos no aparece |
| C-3. `SAVEPOINT`/`RELEASE` de US-08 en `2aa7fc9` | M2: ningún salto en `2aa7fc9`; ninguna Ejecución guarda al usuario | Refutada para US-02 |
| C-4. Páginas de otras historias en Ejecución | 4 tests abren el panel del validador; además, las páginas del propio asistente cargan avisos de US-03 y US-10 (E8) | Confirmada y ampliada |
| C-5. Muestras copiadas | 362 filas "Muestra copiada" | Confirmada |
| C-6. Fechas de ejecución, no de commit | "Fecha del último commit 2026-12-18 19:12:14"; `d9c19fc` es del 2026-12-15 | Confirmada |
| C-7. Tramos anacrónicos | `FieldError: 'fecha'` en 19 commits para 46 tests | Confirmada, con causa evitable en la ayuda |
| C-8. Tests sin PASSED cuentan 0 | 17 tests en 0 (9 no implementados, 8 con defecto) | Confirmada |
| C-9. Etiquetas desactualizadas | Solo `sin_db` en AC5-007 | Confirmada |
| C-10. pytest reemplaza el historial | Copia del scratchpad: 16 914 → 199 líneas | Confirmada |
| C-11. Lecturas de verificación en Ejecución | Aquí son preparaciones (Setup) en Ejecución y HTTP en Verificación | Confirmada con otra forma |
| C-12. Duplicadas entre peticiones | AC3-008: 178 de 206; E7: 13 de 41 en un solo `POST` | Confirmada, con una parte real (R-1) |
| Diferencia de redondeo en M1 | 66/66 con `Math.round` | Explicada: era el redondeo bancario de Python |

### C-1. Memoria: tolerancia del orden del ruido y saltos globales reales (FP y X)

- **Qué pasa:** `toleranciaRuido` usa para la memoria min(0,1 MB, 2σ), con σ estimada de las diferencias entre commits consecutivos. En US-02 resulta de 0 a 8,59 KB (mediana 3,49 KB). El ruido sobre código idéntico tiene p90 de 3,07 KB y llega a 11 KB (M4).
- **Una sola muestra:** la memoria se mide en una sola de las 5 repeticiones (`QA_MEMORIA=1`).
- **Diferencia con US-01:** en US-02 la mayoría de las métricas de memoria en 0 no se deben al ruido, sino a saltos globales reales de decenas o cientos de KB. Además, la bajada de `9d2b77c` fija el objetivo en un mínimo (`min_especial`) que los commits siguientes ya no alcanzan.
- **Saltos globales de memoria pico** (≥ 2 KB, mediana por test):

| Commit | Qué es | Tests | Salto típico | Clasificación |
| --- | --- | --- | --- | --- |
| `09db5d1` | agenda y flotantes (PR #34) | 7 | +16,4 KB | X |
| `2865189` | US-10 historial de sanciones (PR #42) | 7 | +46,1 KB | X |
| `da01bef` | US-03 recordatorio (PR #44) | 38 | +43,0 KB | X |
| `29a9106` | US-05 áreas (PR #45) | 33 | +7,2 KB | X |
| `e61af05` | identidad visual (PR #49) | 34 | +31,7 KB | X |
| `d7a12ff` | US-02 publicar solicitantes (PR #54) | 35 | +12,3 KB | V |
| `0190b2b` | auditoría de interfaz (PR #55) | 38 | +5,1 KB | X |
| `9d2b77c` | producción (PR #57) | 42 | −49,2 KB | X; fija el `min_especial` |
| `7770bef` | bloques por área (PR #65) | 45 | +83,5 KB (hasta +1,4 MB en AC3-008) | X, real (E9) |

- **Qué hacer:**
  - En la herramienta, piso de tolerancia de memoria no menor a 8 KB (o un 2 % relativo), memoria en las 5 repeticiones con su mediana y un test de control vacío por commit, como se propuso en US-01.
  - No usar `min_especial` en memoria, o limitarlo a commits que toquen la historia.
  - Para separar el costo de US-02, filtrar la instantánea de `tracemalloc` por archivo (`src/solicitudes/`, `src/agenda/`).
- **¿Se descarta con certeza hoy?** Que los saltos grandes no son de US-02, sí: están en commits de otras historias y aparecen a la vez en decenas de tests. Para `7770bef`, E9 confirma que es un aumento real del código de bloques por área. Que no haya además un aumento pequeño de US-02 escondido en la deriva de 2 a 8 KB, no: haría falta el filtro por archivo.

### C-2. Conteos sin tolerancia y referencia en la mediana (FP)

- **Qué pasa:** los conteos de consultas no tienen `PISO`, así que su tolerancia es 0 y +1 consulta deja la métrica en 0 (protocolo 7.2). En US-02 todos los objetivos de consultas son la mediana, no el mínimo.
- **Efecto de la posición del salto:** con la mediana como objetivo, un mismo salto da 100 o 0 según en qué parte de la ventana cae.
  - En AC10-001 (24 commits), el salto de `d7a12ff` (+4) cae en el commit 11: si se quitan los escalones X, el valor final coincide con la mediana y la métrica vuelve a 100.
  - En AC10-003, el +1 de `63c714a` cae en el commit 18 de 24: el valor final queda 1 sobre la mediana y la métrica sigue en 0.
- **Qué hacer:** dar a los conteos una tolerancia mínima de 1 consulta o del 5 %, y comparar cada commit con el anterior en vez de con la mediana de toda la ventana.
- **¿Se descarta con certeza?** Sí, con la serie (M2) y la atribución de E8.

### C-3. `SAVEPOINT` y `RELEASE` de US-08 (hipótesis refutada)

- **Qué se comprobó:** en US-01, `2aa7fc9` sumaba 2 marcadores por cada `Usuario.save()` dentro de la transacción del test. En US-02 no hay ningún salto en `2aa7fc9` (M2): el inicio de sesión está en el Setup (`force_login`) y ninguna Ejecución guarda al usuario.
- **Los marcadores que sí hay son de US-02:** el `POST` del paso 3 cuenta 2 `SAVEPOINT` y 2 `RELEASE` de los `transaction.atomic()` de `guardar_solicitud_completa` (AC10-003: 41 = 34 lecturas + 3 escrituras + 4 marcadores). Son constantes desde `8d11c4c` y no crean saltos.
- **Qué hacer:** nada en US-02. La corrección propuesta para `conftest.py` en US-01 (no contar los marcadores) tampoco cambiaría la salud de esta historia.
- **¿Se descarta con certeza?** Sí.

### C-4. Código de otras historias dentro de la Ejecución (X)

- **Páginas de otras historias medidas en Ejecución:**
  - el panel del validador `/validador/` (US-07) en AC3-009, AC5-003, AC6-007 y AC6-008;
  - el historial `/solicitar/mis-solicitudes/` (US-09) en AC5-003.
- **Avisos de otras historias dentro de las páginas del asistente:** no se pueden sacar de la Ejecución, porque son las páginas que prueba US-02. E8 los mide uno por uno:

| Commit | Acción medida | Antes → después | Qué consulta cambia | Clasificación |
| --- | --- | --- | --- | --- |
| `78208b6` (US-09, PR #27) | `GET` paso 1 / `POST` paso 3 | 16 → 13 / 27 → 24 | Se quitan el `COUNT` y el `EXISTS` de áreas y una lectura de `Parametros`; la fecha pasa de `SolicitudBloque` a `Solicitud` | X |
| `2865189` (US-10, PR #42) | cada página del asistente | `GET` paso 1: 13 → 15 | +2 `SELECT` de `personas_sancion` (sanción vigente) | X |
| `8d11c4c` (jornada por semana, PR #43) | `GET` paso 1 / `POST` paso 3 | 15 → 16 / 26 → 28 | +1 consulta de bloques con fecha y de bloqueos | X |
| `da01bef` (US-03 recordatorio, PR #44) | cada página renderizada | `GET` paso 3: 7 → 8 | +1 `SELECT` de solicitudes por confirmar (aviso de `_aviso_confirmar.html` en `_base.html`) | X |
| `29a9106` (US-05 áreas, PR #45) | `GET` paso 1 | 17 → 18 | +1 `SELECT` de áreas (campo `nota`) | X |
| `d7a12ff` (US-02, PR #54) | `GET` paso 1 / páginas de pasos 2 y 3 / `POST` paso 3 | 18 → 19 / +4 / 28 → 36 | +1 por el área del asistente (`area_del_asistente`, AC4-008); +4 por cada revisión del horario (bloque, bloqueo y 2 de `SolicitudBloque`) | V (AC3-011, AC4-008) y R-1 |
| `63c714a` (auditoría US-10, PR #60) | `POST` paso 3 | 36 → 37 | +1 `SELECT … FOR UPDATE` de la cuenta | V por efecto (H-1) |
| `7770bef` (bloques por área, PR #65) | todas | +1 en cada listado de bloques; `POST` paso 3: 37 → 41 | +1 `prefetch_related("areas")` por jornada; +2 de áreas en `admite` | X (US-05 AC6, ADR-G-03) |

- **Efecto:** cada test hereda los escalones de las páginas que abre, multiplicados por la cantidad de veces que las abre. Ejemplos: AC9-005 abre 4 calendarios y salta −12 en `78208b6` y +8 en `2865189`; AC3-005 vuelve a mostrar 3 veces el paso 2 con error y salta +3 en `da01bef`.
- **Qué hacer:**
  - Llevar a Verificación los `GET` del panel del validador y del historial (AC3-009, AC5-003, AC6-007, AC6-008), y leer allí los datos que se comprueban.
  - Aceptar como X los avisos de US-03 y US-10 en las páginas del asistente, y no compararlos contra commits anteriores a ellos.
- **¿Se descarta con certeza?** Sí para los 8 commits de la tabla: E8 los reprodujo y los totales coinciden con el CSV.

### C-5. Muestras copiadas (FP)

- **Qué pasa:** en los commits sin cambios relevantes, el runner ejecuta 2 o 3 repeticiones y copia filas del commit anterior. En el CSV hay 362 filas copiadas (por ejemplo 49 en `287be7d` y en `eed76db`, 48 en `725d165` y en `50acfac`).
- **Efecto:** como la memoria se mide en una sola repetición, la mediana de esos commits promedia el valor real con el copiado y aparecen valores intermedios (0,4058 en AC3-002 en `b906a21`). No inventan saltos, pero bajan la σ y estrechan la tolerancia de C-1.
- **Qué hacer:** excluir las filas copiadas del cálculo de σ y de la mediana de memoria.
- **¿Se descarta con certeza?** Sí: las filas se identifican por el mensaje "Muestra copiada de …".

### C-6. Fechas de ejecución, no de commit (FP de trazabilidad)

- **Qué pasa:** el encabezado del informe dice "Fecha del último commit 2026-12-18 19:12:14", y `git log` da 2026-12-15 17:05:41 para `d9c19fc`. En las tablas por test, las filas desde `dc057b4` llevan la fecha de ejecución (2026-12-18); las filas de `e940d8f` a `fb76168` llevan fechas parecidas a las del commit (2026-08-31, 2026-10-04).
- **Efecto:** no afecta la salud, pero cualquier razonamiento temporal hecho sobre el informe es falso (protocolo 7.2).
- **Qué hacer:** que la herramienta muestre la fecha del commit (`git log -1 --format=%cs`).

### C-7. Tramos anacrónicos y ventanas distintas (FP, en parte evitable)

Tramos de resultado (M3):

| Tramo | Resultado | Causa |
| --- | --- | --- |
| `e940d8f` … `fb76168` (0 a 18) | ERROR en todos | `ImportError: oev.settings` o error de colección |
| `dc057b4` … `0036d3b` (19 a 37) | FAILED en 46 tests | `FieldError: Cannot resolve keyword 'fecha'`: la ayuda `bloque` filtra por `fecha__isnull`, campo que llegó en `8d11c4c` |
| `8d11c4c` en adelante (38 a 61) | PASSED salvo defectos | — |
| `8d11c4c` … `561bba1` (38 a 47) | FAILED en AC3-011, AC4-008, AC5-006 y AC7-005 | Funcionalidad o formato que llegó en `d7a12ff` (revalidación del horario, unidad del área, texto "Respuesta pendiente") |
| `dc057b4` … `561bba1` (19 a 47) | FAILED en AC9-001 (no usa la ayuda) | El enlace de la celda sin `&paso=1`, que llegó en `d7a12ff` |

- **Ventanas de referencia resultantes:** 43 commits (AC1-002, AC1-005, AC3-004, AC4-003, AC4-004, AC7-001, AC7-006, AC9-005), 24 (35 tests), 14 (los 5 que empiezan en `d7a12ff`: AC3-011, AC4-008, AC5-006, AC7-005, AC9-001) y 12 (AC5-007).
- **El tramo de `FieldError` es evitable:** el protocolo 5.4 pide que las ayudas no dependan de campos recientes. Con un filtro condicional (usar `fecha__isnull` solo si el modelo tiene el campo), los 35 tests que hoy empiezan en `8d11c4c` podrían pasar desde `dc057b4` si su código ya existía (salvo los que usan el campo `fecha` directamente, como AC9-007). Así lo hace el script de E8, que corrió en `b7b9a84` y `0036d3b` con la misma ayuda adaptada.
- **Qué hacer:** corregir la ayuda en `src/utiles_pruebas.py` (y `bloques_del_dia`) y volver a medir.
- **¿Se descarta con certeza?** Que el `FieldError` es anacronismo y no defecto, sí.

### C-8. La herramienta ya no excluye los tests sin PASSED (FP de la salud global)

- **Qué pasa:** el commit `c7d06e8` de `qa-metricas` (2026-12-18) quitó la exclusión de `sin_passed`. Un test sin ninguna repetición PASSED entra a la salud global con 0.
- **Contradice el protocolo** 4.2, 6.4 y 7.3: los no implementados quedan `sin_passed` y no cuentan; solo los defectos reales pasan a `!sin_passed` y cuentan con 0.
- **Efecto:** los 9 no implementados (AC8-001 a AC8-008 y AC10-007) bajan la global de 56,3 a 48,6 (sección 7).
- **Qué hacer:** que el equipo restaure la exclusión en la herramienta o actualice el protocolo (4.2, 5.5, 6.4, 7.3, 8.1, 11.2). Mientras tanto, informar siempre las dos cifras.

### C-9. Etiquetas del `.md` (documental)

- **Lo que hay:** en la copia de trabajo de `us-02-solicitud-de-reserva.md`, solo AC5-007 tiene campo 8, con `sin_db`, y es un cambio sin commit. La etiqueta es correcta: la Ejecución corre en hilos con otras conexiones y la conexión principal registra 0 consultas.
- **Lo que pide el protocolo y no está:** `sin_passed` en los 9 no implementados (5.5) y `!sin_passed` en los 8 tests con defecto (7.3).
- **Efecto:** con la herramienta actual (C-8) no cambian el cálculo, pero el `.md` no dice lo que el QA concluye.
- **Qué hacer:** escribir las etiquetas en la auditoría, cuando se resuelva C-8, y confirmar con quien la agregó si la de AC5-007 entra en el próximo commit.

### C-10. Riesgo de borrar el historial al correr pytest (operativo)

- **Qué pasa:** `pytest_sessionfinish` de `src/conftest.py` conserva las filas previas solo si el CSV tiene exactamente sus 19 columnas; tiene 20. En la copia del scratchpad, P1 dejó `1-us-02.csv` con 199 líneas y 19 columnas, en lugar de 16 914 líneas y 20 columnas.
- **Qué hacer:** respaldar antes de ejecutar (protocolo 6.3) y pedir que `conftest.py` conserve el historial si sus columnas son un subconjunto de las del archivo.
- En este análisis pytest corrió solo en la copia; la integridad de `docs/tests/` se verificó con `sha256sum -c` al terminar.

### C-11. Preparación dentro de Ejecución y peticiones dentro de Verificación (FP menor)

- **Qué pasa:**
  - AC10-004 llama 3 veces a `_preparar_confirmacion` dentro de Ejecución: mide 3 recorridos de los pasos 1 y 2, que son Setup.
  - AC9-005 y AC10-005 guardan `Parametros` en Ejecución (corte semanal y texto de los términos). En AC10-005 es la única escritura medida.
  - AC3-011 hace `client.get(…paso=2)` en Verificación, lo que el protocolo no permite: la Verificación no ejecuta.
- **Efecto:** inflan valores absolutos y mezclan costos ajenos al criterio. No crean saltos propios.
- **Qué hacer:** preparar en Setup con un cliente por caso (AC10-004), separar las dos situaciones de AC9-005 en el Setup o en dos tests, y llevar el `GET` de AC3-011 a Ejecución.

### C-12. Duplicadas contadas entre peticiones (FP conocido, con una parte real)

- **Qué pasa:** `consultas_duplicadas` cuenta como duplicada la misma sentencia hecha en peticiones distintas. Valores en `d9c19fc`: AC3-008, 178 de 206; AC9-008, 107 de 139; AC3-007, 60 de 77; AC4-002, 54 de 103.
- **La parte real se ve en un solo `POST`:** E7 cuenta 13 repetidas en 41 consultas del envío del paso 3, que es R-1.
- **Efecto:** la métrica es absoluta y no baja la salud.

### C-13. Tiempo de base de datos más ruidoso que su piso (FP)

- **Qué pasa:** `tiempo_db_total_s` tiene un piso de 5 ms. Entre `7770bef` y `d9c19fc`, con el mismo código en `src/`, varía 2 ms de mediana, 6 ms en el p90 y hasta 18 ms (AC9-008: 0,053 → 0,071 s). Sube en 19 tests, baja en 19 y queda igual en 11.
- **Efecto:** la métrica cae a 0 sin cambio de código. Por ejemplo, AC4-004 queda en 90 solo por esto (0,026 → 0,034 s en `d9c19fc`). En cambio, `duracion_ejecucion` varía como máximo 2,3 ms frente a un piso de 10 ms, así que sus saltos (en `d7a12ff` y `7770bef`) son reales.
- **Qué hacer:** subir el piso de `tiempo_db_total_s` a 20 ms o usar uno relativo, o tomar la mediana de las repeticiones en vez del mínimo.
- **¿Se descarta con certeza?** Sí para los saltos que aparecen solo en `d9c19fc`.

### C-14. Pruebas que dependen de la fecha del día (riesgo)

- **Qué pasa:** `fecha_base()` devuelve `primera_fecha_pedible()`, que depende de hoy, del desfase y del corte semanal. Los meses comparados (AC7-002, AC7-004, AC9-005) y las fechas de los mensajes ("Lunes 04 de enero de 2027") cambian con el día de ejecución.
- **Efecto hoy:** ninguno en la serie, porque todos los commits se ejecutaron el mismo día (2026-12-18) con la misma fecha base que P1. Una reejecución otro día puede cambiar la cantidad de días del mes y el resultado de los bordes.
- **Qué hacer:** fijar el reloj en las pruebas que dependen del período (por ejemplo, con `mock.patch` de `timezone.localdate`) o anotar en las Notas de cada caso de qué fecha depende.

---

## 5. Defectos reales, observación real menor y hallazgo histórico

### D-1. El paso 2 no ofrece los requerimientos y el resumen no los muestra (Alta). Casos AC3-001, AC3-006 y AC3-010

- **Síntoma en el CSV:**
  - AC3-001: de `8d11c4c` a `561bba1` falla en otra aserción (el resumen esperaba "08:10 - 09:40" y el código escribía "08:10 – 09:40", con raya); desde `d7a12ff` falla siempre con "El formulario no ofrece un campo de requerimientos.".
  - AC3-006: desde `8d11c4c` falla siempre porque el error de 501 caracteres no está entre los errores visibles (`[]`).
  - AC3-010: de `8d11c4c` a `561bba1`, la misma raya; desde `d7a12ff`, "El resumen omite los requerimientos.".
- **Causa en `main`:** `SolicitudForm` define `observaciones` ("Observaciones y requerimientos técnicos", opcional, hasta 500 caracteres) desde `f6ba198`, pero `solicitar.html` nunca lo dibuja: el paso 2 solo muestra `form.motivo` (línea 146) y `form.personas` (línea 154), y la ficha del resumen (líneas 206 a 213) no lo incluye. "observaciones" aparece 0 veces en la plantilla en `f6ba198`, `27d62e3`, `8d11c4c`, `d7a12ff` y `d9c19fc`. El validador sí lo ve (`_validacion.html`, `resolucion.html`), así que el dato existe en el modelo pero el solicitante no puede escribirlo.
- **Confirmación (7.4):** E1.
- **Por qué es Alta:** AC3 exige los requerimientos entre los datos de la solicitud y el protocolo 9.1 usa este caso como ejemplo de Alta.

### D-2. Un mes fuera de rango produce un error 500 (Media). Caso AC7-004

- **Síntoma:** falla desde `dc057b4` con `AssertionError: month=13`.
- **Causa:** `construir_calendario_contexto` (`solicitudes/calendar.py`, línea 104) llama a `calendar.monthrange(year, month)` sin validar el rango. `int()` acepta 13, 0 o 99999, y `monthrange` lanza `IllegalMonthError` (o `ValueError` en `date` con un año fuera de rango).
- **Confirmación:** E3, en el asistente y en el calendario público sin sesión.
- **Por qué es Media:** es una entrada manipulada en la URL, sin riesgo de datos; es el ejemplo de Media del protocolo 9.1. Que el calendario público también falle sin sesión lo deja a la vista de cualquiera, pero no expone información.

### D-3. Un día cuyos bloques ya pidió el usuario sigue seleccionable (Media). Caso AC9-006

- **Síntoma:** desde `8d11c4c` falla siempre en `celda is not None and not _seleccionable(celda)`.
- **Causa:** `obtener_dias_con_disponibilidad(year, month, area_id)` (`services.py`, línea 90) no recibe al usuario, así que no descuenta los bloques que él mismo ya tiene pendientes. El panel del día (`obtener_bloques_dia_para_usuario`) sí lo hace y deshabilita las casillas.
- **Confirmación:** E5. El día aparece seleccionable, el panel muestra las 6 casillas deshabilitadas y el paso 1 rechaza la elección.
- **Por qué es Media:** el texto vigente de AC9 lo exige (ADR-02-05, aceptada, ya decía "hoy falla"), pero es un borde: el usuario no puede registrar nada indebido, solo llega a un día sin opciones.

### D-4. "0" y "false" cuentan como aceptación de los términos (Media). Caso AC10-004

- **Síntoma:** desde `8d11c4c` falla siempre con `AssertionError: '0'`.
- **Causa:** `_manejar_paso_confirmacion` (`views.py`, línea 541) usa `bool(request.POST.get("acepta_terminos"))`, que es verdadero para cualquier texto no vacío.
- **Confirmación:** E2: `"0"` y `"false"` registran solicitudes.
- **Por qué es Media:** requiere un envío manipulado y el navegador solo manda `"1"` o nada. Pero AC10 dice que la solicitud "solo puede ingresarse si los términos han sido aceptados" y ADR-G-08 pide guardar la evidencia de esa aceptación: un registro con `"false"` quedaría como aceptado.

### D-5. El calendario muestra sábado y domingo (Baja). Caso AC7-002

- **Síntoma:** desde `dc057b4` falla en los encabezados: primero `['LUN', 'MAR', …, 'SÁB', …]` y, desde `0190b2b` (auditoría de interfaz), `['Lun', 'Mar', …, 'Sáb', …]`.
- **Causa:** `AgendaCalendar` hereda de `calendar.HTMLCalendar` y su `DIAS_SEMANA` tiene 7 nombres; la grilla dibuja 7 columnas.
- **Confirmación:** E4. Las otras dos comprobaciones del test se cumplen: ninguna celda de fin de semana es seleccionable y el modelo rechaza `dia=5`. Como la primera aserción falla, el CSV no lo muestra.
- **Por qué es Baja:** AC7 pide un "calendario de lunes a viernes", y el fin de semana no se puede elegir; el defecto es solo de presentación. Si el equipo lee "de lunes a viernes" como un requisito visual del cliente, sube a Media.

### D-6. El mensaje de personas y acompañantes cuenta mal (Baja). Caso AC6-003

- **Síntoma:** desde `8d11c4c` falla con `['Declaraste 3 personas en sala, así que faltan los datos de 2 acompañante(s); tienes 1 completo(s).']`.
- **Causa:** `revisar_acompanantes` (`services.py`, líneas 35 a 39) escribe en el mensaje la cantidad esperada (`esperados`) en vez de la diferencia, y usa el mismo texto cuando sobran acompañantes.
- **Confirmación:** E6: con 2 personas y 2 acompañantes dice "faltan los datos de 1 acompañante(s); tienes 2 completo(s)".
- **Matiz:** el rechazo funciona; lo que falla es la información. El protocolo 5.3 recuerda que el oráculo de este caso llegó a repetir el mensaje erróneo del código. Como el criterio no fija el texto, el oráculo actual es parcial (`"falta"` y `"1 acompañante"`, `"sobra"`): cuando se corrija, conviene escribir el literal en el caso (5.3).

### R-1. El envío del paso 3 revisa el mismo horario cuatro veces (Baja)

- **Causa:**
  - `solicitar` (`views.py`, línea 415) llama a `motivo_horario_invalido` en toda petición del paso 2 o 3;
  - `guardar_solicitud_completa` (`services.py`, línea 228) la vuelve a llamar;
  - cada `SolicitudBloque` pasa por `full_clean()` (línea 258) y luego por `save()`, que vuelve a llamar a `clean()` (`models.py`, líneas 373 y 423).
- **Evidencia:** E7 (41 consultas, 13 repetidas, 4 llamadas sobre el mismo horario) y E8 (+8 en el `POST` del paso 3 en `d7a12ff`).
- **Efecto en la salud:** es parte del salto de `d7a12ff`, que aparece en 37 tests. La primera revisión es necesaria (AC3-011, V); las otras tres son costo real y evitable de US-02.

### H-1. La carrera del doble envío existió y se corrigió de paso en `63c714a` (histórico). Caso AC5-007

- **Síntoma en el CSV:** de `8d11c4c` a `50acfac` falla con `assert 2 == 1` (se registran dos solicitudes), con PASSED intermitente (1 de 5, o 1 de 2) en `48375c8`, `2aa7fc9`, `be6edc7`, `725d165` y `fe9d8f1`. Desde `63c714a` pasa en todas las repeticiones (7 commits).
- **Causa de la corrección:** `63c714a` (PR #60, auditoría de US-10) agregó `Usuario.objects.select_for_update().get(pk=usuario.pk)` en `guardar_solicitud_completa` para que una sanción y un envío no se crucen. El mismo bloqueo serializa dos envíos de la misma cuenta, y el segundo ve la solicitud pendiente del primero.
- **Confirmación:** lectura del código (`git diff 50acfac 63c714a -- src/solicitudes/services.py`) y el tramo del CSV. No se puede reproducir en SQLite (el caso se salta).
- **Qué queda pendiente:** ADR-G-12 dice que el doble envío es "el único sin protección en el código"; desde `63c714a` eso ya no es cierto. La protección de AC5 depende de una línea escrita para US-10: si alguien la quita, la carrera vuelve y solo AC5-007 la detectaría (en PostgreSQL). Conviene dejarlo comentado en el código y en la ADR.

---

## 6. Análisis test por test

Formato de cada test:

- **Salud** del informe y métricas bajo 100 (puntaje).
- **Resultado:** en cuántos commits pasa y desde cuál.
- **Veredicto.**
- **Por qué**, con los commits y cifras del test.
- **Observaciones de la prueba.**
- **Qué hacer.**
- **¿Se descarta con certeza?**

Salvo que se diga otra cosa, todos los tests fallan con `ImportError` o error de colección de `e940d8f` a `fb76168` (C-7). Los 46 que usan la ayuda `bloque` fallan además con `FieldError: 'fecha'` de `dc057b4` a `0036d3b`; cuando un caso dice "antes, C-7" se refiere a ese tramo. US-02 no tiene AC2: la numeración salta de AC1 a AC3 en el backlog (ADR-02-01, aplicada).

### AC1: Identificación de áreas o programas del solicitante

#### Caso AC1-001 · Solicitante con una sola área activa

- **Salud:** 65. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 1, `memoria_final_mb` 46.
- **Resultado:** PASSED en 24 commits desde `8d11c4c` (antes, `FieldError` de la ayuda, C-7).
- **Veredicto:** Resultado real, salud FP (C-4, C-1).
- **Por qué:**
  - Consultas: 35 → 37 en `da01bef` → 38 en `29a9106` → 43 en `d7a12ff` → 46 en `7770bef`. Es la suma de E8 para su Ejecución (`GET` paso 1, `POST` paso 1, `GET` paso 2): +2, +1, +5 y +3.
  - Memoria pico: 1,220 → 1,466 MB, con +170 KB en `7770bef` (C-1, E9).
- **Observaciones de la prueba:** oráculos literales (título, ausencia del enlace de cambio de área, `Location`, ficha con el área). Comprueba lo que pide el criterio.
- **Qué hacer:** C-1; aceptar como X los escalones de C-4.
- **¿Se descarta con certeza?** Sí para las consultas (E8). La memoria, como en C-1.

#### Caso AC1-002 · Solicitante con múltiples áreas activas

- **Salud:** 100.
- **Resultado:** PASSED en 43 commits desde `dc057b4`.
- **Veredicto:** Sano.
- **Por qué:** mide solo el `GET` del selector de área (9 consultas). Los saltos de `78208b6` (−1), `2865189` (+2) y `da01bef` (+1) dejan el valor final en la mediana de su ventana; la memoria no se aparta de la tolerancia.
- **Observaciones de la prueba:** compara las opciones del selector con las áreas activas exactas, sin ajenas ni desactivadas. Oráculo completo.
- **Qué hacer:** nada.
- **¿Se descarta con certeza?** Sí.

#### Caso AC1-003 · Solicitante sin áreas activas

- **Salud:** 100.
- **Resultado:** PASSED en 24 commits desde `8d11c4c`.
- **Veredicto:** Sano.
- **Por qué:** 56 consultas en 8 peticiones de dos clientes; el +8 de `da01bef` (un aviso de US-03 por página) cae al principio de la ventana y el valor final es la mediana. 38 de las 56 son duplicadas entre peticiones (C-12).
- **Observaciones de la prueba:** prueba también los envíos directos de los pasos 1 y 3 y que no se registre nada. Cubre los dos supuestos del criterio (sin áreas y con áreas desactivadas).
- **Qué hacer:** nada.
- **¿Se descarta con certeza?** Sí.

#### Caso AC1-004 · Cambio en las áreas del usuario durante el flujo

- **Salud:** 69. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 0, `memoria_final_mb` 91.
- **Resultado:** PASSED en 24 commits desde `8d11c4c`.
- **Veredicto:** Resultado real, salud FP (C-4, C-1).
- **Por qué:**
  - Consultas: 31 → 32 (`da01bef`) → 33 (`29a9106`) → 34 (`d7a12ff`) → 35 (`7770bef`): un escalón de +1 en cada uno, como el `GET` de E8.
  - Memoria pico: 0,872 → 0,976 MB, con +69 KB en `7770bef`; el objetivo es el mínimo de `9d2b77c` (0,900).
- **Observaciones de la prueba:** los dos solicitantes envían el paso 3 después de perder el área; el oráculo comprueba la redirección y que no se registra nada. Correcto.
- **Qué hacer:** C-1.
- **¿Se descarta con certeza?** Sí para las consultas; la memoria, como en C-1.

#### Caso AC1-005 · Acceso restringido a solicitantes autenticados

- **Salud:** 82. Bajo 100: `memoria_peak_mb` 10, `memoria_final_mb` 10.
- **Resultado:** PASSED en 43 commits desde `dc057b4`.
- **Veredicto:** Resultado real, salud FP (C-1).
- **Por qué:** solo la memoria: 0,185 → 0,194 MB (+10 KB en `9d2b77c`, configuración de producción, X), con tolerancia 0 y objetivo en el mínimo (0,185). 6 consultas sin cambios en 43 commits.
- **Observaciones de la prueba:** cubre sin sesión y con un rol distinto (validador), y el envío directo del paso 3. Las redirecciones al ingreso son las páginas de US-01, pero no cambian en la ventana.
- **Qué hacer:** C-1.
- **¿Se descarta con certeza?** Sí: el salto está en un commit de configuración y vale 10 KB, dentro del máximo del ruido (M4).

### AC3: Contenido de la solicitud de reserva

#### Caso AC3-001 · Presencia, semántica y accesibilidad de los campos exigidos

- **Salud:** 0 (sin PASSED).
- **Resultado:** FAILED en todos los commits desde `8d11c4c` (antes, C-7).
- **Veredicto:** Defecto real (D-1).
- **Por qué:** sección 5, D-1. Desde `d7a12ff` falla siempre con "El formulario no ofrece un campo de requerimientos."; el tramo anterior falla por la raya del horario, un cambio de formato (7.2).
- **Observaciones de la prueba:** el mensaje de la aserción explica el fallo en el CSV, como pide el protocolo 5.3. Que el tramo `8d11c4c`–`561bba1` falle por la raya y no por el campo muestra que las aserciones del resumen y de los campos están en un solo test: el defecto principal quedó oculto 10 commits.
- **Qué hacer:** reportar D-1; `!sin_passed` cuando se resuelva C-8; considerar verificar el campo antes que el resumen, para que el primer fallo sea el del criterio.
- **¿Se descarta con certeza?** Sí.

#### Caso AC3-002 · Registro íntegro de una solicitud completa

- **Salud:** 50. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `tiempo_db_total_s` 0, `memoria_peak_mb` 0, `memoria_final_mb` 0.
- **Resultado:** PASSED en 24 commits desde `8d11c4c`.
- **Veredicto:** Posible FP del resultado. Salud FP (C-4, C-13, C-1).
- **Por qué:**
  - El test afirma `solicitud.observaciones == "Micrófono de solapa"`, pero ese dato llega por un `POST` armado en el Setup (`_preparar_confirmacion(…, observaciones=…)`): el usuario no puede escribirlo (D-1, E1). El test pasa aunque el flujo principal no permita registrar requerimientos.
  - Consultas: 39 → 49 (`d7a12ff`, 2 bloques revisados) → 50 (`63c714a`) → 56 (`7770bef`).
  - Tiempo de BD: 0,028 → 0,031 s solo en `d9c19fc` (C-13).
  - Memoria pico: 0,403 → 0,438 MB (`d7a12ff` +14 KB, `7770bef` +13 KB).
- **Observaciones de la prueba:** el resto del oráculo es completo (fecha, bloques, motivo, área, personas, acompañante, estados). El riesgo está solo en los requerimientos.
- **Qué hacer:** mientras D-1 siga abierto, verificar en este test que el paso 2 ofrece el campo antes de enviarlo, o anotar en las Notas que el dato llega por un envío directo. Aplicar C-1 y C-13.
- **¿Se descarta con certeza?** El riesgo del resultado se descarta cuando se corrija D-1 (entonces el `POST` imita al formulario real). La salud, sí, salvo el +1 de `63c714a` (V).

#### Caso AC3-003 · Solicitud de varios bloques en una misma fecha

- **Salud:** 52. Bajo 100: `duracion_ejecucion` 17, `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 0, `memoria_final_mb` 0.
- **Resultado:** PASSED en 24 commits desde `8d11c4c`.
- **Veredicto:** Resultado real, salud FP (V, R-1, C-1).
- **Por qué:**
  - Consultas: 69 → 87 en `d7a12ff` (+18: el paso 3 revisa 3 bloques, 4 veces cada uno) → 88 (`63c714a`) → 98 (`7770bef`, +10).
  - Duración: 0,068 → 0,091 s en `d7a12ff` y 0,1045 en `7770bef`.
  - Memoria pico: 0,683 → 0,853 MB (+125 KB en `7770bef`).
  - Es el test con más peso de R-1: 45 duplicadas en 98 consultas.
- **Observaciones de la prueba:** envía el paso 1 con un bloque repetido y comprueba que la solicitud queda con 3 bloques distintos de la misma fecha. Correcto.
- **Qué hacer:** R-1 (bajaría el salto de `d7a12ff`); C-1.
- **¿Se descarta con certeza?** El salto de `d7a12ff` no es FP: es costo de US-02 (V más R-1). El de `7770bef`, sí (X, E8).

#### Caso AC3-004 · Envío sin bloques seleccionados

- **Salud:** 64. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 2, `memoria_final_mb` 34.
- **Resultado:** PASSED en 43 commits desde `dc057b4`.
- **Veredicto:** Resultado real, salud FP (C-4, C-1).
- **Por qué:**
  - Consultas: 25 → 22 (`78208b6`) → 25 (`2865189`) → 27 (`8d11c4c`) → 28 (`da01bef`) → 29 (`29a9106`) → 30 (`d7a12ff`) → 32 (`7770bef`). Todos son escalones de E8 salvo el +1 de `d7a12ff` (área del asistente, V).
  - Memoria pico: 1,040 → 1,333 MB, con +170 KB en `7770bef`.
- **Observaciones de la prueba:** prueba el rechazo en el servidor, eludiendo el navegador, y que el paso 2 no es accesible. Correcto.
- **Qué hacer:** C-1; aceptar los escalones X.
- **¿Se descarta con certeza?** Sí, salvo el +1 de `d7a12ff`, que es costo necesario de AC4-008.

#### Caso AC3-005 · Validación del motivo de la solicitud

- **Salud:** 66. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `tiempo_db_total_s` 0, `memoria_peak_mb` 69, `memoria_final_mb` 86.
- **Resultado:** PASSED en 24 commits desde `8d11c4c`.
- **Veredicto:** Resultado real, salud FP (V, C-4, C-13).
- **Por qué:**
  - Consultas: 26 → 29 (`da01bef`, +1 por cada uno de los 3 rechazos que vuelven a mostrar la página) → 45 (`d7a12ff`, +4 por cada uno de los 4 envíos) → 49 (`7770bef`).
  - Tiempo de BD: 0,028 → 0,033 s en `d9c19fc` sin cambio de código (C-13).
- **Observaciones de la prueba:** cubre vacío, solo espacios, 301 y 300 caracteres, con los literales de ADR-02-03 (aceptada).
- **Qué hacer:** C-13; aceptar el salto de `d7a12ff` como V.
- **¿Se descarta con certeza?** Sí: sin memoria y sin escalones X, solo queda el tiempo de BD (C-13).

#### Caso AC3-006 · Validación de los requerimientos

- **Salud:** 0 (sin PASSED).
- **Resultado:** FAILED en todos los commits desde `8d11c4c`.
- **Veredicto:** Defecto real (D-1).
- **Por qué:** la misma aserción falla en los 24 commits: el error de 501 caracteres no se ve porque el campo no se dibuja (E1). El formulario sí lo rechaza (`200`), pero sin decir por qué.
- **Observaciones de la prueba:** como AC3-002, envía `observaciones` a mano. Aquí es correcto, porque el caso prueba la validación en el servidor. Conviene un mensaje en la aserción (5.3) que diga que el error no es visible.
- **Qué hacer:** reportar D-1; `!sin_passed` cuando se resuelva C-8; agregar el mensaje.
- **¿Se descarta con certeza?** Sí.

#### Caso AC3-007 · Cantidad de personas fuera de rango o mal formada

- **Salud:** 63. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `tiempo_db_total_s` 0, `memoria_peak_mb` 53, `memoria_final_mb` 81.
- **Resultado:** PASSED en 24 commits desde `8d11c4c`.
- **Veredicto:** Resultado real, salud FP (V, C-4, C-13).
- **Por qué:**
  - Consultas: 41 → 47 (`da01bef`, +1 en cada uno de los 6 rechazos) → 71 (`d7a12ff`, +4 × 6) → 77 (`7770bef`, +1 × 6). Toda la serie es lectura.
  - Tiempo de BD: 0,048 → 0,052 s en `d9c19fc` (C-13).
- **Observaciones de la prueba:** valores menores a uno, sobre el máximo, vacíos y no numéricos; comprueba que no hay error interno. El máximo de 5 depende de ADR-02-04, todavía propuesta: si el cliente fija otro, cambia el valor límite.
- **Qué hacer:** C-13; seguir ADR-02-04.
- **¿Se descarta con certeza?** Sí.

#### Caso AC3-008 · Bloques inválidos o manipulados en el envío

- **Salud:** 46. Bajo 100: `duracion_ejecucion` 1, `consultas_db` 0, `consultas_lectura` 0, `tiempo_db_total_s` 0, `memoria_peak_mb` 0, `memoria_final_mb` 61.
- **Resultado:** PASSED en 24 commits desde `8d11c4c`.
- **Veredicto:** Resultado real, salud FP (C-4, C-1).
- **Por qué:**
  - Consultas: 165 → 172 (`da01bef`) → 179 (`29a9106`) → 186 (`d7a12ff`) → 206 (`7770bef`, +20); son 7 envíos del paso 1, cada uno con su calendario.
  - Memoria pico: 1,682 → 3,074 MB en `7770bef` (+1,4 MB). Es el mayor salto del informe y E9 confirma que es real (X).
  - Duración: 0,2591 → 0,3106 s en `7770bef` (+52 ms, mucho más que el ruido de 2,3 ms).
- **Observaciones de la prueba:** cubre id inexistente, desactivado, de otro día, bloqueado, reservado, no numérico y válido junto a reservado. Desactiva un bloque y crea un bloqueo en el Setup, como corresponde. 178 de 206 consultas son duplicadas entre peticiones (C-12).
- **Qué hacer:** C-1. El salto de `7770bef` debe reportarse como costo de bloques por área (US-05 AC6), no de US-02.
- **¿Se descarta con certeza?** Sí como costo de US-02 (E8 y E9). El costo existe y es grande.

#### Caso AC3-009 · Prioridad de la solicitud

- **Salud:** 68. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 0, `memoria_final_mb` 83.
- **Resultado:** PASSED en 24 commits desde `8d11c4c`.
- **Veredicto:** Resultado real, salud FP (C-4, V).
- **Por qué:**
  - La Ejecución incluye el `GET` de `/validador/` (US-07).
  - Consultas: 42 → 50 (`d7a12ff`) → 51 (`63c714a`) → 56 (`7770bef`).
  - Memoria pico: 0,724 → 0,858 MB; además de `7770bef` (+82 KB), sube en `e61af05` y `0190b2b`, que cambian la interfaz del panel del validador.
- **Observaciones de la prueba:** la prioridad sale del área (ADR-G-11, aceptada) y se comprueba en los datos JSON del panel, que es el lugar donde el criterio dice que se usa.
- **Qué hacer:** llevar el `GET` del panel a Verificación (C-4).
- **¿Se descarta con certeza?** Sí, después de mover el `GET`.

#### Caso AC3-010 · Resumen previo al envío coherente con lo registrado

- **Salud:** 0 (sin PASSED).
- **Resultado:** FAILED en todos los commits desde `8d11c4c`.
- **Veredicto:** Defecto real (D-1).
- **Por qué:** desde `d7a12ff` falla siempre con "El resumen omite los requerimientos." (E1: la ficha no tiene ese término). Antes falló por la raya del horario, que `d7a12ff` cambió por guion (7.2).
- **Observaciones de la prueba:** compara cada dato del resumen con lo registrado, lo que es el criterio. La ejecución incluye el envío del paso 3, necesario para comparar.
- **Qué hacer:** reportar D-1; `!sin_passed` cuando se resuelva C-8.
- **¿Se descarta con certeza?** Sí.

#### Caso AC3-011 · Vigencia del horario elegido al momento de enviar

- **Salud:** 53. Bajo 100: `duracion_ejecucion` 0, `consultas_db` 0, `consultas_lectura` 0, `tiempo_db_total_s` 44, `memoria_peak_mb` 0, `memoria_final_mb` 81.
- **Resultado:** PASSED en 14 commits desde `d7a12ff`. De `8d11c4c` a `561bba1` falla con `assert 200 == 302`: la revalidación al enviar llegó en `d7a12ff`; antes, C-7.
- **Veredicto:** Resultado real, salud FP (C-4, C-1, C-11).
- **Por qué:**
  - Consultas: 63 → 69 solo en `7770bef`.
  - Duración: 0,0987 → 0,1128 s, con +12 ms en `7770bef`.
  - Memoria pico: 0,948 → 0,896 MB en `9d2b77c` (fija el objetivo) → 1,193 MB en `7770bef` (+290 KB).
- **Observaciones de la prueba:** en Verificación hace `client.get(…paso=2)` con los dos clientes, que es ejecutar (C-11). Los mensajes "El bloque de las 08:10 ya está reservado…" y "La sala está bloqueada a las 09:40 (Mantención)…" son literales del criterio.
- **Qué hacer:** llevar el `GET` del paso 2 a Ejecución; C-1.
- **¿Se descarta con certeza?** Sí para el salto de `7770bef` (X). Su ventana empieza en el commit que creó la funcionalidad, como corresponde.

#### Caso AC3-012 · Secuencia obligatoria de los pasos del asistente

- **Salud:** 46. Bajo 100: `duracion_ejecucion` 0, `consultas_db` 0, `consultas_lectura` 0, `tiempo_db_total_s` 0, `memoria_peak_mb` 1, `memoria_final_mb` 55.
- **Resultado:** PASSED en 24 commits desde `8d11c4c`.
- **Veredicto:** Resultado real, salud FP (C-4, C-1, C-13).
- **Por qué:**
  - Consultas: 71 → 74 (`da01bef`) → 77 (`29a9106`) → 80 (`d7a12ff`) → 84 (`7770bef`).
  - Duración: 0,1065 → 0,1297 s (+11 ms en `7770bef`).
  - Memoria pico: 1,281 → 1,649 MB (+310 KB en `7770bef`).
  - Tiempo de BD: 0,043 → 0,047 s en `d9c19fc` (C-13).
- **Observaciones de la prueba:** el envío directo del paso 3 se comprueba con `status != 302 or "/solicitar/enviada/" not in Location`, que acepta resultados distintos. No es un falso positivo, porque la aserción siguiente (ninguna solicitud registrada) es estricta.
- **Qué hacer:** C-1 y C-13.
- **¿Se descarta con certeza?** Sí.

### AC4: Selección de área para usuarios con múltiples áreas

Desde ADR-G-03 (aceptada), la exclusividad de bloques por área se prueba en US-05 AC6. AC4-007 se retiró y por eso la numeración salta a AC4-008.

#### Caso AC4-001 · Selección obligatoria del área antes del calendario

- **Salud:** 83. Bajo 100: `memoria_peak_mb` 14, `memoria_final_mb` 14.
- **Resultado:** PASSED en 24 commits desde `8d11c4c`.
- **Veredicto:** Resultado real, salud FP (C-1).
- **Por qué:** solo la memoria. Pico: 0,201 → 0,207 MB, con +5 KB en `9d2b77c`, y objetivo en el mínimo de `2aa7fc9` (`min_especial`). Final: 0,156 → 0,162 MB. 20 consultas, sin saltos.
- **Observaciones de la prueba:** cubre el `GET` inicial, el paso 1 forzado y el envío sin área. Correcto.
- **Qué hacer:** C-1.
- **¿Se descarta con certeza?** Sí: 5 a 6 KB están dentro del máximo del ruido (M4).

#### Caso AC4-002 · Selección válida y persistencia del área elegida

- **Salud:** 49. Bajo 100: `duracion_ejecucion` 5, `consultas_db` 0, `consultas_lectura` 0, `tiempo_db_total_s` 48, `memoria_peak_mb` 1, `memoria_final_mb` 39.
- **Resultado:** PASSED en 24 commits desde `8d11c4c`.
- **Veredicto:** Resultado real, salud FP (V, R-1, C-4, C-1).
- **Por qué:**
  - Recorre el asistente completo con selector: consultas 72 → 74 (`da01bef`) → 94 (`d7a12ff`, +20) → 95 (`63c714a`) → 103 (`7770bef`).
  - Duración: 0,103 → 0,137 s en `d7a12ff` → 0,147 s en `7770bef`.
  - Memoria pico: 1,478 → 1,681 MB (+114 KB en `7770bef`).
- **Observaciones de la prueba:** comprueba el área en el paso 2, en el resumen y en el registro. Es el test que más refleja R-1, porque mide los tres pasos.
- **Qué hacer:** R-1; C-1.
- **¿Se descarta con certeza?** Los saltos de `da01bef` y `7770bef`, sí (X). El de `d7a12ff` es costo de US-02.

#### Caso AC4-003 · Envío del selector sin elegir un área

- **Salud:** 100.
- **Resultado:** PASSED en 43 commits desde `dc057b4`.
- **Veredicto:** Sano.
- **Por qué:** 14 consultas; los saltos de `78208b6` (−2), `2865189` (+3) y `da01bef` (+1) dejan el valor final en la mediana. La memoria queda dentro de la tolerancia.
- **Observaciones de la prueba:** envía `area=""` y comprueba el rechazo y que `/solicitar/` vuelve al selector. Correcto.
- **Qué hacer:** nada.
- **¿Se descarta con certeza?** Sí.

#### Caso AC4-004 · Selección de un área ajena o desactivada

- **Salud:** 90. Bajo 100: `tiempo_db_total_s` 0.
- **Resultado:** PASSED en 43 commits desde `dc057b4`.
- **Veredicto:** Resultado real, salud FP (C-13).
- **Por qué:** el tiempo de BD pasa de 0,026 s en `7770bef` a 0,034 s en `d9c19fc`, con el mismo código. Es el ejemplo más limpio de C-13.
- **Observaciones de la prueba:** cubre área ajena, desactivada, inexistente y no numérica con el literal de Django ("Escoja una opción válida…"). Comprueba que no se registra nada con esas áreas.
- **Qué hacer:** C-13.
- **¿Se descarta con certeza?** Sí.

#### Caso AC4-005 · Cambio de área durante el flujo

- **Salud:** 69. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 0, `memoria_final_mb` 85.
- **Resultado:** PASSED en 24 commits desde `8d11c4c`.
- **Veredicto:** Resultado real, salud FP (C-4, C-1).
- **Por qué:**
  - Consultas: 36 → 38 (`da01bef`) → 39 (`29a9106`) → 40 (`d7a12ff`) → 41 (`7770bef`).
  - Memoria pico: 0,753 → 0,875 MB (+71 KB en `7770bef`), con objetivo en el mínimo de `9d2b77c`.
- **Observaciones de la prueba:** comprueba que al cambiar de área se descarta el horario (el paso 2 redirige) y que el paso 1 queda con la nueva área. Correcto.
- **Qué hacer:** C-1.
- **¿Se descarta con certeza?** Sí.

#### Caso AC4-006 · Ausencia del selector para usuarios con una sola área

- **Salud:** 54. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `tiempo_db_total_s` 0, `memoria_peak_mb` 0, `memoria_final_mb` 44.
- **Resultado:** PASSED en 24 commits desde `8d11c4c`.
- **Veredicto:** Resultado real, salud FP (C-4, C-1, C-13).
- **Por qué:**
  - Consultas: 50 → 52 (`da01bef`) → 53 (`29a9106`) → 58 (`d7a12ff`) → 61 (`7770bef`).
  - Memoria pico: 1,123 → 1,326 MB (+162 KB en `7770bef`).
  - Tiempo de BD: 0,036 s en `7770bef`, 9 ms sobre la mediana, dentro del máximo del ruido (C-13).
- **Observaciones de la prueba:** cubre el selector, `?cambiar=1` en las dos rutas y un área ajena forzada.
- **Qué hacer:** C-1 y C-13.
- **¿Se descarta con certeza?** Sí.

#### Caso AC4-008 · Información de la unidad acotada al área elegida

- **Salud:** 60. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 0, `memoria_final_mb` 0.
- **Resultado:** PASSED en 14 commits desde `d7a12ff`, el commit que publicó los compañeros de la unidad. De `8d11c4c` a `561bba1` falla con `None is not None`: la funcionalidad no existía (7.2); antes, C-7.
- **Veredicto:** Resultado real, salud FP (C-4, C-1).
- **Por qué:**
  - Consultas: 33 → 36 en `7770bef`, el único escalón de su ventana.
  - Memoria pico: 0,733 → 0,935 MB, con +201 KB en `7770bef`; final 0,554 → 0,569 MB.
- **Observaciones de la prueba:** literales de los avisos de cada área y comprobación de que la consulta pública no expone nombres. Correcto.
- **Qué hacer:** C-1.
- **¿Se descarta con certeza?** Sí: la ventana es corta y el único salto es X.

### AC5: Registro con estado de validación pendiente

#### Caso AC5-001 · Registro de la solicitud con estado de validación pendiente

- **Salud:** 60. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 0, `memoria_final_mb` 0.
- **Resultado:** PASSED en 24 commits desde `8d11c4c`.
- **Veredicto:** Resultado real, salud FP (V, R-1, C-1).
- **Por qué:**
  - Consultas: 28 → 36 (`d7a12ff`) → 37 (`63c714a`) → 41 (`7770bef`), idénticas al `POST` del paso 3 de E8.
  - Memoria pico: 0,385 → 0,410 MB; memoria final: 0,065 → 0,081 MB, con tolerancia 0.
- **Observaciones de la prueba:** su Ejecución es la misma que la de AC10-003 (un `POST` del paso 3) y sus series son iguales. Lo que cambia es la Verificación (estados y datos de resolución vacíos). Es correcto que sean dos casos.
- **Qué hacer:** R-1; C-1.
- **¿Se descarta con certeza?** El +4 de `7770bef`, sí (X). El +8 de `d7a12ff` y el +1 de `63c714a` son costo de US-02 (V y R-1).

#### Caso AC5-002 · Confirmación del envío al solicitante

- **Salud:** 64. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `tiempo_db_total_s` 0, `memoria_peak_mb` 70, `memoria_final_mb` 74.
- **Resultado:** PASSED en 24 commits desde `8d11c4c`.
- **Veredicto:** Resultado real, salud FP (V, C-4, C-13).
- **Por qué:**
  - Consultas: 39 → 40 (`da01bef`, aviso en la página de confirmación) → 48 (`d7a12ff`) → 49 (`63c714a`) → 53 (`7770bef`).
  - Tiempo de BD: 0,019 → 0,025 s en `d9c19fc` (C-13).
- **Observaciones de la prueba:** literal del aviso ("Tu solicitud #… ha sido registrada con éxito y se encuentra en revisión.") y `404` para otro solicitante. Correcto.
- **Qué hacer:** C-13.
- **¿Se descarta con certeza?** Sí para `da01bef`, `7770bef` y el tiempo; el resto es V.

#### Caso AC5-003 · Visibilidad del estado pendiente para el solicitante y el validador

- **Salud:** 68. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 1, `memoria_final_mb` 76.
- **Resultado:** PASSED en 24 commits desde `8d11c4c`.
- **Veredicto:** Resultado real, salud FP (C-4, C-1).
- **Por qué:**
  - La Ejecución abre `/solicitar/mis-solicitudes/` (US-09) y `/validador/` (US-07).
  - Consultas: 51 → 53 (`da01bef`) → 61 (`d7a12ff`) → 62 (`63c714a`) → 67 (`7770bef`).
  - Memoria pico: 0,991 → 1,168 MB, con saltos en `e61af05` y `0190b2b` (interfaz de esas páginas) y +81 KB en `7770bef`.
- **Observaciones de la prueba:** el criterio pide ver el estado en las dos bandejas, así que las páginas son necesarias, pero pueden pedirse en Verificación.
- **Qué hacer:** llevar los dos `GET` a Verificación (C-4).
- **¿Se descarta con certeza?** Sí, después del cambio.

#### Caso AC5-004 · Atomicidad del registro ante un error

- **Salud:** 61. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 0, `memoria_final_mb` 11.
- **Resultado:** PASSED en 24 commits desde `8d11c4c`.
- **Veredicto:** Resultado real, salud FP (V, C-1).
- **Por qué:**
  - Consultas: 36 → 46 (`d7a12ff`) → 47 (`63c714a`) → 53 (`7770bef`).
  - Memoria pico: 0,587 → 0,648 MB, con +23 KB en `d7a12ff` y +15 KB en `7770bef`.
- **Observaciones de la prueba:** simula un fallo de la base durante el envío y comprueba que no quedan solicitud, bloques ni acompañantes. La aserción sobre la respuesta acepta varios resultados (`!= 302 or …`), pero las tres aserciones sobre la base son estrictas.
- **Qué hacer:** C-1.
- **¿Se descarta con certeza?** Sí para `7770bef`; el resto es V.

#### Caso AC5-005 · Prevención de registros duplicados por reenvío

- **Salud:** 67. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 0, `memoria_final_mb` 72.
- **Resultado:** PASSED en 24 commits desde `8d11c4c`.
- **Veredicto:** Resultado real, salud FP (V, C-4, C-1).
- **Por qué:**
  - Consultas: 64 → 67 (`da01bef`) → 69 (`29a9106`) → 79 (`d7a12ff`) → 80 (`63c714a`) → 86 (`7770bef`).
  - Memoria pico: 0,914 → 1,098 MB (+137 KB en `7770bef`).
- **Observaciones de la prueba:** prueba el reenvío en secuencia (ADR-G-12, opción 1); el envío simultáneo es AC5-007. Los conteos finales (1 solicitud, 1 bloque) son estrictos.
- **Qué hacer:** C-1.
- **¿Se descarta con certeza?** Sí para los escalones X.

#### Caso AC5-006 · Solicitud pendiente propia repetida para el mismo bloque

- **Salud:** 50. Bajo 100: `duracion_ejecucion` 0, `consultas_db` 0, `consultas_lectura` 0, `tiempo_db_total_s` 25, `memoria_peak_mb` 0, `memoria_final_mb` 78.
- **Resultado:** PASSED en 14 commits desde `d7a12ff`. De `8d11c4c` a `561bba1` falla con `assert 200 == 302`; antes, C-7.
- **Veredicto:** Resultado real, salud FP (C-4, C-1).
- **Por qué:**
  - Consultas: 59 → 65 solo en `7770bef`.
  - Duración: 0,095 → 0,112 s (+13 ms en `7770bef`).
  - Memoria pico: 0,949 → 0,899 MB en `9d2b77c` → 1,265 MB en `7770bef` (+360 KB).
- **Observaciones de la prueba:** el tramo `8d11c4c`–`561bba1` falla porque antes de `d7a12ff` el asistente no redirigía como espera el caso. Es cambio de comportamiento, no anacronismo de la prueba.
- **Qué hacer:** C-1.
- **¿Se descarta con certeza?** Sí: todos los saltos de su ventana están en `7770bef`.

#### Caso AC5-007 · Doble envío simultáneo

- **Salud:** 92. Bajo 100: `memoria_peak_mb` 66 (etiqueta `sin_db`).
- **Resultado:** PASSED (alguna repetición) en 12 commits; 5/5 o 3/3 desde `63c714a` (7 commits). FAILED `assert 2 == 1` de `8d11c4c` a `50acfac`, con PASSED intermitente.
- **Veredicto:** Resultado real, salud FP (C-1). Hallazgo histórico H-1.
- **Por qué:**
  - El tramo intermitente muestra una carrera real del código de US-02, que corrigió `63c714a` (H-1).
  - Memoria pico: 0,447 MB en `48375c8` (muestra de una repetición FAILED), 0,610 MB en `2aa7fc9` y 0,596 MB en `7770bef`, frente a la mediana 0,5855.
- **Observaciones de la prueba:** necesita PostgreSQL y se salta en SQLite, así que el CI con SQLite no lo ejecuta (P1). La etiqueta `sin_db` es correcta, pero está en un cambio sin commit (C-9).
- **Qué hacer:** confirmar la etiqueta; comentar en `guardar_solicitud_completa` que el bloqueo de la cuenta también protege AC5-007; actualizar ADR-G-12.
- **¿Se descarta con certeza?** La salud, sí. Que la protección sea estable depende de que nadie quite el bloqueo de `63c714a`.

### AC6: Identificación de las personas en sala

Las reglas de máximo, conteo y datos de cada persona vienen de ADR-02-04, que sigue en estado Propuesto: AC6 no tiene texto propio.

#### Caso AC6-001 · Identificación completa de las personas en sala

- **Salud:** 50. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `tiempo_db_total_s` 0, `memoria_peak_mb` 0, `memoria_final_mb` 0.
- **Resultado:** PASSED en 24 commits desde `8d11c4c`.
- **Veredicto:** Resultado real, salud FP (V, C-1, C-13).
- **Por qué:**
  - Consultas: 38 → 50 (`d7a12ff`, +12: un paso 2 y un paso 3 revisados) → 51 (`63c714a`) → 56 (`7770bef`).
  - Memoria final: 0,109 → 0,138 MB, con tolerancia de 2 KB.
  - Tiempo de BD: 0,026 → 0,027 s en `d9c19fc`.
- **Observaciones de la prueba:** comprueba nombre y correo de los dos acompañantes en el registro. Correcto.
- **Qué hacer:** R-1; C-1.
- **¿Se descarta con certeza?** El salto de `7770bef`, sí. El de `d7a12ff` es V y R-1.

#### Caso AC6-002 · Solicitante como única persona en sala

- **Salud:** 60. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 0, `memoria_final_mb` 0.
- **Resultado:** PASSED en 24 commits desde `8d11c4c`.
- **Veredicto:** Resultado real, salud FP (V, C-1).
- **Por qué:**
  - Consultas: 36 → 48 (`d7a12ff`) → 49 (`63c714a`) → 54 (`7770bef`), igual que AC6-001 menos las 2 escrituras de acompañantes.
  - Memoria final: 0,093 → 0,123 MB.
- **Observaciones de la prueba:** las 4 filas vacías del formulario se envían, como lo haría el navegador. Correcto.
- **Qué hacer:** C-1.
- **¿Se descarta con certeza?** Sí para `7770bef`; V el resto.

#### Caso AC6-003 · Discrepancia entre la cantidad declarada y las personas identificadas

- **Salud:** 0 (sin PASSED).
- **Resultado:** FAILED en todos los commits desde `8d11c4c`.
- **Veredicto:** Defecto real (D-6).
- **Por qué:** sección 5, D-6. Falla siempre la aserción del mensaje de "falta 1 acompañante", con el texto "faltan los datos de 2 acompañante(s)".
- **Observaciones de la prueba:** el oráculo usa fragmentos (`"falta"`, `"1 acompañante"`, `"sobra"`) porque el criterio no fija el texto; cuando se corrija, conviene el literal (5.3). La aserción de "sobra" no llega a ejecutarse: E6 muestra que también fallaría.
- **Qué hacer:** reportar D-6; `!sin_passed` cuando se resuelva C-8.
- **¿Se descarta con certeza?** Sí.

#### Caso AC6-004 · Datos de acompañante incompletos o inválidos

- **Salud:** 66. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `tiempo_db_total_s` 0, `memoria_peak_mb` 70, `memoria_final_mb` 85.
- **Resultado:** PASSED en 24 commits desde `8d11c4c`.
- **Veredicto:** Resultado real, salud FP (V, C-4, C-13).
- **Por qué:**
  - Consultas: 23 → 26 (`da01bef`, 3 rechazos) → 38 (`d7a12ff`, +4 × 3) → 41 (`7770bef`).
  - Tiempo de BD: 0,026 → 0,029 s en `d9c19fc` (C-13).
- **Observaciones de la prueba:** cubre nombre vacío, correo vacío y correo inválido, y que el paso 3 no es accesible.
- **Qué hacer:** C-13.
- **¿Se descarta con certeza?** Sí.

#### Caso AC6-005 · Acompañantes duplicados o coincidentes con el solicitante

- **Salud:** 76. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 74, `memoria_final_mb` 85.
- **Resultado:** PASSED en 24 commits desde `8d11c4c`.
- **Veredicto:** Resultado real, salud FP (V, C-4).
- **Por qué:** consultas 23 → 26 (`da01bef`) → 38 (`d7a12ff`) → 41 (`7770bef`), la misma serie que AC6-004 porque hace 3 rechazos del paso 2 y un `GET`. La memoria queda a 8 a 14 KB del mínimo de `9d2b77c`.
- **Observaciones de la prueba:** cubre correo repetido, repetido con otra capitalización y el correo del propio solicitante.
- **Qué hacer:** aceptar los escalones X; C-1.
- **¿Se descarta con certeza?** Sí: sin memoria y sin escalones X queda en 100.

#### Caso AC6-006 · Límite máximo de personas y acompañantes

- **Salud:** 62. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `tiempo_db_total_s` 0, `memoria_peak_mb` 47, `memoria_final_mb` 72.
- **Resultado:** PASSED en 24 commits desde `8d11c4c`.
- **Veredicto:** Resultado real, salud FP (V, C-4, C-13).
- **Por qué:**
  - Consultas: 52 → 54 (`da01bef`) → 74 (`d7a12ff`, +20) → 75 (`63c714a`) → 82 (`7770bef`).
  - Tiempo de BD: 0,041 → 0,044 s en `d9c19fc`.
- **Observaciones de la prueba:** manipula la cantidad de filas (5 en un formulario de 4) y prueba el máximo aceptado. El máximo de 5 depende de ADR-02-04 (Propuesto).
- **Qué hacer:** seguir ADR-02-04; C-13.
- **¿Se descarta con certeza?** Sí para los escalones X y el tiempo; V el resto.

#### Caso AC6-007 · Identificación disponible para el validador

- **Salud:** 69. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 0, `memoria_final_mb` 85.
- **Resultado:** PASSED en 24 commits desde `8d11c4c`.
- **Veredicto:** Resultado real, salud FP (C-4).
- **Por qué:**
  - La Ejecución incluye `/validador/` (US-07).
  - Consultas: 44 → 52 (`d7a12ff`) → 53 (`63c714a`) → 58 (`7770bef`).
  - Memoria pico: 0,732 → 0,867 MB, con +27 KB en `e61af05`, +26 KB en `0190b2b` y +84 KB en `7770bef`.
- **Observaciones de la prueba:** lee los acompañantes en los datos JSON del panel. Correcto, pero mide el panel.
- **Qué hacer:** llevar el `GET` del panel a Verificación (C-4).
- **¿Se descarta con certeza?** Sí, después del cambio.

#### Caso AC6-008 · Robustez ante caracteres especiales o maliciosos

- **Salud:** 58. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `tiempo_db_total_s` 12, `memoria_peak_mb` 0, `memoria_final_mb` 69.
- **Resultado:** PASSED en 24 commits desde `8d11c4c`.
- **Veredicto:** Resultado real, salud FP (C-4, C-13).
- **Por qué:**
  - Mide el resumen, la confirmación y `/validador/`.
  - Consultas: 57 → 59 (`da01bef`) → 71 (`d7a12ff`) → 72 (`63c714a`) → 78 (`7770bef`).
  - Memoria pico: 1,031 → 1,203 MB (+84 KB en `7770bef`).
- **Observaciones de la prueba:** comprueba que el texto llega escapado en los tres lugares que nombra el caso. El panel es parte del oráculo, pero su `GET` puede ir a Verificación.
- **Qué hacer:** C-4 y C-13.
- **¿Se descarta con certeza?** Sí, después del cambio.

### AC7: Calendario de lunes a viernes con vista mensual

AC7-003 se retiró por ADR-G-03 (la exclusividad por área se prueba en US-05 AC6).

#### Caso AC7-001 · Vista mensual por defecto al iniciar la solicitud

- **Salud:** 64. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 1, `memoria_final_mb` 42.
- **Resultado:** PASSED en 43 commits desde `dc057b4`.
- **Veredicto:** Resultado real, salud FP (C-4, C-1).
- **Por qué:**
  - Consultas: 16 → 13 → 15 → 16 → 17 → 18 → 19 → 20, en `78208b6`, `2865189`, `8d11c4c`, `da01bef`, `29a9106`, `d7a12ff` y `7770bef`. Es exactamente el `GET` del paso 1 de E8.
  - Memoria pico: 0,896 → 1,091 MB (+95 KB en `7770bef`).
- **Observaciones de la prueba:** un solo `GET`: es la mejor referencia del costo del calendario.
- **Qué hacer:** C-1. Si se aceptan los escalones X, solo queda el +1 de `d7a12ff` (área del asistente, V).
- **¿Se descarta con certeza?** Sí (E8 coincide en los 8 valores).

#### Caso AC7-002 · Calendario restringido a días hábiles

- **Salud:** 0 (sin PASSED).
- **Resultado:** FAILED en todos los commits desde `dc057b4`.
- **Veredicto:** Defecto real (D-5).
- **Por qué:** falla siempre la aserción de los encabezados; el cambio de `'LUN'` a `'Lun'` en `0190b2b` es de formato (7.2) y no cambia el fallo.
- **Observaciones de la prueba:** valida un `Bloque` con `full_clean()` dentro de Ejecución: es una regla de modelo, no del calendario, y su costo se mide. Como la primera aserción falla, las otras dos comprobaciones no se ven en el CSV; E4 muestra que se cumplen.
- **Qué hacer:** reportar D-5; separar las comprobaciones o ponerles mensaje (5.3); llevar el `full_clean` a Verificación o a un caso de US-04.
- **¿Se descarta con certeza?** Sí que hay columnas de fin de semana. Su peso depende de cómo lea el equipo "de lunes a viernes".

#### Caso AC7-004 · Navegación entre meses dentro de los límites permitidos

- **Salud:** 0 (sin PASSED).
- **Resultado:** FAILED en todos los commits desde `dc057b4`.
- **Veredicto:** Defecto real (D-2).
- **Por qué:** desde el primer commit colectado falla `AssertionError: month=13`; la causa (`calendar.monthrange` sin validar) no cambió en 43 commits.
- **Observaciones de la prueba:** usa `client.raise_request_exception = False` para ver el `500` como respuesta, que es lo correcto. Como recorre los parámetros en un diccionario, solo informa el primero que falla: `month=0` también da `500` (E3).
- **Qué hacer:** reportar D-2, incluido el calendario público; `!sin_passed` cuando se resuelva C-8.
- **¿Se descarta con certeza?** Sí.

#### Caso AC7-005 · Bloques del día seleccionado y su estado

- **Salud:** 60. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 0, `memoria_final_mb` 0.
- **Resultado:** PASSED en 14 commits desde `d7a12ff`. De `8d11c4c` a `561bba1` falla porque la tarjeta decía "Ya solicitaste este bloque · Pendiente" en vez de "Respuesta pendiente": es un cambio de texto (7.2); antes, C-7.
- **Veredicto:** Resultado real, salud FP (C-4, C-1).
- **Por qué:**
  - Consultas: 7 → 8 en `7770bef`, el `prefetch_related("areas")` que mide E8.
  - Memoria pico: 0,475 → 0,559 MB (+80 KB en `7770bef`).
- **Observaciones de la prueba:** literales de horario y estado, y omisión de los bloques reservados o bloqueados.
- **Qué hacer:** C-1.
- **¿Se descarta con certeza?** Sí: el único salto es X y E8 lo reproduce.

#### Caso AC7-006 · Semántica y accesibilidad del calendario

- **Salud:** 65. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 0, `memoria_final_mb` 47.
- **Resultado:** PASSED en 43 commits desde `dc057b4`.
- **Veredicto:** Resultado real, salud FP (C-4, C-1).
- **Por qué:**
  - Consultas: 19 → 16 (`78208b6`) → 18 (`2865189`) → 19 (`8d11c4c`) → 20 (`da01bef`) → 21 (`29a9106`) → 22 (`d7a12ff`) → 23 (`7770bef`), 3 más que AC7-001 con las mismas 17 lecturas (1 escritura y 2 marcadores de transacción más).
  - Memoria pico: 0,921 → 1,118 MB.
- **Observaciones de la prueba:** algunas aserciones son débiles: que la lista de encabezados no esté vacía, o que haya algún enlace. Pasaría con encabezados sin `scope` o con columnas de fin de semana (D-5). No llega a falso positivo, porque comprueba los controles con su etiqueta, pero no ejerce el teclado ni el lector de pantalla (ADR-G-13).
- **Qué hacer:** C-1; afirmar los encabezados exactos y su asociación con las celdas, o anotar en las Notas el alcance limitado.
- **¿Se descarta con certeza?** La salud, sí. La cobertura de accesibilidad, no con pytest.

### AC8: Solicitud de un mismo horario en un rango de tiempo

Los 8 casos están en `skip` ("Pendiente de implementación") desde `dc057b4` y no tienen ninguna fila FAILED: la funcionalidad no existe (7.3, punto 4). Sus reglas las fija ADR-02-02 (aceptada) y sus literales los escribirá quien implemente (ADR-G-14). Todos tienen salud 0 por C-8.

#### Caso AC8-001 · Solicitud de un mismo horario en un rango válido

- **Salud:** 0 (sin PASSED, C-8).
- **Resultado:** SKIPPED en los 43 commits desde `dc057b4`.
- **Veredicto:** No implementado.
- **Por qué:** es el flujo principal de AC8: un bloque en un rango de dos semanas. ADR-02-02 fija que se registra una solicitud por fecha, no una con varias fechas.
- **Observaciones de la prueba:** como el registro es por fecha, el oráculo debe contar solicitudes y no bloques. Así está escrito.
- **Qué hacer:** `sin_passed` cuando se resuelva C-8; escribir los literales al implementar.
- **¿Se descarta con certeza?** Sí.

#### Caso AC8-002 · Rango con fecha de término anterior a la de inicio

- **Salud:** 0 (sin PASSED, C-8).
- **Resultado:** SKIPPED en los 43 commits desde `dc057b4`.
- **Veredicto:** No implementado.
- **Por qué:** cubre el rango invertido; sin formulario de rango no hay qué enviar.
- **Observaciones de la prueba:** el oráculo dice que no se registra nada, sin el texto del error, como pide ADR-G-14.
- **Qué hacer:** `sin_passed`; literal del error al implementar.
- **¿Se descarta con certeza?** Sí.

#### Caso AC8-003 · Rango fuera del período permitido

- **Salud:** 0 (sin PASSED, C-8).
- **Resultado:** SKIPPED en los 43 commits desde `dc057b4`.
- **Veredicto:** No implementado.
- **Por qué:** el borde lo da `obtener_limites_reserva`, que ya existe; lo que falta es el rango.
- **Observaciones de la prueba:** depende de la fecha del día (C-14), igual que AC9-005: conviene fijar el reloj al implementarlo.
- **Qué hacer:** `sin_passed`; fijar el reloj.
- **¿Se descarta con certeza?** Sí.

#### Caso AC8-004 · Rango con fechas en que el horario no está disponible

- **Salud:** 0 (sin PASSED, C-8).
- **Resultado:** SKIPPED en los 43 commits desde `dc057b4`.
- **Veredicto:** No implementado.
- **Por qué:** ADR-02-02 decidió mostrar el detalle por fecha y registrar las libres solo si el solicitante confirma; el caso ya incluye la confirmación.
- **Observaciones de la prueba:** mezcla tres motivos (reservado, bloqueado, fuera de jornada). Si falla, conviene que cada aserción tenga mensaje para saber cuál (5.3).
- **Qué hacer:** `sin_passed`; mensajes en las aserciones.
- **¿Se descarta con certeza?** Sí.

#### Caso AC8-005 · Rango de un solo día

- **Salud:** 0 (sin PASSED, C-8).
- **Resultado:** SKIPPED en los 43 commits desde `dc057b4`.
- **Veredicto:** No implementado.
- **Por qué:** el rango de inicio igual a término debe equivaler a una solicitud simple; no hay pantalla de rango.
- **Observaciones de la prueba:** el oráculo compara con el resultado del asistente normal, lo que evita duplicar literales.
- **Qué hacer:** `sin_passed`.
- **¿Se descarta con certeza?** Sí.

#### Caso AC8-006 · Rango que abarca varias semanas o meses

- **Salud:** 0 (sin PASSED, C-8).
- **Resultado:** SKIPPED en los 43 commits desde `dc057b4`.
- **Veredicto:** No implementado.
- **Por qué:** ADR-02-02 fija que el rango genera solo fechas hábiles; el caso cruza fines de semana y un cambio de mes.
- **Observaciones de la prueba:** el cambio de mes depende de la fecha base (C-14): según el día de ejecución, el rango podría no cruzar de mes. Conviene construir el rango desde el último lunes del mes.
- **Qué hacer:** `sin_passed`; fijar el rango.
- **¿Se descarta con certeza?** Sí.

#### Caso AC8-007 · Atomicidad y no duplicidad de la solicitud por rango

- **Salud:** 0 (sin PASSED, C-8).
- **Resultado:** SKIPPED en los 43 commits desde `dc057b4`.
- **Veredicto:** No implementado.
- **Por qué:** pide que un fallo en una fecha no deje solicitudes parciales y que el reenvío no duplique; ADR-02-02 lo fija.
- **Observaciones de la prueba:** el reenvío "dos veces" es en secuencia; si el equipo quiere el choque real, debe seguir ADR-G-12 como AC5-007.
- **Qué hacer:** `sin_passed`; decidir si necesita una variante con hilos.
- **¿Se descarta con certeza?** Sí.

#### Caso AC8-008 · Datos de la actividad comunes a todo el rango

- **Salud:** 0 (sin PASSED, C-8).
- **Resultado:** SKIPPED en los 43 commits desde `dc057b4`.
- **Veredicto:** No implementado.
- **Por qué:** pide que área, motivo, requerimientos y personas sean iguales en todas las fechas.
- **Observaciones de la prueba:** incluye requerimientos: mientras D-1 siga abierto, al implementarlo se repetirá el riesgo de AC3-002 (un `POST` con un campo que el formulario no tiene).
- **Qué hacer:** `sin_passed`; resolver D-1 antes de implementarlo.
- **¿Se descarta con certeza?** Sí.

### AC9: Selección restringida a días con bloques disponibles

#### Caso AC9-001 · Día con bloques disponibles seleccionable

- **Salud:** 64. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 0, `memoria_final_mb` 39.
- **Resultado:** PASSED en 14 commits desde `d7a12ff`. De `dc057b4` a `561bba1` falla porque el enlace `hx-get` no llevaba `&paso=1`, que llegó en `d7a12ff` (cambio de comportamiento, 7.2).
- **Veredicto:** Resultado real, salud FP (C-4, C-1).
- **Por qué:**
  - Consultas: 27 → 29 en `7770bef` (calendario y bloques del día, +1 cada uno).
  - Memoria pico: 1,147 → 1,103 MB en `9d2b77c` → 1,276 MB en `7770bef`.
- **Observaciones de la prueba:** sigue el enlace de la celda, como lo haría el navegador. Correcto.
- **Qué hacer:** C-1.
- **¿Se descarta con certeza?** Sí.

#### Caso AC9-002 · Día sin jornada configurada

- **Salud:** 65. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 0, `memoria_final_mb` 45.
- **Resultado:** PASSED en 24 commits desde `8d11c4c`.
- **Veredicto:** Resultado real, salud FP (C-4, C-1).
- **Por qué:**
  - Consultas: 29 → 31 (`da01bef`) → 33 (`29a9106`) → 35 (`d7a12ff`) → 37 (`7770bef`): +1 por cada uno de sus 2 calendarios, como E8.
  - Memoria pico: 0,991 → 1,198 MB.
- **Observaciones de la prueba:** desactiva los bloques del martes en el Setup y los restaura en el Teardown.
- **Qué hacer:** C-1.
- **¿Se descarta con certeza?** Sí.

#### Caso AC9-003 · Día con todos sus bloques reservados

- **Salud:** 70. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 0.
- **Resultado:** PASSED en 24 commits desde `8d11c4c`.
- **Veredicto:** Resultado real, salud FP (C-4, C-1).
- **Por qué:** consultas 29 → 37, con los mismos 4 escalones que AC9-002, porque también abre 2 calendarios. Memoria pico: 0,987 → 1,201 MB, sobre todo en `7770bef` (+144 KB).
- **Observaciones de la prueba:** distingue aceptadas (no seleccionable) de pendientes de otros (seleccionable), como fija ADR-02-05.
- **Qué hacer:** C-1.
- **¿Se descarta con certeza?** Sí.

#### Caso AC9-004 · Día bloqueado por la Oficina

- **Salud:** 64. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 0, `memoria_final_mb` 36.
- **Resultado:** PASSED en 24 commits desde `8d11c4c`.
- **Veredicto:** Resultado real, salud FP (C-4, C-1).
- **Por qué:**
  - Consultas: 36 → 38 → 40 → 43 (`d7a12ff`, +3) → 46 (`7770bef`).
  - Memoria pico: 1,211 → 1,561 MB (+243 KB en `7770bef`).
- **Observaciones de la prueba:** cubre el bloqueo completo y el parcial que deja un bloque libre.
- **Qué hacer:** C-1.
- **¿Se descarta con certeza?** Sí.

#### Caso AC9-005 · Días fuera del período permitido

- **Salud:** 43. Bajo 100: `duracion_ejecucion` 0, `consultas_db` 0, `consultas_lectura` 0, `tiempo_db_total_s` 0, `memoria_peak_mb` 0, `memoria_final_mb` 30.
- **Resultado:** PASSED en 43 commits desde `dc057b4`.
- **Veredicto:** Resultado real, salud FP (C-4, C-11, C-13, C-1).
- **Por qué:**
  - Abre 4 calendarios, así que cada escalón de E8 aparece multiplicado por 4: consultas 56 → 44 (`78208b6`, −12) → 52 (`2865189`, +8) → 56 (`8d11c4c`) → 60 (`da01bef`) → 64 (`29a9106`) → 68 (`d7a12ff`) → 72 (`7770bef`).
  - Duración: 0,089 → 0,136 s, con escalones en `2865189`, `da01bef`, `d7a12ff` y `7770bef`.
  - Tiempo de BD: 0,032 → 0,042 s en `d9c19fc` (C-13).
  - Memoria pico: 1,343 → 1,821 MB (+312 KB en `7770bef`).
- **Observaciones de la prueba:**
  - Guarda `Parametros` en Ejecución para mover el corte semanal (C-11).
  - Depende de la fecha del día (C-14).
  - Es el test con más peso de C-4 por la cantidad de calendarios.
- **Qué hacer:** separar los dos escenarios (antes y después del corte) con la preparación en Setup; fijar el reloj; C-1 y C-13.
- **¿Se descarta con certeza?** Sí para las consultas: son 4 veces los escalones de E8. Sin memoria ni escalones X queda en 50, por la duración (X real) y el tiempo de BD (C-13).

#### Caso AC9-006 · Día cuyos bloques libres ya fueron pedidos por el mismo usuario

- **Salud:** 0 (sin PASSED).
- **Resultado:** FAILED en todos los commits desde `8d11c4c`.
- **Veredicto:** Defecto real (D-3).
- **Por qué:** sección 5, D-3. Las dos primeras aserciones (6 tarjetas, todas deshabilitadas) se cumplen; falla siempre la de la celda.
- **Observaciones de la prueba:** crea la solicitud previa con `_solicitud_directa`, que es Setup legítimo. La aserción combinada (`celda is not None and not seleccionable`) no dice cuál de las dos falla: conviene un mensaje.
- **Qué hacer:** reportar D-3; `!sin_passed` cuando se resuelva C-8; mensaje en la aserción.
- **¿Se descarta con certeza?** Sí.

#### Caso AC9-007 · Cambios de jornada reflejados en la selección

- **Salud:** 44. Bajo 100: `duracion_ejecucion` 0, `consultas_db` 0, `consultas_lectura` 0, `tiempo_db_total_s` 0, `memoria_peak_mb` 0, `memoria_final_mb` 37.
- **Resultado:** PASSED en 24 commits desde `8d11c4c`.
- **Veredicto:** Resultado real, salud FP (C-4, C-1, C-13).
- **Por qué:**
  - Consultas: 36 → 38 → 40 → 43 → 49 (`7770bef`, +6: dos calendarios y bloques del día, con bloques fechados que también cargan sus áreas).
  - Duración: 0,074 → 0,0975 s (+11 ms en `7770bef`).
  - Memoria pico: 1,146 → 1,438 MB (+204 KB en `7770bef`).
- **Observaciones de la prueba:** prepara bloques fechados y desactivados en Setup; usa el campo `fecha`, así que no puede pasar antes de `8d11c4c` aunque se corrija la ayuda (anacronismo inevitable, 5.4).
- **Qué hacer:** C-1 y C-13.
- **¿Se descarta con certeza?** Sí.

#### Caso AC9-008 · Rechazo en servidor de fechas no seleccionables

- **Salud:** 43. Bajo 100: `duracion_ejecucion` 0, `consultas_db` 0, `consultas_lectura` 0, `tiempo_db_total_s` 0, `memoria_peak_mb` 0, `memoria_final_mb` 34.
- **Resultado:** PASSED en 24 commits desde `8d11c4c`.
- **Veredicto:** Resultado real, salud FP (C-4, C-1, C-13).
- **Por qué:**
  - Consultas: 103 → 108 (`da01bef`) → 113 (`29a9106`) → 128 (`d7a12ff`, +15) → 139 (`7770bef`, +11).
  - Tiempo de BD: 0,053 → 0,071 s en `d9c19fc`, con el mismo código: es el máximo de C-13.
  - Memoria pico: 1,507 → 2,162 MB en `7770bef` (+656 KB).
- **Observaciones de la prueba:** cubre fin de semana, fecha pasada, fuera de período, sin bloques y formato inválido, en la consulta de bloques y en el paso 1. 107 de 139 consultas son duplicadas entre peticiones (C-12).
- **Qué hacer:** C-1 y C-13.
- **¿Se descarta con certeza?** Sí.

### AC10: Términos y condiciones de uso

#### Caso AC10-001 · Visualización de los términos y condiciones

- **Salud:** 77. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 84, `memoria_final_mb` 88.
- **Resultado:** PASSED en 24 commits desde `8d11c4c`.
- **Veredicto:** Resultado real, salud FP (C-4, C-2).
- **Por qué:** consultas 7 → 8 (`da01bef`) → 12 (`d7a12ff`) → 13 (`7770bef`), exactamente el `GET` del paso 3 de E8. Si se quitan los escalones X, el valor final coincide con la mediana y la métrica vuelve a 100 (C-2).
- **Observaciones de la prueba:** el botón deshabilitado se comprueba por el atributo de Alpine (`:disabled="!acepta"`), no por el comportamiento en el navegador (ADR-G-13).
- **Qué hacer:** aceptar los escalones X; prueba de navegador según ADR-G-13.
- **¿Se descarta con certeza?** La salud, sí. El comportamiento del botón, no con pytest.

#### Caso AC10-002 · Envío sin aceptar los términos

- **Salud:** 78. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 91, `memoria_final_mb` 89.
- **Resultado:** PASSED en 24 commits desde `8d11c4c`.
- **Veredicto:** Resultado real, salud FP (C-4, C-2).
- **Por qué:** el `POST` sin la casilla vuelve a mostrar el paso 3 y cuesta lo mismo que su `GET`: 7 → 8 → 12 → 13 en los mismos commits que AC10-001. La memoria está a 4 a 6 KB del mínimo de `9d2b77c`.
- **Observaciones de la prueba:** omite el campo `acepta_terminos`, que es lo que manda el navegador con la casilla desmarcada. Los valores manipulados son AC10-004.
- **Qué hacer:** aceptar los escalones X.
- **¿Se descarta con certeza?** Sí.

#### Caso AC10-003 · Envío con los términos aceptados

- **Salud:** 60. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 0, `memoria_final_mb` 0.
- **Resultado:** PASSED en 24 commits desde `8d11c4c`.
- **Veredicto:** Resultado real, salud FP (V, R-1, C-1).
- **Por qué:** consultas 28 → 36 (`d7a12ff`) → 37 (`63c714a`) → 41 (`7770bef`), los 4 valores de E8. Memoria final 0,065 → 0,081 MB con tolerancia 0.
- **Observaciones de la prueba:** envía `acepta_terminos=1`, el valor real de la casilla. Comparte Ejecución y series con AC5-001.
- **Qué hacer:** R-1; C-1.
- **¿Se descarta con certeza?** El +4 de `7770bef`, sí; el resto es costo de US-02.

#### Caso AC10-004 · Interpretación estricta de la aceptación

- **Salud:** 0 (sin PASSED).
- **Resultado:** FAILED en todos los commits desde `8d11c4c`.
- **Veredicto:** Defecto real (D-4).
- **Por qué:** sección 5, D-4. Falla siempre la aserción del valor `'0'`, el primero manipulado después de `""`.
- **Observaciones de la prueba:** prepara el asistente 3 veces dentro de Ejecución (C-11). Al terminar el primer caso aceptado, el `'false'` se prueba sobre un asistente ya reiniciado, lo que es correcto porque cada caso usa otro bloque.
- **Qué hacer:** reportar D-4; `!sin_passed` cuando se resuelva C-8; mover la preparación al Setup con un cliente por valor.
- **¿Se descarta con certeza?** Sí.

#### Caso AC10-005 · Términos actualizados por administración

- **Salud:** 77. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 81, `memoria_final_mb` 86.
- **Resultado:** PASSED en 24 commits desde `8d11c4c`.
- **Veredicto:** Resultado real, salud FP (C-4, C-11).
- **Por qué:** consultas 8 → 9 (`da01bef`) → 13 (`d7a12ff`) → 14 (`7770bef`): el `GET` del paso 3 más la escritura de `Parametros`, que se mide porque se guarda en Ejecución (C-11).
- **Observaciones de la prueba:** el cambio de los términos lo hace el test con `parametros.save()`, no la pantalla de US-04 AC5. Es aceptable, pero el guardado es Setup.
- **Qué hacer:** llevar el `save()` al Setup (C-11).
- **¿Se descarta con certeza?** Sí.

#### Caso AC10-007 · Evidencia de la aceptación de los términos

- **Salud:** 0 (sin PASSED, C-8).
- **Resultado:** SKIPPED en los 43 commits desde `dc057b4`.
- **Veredicto:** No implementado.
- **Por qué:** ADR-G-08 (aceptada) eligió la evidencia (a): guardar la fecha de aceptación y la versión de los términos. El modelo todavía no tiene esos campos.
- **Observaciones de la prueba:** ADR-G-08 sigue nombrando "US-02 AC10-006 (hoy falla)", pero ese caso se retiró en `5027214`; la ADR quedó desactualizada.
- **Qué hacer:** `sin_passed`; actualizar ADR-G-08; al implementar, cubrir también D-4 (que un `"false"` no quede como aceptación con fecha).
- **¿Se descarta con certeza?** Sí.

---

## 7. Salud global recalculada

Calculada con la reimplementación M1 sobre el mismo CSV:

| Escenario | Tests | Salud global |
| --- | --- | --- |
| Informe de la herramienta (todos, sin excluir nada) | 66 | 48,6 (informe: 49) |
| Regla del protocolo: excluir los 9 no implementados (`sin_passed`) y dejar los 8 defectos en 0 (`!sin_passed`) | 57 | **56,3** |
| Solo los tests con algún PASSED (antigua exclusión de todos los `sin_passed`) | 49 | 65,4 |
| Regla del protocolo, sin las métricas de memoria (C-1) | 57 | 62,1 |
| Regla del protocolo, sin memoria y sin los escalones de consultas de los commits X medidos en E8 (`78208b6`, `2865189`, `8d11c4c`, `da01bef`, `29a9106`, `7770bef`) | 57 | **72,1** |
| Los 49 tests con PASSED, mismo escenario | 49 | 83,9 |
| Variante: además sin el escalón de `63c714a` (si se trata como X) | 57 / 49 | 78,7 / 91,6 |

Tests de los 49 que quedan bajo 100 en el escenario de 83,9:

| Test | Salud | Causa restante |
| --- | --- | --- |
| AC3-002, AC5-002, AC6-001, AC6-006 | 63 | `d7a12ff` y `63c714a` (V; parte R-1) y tiempo de BD (C-13) |
| AC6-008 | 64 | Como el anterior |
| AC3-003 | 65 | `d7a12ff` y `63c714a`, y duración en `7770bef` |
| AC4-002 | 57 | `d7a12ff` y `63c714a`, duración y tiempo de BD |
| AC3-009, AC5-001, AC5-003, AC5-004, AC5-005, AC6-002, AC6-007, AC10-003 | 75 | +1 de `63c714a` (V) sobre la mediana |
| AC3-004, AC7-001, AC7-006 | 75 | +1 de `d7a12ff` en el `GET` del paso 1 (área del asistente, V) |
| AC9-005 | 50 | `d7a12ff` (V), duración (X real) y tiempo de BD (C-13) |
| AC3-008, AC3-012, AC9-007, AC9-008 | 75 | Duración en `7770bef` (X real) y tiempo de BD (C-13) |
| AC3-011 | 81 | Duración en `7770bef` y tiempo de BD |
| AC5-006 | 78 | Duración en `7770bef` y tiempo de BD |
| AC3-005, AC3-007, AC4-004, AC4-006, AC6-004 | 88 | Tiempo de BD (C-13) |

Con C-13 corregido y aceptando `d7a12ff` y `63c714a` como línea base (V), la previsión es que casi todos lleguen a 100. Lo único propio de US-02 que seguiría visible es R-1, y es correcto que se vea.

---

## 8. Recomendaciones ordenadas

| N.º | Qué | Dónde | Resuelve | Prioridad |
| --- | --- | --- | --- | --- |
| 1 | Reportar D-1: dibujar `observaciones` en el paso 2 con sus errores y agregarlo a la ficha del resumen | Desarrollo, `solicitar.html` | AC3-001, AC3-006, AC3-010; riesgo de AC3-002 y AC8-008 | Alta |
| 2 | Decidir si `sin_passed` vuelve a excluir o si se cambia el protocolo | Equipo, `qa-metricas` o protocolo | C-8 | Alta para la lectura del informe |
| 3 | Que `conftest.py` conserve el historial si el CSV tiene columnas extra | `src/conftest.py` | C-10 | Alta (riesgo de pérdida de datos) |
| 4 | Piso de tolerancia de memoria ≥ 8 KB, memoria en 5 repeticiones, control vacío y `min_especial` fuera de memoria | `qa-metricas`, runner | C-1 | Alta |
| 5 | Reportar D-4: aceptar solo el valor de la casilla (`== "1"`) o un `BooleanField` de formulario | Desarrollo, `views.py`, línea 541 | AC10-004 | Media |
| 6 | Reportar D-2: validar mes (1 a 12) y año antes de `monthrange`, en el asistente y en el calendario público | Desarrollo, `calendar.py`, línea 104 | AC7-004 | Media |
| 7 | Reportar D-3: pasar el usuario a `obtener_dias_con_disponibilidad` y descontar sus pendientes | Desarrollo, `services.py`, línea 90 | AC9-006 | Media |
| 8 | Quitar el anacronismo de la ayuda `bloque` (y `bloques_del_dia`): usar `fecha__isnull` solo si el campo existe | `src/utiles_pruebas.py` | C-7 (35 tests, 19 commits) | Media |
| 9 | Piso de `tiempo_db_total_s` de 20 ms o relativo | `qa-metricas` | C-13 | Media |
| 10 | Tolerancia mínima en conteos y comparación con el commit anterior | `qa-metricas` | C-2 | Media |
| 11 | Llevar a Verificación los `GET` del panel del validador y del historial | AC3-009, AC5-003, AC6-007, AC6-008 | C-4 | Media |
| 12 | Verificar el campo de requerimientos antes de enviarlo, o anotar el envío directo | AC3-002 | Posible FP del resultado | Media |
| 13 | Preparación al Setup y peticiones fuera de Verificación | AC10-004, AC9-005, AC10-005, AC3-011 | C-11 | Baja |
| 14 | Reportar D-5 y separar las comprobaciones del test | Desarrollo, `calendar.py`; AC7-002 | AC7-002 | Baja |
| 15 | Reportar D-6 y escribir el literal en el caso cuando se corrija | Desarrollo, `services.py`; AC6-003 | AC6-003 | Baja |
| 16 | Reportar R-1: revisar el horario una vez en el envío (no en la vista ni dos veces en `SolicitudBloque`) | Desarrollo, `views.py`, `services.py`, `models.py` | R-1 | Baja |
| 17 | Comentar en el código que el bloqueo de `63c714a` protege AC5-007 y actualizar ADR-G-12 | `services.py`, `adr-general.md` | H-1 | Baja |
| 18 | Quitar de ADR-G-08 la referencia a AC10-006 | `adr-general.md` | Documental | Baja |
| 19 | Fijar el reloj en las pruebas que dependen del período | AC7-002, AC7-004, AC9-005, AC8-003, AC8-006 | C-14 | Baja |
| 20 | Mensajes en las aserciones combinadas | AC3-006, AC9-006, AC7-002, AC7-004, AC8-004 | Lectura del CSV (5.3) | Baja |
| 21 | Afirmar encabezados exactos y su asociación con las celdas | AC7-006 | Oráculo débil | Baja |
| 22 | Etiquetas según 5.5 y 7.3, y confirmar el `sin_db` de AC5-007 | `.md` de la historia | C-9 | Baja |
| 23 | Fecha del commit en el informe y filas copiadas fuera de σ | `qa-metricas` | C-5, C-6 | Baja |

---

## 9. Referencias

- Protocolo QA (`docs/tests/protocolo-qa.md`):
  - 4.2 (etiquetas), 5.3 (oráculos; menciona el oráculo de AC6-003), 5.4 (historial y ayudas), 5.5 (casos sin implementar);
  - 6.3 (cuidados), 6.4 (cálculo de salud);
  - 7.1 a 7.4 (auditoría, falsos positivos conocidos, `sin_passed`, reproducción);
  - 9.1 (prioridades; usa como ejemplos US-02 AC3-001, AC7-004 y R-1).
- Decisiones de US-02 (`docs/adr/adr-us-02-solicitud-de-reserva.md`):
  - ADR-02-01: no hay AC2 (aplicada).
  - ADR-02-02: solicitud por rango. Casos AC8-001 a AC8-008.
  - ADR-02-03: motivo hasta 300 y requerimientos hasta 500. Casos AC3-005 y AC3-006.
  - ADR-02-04: personas en sala (propuesta). Casos AC3-007 y AC6-001 a AC6-006.
  - ADR-02-05: qué es un día con bloques disponibles. Casos AC9-003 y AC9-006.
- Decisiones generales (`docs/adr/adr-general.md`):
  - ADR-G-03: exclusividad por área en US-05 AC6; retiro de AC4-007 y AC7-003.
  - ADR-G-08: términos vacíos y evidencia de aceptación. Caso AC10-007; referencia desactualizada a AC10-006.
  - ADR-G-11: prioridad del área. Caso AC3-009.
  - ADR-G-12: concurrencia; AC5-007 es el caso con hilos. Texto desactualizado desde `63c714a` (H-1).
  - ADR-G-13: pruebas en el navegador. Casos AC7-006 y AC10-001.
  - ADR-G-14: literales de funciones no implementadas. Casos AC8.
  - ADR-G-04, ADR-G-06 y ADR-G-07 (límites y parámetros): revisadas; hoy no afectan casos vigentes de US-02.
- Commits de `main` citados:
  - `e940d8f` (inicio), `fb76168` (#22), `f6ba198` (#19), `27d62e3` (#37), `dc057b4` (#23), `b7b9a84` (#25), `78208b6` (#27);
  - `09db5d1` (#34), `94b675a` (#41), `2865189` (#42), `0036d3b` ("Primer borrador"), `8d11c4c` (#43), `da01bef` (#44), `29a9106` (#45);
  - `48375c8` (#46), `b906a21` (#47), `e61af05` (#49), `2aa7fc9` (#51), `be6edc7` (#52), `561bba1` (#53), `d7a12ff` (#54);
  - `0190b2b` (#55), `725d165` (#56), `9d2b77c` (#57), `fe9d8f1` (#58), `50acfac` (#59), `63c714a` (#60), `287be7d` (#61);
  - `eed76db` (#64), `7770bef` (#65), `d9c19fc` (#66).
- Commit de la rama `fix/casos-prueba` citado: `5027214` (aplicar las decisiones de los ADR a criterios y casos; retiró AC10-006).
- Herramienta: `qa-metricas`, `src/domain.js` (`scoreMetric`, `toleranciaRuido`); commit `c7d06e8` (quita la exclusión de `sin_passed`).
