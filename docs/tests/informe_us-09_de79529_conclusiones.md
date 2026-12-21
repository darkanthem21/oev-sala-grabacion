# Conclusiones del cruce: informe US-09 (de79529) frente a casos y pruebas

| Dato | Valor |
| --- | --- |
| Fecha del análisis | 2026-12-21 |
| Rama | `fix/casos-prueba` (sobre `main` en `de79529`) |
| Informe analizado | `docs/tests/informe_us-09_de79529.md` (18 tests, 66 commits, salud global 99/100, 0 excluidos por etiqueta) |
| Datos crudos | `docs/tests/1-us-09.csv` (5053 líneas con la cabecera, 5052 filas, 20 columnas) |
| Casos documentados | `docs/tests/us-09-historial-de-solicitudes-para-el-solicitante.md` |
| Implementación de las pruebas | `src/solicitudes/tests/test_historial_de_solicitudes.py` |
| Código revisado (solo lectura) | `src/solicitudes/views.py` (`_contexto_historial`, `mis_solicitudes`, `retirar`, `bloques_dia`); `src/solicitudes/services.py` (`retirar_solicitud`); `src/solicitudes/models.py` (`SolicitudQuerySet`: `de`, `proximas`, `anteriores`, `por_confirmar`, `con_detalle`; `estado_clave`, `puede_retirarse`, `cancelar_cuenta_inasistencia`); `src/solicitudes/wizard.py` (`obtener_limites_reserva`); `src/solicitudes/templates/solicitudes/_tabla_historial.html`, `mis_solicitudes.html`, `_base.html`, `_aviso_confirmar.html`, `_aviso_sancion.html` y `bloques_dia.html`; `src/conftest.py` (fases y conteo de consultas) y `src/utiles_pruebas.py` (`avisos`, `solicitud_directa`, `cliente`) |
| Motor de salud revisado | `../qa-metricas`: `src/domain.js` y `config.json` |
| Heredado del ciclo anterior | 0 Observaciones QA; 0 Notas `Ajuste de salud:`, 0 `Posible falso positivo:`, 0 `Costo explicado:`, 0 `Depende de ADR` |
| Supuestos | (1) Historia US-09; `de79529` es a la vez el nombre del único informe de la herramienta para US-09, su «Último commit», el último commit del CSV y `HEAD` de `main`. La historia no tiene AC4: sus criterios son AC1, AC2, AC3 y AC5. (2) N se calcula sobre la subida de la métrica por encima de su objetivo (la mediana de las PASSED); en memoria solo cuentan los saltos mayores que la tolerancia de 8 KB y en consultas todos (tolerancia 0). (3) Las reproducciones corren en SQLite; P1 dio en los 18 tests la misma mediana de `consultas_db` que el CSV en `de79529`, así que las cifras de consultas de E-n se comparan con el CSV; la memoria y los tiempos no se reproducen en valor absoluto (E6 compara dos variantes en la misma corrida). (4) `78208b6` (PR #27) es el único PR de US-09 en la ventana: todo salto posterior viene de otras historias o de cambios transversales. (5) La lectura repetida de las reservas por confirmar en Mis solicitudes la agregó US-03 (`da01bef`) y ya es R-1 del informe de US-03 (AC2-002); la lectura repetida de `Parametros` en los bloques del día la agregó US-04 (`758fc2d`) y ya es R-2 de los informes de US-02 y de US-04. Aquí son X y no se repiten como Observación QA. (6) R-1 tiene una sola Observación QA, la de AC1-005; los demás casos que cargan el historial pagan el mismo `COUNT` repetido desde su primer PASSED, sin que su salud baje, y conservan su veredicto. (7) `consultas_duplicadas` es una métrica absoluta que la herramienta muestra pero no promedia en la salud del test. (8) El árbol tiene cambios sin confirmar que no son de este pipeline (`docs/adr/`, varios `docs/tests/*.md` e informes de otras historias); se leyeron como están |

Este documento es la única salida del pipeline 3. No modifica el `.md` de la historia, el `.py`, el CSV ni el informe de la herramienta: cada hallazgo lleva su destino y lo aplica el pipeline 4 (`docs/tests/qa-4-consumir-los-informes-de-conclusiones.md`).

## Contenido

1. Cómo leer este informe
2. Resumen
3. Método y pruebas realizadas
4. Causas transversales (C-1 a C-6)
5. Defectos reales (ninguno) y observaciones reales menores (R-1)
6. Análisis test por test
7. Salud global recalculada
8. Recomendaciones ordenadas
9. Referencias

---

## 1. Cómo leer este informe

Cada test se juzga en dos niveles, porque pueden ser falsos por separado:

- **Resultado** (PASSED, FAILED o SKIPPED): ¿el test pasa o falla por la razón que dice probar? Un **falso positivo del resultado** es un test que pasa aunque el criterio no se cumple, o que falla por algo que no es un defecto.
- **Salud** (las métricas del informe): ¿la baja de salud refleja un cambio real del código de US-09? Un **falso positivo de salud** es una métrica baja que no se debe a US-09: un artefacto de la herramienta, código de otra historia medido dentro del test, ruido de medición.

Los veredictos y los destinos son los del pipeline 3 del ciclo QA (`docs/tests/qa-3-escribir-el-informe-de-conclusiones.md`, sección 10). Cada punto de «Qué hacer» empieza con su destino: A.1 Observación QA, A.2 corrección por código, A.3 `posible_falso_positivo`, A.4 Nota y ajuste de salud, A.5 ADR, A.6 informe rezagado, B pendientes de la herramienta.

Las causas que se repiten en muchos tests se explican una vez en la sección 4 (C-n, con su tipo: FP, X, V, documental u operativo) y cada test las cita. Los defectos reales son D-n y las observaciones reales menores R-n (sección 5).

---

## 2. Resumen

1. **Los 18 tests quedan en tres veredictos.** Sano: 12 (AC1-001, AC1-004, AC2-001, AC2-002, AC2-003, AC3-001 a AC3-005, AC5-001 y AC5-003). Resultado real, salud FP: 5 (AC1-002, AC1-003, AC1-006, AC3-006 y AC5-002). Defecto real: 1 (AC1-005, por R-1). Ninguno es Resultado real con costo necesario, No implementado ni Posible FP del resultado.
2. **No hay defectos funcionales; hay un costo evitable de US-09.** R-1 (Baja, AC1-005): desde `78208b6`, cada carga de Mis solicitudes cuenta dos veces las solicitudes de la pestaña abierta, una en el paginador y otra para el número de la pestaña. E1 lo reproduce en `de79529`: «Próximas» hace 11 consultas y el `SELECT COUNT(*) … fecha >= '2027-03-10'` aparece dos veces; «Anteriores», 10 con el `COUNT … fecha < '2027-03-10'` dos veces. La salud no lo muestra porque está en el objetivo desde el primer PASSED.
3. **La salud baja por código de otras historias, no por una regresión de US-09.** Los cinco tests bajo 100 que no son R-1 bajan por memoria que traen el aviso de sanción de US-10 (`2865189`, +17 a +32 KB), la franja de reservas por confirmar de US-03 (`da01bef`, +20 a +45 KB), la identidad visual (`e61af05`, +11 a +38 KB) y los avisos flotantes (`09db5d1`, +9 a +18 KB), un escalón que la mediana todavía no absorbe (C-2). AC3-006 (89) además abre los bloques del día de US-02 en su Ejecución: +1 consulta y +62,6 KB con los bloques por área de US-05 (`7770bef`) y +1 consulta repetida con las marcas de tope de US-04 (`758fc2d`). Las consultas de esas historias en el historial (+1 en `2865189`, +2 en `da01bef` por carga de «Próximas») ya están dentro del objetivo.
4. **La salud global es 99 en la herramienta, 98,89 en la reproducción M1 y 99,94 prevista tras el consumo.** M1 reproduce los 18 tests sin diferencias. Sin las métricas de memoria queda en 99,72; además sin las dos consultas ajenas de AC3-006, en 100,00. Tras el consumo solo AC3-006 queda en 99, por el tope de 90 de los ajustes.
5. **No hay posibles falsos positivos del resultado.** Los oráculos comparan literales del criterio y de `docs/uso.md` fila por fila, y P1 pasa los 18 tests tres veces. Dos correcciones por código (A.2): AC3-006 tiene un control que depende de un literal de US-02 y le hizo perder 26 commits de medición (C-1), y ningún caso prueba el retiro con htmx, que es el camino del botón «Retirar» en la interfaz (E3).
6. **No hay nada heredado.** El `.md` no tiene Observaciones QA, ni Notas del QA, ni etiquetas del campo 8: las Notas son el contexto del autor. Sí quedó desactualizado ADR-G-21, que dice que US-09 no tiene documento de casos y no nombra a AC5-003 (C-5).
7. **Sin riesgos operativos de la medición.** El CSV no tiene filas ajenas a la primera línea de `main` (script 12.3: 0 de 5052). La huella de 71 archivos se verifica al cerrar (C-6).

---

## 3. Método y pruebas realizadas

| N.º | Prueba | Resultado |
| --- | --- | --- |
| M1 | Reimplementación en Python del motor de `../qa-metricas` (`src/domain.js` y `config.json`: filas propias frente a muestras copiadas, mínimo en tiempos y mediana en lo demás, objetivo por mediana o mínimo especial con persistencia 2, tolerancia, límite cero con `ESCALA_RELATIVA`, puntaje, ajustes y promedio), sobre los 66 commits de la primera línea de `main` | 18 de 18 saludes iguales al informe. Global 98,89, que el informe muestra como 99. El `.md` no trae etiquetas del campo 8, así que no hay exclusiones. Bajo 100: AC1-002 98, AC1-003 99, AC1-005 99, AC1-006 97, AC3-006 89 y AC5-002 98. Con la reimplementación se calcularon los N y la sección 7 |
| M2 | Serie por commit de cada métrica (12.1, sin las muestras copiadas) y clasificación de cada salto con `git show --stat` | Consultas por carga del historial: −2 en la primera carga de «Próximas» y −1 en las siguientes en `73fdaab` (#29, US-03: quita `Parametros.cargar()` de `_contexto_historial`, una lectura y la escritura del primer uso), +1 en `2865189` (#42, US-10: `sancion_vigente` del aviso de sanción) y +2 en «Próximas» y +1 en «Anteriores» en `da01bef` (#44, US-03: la franja y la segunda lectura de `por_confirmar`). Todos X y absorbidos por la mediana (las consultas dan 100 en 17 tests). En AC3-006, +1 en `7770bef` (#65, US-05) y +1 en `758fc2d` (#69, US-04), X sin absorber. Memoria: −14 a −21 KB en `73fdaab`; +9 a +18 KB en `09db5d1` (#34); +17 a +32 KB en `2865189`; +20 a +45 KB en `da01bef`; +11 a +38 KB en `e61af05` (#49); +10 KB en `9d2b77c` (#57, AC1-006); +62,6 KB en `7770bef` (AC3-006). Pico transitorio de +1,8 a +1,9 MB en `0190b2b` (#55) y `725d165` (#56), en 12 tests, que vuelve en `9d2b77c` (C-3). Ningún salto viene de `78208b6`, el único PR de US-09 |
| M3 | Tramos de resultado por commit con su mensaje de error (12.2) | ERROR en los 16 primeros commits (`e940d8f` a `aacc396`): `ImportError: No module named 'oev.settings'` en `e940d8f` y `f357707`, error de colección del módulo en los demás. FAILED de `f6ba198` (#19) a `b7b9a84` en los 18: `TypeError: Solicitud() got unexpected keyword arguments: 'fecha'`. Primer PASSED: `78208b6` (#27) en AC1-001, AC1-002, AC1-003, AC1-005, AC1-006, AC3-004, AC3-005 y AC5-002 (44 commits); `124ae67` (#28, US-07) en AC2-001 a AC2-003 y AC5-001 (43); `09db5d1` (#34) en AC3-001 a AC3-003 (38); `da01bef` (#44, US-03) en AC1-004 y AC5-003 (27); `d7a12ff` (#54, US-02) en AC3-006 (18). Ningún test vuelve a fallar después de su primer PASSED. No hay fallos persistentes del oráculo (C-1) |
| M4 | Ruido de memoria sobre código idéntico: 240 pares de fila propia frente a muestra copiada del commit anterior sin cambios en el código del test | `memoria_peak_mb`: mediana 0,35 KB, p90 1,09, máximo 2,59. `memoria_final_mb`: mediana 0,38 KB, p90 1,23, máximo 2,59. Ningún par supera 8 KB: se descarta la hipótesis «ruido de memoria sobre el piso». Los saltos de M2 son mayores que el ruido |
| M5 | Lectura completa de los 18 casos del `.md`, las 18 funciones del `.py` y el código de `main` que ejercitan | Correspondencia paso a comentario: 18 casos, 0 problemas. Fases bien ubicadas: Setup crea los datos por la vía del sistema (el panel del validador para aceptar y rechazar), Ejecución es la petición y el parseo de su respuesta (qa-2, 5.2; `docs/pruebas.md`), Verificación no hace peticiones. El reloj se fija en `django.utils.timezone.now` (2027-03-10 15:00; 22:30 en AC5-002) y el código de la vista usa `timezone.localdate()`: no hay dependencia de la fecha de ejecución. `retirar_solicitud` es un `UPDATE` condicional (dueño y estado en revisión), sin carrera. El `src/` de la rama es el de `de79529`: solo difieren las pruebas, `src/conftest.py`, `src/utiles_pruebas.py` y un README |
| E1 | Script Django en `de79529`: consultas de `GET /solicitar/mis-solicitudes/` en «Próximas», «Anteriores» y `vista=xyz`, sin reservas por confirmar | «Próximas»: 11 consultas, 2 repetidas: el `SELECT COUNT(*) AS "__count" FROM "solicitudes_solicitud" WHERE (solicitante_id = 1 AND fecha >= '2027-03-10')` del paginador y de `total_proximas` (R-1), y el `SELECT` de `por_confirmar` de `_aviso_confirmar.html` y `_tabla_historial.html` (X, R-1 de US-03). «Anteriores»: 10 consultas, 1 repetida, el `COUNT … fecha < '2027-03-10'`. `vista=xyz`: igual que «Próximas» |
| E2 | Consultas de la Ejecución de AC3-006 por partes, en `de79529`, y en `eed76db`, `7770bef`, `5f55e1f` y `758fc2d` | En `de79529`: 24 = `POST` de retiro 4 (3 de sesión y el `UPDATE`) + historial de la redirección 11 (2 repetidas) + bloques del día 9 (`Parametros` dos veces). Por commit: 22 en `eed76db`, 23 en `7770bef` (las áreas de las personas y de la agenda, prefetch de los bloques por área), 23 en `5f55e1f`, 24 en `758fc2d` (segunda lectura de `Parametros` en `obtener_limites_reserva`). Coincide con el CSV |
| E3 | Retiro con la cabecera `HX-Request` (el `hx-post` del botón «Retirar») y pestaña «Anteriores» con htmx, en `de79529` | Retiro: `200` con la tabla sola (sin `<html>`), `#A` «Retirada», `#B` «En revisión por la Oficina» y el aviso «Retiraste la solicitud #4. Su horario queda libre.» fuera de banda (`hx-swap-oob`). Pestaña: `200`, tabla sola, `Vary: HX-Request, Cookie`. Funciona; ningún caso lo prueba |
| E4 | «Próximas» con una reserva aceptada con el recordatorio enviado | 11 consultas, 2 repetidas, las mismas de E1: la lectura repetida de `por_confirmar` ocurre haya o no reservas por confirmar. La franja aparece y la nota «Confirma tu asistencia» no |
| E5 | Bloque de 08:10 del lunes 2027-04-05 en el paso 1, antes y después de retirar la solicitud, en `78208b6`, `561bba1` y `de79529` | En `78208b6` y `561bba1`: antes «Ya solicitaste este bloque · Pendiente» con la casilla deshabilitada; después «Disponible», «Seleccionado» y la casilla habilitada. En `de79529`: antes «Respuesta pendiente» y «Solo tú lo has solicitado», deshabilitada; después «Disponible» y «Nadie lo ha solicitado aún», habilitada. El retiro libera el bloque desde `78208b6`; AC3-006 falla hasta `561bba1` solo por el literal del control |
| E6 | Memoria del `GET` del historial medida como `src/conftest.py` (`tracemalloc` alrededor de la fase), solo la petición frente a la petición y `_filas`, 3 corridas, en `29a9106` y `de79529` | `29a9106`: solo el `GET`, pico ~132 KB y final ~69 KB; con el parseo, ~166 y ~134 KB (HTML de 8743 bytes). `de79529`: ~143 y ~75 KB; con el parseo, ~181 y ~147 KB (HTML de 9471 bytes). El parseo propio del test suma ~35 a 40 KB al pico y ~65 a 73 KB al final, y crece con el HTML que agregan otras historias (C-4) |
| P1 | `pytest -m us09` tres veces en la copia, con SQLite y por turnos | Las tres: 18 passed (9,8 s, 8,0 s y 7,7 s). Coincide con la última columna del informe, y la mediana de `consultas_db` de cada test es la del CSV en `de79529` |

**Límites del método.**

- Las reproducciones corren en SQLite. Las consultas coinciden con el CSV (P1), pero los tiempos y la memoria absoluta no: E6 sirve para comparar las dos variantes dentro de la misma corrida, no para reproducir los KB del CSV.
- Las correcciones de R-1 (y la de la lectura repetida de US-03) no se midieron en una copia: el ahorro de 1 consulta por carga sale de E1, donde las dos consultas son idénticas.
- La causa del pico transitorio de C-3 no se identificó; aparece también en AC3-005, que no dibuja el historial.
- E3 prueba el retiro con htmx desde el servidor; lo que hace el navegador con la respuesta (reemplazo de la tabla, aviso flotante) no se prueba con pytest (ADR-G-13).

---

## 4. Causas transversales

### C-1. Anacronismo y cambios de formato de otras historias (FP)

**Qué pasa.** Las pruebas actuales usan campos, rutas y pantallas que llegaron después del PR de US-09, así que en los commits anteriores fallan por anacronismo. Solo cuentan las PASSED, así que no rebajan la salud, pero acortan la ventana de algunos tests. En tres tramos el fallo no es de modelo sino de formato de otra historia.

**Tests afectados.** Los 18 en los primeros 22 commits; AC2-001 a AC2-003 y AC5-001 hasta `78208b6`; AC3-001 a AC3-003 hasta `9e699cd`; AC1-004 y AC5-003 hasta `8d11c4c`; AC3-006 hasta `561bba1`.

**Evidencia.** M3. Los 16 primeros commits no coleccionan el módulo y de `f6ba198` a `b7b9a84` `Solicitud` no tiene `fecha`. AC2-001 a AC2-003 y AC5-001 necesitan `resolver_solicitud` y `motivo_resolucion`/`resuelta_en` de `124ae67` (US-07). AC1-004 y AC5-003 crean reservas con `recordatorio_enviado_en` y `cancelada_en`, de `da01bef` (US-03). AC3-001 a AC3-003 fallan de `78208b6` a `9e699cd` con `assert 'Retiraste la solicitud #1. Su horario queda libre.' in []`: el mensaje existía, pero se dibujaba como `<div class="aviso">` dentro de la tabla, y `avisos()` de `src/utiles_pruebas.py` busca el aviso flotante, que llega con `09db5d1`; AC3-002 además usa `confirmar_solicitud` (`73fdaab`, US-03) y AC3-003 rechaza por el panel de US-07. AC3-006 falla de `78208b6` a `561bba1` con `assert 'Respuesta pendiente' in ['Ya solicitaste este bloque · Pendiente']`: es el literal de la insignia de US-02, que cambia con `d7a12ff`; el retiro ya liberaba el bloque (E5).

**Cómo comprobarlo.** Script 12.2 sobre cada test; `git show 78208b6:src/solicitudes/templates/solicitudes/_tabla_historial.html` para el aviso dentro de la tabla; E5.

**Destino.** Nada para los anacronismos de modelo y rutas: el criterio exige esos campos y pantallas, y las ventanas de 27 a 44 commits bastan. Nada para el formato del aviso: `avisos()` es común a todas las historias y la ventana de AC3-001 a AC3-003 es de 38 commits. A.2 en AC3-006, con el control que no depende del literal de US-02 (sección 6).

### C-2. Código de otras historias dentro de la Ejecución (X)

**Qué pasa.** La acción bajo prueba de casi todos los tests es cargar Mis solicitudes, una página de `_base.html` que incluye el aviso de sanción (US-10) y la franja de reservas por confirmar (US-03), con los estilos de la identidad visual y los avisos flotantes. Cargarla es la acción bajo prueba, así que no se puede mover de fase. Las consultas de esas historias ya están en el objetivo, pero la memoria tiene un escalón reciente y persistente que la mediana todavía no absorbe. AC3-006, además, abre los bloques del día de US-02 para comprobar que el bloque quedó libre, y esa pantalla se encareció con US-05 y US-04.

**Tests afectados.** Memoria: AC1-002 (98), AC1-003 (99), AC1-005 (99), AC1-006 (97) y AC5-002 (98). Consultas y memoria: AC3-006 (89). Las consultas de esas historias están en 17 tests, todos salvo AC3-005: en AC3-006 sin absorber y en los demás dentro del objetivo.

**Evidencia.** Subidas sobre el objetivo, con los saltos que las explican (M1, M2, E1, E2):

| Test | Métrica | Último / objetivo | Subida | Saltos ajenos mayores que la tolerancia | Parte ajena | N |
| --- | --- | --- | --- | --- | --- | --- |
| AC1-002 | `memoria_peak_mb` | 0,4660 / 0,4473 | +19,2 KB | `09db5d1` +10,3, `2865189` +22,5, `da01bef` +28,1, `e61af05` +21,9 KB | toda | 90 |
| AC1-002 | `memoria_final_mb` | 0,4385 / 0,4212 | +17,8 KB | `09db5d1` +9,6, `2865189` +22,2, `da01bef` +27,3, `e61af05` +21,2 KB | toda | 90 |
| AC1-003 | `memoria_peak_mb` | 0,2862 / 0,2755 | +10,9 KB | `da01bef` +27,4 KB | toda | 90 |
| AC1-003 | `memoria_final_mb` | 0,2553 / 0,2437 | +11,9 KB | `da01bef` +21,4, `e61af05` +11,1 KB | toda | 90 |
| AC1-005 | `memoria_peak_mb` | 0,8262 / 0,8083 | +18,3 KB | `09db5d1` +11,2, `2865189` +23,5, `da01bef` +28,2, `e61af05` +19,5 KB | toda | 90 |
| AC1-005 | `memoria_final_mb` | 0,4588 / 0,4501 | +8,8 KB | `2865189` +22,1, `da01bef` +30,0, `e61af05` +11,1 KB | toda | 90 |
| AC1-006 | `memoria_peak_mb` | 0,7414 / 0,7073 | +34,8 KB | `09db5d1` +17,9, `2865189` +31,9, `da01bef` +44,7, `e61af05` +38,2, `9d2b77c` +10,2 KB | toda | 90 |
| AC1-006 | `memoria_final_mb` | 0,7092 / 0,6764 | +33,5 KB | `09db5d1` +17,3, `2865189` +31,4, `da01bef` +43,3, `e61af05` +37,8, `9d2b77c` +9,6 KB | toda | 90 |
| AC5-002 | `memoria_peak_mb` | 0,4776 / 0,4591 | +18,9 KB | `09db5d1` +9,7, `2865189` +22,0, `da01bef` +30,9, `e61af05` +21,4 KB | toda | 90 |
| AC5-002 | `memoria_final_mb` | 0,4502 / 0,4331 | +17,4 KB | `09db5d1` +9,1, `2865189` +21,8, `da01bef` +30,3, `e61af05` +20,8 KB | toda | 90 |
| AC3-006 | `consultas_db` | 24 / 22 | +2 | `7770bef` +1, `758fc2d` +1 | 2 de 2 | 90 |
| AC3-006 | `consultas_lectura` | 23 / 21 | +2 | los mismos | 2 de 2 | 90 |
| AC3-006 | `memoria_peak_mb` | 0,4005 / 0,3350 | +67,1 KB | `7770bef` +62,6 KB | 93 % | 90 |

El único salto propio posible sería de `78208b6`, que es el primer PASSED. `73fdaab` (US-03) bajó de 14 a 21 KB la memoria y 1 o 2 consultas por carga de «Próximas», y también es ajeno; por eso la suma de los saltos positivos supera la subida sobre el objetivo y la parte ajena es toda. `2865189` toca `_base.html` y `_aviso_sancion.html`; `da01bef`, `_aviso_confirmar.html` y la línea 31 de `_tabla_historial.html`; `e61af05` y `09db5d1`, estilos y avisos de todo el sitio; `9d2b77c`, la configuración de producción (whitenoise). `7770bef` (bloques por área) y `758fc2d` (marcas de tope) tocan `bloques_dia` y `obtener_limites_reserva`, no el historial. La lectura repetida de `por_confirmar` (E1, E4) y la de `Parametros` (E2) son costos evitables de esas historias, ya informados como R-1 de US-03 y R-2 de US-02 y de US-04. Puntajes sin y con ajuste en la sección 6.

**Cómo comprobarlo.** Script 12.1 para cada test y métrica; `git diff --stat <commit>^1 <commit> -- src`; M1 con las etiquetas propuestas; E1, E2 y E4 para las consultas.

**Destino.** A.4 en los 6 tests: Nota `Ajuste de salud:` con los commits y las cifras de la tabla, y las etiquetas `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90` (AC1-002, AC1-003, AC1-005, AC1-006 y AC5-002) y `consultas_db:sum_90`, `consultas_lectura:sum_90` y `memoria_peak_mb:sum_90` (AC3-006). Quitar los ajustes cuando la métrica dé 100 sin ellos, porque la mediana absorbe el escalón con los commits siguientes.

### C-3. Pico transitorio de memoria de +1,8 MB (FP)

**Qué pasa.** En `0190b2b` y `725d165` la memoria pico sube de +1,8 a +1,9 MB en 12 tests y vuelve a su nivel en `9d2b77c`. No cambia ninguna salud: queda fuera de la mediana, solo sube el «Máx. hist.» del informe.

**Tests afectados.** AC1-001, AC1-002, AC1-004, AC1-005, AC1-006, AC2-002, AC2-003, AC3-004, AC3-005, AC5-001, AC5-002 y AC5-003.

**Evidencia.** AC1-001: 0,358 MB en `72ac1e6`, 2,195 en `0190b2b` y en `725d165` (fila propia, 2,193), 0,360 en `9d2b77c`. AC3-005, que no dibuja el historial (un `GET` que responde 405 y un `POST` sin token que responde 403), sube igual: de 0,176 a 2,009 MB. `0190b2b` (auditoría de interfaz) cambia dos líneas de `mis_solicitudes.html`; `725d165` es limpieza del repositorio. US-08 midió el mismo pico en otros commits (`561bba1` y `d7a12ff`, su C-5).

**Cómo comprobarlo.** Serie de `memoria_peak_mb` por commit de `e61af05` a `fe9d8f1` (12.1).

**Destino.** B: evidencia para P-1 (un test de control vacío por commit). El mismo salto, en commits distintos según la historia y en un test que no dibuja la página, apunta al proceso de medición y no al código.

### C-4. El parseo del HTML se mide en la Ejecución (FP)

**Qué pasa.** Cada test lee las filas del historial (`_filas`, con `dom()` de `src/utiles_pruebas.py`) dentro de `fases.ejecucion()`, como piden `docs/pruebas.md` y qa-2 (la Ejecución es la acción y el parseo de su respuesta). El árbol del HTML sigue vivo al cerrar la fase, así que la memoria final del test es, en buena parte, la del parseo, y crece con todo el HTML que otras historias agregan a la página. Esto agranda los escalones de C-2.

**Tests afectados.** Los 17 que leen el historial o los bloques en la Ejecución (todos menos AC3-005); en la salud, los 6 de C-2.

**Evidencia.** E6: el parseo suma ~35 a 40 KB al pico y ~65 a 73 KB a la memoria final de un `GET` del historial; de `29a9106` a `de79529` el HTML crece de 8743 a 9471 bytes y la memoria final del parseo con él.

**Cómo comprobarlo.** E6: medir con `tracemalloc` la petición sola y la petición más `_filas`.

**Destino.** A.5 (ADR general, toca todas las historias): decidir si el parseo de la respuesta sigue en la Ejecución o pasa a la Verificación (qa-1, 7.2, prohíbe peticiones en Verificación, no lecturas del HTML ya recibido). Mientras no se decida, los escalones se tratan con A.4 (C-2).

### C-5. ADR-G-21 desactualizado (documental)

**Qué pasa.** ADR-G-21 (cómo muestra el historial del solicitante una inasistencia, Propuesto) dice en su contexto «US-09 no tiene documento de casos», y en «Casos afectados» solo nombra US-15 AC6-001. Su propuesta deja «las otras dos causas para US-09 cuando tenga casos». US-09 ya las prueba en AC5-003: `#D` (cancelada en su semana) exige la palabra «inasistencia» y `#E` (no confirmada a tiempo) el literal «No confirmada (inasistencia)». El índice de `adr-general.md` ya lista a US-09 entre las historias de ADR-G-21.

**Tests afectados.** AC5-003. AC5-001 cita el ADR en su Nota, pero su oráculo («Confirmada» para una reserva sin check-out) no depende de la decisión.

**Evidencia.** `docs/adr/adr-general.md`, ADR-G-21; Notas y oráculo de AC5-003 en el `.md`; P1 (AC5-003 pasa con el texto actual).

**Cómo comprobarlo.** Leer ADR-G-21 junto al caso AC5-003.

**Destino.** A.5: en ADR-G-21, cambiar el contexto («US-09 prueba las causas de no confirmar a tiempo y de cancelar en la semana en AC5-003: `#E` con el texto actual "No confirmada (inasistencia)" y `#D` solo con la palabra "inasistencia"») y agregar «US-09 AC5-003» a «Casos afectados». En AC5-003, la Nota `Depende de ADR-G-21.` con la frase: «Con la opción 1, `#E` pasa a la etiqueta única; con la opción 2, `#D` exige el texto de su causa.»

### C-6. Operativo

**Qué pasa.** Nada que afecte la medición.

**Tests afectados.** Ninguno.

**Evidencia.** Script 12.3: 5052 filas, 0 con un commit fuera de la primera línea de `main`. 3070 PASSED, 1224 ERROR y 758 FAILED; 240 muestras copiadas, todas marcadas «Muestra copiada de …». La huella `sha256` de los 71 archivos que este pipeline no debe tocar se comprueba al cerrar la sesión.

**Cómo comprobarlo.** Script 12.3 y `sha256sum -c` sobre la huella de la sesión.

**Destino.** Nada.

---

## 5. Defectos reales y observaciones reales menores

No hay defectos reales (D-n): ningún test falla después de su primer PASSED y E3 y E5 confirman los flujos que las pruebas no cubren del todo.

### R-1. El historial cuenta dos veces las solicitudes de la pestaña abierta (Baja). Caso AC1-005

**Qué pasa.** Desde `78208b6` hasta `de79529`, cada carga de Mis solicitudes, con htmx o sin él, ejecuta dos veces el mismo `SELECT COUNT(*)` de la pestaña abierta: en «Próximas», `… WHERE (solicitante_id = 1 AND fecha >= '2027-03-10')`; en «Anteriores», con `fecha < '2027-03-10'`. En AC1-005, que carga dos páginas de «Próximas», son 22 consultas con 4 repetidas, 2 de ellas este `COUNT` (la otra pareja es la de US-03).

**Causa.** `src/solicitudes/views.py`, `_contexto_historial`: `Paginator(solicitudes, SOLICITUDES_POR_PAGINA).get_page(numero_pagina)` cuenta la pestaña activa para validar la página, y `"total_proximas": proximas.count()` y `"total_anteriores": anteriores.count()` la vuelven a contar con el mismo filtro para el número de cada pestaña. `Paginator.count` queda guardado en el paginador, pero el contexto no lo reutiliza.

**Reproducción.** E1: «Próximas» 11 consultas, el `COUNT` de `fecha >= hoy` dos veces; «Anteriores» 10, el de `fecha < hoy` dos veces. P1 da la misma cuenta que el CSV en `de79529`.

**Corrección.** Tomar el total de la pestaña abierta de `pagina.paginator.count` y contar solo la otra (`proximas.count()` si la vista es «Anteriores», `anteriores.count()` si es «Próximas»). Se espera 1 consulta menos por carga: «Próximas» 11 → 10, «Anteriores» 10 → 9, AC1-005 22 → 20.

**Impacto.** Todas las cargas del historial, incluidas la que sigue a un retiro y la que pide htmx al cambiar de pestaña o de página. Lo que se muestra no cambia.

**Destino.** A.1 (Baja), Observación QA en AC1-005, con estos cuatro guiones.

---

## 6. Análisis test por test

### AC1: Listado de mis solicitudes con bloque, fecha y estado

#### Caso AC1-001 · Listado con fecha, bloques y estado

- **Salud:** 100.
- **Resultado:** pasa en 44 de 66 commits, desde `78208b6`; antes, C-1.
- **Veredicto:** Sano.
- **Por qué:** comprueba fecha, bloques y estado de cada fila contra los literales de `docs/uso.md`. Sus consultas fueron 10 en `78208b6`, 8 desde `73fdaab`, 9 desde `2865189` y 11 desde `da01bef`, todas de otras historias y ya en el objetivo; la memoria pico pasó de 325 a 369 KB sin salir de la tolerancia. Paga el `COUNT` repetido de R-1 desde su primer PASSED, sin efecto en la salud.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** sí. M1 reproduce el 100 y P1 el resultado.

#### Caso AC1-002 · Solicitudes de otros solicitantes

- **Salud:** 98 (`memoria_peak_mb` 90, `memoria_final_mb` 91). Con el ajuste, 100 (99 y 99).
- **Resultado:** pasa en 44 de 66 commits, desde `78208b6`; antes, C-1.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** abre «Próximas» y «Anteriores» y comprueba que las solicitudes ajenas no aparecen en ninguna. Las consultas (18 → 21: −2 en `73fdaab`, +2 en `2865189`, +3 en `da01bef`) ya están en el objetivo. La memoria pico queda 19,2 KB y la final 17,8 KB sobre el objetivo, por los escalones de `09db5d1`, `2865189`, `da01bef` y `e61af05` (C-2), cada uno mayor que el ruido de M4.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:**
  - A.4: `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90`, porque los cuatro saltos positivos mayores que 8 KB son de otras historias (C-2, tabla); Nota `Ajuste de salud:` con esas cifras.
- **¿Se descarta con certeza?:** sí. El único PR de US-09 de la ventana es el primer PASSED.

#### Caso AC1-003 · Solicitudes de todas las áreas

- **Salud:** 99 (`memoria_peak_mb` 96, `memoria_final_mb` 94). Con el ajuste, 100 (100 y 99).
- **Resultado:** pasa en 44 de 66 commits, desde `78208b6`; antes, C-1.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** una sola carga de «Próximas» con solicitudes de dos áreas; 11 consultas como AC1-001. Es la página más liviana de AC1 (259 KB de pico en `78208b6`) y solo dos saltos ajenos superan la tolerancia: `da01bef` (+27,4 KB de pico, +21,4 KB de final) y `e61af05` (+11,1 KB de final). Quedan 10,9 y 11,9 KB sobre el objetivo.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:**
  - A.4: `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90`, porque la subida viene de `da01bef` y `e61af05` (C-2); Nota `Ajuste de salud:` con esas cifras.
- **¿Se descarta con certeza?:** sí. Los dos saltos son de commits que no tocan el código de US-09 y superan el ruido de M4 (máximo 2,59 KB).

#### Caso AC1-004 · Estado actual de cada solicitud

- **Salud:** 100.
- **Resultado:** pasa en 27 de 66 commits, desde `da01bef`; antes, C-1 (`recordatorio_enviado_en` no existe hasta `da01bef`).
- **Veredicto:** Sano.
- **Por qué:** los siete estados de las próximas se muestran cada uno con su nombre, incluida «Pendiente de confirmación» para la reserva con el recordatorio enviado. Sus 11 consultas, con 2 repetidas, no cambian en toda su ventana: nace con la segunda lectura de `por_confirmar` de US-03 ya dentro (E4) y con el `COUNT` de R-1. La memoria pico se mueve de 431 a 449 KB dentro de la tolerancia.
- **Observaciones de la prueba:** ninguna. La lectura repetida de `por_confirmar` que E4 muestra con este mismo Setup es R-1 del informe de US-03, no de US-09.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** sí. M1 reproduce el 100 y E4 explica las 2 repetidas.

#### Caso AC1-005 · Historial de varias páginas

- **Salud:** 99 (`memoria_peak_mb` 95, `memoria_final_mb` 99). Con el ajuste, 100 (100 y 100).
- **Resultado:** pasa en 44 de 66 commits, desde `78208b6`; antes, C-1.
- **Veredicto:** Defecto real (R-1).
- **Por qué:** dos páginas de «Próximas», 21 solicitudes, cada una una vez. E1 confirma que cada página cuenta dos veces la pestaña: 22 consultas con 4 repetidas, 2 de ellas el `COUNT` de R-1, presente desde `78208b6` (19 consultas, 2 repetidas). La salud no lo muestra porque está en el objetivo. La memoria pico queda 18,3 KB sobre el objetivo y la final 8,8 KB, por `09db5d1`, `2865189`, `da01bef` y `e61af05` (C-2).
- **Observaciones de la prueba:** ninguna. La paginación con htmx (enlaces con `hx-get`) no tiene caso; E3 muestra que la vista responde la tabla sola con el mismo contexto, así que el riesgo es bajo.
- **Qué hacer:**
  - A.1 (R-1): Observación QA (Baja) con los cuatro guiones de R-1.
  - A.4: `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90`, porque los saltos positivos de memoria son todos ajenos (C-2); Nota `Ajuste de salud:` con esas cifras. El ajuste es de memoria y no toca el costo de R-1, que es de consultas.
- **¿Se descarta con certeza?:** sí. R-1 se reproduce fuera de pytest (E1) y la memoria se explica con commits concretos.

#### Caso AC1-006 · Pestaña o página manipuladas

- **Salud:** 97 (`memoria_peak_mb` 85, `memoria_final_mb` 85). Con el ajuste, 100 (99 y 99).
- **Resultado:** pasa en 44 de 66 commits, desde `78208b6`; antes, C-1.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** cuatro cargas (`vista=xyz`, `pagina=abc`, `pagina=9999`, `pagina=-1`) que caen en «Próximas»: multiplica por cuatro cada costo de la página. Consultas 37 → 44 (−5, +4, +8 en `73fdaab`, `2865189`, `da01bef`), con 8 repetidas, ya en el objetivo. La memoria queda 34,8 KB (pico) y 33,5 KB (final) sobre el objetivo: es el único test donde además pesa `9d2b77c` (+10,2 KB), y `da01bef` (+44,7 KB) y `e61af05` (+38,2 KB) son los saltos más grandes de C-2.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:**
  - A.4: `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90`, porque los cinco saltos positivos son de otras historias o de producción (C-2); Nota `Ajuste de salud:` con esas cifras.
- **¿Se descarta con certeza?:** sí. Cada salto supera 8 KB y ninguno es de US-09.

### AC2: Motivo de una solicitud rechazada

#### Caso AC2-001 · Motivo de la solicitud rechazada

- **Salud:** 100.
- **Resultado:** pasa en 43 de 66 commits, desde `124ae67`; antes, C-1 (`NoReverseMatch` de `resolver_solicitud` en `78208b6`).
- **Veredicto:** Sano.
- **Por qué:** el rechazo se hace en Setup por el panel del validador (US-07), fuera de la medición, y la Ejecución solo carga el historial. 11 consultas como AC1-001; la memoria final es la más baja del criterio (191 → 233 KB) y no sale de la tolerancia.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** sí. El motivo se compara con el texto exacto del validador.

#### Caso AC2-002 · Motivo solo en su solicitud

- **Salud:** 100.
- **Resultado:** pasa en 43 de 66 commits, desde `124ae67`; antes, C-1 (`motivo_resolucion` y `resuelta_en` no existen en `78208b6`).
- **Veredicto:** Sano.
- **Por qué:** tres resultados distintos en la misma página y el motivo solo en la fila rechazada. Sus 11 consultas siguen la serie común (−2, +1, +2) y la memoria pico (347 → 396 KB) queda en el objetivo; el pico de C-3 (2,22 MB) no entra en la mediana.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** sí.

#### Caso AC2-003 · Motivo con HTML o JavaScript

- **Salud:** 100.
- **Resultado:** pasa en 43 de 66 commits, desde `124ae67`; antes, C-1.
- **Veredicto:** Sano.
- **Por qué:** el motivo con etiquetas aparece como texto y no como elementos del árbol. 11 consultas; memoria pico 325 → 359 KB, dentro de la tolerancia.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** sí. El oráculo puede fallar: exige que el HTML no contenga `<script>` ni `<b>` sin escapar y que el texto visible conserve el motivo tal como se escribió.

### AC3: Cancelación de una solicitud propia antes de su aceptación

#### Caso AC3-001 · Retiro de una solicitud en revisión

- **Salud:** 100.
- **Resultado:** pasa en 38 de 66 commits, desde `09db5d1`; de `78208b6` a `9e699cd` falla por el formato del aviso (C-1).
- **Veredicto:** Sano.
- **Por qué:** toma la dirección del botón «Retirar» de la fila y la usa: retira `#A` sin tocar `#B`, en la página y en la base. 15 consultas: el `POST` (4, con el `UPDATE` condicional) y el historial de la redirección (11); +1 en `2865189` y +2 en `da01bef`, en el objetivo. La memoria pico no cambia en toda su ventana (339 KB).
- **Observaciones de la prueba:** el botón usa `hx-post` y la interfaz retira por htmx, que devuelve solo la tabla con el aviso fuera de banda (`retirar`, rama `HX-Request`). Ningún caso lo prueba (E3 muestra que funciona): es un escenario del criterio sin caso.
- **Qué hacer:**
  - A.2: caso nuevo AC3-007 «Retiro desde la tabla con htmx». Setup como AC3-001 (A y B en revisión, dirección del botón «Retirar» de `#A`). Ejecución: «Enviar `POST` a la dirección del botón `"Retirar"` de `#A` con la cabecera `HX-Request: true`» / «y leer las filas de la tabla que responde.». Verificación: «La respuesta retorna código HTTP `200 OK`» / «con la tabla del historial y sin la página entera.» / «Trae el aviso `"Retiraste la solicitud #A. Su horario queda libre."`.» / «La fila `#A` dice `"Retirada"`» / «y la fila `#B` sigue diciendo `"En revisión por la Oficina"`.»
- **¿Se descarta con certeza?:** sí, para el resultado y la salud. El hueco de cobertura no cambia el veredicto.

#### Caso AC3-002 · Solicitud ya aceptada

- **Salud:** 100.
- **Resultado:** pasa en 38 de 66 commits, desde `09db5d1`; antes, C-1 (aviso dentro de la tabla, y `confirmar_solicitud` no existe en `124ae67`).
- **Veredicto:** Sano.
- **Por qué:** dos retiros sobre reservas aceptadas (una confirmada) con el historial abierto antes de la aceptación; el oráculo lee el aviso, las filas y la base. 30 consultas, dos historiales completos con 2 repetidas cada uno; +2 en `2865189` y +4 en `da01bef`, en el objetivo. La memoria final sube de 207 a 267 KB, sin salir de la tolerancia.
- **Observaciones de la prueba:** la dirección de retiro se toma del botón y, si no está, de la ruta (`_retiro(...) or url(...)`), así que el caso prueba el `POST` aunque la fila ya no ofrezca el botón. Es lo que pide el criterio («también si la aceptación llega con el historial ya abierto»).
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** sí.

#### Caso AC3-003 · Solicitud ya rechazada o retirada

- **Salud:** 100.
- **Resultado:** pasa en 38 de 66 commits, desde `09db5d1`; antes, C-1.
- **Veredicto:** Sano.
- **Por qué:** el segundo retiro de una retirada y el retiro de una rechazada no cambian su estado ni ocultan el motivo. Mismas 30 consultas que AC3-002 con la misma serie; la memoria pico (437 → 456 KB) queda en el objetivo.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** sí.

#### Caso AC3-004 · Solicitud ajena, inexistente o sin sesión

- **Salud:** 100.
- **Resultado:** pasa en 44 de 66 commits, desde `78208b6`; antes, C-1.
- **Veredicto:** Sano.
- **Por qué:** el mismo aviso para la ajena y la inexistente (no revela cuáles existen) y la redirección al ingreso sin sesión; la solicitud ajena sigue en revisión. 26 consultas (23 en `78208b6`: −3, +2, +4); la memoria pico (570 → 603 KB) queda en el objetivo.
- **Observaciones de la prueba:** ninguna.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** sí. `retirar_solicitud` filtra por dueño y estado en el mismo `UPDATE`.

#### Caso AC3-005 · Retiro por GET o sin CSRF

- **Salud:** 100.
- **Resultado:** pasa en 44 de 66 commits, desde `78208b6`; antes, C-1.
- **Veredicto:** Sano.
- **Por qué:** es el único test que no dibuja ninguna página: un `GET` que `require_POST` rechaza y un `POST` sin token con 403. 3 consultas, constantes en toda la ventana, y 180 KB de pico; el pico de C-3 (2,01 MB) le llega igual.
- **Observaciones de la prueba:** el código del `GET` (405) no se verifica; el oráculo es que la solicitud siga en revisión, que es lo que pide el criterio.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** sí.

#### Caso AC3-006 · Bloque de la solicitud retirada

- **Salud:** 89 (`consultas_db` 82, `consultas_lectura` 81, `memoria_peak_mb` 31). Con el ajuste, 99 (98, 98 y 93).
- **Resultado:** pasa en 18 de 66 commits, desde `d7a12ff`; de `78208b6` a `561bba1` falla en el control, con `assert 'Respuesta pendiente' in ['Ya solicitaste este bloque · Pendiente']` (C-1).
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** la Ejecución retira la solicitud y abre los bloques del día de US-02 para ver el bloque libre. E2 separa sus 24 consultas: `POST` 4, historial de la redirección 11 y bloques del día 9. Las dos que suben sobre el objetivo (22) son de los bloques: +1 en `7770bef` (bloques por área, US-05) y +1 en `758fc2d` (segunda lectura de `Parametros`, US-04). La memoria pico sube 62,6 KB en `7770bef` y queda 67,1 KB sobre el objetivo, el puntaje más bajo de la historia (31). Con una ventana de 18 commits, la mediana tarda en absorberlo.
- **Observaciones de la prueba:**
  - El control «Antes del retiro, el bloque aparecía como "Respuesta pendiente"» depende del literal de la insignia de US-02, que cambió en `d7a12ff`; E5 muestra que el retiro libera el bloque desde `78208b6`, así que el test perdió 26 commits por un texto de otra historia.
  - El `POST` sigue la redirección (`follow=True`), pero su respuesta no se usa: mide 11 consultas del historial que no son parte de este criterio.
- **Qué hacer:**
  - A.4: `consultas_db:sum_90`, `consultas_lectura:sum_90` y `memoria_peak_mb:sum_90`, porque `7770bef` y `758fc2d` traen 2 de 2 consultas y 62,6 de 67,1 KB (C-2); Nota `Ajuste de salud:` con esas cifras.
  - A.2: en el `.md` y el `.py`, cambiar el guion de Verificación «Antes del retiro, el bloque de 08:10 a 09:40 aparecía como `"Respuesta pendiente"`.» por «Antes del retiro, el bloque de 08:10 a 09:40 no aparecía como `"Disponible"`» / «y no se podía marcar.» (`"Disponible" not in _insignias(antes)` y la casilla con `disabled`), y el de Ejecución «Enviar `POST` al retiro de la solicitud A siguiendo la redirección.» por «Enviar `POST` al retiro de la solicitud A.» (sin `follow=True`). Con E5, el test pasaría desde `78208b6`; la próxima auditoría recalcula los N con la ventana nueva.
- **¿Se descarta con certeza?:** sí. E2 asigna cada consulta a su commit y E5 prueba que el fallo previo era del literal.

### AC5: Consulta de mis solicitudes pasadas

#### Caso AC5-001 · Solicitudes pasadas en Anteriores

- **Salud:** 100.
- **Resultado:** pasa en 43 de 66 commits, desde `124ae67`; antes, C-1 (`motivo_resolucion` y `resuelta_en`).
- **Veredicto:** Sano.
- **Por qué:** llega a «Anteriores» por el enlace de la pestaña, no escribiendo la dirección, y comprueba fecha, bloques y estado de las pasadas. 21 consultas, 3 repetidas (dos `COUNT` de R-1 y una lectura de US-03), en el objetivo; la memoria pico (427 → 495 KB) también.
- **Observaciones de la prueba:** ninguna. Su Nota cita ADR-G-21, pero su oráculo no depende de la decisión (C-5).
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** sí.

#### Caso AC5-002 · Límite entre pasadas y próximas

- **Salud:** 98 (`memoria_peak_mb` 91, `memoria_final_mb` 92). Con el ajuste, 100 (99 y 99).
- **Resultado:** pasa en 44 de 66 commits, desde `78208b6`; antes, C-1.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:** con el reloj a las 22:30 de Chile, ayer queda en «Anteriores» y hoy y mañana en «Próximas», cada una en una sola pestaña; la vista usa `timezone.localdate()`. Consultas 18 → 21 en el objetivo. La memoria pico queda 18,9 KB y la final 17,4 KB sobre el objetivo, con `da01bef` (+30,9 y +30,3 KB) como el salto mayor (C-2).
- **Observaciones de la prueba:** ninguna. El reloj fijado a las 22:30 cubre el desfase entre la hora de Chile y UTC.
- **Qué hacer:**
  - A.4: `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90`, porque `09db5d1`, `2865189`, `da01bef` y `e61af05` explican toda la subida (C-2); Nota `Ajuste de salud:` con esas cifras.
- **¿Se descarta con certeza?:** sí.

#### Caso AC5-003 · Solicitudes pasadas en cualquier estado

- **Salud:** 100.
- **Resultado:** pasa en 27 de 66 commits, desde `da01bef`; antes, C-1 (`cancelada_en` no existe).
- **Veredicto:** Sano.
- **Por qué:** seis pasadas en seis estados, con la marca de inasistencia en la cancelada en su semana y en la no confirmada (ADR-G-05). Solo carga «Anteriores»: 10 consultas con 1 repetida (el `COUNT` de R-1), constantes desde su primer PASSED; memoria pico 391 → 409 KB, en el objetivo.
- **Observaciones de la prueba:** `#D` solo exige la palabra «inasistencia» (vale con las dos opciones de ADR-G-21) y `#E` el literal actual «No confirmada (inasistencia)», que cambiaría con la opción 1. El caso depende de una decisión pendiente y ADR-G-21 no lo nombra (C-5).
- **Qué hacer:**
  - A.5: actualizar ADR-G-21 (contexto y «Casos afectados») y agregar en este caso la Nota `Depende de ADR-G-21.` con la frase de C-5.
- **¿Se descarta con certeza?:** sí, con el texto vigente. Si se decide la opción 1, el literal de `#E` cambia.

---

## 7. Salud global recalculada

| Escenario | Tests | Salud global |
| --- | --- | --- |
| Informe de la herramienta (sin correcciones, qa-2, 2.2) | 18 | 99 |
| Reproducción M1 | 18 | 98,89 (igual; el informe redondea) |
| Previsión tras el consumo: ajustes de C-2 en 6 tests (no hay `sin_implementacion` ni `posible_falso_positivo`) | 18 | 99,94 |
| Sin ajustes y sin la memoria (C-2, C-3 y C-4: las dos métricas de memoria fuera del promedio) | 18 | 99,72 |
| Además sin las dos consultas ajenas de AC3-006 (C-2) | 18 | 100,00 |

C-1, C-5 y C-6 no cambian ninguna salud: C-1 está en filas ERROR y FAILED, que no cuentan. En la previsión, el único test bajo 100 es AC3-006 (99), por la parte que el tope de 90 deja restar. R-1 no rebaja ninguna salud porque está en el objetivo desde `78208b6`; su corrección bajaría las consultas de 17 tests, y la herramienta lo vería como una mejora.

Ningún test queda bajo 100 en el último escenario.

| Test | Salud | Causa restante |
| --- | --- | --- |
| Ninguno | — | — |

**Lo que esto dice de la herramienta.**

- B: el escalón persistente (⤴, H-4) solo aparece en la vista interactiva (`../qa-metricas/src/views.js`); el informe Markdown (`../qa-metricas/features/report/report.js`) no lo muestra. En US-09 hay escalón en 17 de los 18 tests (los de `2865189`, `da01bef` y `e61af05` en el historial, `7770bef` en AC3-006), y el informe en Markdown no deja ver por qué la memoria baja con las consultas en 100. Proponer que la tabla de métricas del informe Markdown lleve la marca ⤴ y el commit del escalón.
- B: evidencia para P-1. El pico transitorio de C-3 (+1,8 a +1,9 MB en 12 tests, en `0190b2b` y `725d165`) aparece también en AC3-005, que no dibuja el historial, y en US-08 cae en otros commits; un test de control vacío por commit lo separaría del código medido.

---

## 8. Recomendaciones ordenadas

| N.º | Qué | Dónde | Resuelve | Destino | Prioridad |
| --- | --- | --- | --- | --- | --- |
| 1 | Ajustes y Notas `Ajuste de salud:`: `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90` con `09db5d1`, `2865189`, `da01bef`, `e61af05` y, en AC1-006, `9d2b77c` | `us-09-historial-de-solicitudes-para-el-solicitante.md`, AC1-002, AC1-003, AC1-005, AC1-006, AC5-002 | C-2 | A.4 | Media |
| 2 | Ajustes y Nota `Ajuste de salud:`: `consultas_db:sum_90`, `consultas_lectura:sum_90` y `memoria_peak_mb:sum_90` con `7770bef` y `758fc2d` | `us-09-historial-de-solicitudes-para-el-solicitante.md`, AC3-006 | C-2 | A.4 | Media |
| 3 | Control del bloque sin el literal de US-02 y `POST` sin seguir la redirección | `us-09-historial-de-solicitudes-para-el-solicitante.md` y `test_historial_de_solicitudes.py`, AC3-006 | C-1, observaciones de AC3-006 | A.2 | Media |
| 4 | Caso nuevo AC3-007: retiro desde la tabla con htmx | `us-09-historial-de-solicitudes-para-el-solicitante.md` y `test_historial_de_solicitudes.py`, AC3 | Escenario de AC3 sin caso (E3) | A.2 | Media |
| 5 | Contar una sola vez la pestaña abierta: Observación QA con los cuatro guiones de R-1 | `us-09-historial-de-solicitudes-para-el-solicitante.md`, AC1-005 (código: `src/solicitudes/views.py`, `_contexto_historial`) | R-1 | A.1 | Baja |
| 6 | Actualizar el contexto y los casos afectados de ADR-G-21, y Nota `Depende de ADR-G-21.` en AC5-003 | `docs/adr/adr-general.md`, ADR-G-21; `us-09-…md`, AC5-003 | C-5 | A.5 | Baja |
| 7 | Decidir si el parseo de la respuesta sigue en la Ejecución o pasa a la Verificación | `docs/adr/adr-general.md`, ADR nuevo | C-4 | A.5 | Baja |
| 8 | Marca ⤴ y commit del escalón en el informe Markdown | `../qa-metricas/docs/pendientes-calculo-de-salud.md`, pendiente nuevo | Escalones de C-2 | B | Baja |
| 9 | Evidencia de US-09 para P-1 (pico de C-3, también en AC3-005) | `../qa-metricas/docs/pendientes-calculo-de-salud.md`, P-1 | C-3 | B | Baja |

---

## 9. Referencias

- **Ciclo QA.** qa-1 (`docs/tests/qa-1-escribir-casos-de-prueba.md`), 7.2 (Ejecución y Verificación) y 8.5 (pensar en el historial); qa-2 (`docs/tests/qa-2-medir-y-generar-el-informe.md`), 2.2 (informe sin correcciones), 5.2 (qué va en cada fase) y 5.5 (patrones de documento de historia); qa-3, secciones 6 a 11; qa-4 (`docs/tests/qa-4-consumir-los-informes-de-conclusiones.md`); qa-5 (`docs/tests/qa-5-trabajo-entre-ciclos.md`), 5.1 (prioridades), 5.3 (forma de la Observación QA) y 5.4 (Notas). `docs/pruebas.md`, fases de una prueba.
- **ADR.** ADR-G-05 (qué cuenta como inasistencia), ADR-G-12 (concurrencia en las pruebas), ADR-G-13 (pruebas de navegador) y ADR-G-21 (cómo muestra el historial una inasistencia, Propuesto) en `docs/adr/adr-general.md`. US-09 no tiene ADR propio.
- **Commits de `main`.** `e940d8f` (inicio del repositorio), `f357707` (PR #3), `aacc396` (PR #18, diagramas), `f6ba198` (PR #19, US-02 solicitud de reserva), `b7b9a84` (PR #25), `78208b6` (PR #27, US-09 historial de solicitudes), `124ae67` (PR #28, US-07 validación), `73fdaab` (PR #29, US-03 confirmar asistencia), `9e699cd` (PR #32), `09db5d1` (PR #34, agenda y avisos flotantes), `2865189` (PR #42, US-10 historial de sanciones), `8d11c4c` (PR #43), `da01bef` (PR #44, US-03 recordatorio), `29a9106` (PR #45, US-05 áreas), `e61af05` (PR #49, identidad visual), `561bba1` (PR #53, US-12), `d7a12ff` (PR #54, US-02 publicar a solicitantes), `72ac1e6` (PR #50, US-20), `0190b2b` (PR #55, auditoría de interfaz), `725d165` (PR #56, limpieza del repositorio), `9d2b77c` (PR #57, producción), `fe9d8f1` (PR #58), `eed76db` (PR #64, servidor compartido), `7770bef` (PR #65, bloques por área), `5f55e1f` (PR #68, correcciones de US-02), `758fc2d` (PR #69, US-04 marcas de tope), `de79529` (PR #70, diagramas al día).
- **Herramienta.** `../qa-metricas/src/domain.js`, `../qa-metricas/config.json`, `../qa-metricas/src/views.js` (escalón ⤴), `../qa-metricas/features/report/report.js` (informe Markdown) y `../qa-metricas/docs/pendientes-calculo-de-salud.md` (H-4, P-1, P-2).
- **Otros informes del ciclo.** `docs/tests/informe_us-03_de79529_conclusiones.md` (R-1: lectura repetida de las reservas por confirmar en Mis solicitudes); `docs/tests/informe_us-02_de79529_conclusiones.md` y `docs/tests/informe_us-04_de79529_conclusiones.md` (R-2: lecturas repetidas de `Parametros`); `docs/tests/informe_us-08_de79529_conclusiones.md` (C-5: pico transitorio en otros commits).
