# Conclusiones del cruce: informe US-03 (d9c19fc) frente a casos y pruebas

| Dato | Valor |
| --- | --- |
| Fecha del análisis | 2026-12-19 |
| Rama | `fix/casos-prueba` (sobre `main` en `d9c19fc`) |
| Informe analizado | `docs/tests/informe_us-03_d9c19fc.md` (20 tests, 62 commits, salud global 67/100, 0 omitidos) |
| Datos crudos | `docs/tests/1-us-03.csv` (5 137 líneas, 20 columnas) |
| Casos documentados | `docs/tests/us-03-notificacion-para-confirmar-la-reserva.md` |
| Implementación de las pruebas | `src/solicitudes/tests/test_confirmacion_de_reserva.py` |
| Código revisado (solo lectura) | `src/solicitudes/services.py` (`recordar_confirmaciones`, `confirmar_solicitud`, `cancelar_solicitud`), `src/solicitudes/models.py` (`por_confirmar`, `inasistencias`, `puede_confirmarse`, `confirmar_hasta`, `puede_cancelarse`), `src/solicitudes/views.py` (`confirmar`, `cancelar`), `src/solicitudes/management/commands/recordar_confirmaciones.py`, `src/notificaciones/services.py` (`avisar`), `src/notificaciones/templates/notificaciones/recordatorio.txt`, `src/solicitudes/templates/solicitudes/` (`confirmar.html`, `cancelar.html`, `_base.html`), `src/templates/_banda.html`, `docker-compose.yml` (contenedor `tareas`), `src/conftest.py`, `src/utiles_pruebas.py` |
| Motor de salud revisado | repositorio `qa-metricas`, `src/domain.js` (`scoreMetric`, `toleranciaRuido`, `aplicarAlcanceMetricas`) y `features/runner/pytest_history_oev.sh` (orden fijo y `QA_MEMORIA`) |
| Plantilla de método | `docs/informe_us-01_d9c19fc_conclusiones.md` |

Este documento es la única salida del análisis. No modifica el `.md` de la historia, el `.py`, el CSV ni el informe de la herramienta. Por eso no usa el formato de los documentos de pruebas: lo que aquí se propone cambiar en esos archivos queda como recomendación.

Supuestos tomados sin consultar (decisiones razonables, anotadas para que se puedan corregir):

- **S-1.** Los 5 tests que fallan se clasifican como **Defecto real** y no como "No implementado". Están activos, no en `skip`, y fallan siempre en la misma aserción del oráculo (protocolo 7.3, paso 3), aunque tres de ellos fallan porque una decisión aceptada (ADR-03-01, ADR-03-02) aún no llega al código.
- **S-2.** El motivo dentro del resumen del correo (AC3-001) se toma como exigido. Lo piden la descripción del caso y el paso 3 de CU-05, aunque el texto de AC3 solo dice "un resumen de la reserva". Su peso depende de esa lectura (D-4).
- **S-3.** La prioridad de D-3 (correo sin botones) se fija en Media y no en Alta, porque las dos acciones se pueden hacer desde los enlaces del correo actual. Si el equipo considera el formato de botones parte del flujo principal, sube a Alta.
- **S-4.** Las cifras de memoria en KB se calculan como MB × 1024 y se redondean al entero.

## Contenido

1. Cómo leer este informe
2. Resumen
3. Método y pruebas realizadas
4. Causas transversales (C-1 a C-13)
5. Defectos reales (D-1 a D-4) y observaciones reales menores
6. Análisis test por test
7. Salud global recalculada
8. Recomendaciones ordenadas
9. Referencias

---

## 1. Cómo leer este informe

Cada test se juzga en dos niveles, porque pueden ser falsos por separado:

- **Resultado** (PASSED, FAILED o SKIPPED): ¿el test pasa o falla por la razón que dice probar? Un **falso positivo del resultado** es un test que pasa aunque el criterio no se cumple, o que falla por algo que no es un defecto.
- **Salud** (las métricas del informe): ¿la baja de salud refleja un cambio real del código de US-03? Un **falso positivo de salud** es una métrica baja que no se debe a US-03: un artefacto de la herramienta, código de otra historia medido dentro del test, ruido de medición.

Veredictos usados:

| Veredicto | Significado |
| --- | --- |
| **Sano** | Resultado real y salud real (100 o casi). |
| **Resultado real, salud FP** | El test prueba lo que dice, pero la salud baja por causas ajenas a US-03. |
| **Defecto real** | El test falla y el defecto se confirmó por una segunda vía (protocolo 7.4). |
| **No implementado** | Test en `skip` en todos los commits: la funcionalidad no existe. Su 0 no es un defecto. En US-03 no hay ninguno. |
| **Posible FP del resultado** | El test pasa, pero su oráculo es débil o contradice el criterio vigente. |

Las causas que se repiten en muchos tests se explican una vez en la sección 4 (C-n) y cada test las cita. Los códigos R, X, V y FP son los del protocolo QA, sección 7.1. Los números C-1 a C-12 tienen el mismo significado que en el informe de US-01, para poder cruzarlos; C-13 es nueva.

---

## 2. Resumen

1. **De los 20 tests, 5 fallan por defectos reales y 15 pasan. No hay ninguno en `skip`.** Los 5 fallos se confirmaron fuera de pytest y el oráculo de cada uno se validó contra una implementación de referencia:
   - **D-1 (Alta):** la tarea cuenta los días corridos, no los hábiles. La reserva del lunes se recuerda el sábado a medianoche, con plazo para confirmar hasta el domingo. Si no confirma, cuenta como inasistencia. Fallan AC1-001, AC1-002 y AC1-006.
   - **D-3 (Media):** el correo es de texto plano, sin versión HTML ni botones «Confirmar asistencia» y «Cancelar reserva» (ADR-03-02). Falla AC3-002.
   - **D-4 (Baja):** el resumen del correo no incluye el motivo de la reserva. Falla AC3-001.
2. **Hay un cuarto defecto que ningún test detecta hoy, D-2 (Baja):** la tarea envía avisos a cualquier hora, también de madrugada. ADR-03-01 fija "desde las 08:00". La aserción de las 07:59 de AC1-002 no puede fallar con el código actual: ninguna reserva de su Setup queda a 2 días corridos del jueves. Se volverá útil cuando se corrija D-1 (E15).
3. **Ninguna de las bajas de salud de los 15 tests que pasan se debe a una regresión del código de US-03.** Se explican por:
   - la tolerancia de memoria, de 0 a 2,7 KB, más estrecha que el ruido y que la propia resolución del CSV, que es de 1 KB (C-1). Afecta a 12 tests;
   - una muestra real en `725d165`, un commit que no cambia código, que bajó 7 KB y que, promediada con la fila copiada, fijó el objetivo `min_especial` de AC1-004, AC1-005 y AC2-001 (C-1, C-5);
   - las dos llamadas al asistente de US-02 dentro de la Ejecución de AC4-002, que crecen con `d7a12ff` (US-02) y `7770bef` (US-05) (C-4, C-2).
4. **La regla de la herramienta y la del protocolo dan la misma salud global: 67,4.** No hay tests sin implementar que excluir (C-8). Con la exclusión antigua de todos los `sin_passed` daría 89,9. Ese es el riesgo si se restaura la exclusión sin escribir `!sin_passed` en los 5 casos con defecto (C-9).
   - Sin los artefactos de memoria, los 15 tests que pasan suben de 89,9 a **98,3**. Solo AC4-002 queda bajo 100 (75), por código de otras historias.
5. **Un test que pasa tiene riesgo de falso positivo del resultado: AC4-003.** Su aserción del formulario `POST` encuentra el botón «Cerrar sesión» de la banda, no el formulario de la acción, y no puede fallar (E10).
   - Otros tres oráculos son débiles: AC3-001 (la fecha), AC1-003 y AC2-004 (sin control positivo). Hoy el resultado está verificado aparte (E4 a E6).
6. **Riesgo latente de falsos negativos (C-13):**
   - 10 tests corren la tarea con el reloj real y crean reservas a 2 días corridos, que caen en sábado o domingo si la suite corre jueves o viernes. El propio CSV lo muestra: "domingo 20 de diciembre".
   - Con la regla de las 08:00 corregida, una corrida antes de las 08:00 haría fallar 5 tests que hoy pasan, y 3 pasarían sin probar nada (E14).
7. **La ventana de 23 commits (desde `da01bef`) es real para 19 de los 20 tests.** AC3-003 podría medirse desde `73fdaab` (38 commits). Lo impiden dos anacronismos de la prueba: la importación de `recordar_confirmaciones` en el nivel del módulo y el filtro `fecha__isnull` de `_reserva` (C-7, E13).
8. **Riesgo operativo confirmado (C-10):** en la copia de trabajo, una ejecución manual de pytest reemplazó las 5 136 filas y 20 columnas de `1-us-03.csv` por 80 filas y 19 columnas. El CSV del repositorio no se tocó: la integridad se verificó con `sha256sum -c`.

---

## 3. Método y pruebas realizadas

| N.º | Prueba | Resultado |
| --- | --- | --- |
| M1 | Reimplementación del motor de salud de `qa-metricas` (`scoreMetric`, `toleranciaRuido`, promedio de 10 métricas, duplicadas absolutas, sin etiquetas escritas) sobre el CSV | Los 20 tests dan la misma salud que el informe. La global da 67,4 y el informe 67. Los puntajes por métrica citados en la sección 6 son de M1, porque el informe no los publica. |
| M2 | Serie por commit de cada métrica y commits donde cambia (equivalente a los scripts 13.2 y 13.3 del protocolo), con `git diff --stat` de cada commit de la ventana | En los 15 tests que pasan, el tiempo de Ejecución se mantiene en 100 en todos. Las consultas cambian solo en AC3-003 (+2 en `2aa7fc9`) y en AC4-002 (+2 en `d7a12ff` y +2 en `7770bef`). La memoria tiene saltos en `e61af05`, `561bba1`, `d7a12ff`, `0190b2b`, `725d165`, `9d2b77c`, `fe9d8f1` y `7770bef` (sección 4). |
| M3 | Tramos de resultado por commit, con el mensaje de error de cada tramo | Los 20 tests dan ERROR en los 39 commits de `e940d8f` a `8d11c4c`: 2 sin `oev.settings` y 37 por error de colección. Desde `da01bef`, 15 pasan en los 23 commits y 5 fallan en los 23, cada uno siempre con el mismo mensaje. No hay commits con resultados mixtos. |
| M4 | Ruido de memoria sobre código idéntico: 112 pares de filas, con la muestra real y la copiada del mismo commit | `memoria_peak_mb`: mediana 0 KB, p90 2 KB, máximo 8 KB; 58 pares exactamente iguales. `memoria_final_mb`: mediana 1 KB, p90 2 KB, máximo 8 KB. |
| M4b | 5 sesiones de pytest separadas, con el orden fijo del runner (`-p no:randomly`) y `QA_MEMORIA=1`, sobre el mismo código, en una copia | El rango entre sesiones tiene una mediana de 1 KB y un máximo de 3 KB por test. Con el orden aleatorio de `pytest-randomly` (P1), el rango llega a 395 KB. `conftest.py` redondea la memoria a 3 decimales de MB, es decir, a pasos de 1 KB. |
| M5 | Lectura de las 20 funciones de prueba, de los 20 casos del `.md`, del código de `main` que ejercitan y de los ADR y documentos que los citan (`adr-us-03`, `adr-general`, `casos-de-uso.md` CU-05, `uso.md`) | Observaciones de oráculo, alcance, fase y fecha en cada test (sección 6). La comprobación 1 a 1 del protocolo (13.1) da 20 casos y 0 problemas. |
| E1 | Script Django independiente (`DB_ENGINE=sqlite3`) sobre `d9c19fc`: tarea cada hora, a las hh:05, durante 12 días, con reservas del lunes 11 al viernes 15 de enero de 2027 | Lunes → recordada el sábado 09/01 a las 00:05, con `confirmar_hasta` el domingo 10/01. Martes → domingo a las 00:05. Miércoles, jueves y viernes → 2 días corridos antes, a las 00:05. Criterio: jueves, viernes, lunes, martes y miércoles a las 08:00. Sin confirmar, la del lunes está en `inasistencias(hoy=lunes)`. |
| E2 | Mismo script: jueves a las 00:05, con una reserva a 2 días corridos y otra el lunes | A las 00:05 avisa la de 2 días corridos (1 correo). A las 10:00 la del lunes (2 días hábiles) no se avisa. |
| E3 | Mismo script: jueves a las 10:00, reserva del miércoles siguiente, con plazo 2, 4, 5 y 6 | Avisadas `{2: 0, 4: 0, 5: 0, 6: 1}`. El plazo se lee de `Parametros`, pero en días corridos. |
| E4 | Mismo script: correo del recordatorio con un motivo que contiene `<script>` y texto | `content_subtype=plain`, sin alternativas HTML. No contiene el motivo ni los textos «Confirmar asistencia» y «Cancelar reserva». Sí contiene `#N`, el área, el horario y las dos direcciones completas. Sin la fecha, en el cuerpo ya aparecen los números 1, 2, 4, 8, 9, 10 y 20. |
| E5 | Mismo script: las cinco solicitudes excluidas de AC1-003 más una reserva válida, en la misma ejecución | Avisa 1 y marca solo la válida. La exclusión es real, no una tarea que no hace nada. |
| E6 | Mismo script: franja de Rosa (dueña) y de Luis tras el recordatorio | Rosa la ve; Luis no. |
| E7 | Mismo script: Ejecución de AC3-003 en `d9c19fc`, con el SQL | 13 consultas, como en el CSV: el `GET` de la acción no consulta nada y el `POST` de ingreso hace 4 lecturas, 3 escrituras y 3 pares `SAVEPOINT`/`RELEASE`. |
| E8 | Script de consultas por paso sobre árboles de `git archive`: AC3-003 en `e61af05` y `2aa7fc9` | 11 frente a 13 consultas. En `2aa7fc9` el `UPDATE ... last_login` aparece envuelto en un `SAVEPOINT`/`RELEASE` nuevo (C-3). |
| E9 | Mismo script: los cuatro pasos de AC4-002 en `561bba1`, `d7a12ff`, `eed76db` y `7770bef` | `horarios_ofrecidos`: 7, 8, 8 y 9 consultas por llamada. `POST` de cancelar con redirección: 26 en los cuatro. `refresh_from_db`: 1. Totales: 41, 43, 43 y 45, igual que el CSV. La memoria del paso de horarios crece; la del paso de cancelar se mantiene en 605 a 613 KB. |
| E10 | Formularios de las páginas de confirmar y cancelar en `d9c19fc`, y qué devuelve `dom(...).primero("form", method="post")` | Las dos páginas tienen el formulario de `/logout/` y después el de la acción. La búsqueda devuelve siempre el de `/logout/`, también en Mis solicitudes, que no tiene formulario de acción. |
| E11 | Consultas por paso de AC2-002 y AC4-001 en `d9c19fc` | AC2-002: 11 (Mis solicitudes) + 4 (tarea) + 11 = 26. AC4-001: 6 (`POST` confirmar) + 11 (Mis solicitudes) + 1 = 18. Ambos coinciden con el CSV. |
| E12 | Consultas de `recordar_confirmaciones` con 1, 5 y 10 reservas | 4, 8 y 13: 3 lecturas fijas y un `UPDATE` condicionado por reserva. No hay N+1. |
| E13 | Pruebas actuales sobre `73fdaab` y `8d11c4c` (copias, como lo hace el runner), tal cual, con la importación diferida y además sin el filtro `fecha__isnull` | Tal cual: `ImportError: cannot import name 'recordar_confirmaciones'` en la colección. En `73fdaab` con la importación diferida: `FieldError: Cannot resolve keyword 'fecha'` (`Bloque.fecha` llega en `8d11c4c`). Sin las dos dependencias, AC3-003 pasa en `73fdaab`. Los otros 19 fallan por código que llega en `da01bef` (tarea, ruta `cancelar_solicitud`, comando). |
| E14 | Simulación en una copia: regla de las 08:00 agregada al servicio, con la hora de inicio configurable; corrida con hora de inicio 8 (control) y 24 (equivale a correr antes de las 08:00) | Con 8: igual que hoy (15 pasan). Con 24: fallan además AC1-004, AC1-005, AC2-001, AC2-002 y AC2-003. Siguen pasando AC1-003, AC2-004 y AC4-001 sin que la tarea haya enviado nada. |
| E15 | Implementación de referencia en una copia: días hábiles (más la regla de las 08:00 de E14) | AC1-001, AC1-002 y AC1-006 pasan; el resto sigue igual. Con días hábiles y sin la regla de las 08:00, AC1-002 falla con "Se enviaron avisos antes de las 08:00". |
| P1 | Suite US-03 ejecutada 3 veces en la copia de `d9c19fc` (SQLite en memoria), más una cuarta con `-p no:randomly` para leer los fallos | Las 4 veces: 5 fallan (AC1-001, AC1-002, AC1-006, AC3-001, AC3-002) y 15 pasan, en 3,9 a 6,5 s; las 3 primeras, en distinto orden cada vez. Coincide con la última columna del informe. El fallo de AC1-001 muestra la salida `recordatorios enviados: 0`. |

Límites del método:

- Las reproducciones usan SQLite y la herramienta usa PostgreSQL. `select_for_update` no bloquea en SQLite y los marcadores de transacción pueden diferir. Las conclusiones de resultado no dependen del motor.
- E13 a E15 y P1 corren pytest, siempre en copias del scratchpad. No se usan para afirmar los defectos, que se confirman fuera de pytest con E1 a E4. Sirven para comprobar el historial (E13) y la coherencia de los oráculos (E14, E15).
- La memoria no se puede reproducir con la precisión que usa la herramienta, porque su tolerancia es menor que su resolución (C-1).

---

## 4. Causas transversales

Verificación de las hipótesis heredadas de US-01, con los datos de US-03:

| Hipótesis | ¿Se confirma en US-03? | Evidencia propia |
| --- | --- | --- |
| Tolerancia de memoria más estrecha que el ruido; memoria en 1 de 5 repeticiones | Sí | Tolerancias de 0 a 2,7 KB; ruido en M4 y M4b. En los 23 commits de la ventana, los 460 pares (test, commit) tienen memoria en una sola repetición real. 11 de los 15 tests que pasan pierden puntos por memoria (10 por artefacto y AC4-002 por C-4). |
| Salto global en `9d2b77c` | Sí | 14 de 15 tests cambian ≥ 2 KB: +4 a +10 KB en los que no abren páginas y −46 a −52 KB en los que abren páginas del solicitante. |
| Conteos sin tolerancia y `min_especial` | Sí, en un test | AC4-002: +2 lecturas dejan `consultas_db` y `consultas_lectura` en 0. En conteos no actúa `min_especial`; en memoria sí (C-1, `725d165`). |
| `SAVEPOINT`/`RELEASE` desde `2aa7fc9` | Sí, sin efecto en la salud | AC3-003 pasa de 11 a 13 (E8). La mediana absorbe el salto porque 16 de los 23 commits ya tienen 13. |
| Otras historias medidas en Ejecución | Sí | AC4-002 (asistente de US-02 y bloques por área de US-05). Latente en 5 tests que abren Mis solicitudes (US-09). |
| Filas copiadas | Sí | 10 commits de la ventana con filas copiadas; el promedio en `725d165` fija objetivos. |
| Fechas de ejecución, no de commit | Sí, en 23 de 62 | Las filas ERROR llevan la fecha del commit; las ejecutadas, la del 2026-12-18. |
| `c7d06e8` cuenta los `sin_passed` como 0 | Sí, pero no cambia la cifra con la regla del protocolo | No hay tests en `skip`. |
| Etiquetas desactualizadas en el campo 8 | Sí, por ausencia | El `.md` no tiene campo 8 en ningún caso; faltan los `!sin_passed`. |
| Lecturas de verificación en Ejecución | Sí | `refresh_from_db` en Ejecución en 9 tests. |
| Duplicadas entre peticiones | Sí | AC4-004 28, AC2-003 21, AC4-002 14, AC2-002 13. |

### C-1. Tolerancia de memoria más estrecha que el ruido y que la resolución (FP)

- **Qué pasa:** `toleranciaRuido` usa para la memoria min(0,1 MB, 2σ), con σ estimada de la mediana de las diferencias entre commits consecutivos. En US-03 resulta de 0 a 0,0026 MB (0 a 2,7 KB):
  - 0 KB en AC3-003;
  - 0,5 KB en el pico de AC4-005;
  - 0,8 a 1,1 KB en AC1-004, AC1-005, AC2-001 y AC3-004;
  - 2,1 a 2,7 KB en AC3-005, AC4-002, AC4-003 y AC4-004.
- **Resolución del dato:** `src/conftest.py` (líneas 218 y 219) guarda `round(pico / 1 MB, 3)`, es decir, pasos de 1,02 KB. Con una tolerancia menor que 1 KB, cualquier cambio de un paso queda fuera de ella.
- **Ruido medido:**
  - M4, sobre código idéntico: mediana de 0 a 1 KB, p90 de 2 KB y máximo de 8 KB.
  - M4b, 5 sesiones con el orden del runner: hasta 3 KB.
- **Caso demostrativo, `725d165` (PR #56, limpieza del repositorio):** no cambia código de la aplicación. Borra archivos `.gitkeep`, mueve `pytest`, `pytest-django` y `pytest-mock` a `requirements-dev.txt` y quita `pandas` y `matplotlib` de `requirements.txt`.
  - Aun así, la muestra real de AC1-004 baja de 0,509 a 0,502 MB, la de AC1-005 de 0,834 a 0,828 y la de AC2-001 de 0,509 a 0,502 (−6 a −7 KB). En el commit siguiente vuelven a 0,511, 0,836 y 0,511.
  - La herramienta promedia esa muestra con la fila copiada (C-5) y obtiene 0,50575, 0,8315 y 0,5055. Esos tres valores son exactamente el objetivo `min_especial` de los tres tests.
- **Saltos que afectan a varios tests a la vez** (≥ 2 KB en `memoria_peak_mb`):

| Commit | Qué es | Tests afectados | Salto típico | Clasificación |
| --- | --- | --- | --- | --- |
| `e61af05` | identidad visual (PR #49): `_base.html`, `_banda.html` y 4 líneas de `confirmar.html` y `cancelar.html` | 8 (los que abren páginas) | +28 KB (rango +3 a +45) | X: reestilo, sin cambio funcional de US-03 |
| `561bba1` | historial de sanciones, US-12 (PR #53): `solicitudes/models.py` (`inasistencias`), `uso/services.py` | 10 | +6 KB | X |
| `0190b2b` | auditoría de interfaz (PR #55): plantillas de `uso/` | 7 | +5 KB | X |
| `725d165` | limpieza del repositorio (PR #56), sin cambio de código | 7 | −4 KB en la serie (−7 KB en la muestra real) | FP (ruido, C-5) |
| `9d2b77c` | producción: whitenoise, `settings.py`, `pytest.ini` (PR #57) | 14 | +5 KB, o −46 a −52 KB en los que abren páginas | X, global |
| `fe9d8f1` | primer administrador, US-08 (PR #58) | 5 | +5 KB | X |
| `d7a12ff`, `7770bef` | publicar solicitantes (US-02) y bloques por área (US-05) | AC4-002 (+67 KB y +152 KB) y AC1-005 (+7 KB en `d7a12ff`) | — | X (ver C-4) |

- **Resultado:** 11 de los 15 tests que pasan tienen alguna métrica de memoria bajo 100. En 10 la causa son diferencias de 1 a 10 KB respecto del objetivo, que les quitan entre 4 y 100 puntos por métrica; en AC4-002 es C-4. Ninguno de estos commits toca `recordar_confirmaciones`, `confirmar`, `cancelar` ni `recordatorio.txt`, salvo el reestilo de `e61af05`.
- **Qué hacer:**
  - En la herramienta, poner un piso de tolerancia de memoria no menor a 8 KB (o un 2 % relativo).
  - En `conftest.py`, guardar la memoria en bytes o con 6 decimales de MB, para que la tolerancia tenga sentido.
  - Medir la memoria en las 5 repeticiones y tomar la mediana.
- **Para descartar con certeza** que un salto es de US-03, filtrar la instantánea de `tracemalloc` por archivo (`Snapshot.filter_traces` sobre `src/solicitudes/` y `src/notificaciones/`) y comparar solo esas asignaciones.
- **¿Se descarta con certeza hoy?** `725d165`, sí: no cambia código. `9d2b77c`, sí: es global y aparece en 14 tests a la vez. Los +6 a +7 KB de `561bba1` y `d7a12ff` en los tests de la tarea, no del todo: esos commits cambian `solicitudes/models.py` y `services.py`, que también contienen código de US-03, aunque no las funciones que ejercita la tarea (M2). Hace falta el filtro por archivo.

### C-2. Conteos sin tolerancia y objetivo en el mínimo histórico (FP)

- **Qué pasa:** los conteos de consultas no tienen tolerancia. En AC4-002, +2 lecturas por commit (41 → 43 → 45) dejan `consultas_db` y `consultas_lectura` en 0, porque el último valor es el máximo histórico y el objetivo es la mediana (43).
- **`min_especial` en conteos:** no actúa en US-03. Ninguna serie de consultas baja tras alcanzar su mediana. Sí actúa en la memoria (C-1).
- **Qué hacer:** dar a los conteos una tolerancia mínima de 1 consulta o del 5 %, y no usar `min_especial` en conteos.
- **¿Se descarta con certeza?** Sí, con la serie (M2) y la reproducción por paso (E9).

### C-3. `SAVEPOINT` y `RELEASE` de US-08 contados como consultas (X)

- **Qué pasa:** desde `2aa7fc9` (US-08, PR #51), `Usuario.save()` corre dentro de `transaction.atomic()`. Dentro de la transacción del test, cada `save` agrega un `SAVEPOINT` y un `RELEASE`, y `conftest.py` los cuenta en `consultas_db`.
- **En US-03 solo un test guarda un usuario en Ejecución:** AC3-003, por el `last_login` del ingreso. Pasa de 11 a 13 consultas y lectura y escritura no cambian (4 y 3). E8 muestra el par nuevo alrededor del `UPDATE ... last_login`.
- **Efecto en la salud:** ninguno. El salto ocurre en el commit 8 de los 23 de la ventana, así que la mediana ya es 13. Los demás tests usan `force_login` en el Setup y no guardan usuarios en Ejecución.
- **Qué hacer:** que `conftest.py` excluya de `consultas_db` las sentencias `SAVEPOINT`, `RELEASE SAVEPOINT` y `ROLLBACK TO SAVEPOINT`, o las cuente aparte (protocolo 7.2). En US-03 la corrección no cambia ninguna salud (sección 7), pero evita que un salto parecido, si cae al final de una ventana, baje la salud por un artefacto.
- **¿Se descarta con certeza?** Sí.

### C-4. Páginas de otras historias medidas en Ejecución (X)

- **Efecto visible, AC4-002:** la Ejecución llama dos veces a `horarios_ofrecidos`, que abre el paso 1 del asistente de US-02 (`bloques_dia`).
  - Cada llamada pasa de 7 a 8 consultas en `d7a12ff` (US-02, publicar solicitantes) y de 8 a 9 en `7770bef` (US-05, bloques por área). El `POST` de cancelar, que es el código de US-03, se mantiene en 26 en los cuatro commits (E9).
  - La memoria pico sube +67 KB y +152 KB en esos dos commits, y el tiempo de Ejecución sube de 0,062 a 0,071 s (dentro del piso de 0,01 s).
- **Efecto latente, US-09:** AC2-002, AC2-003, AC2-004, AC4-001 y AC4-004 abren Mis solicitudes (`/solicitar/mis-solicitudes/`), la página de US-09, directamente o al seguir la redirección.
  - En AC2-002, 22 de las 26 consultas medidas son de esa página; en AC4-001, 11 de 18 (E11).
  - No baja la salud porque la página no cambió de consultas en la ventana. Cualquier cambio futuro de US-09 bajará la salud de estos tests sin que cambie US-03.
- **Qué hacer:**
  - En AC4-002, pasar la consulta "antes" al Setup (es una precondición) y dejar escrito en las Notas que la consulta "después" mide código de US-02 y US-05.
  - En los demás, anotar en las Notas qué parte del costo es de Mis solicitudes. Cuando la página de éxito sea parte del criterio (AC4, ADR-03-02), es aceptable medirla.
- **¿Se descarta con certeza?** Sí para AC4-002 (E9). Para los latentes, no hay nada que descartar hoy.

### C-5. Muestras copiadas (FP)

- **Qué pasa:** en 10 de los 23 commits de la ventana, el runner corre 2 repeticiones y copia una fila del commit anterior ("Muestra copiada de …: el código del que depende no cambió").
- **Efecto:** como la memoria se mide en una sola repetición, la mediana del commit promedia el valor real con el copiado y aparecen valores como 0,50575 o 0,8315. En `725d165` ese promedio se convierte en el objetivo `min_especial` de tres tests (C-1). Además, los ceros entre copias bajan la σ y estrechan la tolerancia.
- **Qué hacer:** excluir las filas copiadas del cálculo de σ, de la mediana de memoria y de la búsqueda de `min_especial`.
- **¿Se descarta con certeza?** Sí: las filas se identifican por el mensaje.

### C-6. Fechas de ejecución, no de commit (FP de trazabilidad)

- **Qué pasa:** en los 23 commits ejecutados, la fecha del informe es la de ejecución (2026-12-18). Por ejemplo, `da01bef` es del 2026-11-02 y `d9c19fc` del 2026-12-15. En los 39 commits con ERROR, la fecha sí coincide con la del commit.
- **Ejemplos en la cabecera del informe:** "Fecha del último commit 2026-12-18 21:24:43" y "Primer commit PASSED `da01bef` (2026-12-18 21:06:38)" son horas de ejecución.
- **Efecto:** no afecta la salud, pero cualquier razonamiento temporal hecho sobre el informe es falso (protocolo 7.2).
- **Qué hacer:** que la herramienta muestre la fecha del commit (`git log -1 --format=%cs`).

### C-7. Tramos anacrónicos y ventana común (FP)

Tramos de resultado (M3), iguales para los 20 tests:

| Tramo | Resultado | Causa |
| --- | --- | --- |
| `e940d8f` y `f357707` (commits 1.º y 3.º del historial) | ERROR | No existía `oev.settings` |
| `53e9928` (2.º) y los 36 que van de `f357707` (excluido) a `8d11c4c`: 37 commits | ERROR de colección | `from solicitudes.services import recordar_confirmaciones` en el nivel del módulo; la función llega en `da01bef` (E13) |
| `da01bef` … `d9c19fc` (23 commits) | 15 PASSED y 5 FAILED en todos | Llega el recordatorio (PR #44) |

- **¿Cuánto es artefacto?** Poco. La confirmación existe desde `73fdaab` (PR #29), pero E13 muestra que 19 de los 20 tests necesitan código de `da01bef`: la tarea, la ruta `cancelar_solicitud` o el comando.
- **Solo AC3-003 pierde historial:** con la importación diferida y sin el filtro `fecha__isnull` de `_reserva` (el campo `Bloque.fecha` llega en `8d11c4c`), pasa desde `73fdaab`. Su ventana sería de 38 commits en vez de 23.
- **Contradice el protocolo 5.4:** "No importar en el nivel del módulo cosas que no existían cuando la historia empezó".
- **Efecto:** la salud usa solo filas PASSED, así que el tramo no baja la salud. Todos los tests comparten una ventana corta, de 23 commits, de los que 10 tienen filas copiadas: menos historia para estimar σ (C-1).
- **Qué hacer:** importar `recordar_confirmaciones` dentro de una ayuda (como ya hace `_tarea` con el comando), y en `_reserva` buscar el bloque sin depender de `fecha` cuando el campo no existe.

### C-8. La herramienta ya no excluye los tests sin PASSED (sin efecto en US-03 con la regla del protocolo)

- **Qué pasa:** el commit `c7d06e8` de `qa-metricas` quitó la exclusión de `sin_passed` (protocolo 4.2, 6.4 y 7.3).
- **En US-03 no cambia la cifra:** no hay tests en `skip`, y los 5 que fallan son defectos reales que el protocolo cuenta con 0 (`!sin_passed`). Con las dos reglas, la global es 67,4.
- **Sí cambia respecto de la herramienta anterior a `c7d06e8`:** con el `.md` tal como está, sin etiquetas, esa versión habría agregado `sin_passed` a los 5 y los habría excluido. Daría 89,9 y ocultaría los cuatro defectos.
- **Qué hacer:** que el equipo resuelva la decisión pendiente desde US-01 (restaurar la exclusión o cambiar el protocolo). Mientras tanto, escribir `!sin_passed` en los 5 casos (C-9) para que la cifra no dependa de esa decisión.

### C-9. Etiquetas ausentes en el `.md` (documental)

- **Qué pasa:** ningún caso de `us-03-notificacion-para-confirmar-la-reserva.md` tiene el campo 8 ni los campos 6 y 7. `sin_db` no corresponde a ninguno: todos consultan la base. Con la herramienta actual, `sin_passed` ya no se escribe.
- **Lo que pide el protocolo (7.3) y no está:** `!sin_passed` en AC1-001, AC1-002, AC1-006, AC3-001 y AC3-002.
- **Qué hacer:** escribir esas 5 etiquetas, con la Etiqueta y la Observación QA de la sección 9 del protocolo, al cerrar la auditoría.

### C-10. Riesgo de borrar el historial al correr pytest (operativo, confirmado)

- **Qué pasa:** `pytest_sessionfinish` de `src/conftest.py` conserva las filas previas solo si el CSV tiene sus 19 columnas. `1-us-03.csv` tiene 20 (`qa_observacion`).
- **Confirmación:** en la copia del scratchpad, la primera ejecución de P1 reemplazó las 5 136 filas por 20 y dejó 19 columnas. Tras P1 la copia tenía 80 filas.
- **Qué hacer:**
  - respaldar siempre antes de ejecutar (protocolo 6.3);
  - pedir que `conftest.py` conserve el historial si sus 19 columnas son un subconjunto de las del archivo.

### C-11. Lecturas de verificación dentro de Ejecución (FP menor, constante)

- **Qué pasa:** `refresh_from_db()` en Ejecución en 9 tests: AC1-001, AC1-002, AC1-005 (tres veces), AC3-004, AC4-001, AC4-002, AC4-003, AC4-004 y AC4-005. AC1-005 calcula además `sin_marca` en Ejecución.
- **Efecto:** cada lectura suma una consulta que no es del código bajo prueba. Es constante en el historial, así que no crea saltos.
- **Qué hacer:** leer el estado en Verificación. En AC1-005, el valor intermedio (`sin_marca`) sí hace falta entre las dos ejecuciones: dejarlo y anotarlo en las Notas.

### C-12. Duplicadas contadas entre peticiones (FP conocido)

- **Valores en `d9c19fc`:** AC4-004 28, AC2-003 21, AC4-002 14, AC2-002 13, AC4-005 11, AC3-004 9, AC3-005 6, AC4-003 6, AC4-001 5, AC1-005 4, AC1-004 3, AC2-004 2.
- **Efecto:** la métrica es absoluta y no baja la salud. Son repeticiones entre peticiones o entre ejecuciones de la tarea. En AC1-004 son las 3 lecturas de `Parametros` y de las reservas en cada una de las 3 corridas.
- **Duplicadas reales de US-03:** no hay. E12 muestra que una sola ejecución de la tarea no repite consultas.

### C-13. Dependencia de la fecha y de la hora reales en los casos (nueva)

- **Qué pasa:** el protocolo 4.3 pide fijar la fecha en el Setup y no crear estados imposibles.
  - AC1-001, AC1-002 y AC1-006 lo cumplen: fijan el jueves siguiente a las 10:00.
  - Los otros 10 tests que corren la tarea (AC1-003, AC1-004, AC1-005, AC2-001, AC2-002, AC2-003, AC2-004, AC3-001, AC3-002 y AC4-001) usan el reloj real y reservas a 2 días corridos de hoy.
  - Además, `_reserva` usa siempre el bloque del lunes a las 08:10, aunque la fecha caiga otro día. Su docstring lo declara a propósito ("aunque caiga en un día sin ese bloque: la tarea de recordatorios solo mira la fecha"). Esto afecta también a los tres tests con reloj fijo: las reservas del martes, jueves y miércoles de AC1-002 y la del miércoles de AC1-006 llevan el bloque del lunes. Hoy es inocuo, pero contradice el protocolo 4.3 y dejará de serlo si la tarea empieza a mirar los bloques.
- **Evidencia:**
  - El CSV, ejecutado el viernes 18-12, guardó en el mensaje de AC3-001 "Tu reserva #1 … es el domingo 20 de diciembre": una reserva en domingo con el bloque del lunes, un estado imposible. P1, ejecutado el sábado 19-12, creó la del lunes 21.
  - AC4-004 crea la reserva "de hoy" con el bloque del lunes cualquier día de la semana.
- **Efecto hoy:** ninguno en el resultado. La tarea solo mira la fecha y no hay regla de hora (D-2).
- **Efecto al corregir D-2 (E14):** si la suite corre antes de las 08:00, cambian 8 resultados:
  - fallan AC1-004, AC1-005, AC2-001, AC2-002 y AC2-003 (falsos negativos);
  - AC1-003 y AC2-004 siguen pasando sin que la tarea haya enviado nada;
  - AC4-001 pasa aunque su precondición "ya recordada" no se cumplió.
- **Efecto al corregir D-1:** que una reserva de fin de semana quede o no "a 2 días hábiles" dependerá de cómo la implementación trate los sábados y domingos. El resultado dependerá del día en que corra la suite.
- **Qué hacer:** fijar el reloj en todos los tests que corren la tarea (por ejemplo, con `_jueves_a_las(time(10, 0))` y una reserva el lunes siguiente, como AC1-001), y crear las reservas en días de semana con el bloque de ese día.
- **¿Se descarta con certeza?** Que hoy no afecta, sí (P1 el sábado y el CSV el viernes dan lo mismo). Que no afecte después de corregir D-1 y D-2, no: E14 lo demuestra para D-2.

---

## 5. Defectos reales y observaciones reales menores

### D-1. La tarea cuenta días corridos, no hábiles (Alta). Casos AC1-001, AC1-002 y AC1-006

- **Síntoma en el CSV:** los tres fallan en los 23 commits desde `da01bef`, siempre con el mismo mensaje:
  - AC1-001: `assert False` (la salida es `recordatorios enviados: 0`, P1);
  - AC1-002: `assert (0 == 1)`;
  - AC1-006: `assert (0 == 0 and 0 == 1)`.
- **Causa en `main`:** `src/solicitudes/services.py`, `recordar_confirmaciones`, línea 592: `fecha__lte=hoy + timedelta(days=plazo)`. Suma días corridos. AC1, reescrito por ADR-03-01 (aceptado el 2026-12-17 y llevado a los casos en `5027214`), pide días hábiles: "la reserva del lunes se avisa el jueves anterior".
- **Confirmación (7.4):**
  - E1: la reserva del lunes se recuerda el sábado a las 00:05 y la del martes el domingo a las 00:05.
  - E3: el plazo sí se lee de `Parametros` (con plazo 6 se avisa), pero se cuenta en días corridos.
  - E15: con una implementación de referencia en días hábiles, los tres tests pasan y el resto no cambia. El oráculo es coherente.
- **Por qué es Alta:** `confirmar_hasta` es el día anterior a la reserva. Para la del lunes, el aviso llega el sábado y el plazo vence el domingo: todo el plazo cae en fin de semana. Si no confirma, `inasistencias()` la cuenta como inasistencia (E1), lo que alimenta las sanciones (US-10/US-12). Es el flujo principal de AC1 (protocolo 9.1).
- **Qué hacer:**
  - Reportar al desarrollador.
  - Desde QA, agregar mensajes a las aserciones de AC1-001 y AC1-006. Hoy el CSV de AC1-006 sugiere que no se lee el plazo, y E3 muestra que sí se lee (protocolo 5.3).
- **Estado del ADR:** ADR-03-01 queda en Aceptado (no Aplicado) hasta que el código cambie y se vuelva a medir.

### D-2. La tarea avisa a cualquier hora, también de madrugada (Baja). Sin caso que lo detecte hoy

- **Síntoma:** ninguno en el CSV.
- **Causa:** ni `recordar_confirmaciones` ni el comando revisan la hora. El contenedor `tareas` corre `recordar_confirmaciones` y duerme 3600 s en un bucle (`docker-compose.yml`, líneas 47 a 53), así que el primer aviso del día sale en la primera vuelta después de medianoche. AC1 (ADR-03-01): "La tarea corre cada hora, pero solo envía avisos desde las 08:00".
- **Confirmación:** E2, un aviso a las 00:05; E1, todos los avisos salen a las 00:05.
- **Por qué no lo detecta AC1-002:** su aserción de las 07:59 solo puede fallar si alguna reserva ya está dentro del plazo a esa hora. Con días corridos, ninguna de sus reservas lo está. Con días hábiles (D-1 corregido), sí: E15 muestra que entonces falla con "Se enviaron avisos antes de las 08:00".
- **Por qué es Baja:** es un defecto de usabilidad (correos de madrugada), sin riesgo de datos ni de seguridad. No cambia el plazo para confirmar.
- **Qué hacer:**
  - Reportar junto con D-1.
  - Agregar a AC1-002 una reserva para el viernes (a 1 día hábil y 1 corrido), para que la aserción de las 07:59 detecte la falta de la regla con cualquier forma de contar.

### D-3. El correo es de texto plano, sin botones (Media). Caso AC3-002

- **Síntoma:** falla en los 23 commits con `assert 'Confirmar asistencia' in 'Hola, Rosa Pérez: …'`.
- **Causa:**
  - `notificaciones.services.avisar` envía con `send_mail` solo texto plano.
  - `recordatorio.txt` pone las dos direcciones, pero sin las etiquetas «Confirmar asistencia» y «Cancelar reserva».
  - AC3 pide "El correo va en HTML con los dos botones y conserva una versión de texto plano" (ADR-03-02, opción 1 aceptada; el propio ADR anota "AC3-002 (hoy falla)").
- **Confirmación:** E4: `content_subtype=plain`, `alternatives=[]`, ninguna de las dos etiquetas. Las direcciones completas sí están.
- **Por qué es Media (S-3):** las acciones se pueden hacer desde los enlaces del texto. Lo que no se cumple es el formato que exige el criterio.
- **Qué hacer:** reportar. Al implementarlo, reforzar el oráculo de AC3-002 (sección 6).

### D-4. El resumen del correo no incluye el motivo (Baja). Caso AC3-001

- **Síntoma:** falla en los 23 commits con `assert 'Grabación de clase' in 'Hola, Rosa Pérez: …'`.
- **Causa:** `recordatorio.txt` incluye `#N`, la fecha, el área y el horario, pero no `solicitud.motivo`.
- **Confirmación:** E4 y la lectura de la plantilla.
- **Matiz de alcance (S-2):** AC3 dice "un resumen de la reserva". El motivo lo exigen la descripción del caso ("la fecha, el horario, el área y el motivo") y el paso 3 de CU-05. El documento `casos-de-uso.md` ya registra el fallo ("el correo no incluye el motivo"). Si el equipo acepta un resumen sin motivo, el caso debe cambiar, no ignorarse.
- **Por qué es Baja:** afecta a la utilidad del resumen, no al flujo.
- **Advertencia para quien lo corrija:** la plantilla de texto usa `{% autoescape off %}`. Al agregar el motivo a la versión HTML (D-3), esta debe escapar, y hoy ningún test cubre el correo con datos maliciosos (AC3-005).

### Observaciones reales menores

No se encontró ningún costo real menor atribuible a US-03.

- E12 muestra que la tarea hace 3 lecturas fijas más un `UPDATE` condicionado por reserva. Ese `UPDATE` es necesario (V): es la marca que impide avisar dos veces, y su condición protege la carrera con confirmar.
- Las vistas `confirmar` y `cancelar` hacen el mismo trabajo en todos los commits de la ventana (E9, E11).

---

## 6. Análisis test por test

Formato de cada test:

- **Salud** del informe y métricas bajo 100 (puntaje de M1).
- **Resultado:** cuándo pasa o falla.
- **Veredicto.**
- **Por qué.**
- **Observaciones de la prueba.**
- **Qué hacer.**
- **¿Se descarta con certeza?**

En todos los tests, los 39 commits de `e940d8f` a `8d11c4c` son ERROR (C-7) y la ventana es de 23 commits desde `da01bef`.

### AC1: Identificación diaria de las reservas por confirmar

#### Caso AC1-001 · Reservas aprobadas a dos días de su fecha

- **Salud:** 0 (sin PASSED; las 10 métricas en 0).
- **Resultado:** FAILED en los 23 commits desde `da01bef`, siempre con `AssertionError: assert False`.
- **Veredicto:** Defecto real (D-1).
- **Por qué:** con el reloj en el jueves a las 10:00, las dos reservas del lunes siguiente están a 2 días hábiles y a 4 corridos. La tarea responde `recordatorios enviados: 0` (P1) porque suma días corridos (`services.py:592`). E1 y E15 confirman que el fallo es del código y no del oráculo.
- **Observaciones de la prueba:**
  - Es uno de los tres casos que fijan la fecha como pide el protocolo 4.3: jueves calculado desde hoy y reservas el lunes con el bloque del lunes.
  - La primera aserción (`salida.strip().endswith(...)`) no tiene mensaje, así que el CSV solo dice `assert False` (protocolo 5.3).
  - Las aserciones siguientes (estado `PENDIENTE`, marca, un correo a cada solicitante) nunca se evalúan. Cuando se corrija D-1, pueden aparecer fallos nuevos en ellas.
  - El `refresh_from_db` de las reservas está en Ejecución (C-11).
- **Qué hacer:**
  - Reportar D-1.
  - Agregar un mensaje que muestre la salida: `assert salida.strip().endswith("recordatorios enviados: 2"), f"Salida de la tarea: {salida!r}"`.
  - Escribir `!sin_passed` (C-9).
- **¿Se descarta con certeza?** Sí: el defecto se confirmó por dos vías (E1 y E3) y el oráculo pasa con una implementación correcta (E15).

#### Caso AC1-002 · Reservas fuera del plazo

- **Salud:** 0 (sin PASSED).
- **Resultado:** FAILED en los 23 commits desde `da01bef`, siempre con `assert (0 == 1)`.
- **Veredicto:** Defecto real (D-1). Además, no detecta D-2.
- **Por qué:**
  - Pasa la aserción de las 07:59 (0 avisos) y falla la de las 10:00: la reserva del lunes (2 días hábiles, 4 corridos) no se avisa.
  - El martes (3 hábiles, 5 corridos), el día de hoy y el de ayer se excluyen bien.
  - Con días hábiles pasa (E15).
- **Observaciones de la prueba:**
  - **La aserción de las 07:59 no puede fallar con el código actual**, aunque la regla de las 08:00 no existe (D-2). Ninguna reserva del Setup está a 2 días corridos del jueves (E2). Tras corregir D-1 sí falla sin la regla (E15).
  - Las reservas "de hoy" (jueves) y "de ayer" (miércoles) llevan el bloque del lunes: estados imposibles (protocolo 4.3). No afectan, porque la tarea solo mira la fecha.
  - La aserción de las 10:00 no tiene mensaje.
- **Qué hacer:**
  - Reportar D-1 y D-2.
  - Agregar una reserva para el viernes (1 día hábil y 1 corrido), que debe quedar sin aviso a las 07:59 y avisada a las 10:00.
  - Mensaje en la aserción de las 10:00. `!sin_passed`.
- **¿Se descarta con certeza?** D-1, sí. D-2 solo con E2: el test no lo prueba hoy.

#### Caso AC1-003 · Solicitudes que no corresponde notificar

- **Salud:** 100.
- **Resultado:** PASSED en los 23 commits desde `da01bef`.
- **Veredicto:** Sano. Oráculo sin control positivo.
- **Por qué:**
  - 2 consultas (lectura de `Parametros` y búsqueda de reservas), iguales en toda la ventana.
  - La memoria oscila entre 0,077 y 0,079 MB, siempre dentro de 1 KB del objetivo.
  - El `queryset` `marcadas` se arma en Ejecución, pero se evalúa en Verificación (`.exists()`), así que no suma consultas a la Ejecución.
- **Observaciones de la prueba:**
  - El oráculo solo afirma "0 avisos, 0 correos y ninguna marcada". Pasaría también con una tarea que nunca avisa nada: en E14 (regla de las 08:00 y corrida temprana) sigue pasando. E5 muestra que hoy la exclusión es real: con una reserva válida en la misma ejecución, avisa solo esa.
  - Usa el reloj real y reservas a 2 días corridos (C-13).
- **Qué hacer:**
  - Agregar en el Setup una reserva aceptada sin confirmar y afirmar `avisadas == 1` y que solo ella queda marcada.
  - Fijar el reloj.
- **¿Se descarta con certeza?** Hoy sí, por E5. Con el oráculo actual, no frente a cambios futuros.

#### Caso AC1-004 · Ejecuciones repetidas de la tarea

- **Salud:** 84. Bajo 100: `memoria_peak_mb` 19, `memoria_final_mb` 19.
- **Resultado:** PASSED en los 23 commits desde `da01bef`.
- **Veredicto:** Resultado real, salud FP (C-1, C-5).
- **Por qué:**
  - Pico: 0,502 MB en `da01bef`, 0,503 en `2aa7fc9`, 0,509 en `561bba1` (US-12, +6 KB) y 0,5095 en `0190b2b`.
  - En `725d165`, la muestra real baja a 0,502 sin cambio de código. El promedio con la copia, 0,50575, queda como objetivo `min_especial`.
  - 0,511 en `9d2b77c` (+1,5 KB frente a `0190b2b`, +5 KB frente al promedio) y hoy 0,510, a 4,4 KB del objetivo con 0,8 KB de tolerancia.
  - Tolerancia de 0,8 KB (pico) y 1,1 KB (final), por debajo de la resolución de 1 KB.
  - Las consultas (8: 7 lecturas y 1 escritura) no cambian.
- **Observaciones de la prueba:**
  - Buen aislamiento: la Ejecución solo contiene las tres corridas, y la del día siguiente fija `localdate`.
  - Usa el reloj real. Con la regla de las 08:00 y una corrida temprana, `primera` vale 0 y el test falla sin defecto (E14, C-13).
  - Las 3 duplicadas son las lecturas de cada corrida (C-12).
- **Qué hacer:** C-1 y C-5. Fijar el reloj a las 10:00 de un día de semana.
- **¿Se descarta con certeza?** El objetivo puesto en `725d165`, sí (no cambia código). Los +7 KB de `561bba1`, solo con el filtro por archivo de C-1.

#### Caso AC1-005 · Recuperación tras una tarea detenida o un envío fallido

- **Salud:** 83. Bajo 100: `memoria_peak_mb` 15, `memoria_final_mb` 14.
- **Resultado:** PASSED en los 23 commits desde `da01bef`.
- **Veredicto:** Resultado real, salud FP (C-1, C-5, C-11).
- **Por qué:**
  - Pico de 0,820 a 0,837 MB en escalones ajenos: 0,821 → 0,828 en `561bba1` (US-12, +7 KB), → 0,835 en `d7a12ff` (US-02, +7 KB), → 0,836 en `9d2b77c` y → 0,838 en `7770bef` (US-05, +2 KB).
  - El objetivo es el promedio de `725d165` (0,8315), donde la muestra real bajó a 0,828 sin cambio de código.
  - Las consultas (10: 9 lecturas y 1 escritura) no cambian.
- **Observaciones de la prueba:**
  - El simulacro de envío fallido parcha `solicitudes.services.avisar`, el nombre que usa la tarea, que es lo correcto.
  - Tres `refresh_from_db` y el cálculo de `sin_marca` están en Ejecución (C-11). `sin_marca` es un valor intermedio necesario.
  - Usa el reloj real: en E14 falla antes de las 08:00 (C-13).
- **Qué hacer:** C-1, C-5 y C-13. Dejar `sin_marca` anotado en las Notas y mover los demás `refresh_from_db` a Verificación.
- **¿Se descarta con certeza?** El objetivo de `725d165` y el escalón de `9d2b77c`, sí. Los de `561bba1` y `d7a12ff`, solo con el filtro por archivo.

#### Caso AC1-006 · Plazo tomado de la configuración

- **Salud:** 0 (sin PASSED).
- **Resultado:** FAILED en los 23 commits desde `da01bef`, siempre con `assert (0 == 0 and 0 == 1)`.
- **Veredicto:** Defecto real (D-1).
- **Por qué:**
  - Con plazo 2 no avisa (correcto). Con plazo 4 tampoco avisa la reserva del miércoles, que está a 4 días hábiles y 6 corridos.
  - E3 muestra que el plazo sí se lee de `Parametros`: con plazo 6 se avisa. La parte "se leen del plazo configurado" se cumple; lo que falla es la unidad.
  - Con días hábiles pasa (E15).
- **Observaciones de la prueba:** el mensaje del CSV hace pensar que no se lee la configuración, lo contrario de lo que ocurre. El cambio de `Parametros` dentro de la Ejecución es parte del escenario (entre las dos corridas) y es correcto.
- **Qué hacer:**
  - Reportar D-1.
  - Separar las aserciones y darles mensaje, por ejemplo `assert con_cuatro == 1, "Con plazo 4 no se avisa la reserva a 4 días hábiles (6 corridos)"`.
  - `!sin_passed`.
- **¿Se descarta con certeza?** Sí (E1, E3 y E15).

### AC2: Notificación por correo y en la plataforma

#### Caso AC2-001 · Notificación por correo electrónico

- **Salud:** 84. Bajo 100: `memoria_peak_mb` 18, `memoria_final_mb` 18.
- **Resultado:** PASSED en los 23 commits desde `da01bef`.
- **Veredicto:** Resultado real, salud FP (C-1, C-5).
- **Por qué:**
  - Pico de 0,502 MB a +6 KB en `561bba1`.
  - Objetivo en el promedio de `725d165` (0,5055), donde la muestra real bajó a 0,502 sin cambio de código.
  - 0,511 en `9d2b77c` (+2 KB frente a la muestra de `561bba1`); hoy, 0,510.
  - 4 consultas constantes: `Parametros`, reservas, bloques y el `UPDATE` de la marca (E12).
- **Observaciones de la prueba:**
  - El oráculo es fuerte: la igualdad `[["rosa@uach.cl"]]` cubre "y solo a él" (Luis no recibe), y el asunto es literal, con la fecha `dd/mm` de los datos.
  - Usa el reloj real y una reserva a 2 días corridos, que cae en fin de semana si la suite corre jueves o viernes (C-13). En E14 falla antes de las 08:00.
- **Qué hacer:** C-1, C-5 y C-13.
- **¿Se descarta con certeza?** El objetivo de `725d165` y `9d2b77c`, sí. Los +6 KB de `561bba1`, solo con el filtro por archivo.

#### Caso AC2-002 · Alerta dentro de la plataforma

- **Salud:** 100.
- **Resultado:** PASSED en los 23 commits desde `da01bef`.
- **Veredicto:** Sano.
- **Por qué:**
  - Las 26 consultas no cambian: 11 del `GET` de Mis solicitudes, 4 de la tarea y otras 11 del segundo `GET` (E11).
  - La memoria sube en `e61af05` (+33 KB) y baja en `9d2b77c` (−44 KB), y hoy está en el objetivo.
- **Observaciones de la prueba:**
  - Oráculo literal y completo: sin franja antes; `role="status"`, el texto y el `href` después.
  - El 85 % del costo medido es la página de US-09 (C-4 latente).
  - Usa el reloj real: en E14 falla antes de las 08:00 (C-13).
  - 13 duplicadas, entre los dos `GET` (C-12).
- **Qué hacer:** anotar en las Notas la composición del costo (C-4). Fijar el reloj (C-13).
- **¿Se descarta con certeza?** Sí.

#### Caso AC2-003 · Alerta que desaparece al resolverse

- **Salud:** 100. Bajo 100: `memoria_final_mb` 96.
- **Resultado:** PASSED en los 23 commits desde `da01bef`.
- **Veredicto:** Sano.
- **Por qué:**
  - 50 consultas (46 lecturas y 2 escrituras), constantes.
  - Pico: +45 KB en `e61af05` y −47 KB en `9d2b77c`.
  - `memoria_final_mb` en 0,452 frente a un objetivo de 0,450 (`min_especial` en `9d2b77c`): 2 KB, dentro del ruido.
- **Observaciones de la prueba:**
  - Cubre los tres caminos del criterio (confirmar, cancelar, llegar la fecha). El de la fecha fija `localdate` en el día de la reserva.
  - El Setup corre la tarea, pero no comprueba la precondición "ya recordadas". Con la regla de las 08:00 y una corrida temprana, la franja no existe y el test falla con un `AttributeError` que no explica la causa (E14, C-13).
  - Mide tres `GET` de Mis solicitudes (C-4 latente). 21 duplicadas (C-12).
- **Qué hacer:** fijar el reloj o poner las reservas en `PENDIENTE` con `update` en el Setup. Anotar C-4.
- **¿Se descarta con certeza?** Sí.

#### Caso AC2-004 · Alerta visible solo para su dueño

- **Salud:** 100.
- **Resultado:** PASSED en los 23 commits desde `da01bef`.
- **Veredicto:** Sano. Oráculo sin control positivo.
- **Por qué:** 9 consultas constantes, todas del `GET` de Mis solicitudes de Luis. La memoria sigue el patrón global (+26 KB en `e61af05`, −46 KB en `9d2b77c`) y hoy está dentro de la tolerancia del objetivo.
- **Observaciones de la prueba:**
  - Solo afirma que Luis no ve franja. Pasaría también si la franja no se mostrara a nadie, o si la tarea del Setup no hubiera avisado: en E14 sigue pasando sin aviso.
  - E6 muestra que hoy Rosa sí la ve.
- **Qué hacer:** verificar en el mismo test que Rosa ve la franja (control positivo) y que la reserva quedó `PENDIENTE` tras el Setup. Fijar el reloj (C-13).
- **¿Se descarta con certeza?** Hoy sí, por E6. Con el oráculo actual, no frente a cambios futuros.

### AC3: Contenido y acciones del mensaje

#### Caso AC3-001 · Resumen de la reserva en el mensaje

- **Salud:** 0 (sin PASSED).
- **Resultado:** FAILED en los 23 commits desde `da01bef`, siempre con `assert 'Grabación de clase' in 'Hola, Rosa Pérez: …'`.
- **Veredicto:** Defecto real (D-4), con matiz de alcance (S-2).
- **Por qué:** el correo incluye `#N`, el área y el horario, pero no el motivo (E4 y la plantilla). Pasan las dos primeras aserciones y falla la tercera.
- **Observaciones de la prueba:**
  - **Oráculo débil de la fecha:** `str(reserva.fecha.day) in cuerpo` busca solo el número del día. E4 muestra que, sin la fecha, el cuerpo ya contiene 1, 2, 4, 8, 9, 10 y 20 (por `#1`, `08:10`, `09:40`, las direcciones y el plazo). En esos días la aserción no puede fallar. El caso pide "la fecha en palabras".
  - **Fecha imposible:** el mensaje del CSV muestra "el domingo 20 de diciembre", una reserva en domingo con el bloque del lunes (C-13).
- **Qué hacer:**
  - Reportar D-4 y confirmar el alcance con el equipo.
  - Fijar el reloj y afirmar la fecha literal (por ejemplo, "el lunes 21 de diciembre").
  - `!sin_passed`.
- **¿Se descarta con certeza?** Que el motivo no está, sí. Que sea un defecto del criterio, depende de la decisión de alcance.

#### Caso AC3-002 · Botones «Confirmar asistencia» y «Cancelar reserva»

- **Salud:** 0 (sin PASSED).
- **Resultado:** FAILED en los 23 commits desde `da01bef`, siempre con `assert 'Confirmar asistencia' in 'Hola, Rosa Pérez: …'`.
- **Veredicto:** Defecto real (D-3).
- **Por qué:** el correo es solo texto plano, sin alternativa HTML y sin las dos etiquetas (E4). ADR-03-02 lo registra como "hoy falla".
- **Observaciones de la prueba:** cuando exista el HTML, el oráculo actual quedará débil:
  - `"Confirmar asistencia" in contenido` pasaría con el texto en cualquier lugar, no necesariamente en un botón con la dirección de la acción;
  - las direcciones se buscan solo por la ruta (`/solicitar/mis-solicitudes/<id>/confirmar/`), así que pasarían con enlaces relativos, y el caso pide "direcciones completas".
- **Qué hacer:**
  - Reportar D-3.
  - Fijar `URL_BASE` con `override_settings` y afirmar el enlace completo dentro de la alternativa HTML (`<a href="https://…/confirmar/">Confirmar asistencia</a>`) y en el texto plano.
  - `!sin_passed`.
- **¿Se descarta con certeza?** Sí (E4 y la lectura de `avisar`).

#### Caso AC3-003 · Botones abiertos sin sesión iniciada

- **Salud:** 80. Bajo 100: `memoria_peak_mb` 0, `memoria_final_mb` 0.
- **Resultado:** PASSED en los 23 commits desde `da01bef`. Podría pasar desde `73fdaab` (E13).
- **Veredicto:** Resultado real, salud FP (C-1, C-3, C-7).
- **Por qué:**
  - Pico de 0,440 a 0,445 MB en `9d2b77c` (+5 KB, global). La tolerancia es 0 KB, porque casi todas las diferencias entre commits son 0, y el objetivo es el mínimo (0,440). Un salto de 5 KB deja la métrica en 0.
  - Las consultas pasan de 11 a 13 en `2aa7fc9` (C-3, E8) sin bajar la salud, porque la mediana ya es 13.
- **Observaciones de la prueba:**
  - Las 13 consultas medidas son del ingreso de US-01. El `GET` de la acción sin sesión no consulta nada (E7). Es coherente con el caso, que trata de volver a la acción después de ingresar.
  - Oráculo literal (`Location` y `HX-Redirect`).
  - Es el único test de US-03 que pierde historial por anacronismo: 15 commits (C-7).
- **Qué hacer:** C-1 y C-3. Importación diferida y `_reserva` sin `fecha__isnull` (C-7).
- **¿Se descarta con certeza?** Sí: `9d2b77c` es global (14 tests) y el +2 de `2aa7fc9` se reprodujo (E8).

#### Caso AC3-004 · Botones usados sobre una reserva ajena

- **Salud:** 83. Bajo 100: `memoria_peak_mb` 14, `memoria_final_mb` 18.
- **Resultado:** PASSED en los 23 commits desde `da01bef`.
- **Veredicto:** Resultado real, salud FP (C-1, C-5, C-11).
- **Por qué:**
  - Pico de 0,375 MB, con objetivo `min_especial` en 0,374 (`561bba1`).
  - 0,379 en `9d2b77c` (+4 KB) y 0,380 en `fe9d8f1` (US-08, +1 KB); hoy, 0,380.
  - En `memoria_final_mb` el objetivo es el promedio de `725d165` (0,2465).
  - 17 consultas constantes; 9 duplicadas (C-12).
- **Observaciones de la prueba:**
  - Oráculo literal y fuerte: cuatro `404`, uno por cada combinación de `GET`/`POST` y confirmar/cancelar, y el estado sin cambio. La vista filtra por `Solicitud.objects.de(request.user)`.
  - La reserva está en `NO_HABILITADA`. Sería más fiel al criterio usar una ya recordada (`PENDIENTE`), que es la que tiene enlaces en un correo.
  - `refresh_from_db` en Ejecución (C-11).
- **Qué hacer:** C-1, C-5 y C-11. Opcional: reserva en `PENDIENTE`.
- **¿Se descarta con certeza?** Sí: el salto principal es el global de `9d2b77c` y el resto está dentro del ruido.

#### Caso AC3-005 · Robustez ante caracteres especiales o maliciosos

- **Salud:** 97. Bajo 100: `memoria_peak_mb` 87, `memoria_final_mb` 87.
- **Resultado:** PASSED en los 23 commits desde `da01bef`.
- **Veredicto:** Sano. Salud FP menor (C-1). Cobertura parcial.
- **Por qué:**
  - Pico +28 KB en `e61af05` (reestilo; toca 4 líneas de `confirmar.html` y `cancelar.html`), −51 KB en `9d2b77c` (objetivo `min_especial` 0,562) y +6 KB en `fe9d8f1`. Hoy, 0,569.
  - 14 consultas constantes.
  - Las dos aserciones pueden fallar: exigen que el motivo aparezca escapado.
- **Observaciones de la prueba:** el criterio [005] pide proteger "el mensaje y las páginas", y CU-05 (curso 3b) traza a este caso que "el correo los muestra como texto". El test solo abre las páginas. Hoy el motivo ni siquiera está en el correo (E4), así que la parte del correo no está cubierta. Cuando se corrijan D-3 y D-4 (HTML con motivo y una plantilla de texto con `autoescape off`), lo necesitará.
- **Qué hacer:** C-1. Agregar al caso la lectura del correo (texto y HTML) con el motivo malicioso, en el mismo pull request que corrija D-3 y D-4.
- **¿Se descarta con certeza?** Para las páginas, sí. Para el correo, no hay prueba.

### AC4: Resultado de confirmar o cancelar

#### Caso AC4-001 · Confirmación de la asistencia

- **Salud:** 100.
- **Resultado:** PASSED en los 23 commits desde `da01bef`.
- **Veredicto:** Sano.
- **Por qué:**
  - 18 consultas constantes: 6 del `POST` de confirmar, 11 de Mis solicitudes al seguir la redirección y 1 de `refresh_from_db` (E11).
  - La memoria (+22 KB en `e61af05`, −47 KB en `9d2b77c`) termina en su mínimo.
- **Observaciones de la prueba:**
  - Oráculo literal: cadena de redirección a `?vista=proximas`, aviso exacto, estado y su texto «Confirmada».
  - La página de éxito es Mis solicitudes (ADR-03-02), así que medir la redirección es parte del caso, aunque es código de US-09 (C-4 latente).
  - El Setup corre la tarea, pero no comprueba que la reserva quedó `PENDIENTE`. Como `confirmar_solicitud` acepta también `NO_HABILITADA`, el test pasaría con su precondición falsa (E14).
  - `refresh_from_db` en Ejecución (C-11).
- **Qué hacer:** fijar el estado `PENDIENTE` con `update` en el Setup, en vez de depender de la tarea, o comprobarlo. C-11.
- **¿Se descarta con certeza?** Sí.

#### Caso AC4-002 · Cancelación de la reserva

- **Salud:** 60. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 0, `memoria_final_mb` 0.
- **Resultado:** PASSED en los 23 commits desde `da01bef`.
- **Veredicto:** Resultado real, salud FP (C-4, C-2, C-1).
- **Por qué:**
  - Consultas: 41 → 43 en `d7a12ff` (US-02) → 45 en `7770bef` (US-05), +2 lecturas cada vez. E9 las ubica: +1 en cada una de las dos llamadas a `horarios_ofrecidos`. El `POST` de cancelar se mantiene en 26.
  - Pico: +67 KB y +152 KB en esos mismos commits, en el paso de horarios.
  - Sin la memoria, la salud es 75. Las dos métricas de consultas siguen en 0 por código de US-02 y US-05.
- **Observaciones de la prueba:**
  - El oráculo es fuerte: aviso literal, estado, horario de nuevo ofrecido a otro solicitante y correo al validador.
  - La consulta "antes" es una precondición y puede ir al Setup.
  - La consulta "después" necesita una petición y el protocolo no permite peticiones en Verificación, así que su costo (US-02, US-05) debe quedar anotado en las Notas.
- **Qué hacer:** mover `horarios_ofrecidos` "antes" al Setup, anotar la consulta "después" como X en las Notas, C-1 y C-2.
- **¿Se descarta con certeza?** Sí: E9 reproduce las cifras exactas del CSV en los cuatro commits y muestra que el paso de US-03 no cambia.

#### Caso AC4-003 · Protección frente a aperturas automáticas del enlace

- **Salud:** 98. Bajo 100: `memoria_peak_mb` 88, `memoria_final_mb` 87.
- **Resultado:** PASSED en los 23 commits desde `da01bef`.
- **Veredicto:** Posible FP del resultado (aserción del formulario). Salud FP menor (C-1).
- **Por qué:**
  - **Sobre el resultado:** `dom(respuesta).primero("form", method="post")` devuelve el primer formulario `POST` de la página, que es el de «Cerrar sesión» (`action="/logout/"`). Ese formulario está antes que el de la acción en `solicitudes/_base.html` desde antes de `da01bef`, y en `_banda.html` desde `e61af05`. En los 23 commits, la aserción nunca miró el formulario de la acción, y pasaría también en una página sin él, como Mis solicitudes (E10). La otra aserción, que la reserva sigue `NO_HABILITADA`, sí es real y puede fallar.
  - **Sobre la salud:** +26 KB en `e61af05`, −50 KB en `9d2b77c` (objetivo `min_especial` 0,560) y +5 KB en `fe9d8f1`; hoy, 0,566. 15 consultas constantes.
- **Observaciones de la prueba:** el caso pide "un formulario `POST` para la acción". El oráculo debería localizarlo por su botón o por estar dentro del contenido principal, y comprobar que envía a la misma dirección.
- **Qué hacer:** buscar el formulario cuyo botón dice «Confirmar asistencia» o «Cancelar reserva» y afirmar que su `action` está vacío o es la dirección de la acción. `refresh_from_db` a Verificación (C-11). C-1.
- **¿Se descarta con certeza?** No con el test actual. E10 muestra que hoy el formulario de la acción existe, así que el comportamiento es correcto, pero la prueba no lo garantiza.

#### Caso AC4-004 · Acción repetida o fuera de plazo

- **Salud:** 97. Bajo 100: `memoria_peak_mb` 89, `memoria_final_mb` 85.
- **Resultado:** PASSED en los 23 commits desde `da01bef`.
- **Veredicto:** Sano. Salud FP menor (C-1).
- **Por qué:**
  - Pico +29 KB en `e61af05`, −50 KB en `9d2b77c` y +5 KB en `fe9d8f1`; hoy, 1,066 frente al mínimo 1,060.
  - 56 consultas constantes: tres `POST` que siguen la redirección a Mis solicitudes. 28 duplicadas (C-12).
- **Observaciones de la prueba:**
  - Mensajes literales para las tres acciones rechazadas y estados sin cambio.
  - La reserva "de hoy" lleva siempre el bloque del lunes, aunque hoy sea otro día (en P1 era sábado): estado imposible (C-13). No altera el resultado, porque `puede_confirmarse` solo mira la fecha.
  - `refresh_from_db` en Ejecución (C-11). Las tres redirecciones miden Mis solicitudes (C-4 latente).
- **Qué hacer:** C-1, C-11. Crear la reserva de hoy con el bloque del día, con el reloj fijado en un día de semana.
- **¿Se descarta con certeza?** Sí.

#### Caso AC4-005 · Confirmar y cancelar a la vez

- **Salud:** 82. Bajo 100: `memoria_peak_mb` 8, `memoria_final_mb` 8.
- **Resultado:** PASSED en los 23 commits desde `da01bef`.
- **Veredicto:** Resultado real, salud FP (C-1). Concurrencia simulada en secuencia (ADR-G-12).
- **Por qué:**
  - Pico de 0,555 a 0,552 MB en `d7a12ff` (objetivo `min_especial`) y +9 KB en `9d2b77c` (0,563).
  - Tolerancia de 0,5 KB (pico) y 1,3 KB (final), es decir, menos de un paso de resolución.
  - 36 consultas constantes.
- **Observaciones de la prueba:**
  - El resultado es real para el orden secuencial: confirmar y después cancelar deja cancelada, y cancelar y después confirmar también (la confirmación es un `UPDATE` condicionado).
  - El choque real no se prueba: `select_for_update` no bloquea en SQLite y los dos `POST` no son simultáneos. Está aceptado en ADR-G-12 (opción 1).
  - No se afirman las respuestas, por ejemplo el aviso "ya no se puede confirmar" de la segunda acción.
- **Qué hacer:** C-1. Opcional: afirmar el aviso de la acción rechazada.
- **¿Se descarta con certeza?** La salud, sí (`9d2b77c` es global). El comportamiento con concurrencia real, no: queda fuera del alcance por ADR-G-12.

---

## 7. Salud global recalculada

Calculada con la reimplementación M1 sobre el mismo CSV:

| Escenario | Tests | Salud global |
| --- | --- | --- |
| Informe de la herramienta (todos, sin excluir nada) | 20 | 67,4 (informe: 67) |
| Regla del protocolo: excluir los no implementados (`sin_passed`; no hay ninguno) y dejar los 5 defectos en 0 (`!sin_passed`) | 20 | **67,4** |
| Solo los tests con algún PASSED (antigua exclusión de todos los `sin_passed`, o `.md` sin `!sin_passed` con la herramienta anterior a `c7d06e8`) | 15 | 89,9 |
| Los 15 tests, sin las métricas de memoria (C-1) | 15 | 98,3 |
| Los 15 tests, sin memoria y con `consultas_db` = lectura + escritura (C-1 y C-3) | 15 | **98,3** |
| Los 20 tests, sin memoria y con `consultas_db` = lectura + escritura, con los 5 defectos en 0 | 20 | 73,8 |

- **Tests de los 15 que quedan bajo 100 en el último escenario de 15:** AC4-002, con 75. La causa restante es C-4: las dos llamadas al asistente de US-02 en Ejecución, con +1 lectura cada una en `d7a12ff` y `7770bef`.
- **Previsión, no calculada sobre el CSV:** con C-4 corregido en AC4-002, los 15 tests quedarían en 100 y la global con los 5 defectos en 0 sería 75,0. El `POST` de cancelar, que es lo único de US-03 en esa Ejecución, mide 26 consultas en los cuatro commits de E9.
- **C-3 no cambia ninguna cifra en US-03.** El único salto de `SAVEPOINT`/`RELEASE` (AC3-003) ya está absorbido por la mediana.

---

## 8. Recomendaciones ordenadas

| N.º | Qué | Dónde | Resuelve | Prioridad |
| --- | --- | --- | --- | --- |
| 1 | Reportar D-1 (días corridos en vez de hábiles) | Desarrollo, `solicitudes/services.py` (`recordar_confirmaciones`) | AC1-001, AC1-002, AC1-006 | Alta |
| 2 | Fijar el reloj en un día de semana a las 10:00 y crear las reservas en días hábiles con su bloque, en los 10 tests que corren la tarea con el reloj real, antes de corregir D-1 y D-2 | AC1-003, AC1-004, AC1-005, AC2-001 a AC2-004, AC3-001, AC3-002, AC4-001; `_reserva` | C-13 (5 falsos negativos y 3 pruebas vacías previstos en E14) | Alta |
| 3 | Reportar D-3 (correo sin HTML ni botones) | Desarrollo, `notificaciones/services.py` y plantillas | AC3-002 | Media |
| 4 | Corregir el oráculo del formulario de la acción | AC4-003 | Posible FP del resultado (E10) | Media |
| 5 | Control positivo en los casos negativos | AC1-003 (una reserva válida), AC2-004 (Rosa ve la franja) | Oráculos que no pueden fallar | Media |
| 6 | Cubrir el correo con datos maliciosos al implementar D-3 y D-4 | AC3-005 | Criterio [005], CU-05 3b | Media |
| 7 | Piso de tolerancia de memoria ≥ 8 KB, memoria en bytes o con 6 decimales y en las 5 repeticiones | `qa-metricas`, `src/conftest.py`, runner | C-1 (10 tests, más AC4-002) | Alta |
| 8 | Que `conftest.py` conserve el historial si el CSV tiene columnas extra | `src/conftest.py` | C-10 (confirmado en la copia) | Alta (riesgo de pérdida de datos) |
| 9 | Excluir las filas copiadas de σ, de la mediana de memoria y de `min_especial` | `qa-metricas` | C-5 (objetivos de AC1-004, AC1-005 y AC2-001) | Media |
| 10 | Tolerancia mínima en conteos y `min_especial` sin conteos | `qa-metricas` | C-2 (AC4-002) | Media |
| 11 | Mover `horarios_ofrecidos` "antes" al Setup y anotar la consulta "después" como X | AC4-002 | C-4 | Media |
| 12 | Escribir `!sin_passed` en los 5 casos con defecto, y decidir si `sin_passed` vuelve a excluir | `.md` de la historia; equipo | C-8, C-9 | Media |
| 13 | Reportar D-2 (avisos de madrugada) y agregar a AC1-002 una reserva del viernes | Desarrollo (`recordar_confirmaciones` o el comando); AC1-002 | D-2 sin caso que lo detecte | Baja |
| 14 | Reportar D-4 (motivo en el resumen) y confirmar el alcance | Desarrollo, `recordatorio.txt`; equipo | AC3-001 | Baja |
| 15 | Fecha literal en AC3-001 y enlace completo con `URL_BASE` fijo en AC3-002 | AC3-001, AC3-002 | Oráculos débiles | Baja |
| 16 | Mensajes en las aserciones | AC1-001, AC1-002, AC1-006 | Lectura del CSV (5.3) | Baja |
| 17 | Fijar `PENDIENTE` con `update` en el Setup en vez de depender de la tarea | AC2-003, AC2-004, AC4-001 | Precondiciones no comprobadas | Baja |
| 18 | Importación diferida de `recordar_confirmaciones` y `_reserva` sin `fecha__isnull` | `.py` de la historia | C-7 (AC3-003 gana 15 commits) | Baja |
| 19 | Excluir `SAVEPOINT`/`RELEASE` de `consultas_db` | `src/conftest.py` | C-3 (sin efecto hoy en US-03) | Baja para US-03 |
| 20 | Mover `refresh_from_db` a Verificación (salvo `sin_marca` de AC1-005) | AC1-001, AC1-002, AC1-005, AC3-004, AC4-001 a AC4-005 | C-11 | Baja |
| 21 | Anotar en las Notas la parte del costo que es Mis solicitudes (US-09) | AC2-002, AC2-003, AC2-004, AC4-001, AC4-004 | C-4 latente | Baja |
| 22 | Fecha del commit en el informe | `qa-metricas` | C-6 | Baja |
| 23 | Actualizar CU-05 ("Estado" no menciona los fallos de AC1; "Comentarios" dice que correr cada hora cumple, sin la regla de las 08:00) y `uso.md` ("dos enlaces") cuando se corrijan D-1 a D-3 | `docs/casos-de-uso.md`, `docs/uso.md` | Documental | Baja |

---

## 9. Referencias

- Protocolo QA (`docs/tests/protocolo-qa.md`):
  - 4.2 (campos y etiquetas), 4.3 (fases, fecha fija, estados posibles);
  - 5.3 (oráculos y mensajes), 5.4 (historial e importaciones), 5.5 (casos sin implementar);
  - 6.3 (cuidados), 6.4 (cálculo de salud);
  - 7.1 a 7.4 (auditoría, falsos positivos conocidos, `sin_passed`, reproducción);
  - 9.1 (prioridades); 13.1 a 13.3 (scripts).
- Decisiones de US-03 (`docs/adr/adr-us-03-notificacion-para-confirmar-la-reserva.md`):
  - ADR-03-01: días hábiles y avisos desde las 08:00. Casos AC1-001, AC1-002, AC1-006; D-1 y D-2.
  - ADR-03-02: correo HTML con botones y confirmación en dos pasos. Casos AC3-002, AC4-001, AC4-003; D-3.
- Decisiones generales (`docs/adr/adr-general.md`):
  - ADR-G-05: qué cuenta como inasistencia. Consecuencia de D-1.
  - ADR-G-09: plazo configurable, 2 por defecto. Caso AC1-006.
  - ADR-G-12: concurrencia simulada en secuencia. Caso AC4-005.
  - ADR-G-14: literales de funciones no implementadas. Revisado: no cubre casos de US-03.
- Otros documentos: `docs/casos-de-uso.md` (CU-05), `docs/uso.md` ("El recordatorio"), `docs/despliegue.md` (contenedor de tareas), `docs/tests/us-04-panel-de-administrador.md` (repite la regla de días hábiles y de las 08:00).
- Commits de `main` citados:
  - `e940d8f`, `f357707`, `53e9928` (inicio del historial);
  - `73fdaab` (#29), `8d11c4c` (#43), `da01bef` (#44), `29a9106` (#45), `48375c8` (#46);
  - `b906a21` (#47), `b706282` (#48), `e61af05` (#49), `72ac1e6` (#50), `2aa7fc9` (#51);
  - `be6edc7` (#52), `561bba1` (#53), `d7a12ff` (#54), `0190b2b` (#55), `725d165` (#56);
  - `9d2b77c` (#57), `fe9d8f1` (#58), `50acfac` (#59), `63c714a` (#60), `287be7d` (#61);
  - `e6f50ac` (#62), `69c938b` (#63), `eed76db` (#64), `7770bef` (#65), `d9c19fc` (#66).
- Commits de la rama de pruebas citados: `6d66af7` (implementa los casos de US-03), `5027214` (aplica los ADR a criterios y casos).
- Herramienta: `qa-metricas`, `src/domain.js` (`scoreMetric`, `toleranciaRuido`, `aplicarAlcanceMetricas`); `features/runner/pytest_history_oev.sh` (`-p no:randomly`, `QA_MEMORIA` solo en la primera repetición); commit `c7d06e8` (quita la exclusión de `sin_passed`).
