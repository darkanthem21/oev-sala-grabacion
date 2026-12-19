# Conclusiones del cruce: informe US-04 (d9c19fc) frente a casos y pruebas

| Dato | Valor |
| --- | --- |
| Fecha del análisis | 2026-12-19 |
| Rama | `fix/casos-prueba` (sobre `main` en `d9c19fc`) |
| Informe analizado | `docs/tests/informe_us-04_d9c19fc.md` (31 tests, 62 commits, salud global 58/100, 0 omitidos) |
| Datos crudos | `docs/tests/1-us-04.csv` (7908 filas, 20 columnas) |
| Casos documentados | `docs/tests/us-04-panel-de-administrador.md` |
| Implementación de las pruebas | `src/configuracion/tests/test_panel_de_administrador.py` |
| Código revisado (solo lectura) | `src/configuracion/models.py` (`Parametros`, `CambioParametro`), `src/configuracion/forms.py`, `src/configuracion/services.py` (`guardar`), `src/configuracion/views.py` (`reglas`, `solo_administradores`), `src/agenda/views.py` (`_contexto`, `_responder`), `src/agenda/models.py` (`Bloque`, `jornada`, `plantilla_semanal`), `src/agenda/services.py`, `src/solicitudes/services.py` (`recordar_confirmaciones`), `src/conftest.py`, `src/utiles_pruebas.py` |
| Decisiones revisadas | `docs/adr/adr-us-04-*.md`, `docs/adr/adr-general.md` (ADR-G-04, G-06, G-07, G-08, G-09, G-14, G-16), `docs/adr/adr-us-03-*.md` (ADR-03-01), `docs/casos-de-uso.md` (CU-08) |
| Motor de salud revisado | repositorio `qa-metricas`, `src/domain.js` (`scoreMetric`, `toleranciaRuido`) |

Este documento es la única salida del análisis. No modifica el `.md` de la historia, el `.py`, el CSV, el informe de la herramienta ni los ADR. Por eso no usa el formato de los documentos de pruebas: lo que aquí se propone cambiar en esos archivos queda como recomendación.

## Contenido

1. Cómo leer este informe (y supuestos)
2. Resumen
3. Método y pruebas realizadas
4. Causas transversales (C-1 a C-12)
5. Defectos reales (D-1 a D-4) y observaciones reales menores (R-1, R-2)
6. Análisis test por test
7. Salud global recalculada
8. Recomendaciones ordenadas
9. Referencias

---

## 1. Cómo leer este informe

Cada test se juzga en dos niveles, porque pueden ser falsos por separado:

- **Resultado** (PASSED, FAILED o SKIPPED): ¿el test pasa o falla por la razón que dice probar? Un **falso positivo del resultado** es un test que pasa aunque el criterio no se cumple, o que falla por algo que no es un defecto.
- **Salud** (las métricas del informe): ¿la baja de salud refleja un cambio real del código de US-04? Un **falso positivo de salud** es una métrica baja que no se debe a US-04: un artefacto de la herramienta, código de otra historia medido dentro del test, ruido de medición.

Veredictos usados:

| Veredicto | Significado |
| --- | --- |
| **Sano** | Resultado real y salud real (100). |
| **Resultado real, salud FP** | El test prueba lo que dice, pero la salud baja por causas ajenas a US-04. |
| **Defecto real** | El test falla y el defecto se confirmó por una segunda vía (protocolo 7.4). |
| **No implementado** | Test en `skip` o `decision_pendiente` en todos los commits donde se pudo colectar: la funcionalidad no existe o no está decidida. Su 0 no es un defecto. |
| **Posible FP del resultado** | El test pasa, pero su oráculo es débil o contradice el criterio vigente. |

Las causas que se repiten en muchos tests se explican una vez en la sección 4 (C-n) y cada test las cita. Los códigos R, X, V y FP son los del protocolo QA, sección 7.1. Las causas C-1 a C-12 llevan el mismo número que en el análisis de US-01 para que se puedan comparar, pero cada una se volvió a verificar con los datos de US-04: una no se confirma (C-3) y otras cambian de forma (C-7, C-9).

### Supuestos de este análisis

El encargo no permite preguntas. Las ambigüedades se resolvieron así:

- **S-1. AC3-002 (rechazo de pendientes al cambiar un bloque).** El texto de AC3 dice que los cambios "no deben invalidar las ya enviadas". El caso [002] solo pide que "conservan el horario con que se pidieron y no se modifican en silencio", y su nota aplica la regla de US-17 AC4 (las pendientes se rechazan con aviso por correo). CU-08, curso 3a, dice que "las solicitudes ya enviadas conservan el horario con que se pidieron", sin hablar de rechazo. No hay ADR que resuelva el cruce. Se clasifica como **Posible FP del resultado** (el test certifica un rechazo que el texto general de AC3 prohíbe) y no como defecto, hasta que el equipo decida.
- **S-2. Tests con salud 97 o 98.** Se clasifican como "Resultado real, salud FP" y no como "Sano", porque la baja tiene una causa identificada y ajena (C-1, C-2). "Sano" se reserva para salud 100.
- **S-3. Prioridad de AC4-002 (D-4).** Que los bloques sean "parámetros" de AC4 viene de la nota del caso ("El AC1 cuenta los bloques entre los parámetros del panel") y de CU-08, paso 5. No hay ADR. Por eso queda en **Media** y no en Alta: el flujo principal de AC4 (parámetros de Reglas) sí registra.
- **S-4. AC5-004 en la regla del protocolo.** Tiene 6 commits PASSED, así que no es `sin_passed` y entra a la salud global con su valor (30). Como esos PASSED son falsos (E5), se da también la cifra con AC5-004 en 0.
- **S-5. AC1-005 (D-3).** El código que falla es de US-03 (`recordar_confirmaciones`), pero el caso de US-04 exige que el recordatorio use el plazo configurado, y el plazo se cuenta en días hábiles por ADR-03-01 (aceptado) y por el texto vigente de US-03 AC1. Se cuenta como defecto real que se manifiesta en US-04, de prioridad Media (funcionalidad que depende de otra historia, protocolo 9.1).
- **S-6. Código analizado.** `git diff d9c19fc` sobre `src/` solo muestra cambios en `src/uso/checkout/README.md`, `pytest.ini` (+1 línea) y `src/utiles_pruebas.py` (+393 líneas, ayudas de prueba). Las reproducciones se hicieron sobre `git archive` de cada commit con el `utiles_pruebas.py` de la rama, igual que hace el runner.

---

## 2. Resumen

1. **De los 31 tests: 4 fallan por defectos reales, 5 no están implementados, 22 pasan.** Los 4 defectos se confirmaron fuera de pytest:
   - AC5-004: el panel guarda los términos vacíos o con solo espacios (D-1, Alta).
   - AC7-003: el máximo de bloques por solicitud no se aplica en ninguna parte (D-2, Alta).
   - AC1-005: el recordatorio cuenta el plazo en días corridos y no en hábiles (D-3, Media).
   - AC4-002: agregar, cambiar o quitar un bloque no deja registro de quién y cuándo (D-4, Media).
2. **Ninguna baja de salud de los 22 tests que pasan se debe a una regresión del código de US-04.** Se explican por:
   - la tolerancia de memoria, más estrecha que el ruido (C-1), y el objetivo puesto en un mínimo de memoria de `9d2b77c` (C-2);
   - dos saltos de consultas de otras historias, reproducidos paso a paso (E7): `d7a12ff` (US-02, +1 lectura por vista del solicitante y +4 en el paso 3 del asistente) y `7770bef` (bloques por área de US-05, +3 en cada render del panel y +2 a +4 al guardar un bloque);
   - las vistas del solicitante (US-02) y la aprobación (US-07) medidas en Ejecución (C-4).
3. **El 58/100 global no es comparable con el protocolo** (C-8). La herramienta da 57,97. Con la regla del protocolo (excluir los 5 no implementados y dejar los defectos sin PASSED en 0) da **69,1** (68,0 si AC5-004 también se deja en 0).
   - Los 22 tests que pasan suman 80,3; sin memoria, 88,6; sin memoria y descontando los saltos X de consultas, **97,8**. Lo que queda bajo 100 es `tiempo_db_total_s` de 4 tests, que acompaña al salto de `7770bef`.
4. **El historial es casi todo anacrónico (C-7).** Los 39 primeros commits son ERROR de colección porque el archivo importa a nivel de módulo `recordar_confirmaciones`, que llega con US-03 en `da01bef`. Además, hasta `2aa7fc9` (US-08) el panel exigía `is_staff` y la ayuda `_admin()` no lo da, así que de `da01bef` a `e61af05` casi todo falla. La ventana útil es de 17 commits en la mayoría de los tests.
5. **Dos tramos de PASSED son falsos.** De `da01bef` a `e61af05`, AC5-004 y AC3-003 pasaron sin que la petición llegara a la vista (302 al ingreso de configuración, E5). En AC5-004 eso además fija la referencia de salud en 6 consultas, y su 30 no significa nada.
6. **Un test que pasa tiene riesgo de falso positivo del resultado:** AC3-002 certifica que la solicitud pendiente queda rechazada, y AC3 dice que los cambios no deben invalidar las ya enviadas (S-1). Además hay huecos de oráculo que no cambian el veredicto, porque el comportamiento se verificó aparte: AC1-003 (cruce, E9), AC3-003 (no comprueba el guardado, E10), AC2-004 (acepta el reemplazo silencioso, E10).
7. **Observaciones reales menores:** el panel de la jornada lee la plantilla semanal dos veces por render (R-1, Baja). `Parametros(...).save()` reemplaza la fila vigente con los valores por defecto en los campos no indicados (R-2, Baja).
8. **Riesgo operativo:** el CSV tiene 20 columnas y `conftest.py` lo reescribe si no son sus 19 (C-10). En este análisis nunca se ejecutó pytest en el repositorio y la integridad se verificó con `sha256sum`.

---

## 3. Método y pruebas realizadas

| N.º | Prueba | Resultado |
| --- | --- | --- |
| M1 | Reimplementación del motor de salud de `qa-metricas` (`scoreMetric` con el último valor aunque haya fallado, objetivo en la mediana de los PASSED o `min_especial`, `toleranciaRuido` con PISO y 2σ, duplicadas absolutas, global sin exclusiones desde `c7d06e8`) sobre el CSV | Los 31 tests dan la misma salud que el informe. Global 57,97, que el informe redondea a 58. Se usa para los escenarios de la sección 7. |
| M2 | Serie por commit de cada métrica y commits donde cambia, con clasificación R/X/V/FP de cada salto | Saltos de consultas en `d7a12ff` y `7770bef` (X), de lecturas en `2aa7fc9` solo en AC1-007 (X), de memoria en `9d2b77c`, `7770bef` y otros (sección 4). La serie de sentencias que no son lectura ni escritura es constante en cada test: C-3 no aplica. |
| M3 | Tramos de resultado por commit, con el mensaje de error de cada tramo, verificados de nuevo contra el CSV al cerrar el informe | 39 commits ERROR (0 a 38), 6 commits FAILED de `da01bef` a `e61af05` en 20 tests, PASSED desde `2aa7fc9` en 17; fallos persistentes del oráculo en AC1-005, AC4-002 y AC7-003; AC5-004 pasa 6 commits y falla 17 (C-7). |
| M4 | Ruido de memoria: 125 pares de filas reales y copiadas del mismo commit, y 116 pares de commits consecutivos sin cambios de código ejecutable (`b906a21`, `725d165`, `50acfac`, `69c938b`, `eed76db`, `d9c19fc`) | Pares copiados: `memoria_peak_mb` mediana 1,02 KB, p90 5,12, máximo 9,22 (50 pares en 0); `memoria_final_mb` mediana 1,02, p90 3,07, máximo 8,19. Código idéntico: peak mediana 1,02, p90 6,14, máximo 9,22. Las tolerancias de memoria que usa la herramienta van de 0 a 8,05 KB, mediana 2,15 KB (C-1). |
| M5 | Lectura completa del `.md` (7 criterios, 31 casos con sus notas), del `.py` (31 funciones y ayudas) y del código de `main` listado en la cabecera | Observaciones de oráculo, alcance y fase en cada test (sección 6); conflicto de criterio de AC3-002 (S-1). |
| E1 | Script Django fuera de pytest sobre `d9c19fc`: `POST` de Reglas con términos `''`, `'   '` y `'\n\t '` | Las tres veces: `200`, aviso "1 cambio guardado. Rigen para las solicitudes nuevas; las ya enviadas no cambian.", términos guardados como `''` y 1 registro nuevo de `CambioParametro`. En el paso 3 del asistente la región de términos queda vacía y la casilla de aceptación sigue presente (D-1). |
| E2 | Mismo arranque: máximo por solicitud guardado en 2 y solicitud de 3 bloques por el asistente | El máximo queda en 2. El paso 1 con 3 bloques responde `302` a `/solicitar/?paso=2`; el flujo completo registra la solicitud con 3 bloques, PENDIENTE. `Solicitud` no tiene ningún campo de marca o tope. `max_bloques_solicitud` y `tope_mensual` no se leen fuera de `configuracion` (ni en vistas, ni en plantillas, ni en JavaScript) (D-2). |
| E3 | `recordar_confirmaciones` con plazo 2 y reserva el lunes 2027-01-04, con el reloj simulado a las 10:00 | Jueves 2026-12-31: 0 avisadas (el criterio pide 1). Viernes 2027-01-01: 0. Sábado 2027-01-02: 1 (aviso en fin de semana). Con hoy 2026-12-19: plazo 11 (la distancia en días hábiles que calcula el test) da 0; plazo 16 (días corridos) da 1 (D-3). |
| E4 | `POST` que agrega un bloque en la jornada, registrando las escrituras | Solo escribe en `agenda_bloque`. `Bloque` tiene `id`, `dia`, `inicio`, `termino`, `activo`, `fecha` y `areas`: ningún campo de autor ni de fecha de cambio. Solo `Bloqueo` (`bloqueado_por`, `levantado_por`) y `CambioParametro` (`quien`) apuntan a la cuenta, y quedan con 0 filas. `admin@uach.cl` aparece en la página solo en la banda de sesión (D-4). |
| E5 | `GET` y `POST` de Reglas en `e61af05` y en `2aa7fc9`, con un administrador solo por rol (como `_admin()`) y con `is_staff` | `e61af05`, solo por rol: `302` a `/configuracion/entrar/?next=/configuracion/reglas/`; AC5-004 hace 0 escrituras y los términos quedan intactos; en AC3-003 el máximo queda en 3 y la solicitud sigue PENDIENTE con 2 bloques: los dos tests pasan sin llegar a la vista. `e61af05` con `is_staff`: los términos `''` se guardan (el defecto ya existía). `2aa7fc9`, solo por rol: `200` y el defecto aparece. |
| E6 | Suite actual (copia) sobre commits antiguos, tal cual y con dos ajustes (import de `recordar_confirmaciones` dentro de AC1-005 y `_admin()` con `is_staff`) | `8d11c4c` tal cual: ImportError en la colección. `8d11c4c` y `e61af05` ajustados: 22 PASSED y los mismos 4 FAILED (en `8d11c4c`, AC1-005 falla por su propio ImportError). `94b675a`, `2865189` y `09db5d1` ajustados: 13 passed y 13 failed (FieldError por `Bloque.fecha`, que llega en `8d11c4c`; AC4-002 y AC5-004 ya fallan por su oráculo). `dc057b4` y `78208b6`: 4 passed. `812240f`, `283a6c6` y `f6ba198`: error de colección. |
| E7 | Consultas por paso de AC1-001, AC1-003, AC3-002, AC3-004 y AC5-002 en `561bba1`, `d7a12ff`, `eed76db`, `7770bef` y `d9c19fc` (`CaptureQueriesContext`) | Los totales coinciden exactamente con el CSV. `d7a12ff`: +1 `SELECT` de `personas_area` con `usuario_areas` en `bloques_dia`, el calendario y el paso 1 del solicitante; +4 en el `GET` del paso 3 (bloque, bloqueo, 2× `solicitudbloque`); el lado del administrador no cambia. `7770bef`: +2 prefetch de `areas` y +1 `Area.objects.filter(activa=True)` por render del panel; al agregar un bloque +1 lectura de `areas` (`solo_para`) y +1 `SELECT id` de la M2M; al cambiarlo +2 JOIN de áreas y +2 `SELECT id` (`areas.set`); +1 prefetch en el calendario del solicitante. Ejemplos: AC1-001, administrador 16 → 21 y solicitante 8 → 9; AC3-002, 23 → 27 y 34 → 38. |
| E8 | Un solo `GET` del panel en vista semana en `eed76db`, `7770bef` y `d9c19fc` | `eed76db`: 8 consultas, la plantilla semanal leída 2 veces. `7770bef` y `d9c19fc`: 11, con la plantilla 2 veces y el prefetch de áreas 2 veces. `_contexto` llama a `plantilla_semanal()` (`agenda/views.py`, línea 303) y a `jornada()`, que la vuelve a llamar (`agenda/models.py`, línea 314) (R-1). |
| E9 | Respuestas de AC1-003: bloque que se cruza y, como contraste, `POST` con inicio vacío | El cruce devuelve "Se cruza con el bloque de 08:10 a 09:40." en `div.aviso-flotante[role=alert]`. El `POST` con inicio vacío devuelve "Este campo es obligatorio." en el mismo tipo de aviso, así que el oráculo actual del cruce pasaría con un error ajeno. |
| E10 | `d9c19fc`: `Parametros(intentos_maximos=7).save()` sobre una fila con términos propios, y `POST` de Reglas con máximo 1 sobre una solicitud de 2 bloques | Queda 1 fila, pero cambian `intentos_maximos` (5 → 7) y `terminos` ("Texto vigente" → texto por defecto): el `save` reemplaza la fila vigente (R-2). El `POST` responde `200`, el máximo queda guardado en 1 y la solicitud sigue PENDIENTE con 2 bloques. |
| E11 | Consultas de un `GET` de Reglas con un usuario autenticado sin rol de administrador, en `e61af05` y `2aa7fc9` | `e61af05`: 2 `SELECT` (sesión y usuario), `302`. `2aa7fc9`: 3, el tercero `SELECT 1 FROM auth_group JOIN personas_usuario_groups` de `es_administrador`. AC1-007 hace 8 de estas peticiones: explica su +8 lecturas en `2aa7fc9`. |
| P1 | Suite US-04 ejecutada 3 veces sobre una copia del proyecto (`rsync`), `DB_ENGINE=sqlite3`, orden aleatorio de `pytest-randomly` | Las 3 veces: 4 fallan (AC1-005, AC4-002, AC5-004, AC7-003), 22 pasan, 5 se saltan, unos 9 a 10 s. Coincide con la última columna del informe. Fecha de las corridas: 2026-12-19; primera fecha pedible: 2027-01-04. |

Límites del método:

- Las reproducciones y P1 usan SQLite en memoria; el runner usó la base del aislador. En E7 los totales coinciden igual con el CSV, así que la atribución de saltos no depende del motor. Las conclusiones de resultado tampoco.
- La memoria no se puede reproducir con la precisión que usa la herramienta, porque su propio ruido supera la tolerancia (C-1).
- La herramienta `qa-metricas` tiene commits posteriores a `c7d06e8` (`fb9e633`, `c713343`) y un `config.json` con cambios sin commit (ruta del proyecto y secciones del informe). Ninguno toca `scoreMetric`, `toleranciaRuido` ni el PISO; M1 reproduce el informe exacto.

---

## 4. Causas transversales

### C-1. Tolerancia de memoria más estrecha que el ruido (FP)

- **Qué pasa:** `toleranciaRuido` usa para la memoria min(0,1 MB, 2σ), con σ estimada de las diferencias entre commits consecutivos. En US-04 resulta de 0 a 8,05 KB, con mediana 2,15 KB.
- **Ruido medido (M4):** sobre código idéntico la memoria varía 1,02 KB de mediana, 3 a 6 KB en el p90 y hasta 9,2 KB.
- **Una sola muestra:** la memoria se mide en una sola repetición por commit (`QA_MEMORIA`): 441 commits-test con 5 repeticiones, 125 con 3 y 32 con 2, siempre 1 con memoria.
- **Resultado:** de los 23 tests con algún PASSED, 22 tienen la memoria bajo 100 (todos menos AC2-001), y en 13 de ellos la memoria explica toda la baja.
- **Saltos globales que afectan a muchos tests a la vez** (mediana por test):

| Commit | Qué es | Tests afectados | Salto típico | Clasificación |
| --- | --- | --- | --- | --- |
| `9d2b77c` | producción: whitenoise, `settings.py`, `pytest.ini` (PR #57) | 21 | −46 KB | X, global (fija `min_especial`, ver C-2) |
| `725d165` | limpieza del repositorio, solo borra `.gitkeep` (PR #56) | 13 | −3,6 KB | FP: código ejecutable idéntico |
| `be6edc7` | cierre de sesión y puerta (PR #52) | 17 | +3 KB | X |
| `561bba1` | US-12 historial de sanciones; en `configuracion` solo textos de `forms.py` (PR #53) | 16 | +7 KB | X |
| `0190b2b` | auditoría de la interfaz (PR #55) | 17 | +6 KB | X |
| `fe9d8f1` | US-08 primer administrador (PR #58) | 15 | +7 KB | X |
| `d7a12ff` | US-02 publicar solicitantes (PR #54) | 4 (`memoria_final_mb`) | +20 KB | X (ver C-4) |
| `7770bef` | bloques por área de US-05 (PR #65) | 10 | +103 KB | X (ver C-4) |
| `2aa7fc9` | US-08 usuarios (PR #51) | AC3-003 | +389 KB | FP de resultado previo: desde aquí la vista se ejecuta (E5) |

- **Qué hacer:**
  - En la herramienta, poner un piso de tolerancia de memoria no menor a 10 KB (el máximo medido sobre código idéntico es 9,2 KB) o un 2 % relativo.
  - Medir la memoria en todas las repeticiones y tomar la mediana.
  - Restar la línea base con un test de control vacío por commit.
- **Para descartar con certeza** que un salto es de US-04, filtrar la instantánea de `tracemalloc` por archivo (`Snapshot.filter_traces` sobre `src/configuracion/` y las vistas de `src/agenda/`) y comparar solo esas asignaciones.
- **¿Se descarta con certeza hoy?** Que los saltos sean ruido o globales, sí: aparecen a la vez en 13 a 21 tests, en commits que no tocan el panel, y el de `725d165` ocurre con código idéntico. Que no haya además un aumento pequeño propio de US-04 escondido en el ruido, no: con una sola muestra y sin filtro por archivo no se puede afirmar.

### C-2. Conteos sin tolerancia y objetivo en el mínimo histórico (FP)

- **Qué pasa:** los conteos de consultas no tienen PISO, así que su tolerancia es 0 y +1 consulta deja la métrica en 0 (protocolo 7.2). En US-04, `d7a12ff` suma +1 lectura a todo test que abre una vista del solicitante: AC1-001, AC1-002, AC1-004, AC3-004, AC5-002 y AC5-003 pierden `consultas_db` y `consultas_lectura` enteras por eso, antes incluso de `7770bef`.
- **`min_especial` en memoria:** la bajada de unos 46 KB de `9d2b77c` lleva el objetivo de memoria al mínimo de ese commit en 21 tests. Las subidas posteriores de 6 a 8 KB (`0190b2b`, `fe9d8f1` y otros) bastan para dejarlos en 83 a 89 puntos. Así caen al 97 los tests AC1-006, AC2-002, AC2-003, AC3-001, AC3-003, AC4-001, AC4-003, AC4-006 y AC5-001, y al 98 AC4-004. En AC1-003 el mínimo es 1,482 MB (`9d2b77c`) y el valor actual 1,811.
- **Qué hacer:** dar a los conteos una tolerancia mínima de 1 consulta o del 5 %, y no usar `min_especial` cuando el mínimo venga de un commit que no toca la historia.
- **¿Se descarta con certeza?** Sí, con la serie (M2) y las reproducciones de E7: cada salto se ubica en un commit y se lee qué toca.

### C-3. `SAVEPOINT` y `RELEASE` de US-08 contados como consultas (no se confirma en US-04)

- **Hipótesis heredada de US-01:** desde `2aa7fc9` (US-08, PR #51), cada `Usuario.save()` agrega un `SAVEPOINT` y un `RELEASE`, que `conftest.py` cuenta en `consultas_db`.
- **Lo que muestran los datos de US-04:**
  - Ningún test guarda usuarios en Ejecución: el ingreso se hace con `force_login` en Setup.
  - En 17 tests la ventana de PASSED empieza en `2aa7fc9`, así que no hay un "antes" que comparar. En los 5 que pasan desde `da01bef`, la ventana cruza `2aa7fc9` sin salto.
  - La serie `consultas_db − lectura − escritura` es constante dentro de la ventana de cada test (M2). Esas sentencias vienen del `transaction.atomic` de `configuracion.services.guardar`, del `get_or_create` de `Parametros.cargar()` y, en AC4-005, de la administración de Django (6).
- **Conclusión:** C-3 no explica ninguna baja de salud de US-04. La recomendación general de no contar marcadores de transacción en `consultas_db` sigue siendo válida (protocolo 7.2), pero no cambia ninguna cifra de esta historia.
- **¿Se descarta con certeza?** Sí, como causa de baja en US-04.

### C-4. Páginas de otras historias medidas en Ejecución (X)

- **Qué pasa:** para comprobar que un cambio "se refleja al solicitar", varios tests abren en Ejecución vistas del solicitante (US-02) o del validador (US-07):
  - calendario o horarios ofrecidos: AC1-001, AC1-002, AC1-003, AC1-004, AC3-002;
  - asistente de solicitud: AC3-004 (pasos 1), AC5-002 y AC5-003 (paso 3);
  - aprobación del validador: AC3-001.
- **Saltos que heredan (E7):**
  - `d7a12ff` (US-02, PR #54): +1 lectura por vista del solicitante y +4 en el `GET` del paso 3.
  - `7770bef` (bloques por área, US-05 AC6, PR #65): en el panel, +3 por render y +2 a +4 al guardar un bloque; en el calendario del solicitante, +1. Esta parte sí corre en código del panel de US-04, pero la trae una funcionalidad de US-05 (las áreas exclusivas), así que se clasifica X para US-04.
  - `tiempo_db_total_s` sube con esas consultas (AC1-001 de 0,010 a 0,016 s); el promedio por consulta no cambia.
  - Memoria: +103 KB de mediana en `7770bef`, por ejemplo +236 KB en AC1-001 y +146 KB en AC3-004.
- **Efecto:** el test de US-04 hereda el costo de esas historias. Sin esos saltos, los 22 tests que pasan suben de 88,6 a 97,8 sin memoria (sección 7).
- **Qué hacer:** medir en Ejecución solo los `POST` del panel; llevar la consulta del calendario, del asistente o de la aprobación a Verificación, o reemplazarla por una llamada directa al servicio (`horarios_ofrecidos`) cuando el criterio solo pida que el dato cambie.
- **¿Se descarta con certeza?** Sí para los saltos de `d7a12ff` y `7770bef`: se reprodujeron paso a paso y los totales coinciden con el CSV.

### C-5. Muestras copiadas (FP)

- **Qué pasa:** en los commits sin cambios relevantes, el runner ejecuta 2 o 3 repeticiones y copia filas del commit anterior (`mensaje_error` "Muestra copiada de …"). Hay 125 filas copiadas en 10 commits: `0190b2b`, `287be7d`, `48375c8`, `50acfac`, `725d165`, `b906a21`, `be6edc7`, `e61af05`, `e6f50ac` y `eed76db`.
- **Efecto:** como la memoria se mide en una sola repetición, la mediana de esos commits mezcla el valor real con el copiado. No inventan saltos, pero bajan la σ y estrechan la tolerancia de C-1.
- **Qué hacer:** excluir las filas copiadas del cálculo de σ y de la mediana de memoria.
- **¿Se descarta con certeza?** Sí: las filas se identifican por el mensaje.

### C-6. Fechas de ejecución, no de commit (FP de trazabilidad)

- **Qué pasa:** en US-04 la columna de fecha mezcla dos cosas. En los commits 0 a 38 (los que dan ERROR) muestra la fecha del commit; desde `da01bef` muestra la de ejecución del runner (2026-12-18, de 21:33 a 22:00). Por ejemplo, `da01bef` es del 2026-11-02 y `2aa7fc9` del 2026-11-09, pero ambos aparecen con 2026-12-18.
- **Efecto:** no afecta la salud, pero cualquier razonamiento temporal hecho sobre el informe es falso desde `da01bef` (protocolo 7.2).
- **Qué hacer:** que la herramienta muestre siempre la fecha del commit (`git log -1 --format=%cs`).

### C-7. Tramos anacrónicos y ventanas distintas (FP)

Tramos de resultado (M3, verificados contra el CSV):

| Tramo | Commits | Resultado | Causa |
| --- | --- | --- | --- |
| `e940d8f` … `8d11c4c` (0 a 38) | 39 | ERROR en 28 tests; SKIPPED en AC6-001 a AC6-003 | "No module named 'oev.settings'" en `e940d8f` y `f357707`; después, error de colección del archivo. El módulo de prueba importa `recordar_confirmaciones`, que llega con US-03 en `da01bef` (PR #44): un import a nivel de módulo de algo que no existía hace caer los 31 tests (protocolo 5.4). Los `decision_pendiente` se saltan al colectar y el runner los anota como SKIPPED aun con la colección rota. |
| `da01bef` … `e61af05` (39 a 44) | 6 | FAILED en 20 tests (los 17 que hoy pasan desde `2aa7fc9`, más AC1-005, AC4-002 y AC7-003); PASSED en AC1-007, AC2-001, AC2-004, AC3-003, AC4-005 y AC5-004; SKIPPED en los 5 no implementados | Hasta `2aa7fc9` (US-08, PR #51) las vistas del panel usaban `staff_member_required`, y `_admin()` crea un administrador solo por rol, sin `is_staff`: las peticiones reciben `302` al ingreso de configuración (E5). Mensajes: "assert … in []", "pedir_dia", "302 == 200", "date(2027, 1, 4) < date(2027, 1, 4)", AttributeError. |
| `2aa7fc9` … `d9c19fc` (45 a 61) | 17 | PASSED en 22 tests; FAILED en AC1-005, AC4-002, AC5-004 y AC7-003 | Estado actual. |

- **Capa más profunda (E6):** antes de `8d11c4c` (PR #43) no existía `Bloque.fecha`, y las ayudas filtran `fecha__isnull`. Aunque se arreglaran el import y el permiso, los commits anteriores darían FieldError en 13 tests.
- **Prueba de que el tramo es anacrónico y no un defecto antiguo:** en `e61af05` y `8d11c4c`, con los dos ajustes de E6, la suite actual da los mismos 22 PASSED y 4 FAILED que en `d9c19fc`.
- **Efecto:**
  - La salud usa solo filas PASSED, así que el tramo no baja la salud, pero deja ventanas de 17 commits (17 tests) o 23 (5 tests).
  - Dos PASSED del tramo intermedio son falsos: AC5-004 y AC3-003 pasan sin llegar a la vista (E5). En AC5-004 eso fija la referencia de salud (sección 6).
- **Qué hacer:**
  - Mover el import de `recordar_confirmaciones` dentro de AC1-005 (protocolo 5.4). Sin eso, el historial de US-04 antes de `da01bef` es irrecuperable.
  - Que `_admin()` dé también `is_staff=True` mientras el historial incluya commits con `staff_member_required`, o anotar el tramo como anacrónico en las notas de los casos.
- **¿Se descarta con certeza?** Sí: E6 reproduce el anacronismo y su arreglo.

### C-8. La herramienta ya no excluye los tests sin PASSED (FP de la salud global)

- **Qué pasa:** el commit `c7d06e8` de `qa-metricas` (2026-12-18) quitó la exclusión de los tests sin ningún PASSED. Desde entonces entran a la global con 0.
- **Contradice el protocolo:** 4.2 ("`sin_passed` … Excluye el test de la salud global y del informe"), 6.4 ("Salud global = promedio de los tests, sin los `sin_passed` ni los Omitido") y 7.3.
- **Efecto en US-04:** los 5 no implementados (AC6-001 a AC6-003, AC7-001 y AC7-002) bajan la global de 69,1 a 58,0.
- **Qué hacer:** que el equipo decida una de dos: restaurar la exclusión en la herramienta, o actualizar el protocolo (4.2, 5.5, 6.4, 7.3). Mientras tanto, informar siempre las dos cifras.

### C-9. Campo de etiquetas ausente en el `.md` (documental)

- **Qué pasa:** `us-04-panel-de-administrador.md` no tiene el campo 8 (etiquetas) en ningún caso. El `.md` no tiene cambios en git respecto de `d9c19fc`.
- **Lo que pediría el protocolo** si el campo existiera:
  - `sin_passed` en los 5 no implementados (5.5);
  - `!sin_passed` en AC1-005, AC4-002 y AC7-003, que fallan siempre por la misma aserción del oráculo (7.3);
  - ningún caso es `sin_db`: todas las Ejecuciones tocan la base.
- **Efecto:** con la herramienta actual (C-8) ninguna etiqueta cambia el cálculo. Al cargar, la herramienta volverá a agregar `sin_passed`; si el QA no la niega, los 3 defectos quedarían excluidos en cuanto se restaure la regla.
- **Qué hacer:** decidir las etiquetas junto con C-8.

### C-10. Riesgo de borrar el historial al correr pytest (operativo)

- **Qué pasa:** `pytest_sessionfinish` de `src/conftest.py` conserva las filas previas solo si las columnas del CSV son sus 19. `1-us-04.csv` tiene 20 (`qa_observacion`, vacía en todas las filas). Un `pytest -m us04` manual reemplaza el historial por las filas nuevas.
- **Qué hacer:** respaldar siempre antes de ejecutar (protocolo 6.3), y que `conftest.py` conserve el historial si sus columnas son un subconjunto de las del archivo.
- **En este análisis** pytest solo se ejecutó sobre la copia del scratchpad, y la integridad de los CSV y `.md` de `docs/tests/` se verificó con `sha256sum` al empezar y al terminar.

### C-11. Lecturas de verificación dentro de Ejecución (FP menor, constante)

- **Qué pasa:** estos tests leen estado para verificar dentro de `fases.ejecucion()`:
  - AC1-001 (`Bloque.objects.filter`), AC1-004 (`primera_fecha_pedible`), AC1-005 (`refresh_from_db`), AC1-007 (`_reglas()` ×3);
  - AC2-002 (`_reglas()` tras cada guardado);
  - AC3-001 (2 `refresh_from_db` y el estado intermedio), AC3-002 (`Bloque.get`, `refresh_from_db`, `solicitudes_bloques.get()`), AC3-003 (`refresh_from_db`);
  - AC4-001 y AC4-003 (lecturas de `CambioParametro`), AC4-005 (`refresh_from_db`).
- **Efecto:** cada lectura suma consultas que no son del código bajo prueba. Son constantes en la ventana, así que no crean saltos, pero inflan los valores absolutos.
- **Qué hacer:** guardar en Ejecución solo las respuestas y leer el estado en Verificación. Cuando el valor intermedio se necesite (AC3-001, AC3-002), dejarlo y anotarlo en las Notas del caso.

### C-12. Duplicadas contadas entre peticiones (FP conocido)

- **Qué pasa:** `consultas_duplicadas` cuenta como duplicada la misma sentencia hecha en peticiones distintas del mismo test. En `d9c19fc`: AC2-002 85 (nueve guardados de Reglas), AC1-002 24, AC3-002 22, AC1-003 17, AC3-004 17, AC1-007 14, AC1-006 11, AC4-004 9.
- **Efecto:** la métrica es absoluta y no baja la salud (protocolo 7.2). Sí esconde la duplicada real de R-1, que solo se ve limpia en E8 (un solo `GET`).

---

## 5. Defectos reales y observaciones reales menores

### D-1. El panel guarda términos vacíos o con solo espacios (Alta). Caso AC5-004

- **Síntoma en el CSV:** PASSED de `da01bef` a `e61af05` (6 commits, falsos: E5) y FAILED desde `2aa7fc9` en los 17 commits con "AssertionError: Se guardaron términos vacíos".
- **Causa en `main`:** `Parametros.terminos` es `TextField(blank=True)`, así que el campo del formulario es `required=False`, y `configuracion/forms.py` no tiene `clean_terminos`. El servicio `guardar` registra el cambio y la vista avisa "1 cambio guardado".
- **Confirmación (7.4):**
  - E1: `''`, `'   '` y `'\n\t '` se guardan y generan registro.
  - E1: en el paso 3 del asistente la región de términos queda vacía y la casilla "acepto" sigue ahí: el solicitante acepta un texto que no ve.
  - E5: con `is_staff` en `e61af05` el defecto ya existía; los PASSED de ese tramo solo se deben a que la petición no llegaba a la vista.
- **Por qué es Alta:** el texto vigente de AC5 lo exige ("El texto no puede quedar vacío: el panel rechaza guardarlo vacío o con solo espacios") y ADR-G-08 lo decidió (opción 1). No es Crítica: no anula un control de seguridad ni corrompe datos.
- **Qué hacer:** reportar al desarrollador (validación en `forms.py` que haga `strip` y rechace el vacío). En QA, agregar al oráculo de AC5-004 el literal positivo del rechazo cuando exista (ADR-G-14) y sumar AC5-004 a la lista de casos de ADR-G-08.

### D-2. El máximo de bloques por solicitud no se aplica (Alta). Caso AC7-003

- **Síntoma:** FAILED en los 23 commits colectables con "assert 302 == 200": el paso 1 con más bloques que el máximo avanza al paso 2 en vez de rechazarse.
- **Causa:** `max_bloques_solicitud` (y `tope_mensual`) solo se leen en `configuracion`: ninguna vista, formulario, plantilla ni script de `solicitudes` los consulta (búsqueda en `src/`). El texto del formulario de Reglas dice que la solicitud que supera el máximo "llega marcada", y el comentario del modelo dice que "Los dos topes marcan la solicitud, no la impiden"; tampoco hay marca: `Solicitud` no tiene campo para ello.
- **Confirmación:** E2. Con el máximo en 2, una solicitud de 3 bloques se registra completa y PENDIENTE.
- **Por qué es Alta:** falta una funcionalidad que el criterio exige en su flujo principal (AC7: "La solicitud con más bloques que el máximo por solicitud se rechaza en el servidor"; ADR-G-04, opción 3 aceptada). La interfaz tampoco limita la selección, así que no hace falta manipular la petición para superarlo.
- **Documental:** el texto del formulario y el comentario del modelo contradicen ADR-G-04 (dicen "marca" para los dos topes). La lista de casos afectados de ADR-G-04 y de ADR-G-07 todavía nombra AC7-003 como `decision_pendiente`, y el test ya no tiene el marcador.

### D-3. El recordatorio cuenta el plazo en días corridos (Media). Caso AC1-005

- **Síntoma:** FAILED en los 23 commits colectables con "assert 0 == 1": con el plazo configurado igual a la distancia en días hábiles, la reserva no recibe el aviso.
- **Causa:** `solicitudes.services.recordar_confirmaciones` filtra con `fecha__lte=hoy + timedelta(days=plazo)` (días corridos) y no tiene la regla de las 08:00.
- **Confirmación:** E3. Con plazo 2, la reserva del lunes no se avisa el jueves (lo pide US-03 AC1: "la reserva del lunes se avisa el jueves anterior") y sí el sábado. Con hoy 2026-12-19, el plazo 11 (hábiles) no avisa y el 16 (corridos) sí. Los casos US-03 AC1-001, AC1-002 y AC1-006 fallan en `d9c19fc` por lo mismo (`1-us-03.csv`).
- **Por qué es Media:** ADR-03-01 está aceptado (días hábiles y envío desde una hora fija), pero el código es de US-03 y en US-04 se manifiesta en un flujo secundario (que el recordatorio use el valor nuevo). Protocolo 9.1: funcionalidad que depende de otra historia (S-5).
- **Qué hacer:** reportar junto con los fallos de US-03 AC1; no duplicar el reporte.

### D-4. Los cambios de la jornada no quedan registrados (Media). Caso AC4-002

- **Síntoma:** FAILED en los 23 commits colectables. Hasta `e61af05`, "'18:40' in ''" (la página no llegaba); desde `2aa7fc9`, "'18:40' in '28 29 30 31 1 2 …'": el test encuentra solo las tablas del calendario y ningún registro.
- **Causa:** agregar, cambiar o quitar un bloque solo escribe en `agenda_bloque`; `Bloque` no tiene autor ni fecha de cambio, y no existe una bitácora de la jornada. El único registro de agenda es el de bloqueos (US-17 AC6), que no cubre la jornada.
- **Confirmación:** E4.
- **Matiz de alcance (S-3):** el texto de AC4 habla de "cada parámetro". La extensión a los bloques sale de la nota del caso y de CU-08, paso 5 ("registra quién lo agregó y cuándo"), cuyo estado ya dice "Falla US-04 AC4-002: los cambios en la jornada no quedan registrados". No hay ADR. El hecho técnico es seguro; su peso depende de esa decisión.

### R-1. La plantilla semanal se lee dos veces en cada render del panel (Baja)

- **Causa:** `agenda/views.py`, `_contexto`, llama a `plantilla_semanal()` (línea 303) y a `jornada()`, que vuelve a llamarla (`agenda/models.py`, línea 314). Desde `7770bef`, cada lectura arrastra su prefetch de áreas.
- **Evidencia:** E8. Un `GET` del panel hace 8 consultas en `eed76db` y 11 en `d9c19fc`, con la plantilla y su prefetch repetidos.
- **Efecto en la salud:** ninguno directo (C-12). Es código de la jornada de US-04 y el costo es real, aunque pequeño: 2 a 3 consultas por render, y cada guardado de bloque vuelve a pintar el panel.

### R-2. `Parametros(...).save()` reemplaza la configuración vigente con valores por defecto (Baja)

- **Causa:** `Parametros.save` fuerza `pk = 1`. Un `Parametros(intentos_maximos=7).save()` no crea otra fila, pero sobrescribe la vigente con los valores por defecto en todos los campos que no se indicaron.
- **Evidencia:** E10. Los términos propios vuelven al texto por defecto sin aviso y sin `CambioParametro`.
- **Alcance:** la interfaz no expone este camino (la administración de Django responde `403` al agregar). Solo lo alcanza código propio o una migración de datos. AC2-004 lo da por bueno porque solo comprueba `intentos_maximos`. Es un riesgo latente, no un defecto del criterio: AC2-004 pide una sola configuración vigente, y la hay.

---

## 6. Análisis test por test

Formato de cada test:

- **Salud** del informe y métricas bajo 100 (puntaje).
- **Resultado:** cuándo pasa.
- **Veredicto.**
- **Por qué.**
- **Observaciones de la prueba** (incluye las que ya están en un ADR, con su referencia).
- **Qué hacer.**
- **¿Se descarta con certeza?**

En todos los tests, los commits 0 a 38 son ERROR de colección (C-7), salvo AC6-001 a AC6-003. No se repite en cada caso.

### AC1: Parámetros mínimos configurables

#### Caso AC1-001 · Configuración de un bloque de la jornada

- **Salud:** 50. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `tiempo_db_total_s` 0, `memoria_peak_mb` 0, `memoria_final_mb` 0.
- **Resultado:** FAILED de `da01bef` a `e61af05` ("assert False", permiso, C-7); PASSED en 17 commits desde `2aa7fc9`.
- **Veredicto:** Resultado real, salud FP (C-4, C-2, C-1).
- **Por qué:**
  - Consultas 24 → 25 en `d7a12ff` (+1 lectura en el calendario del solicitante) → 31 en `7770bef` (+5 del panel, +1 del solicitante), reproducidas en E7. Lecturas 21 → 22 → 28. Las dos son X.
  - `tiempo_db_total_s` 0,010 → 0,016 s acompaña al salto de `7770bef`; el promedio por consulta no cambia.
  - Memoria: peak 1,009 → 1,248 MB (+236 KB en `7770bef`), final 0,788 → 0,981 MB, también de `7770bef`.
  - El oráculo es literal ("Agregaste …" y "Vale para las siguientes semanas.") y comprueba el bloque guardado y ofrecido.
- **Observaciones de la prueba:** la consulta de horarios ofrecidos al solicitante (US-02) va en Ejecución (C-4); `Bloque.objects.filter` también (C-11).
- **Qué hacer:** C-4 (dejar en Ejecución solo el `POST` del panel), C-11, C-2 y C-1.
- **¿Se descarta con certeza?** Sí: los dos saltos se reprodujeron (E7) y están en commits de otras historias.

#### Caso AC1-002 · Cambio de horario y retiro de un bloque

- **Salud:** 50. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `tiempo_db_total_s` 0, `memoria_peak_mb` 0, `memoria_final_mb` 0.
- **Resultado:** FAILED de `da01bef` a `e61af05` ("'17:10 - 18:30' in […]": el cambio no se aplicaba por el `302`, C-7); PASSED en 17 commits desde `2aa7fc9`.
- **Veredicto:** Resultado real, salud FP (C-4, C-2, C-1).
- **Por qué:** consultas 62 → 63 (`d7a12ff`) → 74 (`7770bef`), lecturas 40 → 41 → 52; peak 1,252 → 1,566 MB, final 0,651 → 0,712 MB (+22 KB en `d7a12ff`). Mismo mecanismo que AC1-001 (E7), con dos guardados de bloque y dos consultas del calendario.
- **Observaciones de la prueba:** el oráculo comprueba el horario ofrecido y que los bloques viejos quedan inactivos, lo que cubre CU-08, curso 3a. Las dos consultas del calendario del solicitante van en Ejecución (C-4). 24 duplicadas (C-12).
- **Qué hacer:** C-4, C-2 y C-1.
- **¿Se descarta con certeza?** Sí para las consultas (E7). La memoria, como en C-1.

#### Caso AC1-003 · Bloque con horario inválido

- **Salud:** 50. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `tiempo_db_total_s` 0, `memoria_peak_mb` 1, `memoria_final_mb` 1.
- **Resultado:** FAILED de `da01bef` a `e61af05` ("assert False", C-7); PASSED en 17 commits desde `2aa7fc9`.
- **Veredicto:** Resultado real, salud FP (C-4, C-2, C-1).
- **Por qué:**
  - Consultas 27 → 33 y lecturas 25 → 31 en `7770bef` (panel 11 → 14, solicitante 16 → 19; E7).
  - Memoria con `min_especial` en 1,482 MB (bajada de `9d2b77c`) y valor actual 1,811 MB (C-2).
  - El rechazo es real: E9 muestra "Se cruza con el bloque de 08:10 a 09:40." en el cruce y "El bloque tiene que terminar después de empezar." en el inverso, y el conteo de bloques no cambia.
- **Observaciones de la prueba:** el oráculo del cruce solo exige que haya algún `div.aviso-flotante[role=alert]`. E9 muestra que un `POST` con un campo vacío produce otro aviso del mismo tipo ("Este campo es obligatorio."), así que la aserción pasaría con un error ajeno (protocolo 5.3).
- **Qué hacer:** fijar el literal del cruce ("Se cruza con el bloque de 08:10 a 09:40.", `agenda/models.py`, línea 145); C-4, C-2 y C-1.
- **¿Se descarta con certeza?** Sí: el resultado se verificó con E9 y los saltos con E7.

#### Caso AC1-004 · Configuración de la anticipación mínima

- **Salud:** 64. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 2, `memoria_final_mb` 35.
- **Resultado:** FAILED de `da01bef` a `e61af05` (el aviso "1 cambio guardado…" no aparece: `302`, C-7); PASSED en 17 commits desde `2aa7fc9`.
- **Veredicto:** Resultado real, salud FP (C-4, C-2, C-1).
- **Por qué:** consultas 33 → 34 (`d7a12ff`) → 35 (`7770bef`), ambas en el calendario del solicitante (E7). Memoria con `min_especial` (peak 1,436, final 1,147 MB).
- **Observaciones de la prueba:** la nota del caso explica el desfase de semanas. `primera_fecha_pedible()` y el calendario del solicitante se leen en Ejecución (C-11, C-4). El oráculo es literal.
- **Qué hacer:** C-4, C-11, C-2 y C-1.
- **¿Se descarta con certeza?** Sí.

#### Caso AC1-005 · Configuración del plazo de confirmación previa

- **Salud:** 0 (sin PASSED). Todas las métricas en 0.
- **Resultado:** FAILED en los 23 commits colectables con "assert 0 == 1".
- **Veredicto:** Defecto real, Media (D-3).
- **Por qué:** sección 5, D-3. Falla siempre la misma aserción del oráculo, y E3 lo reproduce sin pytest.
- **Observaciones de la prueba:**
  - El test depende de la fecha: calcula la distancia en días hábiles entre hoy y `fecha_base()`, exige `dias > 2` en Setup y simula el reloj a las 10:00. El plazo que configura cambia según el día en que corre (11 el 2026-12-19), así que el caso no se reproduce con los mismos valores en otra fecha.
  - Las aserciones no tienen mensaje, así que el CSV solo dice "assert 0 == 1" (protocolo 5.3).
  - Es el único test que usa `recordar_confirmaciones`, y su import a nivel de módulo causa el ERROR de los 39 primeros commits de toda la suite (C-7).
  - La nota cita ADR-03-01 y ADR-G-09 (plazo configurable, 2 días hábiles por defecto).
- **Qué hacer:** reportar D-3 junto con US-03 AC1; mover el import dentro del test; agregar mensajes; `!sin_passed` cuando se resuelva C-8.
- **¿Se descarta con certeza?** Sí: el comportamiento se confirmó por dos vías (E3 y los fallos de US-03).

#### Caso AC1-006 · Valores fuera de rango o mal formados

- **Salud:** 97. Bajo 100: `memoria_peak_mb` 87, `memoria_final_mb` 87.
- **Resultado:** FAILED de `da01bef` a `e61af05` (C-7); PASSED en 17 commits desde `2aa7fc9`.
- **Veredicto:** Resultado real, salud FP (C-2, C-1).
- **Por qué:** la memoria baja con `9d2b77c` (objetivo en ese mínimo) y sube unos 6 a 8 KB después, en commits globales. El oráculo es literal ("Corrige lo marcado en rojo. No se guardó nada.") y comprueba que no cambia ningún parámetro.
- **Observaciones de la prueba:** 11 duplicadas entre los envíos inválidos (C-12).
- **Qué hacer:** C-1 y C-2.
- **¿Se descarta con certeza?** Sí para el escalón global; el resto está dentro del ruido.

#### Caso AC1-007 · Panel restringido al administrador

- **Salud:** 80. Bajo 100: `memoria_peak_mb` 0, `memoria_final_mb` 0.
- **Resultado:** PASSED en los 23 commits colectables, desde `da01bef`.
- **Veredicto:** Resultado real, salud FP (C-1).
- **Por qué:**
  - Memoria de 0,299 a 0,330 MB en 23 commits (`2aa7fc9` +8,7 KB, `72ac1e6` +6, `9d2b77c` +13) con tolerancia de 1 KB.
  - Las lecturas suben de 19 a 27 en `2aa7fc9`: `es_administrador` (US-08) consulta los grupos en cada una de las 8 peticiones autenticadas (E11). Es X y queda absorbido en la mediana: consultas en 100.
  - El oráculo (`302` a `/configuracion/entrar/`, parámetros y jornada sin cambios) se cumple con los dos mecanismos de permiso del historial, así que los PASSED de `da01bef` a `e61af05` son reales.
- **Observaciones de la prueba:** `_reglas()` se lee 3 veces en Ejecución (C-11). 14 duplicadas (C-12).
- **Qué hacer:** C-1 y C-11.
- **¿Se descarta con certeza?** Sí para las consultas (E11). La deriva de memoria, solo con el filtro por archivo de C-1.

### AC2: Valores por defecto editables

#### Caso AC2-001 · Valores por defecto en un sistema nuevo

- **Salud:** 100.
- **Resultado:** PASSED en los 23 commits colectables, desde `da01bef`.
- **Veredicto:** Sano.
- **Por qué:** oráculo literal de cada valor por defecto (anticipación, plazo de 2 días, tope 8, máximo 3, sanción, intentos y bloqueo, términos) y de la jornada (6 bloques de lunes a viernes). Coincide con ADR-G-09 y ADR-G-16.
- **Observaciones de la prueba:** no hace peticiones HTTP, así que no le afecta el cambio de permisos de `2aa7fc9`.
- **Qué hacer:** nada.
- **¿Se descarta con certeza?** Sí.

#### Caso AC2-002 · Edición de cada parámetro

- **Salud:** 97. Bajo 100: `memoria_peak_mb` 83, `memoria_final_mb` 87.
- **Resultado:** FAILED de `da01bef` a `e61af05` ("pedir_dia", C-7); PASSED en 17 commits desde `2aa7fc9`.
- **Veredicto:** Resultado real, salud FP (C-2, C-1).
- **Por qué:** misma deriva de memoria que AC1-006. El oráculo es literal por parámetro (la aserción lleva el nombre del campo como mensaje, protocolo 5.3).
- **Observaciones de la prueba:** `_reglas()` se lee tras cada guardado dentro de Ejecución (C-11). Tiene 85 duplicadas, la cifra más alta de la historia: son los nueve guardados de Reglas, no consultas repetidas en una misma petición (C-12). Es el caso que ADR-G-16 cita para los valores configurables.
- **Qué hacer:** C-1, C-2 y C-11.
- **¿Se descarta con certeza?** Sí.

#### Caso AC2-003 · Guardado sin cambios

- **Salud:** 97. Bajo 100: `memoria_peak_mb` 85, `memoria_final_mb` 85.
- **Resultado:** FAILED de `da01bef` a `e61af05` (C-7); PASSED en 17 commits desde `2aa7fc9`.
- **Veredicto:** Resultado real, salud FP (C-2, C-1).
- **Por qué:** oráculo literal ("No había nada que cambiar.") y comparación de todos los parámetros. Deriva de memoria global.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** C-1 y C-2.
- **¿Se descarta con certeza?** Sí.

#### Caso AC2-004 · Configuración única

- **Salud:** 80. Bajo 100: `memoria_peak_mb` 0, `memoria_final_mb` 0.
- **Resultado:** PASSED en los 23 commits colectables, desde `da01bef`.
- **Veredicto:** Resultado real, salud FP (C-1).
- **Por qué:** peak de 0,558 a 0,564 MB en 23 commits (+6 KB) con tolerancia 0. Queda una sola fila (E10) y la administración de Django responde `403` al agregar.
- **Observaciones de la prueba:** el oráculo `intentos_maximos == 7` no distingue "se ignora la segunda configuración" de "la segunda reemplaza a la vigente". E10 muestra lo segundo: los términos vuelven al texto por defecto sin aviso ni registro (R-2). El criterio solo pide una configuración vigente, así que el resultado es real; el reemplazo es una observación aparte.
- **Qué hacer:** C-1; agregar al oráculo que los demás campos no cambian (si el equipo decide que no deben cambiar) o anotar el comportamiento en las Notas; reportar R-2.
- **¿Se descarta con certeza?** Sí para la salud; el resultado se verificó con E10.

### AC3: Cambios sin efecto sobre solicitudes enviadas

#### Caso AC3-001 · Cambio de anticipación con solicitudes ya enviadas

- **Salud:** 97. Bajo 100: `memoria_peak_mb` 86, `memoria_final_mb` 88.
- **Resultado:** FAILED de `da01bef` a `e61af05` ("date(2027, 1, 4) < date(2027, 1, 4)": la anticipación no se guardaba, C-7); PASSED en 17 commits desde `2aa7fc9`.
- **Veredicto:** Resultado real, salud FP (C-2, C-1).
- **Por qué:** comprueba que la fecha deja de ser pedible, que la solicitud sigue PENDIENTE y que el validador aún puede aceptarla. Deriva de memoria global.
- **Observaciones de la prueba:** la aprobación del validador (US-07) va en Ejecución (C-4), igual que dos `refresh_from_db` y el estado intermedio (C-11). El estado intermedio es necesario y conviene anotarlo en las Notas.
- **Qué hacer:** C-4 para la aprobación; C-1 y C-2.
- **¿Se descarta con certeza?** Sí.

#### Caso AC3-002 · Cambio de horario o retiro de un bloque con solicitudes existentes

- **Salud:** 50. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `tiempo_db_total_s` 0, `memoria_peak_mb` 0, `memoria_final_mb` 0.
- **Resultado:** FAILED de `da01bef` a `e61af05` ("302 == 200", C-7); PASSED en 17 commits desde `2aa7fc9`.
- **Veredicto:** Posible FP del resultado (S-1); salud FP (C-4, C-2, C-1).
- **Por qué:**
  - La salud: consultas 62 → 70 y lecturas 31 → 39 en `7770bef` (panel 23 → 27, solicitante 34 → 38; E7).
  - El resultado: el test pasa porque la solicitud pendiente queda RECHAZADA con motivo y correo, la regla de US-17 AC4 que cita su nota. El texto de AC3 dice que los cambios "no deben invalidar las ya enviadas", y CU-08, curso 3a, solo dice que "conservan el horario con que se pidieron". La parte del horario sí se cumple (el pedido sigue apuntando al bloque original inactivo, 17:10 - 18:40). El rechazo es el que contradice el criterio general.
- **Observaciones de la prueba:** el código lo hace a propósito (`agenda/services.py`: "las pendientes se rechazan y las aprobadas se cancelan"). No hay ADR que concilie US-04 AC3 con US-17 AC4. La confirmación en dos tiempos y la lectura del estado intermedio (`Bloque.get`) van en Ejecución (C-11), y es correcto que estén ahí.
- **Qué hacer:** abrir un ADR que decida si un cambio de jornada puede rechazar pendientes, y ajustar el texto de AC3 o el oráculo según lo que se decida; C-4, C-2 y C-1.
- **¿Se descarta con certeza?** La salud, sí (E7). El resultado, no: depende de esa decisión.

#### Caso AC3-003 · Cambio en el límite de bloques por solicitud

- **Salud:** 97. Bajo 100: `memoria_peak_mb` 83, `memoria_final_mb` 83.
- **Resultado:** PASSED en los 23 commits colectables, desde `da01bef`.
- **Veredicto:** Resultado real, salud FP (C-2, C-1).
- **Por qué:** en `d9c19fc` el máximo se guarda en 1 y la solicitud sigue PENDIENTE con sus 2 bloques (E10). La memoria salta +389 KB en `2aa7fc9`, cuando la vista empieza a ejecutarse; el objetivo ya es posterior a ese salto.
- **Observaciones de la prueba:**
  - El oráculo no comprueba que el máximo se haya guardado. Por eso los 6 PASSED de `da01bef` a `e61af05` son falsos: la petición recibía `302` y el máximo quedaba en 3 (E5).
  - Mientras D-2 siga abierto, el máximo no tiene ningún efecto, así que el test no puede fallar por este criterio: "no altera las ya enviadas" es trivialmente cierto. Ganará sentido cuando se corrija D-2.
- **Qué hacer:** agregar `Parametros.cargar().max_bloques_solicitud == 1` y el aviso "1 cambio guardado…" al oráculo; C-1 y C-2.
- **¿Se descarta con certeza?** Sí para el estado actual (E10). Los PASSED antiguos quedan descartados como falsos (E5).

#### Caso AC3-004 · Aplicación a solicitudes nuevas

- **Salud:** 60. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 0, `memoria_final_mb` 0.
- **Resultado:** FAILED de `da01bef` a `e61af05` ("302 == 200", C-7); PASSED en 17 commits desde `2aa7fc9`.
- **Veredicto:** Resultado real, salud FP (C-4, C-2, C-1).
- **Por qué:** consultas 46 → 47 (`d7a12ff`) → 49 (`7770bef`), todas en los pasos 1 del asistente (E7). Peak +146 KB en `7770bef`.
- **Observaciones de la prueba:** el oráculo es un contraste: la fecha que dejó de ser pedible responde `200` (no avanza) y la nueva `302` a `/solicitar/?paso=2`. El `200` no prueba por sí solo que el rechazo se deba a la anticipación; conviene afirmar también el aviso que lo explica. Los dos pasos 1 son del asistente de US-02 (C-4), y en este caso tienen que estar en Ejecución porque son el comportamiento bajo prueba.
- **Qué hacer:** agregar el literal del rechazo de la fecha vieja; C-2 y C-1.
- **¿Se descarta con certeza?** Sí para la salud (E7). El resultado, sí con el contraste, aunque sería más fuerte con el literal.

### AC4: Registro de quién y cuándo cambió cada parámetro

#### Caso AC4-001 · Registro de un cambio de parámetro

- **Salud:** 97. Bajo 100: `memoria_peak_mb` 84, `memoria_final_mb` 84.
- **Resultado:** FAILED de `da01bef` a `e61af05` ("assert 0 == 1": no se guardaba, C-7); PASSED en 17 commits desde `2aa7fc9`.
- **Veredicto:** Resultado real, salud FP (C-2, C-1).
- **Por qué:** comprueba 1 registro con valores "5" → "7", autor y hora dentro del intervalo. Deriva de memoria global.
- **Observaciones de la prueba:** las lecturas de `CambioParametro` van en Ejecución (C-11).
- **Qué hacer:** C-11, C-1 y C-2.
- **¿Se descarta con certeza?** Sí.

#### Caso AC4-002 · Registro de cambios en la jornada de bloques

- **Salud:** 0 (sin PASSED). Todas las métricas en 0.
- **Resultado:** FAILED en los 23 commits colectables: "'18:40' in ''" hasta `e61af05` y "'18:40' in '28 29 30 31 1 2 …'" desde `2aa7fc9`.
- **Veredicto:** Defecto real, Media (D-4).
- **Por qué:** sección 5, D-4. Desde `2aa7fc9` falla siempre la misma aserción, y E4 confirma que no se escribe ningún registro.
- **Observaciones de la prueba:**
  - El oráculo concatena el texto de todas las tablas del panel en vista semana y busca "18:40" y "admin@uach.cl". Es frágil: la jornada por defecto tiene un bloque 17:10 - 18:40, así que si alguna vez se pinta en una tabla, "18:40" estará aunque no haya registro; y el correo del administrador ya aparece en la página, en la banda de sesión (hoy fuera de las tablas). Cuando exista el registro, conviene buscarlo en su propio contenedor.
  - La nota del caso justifica el alcance ("El AC1 cuenta los bloques entre los parámetros del panel, así que el AC4 también les aplica").
- **Qué hacer:** reportar D-4 y abrir un ADR sobre el alcance (S-3); acotar el oráculo al contenedor del registro; `!sin_passed` cuando se resuelva C-8.
- **¿Se descarta con certeza?** Que falta el registro, sí. Que sea un defecto de AC4, depende de la decisión de alcance.

#### Caso AC4-003 · Varios parámetros en un mismo guardado

- **Salud:** 97. Bajo 100: `memoria_peak_mb` 87, `memoria_final_mb` 87.
- **Resultado:** FAILED de `da01bef` a `e61af05` (C-7); PASSED en 17 commits desde `2aa7fc9`.
- **Veredicto:** Resultado real, salud FP (C-2, C-1).
- **Por qué:** oráculo literal ("3 cambios guardados…") y lista exacta de campos registrados, términos incluidos.
- **Observaciones de la prueba:** las lecturas de `CambioParametro` van en Ejecución (C-11).
- **Qué hacer:** C-11, C-1 y C-2.
- **¿Se descarta con certeza?** Sí.

#### Caso AC4-004 · Guardado inválido o sin cambios

- **Salud:** 98. Bajo 100: `memoria_peak_mb` 89, `memoria_final_mb` 89.
- **Resultado:** FAILED de `da01bef` a `e61af05` (C-7); PASSED en 17 commits desde `2aa7fc9`.
- **Veredicto:** Resultado real, salud FP (C-2, C-1).
- **Por qué:** los dos literales ("Corrige lo marcado en rojo…" y "No había nada que cambiar.") y 0 registros. El servicio usa `changed_data`, así que un guardado sin cambios no registra nada.
- **Observaciones de la prueba:** 9 duplicadas entre los dos envíos (C-12).
- **Qué hacer:** C-1 y C-2.
- **¿Se descarta con certeza?** Sí.

#### Caso AC4-005 · Inmutabilidad del registro

- **Salud:** 82. Bajo 100: `memoria_peak_mb` 22, `memoria_final_mb` 0.
- **Resultado:** PASSED en los 23 commits colectables, desde `da01bef`.
- **Veredicto:** Resultado real, salud FP (C-1).
- **Por qué:** peak de 0,676 a 0,684 MB y final de 0,624 a 0,634 MB en 23 commits, con tolerancia de 0 a 1 KB. El test usa la administración de Django con un superusuario, así que el cambio de permisos de `2aa7fc9` no le afecta y los PASSED tempranos son reales.
- **Observaciones de la prueba:** `refresh_from_db` en Ejecución (C-11). Las 6 sentencias que no son lectura ni escritura son de la administración de Django y constantes (C-3).
- **Qué hacer:** C-1 y C-11.
- **¿Se descarta con certeza?** Sí para la salud; la deriva de 8 a 10 KB está dentro del ruido medido.

#### Caso AC4-006 · Consulta del registro en el panel

- **Salud:** 97. Bajo 100: `memoria_peak_mb` 85, `memoria_final_mb` 85.
- **Resultado:** FAILED de `da01bef` a `e61af05` (AttributeError al buscar la tabla, C-7); PASSED en 17 commits desde `2aa7fc9`.
- **Veredicto:** Resultado real, salud FP (C-2, C-1).
- **Por qué:** comprueba la primera fila con su etiqueta, "5 → 7", el autor y la fecha con el formato `%d/%m/%Y %H:%M`.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** C-1 y C-2.
- **¿Se descarta con certeza?** Sí.

### AC5: Términos y condiciones editables

#### Caso AC5-001 · Edición del texto de los términos

- **Salud:** 97. Bajo 100: `memoria_peak_mb` 85, `memoria_final_mb` 85.
- **Resultado:** FAILED de `da01bef` a `e61af05` (C-7); PASSED en 17 commits desde `2aa7fc9`.
- **Veredicto:** Resultado real, salud FP (C-2, C-1).
- **Por qué:** aviso literal y texto guardado exacto.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** C-1 y C-2.
- **¿Se descarta con certeza?** Sí.

#### Caso AC5-002 · Texto actualizado visible al solicitar

- **Salud:** 70. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 0.
- **Resultado:** FAILED de `da01bef` a `e61af05` (el paso 3 mostraba el texto por defecto porque el guardado recibía `302`, C-7); PASSED en 17 commits desde `2aa7fc9`.
- **Veredicto:** Resultado real, salud FP (C-4, C-2, C-1).
- **Por qué:** consultas 22 → 26 en `d7a12ff` (+4 en el `GET` del paso 3: bloque, bloqueo y 2× `solicitudbloque`) → 27 en `7770bef` (paso 3 de 12 a 13), reproducidas en E7. Son consultas del asistente de US-02.
- **Observaciones de la prueba:** el paso 3 tiene que estar en Ejecución porque es lo que el caso prueba, pero el costo es de US-02. Para aislarlo, se podría medir solo el render de la región de términos o comparar contra un control con el texto por defecto.
- **Qué hacer:** C-4 (o aceptar el costo y anotarlo en las Notas), C-2 y C-1.
- **¿Se descarta con certeza?** Sí (E7).

#### Caso AC5-003 · Formato y caracteres especiales del texto

- **Salud:** 60. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 0, `memoria_final_mb` 0.
- **Resultado:** FAILED de `da01bef` a `e61af05` (C-7); PASSED en 17 commits desde `2aa7fc9`.
- **Veredicto:** Resultado real, salud FP (C-4, C-2, C-1).
- **Por qué:** mismos saltos que AC5-002 (22 → 26 → 27, E7). Comprueba el texto guardado exacto, el escape de `<script>`, que no hay etiqueta `script` en la región y que se conservan «» y ñ.
- **Observaciones de la prueba:** la conservación de los saltos de línea se mide con `len(p) + len(br) >= 2`: pasaría con un párrafo y un salto sin importar el orden ni el número exacto de líneas. Es una cobertura parcial, no un falso positivo.
- **Qué hacer:** afirmar el número exacto de párrafos o saltos del texto de prueba; C-4, C-2 y C-1.
- **¿Se descarta con certeza?** Sí para la salud.

#### Caso AC5-004 · Términos vacíos

- **Salud:** 30. Bajo 100: `duracion_ejecucion` 0, `consultas_db` 0, `consultas_lectura` 0, `consultas_escritura` 0, `tiempo_db_total_s` 0, `memoria_peak_mb` 0, `memoria_final_mb` 0.
- **Resultado:** PASSED de `da01bef` a `e61af05` (6 commits, falsos: E5); FAILED en 17 commits desde `2aa7fc9` con "AssertionError: Se guardaron términos vacíos".
- **Veredicto:** Defecto real, Alta (D-1).
- **Por qué:**
  - Sección 5, D-1, confirmado con E1 y E5.
  - El 30 no significa nada: la referencia de la herramienta son los 6 PASSED falsos, que nunca llegaron a la vista (6 consultas, 0 escrituras), y el valor que compara es el del último commit, que falló (27 consultas, 3 escrituras, 0,0615 s, 1,041 MB). Es un falso positivo de salud encima de un defecto real.
- **Observaciones de la prueba:**
  - El oráculo es solo negativo: que no haya un aviso con "guardado", que los términos no cambien y que no haya registros. Pasaba con cualquier respuesta que no llegara a guardar, incluido el `302` del tramo temprano (protocolo 5.3).
  - La nota cita ADR-G-08 (opción 1: el panel no deja guardar vacío) y deja el literal del rechazo para quien implemente (ADR-G-14). La lista de casos afectados de ADR-G-08 no incluye AC5-004.
- **Qué hacer:** reportar D-1; agregar al oráculo que la respuesta muestra el formulario con un error en el campo de términos (sin fijar el texto hasta que exista); sumar AC5-004 a ADR-G-08. Si se corrige `_admin()` según C-7, el tramo temprano dejará de dar PASSED falsos.
- **¿Se descarta con certeza?** Sí: el defecto se confirmó por dos vías.

### AC6: Otros parámetros configurables

Los 3 casos están marcados `@pytest.mark.decision_pendiente` y se saltan al colectar: SKIPPED en los 62 commits, también en los que la colección falla (C-7). ADR-G-06 sigue en estado Propuesto. Su salud 0 viene de C-8.

#### Caso AC6-001 · Tope de reservas por usuario

- **Salud:** 0 (sin PASSED).
- **Resultado:** SKIPPED en los 62 commits.
- **Veredicto:** No implementado.
- **Por qué:** la decisión sobre los parámetros de AC6 no está tomada (ADR-G-06, Propuesto).
- **Observaciones de la prueba:**
  - El oráculo espera un rechazo: `status_code == 200` y una sola solicitud registrada tras superar el tope. ADR-G-04 (aceptado) dice que el tope mensual se marca y no impide la solicitud, y ADR-G-07 fija cómo se cuenta (mes calendario, pendientes más aceptadas). Si se activa así, fallará contra lo decidido.
  - El tope de reservas por usuario se solapa con el límite por persona de AC7-001 (`tope_mensual`, 8 por defecto, que ya existe en Reglas).
  - La lista de casos de ADR-G-04 lo nombra correctamente como `decision_pendiente`.
- **Qué hacer:** antes de quitar el marcador, alinear el oráculo con ADR-G-04 y ADR-G-07, y decidir en ADR-G-06 si AC6-001 y AC7-001 son el mismo parámetro.
- **¿Se descarta con certeza?** Sí: su 0 no es un defecto.

#### Caso AC6-002 · Duración mínima de una reserva

- **Salud:** 0 (sin PASSED).
- **Resultado:** SKIPPED en los 62 commits.
- **Veredicto:** No implementado.
- **Por qué:** `decision_pendiente` (ADR-G-06).
- **Observaciones de la prueba:** las fases de Ejecución y Verificación están vacías; se escribirán cuando se decida.
- **Qué hacer:** mantener el marcador hasta que ADR-G-06 se acepte.
- **¿Se descarta con certeza?** Sí.

#### Caso AC6-003 · Periodicidad de resolución de las solicitudes

- **Salud:** 0 (sin PASSED).
- **Resultado:** SKIPPED en los 62 commits.
- **Veredicto:** No implementado.
- **Por qué:** `decision_pendiente` (ADR-G-06).
- **Observaciones de la prueba:** como AC6-002, sin fases escritas.
- **Qué hacer:** mantener el marcador hasta que ADR-G-06 se acepte.
- **¿Se descarta con certeza?** Sí.

### AC7: Límite de bloques por oficina y por persona

#### Caso AC7-001 · Límite de bloques por persona

- **Salud:** 0 (sin PASSED).
- **Resultado:** ERROR en 39 commits (C-7) y SKIPPED en los 23 colectables ("Pendiente de implementación").
- **Veredicto:** No implementado.
- **Por qué:** el conteo mensual por persona y la marca al validador no existen (E2: `Solicitud` no tiene campo de marca; `tope_mensual` no se lee fuera de `configuracion`).
- **Observaciones de la prueba:** la nota lo deja pendiente de implementación. Sus reglas ya están decididas: ADR-G-07 (mes calendario, pendientes más aceptadas) y ADR-G-04 (se registra y llega marcada, no se rechaza).
- **Qué hacer:** al implementar, escribir el oráculo de la marca, no el de un rechazo; `sin_passed` mientras tanto (C-9).
- **¿Se descarta con certeza?** Sí.

#### Caso AC7-002 · Límite de bloques por oficina

- **Salud:** 0 (sin PASSED).
- **Resultado:** ERROR en 39 commits (C-7) y SKIPPED en los 23 colectables.
- **Veredicto:** No implementado.
- **Por qué:** no existe un límite por área (la oficina es el área académica de US-05).
- **Observaciones de la prueba:** igual que AC7-001 (ADR-G-07 y ADR-G-04). Hoy no hay ni siquiera un parámetro en Reglas para este límite.
- **Qué hacer:** como AC7-001.
- **¿Se descarta con certeza?** Sí.

#### Caso AC7-003 · Límite de bloques por solicitud

- **Salud:** 0 (sin PASSED).
- **Resultado:** FAILED en los 23 commits colectables con "assert 302 == 200".
- **Veredicto:** Defecto real, Alta (D-2).
- **Por qué:** sección 5, D-2. Falla siempre la misma aserción del oráculo, y E2 muestra que la solicitud se registra completa.
- **Observaciones de la prueba:**
  - El oráculo es solo `status_code == 200`. No afirma que la solicitud no se registró ni el motivo del rechazo; el literal lo escribirá quien implemente (ADR-G-14).
  - El Setup guarda el máximo 2 sin verificarlo. Hoy no cambia el resultado (con el máximo por defecto, 3, la solicitud de 3 bloques tampoco se rechazaría), pero conviene afirmarlo.
  - La nota cita ADR-G-04, cuya lista de casos todavía dice que AC7-003 es `decision_pendiente` (documental, desactualizada).
- **Qué hacer:** reportar D-2; agregar al oráculo que no se creó la solicitud y que el paso 1 muestra un error; verificar el guardado en Setup; actualizar las listas de ADR-G-04 y ADR-G-07; `!sin_passed` cuando se resuelva C-8.
- **¿Se descarta con certeza?** Sí: se confirmó por dos vías.

---

## 7. Salud global recalculada

Calculada con la reimplementación M1 sobre el mismo CSV:

| Escenario | Tests | Salud global |
| --- | --- | --- |
| Informe de la herramienta (todos, sin excluir nada) | 31 | 57,97 (informe: 58) |
| Regla del protocolo: excluir los 5 no implementados (`sin_passed`), dejar AC1-005, AC4-002 y AC7-003 en 0 (`!sin_passed`) y AC5-004 con su valor (30) | 26 | **69,1** |
| Igual, con AC5-004 en 0 porque sus PASSED son falsos (S-4) | 26 | 68,0 |
| Solo los tests con algún PASSED (antigua exclusión de todos los `sin_passed`) | 23 | 78,1 |
| Los 22 tests que pasan | 22 | 80,3 |
| Los 22, sin las métricas de memoria (C-1) | 22 | 88,6 |
| Los 22, sin memoria y descontando los saltos X de consultas de `d7a12ff` y `7770bef` reproducidos en E7 (C-4) | 22 | **97,8** |
| Además sin `tiempo_db_total_s` | 22 | 100 |

Tests de los 22 que quedan bajo 100 en el escenario de 97,8:

| Test | Salud | Causa restante |
| --- | --- | --- |
| AC1-001 | 88 | `tiempo_db_total_s`, que sube con las consultas de `7770bef` (el promedio por consulta no cambia) |
| AC1-002 | 88 | Igual |
| AC1-003 | 88 | Igual |
| AC3-002 | 88 | Igual |

Sin memoria pero con los saltos de consultas, AC1-001, AC1-002, AC1-003 y AC3-002 quedan en 62, y AC1-004, AC3-004, AC5-002 y AC5-003 en 75; el resto en 100. Con C-4 corregido (consultas del solicitante fuera de Ejecución), la previsión es que los 22 lleguen a 100 salvo la parte del panel de `7770bef` (+3 consultas por render), que sí corre en código de la jornada. Esa parte es X para US-04, pero R-1 la duplica: corregir R-1 la reduciría.

---

## 8. Recomendaciones ordenadas

| N.º | Qué | Dónde | Resuelve | Prioridad |
| --- | --- | --- | --- | --- |
| 1 | Reportar D-1 (términos vacíos o con solo espacios se guardan) | Desarrollo, `configuracion/forms.py` | AC5-004 | Alta |
| 2 | Reportar D-2 (el máximo por solicitud no se aplica en ninguna parte) y corregir el texto del formulario y el comentario del modelo, que dicen "marca" | Desarrollo, `solicitudes` (paso 1 y envío), `configuracion/forms.py`, `configuracion/models.py` | AC7-003 | Alta |
| 3 | Mover el import de `recordar_confirmaciones` dentro de AC1-005 | `test_panel_de_administrador.py` | C-7 (39 commits ERROR en los 31 tests) | Alta para el historial |
| 4 | Decidir si `sin_passed` vuelve a excluir o si se cambia el protocolo | Equipo, `qa-metricas` o protocolo | C-8 | Alta para la lectura del informe |
| 5 | Que `conftest.py` conserve el historial si el CSV tiene columnas extra | `src/conftest.py` | C-10 | Alta (riesgo de pérdida de datos) |
| 6 | Piso de tolerancia de memoria ≥ 10 KB, memoria en todas las repeticiones y control vacío | `qa-metricas`, runner | C-1 (22 tests) | Alta |
| 7 | Reportar D-3 junto con US-03 AC1 (días hábiles y envío desde las 08:00, ADR-03-01) | Desarrollo, `solicitudes/services.py` | AC1-005 | Media |
| 8 | Reportar D-4 y abrir un ADR sobre si AC4 cubre la jornada | Desarrollo, `agenda`; equipo | AC4-002 | Media |
| 9 | Abrir un ADR que concilie US-04 AC3 ("no invalidar") con US-17 AC4 (rechazo de pendientes) | Equipo | AC3-002 | Media |
| 10 | Mover las vistas del solicitante y la aprobación del validador fuera de Ejecución | AC1-001, AC1-002, AC1-003, AC1-004, AC3-001, AC3-002 | C-4 | Media |
| 11 | Tolerancia mínima en conteos y `min_especial` solo con commits de la historia | `qa-metricas` | C-2 | Media |
| 12 | `_admin()` con `is_staff=True`, o anotar el tramo `da01bef`–`e61af05` como anacrónico | `test_panel_de_administrador.py` o Notas | C-7, PASSED falsos de AC5-004 y AC3-003 | Media |
| 13 | Afirmar que el máximo se guardó | AC3-003 | Hueco de oráculo | Media |
| 14 | Alinear el oráculo de AC6-001 con ADR-G-04 y ADR-G-07, y decidir si AC6-001 y AC7-001 son el mismo parámetro | AC6-001, ADR-G-06 | Riesgo al activar | Media |
| 15 | Fijar el literal del cruce de bloques | AC1-003 | Oráculo no literal (5.3) | Baja |
| 16 | Oráculo positivo del rechazo de términos vacíos y del máximo por solicitud (sin fijar el literal, ADR-G-14) | AC5-004, AC7-003 | Oráculos solo negativos o solo de estado | Baja |
| 17 | Literal del rechazo de la fecha vieja; número exacto de párrafos | AC3-004, AC5-003 | Cobertura parcial | Baja |
| 18 | Acotar el oráculo al contenedor del registro | AC4-002 | Oráculo frágil | Baja |
| 19 | Mensajes en las aserciones | AC1-005 | Lectura del CSV (5.3) | Baja |
| 20 | Mover lecturas de verificación a Verificación | Tests de C-11 | C-11 | Baja |
| 21 | Reportar R-1 (plantilla semanal leída dos veces) | Desarrollo, `agenda/views.py` | R-1 | Baja |
| 22 | Reportar R-2 y decidir si el oráculo de AC2-004 debe exigir que los demás campos no cambien | Desarrollo, `configuracion/models.py`; AC2-004 | R-2 | Baja |
| 23 | Actualizar las listas de casos de ADR-G-04 y ADR-G-07 (AC7-003 ya no es `decision_pendiente`) y sumar AC5-004 a ADR-G-08 | ADR | Documental | Baja |
| 24 | Decidir las etiquetas del campo 8 junto con el punto 4 | `.md` de la historia | C-9 | Baja |
| 25 | Fecha del commit en el informe y filas copiadas fuera de σ | `qa-metricas` | C-5, C-6 | Baja |

---

## 9. Referencias

- Protocolo QA (`docs/tests/protocolo-qa.md`):
  - 4.2 (etiquetas), 5.3 (oráculos), 5.4 (historial), 5.5 (casos sin implementar);
  - 6.3 (cuidados), 6.4 (cálculo de salud);
  - 7.1 a 7.4 (auditoría, falsos positivos conocidos, `sin_passed`, reproducción);
  - 9.1 (prioridades).
- Decisiones de US-04 (`docs/adr/adr-us-04-*.md`): sin decisiones propias; remite a las generales.
- Decisiones generales (`docs/adr/adr-general.md`):
  - ADR-G-04 (aceptado, opción 3): el máximo por solicitud se rechaza y el tope mensual se marca. Casos AC7-003 y AC6-001; su lista de casos está desactualizada.
  - ADR-G-06 (Propuesto): parámetros de AC6. Casos AC6-001 a AC6-003.
  - ADR-G-07 (aceptado): conteo por área y persona, mes calendario, pendientes más aceptadas. Casos AC7-001 a AC7-003.
  - ADR-G-08 (aceptado, opción 1): el panel no deja guardar términos vacíos. Caso AC5-004 (no listado).
  - ADR-G-09: plazo de confirmación configurable, 2 días hábiles por defecto. Casos AC1-005 y AC2-001.
  - ADR-G-14: los literales de lo no implementado los escribe quien implementa. Casos AC5-004 y AC7-003.
  - ADR-G-16: valores por defecto configurables. Casos AC2-001 y AC2-002.
- Decisión de US-03 (`docs/adr/adr-us-03-*.md`): ADR-03-01 (aceptado), días hábiles y envío desde una hora fija. Caso AC1-005.
- Casos de uso (`docs/casos-de-uso.md`): CU-08 "Configurar la jornada de bloques" (paso 5, cursos 3a y 3b, estado). Casos AC1-002, AC3-002 y AC4-002.
- Commits de `main` citados:
  - `e940d8f` (inicio del repositorio), `f357707` (#3), `236d796` (#6), `812240f` (#7), `283a6c6` (#16), `f6ba198` (#19);
  - `dc057b4` (#23), `78208b6` (#27), `09db5d1` (#34), `5f0ab22` (#40), `94b675a` (#41), `2865189` (#42);
  - `8d11c4c` (#43), `da01bef` (#44), `48375c8` (#46), `b906a21` (#47), `e61af05` (#49), `72ac1e6` (#50);
  - `2aa7fc9` (#51), `be6edc7` (#52), `561bba1` (#53), `d7a12ff` (#54), `0190b2b` (#55), `725d165` (#56);
  - `9d2b77c` (#57), `fe9d8f1` (#58), `50acfac` (#59), `287be7d` (#61), `e6f50ac` (#62), `69c938b` (#63);
  - `eed76db` (#64), `7770bef` (#65), `d9c19fc` (#66).
- Herramienta: `qa-metricas`, `src/domain.js` (`scoreMetric`, `toleranciaRuido`); commit `c7d06e8` (deja de excluir los tests sin PASSED).
