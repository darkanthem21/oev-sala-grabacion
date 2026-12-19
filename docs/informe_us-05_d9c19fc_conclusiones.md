# Conclusiones del cruce: informe US-05 (d9c19fc) frente a casos y pruebas

| Dato | Valor |
| --- | --- |
| Fecha del análisis | 2026-12-19 |
| Rama | `fix/casos-prueba` (sobre `main` en `d9c19fc`) |
| Informe analizado | `docs/tests/informe_us-05_d9c19fc.md` (26 tests, 62 commits, salud global 89/100, 0 omitidos) |
| Datos crudos | `docs/tests/1-us-05.csv` (6 715 líneas, 20 columnas: 4 186 filas ERROR, 1 614 PASSED, 914 FAILED) |
| Casos documentados | `docs/tests/us-05-definicion-de-areas-academicas.md` |
| Implementación de las pruebas | `src/personas/tests/test_areas_academicas.py` |
| Código revisado (solo lectura) | `src/personas/views.py` (`areas`), `src/personas/permisos.py` (`solo_administradores`), `src/personas/forms.py` (`AreaForm`, `UsuarioForm`), `src/personas/services.py` (`guardar_area`, `cambiar_estado`, `guardar_usuario`), `src/personas/carga.py` (`_normal`, `revisar`, `aplicar`), `src/personas/models.py`, `src/personas/admin.py`, `src/agenda/models.py` (`Bloque.areas_vigentes`, `admite`, `solo_para`), `src/agenda/views.py` (`editar_bloque`, `_quien_lo_pide`), `src/solicitudes/views.py`, `src/solicitudes/forms.py`, `src/solicitudes/models.py` (`SolicitudBloque.clean`), `src/solicitudes/calendar.py`, `src/utiles_pruebas.py`, `src/conftest.py`, `src/oev/settings.py` |
| Motor de salud revisado | repositorio `qa-metricas`, `src/domain.js` (`scoreMetric`, `toleranciaRuido`) |

Este documento es la única salida del análisis. No modifica el `.md` de la historia, el `.py`, el CSV ni el informe de la herramienta. Por eso no usa el formato de los documentos de pruebas: lo que aquí se propone cambiar en esos archivos queda como recomendación.

## Contenido

1. Cómo leer este informe
2. Resumen
3. Método y pruebas realizadas
4. Causas transversales (C-1 a C-16)
5. Defectos reales (D-1 y D-2) y observaciones reales menores (R-1 a R-3)
6. Análisis test por test
7. Salud global recalculada
8. Recomendaciones ordenadas
9. Referencias

---

## 1. Cómo leer este informe

Cada test se juzga en dos niveles, porque pueden ser falsos por separado:

- **Resultado** (PASSED, FAILED o SKIPPED): ¿el test pasa o falla por la razón que dice probar? Un **falso positivo del resultado** es un test que pasa aunque el criterio no se cumple, o que falla por algo que no es un defecto.
- **Salud** (las métricas del informe): ¿la baja de salud refleja un cambio real del código de US-05? Un **falso positivo de salud** es una métrica baja que no se debe a un defecto o regresión de US-05: un artefacto de la herramienta, código de otra historia medido dentro del test, ruido de medición o un costo necesario castigado sin tolerancia.

Veredictos usados:

| Veredicto | Significado |
| --- | --- |
| **Sano** | Resultado real y salud real (100 o casi: aquí, 97 o más). |
| **Resultado real, salud FP** | El test prueba lo que dice, pero la salud baja por causas que no son un defecto de US-05. |
| **Defecto real** | El test falla y el defecto se confirmó por una segunda vía (protocolo 7.4). |
| **No implementado** | Test en `skip` en todos los commits: la funcionalidad no existe. Su 0 no es un defecto. |
| **Posible FP del resultado** | El test pasa, pero su oráculo es débil o contradice el criterio vigente. |

Las causas que se repiten en muchos tests se explican una vez en la sección 4 (C-n) y cada test las cita. C-1 a C-12 tienen el mismo significado que en las conclusiones de US-01, pero se verificaron de nuevo con los datos de US-05. C-13 a C-16 son nuevas. Los códigos R, X, V y FP son los del protocolo QA, sección 7.1.

Hay una diferencia con US-01: **en US-05 ningún test falla**, así que ningún test tiene el veredicto "Defecto real". Los dos defectos de la sección 5 (D-1 y D-2) se encontraron en el cruce y se reprodujeron fuera de pytest, pero ningún test los detecta hoy.

---

## 2. Resumen

1. **Los 26 tests pasan en `d9c19fc` y en todos los commits desde su primer PASSED.** No hay defectos detectados por un test ni casos sin implementar.
   - Veredictos: 15 Sano, 7 Resultado real con salud FP y 4 Posible FP del resultado.
   - 0 Defecto real y 0 No implementado.
2. **El cruce encontró dos defectos reales que ningún test detecta**, ambos confirmados con un script fuera de pytest:
   - **D-1 (Media):** si dos áreas difieren solo en tildes o en espacios (el panel lo permite), la carga de cuentas por planilla asigna a algunas cuentas un área que no es la de la planilla, sin avisar.
   - **D-2 (Media):** el panel de áreas responde `500` cuando el identificador del área no es numérico (`area=abc` o `area=`).
3. **Tests que pasan aunque la regla que prueban se rompa.** Cuatro tests tienen un oráculo que no detecta la falla que dicen cubrir. Se demostró con mutaciones del código hechas en copias (E13):
   - **AC3-003** pasa aunque el área no se desactive. Además fue un falso positivo real en `b706282` y `e61af05`: el test pasó con la desactivación rechazada por el login (E2).
   - **AC2-004** pasa aunque se debilite la regla "al menos un área activa": el caso del área inactiva lo rechaza el formulario, no la regla.
   - **AC6-006** pasa aunque la restricción del bloque no se aplique.
   - **AC6-002** pasa aunque el calendario no deje elegir ningún día.
4. **Ninguna baja de salud es un defecto de US-05.** Las causas son estas:
   - la tolerancia de memoria y el ruido de una sola muestra en frío (C-1, C-14);
   - el `gc.disable()` de la fase medida, que infla el pico de memoria (C-13);
   - los conteos sin tolerancia (C-2);
   - el código de US-02 y US-08 medido en Ejecución (C-4).
   - Las subidas de `7770bef` (bloques por área, PR #65) sí son código de US-05 AC6. Son costo necesario (V), salvo una consulta repetida por bloque (R-1, Baja).
5. **La salud global es 89,1 con las dos reglas.** La herramienta y el protocolo dan lo mismo, porque no hay tests sin PASSED (C-8 no afecta a US-05).
   - Sin la memoria, sube a **92,4**.
   - Con, además, una tolerancia mínima en los conteos, sube a **97,2**.
   - En ese escenario solo quedan bajo 100 AC2-002 (52, el asistente de US-02 medido dos veces) y AC3-003 (75, +3 lecturas de US-08).
6. **Las 7 pruebas de AC6 tienen 100 por construcción.** Su ventana es de 2 commits (`7770bef` y `d9c19fc`) sin ningún cambio en `src/` entre ambos (C-7).
7. **Hay tres observaciones reales menores (Baja):**
   - R-1: consulta repetida por bloque en el paso 3.
   - R-2: mensaje genérico de Django al enviar una cuenta nueva solo con un área inactiva.
   - R-3: el literal del aviso de AC6-001 en el `.md` ("del lunes") no es el que produce el código ("de los lunes"). La aserción parcial del test lo oculta.
8. **Riesgo operativo confirmado:** el `conftest.py` reescribe el CSV si no tiene sus 19 columnas (C-10). En la copia usada para P1, `1-us-05.csv` pasó de 6 715 líneas a 79. El CSV del repositorio no se tocó.

---

## 3. Método y pruebas realizadas

| N.º | Prueba | Resultado |
| --- | --- | --- |
| M1 | Reimplementación del motor de salud de `qa-metricas` (`scoreMetric`, `toleranciaRuido`, promedio de 10 métricas, duplicadas absolutas, redondeo `Math.round`) sobre el CSV | 26 de 26 tests dan la misma salud que el informe. AC3-005 vale 64,5 sin redondear: `Math.round` da 65, como el informe (el redondeo de Python daría 64). Global 89,08 (informe: 89). |
| M2 | Serie por commit de cada métrica y commits donde cambia (scripts 13.2 y 13.3 del protocolo) | Saltos de consultas, tiempo y memoria atribuidos a commits concretos (secciones 4 y 6). Solo 8 tests cambian sus conteos; los otros 18 tienen conteos constantes en toda su ventana. |
| M3 | Tramos de resultado por commit, con el mensaje de error de cada tramo | 40 commits en ERROR, un tramo FAILED anacrónico y PASSED continuo desde el primer PASSED de cada test: no hay ninguna fila sin PASSED después de él (C-7). |
| M4 | Ruido de memoria sobre código idéntico: 103 pares de una muestra real y una copiada del commit anterior | Mediana 0,51 KB; p90 de 3,07 KB (pico) y 4,10 KB (final); máximo 7,17 KB; 50 y 51 pares exactamente iguales. En los 572 pares (test, commit) ejecutados la memoria sale de una sola repetición real (C-1). |
| M5 | Lectura de las 26 funciones de prueba, de los 26 casos del `.md`, de los ADR de US-05 y generales, y del código de `main` | Observaciones de oráculo, alcance y fase en cada test (sección 6). |
| E1 | Anacronismo del helper `_admin()`, con un script Django independiente sobre `git archive` de `29a9106`, `e61af05` y `2aa7fc9` | En `29a9106` y `e61af05`, una cuenta con rol Administrador sin `is_staff` recibe `302` a `/configuracion/entrar/?next=…` en `GET /configuracion/areas/`. Con `is_staff=True` responde `200` y crea el área con "Creaste el área «Instituto de Informática»". En `2aa7fc9` las dos funcionan, porque ese commit cambió `staff_member_required` por `solo_administradores`. |
| E2 | AC3-003 paso a paso en `b706282`, `e61af05`, `2aa7fc9` y `fe9d8f1`, con las consultas de cada petición | En `b706282` y `e61af05`, el `POST` de desactivar termina en el ingreso (2 `SELECT`) y el área **sigue activa**, pero las aserciones del test se cumplen. En `2aa7fc9` la desactivación se ejecuta (13 consultas: `SAVEPOINT`, `UPDATE`, `INSERT` de `CambioArea`, `RELEASE`…) y el total pasa de 37 a 48, como en el CSV. En `fe9d8f1` se suman 3 `SELECT 1 … auth_group`: 1 en `resolver_solicitud` y 2 en `historial_validacion`. |
| E3 | AC1-006 en `e61af05` y `2aa7fc9`; AC3-004 en `9d2b77c` y `fe9d8f1` | AC1-006: +6 = un `SELECT 1 … auth_group` por petición autenticada (2 clientes × 3 peticiones), de `solo_administradores`. AC3-004: +1, el mismo chequeo de rol en el panel con `accion=eliminar`. Códigos 403, 403 y 400 en ambos commits. |
| E4 | AC2-002 y AC2-003 por petición en `561bba1`, `d7a12ff`, `50acfac`, `63c714a`, `eed76db` y `7770bef` | AC2-002, por cada una de las 2 solicitudes: en `d7a12ff` +1 `GET /solicitar/`, +4 paso 2 y +8 paso 3 (+26); en `63c714a` +1 paso 3 (+2); en `7770bef` +1 `GET /solicitar/`, +1 paso 1, +1 paso 2 y +4 paso 3 (+14). AC2-003: 72 → 77 → 80. Los totales del script son 2 menos en AC2-002 y 1 menos en AC2-003 que el CSV, porque el test llama a `bloque()` dentro de Ejecución. |
| E5 | AC3-002 y `GET /solicitar/` (el que miden AC3-005 y AC5-001) en `561bba1`, `d7a12ff`, `eed76db` y `7770bef` | AC3-002: 40 → 41 en `7770bef`, exactamente el CSV; el +1 es el prefetch de `agenda_bloque_areas` en el paso 1. `GET /solicitar/`: 21 → 22 en `d7a12ff` (+1 `SELECT` de `personas_area`, US-02) y 22 → 23 en `7770bef` (+1 prefetch de `agenda_bloque_areas`, AC6). |
| E6 | Paso 3 con 1 y con 3 bloques en `eed76db` y `7770bef` | Con 1 bloque, 37 → 41 consultas; con 3 bloques, 61 → 69. Los `SELECT` directos de `personas_area` pasan de 3 a 5 y de 3 a 9: +2 por bloque. Confirma R-1. |
| E7 | Memoria de `9d2b77c` (whitenoise): pytest con un test por proceso, como el runner, en `725d165`, `9d2b77c` y tres variantes de `9d2b77c` | Se reproduce: AC1-001 0,616 → 0,571 MB, AC2-005 0,578 → 0,532, AC1-006 0,274 → 0,288, AC3-004 0,641 → 0,646. Quitando `WhiteNoiseMiddleware` vuelven exactamente los valores de `725d165`. Quitando `LOGGING` o las cookies `SECURE` no cambia nada. En un proceso ya caliente no hay diferencia (346 frente a 346 KB). |
| E8 | Memoria de `7770bef`: pytest en frío y un script en procesos separados con el GC activo y desactivado | pytest: AC2-002 pico 1,532 → 1,850 MB, final 0,860 → 0,884; AC2-003 1,225 → 1,364; AC3-002 0,961 → 1,040; AC1-001 sin cambio. Script tras un recorrido de calentamiento: con GC activo el pico pasa de 566 a 722 KB (+155); con GC desactivado, como en `conftest.py`, de 753 a 1 058 KB (+305). La memoria final no cambia (unos 47 a 49 KB). Cerca de la mitad del salto es basura cíclica que el GC desactivado no libera (C-13). |
| E9 | D-1: tres áreas creadas desde el panel en `d9c19fc` y una planilla de dos filas (revisar y aplicar) | El panel crea "Educacion Continua", "Educación Continua" y "Educación  Continua" (doble espacio), con los avisos "Creaste el área «…»". En el aviso de la última el doble espacio no se ve, porque el HTML lo colapsa. La vista previa muestra "Educación Continua" en las dos filas. Al aplicar, `uno@uach.cl`, que pidió "Educacion Continua" (pk 1), queda con pk 2; `dos@uach.cl` también. |
| E10 | D-2: `accion=desactivar` con `area` = `999999`, `abc` y vacío | `404`, `500` y `500`. El error es `ValueError: Field 'id' expected a number but got ''`, en `get_object_or_404(Area, pk=…)`. |
| E11 | AC2-004: qué rechaza cada envío | Cuenta nueva sin áreas: aparece la regla "Un solicitante necesita al menos un área activa para pedir la sala.". Cuenta nueva solo con el área inactiva: "Escoja una opción válida. 1 no es una de las opciones disponibles.", el filtro de opciones del formulario. Cuenta existente cuya única área quedó inactiva, editada: `200`, aparece la regla y el nombre no se guarda. La regla funciona, pero el test no la ejerce en el caso del área inactiva. |
| E12 | AC6 en `d9c19fc`, con la primera fecha pedible (lunes 2027-01-04) | Avisos reales: "Ahora el bloque de los lunes de 08:10 a 09:40 es solo para Decanatura y Educación Continua.". Con "Rectoría" inactiva el aviso es "Escoja una opción válida. 3 no es una de las opciones disponibles." y la restricción no cambia. Sin áreas: "Ahora cualquier área puede pedir el bloque de los lunes de 08:10 a 09:40.". AC6-006: la restricción se aplica, la aceptada sigue ACEPTADA y la pendiente PENDIENTE. Bloques ofrecidos: 6 sin restricción y 5 con 08:10 exclusivo, también una semana después; a 52 semanas, ninguno (fuera del horizonte). Celda del calendario: seleccionable sin restricción y con solo 08:10 exclusivo; no seleccionable con todos exclusivos; en otro mes, `None`. AC6-007: el bloque movido hereda `["Decanatura"]` y no se ofrece. Sin la herencia, "08:00 - 09:30" aparecería. |
| E13 | Mutaciones en copias del árbol (fuera del repositorio); suite `-m us05` completa en cada una | Ver la tabla de abajo. |
| P1 | Suite US-05 ejecutada 3 veces en una copia de `d9c19fc` (SQLite en memoria, `-m us05`) | Las 3 veces, 26 pasan (9,3 s, 8,5 s y 8,1 s). Coincide con la última columna del informe. `consultas_db` de SQLite es igual al del CSV (PostgreSQL) en los 26 tests. Las lecturas difieren levemente en 8, por ejemplo AC2-004 11 frente a 13. El CSV de la copia quedó con 79 líneas y 19 columnas (C-10). |

Mutaciones (E13). Cada una cambia una sola línea del código en una copia:

| Mutación | Qué simula | Tests que fallan | Conclusión |
| --- | --- | --- | --- |
| `guardar_usuario` acepta cualquier área, activa o no | Regla de AC2-004 rota | Ninguno | AC2-004 no la detecta (Posible FP) |
| `editar_bloque` no guarda las áreas, pero avisa | Restricción que no se aplica | AC6-001 | AC6-006 no la detecta (Posible FP) |
| `cambiar_estado` no cambia el área, pero avisa y anota | Desactivación que no ocurre | AC1-004, AC3-005 | AC3-003 no la detecta (Posible FP) |
| El calendario no marca ningún día como seleccionable | Calendario roto | Ninguno | La parte del calendario de AC6-002 no la detecta (Posible FP) |
| Otro texto en el aviso de la restricción | Aviso equivocado | Ninguno | El aviso de AC6-001 está afirmado a medias (R-3) |
| `areas_vigentes` cuenta también las áreas inactivas | AC6-005 roto | AC6-005 | Control: el oráculo de AC6-005 discrimina |
| `SeleccionAreaForm` acepta las áreas inactivas | AC3 roto en el selector | AC3-001, AC3-002 | Control: AC3-002 con área manipulada discrimina |
| `Bloque.admite` siempre verdadero | Sin filtro por área | AC6-002, AC6-003, AC6-004, AC6-007 | Control: los listados de bloques discriminan |

Límites del método:

- Las reproducciones y P1 usan SQLite, y la herramienta usa PostgreSQL. Los conteos totales coinciden en los 26 tests, pero las lecturas difieren en algunos. Las conclusiones de resultado no dependen del motor.
- La memoria no se puede reproducir con la precisión que usa la herramienta, porque su ruido supera la tolerancia (C-1). E7 y E8 reproducen el sentido y el orden de magnitud de los saltos, no el valor exacto. La división del salto de `7770bef` en "GC" y "real" se midió en un proceso caliente; en frío las proporciones pueden variar.
- Las mutaciones prueban solo las fallas elegidas. Que un test detecte una mutación no garantiza que detecte cualquier otra.
- `fecha_base()` depende del día de ejecución y de `Parametros`. Las reproducciones de AC6 usaron el lunes 2027-01-04, que es también la fecha que vio el runner el 2026-12-18.

Supuestos (ambigüedades decididas sin consultar):

1. Se considera "Sano" un test con resultado real y salud de 97 o más, cuando los puntos que faltan son artefactos demostrados (C-1, C-14).
2. El código de `7770bef` (PR #65, "bloques por área") implementa US-05 AC6. Su costo en otros tests de US-05 se clasifica V (lo exige AC6), y la parte repetida por bloque R (R-1). No se clasifica X.
3. `nota` y `CambioArea`: el código los rotula "US-05 AC4" y "US-05 AC6", con una numeración antigua. La historia vigente no tiene AC4 (ADR-05-01), y su AC6 trata de bloques. Por eso las aserciones sobre la nota (AC1-001) y el registro de cambios (AC1-005) se tratan como verificaciones extra fuera de los criterios: no son defectos ni falsos positivos.
4. El identificador del área es la clave primaria mientras ADR-05-02 siga Propuesto.
5. D-1 se clasifica Media, no Alta. Requiere nombres que difieran solo en tildes o espacios, que el criterio AC1-003 no prohíbe. El protocolo pide consultar antes de marcar Alta o Crítica.
6. D-2 se clasifica Media por analogía con el ejemplo del protocolo 9.1 (US-02 AC7-004, `month=13` produce un 500).
7. Las filas "Muestra copiada de …" se tratan como las trata la herramienta; los escenarios de la sección 7 no las quitan.
8. Las reproducciones en commits antiguos usan los tests y ayudas actuales sobre el código antiguo, igual que el runner.

---

## 4. Causas transversales

### C-1. Tolerancia de memoria más estrecha que el ruido (FP)

- **Qué pasa:** `toleranciaRuido` usa para la memoria min(0,1 MB, 2σ), con σ estimada de las diferencias entre commits consecutivos.
  - En US-05 resulta de 0,5 a 5,4 KB.
  - En AC3-004 es 0, porque la mediana de esas diferencias es 0: muchos commits seguidos dan el mismo valor (C-5).
  - En los 7 de AC6, con menos de 3 puntos, se aplica el piso de 0,1 MB.
- **Ruido medido (M4):** sobre código idéntico, la memoria varía 0,5 KB de mediana, 3 a 4 KB en el p90 y hasta 7 KB.
- **Una sola muestra:** en los 572 pares (test, commit) ejecutados, la memoria sale de una sola repetición real, la primera.
- **`min_especial`:** el escalón a la baja de `9d2b77c` fija en ese mínimo el objetivo de memoria de 16 tests.
  - En 8 de ellos, las subidas posteriores de 2 a 9 KB (sobre todo `fe9d8f1`) dejan la memoria entre 83 y 95.
  - En otros 5, el salto de `7770bef` la deja entre 0 y 68.
- **Saltos globales que afectan a muchos tests a la vez** (≥ 2 KB, mediana por test):

| Commit | Qué es | Tests afectados | Salto típico | Clasificación |
| --- | --- | --- | --- | --- |
| `e61af05` | identidad visual (PR #49) | 4 | +28,7 KB | X |
| `be6edc7` | cierre de sesión y puerta (PR #52) | 17 | +5,1 KB | X |
| `561bba1` | US-12 historial de sanciones del administrador (PR #53) | 14 | +7,2 KB | X |
| `0190b2b` | auditoría de interfaz (PR #55) | 17 | +6,1 KB | X |
| `9d2b77c` | producción: whitenoise (PR #57) | 19 | −46,1 KB (pero +11 KB en AC1-006 y +5 KB en AC3-004) | X, global (E7, C-14) |
| `fe9d8f1` | US-08 primer administrador (PR #58) | 13 | +7,2 KB | X |
| `7770bef` | bloques por área, US-05 AC6 (PR #65) | 8 | +95,2 KB (AC2-002 +336 KB, AC2-003 +156 KB) | V, más la amplificación por GC (C-13) |

- **Qué hacer:**
  - En la herramienta, poner un piso de tolerancia de memoria no menor a 8 KB (o un 2 % relativo).
  - Medir la memoria en las 5 repeticiones y tomar la mediana.
  - Restar la línea base con un test de control vacío por commit.
- **Para descartar con certeza** que un salto es de US-05, filtrar la instantánea de `tracemalloc` por archivo (`Snapshot.filter_traces` sobre `src/personas/` y `src/agenda/`) y comparar solo esas asignaciones.
- **¿Se descarta con certeza hoy?** Que los saltos de 2 a 8 KB sean ruido o globales, sí: aparecen a la vez en 13 a 19 tests y en commits que no tocan US-05. El escalón de `9d2b77c` se reprodujo y se atribuyó a whitenoise (E7). El salto de `7770bef` es en parte real (V) y en parte artefacto (C-13). No se puede afirmar que no haya un aumento pequeño propio de US-05 escondido en el ruido.

### C-2. Conteos sin tolerancia (FP)

- **Qué pasa:** los conteos de consultas no tienen `PISO`, así que su tolerancia es 0. Una consulta más deja `consultas_db` y `consultas_lectura` en 0 (protocolo 7.2).
- **En US-05**, 7 tests tienen las dos métricas de conteo en 0 por subidas de +1 a +16 sobre la mediana: AC2-002, AC2-003, AC3-002, AC3-003, AC3-004, AC3-005 y AC5-001.
  - El objetivo es siempre la mediana. `min_especial` no actúa en los conteos de US-05 porque ninguno baja.
  - AC3-002, AC3-004, AC3-005 y AC5-001 están a 1 consulta de su objetivo.
- **Qué hacer:** dar a los conteos una tolerancia mínima de 1 consulta o del 5 %, y no usar `min_especial` en conteos. Con esa regla (sección 7), solo AC3-003 (+3 sobre 48) y AC2-002 (tiempo) siguen bajo 100.
- **¿Se descarta con certeza?** Sí. Cada salto se ubicó en su commit y se reprodujo por petición (E3 a E5).

### C-3. `SAVEPOINT` y `RELEASE` de US-08 contados como consultas (X): sin efecto en US-05

- **Qué pasa:** igual que en US-01, desde `2aa7fc9` (US-08, PR #51) cada `Usuario.save()` agrega un `SAVEPOINT` y un `RELEASE`, que `src/conftest.py` cuenta en `consultas_db`. Se ven en E5, por ejemplo 2 y 2 en `GET /solicitar/`.
- **Efecto en US-05: ninguno en la salud.**
  - 13 tests empiezan a pasar en `2aa7fc9` y los 7 de AC6 en `7770bef`, así que su ventana ya incluye esos marcadores.
  - Los 5 que pasan desde `29a9106` no tienen salto de marcadores en `2aa7fc9`. El +6 de AC1-006 son lecturas (E3).
  - AC3-003, que pasa desde `b706282`, sí suma 2 marcadores en `2aa7fc9`. Son de la transacción de `cambiar_estado`, código de US-05, al empezar a ejecutarse la desactivación (E2), no de `Usuario.save`.
  - Reemplazar `consultas_db` por lectura + escritura no cambia ningún puntaje (92,38 en los dos escenarios, sección 7).
- **Qué hacer:** lo mismo que en US-01: que `conftest.py` no cuente esos marcadores. En US-05 no es urgente.
- **¿Se descarta con certeza?** Sí.

### C-4. Páginas de otras historias medidas en Ejecución (X, a veces V)

- **Qué pasa:** varios tests recorren en Ejecución vistas de otras historias.
  - El asistente de US-02 (`/solicitar/`, pasos 1, 2 y 3): AC2-002, AC2-003, AC3-002, AC3-005 y AC5-001.
  - Los paneles de cuentas de US-08: AC2-001, AC2-003, AC2-004, AC3-005, AC5-001 y AC5-003.
  - `/solicitar/mis-solicitudes/` (US-09): AC1-002 y AC3-003.
  - La validación y su historial (US-07 y US-11): AC3-003.
- **A veces el criterio las exige (V):**
  - AC1-002 pide que las solicitudes muestren el nombre nuevo;
  - AC2-002, que se pueda pedir con cualquier área;
  - AC3-003, que el historial siga visible y las pendientes se resuelvan.
  - Aun así, lo que crece en esas páginas es código de otra historia.
- **Saltos medidos (E3 a E5):**
  - `2aa7fc9` y `fe9d8f1`: chequeos de rol `auth_group` de US-08.
  - `d7a12ff` (PR #54, "publicar solicitantes" de US-02): +26 en AC2-002, +5 en AC2-003 y +1 en `GET /solicitar/`.
  - `63c714a` (PR #60, auditoría de US-10): +1 por paso 3.
  - `7770bef`: es US-05 AC6, ver el supuesto 2.
- **Efecto:** el test de US-05 hereda el tiempo, las consultas y la memoria de esas historias. AC2-002 mide dos asistentes completos: 201 consultas, de las que el panel de áreas no aporta ninguna.
- **Qué hacer:**
  - Llevar a Setup lo que solo prepara el escenario.
  - Dejar en Ejecución la acción de US-05 y la mínima interacción que exige el criterio.
  - Cuando el criterio exige recorrer otra historia (AC2-002), anotarlo en las Notas del caso como costo V, para que la salud se lea como tal.
- **¿Se descarta con certeza?** Sí para cada salto, que se reprodujo por petición. Mientras esas vistas sigan en Ejecución, la salud de esos tests mide sobre todo US-02 y US-08.

### C-5. Muestras copiadas (FP)

- **Qué pasa:** hay 103 filas "Muestra copiada de …", de los commits en que el runner no vio cambios relevantes. En esos commits la mediana de memoria promedia el valor real con el copiado. Por ejemplo, AC1-006 en `48375c8` da 0,2575 MB.
- **Efecto:** no inventan saltos, pero suavizan la serie y bajan la σ. En AC3-004 dejan la tolerancia de memoria en 0 (C-1).
- **Qué hacer:** excluir las filas copiadas del cálculo de σ y de la mediana de memoria.
- **¿Se descarta con certeza?** Sí: las filas se identifican por el mensaje.

### C-6. Fechas de ejecución, no de commit (FP de trazabilidad)

- **Qué pasa:**
  - Las filas ejecutadas, de `29a9106` a `d9c19fc`, tienen la fecha del runner: 2026-12-18 entre las 22:11 y las 22:40.
  - Las filas ERROR, de `e940d8f` a `da01bef`, tienen la fecha del commit.
  - El encabezado del informe dice "Fecha del último commit 2026-12-18 22:34:45", pero `d9c19fc` es del 2026-12-15 17:05.
- **Efecto:** no afecta la salud, pero cualquier razonamiento temporal hecho sobre el informe es falso (protocolo 7.2).
- **Qué hacer:** que la herramienta muestre la fecha del commit (`git log -1 --format=%cs`).

### C-7. Tramos anacrónicos y ventanas distintas (FP)

Tramos de resultado (M3):

| Tramo | Resultado | Causa |
| --- | --- | --- |
| `e940d8f` … `da01bef` (40 commits) | ERROR en todos | No existía `oev.settings` (`e940d8f`, `f357707`) o falla la colección, porque el test importa `CambioArea`, que llegó con `c399724` dentro del PR #45 (`29a9106`) |
| `29a9106` … `e61af05` (5 commits) | FAILED en 13 tests | Anacronismo del helper `_admin()`, sin `is_staff` (C-15, E1): `'NoneType' object has no attribute 'primero'`, avisos vacíos (`in []`), `DoesNotExist`, `assert None is not None`. Rutas de US-08 que no existían: `NoReverseMatch` de `panel_usuario_nuevo`, `panel_usuario` y `panel_usuarios_cargar` |
| `29a9106`, `48375c8`, `b906a21` | FAILED en AC3-003 | `NoReverseMatch: historial_validacion`, la ruta que crea US-11 en `b706282` (PR #48) |
| `29a9106` … `eed76db` (20 commits) | FAILED en los 7 de AC6 | `'Bloque' object has no attribute 'areas'`: AC6 llegó en `7770bef` |
| Desde el primer PASSED | PASSED en todas las repeticiones | Sin intermitencias |

- **Ventanas de referencia:**
  - 22 commits: AC1-006, AC2-002, AC3-001, AC3-002 y AC3-004 (no usan `_admin()` o usan un superusuario);
  - 19 commits: AC3-003;
  - 17 commits: los otros 13 de AC1, AC2, AC3 y AC5;
  - 2 commits: los 7 de AC6.
- **Efecto:** la salud usa solo filas PASSED, así que el tramo no baja la salud. Pero un test con ventana corta tiene menos historia para penalizar (protocolo 7.2).
  - Los 7 de AC6 tienen 100 por construcción: entre `7770bef` y `d9c19fc` no hay cambios en `src/`.
  - Sin ellos, la global baja de 89,1 a 85,1 (sección 7).
- **Qué hacer:** nada en la prueba; leer el "primer PASSED" como inicio de la ventana. Corregir C-15 alargaría 13 ventanas en 5 commits.

### C-8. La herramienta ya no excluye los tests sin PASSED: sin efecto en US-05

- **Qué pasa:** el commit `c7d06e8` de `qa-metricas` quitó la exclusión de `sin_passed`.
- **Efecto en US-05:** ninguno. Los 26 tests tienen PASSED, así que la regla de la herramienta y la del protocolo (4.2, 6.4, 7.3) dan la misma global: 89,08.
- **Qué hacer:** nada para US-05. La decisión pendiente es la misma que en US-01.

### C-9. Etiquetas del campo 8: no hay ninguna, y es correcto

- **Qué pasa:** el `.md` de US-05 no tiene el campo 8 en ningún caso (0 líneas "Etiquetas:").
- **Revisión según el protocolo:**
  - `sin_passed` (5.5, 7.3): no corresponde a ninguno, porque todos pasan.
  - `sin_db`: tampoco, porque todas las Ejecuciones consultan la base. El mínimo es AC2-005, con 5 consultas.
- **Efecto:** ninguno.
- **Qué hacer:** nada.

### C-10. Riesgo de borrar el historial al correr pytest (operativo), confirmado

- **Qué pasa:** `pytest_sessionfinish` de `src/conftest.py` conserva las filas previas solo si el CSV tiene exactamente sus 19 columnas. `1-us-05.csv` tiene 20, por `qa_observacion`.
- **Confirmación:** en la copia usada para P1, el CSV pasó de 6 715 líneas a 79 líneas de 19 columnas (3 ejecuciones × 26 tests + encabezado). El CSV del repositorio no se tocó (verificado con `sha256sum`).
- **Qué hacer:**
  - respaldar siempre antes de ejecutar (protocolo 6.3);
  - que `conftest.py` conserve el historial si sus 19 columnas son un subconjunto de las del archivo.

### C-11. Lecturas y trabajo de Setup dentro de Ejecución (FP menor, constante)

- **`refresh_from_db()` en Ejecución:** AC1-002, AC1-004, AC1-005, AC1-006, AC2-003, AC3-003 y AC6-006.
- **Otras lecturas de verificación en Ejecución:**
  - `Area.objects…first()` o `get()`: AC1-001 y AC5-001;
  - `Usuario.objects…first()`: AC2-001;
  - la lista de solicitudes: AC2-002;
  - `conserva`: AC3-005;
  - `count()` y la lista de áreas: AC5-002;
  - `exclusivas`: AC6-001;
  - `Bloque.objects.get`: AC6-007.
- **Trabajo de Setup en Ejecución:**
  - `crear_area("Rectoría")`: AC1-003;
  - `crear_usuario` y `cliente()`: AC5-001;
  - el bucle de `areas.set`: AC6-002;
  - `bloque()`: AC2-002 y AC2-003.
- **Verificación dentro de Ejecución:** `enviar_solicitud` → `preparar_confirmacion` tiene `assert` sobre los pasos 1 y 2 (AC2-002). Va contra la regla 4.3 del protocolo: "Ejecución no verifica".
- **Efecto:** cada lectura suma consultas que no son del código bajo prueba. Son constantes en el historial, así que no crean saltos, pero inflan los valores absolutos.
- **Qué hacer:** guardar en Ejecución solo las respuestas y leer el estado en Verificación. Cuando el valor intermedio se necesite (AC1-004, AC3-005), anotarlo en las Notas del caso.

### C-12. Duplicadas contadas entre peticiones (FP conocido)

- **Qué pasa:** `consultas_duplicadas` cuenta como duplicada la misma sentencia hecha en peticiones distintas. Valores en `d9c19fc`:

| Test | Duplicadas |
| --- | --- |
| AC2-002 | 103 |
| AC6-003 | 47 |
| AC6-001 | 29 |
| AC2-003 | 27 |
| AC6-007 | 26 |
| AC1-003 | 21 |
| AC6-006 | 21 |

- **Dentro de una misma petición**, el panel de áreas de US-05 no tiene duplicadas: las que aparecen en AC1 vienen de los pares `POST` + `GET` de `follow=True`. Sí las tienen:
  - el código de US-02 (`personas_area` ×2 en `solicitar_area`, sanción ×2, parámetros ×2, bloqueo ×4);
  - el de US-08 (`auth_group` ×4 en `panel_usuario`);
  - el paso 3 con AC6 (R-1).
- **Efecto:** la métrica es absoluta y no baja la salud, pero el número no sirve para detectar duplicados reales (protocolo 7.2).

### C-13. `gc.disable()` infla el pico de memoria (FP, nueva)

- **Qué pasa:** `FasesTest` desactiva el recolector de basura durante la fase medida. La basura cíclica que se crea no se libera y cuenta en el pico.
- **Medición (E8):** con el GC activo, el salto de `7770bef` es de +155 KB; con el GC desactivado, de +305 KB. La memoria final no cambia.
- **Efecto:** el pico de memoria exagera los cambios de código que crean objetos con ciclos, como el ORM y las plantillas. En `7770bef`, cerca de la mitad del salto es este artefacto.
- **Qué hacer:** en `conftest.py`, llamar a `gc.collect()` antes de la fase y medir con el GC activo, o registrar los dos picos.
- **¿Se descarta con certeza?** La amplificación, sí: se midió en procesos separados con el mismo recorrido. La otra mitad del salto es asignación transitoria real del código de AC6 (V).

### C-14. Arranque en frío por test (FP, nueva)

- **Qué pasa:** el runner corre cada test en su propio proceso (`TEST_POR_PROCESO=1`). Así cada test es el primero de su proceso, y su pico incluye la inicialización única de lo que toca: importaciones, plantillas compiladas, resolvedor de URL y middleware.
- **Medición:**
  - En ejecuciones manuales en orden aleatorio, el primer test de un proceso mide 200 a 400 KB más (por ejemplo, AC2-005 da 0,53 a 0,58 MB si va primero y 0,17 MB si no).
  - En frío, dos repeticiones del mismo test difieren en menos de 1 KB.
- **Efecto:** la memoria de cada test es sobre todo el costo de arranque del proyecto. Cualquier commit que agregue importaciones o middleware la mueve en todos los tests a la vez. Por ejemplo, `9d2b77c` con whitenoise, E7.
- **Qué hacer:** hacer una petición de calentamiento en el Setup (o en un fixture de sesión) antes de medir. Así el pico mide la acción y no el arranque.
- **¿Se descarta con certeza?** Para `9d2b77c`, sí (E7). En general, sí para los saltos que aparecen en todos los tests a la vez.

### C-15. Anacronismo por el helper `_admin()` (FP, nueva)

- **Qué pasa:** `_admin()` crea una cuenta con el rol Administrador sin `is_staff`. Hasta `e61af05`, el panel de áreas usaba `staff_member_required`, así que esa cuenta no podía entrar.
- **Efecto (E1):**
  - El panel de US-05 funciona desde `29a9106`, pero 13 tests empiezan a pasar recién en `2aa7fc9`, 5 commits después.
  - AC3-003 pasó en `b706282` y `e61af05` sin que el área se desactivara: la petición terminaba en el ingreso (E2). Es un **falso positivo del resultado demostrado** en esos dos commits.
- **Qué hacer:** el helper refleja el control de acceso actual, que es el correcto. No hay que cambiarlo. Lo que hay que hacer es que los oráculos verifiquen el efecto de la acción (por ejemplo, que el área quedó inactiva), para que un rechazo silencioso no pase por éxito.

### C-16. Partes de los criterios sin caso (cobertura, nueva)

| Parte del criterio | Dónde | Estado hoy |
| --- | --- | --- |
| "Cada área tiene también una prioridad" (AC1, ADR-G-11) | Ningún caso | La prioridad existe (`Area.prioridad`, por defecto 3), pero solo se edita en `/admin/`: el panel del rol Administrador no la muestra. Hay que decidir quién la edita y cubrirla. |
| Identificador visible (AC1, ADR-05-02) | AC1-001 usa la clave primaria | Decisión pendiente |
| "Editen" en el acceso restringido | AC1-006 prueba `GET`, `crear` y `desactivar`, no `editar` ni `reactivar` | La vista aplica la misma puerta a todas las acciones (lectura de código); falta la prueba |
| "Reactivar un área ya activa no altera nada" | AC1-005 solo prueba desactivar dos veces | Sin caso |
| Identificador no numérico | AC1-005 prueba solo 999999 | Responde 500 (D-2) |
| Cuenta existente cuya única área quedó inactiva | AC2-004 prueba solo cuentas nuevas | La regla funciona (E11), pero sin caso |
| Nombres que difieren en tildes o espacios | AC1-003 y AC5-003 | El criterio pide distinguir solo mayúsculas; la carga confunde esos nombres (D-1) |
| "Todas las semanas" | AC6-007 prueba dos semanas y un cambio de una semana | Suficiente para la regla (la restricción vive en la plantilla del bloque); se anota |
| `nota` y `CambioArea` | AC1-001 y AC1-005 los afirman | Fuera de los criterios vigentes (supuesto 3, ADR-05-01) |

---

## 5. Defectos reales y observaciones reales menores

Ningún test de US-05 falla. Los dos defectos siguientes se encontraron leyendo el código en el cruce y se reprodujeron fuera de pytest (protocolo 7.4). Hoy ningún test los detecta.

### D-1. La carga por planilla asigna un área distinta si dos nombres difieren solo en tildes o espacios (Media). Casos AC1-003 y AC5-003

- **Causa en `main`:** las dos validaciones normalizan distinto.
  - `AreaForm.clean_nombre` (`src/personas/forms.py`) solo compara sin mayúsculas (`nombre__iexact`). Por eso el panel acepta "Educacion Continua", "Educación Continua" y "Educación  Continua" como tres áreas distintas.
  - `carga.revisar` (`src/personas/carga.py`) arma `{_normal(a.nombre): a for a in Area.objects.all()}`, y `_normal` quita tildes, pasa a minúsculas y colapsa espacios. Los tres nombres dan la misma clave, y gana el último según el orden del modelo (`ordering = ["nombre"]`).
- **Confirmación (E9):**
  - La vista previa muestra "Educación Continua" en las dos filas.
  - Al aplicar, `uno@uach.cl`, que en la planilla pidió "Educacion Continua" (pk 1), queda con el área pk 2.
  - Ni la vista previa ni el resultado lo advierten.
- **Por qué es Media:** la cuenta queda ligada a un área equivocada, y con ella su prioridad (ADR-G-11) y los bloques que puede pedir (AC6). Exige que existan nombres casi iguales, que el criterio no prohíbe. Si el equipo considera que es corrupción de datos, sube a Alta; se deja a su decisión (supuesto 5).
- **Qué hacer:**
  - Reportar al desarrollador.
  - Que el panel rechace los nombres iguales tras `_normal`, o que la carga avise cuando una clave corresponde a más de un área.
  - Desde QA, agregar a AC1-003 un nombre con otra tilde y otro espaciado si se elige la primera opción, o a AC5-003 una fila ambigua si se elige la segunda.

### D-2. Identificador de área no numérico responde 500 (Media). Caso AC1-005

- **Causa:** `areas()` (`src/personas/views.py`) llama a `get_object_or_404(Area, pk=request.POST.get("area"))`. Con un valor que no es un número, Django lanza `ValueError` antes de la búsqueda, y la vista no lo convierte en 400 o 404.
- **Confirmación (E10):** `area=999999` da 404, pero `area=abc` y `area=` dan 500.
- **Por qué es Media:** es un borde con entrada manipulada, sin efectos en los datos, análogo al ejemplo del protocolo 9.1 (`month=13` → 500). AC1-005 pide que "un identificador inexistente se rechace sin efectos"; un 500 no tiene efectos, pero no es un rechazo controlado y queda en los registros como error del servidor.
- **Qué hacer:** reportar al desarrollador (validar el entero y responder 400 o 404). Desde QA, agregar `area=abc` a AC1-005 con el código esperado que el equipo decida.

### R-1. El paso 3 lee las áreas de cada bloque sin prefetch (Baja)

- **Causa:** `SolicitudBloque.clean` (`src/solicitudes/models.py`, desde `7770bef`) llama a `bloque.admite(...)`, y `admite` recorre `self.areas.all()` sin prefetch. Se repite por cada bloque de la solicitud.
- **Evidencia (E6):** +2 `SELECT` de `personas_area` por bloque en el paso 3. Con 3 bloques, el paso 3 pasa de 61 a 69 consultas.
- **Efecto en la salud:** forma parte de los +14 de AC2-002 y de los +3 de AC2-003 en `7770bef`, junto con el costo V de AC6. Es código de US-05 y el costo es real, aunque pequeño.
- **Qué hacer:** reportar como Baja (`prefetch_related("areas")` en los bloques que valida el paso 3).

### R-2. Cuenta nueva solo con un área inactiva: mensaje genérico (Baja). Caso AC2-004

- **Causa:** `UsuarioForm` ofrece solo las áreas activas (y las que la cuenta ya tiene). Para una cuenta nueva, un área inactiva enviada a mano se rechaza como opción inválida, antes de llegar a la regla de `guardar_usuario`.
- **Evidencia (E11):** el mensaje es "Escoja una opción válida. 1 no es una de las opciones disponibles.", que no informa el motivo como pide AC2-004.
- **Por qué es Baja:** solo ocurre con un envío manipulado, porque la interfaz no muestra el área inactiva. La regla sí informa el motivo en los casos que la interfaz permite.
- **Qué hacer:** anotarlo. Si el equipo quiere el motivo también ante un envío manipulado, la regla debe revisar las áreas antes del filtro de opciones.

### R-3. El literal del aviso de AC6-001 no coincide con el código (Baja, documental)

- **Qué pasa:** el `.md` del caso AC6-001 documenta "Ahora el bloque del lunes de 08:10 a 09:40 es solo para Decanatura y Educación Continua.". El código produce "Ahora el bloque de los lunes de 08:10 a 09:40 …" (E12). "del lunes 4 de enero" aparece solo en los cambios de una sola semana.
- **Por qué no falla el test:** afirma solo `startswith("Ahora")` y `endswith("es solo para Decanatura y Educación Continua.")`. Con otro texto entre medio, sigue pasando (E13).
- **Qué hacer:** corregir el literal del `.md` y afirmar el aviso completo (protocolo 5.3).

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

### AC1: Edición y desactivación de áreas académicas

#### Caso AC1-001 · Creación de un área con nombre e identificador

- **Salud:** 98. Bajo 100: `memoria_peak_mb` 87, `memoria_final_mb` 89.
- **Resultado:** PASSED en 17 commits desde `2aa7fc9`. Antes, FAILED en 5 commits por C-15: el listado no se dibujaba (`'NoneType' object has no attribute 'primero'`).
- **Veredicto:** Sano.
- **Por qué:**
  - 15 consultas constantes en los 17 commits.
  - El pico de memoria bajó de 0,639 a 0,589 MB en `9d2b77c` (whitenoise, E7) y subió a 0,596 en `fe9d8f1` (+7 KB, US-08). El objetivo es ese mínimo (`min_especial`) y la tolerancia es de 3 KB.
  - E1 muestra que el flujo funcionaba desde `29a9106` con una cuenta `is_staff`.
- **Observaciones de la prueba:**
  - Oráculos literales: aviso, área activa, nota y fila "Activa".
  - "Identificador propio" se prueba como clave primaria entera, mientras ADR-05-02 siga sin decidir.
  - La aserción sobre la nota verifica algo que el código rotula "US-05 AC4", fuera de los criterios vigentes (supuesto 3, ADR-05-01).
  - La lectura `Area.objects…first()` está en Ejecución (C-11).
- **Qué hacer:** C-1. Mover la lectura del área a Verificación. Revisar el caso cuando se decida ADR-05-02.
- **¿Se descarta con certeza?** Sí. Los 2 puntos de memoria se explican por C-1 y C-14.

#### Caso AC1-002 · Edición del nombre de un área existente

- **Salud:** 100.
- **Resultado:** PASSED en 17 commits desde `2aa7fc9`. Antes, el aviso no aparecía (`'Guardaste «Educación Continua».' in []`, C-15).
- **Veredicto:** Sano.
- **Por qué:** 28 consultas constantes (24 lecturas y 2 escrituras). La memoria queda dentro de la tolerancia en toda la ventana.
- **Observaciones de la prueba:**
  - El `GET /solicitar/mis-solicitudes/` (US-09) en Ejecución es costo V: el criterio pide que las solicitudes que usan el área muestren el nombre nuevo.
  - La aserción `"Educacion Continua" not in historial` discrimina: fallaría si el historial guardara una copia del nombre.
  - Los dos `refresh_from_db()` están en Ejecución (C-11).
- **Qué hacer:** mover los `refresh_from_db()` a Verificación (C-11).
- **¿Se descarta con certeza?** Sí.

#### Caso AC1-003 · Nombre vacío o duplicado

- **Salud:** 97. Bajo 100: `memoria_peak_mb` 83, `memoria_final_mb` 89.
- **Resultado:** PASSED en 17 commits desde `2aa7fc9`. Antes, FAILED por C-15 (`'Escribe el nombre del área. No se guardó nada.' in []`).
- **Veredicto:** Sano. Cobertura parcial (D-1).
- **Por qué:**
  - 37 consultas constantes; sus 21 duplicadas son los pares `POST` + `GET` de los 4 envíos con `follow=True` (C-12).
  - El pico bajó a 0,976 MB en `9d2b77c` y volvió a 0,985 en `fe9d8f1` (+9 KB, `min_especial`, tolerancia de 2 KB).
- **Observaciones de la prueba:**
  - Prueba vacío, solo espacios y mayúsculas al crear y al editar, con mensaje literal y conteo de áreas. Es lo que pide el criterio.
  - `crear_area("Rectoría")` está en Ejecución, y es trabajo de Setup (C-11, protocolo 4.3).
  - No prueba nombres que difieren en tildes o espacios internos. El criterio no lo exige, pero D-1 muestra que esa diferencia confunde a la carga por planilla.
- **Qué hacer:**
  - Mover `crear_area("Rectoría")` y la lectura a Setup y Verificación.
  - Si el equipo resuelve D-1 en el panel, agregar "Educacion Continua" y "Educación  Continua" como duplicados.
- **¿Se descarta con certeza?** Sí para lo que prueba. D-1 queda fuera de su oráculo.

#### Caso AC1-004 · Desactivación y reactivación de un área

- **Salud:** 98. Bajo 100: `memoria_peak_mb` 88, `memoria_final_mb` 88.
- **Resultado:** PASSED en 17 commits desde `2aa7fc9`. Antes, FAILED por C-15 (`'NoneType' object has no attribute 'primero'`).
- **Veredicto:** Sano.
- **Por qué:**
  - 28 consultas constantes (20 lecturas y 4 escrituras).
  - Pico de 0,931 MB en `0190b2b` y 0,879 en `9d2b77c`; la subida de `fe9d8f1` a 0,885 (+6 KB) es la que penaliza.
  - La mutación "desactivación que no ocurre" hace fallar este test (E13): el oráculo discrimina.
- **Observaciones de la prueba:**
  - Afirma el aviso completo, el estado intermedio (`activa_tras_desactivar`), la fila "Inactiva" y el estado final.
  - Los dos `refresh_from_db()` en Ejecución son necesarios para capturar el estado intermedio. Es aceptable, anotado en las Notas (C-11).
- **Qué hacer:** C-1. Anotar en las Notas por qué la lectura intermedia está en Ejecución.
- **¿Se descarta con certeza?** Sí.

#### Caso AC1-005 · Acción repetida, desconocida o sobre un área inexistente

- **Salud:** 98. Bajo 100: `memoria_peak_mb` 88, `memoria_final_mb` 88.
- **Resultado:** PASSED en 17 commits desde `2aa7fc9`. Antes, FAILED por C-15 (`'«Decanatura» ya estaba inactiva.' in []`).
- **Veredicto:** Sano. Cobertura parcial (D-2).
- **Por qué:**
  - 20 consultas constantes (17 lecturas y 1 escritura).
  - Memoria: 0,630 MB en `0190b2b`, 0,578 en `9d2b77c` y 0,584 después (+6 KB sobre el mínimo, C-1).
- **Observaciones de la prueba:**
  - Prueba desactivar dos veces, `accion=borrar` (400) y el identificador 999999 (404).
  - No prueba "reactivar un área ya activa", que el criterio nombra.
  - No prueba un identificador no numérico, que responde 500 (D-2).
  - La aserción sobre `CambioArea` verifica el registro de cambios, que el código rotula "US-05 AC6" con la numeración antigua. Está fuera de los criterios vigentes (supuesto 3).
  - `refresh_from_db()` en Ejecución (C-11).
- **Qué hacer:**
  - Agregar `accion=reactivar` sobre un área activa.
  - Agregar `area=abc` con el código que decida el equipo tras D-2.
  - Mover la lectura a Verificación.
- **¿Se descarta con certeza?** Sí para lo que prueba. D-2 lo deja sin cubrir.

#### Caso AC1-006 · Gestión de áreas restringida al administrador

- **Salud:** 82. Bajo 100: `memoria_peak_mb` 8, `memoria_final_mb` 7.
- **Resultado:** PASSED en 22 commits desde `29a9106`.
- **Veredicto:** Resultado real, salud FP (C-1, C-14).
- **Por qué:**
  - La memoria sube por escalones pequeños: de 0,257 MB en `29a9106` a 0,265 en `2aa7fc9` (+5 KB), 0,270 en `72ac1e6` (+4 KB), 0,281 en `9d2b77c` (+11 KB, whitenoise, reproducido en E7) y 0,283 en `fe9d8f1`.
  - El objetivo es la mediana (0,270) y la tolerancia es de 1 KB.
  - Las consultas subieron de 13 a 19 en `2aa7fc9` por el chequeo de rol de US-08 (E3, X). No penalizan, porque 17 de los 22 commits ya tienen 19.
  - Pasa desde `29a9106` porque la puerta antigua (`staff_member_required`) también redirigía a `/configuracion/entrar/`.
- **Observaciones de la prueba:**
  - Tres perfiles (anónimo, solicitante y validador) con `GET`, `crear` y `desactivar`, y la verificación de que nada cambió.
  - No prueba `editar` ni `reactivar`, que el criterio nombra ("creen, editen o desactiven") (C-16).
  - No prueba una cuenta `is_staff` sin el rol Administrador, que es la frontera que cambió en `2aa7fc9`.
  - `refresh_from_db()` en Ejecución (C-11).
- **Qué hacer:**
  - Aplicar C-1 y C-14.
  - Agregar `accion=editar` y una cuenta de soporte (`is_staff`) sin el rol, con el resultado que corresponda según ADR-G-10.
- **¿Se descarta con certeza?** El escalón de `9d2b77c`, sí (E7). El resto de la deriva (+14 KB en 21 commits, ninguno de US-05), solo con el filtro por archivo de C-1.

### AC2: Pertenencia de un usuario a varias áreas

#### Caso AC2-001 · Asociación de un usuario a varias áreas

- **Salud:** 100.
- **Resultado:** PASSED en 17 commits desde `2aa7fc9`. Antes, `NoReverseMatch: panel_usuario_nuevo`: la ruta del formulario de cuentas la crea US-08 en ese commit.
- **Veredicto:** Sano.
- **Por qué:** 34 consultas constantes (24 lecturas y 4 escrituras) y memoria dentro de la tolerancia.
- **Observaciones de la prueba:**
  - Afirma el conjunto exacto de áreas de la cuenta creada.
  - El formulario es de US-08, y su uso aquí es costo V: el criterio pide que el administrador asigne varias áreas.
  - La lectura `Usuario.objects…first()` está en Ejecución (C-11).
- **Qué hacer:** mover la lectura a Verificación.
- **¿Se descarta con certeza?** Sí.

#### Caso AC2-002 · Áreas del usuario disponibles al solicitar

- **Salud:** 43. Bajo 100: `duracion_ejecucion` 0, `consultas_db` 0, `consultas_lectura` 0, `tiempo_db_total_s` 12, `memoria_peak_mb` 0, `memoria_final_mb` 20.
- **Resultado:** PASSED en 22 commits desde `29a9106`.
- **Veredicto:** Resultado real, salud FP (C-4, C-2, C-1, C-13). Una parte es costo V de AC6, con R-1.
- **Por qué:**
  - La Ejecución son dos asistentes completos de US-02 (selector, pasos 1, 2 y 3), más un `GET` de cambio de área.
  - Consultas: 159 → 185 en `d7a12ff` (+26, US-02, X), 187 en `63c714a` (+2, X) y 201 en `7770bef` (+14, AC6: V y R-1). Todo se reprodujo por petición (E4). El objetivo es la mediana (185).
  - Tiempo: 0,179 s → 0,212 en `d7a12ff` → 0,233 en `7770bef`, con objetivo 0,209 y piso 0,01.
  - Tiempo de base de datos: de 0,057 a 0,091 s.
  - Memoria: pico +25 KB en `e61af05`, +44 KB en `d7a12ff`, −52 KB en `9d2b77c` y +336 KB en `7770bef`; objetivo 1,55 MB por `min_especial`. Cerca de la mitad del salto de `7770bef` es C-13 (E8).
  - Sin la memoria, la salud es 52. Con tolerancia en conteos sigue en 52, porque el tiempo queda en 0.
- **Observaciones de la prueba:**
  - El oráculo es correcto: dos `302` y dos solicitudes ligadas a "Decanatura" y "Educación Continua".
  - `enviar_solicitud` verifica los pasos 1 y 2 con `assert` dentro de Ejecución (C-11, 4.3).
  - `bloque()` y la lectura de las solicitudes están en Ejecución.
  - Las 103 duplicadas son entre peticiones (C-12).
- **Qué hacer:**
  - Anotar en las Notas que el criterio exige recorrer el asistente (V).
  - Preparar en Setup lo que se pueda (bloques) y mover a Verificación la lectura.
  - Usar una variante de `enviar_solicitud` sin `assert` en Ejecución.
  - Reportar R-1.
- **¿Se descarta con certeza?** La parte de consultas, sí: cada salto se atribuyó a su commit y su paso. El tiempo y la memoria, no del todo: mientras el test mida dos asistentes de US-02 no se puede separar el costo del área del costo del asistente.

#### Caso AC2-003 · Retiro de una de sus áreas

- **Salud:** 67. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 1, `memoria_final_mb` 68.
- **Resultado:** PASSED en 17 commits desde `2aa7fc9`. Antes, `NoReverseMatch: panel_usuario` (US-08).
- **Veredicto:** Resultado real, salud FP (C-4, C-2, C-1, C-13).
- **Por qué:**
  - Consultas: 73 → 78 en `d7a12ff` (+5, X) y 81 en `7770bef` (+3, V de AC6). El script da 72 → 77 → 80 (E4); la diferencia es `bloque()` en Ejecución.
  - Pico de memoria: 1,250 → 1,406 MB en `7770bef` (+156 KB, objetivo 1,242 por `min_especial`). Memoria final: +9 KB.
  - Sin la memoria, 75; con tolerancia en conteos, 100.
- **Observaciones de la prueba:**
  - El oráculo es bueno: el área retirada ya no se puede elegir (el asistente fija "Decanatura") y la solicitud previa conserva la suya.
  - La Ejecución incluye el `POST` al panel de cuentas (US-08) y tres peticiones al asistente (US-02).
  - `bloque()` y `refresh_from_db()` están en Ejecución (C-11).
- **Qué hacer:** dejar en Ejecución el `POST` de la cuenta y un solo `GET` del asistente. Llevar `bloque()` a Setup.
- **¿Se descarta con certeza?** Sí para las consultas (E4). La memoria, como en C-1 y C-13.

#### Caso AC2-004 · Solicitante sin ninguna área activa

- **Salud:** 100.
- **Resultado:** PASSED en 17 commits desde `2aa7fc9`. Antes, `NoReverseMatch: panel_usuario_nuevo`.
- **Veredicto:** Posible FP del resultado (segundo escenario).
- **Por qué:**
  - El primer escenario (sin áreas) sí muestra la regla con su texto literal.
  - El segundo (solo el área inactiva) afirma solo `200` y que la cuenta no existe. Esa cuenta la rechaza el filtro de opciones del formulario, con "Escoja una opción válida…", no la regla (E11).
  - Con la regla debilitada a "cualquier área", los 26 tests pasan (E13).
  - La rama de la regla que importa para las áreas inactivas es la de una cuenta existente cuya única área se desactivó, y no tiene caso. Funciona hoy (E11).
- **Observaciones de la prueba:** 16 consultas constantes. El oráculo del segundo escenario no puede distinguir entre la regla y el filtro, y el mensaje que ve el administrador no informa el motivo (R-2).
- **Qué hacer:**
  - Cambiar el segundo escenario a una cuenta existente cuya única área se desactivó y afirmar el mensaje literal de la regla.
  - O, si se conserva la cuenta nueva, afirmar el mensaje que el equipo decida tras R-2.
- **¿Se descarta con certeza?** No, tal como está escrito: la mutación lo demuestra. Sí, con el cambio.

#### Caso AC2-005 · Conteo de personas por área

- **Salud:** 98. Bajo 100: `memoria_peak_mb` 89, `memoria_final_mb` 90.
- **Resultado:** PASSED en 17 commits desde `2aa7fc9`. Antes, el listado no se dibujaba (C-15).
- **Veredicto:** Sano.
- **Por qué:** 5 consultas constantes, todas lecturas, con 0 duplicadas: es la Ejecución más limpia de la historia. Memoria a 6 KB del mínimo de `9d2b77c` (C-1).
- **Observaciones de la prueba:**
  - Afirma 2 y 1 personas, con un usuario en las dos áreas. Es exactamente el criterio.
  - Lee la columna por posición (`fila[2]`). Si la tabla cambia de orden, el test fallaría, no pasaría en falso.
  - No prueba si una cuenta desactivada se cuenta. El criterio no lo pide.
- **Qué hacer:** C-1. Opcional: buscar la columna por su encabezado "Personas".
- **¿Se descarta con certeza?** Sí.

### AC3: Desactivación sin pérdida de historial

#### Caso AC3-001 · Área desactivada fuera del formulario de solicitud

- **Salud:** 99. Bajo 100: `memoria_peak_mb` 95, `memoria_final_mb` 95.
- **Resultado:** PASSED en 22 commits desde `29a9106`: no usa `_admin()`.
- **Veredicto:** Sano.
- **Por qué:**
  - 16 consultas constantes.
  - Memoria: 0,607 MB, +33 KB en `e61af05` (identidad visual, X) y 0,610 tras `9d2b77c`. Queda a 2 KB del mínimo.
  - La mutación del selector que acepta áreas inactivas hace fallar este test (E13).
- **Observaciones de la prueba:**
  - Afirma la lista exacta de opciones y el título literal para quien solo tiene el área inactiva.
  - Las vistas son del asistente de US-02, pero el criterio las exige (V).
- **Qué hacer:** C-1.
- **¿Se descarta con certeza?** Sí.

#### Caso AC3-002 · Envío con un área desactivada

- **Salud:** 66. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 1, `memoria_final_mb` 54.
- **Resultado:** PASSED en 22 commits desde `29a9106`.
- **Veredicto:** Resultado real, salud FP (C-2, C-1, C-13).
- **Por qué:**
  - Consultas: 40 → 41 en `7770bef`. Es el prefetch de las áreas del bloque en el paso 1 (E5), costo V de AC6 castigado sin tolerancia.
  - Pico de memoria: 0,986 MB, +23 KB en `e61af05`, 0,968 tras `9d2b77c` y 1,059 en `7770bef` (+91 KB).
  - Sin la memoria, 75; con tolerancia en conteos, 100.
- **Observaciones de la prueba:**
  - El escenario manipulado afirma solo `200`. Aun así discrimina: si el selector aceptara el área, respondería `302`, y la mutación del selector hace fallar el test (E13).
  - La desactivación a mitad del asistente está en Ejecución con un `update` directo. Es la acción que el caso exige, así que es aceptable.
- **Qué hacer:**
  - Aplicar C-2 y C-1.
  - Opcional: afirmar también el mensaje del selector en el escenario manipulado, para que el CSV explique un fallo (5.3).
- **¿Se descarta con certeza?** Sí (E5 y E13).

#### Caso AC3-003 · Conservación del historial de solicitudes del área

- **Salud:** 80. Bajo 100: `consultas_db` 0, `consultas_lectura` 0.
- **Resultado:** PASSED en 19 commits desde `b706282`. Antes, `NoReverseMatch: historial_validacion` (US-11).
- **Veredicto:** Posible FP del resultado (falso positivo demostrado en `b706282` y `e61af05`). La salud también es FP (C-4, C-2).
- **Por qué:**
  - En `b706282` y `e61af05` la desactivación no ocurría, porque el administrador era redirigido al ingreso (C-15), y el test pasó igual (E2). Su oráculo no comprueba que el área quedó inactiva.
  - Con la mutación "desactivación que no ocurre", hoy también pasa (E13).
  - Consultas: 37 → 48 en `2aa7fc9`. No es una regresión: es la desactivación que empieza a ejecutarse (13 consultas, E2).
  - Luego 51 en `fe9d8f1`: +3 chequeos de rol de US-08 en la validación y su historial (X).
  - Con tolerancia en conteos sigue en 75, porque +3 supera el 5 % de 48.
- **Observaciones de la prueba:**
  - La Ejecución incluye la resolución del validador (US-07), `mis_solicitudes` (US-09) y `historial_validacion` (US-11). Las tres son V, porque el criterio pide que el historial siga visible y que las pendientes se resuelvan.
  - Dos `refresh_from_db()` en Ejecución (C-11).
- **Qué hacer:**
  - Afirmar en Verificación `area.activa is False` (tras `refresh_from_db()`) y el aviso "Desactivaste «Educación Continua»…".
  - Anotar el costo V en las Notas.
- **¿Se descarta con certeza?** No, tal como está escrito. Sí, con la aserción del estado del área.

#### Caso AC3-004 · Imposibilidad de borrar un área

- **Salud:** 63. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 17, `memoria_final_mb` 11.
- **Resultado:** PASSED en 22 commits desde `29a9106`: usa un superusuario con `is_staff`.
- **Veredicto:** Resultado real, salud FP (C-2, C-1, C-5).
- **Por qué:**
  - Consultas: 11 → 12 en `fe9d8f1`, el chequeo de rol de US-08 en el panel (E3, X).
  - Memoria: 0,648 → 0,656 MB, con +5 KB en `9d2b77c` (E7).
  - La tolerancia de memoria es 0, porque la serie tiene muchos valores consecutivos iguales, en parte copiados (C-5).
  - Sin la memoria, 75; con tolerancia en conteos, 100.
- **Observaciones de la prueba:**
  - Afirma `403` en el `GET` y el `POST` de borrado de `/admin/`, `400` en `accion=eliminar` del panel, y que el área sigue existiendo.
  - No prueba la acción masiva "eliminar seleccionados" del listado de `/admin/`. Django la quita cuando `has_delete_permission` es falso, así que el riesgo es bajo.
- **Qué hacer:** C-2, C-1 y C-5. Opcional: afirmar que el listado de `/admin/personas/area/` no ofrece `delete_selected`.
- **¿Se descarta con certeza?** Sí.

#### Caso AC3-005 · Área desactivada en la cuenta de sus usuarios

- **Salud:** 65. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 1, `memoria_final_mb` 44.
- **Resultado:** PASSED en 17 commits desde `2aa7fc9`. Antes, `NoReverseMatch: panel_usuario_nuevo`.
- **Veredicto:** Resultado real, salud FP (C-4, C-2, C-1, C-13).
- **Por qué:**
  - Consultas: 52 → 53 en `d7a12ff` (+1 `SELECT` de `personas_area` en `GET /solicitar/`, US-02, X) → 54 en `7770bef` (+1 prefetch de áreas del bloque, V). Ambos reproducidos (E5).
  - Pico de memoria: 1,605 → 1,585 MB en `9d2b77c` y 1,685 en `7770bef` (+93 KB). Memoria final: +21 KB.
  - Sin la memoria, 75; con tolerancia en conteos, 100.
- **Observaciones de la prueba:**
  - Los tres efectos del criterio están afirmados. La mutación "desactivación que no ocurre" hace fallar este test (E13).
  - La Ejecución incluye el formulario de cuentas (US-08) y el asistente (US-02).
  - `conserva` se lee en Ejecución, entre la desactivación y la reactivación: es necesario y aceptable si se anota.
- **Qué hacer:** dejar la lectura intermedia anotada. Pasar el `GET /solicitar/` a Verificación si se acepta que el criterio se prueba con el título.
- **¿Se descarta con certeza?** Sí.

### AC5: Áreas iniciales como datos cargados

#### Caso AC5-001 · Áreas almacenadas como registros editables

- **Salud:** 65. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 5, `memoria_final_mb` 43.
- **Resultado:** PASSED en 17 commits desde `2aa7fc9`. Antes, `DoesNotExist`, porque el área no se creaba (C-15).
- **Veredicto:** Resultado real, salud FP (C-4, C-11, C-2, C-1, C-13).
- **Por qué:**
  - Consultas: 73 → 74 en `d7a12ff` → 75 en `7770bef`. Son los mismos +1 de `GET /solicitar/` que en AC3-005 (E5).
  - Pico de memoria: 1,788 → 1,772 MB en `9d2b77c` y 1,873 en `7770bef` (+94 KB).
  - Sin la memoria, 75; con tolerancia en conteos, 100.
- **Observaciones de la prueba:**
  - `crear_usuario(...)` y `cliente(...)` están en Ejecución: crean y autentican una cuenta, que es trabajo de Setup. Explica las 12 escrituras (C-11, 4.3).
  - La Ejecución abre también dos paneles de US-08 y el asistente de US-02.
  - El oráculo es correcto: el área nueva aparece en el formulario de cuentas, en el filtro y en el asistente.
- **Qué hacer:**
  - Crear la cuenta con una petición del panel (es el flujo de US-05 que importa), o dejarla en un segundo bloque de Setup.
  - Mover las lecturas a Verificación.
- **¿Se descarta con certeza?** Sí para las consultas. La memoria, como en C-1 y C-13.

#### Caso AC5-002 · Instalación nueva sin áreas fijas en el código

- **Salud:** 98. Bajo 100: `memoria_peak_mb` 90, `memoria_final_mb` 90.
- **Resultado:** PASSED en 17 commits desde `2aa7fc9`. Antes, `assert None is not None`: el panel no se dibujaba (C-15).
- **Veredicto:** Sano.
- **Por qué:** 35 consultas constantes. La memoria está a 5 KB del mínimo de `9d2b77c` (C-1).
- **Observaciones de la prueba:**
  - Afirma que la base recién migrada no tiene áreas (ninguna migración las siembra, revisado), el texto literal del panel vacío y que `nombre` no tiene `choices`.
  - La aserción sobre `_meta` es estática; no es un oráculo de comportamiento, pero no puede dar un falso positivo.
  - `count()` y la lista de áreas se leen en Ejecución (C-11).
- **Qué hacer:** mover las lecturas a Verificación.
- **¿Se descarta con certeza?** Sí.

#### Caso AC5-003 · Validación de áreas contra los datos cargados

- **Salud:** 99. Bajo 100: `memoria_final_mb` 90.
- **Resultado:** PASSED en 17 commits desde `2aa7fc9`. Antes, `NoReverseMatch: panel_usuarios_cargar` (US-08).
- **Veredicto:** Sano. Cobertura parcial (D-1).
- **Por qué:** 6 consultas constantes, todas lecturas, sin duplicadas. La memoria está a 5 KB del mínimo.
- **Observaciones de la prueba:**
  - Afirma el reconocimiento de un área recién creada, el error literal de un área inexistente y que no se creó ninguna cuenta.
  - Con un solo nombre por área no puede ver D-1: la vista previa muestra el nombre del área encontrada, no el de la planilla, y una confusión entre áreas casi iguales pasaría.
- **Qué hacer:** si el equipo resuelve D-1 en la carga, agregar una fila con un nombre ambiguo y afirmar el aviso que se decida.
- **¿Se descarta con certeza?** Sí para lo que prueba.

### AC6: Bloques de la jornada reservados para algunas áreas

Los 7 casos pasan en 2 commits (`7770bef` y `d9c19fc`), sin cambios en `src/` entre ambos. Su salud de 100 es por construcción (C-7). Antes, todos fallan con `'Bloque' object has no attribute 'areas'` (20 commits, anacronismo).

#### Caso AC6-001 · Restricción de un bloque a una o más áreas

- **Salud:** 100.
- **Resultado:** PASSED en 2 commits desde `7770bef`.
- **Veredicto:** Sano. Oráculo parcial del aviso (R-3).
- **Por qué:**
  - 49 consultas (48 lecturas), con 29 duplicadas entre las 3 peticiones (C-12).
  - La restricción se afirma exacta (conjunto de áreas e indicación "Solo Decanatura y Educación Continua" en la jornada).
  - La mutación "restricción que no se aplica" hace fallar este test (E13).
- **Observaciones de la prueba:**
  - El aviso se afirma con `startswith` y `endswith`, y pasa con otro texto en medio (E13). El literal del `.md` ("del lunes") no es el real ("de los lunes"), y el test lo oculta (R-3).
  - `assert avisos(dom(con_inactiva))` acepta cualquier aviso. El real es "Escoja una opción válida. 3 no es una de las opciones disponibles." (E12). La aserción siguiente, la restricción sin cambios, sí es exacta.
  - `exclusivas` se lee en Ejecución (C-11).
- **Qué hacer:**
  - Corregir el literal del `.md` y afirmar el aviso completo.
  - Afirmar el mensaje del área inactiva.
  - Mover la lectura a Verificación.
- **¿Se descarta con certeza?** Sí para la restricción. El aviso, no mientras se afirme a medias.

#### Caso AC6-002 · Bloque exclusivo oculto para otras áreas

- **Salud:** 100.
- **Resultado:** PASSED en 2 commits desde `7770bef`.
- **Veredicto:** Posible FP del resultado (parte del calendario).
- **Por qué:**
  - La primera parte discrimina: con `admite` siempre verdadero el test falla (E13), y hoy el bloque de 08:10 no se ofrece y el de 09:40 sí (E12).
  - La segunda parte afirma solo que la celda **no** es seleccionable. Con el calendario roto, sin ningún día seleccionable, el test pasa (E13).
  - Hoy el comportamiento es correcto: la celda es seleccionable con un bloque exclusivo y deja de serlo con todos (E12). Pero el test no lo demuestra.
- **Observaciones de la prueba:**
  - Falta el control positivo: la misma celda seleccionable antes de restringir todos los bloques.
  - El bucle de `areas.set` sobre los bloques del día está en Ejecución. Es trabajo de Setup y explica las 5 escrituras (C-11).
- **Qué hacer:**
  - Leer la celda antes del bucle y afirmar que es seleccionable.
  - Dejar en Ejecución solo las lecturas del asistente.
- **¿Se descarta con certeza?** No, tal como está escrito. Sí, con el control positivo.

#### Caso AC6-003 · Rechazo en servidor de un bloque exclusivo ajeno

- **Salud:** 100.
- **Resultado:** PASSED en 2 commits desde `7770bef`.
- **Veredicto:** Sano.
- **Por qué:**
  - 79 consultas (72 lecturas), con 47 duplicadas entre peticiones (C-12).
  - El cambio a mitad del asistente se afirma con el aviso literal "El bloque de las 09:40 es solo para Decanatura. Elige otro horario.".
  - Con `admite` siempre verdadero el test falla (E13).
- **Observaciones de la prueba:**
  - El envío manipulado afirma solo `200`. Discrimina, porque el paso 1 responde `302` cuando avanza (`_manejar_paso_horario`), pero afirmar el motivo haría el fallo legible (5.3).
  - `libre.areas.set` en Ejecución es la acción que el caso exige (el cambio a mitad del asistente): es aceptable.
- **Qué hacer:** afirmar el mensaje del envío manipulado.
- **¿Se descarta con certeza?** Sí.

#### Caso AC6-004 · Usuario con varias áreas

- **Salud:** 100.
- **Resultado:** PASSED en 2 commits desde `7770bef`.
- **Veredicto:** Sano.
- **Por qué:**
  - 46 consultas.
  - Tiene control negativo y positivo: el bloque no se ofrece con "Educación Continua" y sí con "Decanatura" (E12).
  - Con `admite` siempre verdadero, falla (E13).
- **Observaciones de la prueba:**
  - Es el oráculo más sólido de AC6.
  - El `GET` de cambio de área y los selectores son de US-02, pero el criterio los exige (V).
- **Qué hacer:** nada.
- **¿Se descarta con certeza?** Sí.

#### Caso AC6-005 · Bloque sin áreas o con áreas desactivadas

- **Salud:** 100.
- **Resultado:** PASSED en 2 commits desde `7770bef`.
- **Veredicto:** Sano.
- **Por qué:**
  - 21 consultas.
  - Si un área inactiva siguiera restringiendo, el test falla (mutación de control, E13).
- **Observaciones de la prueba:**
  - No tiene control positivo propio: si el filtro por área no existiera, las dos aserciones pasarían. Ese caso lo cubren AC6-002, AC6-003, AC6-004 y AC6-007, que sí fallan con esa mutación.
  - `areas.set` y el `update` en Ejecución son las acciones del escenario.
- **Qué hacer:** opcional: afirmar entre medio, con "Decanatura" activa, que el bloque no se ofrece.
- **¿Se descarta con certeza?** Sí, junto con el resto de AC6.

#### Caso AC6-006 · Restricción de un bloque con solicitudes existentes

- **Salud:** 100.
- **Resultado:** PASSED en 2 commits desde `7770bef`.
- **Veredicto:** Posible FP del resultado.
- **Por qué:**
  - El caso afirma que las solicitudes no cambian, pero no que la restricción se aplicó. Con la restricción convertida en una operación sin efecto, el test pasa (E13). Si el editor rechazara la restricción por las solicitudes existentes, también pasaría.
  - Hoy la restricción sí se aplica, con el aviso "…es solo para Decanatura.", y las solicitudes se conservan (E12). El resultado actual es correcto, pero el test no lo demuestra.
- **Observaciones de la prueba:**
  - 44 consultas; dos `refresh_from_db()` en Ejecución (C-11).
  - La pendiente queda "para que el validador la resuelva": el test afirma el estado PENDIENTE, no que el validador la vea con algún aviso. El criterio no pide más.
- **Qué hacer:** afirmar que los dos bloques quedaron con `["Decanatura"]` y el aviso de cada `POST`.
- **¿Se descarta con certeza?** No, tal como está escrito. Sí, con esa aserción.

#### Caso AC6-007 · Restricción vigente en todas las semanas

- **Salud:** 100.
- **Resultado:** PASSED en 2 commits desde `7770bef`.
- **Veredicto:** Sano.
- **Por qué:**
  - 89 consultas.
  - Afirma la restricción en dos semanas y la herencia en el bloque movido. Si la herencia se perdiera, "08:00 - 09:30" aparecería y el test fallaría (E12).
  - Con `admite` siempre verdadero, falla (E13).
- **Observaciones de la prueba:**
  - "Todas las semanas" se muestrea con dos. Basta para la regla, porque las áreas viven en el bloque de la plantilla (C-16).
  - El `POST` de `editar_bloque` con `alcance=semana` no revisa su respuesta. Si fallara, `Bloque.objects.get` lanzaría `DoesNotExist` en Ejecución y el test fallaría, no pasaría en falso.
  - `Bloque.objects.get` está en Ejecución (C-11).
- **Qué hacer:** afirmar la respuesta del cambio de horario. Mover la lectura a Verificación.
- **¿Se descarta con certeza?** Sí.

---

## 7. Salud global recalculada

Calculada con la reimplementación M1 sobre el mismo CSV:

| Escenario | Tests | Salud global |
| --- | --- | --- |
| Informe de la herramienta (todos, sin excluir nada) | 26 | 89,08 (informe: 89) |
| Regla del protocolo (excluir `sin_passed`; aquí no hay ninguno) | 26 | **89,08** |
| Los 26 tests, sin las métricas de memoria (C-1, C-13, C-14) | 26 | 92,38 |
| Los 26 tests, sin memoria y con `consultas_db` = lectura + escritura (C-3) | 26 | 92,38 (C-3 no afecta a US-05) |
| Los 26 tests, sin memoria, con tolerancia de conteos max(1, 5 % de la mediana) y sin `min_especial` (C-2) | 26 | **97,19** |
| Sin los 7 de AC6 (ventana de 2 commits, C-7) | 19 | 85,05 |
| Sin los 7 de AC6 y sin memoria | 19 | 89,58 |

Tests que quedan bajo 100 en el escenario sin memoria:

| Test | Salud | Causa restante |
| --- | --- | --- |
| AC2-002 | 52 | Tiempo de Ejecución 0 y de base de datos 12: el asistente de US-02 (X, `d7a12ff`) y AC6 (V, `7770bef`); consultas 0 (C-2) |
| AC2-003, AC3-002, AC3-003, AC3-004, AC3-005, AC5-001 | 75 | Conteos 0 por +1 a +3 consultas (C-2), de US-02, US-08 o AC6 |

Tests que siguen bajo 100 con tolerancia en los conteos:

| Test | Salud | Causa restante |
| --- | --- | --- |
| AC2-002 | 52 | El tiempo no depende de la tolerancia de conteos. Con el asistente fuera de Ejecución (C-4) se espera 100. |
| AC3-003 | 75 | +3 lecturas de US-08 (`fe9d8f1`) sobre 48, más que el 5 %. Es X y es correcto que se vea, pero no es costo de US-05. |

Ninguno de los escenarios cambia el resultado de los tests. Los 4 Posible FP del resultado (AC2-004, AC3-003, AC6-002 y AC6-006) tienen salud de 80 o 100: la salud no los delata, y por eso se señalan aparte.

---

## 8. Recomendaciones ordenadas

| N.º | Qué | Dónde | Resuelve | Prioridad |
| --- | --- | --- | --- | --- |
| 1 | Reportar D-1 (la carga confunde áreas que difieren en tildes o espacios) y decidir si el panel las rechaza o la carga avisa | Desarrollo, `personas/forms.py` o `personas/carga.py`; equipo | D-1 | Media (Alta si el equipo lo ve como corrupción de datos) |
| 2 | Reportar D-2 (500 con identificador no numérico) | Desarrollo, `personas/views.py` (`areas`) | D-2 | Media |
| 3 | Afirmar que el área quedó inactiva | AC3-003 | Posible FP del resultado (demostrado) | Alta para la fiabilidad de la suite |
| 4 | Probar la regla con una cuenta existente cuya única área se desactivó | AC2-004 | Posible FP del resultado | Alta para la fiabilidad de la suite |
| 5 | Afirmar que la restricción se aplicó | AC6-006 | Posible FP del resultado | Media |
| 6 | Agregar el control positivo de la celda del calendario | AC6-002 | Posible FP del resultado | Media |
| 7 | Que `conftest.py` conserve el historial si el CSV tiene columnas extra | `src/conftest.py` | C-10 | Alta (riesgo de pérdida de datos) |
| 8 | Piso de tolerancia de memoria ≥ 8 KB, memoria en 5 repeticiones, control vacío | `qa-metricas`, runner | C-1 (15 tests con memoria bajo 100) | Alta |
| 9 | Medir con el GC activo (o `gc.collect()` antes) y calentar el proceso antes de la fase | `src/conftest.py` | C-13, C-14 | Media |
| 10 | Tolerancia mínima en conteos | `qa-metricas` | C-2 (7 tests) | Media |
| 11 | Sacar de Ejecución el trabajo de Setup, las lecturas y los `assert` de las ayudas | AC1-003, AC2-002, AC2-003, AC5-001, AC6-002 y los de C-11 | C-4, C-11 | Media |
| 12 | Anotar en las Notas el costo V de recorrer otras historias | AC1-002, AC2-002, AC3-001, AC3-003, AC6-004 | Lectura de la salud | Baja |
| 13 | Corregir el literal del aviso en el `.md` y afirmarlo completo; afirmar el mensaje del área inactiva | AC6-001 y `.md` de la historia | R-3 | Baja |
| 14 | Completar cobertura: `editar`/`reactivar` y cuenta `is_staff` sin rol; reactivar repetido e identificador no numérico | AC1-006, AC1-005 | C-16, D-2 | Baja |
| 15 | Decidir quién edita la prioridad del área y cubrirla con un caso | Equipo; AC1 | C-16, ADR-G-11 | Media |
| 16 | Decidir ADR-05-02 (identificador visible) | Equipo | AC1-001, AC1-002, AC5-003 | Media |
| 17 | Reportar R-1 (prefetch de áreas en el paso 3) | Desarrollo, `solicitudes/models.py` | R-1 | Baja |
| 18 | Decidir el mensaje ante un área inactiva enviada a mano | Equipo, `personas/forms.py` | R-2 | Baja |
| 19 | Afirmar mensajes en los escenarios manipulados que hoy solo miran el código HTTP | AC3-002, AC6-003 | Lectura del CSV (5.3) | Baja |
| 20 | Fecha del commit en el informe y filas copiadas fuera de σ | `qa-metricas` | C-5, C-6 | Baja |

---

## 9. Referencias

- Protocolo QA (`docs/tests/protocolo-qa.md`):
  - 4.2 (etiquetas), 4.3 (guiones por fase), 5.3 (oráculos), 5.4 (historial), 5.5 (casos sin implementar);
  - 6.3 (cuidados), 6.4 (cálculo de salud);
  - 7.1 a 7.4 (auditoría, falsos positivos conocidos, `sin_passed`, reproducción);
  - 9.1 (prioridades).
- Decisiones de US-05 (`docs/adr/adr-us-05-definicion-de-areas-academicas.md`):
  - ADR-05-01: criterio AC4 ausente (Aplicado). Supuesto 3: `nota` y `CambioArea` en AC1-001 y AC1-005.
  - ADR-05-02: identificador del área (Propuesto, decisión pendiente). Casos AC1-001, AC1-002 y AC5-003.
- Decisiones generales (`docs/adr/adr-general.md`):
  - ADR-G-03: bloques exclusivos por área, probados en US-05 AC6. Casos AC6-001 a AC6-007.
  - ADR-G-07: oficina = área académica. Revisada: no cambia ningún caso de US-05.
  - ADR-G-10: puerta de ingreso y roles. Caso AC1-006.
  - ADR-G-11: la prioridad de la solicitud sale del área. C-16.
  - ADR-G-12: concurrencia en las pruebas. Revisada: no cubre casos de US-05; la desactivación usa un `UPDATE` condicionado.
  - ADR-G-13: pruebas en el navegador. Revisada: los casos de US-05 miran HTML del servidor; ninguno depende del navegador.
  - ADR-G-14: textos de funcionalidades no implementadas. Revisada: no aplica, porque todo está implementado.
- Commits de `main` citados:
  - `e940d8f` (inicial), `f357707` (#3), `da01bef` (#44), `c399724` (pestaña Áreas con nota y registro de cambios), `29a9106` (#45, US-05 áreas);
  - `48375c8` (#46), `b906a21` (#47), `b706282` (#48, US-11), `e61af05` (#49), `2aa7fc9` (#51, US-08);
  - `be6edc7` (#52), `561bba1` (#53, US-12), `d7a12ff` (#54, US-02), `72ac1e6` (#50), `0190b2b` (#55), `725d165` (#56), `9d2b77c` (#57);
  - `fe9d8f1` (#58, US-08), `50acfac` (#59), `63c714a` (#60, US-10), `e6f50ac` (#62), `287be7d` (#61), `69c938b` (#63), `eed76db` (#64), `7770bef` (#65, bloques por área), `d9c19fc` (#66).
- Herramienta: `qa-metricas`, `src/domain.js` (`scoreMetric`, `toleranciaRuido`); commit `c7d06e8` (quita la exclusión de `sin_passed`).
