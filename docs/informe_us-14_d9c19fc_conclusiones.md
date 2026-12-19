# Conclusiones del cruce: informe US-14 (d9c19fc) frente a casos y pruebas

| Dato | Valor |
| --- | --- |
| Fecha del análisis | 2026-12-19 |
| Rama | `fix/casos-prueba` (sobre `main` en `d9c19fc`) |
| Informe analizado | `docs/tests/informe_us-14_d9c19fc.md` (26 tests, 62 commits, salud global 98/100, 0 omitidos, 0 sin ejecuciones) |
| Datos crudos | `docs/tests/1-us-14.csv` (6 730 líneas, 20 columnas) |
| Casos documentados | `docs/tests/us-14-bloques-del-personal-de-apoyo.md` |
| Implementación de las pruebas | `src/uso/tests/test_bloques_personal_apoyo.py` (853 líneas, un único commit: `ca36b21`) |
| Código revisado (solo lectura) | `src/uso/views.py` (`bloques`), `src/uso/services.py` (`bloques_del_dia`, `_tickets`, `_armar`, `ESTADOS`), `src/uso/templates/uso/bloques.html`, `src/solicitudes/models.py` (`estado_clave`), `src/uso/checkout/permissions.py` (`es_apoyo`), `src/uso/checkout/views.py` (`checkout`), `src/oev/settings.py`, `src/conftest.py`, `src/utiles_pruebas.py` |
| Decisiones revisadas | `docs/adr/adr-us-14-bloques-del-personal-de-apoyo.md` (ADR-14-01 y ADR-14-02), `docs/adr/adr-general.md` |
| Motor de salud revisado | repositorio `qa-metricas`, `src/domain.js` (`scoreMetric`, `toleranciaRuido`), `config.json`, `features/runner/pytest_history_oev.sh` |

Este documento es la única salida del análisis. No modifica el `.md` de la historia, el `.py`, el CSV ni el informe de la herramienta. Por eso no usa el formato de los documentos de pruebas: lo que aquí se propone cambiar en esos archivos queda como recomendación.

## Contenido

1. Cómo leer este informe
2. Resumen
3. Método y pruebas realizadas (con los supuestos del análisis)
4. Causas transversales (C-1 a C-12 heredadas de US-01, verificadas; C-13 a C-15 nuevas)
5. Defecto real (D-1) y observación real menor (R-1)
6. Análisis test por test
7. Salud global recalculada
8. Recomendaciones ordenadas
9. Referencias

---

## 1. Cómo leer este informe

Cada test se juzga en dos niveles, porque pueden ser falsos por separado:

- **Resultado** (PASSED, FAILED o SKIPPED): ¿el test pasa o falla por la razón que dice probar? Un **falso positivo del resultado** es un test que pasa aunque el criterio no se cumple, o que falla por algo que no es un defecto.
- **Salud** (las métricas del informe): ¿la baja de salud refleja un cambio real del código de US-14? Un **falso positivo de salud** es una métrica baja que no se debe a US-14: un artefacto de la herramienta, código de otra historia medido dentro del test, ruido de medición.

Veredictos usados:

| Veredicto | Significado |
| --- | --- |
| **Sano** | Resultado real y salud real (100 o casi). Se anota "salud FP menor" cuando la salud es 97 a 99 y solo bajan las métricas de memoria por causas ajenas, como en el informe de US-01. |
| **Resultado real, salud FP** | El test prueba lo que dice, pero la salud baja de forma apreciable por causas ajenas a US-14. |
| **Defecto real** | El test falla y el defecto se confirmó por una segunda vía (protocolo 7.4). |
| **No implementado** | Test en `skip` en todos los commits: la funcionalidad no existe. Su 0 no es un defecto. |
| **Posible FP del resultado** | El test pasa, pero su oráculo es débil, depende de algo que el test no fija (por ejemplo, la hora) o contradice el criterio vigente. |

Las causas que se repiten en muchos tests se explican una vez en la sección 4 (C-n) y cada test las cita. Las causas C-1 a C-12 conservan la numeración del informe de US-01 para que se puedan comparar; cada una se verificó con los datos de US-14 y se indica si se confirma, se refuta o no aplica. Los códigos R, X, V y FP son los del protocolo QA, sección 7.1.

---

## 2. Resumen

1. **Los 26 tests pasan en `d9c19fc` y en todos los commits desde su primer PASSED.** Ninguno falla por un defecto de US-14 y ninguno está sin implementar. Veredictos:
   - 23 **Sano** (salud FP menor);
   - 1 **Resultado real, salud FP**: AC1-005 (81);
   - 2 **Posible FP del resultado**: AC1-001 y AC5-003;
   - 0 Defecto real y 0 No implementado.
2. **Ninguna baja de salud se debe a una regresión del código de US-14.** Solo bajan `memoria_peak_mb` y `memoria_final_mb`. Las consultas (total, lectura, escritura y duplicadas) son constantes en toda la ventana de los 26 tests, y el tiempo da 100 en todos. Las bajas de memoria se explican por tres causas:
   - una bajada artificial de 44 a 50 KB en `9d2b77c` (PR #57, WhiteNoise): el almacenamiento de estáticos pasó a inicializarse en el precalentamiento de la sesión y no dentro de la Ejecución (C-13, confirmada con E3 y E3b);
   - `min_especial`, que convierte ese mínimo artificial en el objetivo de 50 de las 52 métricas de memoria (C-2);
   - una subida de +6 KB en `fe9d8f1` (US-08, PR #58) en 25 tests, que no toca US-14 (X), con tolerancias de 0 a 4 KB frente a un ruido de hasta 7 KB (C-1).
3. **AC1-005 es el único test bajo 97.** Sus 3 clientes cargan la cadena de middleware, con WhiteNoise desde `9d2b77c`, dentro de la Ejecución (+14 KB). Con el middleware precargado, mide 0,140 MB en `725d165` y en `9d2b77c` (E3b): el salto es del método de medición, no de la vista.
4. **La salud global es 98 con la regla de la herramienta y 98 con la del protocolo.** No hay tests `sin_passed`, así que C-8 no aplica. Sin los artefactos demostrables:
   - 100 si se quitan las métricas de memoria;
   - 98,73 si solo se corrige AC1-005 (C-13);
   - 99,31 con un piso de tolerancia de 8 KB o sin `min_especial`.
5. **Hay un defecto real que ningún test cubre (D-1, Media).** `GET /apoyo/?fecha=9999-12-31` y `?fecha=0001-01-01` responden **500** (`OverflowError` en `uso/views.py`). Se llega desde el propio selector de fecha y desde el enlace "Día siguiente" del 9999-12-30. ADR-14-02 decidió consultar días "sin límite", pero el código no protege los extremos. AC3-003 es su lugar natural.
6. **Hay una observación real menor (R-1, Baja):** cada `GET /apoyo/` lee los bloqueos del día dos veces, en la vista y en `bloques_del_dia`. No baja la salud, porque es 1 duplicada, igual a `DUP_OK`.
7. **Dos tests pasan con riesgo de falso positivo del resultado:**
   - **AC1-001** dice probar "el día en curso según la hora de Santiago", pero no fija el reloj. Si la vista usara la fecha UTC (defecto sembrado, E7), el test solo fallaría entre las 21:00 y las 23:59. Además tiene una aserción que no puede fallar.
   - **AC5-003** acepta "o no aparece, o aparece marcado", pero ADR-14-02 decidió la marca. Si las canceladas por bloqueo desaparecieran (defecto sembrado, E13a), la suite pasaría 26 de 26. Su comprobación de "sin check-out" tampoco puede fallar, porque la fecha es futura.
8. **Hueco de cobertura del día en curso (E8).** AC6-002 usa ayer y AC6-003 una fecha futura, así que nadie prueba un bloque de hoy ya terminado ni uno de hoy aún no terminado. Dos defectos sembrados en esa regla pasan la suite completa a las 07:00 y a las 23:30.
9. **Ventanas cortas por imports de nivel de módulo (C-14).** US-14 existe desde `ca284f5` (PR #10), pero el archivo de pruebas no se puede colectar hasta `0036d3b`, y 18 tests solo pasan desde `8d11c4c`. Con imports perezosos, 20 tests pasarían desde `78208b6` (40 commits en lugar de 24).
10. **Riesgo operativo (C-10).** Una ejecución de pytest reescribe el CSV, que tiene 20 columnas frente a las 19 que conoce `conftest.py`. En la copia de trabajo de este análisis pasó de 6 730 a 79 líneas. En el repositorio no se ejecutó nada y la integridad se verificó con `sha256sum -c`.

---

## 3. Método y pruebas realizadas

Todas las ejecuciones se hicieron en copias del repositorio dentro del espacio temporal de la sesión (`rsync` sin `.venv` ni `.git`, o `git archive` de commits antiguos), con `DB_ENGINE=sqlite3` y el intérprete de `.venv` del repositorio. No se ejecutó el runner ni `qa-metricas`.

| N.º | Prueba | Resultado |
| --- | --- | --- |
| M1 | Reimplementación del motor de salud de `qa-metricas` sobre el CSV: `scoreMetric`, `toleranciaRuido`, promedio de 10 métricas, duplicadas absolutas fuera del promedio, global sin exclusión de `sin_passed` desde `c7d06e8` | 26 de 26 tests dan la misma salud que el informe. La global da 98,0 (2 548/26), igual que el informe. Las únicas métricas bajo 100 son `memoria_peak_mb` y `memoria_final_mb`. Distribución: 19 tests en 99, 4 en 98, 2 en 97 y 1 en 81. |
| M2 | Serie por commit de cada métrica y commits donde cambia (equivalente a los scripts 13.2 y 13.3 del protocolo) | Consultas constantes en toda la ventana en los 26 tests. Saltos de memoria atribuidos y clasificados en la tabla de C-1. |
| M3 | Tramos de resultado por commit, con el mensaje de error de cada tramo | 4 tramos (C-7). Todos son continuos: tras el primer PASSED no hay ninguna repetición que no sea PASSED. |
| M4 | Ruido de memoria sobre código idéntico: 154 pares de filas con muestra real y muestra copiada del mismo commit | `peak`: mediana 0,51 KB, p90 2,05 KB, máximo 7,17 KB, 72 pares iguales. `final`: mediana 1,02 KB, p90 5,12 KB, máximo 7,17 KB, 62 pares iguales (C-1). |
| M5 | Lectura de las 26 funciones de prueba, de los 26 casos del `.md`, de los 7 criterios, de ADR-14-01 y ADR-14-02 y del código de `main` | Observaciones de oráculo, alcance y fase en cada test (sección 6). |
| 13.1 | Script de correspondencia entre el `.md` y el `.py` (firmas, comentarios por fase), equivalente al 13.1 del protocolo | 26 casos revisados, 0 diferencias. |
| E1 | Script Django independiente de pytest: `GET /apoyo/` con 0, 1 y 3 reservas, registrando las sentencias | 7 consultas en los tres casos (sin N+1): sesión, usuario, grupos del rol, check-outs del día, bloqueos del día, tickets y otra vez bloqueos del día. Esta última es R-1. |
| E2 | Memoria en `725d165` y `9d2b77c` con un proceso por test, como el runner (`TEST_POR_PROCESO=1`) | Reproduce el CSV casi al KB. Con todos los tests en un proceso la medida no es comparable: la carga perezosa cae dentro del primer test. |
| E3 | `9d2b77c` sin `WhiteNoiseMiddleware` | Vuelven los valores de `725d165`: AC1-001 `peak` 0,536 frente a 0,535 y AC1-005 0,163. La bajada y la subida de `9d2b77c` las causa WhiteNoise. |
| E3b | `725d165` y `9d2b77c` con `client.handler.load_middleware()` en la ayuda `cliente()`; luego `725d165` con `staticfiles_storage` también precargado | Con la precarga, AC1-005 queda en 0,140 en los dos commits. La bajada de AC1-001 persiste (0,528 → 0,480). Al precargar además el almacenamiento de estáticos en `725d165`, AC1-001 da 0,478: la bajada es la inicialización de estáticos que pasó al precalentamiento (C-13). |
| E4 | Colección del archivo de pruebas actual en `ca284f5`, `23d383d` y `2865189` | `ImportError` de nivel de módulo: `agenda.services` en `ca284f5`, `solicitudes.services.resolver` en `23d383d` y `uso.checkout` (que crea `0036d3b`) en `2865189`. |
| E5 | Variante del test con imports perezosos y `_bloques_de` sin el filtro `fecha__isnull` cuando el campo no existe, ejecutada en `ca284f5`, `23d383d`, `b7b9a84`, `78208b6`, `2865189` y `0036d3b` | `ca284f5`: no existe `solicitudes.models`. `23d383d` y `b7b9a84`: `Solicitud()` no acepta `fecha`. `78208b6`: pasan 20 y fallan AC3-004, AC4-004, AC5-002, AC5-003, AC6-001 y AC6-004. `2865189` y `0036d3b`: pasan 21. AC5-003 falla con `'NO_HABILITADA' == CANCELADA`, porque el bloqueo aún no cancelaba reservas (US-17). |
| E6 | Complemento de reloj que fija `timezone.now` (07:00 frente a 23:30) y mide memoria y consultas | La memoria cambia 1 KB como máximo y las consultas no cambian. La hora de la corrida no explica ningún salto. |
| E7 | Defecto sembrado en una copia: la vista toma la fecha UTC en lugar de la local | AC1-001 pasa a las 08:00, 12:00 y 20:59, y falla a las 21:30 y 23:30. Con la suite completa: 26/26 a las 12:00 y 8 fallos a las 23:30 (AC1-001, AC1-002, AC1-003, AC2-001 a AC2-004, AC7-001). Control sin defecto: 26/26 en las mismas horas. |
| E8 | Dos defectos sembrados en `_armar`: (a) `t["fecha"] <= ahora.date()` en lugar de comparar el término del bloque, que marca pendiente todo bloque de hoy; (b) `t["fecha"] < ahora.date()`, que nunca marca pendiente un bloque de hoy ya terminado | La suite pasa 26/26 con los dos, a las 07:00 y a las 23:30. |
| E9 | Volcado de las sentencias de Ejecución de AC4-004, AC5-003, AC6-003 y AC6-004 | AC4-004: 25 = 7 + 11 de `resolver` (`SAVEPOINT`, 8 `SELECT`, `UPDATE`, `RELEASE`) + 7. AC5-003: 21, de las que 14 no son de US-14 (`afectadas`, `bloquear` con 6 marcadores, `INSERT`, `UPDATE`, `refresh_from_db`). AC6-004: 13 = 6 de la ayuda `_checkout` + 7. AC6-003: 12 = 7 + 5 de la vista de check-out (404). |
| E10 | Estado que muestra la vista para una reserva aprobada de hoy en `NO_HABILITADA` (como en los Setup de AC1, AC2 y AC7) y para una `CONFIRMADA` | La primera se muestra «No confirmada», con la clase `cancelada` y sin check-out. La segunda se muestra «Confirmada» (C-15). |
| E11 | Fechas extremas y formatos alternativos en `?fecha=` con `Client(raise_request_exception=False)` | `9999-12-31` y `0001-01-01` dan **500**; la traza de la primera es `OverflowError: date value out of range` en `uso/views.py` línea 42. `9999-12-30`, `0001-01-02`, `2027-02-30`, `20270104` y `2027-W01-1` dan 200 (D-1). |
| E12 | Suite completa con el reloj fijado en fechas de borde | 26/26 en vie 2027-01-08 23:59, sáb 2027-01-09 00:01 y 12:00, dom 23:30, 2027-12-31 23:50, 2028-02-29 10:00, 2027-04-03 23:30 y 2027-09-05 23:30 (días de cambio de horario en Chile). |
| E13 | Dos regresiones sembradas en `bloques_del_dia`: (a) quitar los bloques que tienen un bloqueo; (b) quitar las reservas canceladas | (a) 26/26: ningún test lo detecta. (b) Fallan AC5-001 y AC5-004; AC5-003 sigue pasando. |
| P1 | Suite US-14 ejecutada 3 veces en `d9c19fc` (SQLite en memoria) en la copia, más una con `-p no:randomly` | 26 passed las 4 veces (6,56 s, 5,70 s, 5,71 s y la corrida sin aleatoriedad). Coincide con la última columna del informe (5/5). El CSV de la copia pasó de 6 730 a 79 líneas (C-10). |

Límites del método:

- Las reproducciones usan SQLite y la herramienta usa PostgreSQL. Los conteos coinciden con el CSV, así que en US-14 el motor no cambia los resultados. Los marcadores `SAVEPOINT`/`RELEASE` pueden diferir entre motores.
- La memoria se reprodujo con ±1 KB dentro de una misma tanda. Entre tandas con y sin `pytest-randomly` difiere 6 a 7 KB (0,379 frente a 0,371 MB en `final`), por eso cada comparación se hizo con los mismos indicadores. El salto de `fe9d8f1` no se reprodujo de forma estable en SQLite y queda clasificado por su contenido (X), no por reproducción.
- E7, E8 y E13 siembran defectos en copias. Prueban qué detecta la suite, no que el defecto exista en `main`.
- El complemento de reloj de E6, E7, E8 y E12 fija `django.utils.timezone.now` y `localdate`. No cubre código que lea la hora por otra vía; en US-14 no se encontró ninguna otra.

Supuestos del análisis (decididos sin consultar, según la regla 8 del encargo):

1. La regla por la que una reserva aprobada en `NO_HABILITADA` se ve «No confirmada» el mismo día (`estado_clave` en `solicitudes/models.py`) es de US-03 y ADR-G-05, no de US-14. No se juzga aquí como defecto; solo se anota su efecto en los Setup (C-15).
2. D-1 se prioriza como Media por analogía con el ejemplo del protocolo 9.1 (US-02 AC7-004: `month=13` produce un 500), que es una entrada manipulada o de borde.
3. Como ningún test cubre D-1, no hay test con veredicto "Defecto real": el defecto figura en la sección 5 y en la recomendación para AC3-003.
4. `0190b2b` se clasifica como V parcial porque toca `uso/bloques.html` y `uso/_base.html` dentro de una auditoría de interfaz transversal. No cambia ninguna conclusión: fija el máximo histórico, no el objetivo.
5. Se cuentan 26 tests distintos, los mismos en el CSV, en el informe, en el `.md` y en el `.py`.

---

## 4. Causas transversales

### C-1. Tolerancia de memoria más estrecha que el ruido (FP). Confirmada

- **Qué pasa:** `toleranciaRuido` usa para la memoria min(0,1 MB, 2σ), con σ estimada de las diferencias entre commits consecutivos. En US-14 sale de 0 a 4,03 KB; AC1-005 `peak` tiene tolerancia 0.
- **Ruido medido (M4):** sobre código idéntico, `final` varía 1,02 KB de mediana, 5,12 KB en el p90 y hasta 7,17 KB; `peak`, 0,51, 2,05 y 7,17 KB.
- **Una sola muestra:** en los 440 grupos de 5 repeticiones la memoria se midió en 1; en los 154 grupos reducidos hay 2 filas reales y 1 copiada, y la memoria está en 1 real y 1 copiada.
- **Resultado:** una diferencia de 3 a 7 KB sobre el objetivo, que cabe en el ruido, lleva `memoria_final_mb` a 86 a 94 puntos en 25 tests.
- **Saltos que afectan a muchos tests a la vez** (≥ 2 KB, mediana por test entre commits PASSED consecutivos):

| Commit | Qué es | Tests con ≥ 2 KB (`peak` / `final`) | Salto típico (`peak` / `final`) | Clasificación |
| --- | --- | --- | --- | --- |
| `da01bef` | US-03 recordatorio (PR #44): agrega «No confirmada» a `uso/services.py` y `uso/bloques.html` | 17 / 18 | +2,0 / +2,5 KB | V: cambio en el código de US-14 que exige AC5-002 |
| `e61af05` | identidad visual (PR #49) | 22 / 22 | +23 / +22 KB | X |
| `2aa7fc9` | US-08 usuarios (PR #51) | 15 / 13 | −2 / −2 KB | X |
| `be6edc7` | cerrar sesión desde la puerta (PR #52): `_banda.html` y `uso/_base.html` | 22 / 22 | +4 / +5 KB | X (plantilla base común) |
| `561bba1` | US-12 historial de sanciones (PR #53): agrega código a `uso/views.py` y `uso/services.py` | 14 / 22 | +2 / +7 KB | X |
| `0190b2b` | auditoría de interfaz (PR #55) | 25 / 25 | +4 / +7 KB | V parcial (supuesto 4); fija el máximo histórico |
| `725d165` | limpieza del repositorio (PR #56): solo borra `.gitkeep` | 6 / 25 | 0 / −3 KB | FP (C-5) |
| `9d2b77c` | producción (PR #57): WhiteNoise, `settings.py` | 26 / 26 | −43,5 / −49,5 KB; AC1-005 +12,5 / +12,3 | FP de método (C-13), X |
| `fe9d8f1` | US-08 primer administrador (PR #58): `personas`, `oev/urls.py`, `es_administrador` | 8 / 25 | 0 / +6 KB (`peak` +5 a +7 en AC3-002, AC4-004, AC5-003, AC6-001, AC6-003 y AC7-001) | X |
| `7770bef` | bloques por área (PR #65): `agenda`, `solicitudes` | 9 / 15 | −1,3 / −2 KB | X |

- **Qué hacer:**
  - En la herramienta, poner un piso de tolerancia de memoria no menor a 8 KB (o un 2 % relativo).
  - Medir la memoria en las 5 repeticiones y tomar la mediana.
  - Restar la línea base con un test de control vacío por commit.
- **Para descartar con certeza** que un salto es de US-14, filtrar la instantánea de `tracemalloc` por archivo (`Snapshot.filter_traces` sobre `src/uso/`, sin `src/uso/checkout/`) y comparar solo esas asignaciones.
- **¿Se descarta con certeza hoy?** Que la baja de salud actual sea ruido o un salto global, sí: viene de `fe9d8f1`, que no toca US-14, y aparece a la vez en 25 tests. Que no haya además un aumento de 1 o 2 KB propio de US-14 escondido en el ruido, no: con una sola muestra y sin filtro por archivo no se puede afirmar.

### C-2. Objetivo en el mínimo histórico (`min_especial`) (FP). Confirmada solo en memoria

- **En los conteos no aplica:** los 26 tests tienen conteos constantes en toda su ventana, así que la falta de tolerancia en los conteos no afecta a US-14.
- **En memoria sí:** 50 de las 52 métricas de memoria tienen el objetivo en `min_especial`. Las excepciones son AC3-004 `peak` y AC6-004 `peak`, que usan la mediana y dan 100. En 25 de las 26 `memoria_final_mb` (todas salvo AC1-005) el mínimo es `9d2b77c`, el commit cuya bajada es un artefacto (C-13). Así, el artefacto se vuelve el objetivo y la subida posterior de `fe9d8f1` se penaliza.
- **Efecto medido:** sin `min_especial` (objetivo en la mediana), la global sube de 98,0 a 99,31 y solo AC1-005 queda bajo 100 (sección 7).
- **Qué hacer:** no usar `min_especial` en memoria, o limitarlo a commits que tocan archivos de la historia.
- **¿Se descarta con certeza?** Sí, con la serie (M2) y el recálculo de la sección 7.

### C-3. `SAVEPOINT` y `RELEASE` de US-08 contados como consultas (X). Refutada para US-14

- **Qué se comprobó:** no hay ningún salto de `consultas_db` en `2aa7fc9` en ninguno de los 26 tests. La vista de US-14 no guarda nada, y en `2aa7fc9` estos tests todavía no pasaban.
- **Sí hay marcadores, pero constantes:** AC4-004 tiene 2 (`resolver`), AC5-003 tiene 6 (`bloquear`) y AC6-004 tiene 2 (`_checkout`) (E9). Inflan el valor absoluto de `consultas_db`, pero no crean saltos.
- **Qué hacer:** la corrección de `conftest.py` propuesta en US-01 (no contar `SAVEPOINT`/`RELEASE`) no cambia la salud de US-14, aunque sí deja los conteos más legibles.

### C-4. Código de otras historias medido en Ejecución (X). Confirmada en otra forma

- **Qué pasa:** en US-14 no son paneles que crecen, sino operaciones de otras historias dentro de la Ejecución (E9):
  - AC4-004: `resolver` (la aprobación del validador): 11 de 25 sentencias.
  - AC5-003: `agenda.afectadas` y `agenda.bloquear` (US-17): 14 de 21 sentencias.
  - AC6-001: el detalle del check-out (vista de US-15): 7 de 14.
  - AC6-003: la vista de check-out que responde 404 (US-15): 5 de 12.
  - AC6-004: la ayuda `_checkout` (`FormularioCheckout.cargar` y `Checkout.objects.create`): 6 de 13.
- **Efecto:** en la ventana actual esos conteos son constantes y no bajan la salud. Pero si esas historias cambian, el test de US-14 heredará su costo, y AC6-001 y AC6-003 están entre los que más subieron de `peak` en `fe9d8f1`.
- **Qué hacer:** llevar a Setup o a Verificación lo que no es el disparador del criterio (AC6-004 `_checkout` a Setup; AC6-001 el `GET` del detalle a Verificación). En AC4-004 y AC5-003 la operación es el disparador del criterio; conviene dejarla y anotarlo en las Notas del caso.
- **¿Se descarta con certeza?** Para la salud actual, sí: los conteos no cambian. A futuro, solo moviendo lo que no es disparador.

### C-5. Muestras copiadas (FP). Confirmada

- **Qué pasa:** en los commits sin cambios relevantes, el runner ejecuta 2 repeticiones y copia una fila del commit anterior. La memoria del commit queda como el promedio de la muestra real y la copiada.
- **Ejemplo en US-14:** en `725d165`, que solo borra `.gitkeep`, AC1-001 trae `final` 0,432 en la fila copiada de `0190b2b` y 0,426 en la real. La mediana (0,429) crea un falso escalón de −3 KB en 25 tests.
- **Qué hacer:** excluir las filas copiadas del cálculo de σ y de la mediana de memoria.
- **¿Se descarta con certeza?** Sí: las filas se identifican por el mensaje "Muestra copiada de …".

### C-6. Fechas de ejecución, no de commit (FP de trazabilidad). Confirmada

- **Qué pasa:** en el informe, los commits ejecutados llevan la fecha de la corrida (2026-12-18 o 2026-12-19), no la del commit. Por ejemplo, `0036d3b` figura con 2026-12-18 y es del 2026-10-30, y `72ac1e6` figura con 2026-12-19 y es del 2026-11-10.
- **La cabecera también:** "Fecha del último commit 2026-12-19 00:23:08", pero `d9c19fc` es del 2026-12-15 17:05:41.
- **Efecto:** no afecta la salud, pero cualquier razonamiento temporal hecho sobre el informe es falso (protocolo 7.2).
- **Qué hacer:** que la herramienta muestre la fecha del commit (`git log -1 --format=%ci`).

### C-7. Tramos anacrónicos y ventanas distintas (FP). Confirmada

Tramos de resultado (M3), recomprobados en el CSV:

| Tramo | Resultado | Causa |
| --- | --- | --- |
| `e940d8f`, `f357707` | ERROR | `ImportError: No module named 'oev.settings'` |
| `53e9928` y `02652a7` … `2865189` | ERROR de colección | Imports de nivel de módulo de piezas que aún no existen (C-14, E4) |
| `0036d3b` | FAILED en 22 tests | `FieldError: Cannot resolve keyword 'fecha'`: la ayuda `_bloques_de` filtra por `Bloque.fecha`, que llega en `8d11c4c`. Pasan AC1-004, AC1-005, AC3-002 y AC3-003, que no crean reservas |
| `8d11c4c` | FAILED en AC5-002 | `assert 'Aprobada' == 'No confirmada'`: el estado «No confirmada» llega con US-03 en `da01bef` (V) |
| `8d11c4c` … `d7a12ff` | FAILED en AC3-004, AC6-001 y AC6-004 | `TypeError: Checkout() got unexpected keyword 'asistio'`: la ayuda `_checkout` usa un campo que llega con `72ac1e6` (PR #50; sus decisiones se movieron a US-15 en `91a84e5`) |
| desde el primer PASSED | PASSED | Sin ninguna repetición FAILED, ERROR ni SKIPPED después |

- **Ventanas resultantes:**
  - 25 commits desde `0036d3b`: AC1-004, AC1-005, AC3-002, AC3-003;
  - 24 desde `8d11c4c`: los otros 18 de AC1 a AC7;
  - 23 desde `da01bef`: AC5-002;
  - 13 desde `72ac1e6`: AC3-004, AC6-001, AC6-004.
- **Efecto:** la salud usa solo filas PASSED, así que los tramos no la bajan. Un test con ventana corta tiene menos historia para penalizar: AC3-004 y AC6-004 tienen el `peak` en la mediana y no en `min_especial` porque su ventana empieza en `72ac1e6`.
- **Qué hacer:** C-14 para alargar las ventanas; mientras tanto, leer el primer PASSED como inicio de la ventana.

### C-8. La herramienta ya no excluye los tests sin PASSED (FP de la salud global). No aplica

- Desde `c7d06e8` de `qa-metricas` (2026-12-18), un test sin ningún PASSED entra en la global con 0, en contra del protocolo 4.2, 6.4 y 7.3.
- En US-14 hay 0 tests `sin_passed`, así que la regla de la herramienta y la del protocolo dan la misma global (98,0). La discrepancia sigue abierta para el equipo (informe de US-01, recomendación 4).

### C-9. Etiquetas desactualizadas en el `.md` (documental). No aplica

- Ningún caso de `us-14-bloques-del-personal-de-apoyo.md` tiene campo 8 (Etiquetas) ni campos 6 y 7 (Etiqueta y Observación QA), y el archivo no tiene cambios sin commit.
- Es correcto: ninguna Ejecución evita la base (todas leen la sesión), así que `sin_db` no corresponde; no hay `sin_passed` ni defectos reales con test. No hay nada que cambiar.

### C-10. Riesgo de borrar el historial al correr pytest (operativo). Confirmada

- **Qué pasa:** `pytest_sessionfinish` de `src/conftest.py` conserva las filas previas solo si el CSV tiene exactamente sus 19 columnas. `1-us-14.csv` tiene 20 (`qa_observacion`), así que cualquier `pytest -m us14` lo reemplaza.
- **Comprobado en P1:** en la copia, el CSV pasó de 6 730 a 79 líneas.
- **Qué hacer:** respaldar antes de ejecutar (protocolo 6.3) y pedir que `conftest.py` conserve el historial si sus 19 columnas son un subconjunto de las del archivo.

### C-11. Lecturas de verificación dentro de Ejecución (FP menor, constante). Confirmada en un test

- **Qué pasa:** AC5-003 llama a `reserva.refresh_from_db()` en Ejecución (1 `SELECT`).
- **Efecto:** constante en el historial; no crea saltos.
- **Qué hacer:** leer el estado en Verificación.

### C-12. Duplicadas contadas entre peticiones (FP conocido). Confirmada

- **Qué pasa:** `consultas_duplicadas` cuenta la misma sentencia hecha en peticiones distintas del mismo test. Valores:
  - AC3-003, 13 (3 `GET` del mismo día);
  - AC4-004, 8;
  - AC2-004 y AC3-002, 7;
  - AC7-001, 5;
  - AC6-001 y AC6-003, 3.
  - AC3-003 supera `DUP_RISK` (10) solo por repetir la misma página.
- **Efecto:** la métrica se puntúa aparte y no entra en el promedio de salud (M1), pero el número no sirve para detectar duplicados reales.
- **La duplicada real de R-1 se ve limpia** en los tests de un solo `GET`: 1 duplicada en 7 consultas.

### C-13. Inicialización perezosa medida en Ejecución (FP de método). Nueva

- **Qué pasa:** la memoria es `tracemalloc` dentro de `fases.ejecucion()`. Todo lo que Django inicializa la primera vez que se usa, y que no esté en el precalentamiento de la sesión de `conftest.py`, cae dentro de la Ejecución del primer test que lo usa. Como el runner corre un proceso por test, eso pasa en todos los tests.
- **Dos efectos en `9d2b77c` (PR #57):**
  - **Bajada de 44 a 50 KB en los 26 tests.** Antes, el almacenamiento de estáticos se inicializaba en el primer `{% static %}` de la plantilla, dentro de la Ejecución. Desde `9d2b77c`, el `__init__` de `WhiteNoiseMiddleware` lo inicializa al cargar el middleware en el precalentamiento. E3 (sin WhiteNoise vuelven los valores anteriores) y E3b (al precargarlo en `725d165` AC1-001 da 0,478, como en `9d2b77c`) lo confirman. La vista de US-14 no se volvió más liviana.
  - **Subida de +12,5 KB en AC1-005.** Cada `Client()` nuevo carga su cadena de middleware en su primera petición. AC1-005 crea 3 clientes y los usa por primera vez en la Ejecución. Desde `9d2b77c` esa cadena incluye WhiteNoise. Con la precarga en `cliente()`, AC1-005 mide 0,140 en los dos commits (E3b).
- **Efecto:** el mínimo artificial de `9d2b77c` pasa a ser el objetivo por `min_especial` (C-2), y AC1-005 queda en 81.
- **Qué hacer:** que el precalentamiento de `conftest.py` inicialice también `staticfiles_storage`, y que la ayuda `cliente()` de `utiles_pruebas.py` cargue el middleware del cliente (`client.handler.load_middleware()`) en el Setup. Alternativa: el filtro por archivo de C-1.
- **¿Se descarta con certeza?** Sí para `9d2b77c` en los 26 tests: E3 y E3b reproducen y anulan el salto.

### C-14. Imports de nivel de módulo y ayudas con campos recientes (ventanas cortas). Nueva

- **Qué pasa:** el archivo importa al inicio `agenda.services`, `agenda.models.Bloqueo`, `solicitudes.services.resolver` y `uso.checkout.models`. Si falta cualquiera, falla la colección completa, aunque la mayoría de los tests no los usen (E4). Además:
  - `_bloques_de` filtra por `Bloque.fecha`, que llega en `8d11c4c`;
  - `_checkout` usa `Checkout.asistio`, que llega en `72ac1e6`.
- **Efecto:** US-14 existe desde `ca284f5` (PR #10, 2026-09-26), pero la ventana de 18 tests empieza en `8d11c4c` (2026-11-02). Con imports perezosos y la ayuda tolerante (E5), 20 tests pasarían desde `78208b6`: 40 commits en lugar de 24. No baja la salud; reduce la historia que puede detectar regresiones (protocolo 5.4).
- **Qué hacer:** llevar cada import a la función que lo usa y hacer que `_bloques_de` no exija un campo que el test no necesita. No hace falta alargar la ventana de los tests que dependen de otra historia (AC5-002 depende de US-03 y AC5-003 de US-17).
- **¿Se descarta con certeza?** Sí: E5 mide en qué commit empieza a pasar cada test con la variante.

### C-15. Oráculos que dependen del reloj sin fijarlo, y Setup "aprobada hoy". Nueva

- **Qué pasa (reloj):** los tests usan `timezone.localdate()` y la vista también, así que una diferencia entre la fecha local y la UTC solo se nota cuando ambas difieren. En horario de verano chileno (UTC−3), eso pasa entre las 21:00 y las 23:59 (E7). En invierno (UTC−4) empezaría a las 20:00 (inferido, no medido). Ningún test fija el reloj, así que el resultado de AC1-001 depende de la hora en que corre la suite.
- **Qué pasa (borde de hoy):** la regla de AC6 ("pendiente si el bloque ya terminó") se prueba con ayer (AC6-002, AC3-004, AC5-001) y con fechas futuras (AC6-003). Dos defectos sembrados en el borde de hoy pasan la suite completa a cualquier hora (E8).
- **Qué pasa (Setup):** los Setup de AC1-001 a AC1-003, AC2-001 a AC2-004 y AC7-001 crean reservas de hoy con la confirmación en `NO_HABILITADA`, el valor por defecto de `_reserva`. La vista las muestra «No confirmada», tachadas y sin check-out (E10). En el flujo normal, una reserva de hoy ya está confirmada, cancelada o no confirmada (`recordar_confirmaciones` solo habilita la confirmación antes del día). Los tests no afirman el estado, así que pasan, pero el escenario no es el de un día real (supuesto 1).
- **Qué hacer:**
  - Una ayuda de reloj fijo en `utiles_pruebas.py`, por ejemplo con `unittest.mock.patch("django.utils.timezone.now")`.
  - AC1-001 a las 23:30 de Santiago.
  - AC6-002 y AC6-003 con un bloque de hoy terminado y uno de hoy sin terminar, a una hora fija.
  - En los Setup de hoy, usar `confirmacion=EstadoC.CONFIRMADA`, o anotar en las Notas que la fila se verá «No confirmada».
- **¿Se descarta con certeza?** Sí, una vez fijado el reloj: E7 y E8 muestran qué detectaría cada cambio.

---

## 5. Defecto real y observación real menor

### D-1. Las fechas extremas provocan un error 500 (Media). Ningún test lo cubre; lugar natural: AC3-003

- **Síntoma:** `GET /apoyo/?fecha=9999-12-31` y `GET /apoyo/?fecha=0001-01-01` responden `500 Internal Server Error`.
- **Causa en `main`:** en `src/uso/views.py`, `bloques` acepta cualquier fecha que `date.fromisoformat` entienda y luego calcula `"anterior": fecha - timedelta(days=1)` (línea 41) y `"siguiente": fecha + timedelta(days=1)` (línea 42). En `date.max` y `date.min` esas operaciones lanzan `OverflowError`, que no es `ValueError` y no lo atrapa el `try`. Las líneas vienen de `8073815` y están en `main` desde `ca284f5` (PR #10).
- **Confirmación (7.4):** E11, fuera de pytest. La traza de `9999-12-31` termina en `uso/views.py` línea 42 con `OverflowError: date value out of range`; `0001-01-01` falla por la misma razón en la línea 41. Los vecinos `9999-12-30` y `0001-01-02` responden 200.
- **Cómo se llega sin manipular la dirección:**
  - el `<input type="date">` de `uso/bloques.html` no tiene `min` ni `max` y envía el formulario al cambiar, así que basta escribir el año 9999;
  - desde `?fecha=9999-12-30` (200), el enlace "Día siguiente" lleva a `9999-12-31` (500).
- **Relación con las decisiones:** ADR-14-02 (Aceptado) decidió que "se pueden consultar días futuros y pasados sin límite". El defecto no contradice la decisión, pero muestra que "sin límite" no está protegido en los extremos del calendario. AC3-003 pide que "una fecha mal formada o inexistente no provoque un error interno", y su test solo prueba `2027-13-45`, `abc` y el valor vacío.
- **Por qué es Media:** es una entrada de borde, como el ejemplo del protocolo 9.1. No expone datos ni rompe el uso diario, pero es un error interno alcanzable desde la interfaz (supuesto 2).
- **Qué hacer:**
  - Reportar al desarrollador: atrapar `OverflowError` junto con `ValueError`, o acotar la fecha (por ejemplo, entre `date.min + 1 día` y `date.max − 1 día`) y no generar el enlace que se sale del rango.
  - Agregar `9999-12-31` y `0001-01-01` a AC3-003, con el oráculo `200` y "Hoy," o el que el equipo decida.
- **Observación aparte:** `20270104` y `2027-W01-1` no son fechas inválidas para Python 3.11 o posterior (`date.fromisoformat` acepta esos formatos de la norma ISO 8601) y se muestran como el 2027-01-04. No es un defecto, pero el caso AC3-003 no lo anticipa.

### R-1. Los bloqueos del día se leen dos veces en cada petición (Baja)

- **Causa:** `uso/views.py` (`bloques`) llama a `bloqueos_por_fecha(fecha, fecha)` para el contexto, y `services.bloques_del_dia` la vuelve a llamar para asignar el bloqueo a cada bloque. Las dos llamadas vienen de `a0a92fd` (US-17), que entró con `dc057b4` (PR #23), dentro del código de US-14.
- **Evidencia:** E1 (7 consultas con 1 duplicada, con 0, 1 o 3 reservas); 1 duplicada en todos los tests de un solo `GET`.
- **Efecto en la salud:** ninguno (1 ≤ `DUP_OK`). El costo es real, aunque pequeño: una consulta por petición.
- **Qué hacer:** reportar; que `bloques_del_dia` devuelva también los bloqueos que ya leyó, o que los reciba como argumento.

---

## 6. Análisis test por test

Formato de cada test:

- **Salud** del informe y métricas bajo 100 (puntaje).
- **Resultado:** en cuántos commits pasa y desde cuál.
- **Veredicto.**
- **Por qué.**
- **Observaciones de la prueba.**
- **Qué hacer.**
- **¿Se descarta con certeza?**

Cifras de memoria en MB, con el valor de `d9c19fc`, el objetivo y el commit que lo fija; "tol." es la tolerancia de la herramienta. Los conteos se dan como (total, lectura, escritura, duplicadas) y son constantes en la ventana salvo que se diga lo contrario.

### AC1: Listado de bloques del día ordenado por hora

#### Caso AC1-001 · Bloques del día en curso por defecto

- **Salud:** 99. Bajo 100: `memoria_final_mb` 92.
- **Resultado:** PASSED en 24 commits desde `8d11c4c` (antes, C-7 y C-14).
- **Veredicto:** **Posible FP del resultado** (C-15). Salud FP menor.
- **Por qué:**
  - El caso dice "solo las reservas de hoy, según la hora de Santiago". El Setup calcula "hoy" con `timezone.localdate()`, igual que la vista, y no fija el reloj. Con la vista sembrada para usar la fecha UTC (E7), el test pasa a las 08:00, 12:00 y 20:59 y solo falla a las 21:30 y 23:30. Lo que el caso declara probar se detecta en 3 de cada 24 horas.
  - La memoria: `final` 0,384 frente a 0,380 de `9d2b77c` (+4,1 KB; tol. 2,1); en `fe9d8f1` pasó a 0,386. Es la subida global de C-1 sobre el mínimo artificial de C-13. Consultas (7, 7, 0, 1).
- **Observaciones de la prueba:**
  - `assert de_hoy.fecha == hoy` no puede fallar: compara el dato que el propio Setup escribió.
  - La reserva de hoy queda en `NO_HABILITADA` y la vista la muestra «No confirmada» y tachada (E10). El test no lo afirma, así que no falla, pero no prueba el caso de un día real (C-15).
  - E12: pasa en fin de semana, en fin de año y en los días de cambio de horario.
- **Qué hacer:**
  - Fijar el reloj a las 23:30 de Santiago (fecha UTC distinta) y mantener la comparación con la reserva de mañana.
  - Reemplazar la aserción vacía por una que pueda fallar (por ejemplo, que el título contenga la fecha local formateada) o retirarla.
  - C-1 y C-13 para la memoria.
- **¿Se descarta con certeza?** El resultado, no mientras el reloj no esté fijado: hoy solo lo detectaría una corrida entre las 21:00 y las 23:59. La salud, sí (C-1 y C-13).

#### Caso AC1-002 · Orden por hora de inicio

- **Salud:** 99. Bajo 100: `memoria_final_mb` 91.
- **Resultado:** PASSED en 24 commits desde `8d11c4c`.
- **Veredicto:** Sano. Salud FP menor (C-1, C-13).
- **Por qué:**
  - El oráculo es la lista literal de horas `08:10–09:40`, `11:10–12:40`, `15:40–17:10`, con reservas creadas en otro orden (15:40, 08:10, 11:10) y de dos solicitantes. Un orden por `pk` o por solicitud fallaría.
  - La memoria: `final` 0,395 frente a 0,390 de `9d2b77c` (+5,1 KB; tol. 2,1); `fe9d8f1` lo llevó a 0,396. Consultas (7, 7, 0, 1).
- **Observaciones de la prueba:** con el defecto UTC sembrado falla a las 23:30 (E7), lo que es correcto. Hereda el Setup de C-15 (filas «No confirmada»), que no afecta lo que afirma.
- **Qué hacer:** C-1 y C-13. Opcional: Setup con reservas confirmadas (C-15).
- **¿Se descarta con certeza?** Sí.

#### Caso AC1-003 · Solicitud con varios bloques

- **Salud:** 99. Bajo 100: `memoria_final_mb` 89.
- **Resultado:** PASSED en 24 commits desde `8d11c4c`.
- **Veredicto:** Sano. Salud FP menor (C-1, C-13).
- **Por qué:**
  - Comprueba pares (hora, solicitante) de una solicitud de Rosa con dos bloques no contiguos (08:10 y 14:10) y una de Luis intercalada (09:40). Una agrupación por solicitud, o un solo renglón por solicitud, fallaría.
  - La memoria: `final` 0,394 frente a 0,388 de `9d2b77c` (+6,1 KB; tol. 2,1); `fe9d8f1` dio 0,395. Consultas (7, 7, 0, 1).
- **Observaciones de la prueba:** no prueba dos bloques contiguos de la misma solicitud (por ejemplo, 08:10 y 09:40), que es el caso donde una vista podría fusionarlos en un rango. El criterio no lo exige.
- **Qué hacer:** C-1 y C-13. Opcional: agregar un par contiguo.
- **¿Se descarta con certeza?** Sí.

#### Caso AC1-004 · Día sin reservas

- **Salud:** 99. Bajo 100: `memoria_final_mb` 90.
- **Resultado:** PASSED en 25 commits desde `0036d3b`: no crea reservas, así que no lo alcanza el `FieldError` de `_bloques_de` (C-7).
- **Veredicto:** Sano. Salud FP menor (C-1, C-13).
- **Por qué:**
  - El oráculo es el literal del aviso, "No hay bloques reservados para este día.", y la ausencia de la tabla.
  - La memoria: `final` 0,391 frente a 0,386 de `9d2b77c` (+5,1 KB; tol. 2,1); `fe9d8f1` dio 0,392. `peak` está en su objetivo (0,509, el mínimo de `7770bef` y `d9c19fc`). Consultas (7, 7, 0, 1).
- **Observaciones de la prueba:** usa la primera fecha pedible y no el día en curso. Como la vista es la misma para cualquier fecha, no cambia lo que prueba. No combina el día vacío con un bloqueo (el aviso de US-17), que es otra rama de la plantilla.
- **Qué hacer:** C-1 y C-13.
- **¿Se descarta con certeza?** Sí.

#### Caso AC1-005 · Acceso restringido al personal de apoyo

- **Salud:** 81. Bajo 100: `memoria_peak_mb` 7, `memoria_final_mb` 7.
- **Resultado:** PASSED en 25 commits desde `0036d3b`.
- **Veredicto:** Resultado real, salud FP (C-13, C-1, C-2).
- **Por qué:**
  - Es el único test cuya memoria subió en `9d2b77c` en lugar de bajar: `peak` de 0,1655 (`725d165`) a 0,178, y `final` de 0,1268 a 0,139. Hoy, `peak` 0,179 frente al objetivo 0,165 (`min_especial` en `2aa7fc9`…`0190b2b`; tol. 0) y `final` 0,140 frente a 0,126 (tol. 1,3): +14,3 KB en las dos.
  - Sus 3 clientes (anónimo, solicitante y validador) hacen su primera petición en la Ejecución y cargan ahí la cadena de middleware, que desde `9d2b77c` incluye WhiteNoise. La vista responde con una redirección, sin plantilla, así que no recibe la bajada de estáticos de los demás.
  - E3: sin WhiteNoise, `9d2b77c` vuelve a 0,163. E3b: con el middleware precargado en `cliente()`, 0,140 en los dos commits. La redirección no cambió.
  - Consultas (6, 6, 0, 0), constantes.
- **Observaciones de la prueba:** cubre anónimo, solicitante y validador, y que el destino empiece con `/apoyo/entrar/`. No prueba una cuenta de administrador sin el rol de apoyo, ni que la redirección conserve `next=/apoyo/`. El criterio no exige ninguno de los dos.
- **Qué hacer:**
  - C-13: cargar el middleware de cada cliente en el Setup (ayuda `cliente()`).
  - Opcional: agregar el administrador sin rol de apoyo.
- **¿Se descarta con certeza?** Sí: E3 y E3b reproducen y anulan el salto.

### AC2: Datos de cada bloque

#### Caso AC2-001 · Presencia y semántica de los datos del bloque

- **Salud:** 99. Bajo 100: `memoria_final_mb` 92.
- **Resultado:** PASSED en 24 commits desde `8d11c4c`.
- **Veredicto:** Sano. Salud FP menor (C-1, C-13).
- **Por qué:**
  - Comprueba los 6 encabezados literales y la fila completa (`08:10–09:40`, "Rosa Pérez", "Decanatura", `3`), con un número de personas distinto de 1 para que no coincida por defecto.
  - La memoria: `final` 0,384 frente a 0,380 de `9d2b77c` (+4,1 KB; tol. 2,1); `fe9d8f1` dio 0,385. Consultas (7, 7, 0, 1).
- **Observaciones de la prueba:** las columnas "Estado" y "Check-out" se comprueban como encabezados, pero no se lee su valor. Con el Setup de hoy en `NO_HABILITADA`, la fila dice «No confirmada» (C-15).
- **Qué hacer:** C-1 y C-13. Opcional: Setup confirmado (C-15).
- **¿Se descarta con certeza?** Sí.

#### Caso AC2-002 · Coherencia con la solicitud registrada

- **Salud:** 99. Bajo 100: `memoria_final_mb` 89.
- **Resultado:** PASSED en 24 commits desde `8d11c4c`.
- **Veredicto:** Sano. Salud FP menor (C-1, C-13).
- **Por qué:**
  - Dos reservas de hoy con solicitante, área y personas distintos (Rosa, "Decanatura", 2; Luis Soto, "Educación Continua", 4). Un cruce de datos entre filas haría fallar la tupla.
  - La memoria: `final` 0,390 frente a 0,384 de `9d2b77c` (+6,1 KB; tol. 2,1); `fe9d8f1` dio 0,391. Consultas (7, 7, 0, 1): con dos reservas no aparece ningún N+1.
- **Observaciones de la prueba:** las dos reservas tienen horarios distintos, así que el orden ya separa las filas. Con las dos en el mismo bloque, el test probaría además que la fila no toma los datos de la otra reserva del mismo horario. No es exigencia del criterio.
- **Qué hacer:** C-1 y C-13.
- **¿Se descarta con certeza?** Sí.

#### Caso AC2-003 · Solicitante sin nombre registrado

- **Salud:** 99. Bajo 100: `memoria_final_mb` 92.
- **Resultado:** PASSED en 24 commits desde `8d11c4c`.
- **Veredicto:** Sano. Salud FP menor (C-1, C-13).
- **Por qué:**
  - Literal `anonima@uach.cl` en la columna "Solicitante". Corresponde a `_nombre` (`get_full_name() or email`).
  - La memoria: `final` 0,384 frente a 0,380 de `9d2b77c` (+4,1 KB; tol. 2,1); `fe9d8f1` dio 0,385. `peak` en su objetivo (0,493). Consultas (7, 7, 0, 1).
- **Observaciones de la prueba:** ninguna. Un nombre hecho solo de espacios también caería en el correo, porque `get_full_name()` de Django aplica `strip()`.
- **Qué hacer:** C-1 y C-13.
- **¿Se descarta con certeza?** Sí.

#### Caso AC2-004 · Robustez ante caracteres especiales o maliciosos

- **Salud:** 99. Bajo 100: `memoria_final_mb` 89.
- **Resultado:** PASSED en 24 commits desde `8d11c4c`.
- **Veredicto:** Sano. Salud FP menor (C-1, C-13).
- **Por qué:**
  - Comprueba las dos cosas que importan: que el HTML no contiene `<script>alert(1)</script>` ni `<b>Área</b>` sin escapar, y que la fila los muestra como texto.
  - La memoria: `final` 0,400 frente a 0,394 de `9d2b77c` (+6,1 KB; tol. 2,1); `fe9d8f1` dio 0,401. Consultas (14, 14, 0, 7): son dos `GET` idénticos.
- **Observaciones de la prueba:** hace dos `GET` en la Ejecución, uno para el HTML crudo y otro para `_tabla`. Duplica el costo medido y las 7 duplicadas (C-12). Basta un `GET` y parsear su contenido.
- **Qué hacer:** un solo `GET` en Ejecución; C-1 y C-13.
- **¿Se descarta con certeza?** Sí.

### AC3: Consulta de otros días

#### Caso AC3-001 · Consulta de un día próximo

- **Salud:** 99. Bajo 100: `memoria_final_mb` 89.
- **Resultado:** PASSED en 24 commits desde `8d11c4c`.
- **Veredicto:** Sano. Salud FP menor (C-1, C-13).
- **Por qué:**
  - Con una reserva de hoy y otra en la primera fecha pedible, comprueba que solo se lista `09:40–11:10` y que el título no dice "Hoy". Una vista que ignore `fecha` fallaría.
  - La memoria: `final` 0,385 frente a 0,379 de `9d2b77c` (+6,1 KB; tol. 2,1). `peak` 0,495 frente a 0,493 de `7770bef` (+2,0 KB, dentro de la tol. de 2,1). Es el test más sensible a la ventana: con la ventana desde `9d2b77c` bajaría a 93 (sección 7), por esos 2 KB.
  - Consultas (7, 7, 0, 1).
- **Observaciones de la prueba:** `not titulo.startswith("Hoy")` es un oráculo negativo. Un título vacío o equivocado también lo cumple. Afirmar la fecha formateada sería más fuerte.
- **Qué hacer:** afirmar el título literal de la fecha; C-1 y C-13.
- **¿Se descarta con certeza?** Sí.

#### Caso AC3-002 · Navegación al día anterior, al siguiente y a hoy

- **Salud:** 98. Bajo 100: `memoria_peak_mb` 90, `memoria_final_mb` 91.
- **Resultado:** PASSED en 25 commits desde `0036d3b`.
- **Veredicto:** Sano. Salud FP menor (C-1, C-13).
- **Por qué:**
  - Fechas fijas (`2027-01-01`, `2027-12-31`, `2028-03-01`), independientes del reloj, con los enlaces literales del cambio de año y del 29 de febrero bisiesto, y el enlace "Hoy".
  - La memoria: `peak` 0,593 frente a 0,588 de `9d2b77c` (+5,1 KB; tol. 4,0), con `fe9d8f1` de 0,588 a 0,593; `final` 0,416 frente a 0,411 (+5,1 KB; tol. 4,0). Aun con la tolerancia más alta de la historia, el salto de `fe9d8f1` la supera.
  - Consultas (21, 21, 0, 7): 3 `GET`.
- **Observaciones de la prueba:** el enlace "Hoy" se compara con `"?"`, un detalle de la plantilla. Si la plantilla cambiara a `href="/apoyo/"` el test fallaría sin defecto. No prueba los extremos `9999-12-30` → `9999-12-31` (D-1).
- **Qué hacer:** comparar el enlace "Hoy" resolviéndolo contra `/apoyo/` en lugar del literal; C-1 y C-13.
- **¿Se descarta con certeza?** Sí.

#### Caso AC3-003 · Fecha inválida en la dirección

- **Salud:** 99. Bajo 100: `memoria_final_mb` 92.
- **Resultado:** PASSED en 25 commits desde `0036d3b`.
- **Veredicto:** Sano en lo que prueba. Cobertura incompleta del criterio (D-1).
- **Por qué:**
  - Las tres entradas (`2027-13-45`, `abc`, vacía) responden 200 con "Hoy,". El oráculo es correcto.
  - Pero el caso pide que "una fecha mal formada o inexistente no provoque un error interno", y D-1 muestra dos fechas bien formadas que sí lo provocan (E11).
  - La memoria: `final` 0,473 frente a 0,469 de `9d2b77c` (+4,1 KB; tol. 2,7). Consultas (21, 21, 0, 13): 3 `GET` del mismo día. Supera `DUP_RISK` solo por repetición (C-12).
- **Observaciones de la prueba:**
  - Falta `2027-02-30`, una fecha "inexistente" de las que nombra el caso (hoy da 200).
  - Faltan los extremos `9999-12-31` y `0001-01-01` (D-1).
  - `20270104` y `2027-W01-1` se aceptan como fechas válidas (sección 5).
- **Qué hacer:** agregar `2027-02-30`, `9999-12-31` y `0001-01-01` a las entradas. Hoy, con D-1 sin corregir, el test fallaría: es el resultado esperado de un defecto real.
- **¿Se descarta con certeza?** Lo que el test afirma, sí. Que el criterio se cumpla, no: D-1 lo contradice.

#### Caso AC3-004 · Consulta de un día pasado

- **Salud:** 99. Bajo 100: `memoria_final_mb` 90.
- **Resultado:** PASSED en 13 commits desde `72ac1e6`. Antes, `TypeError` de `Checkout(asistio=…)` desde `8d11c4c` (C-7, C-14).
- **Veredicto:** Sano. Salud FP menor (C-1, C-13).
- **Por qué:**
  - Dos reservas confirmadas de hace una semana: una con check-out ("Completado") y otra sin él ("Hacer check-out"). Prueba los dos estados de AC6 en un día pasado, como pide ADR-14-02.
  - La memoria: `final` 0,388 frente a 0,383 de `9d2b77c` (+5,1 KB; tol. 2,1). `peak` usa la mediana (ventana corta) y da 100 (0,492 frente a 0,494).
  - Consultas (7, 7, 0, 1).
- **Observaciones de la prueba:** la ventana de 13 commits es un artefacto de la ayuda `_checkout`, que exige un campo de PR #50. La vista de un día pasado existe desde `ca284f5`.
- **Qué hacer:** C-14 (que `_checkout` no pase `asistio` si el modelo no lo tiene, o dejar la ventana anotada); C-1 y C-13.
- **¿Se descarta con certeza?** Sí.

### AC4: Solo reservas aprobadas o confirmadas

#### Caso AC4-001 · Reservas aprobadas y confirmadas listadas

- **Salud:** 99. Bajo 100: `memoria_final_mb` 91.
- **Resultado:** PASSED en 24 commits desde `8d11c4c`.
- **Veredicto:** Sano. Salud FP menor (C-1, C-13).
- **Por qué:**
  - Tres estados de confirmación (`NO_HABILITADA`, `PENDIENTE`, `CONFIRMADA`) en una fecha futura, con el literal «Aprobada», «Aprobada», «Confirmada». Coincide con ADR-14-02 ("«Aprobada» agrupa").
  - La memoria: `final` 0,393 frente a 0,388 de `9d2b77c` (+5,1 KB; tol. 2,1); `fe9d8f1` dio 0,396. Consultas (7, 7, 0, 1).
- **Observaciones de la prueba:** ninguna. Al usar una fecha futura, evita el efecto de C-15.
- **Qué hacer:** C-1 y C-13.
- **¿Se descarta con certeza?** Sí.

#### Caso AC4-002 · Solicitudes pendientes excluidas

- **Salud:** 99. Bajo 100: `memoria_final_mb` 91.
- **Resultado:** PASSED en 24 commits desde `8d11c4c`.
- **Veredicto:** Sano. Salud FP menor (C-1, C-13).
- **Por qué:**
  - Una pendiente y una aprobada en el mismo bloque y la misma fecha: solo debe aparecer "Rosa Pérez". Un filtro por bloque en lugar de por estado fallaría.
  - La memoria: `final` 0,384 frente a 0,379 de `9d2b77c` (+5,1 KB; tol. 2,1); `fe9d8f1` dio 0,386. `peak` en su objetivo (0,494). Consultas (7, 7, 0, 1).
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** C-1 y C-13.
- **¿Se descarta con certeza?** Sí.

#### Caso AC4-003 · Solicitudes rechazadas o retiradas excluidas

- **Salud:** 99. Bajo 100: `memoria_final_mb` 94.
- **Resultado:** PASSED en 24 commits desde `8d11c4c`.
- **Veredicto:** Sano. Salud FP menor (C-1, C-13).
- **Por qué:**
  - Rechazada y retirada: no hay filas y aparece el aviso de día vacío.
  - La memoria: `final` 0,374 frente a 0,371 de `9d2b77c` (+3,1 KB; tol. 1,1). Es la menor diferencia de los 26, y aun así baja 6 puntos por la tolerancia de 1,1 KB.
  - Consultas (7, 7, 0, 1).
- **Observaciones de la prueba:** las dos solicitudes quedan con la confirmación por defecto. Una rechazada con la confirmación en `CONFIRMADA` (estado incoherente) no se prueba; no es exigible.
- **Qué hacer:** C-1 y C-13.
- **¿Se descarta con certeza?** Sí.

#### Caso AC4-004 · Aparición al aprobarse

- **Salud:** 98. Bajo 100: `memoria_peak_mb` 90, `memoria_final_mb` 91.
- **Resultado:** PASSED en 24 commits desde `8d11c4c` (E5: con imports perezosos todavía fallaría en `78208b6`; pasaría desde `2865189`).
- **Veredicto:** Sano. Salud FP menor (C-1, C-13, C-4).
- **Por qué:**
  - Antes: lista vacía; después de `resolver(…, True, …)`: "Rosa Pérez", «Aprobada». Usa la función real del validador, no un `update`, así que prueba la integración.
  - Consultas (25, 22, 1, 8), constantes: 11 sentencias son de `resolver` (E9), con 2 marcadores (C-3, constantes).
  - La memoria: `peak` 0,559 frente a 0,554 de `9d2b77c` (+5,1 KB; tol. 2,7), con `fe9d8f1` de 0,554 a 0,559; `final` 0,439 frente a 0,434 (+5,1 KB; tol. 2,1).
- **Observaciones de la prueba:** `resolver` está en la Ejecución porque es el disparador del criterio, y es razonable. Si `resolver` crece (notificaciones, reglas), este test lo medirá como costo de US-14 (C-4).
- **Qué hacer:** anotar en las Notas del caso que la Ejecución incluye la aprobación; C-1 y C-13.
- **¿Se descarta con certeza?** Sí para la salud actual. Un salto futuro de consultas habrá que atribuirlo con E9 antes de culpar a US-14.

### AC5: Reservas canceladas

#### Caso AC5-001 · Reserva cancelada por el solicitante

- **Salud:** 99. Bajo 100: `memoria_final_mb` 87.
- **Resultado:** PASSED en 24 commits desde `8d11c4c`.
- **Veredicto:** Sano. Salud FP menor (C-1, C-13).
- **Por qué:**
  - Ayer: cancelada (estado «Cancelada», clase `cancelada`, check-out "—" aunque el bloque ya terminó) frente a confirmada (sin la clase, con "Hacer check-out"). Es la marca que decidió ADR-14-02. E13b lo confirma: si se ocultan las canceladas, el test falla.
  - La memoria: `final` 0,391 frente a 0,384 de `9d2b77c` (+7,2 KB; tol. 2,1). Es la mayor diferencia de `final` entre los tests de un solo `GET`; `fe9d8f1` la lleva de 0,384 a 0,391.
  - Consultas (7, 7, 0, 1).
- **Observaciones de la prueba:** comprueba la clase CSS, no el tachado visible. Eso depende de `apoyo.css`, fuera del alcance de pytest (ADR-G-13).
- **Qué hacer:** C-1 y C-13.
- **¿Se descarta con certeza?** Sí.

#### Caso AC5-002 · Reserva no confirmada a tiempo

- **Salud:** 99. Bajo 100: `memoria_final_mb` 90.
- **Resultado:** PASSED en 23 commits desde `da01bef`. En `8d11c4c` falla con `assert 'Aprobada' == 'No confirmada'`.
- **Veredicto:** Sano. Salud FP menor (C-1, C-13).
- **Por qué:**
  - El fallo de `8d11c4c` es anacrónico pero real: el estado «No confirmada» lo agrega US-03 en `da01bef` (PR #44), que toca `uso/services.py` y `uso/bloques.html` (V en C-1). El criterio de US-14 depende de esa regla (ADR-G-05).
  - La memoria: `final` 0,385 frente a 0,380 de `9d2b77c` (+5,1 KB; tol. 2,7). Consultas (7, 7, 0, 1).
- **Observaciones de la prueba:** usa ayer con `PENDIENTE`. No prueba el día en curso, donde la regla de `estado_clave` (`fecha <= hoy`) ya la marca no confirmada antes de que termine el bloque. Eso es justamente lo que produce el efecto de C-15 en los Setup de hoy.
- **Qué hacer:** C-1 y C-13. Si el equipo confirma que el día en curso ya cuenta como no confirmada, agregar esa variante con reloj fijo.
- **¿Se descarta con certeza?** Sí.

#### Caso AC5-003 · Reserva cancelada por un bloqueo de la sala

- **Salud:** 98. Bajo 100: `memoria_peak_mb` 90, `memoria_final_mb` 90.
- **Resultado:** PASSED en 24 commits desde `8d11c4c` (E5: antes, el bloqueo no cancelaba la reserva, `'NO_HABILITADA' == CANCELADA`).
- **Veredicto:** **Posible FP del resultado**. Salud FP menor (C-1, C-13, C-4, C-11).
- **Por qué:**
  - El oráculo de la fila es `all("cancelada" in clases and Check-out == "—" for f in filas)`, que se cumple con una lista vacía. Acepta "o no aparece", pero ADR-14-02 (Aceptado) decidió la marca: "la reserva cancelada se muestra tachada y con el estado «Cancelada»". ADR-14-02 lista AC5-001 como caso afectado, no AC5-003, y el oráculo no se actualizó.
  - E13a: si la vista ocultara los bloques con bloqueo, la suite completa pasaría 26/26. E13b: si ocultara todas las canceladas, AC5-001 y AC5-004 fallarían, pero AC5-003 seguiría pasando.
  - La parte `Check-out == "—"` no puede fallar: la fecha es la primera pedible (futura) y un bloque futuro nunca ofrece check-out.
  - Las aserciones de que la reserva queda `CANCELADA` y del aviso "La sala está bloqueada" sí prueban algo, pero son de US-17.
  - Salud: consultas (21, 13, 2, 1), de las que 14 son de `afectadas` y `bloquear` (E9), con 6 marcadores constantes. La memoria: `peak` 0,491 frente a 0,486 (+5,1 KB; tol. 2,1), con `fe9d8f1` de 0,486 a 0,492; `final` 0,433 frente a 0,428 (+5,1 KB).
- **Observaciones de la prueba:** `reserva.refresh_from_db()` está en la Ejecución (C-11).
- **Qué hacer:**
  - Afirmar exactamente una fila, con estado «Cancelada» y la clase `cancelada` (ADR-14-02).
  - Para que "sin check-out" pueda fallar, usar una fecha pasada, creando el bloqueo directamente si `bloquear` no admite fechas pasadas, o retirar esa parte.
  - Agregar AC5-003 a los casos afectados de ADR-14-02.
  - Mover `refresh_from_db` a Verificación.
- **¿Se descarta con certeza?** No mientras el oráculo acepte la lista vacía: E13a demuestra un defecto que pasaría. La salud, sí.

#### Caso AC5-004 · Bloque cancelado y vuelto a aprobar

- **Salud:** 99. Bajo 100: `memoria_final_mb` 92.
- **Resultado:** PASSED en 24 commits desde `8d11c4c`.
- **Veredicto:** Sano. Salud FP menor (C-1, C-13).
- **Por qué:**
  - Mismo bloque y fecha: Rosa «Cancelada» con la clase `cancelada` y Luis «Aprobada» sin ella. Una vista que muestre solo la última, o que mezcle estados, fallaría (E13b lo confirma).
  - La memoria: `final` 0,389 frente a 0,385 de `9d2b77c` (+4,1 KB; tol. 2,1). `peak` en su objetivo (0,494). Consultas (7, 7, 0, 1).
- **Observaciones de la prueba:** indexa las filas por solicitante (`por_persona`). Si apareciera una fila duplicada del mismo solicitante, el diccionario la ocultaría. Afirmar además `len(filas) == 2` lo cerraría.
- **Qué hacer:** agregar `len(filas) == 2`; C-1 y C-13.
- **¿Se descarta con certeza?** Sí.

### AC6: Estado del check-out de cada bloque

#### Caso AC6-001 · Bloque con check-out completado

- **Salud:** 97. Bajo 100: `memoria_peak_mb` 87, `memoria_final_mb` 87.
- **Resultado:** PASSED en 13 commits desde `72ac1e6` (antes, `TypeError` de `asistio`; C-7, C-14).
- **Veredicto:** Sano. Salud FP menor (C-1, C-13, C-4).
- **Por qué:**
  - "Completado", el enlace al código del ticket y el detalle (`200`, "Check-out completado"). Prueba las dos mitades del caso: el estado y que se pueda consultar.
  - Consultas (14, 14, 0, 3): 7 de la vista de bloques y 7 del detalle de check-out (US-15).
  - La memoria: `peak` 0,643 frente a 0,636 de `9d2b77c` (+7,2 KB; tol. 3,2), con `fe9d8f1` de 0,636 a 0,641; `final` 0,566 frente a 0,559 (+7,2 KB; tol. 2,7). La mitad de lo medido es de US-15.
- **Observaciones de la prueba:** el `GET` del detalle en la Ejecución mide código de US-15. El enlace se puede seguir igual en Verificación.
- **Qué hacer:** llevar `client.get(enlace…)` a Verificación (C-4); C-1 y C-13.
- **¿Se descarta con certeza?** Sí para la salud actual. Que un salto futuro sea de US-14, solo después de mover el `GET`.

#### Caso AC6-002 · Bloque terminado sin check-out

- **Salud:** 99. Bajo 100: `memoria_final_mb` 90.
- **Resultado:** PASSED en 24 commits desde `8d11c4c`.
- **Veredicto:** Sano en lo que prueba. Cobertura parcial del borde de hoy (C-15).
- **Por qué:**
  - Reserva confirmada de ayer: "Hacer check-out" con el enlace a su ticket. Es correcto, pero ayer siempre está terminado.
  - E8: un defecto que nunca marque pendiente un bloque de hoy ya terminado (`t["fecha"] < ahora.date()`) pasa la suite a las 07:00 y a las 23:30. Para el personal de apoyo es el caso más frecuente: hacer el check-out el mismo día.
  - La memoria: `final` 0,385 frente a 0,380 de `9d2b77c` (+5,1 KB; tol. 3,2). Consultas (7, 7, 0, 1).
- **Observaciones de la prueba:** ninguna sobre el oráculo, que es literal y correcto.
- **Qué hacer:** agregar, con el reloj fijado (por ejemplo, a las 10:00), un bloque de hoy de 08:10–09:40 que debe decir "Hacer check-out"; C-1 y C-13.
- **¿Se descarta con certeza?** El resultado de lo que afirma, sí. Que el criterio se cumpla el día en curso, no con esta prueba.

#### Caso AC6-003 · Bloque aún no terminado

- **Salud:** 98. Bajo 100: `memoria_peak_mb` 88, `memoria_final_mb` 89.
- **Resultado:** PASSED en 24 commits desde `8d11c4c`.
- **Veredicto:** Sano en lo que prueba. Cobertura parcial del borde de hoy (C-15, C-4).
- **Por qué:**
  - Reserva confirmada futura: "—" en la fila y `404` en la URL directa del check-out. Es correcto, pero un bloque futuro nunca está terminado.
  - E8: un defecto que marque pendiente cualquier bloque de hoy (`t["fecha"] <= ahora.date()`) pasa la suite completa.
  - Consultas (12, 12, 0, 3): 5 son de la vista de check-out de US-15 (E9).
  - La memoria: `peak` 0,520 frente a 0,514 de `9d2b77c` (+6,1 KB; tol. 2,1), con `fe9d8f1` de 0,514 a 0,521; `final` 0,449 frente a 0,443 (+6,1 KB; tol. 3,2).
- **Observaciones de la prueba:** el `404` lo decide la vista de US-15 (`checkout` responde `Http404` si el bloque no existe o si su estado de check-out es `None`, como en un bloque no terminado), así que esa parte prueba la regla compartida, no la vista de US-14. Es lo que pide el caso ("ni permite iniciar su check-out").
- **Qué hacer:** agregar, con el reloj fijado a las 08:30, un bloque de hoy de 08:10–09:40 que debe decir "—"; C-1 y C-13.
- **¿Se descarta con certeza?** El resultado de lo que afirma, sí. El borde de hoy, no con esta prueba.

#### Caso AC6-004 · Estado compartido entre el personal de apoyo

- **Salud:** 99. Bajo 100: `memoria_final_mb` 90.
- **Resultado:** PASSED en 13 commits desde `72ac1e6` (C-7, C-14).
- **Veredicto:** Sano. Salud FP menor (C-1, C-13, C-4).
- **Por qué:**
  - Una cuenta registra el check-out y la otra lo ve "Completado". La vista no filtra por persona (`bloques_del_dia` consulta `Checkout` por fecha), así que el oráculo es el adecuado.
  - Consultas (13, 9, 2, 1): 6 son de la ayuda `_checkout` en la Ejecución (E9), con 2 marcadores.
  - La memoria: `final` 0,427 frente a 0,422 de `9d2b77c` (+5,1 KB; tol. 3,2). `peak` usa la mediana (ventana corta) y da 100 (0,536 frente a 0,5375).
- **Observaciones de la prueba:** el "registro" es un `Checkout.objects.create` directo, no el formulario de US-15. Para el criterio basta, porque lo que se prueba es la visibilidad, pero no tiene por qué estar en la Ejecución.
- **Qué hacer:** llevar `_checkout` al Setup y dejar en la Ejecución solo el `GET` de la segunda cuenta (C-4); C-1 y C-13.
- **¿Se descarta con certeza?** Sí.

### AC7: Asignación de los bloques al personal de apoyo

#### Caso AC7-001 · Todo el personal de apoyo ve todos los bloques del día

- **Salud:** 97. Bajo 100: `memoria_peak_mb` 85, `memoria_final_mb` 86.
- **Resultado:** PASSED en 24 commits desde `8d11c4c`.
- **Veredicto:** Sano. Salud FP menor (C-1, C-13).
- **Por qué:**
  - Dos cuentas de apoyo ven las mismas 3 filas (`len(primera) == 3` evita que dos listas vacías pasen), como decide ADR-14-01.
  - Consultas (14, 14, 0, 5): dos `GET`, uno por cuenta.
  - La memoria: `peak` 0,552 frente a 0,545 de `9d2b77c` (+7,2 KB; tol. 2,1), con `fe9d8f1` de 0,545 a 0,552; `final` 0,367 frente a 0,360 (+7,2 KB; tol. 2,1). Es el `peak` más penalizado después de AC1-005.
- **Observaciones de la prueba:**
  - Ninguna de las dos cuentas tiene un área o un vínculo con las reservas. Si en el futuro la vista filtrara por área del personal, el test lo detectaría solo si una de las dos cuentas quedara sin bloques.
  - La segunda cuenta hace su primera petición en la Ejecución, como los clientes de AC1-005 (C-13). Su efecto no se midió por separado.
  - Hereda el Setup de hoy de C-15. Con el defecto UTC sembrado falla a las 23:30 (E7), lo que es correcto.
- **Qué hacer:** C-13 (middleware del segundo cliente en Setup), C-1. Opcional: dar a cada cuenta un área distinta para que un filtro por persona o por área falle siempre.
- **¿Se descarta con certeza?** Sí.

---

## 7. Salud global recalculada

Calculada con la reimplementación M1 sobre el mismo CSV:

| Escenario | Tests | Salud global |
| --- | --- | --- |
| Informe de la herramienta (todos, sin excluir nada, regla vigente desde `c7d06e8`) | 26 | **98,0** (informe: 98) |
| Regla del protocolo: excluir `sin_passed` y dejar los defectos con test en 0 (`!sin_passed`) | 26 (0 excluidos, 0 en 0) | **98,0** |
| Corrigiendo solo AC1-005 (C-13: middleware precargado; inferido de E3b, AC1-005 en 100) | 26 | 98,73 |
| Piso de tolerancia de memoria de 8 KB (C-1) | 26 | 99,31 (AC1-005 en 82) |
| Sin `min_especial` en memoria (C-2) | 26 | 99,31 (AC1-005 en 82) |
| Ventana desde `9d2b77c` (sin el tramo anterior a WhiteNoise) | 26 | 99,73 (AC3-001 en 93) |
| Sin las métricas de memoria | 26 | **100** |

- Los escenarios sin artefactos demostrables (C-13 corregido, junto con el piso de C-1 o sin `min_especial`) dejan los 26 tests en 100 o a 1 punto. Ninguna métrica de consultas ni de tiempo está bajo 100 en ningún escenario.
- La salud de US-14 no tiene ninguna señal de regresión propia. Lo que la herramienta muestra bajo 100 es el método de medición de memoria: el mínimo artificial de `9d2b77c` como objetivo, la carga del middleware en la Ejecución y una tolerancia menor que el ruido.
- La cifra 98 no refleja D-1 ni el hueco de E8. La salud mide el costo de los tests que pasan, no la cobertura: un defecto sin test no baja ninguna métrica.

---

## 8. Recomendaciones ordenadas

| N.º | Qué | Dónde | Resuelve | Prioridad |
| --- | --- | --- | --- | --- |
| 1 | Reportar D-1 (500 con `9999-12-31` y `0001-01-01`) | Desarrollo, `uso/views.py` | D-1 | Media |
| 2 | Agregar `2027-02-30`, `9999-12-31` y `0001-01-01` a las entradas de AC3-003 | AC3-003 | Cobertura de D-1 | Media |
| 3 | Oráculo de AC5-003 con la marca de ADR-14-02 (una fila «Cancelada»), fecha que permita fallar a "sin check-out", y AC5-003 en los casos afectados de ADR-14-02 | AC5-003, ADR-14-02 | Posible FP del resultado (E13a) | Media |
| 4 | Ayuda de reloj fijo; AC1-001 a las 23:30 de Santiago; AC6-002 y AC6-003 con un bloque de hoy terminado y otro sin terminar | `utiles_pruebas.py`, AC1-001, AC6-002, AC6-003 | C-15, posible FP de AC1-001, hueco de E8 | Media |
| 5 | Precargar `staticfiles_storage` en el precalentamiento y el middleware de cada cliente en `cliente()` | `src/conftest.py`, `src/utiles_pruebas.py` | C-13 (26 tests; AC1-005 de 81 a 100) | Alta para la lectura de la memoria |
| 6 | Que `conftest.py` conserve el historial si el CSV tiene columnas extra | `src/conftest.py` | C-10 | Alta (riesgo de pérdida de datos) |
| 7 | Piso de tolerancia de memoria ≥ 8 KB, memoria en las 5 repeticiones y control vacío | `qa-metricas`, runner | C-1 (25 tests) | Alta |
| 8 | `min_especial` fuera de la memoria, o limitado a commits que tocan la historia | `qa-metricas` | C-2 | Media |
| 9 | Quitar la aserción vacía `de_hoy.fecha == hoy` | AC1-001 | Oráculo vacío | Baja |
| 10 | Llevar a Setup o a Verificación lo que no es el disparador: `_checkout` de AC6-004 a Setup, `GET` del detalle de AC6-001 y `refresh_from_db` de AC5-003 a Verificación; anotar `resolver` en las Notas de AC4-004 | AC4-004, AC5-003, AC6-001, AC6-004 | C-4, C-11 | Baja |
| 11 | Un solo `GET` en la Ejecución | AC2-004 | Medición duplicada (C-12) | Baja |
| 12 | Imports perezosos y ayudas `_bloques_de` y `_checkout` tolerantes a modelos anteriores | `test_bloques_personal_apoyo.py` | C-14 (ventana de 24 a 40 commits) | Baja |
| 13 | Setup de hoy con `confirmacion=EstadoC.CONFIRMADA`, o nota en los casos | AC1-001 a AC1-003, AC2-001 a AC2-004, AC7-001 | C-15 (escenario irreal) | Baja |
| 14 | Oráculos más fuertes: título literal en AC3-001, `len(filas) == 2` en AC5-004, enlace "Hoy" resuelto en AC3-002 | AC3-001, AC3-002, AC5-004 | Oráculos débiles o frágiles | Baja |
| 15 | Fecha del commit en el informe y filas copiadas fuera de σ y de la mediana | `qa-metricas` | C-5, C-6 | Baja |
| 16 | Reportar R-1 (doble lectura de bloqueos) | Desarrollo, `uso/views.py` y `uso/services.py` | R-1 | Baja |

---

## 9. Referencias

- Protocolo QA (`docs/tests/protocolo-qa.md`):
  - 4.2 (etiquetas), 4.3, 5.3 (oráculos), 5.4 (historial), 5.5 (casos sin implementar);
  - 6.3 (cuidados), 6.4 (cálculo de salud);
  - 7.1 a 7.4 (auditoría, falsos positivos conocidos, `sin_passed`, reproducción);
  - 9.1 (prioridades), 9.2;
  - 13.1 a 13.3 (scripts de correspondencia y series).
- Decisiones de US-14 (`docs/adr/adr-us-14-bloques-del-personal-de-apoyo.md`):
  - ADR-14-01: todo el personal de apoyo ve todos los bloques. Caso AC7-001.
  - ADR-14-02: días futuros y pasados sin límite, la cancelada se marca tachada, «Aprobada» agrupa. Casos AC3-001 a AC3-004, AC4-001 y AC5-001 según el ADR; este informe propone agregar AC5-003. Relacionada con D-1 ("sin límite").
- Decisiones generales (`docs/adr/adr-general.md`):
  - ADR-G-05: qué cuenta como inasistencia (no confirmar a tiempo). Caso AC5-002 y supuesto 1 (C-15).
  - ADR-G-13: pruebas en el navegador. Caso AC5-001 (tachado visible).
  - Ningún ADR-G cita a US-14 entre sus criterios, y el ADR de US-14 dice "Decisiones generales que también la afectan: Ninguna".
- Commits de `main` citados:
  - `e940d8f`, `53e9928` (PR #2), `f357707` (#3), `02652a7` (#4);
  - `ca284f5` (#10) con `8073815`; `dc057b4` (#23) con `a0a92fd`; `23d383d` (#24), `b7b9a84` (#25), `78208b6` (#27);
  - `2865189` (#42), `0036d3b`, `8d11c4c` (#43), `da01bef` (#44), `e61af05` (#49);
  - `2aa7fc9` (#51), `be6edc7` (#52), `561bba1` (#53), `d7a12ff` (#54), `72ac1e6` (#50);
  - `0190b2b` (#55), `725d165` (#56), `9d2b77c` (#57), `fe9d8f1` (#58);
  - `7770bef` (#65), `d9c19fc` (#66);
  - en la rama: `ca36b21` (implementación de las pruebas de US-14) y `91a84e5` (decisiones de US-20 movidas a US-15).
- Herramienta: `qa-metricas`, `src/domain.js` (`scoreMetric`, `toleranciaRuido`), `config.json` (`PISO`, `DUP_OK` = 2, `DUP_RISK` = 10); commit `c7d06e8` (quita la exclusión de `sin_passed`).
