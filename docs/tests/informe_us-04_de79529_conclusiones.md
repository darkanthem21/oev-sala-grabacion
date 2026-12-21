# Conclusiones del cruce: informe US-04 (de79529) frente a casos y pruebas

| Dato | Valor |
| --- | --- |
| Fecha del análisis | 2026-12-21 |
| Rama | `fix/casos-prueba` (sobre `main` en `de79529`) |
| Informe analizado | `docs/tests/informe_us-04_de79529.md` (31 tests, 66 commits, salud global 65/100, 0 excluidos por etiqueta) |
| Datos crudos | `docs/tests/1-us-04.csv` (8412 líneas, 20 columnas) |
| Casos documentados | `docs/tests/us-04-panel-de-administrador.md` |
| Implementación de las pruebas | `src/configuracion/tests/test_panel_de_administrador.py` |
| Código revisado (solo lectura) | `src/configuracion/views.py` (`reglas`), `src/configuracion/forms.py` (`SECCIONES`, `ParametrosForm`), `src/configuracion/models.py` (`Parametros.save`, `Parametros.cargar`, `terminos`), `src/configuracion/services.py` (`guardar`), `src/agenda/views.py` (`_contexto`, `bloques`, `editar_bloque`), `src/agenda/models.py` (`plantilla_semanal`, `jornada`, `primera_fecha_pedible`), `src/solicitudes/services.py` (`marcas`, `guardar_solicitud_completa`, `motivo_horario_invalido`, `recordar_confirmaciones`), `src/solicitudes/views.py` (`_manejar_paso_confirmacion`), `src/solicitudes/wizard.py` (`obtener_limites_reserva`), `src/solicitudes/validacion.py` (`cargar`), `src/personas/models.py` (`es_administrador`, `tiene_rol`), `src/personas/permisos.py`, `src/conftest.py`, `src/utiles_pruebas.py` |
| Motor de salud revisado | `../qa-metricas`: `src/domain.js` y `config.json` |
| Heredado del ciclo anterior | 6 Observaciones QA; 6 Notas `Ajuste de salud:`, 0 `Posible falso positivo:`, 4 `Costo explicado:`, 0 `Depende de ADR` |
| Supuestos | (1) `<hash7>` = `de79529`: coincide con «Último commit» del informe y con el último commit del CSV; hay un solo informe de la herramienta para US-04. (2) AC7-001 tiene filas FAILED (`TypeError` en el Setup, de `dc057b4` a `b7b9a84`), que son anacronismo; aun así no se propone `sin_implementacion` porque la funcionalidad existe desde `758fc2d` (C-6). (3) Los bloques por área de `7770bef` (US-05) que corren en el panel Bloques se tratan como código de otra historia (X), descontando la parte que es la lectura repetida de R-1, medida aparte (E13). (4) La consulta del rol que agregó `2aa7fc9` (US-08) en cada petición al panel se trata como X. (5) Los N de memoria de los tests del panel salen del reparto medido con SQLite en E13; donde ese reparto no reproduce la cifra del CSV (memoria final), no se ajusta. (6) La carpeta del repositorio cambió de nombre durante la sesión (`Desarrollo Github` → `01 - Desarrollo Github`); los datos y el código analizados son los mismos |

Este documento es la única salida del pipeline 3. No modifica el `.md` de la historia, el `.py`, el CSV ni el informe de la herramienta: cada hallazgo lleva su destino y lo aplica el pipeline 4 (`docs/tests/qa-4-consumir-los-informes-de-conclusiones.md`).

## Contenido

1. Cómo leer este informe
2. Resumen
3. Método y pruebas realizadas
4. Causas transversales (C-1 a C-8)
5. Defectos reales (D-1 a D-5) y observaciones reales menores (R-1 y R-2)
6. Análisis test por test
7. Salud global recalculada
8. Recomendaciones ordenadas
9. Referencias

---

## 1. Cómo leer este informe

Cada test se juzga en dos niveles, porque pueden ser falsos por separado:

- **Resultado** (PASSED, FAILED o SKIPPED): ¿el test pasa o falla por la razón que dice probar? Un **falso positivo del resultado** es un test que pasa aunque el criterio no se cumple, o que falla por algo que no es un defecto.
- **Salud** (las métricas del informe): ¿la baja de salud refleja un cambio real del código de US-04? Un **falso positivo de salud** es una métrica baja que no se debe a US-04: un artefacto de la herramienta, código de otra historia medido dentro del test, ruido de medición.

Los veredictos y los destinos son los del pipeline 3 del ciclo QA (`docs/tests/qa-3-escribir-el-informe-de-conclusiones.md`, sección 10). Cada punto de «Qué hacer» empieza con su destino: A.1 Observación QA, A.2 corrección por código, A.3 `posible_falso_positivo`, A.4 Nota y ajuste de salud, A.5 ADR, A.6 informe rezagado, B pendientes de la herramienta.

Las causas que se repiten en muchos tests se explican una vez en la sección 4 (C-n, con su tipo: FP, X, V, documental u operativo) y cada test las cita. Los defectos reales son D-n y las observaciones reales menores R-n (sección 5).

---

## 2. Resumen

1. **De los 31 tests: 7 sanos, 4 con resultado real y salud FP, 3 con un costo necesario, 9 con un defecto real, 4 no implementados y 4 con un posible falso positivo del resultado.** Los no implementados son AC6-001 a AC6-003 (parámetros sin decidir, ADR-G-06) y AC7-002 (no existe un límite por área).
2. **Hay cinco defectos y dos costos evitables, todos confirmados fuera de pytest.**
   - D-1 (Alta, AC5-004): el panel guarda los términos vacíos (E1). Desde `5f55e1f` eso además bloquea el envío de toda solicitud nueva.
   - D-2 (Alta, AC7-003): el máximo de bloques por solicitud no se rechaza. Desde `758fc2d` se marca, contra ADR-G-04 y el texto de AC7 (E2).
   - D-3 (Media, AC4-002): los cambios de la jornada no dejan registro (E5).
   - D-4 (Media, AC1-005): el recordatorio cuenta el plazo en días corridos; es el defecto de US-03 (E4).
   - D-5 (Baja, AC2-004): `Parametros(...).save()` pisa la configuración vigente (E9).
   - R-1 (Baja, AC1-001): la vista semanal del panel lee dos veces la plantilla (E6, E12).
   - R-2 (Baja, AC3-004, AC5-002 y AC5-003): desde `758fc2d` el asistente lee `Parametros` de 2 a 7 veces por petición (E7, E12).
3. **La mayor causa de la salud baja son los bloques por área de US-05 (`7770bef`), y la única regresión de US-04 es `758fc2d`.**
   - `7770bef` suma de 1 a 11 consultas y hasta 316 KB a 8 tests (C-1). Le siguen la consulta del rol de US-08 en AC1-007 (`2aa7fc9`, C-3) y el asistente de US-02 (C-2).
   - `758fc2d` es la única regresión de US-04: +1 a +4 consultas por las lecturas repetidas de `Parametros` (R-2) y +8 a +29 KB en todo render de Reglas por el campo nuevo `meses_anticipacion`, un costo necesario (C-5).
4. **Salud global:**
   - herramienta: 65;
   - reproducida (M1): 65,1, con las 31 saludes y todas las métricas iguales al informe;
   - prevista tras el consumo, con 4 `sin_implementacion` y 9 tests con ajuste: 78,4 sobre 27 tests;
   - sin el 0 de AC7-001, que es un `skip` desactualizado (C-6): 81,5;
   - los 22 tests que pasan: 91,7 sin ajustes y 96,3 con ellos.
5. **Cuatro tests pasan, o se saltan, sin probar lo que dicen.**
   - AC7-001 sigue en `skip` «Pendiente de implementación», pero el tope mensual se marca al validador desde `758fc2d` (E3).
   - AC2-001 y AC2-002 dicen cubrir cada parámetro y no incluyen `meses_anticipacion`, que llegó en `758fc2d`.
   - AC3-002 certifica que la solicitud pendiente se rechaza, contra la letra de AC3 (ADR-G-18, propuesto).
6. **Lo heredado:**
   - Ajustes de salud: los 6 se vuelven a proponer con N nuevos, más bajos donde la mediana absorbió `d7a12ff` o donde la subida es de `758fc2d` (propia). Se proponen ajustes nuevos en AC1-003, AC1-007 y AC3-002.
   - Costos explicados: los 4 dejan de valer tal como están. E13 separa la parte de R-1 del salto de `7770bef`, y en AC3-002 esa parte es 0.
   - Observaciones QA: siguen las de AC1-001 (con el alcance corregido a la vista semanal), AC1-005, AC2-004 y AC4-002. Cambian las de AC5-004 (impacto) y AC7-003 (causa). Ninguna desaparece.
   - La Nota «Pendiente de implementación» de AC7-001 ya no es cierta.
7. **Riesgos operativos:**
   - el CSV no tiene filas ajenas a la medición (0 de 8411) y tiene 191 filas copiadas, que la herramienta trata bien;
   - la comprobación de integridad detectó un cambio en `docs/tests/us-10-historial-de-sanciones-para-el-solicitante.md` durante la sesión, que no hizo este análisis (C-8);
   - `../qa-metricas/config.json` (`RUTAS_DEFECTO`) todavía apunta a la carpeta con el nombre anterior.

---

## 3. Método y pruebas realizadas

| N.º | Prueba | Resultado |
| --- | --- | --- |
| M1 | Reimplementación en Python de `scoreMetric`, `toleranciaRuido`, `minimoEspecialDe`, `limiteCeroDe`, `puntajeEvolutivo`, `escalonPersistenteDe`, la agregación por commit de `analyze` (mínimo en tiempos, mediana en conteos y memoria, filas copiadas fuera de conteos y memoria) y `aplicarAjusteSaludAPuntaje`, con `config.json` y el orden de `git rev-list --first-parent main` | Las 31 saludes y las 341 puntuaciones por métrica son iguales a las del informe (0 diferencias). Global 65,10, que el informe redondea a 65. No hay `sin_db` aplicable: ningún test tiene todas sus PASSED sin consultas |
| M2 | Serie por commit de cada métrica de los 22 tests con PASSED y commit de cada salto (scripts 12.1 y 12.3), cruzados con `git show --stat` | Saltos de consultas en `7770bef`, `d7a12ff`, `5f55e1f`, `758fc2d`, `2aa7fc9` y `fe9d8f1`; de memoria en `7770bef`, `758fc2d` y el pico global de `561bba1` a `725d165` (secciones 4 y 6) |
| M3 | Tramos de resultado por commit con su mensaje (script 12.2) | Colección imposible hasta `fb76168`. De `dc057b4` a `e61af05` el panel pedía `is_staff` y los tests del administrador fallan (C-3, C-4). Fallos persistentes del oráculo en AC1-005 (desde `da01bef`), AC4-002, AC7-003 (desde `dc057b4`) y AC5-004 (desde `2aa7fc9`) |
| M4 | Ruido de memoria sobre código idéntico: 386 pares de commits consecutivos sin los saltos atribuidos | Pico: mediana 0,46 KB, p90 1,7 KB, p99 4,5 KB. Final: mediana 0,45 KB, p99 3,3 KB. Solo 2 pares superan los 8 KB de `TOLERANCIA_MIN`: la tolerancia de la herramienta cubre el ruido de US-04 |
| M5 | Lectura de los 31 casos del `.md`, las 31 funciones del `.py`, `conftest.py`, `utiles_pruebas.py` y el código de `main` que ejercitan | Observaciones de oráculo, cobertura y fase en cada test (sección 6) |
| E1 | Script Django: guardar Reglas con términos `''`, `'   '` y `'\n\t '`; después recorrer el asistente hasta el paso 3 | `''` se guarda con «1 cambio guardado» y un registro de cambio. El paso 3 no muestra la región ni la casilla y avisa que no se puede enviar (desde `5f55e1f`) |
| E2 | Máximo de 2 bloques por solicitud; asistente con 3 bloques hasta el envío | Paso 1 responde `302` a `?paso=2`. El paso 3 avisa «Pides 3 bloques y el máximo por solicitud es 2. Puedes enviar la solicitud.». La solicitud queda `PENDIENTE` con 3 bloques y `sobre_bloques_por_solicitud=True` |
| E3 | Tope mensual de 1 bloque, una aceptada de 1 bloque y otra solicitud del mismo mes por el asistente | El paso 3 avisa «Con esta solicitud sumas 2 bloques en enero y el tope mensual es 1.». La solicitud queda `PENDIENTE` con `sobre_tope_mensual=True` y `validacion.cargar()` le da `marcas = ['Supera el tope mensual']` |
| E4 | `recordar_confirmaciones` a las 10:00 del lunes anterior a una reserva aceptada (5 días hábiles, 7 corridos), con plazos 2, 5 y 7 | 0, 0 y 2 avisadas: el plazo se cuenta en días corridos |
| E5 | Alta de un bloque del lunes desde el panel, registrando las escrituras | Avisa «Agregaste el bloque…». La única escritura es `INSERT INTO "agenda_bloque"`: no hay registro de autor ni de fecha |
| E6 | Consultas del panel Bloques por vista | `GET` vista mensual: 7 consultas, 1 lectura de la plantilla, 0 duplicadas. Vista semanal: 11 consultas, la plantilla y su prefetch de áreas leídos dos veces. Tras guardar, `editar_bloque` redirige a la vista semanal |
| E7 | Lecturas de `Parametros` por petición del asistente en `de79529` | `bloques_dia`: 2. Paso 1 válido: 2. Paso 1 con fecha fuera de período: 7. `GET` paso 3: 4. Calendario: 5. `obtener_limites_reserva()` llama dos veces a `Parametros.cargar` |
| E8 | `GET /configuracion/reglas/` sin sesión y con un solicitante | Sin sesión: 0 consultas. Solicitante: sesión, usuario y `SELECT 1 … FROM "auth_group"` de `tiene_rol`, la consulta que agregó `2aa7fc9` |
| E9 | Términos y tope propios; luego `Parametros(intentos_maximos=7).save()` | 1 fila, intentos 7, pero el tope vuelve a 8 y los términos al texto por defecto |
| E10 | Campos de `ParametrosForm` y edición de `meses_anticipacion` | 12 campos; `meses_anticipacion` (por defecto 4) se edita desde Reglas. `_reglas()` de las pruebas no lo incluye: la vista lo completa con `setdefault` |
| E11 | Consultas por petición de los flujos de US-04 en `eed76db`, `7770bef`, `5f55e1f` y `758fc2d` (copias con `git archive` y las ayudas de la rama) | `7770bef`: alta del panel +5, cambio +7, quitar +3, alta inválida +3, `bloques_dia` +1, paso 1 +1 a +2, paso 3 +1. `5f55e1f`: calendario +1, paso 1 inválido +1. `758fc2d`: `bloques_dia` +1, calendario +1, paso 1 +1 a +3, paso 3 +4. Coinciden con los saltos del CSV de AC1-001, AC1-002, AC1-003, AC1-004, AC3-004, AC5-002 y AC5-003 |
| E12 | Correcciones de R-1 y R-2 emuladas en el script (memoización por petición, sin tocar el código), en `de79529` | R-1: alta con redirección de 19 a 17 consultas y de 678 a 583 KB de pico. R-2: paso 3 de 17 a 14, paso 1 fuera de período de 24 a 18 (escenario con 24 consultas, más simple que el de E7), `bloques_dia` de 10 a 9 |
| E13 | Contrafactual de R-1 dentro de `7770bef`: flujos de Ejecución de AC1-001, AC1-002, AC1-003 y AC3-002 con una sola sesión de `tracemalloc`, con y sin R-1, en `eed76db` y `7770bef` | Parte de R-1 en el salto de `7770bef`: 1, 2, 2 y 0 consultas; en el pico, 66, 130, 129 y 0 KB de saltos de 158, 277, 287 y 87 KB. Los saltos del pico reproducen los del CSV (168, 291, 316 y 93 KB); los de la memoria final no (10 KB frente a 151 KB en AC1-001) |
| E14 | Memoria de un guardado de Reglas con redirección en `5f55e1f` y `758fc2d` | Pico de 356 a 361 KB: el campo nuevo suma de 4 a 5 KB por render en SQLite; el CSV (PostgreSQL) muestra de 9 a 15 KB |
| P1 | Suite `-m us04` 3 veces en la copia, SQLite, por turnos | Las 3 veces: 22 pasan, 4 fallan (AC1-005, AC4-002, AC5-004, AC7-003) y 5 se saltan (AC6-001 a AC6-003 por `decision_pendiente`, AC7-001 y AC7-002 por «Pendiente de implementación»). Coincide con la última columna del informe |

Límites del método:

- Las reproducciones usan SQLite y la herramienta PostgreSQL. Los conteos coincidieron con los saltos del CSV (E11), así que las cifras de consultas son seguras. La memoria no se reproduce igual: el pico sí (E13), la memoria final no y los KB de E14 son de 2 a 3 veces menores que los del CSV. Por eso los N de memoria final de los tests del panel no se proponen.
- E12 y E13 emulan las correcciones con memoización dentro del script. Miden el ahorro de esa forma de corregir, no de otra.
- El pico de +1,8 MB de `561bba1` a `725d165` (C-7) no se reprodujo: es del entorno del runner.

---

## 4. Causas transversales

### C-1. Bloques por área de US-05 medidos en el panel y en el asistente (X)

**Qué pasa.** `7770bef` (PR #65, «el administrador deja bloques solo para algunas áreas (US-05)») agrega a cada lectura de la plantilla semanal un prefetch de áreas y al panel la lista de áreas activas. En las páginas del asistente agrega la revisión del área de cada bloque. Esos costos corren dentro de la Ejecución de los tests de US-04 que guardan bloques o leen el asistente.

**Tests afectados.** AC1-001 (+6), AC1-002 (+11), AC1-003 (+6), AC3-002 (+8), AC3-004 (+2), AC1-004 (+1), AC5-002 (+1) y AC5-003 (+1) consultas; de +92 a +316 KB de pico en los cuatro del panel.

**Evidencia.**
- E11 reparte el salto por petición, con las mismas cifras que el CSV: en el panel, +5 en un alta con redirección, +7 en un cambio, +3 en quitar o en un alta inválida; en el asistente, +1 en `bloques_dia` y en el paso 3, y de +1 a +2 en el paso 1.
- E13 separa, dentro del salto, la parte que es R-1: el prefetch nuevo se paga dos veces en la vista semanal porque la plantilla se lee dos veces. Esa parte es de US-04 y no se descuenta.
- El tiempo de Ejecución sube 13 ms en AC1-001 y 23 ms en AC1-002 en el mismo commit; no se ajusta, porque su reparto con R-1 no se midió.

**Cómo comprobarlo.** `git show 7770bef --stat` (no toca `configuracion/`) y E11 y E13.

**Destino.**
- A.4: ajustes con N calculado como la parte ajena de la subida, sin la parte de R-1, redondeada a decenas y con tope 90:

  | Test | Métrica | Objetivo → último | Ajeno | N |
  | --- | --- | --- | --- | --- |
  | AC1-001 | `consultas_db`, `consultas_lectura` | 22 → 29, 21 → 28 | 5 de 7 (`7770bef` +6 menos 1 de R-1; `758fc2d` +1 es propio) | 70 |
  | AC1-001 | `memoria_peak_mb` | 582 → 751 KB | 98 de 169 KB (58 % del salto de `7770bef`, E13) | 60 |
  | AC1-002 | `consultas_db`, `consultas_lectura` | 46 → 58, 41 → 53 | 9 de 12 (`7770bef` +11 menos 2 de R-1) | 80 |
  | AC1-002 | `memoria_peak_mb` | 837 → 1127 KB | 154 de 290 KB (53 % del salto) | 50 |
  | AC1-003 | `consultas_db`, `consultas_lectura` | 25 → 31 | 4 de 6 (`7770bef` +6 menos 2 de R-1) | 70 |
  | AC1-003 | `memoria_peak_mb` | 946 → 1259 KB (`min_especial`) | 174 de 313 KB (55 % del salto) | 60 |
  | AC3-002 | `consultas_db`, `consultas_lectura` | 34 → 42, 27 → 35 | 8 de 8 (sin vista semanal, sin R-1) | 90 |
  | AC3-002 | `memoria_peak_mb`, `memoria_final_mb` | 808 → 903, 643 → 724 KB | 93 de 95, 79 de 81 KB | 90 |
  | AC1-004 | consultas, pico, final | ver C-2 | | |
  | AC3-004 | consultas, pico | ver C-2 | | |

- A.4: las Notas `Costo explicado:` heredadas de AC1-001, AC1-002, AC1-003 y AC3-002 se reemplazan por las `Ajuste de salud:` nuevas. Decían que la parte del panel no se podía separar de R-1; E13 la separa, y en AC3-002 R-1 no interviene.
- La memoria final de AC1-001 a AC1-003 no se ajusta (límites del método); queda como `Costo explicado:` con ese motivo.

### C-2. Páginas del asistente de US-02 en la Ejecución (X)

**Qué pasa.** Los casos que comprueban lo que ve el solicitante (AC1-001, AC1-002, AC1-004, AC3-004, AC5-002 y AC5-003) abren el asistente en Ejecución, como dicen sus Notas, y heredan los cambios de US-02.
- `d7a12ff` (PR #54, revisión del horario en cada paso) suma +1, o +4 en AC5-002 y AC5-003. Lo absorbió la mediana: en los seis está antes o en el objetivo y ya no baja la salud.
- `5f55e1f` (PR #68, defectos QA de US-02) suma +1 en el calendario y en el paso 1 rechazado.

**Tests afectados.** AC1-004 y AC3-004 (`5f55e1f`); los seis, por `d7a12ff`, sin efecto hoy.

**Evidencia.** E11: el calendario pasa de 17 a 18 consultas y el paso 1 fuera de período de 25 a 26 en `5f55e1f`. Las Notas `Ajuste de salud:` heredadas contaban `d7a12ff` como parte de la subida: con la medición nueva ese salto ya está en el objetivo.

**Cómo comprobarlo.** Script 12.1 sobre AC5-002: 20 → 24 en `d7a12ff`, con 12 de los 21 commits PASSED en 24, que es la mediana.

**Destino.** A.4: se recalculan los N (la propia subida de `758fc2d` no se descuenta, es R-2):

| Test | Métrica | Objetivo → último | Ajeno | N |
| --- | --- | --- | --- | --- |
| AC1-004 | `consultas_db`, `consultas_lectura` | 29 → 32, 26 → 29 | 2 de 3 (`7770bef` +1, `5f55e1f` +1) | 70 |
| AC1-004 | `memoria_peak_mb` | 970 → 1088 KB (`min_especial`) | 98 de 119 KB (`7770bef`) | 80 |
| AC1-004 | `memoria_final_mb` | 668 → 708 KB (`min_especial`) | 23 de 39 KB (`7770bef`) | 60 |
| AC3-004 | `consultas_db`, `consultas_lectura` | 43 → 50, 40 → 47 | 3 de 7 (`7770bef` +2, `5f55e1f` +1) | 40 |
| AC3-004 | `memoria_peak_mb` | 858 → 1023 KB | 146 de 165 KB (`7770bef`) | 90 |
| AC5-002, AC5-003 | `consultas_db`, `consultas_lectura` | 24 → 29, 22 → 27 | 1 de 5 (`7770bef` +1) | 20 |

La memoria de AC5-002 y AC5-003 sube solo en `758fc2d` (+23 a +24 KB de pico, +11 a +12 KB de memoria final, propio): no se ajusta.

### C-3. Rol de administrador de US-08 (`2aa7fc9`) (X)

**Qué pasa.** Hasta `e61af05` los paneles Reglas y Bloques usaban `staff_member_required`. `2aa7fc9` (PR #51, US-08 AC11) los cambió a `solo_administradores`, que pregunta por el rol con `Usuario.tiene_rol`, una consulta a `auth_group`. Tiene dos efectos:
- `_admin()` de las pruebas crea la cuenta con el rol y sin `is_staff`, así que antes de `2aa7fc9` cada `POST` del administrador se redirigía a `/configuracion/entrar/`. Es la regla de acceso vigente, no un defecto de las pruebas.
- Cada petición de un usuario con sesión que no es administrador hace una consulta más.

**Tests afectados.** 19 tests fallan de `dc057b4` a `e61af05` y pasan desde `2aa7fc9` (ventana de 21 commits). AC1-007 sube de 16 a 24 consultas: 8 peticiones de solicitante y validador, +1 cada una.

**Evidencia.**
- M3: mensajes «`assert '1 cambio guardado…' in []`», «`assert (302 == 200)`», «`'NoneType' object has no attribute 'primero'`» en ese tramo.
- E8: `SELECT 1 … FROM "auth_group"` por petición rechazada; sin sesión no hay consulta.
- AC1-007: memoria +10 KB en el mismo commit.

**Cómo comprobarlo.** `git show 2aa7fc9 -- src/configuracion/views.py src/agenda/views.py`.

**Destino.**
- A.4 en AC1-007. La consulta es el control de acceso que el caso prueba, con el modelo de roles de US-08:
  - `consultas_db` y `consultas_lectura`: 8 de 8 de `2aa7fc9`, N = 90;
  - `memoria_peak_mb`: 10,3 de 18,6 KB, N = 60;
  - `memoria_final_mb`: 9,1 de 17,4 KB, N = 50.
- La ventana corta no cambia ningún veredicto: nada que corregir, solo se dice.

### C-4. Tramos anacrónicos de colección y de modelos (FP)

**Qué pasa.**

| Tramo | Resultado | Causa |
| --- | --- | --- |
| `e940d8f`, `f357707` | ERROR | No existe `oev.settings` |
| `53e9928`, `02652a7` … `fb76168` | ERROR de colección | El módulo importa `agenda.services` (llega con US-17 en `dc057b4`) |
| `dc057b4` … `b7b9a84` | `TypeError: Solicitud() got unexpected keyword arguments: 'fecha'` en AC1-005, AC3-001 a AC3-003 y AC7-001 | `solicitud_directa` usa `fecha`, que llega con `78208b6` |
| `78208b6` | `NoReverseMatch: resolver_solicitud` (AC3-001); `afectadas_bloque` inexistente hasta `8d11c4c` (AC3-002); `recordar_confirmaciones` inexistente hasta `da01bef` (AC1-005) | Funciones de US-07, US-17 y US-03 posteriores |
| `dc057b4` … `e61af05` | FAILED en los tests del administrador | C-3 |

**Tests afectados.** Todos menos AC6-001 a AC6-003 (siempre SKIPPED).

**Evidencia.** M3 (script 12.2). El panel de Reglas existía desde `812240f` (PR #7), pero ningún test de US-04 pudo pasar antes de `dc057b4`.

**Cómo comprobarlo.** Script 12.2.

**Destino.** Nada: la salud solo usa filas PASSED y los anacronismos no cambian ningún veredicto. Mover el `import` de `agenda.services` dentro de AC3-002, como hace `_recordar`, solo alargaría la ventana de AC1-007, AC2-001, AC2-004 y AC4-005.

### C-5. Campo nuevo `meses_anticipacion` en Reglas (V)

**Qué pasa.** `758fc2d` (PR #69, US-04) agrega la «Anticipación máxima» a Reglas. Cada render del formulario pesa más.

**Tests afectados.** Todos los que guardan Reglas suben de +8 a +29 KB de pico en `758fc2d`. Bajan de 100 por eso:
- AC1-006 (90 y 90, salud 98);
- AC2-002 (83, 11 guardados, +167 KB, salud 98);
- AC4-004 (98 y 95, salud 99);
- AC4-006 (92, salud 99).

Los demás (AC2-003, AC3-001, AC3-003, AC4-001, AC4-003, AC5-001) quedan con salud 100.

**Evidencia.** E14: el mismo guardado sube de 356 a 361 KB entre `5f55e1f` y `758fc2d`, sin cambios de consultas.

**Cómo comprobarlo.** Script 12.1 sobre AC2-002.

**Destino.** A.4, solo Nota `Costo explicado:` en AC1-006, AC2-002, AC4-004 y AC4-006: es un parámetro nuevo de US-04 y no se descuenta.

### C-6. `758fc2d` cambió US-04 sin actualizar sus casos (documental)

**Qué pasa.** El PR #69 hizo cuatro cambios que los casos no siguieron:

1. Marca el tope mensual por persona (`marcas`, `sobre_tope_mensual`, «Supera el tope mensual» en el panel del validador). AC7-001 sigue en `skip` con la Nota «el tope mensual por persona se guarda, pero la solicitud que lo supera no llega marcada al validador».
2. Marca, y no rechaza, la solicitud que supera el máximo por solicitud. La Observación de AC7-003 dice que «`max_bloques_solicitud` solo se lee dentro de `configuracion`», lo que ya no es cierto.
3. Agrega el parámetro `meses_anticipacion`. AC2-001 (valores por defecto) y AC2-002 (edición de cada parámetro) no lo incluyen, y `_reglas()` tampoco.
4. Deja en Reglas el texto «Por encima de este número también llega marcada», contra ADR-G-04 (Aceptado: el máximo por solicitud se rechaza) y contra el texto vigente de AC7.

**Tests afectados.** AC7-001, AC7-003, AC2-001, AC2-002 y AC1-006.

**Evidencia.** E2, E3 y E10; `git show 758fc2d`.

**Cómo comprobarlo.** E3 reproduce el criterio de AC7-001 con el código de `main`.

**Destino.**
- A.2 en AC7-001: implementar el caso.
  - Ejecución: `enviar_solicitud(cliente_solicitante, otra_fecha_del_mes, [bloque(otra_fecha_del_mes, "09:40")])` y `datos_json(client.get(url("panel_validacion")), "datos-panel")`.
  - Verificación: la nueva solicitud existe, sigue `PENDIENTE`, tiene `sobre_tope_mensual` y su entrada en `datos-panel` trae `"Supera el tope mensual"` en `marcas`.
  - Los guiones de Ejecución y Verificación pueden quedar como están. Se quitan `pytest.skip` y la Nota «Pendiente de implementación».
- A.2 en AC2-001:
  - guion «Recepción: hasta el viernes (`4`) a las `10:00`, con desfase de `1` semana.» → «Recepción: hasta el viernes (`4`) a las `10:00`, con desfase de `1` semana y anticipación máxima de `4` meses.»;
  - código: agregar `p.meses_anticipacion` a la tupla con `4`.
- A.2 en AC2-002: agregar `"meses_anticipacion": 6` a `nuevos` y `meses_anticipacion` a `_reglas()`. El guion no cambia.
- A.2 en AC1-006: guion «Enviar Reglas con desfase `-1`, con plazo `31` y con intentos `"muchos"`, cada vez cambiando además el tope a `5`.» → «Enviar Reglas con desfase `-1`, con plazo `31`, con intentos `"muchos"` y con anticipación máxima `13`, cada vez cambiando además el tope a `5`.», con `{"meses_anticipacion": 13}` en la lista del `.py`.
- A.1: actualizar la Observación de AC7-003 (D-2).
- A.5 (ADR-G-04): anotar que `758fc2d` implementó la opción 2 (marca) para el máximo por solicitud, contra la opción 3 aceptada.
- A.5 (ADR-G-06): anotar que «Anticipación máxima» ya es un parámetro del panel sin criterio que lo pida, para decidir si entra a AC1 o a AC6.

### C-7. Pico global de memoria de +1,8 MB (FP)

**Qué pasa.** En `561bba1` (PR #53, US-12) la memoria de 19 tests sube a la vez unos 1877 KB. Baja en `72ac1e6` en los tests que abren el asistente y en `9d2b77c` en los demás; en AC1-007, AC2-004 y AC4-005 aparece recién en `72ac1e6`. Es algo que se inicializa al primer uso dentro de la Ejecución y que un commit posterior dejó de pagar.

**Tests afectados.** 19 de los 22 que pasan.

**Evidencia.** Script 12.1. El último valor y la mediana no lo incluyen; no cambia ningún puntaje.

**Cómo comprobarlo.** `memoria_peak_mb` de AC2-004 por commit: 0,51 → 2,34 MB en `72ac1e6` → 0,51 MB en `9d2b77c`, con 4 consultas en todos.

**Destino.** B: evidencia para P-1 (test de control vacío por commit) en `../qa-metricas/docs/pendientes-calculo-de-salud.md`.

### C-8. Operativo

**Qué pasa.**
- El CSV tiene 8411 filas, todas de commits de la primera línea de `main` (script 12.3: 0 ajenas) y 191 copiadas.
- La comprobación de integridad de la huella tomada al empezar encontró cambiado `docs/tests/us-10-historial-de-sanciones-para-el-solicitante.md`. Este análisis no lo tocó: lo cambió otra sesión o el usuario.
- La carpeta del repositorio cambió de nombre durante la sesión; `../qa-metricas/config.json` (`RUTAS_DEFECTO.proyecto`) apunta todavía a la ruta anterior.

**Tests afectados.** Ninguno.

**Evidencia.** `LC_ALL=C sha256sum -c`; `git status`.

**Cómo comprobarlo.** Las mismas órdenes.

**Destino.** Operativo: avisar en el mensaje final. Antes del próximo pipeline 2, revisar la ruta del proyecto en la herramienta.

---

## 5. Defectos reales y observaciones reales menores

### D-1. El panel guarda los términos vacíos (Alta). Caso AC5-004

**Qué pasa.**
- Desde `2aa7fc9` (el primer commit en que el administrador entra al panel) hasta `de79529`, guardar Reglas con los términos vacíos responde «1 cambio guardado», deja un registro de cambio y vacía los términos. Con solo espacios pasa lo mismo, porque el formulario los recorta.
- Desde `5f55e1f`, el paso 3 del asistente ya no muestra la región ni la casilla. Muestra «No puedes enviar la solicitud porque la OEV aún no ha publicado los términos y condiciones.»: nadie puede enviar una solicitud hasta que el administrador vuelva a escribir el texto.

**Causa.** `src/configuracion/models.py`: `Parametros.terminos` es `TextField(blank=True)`, y `src/configuracion/forms.py` (`ParametrosForm`) no tiene `clean_terminos`.

**Reproducción.** E1.

**Corrección.** `clean_terminos` en `ParametrosForm` que rechace el texto vacío tras `strip()`, con el aviso «Corrige lo marcado en rojo. No se guardó nada.» y un error en el campo. Quien lo implemente escribe en el caso el texto literal del error.

**Impacto.** Un descuido del administrador deja el sistema sin recibir solicitudes, sin aviso en el panel. AC5 lo prohíbe y ADR-G-08 eligió impedirlo en el panel. El bloqueo del asistente de `5f55e1f` es la red de seguridad de US-02 y no cambia.

**Destino.** A.1 (Alta): actualizar la Observación heredada. Su primer guion ya no es cierto en «la casilla de aceptación sigue ahí», y el impacto pasa a ser el bloqueo de todas las solicitudes.

### D-2. El máximo de bloques por solicitud se marca en vez de rechazarse (Alta). Caso AC7-003

**Qué pasa.**
- Desde `dc057b4` hasta `de79529`, con el máximo en 2, el paso 1 acepta 3 bloques (`302` a `?paso=2`) y la solicitud se registra completa y pendiente.
- Desde `758fc2d`, el paso 3 avisa «Pides 3 bloques y el máximo por solicitud es 2. Puedes enviar la solicitud. El validador verá qué límites superaste.» y la solicitud queda con `sobre_bloques_por_solicitud=True`.

**Causa.** `src/solicitudes/services.py`, `marcas`: calcula `sobre_bloques_por_solicitud` y `guardar_solicitud_completa` lo guarda como marca. Ni el paso 1 (`solicitudes/views.py`) ni `guardar_solicitud_completa` rechazan la selección. `configuracion/forms.py` (`SECCIONES`) dice «Por encima de este número también llega marcada».

**Reproducción.** E2.

**Corrección.** Rechazar en el servidor el paso 1 y `guardar_solicitud_completa` cuando la cantidad supere `max_bloques_solicitud`, con el mensaje que hoy es aviso. Quitar la marca `sobre_bloques_por_solicitud` y su texto en el panel del validador, y corregir el texto de Reglas. La marca del tope mensual queda como está (opción 3 de ADR-G-04).

**Impacto.** AC7 no se cumple y el validador recibe solicitudes que el criterio no admite. No afecta el tope mensual.

**Destino.** A.1 (Alta): actualizar la Observación heredada; la causa «ninguna vista … de `solicitudes` lo consulta» ya no es cierta. A.5 (ADR-G-04): `758fc2d` aplicó la opción 2 al máximo por solicitud; el equipo confirma la opción 3 aceptada o reabre el ADR. Si lo reabre y elige marcar, AC7 y AC7-003 se reescriben y este defecto desaparece.

### D-3. Los cambios de la jornada no dejan registro (Media). Caso AC4-002

**Qué pasa.** Desde `2aa7fc9` hasta `de79529`, agregar un bloque desde el panel solo escribe en `agenda_bloque`. La pestaña Bloques no muestra quién lo agregó ni cuándo. Antes de `2aa7fc9` el test fallaba con el mismo mensaje porque el `POST` no entraba (C-3).

**Causa.** `src/agenda/views.py`, `editar_bloque`: guarda el `Bloque` sin autor ni fecha de cambio. No existe un modelo de registro de la jornada; los únicos registros son `CambioParametro`, `CambioArea` y `CambioUsuario`.

**Reproducción.** E5.

**Corrección.** La heredada: registrar cada alta, cambio y baja de un bloque con autor y fecha, como `CambioParametro`, y mostrarlo en la pestaña Bloques.

**Impacto.** No hay trazabilidad de los cambios de la jornada, que afectan a las solicitudes ya enviadas (ADR-G-18) más que cualquier regla.

**Destino.** A.1 (Media): la Observación heredada sigue igual. A.5 (ADR-04-01, propuesto): sigue pendiente.

### D-4. El recordatorio cuenta el plazo en días corridos (Media). Caso AC1-005

**Qué pasa.** Desde `da01bef` hasta `de79529`, con el plazo en 5 días y una reserva aceptada a 5 días hábiles (7 corridos), `recordar_confirmaciones` no avisa. Con 7 sí avisa. Antes de `2aa7fc9` el guardado del plazo además no entraba (C-3).

**Causa.** `src/solicitudes/services.py`, `recordar_confirmaciones`: `fecha__lte=hoy + timedelta(days=plazo)`. Es código de US-03.

**Reproducción.** E4.

**Corrección.** La de US-03 AC1-001: contar el plazo en días hábiles (ADR-03-01).

**Impacto.** En US-04 se ve en un flujo secundario, que el recordatorio use el valor nuevo del panel. Se corrige una sola vez, en US-03.

**Destino.** A.1 (Media): la Observación heredada sigue igual.

### D-5. `Parametros(...).save()` pisa la configuración vigente (Baja). Caso AC2-004

**Qué pasa.** Con tope 12 y términos propios, `Parametros(intentos_maximos=7).save()` no crea otra fila, pero deja el tope en 8 y los términos en el texto por defecto, sin aviso ni registro. El test pasa en los 47 commits desde `dc057b4` porque el criterio solo pide una fila.

**Causa.** `src/configuracion/models.py`, `Parametros.save`: fuerza `self.pk = 1` y guarda el objeto nuevo completo.

**Reproducción.** E9.

**Corrección.** La heredada: que guardar un `Parametros` nuevo cuando ya existe la fila falle, o que solo se modifique la vigente con `Parametros.cargar()`. En el mismo cambio, AC2-004 deja de afirmar `Parametros.cargar().intentos_maximos == 7`, que certifica la sobrescritura.

**Impacto.** La interfaz no expone este camino (la administración de Django responde `403` al agregar); solo lo alcanzan código propio o una migración de datos.

**Destino.** A.1 (Baja): la Observación heredada sigue igual; se le agrega el ajuste del caso a la corrección.

### R-1. La vista semanal del panel lee dos veces la plantilla (Baja). Caso AC1-001

**Qué pasa.** En la vista semanal, `_contexto` lee la plantilla con su prefetch de áreas y `jornada()` la vuelve a leer. Tras cada guardado, `editar_bloque` redirige a esa vista. El `GET` semanal hace 11 consultas en `de79529` (8 en `eed76db`); la vista mensual hace 7, sin duplicadas.
- AC1-001: de 1 a 3 duplicadas (2 de ellas en la vista semanal).
- AC1-002: 2 consultas del salto de `7770bef`.
- AC1-003: 2 consultas del salto de `7770bef`.

**Causa.** `src/agenda/views.py`, `_contexto` (línea 303), llama a `plantilla_semanal()` y, en la vista semanal, a `jornada()` (`src/agenda/models.py`, línea 314), que la vuelve a llamar. Desde `7770bef` cada lectura arrastra el prefetch de áreas.

**Reproducción.** E6 y E12: con la plantilla leída una vez, el alta con redirección baja de 19 a 17 consultas y de 678 a 583 KB de pico.

**Corrección.** Que `jornada()` reciba la plantilla ya leída, o leerla una vez en `_contexto` y derivar de ella la jornada.

**Impacto.** 2 consultas y unos 95 KB menos por render semanal; lo pagan todos los guardados de bloques. No cambia lo que muestra el panel.

**Destino.** A.1 (Baja): la Observación heredada sigue, con dos cambios. «Un `GET` del panel» pasa a ser «un `GET` de la vista semanal del panel, a la que vuelve cada guardado». El ahorro queda en 2 consultas por render.

### R-2. El asistente lee `Parametros` varias veces por petición desde `758fc2d` (Baja). Caso AC3-004

**Qué pasa.** Desde `758fc2d` (PR #69, US-04), las peticiones del asistente leen `Parametros` varias veces:

| Petición | Lecturas de `Parametros` |
| --- | --- |
| `bloques_dia` | 2 |
| Paso 1 válido | 2 |
| Paso 1 con la fecha fuera de período | 7 |
| Paso 3 | 4 |
| Calendario | 5 |

Efecto en los tests:
- AC3-004 pasa de 46 a 50 consultas y de 4 a 8 duplicadas.
- AC5-002 y AC5-003 pasan de 25 a 29 consultas y de 1 a 4 duplicadas.
- AC1-001, AC1-002 y AC1-004 suman +1.

**Causa.** Hay tres puntos:
- `src/solicitudes/wizard.py`, `obtener_limites_reserva`: llama a `primera_fecha_pedible()`, que hace `Parametros.cargar()`, y después vuelve a llamar a `Parametros.cargar()` para `meses_anticipacion`.
- `src/solicitudes/services.py`, `motivo_horario_invalido`: agrega otra llamada a `obtener_limites_reserva`.
- `marcas` lee `Parametros` otra vez en el paso 3.

`Parametros.cargar()` es un `get_or_create` sin caché.

**Reproducción.** E7, E11 y E12: con una lectura por petición, el paso 3 baja de 17 a 14 consultas, el paso 1 rechazado de 24 a 18 y `bloques_dia` de 10 a 9.

**Corrección.** Leer `Parametros` una vez por petición y pasarlo: un argumento `parametros` opcional en `primera_fecha_pedible`, `obtener_limites_reserva` y `marcas`, siguiendo el `parametros = Parametros.cargar()` que ya usa `primera_fecha_pedible`.

**Impacto.** De 1 a 6 consultas menos por petición del asistente, que usan todos los solicitantes. No cambia ninguna regla.

**Destino.** A.1 (Baja) en AC3-004, AC5-002 y AC5-003, cada uno con sus cifras.

---

## 6. Análisis test por test

### AC1: Parámetros mínimos configurables

#### Caso AC1-001 · Agregar un bloque

- **Salud:** 66. Bajo 100: `duracion_ejecucion` 94, `consultas_db` 36, `consultas_lectura` 33, `memoria_peak_mb` 0, `memoria_final_mb` 0. Con los ajustes propuestos, 82.
- **Resultado:** PASSED en 21 commits desde `2aa7fc9`. De `dc057b4` a `e61af05` falla con `assert False` porque el `POST` no entraba (C-3).
- **Veredicto:** Defecto real (R-1).
- **Por qué:**
  - Consultas: 21 → 22 en `d7a12ff` (en el objetivo, mediana 22) → 28 en `7770bef` → 29 en `758fc2d`.
  - Del +6 de `7770bef`: 5 son de US-05 (C-1) y 1 es el prefetch repetido de R-1. El +1 de `758fc2d` es R-2.
  - Pico: +168 KB en `7770bef`, el 58 % ajeno (E13). Memoria final: +151 KB en `7770bef`, que no se puede repartir (límites del método).
- **Observaciones de la prueba:** ninguna. Guardar el bloque y leer lo que ofrece el asistente son la acción y su efecto; la Nota explica por qué la lectura va en Ejecución.
- **Qué hacer:**
  - A.1 (R-1): Observación con el alcance corregido a la vista semanal.
  - A.4: `consultas_db:sum_70`, `consultas_lectura:sum_70`, `memoria_peak_mb:sum_60`, porque 5 de 7 consultas y 98 de 169 KB vienen de `7770bef` sin contar R-1. Quitar `memoria_final_mb:sum_90` y `consultas_db:sum_90`/`consultas_lectura:sum_90` heredados.
  - A.4: `Costo explicado:` de la memoria final (+151 KB en `7770bef`, sin reparto reproducible).
- **¿Se descarta con certeza?:** Las consultas, sí: E11 y E13 las reparten una a una. La memoria final, no.

#### Caso AC1-002 · Cambiar y quitar un bloque

- **Salud:** 77. Bajo 100: `duracion_ejecucion` 90, `consultas_db` 48, `consultas_lectura` 41, `memoria_peak_mb` 0, `memoria_final_mb` 86. Con los ajustes, 90.
- **Resultado:** PASSED en 21 commits desde `2aa7fc9`. Antes, «`'17:10 - 18:30' in […]`» porque el cambio no entraba (C-3).
- **Veredicto:** Resultado real, salud FP (C-1).
- **Por qué:**
  - Consultas: 45 → 46 en `d7a12ff` → 57 en `7770bef` → 58 en `758fc2d`; duplicadas de 8 a 12.
  - E11: el cambio suma +7, quitar +3 y `bloques_dia` +1. E13: 2 de los 11 son R-1.
  - Pico: +291 KB en `7770bef`, 53 % ajeno.
  - Tiempo: de 0,131 a 0,169 s, sobre todo en `7770bef`.
- **Observaciones de la prueba:** ninguna. Comprueba que los bloques originales quedan inactivos, lo que protege a las solicitudes ya enviadas.
- **Qué hacer:**
  - A.4: `consultas_db:sum_80`, `consultas_lectura:sum_80`, `memoria_peak_mb:sum_50`, porque 9 de 12 consultas y 154 de 290 KB son de US-05. Quitar `memoria_final_mb:sum_90` heredado: la memoria final (86) sube +15 KB y no tiene reparto reproducible.
  - A.4: reemplazar el `Costo explicado:` heredado por la Nota del ajuste.
- **¿Se descarta con certeza?:** Las consultas, sí. El pico, con la cifra de SQLite (E13).

#### Caso AC1-003 · Bloque con horario inválido

- **Salud:** 70. Bajo 100: `consultas_db` 52, `consultas_lectura` 52, `memoria_peak_mb` 0, `memoria_final_mb` 0 (ambas con objetivo `min_especial`). Con los ajustes, 83.
- **Resultado:** PASSED en 21 commits desde `2aa7fc9`; antes, `assert False` (C-3).
- **Veredicto:** Resultado real, salud FP (C-1).
- **Por qué:**
  - Los dos envíos rechazados vuelven a pintar la vista semanal: +3 consultas cada uno en `7770bef` (25 → 31), de las que 1 por envío es R-1.
  - Pico +316 KB, 55 % ajeno; memoria final +294 KB.
  - No hay `d7a12ff` ni `758fc2d` porque no abre el asistente.
- **Observaciones de la prueba:** ninguna. Los dos avisos son literales y la jornada se compara por conteo.
- **Qué hacer:**
  - A.4 (nuevo): `consultas_db:sum_70`, `consultas_lectura:sum_70`, `memoria_peak_mb:sum_60`, porque 4 de 6 consultas y 174 de 313 KB son de `7770bef` sin R-1.
  - A.4: reemplazar el `Costo explicado:` heredado; la memoria final queda como `Costo explicado:` sin ajuste.
- **¿Se descarta con certeza?:** Las consultas, sí. La memoria final, no.

#### Caso AC1-004 · Anticipación mínima

- **Salud:** 89. Bajo 100: `consultas_db` 79, `consultas_lectura` 77, `memoria_peak_mb` 54, `memoria_final_mb` 81. Con los ajustes, 97.
- **Resultado:** PASSED en 21 commits desde `2aa7fc9`. Antes, «`'1 cambio guardado…' in []`» (C-3).
- **Veredicto:** Resultado real, salud FP (C-1, C-2).
- **Por qué:**
  - La Ejecución guarda Reglas y lee el calendario del asistente.
  - Consultas: 28 → 29 (`d7a12ff`, en el objetivo) → 30 (`7770bef`) → 31 (`5f55e1f`) → 32 (`758fc2d`, R-2): 2 de 3 ajenas.
  - Pico: +98 KB en `7770bef` y +16 KB en `758fc2d` (campo nuevo y R-2), sobre un objetivo `min_especial` de 970 KB.
- **Observaciones de la prueba:** ninguna. La celda se busca por fecha y la nueva primera fecha se compara con `timedelta(weeks=1)`.
- **Qué hacer:**
  - A.4: `consultas_db:sum_70`, `consultas_lectura:sum_70`, `memoria_peak_mb:sum_80`, `memoria_final_mb:sum_60`, porque 2 de 3 consultas, 98 de 119 KB y 23 de 39 KB son de `7770bef` y `5f55e1f`.
  - Los `sum_90` heredados bajan porque `d7a12ff` ya está en el objetivo y `758fc2d` es propio.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC1-005 · Plazo de confirmación

- **Salud:** 0 (sin PASSED).
- **Resultado:** FAILED en los 66 commits:
  - ERROR hasta `fb76168`;
  - `TypeError` de `Solicitud` de `dc057b4` a `b7b9a84`;
  - `ImportError: recordar_confirmaciones` de `78208b6` a `8d11c4c`;
  - desde `da01bef`, 27 commits con «Con el plazo de 5 días hábiles no se avisó la reserva del lunes siguiente, a 5 días hábiles».
- **Veredicto:** Defecto real (D-4).
- **Por qué:**
  - Desde `da01bef` falla siempre la misma aserción del oráculo.
  - De `da01bef` a `e61af05` el plazo además no se guardaba (C-3), pero desde `2aa7fc9` sí se guarda y el aviso sigue sin salir.
  - E4 lo confirma: con 5 días, 0 avisos; con 7, sí.
- **Observaciones de la prueba:** depende del código de US-03 (`recordar_confirmaciones`), y por eso lleva la misma corrección que US-03 AC1-001. El reloj fijo hace la prueba independiente de la fecha de ejecución.
- **Qué hacer:** A.1 (D-4): la Observación heredada sigue.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC1-006 · Valores fuera de rango

- **Salud:** 98. Bajo 100: `memoria_peak_mb` 90, `memoria_final_mb` 90.
- **Resultado:** PASSED en 21 commits desde `2aa7fc9`. Antes, «`'Corrige lo marcado en rojo…' in []`» (C-3).
- **Veredicto:** Resultado real, costo necesario (C-5).
- **Por qué:** 18 consultas en todos los commits. La memoria sube +29 KB en `758fc2d` (tres renders del formulario con error), que es el campo nuevo `meses_anticipacion`.
- **Observaciones de la prueba:** no prueba el rango del parámetro nuevo `meses_anticipacion` (1 a 12) (C-6).
- **Qué hacer:**
  - A.4: `Costo explicado:` de la memoria (+29 KB en `758fc2d`, parámetro nuevo de US-04).
  - A.2: el guion y la variante `{"meses_anticipacion": 13}` de C-6.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC1-007 · Panel restringido al administrador

- **Salud:** 77. Bajo 100: `consultas_db` 0, `consultas_lectura` 0, `memoria_peak_mb` 85, `memoria_final_mb` 84. Con los ajustes, 97.
- **Resultado:** PASSED en 47 commits desde `dc057b4`.
- **Veredicto:** Resultado real, salud FP (C-3).
- **Por qué:**
  - De 16 a 24 consultas en `2aa7fc9`: cada una de las 8 peticiones de solicitante y validador pregunta por el rol (E8). Sin sesión no hay consulta.
  - Como 26 de los 47 commits tienen 16, ese es el objetivo y +8 deja las consultas en 0.
  - Memoria: +10 KB en el mismo commit.
- **Observaciones de la prueba:** ninguna. Envía la petición directa con cada cliente y comprueba que no cambia nada.
- **Qué hacer:** A.4 (nuevo): `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_60`, `memoria_final_mb:sum_50`, porque 8 de 8 consultas, 10,3 de 18,6 KB y 9,1 de 17,4 KB vienen de `2aa7fc9` (US-08).
- **¿Se descarta con certeza?:** Sí.

### AC2: Valores por defecto editables

#### Caso AC2-001 · Valores por defecto

- **Salud:** 100.
- **Resultado:** PASSED en 47 commits desde `dc057b4`.
- **Veredicto:** Posible FP del resultado.
- **Por qué:** 7 consultas en todos los commits. Dice confirmar que «cada parámetro tiene su valor por defecto», pero no comprueba `meses_anticipacion` (4), que existe desde `758fc2d` (E10).
- **Observaciones de la prueba:** falso negativo: un cambio del valor por defecto de la anticipación máxima no lo detectaría ningún caso.
- **Qué hacer:** A.2: el guion y la aserción de C-6.
- **¿Se descarta con certeza?:** Sí, con el cambio.

#### Caso AC2-002 · Edición de cada parámetro

- **Salud:** 98. Bajo 100: `memoria_peak_mb` 83.
- **Resultado:** PASSED en 21 commits desde `2aa7fc9`. Antes, «`AssertionError: pedir_dia`» (C-3).
- **Veredicto:** Posible FP del resultado.
- **Por qué:**
  - 133 consultas en todos los commits. Dice que «cada parámetro del panel puede editarse», pero `nuevos` y `_reglas()` no incluyen `meses_anticipacion`; el test pasa porque la vista completa el campo que falta.
  - La memoria sube +167 KB en `758fc2d`, unos 15 KB por cada uno de los 11 guardados (C-5).
- **Observaciones de la prueba:** falso negativo del parámetro nuevo.
- **Qué hacer:**
  - A.2: agregar `"meses_anticipacion": 6` a `nuevos` y el campo a `_reglas()` (C-6).
  - A.4: `Costo explicado:` de la memoria (C-5).
- **¿Se descarta con certeza?:** Sí, con el cambio.

#### Caso AC2-003 · Guardado sin cambios

- **Salud:** 100.
- **Resultado:** PASSED en 21 commits desde `2aa7fc9`. Antes, «`'No había nada que cambiar.' in []`» (C-3).
- **Veredicto:** Sano.
- **Por qué:** 11 consultas en todos los commits; la memoria sube 8 a 10 KB en `758fc2d`, en el límite de la tolerancia y sin efecto en la salud.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC2-004 · Configuración única

- **Salud:** 100.
- **Resultado:** PASSED en 47 commits desde `dc057b4`.
- **Veredicto:** Defecto real (D-5).
- **Por qué:** 4 consultas en todos los commits. El test pasa porque el criterio solo pide una fila, pero E9 confirma que el guardado pisa los demás valores.
- **Observaciones de la prueba:** `assert Parametros.cargar().intentos_maximos == 7` certifica la sobrescritura: con la corrección de D-5 el caso tiene que cambiar.
- **Qué hacer:** A.1 (D-5): la Observación heredada sigue, con el ajuste del caso en la corrección.
- **¿Se descarta con certeza?:** Sí.

### AC3: Cambios sin efecto sobre solicitudes enviadas

#### Caso AC3-001 · Anticipación con solicitudes enviadas

- **Salud:** 100.
- **Resultado:** PASSED en 21 commits desde `2aa7fc9`. Antes, en orden:
  - `TypeError` de `Solicitud` (C-4);
  - `NoReverseMatch: resolver_solicitud` en `78208b6`;
  - desde `124ae67`, «`assert datetime.date(2027, 1, 4) < datetime.date(2027, 1, 4)`»: el desfase no se guardaba (C-3).
- **Veredicto:** Sano.
- **Por qué:** 25 → 26 consultas en `fe9d8f1` (US-08), dentro del objetivo (mediana 26). La memoria sube +16 KB en `758fc2d` (96, C-5).
- **Observaciones de la prueba:** lee el estado y aprueba como validador (US-07) en Ejecución, justificado en su Nota.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC3-002 · Bloque cambiado con solicitudes existentes

- **Salud:** 81. Bajo 100: `consultas_db` 53, `consultas_lectura` 41, `memoria_peak_mb` 57, `memoria_final_mb` 55 (memoria con `min_especial`). Con los ajustes, 98.
- **Resultado:** PASSED en 21 commits desde `2aa7fc9`. Antes, `TypeError` (C-4), `afectadas_bloque` inexistente hasta `8d11c4c` y «`assert (302 == 200)`» de `8d11c4c` a `e61af05` (C-3).
- **Veredicto:** Posible FP del resultado.
- **Por qué:**
  - El test certifica que la solicitud pendiente se rechaza con motivo y correo, y AC3 dice que los cambios «no deben invalidar las ya enviadas». ADR-G-18 (Propuesto) sigue sin decidir cuál manda.
  - En la salud: de 34 a 42 consultas y +93 KB de pico en `7770bef`, todo de US-05. Sin redirección no pasa por la vista semanal: R-1 no interviene (E13).
- **Observaciones de la prueba:** el oráculo es literal y fuerte; el problema es el criterio. ADR-G-18 dice que «US-17 no tiene documento de casos», y hoy existe `docs/tests/us-17-restringir-bloques.md`.
- **Qué hacer:**
  - A.5 (ADR-G-18): pedir la decisión y actualizar en su contexto que US-17 ya tiene documento de casos.
  - A.4 (nuevo): `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90`, `memoria_final_mb:sum_90`, porque 8 de 8 consultas, 93 de 95 KB y 79 de 81 KB son de `7770bef`. Quitar el `Costo explicado:` heredado, que atribuía una parte a R-1.
- **¿Se descarta con certeza?:** La salud, sí. El resultado, no, hasta que se decida ADR-G-18.

#### Caso AC3-003 · Cambio del límite de bloques

- **Salud:** 100.
- **Resultado:** PASSED en 21 commits desde `2aa7fc9`. Antes, `TypeError` (C-4) y «`'1 cambio guardado…' in []`» (C-3).
- **Veredicto:** Sano.
- **Por qué:** 12 consultas en todos los commits; +14 KB en `758fc2d` (96, C-5).
- **Observaciones de la prueba:** ninguna. Con la marca de `758fc2d`, la solicitud anterior conserva `sobre_bloques_por_solicitud=False` aunque el máximo baje; si D-2 se corrige como rechazo, el caso sigue valiendo.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC3-004 · Aplicación a solicitudes nuevas

- **Salud:** 86. Bajo 100: `consultas_db` 67, `consultas_lectura` 65, `memoria_peak_mb` 27. Con los ajustes, 95.
- **Resultado:** PASSED en 21 commits desde `2aa7fc9`. Antes, «`assert 302 == 200`»: la fecha vieja se aceptaba porque el desfase no se guardaba (C-3).
- **Veredicto:** Defecto real (R-2).
- **Por qué:**
  - Consultas: 42 → 43 (`d7a12ff`, en el objetivo) → 45 (`7770bef`) → 46 (`5f55e1f`) → 50 (`758fc2d`).
  - Los +4 de `758fc2d` son lecturas repetidas de `Parametros` en los dos pasos 1 (E11: +3 en el rechazado y +1 en el válido); las duplicadas pasan de 4 a 8.
  - Pico: +146 KB en `7770bef` y +18 KB en `758fc2d`.
- **Observaciones de la prueba:** ninguna. Los dos envíos del paso 1 son la acción bajo prueba, como dice su Nota.
- **Qué hacer:**
  - A.1 (R-2): Observación con estas cifras.
  - A.4: `consultas_db:sum_40`, `consultas_lectura:sum_40`, `memoria_peak_mb:sum_90`, porque solo 3 de 7 consultas son ajenas (`7770bef` +2, `5f55e1f` +1) y 146 de 165 KB son de `7770bef`. Los `sum_90` heredados de consultas bajan.
- **¿Se descarta con certeza?:** Sí.

### AC4: Registro de quién y cuándo cambió cada parámetro

#### Caso AC4-001 · Registro de un cambio

- **Salud:** 100.
- **Resultado:** PASSED en 21 commits desde `2aa7fc9`. Antes, «`assert 0 == 1`» (C-3).
- **Veredicto:** Sano.
- **Por qué:** 13 consultas en todos los commits; +15 KB en `758fc2d` (96, C-5).
- **Observaciones de la prueba:** ninguna. Comprueba valores anterior y nuevo, autor y una ventana de tiempo.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC4-002 · Registro de cambios en la jornada

- **Salud:** 0 (sin PASSED).
- **Resultado:** FAILED desde `dc057b4` (47 commits) con «La pestaña Bloques no registra el bloque agregado ni quién lo agregó». Antes, ERROR (C-4).
- **Veredicto:** Defecto real (D-3).
- **Por qué:** desde `2aa7fc9` el alta entra y avisa, y la aserción sigue fallando: E5 muestra que solo se escribe `agenda_bloque`.
- **Observaciones de la prueba:** busca en todas las tablas de la página, como advierte su Nota; quien implemente el registro acota el oráculo a su contenedor.
- **Qué hacer:** A.1 (D-3): la Observación heredada sigue. A.5 (ADR-04-01): sigue pendiente.
- **¿Se descarta con certeza?:** El hecho, sí. Que sea un defecto de AC4 depende de ADR-04-01.

#### Caso AC4-003 · Varios parámetros en un guardado

- **Salud:** 100.
- **Resultado:** PASSED en 21 commits desde `2aa7fc9`. Antes, «`'3 cambios guardados…' in []`» (C-3).
- **Veredicto:** Sano.
- **Por qué:** 13 consultas en todos los commits, con 3 escrituras; +14 KB en `758fc2d` (96, C-5).
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC4-004 · Guardado inválido o sin cambios

- **Salud:** 99. Bajo 100: `memoria_peak_mb` 98, `memoria_final_mb` 95.
- **Resultado:** PASSED en 21 commits desde `2aa7fc9`. Antes, «`'Corrige lo marcado en rojo…' in []`» (C-3).
- **Veredicto:** Resultado real, costo necesario (C-5).
- **Por qué:** 18 consultas en todos los commits; +14 y +19 KB en `758fc2d` por los dos renders del formulario con el campo nuevo.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** A.4: `Costo explicado:` de la memoria (C-5).
- **¿Se descarta con certeza?:** Sí.

#### Caso AC4-005 · Inmutabilidad del registro

- **Salud:** 100.
- **Resultado:** PASSED en 47 commits desde `dc057b4`.
- **Veredicto:** Sano.
- **Por qué:** 9 consultas en todos los commits; sin saltos de memoria salvo el pico global de C-7, que no entra en la salud.
- **Observaciones de la prueba:** ninguna. Prueba edición, vista y envío del borrado.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC4-006 · Consulta del registro

- **Salud:** 99. Bajo 100: `memoria_peak_mb` 92.
- **Resultado:** PASSED en 21 commits desde `2aa7fc9`. Antes, «`'NoneType' object has no attribute 'primero'`»: sin acceso no había diálogo (C-3).
- **Veredicto:** Resultado real, costo necesario (C-5).
- **Por qué:** 18 consultas en todos los commits; +23 KB en `758fc2d` por el guardado y el `GET` de Reglas con el campo nuevo.
- **Observaciones de la prueba:** ninguna. La fecha se compara con el formato del criterio.
- **Qué hacer:** A.4: `Costo explicado:` de la memoria (C-5).
- **¿Se descarta con certeza?:** Sí.

### AC5: Términos y condiciones editables

#### Caso AC5-001 · Edición de los términos

- **Salud:** 100.
- **Resultado:** PASSED en 21 commits desde `2aa7fc9`. Antes, «`'1 cambio guardado…' in []`» (C-3).
- **Veredicto:** Sano.
- **Por qué:** 13 consultas en todos los commits; +14 KB y +9 KB en `758fc2d` (96 y 99, C-5).
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC5-002 · Texto visible al solicitar

- **Salud:** 89. Bajo 100: `consultas_db` 58, `consultas_lectura` 55, `memoria_peak_mb` 83, `memoria_final_mb` 92. Con los ajustes, 91.
- **Resultado:** PASSED en 21 commits desde `2aa7fc9`. Antes, la región mostraba el texto por defecto porque el guardado no entraba (C-3).
- **Veredicto:** Defecto real (R-2).
- **Por qué:**
  - Consultas: 20 → 24 en `d7a12ff` (en el objetivo) → 25 en `7770bef` → 29 en `758fc2d`.
  - Los +4 de `758fc2d` son 3 lecturas repetidas de `Parametros` y la cuenta de bloques del mes de `marcas` en el `GET` del paso 3 (E11, E12); las duplicadas pasan de 1 a 4.
  - La memoria sube solo en `758fc2d` (+24 KB de pico, +12 KB de memoria final): es propia.
- **Observaciones de la prueba:** ninguna. La región se busca por su `aria-label` y se compara el texto exacto.
- **Qué hacer:**
  - A.1 (R-2): la misma Observación que AC3-004, con sus cifras (25 → 29 consultas, de 1 a 4 duplicadas en `758fc2d`).
  - A.4: `consultas_db:sum_20`, `consultas_lectura:sum_20`, porque 1 de 5 consultas es de `7770bef`. Los `sum_90` heredados bajan porque `d7a12ff` ya está en el objetivo.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC5-003 · Formato y caracteres especiales

- **Salud:** 89. Bajo 100: `consultas_db` 58, `consultas_lectura` 55, `memoria_peak_mb` 83, `memoria_final_mb` 93. Con los ajustes, 91.
- **Resultado:** PASSED en 21 commits desde `2aa7fc9`. Antes, «`'La sala de g...' == 'Primera líne...'`» (C-3).
- **Veredicto:** Defecto real (R-2).
- **Por qué:**
  - La misma Ejecución que AC5-002 (guardar y leer el paso 3), con otro texto, y la misma serie: 20 → 24 → 25 → 29.
  - La memoria final sube +11 KB en `758fc2d`, 1 KB menos que en AC5-002.
- **Observaciones de la prueba:** busca el `<script>` escapado en todo el HTML y no en la región. Es aceptable porque también comprueba que la región no tiene `<script>`.
- **Qué hacer:**
  - A.1 (R-2): Observación con sus cifras.
  - A.4: `consultas_db:sum_20`, `consultas_lectura:sum_20`, por el mismo reparto que AC5-002.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC5-004 · Términos vacíos

- **Salud:** 0 (sin PASSED).
- **Resultado:** FAILED en los 66 commits: ERROR hasta `fb76168`, «`'Corrige lo marcado en rojo…' in []`» de `dc057b4` a `e61af05` (C-3) y, desde `2aa7fc9`, 21 commits con «Se guardaron términos vacíos».
- **Veredicto:** Defecto real (D-1).
- **Por qué:** desde que el administrador entra al panel, falla siempre la misma aserción del oráculo; E1 lo reproduce.
- **Observaciones de la prueba:**
  - Como el primer guardado vacía los términos, el segundo (`"   "`) parte de un texto vacío y responde «No había nada que cambiar»: hoy no prueba los espacios frente a un texto vigente.
  - Con la corrección de D-1 el primero se rechaza y el segundo vuelve a partir del texto vigente, así que no hace falta cambiar el caso.
- **Qué hacer:** A.1 (D-1): actualizar la Observación con el impacto nuevo.
- **¿Se descarta con certeza?:** Sí.

### AC6: Otros parámetros configurables

#### Caso AC6-001 · Tope de reservas por usuario

- **Salud:** 0. Excluido tras el consumo: `S/IMPL`.
- **Resultado:** SKIPPED en los 66 commits, por `decision_pendiente`, sin ningún FAILED.
- **Veredicto:** No implementado.
- **Por qué:** no existe un tope de solicitudes distinto de `tope_mensual`. Depende de ADR-04-02 y ADR-G-06, ambos propuestos.
- **Observaciones de la prueba:** ninguna; la Nota sigue siendo cierta.
- **Qué hacer:** `sin_implementacion`.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC6-002 · Duración mínima de una reserva

- **Salud:** 0. Excluido tras el consumo: `S/IMPL`.
- **Resultado:** SKIPPED en los 66 commits, sin ningún FAILED.
- **Veredicto:** No implementado.
- **Por qué:** `ParametrosForm` no tiene ningún campo de duración (E10); candidato sin decidir de ADR-G-06.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** `sin_implementacion`.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC6-003 · Periodicidad de resolución

- **Salud:** 0. Excluido tras el consumo: `S/IMPL`.
- **Resultado:** SKIPPED en los 66 commits, sin ningún FAILED.
- **Veredicto:** No implementado.
- **Por qué:** no hay un parámetro de periodicidad entre los 12 de Reglas (E10); candidato de ADR-G-06.
- **Observaciones de la prueba:** ninguna. La «Anticipación máxima» de `758fc2d` es otro parámetro que AC6 no lista (C-6, A.5 en ADR-G-06).
- **Qué hacer:** `sin_implementacion`.
- **¿Se descarta con certeza?:** Sí.

### AC7: Límite de bloques por oficina y por persona

#### Caso AC7-001 · Límite de bloques por persona

- **Salud:** 0 (sin PASSED). Queda en la salud con 0 tras el consumo.
- **Resultado:** ERROR hasta `fb76168`, FAILED con `TypeError` de `Solicitud` en el Setup de `dc057b4` a `b7b9a84` (anacronismo, C-4) y SKIPPED «Pendiente de implementación» desde `78208b6`.
- **Veredicto:** Posible FP del resultado.
- **Por qué:** el SKIPPED dice que la funcionalidad no existe, pero `758fc2d` la implementó. E3: la segunda solicitud del mes con tope 1 se registra, queda `PENDIENTE` con `sobre_tope_mensual=True`, el paso 3 lo avisa y el validador ve «Supera el tope mensual». Lo que el `.md` pide ya se cumple y ningún test lo mide.
- **Observaciones de la prueba:** falso negativo. La Nota heredada «Pendiente de implementación» ya no es cierta.
- **Qué hacer:** A.2: implementar el caso como dice C-6 y quitar la Nota. No lleva `sin_implementacion`, porque la funcionalidad existe, ni ajuste: su 0 de este ciclo queda (A.2 no se descuenta).
- **¿Se descarta con certeza?:** Sí, con el caso implementado.

#### Caso AC7-002 · Límite de bloques por oficina

- **Salud:** 0. Excluido tras el consumo: `S/IMPL`.
- **Resultado:** ERROR hasta `fb76168` y SKIPPED desde `dc057b4` (47 commits), sin ningún FAILED.
- **Veredicto:** No implementado.
- **Por qué:** `marcas` cuenta solo los bloques del solicitante y `personas/models.py` (`Area`) no tiene un límite. La Nota sigue siendo cierta.
- **Observaciones de la prueba:** el Setup no configura el límite del área («Límite mensual de `1` bloque configurado para `"Decanatura"`» no tiene código debajo); lo escribe quien implemente.
- **Qué hacer:** `sin_implementacion`.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC7-003 · Límite de bloques por solicitud

- **Salud:** 0 (sin PASSED).
- **Resultado:** FAILED desde `dc057b4` en 47 commits con «El paso 1 aceptó 3 bloques con un máximo de 2 (respuesta 302)». Antes, ERROR (C-4).
- **Veredicto:** Defecto real (D-2).
- **Por qué:** el Setup fija el máximo sin pasar por el panel, así que el tramo no depende de C-3. El parámetro existe desde `812240f`, y el asistente nunca lo rechazó; desde `758fc2d` lo marca (E2).
- **Observaciones de la prueba:** solo prueba el paso 1. Cuando se corrija D-2 conviene comprobar también que `guardar_solicitud_completa` rechaza la selección, que el criterio pide «aunque se manipule el formulario».
- **Qué hacer:** A.1 (D-2): actualizar la Observación. A.5 (ADR-G-04).
- **¿Se descarta con certeza?:** Sí.

---

## 7. Salud global recalculada

| Escenario | Tests | Salud global |
| --- | --- | --- |
| Informe de la herramienta (sin correcciones, qa-2, 2.2) | 31 | 65 |
| Reproducción M1 | 31 | 65,1 (igual, por redondeo) |
| Previsión tras el consumo: `sin_implementacion` en AC6-001, AC6-002, AC6-003 y AC7-002, ajustes de C-1 a C-3 en 9 tests, defectos en 0 | 27 | **78,4** |
| Además, sin el 0 de AC7-001, `skip` desactualizado (C-6) | 26 | **81,5** |

Tests que siguen bajo 100 en el último escenario:

| Test | Salud | Causa restante |
| --- | --- | --- |
| AC1-005 | 0 | D-4 |
| AC4-002 | 0 | D-3 |
| AC5-004 | 0 | D-1 |
| AC7-003 | 0 | D-2 |
| AC1-001 | 82 | R-1 y R-2; memoria final de `7770bef` sin reparto (C-1) |
| AC1-003 | 83 | R-1; memoria final de `7770bef` sin reparto (C-1) |
| AC1-002 | 90 | R-1 y R-2; tiempo de `7770bef` sin ajustar |
| AC5-002 | 91 | R-2 y memoria de `758fc2d` |
| AC5-003 | 91 | R-2 y memoria de `758fc2d` |
| AC3-004 | 95 | R-2 |
| AC1-004 | 97 | R-2 |
| AC1-007 | 97 | Restos de N con tope 90 (C-3) |
| AC3-002 | 98 | Restos de N con tope 90 (C-1) |
| AC1-006 | 98 | C-5 (V) |
| AC2-002 | 98 | C-5 (V) |
| AC4-004 | 99 | C-5 (V) |
| AC4-006 | 99 | C-5 (V) |

Con R-1 y R-2 corregidos, la previsión es que AC1-001 a AC1-004, AC3-004, AC5-002 y AC5-003 queden entre 95 y 100 en el ciclo siguiente.

**Lo que esto dice de la herramienta.**

- B: el pico global de +1,8 MB de `561bba1` a `725d165` en 19 tests de US-04 es evidencia para P-1. No cambia ningún puntaje, porque la mediana lo ignora, pero un test de control lo habría marcado como global (C-7).
- B: para P-2, en los flujos del panel la memoria final medida por el runner (PostgreSQL) es un orden de magnitud mayor que la reproducida con SQLite, mientras el pico coincide (E13). Hasta saber qué retiene la Ejecución en el runner, los ajustes de memoria final de esos tests no se pueden calcular con certeza.

---

## 8. Recomendaciones ordenadas

| N.º | Qué | Dónde | Resuelve | Destino | Prioridad |
| --- | --- | --- | --- | --- | --- |
| 1 | Rechazar los términos vacíos en el panel | `configuracion/forms.py` | D-1, AC5-004 | A.1 | Alta |
| 2 | Rechazar en el servidor la solicitud sobre el máximo por solicitud y quitar esa marca | `solicitudes/views.py`, `solicitudes/services.py`, `configuracion/forms.py` | D-2, AC7-003 | A.1 | Alta |
| 3 | Confirmar ADR-G-04 frente a lo que implementó `758fc2d` | `docs/adr/adr-general.md` | D-2 | A.5 | Alta |
| 4 | Implementar AC7-001 y quitar su Nota «Pendiente de implementación» | `.md` y `.py` de US-04 | AC7-001, C-6 | A.2 | Alta |
| 5 | Etiquetas `sin_implementacion` en AC6-001, AC6-002, AC6-003 y AC7-002 | `.md` de US-04 | Salud global | `sin_implementacion` | Alta |
| 6 | Registrar los cambios de la jornada | `agenda/views.py` | D-3, AC4-002 | A.1 | Media |
| 7 | Decidir ADR-04-01 y ADR-G-18 (en su contexto, US-17 ya tiene documento de casos) | `docs/adr/` | AC4-002, AC3-002 | A.5 | Media |
| 8 | Contar el plazo en días hábiles (con US-03) | `solicitudes/services.py` | D-4, AC1-005 | A.1 | Media |
| 9 | Ajustes y Notas de C-1 a C-3: AC1-001, AC1-002, AC1-003, AC1-004, AC1-007, AC3-002, AC3-004, AC5-002 y AC5-003 | `.md` de US-04 | Salud | A.4 | Media |
| 10 | Cubrir `meses_anticipacion` en AC2-001, AC2-002 y AC1-006 | `.md` y `.py` de US-04 | C-6 | A.2 | Media |
| 11 | Decidir si la «Anticipación máxima» entra a AC1 o a AC6 | ADR-G-06 | C-6 | A.5 | Baja |
| 12 | Leer `Parametros` una vez por petición del asistente | `solicitudes/wizard.py`, `solicitudes/services.py`, `agenda/models.py` | R-2 (AC3-004, AC5-002, AC5-003) | A.1 | Baja |
| 13 | Leer la plantilla semanal una vez por render | `agenda/views.py`, `agenda/models.py` | R-1, AC1-001 | A.1 | Baja |
| 14 | Impedir que `Parametros(...).save()` pise la vigente, y ajustar AC2-004 | `configuracion/models.py` | D-5, AC2-004 | A.1 | Baja |
| 15 | `Costo explicado:` de la memoria por el campo nuevo | AC1-006, AC2-002, AC4-004, AC4-006 | C-5 | A.4 | Baja |
| 16 | Evidencia para P-1 y P-2 | `../qa-metricas/docs/pendientes-calculo-de-salud.md` | C-7, memoria final | B | Baja |
| 17 | Revisar `RUTAS_DEFECTO` tras el cambio de nombre de la carpeta y el cambio ajeno en `us-10` | `../qa-metricas/config.json`; `docs/tests/` | C-8 | Operativo | Baja |

---

## 9. Referencias

- Ciclo QA:
  - `docs/tests/qa-1-escribir-casos-de-prueba.md`, 6.3, 7.2, 7.3 y 8.4 a 8.6 (criterios de revisión de las pruebas);
  - `docs/tests/qa-2-medir-y-generar-el-informe.md`, 1.2 (runner con las pruebas de la rama), 2.2 (etiquetas quitadas), 5.3 (etiquetas), 5.5 (patrones) y 5.6 (cálculo de salud);
  - `docs/tests/qa-3-escribir-el-informe-de-conclusiones.md`, secciones 6 a 11;
  - `docs/tests/qa-5-trabajo-entre-ciclos.md`, 5.1 a 5.4 (prioridades, Observación QA y Notas).
- Decisiones de US-04 (`docs/adr/adr-us-04-panel-de-administrador.md`):
  - ADR-04-01: registro de la jornada (AC4-002);
  - ADR-04-02: tope de reservas frente al tope mensual (AC6-001, AC7-001).
- Decisiones generales (`docs/adr/adr-general.md`):
  - ADR-G-04: rechazo o marca (AC7-001, AC7-003);
  - ADR-G-06: otros parámetros (AC6, `meses_anticipacion`);
  - ADR-G-07: límites por oficina y persona (AC7);
  - ADR-G-08: términos vacíos (AC5-004);
  - ADR-G-09: plazo configurable (AC1-005);
  - ADR-G-16: bloqueo (AC2-002);
  - ADR-G-18: jornada frente a solicitudes enviadas (AC3-002).
- Decisión de US-03: ADR-03-01, días hábiles (AC1-005).
- Commits de `main` citados:
  - `e940d8f`, `53e9928` (#2), `f357707` (#3), `02652a7` (#4), `236d796` (#6), `812240f` (#7), `fb76168` (#22);
  - `dc057b4` (#23), `b7b9a84` (#25), `78208b6` (#27), `124ae67` (#28), `8d11c4c` (#43), `da01bef` (#44), `e61af05` (#49);
  - `2aa7fc9` (#51), `561bba1` (#53), `d7a12ff` (#54), `72ac1e6` (#50), `725d165` (#56), `9d2b77c` (#57), `fe9d8f1` (#58);
  - `eed76db` (#64), `7770bef` (#65), `d9c19fc` (#66), `5f55e1f` (#68), `758fc2d` (#69), `de79529` (#70).
- Herramienta:
  - `../qa-metricas/src/domain.js`: `analyze`, `scoreMetric`, `toleranciaRuido`, `minimoEspecialDe`, `limiteCeroDe`, `puntajeEvolutivo`, `escalonPersistenteDe`, `aplicarAjusteSaludAPuntaje`, `aplicarAlcanceMetricas`;
  - `../qa-metricas/config.json`;
  - `../qa-metricas/docs/pendientes-calculo-de-salud.md`, P-1 y P-2.
