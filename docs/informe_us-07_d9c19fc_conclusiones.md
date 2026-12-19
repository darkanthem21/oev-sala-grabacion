# Conclusiones del cruce: informe US-07 (d9c19fc) frente a casos y pruebas

| Dato | Valor |
| --- | --- |
| Fecha del análisis | 2026-12-19 |
| Rama | `fix/casos-prueba` (sobre `main` en `d9c19fc`) |
| Informe analizado | `docs/tests/informe_us-07_d9c19fc.md` (31 tests, 62 commits, salud global 63/100, 0 omitidos) |
| Datos crudos | `docs/tests/1-us-07.csv` (7 981 líneas, 20 columnas) |
| Casos documentados | `docs/tests/us-07-panel-de-validacion.md` (31 casos, AC1-001 a AC6-005) |
| Implementación de las pruebas | `src/solicitudes/tests/test_validacion_de_solicitudes.py` |
| Código revisado (solo lectura) | `src/solicitudes/views.py` (`puede_validar`, `panel_validador`, `panel_validacion_admin`, `resolver_solicitud`, `historial_validacion`), `src/solicitudes/validacion.py` (`cargar`), `src/solicitudes/services.py` (`resolver`, `_avisar_resolucion`, `recordar_confirmaciones`), `src/solicitudes/admin.py`, `src/solicitudes/templates/solicitudes/_validacion.html`, `src/agenda/models.py`, `src/agenda/services.py` (`quitar`), `src/agenda/admin.py`, `src/personas/models.py` (`tiene_rol`, `es_administrador`), `src/oev/urls.py`, `src/solicitudes/urls.py`, `src/utiles_pruebas.py`, `src/conftest.py` |
| Motor de salud revisado | repositorio `qa-metricas`, `src/domain.js` (`scoreMetric`, `toleranciaRuido`), `config.json` y `features/runner/pytest_history_oev.sh` |

Este documento es la única salida del análisis. No modifica el `.md` de la historia, el `.py`, el CSV, el informe de la herramienta ni los ADR. Por eso no usa el formato de los documentos de pruebas: lo que aquí se propone cambiar en esos archivos queda como recomendación.

## Contenido

1. Cómo leer este informe
2. Resumen
3. Método y pruebas realizadas
4. Causas transversales (C-1 a C-14)
5. Defectos reales (D-1, D-2) y observaciones reales menores (R-1 a R-3)
6. Análisis test por test
7. Salud global recalculada
8. Recomendaciones ordenadas
9. Referencias

---

## 1. Cómo leer este informe

Cada test se juzga en dos niveles, porque pueden ser falsos por separado:

- **Resultado** (PASSED, FAILED o SKIPPED): ¿el test pasa o falla por la razón que dice probar? Un **falso positivo del resultado** es un test que pasa aunque el criterio no se cumple, o que falla por algo que no es un defecto.
- **Salud** (las métricas del informe): ¿la baja de salud refleja un cambio real del código de US-07? Un **falso positivo de salud** es una métrica baja que no se debe a US-07: un artefacto de la herramienta, código de otra historia medido dentro del test, ruido de medición.

Veredictos usados:

| Veredicto | Significado |
| --- | --- |
| **Sano** | Resultado real y salud real (100 o casi). |
| **Resultado real, salud FP** | El test prueba lo que dice, pero la salud baja por causas ajenas a US-07. |
| **Defecto real** | El test falla y el defecto se confirmó por una segunda vía (protocolo 7.4). |
| **No implementado** | Test en `skip` en todos los commits: la funcionalidad no existe. Su 0 no es un defecto. En US-07 no hay ninguno. |
| **Posible FP del resultado** | El test pasa, pero su oráculo es débil: es verdadero por construcción o no observa lo que el criterio pide. |

Las causas que se repiten en muchos tests se explican una vez en la sección 4 (C-n) y cada test las cita. Los códigos R, X, V y FP son los del protocolo QA, sección 7.1.

Las hipótesis que dejó el análisis de US-01 (C-1 a C-12) no se copiaron: cada una se volvió a medir sobre el CSV de US-07 y se marca como confirmada, parcial o no confirmada en la sección 4.

---

## 2. Resumen

1. **De los 31 tests, 2 fallan por un defecto real y 29 pasan.** No hay tests en `skip`.
   - AC6-003 y AC6-005 fallan en los 23 commits ejecutados, siempre en la misma aserción del oráculo. La causa es una sola: **el vencimiento de las solicitudes pendientes no está implementado** (D-1, Alta). ADR-07-03 lo aceptó y el criterio AC6 lo exige desde `5027214` (2026-12-18), pero ningún archivo de `src/` lo implementa. Se confirmó fuera de pytest (E1).
   - Es funcionalidad que falta, no una regresión: el requisito se escribió después de `d9c19fc` (2026-12-15).
2. **Ninguna baja de salud de los 29 tests que pasan se debe a una regresión del código de US-07.** Se explican por:
   - la tolerancia de memoria, más estrecha que el ruido, y dos escalones globales de memoria (`9d2b77c` y `7770bef`) (C-1);
   - los conteos de consultas sin tolerancia (C-2);
   - dos escalones de consultas de otras historias que el test mide en Ejecución (C-4):
     - `fe9d8f1` (US-08, primer administrador), +1 lectura de `auth_group` en cada `POST` a `resolver_solicitud`, en 16 tests;
     - `7770bef` (US-05, bloques por área), +1 lectura en cada `GET` al panel, en 10 tests;
   - el asistente de US-02 medido dentro de AC6-001 y AC6-002 (C-4).
3. **La salud global es 63/100 con las dos reglas** (herramienta y protocolo), porque los 2 tests sin PASSED son defectos reales (`!sin_passed`, cuentan con 0) y no hay no implementados (C-8). Sin los artefactos demostrables, los 29 tests que pasan suben de 67,0 a **99,3**; con AC6-003 y AC6-005 en 0, la global queda en **92,9** (sección 7).
4. **Un solo test queda bajo 100 tras corregir los artefactos:** AC6-001 (81), por el tiempo del asistente de US-02 que mide en Ejecución (X).
5. **Hay un segundo defecto real, sin caso que lo cubra (D-2, Media):** si la última pendiente vigente tiene fecha de sábado o domingo (solo se puede guardar así desde `/admin/`), el panel del validador responde 500 (`IndexError`) durante ese fin de semana. Se reprodujo fuera de pytest (E2).
6. **Tres observaciones reales menores (Baja):** `cargar` lee los bloqueos dos veces (R-1), `puede_validar` consulta los grupos dos veces (R-2) y el nombre de ruta `panel_validador` está repetido (R-3).
7. **Dos tests que pasan tienen riesgo de falso positivo del resultado:** AC2-002 y AC2-005. Sus oráculos son verdaderos por construcción de los datos del Setup, y el agrupamiento que el criterio pide lo hace el navegador (ADR-G-13). Ninguna mejora dentro de pytest lo descarta con certeza.
8. **Dos tramos FAILED históricos eran defectos reales ya corregidos**, no anacronismos:
   - AC5-004: hasta `b706282` (US-11) una solicitud resuelta se podía borrar desde `/admin/`;
   - AC5-003: entre `2aa7fc9` y `9d2b77c`, el administrador por rol abría la pestaña Validación, pero el `POST` de resolución lo redirigía (302).
9. **El tramo anacrónico es largo, pero casi no oculta historia comparable:** la colección de los 31 tests falla en 37 commits (1 y 3 a 38). En el último, `8d11c4c`, la causa es la importación a nivel de módulo de `recordar_confirmaciones`, que llega en `da01bef`; moverla recupera ese commit (25 de 31 pasan). Antes, la ayuda `bloque()` y el formato de los datos impiden comparar (C-7).
10. **Riesgo operativo:** el CSV tiene 20 columnas y `conftest.py` lo reemplaza si no tiene exactamente las 19 suyas (C-10). En la copia de este análisis se comprobó: el CSV quedó con 19 columnas y 93 filas.

---

## 3. Método y pruebas realizadas

| N.º | Prueba | Resultado |
| --- | --- | --- |
| M1 | Reimplementación del motor de salud de `qa-metricas` sobre el CSV: `scoreMetric`, `toleranciaRuido` con sus pisos, promedio de 10 métricas, duplicadas absolutas y `Math.round` | 31 de 31 tests dan la misma salud que el informe; la global da 62,709 (informe: 63). Con el redondeo de Python (al par) salían 3 tests con 1 punto de diferencia (AC1-005, AC2-002, AC3-004); con el de JavaScript coinciden todos. |
| M2 | Serie por commit de cada métrica y commits donde cambia (equivalente a los scripts 13.2 y 13.3 del protocolo) | Saltos de consultas solo en 5 commits: `29a9106`, `d7a12ff`, `fe9d8f1`, `63c714a` y `7770bef` (secciones 4 y 6). Ningún salto en `2aa7fc9`. |
| M3 | Tramos de resultado por commit, con el mensaje de error de cada tramo | ERROR en los commits 0 a 38; ejecución desde `da01bef` (commit 39). Tramos FAILED de AC1-004, AC5-003, AC5-004 y AC5-006 identificados y explicados; AC6-003 y AC6-005 fallan en los 23 commits. |
| M4 | Ruido de memoria sobre código idéntico: 191 pares de fila real y fila copiada del mismo commit | `memoria_peak_mb`: mediana 1,02 KB, p90 2,05 KB, máximo 9,22 KB; 60 pares exactamente iguales. La tolerancia de la herramienta va de 0 a 4,83 KB (mediana 1,88 KB) en peak y de 0 a 3,22 KB (mediana 2,15 KB) en final. |
| M5 | Lectura de las 31 funciones de prueba, de los 31 casos del `.md`, de los ADR y del código de `main`; script 13.1 del protocolo | 31 casos y 31 funciones emparejados, 0 problemas en el script 13.1. Observaciones de oráculo, alcance y fase en cada test (sección 6). |
| M6 | Ejecución de commits antiguos (`git archive`) con la suite actual superpuesta: `8d11c4c` y `124ae67` | En `8d11c4c`: `ImportError: cannot import name 'recordar_confirmaciones'`; con la importación movida dentro de AC6-003 y AC6-005, pasan 25 de 31. En `124ae67`: los 31 fallan por `FieldError` en `bloque()` (el campo `Bloque.fecha` llega en `8d11c4c`); con una ayuda compatible pasan 14 de 31 y el resto falla por otro formato de datos o de mensajes. |
| E1 | Script Django independiente de pytest, con el reloj fijado en el martes 2026-12-22: una pendiente de ayer y otra de hoy, se corre `recordar_confirmaciones` y se abre el panel | Las dos siguen `PENDIENTE`; 0 correos; la tarea informa 0 avisos. La de ayer ya no está en el panel (filtro `fecha__gte=hoy`); la de hoy sí está. Aprobar cualquiera de las dos responde `400` "La reserva es para hoy o ya pasó… Recházala.": nada se aprueba solo, pero nada vence. |
| E2 | Mismo script con el reloj en el sábado 2026-12-19: un superusuario cambia desde `/admin/` la fecha de la única pendiente vigente a ese sábado y el validador abre `/validador/` | `POST` de cambio: `302`, fecha guardada 2026-12-19. `GET /validador/`: 500, `IndexError: list index out of range` en `cargar` (`semanas[-1]`). |
| E3 | Consultas de un `GET /validador/` como validador, en `eed76db` y en `main` | `eed76db`: 14 sentencias. `main`: 15 (prefetch de `agenda_bloque_areas`). En las dos, 1 duplicada: la lectura de `agenda_bloqueo` (R-1). |
| E4 | Consultas de un `POST` a `resolver_solicitud` (aprobación) en `9d2b77c` y en `main`, y de un `POST` denegado | Aprobación: 14 → 15 sentencias; denegado: 3 → 4. La sentencia nueva es la lectura de `auth_group` de `es_administrador` dentro de `puede_validar` (R-2). Cada resolución agrega además `SAVEPOINT`/`RELEASE` propios: 2 si tiene éxito, 3 (con `ROLLBACK TO`) si falla, constantes en toda la ventana. |
| E5 | AC3-003 fuera de pytest: dos validadores aprueban en secuencia A y B, que compiten | Tras la primera aprobación, B ya está `RECHAZADA` y asignada a A. La segunda responde `400` "ya fue resuelta": no llega al bloqueo de filas. SQLite informa `has_select_for_update=False`. |
| E6 | AC1-003: se quita el bloque pedido con `agenda.services.quitar` en lugar de desactivarlo con `UPDATE` | La pendiente queda rechazada ("El bloque de los lunes de 09:40 a 11:10 salió de la jornada.") y sale del panel. El estado del Setup (pendiente con bloque inactivo) solo se alcanza editando `activo` en `/admin/` (`BloqueAdmin`). |
| E7 | Rutas con nombre `panel_validador` | Hay 2 entradas con ese nombre (`/validador/` y `/solicitar/validacion/`); `reverse` da `/validador/`; las dos responden `200` al validador. |
| E8 | Administrador solo por rol (sin `is_staff`): pestaña `panel_validacion` y `POST` de aprobación, en `da01bef`, `2aa7fc9`, `9d2b77c` y `main` | `da01bef`: `GET` 302. `2aa7fc9` y `9d2b77c`: pestaña 200 y `POST` 302 (incoherencia). `main`: pestaña 200 y `POST` 200, la solicitud queda `ACEPTADA`. |
| E9 | Superusuario que cambia y borra una solicitud rechazada desde `/admin/`, en `b906a21` y en `main` | `b906a21`: el borrado responde `302` y la solicitud deja de existir. `main`: cambio 403 y borrado 403; la solicitud sigue intacta. |
| E10 | Consultas de `GET /validacion/historial/` como validador, en `9d2b77c` y en `main` | `9d2b77c`: 1 consulta a `auth_group`. `main`: 3 (`puede_validar` y `_envoltorio_validacion`), 1 de ellas duplicada. 10 sentencias en total en `main`. |
| E11 | Consultas del asistente de US-02 tal como lo recorren AC6-001 y AC6-002, en 8 commits: `da01bef`, `29a9106`, `561bba1`, `d7a12ff`, `50acfac`, `63c714a`, `eed76db` y `main` | AC6-001: 67, 68, 68, 81, 81, 82, 82, 89 (el CSV, en PostgreSQL, tiene 1 más en cada commit). AC6-002: 29, 29, 29, 37, 37, 38, 38, 42 (igual al CSV). Los saltos están en `29a9106`, `d7a12ff`, `63c714a` y `7770bef`. |
| P1 | Suite US-07 (`-m us07 -p no:randomly`) ejecutada 3 veces en una copia del repositorio (SQLite en memoria) | Las 3 veces: 2 fallan (AC6-003 en la línea 1031, AC6-005 en la 1093) y 29 pasan, en unos 7 s. Coincide con la última columna del informe. Los conteos coinciden con `d9c19fc` salvo el reparto de AC5-006 (20 lecturas en SQLite, 18 en PostgreSQL; total 23 en los dos). |

Supuestos tomados sin consultar (el pedido no admitía preguntas):

- **AC6-003 y AC6-005 son "Defecto real" y no "No implementado".** Ninguno está en `skip` y los dos fallan en el oráculo en todos los commits (protocolo 7.3, paso 3). Su prioridad es Alta, porque falta una funcionalidad que el criterio exige (9.1), aunque el requisito sea posterior a `d9c19fc`.
- **D-2 es Media:** un 500 en un borde, sin pérdida de datos (9.1, mismo nivel que US-02 AC7-004).
- **El escalón de `7770bef` en el panel es X:** es la prefetch de las áreas de cada bloque que agregó US-05. Es un costo legítimo, que evita un N+1, pero no lo causó US-07.
- **El código de `main` que no es de pruebas es el de `d9c19fc`:** `git diff d9c19fc HEAD -- src` solo muestra archivos de pruebas, `utiles_pruebas.py` y un README. Por eso las reproducciones hechas en `main` valen para `d9c19fc`.

Límites del método:

- Las reproducciones usan SQLite y la herramienta PostgreSQL. Los conteos difieren en 1 sentencia en AC6-001 y en el reparto de AC5-006; ninguna conclusión de resultado depende del motor.
- La memoria no se puede reproducir con la precisión de la herramienta, porque su ruido supera la tolerancia (C-1).
- La concurrencia real de AC3-003 no se puede probar en SQLite (E5).

---

## 4. Causas transversales

### C-1. Tolerancia de memoria más estrecha que el ruido (FP). Confirmada

- **Qué pasa:** `toleranciaRuido` usa para la memoria min(0,1 MB, 2σ), con σ estimada de las diferencias entre commits consecutivos. En US-07 resulta de 0 a 4,8 KB; en AC6-004 es 0 en las dos métricas.
- **Ruido medido (M4):** sobre código idéntico, la memoria varía 1 KB de mediana, 2 KB en el p90 y hasta 9 KB.
- **Una sola muestra:** la memoria se mide en una sola repetición por commit (`QA_MEMORIA=1`).
- **`min_especial`:** en 30 de las 49 métricas de memoria con puntaje bajo 100 (25 tests), el objetivo es el mínimo histórico y no la mediana.
- **Saltos globales que afectan a muchos tests a la vez** (`memoria_peak_mb`, salto ≥ 2 KB):

| Commit | Qué es | Tests afectados | Salto típico | Clasificación |
| --- | --- | --- | --- | --- |
| `e61af05` | identidad visual (PR #49): `base.html` | 13 de 27 | +25 a +27 KB en los 9 tests del panel que ya pasaban | X |
| `0190b2b` | auditoría de interfaz (PR #55): `base.html` | 13 de 28 | +21 a +30 KB en los 10 tests del panel | X |
| `9d2b77c` | producción: whitenoise, `settings.py`, `pytest.ini` (PR #57) | 27 de 28 | −31 a −45,5 KB en el panel y −52,5 KB en AC6-001; +3 a +9 KB en los de resolución | X, global |
| `7770bef` | bloques por área (PR #65, US-05) | 17 de 29 | unos +78 KB en el panel; +171,5 KB en AC1-004 y +180,5 KB en AC6-001 | X (ver C-4) |
| `29a9106`, `be6edc7` | áreas de US-05 (PR #45) y cierre de sesión (PR #52) | 13 y 14 | +3 KB de mediana | X |

- **Qué hacer:**
  - En la herramienta, un piso de tolerancia de memoria no menor a 8 KB (o un 2 % relativo).
  - Medir la memoria en las 5 repeticiones y tomar la mediana.
  - Restar la línea base con un test de control vacío por commit.
- **Para descartar con certeza** que un salto es de US-07: filtrar la instantánea de `tracemalloc` por archivo (`Snapshot.filter_traces` sobre `src/solicitudes/`).
- **¿Se descarta con certeza hoy?** Que cada escalón listado sea global, sí: aparece a la vez en todos los tests del mismo tipo, en commits de otras historias. Que no haya además un aumento pequeño de US-07 escondido en el ruido, no: con una muestra y sin filtro por archivo no se puede afirmar.

### C-2. Conteos sin tolerancia (FP). Confirmada

- **Qué pasa:** los conteos de consultas no tienen `PISO`, así que su tolerancia es 0 y +1 consulta deja la métrica en 0 (protocolo 7.2). En US-07, 28 de los 29 tests que pasan tienen `consultas_db` y `consultas_lectura` en 0; la excepción es AC5-003.
- **`min_especial` en conteos:** 0 casos en US-07. Ningún conteo bajó después de subir, así que el objetivo es siempre la mediana. La hipótesis de US-01 sobre `min_especial` en conteos no aplica aquí.
- **Efecto:** como el valor de cada commit es la mediana de las repeticiones y el objetivo es la mediana de la ventana, un escalón de +1 en la segunda mitad de la ventana (`7770bef`, últimos 2 commits) o en la primera (`fe9d8f1`, últimos 9 de 23) basta para dejar las dos métricas en 0.
- **Qué hacer:** dar a los conteos una tolerancia mínima de 1 consulta o del 5 %, como en el escenario E de la sección 7.
- **¿Se descarta con certeza?** Sí, con la serie (M2): cada escalón está en un commit y se reprodujo (E3, E4, E10, E11).

### C-3. `SAVEPOINT` y `RELEASE` de `Usuario.save` contados como consultas (X). No se confirma

- **Qué se comprobó:** ningún test de US-07 tiene un salto de consultas en `2aa7fc9`, el commit que envolvió `Usuario.save()` en `transaction.atomic()`. Los tests de US-07 no guardan usuarios en Ejecución.
- **Lo que sí hay:** `resolver` (`@transaction.atomic`) agrega sus propios `SAVEPOINT`/`RELEASE` dentro de la transacción del test (E4): 2 por resolución exitosa y 3 por error. Cuentan en `consultas_db` y no como lectura ni escritura. Ejemplos en `d9c19fc`: AC3-004 tiene 6, AC4-002 y AC5-004 tienen 9, AC6-001 tiene 10.
- **Efecto:** ninguno en la salud, porque son constantes en toda la ventana. El escenario D de la sección 7 (contar lectura + escritura) da exactamente lo mismo que el C.
- **Qué hacer:** igual que en US-01, que `conftest.py` cuente aparte esas sentencias, para que `consultas_db` no mezcle marcadores con consultas. No es urgente para US-07.
- **¿Se descarta con certeza?** Sí.

### C-4. Código de otras historias medido en Ejecución (X). Confirmada

- **Qué pasa:** varios tests miden en Ejecución código que no es de US-07, o que US-07 usa pero otra historia cambió:

| Origen | Commit | Qué agrega | Tests |
| --- | --- | --- | --- |
| US-08, primer administrador (PR #58) | `fe9d8f1` | +1 lectura de `auth_group` por cada `POST` a `resolver_solicitud` (`puede_validar` pasó de `is_staff` a `es_administrador`) | 16 tests de AC3 a AC6; en AC5-006 además +2 en el `GET` del historial |
| US-05, bloques por área (PR #65) | `7770bef` | +1 lectura por cada `GET` al panel (prefetch de las áreas de cada bloque) y +78 KB de memoria | Los 10 tests de AC1 y AC2 |
| US-02, asistente (PR #54 y otros) | `29a9106`, `d7a12ff`, `63c714a`, `7770bef` | +22 consultas, +29 ms y +205 KB en AC6-001; +13 consultas en AC6-002 | AC6-001, AC6-002 |
| US-09, `mis_solicitudes` | — | `GET` del historial del solicitante en Ejecución; estable en la ventana | AC4-003, AC4-004 |
| US-11, historial de validación (PR #48) | `b706282` | La ruta del registro de AC5-006 es de US-11 | AC5-006 |
| US-03, tarea de recordatorios | `da01bef` | Punto de entrada que AC6-003 y AC6-005 suponen para el vencimiento | AC6-003, AC6-005 |
| Administración de Django | — | Dos peticiones a `/admin/` en Ejecución | AC5-004 |

- **Efecto:** el test de US-07 hereda el costo de esas historias. Sin los escalones de `fe9d8f1` y `7770bef` y sin la memoria, 28 de los 29 tests que pasan quedan en 100 (escenario F).
- **Qué hacer:**
  - Para `fe9d8f1`, nada en la prueba: el `POST` es el código bajo prueba. La lectura extra se elimina con R-2.
  - Para el asistente (AC6-001), preparar los pasos 1 y 2 en Setup, como ya hace AC6-002.
  - Para AC5-006, ver su caso.
- **¿Se descarta con certeza?** Sí para los escalones de consultas, que se reprodujeron en los dos lados del commit (E3, E4, E10, E11).

### C-5. Muestras copiadas (FP). Confirmada

- **Qué pasa:** hay 191 filas "Muestra copiada de …". En esos commits la memoria se mide en 1 de 2 repeticiones y la mediana promedia el valor real con el copiado. Aparecen valores intermedios como 0,7485 o 0,2205.
- **Efecto:** no inventan saltos, pero bajan la σ y estrechan aún más la tolerancia de C-1.
- **Qué hacer:** excluir las filas copiadas del cálculo de σ y de la mediana de memoria.
- **¿Se descarta con certeza?** Sí: las filas se identifican por el mensaje.

### C-6. Fechas de ejecución, no de commit (FP de trazabilidad). Parcial

- **Qué pasa:** las filas ejecutadas llevan la fecha real de ejecución (3 144 filas del 2026-12-18) y las filas ERROR la fecha del commit (por ejemplo, 744 del 2026-10-05). El encabezado del informe dice "Fecha del último commit 2026-12-18 23:12:10", pero `d9c19fc` es del 2026-12-15.
- **Efecto:** no afecta la salud, pero cualquier razonamiento temporal hecho sobre la tabla de un test que pasa es falso. La tabla "Evolución de ejecuciones por commit" dice "31 ejecutados" también en los commits con ERROR.
- **Qué hacer:** que la herramienta muestre la fecha del commit (`git log -1 --format=%cs`) y distinga ERROR de ejecutado.

### C-7. Tramos anacrónicos y ventanas distintas (FP). Confirmada, con causa propia

Tramos de resultado (M3), sobre los 62 commits del informe:

| Tramo | Commits | Resultado | Causa |
| --- | --- | --- | --- |
| `e940d8f`, `f357707` | 0 y 2 | ERROR | `ImportError: No module named 'oev.settings'` |
| `53e9928`, `02652a7` … `8d11c4c` | 1 y 3 a 38 (37 commits) | ERROR de colección en los 31 tests | Comprobado en `8d11c4c`: el módulo importa `recordar_confirmaciones`, que llega en `da01bef` (M6). En los anteriores la colección falla también por eso, y aunque se corrija, la ayuda `bloque()` falla hasta `8d11c4c` |
| `da01bef` … `d9c19fc` | 39 a 61 | Ejecutados | Ver la tabla siguiente |

| Test | PASSED | Tramo FAILED | Mensaje y causa |
| --- | --- | --- | --- |
| 25 tests | 23, desde `da01bef` | ninguno | — |
| AC1-004 | 17, desde `2aa7fc9` | `da01bef` … `e61af05` (6) | `assert 302 == 200`: anacronismo, el administrador era `is_staff` |
| AC5-003 | 9, desde `fe9d8f1` | `da01bef` … `9d2b77c` (14) | 6 de anacronismo y 8 de defecto histórico ya corregido (C-13) |
| AC5-004 | 19, desde `b706282` | `da01bef`, `29a9106`, `48375c8`, `b906a21` | `DoesNotExist`: defecto histórico ya corregido (C-13) |
| AC5-006 | 19, desde `b706282` | los mismos 4 | `NoReverseMatch: historial_validacion`: la ruta es de US-11 |
| AC6-003 | 0 | los 23 | "La solicitud vencida sigue pendiente" (D-1) |
| AC6-005 | 0 | los 23 | "No se avisó la solicitud vencida" (D-1) |

- **Cuánta historia se pierde por la importación:** el código del panel existe desde `7bb0010` (PR #13, commit 11) y la resolución real desde `124ae67` (PR #28, commit 23). Pero la ventana no se alarga mucho aunque se mueva la importación:
  - en `8d11c4c` pasarían 25 de 31 (M6);
  - antes de `8d11c4c` la ayuda `bloque()` usa el campo `Bloque.fecha`, que no existía, y, aun con una ayuda compatible, en `124ae67` solo pasan 14 de 31 por otro formato de datos (`KeyError 'bloques'` o `'semanas'`, otros mensajes, sin `asignada_a_id`).
  - La ventana real comparable es, por tanto, de 23 o 24 commits.
- **Efecto:** la salud usa solo filas PASSED, así que el tramo no baja la salud. Sí deja ventanas distintas: 23 commits (25 tests), 19 (AC5-004, AC5-006), 17 (AC1-004) y 9 (AC5-003). Una ventana corta tiene menos historia para penalizar (AC5-003 tiene 100 en parte por eso).
- **Qué hacer:** importar `recordar_confirmaciones` dentro de AC6-003 y AC6-005, para que un `ImportError` falle solo esos dos tests y no la colección entera (protocolo 5.4).
- **¿Se descarta con certeza?** Sí, con M6.

### C-8. La herramienta ya no excluye los tests sin PASSED (FP de la salud global). Sin efecto en US-07

- **Qué pasa:** el commit `c7d06e8` de `qa-metricas` quitó la exclusión de `sin_passed`; un test sin ningún PASSED cuenta con 0.
- **En US-07:** los únicos tests sin PASSED (AC6-003 y AC6-005) son defectos reales; según el protocolo (7.3) llevan `!sin_passed` y también cuentan con 0. No hay tests no implementados. Las dos reglas dan lo mismo: 62,7 (63).
- **Qué hacer:** nada específico de US-07; la decisión pendiente es la de US-01.

### C-9. Etiquetas del `.md` (documental). Parcial

- **Qué pasa:** el `.md` de US-07 no tiene campos 5 a 8 en ningún caso (sin etiquetas).
- **Lo que pide el protocolo:** AC6-003 y AC6-005, defectos reales, deberían tener `!sin_passed` (7.3), con su Etiqueta (`Alta`) y su Observación QA.
- **Efecto:** con la herramienta actual (C-8) no cambia el cálculo, pero el `.md` no dice lo que el QA concluye.
- **Qué hacer:** escribir esos campos en la fase de auditoría del `.md`.

### C-10. Riesgo de borrar el historial al correr pytest (operativo). Confirmada

- **Qué pasa:** `pytest_sessionfinish` de `src/conftest.py` conserva las filas previas solo si el CSV tiene exactamente sus 19 columnas; `1-us-07.csv` tiene 20 (`qa_observacion`).
- **Comprobación:** en la copia del repositorio usada para P1, el CSV quedó con 19 columnas y 93 filas (3 corridas × 31 tests): las 7 980 filas previas se perdieron. El CSV del repositorio no se tocó (`sha256sum -c` dio OK al terminar).
- **Qué hacer:** respaldar siempre antes de ejecutar (protocolo 6.3) y que `conftest.py` conserve el historial si sus columnas son un subconjunto de las del archivo.

### C-11. Lecturas de verificación dentro de Ejecución (FP menor, constante). Confirmada

- **Qué pasa:**
  - `refresh_from_db()` en Ejecución en 16 tests: AC3-001 (4 veces), AC3-002, AC3-004 (2), AC3-005, AC4-001, AC4-002, AC4-004, AC5-001 (2), AC5-002 (2), AC5-003, AC5-004, AC5-005, AC5-006, AC6-003, AC6-004 y AC6-005 (2);
  - `Solicitud.objects.get` en AC6-001 y AC6-002;
  - la consulta de las aceptadas en AC3-003.
- **Efecto:** son constantes en la ventana, así que no crean saltos, pero inflan los valores absolutos. En AC5-004 tiene además un efecto en el resultado: en el tramo del defecto histórico, el test falló con `DoesNotExist` en Ejecución en lugar de fallar en su aserción.
- **Qué hacer:** guardar en Ejecución solo las respuestas y leer el estado en Verificación.

### C-12. Duplicadas contadas entre peticiones (FP conocido). Confirmada

- **Qué pasa:** `consultas_duplicadas` cuenta como duplicada la misma sentencia hecha en peticiones distintas del mismo test. Valores en `d9c19fc`: AC6-001, 36; AC1-004, AC4-002 y AC6-002, 12; AC4-005, 9.
- **Efecto:** la métrica es absoluta y no baja la salud, pero no sirve para detectar duplicados reales.
- **La duplicada real de R-1 se ve limpia en los tests del panel**, que hacen una sola petición: 1 duplicada en 15 consultas (E3).

### C-13. Tramos FAILED que fueron defectos reales, ya corregidos (no es FP). Nueva

- **Qué pasa:** dos tramos FAILED no son anacrónicos: el test de hoy detecta un defecto que existió y que otra historia corrigió.
  - **AC5-004:** hasta `b906a21` un superusuario podía borrar una solicitud resuelta desde `/admin/` (E9: borrado `302`, la solicitud deja de existir). `b706282` (US-11, PR #48) dejó `SolicitudAdmin` en solo lectura para las resueltas.
  - **AC5-003:** entre `2aa7fc9` y `9d2b77c` (8 commits), la pestaña Validación aceptaba al administrador por rol, pero `resolver_solicitud` seguía exigiendo `is_staff` (E8: pestaña `200`, `POST` `302`). `fe9d8f1` (US-08, PR #58) lo corrigió.
- **Efecto:** ninguno en la salud. Sirve para leer el CSV: esos FAILED no deben descartarse como anacronismo.
- **Qué hacer:** anotarlo en las Notas de los dos casos.

### C-14. Huecos documentales de los ADR y los casos. Nueva

- **ADR-G-04 (Aceptado, opción 3)** dice que el tope mensual "se marca" para el validador y que hay que agregar un caso en US-07 ("la marca se muestra"). El `.md` de US-07 no tiene ningún caso sobre esa marca: la búsqueda de "marca", "tope" y "límite" da una sola coincidencia, la nota de AC2-001 sobre los "topes" del calendario, que no es la marca.
- **ADR-07-03:**
  - el contexto dice que la pendiente vencida "sigue en la bandeja del validador". En `main` eso es inexacto: la de ayer sale del panel por el filtro `fecha__gte=hoy`; la que sigue en la bandeja es la de hoy (E1);
  - "Casos afectados" nombra solo AC6-003; falta AC6-005, el caso nuevo para el aviso.
- **ADR-G-06 (Propuesto)** incluye la "periodicidad de resolución" del panel de US-07; mientras siga abierto, no hay caso que la cubra, y está bien que no lo haya.
- **Qué hacer:** agregar el caso de la marca cuando se implemente ADR-G-04, y corregir el contexto y los casos afectados de ADR-07-03.

---

## 5. Defectos reales y observaciones reales menores

### D-1. Las solicitudes pendientes no vencen (Alta). Casos AC6-003 y AC6-005

- **Síntoma en el CSV:** los dos tests fallan en los 23 commits ejecutados, siempre en la primera aserción de su oráculo: "La solicitud vencida sigue pendiente" (AC6-003) y "No se avisó la solicitud vencida" (AC6-005).
- **Causa en `main`:** ningún archivo de `src/` implementa el vencimiento. `recordar_confirmaciones` (`src/solicitudes/services.py`) solo envía recordatorios de confirmación a las solicitudes aceptadas. `resolver` impide aprobar una solicitud con `fecha <= hoy`, pero no la rechaza.
- **Confirmación (7.4):** E1, con el reloj fijado:
  - las pendientes de ayer y de hoy siguen `PENDIENTE`, sin correo, y la tarea informa 0 avisos;
  - la de hoy sigue en la bandeja y solo se puede rechazar a mano.
- **Lo que sí se cumple:** ninguna solicitud se aprueba sola (aprobar una vencida responde `400`). La primera frase de AC6 está cubierta; lo que falta es el vencimiento que agregó ADR-07-03.
- **Por qué es Alta:** falta una funcionalidad que el criterio exige (9.1). El requisito entró al criterio en `5027214` (2026-12-18), después de `d9c19fc`: no es una regresión, es trabajo pendiente.
- **Qué hacer:** reportar al desarrollador, y acordar con él el punto de entrada del vencimiento (ver AC6-003).

### D-2. El panel del validador responde 500 en fin de semana con una pendiente fechada en fin de semana (Media). Sin caso

- **Síntoma:** ninguno en el CSV; no hay caso que lo cubra.
- **Causa:** en `cargar` (`src/solicitudes/validacion.py`):
  - si hoy es sábado o domingo, la primera semana del panel es la siguiente (`primera = _lunes(hoy) + 1 semana`);
  - la última semana sale de la pendiente vigente más lejana (`ultima = max(_lunes(s.fecha) …)`);
  - si esa pendiente es de este mismo fin de semana, `ultima < primera`, la lista `semanas` queda vacía y `semanas[-1]` lanza `IndexError`.
- **Cómo se llega a ese estado:** el asistente no deja pedir sábados ni domingos (`Dia` va de lunes a viernes) y `Solicitud.clean` valida la fecha solo al crear. Pero `SolicitudAdmin` permite cambiar la fecha de una pendiente, y el cambio no se valida.
- **Confirmación:** E2 (`POST` de cambio `302`, luego `GET /validador/` con `IndexError`).
- **Por qué es Media:** es un borde alcanzable solo desde la administración, pero deja sin panel al validador todo el fin de semana. No hay pérdida de datos (9.1: el ejemplo de US-02 AC7-004 es del mismo tipo).
- **Qué hacer:**
  - reportar al desarrollador (validar la fecha también al editar, y que `cargar` tolere `semanas` vacío);
  - agregar un caso en AC1, junto a AC1-003 ("ninguna pendiente fuera de alcance"), con el reloj fijado en un sábado.

### R-1. `cargar` lee los bloqueos dos veces (Baja)

- **Causa:** `cargar` llama a `_dias_bloqueados(primera, hasta)` y a `disponibilidad(primera, hasta)` con el mismo rango, y las dos llaman a `bloqueos_por_fecha`, que repite el mismo `SELECT` sobre `agenda_bloqueo`. La doble lectura existe desde `6531049` (2026-10-06) y está en los 23 commits ejecutados.
- **Evidencia:** E3 (1 duplicada en 15 sentencias); los 10 tests del panel tienen 1 duplicada.
- **Efecto en la salud:** ninguno (C-12). Es código de US-07 y el costo es real, aunque pequeño.

### R-2. `puede_validar` consulta los grupos dos veces (Baja)

- **Causa:** `puede_validar` evalúa `es_administrador` (una consulta a `auth_group`) y después `tiene_rol(Rol.VALIDADOR)` (otra). Desde `fe9d8f1`, cada `POST` a `resolver_solicitud` hace una lectura más que antes. En el historial (US-11), `_envoltorio_validacion` vuelve a llamar a `es_administrador` (E10: 3 consultas a `auth_group`, 1 duplicada).
- **Qué hacer:** `tiene_rol(Rol.ADMINISTRADOR, Rol.VALIDADOR)` resuelve los dos roles en una consulta (sin olvidar `is_active`). Bajaría 1 lectura en los 16 tests de C-4 y 2 en AC5-006.
- **Efecto en la salud:** es la causa directa del 0 en los dos conteos de 16 tests. La lectura la agregó US-08, pero la función es de US-07.

### R-3. El nombre de ruta `panel_validador` está repetido (Baja)

- **Causa:** `src/oev/urls.py` (`/validador/`) y `src/solicitudes/urls.py` (`/solicitar/validacion/`) registran el mismo nombre. `reverse` devuelve una sola (E7) y la otra queda viva sin que ningún caso la pruebe.
- **Qué hacer:** dejar una sola ruta con ese nombre, o darle otro nombre a la segunda y agregarla al recorrido de AC1-004.

### Defectos históricos ya corregidos (solo informativo)

| Defecto | Existió en | Corregido por | Caso que lo detecta |
| --- | --- | --- | --- |
| Una solicitud resuelta se podía borrar desde `/admin/` | `da01bef` … `b906a21` | `b706282` (US-11, PR #48) | AC5-004 |
| El administrador por rol abría la pestaña, pero no podía resolver | `2aa7fc9` … `9d2b77c` | `fe9d8f1` (US-08, PR #58) | AC5-003 |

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

Las cifras de consultas son las del CSV (mediana por commit); las de memoria, en MB con los saltos en KB.

### AC1: Listado de solicitudes pendientes

#### Caso AC1-001 · Datos de cada solicitud pendiente

- **Salud:** 69. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 0, `memoria_final_mb` 87.
- **Resultado:** PASSED en 23 commits desde `da01bef` (antes, C-7).
- **Veredicto:** Resultado real, salud FP (C-4 por `7770bef`, C-2, C-1).
- **Por qué:**
  - Consultas: 14 de `da01bef` a `eed76db` y 15 en `7770bef` y `d9c19fc` (la prefetch de US-05, E3). Objetivo 14, tolerancia 0.
  - `memoria_peak_mb`: de 0,740 a 0,853 MB con objetivo 0,775. Escalones `e61af05` +27 KB, `0190b2b` +29 KB, `9d2b77c` −45 KB y `7770bef` +78 KB, todos globales.
  - `memoria_final_mb`: 0,465 frente a 0,459 (+6 KB).
  - Sin memoria y sin el escalón X, 100 (escenario F).
- **Observaciones de la prueba:** las 6 aserciones son literales y cubren los 6 datos del criterio (solicitante, área, fecha, bloques, motivo y personas) sobre `datos-panel`. Es el contrato de datos que ADR-G-13 acepta como cobertura; lo que el navegador dibuja no se ve desde pytest.
- **Qué hacer:** C-1 y C-2 en la herramienta; nada en el test.
- **¿Se descarta con certeza?** Sí para las consultas (escalón reproducido en `eed76db` y `main`). Para la memoria, los escalones son globales; un residuo de 1 o 2 KB, solo con el filtro por archivo de C-1.

#### Caso AC1-002 · Solo solicitudes pendientes por resolver

- **Salud:** 69. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 0, `memoria_final_mb` 87.
- **Resultado:** PASSED en 23 commits desde `da01bef`.
- **Veredicto:** Resultado real, salud FP (C-4 por `7770bef`, C-2, C-1).
- **Por qué:**
  - Consultas: 15, una más que AC1-001, porque la aceptada del Setup hace que el panel cargue las reservadas con su detalle. Pasa a 16 en `7770bef`.
  - `memoria_peak_mb`: de 0,744 a 0,856 MB (objetivo 0,7785); +78,5 KB en `7770bef`.
  - `memoria_final_mb`: 0,444 frente a 0,438.
- **Observaciones de la prueba:**
  - `ids == [pendiente.pk]` es un oráculo exacto: detecta cualquier solicitud de más.
  - La segunda aserción (ninguna de las otras está en `ids`) no puede fallar si la primera pasa; es redundante.
  - Las aceptadas, rechazadas y retiradas se crean con `UPDATE`, sin `resuelta_por` ni `resuelta_en`: un estado que la aplicación no produce. No cambia el oráculo, porque el panel filtra por estado.
- **Qué hacer:** quitar la aserción redundante o reemplazarla por una sobre las reservadas que el panel sí debe mostrar en el calendario (la aceptada ocupa su bloque).
- **¿Se descarta con certeza?** Sí.

#### Caso AC1-003 · Ninguna solicitud pendiente fuera de alcance

- **Salud:** 69. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 0, `memoria_final_mb` 86.
- **Resultado:** PASSED en 23 commits desde `da01bef`.
- **Veredicto:** Resultado real, salud FP (C-4 por `7770bef`, C-2, C-1).
- **Por qué:**
  - Consultas: 14 → 15 en `7770bef`.
  - `memoria_peak_mb`: de 0,753 a 0,865 MB (objetivo 0,789); +77,5 KB en `7770bef`.
  - `memoria_final_mb`: 0,466 frente a 0,459 (+9 KB en `7770bef`, −47,5 KB antes en `9d2b77c`).
- **Observaciones de la prueba:**
  - La pendiente con el bloque desactivado se arma con un `UPDATE` de `activo`. Por la aplicación, quitar un bloque (`agenda.services.quitar`) rechaza las pendientes afectadas y las saca del panel (E6). El estado del Setup solo se alcanza desde `/admin/` (`BloqueAdmin` permite editar `activo`). El test prueba que el panel lo tolera, lo que es correcto, pero no el camino normal.
  - El caso no cubre la pendiente fechada en fin de semana que hace caer el panel (D-2), que es justamente una pendiente "fuera de alcance".
- **Qué hacer:**
  - Anotar en las Notas del caso que el estado viene de la administración.
  - Agregar el caso de D-2.
- **¿Se descarta con certeza?** Sí.

#### Caso AC1-004 · Acceso restringido al validador y al administrador

- **Salud:** 62. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 1, `memoria_final_mb` 15.
- **Resultado:** PASSED en 17 commits desde `2aa7fc9`. FAILED de `da01bef` a `e61af05` (6 commits) con `assert 302 == 200`.
- **Veredicto:** Resultado real, salud FP (C-4 por `7770bef`, C-2, C-1). Tramo FAILED anacrónico.
- **Por qué:**
  - Tramo FAILED: hasta `e61af05` la pestaña del administrador exigía `is_staff`, y la cuenta del test solo tiene el rol (E8: `GET` 302 en `da01bef`). `2aa7fc9` (US-08) pasó a roles.
  - Consultas: 33 → 35 en `7770bef` (+2: el panel del validador y la pestaña del administrador cargan el panel completo).
  - `memoria_peak_mb`: de 0,928 a 1,094 MB, con objetivo en el mínimo histórico 0,922 (`min_especial`); +171,5 KB en `7770bef`.
  - `memoria_final_mb`: 0,778 frente a 0,749 (+28,5 KB en `7770bef`).
  - 12 duplicadas por las 6 peticiones (C-12).
- **Observaciones de la prueba:**
  - Se pide `/validador/` también con el cliente del administrador, pero esa respuesta no se afirma.
  - No se prueba la segunda ruta con el mismo nombre, `/solicitar/validacion/` (R-3).
  - El acceso por `POST` de los roles no autorizados lo cubre AC6-004; el del cliente sin sesión, ningún caso.
- **Qué hacer:** afirmar el código de `panel["admin"]` o quitarlo del recorrido; agregar la segunda ruta mientras exista.
- **¿Se descarta con certeza?** Sí: el tramo FAILED se reprodujo (E8) y el escalón de consultas también (E3).

#### Caso AC1-005 · Robustez ante caracteres especiales o maliciosos

- **Salud:** 69. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 1, `memoria_final_mb` 84.
- **Resultado:** PASSED en 23 commits desde `da01bef`.
- **Veredicto:** Resultado real, salud FP (C-4 por `7770bef`, C-2, C-1).
- **Por qué:**
  - Consultas: 14 → 15 en `7770bef`.
  - `memoria_peak_mb`: de 0,794 a 0,912 MB (objetivo 0,832); +81 KB en `7770bef`, el mayor de los 10 tests del panel.
  - `memoria_final_mb`: 0,578 frente a 0,570 (+10 KB en `7770bef`).
- **Observaciones de la prueba:**
  - Que el HTML no contenga `<script>alert(1)</script>` se cumple porque `json_script` escapa `<` como `\u003C`. Eso prueba el servidor.
  - Lo que el usuario ve depende de la plantilla Alpine, que usa `x-text` y ninguna vez `x-html` (revisado en `_validacion.html`). Esa parte no la ve pytest (ADR-G-13).
- **Qué hacer:** nada mientras rija ADR-G-13; anotar en el caso que la segunda mitad descansa en la plantilla.
- **¿Se descarta con certeza?** El servidor, sí. El dibujo en el navegador, no con pytest.

### AC2: Solicitudes en competencia mostradas juntas

#### Caso AC2-001 · Dos o más solicitudes por el mismo bloque y fecha

- **Salud:** 69. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 0, `memoria_final_mb` 87.
- **Resultado:** PASSED en 23 commits desde `da01bef`.
- **Veredicto:** Resultado real, salud FP (C-4 por `7770bef`, C-2, C-1). Cobertura parcial aceptada (ADR-G-13).
- **Por qué:**
  - Consultas: 14 → 15 en `7770bef`.
  - `memoria_peak_mb`: de 0,758 a 0,873 MB (objetivo 0,7945); +77,5 KB en `7770bef` y −41,5 KB en `9d2b77c`.
  - `memoria_final_mb`: 0,465 frente a 0,459.
- **Observaciones de la prueba:** el agrupamiento lo hace el propio test en Ejecución, con la misma regla que el JavaScript del panel (fecha y bloque). Lo que el test prueba es que los datos permiten agrupar y comparar: las 3 solicitudes llegan con su fecha, su bloque, su solicitante y su motivo. Que el panel las muestre juntas es del navegador.
- **Qué hacer:** llevar el agrupamiento del test a Verificación (es parte del oráculo, no del código bajo prueba). El límite del navegador ya está anotado en las Notas del caso.
- **¿Se descarta con certeza?** Sí como contrato de datos. Lo visible, solo con una prueba de navegador (ADR-G-13, opción 2).

#### Caso AC2-002 · Mismo bloque en fechas distintas

- **Salud:** 69. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 1, `memoria_final_mb` 84.
- **Resultado:** PASSED en 23 commits desde `da01bef`.
- **Veredicto:** Posible FP del resultado. Salud FP (C-4 por `7770bef`, C-2, C-1).
- **Por qué:**
  - El oráculo compara dos pares (fecha, bloque) que el Setup creó distintos: `fecha` y `fecha + 1 semana`. El panel solo los devuelve; la aserción `claves[a] != claves[b]` es verdadera por construcción. Solo fallaría si el servidor alterara la fecha o el bloque, y eso no es lo que el caso dice probar ("no se agrupan").
  - El agrupamiento por fecha y bloque está en el JavaScript del panel; pytest no lo observa.
  - Salud: 14 → 15 en `7770bef`; `memoria_peak_mb` de 0,750 a 0,864 MB (objetivo 0,786); `memoria_final_mb` 0,465 frente a 0,457, objetivo en el mínimo histórico.
- **Observaciones de la prueba:** las fechas devueltas no se comparan con las pedidas, así que ni siquiera el contrato de datos queda afirmado del todo.
- **Qué hacer:**
  - Afirmar las fechas literales: `claves[a.pk][0] == fecha.isoformat()` y `claves[b.pk][0] == (fecha + timedelta(weeks=1)).isoformat()`. Así el test detecta el único fallo posible del servidor.
  - Anotar en el caso que el "no se agrupan" depende del navegador.
- **¿Se descarta con certeza?** No. Ninguna mejora dentro de pytest observa el agrupamiento; solo una prueba de navegador (ADR-G-13, opción 2) o mover el agrupamiento al servidor lo descartaría.

#### Caso AC2-003 · Solicitudes de varios bloques que coinciden en uno

- **Salud:** 69. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 0, `memoria_final_mb` 87.
- **Resultado:** PASSED en 23 commits desde `da01bef`.
- **Veredicto:** Resultado real, salud FP (C-4 por `7770bef`, C-2, C-1).
- **Por qué:**
  - Las dos últimas aserciones afirman las listas exactas de bloques de cada solicitud, que es el dato que el panel necesita para "indicar qué otros bloques pide cada una". Pueden fallar si el servidor pierde o mezcla un bloque.
  - Salud: 14 → 15 en `7770bef`; `memoria_peak_mb` de 0,751 a 0,865 MB (objetivo 0,787); `memoria_final_mb` 0,464 frente a 0,458.
- **Observaciones de la prueba:** la intersección `{b2.pk}` se deduce de esas dos listas y es redundante. Que aparezcan "en competencia" es del navegador (ADR-G-13).
- **Qué hacer:** nada imprescindible.
- **¿Se descarta con certeza?** Sí para los datos; lo visible, como AC2-001.

#### Caso AC2-004 · Orden por prioridad del área

- **Salud:** 68. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 0, `memoria_final_mb` 80.
- **Resultado:** PASSED en 23 commits desde `da01bef`.
- **Veredicto:** Resultado real, salud FP (C-4 por `7770bef`, C-2, C-1). Cobertura parcial.
- **Por qué:**
  - La primera aserción prueba lo que decide el servidor: cada área llega con su prioridad (1 y 5), que es la fuente de la prioridad según ADR-G-11.
  - Salud: 14 → 15 en `7770bef`; `memoria_peak_mb` de 0,748 a 0,864 MB (objetivo 0,784); `memoria_final_mb` 0,465 frente a 0,455, objetivo en el mínimo histórico (+10 KB, el mayor desvío de final entre los tests del panel).
- **Observaciones de la prueba:**
  - El orden lo calcula el propio test, así que la segunda aserción es verdadera en cuanto la primera pasa.
  - El panel ordena por prioridad ascendente y, en empate, por `enviada`; y sugiere con el texto "… tiene la prioridad más alta" o "… empatan en prioridad: decides tú". Ninguna de las dos cosas está en el oráculo, y el dato `enviada` del desempate tampoco se afirma.
- **Qué hacer:** afirmar que cada solicitud trae `enviada` (dato del desempate) y anotar en el caso que el orden y la sugerencia son del navegador.
- **¿Se descarta con certeza?** Los datos, sí. El orden y la sugerencia visibles, solo con una prueba de navegador.

#### Caso AC2-005 · Solicitud sin competencia

- **Salud:** 68. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 0, `memoria_final_mb` 82.
- **Resultado:** PASSED en 23 commits desde `da01bef`.
- **Veredicto:** Posible FP del resultado. Salud FP (C-4 por `7770bef`, C-2, C-1).
- **Por qué:**
  - El Setup crea una sola pendiente; filtrar los datos por su fecha y su bloque solo puede devolver esa. El oráculo fallaría únicamente si el servidor duplicara la solicitud. Que "se presente sola, sin agruparse" es del navegador.
  - Consultas: 15, una más que AC1-001, porque la Ejecución llama a `bloque(fecha, "08:10")` dentro del filtro (1 sentencia, comprobado fuera de pytest). Pasa a 16 en `7770bef`.
  - `memoria_peak_mb`: de 0,737 a 0,853 MB, con objetivo en el mínimo histórico 0,771 (+80 KB en `7770bef`); `memoria_final_mb` 0,462 frente a 0,453.
- **Observaciones de la prueba:** la llamada a `bloque()` dentro de Ejecución mide código de la ayuda de pruebas.
- **Qué hacer:**
  - Calcular el bloque en Setup.
  - Agregar en Setup una segunda pendiente de otro bloque el mismo día, para que el filtro tenga algo que excluir.
- **¿Se descarta con certeza?** No. Con la segunda pendiente el oráculo prueba que los datos separan los bloques, pero que el panel no los agrupe sigue siendo del navegador; solo una prueba de navegador lo descarta.

### AC3: Una sola aprobación por bloque y fecha

#### Caso AC3-001 · Aprobación de una solicitud en competencia

- **Salud:** 63. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 14, `memoria_final_mb` 15.
- **Resultado:** PASSED en 23 commits desde `da01bef`.
- **Veredicto:** Resultado real, salud FP (C-4 por `fe9d8f1`, C-2, C-1).
- **Por qué:**
  - Consultas: 21 → 22 en `fe9d8f1` (lectura 17 → 18): la lectura de `auth_group` del único `POST` (E4).
  - `memoria_peak_mb`: de 0,217 a 0,225 MB, objetivo en el mínimo 0,219 (`9d2b77c` +4 KB, `fe9d8f1` +2 KB).
  - `memoria_final_mb`: de 0,170 a 0,177 MB (objetivo 0,1715).
- **Observaciones de la prueba:**
  - Cubre bien las dos solicitudes que no compiten (otro bloque el mismo día y el mismo bloque otra semana), con mensajes en las aserciones.
  - No cubre la parte de ADR-07-02 que dice "se rechazan enteras, aunque pidan también otros bloques": B pide solo el bloque de las 08:10. Ningún otro caso de US-07 lo cubre.
  - Los 4 `refresh_from_db` están en Ejecución (C-11).
- **Qué hacer:** hacer que B pida también el bloque de las 11:10 y afirmar que queda rechazada entera.
- **¿Se descarta con certeza?** Sí para la salud. El hueco de ADR-07-02 es de cobertura, no de falso positivo.

#### Caso AC3-002 · Segunda aprobación del mismo bloque y fecha

- **Salud:** 60. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 0, `memoria_final_mb` 0.
- **Resultado:** PASSED en 23 commits desde `da01bef`.
- **Veredicto:** Resultado real, salud FP (C-4 por `fe9d8f1`, C-2, C-1).
- **Por qué:**
  - Consultas: 14 → 15 en `fe9d8f1` (lectura 11 → 12). Las 3 sentencias restantes son el `SAVEPOINT`, el `ROLLBACK TO` y el `RELEASE` del error, constantes (C-3).
  - `memoria_peak_mb`: de 0,225 a 0,232 MB, con objetivo en el mínimo 0,223 y tolerancia de 1 KB (`9d2b77c` +4,5 KB, `7770bef` +3,5 KB).
  - `memoria_final_mb`: de 0,165 a 0,171 MB (objetivo 0,163).
- **Observaciones de la prueba:**
  - Buen diseño: el choque está en el segundo bloque de B, así que detecta una comprobación que mire solo el primero. El mensaje se afirma literal.
  - A queda aceptada con un `UPDATE`, sin validador ni hora: no afecta al oráculo.
- **Qué hacer:** nada en el test.
- **¿Se descarta con certeza?** Sí.

#### Caso AC3-003 · Aprobaciones simultáneas de dos validadores

- **Salud:** 62. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 14, `memoria_final_mb` 10.
- **Resultado:** PASSED en 23 commits desde `da01bef`.
- **Veredicto:** Resultado real con cobertura parcial aceptada (ADR-G-12), salud FP (C-4 por `fe9d8f1`, C-2, C-1).
- **Por qué:**
  - Consultas: 27 → 29 en `fe9d8f1` (+2, un `POST` de cada validador); lectura 20 → 22.
  - `memoria_peak_mb`: de 0,271 a 0,281 MB (objetivo 0,2715), con +8,5 KB en `9d2b77c`.
  - `memoria_final_mb`: de 0,215 a 0,225 MB (+8 KB en `9d2b77c`).
- **Observaciones de la prueba:**
  - Las aprobaciones van en secuencia (ADR-G-12, opción 1). Tras la primera, B ya está rechazada y asignada a A, y la segunda se rechaza por "ya fue resuelta" sin llegar al bloqueo de filas (E5). El test prueba la protección secuencial, no la concurrente; el `select_for_update` de `resolver` no se ejercita, y en SQLite ni siquiera existe.
  - La consulta de las aceptadas está en Ejecución (C-11).
- **Qué hacer:**
  - Llevar la consulta de las aceptadas a Verificación.
  - Si se quiere más: un espía sobre `select_for_update` prueba que el bloqueo se pide, pero no que serialice.
- **¿Se descarta con certeza?** El resultado secuencial, sí. La concurrencia real no se descarta con la simulación ni con un espía; solo con dos hilos sobre PostgreSQL (`TransactionTestCase`), que ADR-G-12 dejó fuera.

#### Caso AC3-004 · Solicitud ya resuelta o retirada

- **Salud:** 65. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 20, `memoria_final_mb` 25.
- **Resultado:** PASSED en 23 commits desde `da01bef`.
- **Veredicto:** Resultado real, salud FP (C-4 por `fe9d8f1`, C-2, C-1).
- **Por qué:**
  - Consultas: 20 → 22 en `fe9d8f1` (+2, dos `POST` denegados); 6 de las 22 son marcadores de error (C-3) y 3 son duplicadas.
  - `memoria_peak_mb`: de 0,240 a 0,245 MB, objetivo en el mínimo 0,237 (`9d2b77c` +4,5 KB, `fe9d8f1` +2 KB).
  - `memoria_final_mb`: de 0,174 a 0,178 MB (objetivo 0,172).
- **Observaciones de la prueba:** la "ya resuelta" se crea con `UPDATE` a `RECHAZADA`, sin `resuelta_por`; el criterio habla de una resuelta "por otro validador". La comprobación del servidor es por estado, así que el oráculo vale, pero el escenario es menos real que el de AC5-004, que resuelve en Setup con `_resolver`.
- **Qué hacer:** resolverla en Setup con otro validador, como AC5-004.
- **¿Se descarta con certeza?** Sí.

#### Caso AC3-005 · Bloque liberado por una cancelación

- **Salud:** 60. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 0, `memoria_final_mb` 0.
- **Resultado:** PASSED en 23 commits desde `da01bef`.
- **Veredicto:** Resultado real, salud FP (C-4 por `fe9d8f1`, C-2, C-1).
- **Por qué:**
  - Consultas: 15 → 16 en `fe9d8f1` (lectura 12 → 13).
  - `memoria_peak_mb`: de 0,205 a 0,213 MB, objetivo en el mínimo 0,205 (`9d2b77c` +4 KB, `fe9d8f1` y `7770bef` +1 KB cada uno).
  - `memoria_final_mb`: de 0,159 a 0,166 MB (objetivo 0,158).
- **Observaciones de la prueba:** la cancelación de A se simula con un `UPDATE` del estado de confirmación (US-03), no con la acción del solicitante. Prueba lo que el criterio pide de US-07: que `resolver` no cuente las canceladas.
- **Qué hacer:** nada en el test.
- **¿Se descarta con certeza?** Sí.

### AC4: Rechazo con motivo comunicado al solicitante

#### Caso AC4-001 · Rechazo con motivo

- **Salud:** 60. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 0, `memoria_final_mb` 0.
- **Resultado:** PASSED en 23 commits desde `da01bef`.
- **Veredicto:** Resultado real, salud FP (C-4 por `fe9d8f1`, C-2, C-1).
- **Por qué:**
  - Consultas: 12 → 13 en `fe9d8f1` (lectura 9 → 10); es el test con menos consultas de AC3 a AC5.
  - `memoria_peak_mb`: de 0,196 a 0,201 MB, con objetivo en el mínimo 0,195 y tolerancia de 1 KB (`9d2b77c` +3,5 KB).
  - `memoria_final_mb`: de 0,150 a 0,155 MB (`9d2b77c` +4 KB).
- **Observaciones de la prueba:** oráculo literal del estado y del motivo. No afirma el cuerpo de la respuesta `200` (`{"ok": true}`), que AC3-001 sí afirma.
- **Qué hacer:** nada imprescindible.
- **¿Se descarta con certeza?** Sí.

#### Caso AC4-002 · Rechazo sin motivo o con un motivo insuficiente

- **Salud:** 63. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 14, `memoria_final_mb` 13.
- **Resultado:** PASSED en 23 commits desde `da01bef`.
- **Veredicto:** Resultado real, salud FP (C-4 por `fe9d8f1`, C-2, C-1).
- **Por qué:**
  - Consultas: 28 → 31 en `fe9d8f1` (+3, una por cada uno de los 3 `POST` rechazados); 9 son marcadores de error y 12 duplicadas entre intentos (C-12).
  - `memoria_peak_mb`: de 0,276 a 0,282 MB, objetivo en el mínimo 0,273 (`9d2b77c` +5 KB, `fe9d8f1` +3 KB).
  - `memoria_final_mb`: de 0,200 a 0,204 MB (objetivo 0,197).
- **Observaciones de la prueba:** ADR-07-01 fija el mínimo en 10 caracteres. El test prueba vacío, solo espacios y 7 caracteres ("Ocupada"), pero no el borde: un motivo de 9 caracteres debe rechazarse y uno de 10, aceptarse. Un error de uno en la comparación no se detectaría.
- **Qué hacer:** agregar un motivo de 9 caracteres (400) y otro de 10 sobre otra solicitud (200).
- **¿Se descarta con certeza?** Sí para la salud y para el resultado actual. El borde queda sin cubrir hasta que se agregue.

#### Caso AC4-003 · Motivo comunicado al solicitante

- **Salud:** 80. Bajo 100: `consultas_db` 0, `consultas_lectura` 0.
- **Resultado:** PASSED en 23 commits desde `da01bef`.
- **Veredicto:** Resultado real, salud FP (C-4 por `fe9d8f1`, C-2).
- **Por qué:**
  - Consultas: 22 → 23 en `fe9d8f1` (lectura 19 → 20), por el `POST` del rechazo.
  - El `GET` a `/solicitar/mis-solicitudes/` (US-09) está en Ejecución, pero no tuvo saltos en la ventana; la memoria quedó dentro de la tolerancia en los 23 commits.
- **Observaciones de la prueba:**
  - Afirma el destinatario exacto y el literal "Motivo: …" en el correo, y el texto de `p.motivo-rechazo` en el historial del solicitante.
  - El historial es de US-09: un cambio de esa página cambiaría la salud de este test (C-4).
- **Qué hacer:** leer el historial en Verificación (es parte del oráculo).
- **¿Se descarta con certeza?** Sí.

#### Caso AC4-004 · Motivo dirigido solo al solicitante correspondiente

- **Salud:** 80. Bajo 100: `consultas_db` 0, `consultas_lectura` 0.
- **Resultado:** PASSED en 23 commits desde `da01bef`.
- **Veredicto:** Resultado real, salud FP (C-4 por `fe9d8f1`, C-2).
- **Por qué:** consultas 23 → 24 en `fe9d8f1` (lectura 20 → 21), por el único `POST`; el `GET` al historial de `dos@uach.cl` y el `refresh_from_db` de su solicitud no cambian en la ventana. La memoria nunca superó la tolerancia.
- **Observaciones de la prueba:** `[m.to for m in mail.outbox] == [["uno@uach.cl"]]` es un oráculo fuerte: detecta copias a otros. `MOTIVO not in historial_dos` es una comprobación negativa válida, aunque débil: el historial de `dos` solo lista sus solicitudes.
- **Qué hacer:** leer el historial y refrescar la solicitud en Verificación (C-11).
- **¿Se descarta con certeza?** Sí.

#### Caso AC4-005 · Motivo de las solicitudes rechazadas al aprobar otra

- **Salud:** 60. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 0, `memoria_final_mb` 0.
- **Resultado:** PASSED en 23 commits desde `da01bef`.
- **Veredicto:** Resultado real, salud FP (C-4 por `fe9d8f1`, C-2, C-1).
- **Por qué:**
  - Consultas: 32 → 34 en `fe9d8f1` (+2, los dos `POST`); 9 duplicadas.
  - `memoria_peak_mb`: de 0,674 a 0,690 MB, objetivo en el mínimo 0,681 (`9d2b77c` +7 KB).
  - `memoria_final_mb`: de 0,509 a 0,523 MB (`9d2b77c` +7 KB).
- **Observaciones de la prueba:**
  - El mensaje del primer intento se afirma con `startswith`, no con el literal completo (protocolo 5.3).
  - `correos` es un diccionario por destinatario: si alguien recibiera dos correos, el test vería solo el último. No se afirma que salgan exactamente 3.
  - Que el primer intento "no resuelve nada" se prueba solo de forma indirecta: si hubiera resuelto A, el segundo `POST` respondería 400.
- **Qué hacer:** literal completo; afirmar `sorted(m.to[0] for m in mail.outbox)` con los 3 destinatarios.
- **¿Se descarta con certeza?** Sí.

### AC5: Registro de cada resolución

#### Caso AC5-001 · Registro de validador, hora y motivo

- **Salud:** 61. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 14, `memoria_final_mb` 0.
- **Resultado:** PASSED en 23 commits desde `da01bef`.
- **Veredicto:** Resultado real, salud FP (C-4 por `fe9d8f1`, C-2, C-1).
- **Por qué:**
  - Consultas: 27 → 29 en `fe9d8f1` (+2, una aprobación y un rechazo).
  - `memoria_peak_mb`: de 0,234 a 0,241 MB con objetivo en la mediana 0,235 (`9d2b77c` +3,5 KB, `fe9d8f1` +3 KB).
  - `memoria_final_mb`: de 0,180 a 0,186 MB, objetivo en el mínimo 0,1795.
- **Observaciones de la prueba:** la hora se acota entre un instante del Setup y otro de Verificación, lo que es correcto. Cubre aprobación y rechazo.
- **Qué hacer:** C-11 (los dos `refresh_from_db`).
- **¿Se descarta con certeza?** Sí.

#### Caso AC5-002 · Registro de los rechazos por competencia

- **Salud:** 60. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 0, `memoria_final_mb` 0.
- **Resultado:** PASSED en 23 commits desde `da01bef`.
- **Veredicto:** Resultado real, salud FP (C-4 por `fe9d8f1`, C-2, C-1).
- **Por qué:**
  - Consultas: 19 → 20 en `fe9d8f1` (lectura 15 → 16).
  - `memoria_peak_mb`: de 0,215 a 0,223 MB, objetivo en la mediana 0,2175 (`9d2b77c` +3 KB, `7770bef` +1,5 KB).
  - `memoria_final_mb`: de 0,164 a 0,172 MB, objetivo en el mínimo 0,165.
- **Observaciones de la prueba:** afirma el mismo validador, la misma hora y `asignada_a_id` (ADR-07-02). Igual que en AC3-001, B pide un solo bloque: la regla "rechazo entero" con varios bloques no se ve.
- **Qué hacer:** la misma ampliación que AC3-001, si se hace allí basta.
- **¿Se descarta con certeza?** Sí.

#### Caso AC5-003 · Resolución hecha por un administrador

- **Salud:** 100.
- **Resultado:** PASSED en 9 commits desde `fe9d8f1`. FAILED de `da01bef` a `9d2b77c` (14 commits) con `assert 302 == 200`.
- **Veredicto:** Sano.
- **Por qué:**
  - Tramo FAILED en dos partes: `da01bef` … `e61af05` (6), anacronismo por el administrador `is_staff`; `2aa7fc9` … `9d2b77c` (8), defecto histórico real ya corregido (C-13, E8).
  - La ventana de 9 commits empieza justo en `fe9d8f1`, así que la lectura extra de `auth_group` está en toda la ventana y no forma escalón; la memoria queda dentro de la tolerancia. Parte del 100 se debe a la ventana corta (C-7).
  - En `main` el administrador por rol resuelve y la resolución queda a su nombre (E8).
- **Observaciones de la prueba:** oráculo literal y suficiente.
- **Qué hacer:** anotar en las Notas del caso el tramo del defecto histórico.
- **¿Se descarta con certeza?** Sí.

#### Caso AC5-004 · Inmutabilidad de la resolución

- **Salud:** 80. Bajo 100: `consultas_db` 0, `consultas_lectura` 0.
- **Resultado:** PASSED en 19 commits desde `b706282`. FAILED en `da01bef`, `29a9106`, `48375c8` y `b906a21` con `DoesNotExist`.
- **Veredicto:** Resultado real, salud FP (C-4 por `fe9d8f1`, C-2). Tramo FAILED: defecto histórico ya corregido.
- **Por qué:**
  - Hasta `b906a21` el borrado desde `/admin/` funcionaba (E9). El mensaje es `DoesNotExist` porque `refresh_from_db` está en Ejecución y falla antes del oráculo (C-11).
  - Consultas: 22 → 23 en `fe9d8f1` por el `POST` del panel; las 2 peticiones a `/admin/` no cambiaron. 9 de las 23 son marcadores.
  - La memoria nunca superó la tolerancia.
- **Observaciones de la prueba:** la resolución se hace en Setup con `_resolver`, así que el estado es real (con validador y hora). Cubre panel, cambio y borrado.
- **Qué hacer:** llevar `refresh_from_db` a Verificación y usar `Solicitud.objects.filter(pk=…).exists()` con mensaje, para que un borrado futuro se lea en el CSV como "se borró desde la administración".
- **¿Se descarta con certeza?** Sí.

#### Caso AC5-005 · Datos de resolución no falsificables

- **Salud:** 60. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 0, `memoria_final_mb` 0.
- **Resultado:** PASSED en 23 commits desde `da01bef`.
- **Veredicto:** Resultado real, salud FP (C-4 por `fe9d8f1`, C-2, C-1).
- **Por qué:**
  - Consultas: 15 → 16 en `fe9d8f1` (lectura 12 → 13).
  - `memoria_peak_mb`: de 0,205 a 0,213 MB, objetivo en el mínimo 0,2065 (`9d2b77c` +4,5 KB).
  - `memoria_final_mb`: de 0,155 a 0,163 MB, objetivo en la mediana 0,158 (`9d2b77c` +4 KB).
- **Observaciones de la prueba:** la vista no lee `resuelta_por` ni `resuelta_en` del `POST`: el test es una comprobación negativa correcta, que fallaría si alguien empezara a leerlos.
- **Qué hacer:** se puede sumar `asignada_a` a los campos inyectados; no es imprescindible.
- **¿Se descarta con certeza?** Sí.

#### Caso AC5-006 · Consulta del registro

- **Salud:** 79. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `memoria_final_mb` 90.
- **Resultado:** PASSED en 19 commits desde `b706282`. FAILED en los 4 anteriores con `NoReverseMatch: historial_validacion`.
- **Veredicto:** Resultado real, salud FP (C-4 por `fe9d8f1` y por US-11, C-2, C-1).
- **Por qué:**
  - El tramo FAILED es anacronismo por dependencia: la ruta del registro es de US-11 y llega en `b706282`.
  - Consultas: 20 → 23 en `fe9d8f1` (+3: +1 del `POST` y +2 del `GET` al historial, por `puede_validar` y `_envoltorio_validacion`, E10).
  - `memoria_final_mb`: 0,564 frente al mínimo 0,559 (`e61af05` +20 KB, `0190b2b` +18 KB, `9d2b77c` −48,5 KB, `fe9d8f1` +6 KB).
  - En SQLite el reparto es 20 lecturas en lugar de 18, con el mismo total (P1).
- **Observaciones de la prueba:** el panel de US-07 ya entrega las "resueltas" de hoy con validador, hora y motivo (`cargar`, clave `resueltas`). El test usa la vista de US-11.
- **Qué hacer:**
  - Decidir cuál vista es "el registro" de AC5. Si es la de US-07, afirmar las `resueltas` del panel y dejar el historial a US-11.
  - Aplicar R-2, que quita 2 de las 3 lecturas nuevas.
- **¿Se descarta con certeza?** Sí: el escalón se reprodujo en `9d2b77c` y `main`.

### AC6: Ninguna solicitud aprobada sin validador

#### Caso AC6-001 · Solicitud nueva sin aprobación automática

- **Salud:** 48. Bajo 100: `duracion_ejecucion` 0, `consultas_db` 0, `consultas_lectura` 0, `tiempo_db_total_s` 50, `memoria_peak_mb` 0, `memoria_final_mb` 27.
- **Resultado:** PASSED en 23 commits desde `da01bef`.
- **Veredicto:** Resultado real, salud FP (C-4 por el asistente de US-02, C-2, C-1).
- **Por qué:**
  - La Ejecución recorre el asistente completo de US-02 (`enviar_solicitud`).
  - Consultas: 68, 69 en `29a9106`, 82 en `d7a12ff`, 83 en `63c714a` y 90 en `7770bef`; reproducido en 8 commits (E11).
  - `duracion_ejecucion`: de 0,092 a 0,109 s (`d7a12ff`) y a 0,121 s (`7770bef`, +10,5 ms), con objetivo 0,109.
  - `tiempo_db_total_s`: 0,041 frente a 0,035.
  - `memoria_peak_mb`: de 1,229 a 1,434 MB (`7770bef` +180,5 KB), objetivo en el mínimo 1,242.
  - Sin memoria ni escalones X, queda en 81 por el tiempo (escenario F), también del asistente.
- **Observaciones de la prueba:**
  - El oráculo es correcto: estado pendiente y sin validador ni hora.
  - `enviar_solicitud` contiene aserciones propias (`preparar_confirmacion`): un cambio de US-02 puede hacer fallar este test sin que US-07 cambie.
  - `Solicitud.objects.get` está en Ejecución (C-11); 36 duplicadas (C-12).
- **Qué hacer:** preparar los pasos 1 y 2 en Setup y dejar en Ejecución solo el `POST` del paso 3, como AC6-002; leer la solicitud en Verificación.
- **¿Se descarta con certeza?** Sí: el envío no ejecuta código de US-07 y todos los saltos coinciden con commits de US-02 y US-05.

#### Caso AC6-002 · Aprobación forzada desde el envío

- **Salud:** 60. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 0, `memoria_final_mb` 0.
- **Resultado:** PASSED en 23 commits desde `da01bef`.
- **Veredicto:** Resultado real, salud FP (C-4 por el asistente de US-02, C-2, C-1).
- **Por qué:**
  - Consultas: 29, 37 en `d7a12ff`, 38 en `63c714a` y 42 en `7770bef`, iguales en SQLite (E11).
  - `memoria_peak_mb`: de 0,385 a 0,410 MB, objetivo en la mediana 0,3965 (`7770bef` +11 KB).
  - `memoria_final_mb`: de 0,070 a 0,085 MB (objetivo 0,0785).
- **Observaciones de la prueba:** buen diseño: Ejecución solo con el paso 3; el campo de estado se inyecta en los pasos 2 y 3. Afirma también el estado de confirmación.
- **Qué hacer:** leer la solicitud en Verificación (C-11).
- **¿Se descarta con certeza?** Sí.

#### Caso AC6-003 · Solicitud sin resolver al llegar su fecha

- **Salud:** 0 (sin PASSED).
- **Resultado:** FAILED en los 23 commits ejecutados, siempre con "La solicitud vencida sigue pendiente" (línea 1031).
- **Veredicto:** Defecto real (D-1, Alta).
- **Por qué:** el vencimiento no existe en `src/` (E1). El fallo es la primera aserción del oráculo en todos los commits; el oráculo actual se escribió en `5027214` (ADR-07-03).
- **Observaciones de la prueba:**
  - La tercera aserción (la solicitud no está en el panel) no puede fallar: `cargar` ya excluye las pendientes con fecha pasada (E1). Lo que sigue en la bandeja es la pendiente de hoy, que ADR-07-03 también da por vencida ("antes de su fecha").
  - "Ayer" depende del día en que corre el test: puede ser domingo, y la fecha queda fuera de la semana del bloque.
  - El test supone que el vencimiento lo hará `recordar_confirmaciones`. Si el desarrollador lo implementa en otra tarea, el test seguirá fallando aunque la funcionalidad exista (falso negativo futuro).
  - El motivo automático se acepta con cualquier texto (`strip()`); no hay literal (es la situación de ADR-G-14).
  - Falta la etiqueta `!sin_passed` en el `.md` (C-9).
- **Qué hacer:**
  - Reportar D-1.
  - Acordar con el desarrollador el punto de entrada y el literal del motivo, y escribirlos en el caso.
  - Usar una pendiente de hoy, con el reloj fijado en un día hábil, para que la aserción de la bandeja pueda fallar.
  - Importar la tarea dentro del test (C-7).
- **¿Se descarta con certeza?** Que el defecto existe, sí (código y E1). Que el test pase cuando se implemente, depende del punto de entrada acordado.

#### Caso AC6-004 · Aprobación por un rol no autorizado

- **Salud:** 62. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 7, `memoria_final_mb` 8.
- **Resultado:** PASSED en 23 commits desde `da01bef`.
- **Veredicto:** Resultado real, salud FP (C-4 por `fe9d8f1`, C-2, C-1).
- **Por qué:**
  - Consultas: 7 → 9 en `fe9d8f1` (+1 por cada `POST` denegado, que pasó de 3 a 4 sentencias, E4).
  - `memoria_peak_mb`: de 0,170 a 0,181 MB, con objetivo en el mínimo 0,168 y tolerancia 0 (σ = 0): el caso más estrecho de C-1. Escalones `9d2b77c` +8,5 KB y `fe9d8f1` +3 KB.
  - `memoria_final_mb`: de 0,130 a 0,139 MB.
- **Observaciones de la prueba:** cubre al solicitante y al personal de apoyo. El `POST` sin sesión no lo cubre ningún caso (AC1-004 prueba el cliente anónimo solo con `GET`).
- **Qué hacer:** agregar un cliente sin sesión al recorrido.
- **¿Se descarta con certeza?** Sí.

#### Caso AC6-005 · Aviso de la solicitud vencida

- **Salud:** 0 (sin PASSED).
- **Resultado:** FAILED en los 23 commits ejecutados, siempre con "No se avisó la solicitud vencida" (línea 1093).
- **Veredicto:** Defecto real (D-1, Alta).
- **Por qué:** la tarea corre y no envía nada: solo recuerda confirmaciones de solicitudes aceptadas, y aquí no hay ninguna. En E1, 0 correos para la pendiente de ayer y para la de hoy. El caso es nuevo (`5027214`).
- **Observaciones de la prueba:**
  - El oráculo es fuerte: lista exacta de destinatarios (nadie más), motivo guardado incluido en el cuerpo y la vigente sigue pendiente.
  - Comparte con AC6-003 los riesgos de "ayer" y del punto de entrada.
  - ADR-07-03 no lo lista entre sus casos afectados (C-14).
- **Qué hacer:** lo mismo que AC6-003; agregar AC6-005 a ADR-07-03.
- **¿Se descarta con certeza?** El defecto, sí. El pase futuro, con la misma condición que AC6-003.

---

## 7. Salud global recalculada

Calculada con la reimplementación M1 sobre el mismo CSV:

| Escenario | Tests | Salud global |
| --- | --- | --- |
| A. Regla de la herramienta (todos, sin excluir nada) | 31 | 62,7 (informe: 63) |
| A'. Regla del protocolo: AC6-003 y AC6-005 son defectos reales (`!sin_passed`, en 0) y no hay no implementados | 31 | **62,7** (igual que A) |
| B. Solo los tests con algún PASSED | 29 | 67,0 |
| C. Los 29, sin las métricas de memoria (C-1) | 29 | 75,2 |
| D. Los 29, sin memoria y con `consultas_db` = lectura + escritura (C-3) | 29 | 75,2 |
| E. Los 29, con las tolerancias propuestas (conteos ≥ 1 o 5 %, memoria ≥ 8 KB) | 29 | 86,7 |
| F. Los 29, sin memoria y sin los escalones X demostrados (`fe9d8f1`, `7770bef` y el asistente de US-02) | 29 | **99,3** |
| G. Como E, con AC6-003 y AC6-005 en 0 | 31 | 81,1 |
| H. Como F, con AC6-003 y AC6-005 en 0 | 31 | **92,9** |

- C y D dan lo mismo porque los marcadores de transacción de US-07 son constantes (C-3).
- En E quedan bajo 100: los 10 tests del panel (89 o 90, por los +78 KB de `7770bef`); AC1-004, AC3-003 y AC6-004 (62 o 63, por saltos de +2 consultas); AC6-001 (48) y AC6-002 (70), por el asistente; AC3-004, AC4-002, AC4-005, AC5-001 y AC5-006 (80).
- En F solo queda AC6-001, con 81: `duracion_ejecucion` 0 y `tiempo_db_total_s` 50, ambos del asistente de US-02 (X). Con su Ejecución reducida al paso 3, la previsión es que suba a 100.

---

## 8. Recomendaciones ordenadas

| N.º | Qué | Dónde | Resuelve | Prioridad |
| --- | --- | --- | --- | --- |
| 1 | Reportar D-1 (las pendientes no vencen) y acordar el punto de entrada y el literal del motivo automático | Desarrollo, `solicitudes/services.py`; equipo | AC6-003, AC6-005 | Alta |
| 2 | Que `conftest.py` conserve el historial si el CSV tiene columnas extra | `src/conftest.py` | C-10 | Alta (riesgo de pérdida de datos) |
| 3 | Piso de tolerancia de memoria ≥ 8 KB, memoria en las 5 repeticiones y control vacío | `qa-metricas`, runner | C-1 (25 tests) | Alta |
| 4 | Reportar D-2 (500 en fin de semana) y agregar su caso en AC1 | Desarrollo, `solicitudes/validacion.py` y `solicitudes/admin.py`; `.md` y `.py` de US-07 | D-2 | Media |
| 5 | Tolerancia mínima en los conteos | `qa-metricas` | C-2 (28 tests) | Media |
| 6 | Importar `recordar_confirmaciones` dentro de AC6-003 y AC6-005 | `.py` de US-07 | C-7 | Media |
| 7 | Rehacer el Setup de AC6-003 (pendiente de hoy, reloj fijado) | AC6-003, AC6-005 | Aserción que no puede fallar y dependencia del día | Media |
| 8 | Cubrir el rechazo entero de una rival de varios bloques (ADR-07-02) | AC3-001 | Hueco de cobertura | Media |
| 9 | Afirmar las fechas literales y anotar el límite de ADR-G-13 | AC2-002, AC2-005 | Posible FP del resultado | Media |
| 10 | Reducir la Ejecución de AC6-001 al paso 3 | AC6-001 | C-4 | Media |
| 11 | Agregar el borde de 9 y 10 caracteres | AC4-002 | Borde de ADR-07-01 | Baja |
| 12 | Literal completo y número exacto de correos | AC4-005 | Oráculo parcial | Baja |
| 13 | Mover `refresh_from_db`, `Solicitud.objects.get`, los agrupamientos y los `GET` de oráculo a Verificación | AC2-001, AC2-004, AC3-001 a AC3-005, AC4-001 a AC4-004, AC5-001 a AC5-006, AC6-001 a AC6-005 | C-11, C-4 | Baja |
| 14 | Reportar R-2 (`puede_validar` con una sola consulta) | Desarrollo, `solicitudes/views.py` | R-2 (16 tests) | Baja |
| 15 | Reportar R-1 (doble lectura de bloqueos) | Desarrollo, `solicitudes/validacion.py` | R-1 | Baja |
| 16 | Reportar R-3 y probar la ruta que quede | Desarrollo, `urls.py`; AC1-004 | R-3 | Baja |
| 17 | Afirmar `panel["admin"]` y agregar el `POST` sin sesión | AC1-004, AC6-004 | Huecos de oráculo | Baja |
| 18 | Decidir la vista del registro de AC5 | AC5-006, equipo | C-4 (US-11) | Baja |
| 19 | Anotar los defectos históricos en las Notas | AC5-003, AC5-004 | C-13 | Baja |
| 20 | Escribir `!sin_passed`, Etiqueta y Observación QA en AC6-003 y AC6-005 | `.md` de US-07 | C-9 | Baja |
| 21 | Agregar el caso de la marca de límites (ADR-G-04) y corregir ADR-07-03 | `.md` de US-07, ADR | C-14 | Baja |
| 22 | Fecha del commit en el informe y filas copiadas fuera de σ | `qa-metricas` | C-5, C-6 | Baja |

---

## 9. Referencias

- Protocolo QA (`docs/tests/protocolo-qa.md`):
  - 4.2 (etiquetas), 5.3 (oráculos), 5.4 (historial y anacronismos);
  - 6.3 (cuidados), 6.4 (cálculo de salud);
  - 7.1 a 7.4 (auditoría, falsos positivos conocidos, `sin_passed`, reproducción);
  - 9.1 (prioridades);
  - 13.1 a 13.3 (scripts de revisión).
- Decisiones de US-07 (`docs/adr/adr-us-07-panel-de-validacion.md`):
  - ADR-07-01: mínimo de 10 caracteres del motivo. Casos AC4-002 y AC4-005.
  - ADR-07-02: rechazo entero de las rivales. Casos AC3-001 y AC5-002.
  - ADR-07-03: la pendiente vence sola. Casos AC6-003 y AC6-005 (este último no listado en el ADR).
- Decisiones generales (`docs/adr/adr-general.md`):
  - ADR-G-04: marca de límites en el panel del validador; falta su caso en US-07.
  - ADR-G-06 (Propuesto): periodicidad de resolución.
  - ADR-G-11: la prioridad sale del área. Caso AC2-004.
  - ADR-G-12: concurrencia simulada en secuencia. Caso AC3-003.
  - ADR-G-13: el contrato de datos como cobertura del navegador. Casos AC1-001, AC1-005, AC2-001 a AC2-005.
  - ADR-G-14: literales de funciones no implementadas; aplicable por analogía al motivo automático de AC6-003 y AC6-005.
- Commits de `main` citados:
  - `e940d8f`, `53e9928` (PR #2), `f357707` (#3), `02652a7` (#4), `7bb0010` (#13), `124ae67` (#28), `6531049`;
  - `8d11c4c` (#43), `da01bef` (#44), `29a9106` (#45), `48375c8` (#46), `b906a21` (#47), `b706282` (#48);
  - `e61af05` (#49), `2aa7fc9` (#51), `be6edc7` (#52), `561bba1` (#53), `d7a12ff` (#54), `0190b2b` (#55);
  - `9d2b77c` (#57), `fe9d8f1` (#58), `50acfac` (#59), `63c714a` (#60), `eed76db` (#64), `7770bef` (#65), `d9c19fc` (#66).
- Commits de la rama `fix/casos-prueba` citados: `7f72ebb` (implementación de los casos de US-07), `5027214` (decisiones de los ADR aplicadas a criterios y casos).
- Herramienta: `qa-metricas`, `src/domain.js` (`scoreMetric`, `toleranciaRuido`); commit `c7d06e8` (quita la exclusión de `sin_passed`).
