# Conclusiones del cruce: informe US-10 (de79529) frente a casos y pruebas

| Dato | Valor |
| --- | --- |
| Fecha del análisis | 2026-12-23 |
| Rama | `fix/casos-prueba` (sobre `main` en `de79529`) |
| Informe analizado | `docs/tests/informe_us-10_de79529.md` (20 tests, 66 commits, salud global 92/100, 0 excluidos por etiqueta) |
| Datos crudos | `docs/tests/1-us-10.csv` (5 506 líneas, 20 columnas) |
| Casos documentados | `docs/tests/us-10-historial-de-sanciones-para-el-solicitante.md` |
| Implementación de las pruebas | `src/solicitudes/tests/test_historial_de_sanciones.py` |
| Código revisado (solo lectura) | `src/personas/models.py` (`Usuario.sancion_vigente`, `SancionQuerySet.vigentes` y `pasadas`, `Sancion.clean`, `rehabilita`); `src/personas/services.py` (`aplicar`, `guardar_sancion`, `levantar`); `src/solicitudes/views.py` (`_sancionado`, `solicitar`, `solicitar_area`, `mis_sanciones`, `confirmar`, `bloques_dia`); `src/solicitudes/services.py` (`guardar_solicitud_completa`, `confirmar_solicitud`); `src/solicitudes/models.py` (`Solicitud.puede_confirmarse`); `src/uso/views.py` (`sanciones_de`); plantillas `solicitudes/_base.html`, `_aviso_sancion.html`, `sancionado.html`, `mis_sanciones.html`, `_tabla_sanciones.html`; `src/conftest.py` (`FasesTest.ejecucion`, `recolectar_metricas`, `contar_duplicadas_por_peticion`, `pytest_addoption`); `src/utiles_pruebas.py`; `pytest.ini` |
| Motor de salud revisado | `../qa-metricas`: `src/domain.js` (`analyze`, `scoreMetric`, `toleranciaRuido`, `minimoEspecialDe`, `limiteCeroDe`, `puntajeEvolutivo`, `escalonPersistenteDe`, `aplicarAjusteSaludAPuntaje`, `aplicarAlcanceMetricas`) y `config.json` |
| Heredado del ciclo anterior | 0 Observaciones QA; 0 Notas `Ajuste de salud:`, 0 `Posible falso positivo:`, 0 `Costo explicado:`, 0 `Depende de ADR` (AC6-002 trae una Nota de contexto del pipeline 1, «Pendiente de decisión del cliente») |
| Supuestos | 1. `<hash7>` = `de79529`: coincide con el nombre del informe, con su «Último commit» y con el último commit del CSV; hay un solo informe de la herramienta para US-10. 2. El `.md` de la historia tiene un cambio sin commit en la tarjeta (el «Necesito» pasó a «Quiero», ADR-10-01) y `docs/adr/adr-us-10-historial-de-sanciones-para-el-solicitante.md` existe en el árbol de trabajo sin commit: se leyeron tal como están; ninguno cambia los casos. 3. AC6-002 se salta por `@pytest.mark.decision_pendiente`, no por «Pendiente de implementación», y la funcionalidad existe (E3, P1): la regla de la sección 8 del prompt no se aplica, no lleva `sin_implementacion` y su 0 se trata como posible falso positivo del resultado (A.3). 4. R-1 se manifiesta en AC3-003 y AC5-001; su Observación QA va en AC5-001, el caso con una sola petición. 5. Las reproducciones en commits antiguos (E2) usan el `.py` y `utiles_pruebas.py` de la rama local copiados sobre cada commit, como hace el runner (qa-2, 1.2) |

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
- **Salud** (las métricas del informe): ¿la baja de salud refleja un cambio real del código de US-10? Un **falso positivo de salud** es una métrica baja que no se debe a US-10: un artefacto de la herramienta, código de otra historia medido dentro del test, ruido de medición.

Los veredictos y los destinos son los del pipeline 3 del ciclo QA (`docs/tests/qa-3-escribir-el-informe-de-conclusiones.md`, sección 10). Cada punto de «Qué hacer» empieza con su destino: A.1 Observación QA, A.2 corrección por código, A.3 `posible_falso_positivo`, A.4 Nota y ajuste de salud, A.5 ADR, A.6 informe rezagado, B pendientes de la herramienta.

Las causas que se repiten en muchos tests se explican una vez en la sección 4 (C-n, con su tipo: FP, X, V, documental u operativo) y cada test las cita. Los defectos reales son D-n y las observaciones reales menores R-n (sección 5).

---

## 2. Resumen

1. **De los 20 tests: 15 sanos, 3 con resultado real y salud FP, 1 con una observación real menor y 1 con un posible falso positivo del resultado.** Los 3 con salud FP son AC3-003, AC5-003 y AC6-001; el de la observación real menor es AC5-001 (R-1); el posible falso positivo es AC6-002, que se salta en los 66 commits por `decision_pendiente`. No hay ningún test No implementado.
2. **No hay defectos reales; hay una observación real menor, R-1 (Baja).** En cada `GET /solicitar/` y `/solicitar/area/` de un solicitante sin sanción, la sanción vigente se consulta dos veces: una en la vista (`_sancionado`) y otra en la plantilla (`_aviso_sancion.html`). Está desde `2865189`, el commit de US-10. E1 lo muestra fuera de pytest: en AC5-001 la petición hace 21 consultas y 2 son el mismo `SELECT` de `personas_sancion`. No baja la salud, porque es constante y las duplicadas son una métrica absoluta.
3. **Ninguna baja de salud es una regresión de US-10.** La mayor causa es C-1: AC3-003, AC5-001 y AC5-003 abren o envían el formulario de US-02, que creció con otras historias. AC5-003 pasa de 22 a 43 consultas y 20 de las 21 nuevas vienen de `8d11c4c`, `d7a12ff`, `7770bef` y `758fc2d`. E2 reproduce la serie del CSV commit a commit y nombra cada sentencia nueva. La única consulta nueva de US-10 en la ventana es el bloqueo de la cuenta de `63c714a` en el envío (+1, V), que exige AC2-002. AC6-001 baja por C-3: mide en Ejecución dos lecturas de verificación y el panel de Sanciones de US-12.
4. **Salud global: 92 en la herramienta, 91,90 en la reproducción M1 (igual en los 20 tests) y 99,26 prevista tras el consumo.** La previsión cuenta 19 tests: AC6-002 sale con `posible_falso_positivo` y se aplican los ajustes `sum_90` de AC3-003, AC5-001 y AC5-003. Sin los artefactos demostrables (C-1 y C-3, quitados commit a commit), la salud es 99,84. Solo AC5-003 queda bajo 100 (97), por el +1 de US-10 en `63c714a`.
5. **Hay un posible falso positivo del resultado: AC6-002.** Nunca se ejecuta, así que su 0 mide un `skip` y no el código. El código ya mantiene y deja confirmar la reserva aprobada antes de la sanción (la opción 1 de ADR-10-02, Propuesto): AC6-002 pasa en los 16 commits de E2 y con `--run-decision-pendiente` en P1. Destinos: A.3, Nota `Depende de ADR-10-02.` y la evidencia en el ADR (A.5).
6. **No hay nada heredado que resolver.** No había Observaciones QA ni Notas del QA. Se proponen 3 ajustes nuevos (AC3-003, AC5-001, AC5-003) y 2 Notas `Depende de ADR-10-02.` (AC6-001, AC6-002). La Nota de AC6-002 dice que la decisión del 20/10 «no tiene ADR», y ya lo tiene.
7. **Riesgos operativos:**
   - El CSV no tiene filas ajenas a la medición: sus 5 505 filas son de commits de la primera línea de `main`.
   - `pytest --run-decision-pendiente`, como lo documentan `docs/pruebas.md` y qa-1, falla desde la raíz con «unrecognized arguments», porque `src/conftest.py` no es un conftest inicial (C-6, A.2 en `pytest.ini`).
   - La comprobación de integridad (`sha256sum -c` de los 75 archivos de entrada, al final del análisis) dio OK en todos.

---

## 3. Método y pruebas realizadas

| N.º | Prueba | Resultado |
| --- | --- | --- |
| M1 | Reimplementación en Python de `analyze`, `scoreMetric`, `toleranciaRuido`, `minimoEspecialDe`, `limiteCeroDe`, `puntajeEvolutivo`, `escalonPersistenteDe`, `aplicarAjusteSaludAPuntaje` y del promedio de `aplicarAlcanceMetricas`, con `config.json` (PISO, TOLERANCIA_MIN de 8 KB en memoria, escala relativa 0,5 / 0,25 / 1, persistencia 2), `sin_db` en AC4-005 y redondeo de JavaScript | Los 20 tests dan la misma salud que el informe (15 en 100, AC3-003 86, AC5-001 84, AC5-003 78, AC6-001 90, AC6-002 0) y la global da 91,90, que el informe redondea a 92. Con ella se calcularon los N (sección 6) y los escenarios (sección 7) |
| M2 | Serie por commit de consultas, lectura, escritura, duplicadas, tiempo y memoria de los 20 tests (script 12.1 ampliado) y cruce de cada salto con `git diff --stat <hash>^1 <hash>` | 10 commits con saltos de consultas en la ventana: `8d11c4c` (3 tests), `da01bef` (16), `29a9106` (2), `d7a12ff` (3), `63c714a` (1), `287be7d` (1), `7770bef` (4), `0ee34aa` (1, −1), `5f55e1f` (2), `758fc2d` (4). Todos son X salvo `63c714a`, que es V (C-1, C-2 y C-3) |
| M3 | Tramos de resultado por commit con su mensaje (script 12.2) | 19 tests con tramo anacrónico de 36 commits (ERROR de `oev.settings`, `ImportError` de `Rol` y de `Sancion`) y PASSED en los 30 commits desde `2865189`. AC2-002 tiene además `NoReverseMatch: solicitar` y «El paso 1 de la preparación no avanzó» antes de US-02. AC6-001 pasa desde `561bba1` (19 commits). Antes falla por `solicitudes.models`, por `TypeError` del constructor de `Solicitud`, por `NoReverseMatch` de `resolver_solicitud` y, de `124ae67` a `be6edc7`, por `NoReverseMatch` de `sanciones_de`. AC6-002 está SKIPPED en los 66 commits, sin ninguna fila FAILED. Ningún test falla después de su primer PASSED (C-4) |
| M4 | Ruido de memoria sobre código idéntico: 132 pares de fila real y fila copiada del mismo commit | `memoria_peak_mb`: mediana 0,35 KB, p90 1,24 KB, máximo 2,39 KB. `memoria_final_mb`: mediana 0,46 KB, p90 1,26 KB, máximo 3,00 KB. Ningún par supera 8 KB, el piso de la herramienta: los saltos de memoria mayores que la tolerancia de US-10 son cambios reales, no ruido |
| M5 | Lectura de los 20 casos del `.md`, las 20 funciones del `.py` y el código de `main` que ejercitan | Observaciones de oráculo, fases y cobertura en cada test (sección 6). Un falso negativo: ningún caso prueba que una sanción levantada deje de bloquear el formulario (AC1-003) |
| E1 | Script Django independiente (`sonda.py`, SQLite en memoria) que ejecuta las funciones de prueba con un `fases` propio y registra cada petición de Ejecución y su SQL, en `de79529` | Totales iguales al CSV: AC1-001 7, AC3-003 30 (21 + 9), AC5-001 21, AC5-003 43, AC6-001 32 (11 + 11 + 10), AC6-002 6. En `GET /solicitar/` (AC5-001 y AC3-003), el mismo `SELECT … FROM "personas_sancion" … ORDER BY "termino" DESC LIMIT 1` aparece dos veces (R-1). En `POST /solicitar/?paso=3` se repiten el usuario (el bloqueo `select_for_update` de `63c714a`, que en SQLite sale sin `FOR UPDATE`) y la sanción (la revalidación tras el bloqueo), además de las 16 duplicadas de US-02 y US-04 |
| E2 | La misma sonda en 16 commits de la ventana, con el `.py` y `utiles_pruebas.py` actuales copiados encima: `2865189`, `0036d3b`, `8d11c4c`, `da01bef`, `29a9106`, `561bba1`, `d7a12ff`, `50acfac`, `63c714a`, `e6f50ac`, `287be7d`, `eed76db`, `7770bef`, `0ee34aa`, `5f55e1f`, `758fc2d` | En los 16 commits, el total por test coincide con la mediana del CSV. Cada salto queda atribuido a una petición y a una sentencia (tabla de C-1). AC6-002 pasa en los 16 |
| E3 | Script independiente (`e_ac6.py`): reserva aprobada por el panel del validador, sanción por el panel de Sanciones, lectura de Mis solicitudes y del calendario; después, la misma reserva cancelada a mano; al final, la confirmación | Antes y después de sancionar, el calendario ofrece 5 bloques sin el de 08:10. El panel responde `302` y la sanción queda vigente. Mis solicitudes dice «Aceptada». Con la reserva cancelada dice «Cancelada» y el calendario vuelve a ofrecer «08:10 - 09:40»: el oráculo de AC6-001 distingue los dos estados. La confirmación responde `302` y deja la reserva `ACEPTADA` y `CONFIRMADA` |
| E4 | Script independiente (`e_levantada.py`): sanción del 1 al 31 de marzo levantada el 5, formulario el 10 | Con la sanción vigente, el título es «No puedes solicitar por ahora». Levantada, el formulario vuelve («Paso 1: Selecciona fecha y horario», el 2027-03-22 se puede elegir), sin franja ni aviso, y Mis solicitudes tampoco tiene franja. El código cumple; falta el caso (AC1-003) |
| P1 | Suite `-m us10` 3 veces en la copia, SQLite, por turnos; después, AC6-002 con `--run-decision-pendiente` | Las 3 veces: 19 pasan y AC6-002 se salta («Decisión de equipo pendiente»), igual que la última columna del informe. Desde la raíz, `--run-decision-pendiente` falla con «unrecognized arguments». Pasa con la ruta del archivo o con `-o testpaths=src`, y entonces AC6-002 pasa (1 passed). Tiempos no comparados (equipo compartido) |

Límites del método:

- E1 a E4 y P1 usan SQLite y la herramienta usa PostgreSQL. Los conteos coinciden con el CSV en todos los commits de E2. Las duplicadas no: en el paso 3, SQLite da 18 y el CSV 17, porque en SQLite `select_for_update` no agrega `FOR UPDATE` y el bloqueo de `63c714a` sale idéntico a la carga del usuario de la sesión.
- La memoria no se reprodujo: se mide con `tracemalloc` en una sola repetición por commit y el equipo es compartido. Los saltos de memoria se atribuyen por commit con el CSV (M2), y M4 muestra que el ruido sobre código idéntico es menor que el piso de 8 KB.
- E2 no separa la memoria por petición. En AC6-001 no se puede afirmar qué parte del +75,1 KB de `7770bef` es del calendario y qué parte del panel.
- E2 corre las pruebas actuales sobre código antiguo, como el runner. No dice qué habría medido la versión de las pruebas de cada momento.

---

## 4. Causas transversales

### C-1. El formulario de US-02 medido en Ejecución (X)

**Qué pasa.** Tres casos de US-10 tienen como acción bajo prueba una página o un envío del formulario de US-02:

- AC5-001: `GET /solicitar/` tras el término.
- AC3-003: `GET /solicitar/` y Mis solicitudes con un solicitante sin sanción.
- AC5-003: `POST /solicitar/?paso=3` tras el término.

Esa página y ese envío crecieron con commits de otras historias. Con un tope de tolerancia 0 en los conteos, cada consulta ajena resta.

**Tests afectados.** AC3-003, AC5-001 y AC5-003. Con sanción vigente, el formulario corta antes, en `_sancionado`, y no carga el calendario. Por eso AC2-001, AC2-002, AC2-003 y AC5-002 no tienen estos saltos.

**Evidencia.** E2, sentencia por sentencia:

| Commit | Qué es | AC3-003 | AC5-001 | AC5-003 | Sentencia nueva (E2) | Tipo |
| --- | --- | --- | --- | --- | --- | --- |
| `8d11c4c` | Jornada por semana (#43) | +1 | +1 | +2 | `agenda_bloque` (semanal y por fecha); en el paso 3, `agenda_bloqueo` ×2 | X |
| `da01bef` | US-03, recordatorio para confirmar (#44) | +3 | +1 | 0 | `solicitudes_solicitud` de las reservas por confirmar (`_aviso_confirmar.html` en `_base.html`): +1 en el formulario, +2 en Mis solicitudes | X (C-2) |
| `29a9106` | US-05, áreas con nota (#45) | +1 | +1 | 0 | `personas_area` por `id` (la nota del área en el paso 1) | X |
| `d7a12ff` | US-02, publicar solicitantes (#54) | +1 | +1 | +8 | `personas_area` del usuario; en el paso 3, `agenda_bloque`, `agenda_bloqueo` y dos `solicitudes_solicitudbloque`, cada una ×2 | X |
| `63c714a` | Auditoría de US-10, bloqueo concurrente (#60) | 0 | 0 | +1 | `personas_usuario` por `id` (`select_for_update` en `guardar_solicitud_completa`) | V |
| `7770bef` | Bloques por área (#65) | +1 | +1 | +4 | `personas_area` por bloque (prefetch); en el paso 3, ×2 por lista y ×2 por bloque | X |
| `5f55e1f` | US-02, defectos de la auditoría (#68) | +1 | +1 | 0 | `solicitudes_solicitudbloque` de la semana del solicitante | X |
| `758fc2d` | US-04, marcas de tope (#69) | +1 | +1 | +6 | `configuracion_parametros` (+1 en el formulario, +5 en el paso 3) y el tope mensual | X |
| | **Total** | **+9 de 9 ajenas** | **+7 de 7** | **+21, 20 ajenas** | | |

Memoria: todos los saltos mayores que 8 KB de estos tests son de `da01bef`, `e61af05` (#49, identidad visual), `d7a12ff`, `7770bef` y `758fc2d` (sección 6). Ninguno es de US-10. En el paso 3 están las duplicadas que ya reportó US-02: el horario revisado cuatro veces y `Parametros` leído 7 veces. Son 17 duplicadas en el CSV (`informe_us-02_de79529_conclusiones.md`, R-1 y R-2).

**Cómo comprobarlo.** Ejecutar la sonda de E2 en el commit y en su primer padre, y comparar las sentencias de la petición medida. O leer `git diff <hash>^1 <hash> -- src/solicitudes src/agenda`.

**Destino.**

- A.4 en AC3-003, AC5-001 y AC5-003: Nota `Ajuste de salud:` y etiquetas `sum_90`, con las cifras de la sección 6. No se mueve la petición a otra fase, porque es la acción bajo prueba: la pantalla que debe volver (AC5-001) o no avisar (AC3-003), y el guardado que debe aceptarse (AC5-003).
- El +1 de `63c714a` no se descuenta (V). El tope 90 lo deja restar.

### C-2. El aviso de confirmar de US-03 en todas las páginas del solicitante (X)

**Qué pasa.** Desde `da01bef` (#44, US-03), `solicitudes/_base.html` incluye `_aviso_confirmar.html` en todas las páginas del solicitante. También en la pantalla bloqueada: `sancionado.html` vacía `aviso_sancion`, pero no ese bloque.

**Tests afectados.** 16 de los 18 tests con PASSED suben en ese commit: +1 lectura (+3 en AC3-002 y AC3-003) y, en 15 de ellos, de 25 a 32 KB de `memoria_final_mb` (AC2-002 sube 10,3 KB de pico). Los 16 son los 14 que dan 100, más AC3-003 y AC5-001. Sin el salto quedan AC4-005, que no tiene sesión y no dibuja la página, y AC5-003, que es un `POST` que redirige y no dibuja plantilla. AC6-001 no tiene PASSED antes de `561bba1`, y AC6-002 ninguno.

**Evidencia.** M2 y el escalón persistente de M1, que está en `da01bef` en 16 tests. Es el 4.º commit de una ventana de 30, así que la mediana ya lo absorbió y la salud es 100 en todos los que solo tienen este salto. E2 lo muestra en AC3-003, en la sentencia de `solicitudes_solicitud` por `estado_confirmacion`.

**Cómo comprobarlo.** E2 en `29a9106` frente a `8d11c4c`, o `git diff da01bef^1 da01bef -- src/solicitudes/templates/solicitudes/_base.html`.

**Destino.** Nada: no baja la salud de ningún test por sí sola. En AC3-003 y AC5-001 está dentro de C-1. Es evidencia para el B de la sección 7: el informe Markdown no muestra ninguno de estos escalones.

### C-3. Lecturas de verificación y panel de US-12 en la Ejecución de AC6-001 (X)

**Qué pasa.** La Ejecución de AC6-001 tiene tres peticiones:

- el `POST` al panel de Sanciones de US-12 (`uso.views.sanciones_de`), que es la acción bajo prueba;
- `GET /solicitar/mis-solicitudes/` (US-09), que lee el estado;
- `GET /solicitar/bloques/` (US-02), que lee el calendario.

Las dos lecturas son de verificación.

**Tests afectados.** AC6-001.

**Evidencia.** E1 en `de79529`: 11 + 11 + 10 consultas. E2:

- `287be7d` (#61, auditoría de US-12) agrega al `POST` el `auth_group` de `persona.tiene_rol(Rol.SOLICITANTE)` (+1);
- `7770bef` (#65) agrega al calendario `personas_area` por bloque (+1);
- `758fc2d` (#69) agrega al calendario `configuracion_parametros` (+1).

La memoria pico sube +16,5 KB en `d7a12ff` y +75,1 KB en `7770bef`, ambos ajenos. Además hay un pico transitorio de +1 832 KB en `72ac1e6` (#50, US-20) que `9d2b77c` (#57) deshace. No toca la mediana.

**Cómo comprobarlo.** E2 en `e6f50ac` frente a `287be7d`, y en `eed76db` frente a `7770bef`.

**Destino.** A.2 en AC6-001: llevar las dos lecturas a Verificación, con el mismo texto en el `.md` y en el `.py`.

- En el `.md`, quitar de Ejecución los guiones «Leer el estado de la reserva en `/solicitar/mis-solicitudes/` con la sesión del solicitante.» y «Leer si el calendario (`/solicitar/bloques/`) ofrece el bloque de 08:10 a 09:40 del lunes 2027-03-22.».
- Ponerlos en Verificación, en ese orden, justo después de «El panel de Sanciones aplica la sanción: responde `302 Found`.».
- En el `.py`, mover sus dos comentarios y las líneas `estado = …` y `ofrecido = …` dentro de `with fases.verificacion():`, después del `assert aplicada.status_code == 302`.

Por A.2 no lleva ajuste en este ciclo. El +1 de `287be7d` quedará en el `POST`, que es código de US-12 y es la acción bajo prueba: en el ciclo siguiente se evalúa como A.4.

### C-4. Tramo anacrónico y ventanas de 30 y 19 commits (FP)

**Qué pasa.** US-10 llega en `2865189` (#42), el commit 37 de 66. Antes, los 19 tests con PASSED fallan sin poder probar nada: ERROR de `oev.settings` en `e940d8f` y `f357707`, `ImportError` de `Rol` hasta `435667d` y `ImportError` de `Sancion` de `435667d` a `94b675a`. AC2-002 además falla por `NoReverseMatch: solicitar` y por «El paso 1 de la preparación no avanzó» mientras no existe el asistente de US-02.

AC6-001 necesita el panel del validador (US-07, `resolver_solicitud` desde `124ae67`) y el panel de Sanciones (US-12, `sanciones_de` desde `561bba1`). Pasa desde `561bba1`: 19 commits.

**Tests afectados.** Los 19 con PASSED; AC6-001 con la ventana más corta.

**Evidencia.** M3. Ningún test vuelve a fallar después de su primer PASSED.

**Cómo comprobarlo.** Script 12.2.

**Destino.** Nada. El anacronismo es inevitable: el modelo `Sancion` llegó con US-10. El servicio `aplicar`, que usaría AC6-001 sin pasar por la vista, llegó con US-12 en `561bba1`. La salud solo usa filas PASSED, y con 30 y 19 commits la mediana ya está asentada.

### C-5. AC6 sigue pendiente de decisión (documental)

**Qué pasa.** AC6 dice «Pendiente de confirmar con el cliente» dos veces, con «!!!!!!» entre ambas. ADR-10-02 (Propuesto) recoge las dos opciones. AC6-001 acepta cualquiera de las dos. AC6-002 prueba la opción 1 y se salta por `decision_pendiente`. Ninguno de los dos casos tiene la Nota `Depende de ADR-10-02.` que pide qa-1 para un caso `decision_pendiente`. La Nota de AC6-002 dice además que la decisión del 20/10 «no tiene ADR», y ya lo tiene.

**Tests afectados.** AC6-001 y AC6-002.

**Evidencia.**

- El docstring de `Sancion` (`src/personas/models.py`): «Solo impide pedir: las reservas que ya estaban aprobadas y las solicitudes en revisión siguen su curso (AC6, decidido el 20/10)».
- `confirmar_solicitud` (`src/solicitudes/services.py`) no mira la sanción.
- E3: tras la sanción la reserva sigue «Aceptada» y se confirma.
- E2: AC6-002 pasa en los 16 commits, de `2865189` a `758fc2d`.
- P1: AC6-002 pasa en `de79529` con `--run-decision-pendiente`.

**Cómo comprobarlo.** P1 con `-o testpaths=src --run-decision-pendiente -k ac6_002`.

**Destino.**

- A.4: en AC6-001, la Nota «Depende de ADR-10-02. Con la opción 1, la reserva debe quedar mantenida; con la opción 2, cancelada, y el caso puede fijar ese estado en vez de aceptar los dos.».
- A.4: en AC6-002, reemplazar en la Nota «que no tiene ADR» por «recogida en ADR-10-02» y agregar «Depende de ADR-10-02.».
- A.5: en ADR-10-02, agregar al Contexto que el código ya aplica la opción 1 desde `2865189` (el docstring de `Sancion`, `confirmar_solicitud`; AC6-002 pasa al ejecutarlo, auditoría de US-10 en `de79529`). Con la opción 1 hay que quitar además `@pytest.mark.decision_pendiente` de AC6-002. Al reescribir AC6, quitar del criterio el texto duplicado y los «!!!!!!».
- A.3 en AC6-002 (sección 6).

### C-6. `--run-decision-pendiente` no se reconoce desde la raíz (operativo)

**Qué pasa.** `pytest_addoption` está en `src/conftest.py`. pytest solo registra las opciones de los conftest iniciales: los de la raíz y los de las rutas que recibe. `pytest.ini` no define `testpaths`, así que `pytest --run-decision-pendiente` sin ruta, como lo escriben `docs/pruebas.md` (línea 174) y qa-1 (tabla de la etapa 4), termina con «error: unrecognized arguments».

**Tests afectados.** AC6-002, y en otras historias todo test `decision_pendiente` (US-04 AC6-001 a AC6-003).

**Evidencia.** P1: el comando falla desde la raíz. Funciona con la ruta del archivo o con `-o testpaths=src`. El runner no se ve afectado, porque pasa sus propias rutas (`features/runner/pytest_history_oev.sh`, `has_run_dp`).

**Cómo comprobarlo.** `pytest -m us10 --run-decision-pendiente` en una copia del proyecto.

**Destino.** A.2: agregar `testpaths = src` a `pytest.ini`. Con eso `src/conftest.py` pasa a ser conftest inicial cuando se ejecuta sin ruta, y el comando documentado funciona. No cambia qué se colecta: todas las pruebas están en `src/`.

---

## 5. Defectos reales y observaciones reales menores

No hay defectos reales: los 19 tests que se ejecutan pasan, y M5, E3 y E4 no encontraron incumplimientos del criterio.

### R-1. La sanción vigente se consulta dos veces en cada página del formulario (Baja). Caso AC5-001

**Qué pasa.** Desde `2865189` hasta hoy, cada `GET /solicitar/` y `/solicitar/area/` de un solicitante sin sanción vigente lee dos veces la misma sanción vigente. En AC5-001 el `GET /solicitar/` hace 21 consultas, 3 duplicadas en el CSV. Una de ellas es la segunda lectura de `personas_sancion`, presente en los 30 commits medidos (E2: 2 lecturas en `2865189` y en `de79529`). Las otras 2 son `Parametros`, de US-04 y US-02 (C-1).

**Causa.** `solicitar` y `solicitar_area` (`src/solicitudes/views.py`) llaman primero a `_sancionado`, que consulta `request.user.sancion_vigente`. Si no hay sanción, siguen y dibujan una página que extiende `solicitudes/_base.html`. Esa base incluye `_aviso_sancion.html`, que vuelve a evaluar `user.sancion_vigente`. La propiedad `Usuario.sancion_vigente` (`src/personas/models.py`) no guarda el resultado, a propósito («una sanción levantada a media sesión tiene que dejar de contar en la próxima página»). La plantilla dice «Se pregunta una vez por página», y en estas dos no es así. Con sanción vigente no pasa, porque `sancionado.html` vacía el bloque del aviso.

**Reproducción.** E1: en AC5-001 (`de79529`), el `SELECT … FROM "personas_sancion" WHERE ("usuario_id" = 1 AND "inicio" <= '2027-04-01' AND "levantada_en" IS NULL AND "termino" >= '2027-04-01') ORDER BY "termino" DESC LIMIT 1` aparece dos veces en la misma petición. Lo mismo en el `GET /solicitar/` de AC3-003. E2 lo muestra igual en `2865189`.

**Corrección.** Consultar la sanción una vez por petición y reutilizarla en la plantilla:

- que `_sancionado` deje el resultado en la petición (por ejemplo, `request.sancion_vigente = sancion`);
- que el aviso la tome de ahí, mediante un procesador de contexto que solo consulte si la vista no lo hizo, con `{% with sancion=sancion_vigente %}` en `_aviso_sancion.html`.

No conviene cachear la propiedad en el modelo. `guardar_solicitud_completa` vuelve a leer `usuario.sancion_vigente` después de bloquear la cuenta (`63c714a`), y esa lectura tiene que seguir siendo fresca. Se espera 1 consulta menos en cada página del formulario sin sanción (AC5-001: de 21 a 20, con 2 duplicadas en vez de 3).

**Impacto.** Afecta a todos los solicitantes sin sanción en cada página del asistente, es decir, a casi todo el tráfico del formulario. No cambia lo que se muestra: con o sin sanción, el aviso y la pantalla bloqueada quedan iguales. La revalidación del envío tampoco cambia.

**Destino.** A.1 (Baja) en AC5-001.

---

## 6. Análisis test por test

### AC1: Sanción vigente con motivo, inicio y término

#### Caso AC1-001 · Sanción vigente con sus tres datos

- **Salud:** 100.
- **Resultado:** PASSED en los 30 commits desde `2865189`. Antes, el tramo anacrónico (C-4).
- **Veredicto:** Sano.
- **Por qué:**
  - Lee la sección «Vigente» de Mis sanciones y exige una sola fila, con el motivo y las dos fechas en `d/m/Y`.
  - Las 6 consultas pasan a 7 en `da01bef` (C-2): 1 de 30 commits, absorbido por la mediana.
  - E1 desglosa 3 lecturas de `personas_sancion`: vigentes, pasadas y la franja.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC1-002 · Sanción que empieza el día de la consulta

- **Salud:** 100.
- **Resultado:** PASSED en los 30 commits desde `2865189`.
- **Veredicto:** Sano.
- **Por qué:**
  - Prueba el borde inferior de `SancionQuerySet.vigentes` (`inicio__lte=hoy`), con el reloj en el mismo día del inicio.
  - Si el filtro fuera `inicio__lt`, la sección quedaría vacía y la primera aserción fallaría con su mensaje.
  - Tiene la misma serie de consultas que AC1-001 (6 a 7 en `da01bef`), con salud 100.
- **Observaciones de la prueba:**
  - No afirma la fecha de término. Basta para el borde que prueba, y AC1-001 la cubre.
  - Una sanción con inicio futuro no se puede crear (`Sancion.clean`), como dice la Nota.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC1-003 · Sanción levantada antes de su término

- **Salud:** 100.
- **Resultado:** PASSED en los 30 commits desde `2865189`.
- **Veredicto:** Sano.
- **Por qué:**
  - El término (2027-03-31) no llegó. La sección vigente queda vacía porque `vigentes()` exige `levantada_en__isnull=True`.
  - Si se quitara esa condición, la sanción volvería a la sección y la aserción fallaría.
  - La sanción se levanta con `personas.services.levantar`, el servicio del panel.
- **Observaciones de la prueba:** Falso negativo de AC2 y AC3. Ningún caso prueba que una sanción levantada deje de bloquear el formulario y quite la franja. E4 muestra que hoy el código lo hace (el formulario vuelve, sin franja ni aviso), pero ningún test lo detectaría si se rompiera.
- **Qué hacer:**
  - A.2: caso nuevo AC2-004, «Formulario de solicitud después de que la Oficina levanta la sanción (asegurar que una sanción levantada deja de bloquear el formulario y quita el aviso)», en `.md` y `.py` con el mismo texto.
    - Setup: el de AC1-003 («Reloj fijado en el viernes 2027-03-05 a las 10:00, hora de Chile.», «Un área activa y un solicitante de esa área.», los bloques de la jornada inicial, la sanción del 2027-03-01 al 2027-03-31, «La Oficina levanta la sanción ese día, con motivo `"Error en el registro de asistencia"`.», el reloj avanzado al miércoles 2027-03-10 a las 15:00 y la sesión).
    - Ejecución: «Realizar `GET` a `/solicitar/`» y «y leer la página.».
    - Verificación: «La respuesta retorna código HTTP `200 OK`.», «La página ofrece el formulario de solicitud: el lunes 2027-03-22 se puede elegir en el calendario.», «La página no muestra el mensaje `"No puedes solicitar por ahora"`.» y «La página no muestra el aviso `"Tienes una sanción vigente"`.».
    - Se mide en el ciclo siguiente.
- **¿Se descarta con certeza?:** Sí para este caso. El escenario nuevo, con el caso agregado.

#### Caso AC1-004 · Motivo con HTML o JavaScript

- **Salud:** 100.
- **Resultado:** PASSED en los 30 commits desde `2865189`.
- **Veredicto:** Sano.
- **Por qué:**
  - `_tabla_sanciones.html` imprime `{{ sancion.motivo }}` con el autoescapado de Django.
  - El test exige dos cosas: que el HTML crudo no contenga `<script>alert('sancion')</script>` y que el texto de la celda, ya decodificado, sea el motivo literal.
  - Si se marcara como seguro (`|safe`), la primera aserción fallaría.
- **Observaciones de la prueba:** Solo cubre Mis sanciones. `sancionado.html` también muestra el motivo (`{{ sancion.motivo }}`, autoescapado). El caso no lo verifica, pero es la misma plantilla base y el mismo filtro: no es un falso positivo.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí.

### AC2: Formulario bloqueado con mensaje y fecha de habilitación

#### Caso AC2-001 · Formulario con sanción vigente

- **Salud:** 100.
- **Resultado:** PASSED en los 30 commits desde `2865189`.
- **Veredicto:** Sano.
- **Por qué:**
  - `solicitar` llama a `_sancionado` antes que al asistente y dibuja `sancionado.html`: el título, la ficha con «Podrás solicitar: Desde el jueves 1 de abril de 2027» (`Sancion.rehabilita`, término + 1 día con cambio de mes) y dos enlaces, sin campos ni botones.
  - Las consultas pasan de 4 a 5 en `da01bef` (C-2), porque la pantalla bloqueada sigue incluyendo el aviso de confirmar.
  - La memoria pico sube +37,5 KB en el mismo commit, absorbido.
- **Observaciones de la prueba:** Ninguna. `_campos` y `_botones` buscan dentro de `<main>`, y los enlaces `a.btn` no son botones de envío, así que no pueden enmascarar un formulario.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC2-002 · Sanción llegada con el formulario recorrido

- **Salud:** 100.
- **Resultado:**
  - PASSED en los 30 commits desde `2865189`.
  - Antes, FAILED por `NoReverseMatch: solicitar` (desde `435667d`), por «El paso 1 de la preparación no avanzó» (desde `7bb0010`) y por `ImportError` de `Sancion` (desde `f6ba198`) (C-4).
- **Veredicto:** Sano.
- **Por qué:**
  - El `POST /solicitar/?paso=3` llega con la sesión del asistente completa. `_sancionado` lo corta antes de `_manejar_paso_confirmacion`: no se guarda nada y se dibuja la pantalla bloqueada.
  - 5 consultas desde `da01bef` (4 antes).
  - Escalones de memoria en `da01bef` (+10,3 KB de pico) y `e61af05` (+8,9 KB final), absorbidos.
- **Observaciones de la prueba:** Prueba la protección de la vista, no la revalidación con bloqueo de `guardar_solicitud_completa` (`63c714a`), que solo actúa con dos peticiones simultáneas. Esa carrera necesita la concurrencia real de ADR-G-12 (opción 2) y no es de este caso.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC2-003 · Entrada al formulario por el área

- **Salud:** 100.
- **Resultado:** PASSED en los 30 commits desde `2865189`.
- **Veredicto:** Sano.
- **Por qué:**
  - `solicitar_area` también llama primero a `_sancionado`, antes de contar las áreas.
  - Con dos áreas, si esa llamada faltara se vería `seleccionar_area.html` con su `<select name="area">`, y `_campos` fallaría.
  - Consultas de 4 a 5 en `da01bef`; memoria pico +37,9 KB en el mismo commit.
- **Observaciones de la prueba:** Ninguna. La Nota es cierta: con un área, `/solicitar/area/` redirige; con sanción, la pantalla bloqueada sale antes en ambos casos.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí.

### AC3: Aviso de sanción visible al iniciar sesión

#### Caso AC3-001 · Aviso en la página de llegada

- **Salud:** 100.
- **Resultado:** PASSED en los 30 commits desde `2865189`.
- **Veredicto:** Sano.
- **Por qué:**
  - Ejecución mide el ingreso de US-01 y la página de llegada, porque el criterio es «al iniciar sesión».
  - Las 11 consultas (8 lecturas, 3 escrituras) suben +1 en `da01bef` y bajan −1 en `0ee34aa` (#67, defectos del ingreso de US-01). Quedan en 11 y la salud no se mueve.
  - La llegada es `sancionado.html`, cuyo subtítulo dice «Tienes una sanción vigente» y cuya ficha trae «jueves 1 de abril de 2027».
- **Observaciones de la prueba:** El `or url("solicitar")` de la redirección no puede dar un falso PASSED. Si el ingreso fallara, el `GET` sin sesión terminaría en la puerta de ingreso, sin el aviso.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC3-002 · Aviso fuera del formulario

- **Salud:** 100.
- **Resultado:** PASSED en los 30 commits desde `2865189`.
- **Veredicto:** Sano.
- **Por qué:**
  - Busca `div.franja-sancion` en Mis solicitudes (US-09) y en Mis sanciones, y en ambas exige el día de rehabilitación.
  - Consultas de 13 a 16 en `da01bef`: +2 de Mis solicitudes y +1 de Mis sanciones, por el aviso de confirmar (C-2). Con salud 100.
  - Memoria pico +26,3 KB en el mismo commit, absorbido.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC3-003 · Sin sanción propia no hay aviso

- **Salud:** 86. Bajo 100: `consultas_db` 78, `consultas_lectura` 76, `memoria_peak_mb` 34, `memoria_final_mb` 70. Con los ajustes propuestos, 99 (98, 98, 93 y 97).
- **Resultado:** PASSED en los 30 commits desde `2865189`.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:**
  - Ejecución mide el formulario de US-02 y Mis solicitudes de US-09 con el solicitante A, sin sanción.
  - Las consultas suben de 21 a 30 en 7 commits, todos ajenos (C-1): `8d11c4c` +1, `da01bef` +3, `29a9106` +1, `d7a12ff` +1, `7770bef` +1, `5f55e1f` +1 y `758fc2d` +1. El objetivo es la mediana, 27.
  - Memoria pico de 570 a 719 KB, con saltos mayores que 8 KB solo en `da01bef` (+28,7) y `7770bef` (+96,9). Memoria final con `da01bef` (+25,8), `e61af05` (+11,2) y `7770bef` (+24,9).
  - E2 reproduce los 16 conteos. El formulario también muestra R-1 (2 lecturas de `personas_sancion`), constante desde `2865189`.
- **Observaciones de la prueba:** El oráculo negativo depende del literal «Tienes una sanción vigente». No es un falso positivo: AC3-001 exige el mismo literal, así que un cambio del texto haría fallar AC3-001.
- **Qué hacer:**
  - A.4: `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90`, porque los commits ajenos traen 9 de 9 consultas y lecturas, 125,6 de 125,6 KB de pico y 61,9 de 61,9 KB de final (saltos mayores que la tolerancia). La parte ajena es el 100 %, con tope 90.
  - A.4, texto de la Nota: «Ajuste de salud: el caso abre en Ejecución el formulario de US-02 y Mis solicitudes de US-09, que crecen con otras historias. De la jornada por semana (`8d11c4c`), del aviso de confirmar de US-03 (`da01bef`), de la nota del área de US-05 (`29a9106`), de US-02 (`d7a12ff`, `5f55e1f`), de los bloques por área (`7770bef`) y de las marcas de tope de US-04 (`758fc2d`) vienen `consultas_db` +9 y `consultas_lectura` +9. De `da01bef` y `7770bef` vienen `memoria_peak_mb` +28,7 KB y +96,9 KB. De `da01bef`, `e61af05` y `7770bef` vienen `memoria_final_mb` +25,8 KB, +11,2 KB y +24,9 KB. Nada de eso es de US-10. Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes. Auditoría de US-10 en `de79529`.»
- **¿Se descarta con certeza?:** Sí: E2 atribuye cada consulta nueva a una sentencia de otra historia, y M4 muestra que los saltos de memoria superan el ruido.

### AC4: Consulta de las sanciones pasadas

#### Caso AC4-001 · Sanciones pasadas con motivo y periodo

- **Salud:** 100.
- **Resultado:** PASSED en los 30 commits desde `2865189`.
- **Veredicto:** Sano.
- **Por qué:**
  - Dos sanciones aplicadas con el reloj en su inicio y terminadas solas al avanzar el reloj. La sección «Anteriores» (`pasadas()`, `termino__lt=hoy`) debe mostrar las dos, con sus fechas.
  - Una página que mostrara solo la última fallaría en `len(pasadas) == 2`.
  - 6 a 7 consultas en `da01bef`; memoria con escalón +30 KB en el mismo commit, absorbido.
- **Observaciones de la prueba:** Ninguna. El orden no se verifica, y el criterio no lo fija.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC4-002 · Sanción levantada entre las pasadas

- **Salud:** 100.
- **Resultado:** PASSED en los 30 commits desde `2865189`.
- **Veredicto:** Sano.
- **Por qué:**
  - `pasadas()` incluye `levantada_en__isnull=False` aunque el término no llegó. La tabla imprime el periodo registrado (01/03 al 31/03), como supone la Nota.
  - Mismo perfil de consultas que AC4-001 (7), con salud 100.
- **Observaciones de la prueba:** Ninguna. La línea «Levantada el …» no se verifica, y el criterio no la pide.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC4-003 · Vigente y pasadas, cada una en su sección

- **Salud:** 100.
- **Resultado:** PASSED en los 30 commits desde `2865189`.
- **Veredicto:** Sano.
- **Por qué:**
  - Compara listas exactas en las dos secciones. Falla si `vigentes()` y `pasadas()` se pisan, por ejemplo con `termino__lte` en las pasadas.
  - Consultas 6 a 7 en `da01bef`.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC4-004 · Sanciones de otro solicitante

- **Salud:** 100.
- **Resultado:** PASSED en los 30 commits desde `2865189`.
- **Veredicto:** Sano.
- **Por qué:**
  - `mis_sanciones` filtra por `usuario=request.user` y no recibe a quién mirar.
  - B tiene una pasada y una vigente, y los motivos ajenos se buscan en el HTML completo, así que el test falla con una fuga en cualquier sección.
  - 7 consultas desde `da01bef`.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC4-005 · Mis sanciones sin sesión

- **Salud:** 100 (`sin_db`).
- **Resultado:** PASSED en los 30 commits desde `2865189`.
- **Veredicto:** Sano.
- **Por qué:**
  - `user_passes_test(es_solicitante, login_url="login_solicitante")` redirige con `302` a `/solicitante/entrar/` sin tocar la base: 0 consultas en los 30 commits, y `sin_db` es correcta.
  - Es el único test sin el salto de `da01bef`: no dibuja ninguna página.
- **Observaciones de la prueba:** Ninguna.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí.

### AC5: Rehabilitación automática al vencer el término

#### Caso AC5-001 · Formulario el día siguiente al término

- **Salud:** 84. Bajo 100: `consultas_db` 67, `consultas_lectura` 63, `memoria_peak_mb` 36, `memoria_final_mb` 76. Con los ajustes propuestos, 99 (97, 96, 94 y 98).
- **Resultado:** PASSED en los 30 commits desde `2865189`.
- **Veredicto:** Defecto real (R-1, Baja).
- **Por qué:**
  - El oráculo es real: a las 00:01 del 2027-04-01 `vigentes()` ya no incluye la sanción y el formulario ofrece el 2027-04-12.
  - La salud baja por C-1: el `GET /solicitar/` sube de 14 a 21 consultas con +1 en cada uno de `8d11c4c`, `da01bef`, `29a9106`, `d7a12ff`, `7770bef`, `5f55e1f` y `758fc2d`. El objetivo es la mediana, 18.
  - Memoria pico +29,7 KB en `da01bef` y +95,9 KB en `7770bef`. Memoria final +29,1, +10,1 y +23,2 KB en `da01bef`, `e61af05` y `7770bef`.
  - Además, la petición lee dos veces la sanción vigente desde `2865189` (R-1, E1). Es constante, así que no está en la subida ni en el ajuste.
- **Observaciones de la prueba:** Ninguna. Entre la sanción y la consulta solo avanza el reloj, como pide el criterio («sin intervención del administrador»).
- **Qué hacer:**
  - A.1 (R-1): Observación QA, prioridad Baja, con los cuatro guiones de R-1.
  - A.4: `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90`, porque los commits ajenos traen 7 de 7 consultas y lecturas, 125,6 de 125,6 KB de pico y 62,4 de 62,4 KB de final. La parte ajena es el 100 %, con tope 90.
  - A.4, texto de la Nota: «Ajuste de salud: el caso abre en Ejecución el formulario de US-02, que crece con otras historias. De la jornada por semana (`8d11c4c`), del aviso de confirmar de US-03 (`da01bef`), de la nota del área de US-05 (`29a9106`), de US-02 (`d7a12ff`, `5f55e1f`), de los bloques por área (`7770bef`) y de las marcas de tope de US-04 (`758fc2d`) vienen `consultas_db` +7 y `consultas_lectura` +7. De `da01bef` y `7770bef` vienen `memoria_peak_mb` +29,7 KB y +95,9 KB. De `da01bef`, `e61af05` y `7770bef` vienen `memoria_final_mb` +29,1 KB, +10,1 KB y +23,2 KB. Nada de eso es de US-10. Las etiquetas `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes. Auditoría de US-10 en `de79529`.»
  - A.4, alcance: el ajuste no toca R-1, que no está en la subida.
- **¿Se descarta con certeza?:** Sí para la salud (E2). R-1 es un costo real de US-10, confirmado por E1 y por el código.

#### Caso AC5-002 · Último minuto del día de término

- **Salud:** 100.
- **Resultado:** PASSED en los 30 commits desde `2865189`.
- **Veredicto:** Sano.
- **Por qué:**
  - A las 23:59 del 2027-03-31 en Chile, `timezone.now()` devuelve 02:59 UTC del 2027-04-01. `vigentes()` usa `timezone.localdate()`, así que sigue en el 31 y la pantalla sigue bloqueada.
  - Un cálculo con `now().date()` daría el 1 de abril y el test fallaría.
  - 4 a 5 consultas en `da01bef`.
- **Observaciones de la prueba:** Ninguna. El reloj se fija sobre `django.utils.timezone.now`, que es lo que usa `localdate()`.
- **Qué hacer:** Nada.
- **¿Se descarta con certeza?:** Sí.

#### Caso AC5-003 · Envío completo tras el término

- **Salud:** 78. Bajo 100: `duracion_ejecucion` 99, `consultas_db` 31, `consultas_lectura` 24, `memoria_peak_mb` 80, `memoria_final_mb` 44. Con los ajustes propuestos, 98 (100, 93, 92, 98 y 94).
- **Resultado:** PASSED en los 30 commits desde `2865189`.
- **Veredicto:** Resultado real, salud FP.
- **Por qué:**
  - La acción bajo prueba es el `POST` del paso 3 de US-02, el que guarda la solicitud.
  - Las consultas suben de 22 a 43:
    - `8d11c4c` +2 (bloqueos de la agenda);
    - `d7a12ff` +8 (cuatro sentencias de US-02, cada una dos veces);
    - `63c714a` +1 (el bloqueo de la cuenta de la auditoría de US-10, V);
    - `7770bef` +4 (áreas por bloque);
    - `758fc2d` +6 (`Parametros` ×5 y el tope mensual).
  - El objetivo es la mediana, 32. Las duplicadas son 17 en el CSV y vienen sobre todo de US-02 (C-1).
  - Tiempo +10,2 ms en `d7a12ff`, el único salto sobre la tolerancia de 10 ms.
  - Memoria pico +13,8, +9,5 y +13,6 KB en `d7a12ff`, `7770bef` y `758fc2d`. Memoria final +10,5 y +12,6 KB en `d7a12ff` y `758fc2d`.
- **Observaciones de la prueba:** Ninguna. La Verificación lee la base fuera de la fase medida, como debe.
- **Qué hacer:**
  - A.4: `duracion_ejecucion:sum_90`, `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90`.
    - Consultas y lecturas: los commits ajenos traen 20 de 21 (95 %, que se redondea a 100 y queda en el tope 90). El +1 de `63c714a` es de US-10 y el tope lo deja restar.
    - Tiempo: 10,2 de 10,2 ms. Pico: 36,9 de 36,9 KB. Final: 23,1 de 23,1 KB.
  - A.4, texto de la Nota: «Ajuste de salud: el caso envía en Ejecución el paso 3 del formulario de US-02, que crece con otras historias. De la jornada por semana (`8d11c4c`), de US-02 (`d7a12ff`), de los bloques por área (`7770bef`) y de las marcas de tope de US-04 (`758fc2d`) vienen `consultas_db` +20 y `consultas_lectura` +20 (+2, +8, +4 y +6), `duracion_ejecucion` +10,2 ms (`d7a12ff`), `memoria_peak_mb` +36,9 KB y `memoria_final_mb` +23,1 KB, que no son de US-10. La consulta +1 de `63c714a` (bloqueo de la cuenta antes de revalidar la sanción) sí es de US-10 y no se descuenta. Las etiquetas `duracion_ejecucion:sum_90`, `consultas_db:sum_90`, `consultas_lectura:sum_90`, `memoria_peak_mb:sum_90` y `memoria_final_mb:sum_90` descuentan esa parte. N es la parte de la subida de cada métrica que traen esos commits, redondeada a decenas y con tope 90 para que una regresión propia siga restando. Quitarlas cuando la métrica dé 100 sin ajuste, porque la mediana absorbe el escalón con los commits siguientes. Auditoría de US-10 en `de79529`.»
- **¿Se descarta con certeza?:** Sí: E2 separa las 20 consultas ajenas de la propia, sentencia por sentencia.

### AC6: Estado de las reservas aprobadas antes de la sanción

#### Caso AC6-001 · Reserva aprobada queda en un estado definido

- **Salud:** 90. Bajo 100: `consultas_db` 79, `consultas_lectura` 78, `memoria_peak_mb` 44. Queda en 90 tras el consumo (A.2 no se descuenta).
- **Resultado:** PASSED en los 19 commits desde `561bba1`. Antes, FAILED por anacronismo; el último tramo, de `124ae67` a `be6edc7`, es `NoReverseMatch: sanciones_de` (C-4).
- **Veredicto:** Resultado real, salud FP.
- **Por qué:**
  - Las consultas suben de 29 a 32: `287be7d` +1 en el `POST` del panel de Sanciones (US-12), `7770bef` +1 y `758fc2d` +1 en el calendario (C-3, E2). El objetivo es la mediana, 29.
  - Memoria pico +16,5 KB en `d7a12ff` y +75,1 KB en `7770bef`, más el pico transitorio de `72ac1e6` (+1 832 KB) que `9d2b77c` deshizo.
  - E3 confirma que el oráculo distingue «mantenida» (Aceptada y el bloque sin ofrecer) de «cancelada» (Cancelada y el bloque ofrecido).
- **Observaciones de la prueba:**
  - Fases mal ubicadas: las lecturas de Mis solicitudes y del calendario están en Ejecución (C-3).
  - El oráculo acepta dos estados. No es un oráculo débil, porque el criterio vigente admite los dos, y la Nota lo explica.
  - Falta la Nota `Depende de ADR-10-02.` (C-5).
- **Qué hacer:**
  - A.2: llevar los guiones «Leer el estado de la reserva…» y «Leer si el calendario…» y su código a Verificación, con el texto de C-3.
  - A.4: agregar la Nota «Depende de ADR-10-02. Con la opción 1, la reserva debe quedar mantenida; con la opción 2, cancelada, y el caso puede fijar ese estado en vez de aceptar los dos.».
- **¿Se descarta con certeza?:** Sí para el resultado (E3). Para la salud, sí en las dos lecturas (E2). El +1 de `287be7d` en el `POST` es de US-12 y queda para el ciclo siguiente.

#### Caso AC6-002 · Reserva aprobada se mantiene y se confirma

- **Salud:** 0 (sin PASSED). `P/FP` tras el consumo.
- **Resultado:** SKIPPED en los 66 commits por `@pytest.mark.decision_pendiente` («Decisión de equipo pendiente»), sin ninguna fila FAILED.
- **Veredicto:** Posible FP del resultado.
- **Por qué:**
  - El test no se ejecuta nunca, así que no puede fallar. Su 0 mide el `skip`, no el código.
  - La funcionalidad existe: E2 lo ejecuta en los 16 commits, de `2865189` a `758fc2d`, y pasa siempre con 6 consultas. P1 lo ejecuta en `de79529` con `--run-decision-pendiente` y pasa. E3 muestra la reserva `ACEPTADA` y `CONFIRMADA` tras la sanción.
  - No es No implementado, y `sin_implementacion` no corresponde (supuesto 3).
- **Observaciones de la prueba:**
  - Le falta la Nota `Depende de ADR-10-02.`, y su Nota de contexto dice que la decisión «no tiene ADR» (C-5).
  - El comando documentado para ejecutarlo no funciona desde la raíz (C-6).
- **Qué hacer:**
  - A.3: etiqueta `posible_falso_positivo` y la Nota «Posible falso positivo: el test se salta en los 66 commits por `decision_pendiente`, así que su 0 no mide el código; ejecutado fuera de la medición, pasa en todos los commits desde `2865189`. Para resolverlo: decidir ADR-10-02; con la opción 1, quitar `@pytest.mark.decision_pendiente` y el caso se mide en el ciclo siguiente; con la opción 2, reescribir el oráculo. Auditoría de US-10 en `de79529`.»
  - A.4: en la Nota de contexto, cambiar «que no tiene ADR» por «recogida en ADR-10-02» y agregar «Depende de ADR-10-02.».
  - A.5: la evidencia de C-5 en ADR-10-02.
- **¿Se descarta con certeza?:** No, mientras ADR-10-02 siga Propuesto: el test no se puede medir sin quitar el marcador. Con la decisión, sí.

---

## 7. Salud global recalculada

Calculada con la reimplementación M1 sobre el mismo CSV:

| Escenario | Tests | Salud global |
| --- | --- | --- |
| Informe de la herramienta (sin correcciones) | 20 | 92 |
| Reproducción M1 | 20 | 91,90: igual en los 20 tests; el informe redondea |
| Previsión tras el consumo: `posible_falso_positivo` en AC6-002; `sum_90` en 4 métricas de AC3-003 y de AC5-001 y en 5 métricas de AC5-003; AC6-001 sin ajuste (A.2) | 19 | **99,26** |
| Sin C-1: los saltos ajenos de consultas quitados commit a commit y sin la memoria (toda su subida es ajena) en AC3-003, AC5-001 y AC5-003, sin ajustes | 19 | 99,32 |
| Y sin C-3: lo mismo en AC6-001 | 19 | **99,84** |

Tests que siguen bajo 100 en el último escenario:

| Test | Salud | Causa restante |
| --- | --- | --- |
| AC5-003 | 97 | `consultas_db` 91 y `consultas_lectura` 89 por el +1 propio de `63c714a` (22 a 23 consultas, costo necesario de US-10, V); `duracion_ejecucion` 99 por el tiempo ajeno de `d7a12ff`, que este escenario no quita |

**Lo que esto dice de la herramienta.**

- B (evidencia para lo ya propuesto en US-03 y US-09): el informe Markdown no muestra ninguna marca ⤴, aunque M1 encuentra escalones persistentes en 18 de los 20 tests de US-10. Son 16 en `da01bef` (+1 lectura y, en 15, de 25 a 32 KB de memoria final), más `d7a12ff`, `287be7d`, `7770bef` y `758fc2d`. En los 15 tests con 100, el informe no deja ver que todos subieron a la vez en `da01bef`. Que la tabla de métricas de `../qa-metricas/features/report/report.js` lleve la marca ⤴ y el commit del escalón, como la vista web (`src/views.js`).

---

## 8. Recomendaciones ordenadas

| N.º | Qué | Dónde | Resuelve | Destino | Prioridad |
| --- | --- | --- | --- | --- | --- |
| 1 | `posible_falso_positivo` y Nota `Posible falso positivo:` en AC6-002 | `us-10-historial-de-sanciones-para-el-solicitante.md`, AC6-002 | El 0 de un test que nunca se ejecuta (salud global) | A.3 | Alta |
| 2 | Ajustes `sum_90` y Notas `Ajuste de salud:` con las cifras de la sección 6 | `us-10-…md`, AC3-003, AC5-001 y AC5-003 | C-1 | A.4 | Media |
| 3 | Evidencia de que el código ya aplica la opción 1, quitar `decision_pendiente` si se elige y limpiar el texto de AC6 | `docs/adr/adr-us-10-historial-de-sanciones-para-el-solicitante.md`, ADR-10-02 | C-5 | A.5 | Media |
| 4 | Notas `Depende de ADR-10-02.` y corrección de «que no tiene ADR» | `us-10-…md`, AC6-001 y AC6-002 | C-5 | A.4 | Media |
| 5 | Llevar las lecturas de Mis solicitudes y del calendario a Verificación | `us-10-…md` y `test_historial_de_sanciones.py`, AC6-001 | C-3 | A.2 | Media |
| 6 | `testpaths = src` en `pytest.ini` | `pytest.ini` | C-6: `--run-decision-pendiente` desde la raíz | A.2 | Media |
| 7 | Caso nuevo AC2-004: formulario tras levantar la sanción | `us-10-…md` y `test_historial_de_sanciones.py` | Falso negativo (AC1-003, E4) | A.2 | Baja |
| 8 | Observación QA de R-1: la sanción vigente se consulta dos veces por página del formulario | `us-10-…md`, AC5-001; desarrollo en `solicitudes/views.py` y `_aviso_sancion.html` | R-1 | A.1 | Baja |
| 9 | Marca ⤴ del escalón en el informe Markdown (evidencia de US-10) | `../qa-metricas/docs/pendientes-calculo-de-salud.md`, `features/report/report.js` | Lectura del informe (C-2) | B | Baja |

---

## 9. Referencias

- Documentos del ciclo QA:
  - `docs/tests/qa-1-escribir-casos-de-prueba.md`: 6.3, 7.2, 7.3 y 8.4 a 8.6 (criterios de revisión de las pruebas) y la tabla de la etapa 4 (`decision_pendiente` y `Depende de ADR-XX-NN.`).
  - `docs/tests/qa-2-medir-y-generar-el-informe.md`: 1.2 (qué copia el runner y la memoria en la primera repetición), 2.2, 5.3 (etiquetas), 5.4 (guion y comentario), 5.5 (patrones) y 5.6 (cálculo de salud).
  - `docs/tests/qa-3-escribir-el-informe-de-conclusiones.md`: secciones 6 a 12.
  - `docs/tests/qa-4-consumir-los-informes-de-conclusiones.md`: consumo de este informe.
  - `docs/tests/qa-5-trabajo-entre-ciclos.md`: 5.1 a 5.4 (prioridades, Observación QA y Notas).
- Decisiones:
  - ADR-10-01 (Aceptado): la tarjeta de la historia; explica el cambio sin commit del `.md`. No afecta casos.
  - ADR-10-02 (Propuesto): reservas aprobadas antes de la sanción. Casos AC6-001 y AC6-002 (C-5).
  - ADR-G-12: concurrencia en las pruebas; describe el bloqueo de `63c714a` (AC2-002, AC5-003).
  - ADR-G-05 y ADR-G-24: revisados; no cambian los casos de US-10.
- Informe de conclusiones de US-02 en `de79529` (`docs/tests/informe_us-02_de79529_conclusiones.md`): R-1 y R-2, las duplicadas del paso 3 y de `Parametros` que mide AC5-003 (C-1).
- Commits de `main` citados:
  - Tramo anacrónico: `e940d8f` (sin PR, estructura inicial), `53e9928` (#2), `435667d` (#11), `7bb0010` (#13), `f6ba198` (#19), `78208b6` (#27), `124ae67` (#28), `94b675a` (#41).
  - US-10 y su auditoría: `2865189` (#42), `63c714a` (#60).
  - Otras historias en la ventana: `0036d3b` (sin PR, «Primer borrador»), `8d11c4c` (#43), `da01bef` (#44), `29a9106` (#45), `e61af05` (#49), `72ac1e6` (#50), `be6edc7` (#52), `561bba1` (#53), `d7a12ff` (#54), `725d165` (#56), `9d2b77c` (#57), `50acfac` (#59), `e6f50ac` (#62), `287be7d` (#61), `eed76db` (#64), `7770bef` (#65), `0ee34aa` (#67), `5f55e1f` (#68), `758fc2d` (#69), `de79529` (#70).
- Herramienta: `../qa-metricas/src/domain.js` (`analyze`, `scoreMetric`, `toleranciaRuido`, `minimoEspecialDe`, `limiteCeroDe`, `puntajeEvolutivo`, `escalonPersistenteDe`, `aplicarAjusteSaludAPuntaje`, `aplicarAlcanceMetricas`), `../qa-metricas/config.json`, `../qa-metricas/features/report/report.js`, `../qa-metricas/src/views.js`, `../qa-metricas/features/runner/pytest_history_oev.sh` y `../qa-metricas/docs/pendientes-calculo-de-salud.md`.
